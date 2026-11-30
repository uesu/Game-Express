"""Read-only, secret-free two-game runtime observation. No production state or Discord.

This is a bounded dry-run of schedule, guarded codes and maintenance, followed by
candidate listing snapshots. It cannot represent the production relay, real ledger,
Discord pacing/checkpoints, other games or new candidate article delivery.
"""
from __future__ import annotations

import asyncio
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import aiohttp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gamexpress import runner  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.sources import endfield, nte_candidate  # noqa: E402


class NoNetworkWebhook:
    """Fail-closed Discord boundary: no session is stored and no request is possible."""

    def __init__(self, *args, **kwargs):
        self.strict_posts = False
        self.unconfirmed_post = False
        self.calls = 0

    async def send(self, *args, **kwargs):
        self.calls += 1
        return SendResult(True, 200, message_id="dry-run")

    async def edit(self, *args, **kwargs):
        self.calls += 1
        return SendResult(True, 200)


def setup(path):
    games = load_games()
    # Only in-memory test copies; checked-in switches and state never change.
    games = {key: replace(games[key], enabled=True, codes={**games[key].codes,
                 "codes_only": False, "guarded": True, "ready": True}) for key in ("nte", "endfield")}
    route = lambda ident: f"https://discord.com/api/webhooks/{ident}/dryrun"  # noqa: E731
    env = {"STATE_PATH": str(path), "DRY_RUN": "1", "ONLY": "schedule,codes,maintenance",
           "MAINTENANCE_GAMES": "nte,endfield", "INTAKE_READER": "off",
           "DISCORD_WEBHOOK_SCHEDULE": route(100000000000000001),
           "DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE": route(100000000000000002),
           "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD": route(100000000000000003),
           "DISCORD_WEBHOOK_MAINTENANCE_NTE": route(100000000000000004),
           "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD": route(100000000000000005),
           "DISCORD_WEBHOOK_CODES_NTE": route(100000000000000006),
           "DISCORD_WEBHOOK_CODES_ENDFIELD": route(100000000000000007)}
    return games, load_settings(env)


async def observe():
    with tempfile.TemporaryDirectory(prefix="new-games-readonly-") as tmp:
        path = Path(tmp) / "state.json"
        games, settings = setup(path)
        started = time.monotonic()
        async with aiohttp.ClientSession() as session:
            with patch.object(runner, "WebhookClient", NoNetworkWebhook):
                ctx = await runner.run_once(settings, games_all=games, overrides={}, session=session)
            elapsed_runner = time.monotonic() - started
            snapshot_start = time.monotonic()
            snapshots = await asyncio.gather(nte_candidate.snapshot(ctx.fetcher),
                                             endfield.snapshot(ctx.fetcher, games["endfield"]))
            print(f"::notice title=New-game combined runtime::runner={elapsed_runner:.1f}s; "
                  f"additional candidate listing snapshots={time.monotonic() - snapshot_start:.1f}s; "
                  f"total={time.monotonic() - started:.1f}s")
            print("::notice title=New-game source result::" + " | ".join(
                f"{key}: schedule_items={len(ctx.items.get(key, []))}, "
                f"verified_X_code_items={len(ctx.code_social_items.get(key, []))}, "
                f"candidate_listing={'unavailable' if rows is None else len(rows)}"
                for key, rows in zip(("nte", "endfield"), snapshots)))
            print("::notice title=Read-only boundaries::synthetic routes; no Discord requests; "
                  "no production state, relay, actual checkpoints or candidate detail delivery; "
                  "two games only; initial silent baseline; counts are not completeness")
            print("::notice title=Source request outcomes::" + ctx.fetcher.summary())
            print(f"::notice title=Probe status::errors={len(ctx.errors)} warnings={len(ctx.warnings)} "
                  f"simulated_webhook_calls={ctx.webhook.calls} state_written={path.exists()}")
            if ctx.errors or path.exists():
                raise RuntimeError("runtime orchestration failed or unexpectedly persisted test state")


def self_test():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "state.json"
        with patch.dict("os.environ", {"FORCE_WEBHOOK": "https://example.invalid/secret",
                                      "PEER_STATE_URL": "https://example.invalid/state"}):
            games, settings = setup(path)
        assert settings.dry_run and settings.state_path == path
        assert settings.features == {"schedule", "codes", "maintenance"}
        assert not settings.peer_state_url and not settings.force_webhook
        assert set(games) == {"nte", "endfield"}
        assert all(g.enabled and not g.codes["codes_only"] and g.codes["guarded"] and g.codes["ready"]
                   for g in games.values())
        configured = load_games()
        assert all(not configured[k].enabled and not configured[k].codes["ready"] for k in games)
        hook = NoNetworkWebhook()
        assert asyncio.run(hook.send("https://example.invalid", {})).ok
        assert asyncio.run(hook.edit("https://example.invalid", "x", {})).ok
        assert hook.calls == 2 and not path.exists()
    print("PASS read-only runtime probe boundaries")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        asyncio.run(asyncio.wait_for(observe(), timeout=540))
    else:
        raise SystemExit("Usage: python tools/new_games_runtime_probe.py [--self-test]")
