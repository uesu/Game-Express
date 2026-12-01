"""One-shot labelled channel previews from live public sources; never production state.

Live source data is gathered with a fake Discord client and temporary state. The
previews exercise actual card rendering, not real-time production posting decisions.
A distinct permanent claim is pushed before the first real Discord request.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, runner  # noqa: E402
from gamexpress.candidate_news_runner import _origin_is_authority  # noqa: E402
from gamexpress.cards import codes_payloads, maintenance_payload, schedule_payload, validate_payload  # noqa: E402
from gamexpress.config import Ping, load_overrides  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from tools import dedicated_channel_rehearsal as dedicated  # noqa: E402
from tools import dedicated_routes_probe as routes  # noqa: E402
from tools.new_games_runtime_probe import NoNetworkWebhook, setup  # noqa: E402

LOCK = "tools/live_data_channel_test_lock.json"
NOTE = "🧪 LIVE-SOURCE TEST PREVIEW — historical/current data; not an announcement; codes unverified"



def require(ok):
    if not ok:
        raise ValueError("live-source test boundary held")


async def prepare(ctx, games, settings, overrides):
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

        # Tracker examples are deliberately not treated as verified/redeemable or
        # as proof that the guarded code admission gate would post them.
        for spec in game.codes.get("sources", []):
            if not spec.startswith(("ogc-case:", "gachafeed:")):
                continue
            hits = await ctx.code_sources.fetch(spec)
            hit = next((h for h in (hits or []) if not h.expired and h.code and (not h.expires_at or h.expires_at > ctx.now)), None)
            if hit:
                codes = [{"code": hit.code, "sources": [hit.source], "valid_until": hit.expires_at or 0}]
                out.append((f"DISCORD_WEBHOOK_CODES_{key.upper()}", codes_payloads(game, codes, settings, Ping(), ctx.now)[0]))
                print(f"::notice title=Live source preview::{key}: one unverified tracker code example from {spec}")
                break
        else:
            print(f"::warning title=Live-source test::{key}: no readable active tracker code; omitted")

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
    require(0 < len(out) <= 10 and all(not validate_payload(p) for _, p in out))
    return out


async def main(*, preview=False):
    if not preview:
        require(os.environ.get("GITHUB_REPOSITORY") == "uesu/Game-Express"
            and os.environ.get("GITHUB_REF_NAME") == dedicated.BRANCH
            and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
            and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and _origin_is_authority(ROOT, "uesu/Game-Express"))
        require(await routes.run() == 0)
        hooks = {name: os.environ.get(name, "").strip() for name in routes.NAMES if name != "FEATURE3_TEST_WEBHOOK"}
        require(all(routes.WEBHOOK.fullmatch(value) for value in hooks.values()))
    with tempfile.TemporaryDirectory(prefix="live-data-preview-") as tmp:
        games, settings = setup(Path(tmp) / "state.json")
        settings = replace(settings, lookback_hours=24 * 35)
        overrides = load_overrides()
        async with aiohttp.ClientSession(trust_env=False) as session:
            with patch.object(runner, "WebhookClient", NoNetworkWebhook):
                ctx = await runner.run_once(settings, games_all=games, overrides=overrides, session=session)
            require(not ctx.errors)
            previews = await prepare(ctx, games, settings, overrides)
            require(all(not validate_payload(dedicated.mark_test(p, NOTE)) for _, p in previews))
            if preview:
                for key, payload in previews:
                    marked = dedicated.mark_test(payload, NOTE)
                    require(not validate_payload(marked))
                    rendered = json.dumps(marked, ensure_ascii=True, separators=(",", ":"))
                    print(f"::notice title=Prepared {key}::{rendered[:4500].replace(chr(37), chr(37) + '25')}")
                return
            # A separate new lock is permanently claimed before the first Discord POST.
            dedicated.LOCK = LOCK
            dedicated.NOTE = NOTE
            dedicated.claim(os.environ.get("GITHUB_RUN_ID", ""))
            async def request(method, hook, payload, mid):
                await asyncio.sleep(1.25)
                async with session.request(method, hook, params={"with_components": "true", "wait": "true"},
                                           json=payload, allow_redirects=False,
                                           timeout=aiohttp.ClientTimeout(total=30)) as response:
                    if response.status != 200:
                        return SendResult(False, response.status, ambiguous=True)
                    data = await response.json(content_type=None)
                    return SendResult(True, response.status, message_id=str(data.get("id") or "") if isinstance(data, dict) else None)
            transport = dedicated.Transport(hooks, request)
            for key, payload in previews:
                require((await transport.call("POST", key, payload)).ok)
            require(not transport.held and transport.posts == len(previews) and transport.patches == 0)
            print(f"::notice title=Live-source dedicated rehearsal::{transport.posts} labelled silent previews; "
                  "real source records and test rendering; no production state, no edits; not live automation proof")


def self_test():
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
        cards = asyncio.run(prepare(ctx, games, load_settings({}), {}))
        assert len(cards) == 6 and all(not validate_payload(p) for _, p in cards)
    assert LOCK != "tools/dedicated_channel_rehearsal_lock.json"
    print("PASS live-source preview missing-data and independent-lock boundary")


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            self_test()
        elif sys.argv[1:] == ["--preview"]:
            asyncio.run(main(preview=True))
        elif not sys.argv[1:]:
            asyncio.run(main())
        else:
            raise ValueError("invalid option")
    except Exception:  # noqa: BLE001 — never print credentials or retry an uncertain post
        print("::error title=Live-source rehearsal held::Inspect the run, lock and channels; do not retry blindly")
        raise SystemExit(1) from None
