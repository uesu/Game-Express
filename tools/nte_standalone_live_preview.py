"""Read actual NTE publisher notices and rehearse standalone maintenance without Discord.

Discovery and publisher article parsing are real. The event clock is simulated, and
all state is temporary. A fake webhook records payloads and never contacts Discord.
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, nte_maintenance, runner, schedule  # noqa: E402
from gamexpress.cards import validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import new_schedule  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools.new_games_runtime_probe import NoNetworkWebhook  # noqa: E402

ROUTE = "https://discord.com/api/webhooks/333333333333333333/test"
URLS = {
    "https://nte.perfectworld.com/en/article/news/gamebroad/20261130/265298.html",
    "https://nte.perfectworld.com/en/article/news/gamenews/20261201/265321.html",
}
START, END = 1796162400, 1796180400


class FakeDiscord:
    def __init__(self):
        self.sends, self.edits = [], []

    async def send(self, route, payload, **_kwargs):
        if route != ROUTE or validate_payload(payload):
            raise ValueError("unexpected route or invalid payload")
        self.sends.append(payload)
        return SendResult(True, 200, message_id=str(len(self.sends)))

    async def edit(self, route, message_id, payload):
        if route != ROUTE or not str(message_id).isdecimal() or validate_payload(payload):
            raise ValueError("unexpected edit")
        self.edits.append(payload)
        return SendResult(True, 200, message_id=str(message_id))


def emit(title, payload):
    print(f"::notice title={title}::{json.dumps(payload, separators=(',', ':')).replace('%', '%25')}", flush=True)


async def exercise(fetcher, posts):
    game = load_games()["nte"]
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": ROUTE})
    boundary = FakeDiscord()
    with tempfile.TemporaryDirectory(prefix="nte-event-preview-") as tmp:
        path = Path(tmp) / "state.json"
        async def step(clock, items):
            ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=fetcher,
                      webhook=boundary, x=None, code_sources=None, now=clock, overrides={},
                      versions={"nte": {"live": "1.5"}}, items={"nte": items})
            await maintenance.run(ctx)
            if ctx.errors or ctx.warnings:
                raise ValueError(f"planner stopped: errors={len(ctx.errors)}, warnings={len(ctx.warnings)}")
            ctx.state.save()
            return ctx
        await step(START - 2 * 86400, [])  # silent initial bootstrap
        before = await step(START - 3600, posts)
        event = before.state.maintenance_record("nte")["nte_events"].get("2026-12-02") or {}
        if event.get("start_ts") != START or event.get("end_ts") != END or boundary.sends:
            raise ValueError("official event did not persist without an early send")
        await step(START + 60, posts)
        if len(boundary.sends) != 1:
            raise ValueError("expected exactly one standalone maintenance post")
        flat = json.dumps(boundary.sends[0])
        if ("Maintenance 2026-12-02" not in flat or "Maintenance Started" not in flat
                or "Scheduled end" not in flat or "Servers Live" in flat or "1.5" in flat):
            raise ValueError("unexpected card identity or reopening assertion")
        await step(START + 120, [])  # unavailable source: persisted dedup still works
        await step(END + 60, posts)  # scheduled end alone is not reopening evidence
        if len(boundary.sends) != 1 or boundary.edits:
            raise ValueError("replay or scheduled end produced an extra message")
        return {"publisher_articles": len(posts), "fake_posts": len(boundary.sends),
                "media_count": len(payload_media_urls(boundary.sends[0])), "replay_extra_posts": 0,
                "replay_extra_edits": 0, "source_loss_replay": True, "clock": "simulated",
                "discord_calls": 0, "actual_reopening_asserted": False, "state": "temporary"}


async def observe():
    now = int(time.time())
    game = load_games()["nte"]
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        # The actual-clock run exercises production orchestration and source
        # discovery, but dry-run state and a boundary that cannot contact Discord.
        with tempfile.TemporaryDirectory(prefix="nte-event-runner-") as tmp:
            runtime_settings = load_settings({"STATE_PATH": str(Path(tmp) / "state.json"), "DRY_RUN": "1",
                "ONLY": "maintenance", "MAINTENANCE_GAMES": "nte", "INTAKE_READER": "off",
                "DISCORD_WEBHOOK_MAINTENANCE_NTE": ROUTE, "X_ENABLED": "0", "REDDIT_ENABLED": "0"})
            with patch.object(runner, "WebhookClient", NoNetworkWebhook):
                runtime = await runner.run_once(runtime_settings, games_all={"nte": game}, overrides={}, session=session)
            found = {item.url for item in runtime.items.get("nte", [])} & URLS
            event = (runtime.state.data.get("maintenance", {}).get("nte", {}).get("nte_events", {})
                     .get("2026-12-02") or {})
            emit("NTE actual-clock runner", {"articles_discovered": len(found),
                 "standalone_event_discovered": event.get("start_ts") == START,
                 "errors": len(runtime.errors), "warnings": len(runtime.warnings),
                 "discord_network_calls": 0, "state": "temporary dry-run"})
            if runtime.errors or not found or event.get("start_ts") != START:
                raise ValueError("full runner did not discover the official standalone event")
        rows = await new_schedule.fetch_items(fetcher, game, schedule.wants(game), START - 7 * 86400, now)
        if not isinstance(rows, list):
            raise ValueError("official publisher scan unavailable or incomplete")
        posts = [item for item in rows if item.url in URLS]
        if {item.url for item in posts} != URLS:
            raise ValueError("both official duplicate publisher articles were not discovered")
        emit("NTE publisher discovery", {"article_count": len(posts), "urls": sorted(item.url for item in posts),
                                          "clock": "actual", "source": "validated listing and detail"})
        emit("NTE standalone maintenance rehearsal", await exercise(fetcher, posts))


def self_test():
    day = 1795996800
    post = Item("nte", "nte", "1", "https://nte.perfectworld.com/en/article/news/gamebroad/20261130/1.html",
                "Server Maintenance Notice: December 2",
                "Server maintenance December 2, 2026, 06:00 – 11:00 (UTC+8).", 0, reference_ts=day)
    record = {}
    assert nte_maintenance.observe(record, [post], START - 3600)
    assert record["nte_events"]["2026-12-02"]["start_ts"] == START
    print("PASS NTE standalone source parser and event identity", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        asyncio.run(observe())
    else:
        raise SystemExit("usage: nte_standalone_live_preview.py [--self-test]")
