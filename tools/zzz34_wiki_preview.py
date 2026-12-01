"""Read-only live Fandom banner API check; no Discord and no production state."""
import asyncio
import json
import sys
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.sources import gachawiki  # noqa: E402


async def main():
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        result = await gachawiki.fetch_lineup(fetcher, "zzz", "3.4", four_star_count=2)
        print("::notice title=ZZZ 3.4 live Fandom lineup::" + json.dumps({"reachable": result is not None,
              "lineup": result, "health": {k: {"ok": v.ok, "fail": v.fail} for k, v in fetcher.health.items()}},
              ensure_ascii=False), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
