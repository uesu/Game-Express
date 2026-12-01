"""Read-only, secret-free two-game runtime observation. No production state or Discord.

This is a bounded dry-run of schedule, guarded codes and maintenance, followed by
candidate listing snapshots. It cannot represent the production relay, real ledger,
Discord pacing/checkpoints, other games or new candidate article delivery.
"""
from __future__ import annotations

import asyncio
import hashlib
import io
import json
import re
import struct
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

import aiohttp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gamexpress import maintenance, runner  # noqa: E402
from gamexpress.config import load_games, load_overrides, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import BROWSER_UA  # noqa: E402
from gamexpress.sources import endfield, launcher, nte_candidate, nte_launcher  # noqa: E402

# Public launcher research only: no executable downloads, Discord, or production state.
NTE_GLOBAL_VERSION = "https://ntecdn2.perfectworld.com/hd/publish_PC/launcher/Version.ini"
NTE_GLOBAL_HOSTS = {"ntecdn1.perfectworld.com", "ntecdn2.perfectworld.com"}
NTE_METADATA_LIMIT = 4 * 1024 * 1024
NTE_LIST_PATH = re.compile(r"/hd/publish_PC/launcher/[0-9][0-9A-Za-z._-]{0,79}/AllFiles\.xml")
NTE_BACKGROUND_PATH = re.compile(r"/ResFilesM/3000001/bgimgs/[A-Za-z0-9._-]{1,100}")
ENDFIELD_CLIP_BASE = ("https://gl-utils-public.hg-cdn.com/hg-utils/prod/"
                      "eppcsuwqpaueijqk/YDUTE5gscDZ229CW/")
ENDFIELD_CLIPS = {
    "1.4": ENDFIELD_CLIP_BASE + "aa/f5/aaf5ac1d9daa01523bc186b4e3599476.mp4",
    "1.5": ENDFIELD_CLIP_BASE + "36/07/3607ba2c86410df64d7eee11eb1d90e3.mp4",
    "1.6 phase one": ENDFIELD_CLIP_BASE + "96/b5/96b543cae04aaf6fe69e795c86602536.mp4",
    "1.6 phase two": ENDFIELD_CLIP_BASE + "3e/78/3e785e7fd09b13750d20b4c2e2f1fda0.mp4",
    "1.7 phase one": ENDFIELD_CLIP_BASE + "1a/ac/1aaccbf685888149b299a1a854d68546.mp4",
}
PEEBIFY_NTE = {
    "video": ("https://peebify.net/launcher/wallpaper/neverness-to-everness/wallpaper-custom.mp4?v=eb075979",
              "eb07597926ca3dc1f49da3926e4b66df337febde5690728d77fce837f9db955f"),
    "image": ("https://peebify.net/launcher/wallpaper/neverness-to-everness/static-custom.webp?v=d624c57e",
              "d624c57ec4db0a4327799c9cb0afdbb5b2999565afd5e6441642889648897cfb"),
}
PEEBIFY_SAMPLE_LIMIT = 48 * 1024 * 1024


async def peebify_nte_sample_digest(session, kind, expected, *, limit=PEEBIFY_SAMPLE_LIMIT):
    """Stream one fixed reviewed sample into a digest only, without retaining its bytes."""
    if kind not in PEEBIFY_NTE or not re.fullmatch(r"[0-9a-f]{64}", expected):
        return "invalid input"
    url = PEEBIFY_NTE[kind][0]
    try:
        async with session.get(url, allow_redirects=False, timeout=aiohttp.ClientTimeout(total=45),
                               headers={"Accept-Encoding": "identity", "User-Agent": BROWSER_UA,
                                        "Referer": "https://peebify.net/"}) as response:
            if response.status != 200:
                return f"HTTP {response.status}"
            if response.headers.get("Content-Encoding", "identity").lower() not in ("", "identity"):
                return "unexpected content encoding"
            declared = response.headers.get("Content-Length")
            if declared and (not declared.isdecimal() or int(declared) > limit):
                return "invalid or oversized content length"
            digest = hashlib.sha256()
            prefix = bytearray()
            size = 0
            async for chunk in response.content.iter_chunked(65536):
                size += len(chunk)
                if size > limit:
                    return "size limit exceeded"
                if len(prefix) < 16:
                    prefix.extend(chunk[:16 - len(prefix)])
                digest.update(chunk)
            if not size or (declared and int(declared) != size):
                return "empty or truncated response"
            mime = response.headers.get("Content-Type", "").split(";")[0].strip().lower()
            video = (len(prefix) >= 12 and prefix[4:8] == b"ftyp"
                     and prefix[8:12] not in (b"avif", b"avis", b"heic", b"heix", b"mif1", b"msf1"))
            image = len(prefix) >= 12 and prefix[:4] == b"RIFF" and prefix[8:12] == b"WEBP"
            if (kind == "video" and not (video and mime in ("video/mp4", "application/octet-stream"))
                    or kind == "image" and not (image and mime in ("image/webp", "application/octet-stream"))):
                return "unexpected media format"
            return f"{'match' if digest.hexdigest() == expected else 'hash mismatch'} ({size} bytes)"
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError, OSError):
        return "unavailable"


async def endfield_reviewed_clip_probe(fetcher, now):
    """Five fixed user-identified clips; 64-byte format checks, no media download or Discord."""
    results = await asyncio.gather(*(maintenance._verify_launch_video(fetcher, url, now, cache={})
                                     for url in ENDFIELD_CLIPS.values()))
    return "; ".join(f"{name}={'pass' if ok else 'unavailable'}"
                     for name, ok in zip(ENDFIELD_CLIPS, results))


async def nte_feed_probe(fetcher):
    """Exercise the fixed feed parser and full-digest verifier without state or Discord."""
    item = await nte_launcher.background(fetcher)
    if item is None:
        return "unavailable or unsupported"
    verified = await fetcher.verify_nte_feed_video(item["video"], item["sha256"])
    return f"single candidate; full_digest={'match' if verified else 'unavailable or mismatch'}"


async def endfield_launcher_background_probe(fetcher, now):
    """Check the production launcher-slot parser and optional video preflight, read-only."""
    background = await launcher.gryphline_main_background(fetcher)
    if background is None:
        return "unavailable or unsupported"
    video = background.get("video") or ""
    verified = bool(video and await maintenance._verify_launch_video(fetcher, video, now, cache={}))
    return (f"image={'present' if background.get('image') else 'absent'}; "
            f"video={'present' if video else 'absent'}; video_preflight={'pass' if verified else 'not passed'}")


async def endfield_launcher_art_probe(fetcher, now):
    """Bounded metadata query and up to four image preflights; no Discord/state."""
    art = await launcher.gryphline_version_art(fetcher, now)
    items = list(sorted(art.items()))[:4]
    checks = await asyncio.gather(*(maintenance._verify_url(fetcher, row["artwork"], now, cache={})
                                    for _, row in items))
    return f"explicitly named={len(art)}; checked={len(checks)}; image_preflights_passed={sum(checks)}"


def nte_file_list_url(raw):
    if not isinstance(raw, bytes) or len(raw) > 65536:
        return None
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None
    values = re.findall(r"(?im)^[ \t]*FileListURL[ \t]*=[ \t]*([^\r\n]*?)[ \t]*\r?$", text)
    if len(values) != 1:
        return None
    url = values[0]
    try:
        parts = urlsplit(url)
        if (parts.scheme != "https" or parts.hostname not in NTE_GLOBAL_HOSTS
                or parts.username or parts.password or parts.port not in (None, 443)
                or parts.query or parts.fragment or not NTE_LIST_PATH.fullmatch(parts.path)):
            return None
    except ValueError:
        return None
    return url


def nte_background_inventory(raw):
    """List exact global launcher background filenames; never infer a game/phase."""
    if (not isinstance(raw, bytes) or len(raw) > NTE_METADATA_LIMIT or b"\x00" in raw
            or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper()):
        return None
    try:
        root = ET.fromstring(raw)
    except (ET.ParseError, ValueError):
        return None
    if root.tag not in ("All_Files", "AllFiles", "Files"):
        return None
    files = root.findall("File")
    if not files or len(files) > 100_000:
        return None
    paths = [entry.get("Path", "") for entry in files if entry.get("Path", "").startswith(
        "/ResFilesM/3000001/bgimgs/")]
    if (len(paths) > 200 or len(set(paths)) != len(paths)
            or any(not NTE_BACKGROUND_PATH.fullmatch(p) or p.rsplit("/", 1)[-1] in (".", "..") for p in paths)):
        return None
    return sorted(path.rsplit("/", 1)[-1] for path in paths)


def nte_manifest_shape(raw):
    """Report only bounded structural metadata to explain unsupported responses."""
    if b"\x00" in raw or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        return "unsafe or unsupported XML encoding"
    try:
        root = ET.fromstring(raw)
    except (ET.ParseError, ValueError):
        return f"not supported XML; bytes={len(raw)}"
    def tag(value):
        return value if isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.:-]{1,60}", value) else "other"
    children = sorted({tag(child.tag) for child in list(root)[:1000]})[:8]
    return f"root={tag(root.tag)} children={','.join(children)} bytes={len(raw)}"


def nte_config_shape(raw):
    """Inspect only a single small config.json in memory; never extract files to disk."""
    if not isinstance(raw, bytes) or len(raw) > 256 * 1024:
        return "invalid archive size"
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            if (len(entries) != 1 or entries[0].filename != "config.json" or entries[0].is_dir()
                    or entries[0].flag_bits & 1 or entries[0].file_size > 65536):
                return "unsupported archive"
            with archive.open(entries[0]) as stream:
                body = stream.read(65537)
            if len(body) != entries[0].file_size or len(body) > 65536:
                return "invalid extracted size"
        value = json.loads(body)
        if not isinstance(value, dict):
            return "invalid JSON shape"
        keys = sorted(key for key in value if isinstance(key, str) and re.fullmatch(r"[A-Za-z0-9_]{1,32}", key))[:16]
        video = value.get("video")
        filename = video if isinstance(video, str) and re.fullmatch(r"[A-Za-z0-9._-]{1,100}", video) else "unknown"
        return f"keys={','.join(keys)}; video_filename={filename}"
    except (zipfile.BadZipFile, OSError, RuntimeError, EOFError, ValueError, UnicodeDecodeError, RecursionError):
        return "invalid archive or JSON"


def nte_archive_video_digest(raw, filename, expected):
    """Digest one bounded ZIP entry in memory; never extract files to disk."""
    if (not isinstance(raw, bytes) or len(raw) > PEEBIFY_SAMPLE_LIMIT
            or not isinstance(filename, str) or not re.fullmatch(r"[A-Za-z0-9_-]+\.mp4", filename)
            or not re.fullmatch(r"[0-9a-f]{64}", expected)):
        return "invalid input"
    # Reject multi-entry/ZIP64 archives before zipfile can allocate their directory.
    pos = raw.rfind(b"PK\x05\x06", max(0, len(raw) - 65557))
    if pos < 0 or pos + 22 > len(raw):
        return "invalid archive"
    _, disk, cd_disk, disk_entries, total, cd_size, cd_offset, comment = struct.unpack_from("<4s4H2LH", raw, pos)
    if (disk or cd_disk or disk_entries != 1 or total != 1 or pos + 22 + comment != len(raw)
            or cd_size < 46 or cd_offset + cd_size != pos or raw[cd_offset:cd_offset + 4] != b"PK\x01\x02"):
        return "unsupported archive"
    name_len, extra_len, comment_len = struct.unpack_from("<3H", raw, cd_offset + 28)
    if cd_size != 46 + name_len + extra_len + comment_len:
        return "unsupported archive"
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            if (len(entries) != 1 or entries[0].filename != filename or entries[0].is_dir()
                    or entries[0].flag_bits & 1 or not 12 <= entries[0].file_size <= PEEBIFY_SAMPLE_LIMIT):
                return "unsupported archive"
            digest = hashlib.sha256()
            prefix = b""
            count = 0
            with archive.open(entries[0]) as stream:
                while chunk := stream.read(65536):
                    count += len(chunk)
                    if count > PEEBIFY_SAMPLE_LIMIT:
                        return "size limit"
                    if len(prefix) < 12:
                        prefix += chunk[:12 - len(prefix)]
                    digest.update(chunk)
            if count != entries[0].file_size or prefix[4:8] != b"ftyp" or prefix[8:12] in (
                    b"avif", b"avis", b"heic", b"heix", b"mif1", b"msf1"):
                return "invalid media"
            return f"{'match' if digest.hexdigest() == expected else 'different'} ({count} bytes)"
    except (zipfile.BadZipFile, OSError, RuntimeError, EOFError, ValueError, NotImplementedError):
        return "invalid archive"


async def nte_global_background_probe(session, *, compare_video=False):
    async def read(url, limit, timeout=15):
        try:
            async with session.get(url, allow_redirects=False, timeout=aiohttp.ClientTimeout(total=timeout),
                                   headers={"Referer": "https://nte.perfectworld.com/", "Accept-Encoding": "identity"}) as response:
                if response.status != 200:
                    return None, f"HTTP {response.status}"
                body = bytearray()
                async for chunk in response.content.iter_chunked(65536):
                    body.extend(chunk)
                    if len(body) > limit:
                        return None, "size limit"
                return bytes(body), "ok"
        except (aiohttp.ClientError, TimeoutError):
            return None, "network error or timeout"

    version, reason = await read(NTE_GLOBAL_VERSION, 65536)
    if version is None:
        return f"global launcher version unavailable ({reason})"
    url = nte_file_list_url(version)
    if not url:
        return "global launcher version invalid or unsafe"
    manifest, reason = await read(url, NTE_METADATA_LIMIT)
    if manifest is None:
        return f"global launcher manifest unavailable ({reason})"
    files = nte_background_inventory(manifest)
    if files is None:
        return "global launcher manifest invalid or unsupported XML; " + nte_manifest_shape(manifest)
    if not files:
        return "global launcher manifest: no app 3000001 background entries"
    kinds = {ext: sum(name.lower().endswith(ext) for name in files) for ext in (".mp4", ".webm", ".dat", ".json")}
    videos = [name for name in files if name.lower().endswith((".mp4", ".webm"))][:3]

    async def head(candidate):
        try:
            async with session.head(candidate, allow_redirects=False, timeout=aiohttp.ClientTimeout(total=15),
                                    headers={"Referer": "https://nte.perfectworld.com/"}) as response:
                return str(response.status)
        except (aiohttp.ClientError, TimeoutError):
            return "unavailable"

    # The inventory validates names and the list URL is confined to the two official
    # CDN hosts. The optional comparison reads only the config-selected listed MP4 ZIP.
    folder = url.rsplit("/", 1)[0] + "/ResFilesM/3000001/bgimgs/"
    config_note = ""
    config_shape = ""
    if "config.json" in files:
        config_zip, why = await read(folder + "config.json.zip", 256 * 1024)
        config_shape = nte_config_shape(config_zip) if config_zip is not None else ""
        config_note = "; config=" + (config_shape or why)
    availability = []
    for name in videos:
        direct, packaged = await asyncio.gather(head(folder + name), head(folder + name + ".zip"))
        availability.append(f"direct={direct},zip={packaged}")
    comparison = ""
    if compare_video:
        match = re.search(r"video_filename=([A-Za-z0-9_-]+\.mp4)$", config_shape)
        selected = match.group(1) if match else ""
        if selected not in files:
            comparison = "; publisher_zip_sample=unavailable or unlisted"
        else:
            raw, why = await read(folder + selected + ".zip", PEEBIFY_SAMPLE_LIMIT, timeout=60)
            result = nte_archive_video_digest(raw, selected, PEEBIFY_NTE["video"][1]) if raw is not None else why
            comparison = "; publisher_zip_sample=" + result
    return (f"global launcher background entries={len(files)} "
            + " ".join(f"{ext[1:]}={count}" for ext, count in kinds.items())
            + f"; HEAD video candidates ({len(videos)}): {'; '.join(availability) or 'none'}"
            + config_note + comparison + "; HEAD/config/hash are not playback, direct media verification, or game/phase proof")


class NoNetworkWebhook:
    """Fail-closed Discord boundary: no session is stored and no request is possible."""

    def __init__(self, *args, **kwargs):
        self.strict_posts = False
        self.unconfirmed_post = False
        self.calls = 0

    async def send(self, *args, **kwargs):
        self.calls += 1
        return SendResult(True, 200, message_id="dry-run")

    async def edit(self, *args, **kwargs):
        self.calls += 1
        return SendResult(True, 200)


def setup(path):
    games = load_games()
    # Only in-memory test copies; checked-in switches and state never change.
    games = {key: replace(games[key], enabled=True, codes={**games[key].codes,
                 "codes_only": False, "guarded": True, "ready": True}) for key in ("nte", "endfield")}
    route = lambda ident: f"https://discord.com/api/webhooks/{ident}/dryrun"  # noqa: E731
    env = {"STATE_PATH": str(path), "DRY_RUN": "1", "ONLY": "schedule,codes,maintenance",
           "MAINTENANCE_GAMES": "nte,endfield", "INTAKE_READER": "off",
           "DISCORD_WEBHOOK_SCHEDULE": route(100000000000000001),
           "DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE": route(100000000000000002),
           "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD": route(100000000000000003),
           "DISCORD_WEBHOOK_MAINTENANCE_NTE": route(100000000000000004),
           "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD": route(100000000000000005),
           "DISCORD_WEBHOOK_CODES_NTE": route(100000000000000006),
           "DISCORD_WEBHOOK_CODES_ENDFIELD": route(100000000000000007)}
    return games, load_settings(env)


async def observe():
    with tempfile.TemporaryDirectory(prefix="new-games-readonly-") as tmp:
        path = Path(tmp) / "state.json"
        games, settings = setup(path)
        started = time.monotonic()
        async with aiohttp.ClientSession() as session:
            # Exercise only reviewed NTE/Endfield media, not unrelated live overrides.
            saved = load_overrides()
            catalogue = saved.get("endfield", {}).get("_reviewed_launch_media", {})
            nte_override = saved.get("nte", {}).get("1.5", {})
            overrides = {"endfield": {"_reviewed_launch_media": catalogue}, "nte": {"1.5": nte_override}}
            with patch.object(runner, "WebhookClient", NoNetworkWebhook):
                ctx = await runner.run_once(settings, games_all=games, overrides=overrides, session=session)
            elapsed_runner = time.monotonic() - started
            snapshot_start = time.monotonic()
            (nte_rows, endfield_rows, nte_global, endfield_clips, nte_video, nte_image,
             endfield_art, endfield_bg, nte_feed) = await asyncio.gather(
                nte_candidate.snapshot(ctx.fetcher), endfield.snapshot(ctx.fetcher, games["endfield"]),
                nte_global_background_probe(session), endfield_reviewed_clip_probe(ctx.fetcher, ctx.now),
                ctx.fetcher.verify_reviewed_nte_video(PEEBIFY_NTE["video"][0]),
                peebify_nte_sample_digest(session, "image", PEEBIFY_NTE["image"][1]),
                endfield_launcher_art_probe(ctx.fetcher, ctx.now), endfield_launcher_background_probe(ctx.fetcher, ctx.now),
                nte_feed_probe(ctx.fetcher))
            snapshots = (nte_rows, endfield_rows)
            print("::notice title=NTE global launcher research::" + nte_global)
            print("::notice title=NTE Peebify feed::" + nte_feed + "; no version or phase identity in the feed")
            print("::notice title=Endfield version-linked launcher artwork::" + endfield_art
                  + "; title/article join and bounded image preflight, not video or phase attribution")
            print("::notice title=Endfield launcher background::" + endfield_bg
                  + "; read-only snapshot, no version or phase identity in the response")
            print("::notice title=Endfield user-identified publisher clips::" + endfield_clips
                  + "; bounded format preflight only, not full decode or evidence of preload availability")
            print(f"::notice title=Peebify user-identified NTE sample::production_video_verifier={'match' if nte_video else 'unavailable or mismatch'}; image={nte_image}; "
                  "bounded full-body SHA-256 only; not a playback, historical availability or future-byte guarantee")
            print(f"::notice title=New-game combined runtime::runner={elapsed_runner:.1f}s; "
                  f"additional candidate and media probes={time.monotonic() - snapshot_start:.1f}s; "
                  f"total={time.monotonic() - started:.1f}s")
            print("::notice title=New-game source result::" + " | ".join(
                f"{key}: schedule_items={len(ctx.items.get(key, []))}, "
                f"verified_X_code_items={len(ctx.code_social_items.get(key, []))}, "
                f"candidate_listing={'unavailable' if rows is None else len(rows)}"
                for key, rows in zip(("nte", "endfield"), snapshots)))
            print("::notice title=Read-only boundaries::synthetic routes; no Discord requests; "
                  "no production state, relay, actual checkpoints or candidate detail delivery; "
                  "two games only; initial silent baseline; counts are not completeness")
            print("::notice title=Source request outcomes::" + ctx.fetcher.summary())
            print(f"::notice title=Probe status::errors={len(ctx.errors)} warnings={len(ctx.warnings)} "
                  f"simulated_webhook_calls={ctx.webhook.calls} state_written={path.exists()}")
            if ctx.errors or path.exists():
                raise RuntimeError("runtime orchestration failed or unexpectedly persisted test state")


def self_test():
    class ClipFetcher:
        async def verify_media(self, url):
            return url != ENDFIELD_CLIPS["1.6 phase two"]
    clips = asyncio.run(endfield_reviewed_clip_probe(ClipFetcher(), 1800000000))
    assert clips == "1.4=pass; 1.5=pass; 1.6 phase one=pass; 1.6 phase two=unavailable; 1.7 phase one=pass"

    class SampleResponse:
        def __init__(self, body, mime="video/mp4", status=200, length=None):
            self.status, self.body, self.content = status, body, self
            self.headers = {"Content-Type": mime, "Content-Length": str(len(body) if length is None else length)}
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            return False
        async def iter_chunked(self, _size):
            yield self.body[:7]
            yield self.body[7:]
    class SampleSession:
        def __init__(self, response):
            self.response, self.calls = response, []
        def get(self, url, **kwargs):
            self.calls.append((url, kwargs))
            return self.response
    body = bytes((0, 0, 0, 24)) + b"ftypisom" + bytes(40)
    digest = hashlib.sha256(body).hexdigest()
    sample = SampleSession(SampleResponse(body))
    assert asyncio.run(peebify_nte_sample_digest(sample, "video", digest)) == f"match ({len(body)} bytes)"
    assert sample.calls[0][0] == PEEBIFY_NTE["video"][0] and sample.calls[0][1]["allow_redirects"] is False
    assert sample.calls[0][1]["headers"]["User-Agent"] == BROWSER_UA
    assert sample.calls[0][1]["headers"]["Referer"] == "https://peebify.net/"
    assert "hash mismatch" in asyncio.run(peebify_nte_sample_digest(sample, "video", "0" * 64))
    assert asyncio.run(peebify_nte_sample_digest(sample, "video", digest, limit=8)) == "invalid or oversized content length"
    sample.response = SampleResponse(body, length=len(body) + 1)
    assert asyncio.run(peebify_nte_sample_digest(sample, "video", digest)) == "empty or truncated response"
    sample.response = SampleResponse(body, status=302)
    assert asyncio.run(peebify_nte_sample_digest(sample, "video", digest)) == "HTTP 302"
    image = b"RIFF" + bytes(4) + b"WEBP" + bytes(20)
    sample.response = SampleResponse(image, mime="image/webp")
    assert asyncio.run(peebify_nte_sample_digest(sample, "image", hashlib.sha256(image).hexdigest())) == f"match ({len(image)} bytes)"
    assert asyncio.run(peebify_nte_sample_digest(sample, "video", digest)) == "unexpected media format"
    assert asyncio.run(peebify_nte_sample_digest(sample, "unknown", digest)) == "invalid input"
    list_url = "https://ntecdn1.perfectworld.com/hd/publish_PC/launcher/1.0.8.1102_4/AllFiles.xml"
    ini = f"[VERSION]\nVersion=1.0.8.1102\nFileListURL={list_url}\n".encode()
    assert nte_file_list_url(ini) == list_url
    for bad in (ini + f"FileListURL={list_url}\n".encode(),
                ini.replace(b"ntecdn1.perfectworld.com", b"ntecdn1.perfectworld.com.attacker.invalid"),
                ini.replace(b"https://", b"http://"), ini.replace(b"AllFiles.xml", b"../AllFiles.xml"),
                ini.replace(b"AllFiles.xml", b"AllFiles.xml?token=bad"), b"\xff"):
        assert nte_file_list_url(bad) is None
    xml = (b'<AllFiles><ProductVersion Version="1.0.8.1102_4"/>'
           b'<File Path="/ResFilesM/3000001/bgimgs/bg_0.png"/>'
           b'<File Path="/ResFilesM/3000001/bgimgs/bg.mp4"/>'
           b'<File Path="/ResFilesM/1289/bgimgs/other.dat"/></AllFiles>')
    assert nte_background_inventory(xml) == ["bg.mp4", "bg_0.png"]
    actual_shape = xml.replace(b"AllFiles", b"All_Files")
    assert nte_background_inventory(actual_shape) == ["bg.mp4", "bg_0.png"]
    for bad in (b'<!DOCTYPE x [<!ENTITY y "bad">]><AllFiles/>', b"<bad>",
                xml.replace(b"bg.mp4", b"../evil"), xml.replace(b"bg.mp4", b"bg_0.png"),
                b"<AllFiles></AllFiles>", b"x" * (NTE_METADATA_LIMIT + 1)):
        assert nte_background_inventory(bad) is None

    class Response:
        def __init__(self, body):
            self.status = 200
            self.body = body
            self.content = self
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            return False
        async def iter_chunked(self, _size):
            yield self.body

    class Session:
        def __init__(self, first=ini):
            self.calls = []
            self.first = first
        def get(self, url, **kw):
            self.calls.append((url, kw))
            return Response(self.first if url == NTE_GLOBAL_VERSION else xml)
        def head(self, url, **kw):
            self.calls.append((url, kw))
            response = Response(b"")
            response.status = 200 if url.endswith(".zip") else 404
            return response

    session = Session()
    result = asyncio.run(nte_global_background_probe(session))
    assert "entries=2" in result and "mp4=1" in result and "direct=404,zip=200" in result
    assert [call[0] for call in session.calls] == [NTE_GLOBAL_VERSION, list_url,
        list_url.rsplit("/", 1)[0] + "/ResFilesM/3000001/bgimgs/bg.mp4",
        list_url.rsplit("/", 1)[0] + "/ResFilesM/3000001/bgimgs/bg.mp4.zip"]
    assert all(call[1]["allow_redirects"] is False for call in session.calls)
    session = Session(ini.replace(b"ntecdn1.perfectworld.com", b"evil.invalid"))
    assert "unsafe" in asyncio.run(nte_global_background_probe(session)) and len(session.calls) == 1

    class ErrorSession(Session):
        def get(self, url, **kw):
            response = super().get(url, **kw)
            if url == list_url:
                response.status = 403
            return response

    session = ErrorSession()
    assert asyncio.run(nte_global_background_probe(session)) == "global launcher manifest unavailable (HTTP 403)"
    assert len(session.calls) == 2
    session = Session()
    original_get = session.get
    def invalid_xml(url, **kw):
        response = original_get(url, **kw)
        if url == list_url:
            response.body = b"<broken>"
        return response
    session.get = invalid_xml
    assert asyncio.run(nte_global_background_probe(session)) == (
        "global launcher manifest invalid or unsupported XML; not supported XML; bytes=8")
    assert nte_manifest_shape(xml) == "root=AllFiles children=File,ProductVersion bytes=" + str(len(xml))
    def zip_config(name, body):
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(name, body)
        return data.getvalue()
    cfg = zip_config("config.json", b'{"video":"bg.mp4","imgs":[],"noVideoBg":"bg_0.png"}')
    assert nte_config_shape(cfg) == "keys=imgs,noVideoBg,video; video_filename=bg.mp4"
    assert nte_config_shape(zip_config("../config.json", b"{}")) == "unsupported archive"
    assert nte_config_shape(zip_config("config.json", b"x" * 65537)) == "unsupported archive"
    assert nte_config_shape(zip_config("config.json", b"not-json")) == "invalid archive or JSON"
    assert nte_config_shape(zip_config("config.json", b'{"video":"../bad.mp4"}')).endswith("video_filename=unknown")
    assert nte_config_shape(b"x" * (256 * 1024 + 1)) == "invalid archive size"
    class ConfigSession(Session):
        def get(self, url, **kw):
            self.calls.append((url, kw))
            if url == NTE_GLOBAL_VERSION:
                return Response(ini)
            if url == list_url:
                return Response(xml.replace(b"</AllFiles>", b'<File Path="/ResFilesM/3000001/bgimgs/config.json"/></AllFiles>'))
            assert url == list_url.rsplit("/", 1)[0] + "/ResFilesM/3000001/bgimgs/config.json.zip"
            return Response(cfg)
    config_session = ConfigSession()
    result = asyncio.run(nte_global_background_probe(config_session))
    assert "config=keys=imgs,noVideoBg,video; video_filename=bg.mp4" in result
    assert sum(url.endswith("config.json.zip") for url, _ in config_session.calls) == 1
    assert all(kw["allow_redirects"] is False for _, kw in config_session.calls)
    mp4 = bytes((0, 0, 0, 24)) + b"ftypisom" + bytes(40)
    archive = zip_config("bg.mp4", mp4)
    expected = hashlib.sha256(mp4).hexdigest()
    assert nte_archive_video_digest(archive, "bg.mp4", expected) == f"match ({len(mp4)} bytes)"
    assert nte_archive_video_digest(archive, "bg.mp4", "0" * 64) == f"different ({len(mp4)} bytes)"
    assert nte_archive_video_digest(zip_config("../bg.mp4", mp4), "bg.mp4", expected) == "unsupported archive"
    many = io.BytesIO()
    with zipfile.ZipFile(many, "w") as multi:
        multi.writestr("bg.mp4", mp4)
        multi.writestr("other", mp4)
    assert nte_archive_video_digest(many.getvalue(), "bg.mp4", expected) == "unsupported archive"
    # Forged EOCD counts must not bypass the single-entry directory guard.
    forged = bytearray(many.getvalue())
    eocd = forged.rfind(b"PK\x05\x06")
    struct.pack_into("<HH", forged, eocd + 8, 1, 1)
    assert nte_archive_video_digest(bytes(forged), "bg.mp4", expected) == "unsupported archive"
    assert nte_archive_video_digest(zip_config("bg.mp4", b"not video" * 4), "bg.mp4", expected) == "invalid media"
    assert nte_archive_video_digest(archive[:-5], "bg.mp4", expected) == "invalid archive"
    assert nte_archive_video_digest(archive, "../bg.mp4", expected) == "invalid input"
    class VideoSession(ConfigSession):
        def get(self, url, **kw):
            if url.endswith("/bg.mp4.zip"):
                self.calls.append((url, kw))
                return Response(archive)
            return super().get(url, **kw)
    video_session = VideoSession()
    result = asyncio.run(nte_global_background_probe(video_session, compare_video=True))
    assert f"publisher_zip_sample=different ({len(mp4)} bytes)" in result
    assert sum(url.endswith("bg.mp4.zip") for url, _ in video_session.calls) == 2  # HEAD and GET
    assert all(kw["allow_redirects"] is False for _, kw in video_session.calls)

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "state.json"
        with patch.dict("os.environ", {"FORCE_WEBHOOK": "https://example.invalid/secret",
                                      "PEER_STATE_URL": "https://example.invalid/state"}):
            games, settings = setup(path)
        assert settings.dry_run and settings.state_path == path
        assert settings.features == {"schedule", "codes", "maintenance"}
        assert not settings.peer_state_url and not settings.force_webhook
        assert set(games) == {"nte", "endfield"}
        assert all(g.enabled and not g.codes["codes_only"] and g.codes["guarded"] and g.codes["ready"]
                   for g in games.values())
        configured = load_games()
        assert all(configured[k].enabled and configured[k].codes["ready"] and
                   not configured[k].codes["codes_only"] for k in games)
        hook = NoNetworkWebhook()
        assert asyncio.run(hook.send("https://example.invalid", {})).ok
        assert asyncio.run(hook.edit("https://example.invalid", "x", {})).ok
        assert hook.calls == 2 and not path.exists()
    print("PASS read-only runtime probe boundaries")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif not sys.argv[1:]:
        asyncio.run(asyncio.wait_for(observe(), timeout=540))
    else:
        raise SystemExit("Usage: python tools/new_games_runtime_probe.py [--self-test]")
