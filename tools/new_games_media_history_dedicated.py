"""One-shot historical Endfield/NTE maintenance tests with live source media.

Official publisher details and media are fetched now, but milestone clocks and
state are historical simulations. Never claims past availability or reopening.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from tools import new_games_early_dedicated as trial  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402

PROFILE = "new-games-media-history-dedicated"


class MediaBoundary(trial.Boundary):
    async def send(self, route, payload, **kwargs):
        # Do not send a nominally successful media test with no rendered asset.
        # The scheduled-end fallback card is deliberately media-free: it is a
        # timing card that must never assert reopening, so its absence of media
        # is expected rather than a broken render.
        if not payload_media_urls(payload) and "Scheduled Maintenance End" not in json.dumps(payload, ensure_ascii=False):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        return await super().send(route, payload, **kwargs)


async def main(preview):
    if not preview:
        trial.require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        end, nte = await trial.sources(session)
        count = 0

        async def fake(_game, _payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))

        await trial.exercise(end, nte, MediaBoundary(fake), fetcher=Fetcher(session))
        print("::notice title=Media planner preflight::nine simulated-clock payloads; replay none; no Discord", flush=True)
        if preview:
            return
        hooks = await trial.verify_routes(session)

        async def send(game, payload):
            await asyncio.sleep(1.25)
            async with session.post(hooks[game], params={"wait": "true", "with_components": "true"}, json=payload,
                                    allow_redirects=False, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)

        await trial.exercise(end, nte, MediaBoundary(send), fetcher=Fetcher(session))
        print("::notice title=New game historical media delivery::nine silent TEST posts accepted; replay none; "
              "current sources and simulated clocks/state; no reopening claim", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        trial.require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await trial.verify_routes(session)
            print("::notice title=New game dedicated routes::NTE and Endfield routes verified distinct")
        asyncio.run(check())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: new_games_media_history_dedicated.py [--preview|--check-route]")
