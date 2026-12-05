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
from datetime import date, datetime, timezone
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
    published_text = {}
    for node in _walk(selected["content"]):
        video_id = node.get("videoId")
        if isinstance(video_id, str) and youtube.VIDEO_ID.fullmatch(video_id):
            if video_id not in ids:
                ids.append(video_id)
            published = node.get("publishedTimeText")
            if isinstance(published, dict) and isinstance(published.get("simpleText"), str):
                published_text[video_id] = published["simpleText"][:120]
    return {"status": "observed" if ids else "no_video_ids_observed", "channel_title": metadata.get("title"),
            "selected_tab": selected.get("title"), "leading_ids": ids[:3],
            "leading_published_text": {key: published_text[key] for key in ids[:3] if key in published_text}}


def parse_watch(body: str | None, video_id: str) -> dict:
    """Read public page metadata only, never execute JS or fetch media."""
    if body is None:
        return {"status": "watch_page_unavailable"}
    match = re.search(r"(?:var\s+)?ytInitialPlayerResponse\s*=\s*", body)
    if not match:
        return {"status": "player_metadata_unavailable"}
    try:
        data, _ = json.JSONDecoder().raw_decode(body[match.end():])
    except ValueError:
        return {"status": "player_metadata_invalid"}
    if not isinstance(data, dict):
        return {"status": "video_identity_unverified"}
    if not isinstance(data.get("videoDetails"), dict):
        playability = data.get("playabilityStatus") or {}
        return {"status": "video_identity_unverified", "page_playability_status": playability.get("status"),
                "page_reason": str(playability.get("reason") or "")[:300]}
    if data["videoDetails"].get("videoId") != video_id:
        return {"status": "video_identity_unverified"}
    playability = data.get("playabilityStatus") or {}
    microformat = (data.get("microformat") or {}).get("playerMicroformatRenderer") or {}
    return {"status": "observed", "published_at": microformat.get("publishDate"),
            "playability_status": playability.get("status"), "reason": str(playability.get("reason") or "")[:300],
            "playable_in_embed": playability.get("playableInEmbed"),
            "is_live_content": data["videoDetails"].get("isLiveContent"),
            "is_upcoming": data["videoDetails"].get("isUpcoming")}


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
    oldest_day = ""
    if discovery.uploads:
        oldest_day = datetime.fromtimestamp(discovery.uploads[0].published_ts, timezone.utc).date().isoformat()
        result["feed_oldest_day"] = oldest_day
        newest = discovery.uploads[-1]
        result["feed_newest"] = {"video_id": newest.video_id, "title": newest.title,
                                 "published_at": datetime.fromtimestamp(newest.published_ts, timezone.utc).isoformat(),
                                 "url": newest.url}
        preview = await youtube.check_preview(fetcher, newest.url)
        result["latest_metadata"] = {"status": preview.status, "attempts": preview.attempts,
                                     "author": preview.author, "reason": preview.reason}
        if preview.reason == "invalid_oembed_metadata":
            data = await fetcher.get_json("https://www.youtube.com/oembed", source=f"youtube:audit:{channel.key}:oembed-shape",
                                          params={"url": newest.url, "format": "json"}, retries=0, timeout=8, allow_redirects=False)
            if isinstance(data, dict):
                result["latest_oembed_shape"] = {key: str(data.get(key))[:700]
                                                  for key in ("type", "provider_name", "title", "html")}
        if preview.status != "metadata_ready":
            body = await fetcher.get_text(newest.url, source=f"youtube:audit:{channel.key}:latest-watch",
                                          retries=0, timeout=12)
            result["latest_watch_metadata"] = parse_watch(body, newest.video_id)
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
            head = observed["leading_ids"][0]
            if discovery.uploads is not None and head not in feed_ids:
                # One missing head per tab: distinguish older rolling-window items
                # from unexplained gaps without pretending they are new uploads.
                page = await fetcher.get_text(f"https://www.youtube.com/watch?v={head}",
                                              source=f"youtube:audit:{channel.key}:{tab}:head-watch", retries=0, timeout=12)
                observed["head_watch_metadata"] = parse_watch(page, head)
                published = observed["head_watch_metadata"].get("published_at")
                if isinstance(published, str) and oldest_day:
                    try:
                        observed["head_older_than_feed_day"] = date.fromisoformat(published[:10]) < date.fromisoformat(oldest_day)
                    except ValueError:
                        observed["head_older_than_feed_day"] = None
        result["tabs"][tab] = observed
    stream_ids = result["tabs"]["streams"].get("leading_ids") or []
    if (discovery.uploads and stream_ids and stream_ids[0] == discovery.uploads[-1].video_id
            and "latest_watch_metadata" not in result):
        newest = discovery.uploads[-1]
        body = await fetcher.get_text(newest.url, source=f"youtube:audit:{channel.key}:latest-stream-watch",
                                      retries=0, timeout=12)
        result["latest_watch_metadata"] = parse_watch(body, newest.video_id)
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
    player = {"videoDetails": {"videoId": "NAKZwsghrDg", "isUpcoming": True},
              "playabilityStatus": {"status": "LIVE_STREAM_OFFLINE", "playableInEmbed": True},
              "microformat": {"playerMicroformatRenderer": {"publishDate": "2026-12-01T00:00:00+00:00"}}}
    watch = "var ytInitialPlayerResponse = " + json.dumps(player) + ";"
    assert parse_watch(watch, "NAKZwsghrDg")["published_at"] == "2026-12-01T00:00:00+00:00"
    assert parse_watch(watch, "NAKZwsghrDg")["is_upcoming"] is True
    assert parse_watch(watch, "m9bFS7JHFUQ")["status"] == "video_identity_unverified"
    assert parse_watch(None, "NAKZwsghrDg")["status"] == "watch_page_unavailable"
    print("YouTube audit parser: 10 offline checks passed; no network or Discord")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        asyncio.run(main())
