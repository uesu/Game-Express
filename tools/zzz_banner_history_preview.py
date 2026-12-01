"""Read current ZZZ banner sources through the real planner; no Discord or live state.

Event clocks are simulated. A current source's response does not establish what
was available at the simulated clock, and unavailable names must not be invented.
"""
from __future__ import annotations

import asyncio
import json
import logging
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
from gamexpress.sources import banner_search  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools.zzz_schedule_history_dedicated import (  # noqa: E402
    CASES,
    MIRROR,
    PRIMARY,
    Boundary,
    sources,
    ts,
)


async def main():
    logging.basicConfig(level=logging.INFO)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        programs, notices = await sources(session)
        settings = load_settings({"ONLY": "schedule", "DISCORD_WEBHOOK_SCHEDULE": PRIMARY,
                                  "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ZZZ": MIRROR,
                                  "COUNTDOWN_ESTIMATES": "0", "PROGRAM_MEDIA": "0"})
        assert settings.banner_feed and settings.banner_search and settings.banner_calendar and settings.gacha_wiki
        game = load_games()["zzz"]
        # Surface the exact currently returned official phase-two notices for
        # versions whose community and official readings differ. Do not assert
        # which source is complete until the publisher body is reviewed.
        for version in ("2.8", "3.1", "3.4"):
            found = await banner_search.find(fetcher, game, version)
            for item in found:
                fields = schedule.extract_banner(item)
                if fields.get("banner_phase") == 2:
                    print("::notice title=ZZZ official banner detail::" + json.dumps({
                        "version": version, "id": item.id, "title": item.title,
                        "body": item.text[:6000], "extracted": fields}, ensure_ascii=False), flush=True)
        # Recheck the exact 3.4 X records that the production card attributed to
        # official phase writers. IDs came from persisted production provenance;
        # details are read independently and never treated as proof of a version
        # or phase without inspecting their own content.
        from gamexpress.models import Item
        from gamexpress.sources.twitter import XClient

        x = XClient(fetcher, load_settings({}))
        for tid in ("2123731372984672333", "2123731906000994630"):
            tweet = await x.tweet(tid, "ZZZ_EN")
            if not isinstance(tweet, dict):
                print(f"::notice title=ZZZ 3.4 phase evidence::{tid} unavailable", flush=True)
                continue
            item = Item("x", "zzz", tid, "https://x.com/ZZZ_EN/status/" + tid, "",
                        tweet.get("text") or "", tweet.get("ts") or 0)
            print("::notice title=ZZZ 3.4 phase evidence::" + json.dumps({
                "id": tid, "author": tweet.get("author"), "ts": tweet.get("ts"),
                "text": (tweet.get("text") or "")[:6000], "extracted": schedule.extract_banner(item),
            }, ensure_ascii=False), flush=True)
        count = 0
        async def fake(_method, _route, _payload, mid):
            nonlocal count
            if mid is None:
                count += 1
                mid = str(count)
            return SendResult(True, 200, message_id=mid)
        boundary = Boundary(fake)
        # Fetch once using actual wall time, never the simulated historical clock,
        # so a currently stale feed cannot be made fresh by travelling backwards.
        current = Ctx(settings=settings, games=[game], state=None, fetcher=fetcher, webhook=boundary,
                      x=None, code_sources=None, overrides={}, now=int(time.time()))
        await runner.gather_banners(current)
        print(f"Current hub: {len(current.banners.get('zzz', []))} ZZZ entries", flush=True)
        for program, notice, case in zip(programs, notices, CASES, strict=True):
            extract = schedule.extract(game, program)
            if extract is None or not extract.fields.get("program_ts"):
                raise ValueError("official program missing timing")
            air = extract.fields["program_ts"]
            before = max(program.published_ts + 1, air - 3600)
            after = max(notice.published_ts + 60, air + 60)
            if not before < air or not after < ts(case["start"]):
                raise ValueError("invalid simulated event window")
            with tempfile.TemporaryDirectory(prefix="zzz-banner-preview-") as tmp:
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
                    if ctx.errors or boundary.held:
                        raise ValueError("planner or preview transport held")
                    ctx.state.save()
                    return ctx
                a = len(boundary.sends)
                first = await step(before, [program])
                first_data = (first.state.schedule_records("zzz").get(case["version"]) or {}).get("data") or {}
                result = await step(after, [notice])
                record = result.state.schedule_records("zzz").get(case["version"]) or {}
                data = record.get("data") or {}
                print("::notice title=ZZZ banner preview::" + json.dumps({
                    "version": case["version"], "new_preview_posts": len(boundary.sends) - a,
                    "initial_banners": first_data.get("banners") or {},
                    "updated_banners": data.get("banners") or {},
                    "banner_provenance": {key: value for key, value in (record.get("prov") or {}).items()
                                          if key.startswith("b_")},
                    "banner_search_checked": bool(data.get("banners_search_ts")),
                    "calendar_checked": bool(data.get("calendar_ts")),
                    "wiki_checked": bool(data.get("banners_checked_ts")),
                    "warnings": result.warnings,
                    "caveat": "current source responses; simulated historical clocks; no Discord"},
                    ensure_ascii=False), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
