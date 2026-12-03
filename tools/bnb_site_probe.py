"""Read-only Burn Nor Blaze website research; endpoints only, prose-free.

The official site (https://burnnorblaze.kurogames.com/en/news) is a built
single-page app whose article data is fetched client side, and every unknown
path renders the same SPA shell, so neither the sandbox nor a rendered fetch
can reveal the data endpoints. This probe runs on a GitHub runner, extracts
the shipped bundle URLs from the raw HTML, greps the bundles for endpoint
strings, probes the discovered news candidates, and scans the Kuro
website2.0 CDN ArticleMenu family for the site's game id. Every finding is
emitted as a `::notice` annotation; nothing is posted anywhere.
"""
from __future__ import annotations

import asyncio
import re
import sys
from collections import OrderedDict

import aiohttp

SITE = "https://burnnorblaze.kurogames.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
CDN_MENU = ("https://hw-media-cdn-mingchao.kurogame.com/akiwebsite/"
            "website2.0/json/G{gid}/en/ArticleMenu.json")
CDN_MAIN = ("https://hw-media-cdn-mingchao.kurogame.com/akiwebsite/"
            "website2.0/json/G{gid}/en/MainMenu.json")
GID_RANGE = range(151, 177)
KNOWN_HOSTS = (r"([a-z0-9.-]*kurogame[a-z.]*)", r"([a-z0-9.-]*hg-cdn[^\s\"'\"']*?)",
               r"([a-z0-9.-]*alicdn-gamestarter[^\s\"'\"']*?)", r"([a-z0-9.-]*sdk-global[^\s\"'\"']*?)")

_STAGE = "init"


def notice(title: str, body: str) -> None:
    body = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", body)[:2800]
    print(f"::notice title=BNB {title}::{body}", flush=True)


class stage:
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        global _STAGE
        self.previous, _STAGE = _STAGE, self.name
        print(f"[bnb] stage={self.name}", file=sys.stderr, flush=True)

    def __exit__(self, kind, value, tb):
        global _STAGE
        _STAGE = self.previous
        if kind is not None:
            print(f"::error::bnb-fatal stage={self.name} {type(value).__name__}: "
                  f"{str(value)[:200]}", file=sys.stderr, flush=True)
        return False


def collect(urls: list[str]) -> OrderedDict:
    seen: OrderedDict = OrderedDict()
    for url in urls:
        if url and url not in seen and len(seen) < 60:
            seen[url] = True
    return seen


async def fetch(session: aiohttp.ClientSession, url: str, *, binary_ok: bool = False):
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=20),
                               allow_redirects=False) as response:
            body = await response.read()
            text = body[:4_000_000].decode("utf-8", "replace") if binary_ok else None
            return {"status": response.status, "type": response.headers.get("Content-Type", ""),
                    "location": response.headers.get("Location", ""), "body": body, "text": text}
    except Exception as exc:  # noqa: BLE001 - the probe reports, never raises past a fetch
        return {"status": 0, "type": "", "location": "", "body": b"",
                "text": f"{type(exc).__name__}: {str(exc)[:120]}"}


async def bundles_and_html(session) -> tuple[str, list[str]]:
    with stage("html"):
        page = await fetch(session, SITE + "/en/news")
        if page["status"] != 200 or not page["body"]:
            notice("html-status", f"status={page['status']} type={page['type']}")
            return "", []
        html = page["body"].decode("utf-8", "replace")
        assets = re.findall(r'(?:src|href)="(/assets/[^"]+\.js)"', html)
        return html, [SITE + a for a in sorted(set(assets))][:8]


def extract_endpoints(text: str) -> tuple[list[str], list[str], list[str]]:
    absolute = [u for u in re.findall(r"https?://[^\s\"'`\\)<>]{8,220}", text)
                if re.search("|".join(KNOWN_HOSTS), u, re.I)]
    relative = re.findall(r"[\"'](/(?:api|v\d|official|news|article|menu)[^\"'`]{2,140})[\"']", text, re.I)
    markers = re.findall(r"ArticleMenu|MainMenu|website2\.0|G1[0-9]{2}|articleId|categoryId", text)
    return absolute, relative, markers


def contexts(text: str, needle: str, span: int = 130) -> list[str]:
    out = []
    for match in re.finditer(re.escape(needle), text, re.I):
        piece = text[max(0, match.start() - span):match.end() + span].replace("\n", " ")
        out.append(re.sub(r"\s+", " ", piece))
    return out[:8]


async def scan_route_chunks(session, texts: dict[str, str]) -> None:
    """The news page is a lazily imported route chunk: pull every hashed chunk
    name out of the entry bundle, fetch them, and dump API path fragments."""
    with stage("route-chunks"):
        chunks: list[str] = []
        for text in texts.values():
            chunks += re.findall(r"assets/[A-Za-z0-9_-]+-[A-Za-z0-9_-]{8}\.js", text)
            chunks += re.findall(r"[\"']([A-Za-z0-9_-]+-[A-Za-z0-9_-]{8}\.js)[\"']", text)
        seen_chunks: list[str] = []
        queue = list(dict.fromkeys(chunks))[:24]
        for text in texts.values():
            queue += re.findall(r"[\"']\.?/?([A-Za-z0-9_-]+-[A-Za-z0-9_-]{8}\.js)[\"']", text)
        queue = [c for c in dict.fromkeys(queue) if c not in seen_chunks][:24]
        fetched_texts: dict[str, str] = {}
        for _round in range(2):
            if not queue:
                break
            nxt: list[str] = []
            for chunk in queue:
                if chunk in seen_chunks:
                    continue
                seen_chunks.append(chunk)
                url = chunk if chunk.startswith("assets/") else "assets/" + chunk
                row = await fetch(session, f"{SITE}/{url}", binary_ok=True)
                if row["status"] != 200 or not row["text"]:
                    continue
                fetched_texts[url] = row["text"]
                nxt += [c for c in re.findall(r"assets/[A-Za-z0-9_-]+-[A-Za-z0-9_-]{8}\.js", row["text"])
                        + re.findall(r"[\"']([A-Za-z0-9_-]+-[A-Za-z0-9_-]{8}\.js)[\"']", row["text"])
                        if c not in seen_chunks]
            queue = list(dict.fromkeys(nxt))[:24]
        texts.update(fetched_texts)
        endpoints: list[str] = []
        data_refs: list[str] = []
        for _chunk_url, chunk_text in sorted(fetched_texts.items()):
            endpoints += re.findall(r'"/api/v1/[A-Za-z0-9_/{}.$-]{2,60}"', chunk_text)
            data_refs += re.findall(r'[A-Za-z0-9_/.-]{0,50}[.]json', chunk_text)
            data_refs += re.findall(r'fetch\(([^)]{2,120})\)', chunk_text)
        unique = sorted(dict.fromkeys(endpoints))[:32]
        for idx in range(0, len(unique), 8):
            notice(f"api-endpoints-{idx + 1}", " ".join(unique[idx:idx + 8]))
        refs = sorted(dict.fromkeys(data_refs))[:26]
        for idx in range(0, len(refs), 6):
            notice(f"data-refs-{idx + 1}", " ".join(refs[idx:idx + 6])[:2800])
        notice("zz-diag-last", f"chunks={sorted(set(seen_chunks))[:12]}")
        for _chunk_url, chunk_text in sorted(fetched_texts.items()):
            if "ArticleMenu" not in chunk_text:
                continue
            for idx, match in enumerate(list(re.finditer(r"ArticleMenu", chunk_text))[:2]):
                lo, hi = max(0, match.start() - 420), match.end() + 420
                notice(f"menu-ctx-{idx + 1}", re.sub(r"\s+", " ", chunk_text[lo:hi])[:2800])
            for needle in ("const zi", "const wi", "zi=", "wi=", "G291", "akiwebsite", "mingchao"):
                for match in list(re.finditer(re.escape(needle), chunk_text))[:2]:
                    lo, hi = max(0, match.start() - 200), match.end() + 320
                    notice(f"base-{needle[:14]}-{idx + 1}", re.sub(r"\s+", " ", chunk_text[lo:hi])[:2700])
        for _chunk_url, text in fetched_texts.items():
            paths = re.findall(r"[\"'](/?(?:api/)?v?\d?/?[A-Za-z0-9_/-]{0,40}"
                               r"(?:news|article|menu|announce|notice|banner|cms)[A-Za-z0-9_/-]{0,60})[\"']",
                               text, re.I)
            apis = re.findall(r"[\"'](/[A-Za-z0-9_/-]{2,80}api[A-Za-z0-9_/-]{0,80})[\"']", text, re.I)
            combined = sorted(set(paths) | set(apis))
            if combined:
                notice("chunk-paths", f"{chunk[-20:]}: " + " ".join(combined[:24])[:2600])


async def scan_bundles(session, bundle_urls: list[str]) -> None:
    with stage("bundles"):
        all_abs: list[str] = []
        all_rel: list[str] = []
        all_markers: list[str] = []
        texts: dict[str, str] = {}
        for url in bundle_urls:
            row = await fetch(session, url, binary_ok=True)
            if row["status"] != 200 or not row["text"]:
                continue
            texts[url] = row["text"]
            absolute, relative, markers = extract_endpoints(row["text"])
            all_abs += absolute
            all_rel += relative
            all_markers += markers
        await scan_route_chunks(session, texts)
        if False:
            notice("bundle-urls", "")
        if False:
            notice("bundle-relative", "")
        pass
        # The SPA builds its data URLs at runtime: dump the code around the
        # discovered API bases and around news/article path fragments.
        for needle in ("operation-cms", "cms", "getArticle", "articleList", "getNews"):
            found = []
            for name, text in sorted(texts.items()):
                for piece in contexts(text, needle, 200):
                    found.append(f"{name[-16:]}: {piece[:430]}")
            if found:
                notice(f"ctx-{needle[:20]}", (" \n".join(found[:3]))[:2800])
        pass
        blob: list[str] = []
        for needle in ("api", "API"):
            seen_spans: list[tuple[int, int]] = []
            for name, text in sorted(texts.items()):
                for match in re.finditer(re.escape(needle), text):
                    lo, hi = max(0, match.start() - 150), match.end() + 190
                    if any(lo < b and a < hi for a, b in seen_spans):
                        continue
                    seen_spans.append((lo, hi))
                    piece = re.sub(r"\s+", " ", text[lo:hi])
                    blob.append(f"{name[-14:]}@{match.start()}: {piece[:330]}")
                    if len(blob) >= 9:
                        break
                if len(blob) >= 9:
                    break
            if len(blob) >= 9:
                break
        for idx in range(0, len(blob), 2):
            notice(f"api-ctx-{idx + 1}", " || ".join(blob[idx:idx + 2])[:2800])


async def probe_candidates(session, urls: list[str]) -> None:
    with stage("candidates"):
        picks = [u for u in urls if re.search(r"news|article|menu|announcement|notice|api", u, re.I)][:14]
        rows = []
        for url in picks:
            row = await fetch(session, url)
            head = (row["text"] or (row["body"][:160].decode("utf-8", "replace") if row["body"] else ""))[:160]
            head = head.replace("\n", " ")
            spa = "*" if "text/html" in row["type"] else ""
            rows.append(f"{row['status']}{spa} {url.replace(SITE, '').replace('https://website-api.kurogames.net', 'API')} :: {head}")
        for idx in range(0, len(rows), 3):
            notice(f"probes-{idx + 1}", " \n".join(rows[idx:idx + 3])[:2800])


async def scan_gid_family(session) -> None:
    with stage("article-menu-family"):
        hits = []
        langs = ("en", "zh", "ja", "ko", "zh-tw")
        for host in ("official.nami-game.com", "official.nami-game.net"):
            for lang in langs:
                url = (f"https://{host}/prod/web/nami/json/G291/{lang}/ArticleMenu.json")
                row = await fetch(session, url)
                if row["status"] == 200 and "json" in row["type"]:
                    head = (row["body"][:700].decode("utf-8", "replace")).replace("\n", " ")
                    hits.append(f"{host}/G291/{lang} OK :: {head[:400]}")
                    main = await fetch(session, f"https://{host}/prod/web/nami/json/G291/{lang}/MainMenu.json")
                    if main["status"] == 200:
                        hits.append(f"{host}/G291/{lang} MainMenu OK :: "
                                    + (main['body'][:500].decode('utf-8', 'replace')).replace('\n', ' ')[:320])
                elif row["status"] not in (0, 403, 404):
                    hits.append(f"{host}/G291/{lang} status={row['status']} type={row['type'][:30]}")
        notice("nami-g291", f"hits=[{'; '.join(hits) or 'none'}]")
        for gid in GID_RANGE:
            row = await fetch(session, CDN_MENU.format(gid=gid))
            if row["status"] == 200 and "json" in row["type"]:
                main = await fetch(session, CDN_MAIN.format(gid=gid))
                hits.append(f"G{gid} menu-ok main={main['status']}")
            elif row["status"] not in (0, 403, 404):
                hits.append(f"G{gid} status={row['status']} type={row['type'][:30]}")
        notice("gid-scan", f"G291 langs + G151..G176 hits=[{'; '.join(hits) or 'none'}]")


async def main() -> None:
    async with aiohttp.ClientSession(trust_env=False, headers={"User-Agent": UA}) as session:
        with stage("nami-first"):
            hits = []
            for key in ("G291", "291", "G152"):
                for lang in ("en", "zh"):
                    row = await fetch(session, f"https://official.nami-game.com/prod/web/nami/json/{key}/{lang}/ArticleMenu.json")
                    head = (row["body"][:400].decode("utf-8", "replace")).replace("\n", " ") if row["status"] == 200 else ""
                    hits.append(f"{key}/{lang}={row['status']}/{row['type'][:16]}{head}")
                main = await fetch(session, f"https://official.nami-game.com/prod/web/nami/json/{key}/en/MainMenu.json")
                hits.append(f"{key}/MainMenu={main['status']}/{main['type'][:16]}")
            notice("nami-first", " | ".join(hits)[:2800])
        html, bundle_urls = await bundles_and_html(session)
        await scan_bundles(session, bundle_urls)
        absolute, relative, _markers = extract_endpoints(html)
        candidates = list(dict.fromkeys(absolute + [SITE + r for r in sorted(set(relative))]))[:16]
        api = "https://website-api.kurogames.net"
        candidates += [api + p for p in ("/", "/api/v1/news", "/api/v1/news/list", "/api/v1/article/menu",
                                         "/api/v1/website/news", "/api/v1/cms/news", "/api/v1/home",
                                         "/api/v1/article/list", "/news/list", "/article/menu")]
        await probe_candidates(session, candidates)
        await scan_gid_family(session)
        notice("done", "read-only research complete; nothing posted")


if __name__ == "__main__":
    asyncio.run(main())
