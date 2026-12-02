"""One-shot private synthetic Feature 1/4 rehearsal; never touches production state.

The separate claim is pushed before any Discord request. Failed or uncertain
operations stop all later network calls; never reset the claim or blindly retry.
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
from gamexpress import maintenance, schedule  # noqa: E402
from gamexpress.candidate_news_runner import _checkout_is_current, _origin_is_authority  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.state import State  # noqa: E402

BRANCH = "arena/98b5f4e1-game-express"
LOCK = "tools/new_games_private_delivery_lock.json"
PRIMARY = "https://discord.com/api/webhooks/111111111111111111/test"
NTE = "https://discord.com/api/webhooks/222222222222222222/test"
ENDFIELD = "https://discord.com/api/webhooks/333333333333333333/test"
ROUTES = {PRIMARY, NTE, ENDFIELD}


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
        "commit", "-m", "test: claim private schedule maintenance rehearsal")
    git("push", "origin", f"HEAD:refs/heads/{BRANCH}")
    if not _checkout_is_current(ROOT, BRANCH):
        raise ValueError("private claim not confirmed")


def t(value):
    return int(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp())


def fixture(game, title, body, source, published):
    return Item(source, game, game + "-synthetic", "https://example.invalid/private-test", title, body, t(published))


class PrivateBoundary:
    """Translate only allowlisted fake routes, label and silence all messages, hold on failure."""

    def __init__(self, request):
        self.request = request
        self.sends = []
        self.edits = []
        self.ids = {}
        self.held = False

    async def _call(self, method, route, payload, mid=None):
        if self.held or route not in ROUTES or (method == "PATCH" and self.ids.get(mid) != route):
            self.held = True
            return SendResult(False, 0, error="private test held")
        channel = "schedule primary" if route == PRIMARY else "simulated game-news route"
        marked = mark_test(payload, f"🧪 PRIVATE TEST — {channel}, synthetic data; not an announcement")
        marked["allowed_mentions"] = {"parse": []}
        if validate_payload(marked) or (method == "POST" and len(self.sends) >= 9) or len(self.edits) >= 6:
            self.held = True
            return SendResult(False, 0, error="private test safety check failed")
        try:
            result = await self.request(method, marked, mid)
        except Exception:  # noqa: BLE001 — no retry and no raw secret-bearing errors
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or (method == "POST" and (not result.message_id or not result.message_id.isdecimal()
                                                   or result.message_id in self.ids))):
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
    games = [replace(games[k], enabled=True, codes={**games[k].codes, "codes_only": False}) for k in ("nte", "endfield")]
    settings = load_settings({"ONLY": "schedule,maintenance", "MAINTENANCE_GAMES": "nte,endfield",
                              "DISCORD_WEBHOOK_SCHEDULE": PRIMARY, "DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE": NTE,
                              "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD": ENDFIELD,
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": NTE, "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD": ENDFIELD,
                              "COUNTDOWN_ESTIMATES": "0", "PROGRAM_MEDIA": "0", "BANNER_FEED": "0",
                              "BANNER_SEARCH": "0", "BANNER_CALENDAR": "0", "GACHA_WIKI": "0"})
    program_nte = fixture("nte", "", "NTE Version 1.5 Preview Special Program airs November 5, 2026 at 19:30 (UTC+8).", "x", "2026-11-02T00:00:00")
    program_end = fixture("endfield", "", "Arknights: Endfield [Sanctuary of Ink] Version Preview Special Program goes live on November 5, 2026 at 19:30 (UTC+8).", "x", "2026-11-02T00:00:00")
    notice_nte = fixture("nte", "Version 1.5 [Synthetic] Patch Notes", "NTE will undergo version maintenance.\nMaintenance Period: Nov 11, 2026, 06:00 – 11:00 (UTC+8).", "nte", "2026-11-09T00:00:00")
    notice_end = fixture("endfield", "[Sanctuary of Ink] Version Pre-Download & Update Notice", "Pre-download for the [Sanctuary of Ink] version is now available.\nVersion Maintenance Time: Nov. 11, 2026 at 06:00 – Nov. 11, 2026 at 11:00 (UTC+8).", "endfield", "2026-11-09T00:00:00")
    done_nte = Item("x", "nte", "2120313364949995882", "https://x.com/NTE_GL/status/2120313364949995882", "",
                    "Server Maintenance Complete: Nov 11, 2026\nMaintenance is complete and the servers are back online.",
                    t("2026-11-11T02:00:00"))
    done_end = fixture("endfield", "[Sanctuary of Ink] Version Update Completion Notice", "Update maintenance has been completed.", "x", "2026-11-11T02:00:00")
    with tempfile.TemporaryDirectory(prefix="private-new-games-") as tmp:
        path = Path(tmp) / "state.json"
        def context(now, posts):
            ctx = Ctx(settings=settings, games=games, state=State.load(path), fetcher=None, webhook=boundary,
                      x=None, code_sources=None, overrides={}, now=now, items=posts)
            ctx.reachable = {g.key: True for g in games}
            # Isolated, synthetic stand-in for the verified official-detail intake.
            ctx.nte_completion_items = [done_nte] if done_nte in posts.get("nte", []) else []
            return ctx
        async def step(now, posts):
            ctx = context(now, posts)
            await schedule.run(ctx)
            await maintenance.run(ctx)
            if ctx.errors or ctx.warnings or boundary.held:
                raise ValueError("private pipeline held")
            ctx.state.save()
            return ctx
        await step(t("2026-11-01T00:00:00"), {"nte": [], "endfield": []})
        require(not boundary.sends)
        first = await step(t("2026-11-02T01:00:00"), {"nte": [program_nte], "endfield": [program_end]})
        require(len(boundary.sends) == 4 and not boundary.edits)
        ids = {g.key: (next(iter(first.state.schedule_records(g.key).values()))["message_id"],
                       next(iter(first.state.schedule_records(g.key).values()))["mirror_message_id"]) for g in games}
        await step(t("2026-11-09T01:00:00"), {"nte": [notice_nte], "endfield": [notice_end]})
        require(len(boundary.sends) == 5 and len(boundary.edits) == 4)
        require({mid for _, _, mid in boundary.edits} == {mid for pair in ids.values() for mid in pair})
        await step(t("2026-11-10T22:01:00"), {"nte": [notice_nte], "endfield": [notice_end]})
        require(len(boundary.sends) == 7)
        await step(t("2026-11-11T02:01:00"), {"nte": [notice_nte, done_nte], "endfield": [notice_end, done_end]})
        require(len(boundary.sends) == 9)
        before = (len(boundary.sends), len(boundary.edits))
        await step(t("2026-11-11T02:02:00"), {"nte": [notice_nte, done_nte], "endfield": [notice_end, done_end]})
        require((len(boundary.sends), len(boundary.edits)) == before)
        if report:
            print(f"::notice title=Private schedule maintenance rehearsal::confirmed sends={before[0]} edits={before[1]}; replay adds none; synthetic state only", flush=True)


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
    await exercise(PrivateBoundary(send))
    calls = []
    async def ambiguous(*args):
        calls.append(True)
        return SendResult(False, 0, ambiguous=True)
    held = PrivateBoundary(ambiguous)
    payload = {"components": [{"type": 17, "components": [{"type": 10, "content": "fixture"}]}], "flags": 32768}
    assert not (await held.send(PRIMARY, payload)).ok
    assert not (await held.send(NTE, payload)).ok and len(calls) == 1
    denied = PrivateBoundary(send)
    assert not (await denied.send("https://example.invalid/unknown", payload)).ok
    assert not (await denied.edit(PRIMARY, "1", payload)).ok and not denied.sends and not denied.edits
    duplicate = PrivateBoundary(send)
    first = await duplicate.send(PRIMARY, payload)
    assert first.ok
    assert not (await duplicate.edit(NTE, first.message_id, payload)).ok
    assert duplicate.held and not duplicate.edits
    print("PASS private test safety and isolated delivery", flush=True)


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
