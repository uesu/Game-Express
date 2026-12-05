"""Offline Feature 6 discovery tests; fixtures do not verify live channel ownership."""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from gamexpress.models import SourceUnavailable  # noqa: E402
from gamexpress.sources import youtube  # noqa: E402

CHANNEL = youtube.Channel("wuwa", "Wuthering Waves", "UC0Bi5KMcECRVYis5Gb_ZYZQ")
OTHER = youtube.Channel("zzz", "Zenless Zone Zero", "UC2SpC8rL9LaeQriE4YNdyzA")


def entry(video="NAKZwsghrDg", published="2026-12-01T01:00:00Z", channel=CHANNEL):
    return (f"<entry><id>yt:video:{video}</id><yt:videoId>{video}</yt:videoId>"
            f"<yt:channelId>{channel.channel_id}</yt:channelId><title>Fixture &amp; title</title>"
            f"<published>{published}</published><updated>2026-12-02T00:00:00Z</updated>"
            '<link rel="alternate" href="https://untrusted.example/not-a-video"/></entry>')


def feed(entries="", channel=CHANNEL):
    return ('<feed xmlns="http://www.w3.org/2005/Atom" '
            'xmlns:yt="http://www.youtube.com/xml/schemas/2015">'
            f"<yt:channelId>{channel.channel_id}</yt:channelId>{entries}</feed>")


class Fetcher:
    def __init__(self, bodies):
        self.bodies, self.calls = bodies, []

    async def get_text(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self.bodies.get(url)


class YouTubeDiscoveryTests(unittest.TestCase):
    def test_owner_manifest_ten_unique_channels_and_exact_secret_names(self):
        channels = youtube.load_channels()
        self.assertEqual(len(channels), 10)
        self.assertEqual({c.key for c in channels}, {
            "silverpalace", "nte", "endfield", "genshin", "starrail", "zzz", "hna",
            "wuwa", "burnnorblaze", "ananta"})
        self.assertEqual(next(c for c in channels if c.key == "wuwa"), CHANNEL)
        self.assertEqual(CHANNEL.webhook_secret, "DISCORD_WEBHOOK_YOUTUBE_WUWA")

    def test_manifest_invalid_or_duplicate_rows_are_not_silently_skipped(self):
        row = {"key": CHANNEL.key, "name": CHANNEL.name, "channel_id": CHANNEL.channel_id}
        bad = [None, {}, [row, row], [dict(row, key="WUWA")], [dict(row, channel_id="bad")],
               [dict(row, name="line\nbreak")], [dict(row, webhook="not allowed")]]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "channels.json"
            for rows in bad:
                with self.subTest(rows=rows):
                    path.write_text(json.dumps(rows))
                    with self.assertRaises(ValueError):
                        youtube.load_channels(path)

    def test_missing_empty_removed_webhook_is_zero_requests_and_no_manifest_read(self):
        fetcher = Fetcher({CHANNEL.feed_url: feed(entry())})
        for env in ({}, {CHANNEL.webhook_secret: ""}, {CHANNEL.webhook_secret: " \t"}):
            with patch.object(youtube, "load_channels", side_effect=AssertionError("must skip")):
                self.assertEqual(asyncio.run(youtube.discover(fetcher, env)), {})
        self.assertEqual(fetcher.calls, [])

    def test_fallback_and_force_webhooks_cannot_activate_discovery(self):
        fetcher = Fetcher({})
        env = {"DISCORD_WEBHOOK_URL": "unused", "DISCORD_WEBHOOK_NEWS_WUWA": "unused",
               "DISCORD_WEBHOOK_YOUTUBE": "unused", "FORCE_WEBHOOK": "unused"}
        self.assertEqual(asyncio.run(youtube.discover(fetcher, env)), {})
        self.assertEqual(fetcher.calls, [])

    def test_only_configured_channel_is_fetched_once_without_retries_or_redirects(self):
        fetcher = Fetcher({CHANNEL.feed_url: feed(entry())})
        result = asyncio.run(youtube.discover(fetcher, {CHANNEL.webhook_secret: "private-value"},
                                             channels=(CHANNEL, OTHER)))
        self.assertEqual(set(result), {"wuwa"})
        self.assertEqual(len(result["wuwa"].uploads), 1)
        self.assertEqual(fetcher.calls, [(CHANNEL.feed_url, {
            "source": "youtube:wuwa", "retries": 0,
            "headers": {"Accept": "application/atom+xml"}, "allow_redirects": False})])
        self.assertNotIn("private-value", repr(result))

    def test_secret_removal_stops_later_requests(self):
        fetcher = Fetcher({CHANNEL.feed_url: feed(entry())})
        env = {CHANNEL.webhook_secret: "private-value"}
        asyncio.run(youtube.discover(fetcher, env, channels=(CHANNEL,)))
        env.pop(CHANNEL.webhook_secret)
        self.assertEqual(asyncio.run(youtube.discover(fetcher, env, channels=(CHANNEL,))), {})
        self.assertEqual(len(fetcher.calls), 1)

    def test_unknown_secret_does_not_activate_known_channels(self):
        fetcher = Fetcher({})
        self.assertEqual(asyncio.run(youtube.discover(
            fetcher, {"DISCORD_WEBHOOK_YOUTUBE_UNKNOWN": "unused"}, channels=(CHANNEL,))), {})
        self.assertEqual(fetcher.calls, [])

    def test_same_timestamp_distinct_ids_are_both_retained_and_canonicalized(self):
        uploads = youtube.parse_feed(feed(entry() + entry("m9bFS7JHFUQ")), CHANNEL)
        self.assertEqual([u.video_id for u in uploads], ["NAKZwsghrDg", "m9bFS7JHFUQ"])
        self.assertEqual(uploads[0].url, "https://www.youtube.com/watch?v=NAKZwsghrDg")
        self.assertEqual(uploads[0].title, "Fixture & title")
        self.assertEqual(uploads[0].published_ts, 1796086800)

    def test_oldest_first_independent_of_feed_order(self):
        uploads = youtube.parse_feed(feed(entry("m9bFS7JHFUQ", "2026-12-02T00:00:00Z") + entry()), CHANNEL)
        self.assertEqual([u.video_id for u in uploads], ["NAKZwsghrDg", "m9bFS7JHFUQ"])

    def test_exact_duplicate_is_deduplicated(self):
        self.assertEqual(len(youtube.parse_feed(feed(entry() + entry()), CHANNEL)), 1)

    def test_conflicting_duplicate_fails_closed(self):
        with self.assertRaises(SourceUnavailable):
            youtube.parse_feed(feed(entry() + entry(published="2026-12-02T01:00:00Z")), CHANNEL)

    def test_empty_valid_feed_distinguished_from_failure(self):
        self.assertEqual(youtube.parse_feed(feed(), CHANNEL), ())
        fetcher = Fetcher({CHANNEL.feed_url: None})
        result = asyncio.run(youtube.discover(fetcher, {CHANNEL.webhook_secret: "private"}, channels=(CHANNEL,)))
        self.assertIsNone(result["wuwa"].uploads)
        self.assertEqual(result["wuwa"].error, "YouTube feed unavailable")

    def test_bad_responses_never_become_empty_baselines(self):
        bad = ["", "<html>blocked</html>", "<feed>", feed(entry(), OTHER),
               feed(entry(channel=OTHER)), feed(entry("invalid")),
               feed(entry(published="bad")), feed(entry(published="2026-12-01T00:00:00")),
               feed(entry()).replace("<id>yt:video:", "<id>foreign:"),
               '<!DOCTYPE feed [<!ENTITY x "expanded">]>' + feed(),
               "x" * (youtube.MAX_FEED_BYTES + 1)]
        for body in bad:
            with self.subTest(body=body[:90]), self.assertRaises(SourceUnavailable):
                youtube.parse_feed(body, CHANNEL)

    def test_partial_bad_feed_is_not_partially_accepted(self):
        with self.assertRaises(SourceUnavailable):
            youtube.parse_feed(feed(entry() + entry("bad")), CHANNEL)

    def test_bad_source_does_not_mask_other_channel_discovery(self):
        fetcher = Fetcher({CHANNEL.feed_url: "blocked", OTHER.feed_url: feed(entry(channel=OTHER), OTHER)})
        result = asyncio.run(youtube.discover(fetcher, {
            CHANNEL.webhook_secret: "private1", OTHER.webhook_secret: "private2"}, channels=(CHANNEL, OTHER)))
        self.assertIsNone(result["wuwa"].uploads)
        self.assertIn("XML", result["wuwa"].error)
        self.assertEqual(len(result["zzz"].uploads), 1)
        self.assertEqual(len(fetcher.calls), 2)

    def test_entry_count_bound(self):
        with self.assertRaises(SourceUnavailable):
            youtube.parse_feed(feed(entry() * (youtube.MAX_FEED_ENTRIES + 1)), CHANNEL)


if __name__ == "__main__":
    unittest.main()
