"""Read-only probe: resolve the Wuthering Waves launcher KV chain on GitHub runners.

Run from source_research_probe.yml scope=kuro-kv-probe. The Kuro launcher CDN
refuses non-runner environments, so this fetches the production chain — the
new-protocol index (versions + background function code) and the dated
background slot — through the same `kuro` sources the live monitor uses, and
prints the live/pre versions plus the current launcher KV (background video +
artwork) with their metadata and asset dates. Sends nothing.
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import aiohttp  # noqa: E402

from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.sources import kuro  # noqa: E402


async def main() -> None:
    async with aiohttp.ClientSession(trust_env=False,
                                     timeout=aiohttp.ClientTimeout(total=35)) as session:
        fetcher = Fetcher(session)
        versions = await kuro.launcher_versions(fetcher)
        media = await kuro.launcher_media(fetcher, versions)
        report = ("VERSIONS: " + json.dumps(versions, ensure_ascii=False) + "\n"
                  "KV: " + json.dumps(media, ensure_ascii=False, indent=1) + "\n")
        print(report, flush=True)
        # Job logs are not always downloadable and the step summary is not always
        # populated; mirror the resolved KV into check-run annotations, which the
        # API always carries. Bounded per annotation (1 KB message limit).
        print("::notice title=kuro-kv versions::"
              + json.dumps(versions, ensure_ascii=False)[:800], flush=True)
        video_meta = media.get("video_meta") or {}
        artwork_meta = media.get("artwork_meta") or {}
        print("::notice title=kuro-kv video::" + str(media.get("video") or "")[:800], flush=True)
        print("::notice title=kuro-kv video-meta::"
              + json.dumps(video_meta, ensure_ascii=False)[:800], flush=True)
        print("::notice title=kuro-kv artwork::" + str(media.get("artwork") or "")[:800], flush=True)
        print("::notice title=kuro-kv artwork-meta::"
              + json.dumps(artwork_meta, ensure_ascii=False)[:800], flush=True)


if __name__ == "__main__":
    asyncio.run(main())
