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


## Fresh monitor identity: attended replacement (owner authorized)

The temporary `workflow_execution_probe.yml` baseline passed on attempt 1 in
source run **46607744703** and production run **46608559634**, at production
commit `9f70d6072ad014d8be470bb7ac7f571e110532fd`. The planned marker-update trial
was **not performed**: the owner instead requested a full monitor replacement
and diagnostic removal. A successful secret-free probe is not evidence that the
secret-bearing live monitor will be exempt from approval.

`game_express.yml` is the complete monitor, not the diagnostic: all inputs,
defaults, actions, secret/variable bindings, processing commands, main guard,
shared-run hold, persistence and recovery artifact steps match `monitor.yml`.
Both copies also update the recovery uploader to SHA-pinned `actions/upload-artifact`
**v7.0.2**, whose action metadata uses **node24**, and distinguish failed preflight
from attempted persistence in the summary (with actual shell-execution tests).
The exact committed-monitor protocol digest is updated for that summary change.
Between the two copies, only display name and the documented dispatch path differ. Both share the
same repository/ref concurrency group with cancellation disabled, and neither
has a native schedule. Keep one external scheduler, never create a second job.
An exact parsed-workflow parity test prevents accidental behavior drift while
both endpoints exist.

The reviewed sync retires **only** the explicitly named diagnostic, including its
production copy; omission from the workflow allowlist still does not delete
arbitrary workflows. Retirement and installation both require workflow scope.
It preserves the old monitor endpoint, unrelated production workflows and all
protected state. This is preparation, not a completed scheduler cutover.

### Required cutover order

1. Pause the existing cron-job.org job and confirm all live/recovery/catch-up
   writers are idle. Do not infer this from the absence of a current Actions job.
2. Reconcile production hold **46607544026:1** first. Run **46607544026** delivered
   ZZZ article **47620030** (confirmed by the owner) then failed execution and
   persistence during a sync overlap. The overlap is observed, not yet a complete
   root-cause finding. Run **46609054817** subsequently stopped at storage preflight,
   before `LIVE` or persistence; it is a safety stop, not a new failed send or a
   PR #183 dependency. The summary's generic “persistence not confirmed” does not
   mean that later run attempted a state write.
3. The owner uploaded artifact **15465863154**, `shared-state-held-46607544026-1`,
   into production `shared state held/`, and original logs into
   `Game-Express Monitor #7991 error.text`. Evidence inspected at production head
   `4af60e08eed258c8c3c0213cc731068649d5ed00`: snapshot base
   `d6ff0a1d032c2e8c22871067961bcac0a8fdf230`, `refs/heads/main`.
   Current remote state is logically identical to that base (including the hold).
   The held snapshot changes **only** `news.zzz`: confirmed record for article
   `47620030`, message `1577240556524929166`, cursor advance and three recheck
   updates. Candidate records/seeds are unchanged; no candidate partial is in
   flight. Original log confirms the single ordinary delivery and later stale
   candidate-ledger check. Production code sync advanced the branch mid-run;
   the publisher rejects non-ledger remote changes by design. Do not weaken that
   invariant to make an old snapshot push succeed.

   The owner confirmed cron paused, with an inactive screenshot; no active Actions
   runs were present during review. Attempted compare-and-swap ordinary-state
   reconciliation was denied **403 Resource not accessible by integration** before
   creating a commit. Verified state blob remained
   `8ace3f914a2d41a6c57d1ed8b66c277750af17bb` and production head remained unchanged.
   The owner then committed the reviewed ordinary-state correction in
   **284b9f4e36dbdec866f5e455e2e3d43bc3a1039c** (only `state/state.json` changed).
   Independently verified byte-for-byte file SHA-256
   `2faa3a9ff65b7d37b9e68f3f3b89d843cbbcc7eb5b292a44da15b29932f165cc`, strict
   shared-state validity, unchanged candidate records and no candidate partials.
   The owner dispatched existing attended recovery with exact current HEAD,
   `release-monitor-hold`, token `46607544026:1`, confirmation and both attestations.
   **46614909027 attempt 1 succeeded**, releasing the hold in
   **02c89600caec2f2e7a13d8efba55ca99df3437ae**. The owner supplied its original
   log as `Candidate news recovery (attended) #9.txt`; it reports release without
   Discord sends. Remote state at **b6fb031be3b83e48c9c9ea9ebbfec24f8af37867**
   compared equal to the reviewed correction with **only** the exact hold removed:
   state blob `7f7399438bda1aac6aee2cba09c2dc43cb8393b6`, SHA-256
   `428b72231069fa7978ad383d141732f56120f7552d3a10e7d9a96365a1156fd7`.
   All ordinary/candidate records, including confirmed ZZZ message ID, remain.
   This resolves the reviewed hold, not live acceptance of the replacement.
   Cron stays owner-paused for deployment/cutover. Do not reuse these one-time
   recovery inputs or rerun old failures; stop/re-review on any new mismatch.
4. Only after reconciliation, merge checked replacement preparation with writers
   paused, verify production sync (including diagnostic deletion, old endpoint and
   unchanged protected state), and inspect the new workflow's first attempt. Any
   approval hold must remain unapproved for diagnosis; don't treat a rerun as a fix.
5. Update the **existing** cron job URL to
   `https://api.github.com/repos/uesu/8mqzv4k2n7c/actions/workflows/game_express.yml/dispatches`.
   Keep its existing authentication, interval and `main` payload; do not paste any
   credential into chat. Verify one attended real run and durable state, then
   resume that single scheduler and verify its first scheduled run.
6. Remove `monitor.yml` in a second checked retirement PR only after the external
   endpoint switch is confirmed. Update all active docs/tests/bump/sync references
   and the exact committed-monitor protocol check in `candidate_news_recovery.py`
   together: that check still intentionally requires `monitor.yml` during staging.
   Until this final step, do not claim the old workflow is retired. Retaining its
   manual endpoint is not a second scheduler. PR #183 remains separate and undeployed.

Rollback before old-file retirement: pause writers, inspect state/holds, restore
only the external endpoint to the retained `monitor.yml`, and verify execution
before resuming. Never revert live state or replay an uncertain send. A rename
cannot repair a persistence hold and is not a guarantee against future approvals.

### Sync/live-run exclusion

`sync_remote_repo` checks the **committed target state** before applying any
updates and again after each push-race reset or workflow-scope fallback. A valid
shared-monitor hold causes a bounded wait (up to 120 seconds per check, refreshing
the target branch); an unreleased hold or malformed state fails deployment rather
than returning green. The sync never writes state or clears a hold. Normal live
runs may finish and persist during this wait. The fast-forward push race decides
which operation wins: sync first means a stale monitor guard fails **before** any
posting; hold first means a stale sync push fails and the retry waits. Tests use
real local git remotes for held, successful-release and hold-after-clone races.
This protects this sync helper and cooperating shared monitors, **not** arbitrary
manual code uploads, force pushes, old sync code or other deployment tools. Keep
writers paused during recovery/cutover. Historical failed-run annotations remain
historical; do not suppress safety errors or rerun an ambiguous delivery for green.

## Named monitor credentials: hardening and approval investigation

Full replacement run **46616929297 attempt 1** was blocked at deployed SHA
`6da0e1f2f30a27d8710b1c1726b5ec695669fdcb`: GitHub's UI explicitly warned that the
workflow file may be malicious. API showed `action_required`, zero jobs/check runs
and no pending deployments. Recovered state remained unchanged, no monitor hold
and no new delivery. The fresh-identity experiment did **not** fix that gate. Keep
that held run untouched and cron disabled; do not mistake green CI/sync for live
acceptance, approve/rerun to claim success, or retire the old endpoint prematurely.

The former whole-context secret export was a real overprovisioning risk. Named
credentials remove unrelated deployment/admin tokens from this job's environment;
this is security hardening, not obfuscation or permission escalation. Both monitor
copies now explicitly bind supported runtime credential names, with coverage of
canonical games, configured aliases, candidate keys, mirrors, FORCE_WEBHOOK,
Nitter/Reddit feed credentials, the existing read-only intake token and optional
candidate authority token. Job-level scope remains a disclosed residual risk;
this patch does not move processing, bypass guards or introduce a credential loader.
The old legacy JSON parser remains compatible for tools, but monitor YAML no longer
serializes the entire secrets context. Non-secret controls remain in `GE_VARS_JSON`.
The exact committed-monitor protocol digest changes together with the environment.

Current News-Express Reddit/Twitter workflows use named credential references,
not a whole-context secret export. This is a concrete difference, not proof that
other settings/tokens/classification are identical. Public reports describe the
same banner and improvement after switching to named secret transport:
[i2mint/wads #101](https://github.com/i2mint/wads/issues/101) and
[keeptabs #2](https://github.com/thorwhalen/keeptabs/issues/2), with inspected
[workflow diff](https://github.com/thorwhalen/keeptabs/pull/1). These are reporter
observations, not an official GitHub detection specification or a guaranteed fix.

Validation must include actual routing/reader settings from the parsed named
bindings, all existing offline suites, final-head CI and exact protected-state
production sync. Keep the old held attempt as evidence. After an authorized checked
merge, dispatch **one fresh run** on the updated SHA and inspect attempt 1 without
approval/rerun. If blocked again, stop and attach the result to the prepared Support
escalation, rather than trying permutations or weakening security. If it executes,
verify durable state before resuming the single scheduler; one success does not
establish universal exemption. PR #183 remains separate and undeployed.

## Final attended cutover acceptance — 2026-12-01

The named-runtime-credential change (#189, source `d6a0439`) synced to production
`d7f2c6870f4b2341a14b849ac168c505c2d9bc51`. Owner dispatched the existing disabled
cron job against `game_express.yml`. Screenshot shows HTTP 200 and the new endpoint;
GitHub API independently confirms [run 46621703289](https://github.com/uesu/8mqzv4k2n7c/actions/runs/46621703289)
**attempt 1 SUCCESS**, `workflow_dispatch`, exact corrected SHA, 09:57:21–09:58:15 UTC.
Owner reports **no approval**, consistent with screenshots showing the real monitor
job executing and the earlier attempt still held. This is specific successful
first-attempt acceptance of the credential correction, not proof of GitHub's
private detection logic or a no-future-approval guarantee.

Read the full owner-uploaded `Game-Express Live Monitor #2.txt` and independently
checked production state. Both ZZZ deliveries are `posted` with persisted messages:

| HoYoLAB article | Discord message | Evidence |
|---|---|---|
| 47620104 | 1577262443036545216 | Gameplay details; screenshot + log + durable state |
| 47620291 | 1577262451555176491 | Thundering Feather event; screenshot + log + durable state |
| 47620030 | 1577240556524929166 | Earlier recovered delivery retained unchanged |

Preflight/live/persistence outcomes all succeeded; persistence result `pushed`.
Monitor hold commit `c2bdaae263fe6cda818941afbc59f4d24cb39041` was followed by
publish `eb58100209cdaeeaad4b0b0cc8d766c0ff0bf610`. Current state has no monitor
hold; the three candidate ledgers remain intact. Intake served five targets,
HNA quiet, and Endfield/NTE/Silver Palace were up-to-date, not replayed. Sources
summary reported no fetch failures. Discord screenshots corroborate the two new
articles; neither delivery is inferred merely from a green workflow badge.
The additional owner News-Express Reddit/Twitter log was also inspected; it is
comparison evidence, not a substitute for Game's observed first-attempt result.

Owner authorized final update/merge after this check. Final retirement removes
only `monitor.yml` (plus the already-retired diagnostic via exact cleanup), moves
the committed recovery protocol check to `game_express.yml`, updates its digest
for the actual file bytes, and updates bump inventories/tests/active operator
instructions. The working live workflow bytes remain unchanged. This completes
the second checked retirement, superseding staging/old-endpoint rollback advice
above. Rollback now requires reviewed code deployment with writers paused, **not**
reverting production state or dispatching a deleted endpoint.

**Still pending:** owner saves the existing cron configuration, enables only that
job, and verifies its first timed run and durable state. A Test run proves the
configured dispatch path works but does not prove the URL was saved or recurrence
is active. Do not claim scheduled acceptance until observed. PR #183 remains
separate, OPEN and undeployed. The old blocked **run #1** (`46616929297`) is distinct
from the retired **workflow file** `monitor.yml`: deleting that run is optional UI
cleanup after evidence recording, not a fix and not required. Do not approve or
rerun it. We retain it for diagnosis unless the owner explicitly requests deletion.
