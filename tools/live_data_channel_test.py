"""Read-only labelled card previews from public sources; never production state.

Live source data is gathered with a fake Discord client and temporary state. The
previews exercise actual card rendering, not real-time production posting decisions.
This script cannot send Discord messages or claim a lock.
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, runner, schedule  # noqa: E402
from gamexpress.cards import codes_payloads, maintenance_payload, schedule_payload, validate_payload  # noqa: E402
from gamexpress.config import Ping, load_overrides  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from tools import dedicated_channel_rehearsal as dedicated  # noqa: E402
from tools.new_games_runtime_probe import NoNetworkWebhook, setup  # noqa: E402

NOTE = "🧪 LIVE-DATA TEST — source examples; not an announcement; codes unverified"
PROGRAMS = {"nte": ("NTE_GL", "2113193643674681498"),
            "endfield": ("AKEndfield", "2122162758519025850")}



def require(ok):
    if not ok:
        raise ValueError("live-source test boundary held")


async def prepare(ctx, games, settings, overrides, *, include_program_previews=True):
    """Build only bounded, source-backed cards; missing evidence remains missing."""
    out = []
    for key in ("nte", "endfield"):
        game = games[key]
        records = ctx.state.schedule_records(key)
        usable = [(ver, rec.get("data") or {}) for ver, rec in records.items()
                  if isinstance(rec, dict) and type((rec.get("data") or {}).get("maint_start_ts")) is int]
        if not usable:
            print(f"::warning title=Live-source test::{key}: no usable schedule record; omitted")
            continue
        ver, raw = max(usable, key=lambda pair: pair[1]["maint_start_ts"])
        data = dict(raw)
        print(f"::notice title=Live source preview::{key}: schedule={ver}; program time "
              f"{'available' if data.get('program_ts') else 'not found'}")
        payload = schedule_payload(game, data, settings, Ping())
        out.extend([("DISCORD_WEBHOOK_SCHEDULE", payload), (f"DISCORD_WEBHOOK_SCHEDULE_MIRROR_{key.upper()}", payload)])

        # Display both active-labelled and expired-labelled tracker rows in a test
        # card. Tracker status is not proof of redemption or actual expiry.
        found = {}
        for spec in game.codes.get("sources", []):
            if not spec.startswith(("ogc-case:", "gachafeed:")):
                continue
            hits = await ctx.code_sources.fetch(spec)
            for hit in hits or []:
                if not hit.code:
                    continue
                status = "expired" if hit.expired else "active"
                if status not in found:
                    found[status] = {"code": hit.code, "sources": [hit.source],
                                     "expired": hit.expired, "valid_until": hit.expires_at or 0}
        if found:
            payload = codes_payloads(game, list(found.values()), settings, Ping(), ctx.now)[0]
            out.append((f"DISCORD_WEBHOOK_CODES_{key.upper()}", payload))
            print(f"::notice title=Tracker examples::{key}: "
                  f"{json.dumps({k: v['code'] for k, v in found.items()}, ensure_ascii=True)}; source labels only")
        else:
            print(f"::warning title=Live-source test::{key}: no readable tracker examples; omitted")

        # Independently fetch a fixed public announcement; do not join an unnamed
        # program to a version or turn a future reveal into its update version.
        account, tid = PROGRAMS[key]
        tweet = await ctx.x.tweet(tid, account)
        if (isinstance(tweet, dict) and str(tweet.get("author") or "").lower() == account.lower()
                and type(tweet.get("ts")) is int and tweet["ts"] > 0 and tweet.get("text")):
            item = Item("x", key, tid, f"https://x.com/{account}/status/{tid}", "",
                        tweet["text"], tweet["ts"], images=tweet.get("photos") or [],
                        links=tweet.get("links") or [])
            entry = schedule.extract(game, item)
            if entry and entry.kind == "program" and entry.fields.get("program_ts"):
                # Endfield can mention a later 2.0 reveal without identifying
                # the immediately upcoming update. Do not bind it here.
                program_ver = entry.version if key == "nte" else None
                program_data = {"version": program_ver or "Unnumbered", **entry.fields,
                                "title_url": item.url, "source_url": item.url, "images": item.images[:4]}
                program_payload = schedule_payload(game, program_data, settings, Ping())
                if include_program_previews:
                    out.extend([("DISCORD_WEBHOOK_SCHEDULE", program_payload),
                                (f"DISCORD_WEBHOOK_SCHEDULE_MIRROR_{key.upper()}", program_payload)])
                print(f"::notice title=Program source::{key}: official-account post extracted; version "
                      f"{program_ver or 'not established'}; timestamp {entry.fields['program_ts']}")
            else:
                print(f"::warning title=Program source::{key}: no defensible program time extracted; omitted")
        else:
            print(f"::warning title=Program source::{key}: fixed official-account post unavailable; omitted")

        # Reviewed media may only be associated with its explicit reviewed version.
        if key == "nte" and ver == "1.5":
            media = overrides.get("nte", {}).get("1.5", {}).get("launch_video", "")
        elif key == "endfield" and ver.startswith("name:"):
            media = overrides.get("endfield", {}).get("_reviewed_launch_media", {}).get(ver[5:], {}).get("launch_video", "")
        else:
            media = ""
        if media and not await maintenance._verify_launch_video(ctx.fetcher, media, ctx.now, cache={}):
            print(f"::warning title=Live-source test::{key}: reviewed media failed preflight; omitted")
            media = ""
        payload = maintenance_payload(game, ver, "maintenance", start_ts=data["maint_start_ts"],
                                      end_ts=data.get("maint_end_ts"), media_url=media or None)
        out.append((f"DISCORD_WEBHOOK_MAINTENANCE_{key.upper()}", payload))

    old = overrides.get("endfield", {}).get("_reviewed_launch_media", {}).get("Sanctuary of Ink", {})
    phase = old.get("phase2_media") or {}
    video, observed = phase.get("video", ""), phase.get("observed_at", "")
    try:
        observed_ts = int(datetime.fromisoformat(observed.replace("Z", "+00:00")).timestamp())
    except (ValueError, TypeError, AttributeError):
        observed_ts = 0
    if (old.get("reviewed") is True and phase.get("reviewed") is True and observed_ts > 0
            and await maintenance._verify_launch_video(ctx.fetcher, video, ctx.now, cache={})):
        previous = maintenance_payload(games["endfield"], "name:Sanctuary of Ink", "phase2",
                                       start_ts=observed_ts, media_url=video)
        previous = dedicated.mark_test(previous, NOTE + " • PREVIOUS VERSION, observed timestamp; phase inferred")
        out.append(("DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD", previous))
    require(0 < len(out) <= 13 and all(not validate_payload(p) for _, p in out))
    return out


async def main():
    with tempfile.TemporaryDirectory(prefix="live-data-preview-") as tmp:
        games, settings = setup(Path(tmp) / "state.json")
        settings = replace(settings, lookback_hours=24 * 35)
        async with aiohttp.ClientSession(trust_env=False) as session:
            with patch.object(runner, "WebhookClient", NoNetworkWebhook):
                ctx = await runner.run_once(settings, games_all=games, overrides=load_overrides(), session=session)
            require(not ctx.errors)
            previews = await prepare(ctx, games, settings, load_overrides())
            require(all(not validate_payload(dedicated.mark_test(p, NOTE)) for _, p in previews))
            # Emit one copy of each unique rendered card in bounded groups. Mirror
            # previews match the primary and remain validated above.
            unique = [(key, p) for key, p in previews if "MIRROR" not in key]
            for key, payload in unique:
                rendered = json.dumps(dedicated.mark_test(payload, NOTE), ensure_ascii=True, separators=(",", ":"))
                print(f"PREPARED {key}: {rendered}")
            print(f"::notice title=Read-only preview::Validated {len(previews)} labelled cards; no Discord sends")


def self_test():
    import contextlib
    import io
    from types import SimpleNamespace

    from gamexpress.config import load_games, load_settings
    from gamexpress.state import State

    class Source:
        async def fetch(self, spec):
            return []
    class X:
        async def tweet(self, *_args):
            return None
    class Fetcher:
        async def verify_media(self, _url):
            return False
    games = load_games()
    with tempfile.TemporaryDirectory() as tmp:
        state = State.load(Path(tmp) / "state.json")
        for key, ver in (("nte", "1.5"), ("endfield", "name:Meeting You in the World o'Shrooms")):
            state.schedule_records(key)[ver] = {"data": {"version": ver, "maint_start_ts": 1800000000}}
        ctx = SimpleNamespace(state=state, x=X(), code_sources=Source(), fetcher=Fetcher(), now=1800000000)
        # Missing fixture data must warn in a real preview, but those expected
        # diagnostics are assertions here, not live CI source-health annotations.
        with contextlib.redirect_stdout(io.StringIO()) as diagnostics:
            cards = asyncio.run(prepare(ctx, games, load_settings({}), {}))
        assert len(cards) == 6 and all(not validate_payload(p) for _, p in cards)
        warnings = [line for line in diagnostics.getvalue().splitlines() if line.startswith("::warning")]
        assert warnings == [
            f"::{kind}::{key}: {message}; omitted"
            for key in ("nte", "endfield")
            for kind, message in (("warning title=Live-source test", "no readable tracker examples"),
                                  ("warning title=Program source", "fixed official-account post unavailable"))
        ]
        assert "::error::" not in diagnostics.getvalue()
    print("PASS read-only live-source preview missing-data boundary")


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            self_test()
        elif sys.argv[1:] == ["--preview"]:
            asyncio.run(main())
        else:
            raise ValueError("invalid option")
    except Exception:  # noqa: BLE001 — never print credentials or retry an uncertain post
        print("::error title=Live-source preview held::Inspect the read-only run")
        raise SystemExit(1) from None
