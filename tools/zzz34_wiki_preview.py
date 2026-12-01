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
        payload = await fetcher.get_json(gachawiki.version_page_url("zzz", "3.4"), source="gachawiki-detail",
                                         headers={"User-Agent": gachawiki.WIKI_UA}, retries=1)
        text = gachawiki._wikitext_of(payload)
        vp = gachawiki.parse_version_page("zzz", text)
        titles = list(dict.fromkeys(b.page for b in vp.banners + vp.specials + vp.outside if b.page))
        pages = gachawiki._revisions_of(await fetcher.get_json(gachawiki.revisions_url("zzz", titles),
                                        source="gachawiki-detail", headers={"User-Agent": gachawiki.WIKI_UA}, retries=1)) if titles else {}
        print("::notice title=ZZZ 3.4 wiki banner pools::" + json.dumps({
            title: gachawiki.parse_banner_page("zzz", content) for title, content in pages.items()},
            ensure_ascii=False), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
