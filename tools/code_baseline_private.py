"""One-shot private guarded-code baseline and expiry rehearsal; no production state/routes."""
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

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import codeposter  # noqa: E402
from gamexpress.candidate_news_runner import _checkout_is_current, _origin_is_authority  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.models import CodeHit, Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.state import State  # noqa: E402

BRANCH = "arena/98b5f4e1-game-express"
LOCK = "tools/code_baseline_private_lock.json"
NTE = "https://discord.com/api/webhooks/222222222222222222/test"
END = "https://discord.com/api/webhooks/333333333333333333/test"
SEQUENCE = (("POST", NTE, "SyntheticNTE123", "Expiry: TBA"),
            ("POST", END, "SyntheticAKE123", "Expiry: TBA"),
            ("PATCH", NTE, "SyntheticNTE123", "Expiry: <t:"),
            ("PATCH", END, "SyntheticAKE123", "Expiry: <t:"),
            ("PATCH", NTE, "~~SyntheticNTE123~~", "expired"),
            ("PATCH", END, "~~SyntheticAKE123~~", "expired"))


def require(condition):
    if not condition:
        raise ValueError("private code rehearsal assertion failed")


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
        "commit", "-m", "test: claim private guarded-code baseline rehearsal")
    git("push", "origin", f"HEAD:refs/heads/{BRANCH}")
    if not _checkout_is_current(ROOT, BRANCH):
        raise ValueError("private claim not confirmed")


class PrivateBoundary:
    """Exactly two fake game routes, two posts and four same-message edits; never retry."""
    def __init__(self, request):
        self.request, self.ids, self.attempts = request, {}, 0
        self.held = False

    async def call(self, method, route, payload, mid=None):
        if self.held or self.attempts >= len(SEQUENCE):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        expected_method, expected_route, code, text = SEQUENCE[self.attempts]
        marked = mark_test(payload, "🧪 PRIVATE TEST — synthetic codes and times; not an announcement")
        marked["allowed_mentions"] = {"parse": []}
        rendered = json.dumps(marked, ensure_ascii=False)
        if (method != expected_method or route != expected_route or code not in rendered or text not in rendered
                or validate_payload(marked) or (method == "PATCH" and self.ids.get(route) != mid)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request(method, marked, mid)
        except Exception:  # noqa: BLE001 — never expose a webhook or retry an uncertain operation
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or (method == "POST" and
                (not result.message_id or not result.message_id.isdecimal() or result.message_id in self.ids.values()))):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        if method == "POST":
            self.ids[route] = result.message_id
        return result

    async def send(self, route, payload, **kwargs):
        return await self.call("POST", route, payload)

    async def edit(self, route, mid, payload):
        return await self.call("PATCH", route, payload, mid)


class Sources:
    def __init__(self, table):
        self.table = table

    async def fetch(self, spec):
        return self.table.get(spec)


async def exercise(boundary):
    games = load_games()
    games = [replace(games[k], codes={**games[k].codes, "ready": True}) for k in ("nte", "endfield")]
    settings = load_settings({"DISCORD_WEBHOOK_CODES_NTE": NTE, "DISCORD_WEBHOOK_CODES_ENDFIELD": END,
                              "CODES_MARK_EXPIRED": "1"})
    now = 1_800_000_000  # synthetic clock, not a prediction
    table = {"gachafeed:nte": None, "ogc-case:nte": [CodeHit("BaselineNTE123", "ogc")],
             "ogc-case:endfield": None, "gachafeed:endfield": [CodeHit("BaselineAKE123", "gachafeed")]}
    with tempfile.TemporaryDirectory(prefix="private-code-baseline-") as tmp:
        path = Path(tmp) / "state.json"
        async def step(clock, items):
            ctx = Ctx(settings=settings, games=[], code_games=games, state=State.load(path), fetcher=None,
                      webhook=boundary, x=None, code_sources=Sources(table), overrides={}, now=clock, items=items)
            await codeposter.run(ctx)
            require(not ctx.errors and not boundary.held)
            ctx.state.save()
            return ctx
        seeded = await step(now, {})
        require(boundary.attempts == 0 and all(seeded.state.is_bootstrapped("codes", g.key) for g in games))
        table["gachafeed:nte"] = [CodeHit("OldNTE123", "gachafeed")]
        table["ogc-case:endfield"] = [CodeHit("OldAKE123", "ogc")]
        posts = {"nte": [Item("x", "nte", "1", "https://x.com/NTE_GL/status/1", "", "New code: SyntheticNTE123", now)],
                 "endfield": [Item("x", "endfield", "2", "https://x.com/AKEndfield/status/2", "", "New code: SyntheticAKE123", now)]}
        first = await step(now + 1, posts)
        require(boundary.attempts == 2 and first.state.code_records("nte")["OldNTE123"]["status"] == "seeded"
                and first.state.code_records("endfield")["OldAKE123"]["status"] == "seeded")
        deadline = now + 3600
        table["gachafeed:nte"].append(CodeHit("SyntheticNTE123", "gachafeed", expires_at=deadline))
        table["ogc-case:endfield"].append(CodeHit("SyntheticAKE123", "ogc", expires_at=deadline))
        await step(now + 2, {})
        require(boundary.attempts == 4)
        await step(deadline + 1, {})
        require(boundary.attempts == 6)
        await step(deadline + 2, {})
        require(boundary.attempts == 6)
        print("::notice title=Private guarded code rehearsal::confirmed posts=2, edits=4; replay adds none; "
              "synthetic sources/clock and fake routes; no production state or route verification", flush=True)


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
    async def request(method, payload, mid):
        nonlocal count
        require(payload["allowed_mentions"] == {"parse": []} and "PRIVATE TEST" in json.dumps(payload))
        if method == "POST":
            count += 1
            return SendResult(True, 200, message_id=str(count))
        return SendResult(True, 200, message_id=mid)
    boundary = PrivateBoundary(request)
    await exercise(boundary)
    require(count == 2 and boundary.attempts == 6)
    calls = []
    async def ambiguous(*args):
        calls.append(True)
        return SendResult(False, 0, ambiguous=True)
    failing = PrivateBoundary(ambiguous)
    payload = {"components": [{"type": 17, "components": [{"type": 10, "content": "SyntheticNTE123 Expiry: TBA"}]}], "flags": 32768}
    require(not (await failing.send(NTE, payload)).ok and failing.held and len(calls) == 1)
    require(not (await failing.send(NTE, payload)).ok and len(calls) == 1)
    denied = PrivateBoundary(request)
    require(not (await denied.send("https://example.invalid/unknown", payload)).ok and denied.held)
    print("PASS private guarded-code baseline and boundary", flush=True)


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            asyncio.run(self_test())
        elif not sys.argv[1:]:
            asyncio.run(main())
        else:
            raise ValueError("unknown option")
    except Exception:  # noqa: BLE001 — never print credentials or webhook URLs
        raise SystemExit("Private rehearsal held. Inspect its claim and private channel; never retry blindly.") from None
