"""Read-only diagnostic: replay the feature-4 delivery's data path without Discord.

Run from source_research_probe.yml scope=f4-stage-trace. Replays `sources()` +
`_exercise_all` exactly as the private delivery does (recording senders — no
Discord, no claim) and mirrors the full traceback of any exception into
check-run annotations, one line each, so the hold that burned claim -5 can be
diagnosed despite the unavailable job logs. Sends nothing.
"""

from __future__ import annotations

import asyncio
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import aiohttp  # noqa: E402

from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from tools import new_games_milestones_dedicated as trial  # noqa: E402


def emit(text: str) -> None:
    for line in text.splitlines():
        line = line.rstrip() or "(empty)"
        print("::notice title=f4-trace::" + line[:850], flush=True)


def emit_traceback(exc: BaseException) -> None:
    """The API caps annotations (~12 survive), so emit the innermost frames first,
    packed several source lines per annotation."""
    tb = traceback.extract_tb(exc.__traceback__)
    pieces = []
    for frame in tb[-9:]:
        piece = (f"{frame.filename.split('/')[-2]}/{frame.filename.split('/')[-1]}"
                 f":{frame.lineno} in {frame.name} :: "
                 + " | ".join((frame.line or "").strip().split("\n")))
        pieces.append(piece[:820])
    pieces.append(f"{type(exc).__name__}: {exc}"[:820])
    for piece in reversed(pieces):
        print("::notice title=f4-tb::" + piece, flush=True)


async def main() -> None:
    count = 0

    async def fake(_game, _payload):
        nonlocal count
        count += 1
        return SendResult(True, 200, message_id=str(count))

    async def fake_edit(_game, message_id, _payload):
        return SendResult(True, 204, message_id=message_id)

    async def fake_program_send(_route, _payload):
        nonlocal count
        count += 1
        return SendResult(True, 200, message_id=str(count))

    async def fake_program_edit(_route, message_id, _payload):
        return SendResult(True, 204, message_id=message_id)

    async with aiohttp.ClientSession(trust_env=False,
                                     timeout=aiohttp.ClientTimeout(total=35)) as session:
        emit("probe: replaying sources() (real reads, no Discord)")
        data = await trial.sources(session, preview=True)
        emit("probe: preflight sources OK")
        dead = {data["video_end"], data["video_nte"]}
        dead.update(lg["video"] for lg in data["legacy_launches"] if lg["video"])
        try:
            await trial._exercise_all(
                data,
                lambda script, tolerate=None: trial.Boundary(fake, fake_edit, script, tolerate),
                lambda script: trial.ProgramBoundary(fake_program_send, fake_program_edit, script),
                Fetcher(session), trial.DeadVideoFetcher(session, dead), live=True)
            emit("probe: _exercise_all (live shape, recording senders) completed cleanly")
        except Exception as exc:
            emit("probe: EXCEPTION captured — innermost frames follow (innermost first)")
            emit_traceback(exc)
            raise SystemExit(1) from None


if __name__ == "__main__":
    asyncio.run(main())
