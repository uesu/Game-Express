"""Read-only verification for the ZZZ news and maintenance webhooks; no messages or state."""
import asyncio
import json
import os
import sys

import aiohttp
from dedicated_routes_probe import WEBHOOK, read_json


async def run():
    keys = ("DISCORD_WEBHOOK_NEWS_ZZZ", "DISCORD_WEBHOOK_MAINTENANCE_ZZZ")
    hooks = {key: os.environ.get(key, "").strip() for key in keys}
    bot = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    if not bot or not all(WEBHOOK.fullmatch(hook) for hook in hooks.values()):
        print("::warning title=ZZZ route held::Missing or invalid development credentials")
        return 1
    async with aiohttp.ClientSession(trust_env=False) as session:
        rows = await asyncio.gather(*(read_json(session, hook) for hook in hooks.values()))
        channels = [row.get("channel_id") if isinstance(row, dict) else None for row in rows]
        if not all(isinstance(channel, str) and channel.isdecimal() for channel in channels):
            print("::warning title=ZZZ route held::Webhook metadata unavailable")
            return 1
        channel = await read_json(session, f"https://discord.com/api/v10/channels/{channels[0]}",
                                  headers={"Authorization": f"Bot {bot}"})
    name = channel.get("name") if isinstance(channel, dict) else None
    if not isinstance(name, str) or not name:
        print("::warning title=ZZZ route held::Channel name unavailable")
        return 1
    print(f"::notice title=ZZZ route::news channel name={json.dumps(name[:100], ensure_ascii=True)}; "
          f"maintenance shares news channel={channels[0] == channels[1]}")
    return 0 if channels[0] == channels[1] else 1


if __name__ == "__main__":
    if sys.argv[1:]:
        sys.exit(2)
    sys.exit(asyncio.run(run()))
