"""Fresh one-shot source-backed NTE/Endfield test; never uses production state.

Current and previous program cards and earlier milestone examples use current source
responses and isolated simulated clocks. They are not live event detections.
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
from gamexpress import maintenance, nte_maintenance, schedule  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import launcher, new_schedule, nte_launcher  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import combined_schedule_delivery as programs  # noqa: E402
from tools import new_games_history_dedicated as history  # noqa: E402
from tools import new_games_media_history_dedicated as early_media  # noqa: E402
from tools import new_games_previous_program_preview as previous  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402

PROFILE = "new-games-refresh-dedicated"
NTE_START = 1796162400
NTE_CURRENT_URL = "https://nte.perfectworld.com/en/article/news/gamebroad/20261130/265298.html"


class CurrentNTEBoundary:
    def __init__(self, request):
        self.request, self.count, self.held = request, 0, False

    async def send(self, route, payload, **_kwargs):
        marked = history.mark_test(payload, history.NOTE)
        marked["allowed_mentions"] = {"parse": []}
        flat = json.dumps(marked, ensure_ascii=False)
        if (self.held or self.count or route != history.ROUTES["nte"] or history.validate_payload(marked)
                or history.NOTE not in flat or "[NTE - 1.5] Maintenance Started" not in flat
                or "Version inferred" not in flat or "Scheduled end" not in flat or "Servers Live" in flat):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.count += 1
        try:
            result = await self.request("nte", marked)
        except Exception:  # noqa: BLE001 — never print credential-bearing transport errors
            result = SendResult(False, 0, ambiguous=True)
        if not result.ok or result.ambiguous or not isinstance(result.message_id, str) or not result.message_id.isdecimal():
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        return result

    async def edit(self, *_args, **_kwargs):
        self.held = True
        return SendResult(False, 0, ambiguous=True)


class RefreshHistoryBoundary(history.Boundary):
    """Retain the original limits while requiring the newly inferred NTE 1.3 label."""
    async def send(self, route, payload, **kwargs):
        if self.attempts < 6:
            return await super().send(route, payload, **kwargs)
        if self.held or self.attempts >= len(history.EXPECTED):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        stage = history.EXPECTED[self.attempts][2]
        marked = history.mark_test(payload, history.NOTE)
        marked["allowed_mentions"] = {"parse": []}
        flat = json.dumps(marked, ensure_ascii=False)
        if (route != history.ROUTES["nte"] or history.validate_payload(marked) or history.NOTE not in flat
                or f"[NTE - 1.3] {stage}" not in flat
                or (stage == "Maintenance Started" and "Version inferred" not in flat)
                or (stage == "Servers Live" and "exact reopening time is not established" not in flat)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request("nte", marked)
        except Exception:  # noqa: BLE001 — never print credential-bearing transport errors
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or not isinstance(result.message_id, str)
                or not result.message_id.isdecimal() or result.message_id in self.ids):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.ids.add(result.message_id)
        return result


async def source_data(session):
    # Re-read every fixed publisher source, then exercise all planners before any send.
    current = await programs.collect(session)
    old_programs = await previous.collect(session)
    early = await early_media.trial.sources(session)
    later = await history.sources(session)
    fetcher = Fetcher(session)
    game = load_games()["nte"]
    notices = await new_schedule.fetch_items(fetcher, game, schedule.wants(game), NTE_START - 7 * 86400, int(time.time()))
    current_nte = [p for p in (notices or []) if p.url == NTE_CURRENT_URL and p.official]
    ledger = {}
    nte_maintenance.observe(ledger, current_nte, NTE_START + 60)
    event = (ledger.get("nte_events") or {}).get("2026-12-02") or {}
    programs.require(len(current_nte) == 1 and event.get("start_ts") == NTE_START
                     and event.get("end_ts") == NTE_START + 18000 and not event.get("hold"))
    nte = await nte_launcher.background(fetcher)
    endfield = await launcher.gryphline_main_background(fetcher)
    print("::notice title=Fresh launcher source observation::NTE feed=" + str(bool(nte))
          + "; Endfield publisher background=" + str(bool(endfield))
          + "; first observations are not assigned versions or phases", flush=True)
    return current, old_programs, early, later, current_nte


async def exercise_current_nte(session, posts, send):
    game = load_games()["nte"]
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": history.ROUTES["nte"]})
    boundary = CurrentNTEBoundary(send)
    with tempfile.TemporaryDirectory(prefix="nte-current-refresh-") as tmp:
        path = Path(tmp) / "state.json"
        async def step(clock, items):
            ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=Fetcher(session),
                      webhook=boundary, x=None, code_sources=None, overrides={}, now=clock,
                      versions={"nte": {}}, items={"nte": items})
            await maintenance.run(ctx)
            programs.require(not ctx.errors and not ctx.warnings and not boundary.held)
            ctx.state.save()
        await step(NTE_START - 2 * 86400, [])
        await step(NTE_START - 3600, posts)
        programs.require(boundary.count == 0)
        await step(NTE_START + 60, posts)
        programs.require(boundary.count == 1)
        await step(NTE_START + 120, posts)
        programs.require(boundary.count == 1 and not boundary.held)


async def exercise(session, data, schedule_send, maintenance_send):
    current, old_programs, early, later, current_nte = data
    await programs.exercise(programs.Boundary(schedule_send), *current)
    await previous.exercise(programs.Boundary(schedule_send), old_programs)
    early_boundary = early_media.MediaBoundary(maintenance_send)
    try:
        await early_media.trial.exercise(*early, early_boundary, fetcher=Fetcher(session))
    except Exception as exc:
        print(f"::notice title=Fresh early maintenance preflight failure::type={type(exc).__name__}; "
              f"attempts={early_boundary.attempts}; held={early_boundary.held}", flush=True)
        raise
    late_boundary = RefreshHistoryBoundary(maintenance_send)
    try:
        await history.exercise(*later, late_boundary)
    except Exception as exc:
        print(f"::notice title=Fresh later maintenance preflight failure::type={type(exc).__name__}; "
              f"attempts={late_boundary.attempts}; held={late_boundary.held}", flush=True)
        raise
    await exercise_current_nte(session, current_nte, maintenance_send)


async def main(preview):
    if not preview:
        programs.require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        data = await source_data(session)
        count = 0
        async def fake_program(method, _route, _payload, mid):
            nonlocal count
            if method == "POST":
                count += 1
                mid = str(count)
            return SendResult(True, 200, message_id=mid)
        async def fake_maintenance(_game, _payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))
        await exercise(session, data, fake_program, fake_maintenance)
        programs.require(count == 26)
        print("::notice title=Fresh new games preflight::26 simulated-clock TEST posts, four in-place edits; "
              "replay none; fake transport only", flush=True)
        if preview:
            return
        schedule_hooks = await programs.verify_routes(session)
        maint_hooks = await history.verify_routes(session)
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
        async def real_program(method, name, payload, mid):
            return await request(method, schedule_hooks[name], payload, mid)
        async def real_maintenance(game, payload):
            return await request("POST", maint_hooks[game], payload)
        await exercise(session, data, real_program, real_maintenance)
        print("::notice title=Fresh new games delivery::26 silent labelled TEST posts and four same-run edits; "
              "replay none; current sources, isolated simulated clocks", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        programs.require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await programs.verify_routes(session)
                await history.verify_routes(session)
            print("::notice title=Fresh new games routes::schedule, NTE and Endfield verified", flush=True)
        asyncio.run(check())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: new_games_refresh_dedicated.py [--preview|--check-route]")
