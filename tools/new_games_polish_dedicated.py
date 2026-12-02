"""One-shot, source-backed correction rehearsal; isolated state and simulated clocks.

The publisher is read afresh. Program and mirror cards evolve only with later
notices, not with material backdated to the program. Media tests are labelled
retrospective and never assert earlier availability or Discord playback.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from dataclasses import replace
from datetime import date, datetime, time, timezone
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, schedule  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_overrides, load_settings  # noqa: E402
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import endfield, new_schedule, nte_candidate  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import combined_schedule_delivery as combined  # noqa: E402
from tools import new_games_early_dedicated as early  # noqa: E402
from tools import new_games_history_dedicated as history  # noqa: E402
from tools import new_games_previous_program_preview as previous  # noqa: E402
from tools import new_games_private_delivery as route  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402

PROFILE = "new-games-polish-dedicated"
MEDIA_NOTE = "🧪 RETROSPECTIVE MEDIA TEST — simulated clock; media verified now, not proof of historical availability"


def require(ok, reason="polishing rehearsal held"):
    if not ok:
        print(f"::error title=Polishing preflight held::{reason}", flush=True)
        raise ValueError(reason)


async def collect(session):
    current_programs, current_notices = await combined.collect(session)
    old_programs = await previous.collect(session)
    fetcher = Fetcher(session)
    games = load_games()
    nrows, erows = await asyncio.gather(nte_candidate.snapshot(fetcher), endfield.snapshot(fetcher, games["endfield"]))
    require(isinstance(nrows, list) and isinstance(erows, list), "publisher snapshots unavailable")
    nrows = {r["id"]: r for r in nrows}
    erows = {r["id"]: r for r in erows}
    require(all(i in nrows for i in ("264409", "264675", "264948", "265321"))
            and all(i in erows for i in ("5209", "0744", "9560", "3835")), "publisher rows missing")
    nraw = await asyncio.gather(*(nte_candidate.news_article(fetcher, games["nte"], nrows[i])
                                  for i in ("264409", "264675", "264948", "265321")))
    eraw = await asyncio.gather(*(endfield.news_article(fetcher, games["endfield"], erows[i])
                                  for i in ("5209", "0744", "9560", "3835")))
    require(all(nraw) and all(eraw), "publisher detail unavailable")
    ns = {i: new_schedule._normalize(p, int(datetime.combine(date.fromisoformat(nrows[i]["date"]),
                                                               time.min, timezone.utc).timestamp()))
          for i, p in zip(("264409", "264675", "264948", "265321"), nraw, strict=True)}
    es = {i: new_schedule._normalize(p) for i, p in zip(("5209", "0744", "9560", "3835"), eraw, strict=True)}
    require(all(ns.values()) and all(es.values()), "normalization failed")
    for ver, patch, mid in (("1.4", ns["264409"], ns["264675"]), ("1.5", ns["264948"], ns["265321"])):
        extracts = schedule.extract_all(games["nte"], patch)
        require(any(e.version == ver and e.kind == "maintenance" for e in extracts)
                and any(e.version == ver and e.kind == "banner" and e.fields.get("banner_phase") == 1 for e in extracts),
                "numbered NTE launch source did not parse")
        mid_extracts = schedule.extract_all(games["nte"], mid)
        require(any(e.kind == "banner" and e.fields.get("banner_phase") == 2 for e in mid_extracts),
                "NTE transition source did not parse")
    return current_programs, current_notices, old_programs, ns, es


async def exercise_schedules(data, send):
    current, notices, old, ns, es = data
    settings = load_settings({"ONLY": "schedule", "DISCORD_WEBHOOK_SCHEDULE": route.PRIMARY,
                              "DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE": route.NTE,
                              "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD": route.ENDFIELD,
                              "COUNTDOWN_ESTIMATES": "0", "PROGRAM_MEDIA": "0", "BANNER_FEED": "0",
                              "BANNER_SEARCH": "0", "BANNER_CALENDAR": "0", "GACHA_WIKI": "0"})
    cases = (("nte", "1.4", old["nte"], [ns["264409"]], ns["264675"],
              ("Blackbird", "Lacrimosa"), ("Akane Rin", "Haniel", "Aurelia", "Skia")),
             ("nte", "1.5", current["nte"], [ns["264948"]], ns["265321"],
              ("Elyms", "Shinku"), ("Exe", "Chaos", "Haniel", "Aurelia", "Skia")),
             ("endfield", "1.6", old["endfield"], [es["0744"], es["9560"]], None, (), ()),
             ("endfield", "1.7", current["endfield"], notices["endfield"], None, ("Kay", "Gilberta", "Rossi"), ()))
    for key, ver, program, updates, mid, first_names, second_names in cases:
        boundary = combined.Boundary(send)
        game = replace(load_games()[key], enabled=True, codes={**load_games()[key].codes, "codes_only": False})
        air = schedule.extract(game, program).fields["program_ts"]
        before = max(program.published_ts + 1, air - 3600)
        after = max((p.published_ts or p.reference_ts) for p in updates) + 3600
        require(before < air < after, "incorrect notice chronology")
        with tempfile.TemporaryDirectory(prefix="polish-program-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            state.mark_bootstrapped("schedule", key)
            state.save()
            async def step(clock, posts, game=game, path=path, boundary=boundary, key=key):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=None, webhook=boundary,
                          x=None, code_sources=None, overrides=load_overrides(), now=clock,
                          versions={key: {}}, items={key: posts}, reachable={key: True})
                await schedule.run(ctx)
                require(not ctx.errors and not ctx.warnings and not boundary.held, "schedule planner failed")
                ctx.state.save()
                return ctx
            await step(before, [program])
            require(len(boundary.sends) == 2 and not boundary.edits, "program send count")
            for _, payload, _ in boundary.sends:
                rendered = json.dumps(payload, ensure_ascii=False)
                require(program.url in rendered and program.images[0] in rendered
                        and (key == "endfield" and ver == "1.7" or f"Version {ver}" in rendered),
                        "program source or image mismatch")
            original = {row[2] for row in boundary.sends}
            await step(before + 1, [program])
            require(len(boundary.sends) == 2 and not boundary.edits, "program replay")
            await step(after, updates)
            require(len(boundary.sends) == 2 and len(boundary.edits) == 2
                    and {r[2] for r in boundary.edits} == original, "first update did not edit both cards")
            for _, payload, _ in boundary.edits:
                rendered = json.dumps(payload, ensure_ascii=False)
                require(all(n in rendered for n in first_names) and f"Version {ver}" in rendered
                        and "✦ Start: TBA" not in rendered,
                        "first update missing official details")
            if mid:
                await step(mid.reference_ts + 3600, [mid])
                require(len(boundary.sends) == 2 and len(boundary.edits) == 4
                        and {r[2] for r in boundary.edits[2:]} == original, "phase two did not edit both cards")
                for _, payload, _ in boundary.edits[2:]:
                    rendered = json.dumps(payload, ensure_ascii=False)
                    require(all(n in rendered for n in second_names), "phase two missing official roster")
                await step(mid.reference_ts + 3660, [mid])
                require(len(boundary.sends) == 2 and len(boundary.edits) == 4, "phase two replay")
            else:
                await step(after + 60, updates)
                require(len(boundary.sends) == 2 and len(boundary.edits) == 2, "update replay")
            print(f"::notice title=Program rehearsal::{key} {ver}: primary and mirror, verified in-place updates, no replay", flush=True)


class MediaBoundary:
    def __init__(self, send, game, version, video, *, current_nte=False):
        self.send_request, self.game, self.version, self.video = send, game, version, video
        self.current_nte = current_nte
        self.count, self.held = 0, False

    async def send(self, hook, payload, **_):
        marked = mark_test(payload, MEDIA_NOTE)
        marked["allowed_mentions"] = {"parse": []}
        flat = json.dumps(marked, ensure_ascii=False)
        label = (f"[NTE - {self.version}] Phase 2: Maintenance Started" if self.current_nte
                 else f"[{'AKE' if self.game == 'endfield' else 'NTE'} - {self.version}] Maintenance Started")
        if (self.held or self.count or hook != history.ROUTES[self.game] or validate_payload(marked)
                or MEDIA_NOTE not in flat or label not in flat
                or self.video not in payload_media_urls(marked) or "Servers Live" in flat
                or (self.current_nte and ("<t:1796162400:f>" not in flat or "<t:1796180400:t>" not in flat
                                          or "https://ntevmg.perfectworld.com/webops/nte/121en.jpg" not in flat))):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.count += 1
        try:
            result = await self.send_request(self.game, marked)
        except Exception:  # noqa: BLE001 — avoid printing credential-bearing transport exceptions
            result = SendResult(False, 0, ambiguous=True)
        if not result.ok or result.ambiguous or not isinstance(result.message_id, str) or not result.message_id.isdecimal():
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        return result

    async def edit(self, *_args, **_kwargs):
        self.held = True
        return SendResult(False, 0, ambiguous=True)


async def exercise_media(session, data, send):
    _, _, _, ns, es = data
    overrides = load_overrides()
    cases = [("endfield", ver, es[cid], start, overrides["endfield"]["_reviewed_launch_media"][name])
             for cid, name, ver, start in history.END_CASES]
    cases.append(("nte", "1.5", ns["264948"], early.NTE_CASES[-1][-1], overrides["nte"]["1.5"]))
    for key, ver, post, start, catalog in cases:
        video = catalog["launch_video"]
        observed = schedule._to_ts(catalog.get("observed_at")) or start + 60
        clock = max(start + 60, observed)
        require(clock - start < maintenance.ACTIVE_WINDOW_S, "video observed outside maintenance test window")
        settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": key,
                                  f"DISCORD_WEBHOOK_MAINTENANCE_{key.upper()}": history.ROUTES[key]})
        boundary = MediaBoundary(send, key, ver, video)
        with tempfile.TemporaryDirectory(prefix="polish-media-") as tmp:
            path = Path(tmp) / "state.json"
            async def step(now, items, settings=settings, key=key, path=path, boundary=boundary):
                ctx = Ctx(settings=settings, games=[load_games()[key]], state=State.load(path), fetcher=Fetcher(session),
                          webhook=boundary, x=None, code_sources=None, overrides=overrides, now=now,
                          versions={key: {}}, items={key: items})
                await maintenance.run(ctx)
                require(not ctx.errors and not ctx.warnings and not boundary.held, "media planner failed")
                ctx.state.save()
            # Seed without a current event; at the maintenance clock the notice
            # is still real, and the old preload is outside the active window.
            await step(start - 60, [])
            await step(clock, [post])
            require(boundary.count == 1, "verified video was not selected")
            await step(clock + 60, [post])
            require(boundary.count == 1 and not boundary.held, "media replay")
        print(f"::notice title=Media rehearsal::{key} {ver}: reviewed video selected, no replay; retrospective", flush=True)


async def exercise_current_nte(session, data, send):
    """Exercise the real unnumbered mid-version notice with reviewed version-level media."""
    post = data[3]["265321"]
    start = 1796162400
    overrides = load_overrides()
    video = overrides["nte"]["1.5"]["launch_video"]
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": history.ROUTES["nte"]})
    boundary = MediaBoundary(send, "nte", "1.5", video, current_nte=True)
    with tempfile.TemporaryDirectory(prefix="polish-current-nte-") as tmp:
        path = Path(tmp) / "state.json"
        async def step(clock, items):
            ctx = Ctx(settings=settings, games=[load_games()["nte"]], state=State.load(path),
                      fetcher=Fetcher(session), webhook=boundary, x=None, code_sources=None,
                      overrides=overrides, now=clock, versions={"nte": {}}, items={"nte": items})
            await maintenance.run(ctx)
            require(not ctx.errors and not ctx.warnings and not boundary.held, "current NTE planner failed")
            ctx.state.save()
        await step(start - 2 * 86400, [])
        await step(start - 3600, [post])
        require(boundary.count == 0, "current NTE sent too early")
        await step(start + 60, [post])
        require(boundary.count == 1, "current NTE reviewed video was not selected")
        await step(start + 120, [post])
        require(boundary.count == 1 and not boundary.held, "current NTE replay")
    print("::notice title=Current NTE rehearsal::officially anchored phase-two event with reviewed version-level video; no replay", flush=True)


async def exercise(session, data, schedule_send, maintenance_send):
    await exercise_schedules(data, schedule_send)
    await exercise_media(session, data, maintenance_send)
    await exercise_current_nte(session, data, maintenance_send)


async def main(preview):
    if not preview:
        require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        data = await collect(session)
        count = 0
        async def fake_schedule(method, _name, _payload, mid):
            nonlocal count
            if method == "POST":
                count += 1
                mid = str(count)
            return SendResult(True, 200, message_id=mid)
        async def fake_media(_game, _payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))
        await exercise(session, data, fake_schedule, fake_media)
        require(count == 13, "unexpected fake send count")
        print("::notice title=Polishing preflight::8 simulated program posts, 12 edits and 5 retrospective media posts; replay none", flush=True)
        if preview:
            return
        hooks = await combined.verify_routes(session)
        media_hooks = await history.verify_routes(session)
        async def request(method, url, payload, mid=None):
            await asyncio.sleep(1.25)
            endpoint = url + (f"/messages/{mid}" if mid else "")
            async with session.request(method, endpoint, params={"wait": "true", "with_components": "true"},
                                       json=payload, allow_redirects=False,
                                       timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)
        async def real_schedule(method, name, payload, mid):
            return await request(method, hooks[name], payload, mid)
        async def real_media(game, payload):
            return await request("POST", media_hooks[game], payload)
        await exercise(session, data, real_schedule, real_media)
        print("::notice title=Polishing delivery::8 labelled program posts, 12 same-run edits, 5 retrospective media posts; replay none", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await combined.verify_routes(session)
                await history.verify_routes(session)
        asyncio.run(check())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: new_games_polish_dedicated.py [--preview|--check-route]")
