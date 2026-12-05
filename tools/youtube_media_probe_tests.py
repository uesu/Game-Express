"""Offline decision tests for the manual media probe, not notification coverage."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import youtube_media_probe as probe


def media(**changes):
    return {"ext": "mp4", "protocol": "https", "vcodec": "avc1", "acodec": "mp4a",
            "url": "https://rr1.googlevideo.com/videoplayback?expire=1", "height": 720,
            **changes}


class MediaProbeTests(unittest.TestCase):
    def test_annotations_escape_commands_and_percent_sequences(self):
        self.assertEqual(probe.annotation("title%0A\r\n::error::injected"),
                         "title%250A%0D%0A::error::injected")

    def test_only_combined_public_https_mp4(self):
        good = media()
        rejected = [media(acodec="none"), media(vcodec="none"), media(acodec=None),
                    media(protocol="m3u8_native"), media(ext="webm"),
                    media(url="http://rr1.googlevideo.com/v"),
                    media(url="https://localhost/v"),
                    media(url="https://rr1.googlevideo.com.evil.example/v"),
                    media(url="https://u:p@rr1.googlevideo.com/v")]
        self.assertEqual(probe.combined_formats({"formats": rejected + [good]}), [good])

    def test_best_combined_resolution_selected(self):
        self.assertEqual([f["height"] for f in probe.combined_formats({
            "formats": [media(height=360), media(height=1080), media(height=720)]
        })], [1080, 720, 360])

    @patch.object(probe.urllib.request, "urlopen")
    def test_access_is_bounded_even_when_range_ignored(self, urlopen):
        response = MagicMock(status=200)
        response.headers = {"Content-Type": "video/mp4"}
        response.read.return_value = b"\x00\x00\x00\x18ftypisom"
        urlopen.return_value.__enter__.return_value = response
        result = probe.check_media(media()["url"])
        response.read.assert_called_once_with(65536)
        self.assertEqual(result["status"], 200)
        self.assertTrue(result["mp4_ftyp_in_first_64_bytes"])
        request = urlopen.call_args.args[0]
        self.assertEqual(request.get_header("Range"), "bytes=0-65535")
        self.assertIsNone(request.get_header("Cookie"))
        self.assertIsNone(request.get_header("Authorization"))

    @patch.object(probe.urllib.request, "urlopen", side_effect=OSError("blocked"))
    def test_media_access_failure_is_not_success(self, _):
        self.assertEqual(probe.check_media(media()["url"]), {"error": "blocked"})

    @patch.object(probe, "check_media")
    @patch.object(probe.subprocess, "run")
    def test_extraction_failure_never_fetches_media(self, run, check):
        run.return_value = subprocess.CompletedProcess([], 1, "null", "TLS failed")
        result = probe.probe(probe.VIDEOS[0])
        self.assertEqual(result["outcome"], "extractor_failed")
        self.assertEqual(result["diagnostic"], "TLS failed")
        check.assert_not_called()
        command = run.call_args.args[0]
        self.assertIn("--skip-download", command)
        self.assertIn("--ignore-config", command)
        self.assertNotIn("--cookies", command)

    @patch.object(probe, "check_media")
    @patch.object(probe.subprocess, "run")
    def test_separate_tracks_do_not_become_candidate(self, run, check):
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps({
            "formats": [media(acodec="none"), media(vcodec="none")]
        }), "")
        self.assertEqual(probe.probe(probe.VIDEOS[1])["outcome"], "no_combined_https_mp4")
        check.assert_not_called()

    @patch.object(probe, "check_media", return_value={"status": 206})
    @patch.object(probe.subprocess, "run")
    def test_candidate_has_audio_video_and_access_result_not_playback_claim(self, run, check):
        chosen = media()
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps({
            "title": "Actual extractor fixture", "formats": [chosen]
        }), "")
        result = probe.probe(probe.VIDEOS[2])
        self.assertEqual(result["outcome"], "candidate_extracted_not_discord_verified")
        self.assertEqual(result["selected"]["acodec"], "mp4a")
        self.assertEqual(result["selected"]["vcodec"], "avc1")
        self.assertEqual(result["access_check"], {"status": 206})
        check.assert_called_once_with(chosen["url"])

    @patch.object(probe.subprocess, "run", side_effect=subprocess.TimeoutExpired("yt-dlp", 100))
    def test_extraction_timeout_is_reported(self, _):
        self.assertEqual(probe.probe(probe.VIDEOS[0])["outcome"], "extractor_timeout")


if __name__ == "__main__":
    unittest.main()
