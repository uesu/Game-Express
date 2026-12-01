"""One-shot ZZZ 3.4 program and mirror: real sources, simulated clocks/state.

This is a labelled TEST, not a live announcement. Fixed official records are
revalidated; unknown four-star lineups remain TBA. The independent permanent
claim, route checks and two-post cap are mandatory for real transport.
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
from gamexpress import schedule  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources.twitter import XClient  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import zzz_schedule_history_dedicated as trial  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402
from tools.zzz_latest_dedicated_delivery import CASES, official_notice  # noqa: E402

PROFILE = "zzz34-program-dedicated"
PROGRAM = "2122177844079988868"
PHASES = (("2123731372984672333", ["Sunbringer", "Robin"]),
          ("2123731906000994630", ["Kafka", "Alice"]))
CASE = CASES[1]


class Boundary(trial.Boundary):
    async def call(self, method, route, payload, mid=None):
        if ((method == "POST" and len(self.sends) >= 2)
                or (method == "PATCH" and len(self.edits) >= 2)
                or "Version 3.4 Special Program" not in json.dumps(payload, ensure_ascii=False)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        return await super().call(method, route, payload, mid)


async def sources(session):
    fetcher = Fetcher(session)
    game = load_games()["zzz"]
    client = XClient(fetcher, load_settings({}))
    rows = await asyncio.gather(*(client.tweet(tid, "ZZZ_EN") for tid in (PROGRAM, *(p[0] for p in PHASES))))
    items = []
    for tid, row in zip((PROGRAM, *(p[0] for p in PHASES)), rows, strict=True):
        trial.require(isinstance(row, dict) and str(row.get("author") or "").lower() == "zzz_en"
                      and type(row.get("ts")) is int and bool(row.get("text")))
        items.append(Item("x", "zzz", tid, "https://x.com/ZZZ_EN/status/" + tid, "", row["text"], row["ts"],
                          images=row.get("photos") or [], links=row.get("links") or []))
    program, *banners = items
    extract = schedule.extract(game, program)
    trial.require(extract is not None and extract.kind == "program" and extract.version == "3.4"
                  and extract.fields.get("program_ts") and bool(program.images))
    for item, (_, expected) in zip(banners, PHASES, strict=True):
        extracted = schedule.extract(game, item)
        trial.require(extracted is not None and extracted.kind == "banner" and extracted.version == "3.4"
                      and extracted.fields.get("banner_five") == expected)
    notice = await official_notice(fetcher, game, CASE)
    return program, banners, notice


async def exercise(program, banners, notice, boundary):
    game = load_games()["zzz"]
    settings = load_settings({"ONLY": "schedule", "DISCORD_WEBHOOK_SCHEDULE": trial.PRIMARY,
                              "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ZZZ": trial.MIRROR,
                              "COUNTDOWN_ESTIMATES": "0", "PROGRAM_MEDIA": "0", "BANNER_FEED": "0",
                              "BANNER_SEARCH": "0", "BANNER_CALENDAR": "0", "GACHA_WIKI": "0"})
    air = schedule.extract(game, program).fields["program_ts"]
    before = max(program.published_ts + 1, air - 3600)
    after = max(notice.published_ts, *(x.published_ts for x in banners), air) + 60
    trial.require(before < air and after < trial.ts(CASE["start"]))
    with tempfile.TemporaryDirectory(prefix="zzz34-program-") as tmp:
        path = Path(tmp) / "state.json"
        state = State.load(path)
        state.mark_bootstrapped("schedule", "zzz")
        state.save()

        async def step(clock, items):
            ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=None, webhook=boundary,
                      x=None, code_sources=None, overrides={}, now=clock, versions={"zzz": {}},
                      items={"zzz": items}, reachable={"zzz": True})
            await schedule.run(ctx)
            trial.require(not ctx.errors and not ctx.warnings and not boundary.held)
            ctx.state.save()
            return ctx

        first = await step(before, [program])
        entry = first.state.schedule_records("zzz").get("3.4") or {}
        ids = {entry.get("message_id"), entry.get("mirror_message_id")}
        trial.require(len(boundary.sends) == 2 and len(boundary.edits) == 0 and len(ids) == 2 and None not in ids)
        await step(before + 1, [program])
        trial.require(len(boundary.sends) == 2 and not boundary.edits)
        updated = await step(after, [notice, *banners])
        record = updated.state.schedule_records("zzz").get("3.4") or {}
        data, prov = record.get("data") or {}, record.get("prov") or {}
        trial.require(len(boundary.sends) == 2 and len(boundary.edits) == 2
                      and {r[2] for r in boundary.edits} == ids
                      and data.get("program_ts") == air and data.get("source_url") == program.url
                      and data.get("maint_start_ts") == trial.ts(CASE["start"])
                      and data.get("maint_end_ts") == trial.ts(CASE["start"]) + 5 * 3600
                      and (data.get("banners") or {}).get("phase1") == PHASES[0][1]
                      and (data.get("banners") or {}).get("phase2") == PHASES[1][1]
                      and prov.get("b_phase1_id") == PHASES[0][0] and prov.get("b_phase2_id") == PHASES[1][0])
        await step(after + 60, [notice, *banners])
        trial.require(len(boundary.sends) == 2 and len(boundary.edits) == 2 and not boundary.held)
    print("::notice title=ZZZ 3.4 program rehearsal::two posts, two in-place edits, replay no posts; "
          "official current sources, simulated clock/state; 4-star information TBA", flush=True)


async def main(preview):
    if not preview:
        trial.require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        program, banners, notice = await sources(session)
        count = 0
        async def fake(method, _route, _payload, mid):
            nonlocal count
            if method == "POST":
                count += 1
                mid = str(count)
            return SendResult(True, 200, message_id=mid)
        await exercise(program, banners, notice, Boundary(fake))
        if preview:
            return
        hooks = await trial.verify_routes(session)
        async def send(method, route, payload, mid):
            await asyncio.sleep(1.25)
            hook = hooks[route]
            url = hook if method == "POST" else hook + "/messages/" + mid
            async with session.request(method, url, params={"with_components": "true", "wait": "true"}, json=payload,
                                       allow_redirects=False, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)
        await exercise(program, banners, notice, Boundary(send))


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        trial.require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await trial.verify_routes(session)
            print("::notice title=ZZZ 3.4 routes::primary and ZZZ mirror verified distinct")
        asyncio.run(check())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: zzz34_program_dedicated.py [--preview|--check-route]")
