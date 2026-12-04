"""One-shot private Feature 4 automation rehearsal; no production state/routes.

Real planner and selection with synthetic timeline/state; live media verification in the
private run. A new permanent claim is pushed before any Discord request. Never reset it.
"""
from __future__ import annotations

import asyncio
import copy
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import maintenance  # noqa: E402
from gamexpress.candidate_news_runner import _checkout_is_current, _origin_is_authority  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_overrides, load_settings  # noqa: E402
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import NTE_REVIEWED_VIDEO, Fetcher  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.state import State  # noqa: E402

BRANCH = "arena/98b5f4e1-game-express"
LOCK = "tools/f4_automation_private_lock.json"
NTE_ROUTE = "https://discord.com/api/webhooks/333333333333333333/test"
END_ROUTE = "https://discord.com/api/webhooks/222222222222222222/test"
END1 = "https://gl-utils-public.hg-cdn.com/hg-utils/prod/eppcsuwqpaueijqk/YDUTE5gscDZ229CW/96/b5/96b543cae04aaf6fe69e795c86602536.mp4"
END2 = "https://gl-utils-public.hg-cdn.com/hg-utils/prod/eppcsuwqpaueijqk/YDUTE5gscDZ229CW/3e/78/3e785e7fd09b13750d20b4c2e2f1fda0.mp4"
EXPECTED = ((END_ROUTE, {END1}, "Pre-Load Started"),
            (END_ROUTE, {END2}, "Phase 2: Dynamic Background"))


def require(condition):
    if not condition:
        raise ValueError("private automation rehearsal assertion failed")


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
        raise ValueError("private automation test already claimed or invalid")
    path.write_text(json.dumps({"status": "claimed", "run": run_id}) + "\n")
    git("add", "--", LOCK)
    if git("diff", "--cached", "--name-only", "-z") != LOCK.encode() + b"\0":
        raise ValueError("unexpected staged files")
    git("-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit", "-m", "test: claim private Feature 4 automation rehearsal")
    git("push", "origin", f"HEAD:refs/heads/{BRANCH}")
    if not _checkout_is_current(ROOT, BRANCH):
        raise ValueError("private claim not confirmed")


class PrivateBoundary:
    """Three exact ordered media payloads, no mentions, no edits and no retries."""
    def __init__(self, request):
        self.request, self.sends, self.ids = request, [], set()
        self.attempts = 0
        self.held = False

    async def send(self, route, payload, **kwargs):
        if self.held or self.attempts >= len(EXPECTED):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        expected_route, media, heading = EXPECTED[self.attempts]
        marked = mark_test(payload, "🧪 PRIVATE TEST — synthetic time/state; automatic media selection")
        marked["allowed_mentions"] = {"parse": []}
        if (route != expected_route or payload_media_urls(marked) != media or validate_payload(marked)
                or heading not in json.dumps(marked, ensure_ascii=False)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request(marked)
        except Exception:  # noqa: BLE001 — never leak webhook details or retry uncertainty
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
    async def verify_media(self, url):
        return url in {END1, END2}

    async def verify_reviewed_nte_video(self, url):
        return url == NTE_REVIEWED_VIDEO


async def exercise(boundary, fetcher, *, report=True):
    games = load_games()
    active = [replace(games[key], enabled=True, codes={**games[key].codes, "codes_only": False})
              for key in ("nte", "endfield")]
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte,endfield",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": NTE_ROUTE,
                              "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD": END_ROUTE})
    start = 1800000000  # synthetic; not a forecast or an actual historical availability time
    saved = load_overrides()
    overrides = {"nte": {"1.5": copy.deepcopy(saved["nte"]["1.5"])},
                 "endfield": {"_reviewed_launch_media": {
                     "Sanctuary of Ink": copy.deepcopy(saved["endfield"]["_reviewed_launch_media"]["Sanctuary of Ink"])}}}
    # The URL/identity are real reviewed data; only the later availability time is synthetic.
    overrides["endfield"]["_reviewed_launch_media"]["Sanctuary of Ink"]["phase2_media"]["observed_at"] = start + 600
    with tempfile.TemporaryDirectory(prefix="f4-automation-private-") as tmp:
        path = Path(tmp) / "state.json"
        state = State.load(path)
        for game, version in (("nte", "1.5"), ("endfield", "name:Sanctuary of Ink")):
            # NTE is maintenance-only: its seeded record carries no pre-install timing.
            record = {"status": "posted", "data": {"version": version,
                                                   "maint_start_ts": start + 4 * 86400},
                      "prov": {"maint_start_ts": [50, 1]}}
            if game == "endfield":
                record["data"]["preinstall_ts"] = start
                record["prov"]["preinstall_ts"] = [50, 1]
            state.schedule_records(game)[version] = record

        state.save()
        async def step(now):
            ctx = Ctx(settings=settings, games=active, state=State.load(path), fetcher=fetcher,
                      webhook=boundary, x=None, code_sources=None, overrides=overrides, now=now,
                      versions={"nte": {}, "endfield": {}}, items={"nte": [], "endfield": []})
            await maintenance.run(ctx)  # real planner, catalogue resolution, state and selection
            require(not ctx.errors and not ctx.warnings and not boundary.held)
            ctx.state.save()
            return ctx
        await step(start - 60)
        require(not boundary.sends)
        first = await step(start + 1)
        # NTE is maintenance-only: no Pre-Load Started card, so only Endfield preloads here.
        require(len(boundary.sends) == 1)
        require(first.state.maintenance_record("endfield")["versions"]["name:Sanctuary of Ink"]["preload"]["media_tier"] == 1)
        late = await step(start + 610)
        require(len(boundary.sends) == 2)
        require(late.state.maintenance_record("endfield")["versions"]["name:Sanctuary of Ink"]["phase2"]["status"] == "posted")
        await step(start + 620)
        require(len(boundary.sends) == 2 and boundary.attempts == 2)
        if report:
            print("::notice title=Private Feature 4 automation::confirmed sends=2; replay adds none; real planner/selection; "
                  "synthetic state/clock; live source verification; no production state or routes", flush=True)


async def main():
    if (os.environ.get("GITHUB_REPOSITORY") != "uesu/Game-Express" or os.environ.get("GITHUB_REF_NAME") != BRANCH
            or os.environ.get("GITHUB_RUN_ATTEMPT") != "1" or os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch"
            or not _origin_is_authority(ROOT, "uesu/Game-Express")):
        raise ValueError("incorrect context")
    hook = os.environ.get("FEATURE3_TEST_WEBHOOK", "")
    if not re.fullmatch(r"https://discord(?:app)?\.com/api/webhooks/[0-9]{1,32}/[A-Za-z0-9._-]{16,256}", hook):
        raise ValueError("private test webhook missing or invalid")
    async with aiohttp.ClientSession(trust_env=False) as session:
        fetcher = Fetcher(session)
        for url in (NTE_REVIEWED_VIDEO, END1, END2):
            require(await maintenance._verify_launch_video(fetcher, url, 1800000000, cache={}))
        claim(os.environ.get("GITHUB_RUN_ID", ""))
        async def once(payload):
            await asyncio.sleep(1.25)
            async with session.post(hook, params={"with_components": "true", "wait": "true"}, json=payload,
                                    allow_redirects=False, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                data = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(data.get("id") or "") if isinstance(data, dict) else None)
        await exercise(PrivateBoundary(once), fetcher)


async def self_test():
    count = 0
    async def ok(payload):
        nonlocal count
        require(payload["allowed_mentions"] == {"parse": []})
        require("PRIVATE TEST" in json.dumps(payload, ensure_ascii=False) and not validate_payload(payload))
        count += 1
        return SendResult(True, 200, message_id=str(count))
    boundary = PrivateBoundary(ok)
    await exercise(boundary, FixtureFetcher(), report=False)
    require(count == 2 and boundary.attempts == 2)
    require(not (await boundary.send(NTE_ROUTE, boundary.sends[0])).ok and boundary.held and count == 2)
    wrong = PrivateBoundary(ok)
    require(not (await wrong.send("https://example.invalid", boundary.sends[0])).ok and wrong.held and count == 2)
    held = PrivateBoundary(lambda payload: asyncio.sleep(0, result=SendResult(False, 0, ambiguous=True)))
    require(not (await held.send(END_ROUTE, boundary.sends[0])).ok and held.held and held.attempts == 1)
    require(not (await held.send(END_ROUTE, boundary.sends[0])).ok and held.attempts == 1)
    print("PASS real Feature 4 planner and private fail-closed boundary", flush=True)


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            asyncio.run(self_test())
        elif not sys.argv[1:]:
            asyncio.run(main())
        else:
            raise ValueError("unknown option")
    except Exception:  # noqa: BLE001 — never print webhook URLs or credentials
        raise SystemExit("Private rehearsal held. Inspect its claim and private channel; never retry blindly.") from None
