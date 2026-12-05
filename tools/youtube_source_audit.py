"""Explicit manual all-channel feed/page/metadata audit; no webhooks or state writes.

Unlike runtime discovery this OWNER-REQUESTED diagnostic intentionally reads all
manifest channels without notification secrets. It never activates a source or sends.
No yt-dlp, cookies, video/thumbnail download, Discord request or shared state access.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from gamexpress.sources import youtube  # noqa: E402


def _walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk(child)


def parse_tab(body: str | None, channel_id: str, expected_tab: str = "videos") -> dict:
    if body is None:
        return {"status": "page_unavailable"}
    match = re.search(r"(?:var\s+)?ytInitialData\s*=\s*", body)
    if not match:
        return {"status": "initial_data_unavailable"}
    try:
        data, _ = json.JSONDecoder().raw_decode(body[match.end():])
    except ValueError:
        return {"status": "initial_data_invalid"}
    if not isinstance(data, dict) or not isinstance(data.get("metadata"), dict):
        return {"status": "channel_identity_unverified"}
    metadata = data["metadata"].get("channelMetadataRenderer") or {}
    if not isinstance(metadata, dict):
        return {"status": "channel_identity_unverified"}
    if metadata.get("externalId") != channel_id:
        return {"status": "channel_identity_unverified", "observed_id": metadata.get("externalId")}
    selected = next((node["tabRenderer"] for node in _walk(data.get("contents", {}))
                     if isinstance(node.get("tabRenderer"), dict) and node["tabRenderer"].get("selected")), None)
    if not selected or not selected.get("content"):
        return {"status": "tab_content_unavailable", "channel_title": metadata.get("title")}
    if selected.get("title") != {"videos": "Videos", "shorts": "Shorts", "streams": "Live"}[expected_tab]:
        return {"status": "requested_tab_not_exposed", "selected_tab": selected.get("title"),
                "channel_title": metadata.get("title")}
    ids = []
    for node in _walk(selected["content"]):
        video_id = node.get("videoId")
        if isinstance(video_id, str) and youtube.VIDEO_ID.fullmatch(video_id) and video_id not in ids:
            ids.append(video_id)
    return {"status": "observed" if ids else "no_video_ids_observed", "channel_title": metadata.get("title"),
            "selected_tab": selected.get("title"), "leading_ids": ids[:3]}


def notice(title: str, value) -> None:
    text = json.dumps(value, ensure_ascii=True)
    text = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    print(f"::notice title={title}::{text}", flush=True)


async def audit_channel(fetcher, channel: youtube.Channel) -> dict:
    result = {"key": channel.key, "configured_name": channel.name, "channel_id": channel.channel_id,
              "checked_at": datetime.now(timezone.utc).isoformat(), "feed_url": channel.feed_url}
    discovery = await youtube.fetch_feed(fetcher, channel)
    result["feed_error"] = discovery.error
    feed_ids = {item.video_id for item in discovery.uploads or ()}
    result["feed_count"] = len(feed_ids) if discovery.uploads is not None else None
    if discovery.uploads:
        newest = discovery.uploads[-1]
        result["feed_newest"] = {"video_id": newest.video_id, "title": newest.title,
                                 "published_at": datetime.fromtimestamp(newest.published_ts, timezone.utc).isoformat(),
                                 "url": newest.url}
        preview = await youtube.check_preview(fetcher, newest.url)
        result["latest_metadata"] = {"status": preview.status, "attempts": preview.attempts, "author": preview.author}
    result["tabs"] = {}
    for tab in ("videos", "shorts", "streams"):
        body = await fetcher.get_text(
            f"https://www.youtube.com/channel/{channel.channel_id}/{tab}?hl=en&sort=dd",
            source=f"youtube:audit:{channel.key}:{tab}", retries=0, timeout=12,
        )
        observed = parse_tab(body, channel.channel_id, tab)
        if observed.get("leading_ids"):
            observed["leading_in_feed"] = {video_id: (video_id in feed_ids if discovery.uploads is not None else None)
                                           for video_id in observed["leading_ids"]}
        result["tabs"][tab] = observed
    result["http_failures"] = {key: health.last_error for key, health in fetcher.health.items()
                               if channel.key in key.split(":") and health.fail}
    result["limitation"] = "Observed snapshot only; not Discord embed proof or full-history/type-coverage guarantee."
    return result


async def main() -> None:
    import aiohttp

    from gamexpress.http import Fetcher

    channels = youtube.load_channels()
    semaphore = asyncio.Semaphore(3)
    async with aiohttp.ClientSession(trust_env=False) as session:
        fetcher = Fetcher(session, timeout=12)

        async def one(channel):
            async with semaphore:
                return await audit_channel(fetcher, channel)
        results = await asyncio.gather(*(one(channel) for channel in channels))
    header = {"head_sha": os.environ.get("GITHUB_SHA"), "channels": len(channels),
              "feed_ok": sum(row["feed_count"] is not None for row in results),
              "latest_metadata_ready": sum(row.get("latest_metadata", {}).get("status") == "metadata_ready" for row in results),
              "note": "Diagnostic completion is not source-health or Discord playback acceptance."}
    # GitHub limits notices per step; use exactly ten, one for each channel.
    # Keep the overall summary in the first notice rather than losing channel 10.
    for index, result in enumerate(results):
        notice("YouTube channel audit", {**result, **({"audit_summary": header} if index == 0 else {})})
    # Escaped annotations above remain readable via checks API even if log download
    # redirects are inaccessible. Prevent raw external text from issuing commands.
    token = uuid.uuid4().hex
    print(f"::stop-commands::{token}", flush=True)
    print(json.dumps({"summary": header, "results": results}, indent=2, ensure_ascii=True), flush=True)
    print(f"::{token}::", flush=True)


def self_test() -> None:
    identity = youtube.load_channels()[0].channel_id
    data = {"metadata": {"channelMetadataRenderer": {"externalId": identity, "title": "Fixture"}},
            "contents": {"tabs": [{"tabRenderer": {"selected": True, "title": "Videos", "content": {
                "rows": [{"videoRenderer": {"videoId": "NAKZwsghrDg"}},
                         {"videoRenderer": {"videoId": "m9bFS7JHFUQ"}}]}}}]}}
    body = "<script>var ytInitialData = " + json.dumps(data) + ";</script>"
    assert parse_tab(body, identity)["leading_ids"] == ["NAKZwsghrDg", "m9bFS7JHFUQ"]
    assert parse_tab(body, "other")["status"] == "channel_identity_unverified"
    assert parse_tab(None, identity)["status"] == "page_unavailable"
    assert parse_tab("<html>sign in</html>", identity)["status"] == "initial_data_unavailable"
    assert parse_tab(body, identity, "shorts")["status"] == "requested_tab_not_exposed"
    assert parse_tab("var ytInitialData = [];", identity)["status"] == "channel_identity_unverified"
    print("YouTube audit parser: 6 offline checks passed; no network or Discord")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        asyncio.run(main())
