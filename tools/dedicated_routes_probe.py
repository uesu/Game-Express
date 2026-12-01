"""Read-only verification of dedicated new-game webhook destinations; never logs credentials."""
from __future__ import annotations

import asyncio
import json
import os
import re
import sys

import aiohttp

NAMES = ("DISCORD_WEBHOOK_NEWS_NTE", "DISCORD_WEBHOOK_CODES_NTE", "DISCORD_WEBHOOK_MAINTENANCE_NTE",
         "DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE", "DISCORD_WEBHOOK_NEWS_ENDFIELD",
         "DISCORD_WEBHOOK_CODES_ENDFIELD", "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD",
         "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD", "DISCORD_WEBHOOK_SCHEDULE", "FEATURE3_TEST_WEBHOOK")
WEBHOOK = re.compile(r"https://discord(?:app)?\.com/api/webhooks/[0-9]{1,32}/[A-Za-z0-9._-]{16,256}\Z")


def assess(channels: dict[str, str], names: dict[str, str]) -> dict[str, bool]:
    nte = channels.get("DISCORD_WEBHOOK_NEWS_NTE")
    end = channels.get("DISCORD_WEBHOOK_NEWS_ENDFIELD")
    primary = channels.get("DISCORD_WEBHOOK_SCHEDULE")
    private = channels.get("FEATURE3_TEST_WEBHOOK")
    return {
        "nte_feature_routes_share_channel": bool(nte) and all(channels.get(f"DISCORD_WEBHOOK_{f}_NTE") == nte
                                                                 for f in ("CODES", "MAINTENANCE", "SCHEDULE_MIRROR")),
        "endfield_feature_routes_share_channel": bool(end) and all(channels.get(f"DISCORD_WEBHOOK_{f}_ENDFIELD") == end
                                                                     for f in ("CODES", "MAINTENANCE", "SCHEDULE_MIRROR")),
        "games_and_schedule_are_distinct": bool(nte and end and primary) and len({nte, end, primary}) == 3,
        "nte_channel_name_matches": bool(nte) and names.get(nte) in {"neverness-news", "🚧┊neverness-news"},
        "endfield_channel_name_matches": bool(end) and names.get(end) in {"endfield-news", "🚧┊endfield-news"},
        "schedule_channel_name_matches": bool(primary) and names.get(primary) in {"schedule", "🥮┊schedule"},
        "game_and_schedule_routes_not_private": bool(private and nte and end and primary)
                                                and private not in {nte, end, primary},
    }


async def read_json(session, url, *, label="", **kwargs):
    try:
        async with session.get(url, allow_redirects=False, timeout=aiohttp.ClientTimeout(total=20), **kwargs) as res:
            if label:
                level = "notice" if res.status == 200 else "warning"
                print(f"::{level} title=Channel lookup::{label}: HTTP {res.status}")
            if res.status != 200:
                return None
            data = await res.json(content_type=None)
            return data if isinstance(data, dict) else None
    except Exception:  # noqa: BLE001 — exceptions may contain credential-bearing URLs
        if label:
            print(f"::warning title=Channel lookup::{label}: network or parsing failure")
        return None


async def run():
    hooks = {name: os.environ.get(name, "").strip() for name in NAMES}
    bot = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    invalid = [name for name, value in hooks.items() if not WEBHOOK.fullmatch(value)]
    if not bot or invalid:
        missing = ", ".join(invalid + ([] if bot else ["DISCORD_BOT_TOKEN"]))
        print(f"::warning title=Route probe held::Missing or invalid credentials: {missing}")
        return 1
    async with aiohttp.ClientSession(trust_env=False) as session:
        responses = await asyncio.gather(*(read_json(session, hook) for hook in hooks.values()))
        channels = {}
        for name, response in zip(hooks, responses, strict=True):
            channel = response.get("channel_id") if response else None
            if not isinstance(channel, str) or not channel.isdecimal():
                print(f"::warning title=Route probe held::{name} did not return usable webhook metadata")
                return 1
            channels[name] = channel
        targets = (channels["DISCORD_WEBHOOK_NEWS_NTE"], channels["DISCORD_WEBHOOK_NEWS_ENDFIELD"],
                   channels["DISCORD_WEBHOOK_SCHEDULE"])
        data = await asyncio.gather(*(read_json(session, f"https://discord.com/api/v10/channels/{target}",
                                               label=label, headers={"Authorization": f"Bot {bot}"})
                                      for target, label in zip(targets, ("nte", "endfield", "schedule"), strict=True)))
        channel_names = {target: row.get("name") for target, row in zip(targets, data, strict=True)
                         if isinstance(row, dict) and isinstance(row.get("name"), str)}
        for target, label in zip(targets, ("nte", "endfield", "schedule"), strict=True):
            if target in channel_names:
                safe_name = json.dumps(channel_names[target][:100], ensure_ascii=True).replace("%", "%25")
                print(f"::notice title=Channel name::{label}: {safe_name}")
    checks = assess(channels, channel_names)
    for name, passed in checks.items():
        print(f"::{ 'notice' if passed else 'warning' } title=Route verification::{name}: "
              f"{'PASS' if passed else 'NOT VERIFIED'}")
    return 0 if all(checks.values()) else 1


def self_test():
    channels = {name: ("1" if name.endswith("_NTE") else "2" if name.endswith("_ENDFIELD") else
                       "3" if name == "DISCORD_WEBHOOK_SCHEDULE" else "4") for name in NAMES}
    names = {"1": "neverness-news", "2": "endfield-news", "3": "schedule"}
    assert all(assess(channels, names).values())
    assert all(assess(channels, {"1": "🚧┊neverness-news", "2": "🚧┊endfield-news", "3": "🥮┊schedule"}).values())
    for name in NAMES:
        bad = dict(channels)
        bad[name] = ""
        assert not all(assess(bad, names).values())
    for name in ("DISCORD_WEBHOOK_CODES_NTE", "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD"):
        bad = dict(channels)
        bad[name] = "wrong"
        assert not all(assess(bad, names).values())
    assert not all(assess(channels, {"1": "wrong", "2": "endfield-news", "3": "schedule"}).values())
    assert WEBHOOK.fullmatch("https://discord.com/api/webhooks/123/" + "a" * 20)
    assert not WEBHOOK.fullmatch("https://discord.com.evil.test/api/webhooks/123/" + "a" * 20)
    print("PASS route verification guards")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif sys.argv[1:]:
        sys.exit(2)
    else:
        sys.exit(asyncio.run(run()))
