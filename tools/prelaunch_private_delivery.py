"""One-shot, private, synthetic HNA/ANANTA/Silver schedule rehearsal.

Never touches production state/routes. A permanent claim is pushed before any
Discord call. If anything is uncertain, inspect the channel; do not reset/retry.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import schedule  # noqa: E402
from gamexpress.candidate_news_runner import _checkout_is_current, _origin_is_authority  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.state import State  # noqa: E402

BRANCH = "arena/98b5f4e1-game-express"
LOCK = "tools/prelaunch_private_delivery_lock.json"
PRIMARY = "https://discord.com/api/webhooks/111111111111111111/test"
MIRRORS = {k: f"https://discord.com/api/webhooks/{d * 18}/test"
           for k, d in (("hna", "2"), ("ananta", "3"), ("silverpalace", "4"))}
ROUTES = {PRIMARY, *MIRRORS.values()}


def git(*args):
    result = subprocess.run(["git", *args], cwd=ROOT, stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=60, check=False)
    if result.returncode:
        raise ValueError("Git operation not confirmed")
    return result.stdout


def claim(run_id):
    if not run_id.isdecimal() or not _checkout_is_current(ROOT, BRANCH) or git("status", "--porcelain"):
        raise ValueError("checkout unavailable or dirty")
    path = ROOT / LOCK
    if path.is_symlink() or json.loads(path.read_text()) != {"status": "fresh"}:
        raise ValueError("private test already claimed or invalid")
    path.write_text(json.dumps({"status": "claimed", "run": run_id}) + "\n")
    git("add", "--", LOCK)
    if git("diff", "--cached", "--name-only", "-z") != LOCK.encode() + b"\0":
        raise ValueError("unexpected staged files")
    git("-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit", "-m", "test: claim private prelaunch schedule rehearsal")
    git("push", "origin", f"HEAD:refs/heads/{BRANCH}")
    if not _checkout_is_current(ROOT, BRANCH):
        raise ValueError("private claim not confirmed")


def stamp(value):
    return int(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp())


class PrivateBoundary:
    """Translate only fake routes to one private hook; stop at the first uncertainty."""
    def __init__(self, request):
        self.request, self.ids = request, {}
        self.sends, self.edits = [], []
        self.held = False

    async def _call(self, method, route, payload, mid=None):
        if self.held or route not in ROUTES or (method == "PATCH" and self.ids.get(mid) != route):
            self.held = True
            return SendResult(False, 0, error="private test held")
        label = "simulated schedule primary" if route == PRIMARY else "simulated game mirror"
        marked = mark_test(payload, f"🧪 PRIVATE TEST — {label}, synthetic data; not an announcement")
        marked["allowed_mentions"] = {"parse": []}
        if validate_payload(marked) or (method == "POST" and len(self.sends) >= 6) or len(self.edits) >= 6:
            self.held = True
            return SendResult(False, 0, error="private test safety check failed")
        try:
            result = await self.request(method, marked, mid)
        except Exception:  # noqa: BLE001 — no retries or secret-bearing error messages
            result = SendResult(False, 0, ambiguous=True)
        if not result.ok or (method == "POST" and (not result.message_id or not result.message_id.isdecimal()
                                                   or result.message_id in self.ids)):
            self.held = True
            return SendResult(False, 0, error="private test stopped; inspect channel", ambiguous=True)
        if method == "POST":
            self.ids[result.message_id] = route
            self.sends.append((route, marked, result.message_id))
        else:
            self.edits.append((route, marked, mid))
        return result

    async def send(self, route, payload, **kwargs):
        return await self._call("POST", route, payload)

    async def edit(self, route, mid, payload):
        return await self._call("PATCH", route, payload, mid)


def require(condition):
    if not condition:
        raise ValueError("private rehearsal assertion failed")


async def exercise(boundary, *, report=True):
    games = load_games()
    games = [replace(games[k], enabled=True, prelaunch_program_identity=True)
             for k in ("hna", "ananta", "silverpalace")]
    options = {"ONLY": "schedule", "DISCORD_WEBHOOK_SCHEDULE": PRIMARY, "COUNTDOWN_ESTIMATES": "0",
               "PROGRAM_MEDIA": "0", "BANNER_FEED": "0", "BANNER_SEARCH": "0",
               "BANNER_CALENDAR": "0", "GACHA_WIKI": "0"}
    options.update({f"DISCORD_WEBHOOK_SCHEDULE_MIRROR_{k.upper()}": v for k, v in MIRRORS.items()})
    settings = load_settings(options)
    pub = stamp("2027-01-01T00:00:00")
    texts = {
        "hna": "Honkai: Nexus Anima Special Program\nThe Special Program will air on 2027/01/10 19:00 (UTC+8).",
        "ananta": "ANANTA Livestream\nThe ANANTA Livestream will air on 2027/01/10 20:00 (UTC+8).",
        "silverpalace": "Silver Palace Official Launch Special Preview | Livestream Announcement\n"
                        "The Silver Palace Official Launch Special Preview will air on 2027/01/10 21:00 (UTC+8).",
    }
    posts = {k: [Item("x", k, f"synthetic-{k}", f"https://example.invalid/private-test/{k}", "", text, pub)]
             for k, text in texts.items()}
    with tempfile.TemporaryDirectory(prefix="private-prelaunch-") as tmp:
        path = Path(tmp) / "state.json"
        async def step(now, items, overrides=None):
            ctx = Ctx(settings=settings, games=games, state=State.load(path), fetcher=None, webhook=boundary,
                      x=None, code_sources=None, overrides=overrides or {}, now=now, items=items)
            ctx.reachable = {g.key: True for g in games}
            await schedule.run(ctx)
            if ctx.errors or ctx.warnings or boundary.held:
                raise ValueError("private pipeline held")
            ctx.state.save()  # False also means unchanged; reload on every step.
            return ctx
        await step(pub - 60, {g.key: [] for g in games})
        require(not boundary.sends)
        first = await step(pub + 60, posts)
        require(len(boundary.sends) == 6 and not boundary.edits)
        ids, overrides = set(), {}
        for game in games:
            records = first.state.schedule_records(game.key)
            require(len(records) == 1)
            identity, record = next(iter(records.items()))
            ids.update((record["message_id"], record["mirror_message_id"]))
            overrides[game.key] = {identity: {"compensation": "Synthetic test update"}}
        require(len(ids) == 6)
        await step(pub + 120, posts, overrides)
        require(len(boundary.sends) == 6 and len(boundary.edits) == 6)
        require({mid for _, _, mid in boundary.edits} == ids)
        require(all("Synthetic test update" in json.dumps(payload) for _, payload, _ in boundary.edits))
        await step(pub + 180, posts, overrides)
        require(len(boundary.sends) == 6 and len(boundary.edits) == 6)
        if report:
            print("::notice title=Private prelaunch rehearsal::confirmed sends=6 edits=6; replay adds none; synthetic state only", flush=True)


async def main():
    if (os.environ.get("GITHUB_REPOSITORY") != "uesu/Game-Express" or os.environ.get("GITHUB_REF_NAME") != BRANCH
            or os.environ.get("GITHUB_RUN_ATTEMPT") != "1" or os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch"
            or not _origin_is_authority(ROOT, "uesu/Game-Express")):
        raise ValueError("incorrect context")
    hook = os.environ.get("FEATURE3_TEST_WEBHOOK", "")
    if not re.fullmatch(r"https://discord(?:app)?\.com/api/webhooks/[0-9]{1,32}/[A-Za-z0-9._-]{16,256}", hook):
        raise ValueError("private test webhook missing or invalid")
    claim(os.environ.get("GITHUB_RUN_ID", ""))
    async with aiohttp.ClientSession(trust_env=False) as session:
        async def once(method, payload, mid):
            await asyncio.sleep(1.25)
            url = hook + (f"/messages/{mid}" if mid else "")
            params = {"with_components": "true", **({"wait": "true"} if method == "POST" else {})}
            async with session.request(method, url, params=params, json=payload, allow_redirects=False,
                                       timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status not in (200, 204):
                    return SendResult(False, response.status, ambiguous=True)
                data = await response.json(content_type=None) if response.status == 200 else {}
                return SendResult(True, response.status, message_id=str(data.get("id") or "") if isinstance(data, dict) else None)
        await exercise(PrivateBoundary(once))


async def self_test():
    count = 0
    async def send(method, payload, mid):
        nonlocal count
        assert payload["allowed_mentions"] == {"parse": []}
        assert "PRIVATE TEST" in json.dumps(payload, ensure_ascii=False)
        assert not validate_payload(payload)
        if method == "POST":
            count += 1
            return SendResult(True, 200, message_id=str(count))
        return SendResult(True, 200, message_id=mid)
    await exercise(PrivateBoundary(send), report=False)
    calls = []
    async def ambiguous(*args):
        calls.append(True)
        return SendResult(False, 0, ambiguous=True)
    payload = {"components": [{"type": 17, "components": [{"type": 10, "content": "fixture"}]}], "flags": 32768}
    held = PrivateBoundary(ambiguous)
    assert not (await held.send(PRIMARY, payload)).ok
    assert not (await held.send(PRIMARY, payload)).ok and len(calls) == 1
    denied = PrivateBoundary(send)
    assert not (await denied.send("https://example.invalid/unknown", payload)).ok
    assert not (await denied.edit(PRIMARY, "1", payload)).ok and not denied.sends and not denied.edits
    wrong = PrivateBoundary(send)
    sent = await wrong.send(PRIMARY, payload)
    assert sent.ok and not (await wrong.edit(MIRRORS["hna"], sent.message_id, payload)).ok and wrong.held
    bounded = PrivateBoundary(send)
    for _ in range(6):
        assert (await bounded.send(PRIMARY, payload)).ok
    before = count
    assert not (await bounded.send(PRIMARY, payload)).ok and count == before and bounded.held
    async def duplicate_id(method, payload, mid):
        return SendResult(True, 200, message_id="123")
    duplicate = PrivateBoundary(duplicate_id)
    assert (await duplicate.send(PRIMARY, payload)).ok
    assert not (await duplicate.send(PRIMARY, payload)).ok and duplicate.held
    print("PASS private prelaunch test safety and isolated delivery", flush=True)


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            asyncio.run(self_test())
        elif not sys.argv[1:]:
            asyncio.run(main())
        else:
            raise ValueError("unknown option")
    except Exception:  # noqa: BLE001 — never print credentials or webhook URLs
        raise SystemExit("Private rehearsal held. Inspect its claim and test channel; never retry blindly.") from None
