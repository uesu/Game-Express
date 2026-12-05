"""Keyless YouTube upload discovery; no extraction, posting, or runtime state writes.

The finite public Atom feed is not a complete channel archive or a stream lifecycle
API. An entry's video ID is the identity, never its timestamp or mutable title.
"""
from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET

from ..models import SourceUnavailable

MANIFEST = Path(__file__).resolve().parents[2] / "config" / "youtube_channels.json"
CHANNEL_ID = re.compile(r"UC[A-Za-z0-9_-]{22}\Z")
VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}\Z")
KEY = re.compile(r"[a-z][a-z0-9_]{0,47}\Z")
ATOM = "{http://www.w3.org/2005/Atom}"
YT = "{http://www.youtube.com/xml/schemas/2015}"
MAX_FEED_BYTES = 1024 * 1024
MAX_FEED_ENTRIES = 100


@dataclass(frozen=True)
class Channel:
    key: str
    name: str
    channel_id: str

    @property
    def webhook_secret(self) -> str:
        return f"DISCORD_WEBHOOK_YOUTUBE_{self.key.upper()}"

    @property
    def feed_url(self) -> str:
        return f"https://www.youtube.com/feeds/videos.xml?channel_id={self.channel_id}"


@dataclass(frozen=True)
class Upload:
    video_id: str
    title: str
    published_ts: int

    @property
    def url(self) -> str:
        return f"https://www.youtube.com/watch?v={self.video_id}"


@dataclass(frozen=True)
class Discovery:
    channel: Channel
    uploads: tuple[Upload, ...] | None
    error: str = ""


def load_channels(path: Path = MANIFEST) -> tuple[Channel, ...]:
    """Validate the whole manifest before discovery; never quietly drop a bad row."""
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or len(rows) > 100:
        raise ValueError("YouTube manifest must contain a list of at most 100 channels")
    channels = []
    keys: set[str] = set()
    ids: set[str] = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"key", "name", "channel_id"}:
            raise ValueError("YouTube channel needs key, name and channel_id only")
        key, name, channel_id = row["key"], row["name"], row["channel_id"]
        if (not isinstance(key, str) or not KEY.fullmatch(key)
                or not isinstance(name, str) or not name.strip() or len(name) > 100
                or name != name.strip() or any(ord(c) < 32 for c in name)
                or not isinstance(channel_id, str) or not CHANNEL_ID.fullmatch(channel_id)):
            raise ValueError("Invalid YouTube channel identity")
        if key in keys or channel_id in ids:
            raise ValueError("Duplicate YouTube channel key or ID")
        channels.append(Channel(key, name, channel_id))
        keys.add(key)
        ids.add(channel_id)
    return tuple(channels)


def configured_channels(channels: Sequence[Channel], env: Mapping[str, str]) -> tuple[Channel, ...]:
    """Dedicated secret only: no NEWS, URL, FORCE_WEBHOOK or shared fallback."""
    return tuple(channel for channel in channels
                 if isinstance(env.get(channel.webhook_secret), str)
                 and env[channel.webhook_secret].strip())


def parse_feed(text: str, channel: Channel) -> tuple[Upload, ...]:
    """Fail closed on wrong-channel/malformed responses, including partial bad feeds."""
    if (len(text.encode("utf-8")) > MAX_FEED_BYTES
            or "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper()):
        raise SourceUnavailable("YouTube feed exceeded limits or contained an XML declaration")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise SourceUnavailable("YouTube returned invalid Atom XML") from exc
    if root.tag != ATOM + "feed" or root.findtext(YT + "channelId") != channel.channel_id:
        raise SourceUnavailable("YouTube feed channel identity did not match")
    entries = root.findall(ATOM + "entry")
    if len(entries) > MAX_FEED_ENTRIES:
        raise SourceUnavailable("YouTube feed entry limit exceeded")
    uploads: dict[str, Upload] = {}
    for entry in entries:
        video_id = entry.findtext(YT + "videoId") or ""
        if (not VIDEO_ID.fullmatch(video_id)
                or entry.findtext(YT + "channelId") != channel.channel_id
                or entry.findtext(ATOM + "id") != f"yt:video:{video_id}"):
            raise SourceUnavailable("YouTube feed entry identity did not match")
        try:
            published = datetime.fromisoformat((entry.findtext(ATOM + "published") or "").replace("Z", "+00:00"))
            if published.tzinfo is None:
                raise ValueError("Missing timezone")
            timestamp = int(published.timestamp())
            if timestamp <= 0:
                raise ValueError("Invalid publication time")
        except (ValueError, OverflowError, OSError) as exc:
            raise SourceUnavailable("YouTube feed entry has invalid publication time") from exc
        upload = Upload(video_id, entry.findtext(ATOM + "title") or "", timestamp)
        if video_id in uploads and uploads[video_id] != upload:
            raise SourceUnavailable("YouTube feed contains conflicting video identities")
        uploads[video_id] = upload
    return tuple(sorted(uploads.values(), key=lambda upload: (upload.published_ts, upload.video_id)))


async def discover(fetcher, env: Mapping[str, str], *, channels: Sequence[Channel] | None = None) -> dict[str, Discovery]:
    """Zero HTTP calls for absent/removed/blank webhooks, even with fallback secrets.

    All-channel pause/failover and delivery/state decisions belong to the runner.
    One bounded feed request per selected channel; failures cannot become empty baselines.
    """
    if not any(key.startswith("DISCORD_WEBHOOK_YOUTUBE_") and isinstance(value, str) and value.strip()
               for key, value in env.items()):
        return {}
    channels = load_channels() if channels is None else channels
    results = {}
    for channel in configured_channels(channels, env):
        text = await fetcher.get_text(channel.feed_url, source=f"youtube:{channel.key}", retries=0,
                                      headers={"Accept": "application/atom+xml"}, allow_redirects=False)
        if text is None:
            results[channel.key] = Discovery(channel, None, "YouTube feed unavailable")
            continue
        try:
            results[channel.key] = Discovery(channel, parse_feed(text, channel))
        except SourceUnavailable as exc:
            results[channel.key] = Discovery(channel, None, str(exc))
    return results
