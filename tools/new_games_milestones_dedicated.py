"""One-shot current-version milestone media rehearsal for Endfield 1.7 and NTE 1.5.

Every milestone card must carry real, live-verified media while a source has
content, and fall through the documented tier chain when a higher tier is
unreachable — never a media-less card while any source still has one. The
official launch and completion notices, the GRYPHLINE launcher banner art, the
operator-reviewed archive launch video, the reviewed Peebify MP4 (full-file
SHA-256), the notice article images, and the official NTE completion detail are
fetched and verified live in preflight. Milestone clocks and state are
simulated; the fallback scenario marks exactly the two reviewed videos dead so
the documented lower tier (launcher KV static, notice article image) is proven
with every other read still real. Requires a fresh permanent main-only claim.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, nte_maintenance, runner, schedule  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_overrides, load_settings  # noqa: E402
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.maintenance import _verify_launch_artwork, _verify_launch_video  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import endfield, launcher, new_schedule, nte_candidate  # noqa: E402
from gamexpress.sources.twitter import XClient  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools.new_games_history_dedicated import ROUTES, verify_routes  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402

PROFILE = "new-games-milestones-dedicated"
NOTE = ("🧪 MILESTONE MEDIA TEST — real publisher/launcher media verified this run; "
        "simulated observation/clock and isolated state")
END_NAME = "Meeting You in the World o'Shrooms"
END_NOTICE_ID = "3835"
VERSIONS = {"endfield": "1.7", "nte": "1.5"}
NTE_NOTICE_ID = "264948"
# The official completion post whose verified detail drove the production
# Servers Live card for this launch; the live detail fetch must still parse as
# completion evidence for this exact publisher-local day.
NTE_COMPLETION_ID = "2127924566454661130"


def require(ok, label="unlabelled"):
    if not ok:
        print(f"::error::milestones-held stage={_STAGE} check={label}", file=sys.stderr, flush=True)
        raise ValueError(f"milestone media dedicated rehearsal held: {label}")


_STAGE = "init"


@contextmanager
def stage(name):
    """Emit the failing stage into check-run annotations when log fetch is unavailable."""
    global _STAGE
    previous, _STAGE = _STAGE, name
    print(f"[milestones] stage={name}", file=sys.stderr, flush=True)
    try:
        yield
    except Exception as exc:  # noqa: BLE001 - surfaced as an annotation, then re-raised
        print(f"::error::milestones-exception stage={name} {type(exc).__name__}: "
              f"{str(exc)[:300]}", file=sys.stderr, flush=True)
        raise
    finally:
        _STAGE = previous


def _media_urls(marked):
    return payload_media_urls(marked)


class DeadVideoFetcher(Fetcher):
    """Real-session fetcher with exactly the reviewed videos marked unreachable.

    Everything else — article images, banner art, the completion detail — stays
    live, so the fallback scenario proves the real lower tier, not a stub.
    """

    def __init__(self, session, dead):
        super().__init__(session)
        self.dead = frozenset(dead)

    async def verify_media(self, url):
        if url in self.dead:
            return False
        return await super().verify_media(url)

    async def verify_reviewed_nte_video(self, url):
        if url in self.dead:
            return False
        return await super().verify_reviewed_nte_video(url)


class Boundary:
    """Exact scripted milestone cards and edits; any deviation or extra holds.

    Edit entries target the message recorded for `target` — the late-media
    upgrade edits the Maintenance Started card, the Servers Live promotion
    edits the Scheduled Maintenance End card in place.
    """

    def __init__(self, request, edit, expected):
        self.request, self.edit_cb, self.expected = request, edit, expected
        self.attempts, self.ids, self.held = 0, {}, False

    def _mark(self, payload):
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        return marked, json.dumps(marked, ensure_ascii=False)

    async def send(self, route, payload, **_kwargs):
        if self.held or self.attempts >= len(self.expected):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        game, kind, card, _target, check = self.expected[self.attempts]
        if kind != "send":
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        marked, flat = self._mark(payload)
        tag = "AKE" if game == "endfield" else "NTE"
        if (route != ROUTES[game] or validate_payload(marked) or NOTE not in flat
                or f"[{tag} - {VERSIONS[game]}] {card}" not in flat or not check(marked, flat, self.ids)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request(game, marked)
        except Exception:  # noqa: BLE001 - no credential-bearing exception output
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or not isinstance(result.message_id, str)
                or not result.message_id.isdecimal() or result.message_id in self.ids.values()):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.ids[(game, card)] = result.message_id
        return result

    async def edit(self, route, message_id, payload, **_kwargs):
        if self.held or self.attempts >= len(self.expected):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        game, kind, card, target, check = self.expected[self.attempts]
        if kind != "edit" or message_id != self.ids.get((game, target)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        marked, flat = self._mark(payload)
        tag = "AKE" if game == "endfield" else "NTE"
        if (validate_payload(marked) or NOTE not in flat
                or f"[{tag} - {VERSIONS[game]}] {card}" not in flat or not check(marked, flat, self.ids)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.edit_cb(game, message_id, marked)
        except Exception:  # noqa: BLE001
            result = SendResult(False, 0, ambiguous=True)
        if not result.ok or result.ambiguous:
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        return result


def script_endfield(video, lower, expect_video):
    """Ordered milestone script: preload, maintenance, in-place video upgrade,
    silent scheduled end, in-place Servers Live promotion."""
    full = lower | {video}

    def lower_media(marked, _flat, _ids):
        urls = _media_urls(marked)
        return bool(urls) and urls <= full and video not in urls

    steps = [
        ("endfield", "send", "Pre-Load Started", "", lower_media),
        ("endfield", "send", "Maintenance Started", "", lower_media),
    ]
    if expect_video:
        steps.append(("endfield", "edit", "Maintenance Started", "Maintenance Started",
                      lambda m, _f, _i: _media_urls(m) == {video}))
    steps += [
        ("endfield", "send", "Scheduled Maintenance End", "",
         lambda m, _f, _i: not _media_urls(m)),
        ("endfield", "edit", "Servers Live", "Scheduled Maintenance End",
         (lambda m, _f, _i: _media_urls(m) == {video}) if expect_video else
         (lambda m, _f, _i: (lambda u: bool(u) and u <= lower and video not in u)(_media_urls(m)))),
    ]
    return steps


def script_nte(video, lower, expect_video):
    """Ordered milestone script: maintenance, silent scheduled end, in-place
    Servers Live promotion. NTE has no pre-install stage by design."""
    def lower_media(marked, _flat, _ids):
        urls = _media_urls(marked)
        return bool(urls) and urls <= lower | {video} and video not in urls

    steps = [("nte", "send", "Maintenance Started", "",
              (lambda m, _f, _i: _media_urls(m) == {video}) if expect_video else lower_media)]
    steps += [
        ("nte", "send", "Scheduled Maintenance End", "",
         lambda m, _f, _i: not _media_urls(m)),
        ("nte", "edit", "Servers Live", "Scheduled Maintenance End",
         (lambda m, _f, _i: _media_urls(m) == {video}) if expect_video else lower_media),
    ]
    return steps


async def run_endfield(boundary, fetcher, post, completion, video, lower, expect_video):
    with stage(f"endfield-run-video={expect_video}"):
        await _run_endfield(boundary, fetcher, post, completion, video, lower, expect_video)


async def _run_endfield(boundary, fetcher, post, completion, video, lower, expect_video):
    games = load_games()
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "endfield",
                              "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD": ROUTES["endfield"]})
    probe = maintenance.resolve_version_plans(games["endfield"], {}, [post], {}, {}, post.published_ts + 3600)
    ver_key = next((k for k, p in probe.items() if p.get("maint_start_ts")), None)
    require(ver_key and ver_key.startswith("name:") and probe[ver_key].get("preinstall_observed"), "ef-ver-key")
    start = int(probe[ver_key]["maint_start_ts"])
    end = start + 21600
    require(int(probe[ver_key].get("maint_end_ts") or 0) == end, "ef-window-6h-run")
    with tempfile.TemporaryDirectory(prefix="endfield-milestones-") as tmp:
        path = Path(tmp) / "state.json"

        async def step(clock, items):
            ctx = Ctx(settings=settings, games=[games["endfield"]], state=State.load(path),
                      fetcher=fetcher, webhook=boundary, x=None, code_sources=None, now=clock,
                      overrides=load_overrides(), versions={"endfield": {}},
                      items={"endfield": list(items)})
            await maintenance.run(ctx)
            require(not ctx.errors and not ctx.warnings and not boundary.held, "ef-step-clean")
            ctx.state.save()
            return ctx

        observe = max(post.published_ts + 60, start - 36 * 3600)
        require(observe < start, "ef-observe-before-start")
        await step(observe - 60, [])
        await step(observe, [post])          # Pre-Load Started (lower tier art)
        await step(observe + 60, [post])
        ctx = await step(start + 60, [post])  # Maintenance Started (lower tier art)
        if expect_video:
            # The reviewed archive clip was recorded just after maintenance
            # started: the late-media window upgrades the card in place to it.
            ctx = await step(start + 1500, [post])
        await step(end + 60, [post])          # silent scheduled-end card
        ctx = await step(end + 1260, [post, completion])  # promotion edit in place
        record = ctx.state.maintenance_record("endfield")["versions"][ver_key]
        require(record["scheduled_end_fallback"]["status"] == "confirmed", "ef-promoted")
        require(record["live"]["status"] == "posted", "ef-live-posted")
        if expect_video:
            require((record.get("launch_media") or {}).get("video") == video, "ef-launch-video")
            require(record["live"]["media_tier"] == 1 and record["live"]["media_url"] == video, "ef-live-media-tier1")
        else:
            require(not (record.get("launch_media") or {}).get("video"), "ef-no-video-in-fallback")
            require(record["live"]["media_url"] in lower and record["live"]["media_tier"] in (2, 4), "ef-live-lower-tier")
    require(boundary.attempts == len(script_endfield(video, lower, expect_video)) and not boundary.held, "ef-script-complete")


async def run_nte(boundary, fetcher, post, video, images, expect_video, *, x=None, evidence=()):
    with stage(f"nte-run-video={expect_video}"):
        await _run_nte(boundary, fetcher, post, video, images, expect_video, x=x, evidence=evidence)


async def _run_nte(boundary, fetcher, post, video, images, expect_video, *, x=None, evidence=()):
    games = load_games()
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": ROUTES["nte"]})
    extract = schedule.extract(games["nte"], post)
    require(extract is not None and extract.kind == "maintenance" and extract.version == VERSIONS["nte"])
    start = int(extract.fields["maint_start_ts"])
    end = int(extract.fields["maint_end_ts"])
    require(0 < end - start <= 24 * 3600, "nte-window")
    with tempfile.TemporaryDirectory(prefix="nte-milestones-") as tmp:
        path = Path(tmp) / "state.json"

        async def step(clock, items=(), discover=False):
            ctx = Ctx(settings=settings, games=[games["nte"]], state=State.load(path),
                      fetcher=fetcher, webhook=boundary, x=x, code_sources=None, now=clock,
                      overrides=load_overrides(), versions={"nte": {}}, items={"nte": list(items)})
            if discover:
                if x is not None:
                    await runner.gather_nte_completion(ctx)
                else:
                    ctx.nte_completion_items = list(evidence)
            await maintenance.run(ctx)
            require(not ctx.errors and not ctx.warnings and not boundary.held)
            ctx.state.save()
            return ctx

        await step(start - 2 * 86400)
        await step(start - 3600, [post])
        ctx = await step(start + 60, [post])   # Maintenance Started (reviewed video / fallback image)
        await step(end + 60, [post])           # silent scheduled-end card
        # Official completion evidence promotes the same card in place, never a
        # second post, and it must carry the same real media.
        ctx = await step(start + 12 * 3600, [post], discover=True)
        record = ctx.state.maintenance_record("nte")["versions"][VERSIONS["nte"]]
        require(record["scheduled_end_fallback"]["status"] == "confirmed", "nte-promoted")
        require(record["live"]["status"] == "posted", "nte-live-posted")
        if expect_video:
            require((record.get("launch_media") or {}).get("video") == video, "nte-launch-video")
            require(record["live"]["media_tier"] == 1 and record["live"]["media_url"] == video, "nte-live-media-tier1")
        else:
            require(not (record.get("launch_media") or {}).get("video"), "nte-no-video-in-fallback")
            require(record["live"]["media_url"] in images and record["live"]["media_tier"] == 4, "nte-live-lower-tier")
    require(boundary.attempts == len(script_nte(video, images, expect_video)) and not boundary.held, "nte-script-complete")


async def sources(session):
    fetcher = Fetcher(session)
    games = load_games()
    overrides = load_overrides()
    with stage("publishers-snapshot"):
        end_rows, nte_rows = await asyncio.gather(endfield.snapshot(fetcher, games["endfield"]),
                                                  nte_candidate.snapshot(fetcher))
    require(isinstance(end_rows, list) and isinstance(nte_rows, list), "snapshot-rows-list")
    ends = {r["id"]: r for r in end_rows}
    ntes = {r["id"]: r for r in nte_rows}
    with stage("notice-rows"):
        require(END_NOTICE_ID in ends and NTE_NOTICE_ID in ntes, "notice-ids-in-listing")
        completion_row = next((r for r in end_rows if END_NAME in str(r.get("title") or "")
                               and "Completion" in str(r.get("title") or "")), None)
        if completion_row is None:
            newest = " | ".join(f'{r.get("id")}:{str(r.get("title") or "")[:40]}'
                                for r in end_rows[-8:] if isinstance(r, dict))
            relevant = " | ".join(f'{r.get("id")}:{str(r.get("title") or "")[:40]}'
                                  for r in end_rows if isinstance(r, dict)
                                  and re.search(r"complet|maintenance", str(r.get("title") or ""), re.I))
            print(f"::error::milestones-rows total={len(end_rows)} newest={newest[:400]} "
                  f"match={relevant[:500]}".replace("\n", " "), file=sys.stderr, flush=True)
        require(completion_row is not None, "ef-completion-row-in-listing")
    with stage("articles"):
        end_raw, end_completion_raw, nte_raw = await asyncio.gather(
            endfield.news_article(fetcher, games["endfield"], ends[END_NOTICE_ID]),
            endfield.news_article(fetcher, games["endfield"], completion_row),
            nte_candidate.news_article(fetcher, games["nte"], ntes[NTE_NOTICE_ID]))
    require(all((end_raw, end_completion_raw, nte_raw)), "articles-fetched")
    end_post = new_schedule._normalize(end_raw)
    end_completion = new_schedule._normalize(end_completion_raw)
    nte_post = new_schedule._normalize(
        nte_raw, int(datetime.fromisoformat(str(ntes[NTE_NOTICE_ID]["date"])).replace(tzinfo=timezone.utc).timestamp()))
    require(end_post is not None and end_completion is not None and nte_post is not None, "normalized-posts")

    # The launch plan and the completion evidence must resolve exactly.
    with stage("planner-plans"):
        probe = maintenance.resolve_version_plans(games["endfield"], {}, [end_post], {}, {},
                                                  end_post.published_ts + 6 * 86400)
        plan = next((p for p in probe.values() if p.get("maint_start_ts")), None)
        require(plan is not None and plan.get("preinstall_observed") and plan.get("maint_provenance") == "official", "ef-plan-official")
        start_end = int(plan["maint_start_ts"])
        require(int(plan.get("maint_end_ts") or 0) == start_end + 21600, "ef-window-6h")
        plans = maintenance.resolve_version_plans(games["endfield"], {}, [end_post, end_completion],
                                                  {}, {}, start_end + 21600 + 1260)
        require(next(iter(plans.values())).get("live_ts"), "ef-live-evidence")
        extract = schedule.extract(games["nte"], nte_post)
        require(extract is not None and extract.kind == "maintenance" and extract.version == VERSIONS["nte"]
                and 0 < int(extract.fields["maint_end_ts"]) - int(extract.fields["maint_start_ts"]) <= 24 * 3600, "nte-extract")
    start_nte = int(extract.fields["maint_start_ts"])
    end_clock = start_end + 21600 + 1260       # Endfield promotion clock
    nte_clock = start_nte + 12 * 3600          # NTE promotion clock

    # Real media, verified against the live CDNs at the simulated promotion clocks.
    video_end = str(((overrides.get("endfield") or {}).get("_reviewed_launch_media") or {})
                    .get(END_NAME, {}).get("launch_video") or "")
    video_nte = str((overrides.get("nte") or {}).get(VERSIONS["nte"], {}).get("launch_video") or "")
    require(video_end.startswith("https://") and video_nte.startswith("https://"), "reviewed-video-urls")
    with stage("video-verify"):
        require(await _verify_launch_video(fetcher, video_end, end_clock), "video-end-verify")
        require(await _verify_launch_video(fetcher, video_nte, nte_clock), "video-nte-verify")

    banner = ""
    try:
        art = await launcher.gryphline_version_art(fetcher, end_clock)
        candidate = (art or {}).get(END_NAME) or {}
        if (isinstance(candidate, dict) and candidate.get("artwork")
                and await _verify_launch_artwork(fetcher, str(candidate["artwork"]), end_clock)):
            banner = str(candidate["artwork"])
    except Exception:  # noqa: BLE001 — the optional banner read must not stop the rehearsal
        banner = ""

    with stage("notice-images"):
        end_images = {u for u in (end_post.images or []) if isinstance(u, str) and u.startswith("https://")
                      and await _verify_launch_artwork(fetcher, u, end_clock)}
        nte_images = {u for u in (nte_post.images or []) if isinstance(u, str) and u.startswith("https://")
                      and await _verify_launch_artwork(fetcher, u, nte_clock)}
        require(end_images and nte_images, "notice-images-verify")
    lower_end = end_images | ({banner} if banner else set())

    # The official NTE completion detail must still verify and bind to the
    # launch's publisher-local day through the strict detail gate.
    x = XClient(fetcher, load_settings({}))
    promotion_clock = nte_clock
    with stage("completion-detail"):
        x._timelines["NTE_GL"] = [{"id": NTE_COMPLETION_ID, "ts": start_nte + 11 * 3600, "text": "maintenance"}]
        evidence_items = await x.official_code_items(
            games["nte"], lambda text: bool(re.search(r"\bmaintenance\b", text, re.I)),
            promotion_clock - 72 * 3600)
        require(len(evidence_items) == 1, "x-completion-detail")
        expected_day = datetime.fromtimestamp(start_nte + 8 * 3600, timezone.utc).date().isoformat()
        identity = nte_maintenance.completion_identity(evidence_items[0], promotion_clock)
        require(identity is not None and identity[0] == expected_day and identity[2] == "complete", "nte-completion-identity")

    print("::notice title=Milestone media preflight::Endfield launch+completion notices, both reviewed "
          "videos, notice images and the official NTE completion detail verified live", flush=True)
    return (end_post, end_completion, nte_post, evidence_items, x,
            video_end, video_nte, lower_end, nte_images)


async def _exercise_all(data, boundary_factory, fetcher_a, fetcher_b):
    end_post, end_completion, nte_post, _evidence, x, video_end, video_nte, lower_end, nte_images = data
    await run_endfield(boundary_factory(script_endfield(video_end, lower_end, True)), fetcher_a,
                       end_post, end_completion, video_end, lower_end, True)
    await run_endfield(boundary_factory(script_endfield(video_end, lower_end, False)), fetcher_b,
                       end_post, end_completion, video_end, lower_end, False)
    await run_nte(boundary_factory(script_nte(video_nte, nte_images, True)), fetcher_a,
                  nte_post, video_nte, nte_images, True, x=x)
    await run_nte(boundary_factory(script_nte(video_nte, nte_images, False)), fetcher_b,
                  nte_post, video_nte, nte_images, False, x=x)


async def main(preview):
    if not preview:
        require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        data = await sources(session)
        count = 0

        async def fake(_game, _payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))

        async def fake_edit(_game, message_id, _payload):
            return SendResult(True, 204, message_id=message_id)

        await _exercise_all(data, lambda script: Boundary(fake, fake_edit, script),
                            Fetcher(session),
                            DeadVideoFetcher(session, {data[5], data[6]}))
        print("::notice title=Milestone media preflight::ten scripted cards and five in-place edits "
              "verified across both media scenarios; replay none; no Discord", flush=True)
        if preview:
            return
        hooks = await verify_routes(session)

        async def send(game, payload):
            await asyncio.sleep(1.25)
            async with session.post(hooks[game], params={"with_components": "true", "wait": "true"},
                                    json=payload, allow_redirects=False,
                                    timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)

        async def edit(game, message_id, payload):
            await asyncio.sleep(1.25)
            async with session.patch(f"{hooks[game]}/messages/{message_id}", json=payload,
                                     allow_redirects=False,
                                     timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status not in (200, 204):
                    return SendResult(False, response.status, ambiguous=True)
                return SendResult(True, response.status, message_id=message_id)

        await _exercise_all(data, lambda script: Boundary(send, edit, script),
                            Fetcher(session),
                            DeadVideoFetcher(session, {data[5], data[6]}))
        print("::notice title=Milestone media dedicated delivery::ten silent TEST cards and five "
              "in-place TEST edits confirmed across both media scenarios; simulated clocks; replay none", flush=True)


async def _guarded(coro):
    try:
        await coro
    except Exception as exc:  # noqa: BLE001 - annotate even outside any stage
        print(f"::error::milestones-fatal stage={_STAGE} {type(exc).__name__}: "
              f"{str(exc)[:300]}", file=sys.stderr, flush=True)
        raise


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(_guarded(main(True)))
    elif sys.argv[1:] == ["--check-route"]:
        require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await verify_routes(session)
            print("::notice title=Dedicated routes::NTE and Endfield routes verified distinct")
        asyncio.run(_guarded(check()))
    elif not sys.argv[1:]:
        asyncio.run(_guarded(main(False)))
    else:
        raise SystemExit("usage: new_games_milestones_dedicated.py [--preview|--check-route]")
