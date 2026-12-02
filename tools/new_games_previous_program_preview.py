"""Read-only source and isolated planner check for two earlier official programs."""
import asyncio
import json
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import schedule  # noqa: E402
from gamexpress.config import load_games, load_overrides, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources.twitter import XClient  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import combined_schedule_delivery as trial  # noqa: E402
from tools import new_games_private_delivery as route  # noqa: E402

# The October 1 announcement is the original program post; the October 3
# reminder has the same air time but different (portrait) promotional media.
CASES = (("nte", "NTE_GL", "2097973367202791467"),
         ("endfield", "AKEndfield", "2105508003554189727"))


async def collect(session):
    f = Fetcher(session)
    x = XClient(f, load_settings({}))
    found = {}
    for key, account, tid in CASES:
        row = await x.tweet(tid, account)
        trial.require(isinstance(row, dict) and str(row.get("author") or "").lower() == account.lower()
                      and type(row.get("ts")) is int and bool(row.get("text")))
        found[key] = Item("x", key, tid, f"https://x.com/{account}/status/{tid}", "", row["text"], row["ts"],
                          images=row.get("photos") or [], links=row.get("links") or [])
        ext = schedule.extract(load_games()[key], found[key])
        print("::notice title=Previous official program source::" + json.dumps({"game": key, "id": tid,
              "kind": getattr(ext, "kind", None), "version": getattr(ext, "version", None),
              "fields": getattr(ext, "fields", None), "images": len(found[key].images)}, ensure_ascii=False), flush=True)
        trial.require(ext is not None and ext.kind == "program" and ext.fields.get("program_ts")
                      and found[key].published_ts < ext.fields["program_ts"] and bool(found[key].images))
    return found


async def exercise(boundary, programs):
    games = load_games()
    settings = load_settings({"ONLY": "schedule", "DISCORD_WEBHOOK_SCHEDULE": route.PRIMARY,
                              "DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE": route.NTE,
                              "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD": route.ENDFIELD,
                              "COUNTDOWN_ESTIMATES": "0", "PROGRAM_MEDIA": "0", "BANNER_FEED": "0",
                              "BANNER_SEARCH": "0", "BANNER_CALENDAR": "0", "GACHA_WIKI": "0"})
    for key in ("nte", "endfield"):
        game = replace(games[key], enabled=True, codes={**games[key].codes, "codes_only": False})
        post = programs[key]
        ext = schedule.extract(game, post)
        air = ext.fields["program_ts"]
        before = max(post.published_ts + 1, air - 3600)
        with tempfile.TemporaryDirectory(prefix="previous-program-preview-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            state.mark_bootstrapped("schedule", key)
            state.save()
            async def step(now, game=game, path=path, key=key, post=post):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=None, webhook=boundary,
                          x=None, code_sources=None, overrides=load_overrides(), now=now,
                          versions={key: {}}, items={key: [post]}, reachable={key: True})
                await schedule.run(ctx)
                trial.require(not ctx.errors and not ctx.warnings and not boundary.held)
                ctx.state.save()
                return ctx
            count = len(boundary.sends)
            ctx = await step(before)
            trial.require(len(boundary.sends) == count + 2)
            # Validate both destinations, not merely the parsed source. A later
            # reminder must not silently replace the original announcement art.
            for _, payload, _ in boundary.sends[count:]:
                rendered = json.dumps(payload, ensure_ascii=False)
                trial.require(post.url in rendered and post.images[0] in rendered)
            await step(before + 1)
            trial.require(len(boundary.sends) == count + 2 and not boundary.edits)
            print("::notice title=Previous program planner::" + json.dumps({"game": key,
                  "records": list(ctx.state.schedule_records(key)),
                  "embeds": [p[1].get("embeds") for p in boundary.sends[count:]]}, ensure_ascii=False), flush=True)
    trial.require(len(boundary.sends) == 4 and not boundary.edits and not boundary.held)


async def main():
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        programs = await collect(session)
        count = 0
        async def fake(method, _key, _payload, mid):
            nonlocal count
            if method == "POST":
                count += 1
                mid = str(count)
            return SendResult(True, 200, message_id=mid)
        await exercise(trial.Boundary(fake), programs)
    print("::notice title=Previous program preview::four fake posts, no edits, replay none, simulated clocks", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
