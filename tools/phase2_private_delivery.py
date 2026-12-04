"""One-shot four-card private phase-two media rehearsal; never production state/routes.

A permanent branch claim precedes every possible Discord request. Never retry or
reset an uncertain/claimed run; inspect the private channel and claim first.
The publisher URLs are historical user-labelled samples, not automated source proof.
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
from pathlib import Path
from unittest.mock import AsyncMock, patch

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance  # noqa: E402
from gamexpress.candidate_news_runner import _checkout_is_current, _origin_is_authority  # noqa: E402
from gamexpress.cards import maintenance_payload, mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.state import State  # noqa: E402

BRANCH = "arena/98b5f4e1-game-express"
LOCK = "tools/phase2_private_delivery_lock.json"
ZZZ_ROUTE = "https://discord.com/api/webhooks/111111111111111111/test"
END_ROUTE = "https://discord.com/api/webhooks/222222222222222222/test"
NTE_ROUTE = "https://discord.com/api/webhooks/333333333333333333/test"
ZZZ1 = "https://fastcdn.hoyoverse.com/static-resource-v2/2026/07/27/ac4360ca5c3247dd5630ecb5a261d9ca_2272221460347633592.webm"
ZZZ2 = "https://fastcdn.hoyoverse.com/static-resource-v2/2026/08/17/f1ca2e4158a18b4a770bb956a07f8ea8_823680119809509683.webm"
END1 = "https://gl-utils-public.hg-cdn.com/hg-utils/prod/eppcsuwqpaueijqk/YDUTE5gscDZ229CW/96/b5/96b543cae04aaf6fe69e795c86602536.mp4"
END2 = "https://gl-utils-public.hg-cdn.com/hg-utils/prod/eppcsuwqpaueijqk/YDUTE5gscDZ229CW/3e/78/3e785e7fd09b13750d20b4c2e2f1fda0.mp4"
NTE1 = "https://peebify.net/launcher/wallpaper/neverness-to-everness/wallpaper-custom.mp4?v=eb075979"
EXPECTED = ((ZZZ_ROUTE, {ZZZ1, ZZZ2}, "Pre-Load Started"),
            (END_ROUTE, {END1}, "Pre-Load Started"),
            (END_ROUTE, {END2}, "Phase 2: Dynamic Background"),
            (NTE_ROUTE, {NTE1}, "Pre-Load Started"))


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
        "commit", "-m", "test: claim private phase-two media rehearsal")
    git("push", "origin", f"HEAD:refs/heads/{BRANCH}")
    if not _checkout_is_current(ROOT, BRANCH):
        raise ValueError("private claim not confirmed")


def require(condition):
    if not condition:
        raise ValueError("private phase-two rehearsal assertion failed")


class PrivateBoundary:
    """Only four exact ordered fixture payloads, labelled and without mentions or edits."""
    def __init__(self, request):
        self.request = request
        self.sends = []
        self.ids = set()
        self.attempts = 0
        self.held = False

    async def send(self, route, payload, **kwargs):
        if self.held or self.attempts >= len(EXPECTED):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        expected_route, expected_media, heading = EXPECTED[self.attempts]
        marked = mark_test(payload, "🧪 PRIVATE TEST — synthetic timing and reviewed media; not an announcement")
        marked["allowed_mentions"] = {"parse": []}
        if (route != expected_route or payload_media_urls(marked) != expected_media
                or heading not in json.dumps(marked, ensure_ascii=False) or validate_payload(marked)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request(marked)
        except Exception:  # noqa: BLE001 — no retry or secret-bearing exception text
            result = SendResult(False, 0, ambiguous=True)
        mid = result.message_id
        if not result.ok or result.ambiguous or not mid or not mid.isdecimal() or mid in self.ids:
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.ids.add(mid)
        self.sends.append(marked)
        return result

    async def edit(self, *args, **kwargs):
        self.held = True
        return SendResult(False, 0, ambiguous=True)


class FixtureFetcher:
    """No network; the rehearsal exercises delivery, not real publisher preflight."""
    async def verify_media(self, url):
        return url in {ZZZ1, ZZZ2, END1, END2}

    async def get_json(self, *args, **kwargs):
        return None


async def exercise(boundary, *, report=True):
    games = load_games()
    active = [replace(games["zzz"], enabled=True),
              replace(games["endfield"], enabled=True, codes={**games["endfield"].codes, "codes_only": False})]
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "zzz,endfield",
                              "DISCORD_WEBHOOK_MAINTENANCE_ZZZ": ZZZ_ROUTE,
                              "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD": END_ROUTE})
    # A fake clock makes the late transition immediately testable, with no production state.
    start = 1800000000
    phase2_at = start + 8 * 3600
    plans = {
        "zzz": {"3.1": {"preinstall_ts": start, "maint_start_ts": start + 4 * 86400,
                         "override": {"launch_video": ZZZ1, "phase2_media": {
                             "reviewed": True, "video": ZZZ2, "observed_at": start - 30}}}},
        "endfield": {"name:Sanctuary of Ink": {"preinstall_ts": start, "maint_start_ts": start + 4 * 86400,
                         "override": {"launch_video": END1, "phase2_media": {
                             "reviewed": True, "video": END2, "observed_at": phase2_at}}}},
    }
    with tempfile.TemporaryDirectory(prefix="private-phase2-") as tmp:
        path = Path(tmp) / "state.json"
        async def step(now):
            ctx = Ctx(settings=settings, games=active, state=State.load(path), fetcher=FixtureFetcher(),
                      webhook=boundary, x=None, code_sources=None, overrides={}, now=now,
                      versions={"zzz": {"pre": "3.1"}, "endfield": {}}, items={"zzz": [], "endfield": []})
            def resolve(game, *args, **kwargs):
                return plans[game.key]
            with (patch.object(maintenance, "resolve_version_plans", side_effect=resolve),
                  patch.object(maintenance.launcher, "hoyoplay_basic_info", new=AsyncMock(return_value={}))):
                await maintenance.run(ctx)
            require(not ctx.errors and not ctx.warnings and not boundary.held)
            ctx.state.save()
            return ctx
        await step(start - 60)
        require(not boundary.sends)
        first = await step(start + 10)
        require(len(boundary.sends) == 2)
        require(first.state.maintenance_record("zzz")["versions"]["3.1"]["phase2"]["status"] == "included")
        late = await step(phase2_at + 10)
        require(len(boundary.sends) == 3)
        require(late.state.maintenance_record("endfield")["versions"]["name:Sanctuary of Ink"]["phase2"]["status"] == "posted")
        # NTE is a direct card-rendering check only: Peebify is not an automatic runtime source.
        nte = maintenance_payload(games["nte"], "1.5", "preload", start_ts=start, media_url=NTE1)
        require((await boundary.send(NTE_ROUTE, nte, stop_on_ambiguous=True)).ok)
        require(len(boundary.sends) == 4 and boundary.attempts == 4)
        await step(phase2_at + 20)
        require(len(boundary.sends) == 4 and boundary.attempts == 4)
        if report:
            print("::notice title=Private phase-two rehearsal::confirmed sends=4, no edits, replay adds none; "
                  "two runtime fixtures plus NTE direct card; synthetic state and clock only", flush=True)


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
        async def once(payload):
            await asyncio.sleep(1.25)
            async with session.post(hook, params={"with_components": "true", "wait": "true"}, json=payload,
                                    allow_redirects=False, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                data = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(data.get("id") or "") if isinstance(data, dict) else None)
        await exercise(PrivateBoundary(once))


async def self_test():
    count = 0
    async def ok(payload):
        nonlocal count
        require(payload["allowed_mentions"] == {"parse": []})
        require("PRIVATE TEST" in json.dumps(payload, ensure_ascii=False) and not validate_payload(payload))
        count += 1
        return SendResult(True, 200, message_id=str(count))
    boundary = PrivateBoundary(ok)
    await exercise(boundary, report=False)
    require(count == 4 and len(boundary.sends) == 4)
    require(not (await boundary.send(NTE_ROUTE, boundary.sends[-1])).ok and count == 4 and boundary.held)
    denied = PrivateBoundary(ok)
    require(not (await denied.send("https://example.invalid", boundary.sends[0])).ok and count == 4 and denied.held)
    held = PrivateBoundary(lambda payload: asyncio.sleep(0, result=SendResult(False, 0, ambiguous=True)))
    require(not (await held.send(ZZZ_ROUTE, boundary.sends[0])).ok and held.held and held.attempts == 1)
    require(not (await held.send(ZZZ_ROUTE, boundary.sends[0])).ok and held.attempts == 1)
    edits = PrivateBoundary(ok)
    require(not (await edits.edit(ZZZ_ROUTE, "1", boundary.sends[0])).ok and edits.held and count == 4)
    wrong_media = PrivateBoundary(ok)
    require(not (await wrong_media.send(ZZZ_ROUTE, boundary.sends[1])).ok and wrong_media.held and count == 4)
    async def duplicate(payload):
        return SendResult(True, 200, message_id="100")
    duplicates = PrivateBoundary(duplicate)
    require((await duplicates.send(ZZZ_ROUTE, boundary.sends[0])).ok)
    require(not (await duplicates.send(END_ROUTE, boundary.sends[1])).ok and duplicates.held)
    require(not (await duplicates.send(END_ROUTE, boundary.sends[2])).ok and duplicates.attempts == 2)
    no_id = PrivateBoundary(lambda payload: asyncio.sleep(0, result=SendResult(True, 200)))
    require(not (await no_id.send(ZZZ_ROUTE, boundary.sends[0])).ok and no_id.held)
    print("PASS private phase-two fixture, replay and fail-closed boundaries", flush=True)


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            asyncio.run(self_test())
        elif not sys.argv[1:]:
            asyncio.run(main())
        else:
            raise ValueError("unknown option")
    except Exception:  # noqa: BLE001 — never print webhook URLs or credentials
        raise SystemExit("Private rehearsal held. Inspect its claim and test channel; never retry blindly.") from None
