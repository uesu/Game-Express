"""One-shot TEST cards to the two verified game channels and the schedule channel.

Runs real planners against synthetic data and disposable state. Never uses production state,
never pings, never retries an uncertain request, and edits only messages from this run.
"""
from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import codeposter, maintenance  # noqa: E402
from gamexpress.candidate_news_runner import _checkout_is_current, _origin_is_authority  # noqa: E402
from gamexpress.cards import mark_test, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_settings  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.http import NTE_REVIEWED_VIDEO, NTE_REVIEWED_VIDEO_SHA256, Fetcher  # noqa: E402
from gamexpress.models import CodeHit  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import dedicated_routes_probe as probe  # noqa: E402
from tools import f4_automation_private as f4  # noqa: E402
from tools import new_games_private_delivery as schedule_test  # noqa: E402

BRANCH = "arena/98b5f4e1-game-express"
LOCK = "tools/dedicated_channel_rehearsal_lock.json"
NOTE = "🧪 DEDICATED CHANNEL TEST — synthetic data and times; not an announcement"


def require(value):
    if not value:
        raise ValueError("dedicated rehearsal safety check failed; inspect channels before any further test")


def git(*args):
    result = subprocess.run(["git", *args], cwd=ROOT, stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=60, check=False)
    require(result.returncode == 0)
    return result.stdout


def claim(run_id):
    require(run_id.isdecimal() and _checkout_is_current(ROOT, BRANCH) and not git("status", "--porcelain"))
    path = ROOT / LOCK
    require(not path.is_symlink() and json.loads(path.read_text()) == {"status": "fresh"})
    path.write_text(json.dumps({"status": "claimed", "run": run_id}) + "\n")
    git("add", "--", LOCK)
    require(git("diff", "--cached", "--name-only", "-z") == LOCK.encode() + b"\0")
    git("-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit", "-m", "test: claim dedicated channel rehearsal")
    git("push", "origin", f"HEAD:refs/heads/{BRANCH}")
    require(_checkout_is_current(ROOT, BRANCH))


class Transport:
    """Bounded route allowlist, one request per operation, and same-run edits only."""
    def __init__(self, hooks, request):
        self.hooks, self.request, self.ids = hooks, request, {}
        self.posts = self.patches = 0
        self.held = False

    async def call(self, method, key, payload, mid=None):
        marked = mark_test(payload, NOTE)
        # Existing private rehearsal wrappers may have marked a card already.
        for container in marked.get("components") or []:
            for child in container.get("components") or []:
                if isinstance(child, dict) and child.get("type") == 10 and "PRIVATE TEST" in child.get("content", ""):
                    child["content"] = "-# " + NOTE
        marked["allowed_mentions"] = {"parse": []}
        if (self.held or key not in self.hooks or method not in ("POST", "PATCH") or validate_payload(marked)
                or NOTE not in json.dumps(marked, ensure_ascii=False)
                or (method == "POST" and self.posts >= 16)
                or (method == "PATCH" and (self.patches >= 6 or self.ids.get(mid) != key))):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        try:
            result = await self.request(method, self.hooks[key], marked, mid)
        except Exception:  # noqa: BLE001 — exceptions may contain credentials; uncertainty stops all sends
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or (method == "POST" and
                (not result.message_id or not result.message_id.isdecimal() or result.message_id in self.ids))):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        if method == "POST":
            self.ids[result.message_id] = key
            self.posts += 1
        else:
            self.patches += 1
        return result


class ScheduleBoundary:
    def __init__(self, transport):
        self.transport, self.sends, self.edits, self.ids = transport, [], [], {}
        self.held = False

    async def _call(self, method, route, payload, mid=None):
        if self.held or route not in schedule_test.ROUTES or (method == "PATCH" and self.ids.get(mid) != route):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        if method == "PATCH":
            key = self.transport.ids.get(mid)
        elif route == schedule_test.PRIMARY:
            key = "DISCORD_WEBHOOK_SCHEDULE"
        else:
            game = "NTE" if route == schedule_test.NTE else "ENDFIELD"
            content = json.dumps(payload, ensure_ascii=False)
            feature = "MAINTENANCE" if any(title in content for title in
                       ("Pre-Load Started", "Maintenance Started", "Servers Live")) else "SCHEDULE_MIRROR"
            key = f"DISCORD_WEBHOOK_{feature}_{game}"
        result = await self.transport.call(method, key, payload, mid)
        if not result.ok:
            self.held = True
        elif method == "POST":
            self.ids[result.message_id] = route
            self.sends.append((route, payload, result.message_id))
        else:
            self.edits.append((route, payload, mid))
        return result

    async def send(self, route, payload, **kwargs):
        return await self._call("POST", route, payload)

    async def edit(self, route, mid, payload):
        return await self._call("PATCH", route, payload, mid)


class CodesBoundary:
    def __init__(self, transport):
        self.transport = transport

    async def send(self, route, payload, **kwargs):
        key = {schedule_test.NTE: "DISCORD_WEBHOOK_CODES_NTE",
               schedule_test.ENDFIELD: "DISCORD_WEBHOOK_CODES_ENDFIELD"}.get(route, "")
        return await self.transport.call("POST", key, payload)

    async def edit(self, *args, **kwargs):
        self.transport.held = True
        return SendResult(False, 0, ambiguous=True)


class Sources:
    def __init__(self, table):
        self.table = table

    async def fetch(self, spec):
        return self.table.get(spec)


async def exercise_codes(transport):
    games = load_games()
    pairs = (("nte", "gachafeed:nte", "gachafeed", "nte_official", schedule_test.NTE),
             ("endfield", "ogc-case:endfield", "ogc", "endfield_official", schedule_test.ENDFIELD))
    active = [replace(games[key], codes={**games[key].codes, "ready": True, "seed_source": spec,
                                        "sources": [spec, f"official:{key}"]}) for key, spec, _, _, _ in pairs]
    settings = load_settings({"DISCORD_WEBHOOK_CODES_NTE": schedule_test.NTE,
                              "DISCORD_WEBHOOK_CODES_ENDFIELD": schedule_test.ENDFIELD})
    require(not settings.codes_mark_expired)
    now = 1_800_000_000
    table = {spec: [CodeHit("Baseline1", source)] for _, spec, source, _, _ in pairs}
    with tempfile.TemporaryDirectory(prefix="dedicated-code-test-") as tmp:
        path = Path(tmp) / "state.json"
        async def step(clock):
            ctx = Ctx(settings=settings, games=[], code_games=active, state=State.load(path), fetcher=None,
                      webhook=CodesBoundary(transport), x=None, code_sources=Sources(table), overrides={}, now=clock)
            await codeposter.run(ctx)
            require(not ctx.errors and not transport.held)
            ctx.state.save()
            return ctx
        await step(now)
        for key, _, _, official, _ in pairs:
            table[f"official:{key}"] = [CodeHit("Synthetic" + key.upper() + "123", official, verified=True,
                                                 expires_at=now + 3600)]
        before = transport.posts
        ctx = await step(now + 1)
        require(transport.posts == before + 2)
        ctx = await step(now + 3601)
        require(transport.posts == before + 2 and not transport.held)
        for key, _, _, _, _ in pairs:
            require("expired_at" not in ctx.state.code_records(key)["Synthetic" + key.upper() + "123"])
        print("::notice title=Dedicated code test::two synthetic posts; default-off expiry caused no edit or replay")


async def exercise(transport, fetcher):
    schedule_boundary = ScheduleBoundary(transport)
    await schedule_test.exercise(schedule_boundary, report=False)
    require(transport.posts == 9 and transport.patches == 6 and not transport.held)
    await exercise_codes(transport)
    async def request_f4(payload):
        route = f4.EXPECTED[boundary.attempts - 1][0]
        key = "DISCORD_WEBHOOK_MAINTENANCE_NTE" if route == f4.NTE_ROUTE else "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD"
        return await transport.call("POST", key, payload)
    boundary = f4.PrivateBoundary(request_f4)
    await f4.exercise(boundary, fetcher, report=False)
    require(transport.posts == 14 and transport.patches == 6 and not transport.held)

    # Exercise the newly inferred mid-update path with verified clips and synthetic clock/state.
    games = load_games()
    start, first = 1_800_000_000, 1_801_728_000
    pairs = (("nte", "1.6", NTE_REVIEWED_VIDEO, NTE_REVIEWED_VIDEO_SHA256),
             ("endfield", "name:Sanctuary of Ink", f4.END2, ""))
    with tempfile.TemporaryDirectory(prefix="dedicated-background-test-") as tmp:
        ctx = Ctx(settings=load_settings({}), games=[], state=State.load(Path(tmp) / "state.json"),
                  fetcher=fetcher, webhook=CodesBoundary(transport), x=None, code_sources=None, overrides={}, now=first)
        class BackgroundBoundary:
            async def send(self, route, payload, **kwargs):
                return await transport.call("POST", route, payload)
        ctx.webhook = BackgroundBoundary()
        for game, ver, video, digest in pairs:
            rec = ctx.state.maintenance_record(game)
            rec.update(seeded_at=start - 100, versions={ver: {"maintenance": {"status": "posted"}}},
                       **{f"{game}_background": {"video": video, "sha256": digest,
                                                  "first_seen": first, "previous_seen": first - 3600}})
            plans = {ver: {"maint_start_ts": start, "maint_provenance": "official"}}
            hook = f"DISCORD_WEBHOOK_MAINTENANCE_{game.upper()}"
            await maintenance._send_observed_background(ctx, games[game], rec, plans, hook,
                                                        ephemeral=False, verified_cache={})
            await maintenance._send_observed_background(ctx, games[game], rec, plans, hook,
                                                        ephemeral=False, verified_cache={})
        require(transport.posts == 16 and transport.patches == 6 and not transport.held)
    print("::notice title=Dedicated rehearsal::16 synthetic posts, 6 edits; replay sends none; "
          "separate disposable state; inspect channels for display/playback")


async def main():
    require(os.environ.get("GITHUB_REPOSITORY") == "uesu/Game-Express" and os.environ.get("GITHUB_REF_NAME") == BRANCH
            and os.environ.get("GITHUB_RUN_ATTEMPT") == "1" and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and _origin_is_authority(ROOT, "uesu/Game-Express"))
    require(await probe.run() == 0)
    hooks = {name: os.environ.get(name, "").strip() for name in probe.NAMES if name != "FEATURE3_TEST_WEBHOOK"}
    require(all(probe.WEBHOOK.fullmatch(value) for value in hooks.values()))
    async with aiohttp.ClientSession(trust_env=False) as session:
        fetcher = Fetcher(session)
        for url in (NTE_REVIEWED_VIDEO, f4.END1, f4.END2):
            require(await maintenance._verify_launch_video(fetcher, url, 1_800_000_000, cache={}))
        claim(os.environ.get("GITHUB_RUN_ID", ""))
        async def request(method, hook, payload, mid):
            await asyncio.sleep(1.25)
            url = hook + (f"/messages/{mid}" if mid else "")
            params = {"with_components": "true", **({"wait": "true"} if method == "POST" else {})}
            async with session.request(method, url, params=params, json=payload, allow_redirects=False,
                                       timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status not in (200, 204):
                    return SendResult(False, response.status, ambiguous=True)
                data = await response.json(content_type=None) if response.status == 200 else {}
                return SendResult(True, response.status, message_id=str(data.get("id") or "") if isinstance(data, dict) else None)
        await exercise(Transport(hooks, request), fetcher)


async def self_test():
    count = 0
    async def request(method, hook, payload, mid):
        nonlocal count
        require(payload["allowed_mentions"] == {"parse": []} and NOTE in json.dumps(payload, ensure_ascii=False))
        require(hook in probe.NAMES and not validate_payload(payload))
        if method == "POST":
            count += 1
            return SendResult(True, 200, message_id=str(count))
        return SendResult(True, 200, message_id=mid)
    hooks = {name: name for name in probe.NAMES if name != "FEATURE3_TEST_WEBHOOK"}
    await exercise(Transport(hooks, request), f4.FixtureFetcher())
    require(count == 16)
    t = Transport(hooks, request)
    assert not (await t.call("PATCH", "DISCORD_WEBHOOK_SCHEDULE", {}, "1")).ok and t.held
    calls = []
    async def uncertain(*args):
        calls.append(1)
        return SendResult(False, 500, ambiguous=True)
    t = Transport(hooks, uncertain)
    payload = {"flags": 32768, "components": [{"type": 17, "components": [{"type": 10, "content": "sample"}]}]}
    assert not (await t.call("POST", "DISCORD_WEBHOOK_SCHEDULE", payload)).ok
    assert not (await t.call("POST", "DISCORD_WEBHOOK_SCHEDULE", payload)).ok and calls == [1]
    t = Transport(hooks, request)
    t.posts = 16
    assert not (await t.call("POST", "DISCORD_WEBHOOK_SCHEDULE", payload)).ok and t.held
    print("PASS dedicated-channel offline safety checks")


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--self-test"]:
            asyncio.run(self_test())
        elif sys.argv[1:]:
            sys.exit(2)
        else:
            asyncio.run(main())
    except Exception:  # noqa: BLE001 — no exception may expose credential-bearing URLs
        print("::error title=Dedicated rehearsal held::Inspect the run and channels; never blindly retry")
        sys.exit(1)
