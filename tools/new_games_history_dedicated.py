"""Source-backed Endfield historical milestones and NTE completion rehearsal.

Each output is an explicitly simulated-clock test through the production planner,
with isolated state, official publisher details fetched afresh, and no inference
of reopening from a scheduled end. Requires a fresh permanent main-only claim.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, nte_maintenance, runner  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import endfield, new_schedule, nte_candidate  # noqa: E402
from gamexpress.sources.twitter import XClient  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import dedicated_routes_probe as routes  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402
from tools.zzz_older_source_delivery import HistoricalFetcher, ts  # noqa: E402

PROFILE = "new-games-history-dedicated"
NOTE = "🧪 HISTORICAL TEST — official sources; simulated observation/clock and isolated state"
ROUTES = {"endfield": "https://discord.com/api/webhooks/333333333333333331/test",
          "nte": "https://discord.com/api/webhooks/333333333333333332/test"}
END_CASES = (
    ("5209", "Dreamscape of Wind and Snow", "1.5", ts("2026-09-01T22:00:00")),
    ("0744", "Sanctuary of Ink", "1.6", ts("2026-10-14T22:00:00")),
    ("3835", "Meeting You in the World o'Shrooms", "1.7", ts("2026-11-24T22:00:00")),
)
NTE_START = ts("2026-09-08T22:00:00")
NTE_OBS = ts("2026-09-09T00:29:51")
NTE_ID = "2097482582846017857"
NTE_ROW = {"id": "263947", "title": "Server Maintenance Notice: 2026-09-09", "date": "2026-09-08",
           "url": "https://nte.perfectworld.com/en/article/news/gamenews/20260908/263947.html"}
EXPECTED = [("endfield", ver, stage) for _, _, ver, _ in END_CASES
            for stage in ("Pre-Load Started", "Maintenance Started")] + [
               ("nte", "", "Maintenance Started"),
               ("nte", "", "Servers Live")]


def require(ok):
    if not ok:
        raise ValueError("new games historical dedicated rehearsal held")


class Boundary:
    def __init__(self, request):
        self.request, self.attempts, self.ids, self.held = request, 0, set(), False

    async def send(self, route, payload, **_kwargs):
        if self.held or self.attempts >= len(EXPECTED):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        game, identity, stage = EXPECTED[self.attempts]
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        flat = json.dumps(marked, ensure_ascii=False)
        tag = "AKE" if game == "endfield" else "NTE"
        if (route != ROUTES[game] or validate_payload(marked) or NOTE not in flat
                or (f"[{tag} - {identity}] {stage}" if identity else f"[{tag}] {stage}") not in flat
                or (game == "endfield" and "Servers Live" in flat)
                or (game == "endfield" and stage == "Pre-Load Started"
                    and "Observed available in official notice" not in flat)
                or (game == "nte" and stage == "Servers Live" and "exact reopening time is not established" not in flat)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request(game, marked)
        except Exception:  # noqa: BLE001 - no credential-bearing exception output
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or not isinstance(result.message_id, str)
                or not result.message_id.isdecimal() or result.message_id in self.ids):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.ids.add(result.message_id)
        return result

    async def edit(self, *_args, **_kwargs):
        self.held = True
        return SendResult(False, 0, ambiguous=True)


async def sources(session):
    fetcher = Fetcher(session)
    games = load_games()
    rows = await endfield.snapshot(fetcher, games["endfield"])
    require(isinstance(rows, list))
    by_id = {row["id"]: row for row in rows}
    require(all(cid in by_id for cid, _, _, _ in END_CASES))
    raw = await asyncio.gather(*(endfield.news_article(fetcher, games["endfield"], by_id[cid])
                                 for cid, _, _, _ in END_CASES))
    require(all(raw))
    posts = [new_schedule._normalize(item) for item in raw]
    require(all(posts))
    for post, (_, name, _, start) in zip(posts, END_CASES, strict=True):
        plans = maintenance.resolve_version_plans(games["endfield"], {}, [post], {}, {}, start - 3600)
        plan = plans.get("name:" + name) or {}
        require(plan.get("maint_start_ts") == start and plan.get("maint_end_ts") == start + 21600
                and plan.get("preinstall_observed") and plan.get("live_ts") is None
                and post.published_ts < start - 3600)
    nte_raw = await nte_candidate.news_article(fetcher, games["nte"], NTE_ROW)
    post = new_schedule._normalize(nte_raw, ts("2026-09-08T00:00:00")) if nte_raw else None
    require(post is not None)
    ledger = {}
    nte_maintenance.observe(ledger, [post], NTE_START - 3600)
    event = ledger["nte_events"].get("2026-09-09") or {}
    require(event.get("start_ts") == NTE_START and event.get("end_ts") == NTE_START + 18000 and not event.get("hold"))
    x = XClient(fetcher, load_settings({}))
    x._timelines["NTE_GL"] = [{"id": NTE_ID, "ts": NTE_OBS, "text": "maintenance"}]
    evidence = await x.official_code_items(games["nte"], lambda text: "maintenance" in text.lower(), NTE_OBS - 86400)
    require(len(evidence) == 1 and nte_maintenance.completion_identity(evidence[0], NTE_OBS + 120)
            == ("2026-09-09", NTE_OBS, "complete"))
    print("::notice title=Historical source preflight::three Endfield notices and NTE September notice and "
          "official completion detail verified; timestamps and observations simulated", flush=True)
    return posts, post, x, fetcher


async def exercise(posts, nte_post, x, nte_fetcher, boundary):
    games = load_games()
    # No current launcher endpoint is substituted for historical information.
    no_media = HistoricalFetcher(set())
    for post, (_, _name, _, start) in zip(posts, END_CASES, strict=True):
        observe = max(post.published_ts + 60, start - 36 * 3600)
        require(observe < start)
        settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "endfield",
                                  "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD": ROUTES["endfield"]})
        with tempfile.TemporaryDirectory(prefix="endfield-history-") as tmp:
            path = Path(tmp) / "state.json"
            async def step(clock, items, path=path, settings=settings):
                ctx = Ctx(settings=settings, games=[games["endfield"]], state=State.load(path), fetcher=no_media,
                          webhook=boundary, x=None, code_sources=None, now=clock, overrides={},
                          versions={"endfield": {}}, items={"endfield": list(items)})
                await maintenance.run(ctx)
                require(not ctx.errors and not ctx.warnings and not boundary.held)
                ctx.state.save()
            before = boundary.attempts
            await step(observe - 60, [])
            await step(observe, [post])
            require(boundary.attempts == before + 1)
            await step(observe + 60, [post])
            await step(start + 60, [post])
            require(boundary.attempts == before + 2)
            await step(start + 120, [post])
            # The official window closes with no completion evidence: nothing
            # posts — the Maintenance Started card already carries the scheduled
            # end time (operator-directed: no Scheduled Maintenance End card).
            await step(start + 21660, [post])
            require(boundary.attempts == before + 2)
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": ROUTES["nte"]})
    with tempfile.TemporaryDirectory(prefix="nte-history-") as tmp:
        path = Path(tmp) / "state.json"
        async def step(clock, items=(), discover=False):
            ctx = Ctx(settings=settings, games=[games["nte"]], state=State.load(path), fetcher=nte_fetcher,
                      webhook=boundary, x=x, code_sources=None, now=clock, overrides={}, versions={"nte": {}},
                      items={"nte": list(items)})
            if discover:
                await runner.gather_nte_completion(ctx)
            await maintenance.run(ctx)
            require(not ctx.errors and not ctx.warnings and not boundary.held)
            ctx.state.save()
        before = boundary.attempts
        await step(NTE_START - 2 * 86400)
        await step(NTE_START - 3600, [nte_post])
        await step(NTE_START + 60, [nte_post])
        require(boundary.attempts == before + 1)
        await step(NTE_START + 120)
        await step(NTE_OBS + 120, discover=True)
        require(boundary.attempts == before + 2)
        await step(NTE_OBS + 180, discover=True)
        require(boundary.attempts == len(EXPECTED) and not boundary.held)


async def verify_routes(session):
    bot = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    require(bool(bot))
    hooks = {}
    channel_ids = set()
    for game in ("endfield", "nte"):
        news = os.environ.get(f"DISCORD_WEBHOOK_NEWS_{game.upper()}", "").strip()
        hook = os.environ.get(f"DISCORD_WEBHOOK_MAINTENANCE_{game.upper()}", "").strip()
        require(routes.WEBHOOK.fullmatch(news) and routes.WEBHOOK.fullmatch(hook))
        a, b = await asyncio.gather(routes.read_json(session, news), routes.read_json(session, hook))
        channel = a.get("channel_id") if isinstance(a, dict) else None
        require(isinstance(channel, str) and channel.isdecimal() and isinstance(b, dict) and b.get("channel_id") == channel)
        detail = await routes.read_json(session, f"https://discord.com/api/v10/channels/{channel}",
                                        headers={"Authorization": f"Bot {bot}"})
        name = "endfield-news" if game == "endfield" else "neverness-news"
        require(isinstance(detail, dict) and detail.get("name") in {name, "🚧┊" + name} and channel not in channel_ids)
        channel_ids.add(channel)
        hooks[game] = hook
    return hooks


async def main(preview):
    if not preview:
        require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        posts, nte_post, x, fetcher = await sources(session)
        count = 0
        async def fake(_game, _payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))
        await exercise(posts, nte_post, x, fetcher, Boundary(fake))
        print("::notice title=Historical planner preview::eight fake posts; replay none; no Discord", flush=True)
        if preview:
            return
        hooks = await verify_routes(session)
        async def send(game, payload):
            await asyncio.sleep(1.25)
            async with session.post(hooks[game], params={"with_components": "true", "wait": "true"}, json=payload,
                                    allow_redirects=False, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)
        await exercise(posts, nte_post, x, fetcher, Boundary(send))
        print("::notice title=Historical dedicated delivery::eight silent TEST posts confirmed; replay none; "
              "Endfield preload observations simulated and no Endfield reopening asserted", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await verify_routes(session)
            print("::notice title=Dedicated routes::NTE and Endfield routes verified distinct")
        asyncio.run(check())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: new_games_history_dedicated.py [--preview|--check-route]")
