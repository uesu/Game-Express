"""Guarded ZZZ 3.4 two-video dedicated rehearsal; no production state is touched.

Real publisher notice and current launcher snapshot; simulated event clocks. The
current snapshot does not prove both videos were historically available at the
simulated time. Preview uses fake transport. Delivery requires reviewed main and
an independent permanent claim; this profile never resets earlier claims.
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
from gamexpress import maintenance, schedule  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import launcher  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402
from tools.zzz34_live_preview import CANDIDATES, CASE, ROUTE  # noqa: E402
from tools.zzz_latest_dedicated_delivery import verify_route  # noqa: E402
from tools.zzz_older_source_delivery import official_notice, ts  # noqa: E402

PROFILE = "zzz34-pair-dedicated"
NOTE = "🧪 TEST — official source and current launcher; simulated clock and isolated state; not live"
EXPECTED = ("Pre-Load Started", "Maintenance Started")
VIDEOS = {CANDIDATES["video-a"], CANDIDATES["video-b"]}


def require(value):
    if not value:
        raise ValueError("ZZZ 3.4 paired-video rehearsal held")


class Boundary:
    def __init__(self, send):
        self.request = send
        self.ids = set()
        self.count = 0
        self.held = False

    async def send(self, route, payload, **_kwargs):
        if self.held or self.count >= len(EXPECTED):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        text = json.dumps(marked, ensure_ascii=False)
        galleries = [item["media"]["url"] for child in marked["components"][0]["components"]
                     if child.get("type") == 12 for item in child.get("items", [])]
        if (route != ROUTE or validate_payload(marked) or NOTE not in text
                or f"[ZZZ - 3.4] {EXPECTED[self.count]}" not in text
                or "Servers Live" in text or payload_media_urls(marked) != VIDEOS
                or galleries != [CANDIDATES["video-b"], CANDIDATES["video-a"]]):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.count += 1
        try:
            result = await self.request(marked)
        except Exception:  # noqa: BLE001 - do not expose transport secrets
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


async def exercise(fetcher, notice, version, boundary):
    game = load_games()["zzz"]
    pre, start = ts(CASE["pre"]), ts(CASE["start"])
    extract = schedule.extract(game, notice)
    require(extract is not None and extract.version == "3.4")
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "zzz",
                              "DISCORD_WEBHOOK_MAINTENANCE_ZZZ": ROUTE})
    with tempfile.TemporaryDirectory(prefix="zzz34-pair-") as tmp:
        path = Path(tmp) / "state.json"
        state = State.load(path)
        fields = {k: extract.fields[k] for k in ("preinstall_ts", "maint_start_ts", "maint_end_ts")}
        state.schedule_records("zzz")["3.4"] = {"status": "posted", "data": {"version": "3.4", **fields},
                                                   "prov": {k: [50, notice.published_ts] for k in fields}}
        state.maintenance_record("zzz")["seeded_at"] = pre - 1
        state.save()
        async def step(clock):
            ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=fetcher,
                      webhook=boundary, x=None, code_sources=None, now=clock, overrides={},
                      versions={"zzz": version}, items={"zzz": [notice]})
            await maintenance.run(ctx)
            require(not ctx.errors and not ctx.warnings and not boundary.held)
            ctx.state.save()
        await step(pre + 60)
        require(boundary.count == 1)
        await step(pre + 120)
        require(boundary.count == 1)
        await step(start + 60)
        require(boundary.count == 2)
        await step(start + 120)
        await step(start + 18060)
        require(boundary.count == 2 and not boundary.held)


async def main(preview):
    if not preview:
        require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        game = load_games()["zzz"]
        fetcher = Fetcher(session)
        notice, versions, backgrounds = await asyncio.gather(
            official_notice(fetcher, game, CASE), launcher.hoyoplay_versions(fetcher),
            launcher.hoyoplay_basic_info(fetcher))
        version = versions.get(game.launcher["game_id"]) or {}
        rows = backgrounds.get(game.launcher["game_id"]) or []
        require("3.4" in (version.get("pre"), version.get("live")))
        require({row.get("video") for row in rows} >= VIDEOS)
        require(all(await asyncio.gather(*(maintenance._verify_launch_video(fetcher, url, int(time.time()), cache={})
                                           for url in VIDEOS))))
        count = 0
        async def fake(_payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))
        await exercise(fetcher, notice, version, Boundary(fake))
        print("::notice title=ZZZ 3.4 paired preview::official notice and two current launcher videos; "
              "two fake posts, replay none; simulated clocks; no Discord", flush=True)
        if preview:
            return
        hook = await verify_route(session)
        async def send(payload):
            await asyncio.sleep(1.25)
            async with session.post(hook, params={"wait": "true", "with_components": "true"}, json=payload,
                                    allow_redirects=False, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)
        await exercise(fetcher, notice, version, Boundary(send))
        print("::notice title=ZZZ 3.4 paired delivery::two silent TEST posts accepted; replay none; "
              "clocks simulated; no reopening claimed", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await verify_route(session)
            print("::notice title=ZZZ 3.4 dedicated route::maintenance and news channel verified")
        asyncio.run(check())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: zzz34_pair_dedicated.py [--preview|--check-route]")
