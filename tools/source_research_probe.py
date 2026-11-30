"""Manual, read-only source reconnaissance; not an integration or a health guarantee.

Only fixed public URLs are requested. No secrets, posting, state, or response bodies are
written. Run with --self-test for offline tests, or without arguments for live probing.
"""
from __future__ import annotations

import contextlib
import io
import json
import re
import sys
import unittest
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from unittest.mock import patch
from urllib.parse import urlsplit

LIMIT = 4 * 1024 * 1024
TIMEOUT = 15
TARGETS = (
    ("crimson-genshin", "https://www.crimsonwitch.com/codes/Genshin_Impact", "crimson"),
    ("crimson-starrail", "https://www.crimsonwitch.com/codes/Honkai_Star_Rail", "crimson"),
    ("crimson-zenless", "https://www.crimsonwitch.com/codes/Zenless_Zone_Zero", "crimson"),
    ("crimson-rss-genshin", "https://www.crimsonwitch.com/feeds/genshin/rss.xml", "rss"),
    ("crimson-rss-starrail", "https://www.crimsonwitch.com/feeds/star%20rail/rss.xml", "rss"),
    ("crimson-rss-zenless", "https://www.crimsonwitch.com/feeds/zzz/rss.xml", "rss"),
    ("ogc-endfield", "https://api.ennead.cc/codes/endfield", "codes"),
    ("ogc-nte", "https://api.ennead.cc/codes/nte", "codes"),
    ("ennead-genshin", "https://api.ennead.cc/mihoyo/genshin/codes", "ennead"),
    ("ennead-starrail", "https://api.ennead.cc/mihoyo/starrail/codes", "ennead"),
    ("ennead-zenless", "https://api.ennead.cc/mihoyo/zenless/codes", "ennead"),
    ("news-endfield", "https://endfield.gryphline.com/en-us/news", "html"),
    ("endfield-cms-list", "https://web-news.gryphline.com/api/bulletin?lang=en-us&code=arknights_endfield_official&page=1&pageSize=20", "endfield-list"),
    ("endfield-cms-page-2", "https://web-news.gryphline.com/api/bulletin?lang=en-us&code=arknights_endfield_official&page=2&pageSize=20", "endfield-list"),
    ("endfield-cms-detail", "https://web-news.gryphline.com/api/bulletin/7011?lang=en-us&code=arknights_endfield_official", "endfield-detail"),
    ("endfield-update-notice", "https://web-news.gryphline.com/api/bulletin/3835?lang=en-us&code=arknights_endfield_official", "endfield-detail"),
    ("news-nte", "https://nte.perfectworld.com/en/article/news/index.html", "html"),
    ("news-nte-page-2", "https://nte.perfectworld.com/en/article/news/index1.html", "html"),
    ("news-nte-patch-notes", "https://nte.perfectworld.com/en/article/news/gamenews/20261109/264948.html", "html"),
    ("news-silver", "https://silverpalace.elementagames.com/en-us/news", "html"),
    ("silver-list", "https://silverpalace.elementagames.com/server/index.php/home/news_list?lang=en-us&page=1", "silver-list"),
    ("silver-page-2", "https://silverpalace.elementagames.com/server/index.php/home/news_list?lang=en-us&page=2", "silver-list"),
    ("silver-detail", "https://silverpalace.elementagames.com/server/index.php/home/news_detail?lang=en-us&id=120", "silver-detail"),
    ("media-endfield", "https://web-static.hg-cdn.com/upload/image/20261124/a3a96dba4a3e82dbcedce572ff553b12.jpg", "media"),
    ("media-nte", "https://ntevmg.perfectworld.com/webops/nte/104en.jpg", "media"),
    ("media-silver", "https://s.elementagames.com/official/image/20260928/2b8cc49efcf5a2c3e456955935f2cb02.jpg", "media"),
)


GROUPS = {
    "codes": tuple(name for name, _, _ in TARGETS if name.startswith(("ogc-", "ennead-"))),
    "crimson": tuple(name for name, _, _ in TARGETS if name.startswith("crimson-")),
    "endfield-nte": tuple(name for name, _, _ in TARGETS if name.startswith(("endfield-", "news-endfield", "news-nte"))),
    "silver": tuple(name for name, _, _ in TARGETS if name.startswith(("silver-", "news-silver"))),
    "media": tuple(name for name, _, _ in TARGETS if name.startswith("media-")),
}


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links = 0
        self.internal_news_links = 0
        self.scripts = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "script":
            self.scripts += 1
        if tag == "a":
            href = dict(attrs).get("href") or ""
            self.links += bool(href)
            try:
                path = urlsplit(href).path.lower()
            except ValueError:
                path = ""
            self.internal_news_links += bool(path and ("newsdetail" in path or "/news/" in path))


def describe(kind: str, body: bytes) -> str:
    """Report structure, never actual upstream strings or content."""
    if kind in ("codes", "ennead", "endfield-list", "endfield-detail", "silver-list", "silver-detail"):
        try:
            value = json.loads(body)
        except (ValueError, UnicodeError):
            return "invalid-json"
        if kind.startswith("silver-"):
            if (not isinstance(value, dict) or type(value.get("code")) is not int
                    or value["code"] != 0 or not isinstance(value.get("data"), dict)):
                return "unexpected-json-envelope"
            data = value["data"]
            if kind == "silver-detail":
                fields = ("id", "title", "publish_date", "cover", "content")
                present = sum(key in data for key in fields)
                body_field = data.get("content" if kind == "silver-detail" else "data")
                body_shape = "html" if isinstance(body_field, str) and "<" in body_field and ">" in body_field else "other"
                return f"expected-detail-fields={present}/{len(fields)} body-shape={body_shape}"
            rows = data.get("list")
            if not isinstance(rows, list):
                return "unexpected-list-shape"
            valid = sum(isinstance(row, dict) and isinstance(row.get("id"), str)
                        and isinstance(row.get("title"), str)
                        and isinstance(row.get("publish_date"), str) for row in rows)
            pages = data.get("total_page")
            pages = pages if isinstance(pages, int) and not isinstance(pages, bool) and pages >= 0 else "invalid"
            return f"rows={len(rows)} valid-id-title-date={valid} total-pages={pages}"
        if kind.startswith("endfield-"):
            if (not isinstance(value, dict) or type(value.get("code")) is not int
                    or value["code"] != 0 or not isinstance(value.get("data"), dict)):
                return "unexpected-json-envelope"
            data = value["data"]
            if kind == "endfield-detail":
                fields = ("cid", "title", "displayTime", "cover", "data")
                present = sum(key in data for key in fields)
                body_field = data.get("content" if kind == "silver-detail" else "data")
                body_shape = "html" if isinstance(body_field, str) and "<" in body_field and ">" in body_field else "other"
                return f"expected-detail-fields={present}/{len(fields)} body-shape={body_shape}"
            rows = data.get("list")
            if not isinstance(rows, list):
                return "unexpected-list-shape"
            valid = sum(isinstance(row, dict) and isinstance(row.get("cid"), str)
                        and isinstance(row.get("title"), str)
                        and isinstance(row.get("displayTime"), int)
                        and not isinstance(row.get("displayTime"), bool) for row in rows)
            sticky = sum(isinstance(row, dict) and row.get("sticky") is True for row in rows)
            total = data.get("total")
            total = total if isinstance(total, int) and not isinstance(total, bool) and total >= 0 else "invalid"
            return f"rows={len(rows)} valid-id-title-time={valid} sticky={sticky} total={total}"
        if kind == "codes":
            if not isinstance(value, list):
                return "unexpected-json-shape"
            valid = sum(isinstance(x, dict) and isinstance(x.get("code"), str)
                        and isinstance(x.get("rewards"), list) for x in value)
            return f"rows={len(value)} code-and-rewards-shape={valid}"
        if not isinstance(value, dict):
            return "unexpected-json-shape"
        return " ".join(f"{key}={len(value[key]) if isinstance(value.get(key), list) else 'missing-or-not-list'}"
                        for key in ("active", "inactive"))
    if kind == "media":
        image = (body.startswith((b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n", b"GIF87a", b"GIF89a"))
                 or (body[:4] == b"RIFF" and body[8:12] == b"WEBP"))
        return f"recognized-image-signature={image}"
    if kind == "rss":
        # Reject DTD/entity expansion and avoid logging upstream titles/links.
        if b"<!DOCTYPE" in body.upper() or b"<!ENTITY" in body.upper():
            return "xml-dtd-rejected"
        try:
            root = ET.fromstring(body)
        except ET.ParseError:
            return "invalid-xml"
        return f"rss-items={len(root.findall('.//item'))} atom-entries={len(root.findall('.//{http://www.w3.org/2005/Atom}entry'))}"
    text = body.decode("utf-8", errors="replace")
    page = Page()
    page.feed(text)
    result = f"links={page.links} news-shaped-links={page.internal_news_links} scripts={page.scripts}"
    if kind == "crimson":
        result += f" initialCodes-marker={'initialCodes' in text}"
    return result


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def print_result(message: str, annotations: bool) -> None:
    # Only the probe's fixed labels, numbers and structural tokens reach annotations.
    safe = re.sub(r"[^A-Za-z0-9 _=./():;>,+-]", "?", message)[:250]
    print(f"::notice title=Source research::{safe}" if annotations else safe)


def probe(target: str | None = None, *, require_html: bool = False, annotations: bool = False,
          group: str | None = None) -> int:
    opener = urllib.request.build_opener(NoRedirect())
    failures = 0
    for name, url, kind in TARGETS:
        if (target is not None and name != target) or (group is not None and name not in GROUPS[group]):
            continue
        request = urllib.request.Request(url, headers={"User-Agent": "Game-Express-Source-Research/1.0", "Accept": "*/*"})
        try:
            with opener.open(request, timeout=TIMEOUT) as response:
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    print_result(f"{name}: response-too-large (>{LIMIT} bytes)", annotations)
                    failures += 1
                    continue
                description = describe(kind, body)
                print_result(f"{name}: http={response.status} bytes={len(body)} {description}", annotations)
                if target and not structurally_valid(kind, description, require_html):
                    failures += 1
        except urllib.error.HTTPError as exc:
            # Do not follow redirects or print attacker-controlled headers or bodies.
            print_result(f"{name}: http={exc.code} (redirects not followed)", annotations)
            failures += 1
        except (OSError, ValueError) as exc:
            print_result(f"{name}: request-failed ({type(exc).__name__})", annotations)
            failures += 1
    print_result(f"HTTP/request failures={failures}; structural reports require human review; empty is not proof of health.", annotations)
    return 1 if failures else 0


def structurally_valid(kind: str, description: str, require_html: bool = False) -> bool:
    """Single-target runner status is meaningful without exposing response content."""
    if require_html:
        return "expected-detail-fields=5/5 body-shape=html" in description
    if kind.endswith("-detail"):
        return "expected-detail-fields=5/5" in description
    if kind.endswith("-list"):
        match = re.match(r"rows=(\d+) valid-id-title-(?:date|time)=(\d+) ", description)
        return bool(match and int(match[1]) > 0 and match[1] == match[2] and "=invalid" not in description)
    if kind == "html":
        return description.startswith("links=") and "news-shaped-links=0" not in description
    return not description.startswith(("invalid", "unexpected"))


class ProbeTests(unittest.TestCase):
    def test_baseline_disagreement_requires_explicit_expired_vote(self):
        from types import SimpleNamespace

        hit = lambda code, expired: SimpleNamespace(code=code, expired=expired)  # noqa: E731
        findings = baseline_disagreements({"active": [hit("MixCase123", False), hit("NoDispute1", False)],
                                           "expired": [hit("MixCase123", True)], "unavailable": None, "empty": []})
        self.assertEqual(findings, [("MixCase123", ["active"], ["expired"])])

    def test_http_failure_remains_a_failure_for_included_groups(self):
        class FailingOpener:
            def open(self, request, timeout):
                raise urllib.error.HTTPError(request.full_url, 404, "not found", {}, None)

        output = io.StringIO()
        with patch.object(urllib.request, "build_opener", return_value=FailingOpener()), contextlib.redirect_stdout(output):
            result = probe(group="media", annotations=True)
        self.assertEqual(result, 1)
        self.assertIn("HTTP/request failures=3", output.getvalue())
        self.assertIn("media-endfield: http=404", output.getvalue())

    def test_json_shapes(self):
        self.assertEqual(describe("codes", b'[{"code":"X","rewards":[]},{}]'), "rows=2 code-and-rewards-shape=1")
        self.assertEqual(describe("codes", b'{}'), "unexpected-json-shape")
        self.assertEqual(describe("codes", b'{'), "invalid-json")
        self.assertEqual(describe("ennead", b'{"active":[],"inactive":[1]}'), "active=0 inactive=1")

    def test_endfield_cms_shapes(self):
        page = {"code": 0, "data": {"list": [
            {"cid": "0740", "title": "not printed", "displayTime": 100, "sticky": True},
            {"cid": "12", "title": "x", "displayTime": 101, "sticky": False},
            {"cid": 12, "title": "x", "displayTime": True},
        ], "total": 3}}
        self.assertEqual(describe("endfield-list", json.dumps(page).encode()),
                         "rows=3 valid-id-title-time=2 sticky=1 total=3")
        self.assertEqual(describe("endfield-list", b'{"code":1,"data":{"list":[]}}'),
                         "unexpected-json-envelope")
        self.assertEqual(describe("endfield-list", b'{"code":0,"data":{"list":{}}}'),
                         "unexpected-list-shape")
        self.assertEqual(describe("endfield-detail", b'{"code":0,"data":{"cid":"0740",'
                             b'"title":"x","displayTime":123,"cover":"url","data":"body"}}'),
                         "expected-detail-fields=5/5 body-shape=other")

    def test_silver_cms_shapes(self):
        payload = {"code": 0, "data": {"list": [
            {"id": "120", "title": "not printed", "publish_date": "2026-10-09"},
            {"id": 2, "title": "x", "publish_date": None},
        ], "total_page": 7}}
        self.assertEqual(describe("silver-list", json.dumps(payload).encode()),
                         "rows=2 valid-id-title-date=1 total-pages=7")
        self.assertEqual(describe("silver-list", b'{"code":1,"data":{"list":[]}}'),
                         "unexpected-json-envelope")
        self.assertEqual(describe("silver-list", b'{"code":0,"data":{"list":{}}}'),
                         "unexpected-list-shape")
        self.assertEqual(describe("silver-detail", b'{"code":0,"data":{"id":"120",'
                             b'"title":"x","publish_date":"2026-10-09","cover":"url","content":"body"}}'),
                         "expected-detail-fields=5/5 body-shape=other")

    def test_target_structure_gate(self):
        self.assertTrue(structurally_valid("endfield-detail", "expected-detail-fields=5/5 body-shape=html", True))
        self.assertFalse(structurally_valid("endfield-detail", "expected-detail-fields=5/5 body-shape=other", True))
        self.assertFalse(structurally_valid("silver-list", "unexpected-list-shape"))
        self.assertFalse(structurally_valid("silver-list", "rows=1 valid-id-title-date=1 total-pages=invalid"))
        self.assertFalse(structurally_valid("html", "links=3 news-shaped-links=0 scripts=1"))

    def test_media_signatures(self):
        self.assertEqual(describe("media", b"\xff\xd8\xffdummy"), "recognized-image-signature=True")
        self.assertEqual(describe("media", b"<html>not an image</html>"), "recognized-image-signature=False")

    def test_rss_and_html(self):
        self.assertEqual(describe("rss", b'<rss><channel><item/></channel></rss>'), "rss-items=1 atom-entries=0")
        self.assertEqual(describe("rss", b'<!DOCTYPE x><rss/>'), "xml-dtd-rejected")
        self.assertEqual(describe("rss", b'<rss>'), "invalid-xml")
        result = describe("crimson", b'<a href="/en/news/12">secret</a><script>initialCodes</script>')
        self.assertEqual(result, "links=1 news-shaped-links=1 scripts=1 initialCodes-marker=True")
        self.assertNotIn("secret", result)


def codes_structure():
    """Read fixed public pages, emitting only bounded structural context, never state or secrets."""
    urls = {
        "ntebuild": "https://www.ntebuild.com/codes",
        "prydwen-nte": "https://www.prydwen.gg/neverness-to-everness/codes",
        "gachafeed-nte": "https://gachafeed.moe/nte/codes/",
        "gachafeed-endfield": "https://gachafeed.moe/endfield/codes/",
        "endfieldhub": "https://endfieldhub.org/webmcp/get_redemption_codes.json",
        "game8-nte": "https://game8.co/games/Neverness-to-Everness/archives/593718",
        "game8-endfield": "https://game8.co/games/Arknights-Endfield/archives/571509",
    }
    for name, url in urls.items():
        pieces = [name, url]
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Game-Express research"})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
                raw = response.read(LIMIT + 1)
                if len(raw) > LIMIT:
                    pieces.append("response exceeds limit")
                else:
                    page = raw.decode("utf-8", errors="replace")
                    pieces.append(f"status {response.status} bytes {len(raw)}")
                    if name == "ntebuild":
                        for script in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
                                                 page, re.I | re.S):
                            if '"ItemList"' in script:
                                pieces.append("NTELD " + script[:6500])
                    if name.startswith("gachafeed"):
                        for script in re.findall(r'<script[^>]+type=["\']application/json["\'][^>]*>(.*?)</script>',
                                                 page, re.I | re.S)[:2]:
                            pieces.append("CODEJSON " + script[:6500])
                    for match in list(re.finditer(
                            r"CALLELYMS|COMEBACK|BLACKBIRDHERE|NTEKokushi|ENDFIELD4PC|ENDFIELDSTEAM|AKEGACHAGAMING",
                            page, re.I))[:5]:
                        pieces.append(page[max(0, match.start()-300):match.end()+350].replace("\n", " "))
                    for script in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
                                             page, re.I | re.S)[:2]:
                        pieces.append("jsonld " + script[:4500].replace("\n", " "))
        except Exception as exc:  # fixed public URLs; errors are research outcomes
            pieces.append(f"unavailable {type(exc).__name__} {str(exc)[:160]}")
        msg = " | ".join(pieces)[:10000].replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::notice title=Code research {name}::{msg}", flush=True)


def baseline_disagreements(results):
    """List explicit active/expired disagreements; an absent code is not an expiry vote."""
    groups = {}
    for spec, hits in results.items():
        if hits is None:
            continue
        for hit in hits:
            active, expired = groups.setdefault(hit.code, (set(), set()))
            (expired if hit.expired else active).add(spec)
    return [(code, sorted(active), sorted(expired)) for code, (active, expired) in sorted(groups.items())
            if active and expired]


async def codes_runtime():
    """Exercise production adapters against fixed public URLs; no secrets or state."""
    import asyncio
    from pathlib import Path

    import aiohttp

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from gamexpress.config import load_games, load_settings
    from gamexpress.http import Fetcher
    from gamexpress.sources.codes import PRYDWEN_NTE, CodeSources, extract_exact_social_codes, parse_prydwen_nte
    from gamexpress.sources.reddit import RedditClient
    from gamexpress.sources.twitter import XClient

    async with aiohttp.ClientSession() as session:
        sources = CodeSources(Fetcher(session, timeout=15))
        specs = ("ogc-case:nte", "ogc-case:endfield", "gachafeed:nte", "gachafeed:endfield", "ntebuild:nte",
                 "prydwen:nte", "fandom-nte:Redemption_Codes")
        results = await asyncio.gather(*(sources.fetch(spec) for spec in specs))
        for spec, hits in zip(specs, results):
            if hits is None:
                print(f"::notice title=Runtime {spec}::unreachable, malformed, or stale")
            else:
                active = [h.code for h in hits if not h.expired]
                expired = [h.code for h in hits if h.expired]
                print(f"::notice title=Runtime {spec}::active={active} expired={expired}")
        for game in ("nte", "endfield"):
            relevant = {spec: hits for spec, hits in zip(specs, results)
                        if spec.endswith(':' + game) or (game == 'nte' and spec.startswith('fandom-nte:'))}
            conflicts = baseline_disagreements(relevant)
            unavailable = [spec for spec, hits in relevant.items() if hits is None]
            print(f"::notice title=Baseline {game}::explicit_conflicts={conflicts} unavailable={unavailable}; "
                  "absence is not expiry, and this is not a complete or redeem-validated baseline")

        # Replay the currently fetched page with a fixed clock only to check its observed
        # markup. This is not a historical capture or current freshness/validity proof.
        page = await sources.fetcher.get_text(PRYDWEN_NTE, source="codes:prydwen-shape",
                                              retries=1, allow_redirects=False)
        shaped = parse_prydwen_nte(page, now=1795132800) if page is not None else None
        print("::notice title=Prydwen parser shape::" +
              ("unavailable or unsupported" if shaped is None else f"synthetic_clock_active={sum(not h.expired for h in shaped)}") +
              "; current page at synthetic Nov 20 UTC clock, not a historical capture or live validity proof")

        # Public, credential-free bounded checks: no relay settings or production secrets.
        settings = load_settings({"INTAKE_READER": "off"})
        settings.nitter_instances = settings.nitter_instances[:4]
        settings.reddit_instances = settings.reddit_instances[:3]
        x = XClient(sources.fetcher, settings)
        reddit = RedditClient(sources.fetcher, settings)
        games = load_games()

        async def check_x(key):
            try:
                items = await asyncio.wait_for(x.official_code_items(
                    games[key], lambda text: bool(extract_exact_social_codes(text)), int(time.time()) - 72 * 3600), 50)
                return (f"X {key}: timeline_reachable={int(games[key].x_accounts[0].lower() in x.reachable)} "
                        f"accepted_codes={len(items)}")
            except TimeoutError:
                return f"X {key}: timed out"

        async def check_reddit(sub):
            try:
                hits = await asyncio.wait_for(reddit.community_codes(sub, preserve_case=True), 50)
                return f"Reddit {sub}: " + ("unreachable" if hits is None else f"code_hits={len(hits)}")
            except TimeoutError:
                return f"Reddit {sub}: timed out"

        async def known_endfield_detail():
            # Fixed historical publisher tweet; stub timeline discovery only, not detail retrieval.
            from gamexpress.codeposter import official_hits_from_items

            historic = XClient(sources.fetcher, settings)

            async def one_known_tweet(account):
                return [{"id": "2107637029823508766", "text": "▼// Redemption Code\nENDFIELDSTEAM", "ts": 1}]

            historic.timeline = one_known_tweet
            try:
                items = await asyncio.wait_for(historic.official_code_items(
                    games["endfield"], lambda text: bool(extract_exact_social_codes(text)), 0), 30)
                hits = official_hits_from_items(items, preserve_case=True)
                return (f"historical Endfield detail: matched_items={len(items)} parsed_hits={len(hits)} "
                        f"known_deadlines={sum(h.expires_at is not None for h in hits)} "
                        f"expired_hits={sum(h.expired for h in hits)}")
            except TimeoutError:
                return "historical Endfield detail: timed out"

        async def known_nte_detail():
            # Fixed historical NTE post; timeline is stubbed, detail/identity are real.
            from gamexpress.codeposter import official_hits_from_items

            historic = XClient(sources.fetcher, settings)

            async def one_known_tweet(account):
                return [{"id": "2112884105264394380", "text": "Redeem Code: NTENIGHT1021", "ts": 1}]

            historic.timeline = one_known_tweet
            try:
                items = await asyncio.wait_for(historic.official_code_items(
                    games["nte"], lambda text: bool(extract_exact_social_codes(text)), 0), 30)
                hits = official_hits_from_items(items, preserve_case=True)
                return (f"historical NTE detail: matched_items={len(items)} parsed_hits={len(hits)} "
                        f"known_deadlines={sum(h.expires_at is not None for h in hits)} "
                        f"expired_hits={sum(h.expired for h in hits)}")
            except TimeoutError:
                return "historical NTE detail: timed out"

        async def current_endfield_reader():
            # The actual configured Feature 2 adapter, including its double listing walk.
            try:
                hits = await asyncio.wait_for(sources.fetch("endfield-news"), 70)
                if hits is None:
                    return "current Endfield official reader: unavailable or incomplete"
                historical = [h for h in hits if h.code == "ENDFIELDSTEAM" and h.source == "endfield_official"]
                return (f"current Endfield official reader: active_hits={sum(not h.expired for h in hits)} "
                        f"expired_hits={sum(h.expired for h in hits)} "
                        f"reviewed_historical_expired={int(any(h.expired and h.expires_at == 1795622399 for h in historical))} "
                        "(recent text plus one reviewed historical expiry; not a complete baseline)")
            except TimeoutError:
                return "current Endfield official reader: timed out"

        async def known_endfield_article():
            # Fixed official article: exercise real detail + the Feature 2 text/expiry parser.
            # This deliberately does not exercise listing discovery or current code validity.
            from types import SimpleNamespace

            from gamexpress.sources import endfield
            from gamexpress.sources.codes import social_expiry
            from gamexpress.sources.endfield_codes import _article_text

            row = {"id": "3838", "ts": 1791334800,
                   "title": "Steam Wishlist Milestone Reached: 300,000 and Counting!"}
            try:
                item = await asyncio.wait_for(endfield.news_article(sources.fetcher, SimpleNamespace(key="endfield"), row), 30)
                if not item:
                    return "historical Endfield official article: unavailable or mismatched"
                text = _article_text(item)
                codes = extract_exact_social_codes(text)
                expired, deadline = social_expiry(text, time.time())
                return (f"historical Endfield official article: exact_expected={int(codes == ['ENDFIELDSTEAM'])} "
                        f"known_deadline={int(deadline is not None)} expired_at_probe={int(expired)}")
            except TimeoutError:
                return "historical Endfield official article: timed out"

        async def hna_material():
            from gamexpress.sources.codes import HOYOLAB_MATERIAL, parse_hoyolab_material

            try:
                data = await asyncio.wait_for(sources.fetcher.get_json(
                    HOYOLAB_MATERIAL, source="codes:hna-probe", params={"game_id": "9"},
                    headers={"Origin": "https://www.hoyolab.com", "x-rpc-language": "en-us"}), 30)
                if not isinstance(data, dict):
                    return "HNA official module: unavailable"
                inner = data.get("data")
                modules = inner.get("modules") if isinstance(inner, dict) else None
                return (f"HNA official module: retcode={data.get('retcode')!r} "
                        f"modules_list={isinstance(modules, list)} parsed_codes={len(parse_hoyolab_material(data))}")
            except TimeoutError:
                return "HNA official module: timed out"

        import time
        social = await asyncio.gather(*(check_x(key) for key in ("nte", "endfield")),
                                      *(check_reddit(sub) for sub in ("NevernessToEverness", "Endfield")),
                                      known_endfield_detail(), known_nte_detail(), current_endfield_reader(),
                                      known_endfield_article(), hna_material())
        print("::notice title=Runtime social sources::" + " | ".join(social))


if __name__ == "__main__":
    if sys.argv[1:] == ["--codes-runtime"]:
        import asyncio
        asyncio.run(codes_runtime())
    elif sys.argv[1:] == ["--codes-structure"]:
        codes_structure()
    elif sys.argv[1:] == ["--self-test"]:
        unittest.main(argv=[sys.argv[0]])
    elif sys.argv[1:] == ["--annotations"]:
        raise SystemExit(probe(annotations=True))
    elif len(sys.argv) == 4 and sys.argv[1] == "--group" and sys.argv[3] == "--annotations":
        if sys.argv[2] not in GROUPS:
            raise SystemExit("Unknown fixed group")
        raise SystemExit(probe(group=sys.argv[2], annotations=True))
    elif len(sys.argv) in (3, 4) and sys.argv[1] == "--target":
        names = {name for name, _, _ in TARGETS}
        if sys.argv[2] not in names or (len(sys.argv) == 4 and sys.argv[3] != "--require-html"):
            raise SystemExit("Unknown fixed target or option")
        raise SystemExit(probe(sys.argv[2], require_html=len(sys.argv) == 4))
    elif sys.argv[1:]:
        raise SystemExit("Usage: python tools/source_research_probe.py [--self-test | --annotations | --group NAME --annotations | --target NAME [--require-html]]")
    else:
        raise SystemExit(probe())
