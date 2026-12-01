"""One-shot ZZZ historical schedules using current real banner sources.

All output is a labelled historical test with isolated state and simulated clocks;
current source responses are not proof of historical source availability.
Only versions with independently extracted official phases pass preflight.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import runner, schedule  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import zzz_schedule_history_dedicated as trial  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402

PROFILE = "zzz-banner-history-dedicated"
# Current 3.4 phase extraction lacked independent official corroboration in the
# research preview. Leave it out until the sources actually establish it.
VERSIONS = {"2.7", "2.8", "3.0", "3.1", "3.2", "3.3"}


class Boundary(trial.Boundary):
    async def call(self, method, route, payload, mid=None):
        if route != trial.PRIMARY:
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        return await super().call(method, route, payload, mid)


async def exercise(programs, notices, boundary, fetcher):
    game = load_games()["zzz"]
    settings = load_settings({"ONLY": "schedule", "DISCORD_WEBHOOK_SCHEDULE": trial.PRIMARY,
                              "COUNTDOWN_ESTIMATES": "0", "PROGRAM_MEDIA": "0"})
    trial.require(settings.banner_feed and settings.banner_search and settings.banner_calendar and settings.gacha_wiki)
    current = Ctx(settings=settings, games=[game], state=None, fetcher=fetcher, webhook=boundary,
                  x=None, code_sources=None, overrides={}, now=int(time.time()))
    await runner.gather_banners(current)
    for program, notice, case in zip(programs, notices, trial.CASES, strict=True):
        if case["version"] not in VERSIONS:
            continue
        extract = schedule.extract(game, program)
        trial.require(extract is not None and extract.version == case["version"] and extract.fields.get("program_ts"))
        air = extract.fields["program_ts"]
        before = max(program.published_ts + 1, air - 3600)
        after = max(notice.published_ts + 60, air + 60)
        trial.require(before < air and after < trial.ts(case["start"]))
        with tempfile.TemporaryDirectory(prefix="zzz-real-banner-history-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            state.mark_bootstrapped("schedule", "zzz")
            state.save()

            async def step(clock, items, path=path):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=fetcher,
                          webhook=boundary, x=None, code_sources=None, overrides={}, now=clock,
                          versions={"zzz": {}}, items={"zzz": items}, reachable={"zzz": True},
                          banners=current.banners)
                await schedule.run(ctx)
                if ctx.errors or ctx.warnings or boundary.held:
                    print("::notice title=ZZZ banner planner held::" + json.dumps({
                        "errors": ctx.errors, "warnings": ctx.warnings, "boundary_held": boundary.held}), flush=True)
                trial.require(not ctx.errors and not ctx.warnings and not boundary.held)
                ctx.state.save()
                return ctx

            sends, edits = len(boundary.sends), len(boundary.edits)
            first = await step(before, [program])
            print(f"::notice title=ZZZ banner preflight progress::{case['version']} first "
                  f"posts={len(boundary.sends) - sends} edits={len(boundary.edits) - edits}", flush=True)
            trial.require(len(boundary.sends) == sends + 1 and len(boundary.edits) == edits)
            entry = first.state.schedule_records("zzz").get(case["version"]) or {}
            mid = entry.get("message_id")
            trial.require(mid is not None)
            await step(before + 1, [program])
            print(f"::notice title=ZZZ banner preflight progress::{case['version']} replay "
                  f"posts={len(boundary.sends) - sends} edits={len(boundary.edits) - edits}", flush=True)
            trial.require(len(boundary.sends) == sends + 1 and len(boundary.edits) <= edits + 1)
            replay_edits = len(boundary.edits)
            updated = await step(after, [notice])
            print(f"::notice title=ZZZ banner preflight progress::{case['version']} update "
                  f"posts={len(boundary.sends) - sends} edits={len(boundary.edits) - edits}", flush=True)
            trial.require(len(boundary.sends) == sends + 1 and len(boundary.edits) == replay_edits + 1
                          and boundary.edits[-1][2] == mid)
            record = updated.state.schedule_records("zzz").get(case["version"]) or {}
            data, prov = record.get("data") or {}, record.get("prov") or {}
            print("::notice title=ZZZ banner preflight fields::" + json.dumps({
                "version": case["version"], "timing": bool(data.get("maint_start_ts")),
                "phase1": bool(data.get("banners", {}).get("phase1")),
                "phase2": bool(data.get("banners", {}).get("phase2")),
                "phase1_by": prov.get("b_phase1_by"), "phase2_by": prov.get("b_phase2_by"),
                "program_matches": data.get("program_ts") == air,
                "source_matches": data.get("source_url") == program.url}), flush=True)
            trial.require(data.get("maint_start_ts") and data.get("program_ts") == air
                          and data.get("source_url") == program.url
                          and data.get("banners", {}).get("phase1") and data.get("banners", {}).get("phase2")
                          and "official" in prov.get("b_phase1_by", [])
                          and "official" in prov.get("b_phase2_by", []))
            update_edits = len(boundary.edits)
            await step(after + 60, [notice])
            trial.require(len(boundary.sends) == sends + 1 and len(boundary.edits) == update_edits)
            print("::notice title=ZZZ historical official banner result::" + json.dumps({
                "version": case["version"], "banners": data["banners"],
                "official_phase1_id": prov.get("b_phase1_id"), "official_phase2_id": prov.get("b_phase2_id"),
                "caveat": "current sources, simulated historical clock"}, ensure_ascii=False), flush=True)
    trial.require(len(boundary.sends) == len(VERSIONS) and len(boundary.edits) >= len(VERSIONS) and not boundary.held)


async def main(preview):
    if not preview:
        trial.require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        programs, notices = await trial.sources(session)
        count = 0

        async def fake(method, _route, _payload, mid):
            nonlocal count
            if method == "POST":
                count += 1
                mid = str(count)
            return SendResult(True, 200, message_id=mid)

        await exercise(programs, notices, Boundary(fake), Fetcher(session))
        print("::notice title=ZZZ historical banner preflight::six preview posts and in-place edits; no Discord", flush=True)
        if preview:
            return
        hooks = await trial.verify_routes(session)
        hook = hooks[trial.MIRROR]  # only the verified dedicated ZZZ news channel

        async def send(method, _route, payload, mid):
            await asyncio.sleep(1.25)
            url = hook if method == "POST" else hook + "/messages/" + mid
            async with session.request(method, url, params={"with_components": "true", "wait": "true"}, json=payload,
                                       allow_redirects=False, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)

        boundary = Boundary(send)
        await exercise(programs, notices, boundary, Fetcher(session))
        print(f"::notice title=ZZZ historical banner delivery::{len(boundary.sends)} silent TEST posts and "
              f"{len(boundary.edits)} edits accepted; current sources, simulated clocks/state; replay no posts", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        trial.require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await trial.verify_routes(session)
            print("::notice title=ZZZ dedicated route::ZZZ mirror and news channel verified")
        asyncio.run(check())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: zzz_banner_history_dedicated.py [--preview|--check-route]")
