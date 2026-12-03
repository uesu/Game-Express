"""One-shot bounded dedicated-channel source-backed rehearsal, not production automation.

Uses fresh temporary state and real public-source reads; historical media automation
is replayed on a synthetic clock. A separate permanent branch claim precedes sends.
Never retry after an ambiguous request or reset a claimed lock.
"""
from __future__ import annotations

import asyncio
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, runner, schedule  # noqa: E402
from gamexpress.candidate_news_runner import _origin_is_authority  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_overrides, load_settings  # noqa: E402
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import NTE_REVIEWED_VIDEO  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import dedicated_channel_rehearsal as dedicated  # noqa: E402
from tools import dedicated_routes_probe as routes  # noqa: E402
from tools import f4_automation_private as f4  # noqa: E402
from tools import live_data_channel_test as preview  # noqa: E402
from tools.new_games_runtime_probe import NoNetworkWebhook, setup  # noqa: E402

LOCK = "tools/live_dedicated_delivery_lock.json"
NOTE = preview.NOTE
MAX_POSTS = 24


def require(ok):
    if not ok:
        raise ValueError("live dedicated rehearsal held")


class Transport:
    """Allowlisted routes, labelled/silent payloads, single attempt, same-run edits only."""
    def __init__(self, hooks, request):
        self.hooks, self.request, self.ids = hooks, request, {}
        self.posts = self.patches = 0
        self.held = False

    async def call(self, method, key, payload, mid=None):
        marked = mark_test(payload, NOTE)
        for container in marked.get("components") or []:
            for child in container.get("components") or []:
                if isinstance(child, dict) and child.get("type") == 10 and "PRIVATE TEST" in child.get("content", ""):
                    child["content"] = "-# " + NOTE
        marked["allowed_mentions"] = {"parse": []}
        if (self.held or key not in self.hooks or method not in ("POST", "PATCH") or validate_payload(marked)
                or NOTE not in json.dumps(marked, ensure_ascii=False)
                or (method == "POST" and self.posts >= MAX_POSTS)
                or (method == "PATCH" and (self.patches >= 6 or self.ids.get(mid) != key))):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        try:
            result = await self.request(method, self.hooks[key], marked, mid)
        except Exception:  # noqa: BLE001 — credentials may appear in exceptions; hold without retry
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or (method == "POST" and
                (not result.message_id or not result.message_id.isdecimal() or result.message_id in self.ids))):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        if method == "POST":
            self.ids[result.message_id] = key
            self.posts += 1
        else:
            self.patches += 1
        return result


async def historical_program_planner(transport, games, program_items):
    """Real schedule planner on fetched announcements, with an explicitly simulated clock."""
    from tools import new_games_private_delivery as schedule_test

    sent = 0
    for key, item in program_items.items():
        game = games[key]
        extract = schedule.extract(game, item)
        require(extract is not None and extract.kind == "program")
        air = extract.fields["program_ts"]
        clock = max(item.published_ts + 1, air - 3600)
        require(clock < air)
        game = replace(game, enabled=True, codes={**game.codes, "codes_only": False})
        mirror = schedule_test.NTE if key == "nte" else schedule_test.ENDFIELD
        settings = load_settings({"ONLY": "schedule", "DISCORD_WEBHOOK_SCHEDULE": schedule_test.PRIMARY,
            f"DISCORD_WEBHOOK_SCHEDULE_MIRROR_{key.upper()}": mirror,
            "COUNTDOWN_ESTIMATES": "0", "PROGRAM_MEDIA": "0", "BANNER_FEED": "0",
            "BANNER_SEARCH": "0", "BANNER_CALENDAR": "0", "GACHA_WIKI": "0"})
        class Boundary(dedicated.ScheduleBoundary):
            async def _call(self, method, route, payload, mid=None):
                payload = mark_test(payload, NOTE + " • HISTORICAL PROGRAM, SIMULATED CLOCK AND STATE")
                return await super()._call(method, route, payload, mid)
        boundary = Boundary(transport)
        with tempfile.TemporaryDirectory(prefix="historical-program-test-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            state.mark_bootstrapped("schedule", key)
            state.save()
            async def step(now, settings=settings, game=game, path=path, boundary=boundary, key=key, item=item):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=None,
                          webhook=boundary, x=None, code_sources=None, overrides={}, now=now,
                          versions={key: {}}, items={key: [item]}, reachable={key: True})
                await schedule.run(ctx)
                require(not ctx.errors and not ctx.warnings and not transport.held)
                ctx.state.save()
                return ctx
            result = await step(clock)
            require(len(boundary.sends) == 2 and not boundary.edits)
            # An unnumbered Endfield announcement must not become a guessed 2.0.
            if key == "endfield":
                require(all(not str(v).startswith("2.0") for v in result.state.schedule_records(key)))
            await step(clock + 1)
            require(len(boundary.sends) == 2 and not boundary.edits)
            sent += 2
    print(f"::notice title=Historical schedule planner::{sent} primary/mirror posts; replay adds none; "
          "fetched official posts with simulated clock/state")
    return sent


async def current_endfield_f4(transport, fetcher, games, overrides):
    """Run the real maintenance planner with reviewed 1.7 media and a synthetic time/state."""
    name = "Meeting You in the World o'Shrooms"
    ver = "name:" + name
    row = overrides.get("endfield", {}).get("_reviewed_launch_media", {}).get(name, {})
    video = row.get("launch_video", "")
    require(row.get("reviewed") is True and video
            and await maintenance._verify_launch_video(fetcher, video, 1800000000, cache={}))
    active = replace(games["endfield"], enabled=True, codes={**games["endfield"].codes, "codes_only": False})
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "endfield",
                              "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD": f4.END_ROUTE})
    start = 1800000000  # artificial: publisher did not report a preload start
    catalogue = {"endfield": {"_reviewed_launch_media": {name: row}}}
    class Boundary:
        def __init__(self):
            self.sends = 0
        async def send(self, route, payload, **_kwargs):
            require(route == f4.END_ROUTE and payload_media_urls(payload) == {video})
            payload = mark_test(payload, NOTE + " • SIMULATED CLOCK AND STATE")
            result = await transport.call("POST", "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD", payload)
            if result.ok:
                self.sends += 1
            return result
    boundary = Boundary()
    with tempfile.TemporaryDirectory(prefix="current-f4-test-") as tmp:
        path = Path(tmp) / "state.json"
        state = State.load(path)
        state.schedule_records("endfield")[ver] = {"status": "posted", "data": {"version": ver,
            "preinstall_ts": start, "maint_start_ts": start + 4 * 86400},
            "prov": {"preinstall_ts": [50, 1], "maint_start_ts": [50, 1]}}
        state.save()
        async def step(now):
            ctx = Ctx(settings=settings, games=[active], state=State.load(path), fetcher=fetcher,
                      webhook=boundary, x=None, code_sources=None, overrides=catalogue, now=now,
                      versions={"endfield": {}}, items={"endfield": []})
            await maintenance.run(ctx)
            require(not ctx.errors and not ctx.warnings and not transport.held)
            ctx.state.save()
        await step(start - 60)
        require(boundary.sends == 0)
        await step(start + 1)
        require(boundary.sends == 1)
        await step(start + 10)
        require(boundary.sends == 1)



async def previous_f4(transport, fetcher):
    async def request(payload):
        route = f4.EXPECTED[boundary.attempts - 1][0]
        key = "DISCORD_WEBHOOK_MAINTENANCE_NTE" if route == f4.NTE_ROUTE else "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD"
        # PrivateBoundary already marks its payload; replace its note with a
        # prominent simulation label while retaining the common test marker.
        for container in payload.get("components") or []:
            for child in container.get("components") or []:
                if child.get("type") == 10 and "PRIVATE TEST" in child.get("content", ""):
                    child["content"] = "-# " + NOTE + " • SIMULATED CLOCK AND STATE"
        return await transport.call("POST", key, payload)
    boundary = f4.PrivateBoundary(request)
    await f4.exercise(boundary, fetcher, report=False)
    require(len(boundary.sends) == 2 and boundary.attempts == 2 and not transport.held)



async def collect(session):
    """Fetch and validate all direct payloads before claiming or sending."""
    with tempfile.TemporaryDirectory(prefix="live-dedicated-data-") as tmp:
        games, settings = setup(Path(tmp) / "state.json")
        settings = replace(settings, lookback_hours=24 * 35)
        overrides = load_overrides()
        with patch.object(runner, "WebhookClient", NoNetworkWebhook):
            ctx = await runner.run_once(settings, games_all=games, overrides=overrides, session=session)
        require(not ctx.errors)
        payloads = await preview.prepare(ctx, games, settings, overrides, include_program_previews=False)
        programs = {}
        for key, (account, tid) in preview.PROGRAMS.items():
            tweet = await ctx.x.tweet(tid, account)
            if (isinstance(tweet, dict) and str(tweet.get("author") or "").lower() == account.lower()
                    and type(tweet.get("ts")) is int and tweet["ts"] > 0 and tweet.get("text")):
                item = Item("x", key, tid, f"https://x.com/{account}/status/{tid}", "", tweet["text"],
                            tweet["ts"], images=tweet.get("photos") or [], links=tweet.get("links") or [])
                entry = schedule.extract(games[key], item)
                if entry and entry.kind == "program" and entry.fields.get("program_ts"):
                    programs[key] = item
        require(len(payloads) + 2 * len(programs) <= MAX_POSTS - 3)
        for _, payload in payloads:
            require(not validate_payload(mark_test(payload, NOTE)))
        for url in (NTE_REVIEWED_VIDEO, f4.END1, f4.END2):
            require(await maintenance._verify_launch_video(ctx.fetcher, url, ctx.now, cache={}))
        row = overrides["endfield"]["_reviewed_launch_media"]["Meeting You in the World o'Shrooms"]
        require(row.get("reviewed") is True and await maintenance._verify_launch_video(
            ctx.fetcher, row.get("launch_video", ""), ctx.now, cache={}))
        print(f"::notice title=Prepared live-data test::{len(payloads)} valid source-backed cards; "
              "up to four additional synthetic-clock planner cards; source claims not redemption evidence")
        return payloads, games, overrides, ctx.fetcher, programs


async def main(*, dry=False):
    if not dry:
        require(os.environ.get("GITHUB_REPOSITORY") == "uesu/Game-Express"
                and os.environ.get("GITHUB_REF_NAME") == dedicated.BRANCH
                and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
                and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
                and _origin_is_authority(ROOT, "uesu/Game-Express"))
        with redirect_stdout(io.StringIO()) as route_log:
            verified = await routes.run()
        if verified:
            print(route_log.getvalue())
        require(verified == 0)
        print("::notice title=Dedicated routes::game and schedule channel metadata verified")
        hooks = {key: os.environ.get(key, "").strip() for key in routes.NAMES if key != "FEATURE3_TEST_WEBHOOK"}
        require(all(routes.WEBHOOK.fullmatch(url) for url in hooks.values()))
    async with aiohttp.ClientSession(trust_env=False) as session:
        payloads, games, overrides, fetcher, programs = await collect(session)
        if dry:
            calls = 0
            async def fake(method, hook, payload, mid):
                nonlocal calls
                require(method == "POST" and hook in routes.NAMES and mid is None)
                require(payload.get("allowed_mentions") == {"parse": []} and not validate_payload(payload))
                calls += 1
                return SendResult(True, 200, message_id=str(calls))
            transport = Transport({k: k for k in routes.NAMES if k != "FEATURE3_TEST_WEBHOOK"}, fake)
            for key, payload in payloads:
                require((await transport.call("POST", key, payload)).ok)
            scheduled = await historical_program_planner(transport, games, programs)
            await previous_f4(transport, fetcher)
            await current_endfield_f4(transport, fetcher, games, overrides)
            require(calls == len(payloads) + scheduled + 3 and not transport.held)
            print(f"::notice title=Read-only preflight::{calls} payloads validated, planner replay adds none; "
                  "fake Discord only; no claims")
            return
        dedicated.LOCK = LOCK
        dedicated.claim(os.environ.get("GITHUB_RUN_ID", ""))
        async def request(method, hook, payload, mid):
            await asyncio.sleep(1.25)
            url = hook + (f"/messages/{mid}" if mid else "")
            params = {"with_components": "true", **({"wait": "true"} if method == "POST" else {})}
            async with session.request(method, url, params=params, json=payload, allow_redirects=False,
                                       timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                body = await response.json(content_type=None)
                return SendResult(True, response.status, message_id=str(body.get("id") or "") if isinstance(body, dict) else None)
        transport = Transport(hooks, request)
        for key, payload in payloads:
            require((await transport.call("POST", key, payload)).ok)
        scheduled = await historical_program_planner(transport, games, programs)
        await previous_f4(transport, fetcher)
        await current_endfield_f4(transport, fetcher, games, overrides)
        print("::notice title=Feature 4 planner::three posts and replay adds none; "
              "reviewed Endfield 1.6 and 1.7 media; synthetic timing/state; NTE is maintenance-only")
        require(not transport.held and transport.posts == len(payloads) + scheduled + 3 and transport.patches == 0)
        print(f"::notice title=Live dedicated rehearsal::{transport.posts} confirmed silent TEST posts; "
              "no edits or production state; source cards plus simulated-clock planner replays")


async def self_test():
    n = 0
    async def send(method, hook, payload, mid):
        nonlocal n
        assert payload["allowed_mentions"] == {"parse": []} and NOTE in json.dumps(payload, ensure_ascii=False)
        assert not validate_payload(payload)
        n += 1
        return SendResult(True, 200, message_id=str(n))
    hooks = {k: k for k in routes.NAMES if k != "FEATURE3_TEST_WEBHOOK"}
    transport = Transport(hooks, send)
    await previous_f4(transport, f4.FixtureFetcher())
    assert transport.posts == 2
    from gamexpress.config import load_games
    overrides = load_overrides()
    current = overrides["endfield"]["_reviewed_launch_media"]["Meeting You in the World o'Shrooms"]["launch_video"]
    class CurrentFetcher(f4.FixtureFetcher):
        async def verify_media(self, url):
            return url == current or await super().verify_media(url)
    await current_endfield_f4(transport, CurrentFetcher(), load_games(), overrides)
    assert transport.posts == 3
    programs = {
        "nte": Item("x", "nte", "1", "https://x.com/NTE_GL/status/1", "",
                    'NTE Version 1.5 Preview Special Program airs October 28, 2026 at 19:30 (UTC+8).',
                    1793000000),
        "endfield": Item("x", "endfield", "2", "https://x.com/AKEndfield/status/2", "",
                         'Arknights: Endfield New Version & 2.0 Reveal Special Program will air '
                         'on Nov. 21 at 19:30 (UTC+8).', 1794798004),
    }
    assert await historical_program_planner(transport, load_games(), programs) == 4
    assert transport.posts == 7
    payload = {"flags": 32768, "components": [{"type": 17, "components": [{"type": 10, "content": "test"}]}]}
    bad = Transport(hooks, send)
    assert not (await bad.call("POST", "not-allowlisted", payload)).ok and bad.held
    calls = []
    async def uncertain(*_args):
        calls.append(True)
        return SendResult(False, 0, ambiguous=True)
    bad = Transport(hooks, uncertain)
    assert not (await bad.call("POST", "DISCORD_WEBHOOK_SCHEDULE", payload)).ok
    assert not (await bad.call("POST", "DISCORD_WEBHOOK_SCHEDULE", payload)).ok and len(calls) == 1
    bad = Transport(hooks, send)
    assert not (await bad.call("PATCH", "DISCORD_WEBHOOK_SCHEDULE", payload, "1")).ok
    bad = Transport(hooks, send)
    bad.posts = MAX_POSTS
    assert not (await bad.call("POST", "DISCORD_WEBHOOK_SCHEDULE", payload)).ok
    print("PASS isolated historical planner replay and fail-closed delivery guards")


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            asyncio.run(self_test())
        elif sys.argv[1:] == ["--preview"]:
            asyncio.run(main(dry=True))
        elif not sys.argv[1:]:
            asyncio.run(main())
        else:
            raise ValueError("invalid option")
    except Exception:  # noqa: BLE001 — never emit credentials or retry uncertainty
        print("::error title=Live dedicated rehearsal held::Inspect lock, run, and channels; never retry blindly")
        raise SystemExit(1) from None
