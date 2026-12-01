"""Read-only current NTE/Endfield schedule and code-source discovery.

Uses the real runtime in a temporary state directory with a network-disabled Discord
boundary. Printed results are bounded public source metadata, never credentials/state.
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import runner, schedule  # noqa: E402
from gamexpress.config import load_overrides  # noqa: E402
from gamexpress.sources import endfield, nte_candidate  # noqa: E402
from tools.new_games_runtime_probe import NoNetworkWebhook, setup  # noqa: E402


def emit(title: str, value) -> None:
    # Actions commands cannot receive unescaped newlines or percent signs.
    msg = json.dumps(value, ensure_ascii=True, separators=(",", ":"), default=str)[:3000]
    print(f"::notice title={title}::{msg.replace('%', '%25')}", flush=True)


async def observe() -> None:
    with tempfile.TemporaryDirectory(prefix="live-games-discovery-") as temp:
        games, settings = setup(Path(temp) / "state.json")
        settings = replace(settings, lookback_hours=24 * 35)
        async with aiohttp.ClientSession() as session:
            with patch.object(runner, "WebhookClient", NoNetworkWebhook):
                ctx = await runner.run_once(settings, games_all=games, overrides=load_overrides(), session=session)
            for key in ("nte", "endfield"):
                game = games[key]
                rows = ctx.items.get(key, [])
                extracts = schedule.version_extracts(ctx, game)
                samples = []
                for ver, entries in extracts.items():
                    for entry in entries:
                        if entry.kind in ("program", "banner", "maintenance"):
                            samples.append({"version": ver, "kind": entry.kind, "source": entry.item.source,
                                            "url": entry.item.url, "title": entry.item.title[:200],
                                            "fields": entry.fields})
                emit(f"{key} current extracts", samples[-12:])
                records = ctx.state.schedule_records(key)
                emit(f"{key} schedule records", [{"identity": ver, "status": rec.get("status"),
                     "data": rec.get("data")} for ver, rec in list(records.items())[-4:]])
                health = {"items": len(rows), "reachable": ctx.reachable.get(key),
                          "errors": len(ctx.errors), "warnings": len(ctx.warnings)}
                reader = nte_candidate if key == "nte" else endfield
                listing = await (reader.snapshot(ctx.fetcher) if key == "nte" else reader.snapshot(ctx.fetcher, game))
                if listing is None:
                    chosen = None
                else:
                    chosen = sorted((r for r in listing if schedule.wants(game)(r.get("title", ""))),
                                    key=lambda r: str(r.get("date") or r.get("ts") or ""), reverse=True)
                emit(f"{key} public listing", None if chosen is None else
                     [{k: r.get(k) for k in ("id", "title", "date", "ts", "url")} for r in chosen[:6]])
                code_results = []
                for spec in game.codes.get("sources", []):
                    if spec.startswith(("reddit", "x", "endfield-news")):
                        continue
                    hits = await ctx.code_sources.fetch(spec)
                    code_results.append({"source": spec, "status": "unavailable" if hits is None else "readable",
                                         "examples": [{"code": h.code, "expired": h.expired,
                                                       "expires_at": h.expires_at} for h in (hits or [])[:3]]})
                emit(f"{key} health and codes", {"health": health, "codes": code_results})


def self_test() -> None:
    import io
    from contextlib import redirect_stdout
    out = io.StringIO()
    with redirect_stdout(out):
        emit("example", {"title": "line\n% special", "n": 2})
    assert "%25" in out.getvalue() and "\\n" in out.getvalue() and len(out.getvalue().splitlines()) == 1
    print("PASS read-only bounded annotations")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        asyncio.run(observe())
    else:
        raise SystemExit("usage: live_games_discovery.py [--self-test]")
