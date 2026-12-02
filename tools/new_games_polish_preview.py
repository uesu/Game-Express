"""Read-only publisher-source inspection for the requested historical corrections."""
from __future__ import annotations

import asyncio
import json
import re
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, schedule  # noqa: E402
from gamexpress.config import load_games, load_overrides, load_settings  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.sources import endfield, endfield_launcher_mirror, new_schedule, nte_candidate  # noqa: E402
from gamexpress.sources.twitter import FX_SOURCES, XClient, item_from_fx_json  # noqa: E402


def emit(title, value):
    print(f"::notice title={title}::{json.dumps(value, ensure_ascii=False)}", flush=True)


async def main():
    games = load_games()
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        x = XClient(fetcher, load_settings({}))
        overrides = load_overrides()
        catalog = overrides["endfield"]["_reviewed_launch_media"]
        videos = {}
        for name in ("Dreamscape of Wind and Snow", "Sanctuary of Ink", "Meeting You in the World o'Shrooms"):
            record = catalog[name]
            ok = await maintenance._verify_launch_video(fetcher, record["launch_video"], int(time.time()), cache={})
            videos[name] = {"verified": ok, "observed_at": record["observed_at"]}
        nte_video = overrides["nte"]["1.5"]["launch_video"]
        videos["NTE 1.5"] = {"verified": await maintenance._verify_launch_video(fetcher, nte_video,
                                                                                  int(time.time()), cache={})}
        emit("Reviewed video preflight, not playback", videos)
        for key, account, tid in (("nte", "NTE_GL", "2097973367202791467"),
                                  ("endfield", "AKEndfield", "2105508003554189727"),
                                  ("endfield", "AKEndfield", "2040987867460391374")):
            row = await x.tweet(tid, account)
            if not isinstance(row, dict) or str(row.get("author") or "").lower() != account.lower():
                raise ValueError("official program post unavailable or mismatched")
            item = Item("x", key, tid, f"https://x.com/{account}/status/{tid}", "", row.get("text") or "",
                        row.get("ts") or 0, images=row.get("photos") or [], links=row.get("links") or [])
            ext = schedule.extract(games[key], item)
            emit("Official program details", {"game": key, "id": tid, "published": item.published_ts,
                 "kind": getattr(ext, "kind", None), "version": getattr(ext, "version", None),
                 "fields": getattr(ext, "fields", None), "images": item.images})
            if ext is None or ext.kind != "program" or not ext.fields.get("program_ts") or not item.images:
                raise ValueError("official program did not parse with image and air time")
        nrows, erows = await asyncio.gather(nte_candidate.snapshot(fetcher), endfield.snapshot(fetcher, games["endfield"]))
        if not isinstance(nrows, list) or not isinstance(erows, list):
            raise ValueError("publisher listing unavailable")
        # Real current source data, isolated event and no Discord/state writes.
        from gamexpress import nte_maintenance
        start = 1796162400
        mid_row = next(r for r in nrows if r["id"] == "265321")
        mid_raw = await nte_candidate.news_article(fetcher, games["nte"], mid_row)
        mid_ref = int(datetime.combine(date.fromisoformat(mid_row["date"]), datetime.min.time(),
                                       timezone.utc).timestamp())
        mid = new_schedule._normalize(mid_raw, mid_ref) if mid_raw else None
        sim_now = start + 60
        history = await new_schedule.fetch_nte_launch_history(fetcher, games["nte"], sim_now)
        ledger = {}
        if mid:
            nte_maintenance.observe(ledger, [mid], sim_now)
        event = (ledger.get("nte_events") or {}).get("2026-12-02") or {}
        version = maintenance._nte_phase2_from_sources(games["nte"], event, [mid] if mid else [], {}, history, sim_now)
        emit("NTE official transition, fake only", {"start": event.get("start_ts"), "version": version,
             "history_count": len(history) if isinstance(history, list) else None})
        if version != "1.5":
            raise ValueError("real-source NTE phase association failed")
        completion = await x.official_code_items(games["nte"], lambda text: bool(re.search(r"\bmaintenance\b", text, re.I)),
                                                 int(time.time()) - 48 * 3600)
        expected = [it for it in completion if it.id == "2127924566454661130"]
        emit("NTE completion live source audit", {"matched_detail_count": len(expected),
             "identity": nte_maintenance.completion_identity(expected[0], int(time.time())) if expected else None})
        ids = ("2127924566454661130", "2120313364949995882", "2112706952543580393",
               "2100053273499885887", "2105094231308345770", "2097482582846017857")
        historical = []
        for tid in ids:
            detail = None
            for source, template in FX_SOURCES:
                data = await fetcher.get_json(template.format(id=tid), source=source, retries=0)
                tweet = data.get("tweet") if isinstance(data, dict) else None
                if (isinstance(tweet, dict) and str(tweet.get("id") or "") == tid
                        and str((tweet.get("author") or {}).get("screen_name") or "").lower() == "nte_gl"):
                    detail = item_from_fx_json("nte", data)
                    break
            historical.append({"id": tid, "identity": nte_maintenance.completion_identity(detail, int(time.time()))
                               if detail else None, "verified_detail": bool(detail)})
        emit("NTE screenshot completion detail audit", historical)
        # Record exact surrounding publisher wording without making a rate-up claim.
        endrows = [r for r in erows if r.get("id") == "3835" or (
            "shrooms" in (r.get("title") or "").lower() and "update notes" in (r.get("title") or "").lower())]
        scanned = []
        for row in endrows[:4]:
            raw = await endfield.news_article(fetcher, games["endfield"], row)
            post = new_schedule._normalize(raw) if raw else None
            mentions = [m.group(0) for m in re.finditer(r".{0,160}Mimino.{0,160}", post.text or "", re.I)] if post else []
            rewards = schedule._endfield_event_operator_rewards(post) if post else []
            scanned.append({"id": row.get("id"), "title": row.get("title"), "found": bool(post),
                            "mentions": mentions[:6], "event_rewards": [e.fields for e in rewards]})
        emit("Endfield official notice Mimino wording", scanned)
        mirror = await fetcher.get_json(
            "https://peebify.net/launcher/wallpaper/arknights-endfield/wallpapers-slogan.json",
            source="endfield-peebify-audit", retries=0, timeout=12, allow_redirects=False)
        rows = mirror.get("backgrounds") if isinstance(mirror, dict) else None
        parsed_mirror = endfield_launcher_mirror.parse_feed(mirror)
        verified_mirror = (await fetcher.verify_endfield_feed_video(parsed_mirror["video"], parsed_mirror["sha256"])
                           if parsed_mirror else False)
        emit("Endfield third-party wallpaper schema audit", {
            "top": {k: v for k, v in mirror.items() if k != "backgrounds"} if isinstance(mirror, dict) else None,
            "backgrounds": rows if isinstance(rows, list) else None,
            "parsed": bool(parsed_mirror), "full_video_hash_verified": verified_mirror})
        # Audit available discovery, not evidence that an unlisted notice never existed.
        end_completion_rows = [{"id": r.get("id"), "title": r.get("title")} for r in erows
                               if re.search(r"maintenan|complet|servers?", r.get("title") or "", re.I)]
        end_social = await x.official_code_items(
            games["endfield"], lambda text: bool(re.search(r"\b(?:maintenance|servers?|online)\b", text, re.I)),
            int(time.time()) - 14 * 86400)
        emit("Endfield completion discovery audit", {
            "listing_candidates": end_completion_rows[:20],
            "official_social": [{"id": it.id, "text": (it.text or "")[:600],
                                 "completed": bool(schedule.maintenance_completed(it))} for it in end_social[:20]],
        })
        interesting = []
        for row in nrows:
            if row["id"] in ("264409", "265321") or ("2026-10-" in row["date"] and "maintenance" in row["title"].lower()):
                raw = await nte_candidate.news_article(fetcher, games["nte"], row)
                if not raw:
                    raise ValueError("NTE detail unavailable")
                ref = int(datetime.combine(date.fromisoformat(row["date"]), datetime.min.time(), timezone.utc).timestamp())
                item = new_schedule._normalize(raw, ref)
                extracts = schedule.extract_all(games["nte"], item)
                snippets = [m.group(0) for m in re.finditer(r".{0,200}(?:Limited Board|[Aa]vailab(?:le|ility):|before the Version|Maintenance Period).{0,180}", item.text)]
                interesting.append({"id": row["id"], "title": row["title"], "url": row["url"],
                                    "extracts": [{"kind": e.kind, "version": e.version, "fields": e.fields} for e in extracts],
                                    "snippets": snippets[:18]})
        emit("NTE historical and current board evidence", interesting)
        nr = next((r for r in nrows if r.get("id") == "264409"), None)
        matches = [r for r in erows if "sanctuary of ink" in (r.get("title") or "").lower()]
        emit("Publisher listing matches", {"nte": nr, "endfield": [{k: r.get(k) for k in ("id", "title", "url")}
                                                                 for r in matches]})
        if nr is None or not matches:
            raise ValueError("publisher historical detail missing")
        nraw = await nte_candidate.news_article(fetcher, games["nte"], nr)
        details = await asyncio.gather(*(endfield.news_article(fetcher, games["endfield"], r) for r in matches))
        if nraw is None or any(p is None for p in details):
            raise ValueError("publisher detail unavailable")
        nte = new_schedule._normalize(nraw, int(datetime.combine(date.fromisoformat(nr["date"]),
                                                                  datetime.min.time(), timezone.utc).timestamp()))
        for game, item in [(games["nte"], nte)] + [(games["endfield"], new_schedule._normalize(p)) for p in details]:
            ext = schedule.extract(game, item)
            emit("Historical official notice extract", {"game": game.key, "url": item.url, "title": item.title,
                 "kind": getattr(ext, "kind", None), "version": getattr(ext, "version", None),
                 "fields": getattr(ext, "fields", None)})



if __name__ == "__main__":
    asyncio.run(main())
