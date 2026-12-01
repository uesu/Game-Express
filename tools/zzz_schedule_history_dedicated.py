"""Seven-version ZZZ schedule/mirror rehearsal with official X and HoYoLAB sources.

Uses production planner, isolated state and simulated time. Each pair starts from
an official program announcement and is edited in place from the matching update
notice. Strict main-only one-shot claim and route checks precede real delivery.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import schedule  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources.twitter import XClient  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import dedicated_routes_probe as routes  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402
from tools.zzz_historical_delivery import CASES as MIDDLE  # noqa: E402
from tools.zzz_historical_delivery import official_notice as middle_notice  # noqa: E402
from tools.zzz_latest_dedicated_delivery import CASES as LATEST  # noqa: E402
from tools.zzz_latest_dedicated_delivery import official_notice as latest_notice  # noqa: E402
from tools.zzz_older_source_delivery import CASES as OLDER  # noqa: E402
from tools.zzz_older_source_delivery import official_notice as older_notice  # noqa: E402
from tools.zzz_older_source_delivery import ts  # noqa: E402

PROFILE = "zzz-schedule-history-dedicated"
NOTE = "🧪 HISTORICAL TEST — official sources; simulated clock/state; not a live announcement"
PRIMARY = "https://discord.com/api/webhooks/333333333333333331/test"
MIRROR = "https://discord.com/api/webhooks/333333333333333332/test"
PROGRAM_IDS = ("2031943265809805636", "2046076392454885630", "2061296680616579431",
               "2076516974369055014", "2091737263398862915", "2106957553435312559",
               "2122177844079988868")
CASES = (*OLDER, *MIDDLE, *LATEST)
MAX_POSTS = len(CASES) * 2


def require(ok):
    if not ok:
        raise ValueError("ZZZ historical schedule rehearsal held")


class Boundary:
    def __init__(self, request):
        self.request, self.sends, self.edits, self.ids, self.held = request, [], [], {}, False

    async def call(self, method, route, payload, mid=None):
        if (self.held or route not in (PRIMARY, MIRROR) or method not in ("POST", "PATCH")
                or (method == "POST" and len(self.sends) >= MAX_POSTS)
                or (method == "PATCH" and (len(self.edits) >= MAX_POSTS or self.ids.get(mid) != route))):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        flat = json.dumps(marked, ensure_ascii=False)
        if validate_payload(marked) or NOTE not in flat or "Special Program" not in flat or "Zenless Zone Zero" not in flat:
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        try:
            result = await self.request(method, route, marked, mid)
        except Exception:  # noqa: BLE001 - transport exceptions may contain a secret
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or (method == "POST" and
                (not isinstance(result.message_id, str) or not result.message_id.isdecimal()
                 or result.message_id in self.ids))):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        if method == "POST":
            self.ids[result.message_id] = route
            self.sends.append((route, marked, result.message_id))
        else:
            self.edits.append((route, marked, mid))
        return result

    async def send(self, route, payload, **_kwargs):
        return await self.call("POST", route, payload)

    async def edit(self, route, mid, payload):
        return await self.call("PATCH", route, payload, mid)


async def sources(session):
    game = load_games()["zzz"]
    fetcher = Fetcher(session)
    x = XClient(fetcher, load_settings({}))
    tweets = await asyncio.gather(*(x.tweet(tid, "ZZZ_EN") for tid in PROGRAM_IDS))
    programs = []
    for tid, case, tweet in zip(PROGRAM_IDS, CASES, tweets, strict=True):
        require(isinstance(tweet, dict) and str(tweet.get("author") or "").lower() == "zzz_en"
                and type(tweet.get("ts")) is int and bool(tweet.get("text")))
        item = Item("x", "zzz", tid, "https://x.com/ZZZ_EN/status/" + tid, "", tweet["text"], tweet["ts"],
                    images=tweet.get("photos") or [], links=tweet.get("links") or [])
        extract = schedule.extract(game, item)
        require(extract is not None and extract.kind == "program" and extract.version == case["version"]
                and extract.fields.get("program_ts") and item.published_ts < extract.fields["program_ts"])
        programs.append(item)
    coros = [older_notice(fetcher, game, c) for c in OLDER] + [middle_notice(fetcher, game, c) for c in MIDDLE] + [
        latest_notice(fetcher, game, c) for c in LATEST]
    notices = await asyncio.gather(*coros)
    print("::notice title=ZZZ schedule source preflight::seven official program details and seven official notices "
          "verified; simulated historical clocks", flush=True)
    return programs, notices


async def exercise(programs, notices, boundary):
    game = load_games()["zzz"]
    settings = load_settings({"ONLY": "schedule", "DISCORD_WEBHOOK_SCHEDULE": PRIMARY,
                              "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ZZZ": MIRROR,
                              "COUNTDOWN_ESTIMATES": "0", "PROGRAM_MEDIA": "0", "BANNER_FEED": "0",
                              "BANNER_SEARCH": "0", "BANNER_CALENDAR": "0", "GACHA_WIKI": "0"})
    for program, notice, case in zip(programs, notices, CASES, strict=True):
        extract = schedule.extract(game, program)
        require(extract is not None and extract.version == case["version"] and extract.fields.get("program_ts"))
        air = extract.fields["program_ts"]
        before = max(program.published_ts + 1, air - 3600)
        latest = max(notice.published_ts + 60, air + 60)
        require(before < air and latest < ts(case["start"]))
        with tempfile.TemporaryDirectory(prefix="zzz-schedule-history-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            state.mark_bootstrapped("schedule", "zzz")
            state.save()
            async def step(clock, items, path=path):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=None, webhook=boundary,
                          x=None, code_sources=None, overrides={}, now=clock, versions={"zzz": {}},
                          items={"zzz": list(items)}, reachable={"zzz": True})
                await schedule.run(ctx)
                require(not ctx.errors and not ctx.warnings and not boundary.held)
                ctx.state.save()
                return ctx
            sends, edits = len(boundary.sends), len(boundary.edits)
            first = await step(before, [program])
            require(len(boundary.sends) == sends + 2 and len(boundary.edits) == edits)
            entry = first.state.schedule_records("zzz").get(case["version"]) or {}
            original_ids = {entry.get("message_id"), entry.get("mirror_message_id")}
            require(None not in original_ids and len(original_ids) == 2)
            await step(before + 1, [program])
            require(len(boundary.sends) == sends + 2 and len(boundary.edits) == edits)
            updated = await step(latest, [notice])
            require(len(boundary.sends) == sends + 2 and len(boundary.edits) == edits + 2
                    and {r[2] for r in boundary.edits[edits:]} == original_ids)
            entry = updated.state.schedule_records("zzz").get(case["version"]) or {}
            data = entry.get("data") or {}
            require(data.get("program_ts") == air and data.get("source_url") == program.url
                    and data.get("maint_start_ts"))
            await step(latest + 60, [notice])
            require(len(boundary.sends) == sends + 2 and len(boundary.edits) == edits + 2)
    require(len(boundary.sends) == MAX_POSTS and len(boundary.edits) == MAX_POSTS and not boundary.held)


async def verify_routes(session):
    bot = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    values = {PRIMARY: os.environ.get("DISCORD_WEBHOOK_SCHEDULE", "").strip(),
              MIRROR: os.environ.get("DISCORD_WEBHOOK_SCHEDULE_MIRROR_ZZZ", "").strip()}
    news = os.environ.get("DISCORD_WEBHOOK_NEWS_ZZZ", "").strip()
    require(bool(bot) and all(routes.WEBHOOK.fullmatch(hook) for hook in (*values.values(), news)))
    primary, mirror, news_info = await asyncio.gather(*(routes.read_json(session, hook)
                                                       for hook in (values[PRIMARY], values[MIRROR], news)))
    p = primary.get("channel_id") if isinstance(primary, dict) else None
    m = mirror.get("channel_id") if isinstance(mirror, dict) else None
    require(isinstance(p, str) and p.isdecimal() and isinstance(m, str) and m.isdecimal() and p != m
            and isinstance(news_info, dict) and news_info.get("channel_id") == m)
    a, b = await asyncio.gather(*(routes.read_json(session, f"https://discord.com/api/v10/channels/{cid}",
                                                  headers={"Authorization": f"Bot {bot}"}) for cid in (p, m)))
    require(isinstance(a, dict) and a.get("name") in {"schedule", "🥮┊schedule"}
            and isinstance(b, dict) and b.get("name") in {"zzz-news", "🏭┊zzz-news"})
    return values


async def main(preview):
    if not preview:
        require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == PROFILE)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        programs, notices = await sources(session)
        count = 0
        async def fake(method, route, payload, mid):
            nonlocal count
            if method == "POST":
                count += 1
                mid = str(count)
            return SendResult(True, 200, message_id=mid)
        await exercise(programs, notices, Boundary(fake))
        print("::notice title=ZZZ schedule planner preview::14 fake posts and 14 same-message edits; replay none; "
              "no Discord", flush=True)
        if preview:
            return
        hooks = await verify_routes(session)
        async def send(method, route, payload, mid):
            await asyncio.sleep(1.25)
            hook = hooks[route]
            url = hook if method == "POST" else hook + "/messages/" + mid
            async with session.request(method, url, params={"with_components": "true", "wait": "true"}, json=payload,
                                       allow_redirects=False, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)
        await exercise(programs, notices, Boundary(send))
        print("::notice title=ZZZ schedule delivery::14 silent TEST posts and 14 same-message edits confirmed; "
              "simulated clocks/state; replay none", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await verify_routes(session)
            print("::notice title=ZZZ schedule routes::schedule primary and ZZZ mirror verified distinct")
        asyncio.run(check())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: zzz_schedule_history_dedicated.py [--preview|--check-route]")
