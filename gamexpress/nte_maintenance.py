"""Conservative identity and admission for NTE's unnumbered maintenance notices.

A mid-version notice is an event, never a numbered version.  Conflicting or moved
windows are held for review instead of guessing whether they describe one event.
"""
from __future__ import annotations

import copy
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit

from . import schedule

_TITLE = re.compile(r"^\s*server\s+maintenance(?:\s+notice)?\s*:", re.I)
_PATH = re.compile(r"/en/article/news/(?:gamenews|gamebroad)/[0-9]{8}/[0-9]{1,32}\.html\Z")
_CANCEL = re.compile(r"\b(?:postponed|delayed|cancelled|canceled)\b", re.I)


def _official(item, now):
    if not item.official or item.game != "nte" or item.source != "nte":
        return False
    try:
        url = urlsplit(item.url or "")
        return (url.scheme == "https" and url.hostname == "nte.perfectworld.com"
                and not url.username and not url.password and url.port in (None, 443)
                and not url.query and not url.fragment and bool(_PATH.fullmatch(url.path))
                and type(item.published_ts or item.reference_ts) is int
                and 0 < (item.published_ts or item.reference_ts) <= now)
    except ValueError:
        return False


def _key(start):
    return datetime.fromtimestamp(start + 8 * 3600, timezone.utc).strftime("%Y-%m-%d")


def observe(record, items, now):
    """Update a separate event ledger; uncertainty is sticky and fails closed.

    Exact-window duplicate articles share a date identity. A known article that
    changes time, simultaneous conflicting windows, an unlinked nearby date move,
    or a postponement holds affected events; none is treated as proof of reopening.
    Holds are intentionally not automatically cleared by later missing/stale data.
    """
    events = record.setdefault("nte_events", {})
    if not isinstance(events, dict):
        raise ValueError("invalid NTE maintenance event ledger")
    before = copy.deepcopy((events, record.get("nte_cancel_days")))
    valid_items = [item for item in items or [] if _official(item, now)]
    rows = []
    for item in valid_items:
        if not _TITLE.search(item.title or ""):
            continue
        fields = schedule.extract_maintenance(item)
        start, end = fields.get("maint_start_ts"), fields.get("maint_end_ts")
        day = (item.published_ts or item.reference_ts) // 86400 * 86400
        if fields.get("maint_postponed"):
            continue
        if (type(start) is not int or type(end) is not int or not schedule.TS_MIN <= start <= schedule.TS_MAX
                or not 0 < end - start <= 24 * 3600 or not day - 86400 <= start <= day + 90 * 86400):
            continue
        rows.append((start, end, day, item.url, list(item.images or [])))

    # A whole batch is considered before sending; order-independent grouping.
    for start, end, day, url, images in sorted(rows):
        aliases = [k for k, v in events.items() if isinstance(v, dict) and url in (v.get("urls") or [])]
        key = aliases[0] if len(aliases) == 1 else _key(start)
        if len(aliases) > 1:
            for k in aliases:
                events[k]["hold"] = True
            continue
        event = events.setdefault(key, {"start_ts": start, "end_ts": end, "day": day, "urls": []})
        if not isinstance(event, dict):
            raise ValueError("invalid NTE event entry")
        if (event.get("start_ts"), event.get("end_ts")) != (start, end):
            event["hold"] = True
        event["day"] = max(int(event.get("day") or 0), day)
        if url not in event.setdefault("urls", []):
            event["urls"].append(url)
            event["urls"].sort()
        if images and not event.get("images"):
            event["images"] = images[:4]

    # Different windows close together may be a date-moved follow-up under a new
    # URL. Never manufacture a second announcement from an unproven association.
    keys = sorted(events)
    for i, key in enumerate(keys):
        a = events[key]
        if not isinstance(a, dict) or type(a.get("start_ts")) is not int:
            continue
        for other in keys[i + 1:]:
            b = events[other]
            if (isinstance(b, dict) and type(b.get("start_ts")) is int
                    and abs(a["start_ts"] - b["start_ts"]) <= 7 * 86400):
                a["hold"] = b["hold"] = True

    # A publisher cancellation may quote the original window or be undated. An
    # unrelated unversioned cancellation cannot safely be matched to one event;
    # hold nearby pending events rather than leaving a stale window active.
    cancel_days = []
    for item in valid_items:
        lead = (item.title or "") + "\n" + (item.text or "")[:1500]
        if (re.search(r"\b(?:server\s+)?maintenance\b", lead, re.I) and _CANCEL.search(lead)
                and not re.search(r"\b(?:not|never)\s+(?:been\s+)?(?:postponed|delayed|cancelled|canceled)\b", lead, re.I)):
            cancel_days.append((item.published_ts or item.reference_ts) // 86400 * 86400)
    saved_days = record.setdefault("nte_cancel_days", [])
    if not isinstance(saved_days, list) or any(type(day) is not int for day in saved_days):
        raise ValueError("invalid NTE cancellation ledger")
    record["nte_cancel_days"] = sorted(set(saved_days + cancel_days))
    for event in events.values():
        if not isinstance(event, dict) or type(event.get("start_ts")) is not int:
            continue
        if any(day - 2 * 86400 <= event["start_ts"] <= day + 90 * 86400
               for day in record["nte_cancel_days"]):
            event["hold"] = True
    return (events, record.get("nte_cancel_days")) != before
