"""Offline Feature 6 discovery tests; fixtures do not verify live channel ownership."""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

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

    def test_live_prefixless_channel_identifiers_bind_to_the_configured_channel(self):
        body = feed(entry()).replace(CHANNEL.channel_id, CHANNEL.channel_id[2:])
        body = body.replace("<yt:channelId>", f"<id>yt:channel:{CHANNEL.channel_id[2:]}</id><yt:channelId>", 1)
        self.assertEqual(youtube.parse_feed(body, CHANNEL)[0].video_id, "NAKZwsghrDg")
        with self.assertRaises(SourceUnavailable):
            youtube.parse_feed(body.replace(CHANNEL.channel_id[2:], OTHER.channel_id[2:]), CHANNEL)

    def test_conflicting_feed_id_rejected_even_if_channel_field_matches(self):
        body = feed(entry()).replace("<yt:channelId>", f"<id>yt:channel:{OTHER.channel_id[2:]}</id><yt:channelId>", 1)
        with self.assertRaises(SourceUnavailable):
            youtube.parse_feed(body, CHANNEL)

    def test_entry_count_bound(self):
        with self.assertRaises(SourceUnavailable):
            youtube.parse_feed(feed(entry() * (youtube.MAX_FEED_ENTRIES + 1)), CHANNEL)


def oembed(video="NAKZwsghrDg"):
    return {"type": "video", "provider_name": "YouTube", "title": "Fixture video",
            "author_name": "Fixture channel", "html": f'<iframe src="https://www.youtube.com/embed/{video}?feature=oembed"></iframe>'}


class PreviewCheckTests(unittest.TestCase):
    def test_watch_share_shorts_live_and_tracking_are_canonicalized(self):
        expected = "https://www.youtube.com/watch?v=NAKZwsghrDg"
        urls = ["NAKZwsghrDg", "https://youtu.be/NAKZwsghrDg?si=tracking",
                "http://m.youtube.com/watch?v=NAKZwsghrDg&feature=share",
                "https://www.youtube.com/shorts/NAKZwsghrDg?si=tracking",
                "https://www.youtube.com/live/NAKZwsghrDg",
                "https://www.youtube-nocookie.com/embed/NAKZwsghrDg?autoplay=1"]
        for url in urls:
            self.assertEqual(youtube.canonical_video_url(url), expected)

    def test_untrusted_or_ambiguous_urls_fail_before_requests(self):
        urls = ["https://youtube.com.evil.test/watch?v=NAKZwsghrDg",
                "https://youtu.be/NAKZwsghrDg/extra", "file:///etc/passwd",
                "https://u:p@youtube.com/watch?v=NAKZwsghrDg",
                "https://youtube.com:443/watch?v=NAKZwsghrDg",
                "https://youtube.com/watch?v=NAKZwsghrDg&v=m9bFS7JHFUQ",
                "https://youtube.com/watch?v=invalid", "https://localhost/NAKZwsghrDg"]
        fetcher = type("MetadataFetcher", (), {"get_json": AsyncMock()})()
        for url in urls:
            with self.assertRaises(ValueError):
                asyncio.run(youtube.check_preview(fetcher, url))
        fetcher.get_json.assert_not_called()

    def test_ready_metadata_uses_one_request_without_fetching_thumbnail_or_media(self):
        fetcher = type("MetadataFetcher", (), {"get_json": AsyncMock(return_value=oembed())})()
        result = asyncio.run(youtube.check_preview(fetcher, "https://youtu.be/NAKZwsghrDg?si=x"))
        self.assertEqual(result.status, "metadata_ready")
        self.assertEqual(result.attempts, 1)
        fetcher.get_json.assert_awaited_once_with(
            "https://www.youtube.com/oembed", source="youtube:oembed:NAKZwsghrDg",
            params={"url": "https://www.youtube.com/watch?v=NAKZwsghrDg", "format": "json"},
            retries=0, timeout=8, allow_redirects=False)

    def test_upcoming_stream_oembed_without_optional_title_is_not_falsely_cold(self):
        # Response shape observed live for Silver Palace's upcoming stream:
        # valid YouTube video/iframe but no top-level title. No playback claim.
        data = oembed()
        data.pop("title")
        fetcher = type("MetadataFetcher", (), {"get_json": AsyncMock(return_value=data)})()
        result = asyncio.run(youtube.check_preview(fetcher, "NAKZwsghrDg"))
        self.assertEqual(result.status, "metadata_ready")
        self.assertEqual(result.title, "")
        self.assertEqual(result.attempts, 1)
        fetcher.get_json.assert_awaited_once()

    def test_cold_metadata_retries_once_and_keeps_same_video_url(self):
        fetcher = type("MetadataFetcher", (), {"get_json": AsyncMock(side_effect=[None, oembed()])})()
        with patch.object(youtube.asyncio, "sleep", new_callable=AsyncMock) as sleep:
            result = asyncio.run(youtube.check_preview(fetcher, "NAKZwsghrDg"))
        self.assertEqual(result.status, "metadata_ready")
        self.assertEqual(result.attempts, 2)
        self.assertEqual(fetcher.get_json.await_count, 2)
        self.assertEqual(fetcher.get_json.call_args_list[0], fetcher.get_json.call_args_list[1])
        sleep.assert_awaited_once_with(1)

    def test_unknown_metadata_is_not_a_deleted_video_or_discord_embed_failure(self):
        fetcher = type("MetadataFetcher", (), {"get_json": AsyncMock(return_value=None)})()
        with patch.object(youtube.asyncio, "sleep", new_callable=AsyncMock):
            result = asyncio.run(youtube.check_preview(fetcher, "NAKZwsghrDg"))
        self.assertEqual(result.status, "metadata_unavailable")
        self.assertEqual(result.attempts, 2)
        self.assertEqual(fetcher.get_json.await_count, 2)

    def test_wrong_video_or_provider_or_bad_html_is_not_ready(self):
        for data in [oembed("m9bFS7JHFUQ"), {**oembed(), "provider_name": "other"},
                     {**oembed(), "html": '<iframe src="https://evil.test/embed/NAKZwsghrDg"></iframe>'},
                     {**oembed(), "html": ""}, [],
                     {**oembed(), "html": oembed()["html"] * 2}]:
            self.assertFalse(youtube._valid_oembed(data, "https://www.youtube.com/watch?v=NAKZwsghrDg"))

    def test_absent_blank_removed_and_fallback_routes_do_not_check_metadata(self):
        fetcher = type("MetadataFetcher", (), {"get_json": AsyncMock()})()
        for env in [{}, {CHANNEL.webhook_secret: " "}, {"DISCORD_WEBHOOK_URL": "unused"},
                    {"DISCORD_WEBHOOK_NEWS_WUWA": "unused"}, {"FORCE_WEBHOOK": "unused"}]:
            self.assertIsNone(asyncio.run(youtube.prepare_notification(
                fetcher, env, CHANNEL, youtube.Upload("NAKZwsghrDg", "fixture", 1))))
        fetcher.get_json.assert_not_called()

    def test_prepared_message_is_plain_watch_link_not_components_or_suppressed_embed(self):
        fetcher = type("MetadataFetcher", (), {"get_json": AsyncMock(return_value=oembed())})()
        result = asyncio.run(youtube.prepare_notification(
            fetcher, {CHANNEL.webhook_secret: "private"}, CHANNEL, youtube.Upload("NAKZwsghrDg", "fixture", 1)))
        self.assertEqual(result.payload, {
            "content": "New upload from Wuthering Waves! https://www.youtube.com/watch?v=NAKZwsghrDg",
            "allowed_mentions": {"parse": []}})
        self.assertNotIn("private", repr(result))

    def test_cold_notification_is_deferred_without_transport_or_state_changes(self):
        fetcher = type("MetadataFetcher", (), {"get_json": AsyncMock(return_value=None)})()
        with patch.object(youtube.asyncio, "sleep", new_callable=AsyncMock):
            result = asyncio.run(youtube.prepare_notification(
                fetcher, {CHANNEL.webhook_secret: "private"}, CHANNEL, youtube.Upload("NAKZwsghrDg", "fixture", 1)))
        self.assertIsNone(result.payload)
        self.assertEqual(result.preview.status, "metadata_unavailable")


if __name__ == "__main__":
    unittest.main()
