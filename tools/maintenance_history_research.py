"""Read-only, complete-listing official NTE/Endfield maintenance research.

Fetch every visible article detail, not merely titles. Report failures explicitly;
a successful bounded scan is not proof that the publisher never removed articles.
No production state, Discord, or credentials are used.
"""
from __future__ import annotations

import asyncio
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import schedule  # noqa: E402
from gamexpress.config import load_games  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.sources import endfield, new_schedule, nte_candidate  # noqa: E402

KEY = re.compile(r"\b(?:pre[ -]?(?:load|install|download)(?:ing)?|maintenance|"
                 r"servers?\s+(?:are|is|have|has)\s+(?:(?:now|back)\s+)*(?:online|open|live|reopened))\b", re.I)


async def main():
    games = load_games()
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        missing_all = {}
        for key, reader in (("nte", nte_candidate), ("endfield", endfield)):
            game = games[key]
            rows = await reader.snapshot(fetcher) if key == "nte" else await reader.snapshot(fetcher, game)
            if rows is None:
                raise ValueError(f"{key} listing incomplete; no full-history claim")
            sem = asyncio.Semaphore(3)

            async def read(row, *, sem=sem, reader=reader, game=game, key=key):
                async with sem:
                    item = await reader.news_article(fetcher, game, row)
                if item is None:
                    return row, None
                ref = (int(datetime.combine(date.fromisoformat(row["date"]), datetime.min.time(),
                                            timezone.utc).timestamp()) if key == "nte" else 0)
                return row, new_schedule._normalize(item, ref)

            results = await asyncio.gather(*(read(row) for row in rows))
            missing = [r["id"] for r, item in results if item is None]
            findings = []
            for row, item in results:
                if item is None:
                    continue
                matches = list(KEY.finditer((item.title or "") + "\n" + (item.text or "")))
                if not matches:
                    continue
                body = (item.title or "") + "\n" + (item.text or "")
                snippets = []
                for m in matches:
                    text = re.sub(r"\s+", " ", body[max(0, m.start()-30):min(len(body), m.end()+105)]).strip()
                    if text not in snippets:
                        snippets.append(text)
                    if len(snippets) >= 1:
                        break
                extracts = schedule.extract_all(game, item)
                findings.append({"id": item.id, "date": row.get("date") or datetime.fromtimestamp(
                    row["ts"], timezone.utc).strftime("%Y-%m-%d"), "title": item.title, "url": item.url,
                    "signals": snippets, "versions": sorted({e.version for e in extracts if e.version}),
                    "completed_parser": bool(schedule.maintenance_completed(item))})
            findings.sort(key=lambda v: (v["date"], v["id"]))
            print(f"::notice title={key} official complete-listing coverage::" + json.dumps({
                "listing_count": len(rows), "readable_details": len(rows)-len(missing), "missing_ids": missing,
                "matching_articles": len(findings), "earliest_listing": min((r.get("date") or datetime.fromtimestamp(
                    r["ts"], timezone.utc).strftime("%Y-%m-%d") for r in rows), default=None)}, ensure_ascii=False), flush=True)
            # Keep each Actions annotation bounded and preserve oldest to newest order.
            for idx in range(0, len(findings), 10):
                print(f"::notice title={key} history rows {idx+1}-{min(idx+10, len(findings))}::"
                      + json.dumps(findings[idx:idx+10], ensure_ascii=False), flush=True)
            missing_all[key] = missing
        if any(missing_all.values()):
            print("::warning title=Incomplete official article details::" + json.dumps(missing_all), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
