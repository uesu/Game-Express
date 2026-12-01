"""Read-only source-backed ZZZ 2.7/2.8/3.0 milestone planner preview.

No messages, credentials, production state, inferred media or server-live claims.
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance, schedule  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import twitter  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools.zzz_historical_delivery import ROUTE, HistoricalFetcher, ts  # noqa: E402

# Official ZZZ_EN tweets corresponding to publisher update notices.
CASES = (
    ("2.7", "2035570917128995145", "2026-03-22T04:00:00", "2026-03-23T22:00:00"),
    ("2.8", "2051153598621360608", "2026-05-04T04:00:00", "2026-05-05T22:00:00"),
    ("3.0", "2066370114144862373", "2026-06-15T04:00:00", "2026-06-16T22:00:00"),
)
NOTE = "🧪 HISTORICAL TEST — source notice; simulated clock/state; media and reopening not established"


def require(value):
    if not value:
        raise ValueError("older source preview held")


async def exercise(items):
    game = load_games()["zzz"]
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "zzz",
                              "DISCORD_WEBHOOK_MAINTENANCE_ZZZ": ROUTE})
    sent = []
    class FakeWebhook:
        async def send(self, route, payload, **_kwargs):
            marked = mark_test(payload, NOTE)
            marked["allowed_mentions"] = {"parse": []}
            require(route == ROUTE and not validate_payload(marked))
            sent.append(json.dumps(marked, ensure_ascii=False))
            return SendResult(True, 200, message_id=str(len(sent)))
        async def edit(self, *_args, **_kwargs):
            raise ValueError("unexpected edit")
    class NoHistoricalMedia(HistoricalFetcher):
        async def get_text(self, *_args, **_kwargs):
            return None
    webhook = FakeWebhook()
    for (version, _, pre_text, start_text), item in zip(CASES, items, strict=True):
        pre, start = ts(pre_text), ts(start_text)
        entry = schedule.extract(game, item)
        require(entry is not None and entry.kind == "maintenance" and entry.version == version)
        require(entry.fields.get("preinstall_ts") == pre and entry.fields.get("maint_start_ts") == start
                and entry.fields.get("maint_end_ts") == start + 18000 and item.published_ts < start)
        with tempfile.TemporaryDirectory(prefix="zzz-older-preview-") as directory:
            path = Path(directory) / "state.json"
            state = State.load(path)
            fields = {k: entry.fields[k] for k in ("preinstall_ts", "maint_start_ts", "maint_end_ts")}
            state.schedule_records("zzz")[version] = {"status": "posted", "data": {"version": version, **fields},
                                                       "prov": {k: [40, item.published_ts] for k in fields}}
            state.save()
            async def step(now, include_notice=True, path=path, version=version, item=item):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path),
                          fetcher=NoHistoricalMedia(set()), webhook=webhook, x=None, code_sources=None,
                          now=now, overrides={}, versions={"zzz": {"pre": version}},
                          items={"zzz": [item] if include_notice else []})
                await maintenance.run(ctx)
                require(not ctx.errors and not ctx.warnings)
                ctx.state.save()
            count = len(sent)
            # Simulate first observing the notice, never before its publication.
            first = max(pre + 60, item.published_ts + 1)
            require(first < start)
            await step(pre - 60, include_notice=False)
            await step(first)
            require(len(sent) == count + 1 and f"[ZZZ - {version}] Pre-Load Started" in sent[-1])
            await step(first + 60)
            require(len(sent) == count + 1)
            await step(start + 60)
            require(len(sent) == count + 2 and f"[ZZZ - {version}] Maintenance Started" in sent[-1])
            await step(start + 61)
            require(len(sent) == count + 2)
            await step(start + 18060)
            require(len(sent) == count + 2)  # estimated end alone cannot establish reopening
    print("::notice title=Older ZZZ planner::six fake-transport payloads, replay adds none; "
          "no media or reopening proof; isolated state and simulated clocks", flush=True)


async def collect(session):
    x = twitter.XClient(Fetcher(session), load_settings({}))
    items = []
    for version, ident, _, _ in CASES:
        row = await x.tweet(ident, "ZZZ_EN")
        require(isinstance(row, dict) and str(row.get("author") or "").lower() == "zzz_en"
                and type(row.get("ts")) is int and bool(row.get("text")))
        items.append(Item("x", "zzz", ident, f"https://x.com/ZZZ_EN/status/{ident}", "",
                          row["text"], row["ts"]))
        print(f"::notice title=Older ZZZ official source::{version} account and timestamp verified", flush=True)
    return items


async def self_test():
    from datetime import datetime, timedelta, timezone
    items = []
    for version, ident, pre, start in CASES:
        p = datetime.fromisoformat(pre).replace(tzinfo=timezone.utc) + timedelta(hours=8)
        m = datetime.fromisoformat(start).replace(tzinfo=timezone.utc) + timedelta(hours=8)
        text = (f'Version {version} "Test" Pre-Download & Update Notice\n'
                f'[Pre-Download Period]\n{p:%Y/%m/%d %H:%M} (UTC+8) – {m:%Y/%m/%d} 05:50 (UTC+8)\n'
                f'[Version Update Time]\n{m:%Y/%m/%d %H:%M} (UTC+8): We estimate this will take five hours.')
        items.append(Item("x", "zzz", ident, f"https://x.com/ZZZ_EN/status/{ident}", "", text, ts(pre) + 900))
    await exercise(items)
    print("PASS older ZZZ planner self-test", flush=True)


async def main():
    async with aiohttp.ClientSession(trust_env=False) as session:
        await exercise(await collect(session))


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            asyncio.run(self_test())
        elif sys.argv[1:] == ["--preview"]:
            asyncio.run(main())
        else:
            raise ValueError("invalid mode")
    except Exception:  # noqa: BLE001 — no sensitive data in logs
        print("::error title=Older ZZZ preview held::Official source or planner assertion failed", flush=True)
        raise SystemExit(1) from None
