"""One-shot production-planner ZZZ history rehearsal, with isolated state and silent labels.

The official notice clocks are historical. User-identified media are not an official
version/phase mapping, and the later observation clocks are simulated. A fresh permanent
claim is pushed before any Discord send; ambiguous outcomes hold the whole rehearsal.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, schedule  # noqa: E402
from gamexpress.candidate_news_runner import _origin_is_authority  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import hoyolab  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import dedicated_channel_rehearsal as claim_tool  # noqa: E402
from tools import dedicated_routes_probe as routes  # noqa: E402

LOCK = "tools/zzz_historical_delivery_lock.json"
ROUTE = "https://discord.com/api/webhooks/333333333333333333/test"
NOTE = ("🧪 HISTORICAL TEST — not an announcement; official notice times, simulated clock/state; "
        "media user-identified, later observation simulated")
PREFIX = "https://fastcdn.hoyoverse.com/static-resource-v2/2026/"
CASES = (
    {"version": "3.1", "id": "46015487", "name": "The Long Goodbye", "pre": "2026-07-27T04:00:00",
     "start": "2026-07-28T22:00:00", "later": "2026-08-17T12:00:00",
     "first": PREFIX + "07/27/ac4360ca5c3247dd5630ecb5a261d9ca_2272221460347633592.webm",
     "second": PREFIX + "08/17/f1ca2e4158a18b4a770bb956a07f8ea8_823680119809509683.webm"},
    {"version": "3.2", "id": "46604333", "name": "Their Secret Histories", "pre": "2026-09-07T04:00:00",
     "start": "2026-09-08T22:00:00", "later": "2026-09-28T12:00:00",
     "first": PREFIX + "09/07/4cce94f51e9c284d57aca5b1e8eb4402_2004184150440516738.webm",
     "second": PREFIX + "09/28/b0a00690fb2c2a6b8d475a281bfd676d_1399158587140561816.webm"},
)


def ts(value):
    return int(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp())


def require(value):
    if not value:
        raise ValueError("historical rehearsal held")


async def official_notice(fetcher, game, case):
    full = await hoyolab._full_post(fetcher, game.hoyolab_gid, case["id"])
    require(isinstance(full, dict) and str((full.get("user") or {}).get("uid")) == "219270333")
    post = full.get("post") or {}
    require(str(post.get("post_id")) == case["id"] and str(post.get("game_id")) == "8")
    title = post.get("subject") or ""
    require(title == f'Version {case["version"]} "{case["name"]}" Pre-Download & Update Notice')
    text, links, images = hoyolab._post_text(post)
    require(type(post.get("created_at")) is int and post["created_at"] > 0 and bool(text))
    item = Item("hoyolab", "zzz", case["id"], f'https://www.hoyolab.com/article/{case["id"]}',
                title, text, post["created_at"], images=images, links=links)
    extract = schedule.extract(game, item)
    require(extract is not None and extract.kind == "maintenance" and extract.version == case["version"])
    require(extract.fields.get("preinstall_ts") == ts(case["pre"])
            and extract.fields.get("maint_start_ts") == ts(case["start"])
            and extract.fields.get("maint_end_ts") == ts(case["start"]) + 5 * 3600)
    return item


class HistoricalFetcher:
    """Deliberately no current launcher/gateway data in an historical replay."""
    def __init__(self, verified, prefixes=None):
        self.verified = set(verified)
        if prefixes is not None:
            self.media_prefixes = prefixes

    async def get_json(self, *_args, **_kwargs):
        return None

    async def verify_media(self, url):
        return url in self.verified


class Boundary:
    """Exact six payloads, no edits/retries/pings; stop on any uncertain response."""
    def __init__(self, request):
        self.request = request
        self.attempts = 0
        self.ids = set()
        self.held = False

    async def send(self, route, payload, **_kwargs):
        if self.held or self.attempts >= 6:
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        case = CASES[self.attempts // 3]
        step = self.attempts % 3
        heading = ("Pre-Load Started", "Maintenance Started", "Phase 2 Dynamic Background")[step]
        expected_media = case["second"] if step == 2 else case["first"]
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        flat = json.dumps(marked, ensure_ascii=False)
        if (route != ROUTE or validate_payload(marked) or NOTE not in flat
                or f'[ZZZ - {case["version"]}] {heading}' not in flat
                or payload_media_urls(marked) != {expected_media}):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request(marked)
        except Exception:  # noqa: BLE001 — never print a webhook or retry uncertainty
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or not result.message_id
                or not result.message_id.isdecimal() or result.message_id in self.ids):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.ids.add(result.message_id)
        return result

    async def edit(self, *_args, **_kwargs):
        self.held = True
        return SendResult(False, 0, ambiguous=True)


async def exercise(boundary, fetcher, notices):
    game = load_games()["zzz"]
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "zzz",
                              "DISCORD_WEBHOOK_MAINTENANCE_ZZZ": ROUTE})
    for case, notice in zip(CASES, notices, strict=True):
        version = case["version"]
        pre, start, later = (ts(case[k]) for k in ("pre", "start", "later"))
        extract = schedule.extract(game, notice)
        require(extract is not None)
        with tempfile.TemporaryDirectory(prefix="zzz-history-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            fields = {k: extract.fields[k] for k in ("preinstall_ts", "maint_start_ts", "maint_end_ts")}
            state.schedule_records("zzz")[version] = {"status": "posted", "data": {"version": version, **fields},
                                                       "prov": {k: [50, notice.published_ts] for k in fields}}
            state.save()
            async def step(now, path=path, version=version, case=case, later=later, notice=notice):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=fetcher,
                          webhook=boundary, x=None, code_sources=None, now=now,
                          overrides={"zzz": {version: {"launch_video": case["first"], "phase2_media": {
                              "reviewed": True, "video": case["second"], "observed_at": later}}}},
                          versions={"zzz": {"pre": version}}, items={"zzz": [notice]})
                await maintenance.run(ctx)
                require(not ctx.errors and not ctx.warnings and not boundary.held)
                ctx.state.save()
            before = boundary.attempts
            await step(pre - 60)
            require(boundary.attempts == before)
            await step(pre + 60)
            require(boundary.attempts == before + 1)
            await step(pre + 120)
            require(boundary.attempts == before + 1)
            await step(start + 60)
            require(boundary.attempts == before + 2)
            await step(start + 120)
            require(boundary.attempts == before + 2)
            await step(later + 60)
            require(boundary.attempts == before + 3)
            await step(later + 120)
            require(boundary.attempts == before + 3)
    require(boundary.attempts == 6 and not boundary.held)


async def collect(session):
    real = Fetcher(session)
    game = load_games()["zzz"]
    notices = await asyncio.gather(*(official_notice(real, game, case) for case in CASES))
    urls = {case[k] for case in CASES for k in ("first", "second")}
    checks = await asyncio.gather(*(maintenance._verify_launch_video(real, url, ts("2026-11-27T00:00:00"), cache={})
                                    for url in urls))
    require(all(checks))
    print("::notice title=ZZZ source preflight::two official historical notices and four CDN video signatures verified; "
          "signatures do not establish phase, first availability or Discord playback", flush=True)
    return notices, HistoricalFetcher(urls, real.media_prefixes)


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
    require(isinstance(details, dict) and details.get("name") == "🏭┊zzz-news")
    print("::notice title=ZZZ route::verified development news and maintenance route to zzz-news", flush=True)
    return hook


async def main(preview=False):
    if not preview:
        require(os.environ.get("GITHUB_REPOSITORY") == "uesu/Game-Express"
                and os.environ.get("GITHUB_REF_NAME") == claim_tool.BRANCH
                and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
                and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
                and _origin_is_authority(ROOT, "uesu/Game-Express"))
    async with aiohttp.ClientSession(trust_env=False) as session:
        hook = await verify_route(session) if not preview else None
        notices, fetcher = await collect(session)
        counter = 0
        async def fake(payload):
            nonlocal counter
            counter += 1
            require(payload["allowed_mentions"] == {"parse": []} and not validate_payload(payload))
            return SendResult(True, 200, message_id=str(counter))
        await exercise(Boundary(fake), fetcher, notices)
        print("::notice title=ZZZ planner preview::six valid labelled cards; replay adds none; no send in preflight", flush=True)
        if preview:
            return
        claim_tool.LOCK = LOCK
        claim_tool.claim(os.environ.get("GITHUB_RUN_ID", ""))
        async def send(payload):
            await asyncio.sleep(1.25)
            async with session.post(hook, params={"with_components": "true", "wait": "true"}, json=payload,
                                    allow_redirects=False, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)
        boundary = Boundary(send)
        await exercise(boundary, fetcher, notices)
        print("::notice title=ZZZ historical delivery::six confirmed silent TEST posts; no replay posts; "
              "isolated state; later observation time simulated", flush=True)


async def self_test():
    notices = []
    for case in CASES:
        pre, start = (datetime.fromisoformat(case[k]).replace(tzinfo=timezone.utc) for k in ("pre", "start"))
        # Convert UTC fixture instants to the +08 notation used in the publisher notice.
        from datetime import timedelta
        pre, start = pre + timedelta(hours=8), start + timedelta(hours=8)
        body = (f'Version {case["version"]} is now available for pre-download.\n[Pre-Download Period]\n'
                f'{pre:%Y/%m/%d %H:%M} (UTC+8) – {start:%Y/%m/%d} 05:50 (UTC+8)\n'
                f'[Version Update Time]\n{start:%Y/%m/%d %H:%M} (UTC+8) : We estimate this will take five hours.')
        notices.append(Item("hoyolab", "zzz", case["id"], f'https://www.hoyolab.com/article/{case["id"]}',
                            f'Version {case["version"]} "{case["name"]}" Pre-Download & Update Notice',
                            body, ts(case["pre"]) - 60))
    count = 0
    async def fake(payload):
        nonlocal count
        count += 1
        require(NOTE in json.dumps(payload, ensure_ascii=False) and payload["allowed_mentions"] == {"parse": []})
        return SendResult(True, 200, message_id=str(count))
    fetcher = HistoricalFetcher({case[k] for case in CASES for k in ("first", "second")})
    await exercise(Boundary(fake), fetcher, notices)
    require(count == 6)
    bad = Boundary(lambda _payload: asyncio.sleep(0, result=SendResult(False, 0, ambiguous=True)))
    payload = mark_test({"flags": 32768, "components": [{"type": 17, "components": [
        {"type": 10, "content": "not a valid milestone"}]}]}, NOTE)
    require(not (await bad.send(ROUTE, payload)).ok and bad.held and bad.attempts == 0)
    from gamexpress.cards import maintenance_payload
    valid = maintenance_payload(load_games()["zzz"], "3.1", "preload", start_ts=ts(CASES[0]["pre"]),
                                media_url=CASES[0]["first"])
    calls = 0
    async def uncertain(_payload):
        nonlocal calls
        calls += 1
        return SendResult(False, 0, ambiguous=True)
    bad = Boundary(uncertain)
    require(not (await bad.send(ROUTE, valid)).ok and bad.held and calls == 1)
    require(not (await bad.send(ROUTE, valid)).ok and calls == 1)
    bad = Boundary(fake)
    require(not (await bad.send("https://example.invalid", valid)).ok and bad.held)
    print("PASS historical planner, strict route/media/order and no-ping boundary", flush=True)


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            asyncio.run(self_test())
        elif sys.argv[1:] == ["--preview"]:
            asyncio.run(main(preview=True))
        elif not sys.argv[1:]:
            asyncio.run(main())
        else:
            raise ValueError("invalid option")
    except Exception:  # noqa: BLE001 — credentials must never appear in workflow output
        print("::error title=ZZZ historical rehearsal held::Inspect run, permanent lock and channel; never retry blindly")
        raise SystemExit(1) from None
