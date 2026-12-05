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
        # The banner operators come from the publisher notice articles, not the
        # program tweets: dump the exact operator wording around every star
        # mention plus the structured banner scan, so extraction gaps (the
        # missed 1.7 5-star Mimino) are fixed against real publisher wording.
        import re as _re

        from gamexpress.sources import endfield, new_schedule
        endrows = await endfield.snapshot(fetcher, games["endfield"])
        by_id = {str(r.get("id") or ""): r for r in (endrows or []) if isinstance(r, dict)}
        for wanted in ("3835", "0740"):
            row = by_id.get(wanted)
            if row is None:
                print(f"::error::program-text-dump row {wanted} not listed", flush=True)
                continue
            try:
                raw = await endfield.news_article(fetcher, games["endfield"], row)
                post = new_schedule._normalize(raw) if raw else None
                if not post:
                    print(f"::error::program-text-dump row {wanted} article unavailable", flush=True)
                    continue
                text = post.text or ""
                spot = text.find("operator [Mimino]")
                if wanted == "0740" and spot >= 0:
                    lo, hi = max(0, spot - 700), min(len(text), spot + 500)
                    print(f"::notice title=EFCTX {wanted}::{text[lo:hi][:1400]}".replace(chr(10), " ⏎ "),
                          flush=True)
                hits = _re.findall(r"[^\n]{0,200}(?:★|⭐|[45]\s?[Ss]tar|Mimino)[^\n]{0,200}", text)
                for hit in hits[:4]:
                    print(f"::notice title=EFOPS {wanted}::{hit[:1000]}", flush=True)
                if len(hits) > 4:
                    print(f"::notice title=EFOPS {wanted} more::{len(hits)} star-line matches", flush=True)
                banner = schedule.extract_banner(post)
                print(f"::notice title=EFBANNER {wanted}::{json.dumps(banner, ensure_ascii=False, sort_keys=True)[:1000]}",
                      flush=True)
            except Exception as exc:  # noqa: BLE001 - probe must never mask the row that broke it
                print(f"::error::program-text-dump row {wanted} {type(exc).__name__}: {str(exc)[:300]}", flush=True)


async def polish_audit():
    """Bounded live evidence for missing fields; no state, secrets or Discord."""
    import re
    import time
    from datetime import datetime, timezone

    from gamexpress import nte_maintenance
    from gamexpress.sources import endfield, new_schedule, nte_candidate

    games = load_games()
    now = int(time.time())
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        x = twitter.XClient(fetcher, load_settings({}))
        account, tid = "NTE_GL", "2127924566454661130"
        raw = await x.tweet(tid, account)
        checked = await x.official_post(games["nte"], account, tid, now - 60 * 86400)
        items = [checked] if checked is not None else []
        print("::notice title=POLISH completion::" + json.dumps({
            "now": now, "raw_available": bool(raw), "verified": [
                {"id": it.id, "ts": it.published_ts, "text": it.text,
                 "identity": nte_maintenance.completion_identity(it, now)} for it in items]}, ensure_ascii=False), flush=True)
        program = await x.tweet("2128413942691369127", "NTE_GL")
        print("::notice title=POLISH next program::" + json.dumps(program, ensure_ascii=False)[:2500], flush=True)
        for key, reader in (("nte", nte_candidate), ("endfield", endfield)):
            game = games[key]
            rows = await reader.snapshot(fetcher) if key == "nte" else await reader.snapshot(fetcher, game)
            if rows is None:
                raise ValueError(f"{key} listing unavailable")
            print(f"::notice title=POLISH {key} listing::" + json.dumps([
                {k: row.get(k) for k in ("id", "title", "date", "ts")}
                for row in rows if re.search(r"maintenance|patch notes|update notes|chartered", row["title"], re.I)
                and (key == "nte" or row.get("ts", 0) >= now - 110 * 86400)
            ], ensure_ascii=False)[:6000], flush=True)
            picked = [row for row in rows if (str(row["id"]) in ("265298", "265321", "264948")
                      if key == "nte" else re.search(r"chartered|version update notes", row["title"], re.I))]
            details = []
            for row in sorted(picked, key=lambda r: (str(r["id"]) == "5208", r.get("ts", 0)), reverse=True)[:8]:
                raw = await reader.news_article(fetcher, game, row)
                ref = (int(datetime.fromisoformat(row["date"]).replace(tzinfo=timezone.utc).timestamp())
                       if key == "nte" else 0)
                item = new_schedule._normalize(raw, ref) if raw else None
                if item is None:
                    details.append({"id": row["id"], "unavailable": True})
                    continue
                extracts = schedule.extract_all(game, item)
                details.append({"id": item.id, "title": item.title,
                                "extracts": [{"kind": e.kind, "version": e.version, "fields": e.fields}
                                             for e in extracts],
                                "sections": item.text[item.text.find("■ New Headhunting"):item.text.find("▼//", item.text.find("■ New Headhunting"))][:10000]
                                    if key == "endfield" and item.id == "5208" else "",
                                "events": item.text[item.text.find("■ New Events"):][:10000]
                                    if key == "endfield" and item.id == "5208" else "",
                                "wording": [line for line in item.text.splitlines() if re.search(
                                    r"Availability|Available:|Server:|Rate.UP|Limited Board|Board Details|before.*version", line, re.I)][:12]})
            # One annotation per item; enough context for exact parser fixes.
            for item in details:
                if item.get("events"):
                    print("::notice title=POLISH historical events::" +
                          json.dumps(item.pop("events"), ensure_ascii=False)[:16000], flush=True)
                print(f"::notice title=POLISH {key} detail {item['id']}::" +
                      json.dumps(item, ensure_ascii=False)[:14000], flush=True)


if __name__ == "__main__":
    asyncio.run(polish_audit() if sys.argv[1:] == ["--polish-audit"] else main())
