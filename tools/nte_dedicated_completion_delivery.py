"""One-shot, source-backed NTE dedicated-channel historical lifecycle rehearsal.

The publisher article and ID/author-checked social detail are fetched at run time.
Historical candidate IDs and clocks are fixed; timeline discovery and actual Discord
playback are not claimed. The production planner runs with isolated temporary state.
A main-only workflow must claim the permanent profile before invoking live mode.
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
from gamexpress import maintenance, nte_maintenance, runner  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import new_schedule, nte_candidate  # noqa: E402
from gamexpress.sources.twitter import XClient  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import dedicated_routes_probe as routes  # noqa: E402
from tools.zzz_older_source_delivery import ts  # noqa: E402

ROUTE = "https://discord.com/api/webhooks/333333333333333333/test"
NOTE = "🧪 HISTORICAL TEST — real official sources; simulated clock and isolated state"
START = ts("2026-06-23T22:00:00")
SOCIAL_TIME = ts("2026-06-24T00:46:32")
POST_ID = "2069582914850005346"
ROW = {"id": "262810", "title": "Server Maintenance Notice: June 24, 2026 (UTC+8)",
       "date": "2026-06-23", "url": "https://nte.perfectworld.com/en/article/news/gamebroad/20260623/262810.html"}


def require(ok):
    if not ok:
        raise ValueError("NTE dedicated rehearsal held")


def trusted_main(env):
    return (env.get("GITHUB_REPOSITORY") == "uesu/Game-Express"
            and env.get("GITHUB_REF") == "refs/heads/main"
            and env.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and env.get("GITHUB_RUN_ATTEMPT") == "1")


class Boundary:
    """Exactly two silent labelled planner cards; no edit, retry, or third send."""
    def __init__(self, request):
        self.request, self.attempts, self.ids, self.held = request, 0, set(), False

    async def send(self, route, payload, **_kwargs):
        if self.held or self.attempts >= 2:
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        text = json.dumps(marked, ensure_ascii=False)
        expected = ("Maintenance Started", "Servers Live")[self.attempts]
        if (route != ROUTE or validate_payload(marked) or NOTE not in text
                or f"[NTE] {expected}" not in text
                or (self.attempts == 0 and (f"<t:{START}:f>" not in text
                                             or f"<t:{START + 18000}:t>" not in text))
                or (self.attempts == 1 and "exact reopening time is not established" not in text)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request(marked)
        except Exception:  # noqa: BLE001 — transport exceptions can contain secret URLs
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


async def sources(fetcher, settings):
    game = load_games()["nte"]
    raw = await nte_candidate.news_article(fetcher, game, ROW)
    post = new_schedule._normalize(raw, ts("2026-06-23T00:00:00")) if raw else None
    require(post is not None)
    ledger = {}
    nte_maintenance.observe(ledger, [post], START - 3600)
    event = ledger["nte_events"].get("2026-06-24") or {}
    require(event.get("start_ts") == START and event.get("end_ts") == START + 18000 and not event.get("hold"))
    x = XClient(fetcher, settings)
    # Fixed historical candidate; real third-party detail must independently
    # confirm account, ID, body and timestamp through the production gate.
    x._timelines["NTE_GL"] = [{"id": POST_ID, "ts": SOCIAL_TIME, "text": "maintenance"}]
    evidence = await x.official_code_items(game, lambda text: "maintenance" in text.lower(), SOCIAL_TIME - 86400)
    require(len(evidence) == 1 and nte_maintenance.completion_identity(evidence[0], SOCIAL_TIME + 120)
            == ("2026-06-24", SOCIAL_TIME, "complete"))
    return post, x


async def exercise(fetcher, post, x, boundary):
    game = load_games()["nte"]
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": ROUTE})
    with tempfile.TemporaryDirectory(prefix="nte-dedicated-completion-") as tmp:
        path = Path(tmp) / "state.json"
        async def step(clock, posts=(), discover=False):
            ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=fetcher,
                      webhook=boundary, x=x, code_sources=None, now=clock, overrides={},
                      versions={"nte": {}}, items={"nte": list(posts)})
            if discover:
                await runner.gather_nte_completion(ctx)
            await maintenance.run(ctx)
            require(not ctx.errors and not ctx.warnings and not boundary.held)
            ctx.state.save()
        await step(START - 2 * 86400)
        await step(START - 3600, [post])
        require(boundary.attempts == 0)
        await step(START + 60, [post])
        require(boundary.attempts == 1)
        await step(START + 120)  # unavailable publisher does not duplicate the first card
        await step(SOCIAL_TIME + 120, discover=True)
        require(boundary.attempts == 2)
        await step(SOCIAL_TIME + 180, discover=True)
        await step(SOCIAL_TIME + 240)  # social outage does not duplicate completion
        require(boundary.attempts == 2 and not boundary.held)


async def verify_route(session):
    news = os.environ.get("DISCORD_WEBHOOK_NEWS_NTE", "").strip()
    hook = os.environ.get("DISCORD_WEBHOOK_MAINTENANCE_NTE", "").strip()
    bot = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    require(bool(bot) and routes.WEBHOOK.fullmatch(news) and routes.WEBHOOK.fullmatch(hook))
    a, b = await asyncio.gather(routes.read_json(session, news), routes.read_json(session, hook))
    channel = a.get("channel_id") if isinstance(a, dict) else None
    require(isinstance(channel, str) and channel.isdecimal() and isinstance(b, dict)
            and b.get("channel_id") == channel)
    details = await routes.read_json(session, f"https://discord.com/api/v10/channels/{channel}",
                                     headers={"Authorization": f"Bot {bot}"})
    require(isinstance(details, dict) and details.get("name") in {"neverness-news", "🚧┊neverness-news"})
    return hook


async def main(preview):
    if not preview:
        require(trusted_main(os.environ) and os.environ.get("REHEARSAL_CLAIM_PROFILE") == "nte-completion-dedicated")
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte"})
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        post, x = await sources(fetcher, settings)
        count = 0
        async def fake(_payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))
        await exercise(fetcher, post, x, Boundary(fake))
        print("::notice title=NTE dedicated preflight::real publisher and verified social detail; "
              "two fake planner posts, no replay; simulated clock/state; no Discord", flush=True)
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
        await exercise(fetcher, post, x, Boundary(send))
        print("::notice title=NTE dedicated delivery::two confirmed silent historical TEST posts; "
              "replay adds none; simulated clock and isolated state", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(main(True))
    elif sys.argv[1:] == ["--check-route"]:
        require(trusted_main(os.environ))
        async def check_route():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await verify_route(session)
            print("::notice title=NTE route::news and maintenance webhooks resolve to the dedicated NTE channel")
        asyncio.run(check_route())
    elif not sys.argv[1:]:
        asyncio.run(main(False))
    else:
        raise SystemExit("usage: nte_dedicated_completion_delivery.py [--preview|--check-route]")
