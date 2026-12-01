"""Inspect actual Endfield/NTE publisher media with historical planner clocks.

Only read-only source requests are made. Current responses cannot establish
historic availability, and missing assets are not supplied or manufactured.
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from tools import new_games_early_dedicated as trial  # noqa: E402


async def main():
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        posts_end, posts_nte = await trial.sources(session)
        collected = []
        async def record(game, payload):
            collected.append((game, payload))
            return SendResult(True, 200, message_id=str(len(collected)))
        boundary = trial.Boundary(record)
        await trial.exercise(posts_end, posts_nte, boundary, fetcher=Fetcher(session))
        for (game, version, stage), (actual_game, payload) in zip(trial.EXPECTED, collected, strict=True):
            if actual_game != game:
                raise ValueError("unexpected planner destination")
            print("::notice title=Historical media preview::" + json.dumps({
                "game": game, "version": version, "stage": stage,
                "media": sorted(payload_media_urls(payload)),
                "caveat": "current source responses; simulated historical clock; no Discord"},
                ensure_ascii=False), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
