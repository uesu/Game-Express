"""Bounded Feature 2 reader for codes in official Endfield news articles.

Uses the existing validated listing/detail reader, without touching news delivery or state.
Only explicit text codes and supported expiry/restriction formats count; image-only codes
and other official formats can be missed. A bounded incomplete read is unavailable, not empty.
"""
from __future__ import annotations

import asyncio
import re
import time
from types import SimpleNamespace

from ..models import CodeHit
from . import endfield
from .codes import extract_exact_social_codes, social_expiry, unsupported_social_restriction

# More than this means the lookback cannot be checked within the request budget.
MAX_RECENT_ARTICLES = 24


def _article_text(item) -> str:
    """Use only visible text; unwrap Markdown heading emphasis, not arbitrary content."""
    parts = []
    for block in item.article_blocks:
        if isinstance(block, dict) and block.get("kind") == "text" and isinstance(block.get("text"), str):
            for line in block["text"].splitlines():
                line = line.strip()
                if re.fullmatch(r"\*\*[^*\n]+\*\*", line):
                    line = line[2:-2].strip()
                parts.append(line)
    return "\n".join(parts)


async def fetch_codes(fetcher, *, lookback_hours: int = 72, now: float | None = None) -> list[CodeHit] | None:
    """Scan a complete recent listing and ID/time-matched official details.

    None means incomplete/unavailable. A successful empty list is not proof that all
    publisher codes are in text news, nor a complete baseline of still-valid old codes.
    """
    now = time.time() if now is None else now
    if type(lookback_hours) is not int or not 1 <= lookback_hours <= 168:
        return None
    game = SimpleNamespace(key="endfield")
    rows = await endfield.snapshot(fetcher, game)
    if rows is None or any(row["ts"] > now + 3600 for row in rows):
        return None
    # A small clock-skew tolerance above keeps the listing usable, but a future-dated
    # article cannot yet provide code evidence. Reconsider it once its timestamp arrives.
    rows = [row for row in rows if int(now - lookback_hours * 3600) <= row["ts"] <= now]
    if len(rows) > MAX_RECENT_ARTICLES:
        return None
    sem = asyncio.Semaphore(3)

    async def read(row):
        async with sem:
            return await endfield.news_article(fetcher, game, row)

    items = await asyncio.gather(*(read(row) for row in rows))
    if any(item is None for item in items):
        return None
    hits = []
    for item in items:
        text = _article_text(item)
        expired, until = social_expiry(text, now, item.published_ts)
        if expired and until is None:
            continue
        for code in extract_exact_social_codes(text):
            if unsupported_social_restriction(text, "endfield", code):
                continue
            hits.append(CodeHit(code, "endfield_official", verified=True, url=item.url,
                                expired=expired, expires_at=until))
    return hits
