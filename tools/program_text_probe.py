"""Read-only probe: dump the real Special Program tweets and their schedule extraction.

Run from source_research_probe.yml scope=program-text-dump. Prints each publisher
program tweet's full text line by line plus `schedule.extract`'s parse (kind,
fields, banner five/four lists), so operator extraction (e.g. the 1.7 5-star) is
fixed against the real publisher wording, never guessed. Sends nothing.
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import aiohttp  # noqa: E402

from gamexpress import schedule  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.sources import twitter  # noqa: E402
from tools.combined_schedule_delivery import PROGRAMS  # noqa: E402


async def main() -> None:
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        x = twitter.XClient(fetcher, load_settings({}))
        games = load_games()
        for key, (account, tid) in PROGRAMS.items():
            tweet = await x.tweet(tid, account)
            if not isinstance(tweet, dict) or not tweet.get("text"):
                print(f"::error::program-text-dump {key} tweet {tid} unavailable", flush=True)
                continue
            print(f"PROGTWEET {key} {tid} ts={tweet.get('ts')}", flush=True)
            text = str(tweet.get("text")).replace("\r", " ")
            print(f"::notice title=PROGTEXT {key}::{text[:1500].replace(chr(10), ' ⏎ ')}", flush=True)
            if len(text) > 1500:
                print(f"::notice title=PROGTEXT {key} part2::{text[1500:3000].replace(chr(10), ' ⏎ ')}", flush=True)
            item = Item("x", key, tid, f"https://x.com/{account}/status/{tid}", "", tweet["text"],
                        tweet["ts"], images=tweet.get("photos") or [], links=tweet.get("links") or [])
            extract = schedule.extract(games[key], item)
            fields = (extract.fields if extract else {}) or {}
            print(f"::notice title=PROGPARSE {key}::kind={extract.kind if extract else None} "
                  f"program_ts={fields.get('program_ts')} fields={json.dumps(fields, ensure_ascii=False)[:700]}",
                  flush=True)
            banner = schedule.extract_banner(item)
            print(f"::notice title=PROGBANNER {key}::{json.dumps(banner, ensure_ascii=False, sort_keys=True)[:1200]}",
                  flush=True)


if __name__ == "__main__":
    asyncio.run(main())
