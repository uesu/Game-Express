"""One-shot historical NTE/Endfield living-card rehearsal on dedicated channels.

The real schedule planner posts official program announcements, then edits the same
messages using later official update notices. Clocks/state are simulated and isolated.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
import time
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import schedule  # noqa: E402
from gamexpress.candidate_news_runner import _origin_is_authority  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_overrides, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import new_schedule, twitter  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import dedicated_channel_rehearsal as claim_tool  # noqa: E402
from tools import dedicated_routes_probe as routes  # noqa: E402
from tools import new_games_private_delivery as route  # noqa: E402

LOCK = "tools/combined_schedule_delivery_lock.json"
NOTE = "🧪 HISTORICAL TEST — official source data; simulated clock and state; not an announcement"
PROGRAMS = {"nte": ("NTE_GL", "2113193643674681498"),
            "endfield": ("AKEndfield", "2122162758519025850")}
NTE_NOTICE = "https://nte.perfectworld.com/en/article/news/gamenews/20261109/264948.html"
END_NOTICE = "https://endfield.gryphline.com/en-us/news/3835"
END_NOTES = "https://endfield.gryphline.com/en-us/news/0740"
HOOK_NAMES = {route.PRIMARY: "DISCORD_WEBHOOK_SCHEDULE", route.NTE: "DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE",
              route.ENDFIELD: "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD"}


def require(ok):
    if not ok:
        raise ValueError("combined schedule rehearsal held")


def timestamp(value):
    return int(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp())


class Boundary:
    """Only four new posts and four edits to their same-run IDs, all silent."""
    def __init__(self, request):
        self.request = request
        self.sends, self.edits, self.ids = [], [], {}
        self.held = False

    async def _call(self, method, fake_route, payload, mid=None):
        if (self.held or fake_route not in HOOK_NAMES or method not in ("POST", "PATCH")
                or (method == "POST" and len(self.sends) >= 4)
                or (method == "PATCH" and (len(self.edits) >= 4 or self.ids.get(mid) != fake_route))):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        flat = json.dumps(marked, ensure_ascii=False)
        wrong_game = ((fake_route == route.NTE and "Neverness to Everness" not in flat)
                      or (fake_route == route.ENDFIELD and "Arknights: Endfield" not in flat))
        if validate_payload(marked) or NOTE not in flat or "Special Program" not in flat or wrong_game:
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        try:
            result = await self.request(method, HOOK_NAMES[fake_route], marked, mid)
        except Exception:  # noqa: BLE001 — secret-bearing errors must not reach logs
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or (method == "POST" and
                (not result.message_id or not result.message_id.isdecimal() or result.message_id in self.ids))):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        if method == "POST":
            self.ids[result.message_id] = fake_route
            self.sends.append((fake_route, marked, result.message_id))
        else:
            self.edits.append((fake_route, marked, mid))
        return result

    async def send(self, fake_route, payload, **_kwargs):
        return await self._call("POST", fake_route, payload)

    async def edit(self, fake_route, mid, payload):
        return await self._call("PATCH", fake_route, payload, mid)


async def exercise(boundary, programs, notices):
    games = load_games()
    settings = load_settings({"ONLY": "schedule", "DISCORD_WEBHOOK_SCHEDULE": route.PRIMARY,
                              "DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE": route.NTE,
                              "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD": route.ENDFIELD,
                              "COUNTDOWN_ESTIMATES": "0", "PROGRAM_MEDIA": "0", "BANNER_FEED": "0",
                              "BANNER_SEARCH": "0", "BANNER_CALENDAR": "0", "GACHA_WIKI": "0"})
    overrides = load_overrides()
    for key in ("nte", "endfield"):
        game = replace(games[key], enabled=True, codes={**games[key].codes, "codes_only": False})
        program = programs[key]
        extract = schedule.extract(game, program)
        require(extract is not None and extract.kind == "program" and extract.fields.get("program_ts"))
        air = extract.fields["program_ts"]
        before = max(program.published_ts + 1, air - 3600)
        require(before < air)
        latest_notice = max((post.published_ts or post.reference_ts) for post in notices[key]) + 3600
        require(latest_notice > air)
        with tempfile.TemporaryDirectory(prefix="combined-schedule-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            state.mark_bootstrapped("schedule", key)
            state.save()
            async def step(now, posts, game=game, path=path, key=key):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=None,
                          webhook=boundary, x=None, code_sources=None, overrides=overrides, now=now,
                          versions={key: {}}, items={key: posts}, reachable={key: True})
                await schedule.run(ctx)
                require(not ctx.errors and not ctx.warnings and not boundary.held)
                ctx.state.save()
                return ctx
            npost, nedit = len(boundary.sends), len(boundary.edits)
            posted = await step(before, [program])
            require(len(boundary.sends) == npost + 2 and len(boundary.edits) == nedit)
            first = list(posted.state.schedule_records(key).values())
            require(len(first) == 1 and first[0].get("message_id") and first[0].get("mirror_message_id"))
            original_ids = {first[0]["message_id"], first[0]["mirror_message_id"]}
            await step(before + 1, [program])
            require(len(boundary.sends) == npost + 2 and len(boundary.edits) == nedit)
            updated = await step(latest_notice, notices[key])
            require(len(boundary.sends) == npost + 2 and len(boundary.edits) == nedit + 2)
            require({entry[2] for entry in boundary.edits[nedit:]} == original_ids)
            records = updated.state.schedule_records(key)
            require(len(records) == 1)
            ver, record = next(iter(records.items()))
            data = record.get("data") or {}
            expected = "1.5" if key == "nte" else "program:1795260600"
            require(ver == expected and data.get("program_ts") == air and data.get("source_url") == program.url)
            require(type(data.get("maint_start_ts")) is int)
            rendered = json.dumps([entry[1] for entry in boundary.edits[nedit:]], ensure_ascii=False)
            if key == "nte":
                require("Version 1.5 Special Program" in rendered and "Elyms" in rendered and "Shinku" in rendered)
            else:
                require("Version 1.7 Special Program" in rendered and "Kay" in rendered
                        and "Gilberta" in rendered and "Rossi" in rendered)
            await step(latest_notice + 60, notices[key])
            require(len(boundary.sends) == npost + 2 and len(boundary.edits) == nedit + 2)
    require(len(boundary.sends) == 4 and len(boundary.edits) == 4 and not boundary.held)


async def collect(session):
    games = load_games()
    settings = load_settings({})
    fetcher = Fetcher(session)
    x = twitter.XClient(fetcher, settings)
    programs = {}
    for key, (account, tid) in PROGRAMS.items():
        tweet = await x.tweet(tid, account)
        require(isinstance(tweet, dict) and str(tweet.get("author") or "").lower() == account.lower()
                and type(tweet.get("ts")) is int and bool(tweet.get("text")))
        programs[key] = Item("x", key, tid, f"https://x.com/{account}/status/{tid}", "", tweet["text"],
                             tweet["ts"], images=tweet.get("photos") or [], links=tweet.get("links") or [])
    now = int(time.time())
    items = await asyncio.gather(*(new_schedule.fetch_items(fetcher, games[key], schedule.wants(games[key]),
                                                             timestamp("2026-10-01T00:00:00"), now)
                                   for key in ("nte", "endfield")))
    require(all(isinstance(group, list) for group in items))
    notices = {}
    for key, group, urls in (("nte", items[0], {NTE_NOTICE}), ("endfield", items[1], {END_NOTICE, END_NOTES})):
        notices[key] = [post for post in group if post.url in urls and post.official]
        require(len(notices[key]) == len(urls) and {p.url for p in notices[key]} == urls)
    print("::notice title=Combined source preflight::two official program posts and three exact publisher notices "
          "fetched; later notice joins are reviewed, not inferred from cadence", flush=True)
    return programs, notices


async def verify_routes(session):
    bot = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    hooks = {key: os.environ.get(key, "").strip() for key in HOOK_NAMES.values()}
    require(bool(bot) and all(routes.WEBHOOK.fullmatch(hook) for hook in hooks.values()))
    results = await asyncio.gather(*(routes.read_json(session, hook) for hook in hooks.values()))
    channels = [row.get("channel_id") if isinstance(row, dict) else None for row in results]
    require(all(isinstance(c, str) and c.isdecimal() for c in channels) and len(set(channels)) == 3)
    details = await asyncio.gather(*(routes.read_json(session, f"https://discord.com/api/v10/channels/{cid}",
                                                     headers={"Authorization": f"Bot {bot}"}) for cid in channels))
    expected = ("🥮┊schedule", "🚧┊neverness-news", "🚧┊endfield-news")
    require(all(isinstance(row, dict) and row.get("name") == name
                for row, name in zip(details, expected, strict=True)))
    print("::notice title=Combined routes::schedule and two distinct game mirror channels verified", flush=True)
    return hooks


async def main(preview=False):
    if not preview:
        require(os.environ.get("GITHUB_REPOSITORY") == "uesu/Game-Express"
                and os.environ.get("GITHUB_REF_NAME") == claim_tool.BRANCH
                and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
                and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
                and _origin_is_authority(ROOT, "uesu/Game-Express"))
    async with aiohttp.ClientSession(trust_env=False) as session:
        hooks = await verify_routes(session) if not preview else None
        programs, notices = await collect(session)
        count = 0
        async def fake(method, key, payload, mid):
            nonlocal count
            require(key in HOOK_NAMES.values() and payload["allowed_mentions"] == {"parse": []})
            if method == "POST":
                count += 1
                return SendResult(True, 200, message_id=str(count))
            return SendResult(True, 200, message_id=mid)
        await exercise(Boundary(fake), programs, notices)
        print("::notice title=Combined planner preview::four labelled posts, four same-message edits, "
              "replay adds none; fake transport only", flush=True)
        if preview:
            return
        claim_tool.LOCK = LOCK
        claim_tool.claim(os.environ.get("GITHUB_RUN_ID", ""))
        async def send(method, key, payload, mid):
            await asyncio.sleep(1.25)
            url = hooks[key] + (f"/messages/{mid}" if mid else "")
            params = {"with_components": "true", **({"wait": "true"} if method == "POST" else {})}
            async with session.request(method, url, params=params, json=payload, allow_redirects=False,
                                       timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                body = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(body.get("id") or "") if isinstance(body, dict) else None)
        boundary = Boundary(send)
        await exercise(boundary, programs, notices)
        print("::notice title=Combined schedule delivery::four silent historical TEST posts and four same-run edits; "
              "replay adds none; production state untouched", flush=True)


async def self_test():
    programs = {
        "nte": Item("x", "nte", PROGRAMS["nte"][1], f'https://x.com/NTE_GL/status/{PROGRAMS["nte"][1]}', "",
                    'NTE Version 1.5 Preview Special Program | Airing Soon\nThe NTE Version 1.5 '
                    '"Once Upon a Glitched Call" Preview Special Program airs October 28, 2026, '
                    'at 19:30 (UTC+8).', timestamp("2026-10-26T00:00:00")),
        "endfield": Item("x", "endfield", PROGRAMS["endfield"][1],
                         f'https://x.com/AKEndfield/status/{PROGRAMS["endfield"][1]}', "",
                         'Arknights: Endfield New Version & 2.0 Reveal Special Program will air on '
                         'Nov. 21 at 19:30 (UTC+8).', timestamp("2026-11-16T03:00:04")),
    }
    nte = ('NTE will undergo maintenance on Nov 11, 06:00 – 11:00 (UTC+8).\n'
           '● Maintenance Period: Nov 11, 2026, 06:00 – 11:00 (UTC+8)\n'
           '● New Limited S-Class Character: Elyms\nAvailability: Nov 11 (after update) – Dec 2, 05:59 (UTC+8)\n'
           'Board Details: The "Android Dreams" Limited Board features the S-class character Elyms, '
           'along with A-class characters Mint, Edgar, and Adler.\n'
           '● Limited S-Class Character Rerun: Shinku\nAvailability: Nov 11 (after update) – Dec 2, 05:59 (UTC+8)\n'
           'Board Details: The "Before the Dawn" Limited Board features the exclusive S-class character Shinku, '
           'along with A-class characters Mint, Edgar, and Adler.')
    name = "Meeting You in the World o'Shrooms"
    notice = (f'Pre-download for the [{name}] version is now available.\n'
              'Asia Server: Nov. 25, 2026 at 06:00 – Nov. 25, 2026 at 12:00 (UTC+8)\n'
              'Americas / Europe Server: Nov. 24, 2026 at 17:00 – Nov. 24, 2026 at 23:00 (UTC-5)')
    # Synthetic excerpts exercise the boundary; the actual preflight fetches official notices.
    end_notes = (f'Welcome to the new version, [{name}]!\n'
                 '■ Update & Maintenance Time\nAsia Server: Nov. 25, 2026 at 06:00 – Nov. 25, 2026 at 12:00 (UTC+8)\n'
                 'Americas / Europe Server: Nov. 24, 2026 at 17:00 – Nov. 24, 2026 at 23:00 (UTC-5)\n'
                 '■ New Headhunting Events and Issues\n'
                 "1. [Anvil, Backpack, Plus A Pot o'Honey] Chartered Headhunting\n"
                 f'· Availability: After [{name}] version update – Dec. 23, 2026 at 11:59 (server time)\n'
                 "· Headhunting Details: [Anvil, Backpack, Plus A Pot o'Honey] Chartered Headhunting "
                 'features the Rate-UP 6★ operator [Kay].\n'
                 '2. [To Every Wish Adrift] RE-Factor Headhunting #1\n'
                 '· Availability: Nov. 25, 2026 at 12:00 – Dec. 16, 2026 at 11:59 (server time)\n'
                 '· Headhunting Details: [To Every Wish Adrift] RE-Factor #1 Headhunting '
                 'features the Rate-UP 6★ operator [Gilberta].\n'
                 '3. [Precious Scarlet] RE-Factor Headhunting #1\n'
                 '· Availability: Dec. 16, 2026 at 12:00 – Jan. 7, 2027 at 11:59 (server time)\n'
                 '· Headhunting Details: [Precious Scarlet] RE-Factor #1 Headhunting '
                 'features the Rate-UP 6★ operator [Rossi].')
    notices = {
        "nte": [Item("nte", "nte", "264948", NTE_NOTICE, "Version 1.5 [Once Upon a Glitched Call] Patch Notes",
                     nte, 0, reference_ts=timestamp("2026-11-09T00:00:00"))],
        "endfield": [Item("endfield", "endfield", "3835", END_NOTICE,
                          f"[{name}] Version Pre-Download & Update Notice", notice, timestamp("2026-11-23T04:00:00")),
                     Item("endfield", "endfield", "0740", END_NOTES,
                          f"[{name}] Version Update Notes", end_notes, timestamp("2026-11-25T01:00:00"))],
    }
    count = 0
    async def fake(method, key, payload, mid):
        nonlocal count
        require(key in HOOK_NAMES.values() and NOTE in json.dumps(payload, ensure_ascii=False))
        require(payload["allowed_mentions"] == {"parse": []})
        if method == "POST":
            count += 1
            return SendResult(True, 200, message_id=str(count))
        return SendResult(True, 200, message_id=mid)
    boundary = Boundary(fake)
    await exercise(boundary, programs, notices)
    valid = boundary.sends[0][1]
    wrong = Boundary(fake)
    require(not (await wrong.send(route.ENDFIELD, valid)).ok and wrong.held)
    wrong = Boundary(fake)
    require(not (await wrong.edit(route.PRIMARY, "1", valid)).ok and wrong.held)
    calls = 0
    async def uncertain(*_args):
        nonlocal calls
        calls += 1
        return SendResult(False, 0, ambiguous=True)
    wrong = Boundary(uncertain)
    require(not (await wrong.send(route.PRIMARY, valid)).ok and wrong.held and calls == 1)
    require(not (await wrong.send(route.PRIMARY, valid)).ok and calls == 1)
    print("PASS combined historical planner, same-run edits and silent boundary", flush=True)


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
    except Exception:  # noqa: BLE001 — no secrets or retries after uncertainty
        print("::error title=Combined schedule rehearsal held::Inspect run, lock, and channels; never retry blindly")
        raise SystemExit(1) from None
