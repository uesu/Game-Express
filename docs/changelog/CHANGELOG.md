# Changelog — current entries

## Unreleased — Silver Palace schedule draft and prelaunch review

- Enable NTE and Endfield schedule, maintenance selection and guarded codes in the development
  configuration. Route and production deployment verification remain separate.
- Remove the `CODES_MARK_EXPIRED` setting and automatic expiry strike-throughs; its old value is
  ignored. NTE/Endfield active/expired disagreements no longer block independently eligible codes
  and render as TBA; established games retain their admission gates.
- Detect a later ZZZ or Endfield launcher asset and post it separately under the phase-two label,
  rather than replacing a tier-1 video. The label describes a detected change, not an official phase
  claim; the version association is timing-based. NTE is excluded from phase-two detection.
- For guarded new-game codes, allow a usable alternate snapshot tracker to seed silently when the
  preferred tracker is unavailable; two parsed empty tracker snapshots can also seed without an
  invented active code. A delayed tracker's first nonempty snapshot is recorded silently so old
  entries are not mistaken for new ones. This can suppress a real new code and does not prove a
  complete baseline; existing dedicated routes and evidence gates remain.
- Gachafeed can label a code expired when it merely drops off a source list. Treat its undated
  expired labels as an uncertain expiry claim, not confirmation of a posted card's status.
- Silently refresh a posted guarded-code card when a future expiry deadline is learned or shortened.
  Rebuild all rows together, retain the confirmed rendered deadline and retry failed edits during
  source outages. This does not validate redemption or change the new games' readiness gates.
- For opted-in NTE maintenance, observe the Peebify feed's single consistent video hash and
  cautiously associate a fresh change with a unique officially timed numeric launch. Check the full
  MP4 digest before selection and label the association unconfirmed. This is not proof that future
  feed media is the intended launcher background or of phase; add one read-only feed request per run.
- For opted-in Endfield maintenance, observe the global launcher background and cautiously associate
  a changed content-addressed video with a unique, officially timed named update and matching published
  launcher article/banner. Cards label the timing-based association as unconfirmed; missing/stale
  baselines, reused URLs and ambiguous windows hold. This does not identify phase two or guarantee
  correct future attribution. Add one bounded read-only background request per routed run.
- Show `Expiry: TBA` for an unknown guarded-code deadline and a known deadline when available;
  keep those values when a posted multi-code card is edited for expiry. No deadline is invented.
- Exercise the real Feature 4 planner and media selection in a separately locked, one-shot private
  rehearsal with synthetic timing and disposable state; the three confirmed sends and replay do not
  establish Discord playback or future automatic version/phase association. Add explicit NTE and
  Endfield regressions demonstrating undated active codes can seed and post without an invented
  expiry, while an explicit expiry witness still updates the posted card. The readiness gates and
  corroboration requirements remain unchanged.
- Connect the operator-confirmed, privately played NTE 1.5 Peebify MP4 as an exact-version video
  override. The runtime checks the complete response against the reviewed SHA-256 under a 48 MiB
  cap before selecting it; a changed or unavailable video falls back. The path remains mutable
  between the check and Discord's fetch, and the override neither identifies a phase nor infers
  future versions. No game or production route is enabled.
- Add a conservative Prydwen NTE active-code reader to the disabled draft. It accepts only fresh,
  explicitly active general cards in the observed structured section; it is part of the same
  unverified tracker family, with Prydwen-citing Reddit posts counted there too. Stale or changed
  layouts fail closed, and no missing entry is treated as expired. This does not validate redemption
  or establish a complete baseline.
- Add an optional development-only NTE research comparison of a single official config-selected,
  manifest-listed MP4 ZIP entry's SHA-256 with the user-identified Peebify sample; archive and
  extracted entry are bounded in memory and never written to disk. The regular probe no longer
  downloads that ZIP. This comparison does not establish phase/version identity or make a ZIP
  directly embeddable.
- Revalidate one reviewed historical Endfield bulletin in the existing code reader to obtain the
  publisher's passed `ENDFIELDSTEAM` deadline, without posting an old active code or inventing a
  deadline if unavailable. This can settle that documented tracker disagreement; it is not a
  complete baseline. Offline tests cover actual adapter-to-silent-seed behavior and failure cases.
- Expand the NTE read-only probe to inspect the listed global launcher `config.json.zip`, with
  strict single-entry and size bounds and no disk extraction or media download; the config itself
  does not establish a game version or phase.
- Add a bounded read-only query to the global English Endfield launcher banner and announcement
  metadata. For an existing exact named version, a launcher image linked to the same explicitly
  named, already-published official update article may be selected at tier 2. Ambiguous joins,
  unbound program identities and future notices fail closed; videos retain priority and the
  unversioned background video is not inferred. Offline runner/card and transport tests cover the
  join and failure cases. The disabled game and production routes are unchanged.
- Preserve a version-linked WuWa launcher carousel image as tier 3 across subsequent checks;
  matching background artwork or video still outranks it. The offline lifecycle test models the
  observed 3.8 URLs and an automatic same-card video upgrade without network or Discord calls.
- Add the operator-identified Endfield 1.5 publisher video to the reviewed exact-name catalogue,
  no earlier than the archive's recorded observation; expand the read-only probe to five clips.
  The 1.4 video remains research-only because its first archived observation is mid-patch and does
  not identify its phase. These observations do not prove historical preload availability.
- Prepare Silver Palace maintenance-only delivery for a prospective explicitly named official
  launch notice, independently of schedule state, with a readable unnumbered `Official Launch`
  label and already-published timestamp guard. Offline tests use synthetic notice wording and
  clock; the game, route and feature remain disabled pending actual source and rollout review.
- Extend the development-only read-only probe to stream the two fixed Peebify NTE sample files
  through bounded SHA-256 checks without retaining them. A current hash match does not make the
  mutable URL immutable or prove playback, phase identity, or historical availability.
- Connect a bounded, manually reviewed Endfield patch-name media catalogue to maintenance planning:
  user-identified publisher-hosted 1.6 phase-one/phase-two and 1.7 phase-one clips apply only after
  their archived observation times and to existing exact named or previously bound identities.
  Direct overrides win; normal media verification, phase-two recency/seed and delivery holds remain.
  No historical backfill or game enablement is added. The development read-only probe checks the
  three fixed clips' bounded format responses; neither it nor the offline tests proves playback,
  preload availability or automatic future version association. See the research notes for evidence.
- Extend the read-only combined runtime probe with bounded NTE global launcher manifest inventory,
  following a newly identified global CDN lead. Restrict URLs, redirects, metadata size and XML;
  initially used at most six media/ZIP HEAD checks without downloading media. The later bounded
  ZIP comparison above adds a media-archive read; neither path touches Discord or production state.
  Launcher-file names and versions do not prove game-version/phase binding or
  direct playable media. No feature is enabled.
- Defer future-dated Endfield bulletin articles even within the allowed listing clock skew; retain
  whole-snapshot failure for larger discrepancies. Prevent a later reviewed phase-two card from
  repeating the same URL already posted or ambiguously attempted on either launch milestone.
  Offline tests cover the timestamp boundary, two-milestone duplicate suppression and distinct
  silent delivery; these are synthetic, not proof of live automatic media association.
- Correct guarded NTE/Endfield official news code attribution, and hold unknown, cross-game,
  undated or future-dated gathered code items. NTE day-only schedule items lack a publication
  instant and remain unavailable as code evidence. Synthetic source-to-card tests do not establish
  live code coverage or validate redemption; readiness remains closed.
- Harden HoYoPlay's branch/background parsers against malformed entries and explicit error envelopes;
  valid neighboring games remain usable. Hold tied Kuro v2 resource-pack versions instead of choosing
  JSON order or a possibly stale legacy index. These are conservative synthetic-error regressions, not
  evidence that either publisher produced the tested malformed response. Record the automatically
  cached ZZZ 3.4 official program post/image and cover discovery-to-fallback with mocked transports.
- Extend Feature 4's post-delivery media refresh window from six to 24 hours. Detach it from the
  unchanged 12-hour normal timing-correction gate and preserve posted timing/provenance on a media-only
  edit. Existing edit/retry caps and attribution checks remain; older posted cards can become eligible
  again after rollout, and increased polling and heuristic media attribution remain operational risks.
  Offline coverage checks both boundaries and the separate timing and edit budgets.
- Fix direct CI coverage: run the two beta source tests previously defined after their runner, and
  collect three Endfield candidate/code and two candidate-news function tests with `unittest`.
  Add a tested AST guard for late tests and module-level functions missed by `unittest.main()`.
- Fail closed on ambiguous dated Kuro launcher media: overlapping launch windows, inconsistent or
  malformed dates, and mixed dated/undated video-art pairs are not attributed to any version.
  A single matching window is still only a heuristic, not proof of publisher version association.
- Display Endfield maintenance cards as `AKE` without changing routing aliases, and use explicitly reviewed exact patch-name-to-number labels for
  historical 1.1–1.7; unknown names stay named and stable ledger keys are unchanged. Record the
  operator's successful private sample playback and separately label cadence extrapolations as estimates.
  Move the schedule research file's direct runner to the end so its later Silver/HNA/ANANTA tests
  actually run in CI rather than only in pytest.
- Prepare an authorized, separately locked four-card private phase-two rendering rehearsal with
  synthetic timing/state, no mentions and fail-closed delivery; it is not production routing or
  publisher verification. The previous private locks are untouched.
- Record the operator's Peebify screenshots and user-identified launcher media; third-party
  feed URLs still lack version/phase binding. Add a strictly manual reviewed phase-two override:
  two separate launch-card galleries if available initially, otherwise one silent later card,
  with replay, peer and ambiguous-send holds. No automatic feed attribution or Peebify production
  integration is claimed. Permit the exact GRYPHLINE launcher CDN through bounded media preflight
  for reviewed overrides. Offline tests cover ZZZ 3.1–3.3 user-labelled assets and synthetic phase-two
  delivery, not real historical source capture. The later separately locked rehearsal was private,
  not production delivery. Treat HTTP 5xx as ambiguous for explicitly guarded Discord
  POSTs, rather than retrying a potentially accepted message; default POST and PATCH retries remain.
- Document the scoped NTE delivery evidence in Monitor #7835 and the newly identified GRYPHLINE
  launcher-background archive and Perfect World ZIP-based launcher research. Add a tested parser for
  unbound GRYPHLINE observations; it is not called by maintenance or a network client and does not
  enable any feature or assert a version association. Publisher CDN/playback and historical
  completeness remain unverified in this sandbox.
- Harden Feature 4 tier-1 launch video selection and refresh: direct MP4/WebM URLs must pass the
  existing bounded media preflight and match video bytes/MIME, so an image returned from a video URL
  cannot remain locked as a clip. Offline tests follow synthetic successive versions and cover fallback
  for an already-posted clip; they do not establish historical completeness or Discord playback.
  The operator's screenshots confirm the synthetic private HNA/ANANTA/Silver cards and edits rendered;
  their future dates use the simulated test clock. The previously queued CI attempt was approved and passed.
- Add a disabled Silver Palace Feature 1 draft using the existing X source and a distinct
  `launch:official-preview` identity, with a silent dedicated game mirror and no invented version,
  launch hour or banner mechanics. Explicit launch-version headlines can update timing; other
  unnumbered notices do not join by proximity. Unordered same-URL airtime changes are held; a later
  distinct explicit rescheduling post with one unambiguous date can update both cards, with stale
  reads and conflicting equal-time notices unable to revert the stored correction. Prospective
  rescheduling text is synthetic and actual publisher vocabulary remains unverified. No Silver
  codes, maintenance alerts or production switches are enabled; real source coverage and routes
  need review.
- Preserve candidate-news opt-in validation when its game is registered for schedule. Add a
  default-off experimental nonnumeric HNA/ANANTA prelaunch program identity, same-card retention
  for the exact announcement,
  and conservative holds for ambiguous times/collisions; no invented 1.0, date-proximity notice
  binding, or unordered same-post correction. Keep nonnumeric announcement lookups from attaching
  unrelated posts. Examples are hypothetical; actual source coverage and later-notice association
  still need verification. Record relevant merged Game-Express / News-Express history; existing
  configuration and historical tests do not prove actual per-game delivery.
- Offline tests cover the publisher's preview wording/time, quiet bootstrap, primary/mirror sends,
  edits, replay, conservative notice association and routing isolation. Synthetic notices are not
  source evidence. The supplied ZZZ Monitor #7820/#7821 and screenshots document a preload post,
  schedule/mirror and preload edits, official news deliveries, and persistence; a mocked regression
  checks the screenshot's estimated-to-official preload upgrade. Those established-game observations
  do not verify new-game delivery. A separately authorized, one-shot private synthetic rehearsal
  sent six HNA/ANANTA/Silver schedule cards, edited six and verified no replay sends; all used one
  test webhook and disposable state. It does not verify production routes or real publisher intake.
  No production state, production Discord sends, settings or deployment were changed.

## 2026-12-01 — Verified live acceptance and final endpoint retirement

- Owner cron Test run 46621703289 completed attempt 1 without approval on the
  #189 deployment. Independently verified full log, real jobs, repository push,
  two new ZZZ posted records/message IDs, earlier recovered delivery intact and
  no monitor hold. Intake and all three candidate sources completed successfully.
- Retire old `monitor.yml` by explicit scoped sync cleanup. Keep working
  `game_express.yml` bytes unchanged; move recovery protocol verification, tests,
  Python bump inventory and active setup/scheduler guidance to the sole endpoint.
- This is observed first-attempt acceptance, not a universal GitHub gate exemption.
  Saving/enabling the one cron job and first timed-run verification remain pending;
  #183 stays separate and undeployed. Old blocked run #1 is retained as evidence,
  not approved/rerun; optional deletion of a run is distinct from file retirement.

## 2026-12-01 — Named monitor runtime credentials

- Replace whole-repository secret serialization in both monitor endpoints with
  explicit supported runtime bindings. Preserve route/alias/mirror precedence,
  candidate destinations, feed tokens, existing intake reader and optional ledger
  credentials; unrelated deployment/admin secrets no longer enter the job env.
- Keep variable controls, legacy tool JSON parsing, state/persistence guards and
  permissions unchanged. Cover actual settings/routing from parsed bindings and
  unrelated-secret exclusion; disclose remaining job-level credential exposure.
- Investigate the explicit potentially-malicious-workflow gate with a bounded
  first-attempt validation plan, not approval automation or a guaranteed exemption.

## 2026-12-01 — Attended full monitor replacement preparation

- Prepare `game_express.yml` with the full existing live protocol and shared
  concurrency; retain the old external endpoint until the owner switches cron.
- Retire only the temporary diagnostic, including its production copy through
  explicit scoped sync cleanup. Cover complete workflow parity, exact deletion,
  staging, idempotency and protected held-state preservation.
- Block production sync on committed shared-monitor holds, with bounded refresh
  waits and rechecks after push races; keep stale-code/persistence guards intact.
- Pin recovery uploads to `upload-artifact` v7.0.2 (native Node 24), and report
  preflight-blocked persistence as not attempted rather than as a new write failure.
- Reconcile uploaded incident evidence and document the owner-only correction/release
  required after session write denial. No state release, cron switch, approval
  bypass or PR #183 deployment is included.

## 2026-12-01 — Fresh workflow execution diagnostic

- Add a temporary, manual, no-Discord workflow to compare a fresh workflow identity
  before/after a reviewed update. It records only selected execution metadata and
  cannot alter monitor state or deliver cards. Production monitor/scheduler remain
  unchanged; this is an experiment, not an approval bypass or guaranteed fix.
- Cover the workflow permissions, actual report execution, metadata selection and
  protected-state sync with offline regression tests.

## 2026-12-01 — PR-head-safe workflow rehearsal claims

- Separate public research, no-Discord claim rehearsal and reviewed-main private delivery.
  Durable one-shot claims now have independent atomic git storage and terminal ambiguity holds;
  retired head-writing probes and historical claimed locks are not reopened.
- Preserve current-head PR checks with head-SHA concurrency (coordinated with #183),
  guard live/deployment writes to main, and document GitHub approval-policy limits.
- Add real-git race/crash/replay/fake-transport regression coverage and
  [migration/rollback instructions](../WORKFLOW-ARCHITECTURE.md). This does not merge #183
  or certify its outstanding historical full-content/media rehearsal.

## 2026-11-27 — Opt-in candidate news release preparation

- Opened the candidate release switch while retaining explicit backfill opt-in, an authority and
  dedicated routes, attended route binding and per-page write-ahead checkpoints. This does not
  initialize production, alter its settings, or by itself send a backlog. A production deployment
  still requires the operator to verify first-install channel history and follow the activation order.
- Use a candidate-only 120-page article limit, matching the completed private historical test;
  the existing 12-page default otherwise holds known long articles and blocks catch-up. Existing
  news page limits remain unchanged; character, media and per-run safety bounds still apply.
- [A no-Discord-post release probe](https://github.com/uesu/Game-Express/actions/runs/46138723143)
  exercised the real enabled runner, live discovery/rendering and synthetic sends with a local
  bare-Git ledger for all three sources. It verified remote intent before four fake page sends;
  Silver article 34 rendered at 32 pages. It does not prove production GitHub or Discord delivery.
- Real production initialization, recovery and real-source delivery remain unvalidated until
  performed; optional separate-repository standby remains experimental and is not needed.

## 2026-11-27 — Single production repository clarification

- Added a no-network, multi-process crash test using the integrated candidate runner and a local
  bare-Git remote. A process exits during a synthetic send, a fresh process holds on the persisted
  intent, an independently invoked reviewed synthetic resolution is checkpointed, and a further
  restart finalizes without a second send. This is not a Discord or production recovery test.

- Clarified that Game-Express is the development source and `uesu/8mqzv4k2n7c` is the sole
  live Game-Express instance for Features 1–4, with Feature 5 off. Its posting records remain
  authoritative; no standby or scheduler change is required. The chosen interval is 10 minutes.
- Added explicit sync protection for the production variables/secrets inventory. Renamed the
  Markdown-format beta test fixture to a text extension without changing its content, keeping
  production CI coverage while leaving project manuals in development. Smoke tests cover inventory
  and both state files, including staging safeguards. No production sync or settings were changed.
- Feature 3 remains hard-gated; production initialization, recovery and live-source delivery have
  not been validated, and historical backfill requires separate approval.

## 2026-11-27 — Experimental shared-ledger candidate standby

- Added a gated, explicitly opted-in standby path using the primary's authoritative Git branch
  and per-page intent checkpoints, not a copied ledger. It requires the existing heartbeat to
  activate the standby, exact repository/ref identities, a current standby checkout and a
  narrowly scoped cross-repository credential. Attended first-install initialization binds all
  three route fingerprints before discovery; neither primary nor standby silently creates or
  rebinds a missing source record.
- Local bare-Git tests cover primary/standby races, ambiguous primary outcomes, reviewed
  recovery and repeat holds. A no-send GitHub simulation used a real read-only second-repository
  checkout and authority-branch checkpoints with simulated standby identity and heartbeat; it is
  not a separately triggered standby job. Production failover remains unvalidated; force-pushes,
  independent ledgers and noncooperative writers are not fenced.
  Candidate delivery remains hard-gated and no production configuration was changed.
- Added a paused-writer, no-Discord-post preview that validates a bound route and ledger, fetches
  a live source and plans the next article without checkpointing. It reports counts, not a visual
  Discord preview, and does not prove Discord acceptance. A no-send development GitHub run
  completed that preview for all three live official sources with synthetic destination routes.

## 2026-11-27 — Private integrated runner test

- With user approval, sent one explicitly synthetic, private test message through the real
  candidate runner, renderer, GIF planner and Discord multipart sender. The synthetic source
  used a local bare-Git ledger and a test-only release override; the one-use development lock is
  permanently claimed. The user confirmed that the synthetic GIF animates and supplied screenshots
  of both frames. This is not a production or cross-repository failover test. The candidate release
  gate remains closed.
- A separate development-only GitHub simulation covered remote intent checkpoints, an ambiguous
  hold across runner invocations, a simulated reviewed absent resolution and a monitor-style
  state rebase, without Discord requests. The runner invocations were in one Python process.

## 2026-11-27 — Guarded candidate ledger initialization

- Added attended initialization of an empty candidate ledger with a full-history check, unique
  dedicated destinations, primary authority and explicit first-install/backfill and paused-writer
  confirmation. It never posts, cannot prove discarded/external history and must not restore lost
  state. A development-only GitHub probe exercised the real initializer against a synthetic ledger,
  with no Discord posts. Checkout credentials are not persisted; the Git token is scoped to the
  final operation, with the same setup verified by a second synthetic GitHub probe. Candidates
  remain gated; no production initialization has been performed.
- Documented the exact future secret and variable names, including the candidate game selection
  and its historical-backfill semantics. Do not activate these settings until release review.

## 2026-11-27 — Attended candidate recovery and integrated test

- Added a manual-only recovery workflow and operator procedure: inspect validates the existing
  ledger and route without posting; a reviewed resolution requires explicit attestations, exact
  held article/page/signature and a durable checkpoint. It cannot verify a user's Discord evidence
  or pause other repositories and must never automatically resume a held send. The candidate
  delivery gate remains closed pending production provisioning and real recovery validation.
- An offline integrated test exercises the actual candidate runner, renderer, GIF planner,
  multipart sender and isolated Git ledger with a fake Discord transport. A separate development
  GitHub run checkpointed and reopened a synthetic reviewed resolution without posting. Updated the scheduler
  guide to describe the operator-selected interval rather than prescribing five minutes.

## 2026-11-27 — Candidate news checkpoint race hardening

- Checkpoint commits now carry unique nonces. Local fixed-clock competing Git writers with the
  same parent and state cannot accidentally create the same commit and both believe they won.
  Offline races also exercise competing delivery coordinators; the production-sync preflight
  now runs the candidate source, delivery and animation regression files. Development-only
  private tool tests no longer run in a production checkout that lacks those tools. GIF conversion
  avoids upscaling sources narrower than the chosen output width. Candidate delivery remains hard-gated: the production ledger, live crash recovery and failover still need review.

## 2026-11-27 — Feature 3 animated media follow-up

- For official news, identify GIF-signature media with misleading MIME or file extensions and
  prepare correctly labelled Discord attachments in source order. Use the original bytes when
  they fit; larger animations are converted under bounded size, frame and timing limits. Ordinary
  static images and correctly labelled GIFs retain their previous path. The planner applies to
  HoYoLAB, Kuro and all three gated candidate sources; the latter remain disabled in production.
- Discord upload requests for these files stop on ambiguous outcomes. Existing-news updates to a
  message containing an uploaded GIF are held for manual review, as are unsupported or oversized
  animations; reveal pings on such messages are suppressed for attachment pagination safety.
  Full Silver 93/99 private article playback was user-confirmed. The follow-up packs multiple GIFs
  per original page where limits permit. New private tests sent 93 in three messages and 99 in
  one; the user confirmed that the packed layout looks good and the GIFs play.
  Release, checkpoint persistence and failover are not yet validated.

## 2026-11-27 — Read-only source research (no production behavior changes)

- Prepared candidate news source adapters, queue, full-article rendering and a fail-closed
  coordinator. An experimental monitor path remains behind a hard-coded release gate: no
  candidate source is enabled or can post through it. Local tests exercise same-branch Git
  checkpoints, a one-shot sender, bounded paging and mock runner wiring; production persistence,
  failure/reconciliation and cross-instance safety are not yet validated. No backlog was sent.
- A bounded private test confirmed four messages across three new articles, including a two-page
  resume using an isolated local Git ledger. It did not touch production state. Added fail-closed
  reconciliation primitives and local stale-writer/crash tests; production recovery is still gated.
  The gated path now uses a detached-worktree ledger, isolated from monitor state, and prod sync
  protects it. A development-branch GitHub probe passed with simulated sends and a throwaway
  ledger; production provisioning and cross-repository/failover operation remain unverified.
- Started a user-authorized full private-channel historical test, with isolated comment journals,
  one-shot bounded batches, keyed message-ID hashes and stop-on-ambiguity. The production release
  gate remains closed; the private run is not a production backlog or a completeness guarantee.
- Corrected candidate Silver Palace duplicate lead artwork only when a bounded official-host byte
  comparison proves the cover equals the first body image. Other media remain unchanged; the
  corrected article 7 card was tested once privately and the test was locked against reruns.
- Candidate YouTube fallback prefers verified maximum-resolution thumbnails without overriding
  native media. Private card tests and read-only source observations are recorded in the source
  research notes; same-day publication order remains unproven for day-only feeds.
- Prototyped unregistered Endfield, NTE and Silver Palace readers with checked listing scans,
  detail validation and candidate-only routing. Existing game news behavior is unchanged.

- Documented Crimson Witch's upstream overlap with Ennead, Hoyocodes' use of Ennead,
  candidate code endpoints and official news/community sources for Endfield, NTE and Silver
  Palace, including the limits of the observations and remaining integration gates.
- Added a manual, secret-free, bounded public-source research probe with offline self-tests.
  Follow-up research found the Endfield CMS host and app code; the probe covers two listing
  pages and one detail endpoint for each of Endfield and Silver Palace, and documents sticky
  and out-of-order items plus day-only timestamps. Initial observations came from a page-fetching
  service; the later runner observations and prototype are described above. The research probe
  is not a production monitor or reliability guarantee. Existing games,
  source votes, Reddit/X scope, cards, webhooks and state are unchanged.

## 2026-11-24 — Reddit intake: match News-Express's newest relay work (body media, `429` evidence)

- **What happened.** Game-Express's Reddit and X adapters were ported from the sibling
  News-Express repo, so every round there can leave this engine a version behind. Its newest batch
  was audited PR by PR against this codebase: **#145** honor relay removal status, **#146** cap
  relay history/re-checks at five hours, **#147** lookback summary label, **#148** shorthand
  inline GIF media, **#149** relay-first targeted dry-runs, **#150** inline media across pages,
  **#151** post-level spoiler bodies, **#152** link-only tables, **#154** Devvit upgrade +
  3-minute poll + unified spoiler reveals, **#156** poll-choice artwork, **#157** Twitter poll
  labels, **#158** Twitter video headroom + no age cutoff, **#159** delayed relay posts past the
  age window. Two of them are relay-*reading* fixes this engine genuinely lacked; the rest are
  News-Express card rendering, delivery windows or the Devvit app itself, which this engine does
  not have. **Nothing Game-Express looks for changed** — same targets, same rules, same windows.
- **Ported 1 — body media (#148).** Reddit's rich-text editor stores an inline "GIF" as the
  shorthand `![gif](<media-id>)`: no CDN URL, no extension, and no `media[]` entry in the Devvit
  post payload, so a relay-only listing lost it. `record_to_entry()` now resolves that form to
  `https://i.redd.it/<media-id>.gif` and merges it with the body's bare `i.redd.it` /
  `preview.redd.it` URLs **in source order**, after the record's own `media[]`; the existing dedupe
  collapses a reference the relay already listed. Deliberately conservative: only an explicit
  `gif` marker with an id-shaped target (5–64 chars of `[A-Za-z0-9_-]`) becomes media, so
  `![image](…)` and any other markdown target are never guessed into a URL. `text`, `links`, the
  official rule and `relay_complete` are untouched — media discovery is not a gate.
- **Ported 2 — `429` evidence (#146).** A Discord rate limit on the channel history is the one
  intake failure where the page and the headers decide the next move, so the summary now names
  both: `relay http_429 (rate limited on history page 3 — retry-after=5, x-ratelimit-scope=user,
  …)`, built from `Retry-After` / `X-RateLimit-Scope` / `-Global` / `-Remaining` / `-Bucket` when
  Discord sent them. `Fetcher.get_text()` attaches them to its failure line; the intake keeps
  `http_<code>` as the status. **Diagnostics only** — no retry, wait or bypass changes, the other
  failure wordings stay identical (`http_401` / `http_403` / `http_404` / `http_5xx`).
- **Deliberately not ported, and why.** Rendering-only: #150 inline media across pages, #151
  spoiler bodies, #152 link-only tables, #154's unified spoiler reveals (this engine posts no
  full-article Reddit card). Already shipped here: #145 (a removed/deleted post is excluded before
  it becomes an item, and the newest `v: 2` look wins; removed records still prove the relay is
  alive for quiet mode). Wrong shape for this engine: #159 (there is no per-candidate age cutoff —
  the relay's 6 h read window sits well inside the 72 h schedule/code window); #146's five-hour
  retention cap and #147's label (the read window is this deployment's own
  `INTAKE_LOOKBACK_SECONDS=21600`, now documented with the 5 h comparison and the `18000`
  override; the summary already reports minutes); #156/#157/#158 Twitter card polls, poll-choice
  artwork and the 400 MiB gallery-video cap (the X client here is a lookup client: no gallery
  uploads, no video budget, no age cutoff, no poll cards); #154 Devvit app (this repo has no
  `devvit/` tree — the app is shared and owned by News-Express).
- **Docs.** `docs/SOURCES.md` §Reddit intake gains the body-media rule, the `429` diagnostics, the
  read-window-vs-horizon note, and the relay's current cadence (5 minutes on the live build, 3
  minutes after the pending Devvit 0.15.6 update) plus the shortened re-check tail;
  `docs/CONFIGURATION.md` explains the lookback default; `README.md` gains a short intake-reader
  paragraph; `AGENTS.md` records the "media is authoritative but incomplete" and "`429` text is
  evidence, not policy" rules.
- **Proof.** New `test_relay_body_shorthand_gif_refs_become_media` (source order, dedupe against
  `media[]`, conservative `![image]` / short-id cases, unchanged `text`/`links`) and
  `test_rate_limited_history_page_names_the_page_and_keeps_the_headers` (page number, header
  passthrough, unchanged `http_429` status, untouched 503 wording). `pytest -q tests`: 729 tests,
  725 passed — the four pinned-digest benchmark tests fail in this *deepened* local clone exactly
  as they do on the untouched tree, and pass on CI's depth-1 checkout. `tests/test_smoke.py`:
  633/637 (the same four). Markdown link/anchor guard: pass. `ruff check .`: clean.

## 2026-11-23 — Fix: the Python-doc guard must survive the production repo (it reddened the monitor)

- **What happened.** The guard added a few hours earlier
  (`test_every_doc_naming_the_runtime_python_agrees_with_the_pinned_pin`) shipped to production and
  took the whole monitor run red: `635/636 passed`, one `FAIL`, exit 1. The production repo is a
  *subset* — `sync_prod.py` deliberately excludes `README.md`, `AGENTS.md`, `docs/` and
  `sync_prod.yml` — so the test's first `read_text()` on a file that does not exist there raised
  `FileNotFoundError`. Same class of mistake the bump script already avoids ("safe in a
  documentation-free production repo"), and the guard had no equivalent test.
- **Change.** The checks moved into `_assert_runtime_python_docs_agree(root)` and each one is now
  "**if** this artefact is present, it must agree": missing workflows are skipped, and
  `README.md` / `docs/PYTHON_VERSION.md` / `docs/PROD-REPO-SETUP.md` / `AGENTS.md` are read only when
  they exist. The hard requirements stay: at least one workflow must pin an exact `X.Y.Z`, every
  present workflow must agree on it, and a present `ruff.toml` must carry that `pyXY` target and no
  `python-version:` string. The dev-tree test is unchanged in behaviour.
- **Proof.** New `test_the_python_doc_guard_is_safe_in_the_docless_production_repo` builds the prod
  shape in a temp dir (the three workflows + `ruff.toml`, no docs) and asserts the guard passes
  there, still fails when one workflow's pin drifts, and fails when no workflow pins anything. The
  real gate was also replayed offline in an exact prod-shape copy
  (`compileall` + `gamexpress validate` + `tests/test_smoke.py` → **637/637 passed**), which is what
  production runs.
- **Effect.** Nothing about the runtime, the cards or the variables changed; the monitor simply stops
  being blocked by a documentation test. `pytest -q tests`: 727 passed; ruff clean.

## 2026-11-23 — Housekeeping: the Python 3.15 bump's leftovers, and a guard so the docs cannot drift again

- **What happened.** The automated bump (#167) moved the runtime from 3.14.10 to **3.15.2** — four
  workflows, `ruff.toml`'s `target-version` — and stopped exactly where it is supposed to stop: by
  design that script never writes a Markdown file or a comment (`docs/PYTHON_VERSION.md`: "the
  script never blindly rewrites README, docs or dated history"). So the prose that also names the
  pin was left behind: `ruff.toml`'s header still said *"Matches the interpreter pinned in
  …/ci,monitor}.yml (python-version: '3.14')"*, the README badge and its "Runtime updates use exact
  CPython **3.14.10** pins" line, `docs/PYTHON_VERSION.md`, `docs/PROD-REPO-SETUP.md`'s "currently
  `'3.14.10'`", and `AGENTS.md`'s trap row ("CI pins 3.14 … let CI prove 3.14"). None of it was a
  failed sync — the workflows were correct the whole time — it was documentation drift.
- **Change.** The `ruff.toml` header now **names no version at all** and says why: the bump rewrites
  the `target-version` line and nothing else, so any number written in that comment is guaranteed to
  rot at the next bump. Everything else was corrected to the pinned **3.15.2** (badge, README prose,
  `docs/PYTHON_VERSION.md`, `docs/PROD-REPO-SETUP.md`), and the `AGENTS.md` row now reads "Python
  3.15 locally … let CI prove the pin" with the local-venv line spelling out that any 3.11+ works
  locally because CI proves the exact pin. The same pass fixed a second stale sentence in
  `docs/PROD-REPO-SETUP.md`: the bump script writes **five** allowlisted files
  (`ci.yml`, `monitor.yml`, `python_version_bump.yml`, `sync_prod.yml`, `ruff.toml`), not three.
- **Guard.** New
  `test_every_doc_naming_the_runtime_python_agrees_with_the_pinned_pin`: every workflow must pin one
  and the same `X.Y.Z`, the README badge and its "exact CPython **…**" line must name that version,
  `docs/PYTHON_VERSION.md` and `docs/PROD-REPO-SETUP.md` must mention it, `ruff.toml`'s
  `target-version` must be its `pyXY`, `ruff.toml` must contain no `python-version:` at all, and the
  `AGENTS.md` row must describe the current series. Both halves were verified to fail on exactly the
  two leftovers #167 produced (the `'3.14'` comment and the 3.14.10 badge) before being committed.
- **Scope.** Documentation and one test — no runtime behaviour, no workflow and no card changed.
  `pytest -q tests`: 726 passed; `ruff check .` clean.
- **Local-suite note.** Four pinned-digest benchmark tests (`…main_baseline…`,
  `…followup_4…`, `…final_acceptance…`) compare today's news payloads against code archived from an
  old hardcoded revision. They pass on CI (a depth-1 checkout, where that revision is absent and the
  test takes its documented `stored_sha256_only_shallow_clone` path) and pass in a copy without
  `.git`. Deepening this sandbox's shallow clone makes the older revision *reachable*, which wakes
  the comparison up and fails it — a property of the checkout, not of this change; it reproduces
  identically on a pristine `main` worktree.

## 2026-11-22 — Feature 2 follow-up: the card's full-width picture (media gallery), as a variable

- **What happened.** The design grew one element: the codes card now carries a **full-width picture
  under the codes** — a one-item media gallery sitting between the last code row and the `※`/source
  block, with no divider in front of it (the code rows and the hint used to be separated by a
  hairline; the picture takes that place). Everything else in the design is unchanged from #165, and
  so is every code behaviour.
- **Change.** New `CODES_MEDIA` variable: an `http(s)` image or GIF URL rendered as
  `{"type": 12, "items": [{"media": {"url": …}}]}`. Unset (the default) = **no gallery and the old
  divider**, so a deployment that does not want a picture gets exactly yesterday's card. Per game,
  `codes.media` in `config/games.json` beats the variable, the same way `codes.thumbnail` beats
  `CODES_THUMBNAIL`; there is deliberately **no icon fallback** here — a game icon blown up to
  full width is not artwork, it is a placeholder.
- **Why a variable and not the design's URL.** The spec's URLs are `cdn.discordapp.com/attachments/…`
  with `?ex=&is=&hm=` **signature parameters that expire**. The file stays on Discord, but the signed
  link stops resolving, and a card rendered after that (a new post, an *edit* when a code expires, a
  preview) would point at a dead URL. Both pictures are therefore plain variables, never hardcoded,
  and `codes_media()` / `codes_thumbnail()` reject anything that is not absolute `http(s)`.
- **Component budget.** A gallery costs one component, which is exactly what the trimmed divider used
  to cost: a full 10-code card with a footer and a picture still fits Discord's 40-component cap
  (the divider-trim + `codes_chunk_size()` guards from #165 keep it there), pinned by test.
- **Tests.** `test_codes_card_artwork_and_headline_emoji_are_configurable` now also pins the gallery
  position (`[9, 14, 9, 12, 10, 14, 9]` for one code), the exact gallery payload, `codes.media`
  precedence, rejected values (empty / `javascript:` / plain filename / `data:`) leaving no gallery,
  the no-picture card keeping its divider, and ten codes + both pictures + footer validating.
  `pytest -q`: 725 passed; ruff clean.
- **Docs.** README §2 (picture in the mock, the "two pictures, both yours" bullet with the expiring-
  link warning), `docs/CONFIGURATION.md` (`CODES_MEDIA`, `codes.media`), `.env.example`.

## 2026-11-22 — Feature 2: the redemption code card gets the new look (one Redeem button per code)

- **What happened.** The codes card still looked like its first version: `## 🎁 …`, every code in
  backticks, one row of buttons *under* the list labelled with the codes themselves, the in-game
  hint on a block of its own and the community invite as a bare button row. The design that was
  handed over for Feature 2 replaces all five pieces — this PR is that design, and **nothing else**:
  detection, corroboration, expiry, dedupe, posting and `CODES_MARK_EXPIRED` are untouched.
- **Change — the card.** Every code is now its own Section: `✦ NS4DU8AAGXBP` (no backticks) with its
  rewards as a `-# …` sub-line, and that code's `Redeem` link button as the Section's **accessory**,
  so the button sits on the code's own row instead of in a row underneath. The button lost the code
  label (Discord truncates long ones) and carries the animated thinking-star emoji. The headline
  emoji is now the animated donut (`EMOJI_REDEEM`, was 🎁), the artwork beside the headline is a
  configurable image/GIF (`CODES_THUMBNAIL`, or `codes.thumbnail` for one game in
  `config/games.json`; the game icon stays the default), the in-game hint and the `-# Source:` line
  share one quiet block, and the community invite became the card's last Section —
  `**Citlali News**` with `-# Delivering news and official updates` under it and its button as that
  Section's accessory (further `EXTRA_BUTTONS` follow in one row).
- **Unchanged on purpose.** ≤10 codes per card and the `part n/m` suffix, part 1 pings and only
  part 1, an expired code is struck through (`✦ ~~CODE~~ · expired`) with no button while the live
  ones keep theirs, the hint disappears when nothing is live and the source line then reads
  `Expired codes are kept for reference`, `COMMUNITY_BUTTONS=none` removes the footer, `NO_PING` /
  `TEST_MODE` / `mark_test` behave as before.
- **Guards.** Two new ways to break a card were closed while restyling it. (1) Discord allows **40
  components per message, accessories and nestlings included**, and one Section per code spends
  three of them: a full 10-code card with a footer lands exactly on the cap, and a very wide footer
  (community + `EXTRA_BUTTONS`) would cross it, so `codes_card()` drops the purely decorative
  dividers first and `codes_chunk_size()` asks a probe card how many codes fit before chunking — the
  default deployment still posts 10 per card, unchanged. (2) `CODES_THUMBNAIL` is accepted only as an
  absolute `http(s)` URL: a typo (`codes.gif`, `javascript:…`, `data:…`) is dropped and the game icon
  is used, instead of Discord rejecting the whole post. The design's own GIF is a signed
  `cdn.discordapp.com` attachment with `ex/is/hm` parameters that expire, so it is a **variable**,
  never hardcoded.
- **Tests.** `test_code_card_has_a_redeem_button_per_code_then_the_community_footer` (button per
  code on its own row, no backticks, no code-named button, hint + source in one block, footer
  Section last with its separator, WuWa's buttonless rows, `COMMUNITY_BUTTONS=none`, livestream
  buttons still absent) and `test_codes_card_artwork_and_headline_emoji_are_configurable`
  (`CODES_THUMBNAIL`, per-game `codes.thumbnail` precedence, rejected non-`http(s)` values, a card
  with no icon at all, `EMOJI_REDEEM=none`, the all-expired card and the 40-component trim) plus the
  updated heading/ping/expired-edit assertions. `pytest -q`: 723 passed; ruff clean.
- **Docs.** README §2 (new ASCII mock and bullets), `docs/CONFIGURATION.md` (`EMOJI_REDEEM` /
  `EMOJI_REDEEM_BUTTON`, `CODES_THUMBNAIL`, the footer semantics of `COMMUNITY_BUTTONS`, the
  per-game `codes.thumbnail`), `docs/TESTING.md` (what to look at in a test post) and `.env.example`.

## 2026-11-20 — Reddit intake: quiet targets, and no fleet probe for what the relay already covers

- **What happened.** Production runs were relay-primary —
  `intake primary (relay ok; 8 record(s), newest 260 s)`, `Combined fetch status: relay`,
  `Feed fallback: not attempted (relay is the listing)` — yet every run still asked
  redlib / reddit.com about each target the relay had no record for, which is where
  `sources: … reddit: 12 ok / 17 fail` came from: `IntakeReader.listing()` answered `None`
  ("let the old chain fetch it") for a target that was merely quiet. The leaks engine has
  reported that state as `quiet, not missing; no archive attempt` since its round 105.
- **Change.** New Variable `INTAKE_QUIET_TARGETS` (default `0`). When it is `1` and the relay is
  `ok` in `primary` mode, a target with no record in the window is *quiet*: `listing()` returns
  `[]` ("no new post") instead of `None`, so `_gather_listing()` stops before the fleet and the
  step summary says `quiet (no new post) r/<sub>`. `run_once` now hands `RedditClient` this run's
  own targets (`Game.subreddits` / `Game.reddit_official` of the active games) purely for that
  decision.
- **Guards — quiet is only trusted where the relay proved itself.** It applies per *kind*
  (`r/…` vs `u/…`) and only when the relay already lists **another target of that kind** among
  this deployment's targets; a record the relay later reports removed still counts as proof it
  polls that subreddit. Anything else — a relay that lists none of these targets, `shadow`, `off`,
  `stale`, `empty`, an HTTP error, or a client built without targets — keeps the per-target
  fallback exactly as before. That is the case the default protects: with a relay that never polls
  one of your targets, trusting silence would turn a real miss into a missing post.
- **Effect.** With `INTAKE_QUIET_TARGETS=1`, a run whose relay covered `r/HonkaiStarRail` makes
  **zero** redlib / reddit.com requests for the quiet `r/AnantaOfficial` (and the unrelated
  instance failures leave the `reddit:` counter). Quiet targets stay *reachable*, so no
  "every code source was unreachable" warning appears, and `community_codes()` returns `[]`
  (no codes) rather than `None` (unavailable). Default `0` = byte-identical behaviour for every
  deployment that does not set it.
- **Scope.** The shared channel carries two engines (News-Express PRs #100 / #107): the relay's
  default poll set is the six `*_Leaks` subreddits **plus** the six official ones and the verified
  publisher accounts. Game-Express's scope is the six official subreddits, its `reddit_official`
  accounts and any `reddit:<sub>` code source — never a leak subreddit. `runner.reddit_targets()`
  builds that set (codes sources included) and hands it to the reader, so leak traffic can never
  make an official target look quiet; a scope-invariant test pins the six + five names.
- **Tests.** `test_quiet_targets_skip_the_fleet_only_for_a_kind_the_relay_lists` (served sub +
  quiet sub with zero fleet calls, per-kind guard for `u/…`, and the five fallback controls) and
  `test_quiet_trusts_a_relay_that_only_removed_a_post` (coverage from a removed record, target
  normalisation, empty coverage), `test_quiet_scope_is_game_express_only_and_leak_traffic_proves_nothing`
  (a leak-only window grants no coverage), `test_game_express_reddit_scope_is_the_six_official_subs_and_its_accounts`
  (the scope invariant) and `test_reddit_targets_collects_code_sources_too`, plus the
  `INTAKE_QUIET_TARGETS` settings wiring and the runner wiring assertion. `pytest -q`: 722 passed;
  ruff clean.

## 2026-11-18 — Feature 3: the reveal ping skips Wuthering Waves

- **What happened.** A Wuthering Waves drip / new-character announcement never reached the
  channel with a reveal mention from Feature 3, while the same reveal appeared on twitter and on
  the WW site. The site article did reach Discord, but the opt-in `NEWS_REVEAL_PING` mention was
  attached to the wrong pipeline: the twitter/X cards are what carry WW reveals, and that pipeline
  has **no reveal ping** of its own (no switch, probe or data yet), so Feature 3 was the only thing
  pinging a WW reveal — for a game whose announcement arrives somewhere else.
- **Change.** `config/games.json` now carries a per-game `"reveal_ping"` flag (`Game.reveal_ping`,
  default `true`) and Wuthering Waves is the one entry set to `false`. The switch and the role
  list stay exactly two settings: `NEWS_REVEAL_PING=1` plus `PING_NEWS_REVEAL` for every game that
  takes it, with no per-game variable and no inheritance from `PING_ROLE_ID` / `PING_NEWS`.
  `Settings.reveal_ping(game_key, allowed=...)` is gated by the game's own flag and
  `runner.run_news` passes it.
- **Effect on WW.** Official-news cards still post; they carry no mention, seed no
  `reveal_chars` / `reveal_times` baseline, and their records carry no `reveal_ping` field. The
  hoyoverse games (Genshin, HSR, ZZZ, HNA) keep the ping byte-for-byte, and ANANTA will take it
  once it reports news. Adding `"reveal_ping": false` to another game's entry opts it out the same
  way.
- **Tests.** `test_reveal_ping_excludes_wuthering_waves_only` (data + settings + two real
  `run_news` deliveries: WW silent, HSR still pinged) and the updated
  `test_reveal_ping_default_off_isolation_and_multi_era_plus_unseen_future_classifier`. The
  reveal-ping mechanics tests keep their tuned Wuthering Waves fixtures through the
  `reveal_ping_games()` helper, which documents that production keeps the game off.
  `pytest -q`: 717 passed; ruff clean.

## 2026-11-18 — Polishing: a news card that fits is one message *and one container*

- **What happened.** `A Traveler's Guide to Iia | Your Dream RV` (HoYoLAB 47482558, 2026-11-17)
  arrived as two containers in one message — `-# Part 1/2` (11 children, 516 chars) and
  `-# Part 2/2` (6 children, 601 chars), 22 components / 1,117 chars total — although the same
  card hand-built as a single container is 13 children / 17 components / 1,095 chars and fits
  comfortably. Two real ZZZ Signal Search notices (`hoyolab_zzz_46604530_full.json`,
  `hoyolab_zzz_46863847_full.json`, 3,541 / 3,726 chars) were being split the same way.
- **Why.** `news_payloads` started a new container once a card reached eight units
  (`if len(current) >= 8 and not media_run`) and labelled them `-# Part n/m`. That rule was
  never a capacity limit: Discord's 4,000-character / 40-component budget applies to the whole
  *message*, so both containers counted against the same budget — and the split itself adds a
  label plus a divider per container, so the chunked payload was always bigger than the single
  container it replaced. It could only ever cut cards that already fit, and could never rescue
  one that did not.
- **Fix.** `news_payloads` renders the complete article as one container first and returns it
  when `validate_payload` accepts it; the unreachable multi-container branch is gone. A card
  therefore packs to the cap (3,650-char article → one 3,955-char message; 30 inline galleries →
  exactly 40 components) and only real overflow pages (`-# Page N`, one container per message,
  buttons and the supporter note on the last message). Text, media order, covers, dedup and the
  four-message / 7,000-char / excerpt policy are unchanged.
- **Tests.** `test_news_reported_polishing_card_is_one_container_matching_the_manual_build`
  (the exact reported card: 1 container, 13 children, 17 components, 1,095 chars, no `Part`
  label), `test_news_polishing_never_splits_a_card_that_fits_all_games`,
  `test_news_polishing_packs_to_the_cap_before_any_second_message`,
  `test_news_polishing_split_only_when_one_message_genuinely_overflows`, plus the updated
  short-article and acceptance-baseline pins (two ZZZ fixture digests re-baselined). Against the
  pre-fix renderer the new tests fail; with it they pass. `pytest -q`: 716 passed; ruff clean.

## 2026-11-13 — Features 3–4 are on by default, and the news card gains a supporter note

- **Change (defaults).** Official news (feature 3) and pre-load / maintenance started / servers
  live (feature 4) now run without being switched on: `NEWS_ENABLED` and `MAINTENANCE_ENABLED`
  are **opt-outs**, so `NEWS_ENABLED=1` and `MAINTENANCE_ENABLED=1` can be deleted from the
  repository variables. An absent value means on, `0` means off, and `ENABLED_FEATURES=none` /
  `off` / `standby` / `0` still pauses everything. Feature 5 (beta kits) keeps its explicit
  `BETA_ENABLED` opt-in. `MAINTENANCE_GAMES` is unchanged and still decides which games get
  maintenance cards, so an installation with an empty list makes zero extra requests.
- **Change (card).** The official-news card ends with one small
  `-#` line under its three link buttons: *"It takes time, tools, hosting and ongoing maintenance
  to keep the news working. If it helps you stay updated, consider supporting so it can keep
  improving"* + the `starwardlove` emoji. It is part of the same container, shares the 4,000
  character / 40 component budget, appears once per article (final message only), is never split
  at a word boundary, and travels with the divider and buttons when a reveal mention reflows page
  one. No other feature card carries it.
- **Tests.** `test_mature_features_need_no_variable_and_one_switch_turns_them_off`,
  `test_news_supporter_note_sits_under_the_buttons_on_feature_three_only`, the updated
  default-on matrix, the reflow/footer split guard, and re-baselined card-budget fixtures.
  `pytest -q`: 713 passed; ruff and `git diff --check` clean.
## 2026-11-10 — Feature 4: Kuro new-protocol launcher sources (dated background, pre-load index, carousel tier)

- **Change.** Read the global English new-protocol game index first for live/pre-download versions and the background function code; fall back to the existing legacy index and background when v2 is unavailable. Prefer v2's dated background assets, assign them only to the planned launch window containing their asset date, and reject dated images from outside the window rather than guessing from the legacy first-seen memo. The English carousel's image slide is a lower-ranked art fallback only when its version note matches the launch; date-only YouTube PV/showcase slides are rejected so they cannot displace Special Program key art. It is fetched only inside the existing launch-window gate and never used as video. If a background's video and artwork carry different publish dates, the shared slot is conservatively rejected rather than assigned to either version. CN endpoints are deliberately not used.
- **Priority.** Explicit launch-media overrides remain unchanged; matching launcher video and artwork outrank the carousel, which outranks existing official Special Program artwork. The carousel can therefore bridge until Kuro publishes the launch-window background, and the existing bounded media self-heal can replace it. Existing maintenance records retain their old `media_tier` numbers; bounded candidate checks still allow higher-ranked media to upgrade them.
- **Verification.** Offline smoke guards cover v2 parsing/fallback, URL dates and protocol metadata, source request order, carousel filtering/version notes, dated attribution/rejection, and background-over-carousel ranking. Live endpoint observations are from the 2026-11-10 runner probe recorded on News-Express #131; this checkout does not directly reach Kuro's CDN.

## 2026-11-10 — Feature 1: a star or a level tag inside a name is still a name (HSR 4.7 phase 1, Monitor #5008)

- **What happened.** Monitor #5008 (2026-11-10 03:00 UTC) read the HSR 4.7 Phase I warp notice
  (HoYoLAB 47385253, X 2119988418708955289) and rewrote phase 1 to `Sparxie, Yao Guang` — official,
  locked. The calendar and the wiki had `Aeon ★ Aha` (4.7's debut, whole-version warp) and
  `Silver Wolf LV.999` on that phase too; the card showed two of four 5★.
- **Why.** `plausible_name()` refused both names: `★` was outside `_NAME_CHARS`, and the 3+ digit
  rule that keeps years and post ids out of a name also hit `999`. `bare_names()` dropped them, the
  short official reading outranked the calendar's full one, and an official name is final.
- **Fix.** `NAME_WORDS` (the separators of a name) and `_NAME_CHARS` accept `★`/`☆` between words;
  `_long_number()` cuts a level tag (`LV.999`, `Lv 80`) before the digit test, so every other long
  number still disqualifies a name, and a bare tag on its own is never a name. `EPITHET_NAME`
  reads `"Epithet" Aeon ★ Aha` whole. No source order, wording or card layout changes:
  "Indelible Coterie" is HSR's recurring warp title (14 casts so far), not a banner outside the
  phases, so it stays off the card. The live record needs no override: the same X post that wrote
  the short list is re-read by the corrected reader inside the 72 h window (the existing same-post
  heal), and the HoYoLAB notice at 50 then agrees.
- **Tests.** `test_hsr_4_7_a_star_or_a_level_tag_inside_a_name_is_still_a_name_monitor_5008`:
  name rules (positive and negative), the HoYoverse long form, the X short form with the `★` tier
  mark next to a `★` name, the quoted-epithet form, the prod-shaped record healing on two
  consecutive runs with phase 2 untouched and no note, and the card line. ruff clean;
  `tests/test_smoke.py` and `pytest -q` green.

## 2026-11-09 — Feature 3: media heal for a tile Discord left unresolved (WW 3.8 "Update Content", Monitor #4909)

- **What happened.** The WW 3.8 "Update Content" card delivered on time with four Kuro strips.
  Discord's create response typed three of them (`1080 × 4001 / 13871 / 7721`, `image/png`) and
  returned the third with only `url` + `proxy_url` — the client rendered "Image not found" until
  the operator re-sent the identical message from Discohook, after which all four loaded. Same
  transient the News-Express Reddit/Twitter engines already repair ("MEDIA-HEAL").
- **Fix.** `SendResult.message` keeps the JSON Discord returned (`?wait=true` POST / PATCH).
  `discord.unresolved_media_urls()` is the pure inspector: a gallery tile or section thumbnail with
  a `proxy_url` but no positive dimensions + `image/`/`video/` content type, or an explicit `0 × 0`,
  is *unresolved*; sparse metadata without a proxy attempt is unknown and `attachment://` tiles are
  never inspected. `run_news` queues each delivered or edited page whose response carried one of the
  card's OWN cold tiles, waits once per game (`NEWS_MEDIA_HEAL_DELAY`, default 6 s), re-reads the
  message (`WebhookClient.fetch`) and, only if that tile is still cold, issues one identical
  same-message PATCH (`WebhookClient.heal_media`) — the manual cure, automated. Outcomes land in
  the report (`🩹 WW news: media heal 5736 — 1 cold tile(s), re-sent identically …` / `loaded on
  its own; no edit` / `could not re-read the message; no blind edit`). Nothing is persisted; a heal
  never turns a delivered card into a failure; dry-run and `NEWS_MEDIA_HEAL=0` never edit; older
  webhook test doubles without `heal_media` keep today's behaviour.
- **Tests.** `test_news_media_heal_re_sends_a_card_whose_tile_discord_left_cold_ww_38_monitor_4909`:
  the inspector on the #4909 response shape, the real client (GET → identical PATCH, resolved → no
  edit, re-read failure → no blind edit, token never in the edit body), and `run_news` end to end
  (queued, one grace period, report line, foreign tile ignored, switch, crash isolation, legacy
  double, dry run). ruff clean; `tests/test_smoke.py` and `pytest -q` green.

## 2026-11-09 — Feature 4: a dated launcher asset belongs to the launch it is dated for (HSR 4.7 Pre-Load at tier 3)

- **What happened.** HSR 4.7 Pre-Load posted on time (2026-11-09 14:00 UTC+8, official timing) but
  with the Special Program key art (tier 3) although HoYoPlay was already showing the 4.7 launcher
  video. Prod state after the run: the 4.7 assets — `fastcdn…/2026/11/06/9a062ecd…webm` and two
  `2026/11/06` wallpapers — were sitting in **4.6's `seen_media`**, and 4.7's `launch_media` was empty.
- **Why.** `resolve_launch_media` reads every HoYoPlay background without a version link as *the
  live version's* whenever the branch has no `pre_download`. At 14:00:37 the branch had not flipped
  `pre` yet, so assets uploaded three days earlier for 4.7 were filed under 4.6, and
  `_url_used_by_prior_version` would have barred them from every 4.7 card (Pre-Load, Maintenance,
  Servers Live) for good. Same defect class as the Kuro background fix of 11-08 — on the HoYoPlay path
  the asset even carries its date in the URL.
- **Fix.** Dated evidence beats an observation. `_dated_inside_launch_window` answers "provably this
  launch's" (date inside −11 d pre-load … +7 d maintenance; an undated path is never provably ours).
  (1) An un-linked HoYoPlay asset dated inside the launch being resolved is no longer filed under an
  earlier live version. (2) `_url_used_by_prior_version` ignores an earlier version's bare
  `seen_media` hit for such an asset — a `launch_media` lock (media an earlier card actually carried)
  still blocks. 4.6's own launch assets (`2026/09/23`) and a 4.6 Phase II swap (−14 d and earlier)
  stay blocked. The Kuro branch passes the `Last-Modified` date through the same check.
- **Self-healing.** No state edit needed: on the first run after deployment the posted 4.7 Pre-Load
  card is silently `PATCH`ed to the 4.7 webm if still inside its 6 h edit window (until 20:00 UTC+8
  on 11-09); either way the Maintenance card (11-11 06:00) and Servers Live post at tier 1.
- **Tests.** `test_hoyoplay_dated_launch_assets_belong_to_the_launch_they_are_dated_for_hsr_47`:
  the rule (dated 4.7 asset overrules a 4.6 observation; 4.6 launch / Phase II assets and locks still
  block), the 14:00-sharp run with `pre` unset (4.7 assets not filed under 4.6, tier 3 → tier 1 once
  `pre` flips), and the real poisoned prod record end to end (silent edit to tier 1, maintenance card
  tier 1). ruff clean; `tests/test_smoke.py` and `pytest -q` green.

## 2026-11-08 — Feature 4: the Kuro launcher background belongs to the version it appeared for

- **What changes on the card.** Wuthering Waves launch media (the Pre-Load / Maintenance / Servers
  Live gallery) is now taken from the Kuro launcher background **only when that background is the
  card's version**. 3.7's `fbp4pj51dfnw2uyyzt.mp4`, still the launcher background on 2026-11-07, is
  3.7's for the 3.8 cards (they keep the Special Broadcast key art), and the 3.8 video Kuro uploads
  around launch is 3.8's — the moment it appears, on whichever card is still inside its 6 h edit
  window (for 3.7 the upload came at 12:37 UTC+8, after the maintenance card's window; the Servers
  Live card's was open).
- **Why.** Runner probe 2026-11-07 (NE #124, GE `502840d`) against the live Kuro endpoints: the
  global background slot `G153/background/<hash>/en.json` names no version and no date, its hash
  rotated (`dOlPEc…` → `lv1emI…`) while its URLs did not, `index.json` carries no media keys, and the
  website's `bg-video.mp4?auth_key=…` is not in the HTML or the bundles. `resolve_launch_media` read
  that slot as *the live version's*: during the 3.8 pre-download and maintenance (live still 3.7) the
  current background was filed under 3.7 `seen_media` — correct today, but a 3.8 video swapped in
  before `live` flips would have been filed under 3.7 as well, and `_url_used_by_prior_version` would
  then have barred it from 3.8 for good (the sequential simulation in the probe shows the card stuck
  at tier 3 after live). Two independent guards fix it:
  1. **Attribution by observation** (`_attribute_kuro_background`, memo `kuro_background` in the
     game's maintenance record): a background first seen with no pre-download open is the live
     version's; one that *changes* belongs to the launcher `pre` version, else the version whose
     launch window (−11 d pre-load … +7 d maintenance) contains now, else live (Phase II swap). First
     seen while a pre-download is already open → unknown: offered to no card, adopted by the new live
     version once the launcher flips without changing it. Identity is the URL, never the hash.
  2. **Date by `Last-Modified`.** Kuro's CDN answers with the upload time (`Wed, 30 Sep 2026
     04:37:56 GMT` for 3.7's `.mp4`/`.webp`/slogan — 3.7's launch day). `Fetcher.verify_media` keeps
     it (`media_dates`), and `_is_launch_window_compatible` applies the same window to an undated Kuro
     path as it does to HoYoPlay's dated `/YYYY/MM/DD/` paths. The preflight is the one the selection
     performs anyway (shared `verified_cache`), so no extra request.
- **Requests.** The background is polled once per run only inside a launch window (launcher
  `pre` set, or −11 d … +7 d around a planned maintenance): one small config JSON plus `en.json`.
  Mid-patch idle polls still make zero background requests (guarded by the existing six-game
  zero-churn test).
- **HNA (readiness, config note only).** HoYoPlay already lists Honkai: Nexus Anima (`getGames`:
  `yneO4yGc4x`, `abc_global`, one background from 2026-09-07, no branch yet). The id is recorded in
  the `config/games.json` note for launch day rather than wired now: with no branch, a wired id would
  only add a `getGameBranches` re-fetch to every maintenance run. Still missing at launch: the
  `MAINT_STATUS` gateway (Servers Live would come from the completion notice) and a cadence anchor.
- **Feature 3.** The two live 7.3 reveals classify as intended — `47339559` → Anastasya, `47351623`
  → Danica (`diamond_dossier`, both ping on an empty record); a 72 h survey over GI/HSR/ZZZ/HNA/WW
  produced no false positive and caught Kuro `5710` → Lily. Both articles are now positives in the
  template test, and the new `Stellar Linchpin` power key joins the dossier regexes beside Vision /
  Gnosis / Moon Wheel. **HNA:** `Nexus Meet | <name>` (47339557 *Nexus Meet | Juelle* — a bio
  paragraph, no quote, no dossier key, so Layer 2 could not see it) is HNA's character introduction
  and now classifies as `hna_nexus_meet` (owner decision 2026-11-08); `Anidex | <name>` cards are
  anima, not characters, and are excluded by title. Pings for HNA follow the usual switches
  (`NEWS_REVEAL_PING=1` + the single `PING_NEWS_REVEAL` role list); should HoYoverse rename the series at release,
  the dynamic `<Series> | <Character>` detector still needs a quote or a dossier line — a renamed
  bio-only series is a one-line addition next to `_HNA_NEXUS_MEET_RE`.
- **Tests.** `test_kuro_launcher_background_is_attributed_to_the_version_it_belongs_to` (window
  predicate, memo rules, tag handling in `resolve_launch_media`, `Last-Modified` capture and date
  rejection, the end-to-end 3.7 → 3.8 sequence with 0 → 2 → 1 background requests and no 3.7 leak)
  plus the Anastasya / Danica / Juelle templates and the three Anidex negatives. ruff clean;
  `tests/test_smoke.py` and `pytest -q` green.

## 2026-11-07 — Banners outside the phases: the `※ <banner>: names` line (Reverb Convene, Chronicled Wish, Collaboration)

- **What the card shows.** A banner that belongs to no phase gets its own line above the two
  phase lines, under the name the sources agree on — WuWa 3.8:
  `※ Starpath Reverbs II: Camellya, Roccia, Phoebe, Brant` / `✦ First Half/Phase: Lily,
  Sigrika, Qiuyuan` / `✦ Second Half/Phase: Yangyang: Xuanling, Suisui, Hiyuki`. Genshin 7.2
  gets `※ Chronicled Wish: Varesa, Chasca, Xilonen, Mualani, Kinich`; HSR 4.4 would have read
  `※ Collaboration: Rin Tohsaka, Gilgamesh`. The line hides when no such banner exists.
- **Why.** Live 3.8 card (owner screenshots + runner probes 2026-11-07): the wiki's
  `Starpath Reverbs II` line (a *Reverb Resonator Convene*, selectable reruns, official preview
  lists it beside Phase I/II) was read as **phase 2**, while the real phase 2 sat on three
  nameless lines (`Voices on Azure Feathers`, `Blessings From Dewy Winds`, `Thousand Futures
  Mirrored in Snow` — undated *series* pages the reader never fetched). Past versions showed the
  same family everywhere: WuWa 3.5 `Starpath Reverbs` (six names, read as phase 2 then), 3.4's
  two *Collab Resonator* convenes (dated first → phase 1, pushing Lucilla/Cartethyia down),
  Genshin 7.2's `(Chronicled Wish)` bracket (the literal name **"Chronicled Wish"** became the
  third phase-2 character), HSR 4.4's `- Collaboration` lines (dropped). And the official
  side: Kuro 5065 `[Starpath Reverbs] Reverb Resonator Convene` is classified `banner`,
  `extract_banner` reads its six selectable 5★, no phase → the merge's date rule made it
  **phase 1** the day before 3.5 went live. `[Starpath Reverbs II] …` is due ~2026-11-11.
- **Wiki reader (`gachawiki.py`).** `SPECIAL_KIND` (`reverb|chronicled|collab(oration)`) read
  from the three places the wiki states a kind: the bracket (`(Chronicled Wish)` — its
  `*** Characters:` sub-line gives the names, `*** Weapons:` is skipped), the HSR trailing tag
  (`- Collaboration`), and the banner page's infobox `type` (`Collab Resonator`, `Chronicled`,
  `Character Collaboration`; new dialect field `info_template`). WuWa: a convene credited to
  two or more resonators is a Reverb Convene (one 5★ per featured convene). Specials leave the
  phases (WuWa dates are ranked again without them) and reach `build_lineup` as
  `special = {label: names}` — the kind for GI/HSR, the banner's own name for WuWa. Undated
  WuWa lines without a bracket now fetch their **series page** (`Convene Series Infobox`,
  `resonator=`; dialect `series_template`/`series_field`) → 3.8 phase 2 = Xuanling, Suisui,
  Hiyuki, no 4★ until the dated page exists. `publishable_name` rejects kind words.
- **Official notices (`schedule.py`).** `SPECIAL_NOTICE` (`Reverb (Resonator) Convene`,
  `Chronicled Wish`) on the **title**, or on the first sentence of an untitled post when the
  special banner is the **first kind that sentence names** — before any Phase I/II marker or
  `ORDINARY_NOTICE` kind (Event Wish, Featured Resonator/Weapon Convene, Character Event). A
  passing mention never decides: an "Event Wishes Notice - Phase II" whose lead adds "The
  Chronicled Wish will also be available", an X post announcing both, a Special Program recap
  line "Second Half/Phase: Zibai, Linnea, Chronicled Wish" or "Version 7.2 Phase II is here
  with the Chronicled Wish" all keep their phase, while "Chronicled Wish "X" is now available
  in Phase II!" is about the Chronicled Wish (review findings on GE #148: the first cut read
  the title + first 400 chars and would have moved such a notice's 5★ from the phase line to
  the `※` line). An untitled WuWa post that says "<Name> is a Reverb Resonator Convene" is
  labelled with that name (`_PROSE_REVERB`, NFKC so `Ⅱ` meets the wiki's `II`); `Reverb
  Convene` only when no name is written anywhere. `TIER_STOP` also ends a name run at the
  Chronicled wording "can be chosen as your designated 5-star character" (the last name before
  it was lost). → `extract_banner` adds
  `banner_special = <label>` (the `[bracketed]` banner name; "Chronicled Wish" for Genshin;
  `Reverb Convene` when no name is bracketed) and clears the phase. The merge writes
  `banners["special"][label]` at the source's priority and **never a phase**; a notice whose
  names equal a wiki-written line keeps the wiki's label (one line, not two).
  `apply_gacha_wiki` owns/withdraws `special` at priority 6, below official and overrides;
  `config/overrides.json` accepts `"special": {label: [names]}` (`{}` clears).
  `banner_change_detail` reports `special ← wiki|official`.
- **Kuro Roman numerals (`banner_search.canon`).** Kuro titles phases with the characters
  Ⅰ/Ⅱ (U+2160/61) as often as with letters: 3.3 and 3.6 Phase Ⅱ and both 3.7 notices
  (5546, 5668) never matched `Version {v} … Phase {p}` — the probe said "no notice found" for
  3.7 while the menu listed both. NFKC folding fixes the match.
- **ZZZ marker.** `* Starting in the second half:` (ZZZ 2.5, paired with `* Lasting the whole
  version:`) is phase 2; the reader filed the rescreening under it as phase 1.
- **Checked and left alone.** Genshin's HoYoLAB "Chronicled Wish" posts are image teasers
  (no text, `classify` None); HSR's "Fate[UBW] Collaboration Warp Details" is not classified
  a banner notice. Neither reaches the merge, so the wiki alone feeds their lines.
- **Probe evidence (News-Express `wiki_probe.yml`, PR #122 comments).** All four wikis: WuWa
  3.0–3.8, GI 7.0–7.2, HSR 4.3–4.7, ZZZ 3.0–3.3 section lines and page infoboxes; Kuro menu
  titles (`reverb|convene`, 60 newest), articles 5689 (3.8 preview — image only, no text),
  5065, 5668, 5039, 5047, 4852; HoYoLAB `banner_search.find` for GI 7.1/7.2, HSR 4.4/4.6/4.7,
  ZZZ 3.2/3.3 (all extract as before).
- Tests: `test_gachawiki_special_banners_sit_outside_the_phases` (live 3.8 + series pages,
  3.5, 3.4 with page types, GI 7.2, HSR 4.4, early tier),
  `test_special_banner_line_on_the_card_and_in_the_merge` (Kuro 5065 extract + merge, wiki
  write/withdraw/outranked, X post without a bracket, card lines for WuWa and GI, edit detail,
  override, Ⅰ/Ⅱ titles); `test_gachawiki_wuwa_phase_is_the_banner_date_once_phase_two_is_dated`
  updated (the Reverb line is `special`). Golden cards unchanged.

## 2026-11-07 — WuWa wiki reader: the phase is the banner page's date

- **What changed.** `gamexpress/sources/gachawiki.py::parse_version_page`, the WuWa branch only.
  WuWa's Version page carries no phase markers; the reader used "dated page = phase 1, undated
  = phase 2". The wiki dates a banner page the day its phase goes live, so that rule held only
  until phase 2 started. Now the phase **is the date**: the earliest date on the list is
  phase 1, the next date phase 2, and a page not yet dated belongs to the phase after the last
  dated one — never phase 1: with no date on the list at all it is still the "not live yet"
  phase 2 of the old rule. Order on the page is irrelevant; a third date, or an undated page
  once two dates exist, falls outside both phases exactly as before.
- **Why.** Runner probe 2026-11-07 (News-Express `wiki_probe.yml`, live `Version/3.7`): since
  2026-10-22 the three phase-2 pages are dated, so the reader filed **all six** banners under
  phase 1 (`Hsin, Chisa, Iuno, Suoming, Lucilla, Lynae`), produced no phase 2, and the 4★
  union was six names — dropped by `four_star_count`, which is why the live 3.7 card's
  `phase1_4` stayed TBA (the official reader's "2 name(s) found, 3 expected" slot was open for
  the wiki to fill, and the wiki could never pass). The live card's phases were safe only
  because the official notice had locked them. With the fix the same page reads
  `phase1 = Hsin, Chisa, Iuno` / `phase1_4 = Buling, Taoqi, Youhu` / `phase2 = Suoming,
  Lucilla, Lynae` / `phase2_4 = Lumi, Danjin, Chixia` / `reruns = Chisa, Iuno, Lucilla, Lynae`.
- **Live 3.8 unchanged.** The probe's `Version/3.8` (one date group `2026-11-12` + undated
  `Starpath Reverbs II` naming Camellya, Roccia, Phoebe, Brant) reads exactly as before; the
  three undated pages without a bracket contribute nothing and are not fetched. When 3.8's
  phase 2 is dated (~2026-12-03) the split now survives.
- **Also seen on the probe, no change needed.** GI 7.2 phase-2 4★ are `Unknown Character ×3`
  on the wiki (placeholder → dropped, card says TBA); HSR 4.7 pool pages list `Asta; Lynx;
  Yukong` for both phases; ZZZ 3.3 phase-2 `agent_A_F` is still empty.
- Tests: `test_gachawiki_wuwa_phase_is_the_banner_date_once_phase_two_is_dated` (live 3.7 and
  3.8 wikitext inline, pool pages, shuffled order, third date, undated-after-two-dates, the
  captured fixture byte-identical); `docs/BANNER_DATABASE.md` dialect table.

## 2026-11-07 — Schedule: the WuWa 4★ summary line is silent while it has nothing to add

- **What changed.** `gamexpress/cards.py::banners_block`, render only. The `※ 4 Star Characters:`
  summary (WW, `four_star_summary`) now appears only while its roster names at least one 4★ that
  no per-phase line shows yet. Three cases that used to print it go quiet: no roster at all
  (`TBA` above two per-phase `TBA`s), an explicitly empty roster, and a roster the per-phase
  lines already spell out in full. The display map is honoured in the comparison. The pre-notice
  signal (the wiki names phase 2's 4★s early) and the existing "both phases in → hide" rule are
  unchanged; the golden WW 3.7 card is byte-identical.
- **Why.** Live WW 3.8 (run #4527, 2026-11-06): the wiki knew both phase line-ups
  (`Lily, Sigrika, Qiuyuan` / `Camellya, Roccia, Phoebe, Brant`) but no 4★, so the card read
  `※ 4 Star Characters: TBA` directly above `- 4 Star Characters: TBA` twice.
- **Effect on the live card.** The payload hash changes, so the next run edits the WW 3.8 card
  (and its mirror) in place: `✏️ WW 3.8: schedule card updated`. No state field moves.
- **Not changed.** HSR 4.6/4.7 showing the same three 4★ in both phases is correct — the
  official notice, the calendar and the wiki agree (`phase2_4` witnesses `calendar, official, wiki`).
- Tests: `test_wuwa_four_star_summary_is_silent_while_it_has_nothing_to_add` (6 cases);
  `docs/CONFIGURATION.md` documents the rule.

## 2026-11-06 — Housekeeping: privacy policy names the new nitter host, docs index tidy

- **What changed.** Docs + one smoke pin; no engine, card, state or workflow change.
  `PRIVACY_POLICY.md` lists `nitter.mizuki.st` (added by rotation #8) among the nitter recipients
  and points to `docs/SOURCES.md` for the reserve mirrors; both policies move to effective date
  2026-11-06 (`tests/test_smoke.py` pin follows). `docs/README.md`: the orphan "Feature 5" line
  above the introduction becomes a link inside the Beta kit row of the feature table.
- **Why.** The policy must name every third-party host the monitor sends requests to; the docs
  index should start with its introduction.
- **Not changed.** The documented cron-job.org interval (every 5 minutes) is the recommendation;
  the operator's live instance dispatched every 10 minutes. **Superseded:** the interval is the
  operator's choice; there is no current five-minute recommendation.

## 2026-11-06 — X: nitter rotation #8 — the teapawt family leads, mizuki.st joins, meowing/miningtcup demoted

- **What changed.** `gamexpress/config.py::DEFAULT_NITTER`, order only (27 → 28, nothing deleted),
  operator-directed on both monitors. The `4cuck/teapawt` README (master, 2026-11-05) lists exactly
  seven public instances — `nitter.cf`, `nitter.gq`, `xitter.cf`, `xitter.gq`, `teapaw.org`,
  `teapawt.net`, `teapawt.org` — live on `status.d420.net` with explicit scraping permission; that
  stack now leads. Batch 1: `nitter.cf`, `xitter.cf` (untouched), `nitter.gq`, `xitter.gq` (up from
  batch 3, the seats they hold in News-Express). Batch 2: `teapawt.org`, `teapaw.org`, `teapawt.net`
  (unchanged) + **new** `nitter.mizuki.st` (`TRIAL`: operator-verified bodies for `honkaistarrail`,
  `HonkaiNA`, `Ananta_EN` on 2026-11-06; its feeds are generated by and link to
  `nitter.meowing.monster`, i.e. that backend behind a different edge). Batch 3: `nitter.meowing.monster`
  (**demoted** from slot 3 — run #4399, 2026-11-05 21:50 UTC: HTTP 502 on `honkaistarrail`, HTTP 429 on
  `HonkaiNA` / `Ananta_EN` while teapawt answered), `nitter.miningtcup.me` (**demoted** from slot 4;
  `TOKEN_GATED` / `NITTER_RSS_TOKEN` unchanged), `nitter.mie.foundation`, `nitter.freedit.eu`. Slot 13
  down unchanged. `STATUS_MIRRORS` unchanged.
- **Cost.** Batch 1 is single-origin now: a healthy run sends its 4 parallel probes per handle to the
  teapawt origin (24 requests per run over six handles, 12 of them the quorum); a teapawt outage costs one
  `NITTER_TIMEOUT` before batch 2 and a second before the independent bench in batch 3.
- **Tests.** `test_rotation_8_teapawt_family_leads_mizuki_joins_meowing_and_miningtcup_demoted`
  (exact batches, tail untouched, superset of rotation #7, token mapping); rotation #6/#7 guards keep
  their lasting facts; the reserve-seat pacing probe watches `xitter.gq` (the new batch-1 reserve seat);
  fleet-size pin 28/27 across README / `docs/SOURCES.md` / `docs/SECURITY.md`.

## 2026-11-05 — X: link / app card artwork is not tweet media

- **What changed.** `sources/twitter.py::_fx_media` drops `pbs.twimg.com/card_img/…` entries
  (X link / app card artwork that FxTwitter folds into `photos`) whenever the tweet has photos
  or videos of its own; a card-only tweet keeps the artwork as before. HonkaiNA
  2118221775108771936 / 2118191579307381245 (2026-11-05) listed the App Store card's 512 × 512
  icon next to the real 1920 × 1080 photo / 1280 × 720 video, so the icon could have reached a
  schedule or notice card (`item.images[:4]`, `[:1]`). Text, links, timestamps and the Nitter
  fallback are untouched.
- **Tests.** `test_fx_media_ignores_card_artwork_when_the_tweet_has_its_own_media`.

## 2026-11-05 — News: multi-line article titles render as one link

- **What changed.** `cards._md_link_text` collapses every whitespace run (newlines included) to one
  space and strips, and `news_payloads` builds the header label through it. HoYoLAB 47327567
  (Honkai: Nexus Anima, run #4297) carried a newline inside its subject, so the `## [title](url)`
  header spanned two lines and Discord showed the raw `[…](…)` instead of a link. The source title,
  body, HTML and media are untouched; `program_title` and the beta name links share the helper and
  are unchanged for single-line text.
- **Tests.** `test_news_title_with_a_newline_renders_as_one_line_link`; the ZZZ 47154012 pin now
  expects the subject's stray trailing space stripped from the label.

## 2026-11-04 — Feature 4: third card "Servers Live" + actual End Time on the maintenance card

- **What changed.** `gamexpress/maintenance.py` tracks a third milestone, `live`, next to
  `preload` and `maintenance`: one `[SHORT - VERSION] Servers Live` card per version on the same
  per-game webhook and ping, reusing the version's locked launch media (tier 1 video when the
  Maintenance Started card has it). Posting it also rewrites the Maintenance Started card's
  `End Time` to the actual reopening moment (silent `PATCH`, `timing_edit_*` budget, `end_actual`
  so later runs never restore the scheduled 11:00).
- **Signals — never the clock.** (1) The publisher's completion notice / tweet
  (`schedule.MAINT_COMPLETE_RE` + clause check: "Version 7.2 update maintenance has been
  completed", "Update Completion Notice", "servers are now online", "can now log in"; a stated
  clock wins over the post time) → `official`. (2) HoYoPlay games: the client maintenance gate
  `getGlobalApplicationMaintenance` (`sources/launcher.py::MAINT_STATUS`, the endpoint
  hoyo-update-notifier and yeci226/ZZZ run in production) flipping `object -> null` after it was
  seen set for that version → `observed`, with a one-line note until an official notice upgrades
  the card silently. Both only inside `[maintenance start + 20 min, + 24 h]`, only for a
  Maintenance Started card this install posted, once per version; unknown gate answers change
  nothing; versions joined midway are seeded `live` with `maintenance`; `0` gate requests on
  idle days. The launcher's `main.tag` is *not* a signal (it flips at maintenance start — the
  reason the GI 7.2 card got its video at 07:00 while servers were still down).
- **Cards / CLI.** `cards.maintenance_payload(kind="live")` (`Date Time` + `Hour Time`
  `<t:…:R>`); `preview --kind maintenance` renders `maintenance_<game>_live`;
  `REPOST=<game>:<version>:live`. `parse_branches` now also returns `live_tag` (`7.2.0`) for the
  gate's `x-rpc-app_version` header.
- **Tests.** New `tests/test_maintenance_live.py` (13 cases, offline): phrase positives and the
  future-tense negatives quoted by real preview / Update Details notices, strict gate parsing,
  the full GI 7.2 timeline (settling period, remembered flag, unknown answer, flip → one card +
  End Time correction, no duplicates, 24 h close), flag never seen set, failed Maintenance Started
  send, first enable mid-maintenance, Kuro completion notice for Wuthering Waves, notice before
  start / after 24 h, observed → official upgrade, card shape and samples. Wired into `ci.yml`
  and the Python bump gate.
- **Docs.** README §4, CONFIGURATION (signals and guards), SOURCES (gate row), CREDITS
  (hoyo-update-notifier / hun.seria.moe, yeci226/ZZZ); README badge and PYTHON_VERSION /
  PROD-REPO-SETUP prose refreshed from the stale `3.14.8` to the pinned `3.14.10`.

## 2026-11-02 — Reddit: the Devvit relay is the primary listing (intake reader)

- **What changed.** `RedditClient` now consults `gamexpress/sources/reddit_intake.py` before the
  redlib / reddit.com fleet. The *Gaming Express* Devvit app (News-Express `devvit/gaming-express`,
  live on Reddit under the owner's account) writes one JSON record per new post of the six official
  subreddits and the verified publisher accounts into a private Discord channel every 5 minutes;
  the reader fetches that channel once per run (bot token, REST only, newest-first, ≤ 800 messages,
  6 h window) and serves `r/<sub>` / `u/<account>` listings from it in the exact dict shape the
  JSON / redlib parsers produce — `items()`, `program_post()` and `community_codes()` are untouched.
- **Zero-waste rule kept.** Reddit is still consulted only when X or a primary API missed; when it
  is, a served target costs 0 fleet requests. A target without a record in the window (dormant
  `u/ZZZ_Official`, `u/AnantaOfficial`) falls back to the old chain exactly as before.
- **Fail-safe.** Only status `ok` serves a listing. Unset, HTTP 401/403/404/429, stale (newest
  record older than `INTAKE_STALE_SECONDS=1800`), empty, or messages whose `content` comes back
  empty (Message Content Intent missing) all mean "old chain", with the reason on one step-summary
  line (`📡 reddit intake: …`). Freshness is measured on relay records only, so other bots sharing
  the channel never vouch for a silent relay. `INTAKE_READER=shadow` reads and reports without
  deciding; `off` never reads.
- **Activation = the same two settings as News-Express**, passed through `GE_SECRETS_JSON` /
  `GE_VARS_JSON` (no workflow edit): secret `DISCORD_BOT_TOKEN`, Variable `INTAKE_CHANNEL_ID`.
  Nothing changes until both exist.
- **Why.** Reddit retires RSS on 2026-11-13, removes unregistered access on 2027-01-12 and is
  moving to a logged-in-only site (Q3 2026 shareholder letter); the Developer Platform path is the
  one that survives. Records carry `flair` and `distinguished`, so the official rule
  (`_is_official_subreddit_post`) is unchanged.
- **Relay 0.0.7 (same day): the relay is the complete source.** Every record message also carries
  `record.json` — the untrimmed record (full body, every media URL, the crosspost parent) — which
  the reader fetches from Discord's CDN only for cut records and crossposts (≤ 10 per run, no
  token). The relay looks at each delivered post again (~10 min, 30 min, 2 h, 6 h) and writes
  batched `v: 2` update messages: a post the re-check shows removed or deleted leaves the
  listing, one first shown filtered and later approved enters it; an edited body arrives as a
  re-sent record (`revision` ≥ 2) that supersedes the first. Re-check messages count as relay
  liveness (a quiet relay is `empty — relay alive`, not stale). With that, the redlib /
  reddit.com / Arctic fleet is a fallback only; the vxreddit/embedez/embeddit video proxies stay.
- **Relay 0.0.8 (same day): 1:1 with the old chain.** Re-checks now run at ~5 min, 30 min, 2 h,
  6 h and 24 h; a post first seen filtered/removed and later approved is re-sent complete (the
  reader's 6 h window may have lost the first record). Entries whose record is complete
  (`relay_complete`) are never passed to `resolve_post()` — `items()` and `program_post()` serve
  them from the record alone, so a relay-served game costs zero redlib / reddit.com requests even
  for title-only posts; cut records keep the old-chain fill-in. (A publisher-comment follow-up
  was prototyped and dropped the same day at the owner's request — relay entries keep
  `comments=[]`.)
- Covered by `tests/test_reddit_intake.py` (real records from the first live day: gallery, video +
  poster, inline images, YouTube link, gif, truncated body, `\_` escapes, shared-channel noise,
  paging, every status, `items()` for a publisher-account game and for Wuthering Waves; 0.0.7
  updates, `record.json` completion and bounds, edits, approvals; 0.0.8 complete records,
  no-resolve `items()` / `program_post()`; News-Express round-107 cross-check: a post approved
  from the mod queue hours after creation is a plain new item here — Game-Express keeps no
  Reddit hold memory, so the News-Express restore rule is not needed and must not be ported).
- **2026-11-03 fix: one channel read per run, also under concurrency.** The first two production
  runs on this code (#3925, #3926) showed `intake: 7 ok / 5 fail` with five `HTTP 429` at the same
  instant while the summary said `relay ok`: the codes pass gathers the six `reddit:<sub>` sources
  concurrently, every caller found `_result` empty and started its own paging loop, Discord
  rate-limited the extras, and those callers fell back to the old chain (`reddit: 6 ok`) — the
  relay-first rule silently lost for codes on every run. `IntakeReader.fetch()` now serialises the
  read behind an `asyncio.Lock` (double-checked, so late callers reuse the cached result), and a
  page request retries once after 1.5 s on 429 / 5xx (401 / 403 / 404 still stop at once).
  `tests/test_reddit_usecases.py` uc9 reproduces the race with a fetcher that yields to the loop
  and asserts one channel read, zero fleet requests, six served targets.

## 2026-11-02 — Beta: translation removed; CN shown as CN; source order

- **Glossary build removed.** The `build-glossary` command, its workflow, module, and glossary data
  files are gone.
- **No CN→EN translation.** The glossary lookup and the EN←CN value and placeholder merge are gone.
  When only CN changed, the card shows the CN text with a note.
- **Source order.** nanoka is primary. When nanoka is silent: Encore (WuWa) second, Gachabase third.
  An incomplete Gachabase kit still does not post.
- **Diagnostics.** When every image candidate is rejected, the log records each URL and reason.
- **Test-named items.** A source item named with "Test" posts with a placeholder warning.
- **Coverage gap.** Six tests whose only subject was the EN←CN merge were removed. Hotfix,
  SvelteKit, WuWa baseline and legacy-state paths lost their test coverage with them.
- **Not verified live.** No dry run was done for this change.

## 2026-11-01 — Beta: per-item probe when the changelog is blocked

- **The 403 gap is closed in code, pending one live run.** With the gachabase changelog blocked, the
  card used to see only listing-changed items, so real 3.4.2 entries (Pyrois, Seth, Caesar, Bangboo
  54024, Drive Discs 34300 and 34400) were missed. `_probe_listing_changes()` now compares every
  listed item's detail between the previous build and this one, with icon and image keys ignored.
- **Own cap.** `BETA_PROBE_MAX_REQUESTS = 400` per blocked revision, separate from the run-wide
  `BETA_MAX_REQUESTS`. The result is saved on the revision record (`probe`), so a deferred revision
  does not re-probe. Items already delivered are skipped.
- **Stated, not silent.** The run summary says `per-item probe compared N items (U unreadable)`, or
  `checked X of Y items` when the cap is hit.
- **Not verified live.** The sandbox cannot reach nanoka from the bot's runtime, so the probe is
  covered by offline tests only. Check the next blocked-changelog run for the probe count and for
  any unexpected cards from churn in the detail files.
- Covered by `test_probe_view_ignores_art_keys_but_not_game_text` and
  `test_probe_finds_changed_items_by_detail_and_counts_unreadable_sides`.

## 2026-11-01 — Beta: ZZZ 3.4.2 card polish (subtext, placeholder names)

- **A CN/CHS source note stays subtext.** The `-# 🌐 Values synced …` line on an equipment diff was
  wrapped as a `[NEW]` bullet, so Discord printed the `-#` marker inside the bullet. `_tagged()`
  keeps `-#` lines as subtext.
- **A test name is never published as a rename.** The live Beta page for W-Engine 14166 carries the
  literal effect title `Robin Test Engine`. The card printed `Effect renamed from ~~~~ → **Robin Test
  Engine**`. `_real_effect_title()` treats a `Test` placeholder as no title; a real new name reads
  `Effect name is now **…**.`
- **Mixed-build note reads cleanly.** "this hotfix … more churn than a hotfix" became "this patch …
  more churn than a typical hotfix".
- Not changed: the `/w-engines/14160/14160/beta` link. It is gachabase's own canonical form for an
  unnamed item (its 3.4.2 changelog links the same URL).
- **Known gap (closed by the next entry):** when the gachabase changelog returns 403, the card uses the listing
  fallback and can miss real 3.4.2 entries (Pyrois, Seth, Caesar, Bangboo 54024, Drive Discs 34300
  and 34400).
- Covered by `test_feature5_diff_lines_never_render_empty_bold_or_a_literal_subtext_marker`.

## 2026-10-30 — Beta: moving the beta channel no longer silences the feature

- **Adding `DISCORD_WEBHOOK_BETA_<GAME>` after beta had been posting into that game's news channel
  used to stop beta posting.** The stored route fingerprints the destination it delivered to, and a
  mismatch was treated as an unfinished migration: every later run reported
  `destination changed; review beta state before posting` and posted nothing until the state was
  edited by hand. That protected a half-posted card, but it also silently muted a deliberate move —
  and moving beta out of the news channels is a normal, documented thing to do.
- **Now the move is adopted.** `beta._unfinished_deliveries` asks the only question that matters:
  is any earlier batch still half-posted? If nothing is pending, the next card goes to the new
  destination and the run summary records it —
  `ZZZ beta: destination changed — new cards post to DISCORD_WEBHOOK_BETA_ZZZ`. The stored route is
  updated, so the message appears once.
- **The real hazard still stops.** With a half-posted batch (its pages already sitting in the old
  channel), the move is held and reported as
  `destination changed while 1 delivery is unfinished; reconcile it before posting to the new
  channel`, because retrying there would split a single card across two channels. Unchanged.
- Covered by `test_feature5_a_deliberate_destination_move_is_adopted_not_muted`, and documented in
  `docs/CONFIGURATION.md` (beta settings) and `README.md` (routing).

## 2026-10-30 — Beta: direction follows the kit, and mixed-build revisions say so

- **A number going down is not automatically a nerf.** `[BUFF]` / `[NERF]` now follow what the
  change does in play: a cheaper Ultimate, a shorter cooldown, a shorter charge time or an easier
  trigger requirement is a **buff** even though the number fell, and a rising cost is a **nerf**.
  Where the tag reads backwards against the number, the card says why —
  `**[BUFF]** Max Energy: ~~140~~ → **130** *(cheaper to use)*`,
  `**[NERF]** Cooldown: ~~16s~~ → **17s** *(the skill comes back later)*`.
- **What cannot be reasoned about is not guessed.** A threshold, a duration, a stack count, a
  range or a chance can move either way in play (a higher Anomaly Mastery threshold is harder to
  reach; a higher HP threshold triggers a shield sooner), so those are reported as a plain
  `[CHANGED]` with no direction and no invented explanation. A name, reaction, keyword or type swap
  is also `[CHANGED]`; prose that changed with nothing functional behind it stays `[TEXT FIX]`, and
  a rewrite that moves several fragments at once (`Grants a shield to the whole squad` → `Gives a
  shield to the entire squad`) is read as prose rather than as a renamed skill.
- **A revision that mixes two builds carries a caveat instead of reading as settled.** On
  2026-10-30 Hoyo pushed 3.4.2 material into the ZZZ 3.4.1 hotfix 19997538, and both the changelog
  and the tracker's own news comment said so. Two game-agnostic signals now put one line under the
  patch header: the changelog flagging itself (`Partial data`, `Mixed data`, `Datamined`, `take it
  with a grain of salt`, … — a generic “values may change” beta banner is not a flag), or a hotfix
  that renames or adds far more blocks than a hotfix normally
  does. Either way the note names the reliable part — *“the point values below are the part to
  trust; renames and new mechanics are provisional”* — and the run summary records it, so a card is
  never silently presenting another build's data as final.
- **A retirement is one statement in every diff path.** Lines dropped inside a changed block are
  now stated once (`Removed from this revision — ~~excerpt~~` plus a count), the same way a whole
  retired block already was, and a renamed block no longer prints "Renamed from …" twice.

## 2026-10-30 — Beta: released kits are diffs, and the card explains itself

- From the second post of a revision onward a beta card is a **diff**, not a re-print. A revision
  that touches an agent, weapon or disc already in the live build is compared with the build
  players run, so the card carries only the values that moved (`~~old~~ → **new**`, tagged
  `[BUFF]` / `[NERF]`), a new skill or mechanic as `[NEW]`, and wording-only edits as `[TEXT FIX]`.
  Measured on the captured ZZZ 3.4.1 Rev. 19997538 agent: **2 messages / 7,641 characters** as a
  full kit versus **1 message / 1,579 characters** as a released-kit diff.
- **A diff card explains itself before it lists anything.** The paragraph under the header is
  prose a person would write: a verdict (`comes out ahead` / `is toned down` / `is rebalanced` /
  `is renamed … rather than rebalanced` / `gains new material`), where the movement lands
  (`most of the movement is in Deathless Revival and Life Severing`), what arrived
  (`[Burning Attack] is new here`), and what was left alone (`The other 14 blocks are untouched and
  read exactly as they do on the released 3.3 kit.`). It only states what the diff measured:
  `and nothing was nerfed` needs every measured number to have risen, an unreadable value keeps it
  silent, and a revision that is mostly renames says so
  (`**Note:** this is largely a terminology pass …`). A full kit with no comparable baseline keeps
  a neutral voice (`Nothing is marked as up or down`), so a snapshot never reads as a buff. Revised
  weapons and discs get one sentence in the same voice, and the paragraph costs no request.
- A retired skill, node or line is stated once — `**[CHANGED]** Removed from this revision —
  ~~excerpt~~` plus `(+N more lines no longer published)` — instead of re-printing everything that
  disappeared, so a later post gets shorter rather than longer.
- A retained snapshot that can no longer be compared (no full-content digest, a clipped baseline, a
  changed provider) is rebaselined against the released build instead of becoming a "full current
  kit" card. Nothing moved against the released build means **no card** for that item, reported in
  the run summary; an item the live build does not serve yet keeps the labelled full snapshot, and
  Encore-shaped WuWa data is never diffed against a nanoka live build.
- Bounded: one extra read per item, only when no trustworthy baseline exists, only while the run
  keeps 8 requests of headroom — otherwise the item is deferred to the next run instead of being
  re-printed whole.
- When GachaBase answers 403 to every route, the SvelteKit `/changelog/beta/__data.json` stream is
  parsed instead (it also carries the display names the page omits), the per-build listings are
  diffed so new or renamed items are still found, and the run summary states the narrower coverage.
  A just-posted revision is re-read at most twice inside three hours for entries its first page did
  not list, and the summary says when the changelog listed more items than the card delivered.
- A title is never a key, an `ID <n>` placeholder or a CJK string in an English card: the human
  token is mined from an engine identifier (`Avatar_Female_Size02_Robin` → `Robin`), and with no
  English name at all the CN/CHS name becomes a marked note under `W-Engine (ID 14166)`.

## 2026-10-29 — Timing phrases, reveal dedup and edit safety

- Read the HoYoverse reminder form `The game will be updated and maintained at <date> (UTC+8)`
  (`maintained`, no "maintenance" noun) and windows whose end is only a clock
  (`begins at 06:00 (UTC+8) and ends at 11:00 (UTC+8)`, including the midnight case). End-only
  sentences about events or compensation still never become a maintenance start.
- Resolve a clock-only extension (`extended to 14:00 (UTC+8)`) on the notice's own day, and adopt
  the replacement date of a reschedule that quotes the abandoned window. `will not be postponed`
  is not a postponement.
- Detect the legacy Kuro separator `Profile Reveal: <epithet> — <character>` again, alongside
  `Profile Reveal |`, and read form-suffixed names (`Rover: Aero`, `Yangyang: Xuanling`) as one
  character per base name, so a second form of a known character cannot ping twice.
- Collapse a *corroborated* full-name alias of the same reveal inside a 12-hour window
  (`Agent Record | Evelyn` then `Agent Record | Evelyn Chevalier`) so one Agent pings once. A
  shared word is not evidence: `March` / `March 7th`, `Saber` / `Saber Alter` and `Herta` /
  `The Herta` stay separate characters.
- Hold a backstage CMS edit instead of publishing a truncated card when re-attaching a retained
  reveal mention now needs a continuation page or no longer fits.
- Accept trailing-slash and `/watch/` YouTube player URLs when rendering the visible watch link.
- Turn on character-reveal mentions with exactly two settings: `NEWS_REVEAL_PING` (the switch)
  and `PING_NEWS_REVEAL` (one role list covering every game). The per-game
  `PING_NEWS_REVEAL_<GAME>` overrides and the `PING_REVEAL` aliases are gone.
- Report the observed state-persistence outcome as its own run-summary section
  (`committed and pushed` / `no staged changes observed` / `failed` / `cancelled` / `not confirmed`),
  so a run that posted but did not persist is visible without reading the job log. The summary is
  never written into the repository: `polishing and refining/` stays operator and agent notes, and
  the every-5-minute monitor still commits only `state/state.json` plus the announcement id.
- Credit the launcher-API documentation the two launcher adapters were written from
  (DynamiByte's HoyoPlay and Wuthering Waves endpoint notes, and the WuWa research they build on),
  and pin those credits in the documentation-hygiene test.

## 2026-10-29 — Follow-up regression guards

- Exclude non-official and Miliastra-authored reveal candidates, recognize quoted Star Rail series without a pipe, and exclude YouTube privacy-enhanced embedded videos. Tests are requirement-derived reconstructions, not historical accuracy evidence.
- Add explicit-timing milestone boundary and persisted-restart tests across all six configured games. Make workflow summary-output failure best effort without hiding persistence failures.

## 2026-10-29 — Optional character reveal mentions

- Add default-off, dedicated role mentions for recognized official-news character reveals; exclude recognized video and other non-reveals, deduplicate retained characters and the same publication minute, and preserve pings in different minutes. Detection is heuristic, not guaranteed for unknown formats or incomplete historic rosters. See configuration for limits and ambiguous-delivery handling.

## 2026-10-29 — News YouTube watch links

- Render verified YouTube player, watch, shorts, live and short-link media as a visible canonical YouTube watch URL in the existing article position. Preserve numeric start offsets; leave non-YouTube media fallback links and playable native videos unchanged. No unrelated YouTube video is inferred when the original source does not provide one.
- Add offline coverage for the HSR player URL, all configured games, both timestamp and expanded-page settings, source immutability, untrusted hosts and non-YouTube/native media.

## 2026-10-29 — Maintenance timing safeguards and actionable persistence summary

- Parse labelled maintenance ranges before single timestamps, including explicit end dates and supported cross-day / dual-offset ranges. Reject invalid offset minutes.
- Recognize supported extension and TBA postponement notices; retain official timing evidence across maintenance-only runs and route-compatible peer merges. Suppress cadence estimates while a recognized postponement is active, and allow newer authoritative reschedules. A delay with no recognized notice cannot be inferred automatically.
- Permit bounded silent timing corrections through the active window independently of the six-hour media-upgrade window and its retry budget. Preserve Kuro `bg_hash` as a corroborating signed-URL renewal binder.
- Report the workflow's observed state-persistence result in the run summary; include regression tests for persistence and failure paths. The Twitter video-size change remains separate from this repository.

## 2026-10-27 — Redlib Tier-1 fleet expansion (24 → 27) and inline-video / crosspost media parity

- Expand `DEFAULT_REDDIT` from `24` to `27` entries (`0` deletions) by adding three verified working clearnet Redlib instances to Tier 1: `https://r.naa.gg` (`Nachtalb/redlib` GraphQL engine), `https://redlib.thepixora.com` (`PR #603` GraphQL comments patch), and `https://redlib.r4fo.com`, while explicitly excluding `https://redlib.cow.rip` (Cloudflare + custom verification wall).
- Harden `gamexpress/sources/reddit.py` (`redlib_media_to_reddit`, `parse_redlib_html`, `parse_reddit_rss`, `parse_reddit_json`, and `resolve_post`) to extract rich-text inline `/link/<post>/video/<id>/player` and `media_metadata` `RedditVideo` / `Image` / `AnimatedImage` media and unwrap `crosspost_parent_list` / `crosspost_parent` records on Arctic Shift fallbacks.

## 2026-10-25 — CI annotation hygiene, zizmor action pin alignment, and beta post-merge edge-case hardening

- Fix CI & sync-gate error annotations across `uesu/Game-Express` and `uesu/8mqzv4k2n7c` while keeping `runs-on: ubuntu-latest` for automatic runner OS updates: update `actions/setup-python` to `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` (`# v7.1.0`), pin exact `# vX.Y.Z` tag comments on all workflow actions so `zizmor` exits `0` instead of `13`, include `sync_prod.yml` in `python_version_bump.py`, and capture simulated `::error::` workflow commands in `tests/test_smoke.py` with a runner-wide command-leak guard.
- Harden feature-5 (`beta`) post-merge edge cases without touching features 1–4 runtime code: compare CN/CHS vs EN prose percentages as order-independent multisets so clause word order and English ordinals (`1st-Hit` vs `第一段`) never emit false lag notes, preserve immediate retry (`last_poll` unstamped) on transient Discord HTTP failures (`will retry`) and clear stale `paused` markers on resume, surface pure slot-skill renames in `diff_kits`, pack long equipment-only items onto Page 1 alongside the patch header, split HSR `Planar Ornaments Changes` vs `Relics & Ornaments` headings independently, and preserve `ambiguous` circuit-breaker holds across `BETA_FORMAT_EPOCH` peer merges in both directions.

## 2026-10-25 — Beta Prime Formatting Style, active-beta gating, media galleries, and CN/CHS cross-check

- Gate beta discovery against each game's live version cycle (manifest `live`/`hotfix`, version config, and confirmed past maintenance schedules) so finished or already-live betas (e.g. GI `7.1.53` on live `7.1`, HSR `4.6.54` on live `4.6`) skip immediately with zero changelog or detail requests while active betas (e.g. ZZZ `3.4.1`, WuWa `3.8.1`) publish normally. Handle gachabase HTTP 403 / access-denied blocks cleanly without warning spam.
- Upgrade beta Discord Components V2 rendering to Prime Formatting Style across GI, HSR, ZZZ, and WuWa: full game-name patch headers, structured character/equipment metadata headers, synthesized **Kit Overview** summaries, nested `* **[TAG]**` skill bullets with `[REWORK]` slot-rename/rewrite detection, deduplicated inline `**(Keyword)**` definitions, zero `>` blockquotes, zero `*(cont.)*` continuation headers, and clean `-# <Game Name> <Version> Beta • Page n/N` footers.
- Strip client markup and unresolved formula placeholders across all namespaces (`<IconMap:...>`, `<size=...>`, `<SapTag=...>`, `<te href=...>`, console/fallback layout tags, `{0}`/`#{...}`/`{CAL:...}`), resolve verified `static.nanoka.cc` character/weapon/LC/W-Engine art plus multi-item galleries (6-icon HSR Eidolons, Planar Ornaments, Relics, Artifacts, Drive Discs) with persisted gallery locks, cross-check `/zh/` when EN lags behind CN/CHS, and bump `BETA_FORMAT_EPOCH = 2` for a one-time state reset across protected production records and peer merges. Features 1–4 remain untouched.

## 2026-10-25 — Encore secondary beta API backup

- Extend the existing current-build WuWa character/weapon fallback with Encore's documented legacy `https://api.encore.moe/en` server after an unusable primary response. Both endpoints' current beta metadata and normalized Lily/Lullaby output were compared directly.
- Keep each server's metadata/detail/metadata reads together, exact version/ID and batch checks, and three-call reservation per server inside existing local/shared budgets (at most six Encore calls per item). Healthy nanoka adds no Encore traffic; successful primary Encore adds no backup traffic. Retain prior delivery, snapshots, images, feature isolation, settings and dependencies.
- Add two offline regressions for recovery parity, invalid/unavailable/changing responses, request bounds and durable settlement. Assess additional asset references without wiring unrelated placeholder artwork or unverified release data into beta cards.

## 2026-10-25 — Gachabase HTML revision discovery

- Fix a live response-format mismatch: gachabase returns server-rendered HTML to the monitor, while the original parser accepted only Markdown. Read both formats so changed existing IDs are discovered instead of silently falling back to manifest-new IDs.
- Preserve revision order, dates, categories, same-item diff links and explicit quiet markers; ignore scripts/styles, navigation and foreign links. Warn on unreadable changelogs. No extra HTTP calls, dependencies, settings or changes to features 1–4.
- Add a reduced public-layout fixture and offline regression; recheck live GI/HSR/ZZZ changelogs and nanoka/Encore rendering without Discord writes.

## 2026-10-25 — Future Encore build transition coverage

- Verify a synthetic 4.0 resource-version transition, stale fallback hold, matching retry, valid cards and durable quiet settlement. Clarify that released characters remaining in the Encore beta catalog are not automatically new beta characters. No runtime, configuration or benchmark behavior changed.

## 2026-10-25 — Content-driven beta pages without display truncation

- Support beta batches with five, ten or more pages according to readable content. Split long equipment effects instead of truncating them, render every parameter row and preserve all changed/removed skill, stat and equipment lines. Remove the prior compact-diff display caps; source request/item budgets and bounded snapshot retention remain unchanged.
- Split oversized whitespace-free text with guaranteed progress, including long character introductions/stat blocks. Continue equipment with labelled headings, retain source links and show each equipment image once. Every page independently validates; pings remain first-page-only.
- Add offline regressions for 5/12/21-page delivery, failure/restart after ten confirmed pages, durable page IDs, final-only settlement, complete output across all four games and bounded lossless token splitting. Changed partial payload signatures still require reconciliation; no saved IDs are cleared.

## 2026-10-25 — Encore beta API fallback for WuWa

- Correct the earlier research-only assessment: Encore’s frontend/API support explicit `?v=Beta`, omitted from the supplied OpenAPI export. Confirm Hsin and Suoming details plus current beta metadata and capture relevant public API fields for offline tests.
- Use Encore only for missing/unreadable current nanoka WuWa character/weapon details, with exact resource-version matching, stable metadata before/after, item-ID validation and existing local/shared request bounds. Link fallback items to Encore beta pages, retain provider/build metadata, and suppress cross-provider inline direction. Historical discovery remains nanoka-driven; no new settings or dependencies.
- Render published Lv.10 skill values, six chain nodes, stat bonuses, explicit Lv.90 properties and labelled weapon refinement values. Retain unavailable-value labels and existing image validation/locking. Document active-source credits and the observed API contract and limits. Earlier dated research conclusions below are historical and superseded by this live verification.

## 2026-10-25 — Truthful bounded beta comparisons and source credits

- Add a full-content digest alongside bounded readable snapshots. Unchanged long descriptions no longer produce false cards; changes beyond the stored text limit produce a labelled full current snapshot. Legacy records without a full digest rebaseline once without invented before/after values.
- Preserve removed stat/equipment lines when a replacement block has fewer new lines. Add failing-before-fix regressions, including persisted state and payload validation.
- Restructure credits around active sources, tools and research references; document the confirmed Game/News development and production repository map. Encore remains a research reference because its supplied API contract lacks beta revision history.

## 2026-10-25 — Live beta equipment schemas and restart-safe batches

- Capture current public Light Cone, relic, Genshin weapon and WuWa weapon fields in offline regressions. Handle HSR list-based promotion stats, substitute equipment parameters, normalize source formatting tags and nested localized equipment names, and display WuWa percentage units correctly. Label missing source parameters instead of inventing values.
- Preserve an unfinished beta source build across manifest advances. Persist a payload signature with page progress; hold changed or legacy unsigned partial payloads and conflicting peer signatures for operator reconciliation. A changed candidate batch or newly quiet source cannot silently bypass a partial delivery.
- Existing default-off routing, five-second page pacing, image preflight, and schedule/codes/news/maintenance behavior remain covered by the repository suites. Live source reads are separate from offline fixture evidence; no Discord posting is part of these checks.

## 2026-10-25 — Enabled-beta full-pipeline harness and safe multi-page hand-off

- **Full enabled-feature harness (`gamexpress/beta_harness.py`, `gamexpress/__main__.py`, `tests/test_smoke.py`):** replace the earlier renderer-only interpretation of `python -m gamexpress benchmark --beta-enabled` with a deterministic **actual `BETA_ENABLED=1` monitor pass**. It covers all released beta games (GI, HSR, ZZZ and WuWa) through manifest/changelog or manifest fallback discovery, each namespace parser, character + weapon + relic/echo baselines, image preflight, Components V2 validation, webhook delivery, state settlement, retained revisions, deduplication and an explicit quiet revision. The JSON report separates this semantic evidence in `beta_enabled_fixture.pipeline` from the eight supplemental renderer microbenchmark rows in `render_microbenchmarks`.
- **No production mutation hidden in the test:** the harness has in-memory fetcher/webhook/state collaborators and exposes their fixture-call and state-save counts. It asserts **zero live** source requests, Discord posts and physical state writes while still testing state-save boundaries; it never mutates process environment or production feature settings.
- **Five-second multi-page beta pacing (`gamexpress/beta.py`, `gamexpress/runner.py`):** after every successful beta page, production now waits exactly **5 seconds** before the next unsent page. It persists the successful message id before that wait, adds no trailing delay after the final page, and never adds a resume-boundary delay before a page that was already pending from a previous run. `Ctx.sleep` is an optional injected async collaborator, so offline tests record intended delays rather than waiting in real time. Targeted coverage proves happy-path placement/count, failed and ambiguous first-page no-delay holds, and resumed-page behavior.
- **Ambiguity and identity edge hardening (`gamexpress/beta.py`, `gamexpress/beta_harness.py`, `tests/test_smoke.py`):** an indeterminate Discord beta POST is now a persisted circuit breaker across later scheduler invocations, not merely an in-run warning: it cannot resend page one until an operator reconciles that batch. Candidate and snapshot state now preserve item role as part of a key only when needed, so an upstream character, weapon, and relic sharing one numeric id cannot alias an art lock, baseline, or bounded probe. The full enabled harness and targeted regressions prove both cases.
- **Source review boundary:** the supplied Encore v2 OpenAPI reference remains documented but is not added as a beta poll source because its current-resource contract still lacks a documented beta/history cursor. The structured nanoka manifest remains the safe revision authority, including explicit numeric WuWa singular-path fallbacks. The broader Reddit/Twitter material was audited separately; it does not justify changing Game-Express beta source priority or touching private monitor repositories from this branch.

## 2026-10-25 — Beta revision-diff hardening: full-kit baselines, hotfix-safe build walking, exact inline values, and quiet-revision safety

- **Real retained-kit diffs (`gamexpress/beta.py`, `gamexpress/models.py`, `gamexpress/cards.py`, `gamexpress/state.py`):** save a bounded readable-kit snapshot only after a successful card batch, then compare the next static build block-by-block. Changed output now keeps source wording around inline value diffs such as `~~**200%**~~ → **240%**`, carries full-kit and revision-diff links, reports additions/removals/renames/reclassification safely, and emits `[BUFF]` / `[NERF]` only where the before/after value and an unambiguous mechanic rule establish direction. Everything ambiguous remains `[CHANGED]`; text-only edits remain `[TEXT FIX]`; cold starts are full snapshots rather than fabricated diffs.
- **ZZZ 3.4.1 hotfix resilience:** walk `manifest.available` builds in order rather than jumping from a known revision to `latest`. A blank `v3.4.1 Rev. 19850203` changelog heading rechecks only manifest-new and previously snapshotted IDs, so a Sunbringer hotfix still yields a source-linked revision card without a scan of every agent. A generated fallback link uses the same documented `prev=beta_3.4.1_19842923&cur=beta_3.4.1_19850203` shape when a blank heading supplies no entry URL.
- **Quiet and bounded state semantics:** an explicit upstream `No tracked changes detected` build advances silently with no empty Discord post or detail/media GETs; a cold opt-in still posts the currently-new beta reveal once. Bounded batches retain per-batch message IDs plus processed-item keys, resume the next item batch without duplicate pages, and only advance the source-build cursor once every deferred item has settled. Media fallback candidates are preflighted and then image-locked exactly once.
- **Full-text/value parser cleanup:** HSR `#N[i]` templates now substitute the published skill parameters (and clearly flag a genuinely unpublished parameter), GI `F…P` formats render as percentages instead of raw ratios, WW `{0}` chain placeholders resolve from their supplied values, ZZZ stat tables are attached to their matching skill, and mechanic definitions sit directly under the skill that invokes them.
- **Offline verification:** add six targeted regression tests to the existing beta suite (now **30** feature-5 test functions): blank-hotfix revision walking with a truthful inline value diff and generated source link; explicit quiet revision with zero kit/media reads; HSR parameter substitution plus structured numeric diff markup; a hard request-budget check that reserves both detail and media preflight calls; a multi-game assertion that `BETA_MAX_REQUESTS` is one feature-wide ceiling rather than a per-game multiplier; and a dry-run full delivery/settlement pass across GI / HSR / ZZZ / WuWa. All fixtures remain offline.
- **WuWa manifest-fallback delivery (`gamexpress/beta.py`):** preserve each internally generated manifest candidate's explicit numeric id before parsing source URLs. This closes the singular `ww.nanoka.cc/character/<id>/` / `weapon/<id>/` URL edge case that the gachabase-style plural URL extractor could otherwise drop silently; new WuWa characters, weapons and echoes now take the same bounded fallback/detail/delivery path as GI / HSR / ZZZ.
- **Enabled-feature benchmark coverage (`gamexpress/__main__.py`, `tests/test_smoke.py`, docs):** `python -m gamexpress benchmark --beta-enabled` now creates a separate in-memory `BETA_ENABLED=1` / `BETA_GAMES=genshin,starrail,zzz,wuwa` setting, renders and validates new-kit plus retained-baseline revision cards for **GI, HSR, ZZZ and WuWa** (8 timed cases / 16 current payloads, including one gallery per character/item), and records zero source HTTP, Discord webhook and state-write activity. The standard 12-case default-off news/parity benchmark is unchanged. The supplied Encore API v2 reference was assessed but is intentionally not polled: its published current-resource schema lacks a documented beta/revision history contract, so nanoka remains the safe manifest-driven WuWa source.

## 2026-10-24 — Beta kit & revision-diff cards (feature 5, off by default), dedicated per-game channels, and bounded beta polling

- **Beta kit & revision-diff cards — feature 5 (`gamexpress/beta.py`, `gamexpress/cards.py`, `gamexpress/models.py`, `gamexpress/config.py`, `gamexpress/state.py`, `gamexpress/runner.py`, `gamexpress/__main__.py`, `config/games.json`):** an independent, **off-by-default** feature that publishes a game's beta revision to that game's own channel as Discord Components V2 cards. One batch per new revision contains (1) a full kit overview for every character that is **new** in the beta version — every skill with its numbers, the mindscape / constellation / resonance chain, and the mechanic glossary the kit references; (2) the new weapons, W-Engines, light cones, disc drives, relic sets and echo sets, each as its own block; and (3) the older characters a revision touched, tagged `[CHANGED]` with a link to the before/after diff. Long kits split automatically into sequential containers labelled `Page n/N`, each independently inside Discord's 4,000-character and 40-component limits, and only the first page ever carries a role mention.
- **Opt-in, per-game, and scoped to games that have shipped:** `BETA_ENABLED=1` is required, `BETA_GAMES` defaults to the four released games (`genshin`, `starrail`, `zzz`, `wuwa`) and `all` resolves to the same four — **Honkai: Nexus Anima and ANANTA are excluded until they launch**. Routing is dedicated (`DISCORD_WEBHOOK_BETA_<GAME>` > `DISCORD_WEBHOOK_BETA` > `DISCORD_WEBHOOK_NEWS_<GAME>`) with no catch-all, mirror or `FORCE_WEBHOOK` fallback, so enabling it can never leak a beta card into a schedule or codes channel. `PING_BETA_<GAME>` > `PING_BETA` is the only source of its ping; `PING_ROLE_ID` is deliberately not inherited.
- **Bounded and polite by construction:** discovery is one small `https://static.nanoka.cc/manifest.json` GET (naming each game's newest revision and the ids new in it) plus that game's beta changelog (`https://<game>.gachabase.net/changelog/beta?lang=en` for GI/HSR/ZZZ; Wuthering Waves has no gachabase site and is driven by the manifest's `new` lists alone), then at most one detail JSON per new entry from `https://static.nanoka.cc/<game>/<revision>/en/<kind>/<id>.json`. `BETA_MIN_POLL_MINUTES` (default `30`) gates re-checks, and `BETA_MAX_CHARACTERS` / `BETA_MAX_CHANGES` / `BETA_MAX_EQUIPMENT` / `BETA_MAX_REQUESTS` (defaults `4` / `8` / `12` / `48`) clamp every run; every value is clamped to a safe range so a typo can never mean "unbounded". Disabled, the feature makes zero requests and writes nothing to `state/state.json`.
- **Initial no-invention guard:** every value is read straight from the database export. A first-seen or otherwise baseline-less changed entry is `[CHANGED]`, never a guessed `[BUFF]` or `[NERF]`; the 2026-10-25 follow-up adds conservative directional tags only after retaining both structured snapshots. Unlocalised backend keys (`TestKey_PlaceHolder`, `Robin_Skill_Normal_Title`, `EquipmentSuit_34300_name`) and the databases' own `missing.webp` placeholder are recognised and dropped, so an unfinished localisation or an unnamed item omits its gallery cleanly instead of posting internal identifiers or a broken image.
- **Image lock — a finished card stops generating traffic:** a splash-art URL resolved for an entry is stored in `state["beta"][game]["locked_images"]` and reused; a locked image is never re-fetched or re-verified.
- **Idempotent, resumable and fail-over aware:** one card set per `(game, revision)`; a later run that sees the same revision posts nothing. A partial delivery resumes from the stored message ids instead of re-posting, an ambiguous Discord outcome is held rather than retried, and `state["beta"]` merges across peers through `State.merge_peer(..., include_beta=True)` so a standby never double-posts. `State.prune_beta()` bounds the new state block (16 revisions, 80 snapshots, 80 locked images per game).
- **Offline test coverage (`tests/test_smoke.py`, `tests/fixtures/beta/`):** 28 new assertions covering default-off behaviour and the opt-in matrix, HNA/ANANTA exclusion, dedicated routing with no catch-all, ping isolation, changelog and manifest parsing, per-game kit builders (ZZZ Lv. 60 stats cross-checked against the database's own rendered block — `HP 8754 / ATK 750 / DEF 706`; HSR Lv. 80 `base + add × 79`; Wuthering Waves Lv. 90; Genshin Impact talents, passives and constellations), equipment rendering, automatic paging and validation, first-page-only pings, budget clamping, revision idempotence, image locking, peer merge, pruning, end-to-end runs with and without a webhook, `validate` diagnostics, and preview-only sample cards. Nothing in the feature is tested against the live network.

## 2026-10-24 — Automated development-to-production repository sync (`sync_prod.yml` + `sync_prod.py`), Redlib fleet expansion (22 → 24), Nitter reserve-seat concurrency pacing, Redlib v0.40.0 video rewrite, and schedule banner cleanup

- **Automated dev → prod repository sync (`.github/workflows/sync_prod.yml`, `.github/scripts/sync_prod.py`, `docs/PROD-REPO-SETUP.md`):** add a gated GitHub Actions workflow (`on: push: branches: [main]` + `workflow_dispatch` with `dry_run`, `skip_ci`, and `target_repos` inputs) and deterministic tree synchronizer that validates the full offline test suite (`compileall`, `gamexpress validate`, `tests/test_smoke.py`, `tests/test_schedule_epithet_and_settled.py`, `tests/test_gachawiki_placeholder.py`, `gamexpress preview`) before atomically syncing the runtime subset (`gamexpress/`, `tests/`, `.github/scripts/`, `config/games.json`, `config/overrides.json`, `.github/workflows/{ci,monitor,python_version_bump}.yml`, `.github/dependabot.yml`, `.github/zizmor.yml`, `.gitignore`, `requirements.txt`, `ruff.toml`, `state/.gitkeep`) to `uesu/8mqzv4k2n7c`. Strictly protects `state/state.json` and `placeholder/`, union-merges `config/program_announcements.json` so live-discovered tweet IDs in production survive alongside new dev entries, excludes dev-only documentation and `sync_prod.yml` itself from production, retries with `git fetch` + `reset --hard FETCH_HEAD` if a 5-minute monitor commit lands concurrently, and falls back to non-workflow file sync with a clear warning if the token (`secrets.PROD_SYNC_PAT || secrets.BUMP_PAT`) lacks `workflow` scope.
- **Redlib fleet expansion & re-ranking (`gamexpress/config.py`, `gamexpress/sources/reddit.py` — `22` → `24` entries, nothing deleted):** add `https://redlib.reallyaweso.me` to Tier 1 (`[2]`, live-verified `200 OK` across `/r/<sub>/new`, `/user/<acct>`, and `/r/<sub>/comments/<id>/` with full multi-image galleries and comments) and `https://redlib.ducks.party` (`v0.40.0`, `200 OK` `/r/<sub>/new` listing with inline gallery carousels) to Tier 2 (`REDDIT_LISTING_ONLY` + `REDDIT_SUB_LISTING_ONLY` so `/comments/` and `/user/` skip it with `0` wasted requests), and demote `https://redlib.vanillax.me` to Tier 3 after live HTTP `200` `"The backend server is having issues"` error responses, keeping Reddit strictly behind Official APIs and X/Nitter.
- **Nitter reserve-seat concurrency pacing (`gamexpress/sources/twitter.py`):** bound simultaneous in-flight requests to batch reserve seats (`idx >= needed`, such as slot 3 `nitter.meowing.monster` when `needed == 2`) across concurrent game tasks via `NITTER_RESERVE_PARALLEL = 2` (`self._reserve_sem`). When all 6 games run in parallel, `nitter.cf` and `xitter.cf` execute at full 6-way speed (`~540 ms`) while at most 2 games probe `nitter.meowing.monster` concurrently — preventing the 6-request simultaneous burst that triggered `HTTP 429` on `/HonkaiNA/rss` and `/Ananta_EN/rss` and cancelling the remaining queued reserve tasks as soon as the primary quorum answers, while pacing all 6 games cleanly (2 at a time) if a primary seat fails.
- **Redlib `v0.40.0` `/vid/<id>/<CMAF|DASH|HLS>/<res>.mp4` URL rewrite fix (`gamexpress/sources/reddit.py`):** normalize `/vid/<id>/CMAF/1080.mp4`, `/vid/<id>/DASH/720.mp4`, and `/vid/<id>/HLS/720.mp4` (`redlib.mint.lgbt`, `reddit.idevicehacked.com`, `redlib.ducks.party`, `redlib.reallyaweso.me`) to `https://v.redd.it/<id>/<CMAF|DASH|HLS>_<res>.mp4` in `redlib_media_to_reddit()` and extend `UNMUXED_REDDIT_VIDEO_RE` to include `HLS_` so un-muxed Redlib video streams are recognized and upgraded to audio-muxed `vxreddit` / `embedez` streams.
- **Schedule banner `[[...]]` wiki-link cleanup, state healing, and `※ Re-runs:` removal (`gamexpress/sources/gachawiki.py`, `gamexpress/schedule.py`, `gamexpress/cards.py`):** replace `_LINK.fullmatch(value)` in `gachawiki.clean_name()` with inline `_LINK.sub(...)` + HTML entity unescaping + stray `[[`/`]]` stripping so compound wiki annotations such as Genshin Impact `7.2`'s `([[Furina]] & Valeriy)` render cleanly as `Furina & Valeriy`; heal any previously persisted `[[...]]` banner names in `schedule.merge()` and `cards.names()` on the next run even when `wiki_recheck_due()` is throttled or phases are settled; and remove the `※ Re-runs:` line from `cards.banners_block()` across all games while keeping `reruns` in `data["banners"]` so upstream sources, JSON schemas, and sibling debut/rerun ordering remain untouched.

## 2026-10-23 — Official news Quill/HTML inline emphasis, self-labelled URL, multi-op heading/list, and asterisk formatting fixes

- **Quill & HTML inline emphasis, link, list, heading, and literal-asterisk rendering (`gamexpress/textutil.py`, `gamexpress/preview_html.py` — formatting-only; upstream HTML/JSON/APIs/sources untouched):** fix all inline Markdown serialization bugs exposed live on HoYoLAB Genshin Impact article `47174982` (`Monitor #39937163763`) and harden future posts across all configured games (`genshin`, `starrail`, `zzz`, `hna`, `wuwa`, `ananta`): (1) preserve leading/trailing horizontal spaces and blank lines (`\n\n`) per line inside Quill inline runs instead of calling `.strip()` across color-split bold spans (`**Airs on 10/23/2026 at 8:00 AM (UTC-4) >>>**`, `**Take part in the event and get a chance to win Intertwined Fate ×10!**`, `**Event Duration: 10/23/2026 – 10/27/2026 23:59 (UTC+8)**`, `**Results: 10/30/2026**`) and coalesce adjacent `**...**` spans across both Quill and HTML; (2) unwrap bold/emphasis-wrapped self-labelled or visible-URL anchors (`<a><strong>https://…</strong></a>` and Quill `{"link": url, "bold": true}`) into clean bare URLs while closing any surrounding open `**...**` span (`**Twitch:** https://hoyo.link/QnTT3DRQa`), avoiding Discord's anti-phishing masked-link rejection (`[**https://…**](https://…)`); (3) flatten nested bold heading and adjacent bold links into single outer bold spans (`**[>>> Click Here to Participate <<<](https://x.com/…)**`) instead of `**[**…**](url)**`; (4) accumulate consecutive Quill string ops on the active text block so multi-op Quill headings bold the entire heading line and multi-op Quill lists place `- ` at the true line start; (5) lift leading whitespace before opening inline emphasis in `_NewsHTML.handle_data()`, split emphasis cleanly across `<p>`/`<div>`/`<br>` block boundaries and overlapping HTML tags (`<em>`/`<i>`, `<s>`/`<del>`, `<hr>`), and escape literal CMS `*` footnotes/multipliers (`\*`) outside URLs across both Discord payloads and `preview_html.py`. All existing fixture and `benchmark` SHA-256 baseline digests remain bit-identical (`main_baseline_sha256_equal = True`).

## 2026-10-23 — Repository-wide `LF` line-ending normalization and `.gitattributes` enforcement

- **Line-ending parity & `.gitattributes` guard (`* text=auto eol=lf`):** normalize tracked text files to `LF` (`109 / 109` files across `main` and production) so cross-platform checkouts never reintroduce mixed `CRLF`/`LF` diffs.

## 2026-10-23 — Redlib fleet expansion (17 → 22), mitchross/redlib v2.3.6 support, and Reddit parser/trust hardening

- **Redlib fleet expansion & live re-ranking (`gamexpress/config.py`, `gamexpress/sources/reddit.py` — `17` → `22` entries, nothing deleted):** add 5 newly verified live public Redlib instances (`https://redlib.mint.lgbt` on `0.36.0` `0baefabf` Shreddit scraper and `https://reddit.idevicehacked.com` on `0.40.0` `848f3013` leading Tier 1 with `200 OK` across `/r/<sub>/new`, `/user/<acct>`, and `/r/<sub>/comments/<id>/`; `https://reddit.jeremyh.xyz`, `https://redlib.jeikobu.net`, and `https://redlib.vanillax.me` in Tier 2 `REDDIT_LISTING_ONLY`) and demote `https://redlib.privacyredirect.com` to Tier 3 tail after live `403` error responses on `/new` and `/comments/`, keeping all existing hosts intact and keeping Reddit strictly behind Official APIs and X/Nitter.
- **Custom fork HTML support, HTTP `200` error-page rejection, `.onion` filtering, overview self-comment preservation, and flair-spoof protection (`gamexpress/sources/reddit.py`):** (1) extend `parse_redlib_html()` to parse `mitchross/redlib` `v2.3.6` (`redlib.vanillax.me`) standalone `<a class="post_title">`, header-level `<a class="post_flair">`, and `<div class="post_media_preview">` thumbnails while ignoring empty shell blocks; (2) harden `is_challenge_or_error_page()` and `_fetch_listing_on()` against Redlib `error.html` (`<div id="error"`, `<title>Error:`), split-heading `502`/`503`/`504` gateway error pages, clearnet shutdown pages, and non-feed/non-listing HTML bodies so disguised HTTP `200` error pages return `None` instead of consuming `REDDIT_WORKING` quorum slots or short-circuiting the `REDDIT_FEED_TOKEN` chain; (3) strip Redlib `v0.40.0` `.onion` rewrites from extracted `links` and preserve multi-link official overview self-comments when cross-linking earlier threads; and (4) restrict `Item.official` on subreddit fallbacks via `is_verified_reddit_author()` so public user-selectable `"Official News"` / `"Official Media"` flairs cannot spoof single-source `reddit_official` redemption codes on `codeposter.py` while keeping verified publisher/moderator accounts and `schedule` / `program_post` behavior intact. Synchronize `README.md`, `.env.example`, `docs/SOURCES.md`, `docs/SECURITY.md`, `docs/ACCURACY.md`, `docs/CREDITS.md`, and changelog indexes.

## 2026-10-23 — Full 4-feature & 6-game audit fixes and real Wuthering Waves `G153` launcher media support

- **Wuthering Waves (`G153`) global launcher background video & wallpaper support (`gamexpress/sources/kuro.py`, `gamexpress/http.py`, `gamexpress/maintenance.py`):** add `parse_launcher_background()` and lazy `launcher_media()` for Kuro's real global launcher config (`launcher/launcher/50004_…/G153/index.json` → `functionCode.background` → `background/{bg_hash}/en.json`), allowlist Kuro's official `aki-game.net` and `aki-game.com` media CDNs in `_news_media_prefix()`, parse compact `/YYYYMMDD/` upload dates alongside `/YYYY/MM/DD/` and `/YYYY-MM-DD/`, and preserve `0` extra HTTP calls on idle polls and `schedule`/`codes` runs.
- **Cross-version bleed protection, shortlink Tier-2 → Tier-1 upgrades, peer failover sync & override key-art precedence (`gamexpress/maintenance.py`, `gamexpress/state.py`):** tighten `LAUNCH_MEDIA_MAX_BEFORE_S` (`14d` → `11d` for unversioned shortlinks, retaining `-10d` Special Program Friday uploads while rejecting shortened 5-week `-14d` prior Phase II wallpapers), record canonical asset locators observed on earlier versions (`seen_media`) and sync `seen_media` across `State.merge_peer(..., include_maintenance=True)` so stale wallpapers/videos never bleed across version boundaries even across primary → standby failover, permit Tier-2 `.webp` → Tier-1 `.webm`/`.mp4` upgrades within the launch window when HoYoPlay rotates opaque shortlink `bg["id"]` entries, and prioritize `overrides.json` `"image"` pins first in Tier 3 ahead of `program_announcements.json`.
- **Plan resolution, epithet/unnumbered Convene inference, sibling 5★ merge & tweet media deduplication fixes (`gamexpress/maintenance.py`, `gamexpress/schedule.py`, `gamexpress/media.py`):** parse ISO-8601 timestamp strings as well as numeric epochs via `schedule._to_ts()` in `resolve_version_plans()` (preventing `ValueError` on documented ISO overrides); extend `schedule.infer_versions()` to resolve unnumbered/epithet maintenance notices (such as Genshin Impact `Version "Luna II" Update Maintenance Preview`) across both `schedule` and `maintenance` via sibling notices, `version_name` / nearby timestamps in tracked records, `pre`, or `bump_minor(live)`, and to match unnumbered official Convene / Wish posts (such as `@Wuthering_Waves` status `2112740670930604168` `[Nine Deaths, One Unbent Heart] Featured Resonator Convene` seen live in `Monitor #916`) against co-running sibling banner extracts, `version_name`, or active tracked `maint_start_ts` windows (`banner_start_ts` used solely for version/phase matching and never rendered as a clock timestamp); unite co-running official 5★ banner posts within the same phase when they share an identical valid 4★ rate-up lineup (`["Suoming", "Lucilla", "Lynae"]` across Kuro `article/5668` + X `2112740670930604168`, or concurrent HoYoLAB/X Wish-1 + Wish-2 posts even at identical `published_ts`) with zero re-poll or post-age-out churn; default unnumbered pre-release launch notices (`HNA` / `ANANTA`) to `"1.0"`; preserve refined non-cadence `schedule` estimates (`countdown` sources on 5-week / 7-week shifted patches) ahead of generic `+42d` `predict_cycle()` math; and normalize `?format=<ext>` tweet photo URLs in `media._same_file()` while treating `name=large` as smaller than `name=orig` in `media.rank()`.
- **Cross-feature Components V2 button/row guards, pending redemption-code corroboration, upstream credits & repository-wide doc sync (`gamexpress/cards.py`, `gamexpress/codeposter.py`, `README.md`, `AGENTS.md`, `PRIVACY_POLICY.md`, `TERMS_OF_SERVICE.md`, `docs/*`):** enforce Discord's `512`-character link-button URL ceiling (`BUTTON_URL_MAX = 512`) and non-empty `1..5` Action Row validation across `link_button()`, `validate_payload()`, and `news_payloads()` so oversized button URLs never trigger `HTTP 400 Invalid Form Body` across `schedule`, `codes`, `news`, or `maintenance` cards; update `rec["gate"]` cleanly when `pending` code records gain same-family witnesses (matching live `state.json` `OKTCHX26J57Q`), preserve cached `rec["rewards"]`, and carry forward prior `pending` witnesses only when their upstream was unreachable (`None`) on the current poll without overriding active-removal or expiry signals; refresh upstream credits across `docs/CREDITS.md` and `README.md` (`FxEmbed/FxEmbed` replacing pre-rename `FixTweet/FxTwitter`, `torikushiii/hoyoverse-api`, `TwintailTeam/TwintailLauncher` & `TwintailTeam/game-manifests`, `TomyJan/GenshinImpact-Client-Version`, `gengamer.in` & `gachacountdown.online`, `corenting/eddrit`, `dylanpdx/BetterTwitFix`, `status.d420.net`, `Discohook`, `pytest`, `PyYAML`, `reviewdog/action-actionlint`, and full Fandom code + banner attribution); and synchronize all 22 repository Markdown files, changelog index anchors, legal effective dates (`October 23, 2026`), priority/media tables, and `PROD-REPO-SETUP.md` runtime counts with automated CI link/anchor/index assertions. Verified across all 4 features and all 6 games via offline unit/simulation fixtures; live Discord delivery of future patches remains unverified until upstream release windows occur.

## 2026-10-22 — Live maintenance crash hotfix, stage fault isolation, and end-to-end ANANTA/HNA hardening

- **Live maintenance crash fix (`gamexpress/maintenance.py`, `gamexpress/schedule.py`):** filter `None` entries from `ver_extracts` in `maintenance.resolve_version_plans()` and guard `schedule.infer_versions()`, `schedule.needs_program_lookup()`, `schedule.needs_media()`, and `schedule.merge()` against `None` or non-dict records, resolving the `AttributeError` when a classified post has no extractable schedule fields (`extract(game, item) -> None`).
- **Stage & per-game fault isolation + guaranteed persistence (`gamexpress/runner.py`, `gamexpress/schedule.py`, `gamexpress/maintenance.py`, `gamexpress/state.py`):** wrap top-level stages (`schedule`, `codes`, `maintenance`, `news`, `program_announcements.json`) in `_safe_step()` inside `try ... finally` so `state.prune()`, `state.save()`, and `write_summary()` always run even when an intermediate stage errors (preserving already-delivered state and emitting `$GITHUB_STEP_SUMMARY` diagnostics), while suppressing `state.heartbeat()` on `ctx.errors` so standby failover remains accurate; add per-game error boundaries across `schedule.run()`, `maintenance._ensure_inputs_for_games()`, `maintenance._run_game_maintenance()`, and single-article `runner.run_news()` fetches; persist silent news baseline immediately; and harden `State.load()` / accessors + upstream JSON parsers (`launcher`, `hoyolab`, `kuro`, `codes`, `bannerfeed`, `calendarfeed`) against malformed non-dict sub-records while preserving `textutil.news_blocks()` `ValueError` hold semantics.
- **End-to-end `ANANTA` (`ananta`) & `Honkai: Nexus Anima` (`hna`) audit fixes (`gamexpress/config.py`, `gamexpress/__main__.py`, `gamexpress/maintenance.py`, `gamexpress/http.py`, `gamexpress/models.py`, `gamexpress/codeposter.py`, `gamexpress/cards.py`):** expand `MAINTENANCE_GAMES=all` via `ALL_MAINTENANCE_GAMES` (`6` games: `genshin`, `starrail`, `zzz`, `wuwa`, `hna`, `ananta`) so setting `DISCORD_WEBHOOK_MAINTENANCE_ANANTA` activates `ananta` automatically while keeping `NEWS_GAMES=all` scoped to the 5 structured HoYoLAB/Kuro feed games (`DEFAULT_OPTIONAL_GAMES`); add `"ananta"` (`1.0`) to `sample_payloads("maintenance")`; lower official timestamp provenance threshold in `maintenance.resolve_version_plans()` from hardcoded `40` to `schedule.PRIORITY["reddit"]` (`38`) so verified official publisher Reddit posts (`u/AnantaOfficial`, `u/HonkaiNexusAnima`, `u/genshinimpact`, `u/HonkaiStarRail`, `u/ZZZ_Official`) qualify as official pre-install/maintenance timestamps; allowlist NetEase / `ANANTA` media hosts (`easebar.com`, `anantagame.com`, `netease.com`, `163.com`) in `_news_media_prefix()`; and render verified publisher `"reddit_official"` code hits as `Official Reddit` (`verified=True`) while keeping community `"reddit:<sub>"` unverified (`Reddit`) and mapping `"reddit"` / `reddit.com` links accurately across schedule/item provenance labels.

## 2026-10-22 — Reddit & Redlib fleet, Rotation #7 (teapawt TLD expansion + mie.foundation), and live banner/edge-case hardening

- **Reddit & Redlib integration across all six games (`gamexpress/sources/reddit.py`, `gamexpress/config.py`, `config/games.json`):** add ordered `DEFAULT_REDDIT` (`17` entries: `7` active dual-path Redlib hosts first — `redlib.catsarch.com`, `redlib.privacyredirect.com`, `snoo.habedieeh.re` v3.0.0, token-gated `redlib.miningtcup.me` sharing `NITTER_RSS_TOKEN`, `redlib.tiekoetter.com`, `redlib-1.privadency.com`, `redlib-2.privadency.com` — followed strictly last by `10` partial/runner-gated/legacy fallbacks costing `0` requests on healthy runs while omitting runner-refused/challenge/interstitial/broken/alias hosts), `DEFAULT_REDDIT_PROXIES` (`vxreddit.com` → `embedez.com` → `embeddit.deltandy.me` supporting Mastodon v1 JSON, OpenGraph tags, and unfinished v2 `<script id="discord:component-embed">` HTML while prioritizing muxed audio+video), and `DEFAULT_REDDIT_ARCHIVE` (`arctic-shift.photon-reddit.com`). Support optional `REDDIT_FEED_TOKEN` in all `.rss?feed=…`, `.json?feed=…`, and bare `<40-hex>&user=…` variants (`[0] www.reddit.com` → `[1] old.reddit.com` 1-request RSS fast path + circuit-broken `.json` fallback on both `/r/<sub>` and `/user/<acct>`), automatic zero-waste failover on `schedule` (`0` user-feed requests when X + primary APIs succeed), unverified `reddit:<Subreddit>` 2nd-witness corroboration on `codes` across all 6 games (alongside all 6 Fandom wikis including `hna` and `ananta`), `u_<account>` profile-post acceptance, crosspost `selftext` inheritance, OP-comment body/link/image merging across HTML/RSS/JSON, and desktop browser UA parity.
- **Security, credential hygiene & config edge-case hardening (`gamexpress/discord.py`, `gamexpress/http.py`, `gamexpress/runner.py`, `gamexpress/config.py`):** redact live Discord webhook paths across `discord.com` / `discordapp.com` / `canary.discord.com` / `ptb.discord.com` in live error/hold logs (`_redact_webhook`), scrub `user=`, `feed=`, `token=`, `auth_key=`, `key=`, `api_key=`, `access_token=`, and `Bearer` in logs and run summaries, and HTML-unescape `PING_*` / `EMOJI_*` values (`parse_ping`, `parse_emoji`) so pasted `&lt;@&amp;…&gt;` or `&lt;:…&gt;` strings never drop mentions or trigger Discord `400` rejections. Update all documentation, legal policies (`Effective date: October 22, 2026`), `.env.example`, and credits (including **[Arena AI](https://arena.ai/company/about)** · [@arena](https://x.com/arena?lang=en)).
- **Rotation #7 (`DEFAULT_NITTER` 21 → 27 entries, 26 live; nothing deleted):** live-verify all six newly added mirrors across all 8 union handles (`48/48` feeds on `2026-10-22`, `100%` top-tweet ID parity against `nitter.cf`/`xitter.cf`, zero refusals): `https://teapawt.org` (`426 ms` avg on `status.d420.net`, `100%` uptime), `https://xitter.gq` (`450 ms`, `100%`), `https://nitter.gq` (`455 ms`, `100%`), `https://teapawt.net` (`462 ms`, `100%`), and `https://teapaw.org` (`488 ms`, `100%`) from `4cuck/teapawt` (`status.d420.net` commit `145ca9eb`, explicit scraping permission + single-tweet `/<account>/status/<id>/rss`), plus `https://nitter.mie.foundation` from `codeberg.org/shitter/shitter/wiki/Instances` (`rev a75ff9fa14`, independent `shitter` instance with native `t.co` expansion). Keep `nitter.cf` (slot 1), `xitter.cf` (slot 2), `nitter.meowing.monster` (slot 3), and `nitter.miningtcup.me` (slot 4) as the four runner-proven Batch 1 hosts; seat `teapawt.org`, `teapaw.org`, `teapawt.net`, and `nitter.mie.foundation` (`TRIAL`) across Batch 2 (`slots 5–8`) and `xitter.gq`, `nitter.gq`, `nitter.freedit.eu`, `nitter.gravitywell.xyz` across Batch 3 (`slots 9–12`); extend `STATUS_MIRRORS` across `.cf`/`.org`/`.net`/`.gq`; parse `piped.video` YouTube rewrites in `textutil.youtube_id()`; and preserve `card_img/` query parameters in `media.nitter_pic_to_twimg()`.
- **Live upstream banner classification & self-healing fixes (`gamexpress/schedule.py`):** (1) add `channels?` to `DEFAULT_BANNER_RE` and scan both `item.title` and `item.text[:200]` in `classify()` so official ZZZ HoYoLAB notices (`47131668`, `"V3.3 Limited-Time Channels (Phase I)"`) are extracted at priority `50`; (2) recognize fullwidth/Unicode Roman numerals `Ⅰ`/`ⅰ` and `Ⅱ`/`ⅱ` in `PHASE1`/`PHASE2` for official Wuthering Waves Convene notices (`5546`, `5668`, `@Wuthering_Waves` X posts); and (3) self-clear stale `b_phase*_conflict` flags when re-reading an official post agrees via `_same_names()`, and allow `apply_banner_feed` / `apply_gacha_wiki` to fill an empty `phase*_4` slot left `TBA` by a single-post extraction count miss without loosening genuine two-post `"official sources disagree"` locks.

## 2026-10-21 — Optional news timestamps, pre-load/maintenance started cards, and expanded full articles

- **Addition 1 — `NEWS_TIMESTAMPS` (default `0`):** add single-pass `O(N)` render-only conversion (`gamexpress/news_timestamps.py`) of exact TZ-qualified date-times (including bare `UTC`/`GMT` at `+00:00`, explicit offsets, and news `server time` `UTC+8` fallback) into Discord `<t:EPOCH:f>` tags across `genshin`, `starrail`, `hna`, `zzz`, and `wuwa`, with exact `±180`-day yearless resolution around `published_ts`, conservative Dec/Jan rollover without repairing inverted ranges, and strict protection against partial conversion of invalid/ambiguous explicit endpoint zones, invalid/inverted/half-qualified ranges, URLs, code spans/blocks, existing `<t:…>` tags, date-only phrases, and `timeparse.py` schedule extraction. Disabled mode bypasses scanning completely (`0` parser calls, byte-identical output).
- **Addition 2 — `MAINTENANCE_ENABLED` + `MAINTENANCE_GAMES` (default off):** add independent `Pre-Load Started` and `Maintenance Started` Components V2 alerts (`gamexpress/maintenance.py`) routed strictly to dedicated `DISCORD_WEBHOOK_MAINTENANCE_<GAME>` secrets with optional `PING_MAINTENANCE_<GAME>` / `PING_MAINTENANCE`, silent first-enable baseline seeding, separate `preload` / `maintenance` dedup state and peer merge, `official > override > persisted first-observed launcher signal (labelled observed) > cadence` precedence (supporting holiday shifts without inventing HNA cadence or unknown end times), separated version/launch lock vs selected 4-tier media priority so late matching launch video upgrades initial artwork inside `LATE_MEDIA_EDIT_WINDOW_S` (`6 h` / `21,600 s`) while blocking Phase II swaps, corroborated signed Kuro `?auth_key=…` renewal (`MAX_LATE_MEDIA_ATTEMPTS = 3` consecutive failed `PATCH` calls reset on `res.ok`, `MAX_LATE_EDITS = 6` monotonic total succeeded `PATCH` calls, per-run URL check deduplication) with fallback to matching-version artwork or gallery omission and log/summary redaction, and honest state retention when a `PATCH` edit fails.
- **Addition 3 — `NEWS_EXPAND_FULL` (default `0`):** allow opt-in full-article expansion beyond 2 pages / 7,000 characters up to `NEWS_EXPAND_MAX_PAGES = 12` (`NEWS_EXPAND_MAX_CHARS = 120000`, `NEWS_EXPAND_MAX_MEDIA = 120`), validating every page against Discord component/character/gallery limits, preserving source media order, cover dedup, native vs link video behavior, `Page N` labels, and final-container-only buttons, with labelled excerpt fallback. Conservative stop-and-hold recovery is explicitly enabled for official news and maintenance alerts. Existing schedule/code retry behavior remains at the pre-PR baseline (`stop_on_ambiguous=False` by default on `WebhookClient.send()` across `schedule`, `codes`, and CLI callers, while `runner.run_news` — both ordinary and expanded — and `maintenance.run` pass `stop_on_ambiguous=True` so post-dispatch timeouts, socket drops, response-body read errors, or `2xx` responses missing `"id"`, distinct from definite pre-send connection errors, explicit `4xx` rejections, and `429` rate-limit retries, stop after 1 attempt and hold state durably).
- **Independent official news delivery & safe historical migration:** remove cross-feature suppression of Special Program, broadcast, preload, and version maintenance notices in `gamexpress/runner.py` (`run_news`) so schedule extraction/mirrors, codes, official news, and started alerts operate independently with separate stage-accurate reporting (`discovered`, `eligible`, `attempted`, `delivered`, `deferred/error`), while existing legacy `{"status": "posted", "excluded": "schedule"}` entries (such as Monitor #456 `genshin` `47151000`) stay completed in place without historical floods or state resets.
- **Real-world schedule, codes, news & idle-tick hardening:** (1) replay cached `program_announcements.json` seeds (and surface missing-seed notices via `announcement_gap`) when a schedule card still carries an estimated `program_ts` (`"program_ts" in estimated`), replacing sticky countdown estimates with official broadcast air times and media; (2) support Wuthering Waves `is set to begin/air/...`, `Broadcast Time: ...`, `Preview Livestream` / `Preview Live Stream`, `V3.x`, and unnumbered major-reveal X broadcasts in `config/games.json`, `gamexpress/schedule.py`, and `gamexpress/sources/twitter.py` while excluding post-stream `"has concluded"` recap notices; (3) stamp `config/overrides.json` provenance only when an override value or priority actually changes to eliminate 5-minute `state.json` commit churn; (4) strip `<ref>…</ref>` citations, `{{Code|…}}` / `{{Copy|…}}` templates, and multi-line VisualEditor cells in `gamexpress/sources/codes.py` (`parse_fandom`) so cited Wuthering Waves Fandom wiki rows corroborate pending `ogc` codes; and (5) filter malformed non-`http(s)://` CMS media attributes (`<img src="800" />` / invalid Quill embeds) in `gamexpress/textutil.py` across default, `NEWS_TIMESTAMPS=1`, and `NEWS_EXPAND_FULL=1` rendering.
- **Verification & benchmarks:** add `python -m gamexpress benchmark` offline microbenchmark command (reporting exact commit SHA, clean-tree status, Python/platform, fixture sizes across 1-msg / `<=7,000` 2-page / `>7,000` excerpt vs expanded regimes, default-off parser-bypass check, separated mocked protocol counts vs local CPU `median`/`mean`/`p95` µs timings), HTML `<video>` preview support, documentation updates across `.env.example`, `README.md`, `docs/*`, and `AGENTS.md`, and comprehensive offline regression tests covering all features. No workflow edits, dependency additions, state resets, or live Discord dispatches.

## 2026-10-20 — News article-count cap removal

- Remove the global completed-article cap and ten-attempt per-game cap. Each run attempts all discovered eligible unposted articles in publication order; legacy attempt cursor no longer rotates that order. Existing dedup, partial recovery, future/freshness/baseline, media holds, pagination/state-capacity bounds and message limits remain.
- Retire and ignore NEWS_MAX_POSTS_PER_RUN; remove active settings/examples/CLI references. Preserve its burst-control rationale in the follow-up handoff for a possible future reviewed reintroduction, not an active switch.
- Update current setup/testing docs and Discord rate-limit guidance. No webhook/bot migration, pacing algorithm change, state reset, scheduling change or production deployment.

## 2026-10-20 — News GIF MIME compatibility

- Normalize the observed bare `gif` Content-Type only alongside GIF87a/GIF89a signature bytes in the shared bounded news-media reader. Availability and optional dimensions agree; original GIF URLs/animation sources are unchanged across games.
- Pin HSR 47141115 user URL and the exact prefix logged in production #204/#205; simulated transport regressions retain MIME/signature/status/redirect/host/byte guards. Complete user article/list JSON is replayed through discovery, HTML/Quill comparison, exact eight-media rendering and simulated runner delivery/dedup. Complete GIF decode and live Discord delivery remain unverified. No new adapter, source activation, state reset or schedule change.

## 2026-10-19 — WuWa news publication time

- Dedicated Kuro news discovery uses official startTime rather than draft createTime, falling back only when startTime is absent/empty. Existing freshness/future/baseline/dedup controls remain.
- Regression replays exact captured Lucilla 5626 metadata/detail and original five images; offline runner covers delivery, duplicate suppression, silent baseline and future hold. No production state reset is required for the inspected WuWa floor.

## 2026-10-19 — News video cover layout

- Full/paged news with a playable native MP4/WebM no longer prepends a separate listing cover; explicit body images and media order remain intact. Exact cover/body-image duplicates are shown once. Shared renderer policy is game/source-independent; it does not enable new source adapters.
- Link-only media retains its cover, and oversized excerpts retain their existing single-lead policy.
- Regression covers the real ZZZ 47133580 capture plus synthetic cross-game/format, pagination and excerpt cases.

## 2026-10-19 — News CDN preflight compatibility and diagnostics

- Accept valid offset-zero HTTP 206 media prefixes and application/octet-stream only with recognized media signatures. Preserve host/redirect/status/signature protections and official refresh/hold behavior.
- Log rejection status or MIME/prefix without signed URL queries.
- Regression uses user-captured ZZZ 47133580 JSON; CDN responses are simulated. Actual live rejection cause and Discord delivery remain unverified.

## 2026-10-19

- Support documentation-free production in the fleet documentation smoke guard:
  always assert the configured fleet, check documentation when present, and reject
  partial/stale documentation. Report absent-documentation coverage explicitly.
  Add offline guards for absent, complete, partial and stale documentation.
  CI/Python bump workflows and application behavior are unchanged. Deploy the
  updated existing test file to production; no Markdown upload or state reset needed.

- Refresh Setup for a separate production repository, current news secrets/switches,
  JSON env wiring, safe tests, and state-preserving scheduler migration. Fix stale Python
  auto-merge comments in `.env.example`; keep attended workflow/Python review policy.
- Broaden local-secret/log/editor ignore patterns without ignoring the production state
  or announcement cache. No tracked file is untracked by ignore rules.
- Remove frozen runtime file counts and unconditional historical repair/no-op promises
  from the cutover guide; retain existing locks and original incident context.
- Documentation/template/ignore housekeeping only: no app, workflow, dependency, setting,
  scheduler, state or live-post changes. Nothing here confirms live delivery.

- Integrate optional official news as feature 3 under the root README's "What it
  posts" and mention it in the project introduction. Keep Legal & credits last,
  with its original attribution and legal links unchanged.
- Consolidate detailed official-news setup, paging, source-preserving formatting,
  measured-grouping bounds and safe verification in
  [CONFIGURATION.md](../CONFIGURATION.md#official-news-on-by-default).
  Update [the docs index](../README.md#official-news--milestone-alerts--on-by-default).
  Remove repeated current-policy appendices from the README and the bottom of
  this changelog; retain dated historical entries unchanged.
- Record the documentation placement/link-check rule in AGENTS.md. This follow-up
  changes documentation only: no runtime, tests, workflow, settings, posting or
  state changes, and no new live-delivery claim.

## 2026-10-18 — Opt-in official news

- Add off-default HoYoLAB news for GI/HSR/HNA/ZZZ and Kuro's current English WW
  index, using dedicated per-game webhook secrets without destination fallback.
- Render full article-order Components V2 content in one message when it fits,
  otherwise at most two independently validated pages for <=7,000 normalized
  characters, or one labelled excerpt container/one lead for longer/unpageable input. Final-container-only custom-emoji buttons; no gallery-only mode.
  Preserve heading/list readability, convert line-leading `●`/`•` to Markdown
  bullets and omit unknown publication times. Overflow excerpts keep half the
  words of the already budget-fitting opening excerpt; fitting articles stay full.
- Add bounded official-media GET/signature preflight with one official-article
  refresh on failure; hold unresolved media instead of posting broken galleries.
  Prefix validation is not complete-download or Discord playback verification.
- Polish HTML/Quill links and heading boundaries; use game name only when
  publisher nickname is missing. Keep raw URL fields, compact bullet lists and
  conditional `※`/`✦` spacing. Keep uninterrupted media runs in one container
  when within message limits. Add optional measured long-strip grouping via
  `NEWS_GROUP_LONG_STRIPS` (default off); no cropping/slicing or source changes.
- Balance adjacent/nested bold spans rather than leaking literal Markdown
  markers, and pad both sides of decorative star headings when missing.
- Keep version/program announcements in schedule and codes/mirrors unchanged;
  ANANTA news remains inactive; Wangyue is excluded.
- Add silent baselines, confirmed per-part retry progress, compatible peer dedup
  and bounded cleanup with publication floors in the existing state file.
- Extend existing offline tests/preview/config/legal docs. No dependencies,
  workflows, new repository files, production posts or state resets. Current
  official-source availability/playback still requires read-only/live verification.

## 2026-10-18 — Attended workflow updates

- Keep eligible package-only Dependabot auto-merge; require attended merges for
  workflow-path updates, including renamed/deleted files. Fetch all PR file pages.
- Continue Python detection/validation/publication but remove Python auto-merging;
  the legacy AUTO_MERGE_PYTHON_BUMP variable is no longer consulted.
- Pin Game to exact CPython 3.14.8; prefer numeric current-patch updates, then
  the next minor. Update only existing allowlisted files and retain all gates.
- GitHub security approval can still be required; check real live execution
  after an attended update. No posting/state/scheduler or dependency-range change.

## 2026-10-17 — Application-only scope

- Improve existing runner summary output in place; no new reporting module or
  runtime file. Explain that repository commit/push happens later in the workflow.
- Clarify privacy/terms disclosures for retained logs/summaries and repository
  access; preserve attribution and warranty provisions.
- Sanitize existing runner summary/annotations and source-summary output;
  clarify that an empty report does not prove healthy sources or no eligible items.
- Leave dependency/Python/Dependabot/update automation and posting/state rules
  unchanged. Proposed code, not a claim of production deployment.

The history that still describes the code on `main`: the Python 3.14 runtime, the automated
version-bump workflow, the 1.9.0 performance and hardening pass, and everything dated since.

Older releases (1.0.0 – 1.7.0, September 2026) live in
[CHANGELOG_ARCHIVE.md](CHANGELOG_ARCHIVE.md). Start at the
[changelog index](README.md).

> **Entries are dated, not numbered.** Version numbers were retired on 2026-10-05 — see the
> entry below for why. Releases up to and including `1.9.0` keep their numbers because that is
> what they shipped as; nothing is renumbered after the fact.

---

## 2026-10-15

**Rotation #6: the xcopy.uk trial's verdict lands, and the hot path goes fully
runner-proven.** The first four post-merge runs delivered the verdict rotation #5 was
built for: xcopy.uk refused the runners with HTTP 403 on all six handles, every run,
across four Azure regions (runs #2662–#2665, 24/24 fetches) while its off-runner body
stayed clean — the exact kareem.one signature, and the rollback line the spec pre-wrote
was never needed because the operator went further: a new ranking rule for the round
(**no member that blocks GitHub Actions / Azure datacenter IPs sits above one that
doesn't**) and a new operator-directed head — nitter.cf, xitter.cf, meowing.monster,
miningtcup.me — the first time all four hot slots carry positive runner evidence.
The union-coverage test then filled the bench: **freedit.eu** joins as the fallback head
(the only host answering 8/8 union handles — all six game feeds plus TYPEII_EN and
PomPom_HonkaiSR — with nitter.cf parity on top tweet ids and zero refusals on record
anywhere) and **gravitywell.xyz** behind it (5/8 union; `User not found` on
GenshinImpact — first seen this round — plus the known Wuthering_Waves and HonkaiNA
gaps, deterministic and complementary to kareem.one's coverage). eir-nya keeps its
no-block status but seats behind the trials (the fleet's only measured runner
non-deliveries: grace losses, 200-with-0-entries, and 429s on every GE-handle probe
this round); thepixora's flapping 403 seats it below everyone who has never refused.
xcopy records its verdict beside kareem in the runner-refused tier — demoted, not
deleted, back up the day it answers the runners. Fleet 19 → 21; nothing deleted.

**Housekeeping: every test file becomes a CI gate, and the stale words go.** `ci.yml` ran only
`tests/test_smoke.py`; the 20 regressions in `test_schedule_epithet_and_settled.py` (the
2026-10-08 schedule-card faults that AGENTS.md invariants #6 and #15 lean on) and the 3 in
`test_gachawiki_placeholder.py` only ever ran under pytest, which CI does not install — a PR
could break them and merge green. Both now run through their own plain runners in `ci.yml`
and in the python-bump gate (which promises "the exact commands ci.yml runs"), the placeholder
test gained the runner and the `sys.path` line it needed to run standalone at all, and
`test_ci_and_the_python_bump_gate_run_every_offline_test_file` fails the moment a new test
file is not wired into both. `compileall` covers `.github/scripts` in CI as AGENTS.md §5 already
said it did. Dead code removed: `codeposter.passes_gate()` (a shim with one test caller, now
`gate()[0]`) and the `WikiDialect.banner_type` / `.category` fields nothing ever read. Words
that had rotted: `ruff.toml` claimed ruff is "not run in CI" (the advisory job has run it for
weeks); `docs/SECURITY.md` promised a `.bak` the state writer never made (it is `.tmp` +
`os.replace()`, and a corrupt file is moved aside as `state.corrupt.json`); `AGENTS.md` listed
a 1.1k-line `schedule.py` (it is twice that), a CLI without `speculate`, a sources map without
`banner_search` / `calendarfeed`, no `models.py`, no placeholder test file, and pointed the
hung-mirror trap at invariant #8 instead of #10; `docs/TESTING.md` carried a test count two
rotations stale (the convention says write none, so now it writes none); every line-number
reference in `docs/TIMESTAMP-PATTERNS.md` pointed hundreds of lines off and its §4 table still
showed HSR's pre-install lead as the un-fixed `88`; `docs/README.md`'s changelog row sat outside
its table; `docs/SOURCES.md` still described the 2026-10-03 hot path and listed
`nitter.meowing.monster` among the demoted; `.env.example` had no `EMOJI_TITLE`. `.ruff_cache/`
joins `.gitignore`. Nothing in `gamexpress/` changes behaviour.

## 2026-10-14

**Rotation #5: xcopy.uk trials nitter slot 2 after the full-coverage test; meowing.monster
— dark 8 hours, revived, IPv6-slow — takes the head of the fallbacks.** The fleet's
proven independent answerer went dark for ~8 hours (05:15–13:35 UTC,
`ClientConnectorError` on every handle, runs #2603–#2616), and a demotion spec was stopped
by its own pre-check when the host revived at ~13:35 (d420 healthy at 13:45, real entries
for 5/6 handles from the runners in run #2621). The operator then ordered every monitored
handle probed before deciding: **xcopy.uk answered 8/8 across the day** — all six game
feeds plus the two News-Express accounts, bodies read, top tweet ids matching the
nitter.cf controls (current, not stale), full fidelity on RTs, quotes, pinned tweets and
articles — while meowing's revival is real but structurally slow for GitHub's IPv4-only
runners (d420 lists the host IPv6; grace-race losses even after recovery). Slot 2 passes
to xcopy.uk as a TRIAL: the hot path's every-run probe is the only mechanism that turns
body evidence into a runner verdict, the quorum never depends on slot 2 (nitter.cf,
miningtcup.me and xitter.cf are three measured answerers), and the first run after merge
delivers the verdict — rollback is one line if the runners refuse it. meowing, a proven
answerer through one bad day, waits at the head of the fallbacks: zero requests while the
hot path is healthy, first backup, back up the day it outdelivers the trial. No ledger
moves — a dark day plus revival is a position change, not a verdict. The audit trail that
chose xcopy: nitter.pp.ua (98 % on d420) and nitter.poast.org refused the hand probe on
/rss outright — and the same-day fill-in sweep showed pp.ua's `/rss` serves
shitter.thepixora.com-generated bodies: an alias, never an independent candidate;
shi.meowing.de fronts a browser challenge; xnologin.com redirects to a
"RSS feed is disabled" page; nitter.privacyredirect.com errors; nitter.catsarch.com shut
down. Slots 1/3/4 untouched, nothing deleted.

## 2026-10-13

**A display-only card edit names itself.** `banners_display` joins `CARD_FIELDS`, so the
silent edit that lands the wiki's full display names now reads
`✏️ ZZZ 3.3: schedule card updated — display names` instead of saying nothing (run #1386
was the edit that had no words). Also: `shitter.thepixora.com` is demoted out of the nitter
every-run batch — HTTP 403 on all six handles from the Actions runners (run #2312) while
serving a clean body off-runner, the same signature that demoted `nitter.kareem.one`.
Position matters: `twitter.py` probes `fleet[:4]` every run, so a mirror only truly stops
costing requests once it sits at position 5 or later. thepixora lands there — the head of
the fallbacks, batch 2 — while `tw.eir-nya.gay` (not blocked, just loses the quorum race)
moves up into the vacated hot-path slot 4, since a merely-slow mirror can still win the race
some runs and a 403'd one never can. Demoted, not deleted, per the fleet rule — it moves
back up the day it answers again.

**The README's Changelog section becomes a pointer, and the broken Configuration anchor is
fixed.** The section no longer inlines the latest entry (−62 lines): it now links the full
changelog and the archive, News-Express style — no content was lost, every deleted bullet
already lived in `docs/changelog/`. The changelog ritual is two parts from here on: the dated
entry and its index row. Also: the Contents link `[Configuration](#-configuration)` never
scrolled anywhere — the `## ⚙️ Configuration` heading is U+2699 + U+FE0F, and GitHub's heading
ids keep the invisible variation selector, so the fragment matched nothing. The heading is
`## 🔧 Configuration` now and the link works; every other anchor in the README was already
correct.

**Rotation #4: eir-nya's slot-4 trial ends after one run; xitter.cf warms the slot.** The
first run after rotation #3 (#2323) measured the promoted mirror on all six handles:
`tw.eir-nya.gay` answered HTTP 200 with 0 entries every time — a body that parses to nothing,
the same uselessness it showed when it lost the NITTER_GRACE race on 2026-10-03, now measured
twice. `xitter.cf` moves up from the fallbacks into slot 4: it answered from the Actions
runners across its whole pre-2026-10-03 hot-path tenure (it was demoted then for being
nitter.cf's second domain, never for failing a probe), and slot 4's job is to answer — the
request count is unchanged either way, so the difference is that the fourth request now goes
to a mirror that delivers. eir-nya drops back to the fallbacks behind thepixora — demoted,
not deleted, per the fleet rule; it moves back up the day it delivers a real feed from the
runners.

## 2026-10-10

**The card's own style: an emoji on every headline, full names on every line, and a run summary
that says what actually happened**

Four quality-of-life changes, each validated against live data before shipping.

**1. The headline scroll is an emoji setting — and every game now carries `<:ananta1:…>`.** The
📜 that ended every schedule-card title is gone. The headline emoji is a setting like the button
emojis: `EMOJI_TITLE`, format `a:name:id` / `name:id` / a unicode emoji / `none`, and the default
is the server's own `ananta1` (`<:ananta1:1558340472525693018>`) on **every game's** card — the
same shape as the Youtube / Twitch buttons, which already carry the server's animated emojis.
`EMOJI_TITLE=none` leaves the headline bare. The emoji must be one the webhook's server can
reach (own server, or a server a helper bot like Discohook bridges by sitting in both); one
borrowed from a random bot's server posts as the raw `<:name:id>` text — the original `ananta2`
came from a bot's server and was replaced for exactly that reason. The `📜` in the run summary
(`📜 ZZZ 3.3: schedule card posted`) is untouched — that line lives in the GitHub log, where
Discord emoji syntax cannot render.

- **`parse_emoji` no longer misreads a name that starts with "a".** The animated marker needs
  its own colon now: `ananta1:1558…` is the STATIC `<:ananta1:…>`, not an animated
  `<a:nanta1:…>`. Any `EMOJI_*` value whose name begins with "a" was affected.

**2. Full display names on the card, when the data carries them.** The official notice writes
`Phoenix`, the wiki `Phoenix Reffaella`, and the ZZZ 3.3 card showed both forms at once (short
phase lines, full re-runs line). Each wiki read now also builds `banners_display`, a
`{short: full}` map from the debut roster and channel list — the same prefix rule the debut
detection already uses — and the card maps every banner line through it at render time.

- **Render-time only.** The stored banner data, the provenance, the confirmation and lock
  machinery and every comparison are untouched — those keep the short form exactly as each
  source wrote it. One silent in-place edit shows the full names (the map is part of the card
  data, so the payload hash moves once); if the wiki corrects a full name, the next re-check
  follows.
- **Data-gated, so automatically per-game.** The false-positive sweep across the captured
  version pages: genshin 7.1 / starrail 4.6 / wuwa 3.7 produce empty maps (single-name wikis);
  zzz 3.2 maps `Claret → Claret Flint`, `Roxy → Roxy Ifrita Pryce` — exactly what the golden
  3.2 card already shows, because the *wiki* wrote those phases. One card style, whichever
  source filled the data.
- The live capture is pinned as `tests/fixtures/gachawiki/version_zzz_3_3.wiki`, and the
  line-up it yields is exactly what run #1349 stored.

**3. The WuWa `※ 4 Star Characters:` summary auto-hides once both phases carry their lists.**
The summary is the pre-notice 4★ signal (the wiki knows the full roster before any phase
notice exists, and often names phase 2's 4★s early); once both per-phase lines are filled it is
their union — the same names one line up — so it hides on the same silent edit that filled the
second phase. Symmetric with the existing `※ Confirmed:` rule. The golden cards are unchanged
(their phase lines are TBA).

**4. The run summary answers "what happened to this card?" on its own.**

- **The edit line names the banner keys that moved, and who wrote them** — the writers are the
  prov witness groups: `✏️ ZZZ 3.3: schedule card updated — banners (reruns ← wiki)` (run
  #1349's line said only `— banners`). A withdrawn key renders bare (`reruns`).
- **Locks are announced.** A witness settling a name changes no field, so it used to happen in
  total silence: `🔒 ZZZ 3.3: phase1_4 locked (calendar + wiki)` now says who settled what.
- **The WuWa banner-search warning no longer fires when the Kuro menu merely answered with
  nothing published yet** (that is the pre-notice normal, now INFO with that context); the
  WARNING is reserved for the menu being unreachable with the mirror also empty.

Also: the third `Watch` button is documented (SOURCES.md + TROUBLESHOOTING.md row) — it appears
when the announcement post itself links the livestream video, and Genshin 7.1 / ZZZ 3.3 simply
did not; and BANNER_DATABASE documents the two name forms and the display map. New tests pin
all of it (272 in the CI runner, 295 under `pytest`); the golden cards are unchanged.

---

## 2026-10-09

**The banner reader learns the ZZZ X dialect: a quoted channel title is never a character**

ZZZ posts its channels on X in a dialect the reader had never seen: the bare word is the agent
and the quoted string is the channel — `S-Rank Agent Phoenix Signal Search "Into the Flames of
Life"`. The bare-name reader did not know that `Signal Search` is prose naming the channel, so
it rejected the whole run as too long and the quoted fallback published the channel title as the
5-star agent. From the 11:50 UTC run the live ZZZ 3.3 card showed `Into the Flames of Life,
Graceful Gale` (Phase I) and `Answers in the Wind, Outlier of Prodigies` (Phase II), both 4★
lines TBA.

- **A bare name ends where the gacha-mode phrase begins.** `schedule.CHANNEL_MODE` names the mode
  phrase of every game — `signal search`, `exclusive channel`, `limited-time channels`, `event
  wish`, `event warp`, `character event`, `featured resonator`, `convene`, … — the vocabulary of
  `config/games.json` `banner_patterns`. `bare_names()` and `extract_banner()` cut the run there,
  quote-aware (`_cut_channel_mode()`): a quoted span that *follows* the mode phrase is the
  channel's name, while a quoted name that merely *contains* a mode word (`"Event Wish"` fed as
  a name) still reads as a name.
- **The quoted fallback refuses a channel title too.** A quote that follows a mode phrase is
  never published as a character, even when the bare name cannot be read at all.
- **The fix is game-wide, not a ZZZ override.** The two real V3.3 tweets (fixtures
  `fx_zzz_3_3_channels_phase1.json` / `fx_zzz_3_3_channels_phase2.json`, captured from
  `api.fxtwitter.com` on 2026-10-09) now read Phoenix, Velina and Severian, Norma. The V3.2
  HoYoLAB notices (fixtures `hoyolab_zzz_46604530_full.json` / `hoyolab_zzz_46863847_full.json`)
  read exactly as before, and the Genshin, Star Rail and WuWa dialects are pinned unchanged by
  the existing regression tests.
- **The live card heals itself.** Re-reading the same two posts (same source, same timestamps,
  still inside the 72-hour lookback) rewrites both phases through the same-post path in
  `merge()`; the settled lock never moved. `state/state.json` now carries the healed names with
  `payload_hash` deliberately left stale, so the next run still edits the card in place.
- **The calendar fills the 4★ line.** `api.ennead.cc/mihoyo/zenless/calendar` now lists the 3.3
  Phase I banner (Phoenix, Velina; Seth, Manato at A-rank), so `4 Star Characters (Default)`
  fills from it once due. Phase II's A-ranks stay TBA until the calendar or the wiki lists them.
- Tests: 266 in the CI runner, 289 under `pytest` — the five new ones in section E of
  `tests/test_schedule_epithet_and_settled.py`.

---

## 2026-10-09

**Banner names lock on any two reputable sources, the official calendar is a source, and 4★ / A-rank lists follow the same rule**

- **Any two sources agree and the name locks**, for every game and for 4★ and A-rank lists as well as 5★. The
  sources are the community hub, the official game calendar (new), and the game wiki. Official notices still lock alone.
- **Official calendar** (`sources/calendarfeed.py`, `api.ennead.cc/mihoyo/{genshin,starrail,zenless}/calendar`).
  It fills empty phases with names only, never times, and it is asked on the title search's budget (`calendar_due()`,
  stamp `calendar_ts`, one request per game per run). The 4★ rule is the wiki's: exactly the game's rate-up count, else TBA.
  `BANNER_CALENDAR=0` switches it off.
- **HSR 4.6 Phase II (Mortenax Blade)** is filled from the hub and the calendar, and locks once both name her.
  It no longer waits for an official post. The earlier "hub-only until an official post" line is superseded.
- **Stop rule.** The title search and the calendar stop watching a card once its phases are final: phase 1 and phase 2 each have their 5★ and 4★ lists locked. A card with no phase-2 names yet keeps being watched, and the freeze still applies. Re-runs and the 4★ summary stay on the wiki's own schedule.
- **Wuthering Waves 3.7 Phase 1 is pinned to all three names** (Hsin, Chisa, Iuno) in `config/overrides.json`, human-verified
  against the hub and game8's 3.7 page. Phase 1 locked on two names without Hsin, and a locked phase never grows.
  Phase 2 (Suoming, Lynae, Lucilla) is not pinned and still comes from the sources.
- **The announcement lock is written down.** A card locked by the legacy markers (`program_seen` / `media_from`) now stores `announcement_locked`, so the lock no longer rests on a marker that could be cleared.
- **Quieter Kuro log.** An empty Kuro banner menu is logged at info. Only when the GitHub mirror is also empty is it a warning.
- **Calendar log** now counts the 4★ lists it read as well as the 5★ banners.
- Tests: 266 in the CI runner, 284 under `pytest`.

---

**A posted Special Program card keeps its announcement: link, key art and air time are locked**

ZZZ 3.3's card was rebuilt at 05:00 UTC on 2026-10-09 from whatever program posts were still in the
72-hour lookback. The announcement (posted 2026-10-05) had scrolled out, so a same-day giveaway that
repeated the air time became the only match, and the card's title link and key art switched to it.
The log said `schedule card updated — key art, link`, and nothing in the code remembered which post
had opened the card.

- **The announcement is recorded once, then locked.** The first post that gives an air time sets
  `announcement_locked`. From then on the title link, the source buttons, the key art, the air time
  and the programme and version names belong to that post. Only an *estimated* air time can still be
  replaced by an official one. Records written before the flag are locked when they carry
  `program_seen` or `media_from`, and keep their link.
- **A teaser with no air time does not lock.** The real announcement can still take the card, and
  its air time.
- **The explicit flag wins** over the legacy keys.
- **Maintenance keeps updating; banners settle once confirmed.** Pre-install, start and end times and
  compensation still update, and an official value replaces the `🕒 estimated from version cadence` line as
  before. Banner names are covered by the next entry.
- **ZZZ 3.3 is pinned to the X post.** The card was built from the HoYoLAB article `46972907` (its air
  time was recorded from that article, at priority 50). `config/overrides.json` now pins the official X
  announcement `2106957553435312559` as the link, and its photo `HTxU4O3W4AAGolV` as the key art, because
  the lock prefers X. The photo was not checked visually at the time (both image hosts returned HTTP 500
  from the build sandbox), so check the card once. The next run edits the card in place, silently. A `title_url` override
  now names its button after the host it points to (`HoYoLAB`, not the broken record's `X Post`) and
  drops the post it replaces.
- **X is the preferred lock.** When X and HoYoLAB both carry the announcement, the lock goes to the X
  post (`schedule.LOCK_RANK`: X 3, HoYoLAB and Kuro 2, news 1). A HoYoLAB lock taken while X was unreadable
  moves **once** to the X post, when that post has the same air time and was published no later than the
  lock. A giveaway never upgrades a lock, and records without the new keys get no upgrade.
- **Countdown estimates work the same in all six games.** The estimate-to-official replacement is pinned
  for every game, not just ZZZ.
- **Known limit: the first program post seen locks the card.** The cross-game check passes when the
  announcement is seen first, in all six games. When a same-window giveaway is seen first, it locks the
  card in all six. This is documented, not fixed.
- **Open: a reschedule.** A locked card does not follow HoYoverse moving a programme. Pin
  `program_ts` in `config/overrides.json` by hand until that is decided.

The regression tests in `tests/test_smoke.py`, from `test_the_announcement_that_opened_a_card_keeps_its_link_and_key_art`
to `test_a_countdown_estimate_is_replaced_by_the_official_notice_in_every_game`, pin this.

**Single tweets are read from nitter.cf first.** A tweet fetched by id used to try FxTwitter first. It now asks
`nitter.cf` (then `xitter.cf`) for the post's status feed, which reaches back weeks: the ZZZ 3.2 announcement from
2026-08-24 resolved there on 2026-10-09. FxTwitter is still asked when nitter can't answer, and when the post has a
`t.co` link, because nitter leaves those unexpanded and the YouTube stream link is read from the expanded URL.
A nitter photo address `/pic/https%3A%2F%2Fpbs…` now resolves to `pbs.twimg.com` as well as the older `/pic/media%2F…`
form, so the key art is no longer served through a nitter proxy.

A status mirror that fails twice in one run (`STATUS_FAIL_LIMIT = 2`) is skipped for the rest of that run. A
dead `nitter.cf` used to be waited on for every tweet. Two dead mirrors and five tweets now make 4 requests
instead of 10.

**Banners lock on confirmation; until then the feed and the wiki can still correct them**

Banner names kept changing after they looked right, and an official notice could not settle a name on its own.
Now an official notice locks its 5★ or 4★ name when it parses cleanly. A community hub name and a wiki name
lock once they agree. An override locks alone.

- **Locked names do not move.** A locked name is recorded in `banners_settled`. The hub and the wiki
  never change it. An official name is final against later official notices too: a different one is logged once
  as a conflict and not applied. The one exception is a 4★ list: two clean official lists that disagree become
  TBA with a warning. A doubtful 4★ reading never blanks a locked list. Re-reading the same post after a parser
  fix still heals its own name.
- **Unlocked names can still change.** The hub follows its own later reading. The wiki corrects a hub name but
  never an official one. An official notice replaces a hub or wiki name and locks it. A hub title held in a
  phase (a banner name, never a character) is corrected even when locked, and the correction is unlocked again.
  A silent source never erases a value it did not write.
- **The wiki-derived fields lock with their inputs.** Re-runs and the 4★ summary lock only once the wiki names
  them and their phase lists are already locked. The 4★ summary must equal both phases' lists, and a re-run must
  be a name featured in a phase. The early-tier `※ Confirmed:` line never locks.
- **The wiki is read on a budget.** An incomplete banner block (still TBA) is read at most every three hours
  (`WIKI_INCOMPLETE_H`). Before this it was read on every five-minute run: the ZZZ 3.3 card, which the override
  pins, cost 288 wiki requests a day. It now costs 8. A complete block with an unconfirmed name is read at most
  every six hours (`WIKI_RECHECK_H`), a fully locked block is never read, and a card past its freeze is never
  read. Every answered read is stamped in the state, and so is a failed one, so a wiki that is down is not
  retried on every run.
- **Maintenance is unchanged.** Official maintenance times still replace the estimate, as before. A later
  official notice can still correct them.
- **Fixed: an unchanged derived pre-install was re-stamped on every run.** `derive_preinstall()` wrote a new
  provenance clock each run, so the state file changed, and committed, every five minutes for nothing. Measured
  on the same simulated day, the state file was rewritten on 287 of 288 runs before this and on none after.
- **Known limit:** a 4★ or re-run name that only the wiki gives stays open until an official notice or the hub
  confirms it. Genshin 7.1 is in that state, so the wiki is read every six hours until the freeze.

**A deleted copy says it was deleted, and a retirement names the message it retired**

The first live run on the merged code (`#1062`, 2026-10-09 02:26 UTC+8) found the Genshin 7.1 card
and its `#gi-news` copy both deleted by hand, retired both records, and reported it — in two lines
that read the same whether a message was removed or never existed. Those are different stories: one
is a fan-out that stopped at a `404`, the other is a fan-out that may never have been wired.

- `🗂 GI 7.1: … copy not created — copy <message id> was deleted (Discord 10008) and a settled
  version is not re-posted`. A copy that never existed keeps the shorter `— already out` wording,
  and both are asserted to print **once** (the retirement guard is what makes the second run quiet).
- `🗂 GI 7.1: already out — its card is not re-created (message <message id> no longer resolves —
  Discord 10008 — …)`: the retirement branch drops the stored id, so the summary is the only place
  it will ever appear again.
- Both clauses are load-bearing: remove either and its test fails.

### The title link may come from X or HoYoLAB — whichever carries the announcement

The ZZZ 3.3 card linked `hoyolab.com/article/46972907` (it now links the X post); the Genshin 7.1 card links
`x.com/GenshinImpact/status/2096810691021689205`. Both are the announcement itself, so both are
correct — the rule this changelog introduced says the link must be the announcement and never the
*Update and Maintenance Notice*, and says nothing about which platform publishes it. ACCURACY.md and
TESTING.md now state that explicitly, and TROUBLESHOOTING.md explains both `🗂` lines above.

---

**Banner notices are found by title for every game and version; WuWa and ZZZ 4★ extraction fixed**

The lookback window (72 h) could not see HSR 4.6 Phase I, posted 2026-09-27, so its names stayed on the hub
feed. The title search now asks the official sources for the card's own version whatever the notice's age.

- **Title templates per game** (`banner_titles` in `config/games.json`) and an exact matcher (`sources/banner_search.py`):
  `7.1` ≠ `7.10`, Phase I ≠ Phase II, `V3.2` = `Version 3.2`, and fan reposts never count.
- **Official sources only**: HoYoLAB search for Genshin, Star Rail and ZZZ (by `official_uid`), falling back to the
  paged official news list; Kuro's article menu for Wuthering Waves, with the GitHub mirror as the last fallback.
- **Budget**: `schedule.banner_search_due()`, with its own clock (`banners_search_ts`). Settled never; frozen never;
  incomplete every 3 h; unconfirmed every 6 h. `BANNER_SEARCH=0` switches it off.
- **Extraction**: WuWa's *receive boosted* and ZZZ's *have significantly boosted* now end the name list, so Sanhua and
  Nicole are read; the default-agent pair `Name (…) & Name (…)` splits into two names.
- **Verified** against the real posts: WuWa 3.6 Phase I, ZZZ 3.2 Phase I and II, Genshin 7.1 Phase I and II, and HSR 4.6
  Phase I by title. HSR 4.6 Phase II (Mortenax Blade) stays hub-sourced and unlocked; no official post yet.
- **ZZZ Phase I with no suffix**: ZZZ 3.1 Phase I was posted as `V3.1 Limited-Time Channels`. The template
  `V{v} Limited-Time Channels` (Phase I only) now finds it, and every template feeds one newest-per-phase pick.
- **Tests**: 251 in the CI runner (`tests/test_smoke.py`), 269 under `pytest`.

## 2026-10-08

**One Genshin 7.1 card exposed five faults — a card that should never have existed, plus the wrong
art, the wrong link and no air time**

### A programme that already aired never opens a card

- **The creation gate now consults `program_settled()`.** A schedule card *announces* — a version
  whose programme is already in the past is history, posted long ago by somebody else. That is
  every version this bot was deployed after (Genshin 7.1, Wuthering Waves 3.7, …). It is still
  tracked and its record kept current, and a card the bot genuinely posted still receives its
  silent corrections (the edit path returns long before the gate), but a **new** one is never
  opened for it. Genshin 7.1 was announced 2026-09-07, aired 09-12 and shipped 09-23 — yet on
  2026-10-08 a Phase II notice drove an edit of a message id that had never resolved, the edit
  404'd, and a brand-new card was published. `settled` was previously consulted **only** on the
  404 arm, so the gate could not see it.
- **This is also what makes the cached recovery safe.** Handing a long-past programme its
  `program_ts` must not let a six-hour-wide maintenance notice promote it into a fresh post.
- `mode=test` (which still renders the latest real card from an empty state) and
  `REPOST=<game>:<version>` remain the only two overrides — the rule is a default, not a cage.
  The first card this bot genuinely published, the **Zenless Zone Zero 3.3 Special Program**,
  was posted on 2026-10-05 for a programme that airs on 10-09: still ahead, so never settled, and
  it posts exactly as before — a test pins that.

### The card that was built from the wrong post

- **A maintenance notice no longer opens a schedule card.** A card exists because an official
  *Special Program* / *Special Broadcast* was announced; the notice then *fills it in* — that is
  the whole silent-edit design. Genshin 7.1 was opened by its *Update Details* notice on
  2026-09-25, two days after its own maintenance, so it shipped with the notice's cover as key
  art, the notice's URL as its title link and **no air-time line at all** (`cards.py` prints
  nothing rather than a misleading `TBA`). `fresh_maint` now requires a `program_ts` or a
  `program_seen` before a notice may post anything.
- **A version whose record never got its announcement is looked up once more — when the tweet is
  already cached.** `needs_program_lookup()` stood down 12 h after maintenance, which left such
  a version broken for ever: every run carried the wrong picture and the wrong link forward in
  `data`. With the id present in `config/program_announcements.json` the lookup now runs again —
  one `fxtwitter` call that succeeds and sets `media_from`, so it happens once and stops — until
  `CARD_FREEZE_D` closes the card. A version with no cached id behaves exactly as before.
- **A stored id that stops resolving no longer produces a card for a version that is already
  out.** `program_settled()` reads the maintenance date as well as `program_ts` (the same 12 h
  horizon `needs_program_lookup()` uses), because a record opened by a notice never has a
  `program_ts`. Without it, the 7.1 edit 404'd and the card was published **and** copied into
  `#gi-news`, fifteen days after the version shipped.
- **A `404`/`10008` is not evidence of a deletion.** It only says the stored id no longer
  resolves — the message may have been removed, or it may never have existed on this webhook at
  all, which is precisely the Genshin 7.1 case: the card players had was posted by a different
  bot before this one was deployed. So on a settled version the id is dropped and nothing is
  published (`its card is not re-created`); on a version still in the news the old behaviour
  stands — one fresh post whose new id is adopted.
- **TEST_MODE is no longer exempt from that rule** — not because the exemption caused the
  2026-10-08 card (it did not; see *A `404` comment no longer blames test mode* below), but
  because an exemption that re-creates a card for a programme that aired a month ago has no
  honest use. A test run that genuinely wants one asks with `REPOST=<game>:<version>`, which
  bypasses the branch entirely — and after this release a test run never reaches that branch at
  all, because it no longer edits live messages. The data correction is merged and saved either
  way.
- **The game-channel copy obeys the same rule.** `_sync_mirror()` refuses to *create* a copy for
  a settled version (editing an existing one still works, as always), records the refusal in
  `mirror_retired`, and a successful `REPOST` lifts both retirements so the new card keeps
  receiving its silent corrections.
- **`extract_banner` reads `"Epithet" Name`.** Genshin titles the wish banner and *then* names
  the character — the 5-star character `"Tasteful Excellence" Escoffier` — so the quoted span is
  the *banner's* name. `QUOTED_FIRST` used to claim the whole clause, and 7.1 shipped
  `phase2 = ["Tasteful Excellence"]` and `phase2_4 = ["Ode and Oblation", "Golden Vow",
  "Coordinates of Clear Frost"]` instead of Escoffier / Dahlia, Candace, Mika. The bare name
  after a closing quote now wins; notices that really quote the character, and bare-name notices
  (HSR), are untouched.
- **After merging**, Genshin 7.1 keeps the card it already has and is repaired **in place**: one
  `fxtwitter` call for the cached tweet, then a silent `PATCH` of the existing message and its
  mirror. The card gains its air time (`Saturday, September 12, 2026 8:00 PM` GMT+8) and the
  programme's own key art, its title points at the announcement, and **no new message is
  posted**. No already-aired version — 7.1, Wuthering Waves 3.7 or any other — can produce a new
  card again without an explicit `REPOST=`.

### The test bench, and seeing what a run actually did

- **A test run renders a card; it never repairs one.** `mode = test` promises "the REAL schedule
  card for the version that is out now … exactly what a live run would post", as a throwaway you
  delete afterwards — but for any version that had already been posted it took the *edit* path:
  it silently `PATCH`ed the **live** card (unlabelled — only the repost arm marks a card), stamped
  a 🧪 TEST banner onto the production copy in the game's channel, and then returned without ever
  posting the card the operator asked to see. The Actions dispatch escaped it (its `STATE_PATH`
  starts empty); a local `TEST_MODE=1` did not. A test run now renders one **new** message marked
  TEST, leaves every live card and copy untouched, and reports as much. A seeded version renders
  on the bench too.
- **A lookup that found nothing now reaches the summary.** Finding the announcement *is* the
  repair, and it used to be reported to the job log only — so a card stuck with no air time and
  no link looked exactly like a rendering bug, which is how 7.1 stayed wrong. Both outcomes are
  now in the step summary: `🛰️ GI 7.1: announcement found — programme airs Sat 12 Sep 2026 20:00
  UTC+8` and `🔍 GI 7.1: no Special Program announcement found …`. The lookup stops by itself the
  moment a source answers.
- **The two silent refusals say so.** A notice that correctly did **not** open a card, and a
  notice merged into a version that is **already out**, both look identical from outside — a run
  that posted nothing. Both now report once, keyed on the notice's own timestamp rather than
  every ten minutes.
- **An edit says what it edited.** `✏️ GI 7.1: schedule card updated` never said *what* changed,
  in the one feature that is deliberately invisible; it now reads `— banners, maintenance end`,
  so a silent edit can be confirmed from outside.
- **Two more silent states are now named.** A card that stops being edited because it is
  **frozen** (`CARD_FREEZE_D` = 45 days past maintenance) simply vanished from the summary, which
  is what "why has my card stopped updating?" looks like from outside — it now says
  `🧊 GI 7.1: card frozen — no more edits 45 days past maintenance`, once. And a card that can
  never be repaired — notice-built, past the 12 h lookup window, **no cached tweet id** to replay
  — now says `🩹 GI 7.1: … add one for this version in config/program_announcements.json and the
  next run repairs the card in place`, also once. That second one is the Genshin 7.1 state minus
  the cache: previously nothing anywhere admitted it existed.
- **`docs/TESTING.md` gained a worked example** for a version that is already out — which test to
  run, what the 🧪 TEST card must show (air time, announcement link, key art, banner names), why
  the live card and its copy stay untouched, and what the next live run will do.
- **A `404` comment no longer blames test mode.** Test mode was involved in neither half of what
  happened to Genshin 7.1. The record was opened by the maintenance path on 2026-09-25, which had
  no settled check; every re-appearance since came from the `404` arm of an ordinary live run —
  most recently run #1031 on 2026-10-08 at 13:20 UTC, whose summary line was
  `♻️ GI 7.1: deleted schedule card reposted after edit returned 404` with Discord code `10008`.
  That is the run this release makes impossible.

### Tests

- **New: `tests/test_schedule_epithet_and_settled.py`** — 14 regression tests for the parser, the
  settled rule and the cached recovery, runnable standalone
  (`python tests/test_schedule_epithet_and_settled.py`) in a checkout with no runtime
  dependencies installed, and under pytest.
- **`tests/test_smoke.py`** — the notice-replacement test re-pointed at the new policy (the
  announcement is now adopted *silently*), plus **eighteen new tests**: the notice guard in both
  directions, the already-aired rule and its `REPOST` override, the same rule proven on
  Wuthering Waves' Special Broadcast for both notice kinds, the ZZZ 3.3 over-fix guard
  (an upcoming programme must still post, with its air time), the cached recovery and the lookup
  that found nothing; the frozen card and the card that can never be repaired; the copy
  retirement, the copy that is still edited, the retired copy and the live copy a test run must
  reproduce without ever PATCHing; the `REPOST` revival, three identical re-runs costing no
  request, the summary lines that explain a silent refusal, the two halves of the test-run rule
  (a live run never re-creates; a test run never edits) — and the real live 7.1 record healing
  end to end. Two older tests were named better, so the file runs **205** where `main` ran 188 —
  including `test_a_test_run_still_posts_the_game_channel_copy_of_a_retired_card`, which asserted the half of the
  behaviour this entry forbids.
- **Docs restated for the two new rules**: the README's schedule-card section ("only an
  announcement opens one"), the `repost` note in *Then what?*, and the posting rules now split
  *only an announcement opens a card* / *a programme that already aired is history* /
  *post once, then edit silently*. `docs/ACCURACY.md` carries the same three rules (and the
  `"Epithet" Name` banner wording its parser needs), the cached recovery is spelled out under
  *The announcement's own link and key art*, `docs/TESTING.md`'s healthy-system checklist gains
  **nothing else ever opens a card** and its *Already seeded?* step now says `repost` is the
  override that cards an already-out version, `docs/CONFIGURATION.md` says what `TEST_MODE` and
  `PROGRAM_MEDIA` really do, and the index row for this entry matches its headline. The wording
  that called a `10008` a deletion is gone from the tests and comments too.

---

## 2026-10-06

**Banner line-ups fill themselves in from the game wikis — plus a countdown fix and a
documentation accuracy sweep**

### Banner line-ups from each game's own wiki

- **New reader: `gamexpress/sources/gachawiki.py`.** A banner slot nobody has officially
  announced yet used to print `TBA` until the livestream. All four games have a community wiki
  that documents the line-up the day the beta shows it, through the same MediaWiki API — no key,
  pure JSON. The reader speaks all four dialects (`Wish Pool`, `Warp Pool`,
  `Signal Search Pool`, `Convene/Pool`) and fills the blanks.
- **Blanks only, never an override.** `PRIORITY["gachawiki"] = 6` — above the community banner
  feed (5), below every official source and below `config/overrides.json`. An official notice
  can be *ahead* of the wiki, so the wiki never replaces one.
- **Two requests per game and version, and only while something is still TBA.**
  `schedule.banner_block_complete()` runs before any fetch, so a complete banner block costs
  zero traffic for ever — and a version whose card is already frozen is never asked about at
  all (`CARD_FREEZE_D`, now declared once and shared with the card-edit logic). Request 1 is the `Version/<X.Y>` page; request 2 is one batched
  `prop=revisions` over the dated banner pages it named.
- **Re-runs are a set difference** against the version's debut roster — never "this banner title
  appeared before" (HSR reused `Indelible Coterie` 14 times with disjoint casts).
- **A 4★ list of the wrong length is dropped, not published.** Wiki placeholders
  (`Unknown Character` ×3) are filtered out as well.
- **ZZZ's 4★ line now reads `4 Star Characters (Default)`** — its A-Rank rate-ups are
  player-customisable ("Custom Search"), so the documented list is a default, not a guarantee.
  This is the only byte that changed in any golden card.
- **The early tier.** A version with a debut roster but no phase data yet prints
  `※ Confirmed: <names>` above `※ Re-runs: TBA`. `confirmed` is not part of the banner key set,
  so the line deletes itself on the silent edit that brings the real phase data in.
- **`GACHA_WIKI=0` switches the whole thing off**; no source, no requests. Documented in
  `.env.example`, `docs/CONFIGURATION.md` and the new
  [BANNER_DATABASE.md](../BANNER_DATABASE.md), which is now linked from both doc indexes.
- No new dependencies (standard-library `re` + the existing `Fetcher.get_json`), and the
  User-Agent `Game-Express (banner monitor)` carries no version number.

### Two real countdown misreads

- **A gengamer landing page is a *banner* countdown, not a version countdown.** Genshin's reads
  "7.1 **Banner** Countdown" and timed Skirk + Escoffier on Oct 13 — nowhere near 7.2's release,
  yet it was being wired to `maint_start_ts`. A non-program page must now carry an explicit
  version-release marker or it is ignored.
- **Those pages server-render every timer as `0 Days 0 Hours 0 Minutes 0 Seconds`** and fill
  them in with JavaScript. A zero delta meant "now"; it now means unknown. The guard lives in
  `parse_page()`, because `apply_estimates()`'s window accepts `ts == now`. A timestamp already
  in the past is refused too.

### Python bump script

- **The weekly summary said `current pin: unknown`.** The `old_version` output was only emitted
  on the bump path, so every "nothing to do" run — most of them — reported `unknown`. It is now
  emitted as soon as the pin is read, which also covers the manifest-failure path.
- **The bump PR body no longer claims checks cannot appear on it.** Since the workflow moved to
  `BUMP_PAT`, the PR is opened by a personal access token, so `ci.yml` fires on it normally.
  The inline gate is still what decides the PR is worth opening.

### The weekly bump no longer crashes in a documentation-free production repo

- **`current_pin()` read `ci.yml` unconditionally.** A production repo ships `monitor.yml` and
  nothing else, so the script died with `FileNotFoundError` before it did anything. It now
  reads the pin from whichever workflow is present, rewrites only the files that exist, and
  `bump_ruff_toml()` is a no-op without a `ruff.toml`.
- **`ALLOWED_WRITES` makes the blast radius explicit**: `ci.yml`, `monitor.yml`, `ruff.toml`
  and nothing else is ever opened for writing. No README, nothing under `docs/` — the failure
  mode that corrupted dated history entries in a sibling repository cannot happen here.
- **`add-paths` is now the script's own `changed_files` output** instead of a hard-coded list,
  so one workflow file serves dev and prod with no prod-only edit. `_out()` learned the
  heredoc form for multi-line values.
- **Nothing is proposed when nothing was rewritten** — an empty PR is no longer possible.
- `tests/test_smoke.py` builds a throwaway prod repo *and* a throwaway dev repo, runs the real
  script against a stubbed manifest, and asserts the Markdown is byte-identical afterwards and
  that no `.md` path ever reaches the staged set.
- `docs/PROD-REPO-SETUP.md` gained the dev-repo/prod-repo family model, the bump as an optional
  prod component, and a pre-sync check for the one way a sync can silently *downgrade*
  production's interpreter (GitHub disables a scheduled workflow after 60 days of inactivity).

### Documentation accuracy

- **`BUMP_PAT` is now documented where it is needed**: the full permission list and the
  `refusing to allow a GitHub App to create or update workflow …` failure it prevents in
  `docs/PYTHON_VERSION.md`, the secret tables in `README.md` and `docs/PROD-REPO-SETUP.md`, and
  the setup list in the workflow header. The secret is per-repository even when the token
  covers all repositories.
- **Five workflow comments** in `python_version_bump.yml` still described the pre-`BUMP_PAT`
  world ("a PR opened with GITHUB_TOKEN triggers no workflows"). Corrected — comments only, no
  behaviour change. `add-paths`, `permissions:`, the cron and `python-version: '3.14'` are
  untouched.
- **Python 3.15.0 is dated exactly**: 2026-10-09 (PEP 790), in both the doc and the workflow.
- **The nitter fleet count is now pinned to the code.** `docs/SECURITY.md` said 18 where the
  live fleet is 17, `README.md` said a bare 18 and `docs/SOURCES.md` still said 15. All three
  now read "18 entries, 17 live" (`xcancel.com` is suspended and kept last as a dead entry),
  and a test asserts those numbers against `config.DEFAULT_NITTER` so they cannot rot again.
  `docs/PROD-REPO-SETUP.md` no longer calls `NITTER_RSS_TOKEN` effectively required — with 8
  mirrors answering on 2026-10-06 and only the first two merged, it is useful, not required.
- **Stale facts fixed**: `docs/PYTHON_VERSION.md` no longer hard-codes News-Express's exact
  patch pin;
  `docs/CREDITS.md` linked to the suspended xcancel; `README.md` was missing three CLI flags
  (`--unlaunched --verbose --now`) and never linked `docs/ROLLOUT.md`.
- **The prod manifest would have shipped a broken repo** — it did not name the new module.
  Fixed (34 files / 26 `.py`), and the file-count check now comes with a `diff`-based package
  check that cannot go stale.

---

## 2026-10-05

**`yes` no longer merges a Python series bump — one rule across every repo**

- **The merge gate now requires `all`.** `python_version_bump.yml` previously merged on
  `AUTO_MERGE_PYTHON_BUMP == 'yes' || == 'all'`. It now requires `all` alone. Because this repo
  pins a **series** (`python-version: '3.14'`) and `setup-python` resolves patches by itself,
  every bump this workflow can propose is a new series — so `yes` was authorising exactly the
  one change that most deserves a human glance.
- **Why it matters beyond this repo.** The sibling News-Express repos pin the full `3.14.7` and
  read `yes` as *patch bumps only*, refusing a series jump. The same word therefore meant
  "merge the small ones" there and "merge the big one" here. One rule now holds everywhere:
  `yes` = auto-merge the routine bumps, `all` = also auto-merge the new-series jump. That makes
  `AUTO_MERGE_PYTHON_BUMP=yes` safe to set in **every** repo, with Python 3.15 always waiting
  for a human in all of them.
- **No behavioural change from the shipped state** — the variable was unset here, so nothing
  auto-merged before and nothing does now. Only the *configuration* became uniform.
- **A red bump still cannot reach the merge step**, unchanged: the PR is only created when the
  wheels gate plus `compileall` + `validate` + the offline suite + the preview render all passed
  under the **new** interpreter, and the merge step requires that PR to exist. A failure is a
  `::warning::` deferral that retries the following Monday.
- **Date correction: Python 3.15 is due around October 2026, not 2027.** 3.14.0 shipped
  2025-10-07, so 3.15 is the October 2026 release (actions/python-versions was publishing
  `3.15.0-rc.3` on this date). Two places said 2027: this workflow's header and
  `docs/PYTHON_VERSION.md`. The ANANTA `2027-01-15` launch dates elsewhere are unrelated and
  correct.

**The Python auto-bump can actually merge itself now**

- **The bump PR was waiting on a check that could never be posted.** `python_version_bump.yml`
  opens its PR with the built-in `GITHUB_TOKEN`, and GitHub deliberately does not trigger
  workflows for such PRs — so `ci.yml`'s `pull_request` run never fired, `test` never ran, and
  `automerge-python-bump` (`needs: test`) could never run either. The PR would have sat forever
  with zero checks, and `AUTO_MERGE_PYTHON_BUMP=yes` was a no-op. Latent rather than urgent: the
  pin is a *series* (`'3.14'`), so `setup-python` resolves patches on its own and the workflow
  only fires for 3.15 (expected ~October 2027).
- **The gate moved into the bump job, where it is strictly better.** Before opening anything,
  the job now installs the proposed interpreter and re-runs CI's own commands *under it*, on the
  tree it just rewrote — `compileall`, `validate`, the offline suite, the preview render. The
  old arrangement would have tested the **old** pin; this tests the new one.
- **Missing wheels defer instead of breaking.** Every dependency must install from a prebuilt
  wheel (`--only-binary=:all:`). On the day a new CPython series lands, `aiohttp` and its
  compiled dependencies have no matching ABI wheels yet, and pip would quietly fall back to
  building from source. No wheels, or a red gate, means no PR: a warning and a retry next
  Monday, not a failed run.
- **The merge happens in the same job**, right after the PR is created, still opt-in behind
  `AUTO_MERGE_PYTHON_BUMP=yes` (`all` accepted too, so copying the sibling repo's value cannot
  silently merge nothing — this repo pins a *series*, so every bump it proposes is a series
  bump). It tries squash → merge → rebase and degrades to a warning if the repository has all
  three disabled: a proven-green bump must never surface as a red run because of a settings
  toggle. `automerge-python-bump` is deleted from `ci.yml`. The Dependabot `automerge` job is
  untouched — Dependabot *can* trigger workflows, so that path was never affected.
- **Every gate re-checks that the interpreter actually switched.** `actions/setup-python` for
  the proposed version is soft-failed like the rest, so a version that will not install defers
  instead of going red — but that means `python` could still be the *old* interpreter, and a
  green gate would then be a lie. The wheel install, the gate run and the PR step all require
  it, so the chain stops rather than opening a PR claiming a validation it never performed.
- **No `${{ }}` reaches a shell.** Values are passed through `env:` instead, which is zizmor's
  `template-injection` audit and the standing convention in every other workflow here — the new
  steps would otherwise have been the only findings in the repo.
- **`docs/ROLLOUT.md`** — the step-by-step for switching on the per-game schedule copies, one
  game at a time, with the `Show resolved config` lines to read at each step and the backfill
  warning that makes the order matter.

**Every doc re-matched to the configuration that is actually running**

- **`PROD-REPO-SETUP.md` was describing a repo that no longer exists.** It opened by telling you
  to merge PR #26 and to apply `game-express-speculation.patch` before doing anything — both
  landed long ago and neither file is in the tree. That whole section is replaced by a green-tree
  check. Its file manifest was also off (`gamexpress/` is 25 `.py` files, not 24; `tests/` is 42,
  not 38), its scratch-file exclusion list still named `PR-*` / `*.patch` instead of `APPLY-*`,
  and its docs list did not mention `ROLLOUT.md`.
- **The six `DISCORD_WEBHOOK_SCHEDULE_MIRROR_*` secrets are now documented as part of the prod
  secret set.** They are live, so a prod repo built from the old table would have silently lost
  the per-game fan-out. The guide also now warns that `mode=test` / `test=webhooks` does **not**
  cover them — `check-webhooks` only walks the primary chain, so the `🪞` line in
  `Show resolved config` is the only real verification.
- **`PING_SCHEDULE` is no longer documented as `none`.** It carries a real role ID now. Both that
  guide and `ROLLOUT.md` gained the first-set-wins warning: the literal string `none` *counts as
  set*, so it beats a `PING_ROLE_ID` sitting beside it.
- **`ROLLOUT.md` records that the fan-out is fully switched on** (2026-10-05, all six games) and
  is kept as the reference procedure for standing up prod, or for a seventh game.
- **`DEPENDABOT.md` was quoting a dependency range the repo outgrew** (`aiohttp >=3.9,<4`; it is
  `>=3.14.3,<4`), and now explains why the Python bump cannot use the `ci.yml` gate while
  Dependabot can.
- **The billed-minutes estimate is measured, not guessed** — a whole monitor job is ~15 s
  (5.5 s of actual run), still one billed minute per dispatch.
- **The version number is gone from the User-Agent too.** `BOT_UA` still carried the old
  `/1.1` suffix — a hand-maintained number that stopped being maintained the day
  `__version__` was retired, so it sat frozen, announcing something untrue to every site the
  monitor touches. All three copies now drop it (`gamexpress/http.py`, `sources/codes.py`'s
  Fandom header, and `sources/twitter.py`'s `X_UA`). A bare product token is valid — RFC 9110
  makes the `/version` part optional — and it can never go stale. The contact URL, which is the
  half anyone reading a server log actually cares about, is unchanged.
- **Spent scaffolding deleted**: `APPLY-EMOJI.md` (documented the *rejected* emoji-inside-the-link
  form), `APPLY-COMPACT.md` and `APPLY-CARD-CHANGES.sh` — 480 KB of instructions for pull
  requests that merged days ago.

**The README stops being a history book, and the version number retires**

- **The README is a manual again.** It went from 958 lines to 483: the full configuration
  reference, the accuracy rules, the troubleshooting table and the credits moved into `docs/`,
  and the entire release history moved into `docs/changelog/`. What is left is current
  information only.
- **No more version number.** `gamexpress/__init__.py::__version__` is gone, replaced by
  `build_id()`, which reports the short `GITHUB_SHA`. A bump used to mean four files moving in
  lockstep — the app, this file, the changelog index and the README summary — and missing one
  left the repo contradicting itself. The commit is already exact, already automatic, and can
  never go stale. Run summaries now read `### Game-Express 03c1668 — alpha (primary)`, which
  points at the code that actually posted the card; outside Actions it reads `local`.
- **`app_version` dropped from the heartbeat.** It was written on every beat and never read
  back: the fail-over check only looks at `last_success` and `every_min`.
- **Dead fields removed** — `Item.author`, `Settings.log_level`, `Game.publisher` (and its six
  `games.json` keys) and `FoundTime.has_tz` were all written but never read. `Item.id` is kept
  deliberately: it is the post's identity and the test constructors pass it positionally.
- **Stale facts swept repo-wide** — the test count (141 → 163, in six files), the nitter fleet
  size (16 → 18), the poll cadence (10 → 5 minutes, including the commented-out fallback cron),
  and every cross-reference that still pointed at the README's old changelog.
- `ci.yml` pinned `reviewdog/action-actionlint` with a `# v1` comment while the SHA was
  v1.78.1; corrected, so zizmor reports no findings.

---

## 1.9.0 — 2026-10-02

**The run stops waiting on a hung mirror, and the dead weight is gone**

- **A stalled nitter mirror no longer costs the run its whole timeout.** Each batch of mirrors is
  still requested in parallel in fleet order, but the batch now **stops the moment the winners are
  decided** and cancels the stragglers instead of awaiting the slowest one (`asyncio.gather` →
  `asyncio.wait(FIRST_COMPLETED)` + cancel, in `XClient._probe_batch`). This is the difference
  between run **#217 (16.2 s, `nitter.cf -> TimeoutError`)** and runs #215/#216/#218 (4.9–6.0 s):
  in a reproduction of exactly that run the timeline fetch went from **12.01 s to 0.06 s** with a
  byte-identical result. Cancelling also returns the `Fetcher`'s global request slot immediately,
  so the HoYoLAB / Kuro / code requests queued behind it start sooner.
  - The *selection* is deliberately unchanged — **ranking still beats speed**. A mirror is only
    dropped once enough **higher-ranked** mirrors have answered, never just because it was
    slower, so the merged timeline is the one the old code would have produced.
  - A hung mirror that outranks the answers still gets a grace window, but `NITTER_GRACE` = 1.5 s
    instead of the full 12 s timeout (**12.01 s → 1.56 s** in that worst case).
  - A probe that raises is now logged and treated as a dead mirror instead of propagating out of
    the run.
- **The rate-limit gap is no longer charged after the last post.** Discord's webhook bucket still
  gets its 1.2 s of spacing between two requests, but the wait now happens *before* a request
  instead of after a successful one — so a run that posts `n` cards pays `n-1` gaps instead of
  `n`, and a run that posts a single card pays none at all (**−1.2 s on every posting run**).
- **Install step no longer phones home for a uv version.** Both workflows pass
  `version: latest-known` to `astral-sh/setup-uv`: with no version and no `uv.toml`/`pyproject.toml`
  the action had to fetch `astral-sh/versions`' manifest over the network on **every** run (0.3–4 s
  in runs #215–#218) and install whatever uv was published minutes earlier, unverified.
  `latest-known` is the newest uv whose checksum ships inside the pinned action: no manifest
  lookup, checksum-verified download, and uv only moves when Dependabot bumps the action through
  the usual green-CI gate.
- **CI cancels superseded runs** (`concurrency` + `cancel-in-progress` in `ci.yml` only — never in
  `monitor.yml`, where a cancelled run could post twice), and both read-only checkouts now use
  `persist-credentials: false`.
- **Two more informational checks** in the `advisory-checks` job, which still can never block a
  merge: [`zizmorcore/zizmor`](https://github.com/zizmorcore/zizmor) (static security review of the
  workflow YAML — the repo is clean, with three documented, justified ignores in
  `.github/zizmor.yml` and inline) and [`astral-sh/ruff-action`](https://github.com/astral-sh/ruff-action)
  (the same `ruff.toml` used locally, so a lint regression shows up on the PR without gating it).
- **Dead weight removed** (no behaviour change): `cards.notice_payload`, `Game.redeem_page` and the
  three `redeem_page` entries in `config/games.json` (left over from the "Redeem Page" button
  dropped in 1.3.0), `CodeHit.hard_expired`, `SourceHealth.last_ok_ts` (written on every request,
  never read), and the duplicate `nitter_pic_to_twimg` in `sources/twitter.py` — it now reuses
  `media.nitter_pic_to_twimg`, which also handles the `ext_twvideo_thumb/` prefix the copy missed.
  `codeposter._post` now chunks with `cards.CODES_PER_CARD` instead of a hardcoded `10`, so the
  card size and the chunk size can never drift apart.
- **Honkai: Nexus Anima and ANANTA are switched on** (2026-10-02), months before release, so a
  pre-release Special Program, livestream or code is caught the moment it is announced — the
  first run for a newly enabled game seeds silently, so nothing old is posted. Their official
  YouTube channels (`@HonkaiNA`, `@Ananta_Game`) are wired up; neither has a Twitch channel, so
  their cards simply have no Twitch button, and ANANTA still hides the banner section.
  - New `"released"` flag in `games.json`, separate from `"enabled"`: *watched* and *out* are
    different facts. `test-card --unlaunched` now selects "not released" instead of "not enabled",
    so the sample-card test bench keeps working for games that are monitored but unreleased.
- **Every GitHub Action is now pinned to a commit SHA** (`@3d3c42e…  # v7`) instead of a
  movable tag — the `tj-actions/changed-files` compromise of March 2025 (CVE-2025-30066)
  repointed every tag of a popular action at code that dumped secrets into ~23 000 repos' logs,
  and the related `reviewdog/action-setup` compromise (CVE-2025-30154) hit the org whose
  actionlint action runs in this CI. Dependabot updates SHA pins and their version comments, so
  patches still arrive as PRs.
- **Invisible-character sanitising:** `strip_invisible()` drops C0/C1 controls, zero-width
  characters and bidi overrides in `clean_text()` and again in `cards.text()`, so scraped text
  cannot render as something other than what it says.
- **Hardening against a hostile source** (`docs/SECURITY.md`, new): every scraped URL now goes
  through `cards.safe_url()` — http(s) only, no control characters, parentheses encoded — so a
  taken-over mirror can neither smuggle an extra `[FREE CODES](…)` link into a card nor kill a
  real announcement with a `javascript:` button (that one button is dropped instead). Response
  bodies are capped at 8 MiB, and one game can post at most 5 code cards per run, with the
  remainder following on the next run.
- **Source-coverage guard:** a new test asserts that every game with a HoYoLAB circle is read on
  **all three official tabs** (`page_sort=notices|events|news` = `type=1|2|3`, so 12 requests per
  run across GI/HSR/ZZZ/HNA) and that every enabled game's X account is probed across the nitter
  fleet, `nitter.cf` first — including the two new accounts `@HonkaiNA` and
  `@Ananta_EN`. Dropping a sort or a gid now fails CI instead of quietly missing announcements.
- **Historical note (recommendation superseded):** a five-minute interval was previously suggested,
  not required — halving the average time-to-post
  with no code change. `docs/SCHEDULER.md` gains a measured *How fast can it poll?* section: runs
  take 19–36 s (≈8 % of a 5-minute slot), overlap is impossible by construction, GitHub is free
  for public repos, and the real limit is politeness toward volunteer-run upstreams. 3 minutes is
  the floor worth defending; 1 minute is not recommended.
- **[AGENTS.md](../../AGENTS.md)** — a maintainer/AI orientation guide: repo map, the invariants that
  must not be "fixed", exact verification commands, measured performance numbers, and the traps
  that have already broken a run (astral-sh tag pins, zizmor suppression placement, the hung
  mirror, the pip cache).
- **Docs caught up with the code:** the privacy policy no longer mentions slash commands or a
  self-hosted runtime (the Discord bot was removed in 1.7.0 — GitHub Actions is the only runtime),
  and the terms no longer claim the Service "never estimates" when a labelled countdown/banner-feed
  estimate is exactly what a card shows before the official notice lands.
- 163 offline tests (new regression tests pin the stop-waiting behaviour, the webhook spacing,
  SHA pinning for every action, the three-tab HoYoLAB coverage, hostile-source handling, and
  that an unsorted feed full of old announcements still posts only the newest one),
  `ruff check .`,
  `python -m gamexpress validate` and `python -m gamexpress preview` all green.

---

## 1.8.1 — 2026-10-01

**Python 3.14**

- **The monitor now runs on Python 3.14** (`.github/workflows/ci.yml` and `monitor.yml` pin
  `python-version: '3.14'`, matching [python.org's current stable release, 3.14.8](https://www.python.org/downloads/release/python-3148/)).
  Pinning the *minor* version only (not `'3.14.8'`) means GitHub's runners keep picking the newest
  3.14.x bugfix release on their own — no PR needed for a patch release, the same trick already
  used for 3.11 before it. Python 3.11 reaches end of active support around October 2027; 3.14 is
  supported into **October 2030**.
  - Verified safe before merging: the three runtime dependencies (`aiohttp`, `feedparser`,
    `python-dotenv`) already ship Python 3.14 wheels/classifiers, and a full repo scan found zero
    uses of any stdlib API removed or deprecated between 3.9 and 3.14 (no `datetime.utcnow()`,
    no `collections.Mapping`, no dead-battery modules, no old asyncio loop APIs, etc.).
  - `ruff.toml`'s `target-version` is now `py314` to match; `ruff check .` is unchanged (0 issues)
    under both the old and new target.
  - **Dependabot cannot bump this for you** — `python-version` is a workflow input, not a tracked
    package ecosystem, so the *next* Python feature release (3.15, ~October 2027) would have
    needed the same one-line manual edit in both workflow files (and `ruff.toml`) by hand — see
    **1.8.0** below, which automates exactly that.
- No functional changes: all 131 offline tests, `ruff check .`, `python -m gamexpress validate`
  and `python -m gamexpress preview` are unaffected.

---

## 1.8.0 — 2026-10-01

**Future Python bumps, faster installs, two advisory scans**

- **New: `.github/workflows/python_version_bump.yml`.** Weekly (and on demand), it compares the
  pinned Python series against [`actions/python-versions`](https://github.com/actions/python-versions)'
  own release manifest — the exact list `actions/setup-python` installs from — and opens a PR the
  moment a newer *stable* series is actually available, instead of waiting for a human to notice.
  It never merges blind: the PR only auto-merges when it carries the `python-bump` label, the full
  131-test CI gate is green on that exact commit, **and** the repository variable
  `AUTO_MERGE_PYTHON_BUMP=yes` is set — unset by default, so today this only ever opens the PR for
  review. Full design, safety reasoning, and the one-time "allow Actions to open PRs" setting it
  needs: [docs/PYTHON_VERSION.md](../PYTHON_VERSION.md).
- **Faster installs in CI and in the 10-minutely monitor run**, both switched from `pip` to
  [`astral-sh/setup-uv`](https://docs.astral.sh/uv/guides/integration/github/)'s `uv pip install`
  (same `requirements.txt`, same resolved packages — just a much faster resolver/installer). The
  monitor workflow runs every 5 minutes, so this is the install path where the speed actually
  matters day to day.
- **Two new informational-only checks**, added as a separate `advisory-checks` job in `ci.yml`
  that can never block a merge (`continue-on-error: true` on both steps):
  - [`pypa/gh-action-pip-audit`](https://github.com/pypa/gh-action-pip-audit) scans
    `requirements.txt` against the PyPA known-vulnerability database on every PR;
  - [`reviewdog/action-actionlint`](https://github.com/reviewdog/action-actionlint) statically
    checks the workflow YAML itself (typos, bad expressions, shellcheck of `run:` blocks) —
    actionlint has no first-party GitHub Action of its own, this reviewdog wrapper is the
    documented way to run it in CI.
- **Housekeeping:** removed `.dockerignore` (the repo has never had a `Dockerfile`) and the
  `DISCORD_WEBHOOK_TEST=` line in `.env.example` (README already noted it's no longer used, since
  the live-test-channel workflow was retired). Fixed three stale "N offline tests" mentions in
  the docs that still said 55/67 instead of the current 131.
- No functional changes to the monitor itself: all 131 offline tests, `ruff check .`,
  `python -m gamexpress validate` and `python -m gamexpress preview` are unaffected.
