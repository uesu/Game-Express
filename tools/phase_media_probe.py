"""Read-only launcher snapshot and fixed historical media preflights; no state or Discord."""
from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

import aiohttp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gamexpress import maintenance  # noqa: E402
from gamexpress.http import Fetcher  # noqa: E402
from gamexpress.sources import launcher  # noqa: E402

ZZZ = {
    "3.3 first video": "https://fastcdn.hoyoverse.com/static-resource-v2/2026/10/19/d9666bfb6df441d244dc24dfdfac5a58_8954332136235293402.webm",
    "3.3 first image": "https://fastcdn.hoyoverse.com/static-resource-v2/2026/10/19/7fed3cc9957dc9d9ee124489ca986432_2474341198014569023.webp",
    "3.3 later video": "https://fastcdn.hoyoverse.com/static-resource-v2/2026/11/09/e4949966c2e5037c4faf887cb29abb15_626007086342027565.webm",
    "3.3 later image": "https://fastcdn.hoyoverse.com/static-resource-v2/2026/11/09/ec930c54619b8284230739491e6fdc0a_8103163892211065846.webp",
}
BASE = "https://gl-utils-public.hg-cdn.com/hg-utils/prod/eppcsuwqpaueijqk/YDUTE5gscDZ229CW/"
ENDFIELD = {
    "1.6 first video": BASE + "96/b5/96b543cae04aaf6fe69e795c86602536.mp4",
    "1.6 later video": BASE + "3e/78/3e785e7fd09b13750d20b4c2e2f1fda0.mp4",
}


async def observe():
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=25)) as session:
        fetcher = Fetcher(session)
        now = int(time.time())
        info, endfield = await asyncio.gather(launcher.hoyoplay_basic_info(fetcher),
                                              launcher.gryphline_main_background(fetcher))
        rows = info.get("U5hbdsT9W7", [])
        print(f"::notice title=ZZZ launcher::ZZZ current launcher: entries={len(rows)} videos={sum(bool(x.get('video')) for x in rows)} "
              f"images={sum(bool(x.get('background')) for x in rows)}; no phase or version asserted")
        print("::notice title=Endfield launcher::Endfield current launcher: " + ("unavailable" if endfield is None else
              f"video={bool(endfield.get('video'))} image={bool(endfield.get('image'))} "
              f"image_md5={bool(endfield.get('image_md5'))}") + "; no phase or version asserted")
        async def check(name, url):
            video = name.endswith("video")
            ok = await (maintenance._verify_launch_video(fetcher, url, now, cache={}) if video
                        else maintenance._verify_url(fetcher, url, now, cache={}))
            print(f"::notice title=Media preflight::{name}: {'preflight passed' if ok else 'unavailable or failed preflight'}")
        await asyncio.gather(*(check(name, url) for name, url in {**ZZZ, **ENDFIELD}.items()))
        print("::notice title=Probe limits::Bounded signature checks only; no playback, first-availability or phase-identity proof. "
              "No webhook, credentials, or production state accessed.")


def self_test():
    assert len(ZZZ) == 4 and len(ENDFIELD) == 2
    assert all(url.startswith("https://fastcdn.hoyoverse.com/") for url in ZZZ.values())
    assert all(url.startswith(BASE) for url in ENDFIELD.values())
    print("PASS fixed public research targets")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        asyncio.run(observe())
    else:
        raise SystemExit("usage: phase_media_probe.py [--self-test]")
