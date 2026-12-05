"""Manual, secret-free media extraction experiment; never sends Discord messages."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

VIDEOS = (
    "https://www.youtube.com/watch?v=NAKZwsghrDg",
    "https://www.youtube.com/watch?v=m9bFS7JHFUQ",
    "https://www.youtube.com/watch?v=WrzEepzATZ0",
)
SAMPLE_BYTES = 65536


def combined_formats(info: dict) -> list[dict]:
    """Only standalone HTTPS MP4s with both tracks; never mistake a manifest for a file."""
    def eligible(f: dict) -> bool:
        url = urllib.parse.urlsplit(f.get("url") or "")
        return (
            f.get("ext") == "mp4" and f.get("protocol") == "https"
            and f.get("vcodec") not in (None, "none")
            and f.get("acodec") not in (None, "none")
            and url.scheme == "https" and bool(url.hostname)
            and url.hostname.endswith(".googlevideo.com")
            and not url.username and not url.password
        )
    return sorted(
        (f for f in info.get("formats", []) if eligible(f)),
        key=lambda f: (f.get("height") or 0, f.get("fps") or 0, f.get("tbr") or 0),
        reverse=True,
    )


def check_media(url: str) -> dict:
    """No cookies/extractor headers; read at most 64 KiB, including on HTTP 200."""
    request = urllib.request.Request(url, headers={
        "Range": f"bytes=0-{SAMPLE_BYTES - 1}",
        "User-Agent": "GameExpress-ReadOnlyMediaProbe/1.0",
    })
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            data = response.read(SAMPLE_BYTES)
            return {
                "status": response.status,
                "content_type": response.headers.get("Content-Type"),
                "content_range": response.headers.get("Content-Range"),
                "sample_bytes": len(data),
                "mp4_ftyp_in_first_64_bytes": b"ftyp" in data[:64],
                "note": "Runner reachability only; not Discord playback/audio verification.",
            }
    except (OSError, urllib.error.URLError) as exc:
        return {"error": str(exc)[:1500]}


def probe(url: str) -> dict:
    command = [
        sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-cache-dir",
        "--no-playlist", "--skip-download", "--socket-timeout", "10",
        "--retries", "0", "--extractor-retries", "0", "--js-runtimes", "node",
        "--dump-single-json", url,
    ]
    result = {"input": url}
    try:
        process = subprocess.run(command, capture_output=True, text=True, timeout=100)
    except subprocess.TimeoutExpired:
        return {**result, "outcome": "extractor_timeout"}
    result["diagnostic"] = process.stderr[-6000:]
    if process.returncode:
        return {**result, "outcome": "extractor_failed", "exit_code": process.returncode}
    try:
        info = json.loads(process.stdout)
    except ValueError:
        return {**result, "outcome": "invalid_extractor_json"}
    formats = combined_formats(info)
    result.update({
        "title": info.get("title"), "live_status": info.get("live_status"),
        "format_count": len(info.get("formats", [])),
        "combined_https_mp4_count": len(formats),
    })
    if not formats:
        return {**result, "outcome": "no_combined_https_mp4"}
    selected = formats[0]
    result["selected"] = {key: selected.get(key) for key in (
        "format_id", "width", "height", "fps", "vcodec", "acodec", "tbr", "url",
    )}
    result["access_check"] = check_media(selected["url"])
    result["outcome"] = "candidate_extracted_not_discord_verified"
    return result


def annotation(text: str) -> str:
    """Escape untrusted data before emitting an Actions notice."""
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def main() -> None:
    from yt_dlp.version import CHANNEL, __version__

    if CHANNEL != "stable":
        raise SystemExit(f"Refusing non-stable yt-dlp channel: {CHANNEL}")
    report = {
        "yt_dlp_version": __version__, "channel": CHANNEL,
        "head_sha": os.environ.get("GITHUB_SHA"),
        "limitations": (
            "Temporary URLs may expire or be IP-bound. No Discord request, full download, "
            "decode, audio playback, or Components V2 test is performed. No cookies used."
        ),
        "videos": [probe(url) for url in VIDEOS],
    }
    payload = json.dumps(report, indent=2, ensure_ascii=True)
    Path("youtube-media-probe.json").write_text(payload + "\n", encoding="utf-8")
    # External titles/diagnostics cannot become Actions workflow commands.
    token = uuid.uuid4().hex
    print(f"::stop-commands::{token}", flush=True)
    print(payload, flush=True)
    print(f"::{token}::", flush=True)
    # Also expose bounded results via the checks API when log/artifact redirects
    # are inaccessible from the research sandbox. No API write credential needed.
    print("::notice title=YouTube probe version::" + annotation(__version__), flush=True)
    for item in report["videos"]:
        print("::notice title=YouTube probe result::" + annotation(
            json.dumps(item, ensure_ascii=True)), flush=True)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as stream:
            stream.write("## YouTube media probe (no Discord)\n\n")
            stream.write(f"Stable yt-dlp `{__version__}`; exact head `{report['head_sha']}`.\n\n")
            for item in report["videos"]:
                stream.write(f"- {item['input']}: `{item['outcome']}`\n")
            stream.write("\nFull diagnostics/candidate URLs: JSON artifact. URLs are temporary; "
                         "runner access is not proof of Discord playback.\n")


if __name__ == "__main__":
    main()
