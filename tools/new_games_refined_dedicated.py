"""Fresh separately guarded NTE/Endfield rehearsal; never reuses prior claims.

The shared planner rechecks publisher data, routes, payload labels and isolated
simulated-clock replay before any Discord delivery. This profile is independent
of the already-spent refresh and polish claims.
"""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import new_games_refresh_dedicated as refresh  # noqa: E402

PROFILE = "new-games-refined-dedicated"
refresh.PROFILE = PROFILE


async def check_routes():
    refresh.programs.require(refresh.trusted_main(os.environ))
    async with aiohttp.ClientSession(trust_env=False) as session:
        await refresh.programs.verify_routes(session)
        await refresh.history.verify_routes(session)
    print("::notice title=Refined new games routes::schedule, NTE and Endfield verified", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(refresh.main(True))
    elif sys.argv[1:] == ["--check-route"]:
        asyncio.run(check_routes())
    elif not sys.argv[1:]:
        asyncio.run(refresh.main(False))
    else:
        raise SystemExit("usage: new_games_refined_dedicated.py [--preview|--check-route]")
