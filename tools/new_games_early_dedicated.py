"""One-shot early-version NTE and Endfield source-backed planner rehearsal.

Uses official notice readers and the real maintenance planner. All clocks are
simulated; no historical server reopening or exact Endfield preload start is
inferred. The live profile requires a permanent main-only one-shot claim.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from datetime import date, datetime, time, timezone
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, schedule  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import endfield, new_schedule, nte_candidate  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools.new_games_history_dedicated import ROUTES, verify_routes  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402
from tools.zzz_older_source_delivery import HistoricalFetcher, ts  # noqa: E402

PROFILE = "new-games-early-dedicated"
NOTE = "🧪 HISTORICAL TEST — official notice; simulated clock/observation and isolated state"
END_CASES = (("8904", "Sketches of Lost Heirlooms", "1.3", ts("2026-06-04T22:00:00")),
             ("5201", "Homecoming", "1.4", ts("2026-07-15T22:00:00")))
NTE_CASES = (("262479", "1.1", ts("2026-06-02T22:00:00")),
             ("263029", "1.2", ts("2026-07-07T22:00:00")),
             ("263605", "1.3", ts("2026-08-18T22:00:00")),
             ("264409", "1.4", ts("2026-09-29T22:00:00")),
             ("264948", "1.5", ts("2026-11-10T22:00:00")))
EXPECTED = [("endfield", version, kind) for _, _, version, _ in END_CASES
            for kind in ("Pre-Load Started", "Maintenance Started", "Scheduled Maintenance End")] + [
               ("nte", version, stage) for _, version, _ in NTE_CASES
               for stage in ("Phase 1: Maintenance Started", "Scheduled Maintenance End")]


def require(ok):
    if not ok:
        raise ValueError("early new-games dedicated rehearsal held")


class Boundary:
    def __init__(self, request):
        self.request, self.attempts, self.ids, self.held = request, 0, set(), False

    async def send(self, route, payload, **_kwargs):
        if self.held or self.attempts >= len(EXPECTED):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        game, version, stage = EXPECTED[self.attempts]
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        flat = json.dumps(marked, ensure_ascii=False)
        short = "AKE" if game == "endfield" else "NTE"
        if (route != ROUTES[game] or validate_payload(marked) or NOTE not in flat
                or f"[{short} - {version}] {stage}" not in flat or "Servers Live" in flat
                or (game == "endfield" and stage == "Pre-Load Started"
                    and "Observed available in official notice" not in flat)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request(game, marked)
        except Exception:  # noqa: BLE001 - transport exception may contain a secret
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
    end_rows, nte_rows = await asyncio.gather(endfield.snapshot(fetcher, games["endfield"]),
                                               nte_candidate.snapshot(fetcher))
    require(isinstance(end_rows, list) and isinstance(nte_rows, list))
    ends = {r["id"]: r for r in end_rows}
    ntes = {r["id"]: r for r in nte_rows}
    require(all(cid in ends for cid, _, _, _ in END_CASES) and all(cid in ntes for cid, _, _ in NTE_CASES))
    raw_end = await asyncio.gather(*(endfield.news_article(fetcher, games["endfield"], ends[cid])
                                     for cid, _, _, _ in END_CASES))
    raw_nte = await asyncio.gather(*(nte_candidate.news_article(fetcher, games["nte"], ntes[cid])
                                     for cid, _, _ in NTE_CASES))
    require(all(raw_end) and all(raw_nte))
    posts_end = [new_schedule._normalize(p) for p in raw_end]
    posts_nte = [new_schedule._normalize(p, int(datetime.combine(date.fromisoformat(ntes[cid]["date"]),
                   time.min, timezone.utc).timestamp())) for p, (cid, _, _) in zip(raw_nte, NTE_CASES, strict=True)]
    require(all(posts_end) and all(posts_nte))
    for post, (_, name, _, start) in zip(posts_end, END_CASES, strict=True):
        plans = maintenance.resolve_version_plans(games["endfield"], {}, [post], {}, {}, start - 3600)
        plan = plans.get("name:" + name) or {}
        require(plan.get("maint_start_ts") == start and plan.get("maint_end_ts") == start + 21600
                and plan.get("preinstall_observed") and plan.get("live_ts") is None
                and post.published_ts < start - 3600)
    for post, (_, version, start) in zip(posts_nte, NTE_CASES, strict=True):
        extract = schedule.extract(games["nte"], post)
        require(extract is not None and extract.kind == "maintenance" and extract.version == version
                and extract.fields.get("maint_start_ts") == start
                and extract.fields.get("maint_end_ts") == start + 18000)
    print("::notice title=Early publisher preflight::two Endfield and five NTE official notices verified", flush=True)
    return posts_end, posts_nte


async def exercise(posts_end, posts_nte, boundary, *, fetcher=None):
    games = load_games()
    # The existing one-shot delivery remains deterministic and deliberately
    # uses no current media for historical clocks. Read-only research may pass
    # a live fetcher to investigate source-backed fallback behavior separately.
    fetcher = fetcher if fetcher is not None else HistoricalFetcher(set())
    for gamekey, posts, cases in (("endfield", posts_end, END_CASES), ("nte", posts_nte, NTE_CASES)):
        settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": gamekey,
                                  f"DISCORD_WEBHOOK_MAINTENANCE_{gamekey.upper()}": ROUTES[gamekey]})
        for post, case in zip(posts, cases, strict=True):
            start = case[-1]
            observe = max(post.published_ts + 60, start - 36 * 3600) if gamekey == "endfield" else start - 3600
            require(observe < start)
            with tempfile.TemporaryDirectory(prefix="early-new-games-") as tmp:
                path = Path(tmp) / "state.json"
                async def step(clock, items, path=path, gamekey=gamekey, settings=settings):
                    ctx = Ctx(settings=settings, games=[games[gamekey]], state=State.load(path), fetcher=fetcher,
                              webhook=boundary, x=None, code_sources=None, now=clock, overrides={},
                              versions={gamekey: {}}, items={gamekey: list(items)})
                    await maintenance.run(ctx)
                    require(not ctx.errors and not ctx.warnings and not boundary.held)
                    ctx.state.save()
                before = boundary.attempts
                await step(observe - 60, [])
                await step(observe, [post])
                if gamekey == "endfield":
                    require(boundary.attempts == before + 1)
                else:
                    require(boundary.attempts == before)
                await step(observe + 60, [post])
                await step(start + 60, [post])
                expected = before + (2 if gamekey == "endfield" else 1)
                require(boundary.attempts == expected)
                await step(start + 120, [post])
                # After the official window passes with no completion evidence,
                # exactly one explicitly unconfirmed scheduled-end card follows
                # (now for both games; a scheduled end never claims reopening).
                expected += 1
                await step(start + 21660, [post])
                require(boundary.attempts == expected)
    require(boundary.attempts == len(EXPECTED) and not boundary.held)


async def main(preview):
    if not preview:
        require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        end, nte = await sources(session)
        count = 0
        async def fake(_game, _payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))
        await exercise(end, nte, Boundary(fake))
        print("::notice title=Early planner preflight::nine fake posts, replay none; no Discord", flush=True)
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
        await exercise(end, nte, Boundary(send))
        print("::notice title=Early dedicated delivery::nine silent TEST posts confirmed; replay none; "
              "simulated clock/state; no servers-live claim", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await verify_routes(session)
            print("::notice title=Early dedicated routes::NTE and Endfield routes verified distinct")
        asyncio.run(check())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: new_games_early_dedicated.py [--preview|--check-route]")
