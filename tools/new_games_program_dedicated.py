"""One-shot current-version full-ladder delivery: Special Program phase first.

The dedicated delivery of tools/new_games_milestones_dedicated.py under a
fresh profile name. The v1 claim for the milestones profile is permanently
spent, and this run carries the extended ladder: the Special Program phase
(real publisher program tweet, posted through schedule.run, edited in place
when the version's official notices merge, with the publisher's own debut
operators on the Endfield card) plus the proven milestone ladder, launcher-
archive phase-1 provenance, and both media scenarios. The wrapper only
renames the claim profile; every check, route verification, and transport is
the reviewed milestones implementation.
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import new_games_milestones_dedicated as milestones  # noqa: E402

PROFILE = "new-games-program-dedicated"
milestones.PROFILE = PROFILE

if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(milestones._guarded(milestones.main(True)))
    elif sys.argv[1:] == ["--check-route"]:
        milestones.require(milestones.trusted_main(milestones.os.environ))

        async def check():
            async with milestones.aiohttp.ClientSession(trust_env=False) as session:
                await milestones.verify_routes(session)
            print("::notice title=Dedicated routes::NTE and Endfield routes verified distinct")

        asyncio.run(milestones._guarded(check()))
    elif not sys.argv[1:]:
        asyncio.run(milestones._guarded(milestones.main(False)))
    else:
        raise SystemExit("usage: new_games_program_dedicated.py [--preview|--check-route]")
