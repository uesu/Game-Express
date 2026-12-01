# Actions trust, claims and delivery

## Scope and authorization

This is the separate workflow-architecture change requested in
[PR #183's owner handoff](https://github.com/uesu/Game-Express/pull/183#issuecomment-7302983159).
It does **not** merge/deploy #183, reset a claimed lock, run the original full
ZZZ/AKE/NTE test, change schedules, or authorize additional Discord posts.
Verification here uses fake transport only. Passing tests are not a zero-bug warranty.

## Root causes and policy limits

Observed on 2026-12-01:

* A claim commit `040db6e44566ae5ab3dff0a8f74f16891a841f0b` moved #183's head.
  [46590197282](https://github.com/uesu/Game-Express/actions/runs/46590197282)
  was a `pull_request` run with actor `github-actions[bot]`, later approved/run
  (`triggering_actor: uesu`). #183 itself was authored by **uesu**, not the bot.
* The late old run entered a PR-number-only concurrency group and cancelled
  newer-head [46590279344](https://github.com/uesu/Game-Express/actions/runs/46590279344).
  GitHub approval and workflow concurrency are two distinct mechanisms.
* #183's `af5c346` fixes the latter. This PR copies its manual-CI trigger and
  head-SHA concurrency hunk verbatim, without incorporating the feature PR.
* Actions permissions, workflow-permissions and branch-protection API reads
  returned **403**. The exact effective repository/organization approval policy
  is therefore **unverified**, not assumed disabled or removable.

The [June 11 GitHub changelog](https://github.blog/changelog/2026-06-11-bot-created-pull-requests-can-run-workflows-if-approved/)
says PRs **created** by `github-actions[bot]` can run workflows with approval by
someone with write access. That is not an exact match for this human-authored PR:
its affected synchronize runs were **triggered** by bot pushes. The observed hold
is real, but the announcement alone does not establish which policy caused it.
It does not promise YAML can exempt bot synchronize events. The redesign avoids
creating those events; it does not approve them, spoof an actor, or bypass checks.

### Exact owner/admin escalation when a hold remains

1. Open the held run, inspect its event, actor, triggering actor and head SHA;
   compare to the PR's **current** head. A manual dispatch neither approves this
   run nor substitutes for its required `pull_request` checks.
2. A maintainer with **write** access reviews the exact changes and uses
   **Approve and run** on the legitimate held run. Do not automatically approve
   untrusted code or run it through `pull_request_target`.
3. A repo administrator opens **Settings → Actions → General** and inspects
   Actions permissions, fork/first-time contributor approval settings (if shown),
   workflow permissions, and any displayed inherited organization restrictions.
   An organization owner inspects **Organization Settings → Actions → General**
   for the effective enforced restriction. If the UI has no exemption for the
   observed bot event, keep the approval requirement: no YAML fix can grant one.
   Do **not** lower security merely to remove a prompt.
4. To independently inspect settings with an appropriately authorized admin
   account, read `repos/uesu/Game-Express/actions/permissions`,
   `.../actions/permissions/workflow`, main's protection and repository rulesets.
   This session's integration cannot read them; no credentials should be shared
   in chat. Existing held #183 runs are not retroactively approved by this change.
5. Protect `rehearsal-claims` against deletion and force-push via a branch ruleset
   (**Settings → Rules → Rulesets → New branch ruleset**, target that exact branch;
   restrict deletion and block force pushes). Retain the intended Actions writer
   for ordinary fast-forward claims. Review bypass actors. Do not require a PR
   for each claim, which would reintroduce approval churn. This is defense in
   depth: the implementation itself never force-pushes, deletes or resets.

## Before/after path and trust map

| Entry point / writer | Prior risk | New boundary |
|---|---|---|
| `ci.yml`: `pull_request`, push to main; now also manual | PR-only concurrency lets an approved stale head cancel the current one | Same required `test` job, no secrets/writes; group includes PR head SHA (or `github.sha`). Different heads cannot cancel one another. Duplicate runs for one head may still cancel. |
| `source_research_probe.yml`: manual | Public discovery shared a file with webhook and write jobs; easy to mix capabilities | Public/read-only scopes only, `contents: read`, no `secrets.*`. `candidate-pipeline` remains here; its offline YAML checks still install PyYAML. |
| `private_delivery.yml`: manual | Secret sends interleaved with discovery | Default `claims-rehearsal` has **no Discord secrets**, only write access for the claims branch. Private send jobs require the source repo, **reviewed main**, manual first attempt and existing dedicated private webhook validation. No PR-triggered privileged job. |
| Old `shared-git-probe` / `shared-webhook-probe` | Claim pushes directly onto #183's head | Permanently **retired**, `false` job guards, removed from choices. Original branch guard, implementation, lock and audit evidence retained; never rerun or reset. |
| Branch-bound historic/correction/animation journal jobs | Narrowly authorized to #183's branch; issue-comment journals do not move code heads | Removed from active YAML/choices; original scripts and their restrictions retained in git. No silent broadening of old branch-bound authorization to main. Original #183 testing remains in its own unmerged session. See migration below. |
| Branch-agnostic private card jobs | Some had only a scope condition | Reviewed-main guard; fixed command profiles via `rehearsal_claims.py execute`, independent durable one-shot keys; existing tools still validate private routes and do not retry uncertain sends. |
| `candidate_private_pipeline_test.py` | Uses a separate `private-test` ledger branch, not code head | Existing isolation retained; parent claim token is not passed to the child command. No new write credential for the old ledger path. A failure is held, never retried automatically. |
| `candidate_private_backfill.py` and correction tools | Guarded PR/issue comment journals (issue 174), possible approval confusion | Not PR-check events; archived YAML retains restrictions. Journal/token/route guards are not weakened. |
| `monitor.yml`: manual, externally scheduled | Live state persistence follows the dispatched ref; PR-ref live runs could move PR heads | Reject non-main **before** shared-ledger begin or posting. Keep one external scheduler, no native cron, no live cancellation. Test/dry-run behavior unchanged. Protocol digest updated together. |
| `candidate_news_recovery.yml` / `candidate_news_catchup.yml`: manual | Ledger commits may follow an explicitly configured authority ref | Jobs require main; existing authority, operator confirmation, route and no-retry guards remain. Concurrency still matches monitor. |
| `sync_prod.yml`: push-main or manual | Manual branch selection could deploy unmerged code | Source-main-only job; existing validation, protected state, sync allowlist and no-cancellation semantics retained. |
| `python_version_bump.yml`: scheduled/manual + `BUMP_PAT` | Intentional bot-authored update PRs can require approval | Still attended. This is code mutation, not rehearsal storage; required PR checks and security holds remain. New dispatch workflow pins join the bump allowlist. |
| Dependabot package update PRs | Conditional existing package-only automerge | Unchanged; workflow/Python updates still attended. No broad auto-approval added. |

No `pull_request_target` is introduced. Public research, manual CI and fake
transport need no delivery secret. A human code push legitimately creates new
required checks; **even `[skip ci]` on a PR-head claim is wrong**, since it moves
the head and may leave required checks pending forever. `[skip ci]` is used only
on the independent claims branch as defense in depth, not to suppress PR checks.
No push trigger watches `rehearsal-claims`, and it has no associated PR.

## Claim store protocol

Implementation: `.github/scripts/rehearsal_claims.py` (also synced to production so
its storage tests run there without depending on excluded `tools/`). Records live
at `rehearsal-claims:claims/<key>.json`, with owner run id, source ref/SHA, a unique
nonce and timestamped transition history. Each transition is a separate git commit.
Never put webhook URLs, tokens, source bodies or raw exceptions in notes/records.

1. Read a fresh branch snapshot. Only `ls-remote --exit-code` **2** means absent;
   network/auth errors and corrupt/unknown records fail closed.
2. Check the key is absent; publish a single new commit with a normal
   fast-forward-only push. Initial creation uses an orphan history, not the code
   tree. There is no force/reset/delete operation.
3. On a losing or ambiguous push, re-read the branch. Never reuse a stale tree.
   Distinct-key contention preserves the winner's records. Same-key contenders
   get exactly one fresh winner. Random nonces prevent identical same-run commits
   from accidentally giving two writers a successful identical-object push.
4. Only **`fresh: true` / `may_send: true`** authorizes a single transport call.
   Existing same-run `claimed` or `sent` is an informational replay, **never** a
   resumable send. Another run is refused. A job rerun has the same run id and
   must not create a new opportunity to send.
5. Transport must explicitly return `True` after confirmed acceptance (the fixed
   command adapter checks its subprocess exit status). `None`, `False`, partial
   results, exceptions or ambiguous responses → `held`, never success. Confirmed
   completion → `sent`. Both are terminal and cannot be changed, reset or released.
   Death after claiming, after acceptance, or before terminal persistence leaves
   `claimed`, which blocks *every* future transport just as a hold does.
6. `deliver_once` never retries transport; claim retries are only pre-send git
   contention. Failure to publish `held`/`sent` still leaves the durable original
   claim blocking delivery. There is no exactly-once network transaction claim:
   availability is sacrificed when outcome is uncertain.

Private command profiles have fixed `private-<profile>-v1` keys and fixed script
paths, not arbitrary dispatch-provided shell commands. These are one-shot tests,
not a batch-unlocking mechanism. For a new authorized experiment, review a distinct
scope/key and independent content; do not rename a held key to resend its content.
Existing historical script locks/journals remain authoritative as well. The
wrapper does not erase or import over them, grant the child a git claim token,
or replace dedicated-channel route verification.

Read/audit examples (no writes):

```sh
python .github/scripts/rehearsal_claims.py show rehearsal-RUN_ID-one
python .github/scripts/rehearsal_claims.py audit rehearsal-RUN_ID-one
```

## Safe rehearsal and evidence

```sh
python tests/test_rehearsal_claims.py
python .github/scripts/rehearsal_claims.py rehearse
```

The offline suite uses real git subprocesses and local bare remotes. It verifies
consecutive fake deliveries, audit commits, same-run replay, simultaneous same-key,
same-run and distinct-key writers, no code-head movement, interrupted delivery,
lost claim acknowledgements, failed terminal persistence, corrupt records and
unreadable storage. A request accepted with its response lost is held without retry.
The CI concurrency test resolves different head groups in stale-first/new-first
orders; this is a deterministic configuration test, not a fabricated live approval.

After merge/registration on main, dispatch **Private rehearsal and delivery →
claims-rehearsal** twice (each dispatch gets distinct run-namespaced keys). It runs
the offline fake-transport suite and real-branch consecutive claims, replay and
parallel contention. It has no Discord credential or HTTP transport. No expected
failure is hidden using `continue-on-error`: contenders' expected losing outcomes
are explicitly asserted inside a passing test job.

Review real run status, actor, exact SHA and approvals; a dispatch's HTTP 204 is
not completion. Live run links and final-head check evidence belong in the
separate PR thread. Historical holds/cancellation are linked above; do not induce
an untrusted bot PR or relax settings to manufacture a new hold. Independent
cross-head CI runs can establish group isolation, but cannot prove GitHub will
never mandate approval for another actor/event.

## Migration, #183 coordination, rollback and production

* Merge **only this architecture PR**, after its current-head checks pass. Do not
  merge/deploy #183. Its `workflow_dispatch`/SHA-concurrency CI changes are identical.
  Its new test entries and new workflow jobs are not part of this deployment.
* Rebase #183 onto the architecture merge in its original session. Move its new
  secret/write jobs from `source_research_probe.yml` to `private_delivery.yml`;
  leave public discovery in the former. Route *new* pre-send claim commits through
  this module with explicit reviewed experiment keys. Do not bring back a push to
  its code head. Preserve all original claimed locks, comment journals, scope
  confirmations, dedicated-channel/media checks, one-request and replay tests.
* Branch-bound historic tools deliberately remain absent from the merged workflow.
  After the feature receives review, explicitly migrate both their Python branch
  guards and YAML guards to reviewed main, keep their existing journal identity,
  and verify no PR-head push exists. Do not just remove a guard. The original full
  content/media rehearsal is still outstanding and is not certified here.
* Production sync remains the existing runtime-only allowlist: `gamexpress/`,
  `tests/`, `.github/scripts/`, approved config and production workflows. Neither
  research/private workflow nor `tools/` or docs is added to production. Both
  state files/inventories stay protected. Verify the sync's actual diff and
  workflow-copy result, not merely a green source CI job. A workflow-scope fallback
  warning is **not** full sync success; an admin must repair the sync token's
  Workflows write permission rather than deploying incompatible code/digest pairs.
* After sync, verify prod CI and a real scheduled main monitor starts/completes;
  inspect annotations and state-persistence outcome. Do not dispatch extra real
  test cards or reset state to manufacture evidence. Normal no-new-post runs are
  valid execution evidence, not proof every upstream source is healthy.
* Rollback through an attended revert PR with required checks and normal sync.
  Keep `rehearsal-claims` and all historical locks/journals permanently. Do not
  restore code-head claim jobs, drop the SHA concurrency fix, force-push state,
  or re-enable old sends. If reverting a monitor edit, recompute the matching
  shared-monitor protocol digest and validate both runtime and workflow together.
  Stop affected private dispatches while investigating; leave the sole production
  scheduler and protected live state unchanged unless separately authorized.


## Temporary fresh-workflow experiment (owner authorized)

`workflow_execution_probe.yml` is a new, manual-only diagnostic synced to the
production repository. It does **not** replace/delete/rename `monitor.yml`, change
cron-job.org, run application code, post to Discord, or read/write live state.
It uses the monitor's three pinned bootstrap actions, exact dispatched checkout
SHA, read-only contents permission, no persisted checkout credential, and no
secrets or repository-variable import. Bootstrap actions access their normal
GitHub/package download services; the report itself has no network transport.

Procedure: merge a checked baseline, verify its production workflow blob, dispatch
it once and inspect **attempt 1**, not just final green status. Stop on a hold or
failure without approving/rerunning. If baseline succeeds, merge a small reviewed
change to the probe revision marker, verify sync, then test the first dispatch on
that updated revision. Keep both run IDs, actors, SHA, workflow identity and exact
update diff in the experiment PR threads. Normal production monitor runs continue
unchanged; do not manufacture extra real posting runs for this experiment.

This is a **read-only diagnostic**, not an exact copy of the secret-bearing
contents-write monitor. Passing would demonstrate that a new workflow can execute
and survive the tested update without intervention; it would **not** prove the old
workflow identity is broken or that replacing the monitor fixes its approval
requirement. No automatic monitor migration follows a passing probe.

Cleanup: remove the diagnostic file, its entry from `sync_prod.py`'s workflow
allowlist, the corresponding bump/pin entries, and its two focused regression
tests in a reviewed PR. The current sync implementation does not delete a workflow
merely because it leaves the allowlist: removal from production requires an
explicitly reviewed deletion; do not broaden deletion rules. While retained, this
manual-only file has no scheduled/automatic trigger. Never delete monitor history,
claims, schedules or state as a diagnostic reset.
