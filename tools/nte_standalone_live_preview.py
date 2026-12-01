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
from gamexpress.sources import new_schedule, nte_candidate  # noqa: E402
from gamexpress.sources.twitter import XClient  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools.new_games_runtime_probe import NoNetworkWebhook  # noqa: E402
from tools.zzz_older_source_delivery import ts  # noqa: E402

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


async def exercise(fetcher, posts, *, start=START, end=END, key="2026-12-02", live="1.5"):
    game = load_games()["nte"]
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": ROUTE})
    boundary = FakeDiscord()
    with tempfile.TemporaryDirectory(prefix="nte-event-preview-") as tmp:
        path = Path(tmp) / "state.json"
        async def step(clock, items):
            ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=fetcher,
                      webhook=boundary, x=None, code_sources=None, now=clock, overrides={},
                      versions={"nte": {"live": live} if live else {}}, items={"nte": items})
            await maintenance.run(ctx)
            if ctx.errors or ctx.warnings:
                raise ValueError(f"planner stopped: errors={len(ctx.errors)}, warnings={len(ctx.warnings)}")
            ctx.state.save()
            return ctx
        await step(start - 2 * 86400, [])  # silent initial bootstrap
        before = await step(start - 3600, posts)
        event = before.state.maintenance_record("nte")["nte_events"].get(key) or {}
        if event.get("start_ts") != start or event.get("end_ts") != end or boundary.sends:
            raise ValueError("official event did not persist without an early send")
        await step(start + 60, posts)
        if len(boundary.sends) != 1:
            raise ValueError("expected exactly one standalone maintenance post")
        flat = json.dumps(boundary.sends[0])
        if (f"Maintenance {key}" not in flat or "Maintenance Started" not in flat
                or "Scheduled end" not in flat or "Servers Live" in flat or "[NTE - 1.5]" in flat):
            raise ValueError("unexpected card identity or reopening assertion")
        await step(start + 120, [])  # unavailable source: persisted dedup still works
        await step(end + 60, posts)  # scheduled end alone is not reopening evidence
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


async def historical():
    """Fixed archive entries, real publisher details; listing discovery is not replayed."""
    cases = (
        {"id": "262144", "title": "Server Maintenance: 2026-05-13", "date": "2026-05-12",
         "url": "https://nte.perfectworld.com/en/article/news/gamebroad/20260512/262144.html",
         "start": "2026-05-12T22:00:00", "key": "2026-05-13"},
        {"id": "264675", "title": "Server Maintenance Notice: October 21", "date": "2026-10-19",
         "url": "https://nte.perfectworld.com/en/article/news/gamenews/20261019/264675.html",
         "start": "2026-10-20T22:00:00", "key": "2026-10-21"},
    )
    game = load_games()["nte"]
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        for case in cases:
            row = {k: case[k] for k in ("id", "title", "date", "url")}
            raw = await nte_candidate.news_article(fetcher, game, row)
            if not raw:
                raise ValueError("historical publisher detail unavailable")
            post = new_schedule._normalize(raw, ts(case["date"] + "T00:00:00"))
            if not post:
                raise ValueError("historical publisher detail invalid")
            start = ts(case["start"])
            result = await exercise(fetcher, [post], start=start, end=start + 5 * 3600,
                                    key=case["key"], live=None)
            emit("NTE historical standalone rehearsal", {"source": case["url"],
                 "discovery": "fixed historical listing row; real publisher detail", **result})


async def historical_completion():
    """Fixed historical IDs; real publisher article and verified social detail, fake Discord."""
    game = load_games()["nte"]
    start = ts("2026-06-23T22:00:00")
    social_time = ts("2026-06-24T00:46:32")  # X snowflake timestamp, timeline candidate only
    post_id = "2069582914850005346"
    row = {"id": "262810", "title": "Server Maintenance Notice: June 24, 2026 (UTC+8)",
           "date": "2026-06-23",
           "url": "https://nte.perfectworld.com/en/article/news/gamebroad/20260623/262810.html"}
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": ROUTE})
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        raw = await nte_candidate.news_article(fetcher, game, row)
        post = new_schedule._normalize(raw, ts("2026-06-23T00:00:00")) if raw else None
        if not post:
            raise ValueError("historical publisher detail unavailable")
        x = XClient(fetcher, settings)
        # Historical timeline discovery is not claimed: the fixed candidate ID
        # is admitted only if the ordinary real detail gate confirms ID/author.
        x._timelines["NTE_GL"] = [{"id": post_id, "ts": social_time, "text": "maintenance"}]
        boundary = FakeDiscord()
        with tempfile.TemporaryDirectory(prefix="nte-completion-preview-") as tmp:
            path = Path(tmp) / "state.json"
            async def step(clock, posts=(), discover=False):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=fetcher,
                          webhook=boundary, x=x, code_sources=None, now=clock, overrides={},
                          versions={"nte": {}}, items={"nte": list(posts)})
                if discover:
                    await runner.gather_nte_completion(ctx)
                await maintenance.run(ctx)
                if ctx.errors or ctx.warnings:
                    raise ValueError(f"planner stopped: errors={ctx.errors}, warnings={ctx.warnings}")
                ctx.state.save()
                return ctx
            await step(start - 2 * 86400)
            await step(start - 3600, [post])
            await step(start + 60, [post])
            ctx = await step(social_time + 120, discover=True)
            if not ctx.nte_completion_items:
                emit("NTE verified historical completion", {"social_detail": "unavailable",
                     "discovery": "fixed historical candidate; no timeline replay", "discord_calls": 0,
                     "fake_posts": len(boundary.sends), "completion_tested": False})
                return
            if len(boundary.sends) != 2 or "Servers Live" not in json.dumps(boundary.sends[-1]):
                raise ValueError("verified completion did not produce exactly one live milestone")
            await step(social_time + 180, discover=True)
            await step(social_time + 240)
            if len(boundary.sends) != 2 or boundary.edits:
                raise ValueError("completion replay or source loss duplicated delivery")
            emit("NTE verified historical completion", {"article": row["url"],
                 "social": "https://x.com/NTE_GL/status/" + post_id,
                 "discovery": "fixed historical candidate IDs; real publisher and verified social detail",
                 "clock": "simulated", "fake_posts": 2, "replay_extra_posts": 0,
                 "discord_calls": 0, "completion_tested": True, "state": "temporary"})


async def historical_regional_completion():
    """Verify the real Asia/SEA-only post cannot become global completion."""
    game = load_games()["nte"]
    social_time = ts("2026-09-16T02:44:52")
    post_id = "2100053273499885887"
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte"})
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=35)) as session:
        x = XClient(Fetcher(session), settings)
        x._timelines["NTE_GL"] = [{"id": post_id, "ts": social_time, "text": "maintenance"}]
        posts = await x.official_code_items(game, lambda text: "maintenance" in text.lower(), social_time - 3600)
        if not posts:
            emit("NTE regional completion guard", {"social_detail": "unavailable", "tested": False,
                 "discovery": "fixed historical candidate; no timeline replay", "discord_calls": 0})
            return
        post = posts[0]
        if (not schedule.maintenance_completed(post) or schedule.extract(game, post) is not None
                or nte_maintenance.completion_identity(post, social_time + 300) is not None):
            raise ValueError("regional-only notice was accepted as global completion")
        emit("NTE regional completion guard", {"social": "https://x.com/NTE_GL/status/" + post_id,
             "discovery": "fixed historical candidate; verified social detail", "tested": True,
             "global_completion_accepted": False, "discord_calls": 0})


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
    elif sys.argv[1:] == ["--historical"]:
        asyncio.run(historical())
        asyncio.run(historical_completion())
        asyncio.run(historical_regional_completion())
    elif not sys.argv[1:]:
        asyncio.run(observe())
    else:
        raise SystemExit("usage: nte_standalone_live_preview.py [--self-test|--historical]")
