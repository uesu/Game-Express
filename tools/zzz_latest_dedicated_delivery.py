"""One-shot ZZZ 3.3/3.4 publisher-notice planner rehearsal.

Official notices and publisher CDN video signatures are fetched afresh. Historical
and future clocks, launcher availability and the later 3.3 media observation are
simulated; neither server reopening nor Discord playback is asserted. Live delivery
requires a reviewed main-only workflow and a fresh permanent profile claim.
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
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import hoyolab  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import dedicated_routes_probe as routes  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402
from tools.zzz_older_source_delivery import HistoricalFetcher, ts  # noqa: E402

ROUTE = "https://discord.com/api/webhooks/333333333333333333/test"
PROFILE = "zzz-latest-dedicated"
NOTE = ("🧪 TEST — official notice; simulated clock and isolated state; "
        "media timing not verified; not a live announcement")
PREFIX = "https://fastcdn.hoyoverse.com/static-resource-v2/2026/"
CASES = (
    {"version": "3.3", "id": "47130875", "title": 'Version 3.3 "Journey to the Sky" Pre-Download Available & Update Notice',
     "pre": "2026-10-19T04:00:00", "start": "2026-10-20T22:00:00", "later": "2026-11-09T12:00:00",
     "first": PREFIX + "10/19/d9666bfb6df441d244dc24dfdfac5a58_8954332136235293402.webm",
     "second": PREFIX + "11/09/e4949966c2e5037c4faf887cb29abb15_626007086342027565.webm"},
    {"version": "3.4", "id": "47606997", "title": 'Version 3.4 "The Finality of the Day" Pre-Download & Update Notice',
     "pre": "2026-11-30T04:00:00", "start": "2026-12-01T22:00:00",
     "first": PREFIX + "11/30/5ec745ea3d0e834498370b88a8ee767c_7681296575276399853.webm"},
)
EXPECTED = (("3.3", "Pre-Load Started", CASES[0]["first"]),
            ("3.3", "Maintenance Started", CASES[0]["first"]),
            ("3.3", "Phase 2 Dynamic Background", CASES[0]["second"]),
            ("3.4", "Pre-Load Started", CASES[1]["first"]),
            ("3.4", "Maintenance Started", CASES[1]["first"]))


def require(ok):
    if not ok:
        raise ValueError("ZZZ latest dedicated rehearsal held")


async def official_notice(fetcher, game, case):
    full = await hoyolab._full_post(fetcher, game.hoyolab_gid, case["id"])
    require(isinstance(full, dict) and str((full.get("user") or {}).get("uid")) == "219270333")
    post = full.get("post") or {}
    require(str(post.get("post_id")) == case["id"] and str(post.get("game_id")) == "8"
            and post.get("subject") == case["title"] and type(post.get("created_at")) is int)
    text, links, images = hoyolab._post_text(post)
    require(bool(text))
    item = Item("hoyolab", "zzz", case["id"], "https://www.hoyolab.com/article/" + case["id"],
                case["title"], text, post["created_at"], images=images, links=links)
    extract = schedule.extract(game, item)
    require(extract is not None and extract.kind == "maintenance" and extract.version == case["version"])
    require(extract.fields.get("preinstall_ts") == ts(case["pre"])
            and extract.fields.get("maint_start_ts") == ts(case["start"])
            and extract.fields.get("maint_end_ts") == ts(case["start"]) + 5 * 3600)
    return item


class Boundary:
    def __init__(self, request):
        self.request, self.attempts, self.ids, self.held = request, 0, set(), False

    async def send(self, route, payload, **_kwargs):
        if self.held or self.attempts >= len(EXPECTED):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        version, heading, media = EXPECTED[self.attempts]
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        text = json.dumps(marked, ensure_ascii=False)
        if (route != ROUTE or validate_payload(marked) or NOTE not in text
                or f"[ZZZ - {version}] {heading}" not in text or "Servers Live" in text
                or payload_media_urls(marked) != {media}):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request(marked)
        except Exception:  # noqa: BLE001 - a transport exception could contain a webhook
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


async def exercise(fetcher, notices, boundary):
    game = load_games()["zzz"]
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "zzz",
                              "DISCORD_WEBHOOK_MAINTENANCE_ZZZ": ROUTE})
    for case, notice in zip(CASES, notices, strict=True):
        pre, start = ts(case["pre"]), ts(case["start"])
        version = case["version"]
        extract = schedule.extract(game, notice)
        require(extract is not None)
        override = {"launch_video": case["first"]}
        if "second" in case:
            override["phase2_media"] = {"reviewed": True, "video": case["second"],
                                         "observed_at": ts(case["later"])}
        with tempfile.TemporaryDirectory(prefix="zzz-latest-rehearsal-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            fields = {k: extract.fields[k] for k in ("preinstall_ts", "maint_start_ts", "maint_end_ts")}
            state.schedule_records("zzz")[version] = {"status": "posted", "data": {"version": version, **fields},
                                                       "prov": {k: [50, notice.published_ts] for k in fields}}
            state.save()
            async def step(clock, path=path, version=version, override=override, notice=notice):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=fetcher,
                          webhook=boundary, x=None, code_sources=None, now=clock,
                          overrides={"zzz": {version: override}}, versions={"zzz": {"pre": version}},
                          items={"zzz": [notice]})
                await maintenance.run(ctx)
                require(not ctx.errors and not ctx.warnings and not boundary.held)
                ctx.state.save()
            before = boundary.attempts
            await step(pre - 60)
            observed = max(pre + 60, notice.published_ts + 1)
            require(observed < start and observed - pre <= maintenance.ACTIVE_WINDOW_S)
            await step(observed)
            require(boundary.attempts == before + 1)
            await step(observed + 60)
            await step(start + 60)
            require(boundary.attempts == before + 2)
            await step(start + 120)
            # The scheduled end alone is never evidence of reopening.
            await step(start + 18060)
            require(boundary.attempts == before + 2)
            if "later" in case:
                await step(ts(case["later"]) + 60)
                require(boundary.attempts == before + 3)
                await step(ts(case["later"]) + 120)
                require(boundary.attempts == before + 3)
    require(boundary.attempts == len(EXPECTED) and not boundary.held)


async def sources(session):
    fetcher = Fetcher(session)
    game = load_games()["zzz"]
    notices = await asyncio.gather(*(official_notice(fetcher, game, c) for c in CASES))
    videos = {row[2] for row in EXPECTED}
    checks = await asyncio.gather(*(maintenance._verify_launch_video(fetcher, url, int(time.time()), cache={})
                                    for url in videos))
    require(all(checks))
    print("::notice title=ZZZ source preflight::official 3.3 and 3.4 notices and three video signatures verified; "
          "availability at simulated time and playback not proven", flush=True)
    return notices, HistoricalFetcher(videos, fetcher.media_prefixes)


async def verify_route(session):
    news = os.environ.get("DISCORD_WEBHOOK_NEWS_ZZZ", "").strip()
    hook = os.environ.get("DISCORD_WEBHOOK_MAINTENANCE_ZZZ", "").strip()
    bot = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    require(bool(bot) and routes.WEBHOOK.fullmatch(news) and routes.WEBHOOK.fullmatch(hook))
    a, b = await asyncio.gather(routes.read_json(session, news), routes.read_json(session, hook))
    channel = a.get("channel_id") if isinstance(a, dict) else None
    require(isinstance(channel, str) and channel.isdecimal() and isinstance(b, dict) and b.get("channel_id") == channel)
    details = await routes.read_json(session, f"https://discord.com/api/v10/channels/{channel}",
                                     headers={"Authorization": f"Bot {bot}"})
    require(isinstance(details, dict) and details.get("name") in {"zzz-news", "🏭┊zzz-news"})
    return hook


async def main(preview):
    if not preview:
        require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        notices, fetcher = await sources(session)
        count = 0
        async def fake(_payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))
        await exercise(fetcher, notices, Boundary(fake))
        print("::notice title=ZZZ planner preflight::five simulated-clock cards; replay none; no Discord", flush=True)
        if preview:
            return
        hook = await verify_route(session)
        async def send(payload):
            await asyncio.sleep(1.25)
            async with session.post(hook, params={"with_components": "true", "wait": "true"}, json=payload,
                                    allow_redirects=False, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)
        await exercise(fetcher, notices, Boundary(send))
        print("::notice title=ZZZ dedicated delivery::five silent TEST posts confirmed; replay none; "
              "simulated clock/state; no servers-live claim", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await verify_route(session)
            print("::notice title=ZZZ route::news and maintenance routes resolve to dedicated ZZZ channel")
        asyncio.run(check())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: zzz_latest_dedicated_delivery.py [--preview|--check-route]")
