"""One-shot private webhook + shared ledger rehearsal, with synthetic content only.

The permanent claim is pushed to the development branch before any send. The
actual ledger and Discord message IDs exist only in a temporary local bare Git
repository, not the public development branch or production state. An ambiguous
outcome must be inspected in the private destination; do not reset or retry.
"""
from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from gamexpress import candidate_news_delivery as delivery  # noqa: E402
from gamexpress.candidate_news_checkpoint import (  # noqa: E402
    ExperimentalSharedGitLedger,
    ExperimentalSharedMigration,
    ExperimentalSharedRollback,
    expand_completed,
)
from gamexpress.candidate_news_runner import _checkout_is_current, _origin_is_authority  # noqa: E402
from gamexpress.cards import news_payloads  # noqa: E402
from gamexpress.config import Game, load_settings  # noqa: E402
from gamexpress.models import Item  # noqa: E402

BRANCH = "arena/98b5f4e1-game-express"
LOCK = "tools/shared_webhook_probe_lock.json"
SOURCE = "silverpalace"
ARTICLE = "999999999"


def git(root, *args):
    result = subprocess.run(["git", *args], cwd=root, stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=60, check=False)
    if result.returncode:
        raise ValueError("Git operation not confirmed")
    return result.stdout


def claim(root, run_id):
    """Persist the permanent one-shot claim on the sole development branch."""
    if not run_id.isdecimal() or not _checkout_is_current(root, BRANCH) or git(root, "status", "--porcelain"):
        raise ValueError("checkout unavailable or dirty")
    path = root / LOCK
    if path.is_symlink() or json.loads(path.read_text()) != {"status": "fresh"}:
        raise ValueError("test already claimed or lock invalid")
    path.write_text(json.dumps({"status": "claimed", "run": run_id}) + "\n")
    git(root, "add", "--", LOCK)
    if git(root, "diff", "--cached", "--name-only", "-z") != LOCK.encode() + b"\0":
        raise ValueError("unexpected staged paths")
    git(root, "-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit", "-m", "test: claim private shared rehearsal [skip ci]")
    git(root, "push", "origin", f"HEAD:refs/heads/{BRANCH}")
    if not _checkout_is_current(root, BRANCH):
        raise ValueError("claim not confirmed")


async def exercise(route, send):
    """Run actual shared checkpoints and rollback in an isolated local bare Git repo."""
    routes = {"nte": "a" * 16, "endfield": "b" * 16, SOURCE: route}
    if len(set(routes.values())) != 3:
        raise ValueError("fixture route collision")
    records = {s: {"version": 1, "source": s, "route": r, "pending": [], "posted": {}, "partial": None}
               for s, r in routes.items()}
    records[SOURCE]["posted"] = {str(i): {"messages": [str(100000 + i)], "signature": f"{i:064x}"}
                                 for i in range(1, 251)}
    with tempfile.TemporaryDirectory(prefix="private-shared-rehearsal-") as tmp:
        tmp = Path(tmp)
        root, remote = tmp / "checkout", tmp / "remote.git"
        root.mkdir()
        git(root, "init", "--bare", str(remote))
        git(root, "init", "-b", "test")
        git(root, "remote", "add", "origin", str(remote))
        (root / "state").mkdir()
        (root / "state/state.json").write_text('{"schema":1,"news":{"synthetic":"preserved"}}\n')
        (root / "state/candidate_news.json").write_text(json.dumps({"schema": 1, "candidate_news": records}))
        git(root, "add", "state")
        git(root, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "fixture")
        git(root, "push", "origin", "test")
        head = git(root, "rev-parse", "HEAD").decode().strip()
        if not await ExperimentalSharedMigration(root, "test").migrate(routes, expected_head=head, writers_paused=True):
            raise ValueError("local migration not confirmed")
        git(root, "pull", "--ff-only", "origin", "test")
        packed = json.loads((root / "state/state.json").read_text())["candidate_news"][SOURCE]
        if packed.get("version") != 2 or expand_completed(packed, SOURCE, route) != records[SOURCE]:
            raise ValueError("local archive mismatch")
        writer = ExperimentalSharedGitLedger(root, "test")
        if not await writer.open():
            raise ValueError("local shared ledger unavailable")
        try:
            rows = [{"id": "1", "title": "Prior fixture", "date": "2025-01-01"},
                    {"id": ARTICLE, "title": "Private shared-state test", "date": "2025-01-01"}]
            record = delivery.ingest(SOURCE, route, writer.data["candidate_news"][SOURCE], rows)
            if [r["id"] for r in record["pending"]] != [ARTICLE]:
                raise ValueError("local deduplication failed")
            game = Game(key=SOURCE, name="Private test", short="Test", enabled=False, color=0)
            item = Item(source=SOURCE, game=SOURCE, id=ARTICLE, title="🧪 Private shared-state rehearsal",
                        url="https://example.invalid/shared-state-test", text="", published_ts=0,
                        article_blocks=[{"kind": "text", "text": "Synthetic test only. No production news or state."}])
            pages = news_payloads(game, item)
            if len(pages) != 1:
                raise ValueError("unexpected fixture shape")
            calls = []
            async def checkpoint(snapshot):
                return await writer.checkpoint(SOURCE, snapshot)
            async def render(_row):
                return pages
            async def send_once(page):
                if calls or not writer.data["candidate_news"][SOURCE]["partial"]["inflight"]:
                    raise ValueError("private send not fenced")
                calls.append(True)
                return await send(page)
            result = await delivery.deliver_oldest(record, SOURCE, route, as_of=1795927400,
                                                   checkpoint=checkpoint, render=render, send=send_once)
            if len(calls) != 1 or len(result["posted"][ARTICLE]["messages"]) != 1:
                raise ValueError("private delivery not confirmed")
            if delivery.ingest(SOURCE, route, result, rows)["pending"]:
                raise ValueError("local replay failed")
        finally:
            await writer.close()
        git(root, "pull", "--ff-only", "origin", "test")
        head = git(root, "rev-parse", "HEAD").decode().strip()
        if not await ExperimentalSharedRollback(root, "test").rollback(routes, expected_head=head, writers_paused=True):
            raise ValueError("local rollback not confirmed")
        git(root, "pull", "--ff-only", "origin", "test")
        state = json.loads((root / "state/state.json").read_text())
        final = json.loads((root / "state/candidate_news.json").read_text())["candidate_news"][SOURCE]
        if state.get("news") != {"synthetic": "preserved"} or final != result:
            raise ValueError("local rollback mismatch")
        if delivery.ingest(SOURCE, route, final, rows)["pending"]:
            raise ValueError("local restart replay failed")


async def main():
    if (os.environ.get("GITHUB_REPOSITORY") != "uesu/Game-Express"
            or os.environ.get("GITHUB_REF_NAME") != BRANCH or os.environ.get("GITHUB_RUN_ATTEMPT") != "1"
            or os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch"
            or not _origin_is_authority(ROOT, "uesu/Game-Express")):
        raise ValueError("incorrect context")
    hook = os.environ.get("FEATURE3_TEST_WEBHOOK", "")
    settings = load_settings({"DISCORD_WEBHOOK_NEWS_SILVERPALACE": hook})
    target = delivery.destination(settings, SOURCE)
    if target is None:
        raise ValueError("private test webhook unavailable")
    claim(ROOT, os.environ.get("GITHUB_RUN_ID", ""))
    import aiohttp
    async with aiohttp.ClientSession(trust_env=False) as session:
        async def send(page):
            return await delivery.send_candidate_once(session, settings, SOURCE, page)
        await exercise(target[1], send)
    print("Private shared rehearsal confirmed one private test message and local checkpoint/rollback/replay. "
          "No production state was used.", flush=True)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception:  # noqa: BLE001 — never print credentials, raw Git errors or webhook URLs
        raise SystemExit("Private rehearsal held. Inspect the development claim and private channel; never retry blindly.") from None
