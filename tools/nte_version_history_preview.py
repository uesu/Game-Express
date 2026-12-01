"""Read-only actual-source NTE version-label preview. Never posts or saves live state."""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
import time
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import new_schedule, nte_launcher  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools.zzz_older_source_delivery import ts  # noqa: E402

START = ts("2026-12-01T22:00:00")
HOOK = "https://discord.com/api/webhooks/333333333333333331/test"


class Fake:
    def __init__(self):
        self.edits, self.sends = [], []
    async def send(self, *_args, **_kwargs):
        self.sends.append(True)
        return SendResult(False, 0, ambiguous=True)
    async def edit(self, _hook, mid, payload):
        self.edits.append((mid, payload))
        return SendResult(True, 200)


async def main():
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        game, now = load_games()["nte"], int(time.time())
        if not START <= now <= START + maintenance.ACTIVE_WINDOW_S:
            raise ValueError("outside actual event preview window")
        fetcher = Fetcher(session)
        feed = await fetcher.get_json(nte_launcher.NTE_FEED, source="nte-peebify-feed-research", retries=0,
                                      timeout=12, allow_redirects=False)
        if isinstance(feed, dict) and isinstance(feed.get("backgrounds"), list) and len(feed["backgrounds"]) == 1:
            row = feed["backgrounds"][0]
            print("::notice title=NTE wallpaper feed shape::" + json.dumps({
                "top_static_keys": [k for k in feed if k.startswith("static")],
                "row_static_keys": [k for k in row if k.startswith("static")] if isinstance(row, dict) else [],
                "static_file": feed.get("staticFile"), "static_hash": feed.get("staticFileHash"),
                "static_type": feed.get("staticFileType"),
                "row_static_file": row.get("staticFile") if isinstance(row, dict) else None,
                "row_static_hash": row.get("staticFileHash") if isinstance(row, dict) else None,
                "row_static_type": row.get("staticFileType") if isinstance(row, dict) else None}), flush=True)
        parsed = nte_launcher.parse_feed(feed)
        if not parsed or not parsed.get("image"):
            raise ValueError("expected single matching NTE feed video and still")
        image_ok = await fetcher.verify_nte_feed_image(parsed["image"], parsed["image_sha256"])
        print(f"::notice title=NTE still full digest::verified={image_ok}; no version or phase assigned", flush=True)
        if not image_ok:
            raise ValueError("NTE feed still failed bounded format/digest verification")
        history = await new_schedule.fetch_nte_launch_history(fetcher, game, now)
        ver = maintenance._nte_history_version(game, history, START, now)
        print("::notice title=NTE history source result::" + json.dumps({
            "count": len(history) if isinstance(history, list) else None,
            "version": ver,
            "items": [{"id": it.id, "title": it.title, "reference": it.reference_ts,
                       "official": maintenance.nte_maintenance._official(it, now),
                       "extract": repr(maintenance.schedule.extract(game, it))[:600]}
                      for it in (history or [])]}, ensure_ascii=False), flush=True)
        if ver != "1.5":
            raise ValueError("official history did not uniquely establish expected current version")
        with tempfile.TemporaryDirectory(prefix="nte-version-preview-") as tmp:
            state = State.load(Path(tmp) / "state.json")
            record = state.maintenance_record("nte")
            record.update(seeded_at=START - 3600, nte_events={"2026-12-02": {
                "status": "posted", "message_id": "123", "start_ts": START, "end_ts": START + 18000,
                "media_url": "https://ntevmg.perfectworld.com/webops/nte/121en.jpg", "urls": [],
                "display_version": ""}})
            fake = Fake()
            settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                                      "DISCORD_WEBHOOK_MAINTENANCE_NTE": HOOK})
            ctx = Ctx(settings=settings, games=[game], state=state, fetcher=fetcher, webhook=fake,
                      x=None, code_sources=None, overrides={}, now=now, items={"nte": []}, versions={"nte": {}})
            try:
                await maintenance._run_nte_standalone(ctx, game, HOOK, "fixture", record, {},
                                                      ephemeral=False, verified_cache={})
            except Exception as exc:
                print(f"::notice title=NTE fake edit exception::{type(exc).__name__}: {exc}", flush=True)
                raise
            print("::notice title=NTE fake edit result::" + json.dumps({
                "errors": ctx.errors, "warnings": ctx.warnings, "sends": len(fake.sends),
                "edits": len(fake.edits), "display_version": record["nte_events"]["2026-12-02"].get("display_version")
            }), flush=True)
            if (ctx.errors or ctx.warnings or fake.sends or len(fake.edits) != 1
                    or fake.edits[0][0] != "123" or "[NTE - 1.5] Maintenance Started" not in json.dumps(fake.edits[0][1])
                    or fake.edits[0][1].get("allowed_mentions") != {"parse": []}):
                raise ValueError("fake in-place label edit failed")
            await maintenance._run_nte_standalone(ctx, game, HOOK, "fixture", record, {},
                                                  ephemeral=False, verified_cache={})
            if fake.sends or len(fake.edits) != 1:
                raise ValueError("replay changed a card")
        print("::notice title=NTE official version preview::latest numbered patch notes identify 1.5; "
              "isolated fake in-place label edit, no ping, no Discord; replay none", flush=True)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"::notice title=NTE preview exception::{type(exc).__name__}: {exc}", flush=True)
        raise
