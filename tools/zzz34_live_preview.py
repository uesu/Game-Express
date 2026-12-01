"""Read-only ZZZ 3.4 live-source planner rehearsal, isolated state and fake Discord.

The source API and media preflight use real network data; no URL is injected into
production overrides. The disposable state represents an installation that was
watching before preload, not the live production ledger. No Discord calls or state
writes outside the temporary directory are made.
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
import time
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, schedule  # noqa: E402
from gamexpress.cards import validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import launcher  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools.zzz_older_source_delivery import official_notice, ts  # noqa: E402

ROUTE = "https://discord.com/api/webhooks/333333333333333333/test"
CASE = {"version": "3.4", "id": "47606997", "name": "The Finality of the Day",
        "pre": "2026-11-30T04:00:00", "start": "2026-12-01T22:00:00"}
PREFIX = "https://fastcdn.hoyoverse.com/static-resource-v2/2026/11/30/"
CANDIDATES = {
    "video-a": PREFIX + "f94e3f6a9a4aaddc97e1b963a95c1ed4_7011465053234754089.webm",
    "image-a": PREFIX + "6093d04f1ba0dfd8f8ff75d9184695b0_2742441847253741452.webp",
    "video-b": PREFIX + "5ec745ea3d0e834498370b88a8ee767c_7681296575276399853.webm",
    "image-b": PREFIX + "f4d339e8f6fe9f94d123abb5ebef49d1_1654432811875979207.webp",
}


class FakeDiscord:
    def __init__(self):
        self.sent = []
        self.edits = []

    async def send(self, route, payload, **_kwargs):
        if route != ROUTE or validate_payload(payload):
            raise ValueError("unexpected route or invalid planner payload")
        self.sent.append(payload)
        return SendResult(True, 200, message_id=str(len(self.sent)))

    async def edit(self, route, message_id, payload):
        if route != ROUTE or not str(message_id).isdecimal() or validate_payload(payload):
            raise ValueError("unexpected edit")
        self.edits.append(payload)
        return SendResult(True, 200, message_id=str(message_id))


def emit(title, value):
    value = json.dumps(value, ensure_ascii=True, separators=(",", ":"))
    print(f"::notice title={title}::{value.replace('%', '%25')}", flush=True)


async def observe():
    now = int(time.time())
    pre, start = ts(CASE["pre"]), ts(CASE["start"])
    if not pre <= now < start:
        raise ValueError("3.4 preload window is not current; no live-time planner assertion")
    game = load_games()["zzz"]
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        notice, versions, backgrounds = await asyncio.gather(
            official_notice(fetcher, game, CASE), launcher.hoyoplay_versions(fetcher),
            launcher.hoyoplay_basic_info(fetcher))
        version = versions.get(game.launcher["game_id"]) or {}
        rows = backgrounds.get(game.launcher["game_id"]) or []
        observed = {row.get(k) for row in rows for k in ("video", "background") if row.get(k)}
        checks = await asyncio.gather(*(maintenance._verify_launch_video(fetcher, url, now, cache={})
                     if name.startswith("video") else maintenance._verify_url(fetcher, url, now, cache={})
                     for name, url in CANDIDATES.items()))
        emit("ZZZ 3.4 actual inputs", {"pre": version.get("pre"), "live": version.get("live"),
             "notice": notice.url, "background_entries": len(rows),
             "provided_url_in_live_launcher": {name: url in observed for name, url in CANDIDATES.items()},
             "media_preflight": dict(zip(CANDIDATES, checks, strict=True))})
        if version.get("pre") != "3.4":
            raise ValueError("launcher does not currently identify 3.4 as pre-download")
        extract = schedule.extract(game, notice)
        if extract is None:
            raise ValueError("notice extraction failed")
        settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "zzz",
                                  "DISCORD_WEBHOOK_MAINTENANCE_ZZZ": ROUTE})
        boundary = FakeDiscord()
        with tempfile.TemporaryDirectory(prefix="zzz34-live-preview-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            fields = {k: extract.fields[k] for k in ("preinstall_ts", "maint_start_ts", "maint_end_ts")}
            state.schedule_records("zzz")["3.4"] = {"status": "posted", "data": {"version": "3.4", **fields},
                                                       "prov": {k: [50, notice.published_ts] for k in fields}}
            state.maintenance_record("zzz")["seeded_at"] = pre - 1
            state.save()
            async def step():
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=fetcher,
                          webhook=boundary, x=None, code_sources=None, now=now, overrides={},
                          versions={"zzz": version}, items={"zzz": [notice]})
                await maintenance.run(ctx)
                if ctx.errors or ctx.warnings:
                    raise ValueError("planner reported error or warning")
                ctx.state.save()
            await step()
            sent = len(boundary.sent)
            media = sorted(set().union(*(payload_media_urls(p) for p in boundary.sent)))
            emit("ZZZ 3.4 planner first pass", {"fake_posts": sent, "edits": len(boundary.edits),
                 "uses_provided_media": {name: url in media for name, url in CANDIDATES.items()},
                 "media_count": len(media)})
            if sent != 1 or "Pre-Load Started" not in json.dumps(boundary.sent[0]):
                raise ValueError("expected exactly one 3.4 preload card")
            edit_count = len(boundary.edits)
            await step()
            if len(boundary.sent) != sent or len(boundary.edits) != edit_count:
                raise ValueError("replay unexpectedly changed a card")
            emit("ZZZ 3.4 replay", {"extra_posts": 0, "extra_edits": 0, "discord_calls": 0,
                 "state": "temporary", "server_live_asserted": False})


def self_test():
    assert len(CANDIDATES) == 4 and len(set(CANDIDATES.values())) == 4
    assert all(url.startswith(PREFIX) for url in CANDIDATES.values())
    assert ts(CASE["start"]) - ts(CASE["pre"]) == 42 * 3600
    assert FakeDiscord().sent == []
    print("PASS ZZZ 3.4 fixed-source and fake boundary checks", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        asyncio.run(observe())
    else:
        raise SystemExit("usage: zzz34_live_preview.py [--self-test]")
