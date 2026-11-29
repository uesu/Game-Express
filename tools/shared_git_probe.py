"""One-shot authenticated Git rehearsal using synthetic fixtures and simulated sends.

This probe writes ONLY its two files under tools/. It never touches either live
state file or calls Discord. Its claim is permanent; never reset or repeat it.
An interrupted or ambiguous Git result requires inspection, not a retry.
"""
from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from gamexpress import candidate_news_delivery as delivery  # noqa: E402
from gamexpress.candidate_news_checkpoint import (  # noqa: E402
    ExperimentalSharedGitLedger,
    ExperimentalSharedMigration,
    ExperimentalSharedPublisher,
    ExperimentalSharedRollback,
    expand_completed,
)
from gamexpress.candidate_news_runner import _checkout_is_current, _origin_is_authority  # noqa: E402
from gamexpress.cards import news_payloads  # noqa: E402
from gamexpress.config import Game  # noqa: E402
from gamexpress.discord import SendResult  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.state import State  # noqa: E402

BRANCH = "arena/98b5f4e1-game-express"
MAIN = "tools/shared_git_probe_state.json"
LEDGER = "tools/shared_git_probe_ledger.json"
SEED = "tools/shared_git_probe_not_used.json"
ROUTES = {"nte": "a" * 16, "endfield": "b" * 16, "silverpalace": "c" * 16}
ARTICLE = "999999999"


class ProbeMigration(ExperimentalSharedMigration):
    LEDGER, OLD_LEDGER = MAIN, LEDGER


class ProbeLedger(ExperimentalSharedGitLedger):
    LEDGER, OLD_LEDGER = MAIN, LEDGER


class ProbePublisher(ExperimentalSharedPublisher):
    LEDGER, OLD_LEDGER, SEED = MAIN, LEDGER, SEED


class ProbeRollback(ExperimentalSharedRollback):
    LEDGER, OLD_LEDGER = MAIN, LEDGER


def git(root, *args):
    result = subprocess.run(["git", *args], cwd=root, stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=60, check=False)
    if result.returncode:
        raise ValueError("probe Git operation failed; inspect before retry")
    return result.stdout


def fixtures():
    records = {source: {"version": 1, "source": source, "route": route,
                        "pending": [], "posted": {}, "partial": None}
               for source, route in ROUTES.items()}
    records["silverpalace"]["posted"] = {
        str(i): {"messages": [str(100000 + i)], "signature": f"{i:064x}"} for i in range(1, 251)}
    return {"schema": 1, "candidate_news": records}


async def exercise(root, branch, run_id):
    """Exercise shared Git migration, checkpoints, publishing and rollback without I/O to Discord."""
    root = Path(root)
    if not run_id.isdecimal() or not _checkout_is_current(root, branch) or git(root, "status", "--porcelain"):
        raise ValueError("probe checkout unavailable or dirty")
    if (json.loads((root / MAIN).read_text()) != {"schema": 1, "probe": {"status": "fresh"}}
            or json.loads((root / LEDGER).read_text()) != {"schema": 1, "candidate_news": {}}):
        raise ValueError("probe already claimed or fixture changed")
    ledger = fixtures()
    (root / MAIN).write_text(json.dumps({"schema": 1, "probe": {"status": "claimed", "run": run_id}}) + "\n")
    (root / LEDGER).write_text(json.dumps(ledger, sort_keys=True) + "\n")
    git(root, "add", "--", MAIN, LEDGER)
    if set(git(root, "diff", "--cached", "--name-only").decode().splitlines()) != {MAIN, LEDGER}:
        raise ValueError("unexpected staged paths")
    git(root, "-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit", "-m", "test: claim shared Git rehearsal [skip ci]")
    git(root, "push", "origin", f"HEAD:refs/heads/{branch}")
    if not _checkout_is_current(root, branch):
        raise ValueError("claim not confirmed")
    head = git(root, "rev-parse", "HEAD").decode().strip()
    if not await ProbeMigration(root, branch).migrate(ROUTES, expected_head=head, writers_paused=True):
        raise ValueError("migration not confirmed")
    git(root, "pull", "--ff-only", "origin", branch)
    packed = json.loads((root / MAIN).read_text())["candidate_news"]["silverpalace"]
    if packed.get("version") != 2 or expand_completed(packed, "silverpalace", ROUTES["silverpalace"]) != ledger["candidate_news"]["silverpalace"]:
        raise ValueError("archive mismatch")
    writer, stale = ProbeLedger(root, branch), ProbeLedger(root, branch)
    if not await writer.open() or not await stale.open():
        raise ValueError("probe checkpoint unavailable")
    try:
        route = ROUTES["silverpalace"]
        prior = writer.data["candidate_news"]["silverpalace"]
        rows = [{"id": "1", "title": "Previously delivered", "date": "2025-01-01"},
                {"id": ARTICLE, "title": "Synthetic shared-state rehearsal", "date": "2025-01-01"}]
        record = delivery.ingest("silverpalace", route, prior, rows)
        if [r["id"] for r in record["pending"]] != [ARTICLE]:
            raise ValueError("probe deduplication failed")
        state = State.load(root / MAIN)
        state.data["probe"]["ordinary_update"] = "preserved"
        if not state.save():
            raise ValueError("probe ordinary update not saved")
        game = Game(key="silverpalace", name="Silver Palace", short="Silver", enabled=False, color=0)
        item = Item(source="silverpalace", game="silverpalace", id=ARTICLE,
                    title="Synthetic shared-state rehearsal", url="https://example.invalid/test", text="", published_ts=0,
                    article_blocks=[{"kind": "text", "text": "Synthetic fixture; no Discord call."}])
        pages = news_payloads(game, item)
        if len(pages) != 1:
            raise ValueError("unexpected fixture shape")
        sent = []

        async def checkpoint(snapshot):
            return await writer.checkpoint("silverpalace", snapshot)

        async def render(_row):
            return pages

        async def simulated_send(_payload):
            if sent or not writer.data["candidate_news"]["silverpalace"]["partial"]["inflight"]:
                raise ValueError("probe simulated send not fenced")
            sent.append(True)
            return SendResult(True, 200, message_id="123456789")

        result = await delivery.deliver_oldest(record, "silverpalace", route, as_of=1795927400,
                                               checkpoint=checkpoint, render=render, send=simulated_send)
        if len(sent) != 1 or result["posted"][ARTICLE]["messages"] != ["123456789"]:
            raise ValueError("simulated delivery mismatch")
        if await stale.checkpoint("silverpalace", record) or not stale.poisoned:
            raise ValueError("stale checkpoint not held")
    finally:
        await writer.close()
        await stale.close()
    publisher = ProbePublisher(root, branch)
    if not await publisher.publish() or publisher.result != "pushed":
        raise ValueError("ordinary fixture publication not confirmed")
    # Discard only the disposable probe checkout's synthetic local fixture.
    git(root, "checkout", "--", MAIN)
    git(root, "pull", "--ff-only", "origin", branch)
    published = json.loads((root / MAIN).read_text())
    if published["probe"].get("ordinary_update") != "preserved":
        raise ValueError("ordinary fixture update missing")
    head = git(root, "rev-parse", "HEAD").decode().strip()
    if not await ProbeRollback(root, branch).rollback(ROUTES, expected_head=head, writers_paused=True):
        raise ValueError("rollback not confirmed")
    git(root, "pull", "--ff-only", "origin", branch)
    final = json.loads((root / LEDGER).read_text())["candidate_news"]["silverpalace"]
    if final != result or delivery.ingest("silverpalace", route, final, rows)["pending"]:
        raise ValueError("rollback or replay mismatch")
    print("Shared Git probe passed: archive, simulated one-send, stale hold, publisher, rollback, replay. "
          "No Discord or production state was contacted.", flush=True)


if __name__ == "__main__":
    try:
        if (os.environ.get("GITHUB_REPOSITORY") != "uesu/Game-Express"
                or os.environ.get("GITHUB_REF_NAME") != BRANCH or os.environ.get("GITHUB_RUN_ATTEMPT") != "1"
                or os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch"
                or not _origin_is_authority(ROOT, "uesu/Game-Express")):
            raise ValueError("incorrect probe context")
        asyncio.run(exercise(ROOT, BRANCH, os.environ.get("GITHUB_RUN_ID", "")))
    except Exception:  # noqa: BLE001 — never print credentials, raw Git errors or URLs
        raise SystemExit("Shared Git probe held. Inspect the development branch before any retry.") from None
