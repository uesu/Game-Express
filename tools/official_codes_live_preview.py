"""Read actual historical publisher details and exercise the production code gate offline.

Timeline discovery for the fixed NTE post is stubbed; its ID, author, body and timestamp
must still pass the real official X detail adapter. Endfield's fixed publisher detail is
retrieved through its real validated reader. Code admission uses codeposter.run with
isolated state and fake Discord. Clocks are simulated where the code had not yet expired.
No claim of live redemption or Discord delivery is made.
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import codeposter  # noqa: E402
from gamexpress.cards import validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.models import CodeHit, Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import endfield, endfield_codes  # noqa: E402
from gamexpress.sources.codes import extract_exact_social_codes, social_expiry, unsupported_social_restriction  # noqa: E402
from gamexpress.sources.twitter import XClient  # noqa: E402
from gamexpress.state import State  # noqa: E402

ROUTE = "https://discord.com/api/webhooks/333333333333333333/test"
NTE_ID = "2112884105264394380"
END_ROW = {"id": "3838", "ts": 1791334800, "title": "Steam Wishlist Milestone Reached: 300,000 and Counting!"}


def emit(title, value):
    text = json.dumps(value, ensure_ascii=True, separators=(",", ":"))
    print(f"::notice title={title}::{text.replace('%', '%25')}", flush=True)


class FakeDiscord:
    def __init__(self):
        self.sent = []

    async def send(self, route, payload, **_kwargs):
        if route != ROUTE or validate_payload(payload):
            raise ValueError("unexpected route or invalid code payload")
        self.sent.append(payload)
        return SendResult(True, 200, message_id=str(len(self.sent)))

    async def edit(self, *_args, **_kwargs):
        raise ValueError("unexpected code edit")


class Source:
    def __init__(self, hits):
        self.hits = hits

    async def fetch(self, spec):
        if spec != "official:test":
            raise ValueError("unexpected source")
        return self.hits


async def run_gate(game, clock, item=None, hits=None):
    game = replace(game, codes={**game.codes, "ready": True, "guarded": True,
                                "sources": ["official:test"], "seed_source": ""})
    settings = load_settings({f"DISCORD_WEBHOOK_CODES_{game.key.upper()}": ROUTE})
    boundary = FakeDiscord()
    with tempfile.TemporaryDirectory(prefix="official-code-gate-") as tmp:
        path = Path(tmp) / "state.json"
        state = State.load(path)
        state.mark_bootstrapped("codes", game.key)
        state.save()
        async def step():
            ctx = Ctx(settings=settings, games=[], code_games=[game], state=State.load(path), fetcher=None,
                      webhook=boundary, x=None, code_sources=Source(hits or []), overrides={}, now=clock,
                      items={}, code_social_items={game.key: [item] if item else []})
            await codeposter.run(ctx)
            if ctx.errors or ctx.warnings:
                raise ValueError("code planner reported error or warning")
            ctx.state.save()
            return ctx
        result = await step()
        count = len(boundary.sent)
        await step()
        if len(boundary.sent) != count:
            raise ValueError("code replay produced another post")
        return result, boundary.sent


async def observe():
    games = load_games()
    settings = load_settings({})
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        x = XClient(fetcher, settings)
        async def known_timeline(account):
            if account.lower() != "nte_gl":
                raise ValueError("unexpected official account")
            return [{"id": NTE_ID, "text": "Redeem Code: NTENIGHT1021", "ts": 1}]
        x.timeline = known_timeline
        nte_items, article = await asyncio.gather(
            x.official_code_items(games["nte"], lambda text: bool(extract_exact_social_codes(text)), 0),
            endfield.news_article(fetcher, games["endfield"], END_ROW))
        if len(nte_items) != 1 or not article:
            emit("Official code inputs", {"nte_detail_verified": len(nte_items) == 1,
                 "endfield_detail_verified": bool(article), "timeline_discovery": "fixed ID only"})
            raise ValueError("one or more official historical details unavailable")
        emit("Official code inputs", {"nte_detail_verified": True, "endfield_detail_verified": True,
             "timeline_discovery": "fixed ID only"})
        nte = nte_items[0]
        if extract_exact_social_codes(nte.text) != ["NTENIGHT1021"]:
            raise ValueError("NTE official detail does not contain expected exact code")
        body = endfield_codes._article_text(article)
        codes = extract_exact_social_codes(body)
        if codes != ["ENDFIELDSTEAM"] or unsupported_social_restriction(body, "endfield", codes[0]):
            raise ValueError("Endfield official detail did not produce expected unrestricted code")
        for key, code, item, publisher_text in (("nte", "NTENIGHT1021", nte, None),
                                                ("endfield", "ENDFIELDSTEAM", article, body)):
            historical = item.published_ts + 60
            actual = int(time.time())
            async def run(clock, publisher_text=publisher_text, key=key, item=item, code=code):
                if publisher_text is None:
                    return await run_gate(games[key], clock, item=item)
                expired, until = social_expiry(publisher_text, clock, item.published_ts)
                if until is None:
                    raise ValueError("official dated expiry not parsed")
                hit = CodeHit(code, "endfield_official", verified=True, url=item.url,
                              expired=expired, expires_at=until)
                return await run_gate(games[key], clock, hits=[hit])
            historical_ctx, posts = await run(historical)
            actual_ctx, actual_posts = await run(actual)
            record = historical_ctx.state.code_records(key).get(code) or {}
            now_record = actual_ctx.state.code_records(key).get(code) or {}
            emit(f"{key} code diagnostic", {"historical_posts": len(posts),
                 "historical_status": record.get("status"), "actual_posts": len(actual_posts),
                 "actual_status": now_record.get("status")})
            if (len(posts) != 1 or code not in json.dumps(posts[0]) or record.get("status") != "posted"
                    or actual_posts or now_record.get("status") != "rejected"):
                raise ValueError("official code gate or current expiry hold did not match")
            emit(f"{key} official code planner", {"source": item.url, "code": code,
                 "historical_clock_simulated": True, "fake_posts": len(posts), "replay_extra_posts": 0,
                 "official_deadline": record.get("valid_until"), "actual_clock_posts": len(actual_posts),
                 "actual_clock_status": now_record.get("status"), "discord_calls": 0, "redeemed": False})


def self_test():
    assert NTE_ID.isdecimal() and END_ROW["id"].isdecimal()
    assert END_ROW["ts"] > 0 and FakeDiscord().sent == []

    async def check():
        games = load_games()
        post = Item("x", "nte", NTE_ID, "https://x.com/NTE_GL/status/" + NTE_ID, "",
                    "Redeem Code: NTENIGHT1021\nValid Until: Nov 11, 23:59 (UTC+8)", 1792585800)
        ctx, sent = await run_gate(games["nte"], 1792585860, item=post)
        assert len(sent) == 1 and ctx.state.code_records("nte")["NTENIGHT1021"]["status"] == "posted"
        ctx, sent = await run_gate(games["nte"], 1794500000, item=post)
        assert not sent and ctx.state.code_records("nte")["NTENIGHT1021"]["status"] == "rejected"
        hit = CodeHit("ENDFIELDSTEAM", "endfield_official", verified=True, expires_at=1795622399)
        ctx, sent = await run_gate(games["endfield"], 1791334860, hits=[hit])
        assert len(sent) == 1 and ctx.state.code_records("endfield")["ENDFIELDSTEAM"]["status"] == "posted"
        ctx, sent = await run_gate(games["endfield"], 1795700000, hits=[hit])
        assert not sent and ctx.state.code_records("endfield")["ENDFIELDSTEAM"]["status"] == "rejected"

    asyncio.run(check())
    print("PASS official code preview fixed sources, gate, expiry and fake transport")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        try:
            asyncio.run(observe())
        except Exception as exc:  # noqa: BLE001 -- this read-only job has no credentials
            emit("Official code preview stopped", {"error_type": type(exc).__name__, "detail": str(exc)[:250]})
            raise
    else:
        raise SystemExit("usage: official_codes_live_preview.py [--self-test]")
