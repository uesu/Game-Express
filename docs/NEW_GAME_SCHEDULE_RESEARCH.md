# NTE and Endfield schedule research

The development branch enables NTE and Endfield for schedule, maintenance and guarded codes.
This is not a production deployment: production route values remain unverified and must be checked
before rollout. First observations seed silently; source coverage and redemption are not guaranteed.
The sections below include historical research and observations from before this branch activation.

## Configuration planning (not an activation instruction)

The running monitor is in `uesu/8mqzv4k2n7c`, not this development repository. When a reviewed
rollout is authorized, check its **current** Actions settings and target channels directly; do not
publish webhook values or paste them into issues/chat. Existing secret names in old logs do not
establish the values or destinations. A read-only production Actions secret-list request in this
session returned HTTP 403 (integration access denied); it did not establish whether any particular
secret is present or where it points. Subsequently supplied settings screenshots show that both
repositories have `DISCORD_WEBHOOK_SCHEDULE`, `DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE`,
`DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD`, `DISCORD_WEBHOOK_MAINTENANCE_NTE`,
`DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD`, `DISCORD_WEBHOOK_NEWS_NTE` and
`DISCORD_WEBHOOK_NEWS_ENDFIELD`. Names do not verify values or destinations. The dedicated
code-secret names were not visible in the earlier screenshots. The later operator-supplied settings
file `variables and secrets for game express.txt` lists both code-secret names in each repository,
and lists `MAINTENANCE_GAMES=genshin,starrail,zzz,wuwa,nte,endfield` and `CODES_MARK_EXPIRED=off`
for each. This file is a settings inventory, not proof of current live configuration or secret
values. Code-specific secrets are optional when the NEWS routes already target the intended game
channels; when present, the code-specific secret takes precedence. Automatic expiry strike-throughs and the old expiry variable are removed in this branch. The monitor workflow passes
repository secrets and variables through JSON, as does the current production `monitor.yml`;
actual values, destinations and any environment-scoped secrets still need separate verification.
Adding or changing a route can itself affect the next monitor
run: HNA/ANANTA are already enabled, and adding a mirror can backfill an existing unsettled card.
Do not add or change production settings merely to rehearse this draft.

| Purpose | Secret name(s) | Scope / gate |
| --- | --- | --- |
| Schedule primary | `DISCORD_WEBHOOK_SCHEDULE` (or `DISCORD_WEBHOOK_SCHEDULE_<GAME>`) | Existing schedule routing; per-game route moves the primary. |
| Silent schedule copies | `DISCORD_WEBHOOK_SCHEDULE_MIRROR_HNA`, `_ANANTA`, `_NTE`, `_ENDFIELD`, `_SILVERPALACE` (each with the full prefix) | Separate optional game-channel copies. NTE/Endfield/Silver do not use generic mirror fallback; HNA/ANANTA can. |
| Feature 4 | `DISCORD_WEBHOOK_MAINTENANCE_HNA`, `_ANANTA`, `_NTE`, `_ENDFIELD`, `_SILVERPALACE` (each with the full prefix) | Dedicated game route plus the `MAINTENANCE_GAMES` **variable** selecting the game; HNA/ANANTA retain a legacy unnumbered `1.0` fallback. Silver's route has not been verified. |
| NTE/Endfield codes | `DISCORD_WEBHOOK_CODES_NTE`, `_ENDFIELD` (full prefix), optional overrides of the existing dedicated `DISCORD_WEBHOOK_NEWS_NTE`, `_ENDFIELD` routes | Enabled in this branch; dedicated route and successful silent seed are required. |
| Private rehearsal | `FEATURE3_TEST_WEBHOOK` in the development repository | Private test only; all simulated routes terminate at that one channel. |

Silver Feature 4 now has a disabled prospective maintenance-only path, but no verified launch
notice, production route or activation; Silver codes remain outside this draft. `ENABLE_GAMES`/`MAINTENANCE_GAMES` are
variables, not secrets; do not change them before review and an attended rollout plan. Changing
`BOOTSTRAP_POST` globally can affect other games. An unnumbered HNA/ANANTA program still needs
real-source verification and a reviewed decision before its game-level experimental flag is enabled.

## Official examples

- [NTE 1.5 announcement](https://x.com/NTE_GL/status/2113193643674681498) says the Preview
  Special Program **airs October 28, 2026, at 19:30 (UTC+8)** and explicitly calls it 1.5.
  [Steam](https://store.steampowered.com/news/app/4508340/view/677387230220653924) repeats it.
- [NTE 1.5 patch notes](https://nte.perfectworld.com/en/article/news/gamenews/20261109/264948.html)
  specify maintenance November 11, 06:00–11:00 UTC+8, and Annulith ×300 maintenance compensation.
  The 05:30 Pink Paws interruption is not the game maintenance start. The same notes name Elyms
  and Shinku boards and Mint, Edgar and Adler, but do not state a pre-download for this update.
  [1.4 notes](https://nte.perfectworld.com/en/article/news/gamenews/20260929/264409.html) use
  `Ver.` and name Blackbird and Lacrimosa; the [October 21 notice](https://nte.perfectworld.com/en/article/news/gamenews/20261019/264675.html)
  is a separate mid-version maintenance and starts Akane Rin's board after Blackbird's ends.
  The latter must not overwrite 1.4's original launch window. The [June 24 server notice](https://nte.perfectworld.com/en/article/news/gamebroad/20260623/262810.html)
  is another mid-version maintenance and does not name a version. An unnumbered NTE timing notice
  only joins a launch with a unique independently identified matching start/preload time; generic
  `live + 1` or three-day date proximity must not fabricate a version identity.
- [Endfield 1.7 update notice](https://endfield.gryphline.com/en-us/news/3835) says pre-download
  is already available without giving its start time. Asia maintenance is November 25,
  06:00–12:00 UTC+8; Americas/Europe is November 24, 17:00–23:00 UTC−5 (the same interval).
  The 05:30 mobile pre-download time is an end, not a start. The notice names the patch but does
  **not** identify a numeric version.
- [Endfield program announcement](https://x.com/AKEndfield/status/2122162758519025850) describes a
  “New Version & 2.0 Reveal Special Program”. The number 2.0 is a future reveal, not proof that
  the upcoming unnamed update is 2.0. [An earlier example](https://x.com/AKEndfield/status/2106685764671275410)
  uses a bracketed patch name and no numeric version. Do not infer either number from a guess.
- [Sanctuary of Ink update notes](https://endfield.gryphline.com/en-us/news/9560) distinguish
  Chartered operators Si and Argent Flow from Tangtang's independently scheduled RE-Factor.
  [World o'Shrooms notes](https://endfield.gryphline.com/en-us/news/0740) likewise distinguish
  Kay's Chartered banner from Gilberta and Rossi RE-Factors. Availability in `server time`
  is not a single global instant.

### Cadence research, not an announcement

The [community Endfield version history](https://yuanaruru.com/endfield-wiki/) lists launch dates
January 22, March 12, April 17, June 5, July 16, September 2, October 15 and November 25, 2026:
intervals of 49, 36, 49, 41, 48, 43 and 41 days. The most recent two do not establish a fixed
cycle. A 41–43 day extrapolation from November 25 gives January 5–7, 2027, **only a planning
estimate**, not proof of a maintenance time, a program date, or the next version number.
The 2.0 reveal is not proof the next update is 2.0. The publisher's named notices and actual
completion signals remain authoritative; even a published maintenance end is not proof of reopening.

For NTE, [a community history](https://senseos.gg/guides/neverness-to-everness/next-version/)
lists April 29, June 3, July 8, August 19, September 30 and November 11, 2026, with intervals
35, 35, 42, 42 and 42 days. A further 42 days suggests December 23, 2026; this is **only an
estimate**, not an official 1.6 announcement. The cited history reports the 1.3 preview 11 days
before release and 1.4/1.5 previews 14 days before; these samples do not justify a fixed program
date. Both games have unnumbered mid-patch or independent event timing: do not turn these simple
extrapolations into production cadence configuration, version associations, or automatic pings.
Review the publisher's new notices and regional times first.

## Routes and controls

Feature 1's primary destination is `DISCORD_WEBHOOK_SCHEDULE`; its silent, independently edited
copies use `DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE` and `DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD`.
Feature 4's preload, maintenance and confirmed-live cards use the separate
`DISCORD_WEBHOOK_MAINTENANCE_NTE` and `DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD` secrets in the
corresponding `#neverness-news` and `#endfield-news` channels. These purpose-specific secrets may
contain the same channel webhook as the corresponding `DISCORD_WEBHOOK_NEWS_*` secret, but the
runtime does not infer mirror or maintenance destinations from a news secret. Their schedule
mirrors also do not fall back to `DISCORD_WEBHOOK_SCHEDULE_MIRROR`; a missing per-game mirror
means no copy, rather than sending to a potentially unrelated shared channel. Feature 4 also
requires explicit `MAINTENANCE_GAMES` entries; `all` retains the six established games and does
not opt these draft games in. `FORCE_WEBHOOK` disables schedule mirrors and does not redirect
maintenance. An earlier settings inventory listed NTE/Endfield in `MAINTENANCE_GAMES`; the later
[user-supplied Monitor #7820/#7821 log](https://github.com/uesu/8mqzv4k2n7c/blob/main/Game-Express%20Monitor%20%237820.txt)
shows **only `genshin,starrail,zzz,wuwa`** in that variable at those runs. Thus HNA, ANANTA, NTE and
Endfield Feature 4 were not selected by that snapshot; recheck current settings before rollout.
The same log shows the NTE/Endfield mirror and maintenance secret names masked in the production
bundle, and the operator's earlier screenshots show all four names in both repository secret lists.
Names alone do not verify values, channel destinations, permissions, or delivery. The log shows no
`DISCORD_WEBHOOK_SCHEDULE_MIRROR_SILVERPALACE` name in that bundle; it is required for the draft
mirror and must not be inferred from the Silver Palace news route. Do not change production settings
or send test messages before review and separate authorization.

Both games join the full-game pipeline in this development branch; the production runtime remains
unchanged until deployment. With the normal default silent schedule bootstrap, even a
future program already present on the first run is seeded rather than posted. Only a newly
observed program after bootstrap opens the normal card, unless the operator deliberately chooses
a reviewed bootstrap/repost operation. Do not switch the global `BOOTSTRAP_POST` on casually:
it affects other games too. Preserve existing state and inspect the schedule channel for an
already-posted card before any attended backfill.

### Silver Palace Feature 1 draft

The operator supplied a screenshot of a Silver Palace news card. The
[publisher's X announcement](https://x.com/SilverPalace_EN/status/2126511416332943639) and
[YouTube post](https://www.youtube.com/post/UgkxvYsMGxgMCAMbJchJ--_LLWWv_XvJBJVj) state a
launch preview for December 5, 2026 at 19:00 UTC+8, and a December 14 global launch without a
launch hour. The announcement does not establish a numbered version or an exact launch hour.
The draft game entry is **disabled** and adds only Feature 1 through the existing official X
client. Its exact named official launch preview has a stable `launch:official-preview` identity,
not a fabricated 1.0; later numbered announcements retain normal version identities. The card
uses the publisher's preview title, no invented banner system, and official YouTube/Twitch links.
For an unnumbered launch maintenance notice, association requires an official headline (or X's
first line) explicitly naming the “official launch version”; a mere body mention or date proximity
is not enough. That prospective maintenance wording in the tests is **synthetic**, not a claim
that a publisher notice exists. Other unnumbered notices remain unassociated. Same-URL airtime
changes from X are held and reported: its readers provide no trustworthy edit ordering, so a stale
mirror cannot revert a correction. A later distinct official X post may update both cards only if
its headline names the launch preview, it explicitly says it was rescheduled/postponed/delayed or
the air time changed, and its full text gives one unambiguous parsed time. Conflicting equal-time
posts and posts naming multiple dates are held; prior correction provenance prevents older reads
from reverting a newer one. These prospective correction posts are synthetic tests, not publisher
evidence; actual correction vocabulary and reliable same-post edit support still need investigation.

The schedule mirror requires `DISCORD_WEBHOOK_SCHEDULE_MIRROR_SILVERPALACE`, never the generic
mirror or a news webhook. Its channel and value have not been verified. The first-run silent seed
and attended backfill caution above also apply. The actual Twitter fetch, launch-notice vocabulary,
official-site schedule intake, source freshness/coverage and real primary/mirror routing need
verification before enabling; notices not matching the narrow association are not automatically
joined. This is not a full future-game parser or proof of production readiness. Candidate news still
uses its separate opt-in ledger and dedicated route; registering a schedule game does not bypass that
requirement. Silver Palace codes and Feature 4 are not activated by this work.

Feature 4's maintenance-only planner now independently applies the same strict official launch
identity rule, rather than relying on Feature 1 to have populated its state first. It accepts only
already-published timestamped Silver inputs and renders the unnumbered identity as `Official Launch`,
not an internal key or an invented `1.0`. The normal dedicated route, silent seed, milestone,
confirmed-live and deduplication safeguards still apply. An offline maintenance-only regression
uses a **synthetic** launch notice and completion, checks seed/send/edit/replay and rejects body-only,
unofficial, missing-timestamp and future-dated inputs. It does not establish actual publisher wording,
source coverage, launch time, a real route or production readiness; no game or route is enabled.

### HNA and ANANTA readiness and merged history

Both were already enabled before launch in Game-Express [#22](https://github.com/uesu/Game-Express/pull/22),
with official X/YouTube, silent initial seed and no configured Twitch. HNA has HoYoLAB gid 9; ANANTA
has no HoYoLAB/Kuro primary and hides the banner block. Game-Express
[#30](https://github.com/uesu/Game-Express/pull/30) established the silent schedule mirrors,
[#37](https://github.com/uesu/Game-Express/pull/37) the announcement-only posting gate,
[#61](https://github.com/uesu/Game-Express/pull/61) prelaunch maintenance hardening, and
[#145](https://github.com/uesu/Game-Express/pull/145) the publisher-confirmed Servers Live milestone.
These code/config facts do not prove both games' actual schedule mirrors, maintenance destinations,
source coverage or card delivery. Monitor #7820 and #7821 each reported zero matching HNA and
ANANTA schedule items in the 72-hour lookback, while the relay served records for both official
subreddits. Neither observation proves an announcement was missed or captured, source completeness,
or actual channel delivery. HNA's previously observed gid 9 returned zero parsed items. ANANTA's ordinary
structured Feature 3 news remains inactive, not equivalent to the candidate-news path. HNA launcher
and extra code sources are deliberately deferred in its config pending launch/source evidence; no
launch clocks or cadence should be invented. The existing prelaunch maintenance fallback for HNA and
ANANTA can use 1.0; that historical behavior is not proof a publisher has named that version.
For **schedule**, an experimental `prelaunch_program_identity` game flag (shipped **false** for both
HNA and ANANTA) enables a strictly identified official unnumbered prelaunch program to receive an
internal `program:<air-time>` key rather than inventing 1.0. With the flag off, the original gap
remains. It preserves the existing identity when the same announcement URL reappears (even if it
later names a version). A changed time on the same URL is held without ordered revision evidence;
a different announcement URL while an anonymous record exists, multiple prospective URLs or air
times, or a numbered card collision is held for review rather than duplicated, even after it airs.
Cross-platform copies and unrelated later programs may therefore require operator review. Maintenance and banner
notices are **not** joined to that card by launch-date proximity, and the anonymous key is not a
Feature 4 version. These are narrow, offline-tested protections using hypothetical announcements,
not proof of actual publisher wording or complete later-notice association. A reviewed, evidenced
association and real source and route checks are still needed; the first-run silent seed also applies.
In #7820/#7821 the maintenance selection excludes both HNA and ANANTA, and their dedicated
maintenance secret names do not appear in that run's masked bundle.

Cross-repository review: News-Express [#160](https://github.com/uesu/News-Express/pull/160) added the
three games' social/relay targets, [#161](https://github.com/uesu/News-Express/pull/161) split Devvit
settings to respect its length limit, and [#163](https://github.com/uesu/News-Express/pull/163) removed
unofficial `ArknightsEndfield` while retaining `Endfield`. Installed Devvit settings need an attended
manual update; manifest changes do not rewrite them. [#164](https://github.com/uesu/News-Express/pull/164)
removed obsolete V1/V2 code, not active V3 functionality. News-Express [#143](https://github.com/uesu/News-Express/pull/143)
and [#159](https://github.com/uesu/News-Express/pull/159) describe its relay-primary behavior and delayed
post handling; these are not proof of target-specific Game-Express coverage. Game-Express
[#174–#179](https://github.com/uesu/Game-Express/pulls?q=is%3Apr+is%3Amerged) added candidate news,
catch-up, status and offline relay/X compatibility; #180–#182 and the attended migration established
shared state. Preserve its ledger and holds. A genuine new candidate article after migration remains
unobserved. Historical PR descriptions describe their state at that time; later merged changes and
the actual current configuration take precedence.

### Supplied ZZZ production reference

The supplied Monitor #7820 file includes both #7820 and #7821. #7820 reports a ZZZ 3.4 preload
post and one ZZZ news delivery; #7821 reports edits to the schedule primary and ZZZ mirror for
compensation, a silent preload-card update, and two ZZZ news deliveries. Both sections report
repository persistence committed and pushed. The screenshots show the schedule card in `#schedule`,
a separate cadence-labelled preload alert and official news in `#zzz-news`, and the official
pre-download notice's 12:00 UTC+8 start. This demonstrates the established game's observed sequence,
not the new games' routes. An offline mocked-boundary regression reproduces an estimated ZZZ 3.4
preload followed by that notice and a silent in-place official-time upgrade; it is not a production
replay. No clock-only server-live claim is introduced.

The separate `new-games-private` manual research scope is a **one-shot** synthetic rehearsal,
not a route verification. It claims `tools/new_games_private_delivery_lock.json` on the development
branch before any sends and uses only `FEATURE3_TEST_WEBHOOK`. It simulates distinct destinations
inside disposable state, labels every message as synthetic, disables all mentions, and holds after
any uncertain response without retries. It sends at most nine private cards and performs at most
six in-place edits, covering primary/mirror and observed preload, maintenance, confirmed-live and
replay. All actual messages go to the same private webhook, so this cannot validate production
channel routing. If the claim or any response is uncertain, inspect the test channel and claim;
never reset the lock or rerun blindly. It does not authorize production posts or state changes.
The [one-shot run 46342151241](https://github.com/uesu/Game-Express/actions/runs/46342151241)
used code head `85905041ae1c8909521673926ef1bdf1e10a0531`, permanently claimed the lock in
`5bc8fa453e5d100b6cca703e22e24b3ded477342`, and confirmed nine sends, six edits and no replay
sends. The operator subsequently supplied screenshots showing the labelled schedule primary and
mirror cards, the Endfield observed-preload card, both maintenance cards and both confirmed-live
cards in the private test channel. They visually confirm those rendered examples, not real source
coverage or actual production channel destinations. The fixture uses artificial old dates and no
banner details or key art, so its TBA fields and absent artwork are not evidence about real feeds.
Its schedule cards retain the planned 11:00 end while the maintenance cards show a synthetic
confirmed reopening at 10:00 after correction; those are different meanings, not a live claim.

A separate one-shot `prelaunch-private` scope rehearses HNA, ANANTA and Silver Palace Feature 1
with synthetic programs, opt-in in-memory game copies and temporary state. It sends at most six
private cards (three simulated primaries and three simulated mirrors), silently edits those six
with a synthetic human override, and checks replay. Its only actual destination is
`FEATURE3_TEST_WEBHOOK`; it cannot prove production routing or source intake, and the override
does not test publisher corrections. Every card is marked private/synthetic and mentions are
suppressed. `tools/prelaunch_private_delivery_lock.json` is claimed on the development branch
before Discord requests; never reset it or automatically rerun after a failed/uncertain response.
The operator-approved [run 46357267999](https://github.com/uesu/Game-Express/actions/runs/46357267999)
used code head `c76e94a`, claimed the lock in `c91aa93`, and confirmed six sends, six edits and
no replay sends. All sent cards used the same private webhook. The edit uses a synthetic override,
not a publisher correction; no production destination has been verified by this run. The operator's
screenshots show the HNA, ANANTA and Silver Palace primary/mirror examples in the private test
channel, including the `Synthetic test update` edit, test labels and expected YouTube/Twitch buttons.
They do not verify clickable destinations or video playback. Blank artwork and TBA fields reflect
the synthetic fixtures; the January 2027 clocks and `Updated in a month` use the simulated future
test clock and are not announcements. The run emitted identical annotations during both its offline
self-test and live rehearsal; the successful live step and its assertion establish the six/six result,
not annotation count. The operator approved the previously queued CI attempt
[#724](https://github.com/uesu/Game-Express/actions/runs/46357309284); attempt 2 passed at claim
commit `c91aa93`, while the later exact-head CI is a separate run.

The publisher lists [NTE's YouTube and Twitch channels](https://store.steampowered.com/news/app/4508340/view/677387230220653924)
and [Endfield's English YouTube channel](https://endfield.gryphline.com/en-us/news/5229); no
unverified Endfield Twitch link is configured.

## Feature 4 private automation rehearsal

Run [46455088788](https://github.com/uesu/Game-Express/actions/runs/46455088788) used a new,
permanently claimed lock and the dedicated private test webhook. The real maintenance runner,
planner and media selection selected the reviewed NTE 1.5 and Endfield 1.6 phase-one clips, then
sent a separate no-ping Endfield phase-two clip; replay sent nothing. The clock, schedule and
phase-two observation time were synthetic and the state disposable; the video preflights were live.
Three Discord successes confirm delivery responses, not playback. The test did not use production
routes or state, test automatic future-version identification, or exercise a private edit. Existing
offline tests cover simultaneous known phase videos and silent higher-tier edits. The previous
phase-two rehearsal's playback was independently confirmed by the operator. Never reset or reuse
the newly claimed private lock.

## Feature 4 launch-video verification limits

Feature 4 can use a matching-version launch video from supported structured HoYoPlay/Kuro sources
or a reviewed per-version `launch_video` override; otherwise it falls back to qualifying artwork or
omits the gallery. A Tier 1 candidate must now be a direct `.mp4`/`.webm` URL whose bounded
preflight bytes and MIME agree with a video, not a PNG/JPEG/AVIF or an HTML/YouTube page. This is
not a full decode, not proof of audio or Discord playback, and not a guarantee that every version's
video is available. Prior per-version locks and corroborated renewal rules remain in effect.
Endfield's [official video page](https://endfield.gryphline.com/en-us/video) lists version trailers
alongside character and special trailers, but the public page listing alone is not a validated direct
MP4/WebM endpoint or evidence of how to bind the full archive to maintenance versions; do not turn a
YouTube page or a thumbnail into an automatic launch-video asset.

The new offline regression follows three **synthetic**, successive versions across the six existing
games plus disabled NTE/Endfield, exercises version isolation and renders all three milestone cards.
For HNA it simulates a future launcher configuration; ANANTA/NTE/Endfield use synthetic reviewed
overrides, not an invented automatic source. It does not reconstruct actual first-to-latest launch
history or verify that a publisher video exists for every version. Existing regressions separately
cover real-shaped ZZZ 3.2/3.3, GI 7.2 and signed WuWa 3.7 assets, with fake HTTP/Discord; those
examples do not prove historical coverage or playback. The separate prospective Silver Feature 4
path remains disabled and has not been verified against an actual launch notice.

### Launcher research and Monitor #7835

The supplied [Monitor #7835](https://github.com/uesu/8mqzv4k2n7c/blob/main/Game-Express%20Monitor%20%237835.txt)
reports NTE news `discovered=104, new=1, attempted=1, completed=1, recorded=104`, and its later
persistence step reports `success:pushed`. Endfield and Silver report no new item in that run.
The supplied Discord screenshot shows the NTE masked-ID notice rendered over multiple pages, and the
[official article](https://nte.perfectworld.com/en/article/news/gamebroad/20261130/265281.html)
contains the corresponding notice. The monitor summary does not identify that article by title or
prove delivery to all three games, every destination, or any Feature 4 delivery. The artifact and
screenshots are dated November 30; those are artifact timestamps, not independent proof of the
delivery time or chronology of events outside the supplied run.

A third-party [GRYPHLINE API archive](https://github.com/daydreamer-json/ak-endfield-api-archive)
records the global Windows English `get_main_bg_image` response from the publisher's launcher
web proxy. Its [source](https://github.com/daydreamer-json/ak-endfield-api-archive/blob/main/src/utils/api/akEndfield/launcherWeb.ts)
shows the request, and its [historical observations](https://github.com/daydreamer-json/ak-endfield-api-archive/blob/archive/output/akEndfield/launcher/web/6/main_bg_image/en-us/all.json)
contain image URLs and, in later entries, direct `.mp4` URLs on `gl-utils-public.hg-cdn.com`.
The response's `data_version` is empty in those entries and its MD5 is for the image, not the
video. The archive changed videos even while the image remained the same. Observation time alone
therefore does **not** establish the maintenance version, whether a change is a launch or a
mid-version update, or a clip's identity for URL renewal. The Endfield screenshot labelled 1.7
and the supplied private screenshots confirm the operator-identified examples render; that does not
supply version/phase fields in the API. The runtime now polls this slot for explicitly enabled
Endfield maintenance and can associate a freshly observed change with one named update using the
bounded heuristic described below. It labels that association as unconfirmed; the parser alone does
not establish identity. The exact GRYPHLINE CDN host is also permitted by bounded media preflight.

For NTE, the third-party [Perfect World launcher plugin](https://github.com/Vohrt/Hi3Helper.Plugin.PerfectWorld/blob/main/Hi3Helper.PerfectWorld.Core/Management/Api/PerfectWorldLauncherApiMedia.cs)
describes `Version.ini → AllFiles.xml → bgimgs/config.json` and ZIP-compressed assets; its NTE
preset is for mainland China. A local `bg.mp4`, a ZIP URL or a third-party upload is not by itself
a direct global launcher video, nor a verified maintenance-version association. An extractor
would also need strict host, archive size, decompression and identity controls and a suitable
Discord-hosted/public direct-media delivery design before use.

A further [global launcher implementation](https://github.com/budicuy/dolphin-launcher/blob/4d213cd19d53dbc28c77207295cf573f03b7ff9a/crates/game-cdn/src/perfectworld_launcher.rs)
identifies `ntecdn1/2.perfectworld.com/hd/publish_PC/launcher/Version.ini` and application
`3000001`; its manifest constructs ZIP URLs for launcher files. A separate public fetch of both
Version.ini mirrors returned a `FileListURL` under `1.0.8.1102_4`; the fetch service returned HTTP
500 for the referenced AllFiles.xml on both mirrors, so that observation does not confirm its
contents. This is a launcher software version, not proof of game version or phase. A bounded
read-only inventory has been added to the existing combined runtime probe to inspect that global
manifest on the runner. It performs up to six HEAD requests for the first three listed video files
and their ZIP paths, and fetches the listed `config.json.zip` with a 256 KiB archive cap and
64 KiB single-entry extraction limit in memory. An optional research comparison can fetch at most
one listed, config-selected MP4 ZIP, with 48 MiB limits on the archive and its single in-memory
entry, and compare its SHA-256 to the user-identified Peebify sample. The regular probe and runtime
no longer need that media ZIP to use the confirmed direct video. Neither writes media to disk or
touches a webhook or state. Matching bytes would corroborate the sample's relationship to that launcher
snapshot; it would not prove a version/phase or that the ZIP is directly embeddable. In
[read-only probe 46444914701](https://github.com/uesu/Game-Express/actions/runs/46444914701),
the official config-selected ZIP entry was 8,033,029 bytes and differed from the user-identified
Peebify MP4 SHA-256 (6,851,645 bytes). This proves only those observed bytes differed, not whether
they depict the same scene, which phase either represents, or which was available earlier.
The referenced third-party
commit is dated November 30; this is its reported metadata, not independently established chronology. A filename, timestamp or checksum alone remains no
proof of version, phase, playable direct URL or Discord embedding.

The operator-provided GI 7.2, HSR 4.7 and WuWa 3.8 CDN examples and signed ZZZ Discord example
are useful leads. Sandbox outbound restrictions prevented direct HTTP preflights of these publisher
hosts or the GRYPHLINE endpoint in this session; URL shapes and screenshots alone do not prove
reachability, bytes, source selection, version binding or Discord playback. Avoid treating the
expiring Discord URL as a stable publisher source. Historical coverage from first to latest is
still unverified. The previously completed synthetic private rehearsal did not send these videos.

## Remaining integration work and limits

The guarded initial code seed can use an alternate configured snapshot tracker if its preferred
source is unavailable, or two successfully parsed empty tracker snapshots if no active code is
listed. It still silently records the available entries and requires the dedicated route and
normal evidence checks; expiry disagreements do not hold it. A tracker missing at bootstrap gets its own first nonempty snapshot
silently seeded when it returns; this avoids mistaking historical tracker rows for new discoveries.
The trade-off is that a truly new code in that first delayed snapshot can be suppressed. An already
accepted official hit and codes already seen by an established tracker follow the usual gate.
This is an automatic bounded mitigation, not proof of complete baseline or future delivery; the
development configuration now enables both games and their guarded code readiness.

The user confirmed the intended routing: Special Programs post in the shared schedule channel and
mirror to each game channel; preload, maintenance, servers-live and phase-two cards belong in that
same respective game channel. This is an intended mapping, not a verification of the configured
production webhook destinations. The production Actions secret-list request returned HTTP 403; no
secret value or channel identity was obtained or changed.

[Private guarded-code rehearsal 46538547128](https://github.com/uesu/Game-Express/actions/runs/46538547128)
executed the real code poster with synthetic sources, timestamps and two fake route identities, all
translated to the private test webhook. The one-shot job confirmed two posts and four edits, with no
additional request on replay; it exercised fallback seeding, delayed snapshots, learned deadlines
and expiry. Its permanent lock records that run and must never be reset or reused. This does not
prove actual production routes, live source completeness, redemption or future delivery.

A further [Dolphin Launcher source review](https://github.com/budicuy/dolphin-launcher/blob/591173bbab3b0df12675e109a61b55d6c5ce5b0c/crates/game-cdn/src/perfectworld_launcher.rs)
confirms the NTE global `Version.ini`/`AllFiles.xml` lookup and selects `bg_0.png` from the manifest
for its launcher artwork. Its [NTE manifest](https://github.com/budicuy/dolphin-launcher/blob/591173bbab3b0df12675e109a61b55d6c5ce5b0c/manifests/nte.json)
references a ZIP-packaged PNG; this is not evidence of a directly embeddable or version/phase-labelled
launcher video. It is not substituted for the launcher video the operator requested.

A follow-up GitHub search examined [Game Codes API at `83b4f62`](https://github.com/fx-rw/game-codes/tree/83b4f627603dc3f1a27c54f242bdb019be0e6e79).
Its [configured sources](https://github.com/fx-rw/game-codes/blob/83b4f627603dc3f1a27c54f242bdb019be0e6e79/api/codes/sources.py)
are NTEGame for NTE and GamesRadar/Game8 for Endfield; its
[scraper](https://github.com/fx-rw/game-codes/blob/83b4f627603dc3f1a27c54f242bdb019be0e6e79/api/core/scraper.py)
uppercases codes and treats failed source reads as empty. It is not evidence of independent
redemption validation or a reliable case-sensitive baseline, so it was not added as a vote.
[Endfield Tracker](https://github.com/mentalplatypus/EndfieldTracker/tree/1a45d9a37af6216ff7bbbbc4aaaeefc098a377dc)
is a fan project stating it reads official update notes; it is not independent evidence that the
unversioned launcher background belongs to a particular phase. These are repository observations,
not a live API probe, and do not establish complete source coverage.

[Gachafeed's Endfield page](https://gachafeed.moe/endfield/codes/) says an expired label may
follow a code dropping off its source list, as well as an end date or source-marked expiry. Its
undated expired label is not proof of expiry. A conflicting active/expired claim is represented as
TBA and does not independently block a code; posted cards are not struck through automatically. This does not certify other trackers' provenance or establish redemption.

The opt-in development paths reuse the validated candidate readers and turn their `article_blocks`
into separate schedule items. Each complete listing is walked twice; the adapter reads at most
24 relevant details with concurrency 3 and returns unavailable rather than a partial result. NTE's
listing day is a year-inference hint and coarse provenance ordering key, not a publication or
milestone instant. Conflicting NTE timing notices from the same listing day are held rather than
ordered, including conflicts with retained same-day timing provenance. The persistent hold hides
contested timing and suppresses maintenance milestones, including across an outage, until a later
dated authoritative timing notice resolves it. A day-only NTE completion notice without an explicit
dated completion clock cannot establish a reopening time; a properly timestamped official X/Reddit
post or explicit dated clock is needed. Real-world runtime cost and completeness under pagination
drift or article-title changes have not been established.

On a successful complete scan with `P` listing pages and `D` selected details, schedule/maintenance
use `2(P + 1) + D` NTE requests (`P ≤ 100`, `D ≤ 24`) and `2P + D` Endfield requests (`P ≤ 20`,
`D ≤ 24`); HTTP retries can increase actual attempts. Feature 4 reuses schedule inputs in the same
run, but Endfield code intake and candidate news currently perform separate independent scans.
When both code intake and candidate news are enabled, Endfield can therefore read another `2P + 25`
requests for code intake (24 recent details plus one reviewed historical expiry detail) and `2P` for
candidate discovery, plus candidate article/media reads. NTE
candidate discovery can add `2(P + 1)`, plus article/media reads. These are structural ceilings,
not latency measurements; media, social, Reddit, other games, retries, Discord pacing and Git
checkpoints add work. When full-feature guarded codes are ready, official X code discovery also
performs a separate timeline/detail lookup alongside schedule's X intake. The candidate deadline
is checked between actions, not a hard cancellation
of an in-flight scan. Large archives or slow sources can consume the workflow's time budget; measure
on a suitably authorized read-only runner before any rollout, and do not weaken the independently
validated candidate-news snapshot or reuse it without reviewing freshness and delivery safety.
The manual `new-games-runtime` research scope runs the two games as in-memory full-feature copies
with a disposable state path, synthetic route names and a no-network Discord stub. It measures the
schedule/codes/maintenance runner plus separate candidate listing snapshots and a bounded global NTE
launcher metadata inventory; it cannot exercise the production relay, other games, persistent ledger,
candidate detail delivery, checkpoints or Discord pacing. It neither verifies production routes nor creates a complete code baseline.

One [read-only observation](https://github.com/uesu/Game-Express/actions/runs/46340677655) at
`62aa7a346c55c56d141d71fadf8129e88f95e77c` measured 16.4 seconds for the initial two-game
runner and 3.9 seconds for the additional parallel listing snapshots (20.3 seconds total). The
snapshots returned 103 NTE and 143 Endfield rows; the schedule collector found one NTE item and
no Endfield item, and the validated X-code collector found none for either game. The source
summary reported 144 successful NTE news and 48 successful Endfield news requests across these
passes, plus 24 successful and 28 failed Reddit requests. It reported no orchestration errors,
no simulated Discord calls and no state file. This single first-run measurement excludes actual
candidate details and delivery, production relay credentials, other games, a mature ledger,
Git checkpoints and Discord pacing; successful calls and empty results do not establish coverage,
source independence or a complete active-code baseline.

A second approved read-only observation at `47a98cedfdfb614638b4912521390341e4e36419`
measured [12.5 seconds for the runner plus 3.9 seconds for listing snapshots](https://github.com/uesu/Game-Express/actions/runs/46347913268).
The snapshots contained 103 NTE and 143 Endfield rows; schedule intake found two NTE items and no
Endfield item, and validated X-code intake found zero items for both. It reported zero errors,
warnings or simulated webhook calls and no state file; the boundary exclusions above still apply.
The parallel [public code-source probe](https://github.com/uesu/Game-Express/actions/runs/46347912892)
found the historical publisher examples and their deadlines, but no current official Endfield
text hits or validated X code items. Reddit was unreachable for both target communities; the NTE
NTEBuild and Fandom responses were unusable (unreachable, malformed or stale). Endfield OGC still
listed `ENDFIELDSTEAM` active while Gachafeed listed it expired. HTTP success counts from the
separate runtime observation do not contradict a parser rejecting a response as unusable. These
results remain snapshots, not independent provenance, a verified complete baseline or actual
production relay and route evidence.

Endfield maintenance cards use `AKE` as their short label without changing route aliases, which
continue to use `ENDFIELD`. The checked-in `reviewed_display_versions` table maps
exact publisher patch names for 1.1–1.7 to community numbering for **display only**; it does not
change the stable `name:` / `program:` ledger keys or link separate records. The operator identified
Sanctuary of Ink as 1.6 and World o'Shrooms as 1.7; [this community version history](https://yuanaruru.com/endfield-wiki/)
corroborates those labels and lists 1.1–1.5. The publisher notices cited above themselves do not
necessarily state the numeric label. Exact unknown names continue to display as names, and unbound
programs as “Upcoming”; new names and numbers must be reviewed, not extrapolated. This table is
not evidence for launcher media or an automatic future name/number association.

Endfield named program and update notices can share the publisher's exact patch name. An unnamed
program instead has a stable air-time identity and is displayed as “Upcoming”; it is **not**
joined to a later named patch merely because their dates are close. Consequently its schedule card
may remain unfilled until a matching named announcement is found. A manually reviewed, persistent
association mechanism is available only with explicit publisher proof and matching current official
notice; it does not itself verify the proof or merge existing delivery states. See
[configuration](CONFIGURATION.md#reviewed-endfield-program-association). No association is configured
for the real-world example. Conflicting names or program times require review. The official
[World o'Shrooms DEV Comm](https://endfield.gryphline.com/en-us/news/7011)
names the update and launch date but does not itself associate it with the unnamed program. Regional
maintenance windows must agree in UTC before a global window is used; disagreements hold display and
milestones persistently until a newer agreeing notice. When a named notice says pre-download is
already available but gives no clock, Feature 4 uses the first observation, labels it observed, and
persists it; it does not claim this was the opening time.

Banner extraction covers NTE explicitly labelled first-update S/A-class board lines with matching
A-class lists, and an explicitly dated mid-version board transition anchored to the locked prior
operator. Endfield numbered Chartered and RE-Factor operator rate-ups are handled separately; the
latter are not treated as exclusive halves. These rules do not cover every board, rerun family or
five-star rate, and intentionally leave unproven fields TBA. Media is limited to the matching
announcement's available art and the existing verification/fallback rules. Offline tests exercise
real source adapters, relay and legacy Reddit shapes, and the full runner through durable alert
deduplication and media selection. They do not establish live coverage, runtime budgets, exhaustive
publisher formats or activation readiness.

### Feature 4 media audit: ZZZ sample and source boundaries

A read-only production-state snapshot at commit `6de0bc42a799bd136b9b5117719346d0f3b31860`
recorded the ZZZ 3.4 preload at 2026-11-30 04:00:39 UTC with tier 4 and the operator's
Special Program image `https://pbs.twimg.com/media/HXNyhjFWEAA7df8.jpg?name=orig`.
The entry showed zero media edits/failed media edit attempts at that snapshot and an empty unlocked
launch-media selection. The operator clarified that this was automatic, not a manually configured
image. The [official ZZZ 3.4 Special Program post](https://x.com/ZZZ_EN/status/2122177844079988868)
and its [FxTwitter response](https://api.fxtwitter.com/status/2122177844079988868) identify the
same attached image; production [automatic state commit `729d6c0`](https://github.com/uesu/8mqzv4k2n7c/commit/729d6c095b56237c637e5f4671263ca54d5c2493)
added that exact post and image to the program cache with a `found_at` 33 seconds after the post.
The snapshot had no `zzz` 3.4 manual override. The tier-4 selection is consistent with the cached
program image; the maintenance state does not independently record the individual candidate path.
The test covers automatic cache creation and subsequent fallback using mocked transports. This
confirms what the snapshot recorded, not the complete set or availability times of publisher assets.
The production maintenance implementation was a different
blob from this draft; improvements on the draft do not alter that deployment. The screenshot showing
older HoYoPlay art is consistent with avoiding a stale substitution but does not prove every endpoint
lacked new 3.4 art. No production state, messages or locks were changed for this audit.

Offline regression models that same program image/timing, a deliberately synthetic stale Phase II
image, and a deliberately synthetic version-labelled launch image: the fallback posts immediately,
then the launch art silently upgrades the same card inside the post-delivery window. A separate regression
checks that a broken program pin does not prevent trying the existing program lookup, and that
nonnumeric Endfield identities remain guarded. These mocks do not prove any of those synthetic
launcher assets existed, when actual assets first appeared, or production delivery behavior. Current
HoYoPlay date/branch matching and Kuro dated-window matching are heuristics rather than exact
publisher phase bindings. Endfield's unversioned background now has a guarded, explicitly labelled
observational association for future named launches, described below; this is not an independent
version/phase proof. The NTE feed has its own guarded timing heuristic below; Silver future
launcher media and automatic phase-two identity remain limited.
Endfield can also use the separately version-linked launcher banner artwork described below.
HNA's launcher is currently empty,
not an active HoYoPlay integration. See [the source table](SOURCES.md#structured-launch-media-for-pre-load--maintenance-started-2026-10-21).

### Private phase-two media rehearsal

[Private run 46385624503](https://github.com/uesu/Game-Express/actions/runs/46385624503)
confirmed four sends and no replay send; its separate lock is permanently claimed. The operator's
Discord screenshots and playback report show both ZZZ gallery slots, the two Endfield cards and
NTE's video rendered, with playback reported successful. This is sample-specific Discord evidence,
not automatic version binding, publisher preflight, or a promise of future playback. These screenshots
precede the correction from `ENDFIELD`/patch name to the preferred `AKE`/reviewed number label.

The operator authorized a distinct, bounded four-card rehearsal using the existing
`FEATURE3_TEST_WEBHOOK`: one ZZZ preload with two user-identified videos, one Endfield preload,
one later silent Endfield phase-two card, and one NTE Peebify-video preload rendering sample.
Each is labelled private test, mentions are disabled, and all simulated routes terminate at that
one test webhook. The ZZZ/Endfield cards exercise the maintenance runner with synthetic plans,
a synthetic clock, disposable state and a mocked media verifier; the NTE card is a direct payload
rendering check, not runtime Peebify ingestion. Replays send no further cards. It does not test
publisher APIs, asset verification, actual phase availability or production routing. The helper
limits attempts to four in the approved order, refuses edits and other routes, and holds on the
first uncertainty. The workflow must claim and push `tools/phase2_private_delivery_lock.json`
before sending; never reset a claim or blindly retry. A successful Discord response alone does
not establish playback; inspect the private channel.

### Launcher media and phase-two follow-up

The operator's screenshots visually identify five archived Endfield channel-6 clips as 1.4, 1.5,
1.6 phase one, 1.6 phase two and 1.7 respectively. The archived API observations do not carry
those identities: neither the changed URL nor the image hash proves the version, phase, or when
both clips were first available. The user was unsure whether the second 1.6 clip was available at
preload. A later changed unversioned URL can now produce a card labelled phase two; the label denotes
a detected later background, not publisher confirmation of a phase. The NTE Drive
archive is a user-confirmed source of historical launcher backgrounds, but its folder links are
not direct Discord media; website backgrounds were explicitly rejected by the operator.

[Peebify's configuration](https://peebify.net/launcher/api.json) points to its own wallpaper
feeds for NTE, Endfield and existing games. The GPL-3.0
[lite source](https://github.com/Peebify-Launcher/peebify-launcher-lite/blob/6052988b2ea449ebc3e48e9e27ba10e9a2a5d0f7/launcher/src/backend/system/wallpaper_cache.rs)
reads `backgroundFile`, `staticFile`, and hashes from that feed, and caches them. Observed
[NTE](https://peebify.net/launcher/wallpaper/neverness-to-everness/wallpapers-slogan.json) and
[Endfield](https://peebify.net/launcher/wallpaper/arknights-endfield/wallpapers-slogan.json)
responses each supplied one hosted MP4 and hash, but no game version, phase, or original-source
provenance. The operator's supplied Discord screenshots identify the observed NTE MP4 and image as version
1.5 launcher media, the Endfield pair as the current 1.7 phase-one media, and the ZZZ pair as
3.3 phase two. The screenshots show those specific videos embedded and images rendered; they do
not prove future playback, first availability or server-side byte identity. The NTE screenshots
show the Peebify download and community Drive file have the same displayed resolution and duration
but different displayed sizes/bitrates; they do not prove original quality or identical bytes. The
third-party feed hash is not a version. These mutable URLs may change, and the screenshots are
operator observations, not independently executed playback tests. An observed WuWa feed also had
one video, which does not establish that WuWa never has a second video. Similar HoYo snapshots
contained varying image/video lists, not phase metadata. The confirmed NTE 1.5 sample is an exact-version reviewed override with full-body verification.
A separate prospective, explicitly labelled heuristic now observes the NTE feed for future changes,
as described below; the feed itself does not state a version or phase. No Peebify code was copied,
and the draft has not been deployed.

A manually reviewed per-version phase-two override can now include a verified second video in
separate galleries on launch cards, or send a separate no-ping card when first observed after the
first posted milestone. See [configuration](CONFIGURATION.md#reviewed-phase-two-launcher-media-manual-not-automatic)
for the strict recency, baseline and ambiguous-send holds. It does not automatically assign any
Peebify, GRYPHLINE or HoYo video to a phase; it excludes Peebify's mutable URL from this mechanism.
Offline tests exercise synthetic state transitions and user-identified ZZZ 3.1–3.3 URLs with mocked
network and synthetic timing anchors; they are not historical feed captures or private Discord
rehearsals. At archive commit `3ff930ba95ceb969c64ea849ab0629698eb8bad4`, the
[HoYoPlay global text-background archive](https://github.com/UIGF-org/HoYoPlay-Launcher-Background/tree/3ff930ba95ceb969c64ea849ab0629698eb8bad4/output/hoyoplay_global_text/nap_global)
contains the six user-supplied video and six image filenames under their respective July 27,
August 17, September 7, September 28, October 19 and November 9 CDN-date directories. This
corroborates archived filenames, not the numeric labels, first availability or whether a second
video was present on a preload date. The separately locked private webhook rehearsal and operator's
playback report are described above; no production change was made for that rehearsal.

The [News-Express WuWa probe](https://github.com/uesu/News-Express/pull/131) recorded on its runner
that the global legacy 3.7 background and the new-protocol background were both still the September
30 asset while the new game index advertised 3.8 pre-download. This supports retaining the guard
against attributing a stale shared launcher slot to the upcoming version; it does not prove the two
video URLs have identical bytes, nor that WuWa never rotates mid-version. For a dated Kuro background,
matching one launch window remains a heuristic rather than proof; the monitor now leaves ownership
unknown if launch windows overlap, an asset has a malformed date, or paired video/art dates are
missing or disagree. It does not fall back to the legacy memo in these cases. Existing locked media
are not rewritten by that guard. The exact GRYPHLINE media
CDN host is now permitted through the existing bounded, redirect-checked media preflight, allowing
reviewed Endfield overrides to be checked. It does not itself bind those assets to versions.

#### Endfield version-linked launcher artwork

The [launcher API archive implementation](https://github.com/daydreamer-json/ak-endfield-api-archive/blob/main/src/utils/api/akEndfield/launcherWeb.ts)
queries the public global launcher web proxy for `get_banner` and `get_announcement`; the separate
[open-source launcher](https://github.com/AugustLigh/LLauncher/blob/main/src-tauri/src/api/client.rs)
uses the same metadata endpoints. In archived English channel 6 [banner](https://github.com/daydreamer-json/ak-endfield-api-archive/blob/e0dc312f79aceac4644f822f4cfd8a3643b65e3d/output/akEndfield/launcher/web/6/banner/en-us/latest.json)
and [announcement](https://github.com/daydreamer-json/ak-endfield-api-archive/blob/e0dc312f79aceac4644f822f4cfd8a3643b65e3d/output/akEndfield/launcher/web/6/announcement/en-us/latest.json)
responses, an artwork and the explicitly named `[Meeting You in the World o'Shrooms] Version Update Notes`
share official article `/news/0740`. This is a direct link from that launcher banner to an update
article, not a claim about its separate background video. The archive commit reports November 30;
that timestamp is reported source metadata, not an independently verified present-day observation.

The maintenance path now performs one bounded read-only JSON POST for both slots when a named
Endfield milestone needs artwork. It joins only exact official article IDs, accepts only explicitly
named update notes/notices already published by launcher `start_ts`, and holds conflicting names
or multiple distinct images. It verifies the CDN image with the existing media preflight and uses it
at tier 2 only for an existing exact `name:` identity. Video remains higher priority; empty explicit
`launch_image` opts out; unbound programs, unknown URLs and the main-background video are not
bound by this article join. A separate explicitly labelled observation heuristic can associate the
main-background video as described below. Neither path creates a milestone, enables a game, or establishes phase. The two
public slots are memoized for the run, with no redirects and a 1 MiB response cap. Offline tests
exercise a reduced archive-shaped sample, malicious links, ambiguity, timing and actual mocked
runner-to-card behavior. The read-only probe checks the live slot separately; a successful join or
image preflight does not prove Discord rendering or complete historical/future coverage.

#### NTE observed-feed heuristic

For opted-in NTE maintenance with a dedicated route, one read-only request per run observes the
Peebify NTE feed. The reader accepts exactly one internally consistent video entry with the observed
HTTPS path and an eight-character URL hash prefix matching its full SHA-256; unsupported or multiple
entries are held. A first sighting is never assigned. A changed hash can be associated only when a
prior feed observation is at most 48 hours old, the change is within the bounded launch window of
exactly one officially timed numeric version, and the hash was not among the 24 retained earlier
identities. The window starts at most two days before maintenance and, when a preload time is known,
no earlier than six hours before preload; it ends one day after maintenance begins. A candidate is
streamed with the existing 48 MiB / 45-second limits and browser headers, with no redirects, and its
complete SHA-256 and MP4 format are checked before use; the digest is retained and rechecked after a
restart. Known user-reviewed overrides take precedence. A qualifying card says the association is
unconfirmed. This timing correlation does not establish that a future Peebify wallpaper is the
publisher's desired launcher background, its version or phase, nor that the mutable URL will serve
the same bytes to Discord. If the feed changes shape or the heuristic cannot match, normal fallback
remains; it never creates a phase-two card.

#### Endfield observed-background heuristic

The historical global channel-6 archive contains twelve changed snapshots: seven image-only
entries followed by five user-identified MP4s. Its 1.5, 1.6 phase-one and 1.7 phase-one clips
were observed near their updates; the 1.6 phase-two clip was observed mid-patch. These sparse
snapshots support testing a timing heuristic, not a guarantee of future changes or first availability.

When Endfield maintenance is opted in and has its dedicated route, the runner makes one bounded
read-only background POST per run, including outside launch windows to maintain a baseline. A
first sighting is never assigned. A changed publisher content-addressed MP4 may be associated only
if the prior slot was successfully observed within 48 hours, the change is within three days before
to one day after exactly one officially timed named maintenance, and the launcher's independently
joined banner and already-published update notice name that same version. The 24 most recent prior
locators are remembered; a returning one is not reclassified. An unavailable, malformed, stale,
ambiguous or unsupported response leaves the normal artwork/program fallback intact. The first
observation and association survive restarts, with baseline refreshes no more often than six hours.
The exact reviewed override still wins. A qualifying video uses the existing bounded preflight and
24-hour silent upgrade; its card explicitly says its version association is unconfirmed. This is
an inference, not an assertion from the publisher, and it may miss a real video or occasionally
associate the wrong one. The separate mid-update detection described below can label a later
change as phase two, without claiming publisher confirmation.

The operator's latest screenshots show the previously tested NTE 1.5 and Endfield 1.6 phase-one
and separate phase-two private cards rendering, including the AKE label and video controls. They
confirm those examples, not the new prospective heuristic, an actual production route, or future
asset availability. The times in that private rehearsal were synthetic.

#### Reviewed Endfield media catalogue

`config/overrides.json` records the operator's visual identification of the **publisher-hosted**
1.5, 1.6 phase-one and phase-two clips and 1.7 phase-one clip. The 1.5 label is joined to the
already-reviewed exact patch name Dreamscape of Wind and Snow. The [channel-6 archive](https://github.com/daydreamer-json/ak-endfield-api-archive/blob/06e82a5480b71b01d6549dc00382441ed29b1c7e/output/akEndfield/launcher/web/6/main_bg_image/en-us/all.json)
recorded the 1.5 clip on 2026-09-01 22:18:03.491 UTC; the threshold rounds up to the next second.
The same archive recorded the operator-identified 1.4 clip on August 9, mid-patch. Its phase is not
established, so it remains research-only rather than being incorrectly classified as launch media.
The channel-6 archive's immutable
[1.6 observation](https://github.com/daydreamer-json/ak-endfield-api-archive/blob/95fd562163cf1152d2101698fbd1da6a8fed43f7/output/akEndfield/launcher/web/6/main_bg_image/en-us/all.json)
and [1.7 observation](https://github.com/daydreamer-json/ak-endfield-api-archive/blob/6c2193683ef8eb10d814d9da1d472ecead6cfeaf/output/akEndfield/launcher/web/6/main_bg_image/en-us/all.json)
record 1.6 phase one at 2026-10-14 22:06:50.957 UTC, phase two at 2026-11-05
04:02:36.423 UTC, and 1.7 phase one at 2026-11-24 22:13:50.659 UTC. The configured
thresholds round **up** to the next second. These are archive observations, not proof of first
availability or of the numeric/phase labels, which are the user's visual identification.

The maintenance planner consults this bounded manual catalogue only for an existing exact
`name:` identity, or an already-reviewed `program:` binding to that exact name; conflicting
bindings hold. It never creates a version, timing, rollout, or launch event. A direct
per-identity override wins, including explicit empty values. The normal tier-1 URL/signature
preflight, lock, fallback and 24-hour higher-tier edit rules still apply. The phase-two record
uses the existing inclusion or later silent-card path, with the same first-observation boundary,
12-hour recency, seed and ambiguous-send holds. It cannot backfill a historical phase-two card
on a new installation. The records are manual reviewed associations, **not** automatic
classification of the live GRYPHLINE API. No publisher claim is made that the clips were
available during preload, nor does a bounded preflight prove playback or immutability.

The read-only new-game probe additionally checks five fixed publisher MP4s with the normal
bounded format preflight, with no Discord requests or production state. A passing check is not a
full download, independent visual identification or proof of availability on earlier dates.
The operator-confirmed NTE 1.5 Peebify MP4 is now connected as an exact-version override. The
runtime hashes its entire response with a 48 MiB limit, 45-second timeout, browser headers and no
redirects before accepting it; a changed, invalid or unavailable response falls back normally.
The URL remains mutable between that check and Discord's own fetch, so the digest is not an
immutable-hosting guarantee. The operator confirmed playback in private rehearsal; the check does
not establish original first availability or a phase. The read-only probe exercises the same
production video verifier and independently hashes the fixed image without persisting media.

The live fallback depends on official
account verification and availability. Current evidence does not justify predicting pre-loads,
claiming exact preload opening from an “already available” article, or inferring servers live
from the scheduled end. Completion continues to require the established confirmed live signal.
No state reset, production workflow, Discord send, or activation was performed for this research.

### Historical launcher pattern probe

Read-only GitHub archive inspection found the operator-supplied ZZZ video and image filenames in
[UIGF global `nap_global` archive](https://github.com/UIGF-org/HoYoPlay-Launcher-Background/tree/3ff930ba95ceb969c64ea849ab0629698eb8bad4/output/hoyoplay_global_text/nap_global):
video file additions were recorded in commits `ef54ca78bd1a` (September 9), `43aad5d47e0c`
(September 30), `9efe84345ed1` (October 21), and `8b943afcd47e` (November 11, 2026).
The latter two filenames match the user's 3.3 first/later examples. The path date is an asset
path, and a Git commit is an archive observation, not proof of first availability, a phase label,
or a paired API response. The operator supplied the 3.3 phase associations. The earlier two files
are historical changes, not independently identified phase events.

The [Endfield channel-6 archive](https://github.com/daydreamer-json/ak-endfield-api-archive/blob/e0dc312f79aceac4644f822f4cfd8a3643b65e3d/output/akEndfield/launcher/web/6/main_bg_image/en-us/all.json)
records the visually identified 1.6 videos on October 14 and November 5 with the same image URL
and MD5. It also records two distinct image URLs on March 11–12 with identical reported image
MD5. Runtime preserves this optional publisher-reported hash and does not treat a URL-only image
change with the same hash as a new image; this is a metadata-based duplicate guard, not a verified
full-file hash. Missing hashes fall back to URL identity and cannot rule out duplicates. The
checked-in four-row archive excerpt is replayed offline; poll intervals, update identity and
webhook responses in the replay are synthetic, not historical delivery evidence. Sparse archive
rows alone do not satisfy or prove the 48-hour active-observation guard.

`tools/phase_media_probe.py` and the `phase-media-readonly` workflow scope check a current public
launcher snapshot and bounded media signatures for fixed user-identified examples, without
credentials, Discord or production state. Such preflights cannot establish playback, first
availability, version, or phase. A later background is not itself proof of a publisher phase;
the listed historical cases are not a universal pattern.

### Observed mid-update launcher changes (draft)

In addition to launch-window selection, a newly detected and verified ZZZ or Endfield launcher
video or image observed during a current update can produce a silent background-update card.
For Endfield, an automatically observed change is titled **Dynamic Background Updated**, not
Phase 2: the version association uses timing, and neither that association nor the phase is
publisher-confirmed. Separately reviewed phase-specific media can retain a Phase 2 title. The
ZZZ observed-change presentation retains its existing Phase 2 label. The prior observation must be no more than 48 hours old; first
sightings, reused media, changes more than 12 hours old, and historical baselines do not post.
A unique latest officially timed update no more than 60 days old and a posted or seeded launch
milestone are required. A lower-tier posted milestone can still upgrade during its 24-hour media
window; a tier-1 video remains locked and a different later asset posts separately. Known upcoming maintenance within three days or conflicting/held timing blocks the
inference. These intervals are conservative safety bounds, not asserted publisher schedules;
if information is missing or an update changes unusually early/late, the event can be held.
ZZZ requires the publisher CDN; Endfield requires the publisher content-addressed path. Both use
bounded media preflight, not a full playback test. NTE is excluded from phase-two posting. Posted and ambiguous outcomes are
persisted and imported from peer state to prevent routine replays, but this is not a distributed
lock and cannot eliminate a crash between Discord accepting a POST and state persistence.
A subsequent dedicated-channel rehearsal exercised this path with synthetic state and verified clips;
it did not establish future attribution or playback, and the path is not deployed.

### Dedicated-channel rehearsal and settings inventory

The operator-supplied `variables and secrets for game express.txt` lists 36 development secret
names and 35 production names; only the development list contains the private-test secret. Both
lists include the two game-specific code, news, maintenance and schedule-mirror secret names and
the shared schedule secret. All 15 variable names appear in both inventories, including
`MAINTENANCE_GAMES=genshin,starrail,zzz,wuwa,nte,endfield` and `CODES_MARK_EXPIRED=off`.
The file is an operator inventory; API requests to list current repository variables returned 403,
so it is not an independent current-state verification of production settings or secret values.

[Dedicated rehearsal 46547916513](https://github.com/uesu/Game-Express/actions/runs/46547916513)
verified the **development repository's** configured webhook channel metadata: each game's code,
maintenance, schedule-mirror and news routes point to that game's named channel; the two game
channels, schedule and private test channel are distinct. It then used the existing planners with
synthetic sources and disposable state, sending 16 clearly marked, no-ping test cards and editing
six of those test messages; replay added none. The cards went to the actual two game channels and
the shared schedule channel, not the private channel. The new observed-background path, reviewed
media, and default-off code expiry behavior were included. The job's Discord responses and
preflights do not verify how the cards render or play in a user's client; operator review is still
needed. Its permanent lock `tools/dedicated_channel_rehearsal_lock.json` is claimed by this run;
never reset or reuse it. This does not test production-repository secret values, prove real source
completeness or redemption, or constitute live activation.

### Source-backed dedicated-channel rehearsal

[Run 46573336177](https://github.com/uesu/Game-Express/actions/runs/46573336177) fetched public
sources afresh, verified the development webhook channel metadata, permanently claimed the new
`tools/live_dedicated_delivery_lock.json`, and confirmed 17 **labelled, no-ping test posts** to the
NTE, Endfield and shared schedule channels. It used disposable state and never accessed production
state. This was a new one-shot lock, not a reset of an earlier claim. Never reuse or reset it.

* Nine were rendered source-data examples: primary and mirrored schedule/update cards for each
  game, one maintenance card per game, one tracker-code test card per game, and an explicitly
  historical Endfield later-background example. The code cards deliberately include both tracker
  active-labelled and expired-labelled examples for testing; the tracker status was not independently
  verified and this manual display does **not** change the production no-auto-expiry behavior.
* Four were primary/mirror posts by the **actual schedule planner**, replaying fetched official
  NTE 1.5 and unnumbered Endfield program announcements with synthetic time and isolated state;
  replay added no posts or edits. The Endfield reveal does not establish a numeric update version.
* Four were posts by the **actual Feature 4 planner**, using preflighted reviewed NTE 1.5 and
  Endfield 1.6/1.7 media, with synthetic preload/observation times and isolated state; replay added
  none. Preflight is not proof that video plays in Discord. The source notice says Endfield
  pre-download was available but did not provide its starting instant; NTE 1.5 has no established
  preload start. The artificial preload times are explicitly labelled on the test cards.

The source-backed dry run [46573168434](https://github.com/uesu/Game-Express/actions/runs/46573168434)
ran the same planners and validated 17 payloads using a fake transport before the send. The
actual send's Discord results confirm acceptance, not client rendering or playback. The guarded
code poster's baseline, admission, disagreement and deduplication paths were tested in earlier
synthetic rehearsals; the tracker examples in this run were rendered manually, not posted through
that admission gate, and no code was redeemed. There was no current Endfield later-background change
proved by this test and no new ZZZ channel send. Production secret destinations, initial production
state, attended first run and deployment are still unverified.

At this rehearsal the runner clock was December 1; “active”, “expired” and “current” in live
tracker snapshots are source labels observed under that runner clock, not independently established
as of another date. These historical examples
are not forecasts. Neither these tests nor bounded media checks can guarantee future operation.

### Reviewed Endfield program association

The [official program replay](https://www.youtube.com/live/7YZ4VIUwn5c) names
“Meeting You in the World o'Shrooms” in its description, independently linking the
[November 21 announcement](https://x.com/AKEndfield/status/2122162758519025850)
to the named [update notice](https://endfield.gryphline.com/en-us/news/3835).
The number 1.7 is a community convention, not a claim that the publisher numbered
this announcement; the same program also previews a separate 2.0. The reviewed
mapping requires those exact sources and refuses to silently merge existing separate
schedule or maintenance delivery identities. A matching announcement and notice in
the same intake batch may establish the link without requiring a previous state lock.
A notice alone still cannot create a Special Program card; it is tracked until an
eligible program exists. Existing conflicting delivered identities require manual review.

### ZZZ older-version follow-up (read-only so far)

Development [route check 46584216249](https://github.com/uesu/Game-Express/actions/runs/46584216249)
read webhook and channel metadata without posting: ZZZ news and maintenance webhooks
resolved to the same channel, named `🏭┊zzz-news`. This does not verify production
secrets and does not constitute a 3.1/3.2 send.

The pinned [UIGF archive tree](https://github.com/UIGF-org/HoYoPlay-Launcher-Background/tree/3ff930ba95ceb969c64ea849ab0629698eb8bad4/output/hoyoplay_global_text/nap_global/video)
contains an earliest *listed* ZZZ video path dated November 24, 2025; it is not
proof of the earliest ever publisher availability or of that asset's game version.
The official HoYoLAB notices for [3.1](https://www.hoyolab.com/article/46015487)
and [3.2](https://www.hoyolab.com/article/46604333) give their respective
pre-download and maintenance start times, and estimate five hours of maintenance;
they do not establish which archived files were active, prove actual reopening,
or prove the user-labelled launch/phase-two media associations. A separate
bounded sender, live source preflight, and a fresh one-shot lock are still required
before any historical ZZZ channel tests. The previously claimed lock must not be
reused. Sparse archives and synthetic replays do not establish full historical coverage.

### Historical rehearsals and bounded early-version evidence

[ZZZ rehearsal 46585100536](https://github.com/uesu/Game-Express/actions/runs/46585100536)
verified the development news route, official 3.1/3.2 notices and four video signatures, then
sent six silent, labelled TEST posts with isolated state. Replay sent none. The later phase-two
observation times were simulated. The signatures and identified clips do not establish phase,
first availability, actual reopening or Discord playback. The one-shot lock is permanently
claimed; do not reset or retry it. Discord acceptance is not a rendering or playback check.

[Combined schedule rehearsal 46586162231](https://github.com/uesu/Game-Express/actions/runs/46586162231)
verified the shared schedule and two distinct NTE/Endfield development mirrors and fetched two
program announcements and three exact publisher notices. The real schedule planner made four
silent, labelled historical TEST posts, then edited those same four messages and replayed without
additional sends or edits, with isolated state and simulated historical clocks. Its one-shot lock
is permanently claimed. The Endfield 1.7 label is a reviewed community display convention, not
publisher numbering. No production state or deployment was involved. The read-only
[preview 46586052142](https://github.com/uesu/Game-Express/actions/runs/46586052142) first
exposed that multiple special-banner lines could reorder after JSON state serialization, causing
an unnecessary edit on replay. The card now preserves source order in an explicit list and uses a
deterministic fallback for older records; a regression covers the save/reload boundary.

Early-version sources are evidence for specific historical windows, not a complete automated
first-to-latest reconstruction: the [official NTE 1.1 notes](https://nte.perfectworld.com/en/article/news/gamebroad/20260602/262479.html)
state planned June 3, 2026 maintenance from 06:00–11:00 UTC+8. The [official Endfield named update
preview](https://endfield.gryphline.com/en-us/news/9570) states planned Asia maintenance March 12,
2026 06:00–12:00 UTC+8 (the 1.1 label is a display convention). The [official ZZZ launch notice](https://zenless.hoyoverse.com/en-us/news/124534)
states pre-download from July 2 and planned launch July 4, 2024 at 10:00 UTC+8; launch is not
maintenance. None establishes actual completion, exact preload start when unspecified, video
availability, delivery to Discord, or coverage for every intervening version. Those older notices
have not been exercised as end-to-end delivery rehearsals.

### Screenshot review and follow-up coverage

The operator confirmed that the ZZZ 3.1/3.2 images shown in the rehearsal and the Endfield
media are correct; the supplied screenshots also show the TEST-labelled ZZZ cards, NTE 1.5
and Endfield 1.7 primary/mirror schedule cards. Still images show the video player and preview,
not playback. They do not show every earlier test message, so they cannot establish whether
those messages remain in the channels or have been cleared.

The older official ZZZ notices for [2.7](https://zenless.hoyoverse.com/en-us/news/163212),
[2.8](https://zenless.hoyoverse.com/en-us/news/163828), and
[3.0](https://zenless.hoyoverse.com/en-us/news/164732) give pre-download starts of March 22,
May 4 and June 15, 2026 at 12:00 UTC+8, respectively, and maintenance starts of March 24,
May 6 and June 17 at 06:00 UTC+8, with five-hour estimates. Extraction fixtures cover those
actual excerpts; they are not proof of a historical video, phase assignment, reopening, source
discovery or live-channel delivery. Future historical rehearsals must verify those independently.
A missing actual completion signal must not be replaced by the scheduled maintenance end, nor
must a missing exact preload time be invented from a notice date.

### Actions approval and read-only fallback

Bot-pushed one-shot claim commits can trigger a pull-request CI run that GitHub holds for
maintainer approval. That is GitHub's execution safeguard, not a failure of the guarded source
probe or Discord send. A later maintainer-pushed commit generated a separate passing PR run. CI
now also permits manual `workflow_dispatch` against a selected ref, with the same read-only test
jobs. This can provide a separate validation result when a bot-triggered PR run is waiting; it
does **not** approve that run or guarantee it satisfies branch-protection required PR checks.
The automation job remains PR-event-only. Do not use `pull_request_target` to run untrusted PR
code or loosen repository approval/secret settings to silence the prompt. The production
monitor and guarded delivery claims are unchanged.

A follow-up read-only older ZZZ probe held before any Discord send: the third fixed X post
was unavailable through the configured adapter, and a direct official-site fetch did not pass
its parser preflight. The official website pages above were independently readable for research,
but a source page in a browser is not proof that the production intake can retrieve it. The
unready probe was removed instead of leaving a broken manual workflow. No 2.7/2.8/3.0 test
messages were sent. Matching archived filenames to versions or phases remains unverified;
therefore no historical videos were assigned on that basis.


### Older ZZZ source-backed notice rehearsal

The earlier failed probes sent no messages. The official HoYoLAB notices for
[2.7](https://www.hoyolab.com/article/44286983), [2.8](https://www.hoyolab.com/article/44915538),
and [3.0](https://www.hoyolab.com/article/45467132) were subsequently fetched via the existing
HoYoLAB full-post adapter, with publisher identity, titles and timing checked. The read-only
[preview](https://github.com/uesu/Game-Express/actions/runs/46589942160) passed the real
maintenance planner with fake transport and isolated state. The first delivery attempt
[46590023063](https://github.com/uesu/Game-Express/actions/runs/46590023063) stopped before
the claim and any send because its initial lock value did not match the claim guard. Its lock
remains untouched. A fresh separate lock with the correct initial value was used for
[46590154423](https://github.com/uesu/Game-Express/actions/runs/46590154423): the route and
notices were revalidated, six silent TEST posts (preload and maintenance per version) were
confirmed in the dedicated ZZZ channel and replays added none. Historical clocks were simulated;
no video, phase mapping, or actual reopening was asserted. The new lock is permanently claimed.
This is not a complete end-to-end test of every requested milestone.

The [official Endfield Steam milestone announcement](https://endfield.gryphline.com/en-us/news/3838)
explicitly identifies ENDFIELDSTEAM and its redemption period; this is publisher evidence, not
proof that a user redeemed it. The existing offline regression exercises the official article
reader and production code gate with reconstructed source data and a historical clock; it is not
new live-channel delivery evidence.

### Integration after #190 and additional 3.4 / code-gate evidence

PR #190 is merged. Its final [operational verification](https://github.com/uesu/Game-Express/pull/190#issuecomment-7308077196)
records two successful monitor runs and one enabled external-cron recurrence, not a guarantee
that future GitHub approval or service failures cannot occur. This branch merged the new main;
the active `game_express.yml`, reviewed-main private-delivery workflow and claims implementation
were retained unchanged from main. Older branch-bound one-shot send scopes remain retired. The
combined local suite passed 1,107 tests and 168 subtests after integration.

[ZZZ 3.4 read-only runner/planner check 46629022997](https://github.com/uesu/Game-Express/actions/runs/46629022997)
retrieved the [official 3.4 notice](https://www.hoyolab.com/article/47606997), discovered it
through `runner.run_once`, and observed HoYoPlay live 3.3 / pre-download 3.4. All four
user-provided video/image URLs appeared in the actual basic-info response and passed bounded
format preflight. The fake-transport production planner replay at a simulated preload-time
selected the user's second WebM URL; it made one card and replay made none. The launcher data
were observed at probe time, not verified at that earlier simulated time. With the actual probe
clock, the official preload start was already outside the production 12-hour posting window:
the planner correctly made no backfill. This does not prove a 3.4 post reached Discord or that
either video plays there. The first [preview 46627739154](https://github.com/uesu/Game-Express/actions/runs/46627739154)
failed due to its incorrect expectation of a late post; it did not contact Discord.

[Official code-gate preview 46628721657](https://github.com/uesu/Game-Express/actions/runs/46628721657)
retrieved and validated the historical [NTE official X detail](https://x.com/NTE_GL/status/2112884105264394380)
(NTENIGHT1021) and [Endfield publisher detail](https://endfield.gryphline.com/en-us/news/3838)
(ENDFIELDSTEAM). The NTE timeline was supplied a known ID; its author, ID, body and timestamp
still came from the real detail adapter. The Endfield real detail was parsed with the configured
code parser and passed as the corresponding official hit; it did not exercise a historical
full-listing snapshot. `codeposter.run` accepted each at a simulated historical clock using
fresh already-bootstrapped disposable state and fake transport, replayed with no second send,
and rejected both at the actual probe clock after the publisher's deadline. It did not redeem
or send either code to Discord. Earlier [46628470129](https://github.com/uesu/Game-Express/actions/runs/46628470129)
and [46628603150](https://github.com/uesu/Game-Express/actions/runs/46628603150) failed before
any Discord send; the first/second harness had not passed a verified X item via the guarded
social-item path. That was corrected without touching production state.

[Live NTE/Endfield discovery 46627787311](https://github.com/uesu/Game-Express/actions/runs/46627787311)
found the current [NTE December 2 maintenance notice](https://nte.perfectworld.com/en/article/news/gamebroad/20261130/265298.html),
with scheduled 06:00–11:00 UTC+8 and an explicit early/late caveat. At that probe the planner did not
associate it with a new version: it intentionally avoids overwriting a previous launch's
maintenance with an unnumbered mid-version notice. At that time there was a **standalone maintenance
coverage gap**; this was not evidence the servers were live or that a message was delivered. Do not guess a
version identity or convert the scheduled end to observed reopening. Endfield's named current
update was extracted; current code sources disagreed on ENDFIELDSTEAM and several NTE sources were
unavailable, so source claims do not prove redemption.

**Still not a full test or merge-ready sign-off:** the new runs above were read-only or used fake
transport. Missing inspection coverage includes actual dedicated-channel delivery and media
playback for ZZZ 3.4 and older versions, actual code-gate channel posts, standalone NTE
mid-version dedicated delivery, additional current/older NTE/Endfield milestones and all
other requested feature paths. Historical media attribution and actual reopening need their own
source evidence. The reviewed-main-only secret-bearing delivery boundary must not be silently
bypassed to manufacture a passing test; any new test channel delivery needs a reviewed secure,
permanent one-shot mechanism and explicit reconciliation of prior claims.

### Standalone NTE event safety investigation

The existing launch guard remains in place. An experimental date-keyed standalone planner was
**not retained**: local, isolated probes showed that a postponement could leave the old persisted
window active, and a notice revised to a different calendar day could produce a second identity.
Neither probe sent a Discord message. Duplicated publisher articles and source outages make a
simple timestamp or date key insufficient to establish correction identity. The replacement
implementation uses a separate event ledger with source aliases and sticky holds for conflicting or
moved windows and postponements. It preserves holds and ambiguous delivery through peer merges and
does not overwrite numbered launch timing. Holds are deliberately not automatically cleared: a
correction requires reconciliation, and a scheduled end is not evidence of actual reopening. `test_nte_midversion_postponement_and_reschedule_do_not_replace_launch`
checks only the existing launch-protection behavior; it does **not** implement or test delivery of a
standalone maintenance event.


[Read-only NTE event rehearsal 46636134886](https://github.com/uesu/Game-Express/actions/runs/46636134886)
retrieved both official December 2 articles through the real listing/detail readers. The actual
standalone maintenance planner produced one fake-transport card with one publisher image at a
simulated milestone clock; replay, including a source outage, produced no extra send or edit.
The card labels the end as scheduled, and no Servers Live post was asserted. This was **not**
a Discord delivery or playback inspection. Cancellation and ambiguous corrections are held,
not automatically reconciled; independent live evidence is still needed for reopening.

Standalone NTE completion is separately gated from schedule intake: it requires a dated,
matching official `@NTE_GL` post whose independent detail verifies the account and post ID,
explicitly says the servers are back online, and falls in the bounded event window. Regional,
undated, conditional or ambiguous notices are not global reopening evidence. The silent live
card labels the social post time as an observation, not the precise reopening time. A matching
dated denial holds completion for review; if an earlier live card was already sent, the hold
raises a warning but does not automatically retract or edit that card. Holds and interrupted
posting intents survive peer merge. This deliberately narrow parser may miss unfamiliar official
formats; source outages, scheduled end times and regional completions never imply reopening.
A completion post's unrelated conditional support advice (for example, "If you run into any
issues ... contact support") is no longer treated as a condition on an explicit servers-online
statement. Conditional reopening clauses still fail closed, and denial or regional checks cover
up to the first 4,096 characters of the post. This parser correction alone does not establish that
the timeline or ID/author-verified detail source delivered a particular post in production.

An older standalone cancellation holds nearby events for seven days as possible unlinked moves.
Within the following 90 days it also holds events whose earliest publisher listing day is no later
than the cancellation day, but not unrelated later announcements. Same-day ordering is unknown and stays held. Earliest listing-day
provenance merges conservatively across peers; older records without it fail closed. Previously
held events are never automatically released. NTE's numbered-version extraction also rejects
region-specific or explicitly corrected/denied completion notices, so an Asia/SEA-only reopening
cannot produce a global Servers Live milestone through that separate path.

The `nte-completion-dedicated` private delivery profile is a reviewed-main-only, manual,
first-attempt-only rehearsal for the June 24 standalone lifecycle. Before claiming its unique
`private-nte-completion-dedicated-v1` key, it reads the real publisher article and ID/author-checked
social detail, runs the production intake and planner with a simulated clock and fake transport,
and checks that the NTE news and maintenance webhooks resolve to the expected dedicated channel.
Only a fresh permanent claim authorizes the two silent, clearly historical TEST posts. It uses
isolated state, disallows edits and extra posts, and holds all ambiguous outcomes. The fixed
historical candidate IDs do not establish live timeline discovery; a Discord acceptance is not
proof of client rendering. This profile has not been run as a real delivery on this branch.

### Dedicated-channel coverage reconciliation and monitor summary

The table below distinguishes **confirmed Discord acceptance** from a fake-transport
planner rehearsal. All TEST deliveries used isolated state, silent mentions, and historical
simulated clocks; their permanent one-shot claims must not be reset. Acceptance is not proof
of Discord client playback. Screenshots establish rendering only for the cards actually shown.

| Requested area | Evidence | Remaining gap |
| --- | --- | --- |
| ZZZ 3.4 | [46634053136](https://github.com/uesu/Game-Express/actions/runs/46634053136) fetched the official notice and exercised preload and maintenance with fake transport and simulated clocks. The earlier production-state snapshot recorded an automatic 3.4 preload card; it was not a new dedicated TEST delivery. | No confirmed dedicated TEST delivery for both milestones, media playback, or observed servers-live. |
| ZZZ 3.3 | Offline media-selection fixture and official program pin. | No source-backed dedicated TEST delivery of preload, maintenance, or servers-live established here. |
| ZZZ 3.1 / 3.2 | [46585100536](https://github.com/uesu/Game-Express/actions/runs/46585100536): six confirmed dedicated TEST posts for preload, maintenance and later media; source notices fetched, media later-observation clocks simulated. User screenshots show sample cards. | No proof of the exact original media availability time, actual reopening, or playback for every card. |
| ZZZ 3.0 / 2.8 / 2.7 | [46590154423](https://github.com/uesu/Game-Express/actions/runs/46590154423): six confirmed dedicated TEST posts, one preload and maintenance per version from fetched official notices. | No verified historic media or servers-live delivery; schedule/mirror matrix incomplete. |
| NTE and Endfield schedule | [46586162231](https://github.com/uesu/Game-Express/actions/runs/46586162231): four real planner posts and four edits across shared schedule and the two game mirrors, from official source data; screenshots show the sample cards. | Not coverage for every older version. Endfield 1.7 is a reviewed community display label. |
| NTE / Endfield preload/media | [46573336177](https://github.com/uesu/Game-Express/actions/runs/46573336177): four confirmed dedicated TEST posts from Feature 4 planner with synthetic preload/observation times. | The cited NTE 1.5 and Endfield notices do not establish exact preload start times; playback and all older releases remain unproven. |
| NTE standalone maintenance / servers-live | [46644298542](https://github.com/uesu/Game-Express/actions/runs/46644298542): two confirmed dedicated TEST posts from real June notice and official completion post; screenshot confirms rendering. | Exact historical reopening time and other NTE versions are not proven. |
| Endfield maintenance / servers-live | 46573336177 includes a source-data maintenance rendering example, not comprehensive production-planner lifecycle proof. | Dedicated planner test for observed servers-live and the requested historical matrix remains incomplete. |
| Codes | [46633801842](https://github.com/uesu/Game-Express/actions/runs/46633801842) exercised historical publisher data and the actual code gate with fake transport. | No real dedicated gate delivery or successful redemption proven. |

Production [monitor #17 / run 46646788549](https://github.com/uesu/8mqzv4k2n7c/actions/runs/46646788549)
reported `no verified source (inactive)` from the separate legacy HoYoLAB/Kuro news loop for
NTE and Endfield. Their enabled official-site reader then reported 143 and 106 recorded entries
respectively, both `up-to-date`, with `new=0`, `attempted=0`, `completed=0`. These counts
show that run's discovery/ledger status, not fresh delivery. This was misleading status wording,
not proof that the official-site readers were inactive. The ordinary loop now omits that line for
candidate sources when their separate pipeline is opted in; its own status or warning remains
responsible for reporting holds and failures. With that pipeline disabled, the line explicitly
says only the standard HoYoLAB/Kuro reader is inactive. This change does not enable or disable
any source, delivery, or state transition.

### Follow-up dedicated-channel tests: ZZZ 3.3 / 3.4 and older new-game milestones

The following update supersedes the corresponding missing-delivery statements in the table above;
other missing cells remain missing. These are new independent permanent claims, not resets of
prior claims. They use isolated state and TEST-labelled, silent messages; no production state was
modified. Successful HTTP responses are Discord acceptance, not proof of playback or a screenshot.

* [ZZZ run 46651924341](https://github.com/uesu/Game-Express/actions/runs/46651924341), claim
  `private-zzz-latest-dedicated-v1` status `sent`: verified both official HoYoLAB notices and
  three user-identified publisher-CDN video signatures, checked that news and maintenance routes
  resolve to the dedicated ZZZ channel, then sent five production-planner messages: 3.3 preload,
  maintenance and later-media; 3.4 preload and maintenance. Source preflight was independently
  exercised by [46651330325](https://github.com/uesu/Game-Express/actions/runs/46651330325)
  with fake transport. All clocks and the later media observation were simulated; a CDN signature
  does not establish availability at that clock, phase identity, or playback. No reopening was
  asserted. The 3.4 maintenance TEST is not a claim that the real maintenance has occurred.
* [Endfield/NTE run 46653126597](https://github.com/uesu/Game-Express/actions/runs/46653126597),
  claim `private-new-games-history-dedicated-v1` status `sent`: checked distinct dedicated routes,
  fetched three Endfield official update notices and a September NTE publisher notice plus its
  verified official completion post, and ran the real maintenance planner. Six silent Endfield
  TEST messages cover 1.5, 1.6 and 1.7 display labels, each with observed-preload and maintenance;
  two NTE TEST messages cover September 9 standalone maintenance and the completion observation.
  The Endfield source gives pre-download availability but no exact start: those observation times
  are simulated and labelled observed, not claimed as historical start times. Endfield numeric
  labels are reviewed community conventions. No Endfield reopening was asserted. The NTE
  completion message reports the source observation, not an exact reopening time. No media was
  claimed for the Endfield historical examples. Preflight
  [46652572648](https://github.com/uesu/Game-Express/actions/runs/46652572648) used fake transport.

The complete requested cross-product is still **not** established: in particular, ZZZ
servers-live evidence for these historical versions, ZZZ schedule/mirror tests across every
requested version, and Endfield servers-live and additional NTE versioned milestones remain to be
researched and tested. Do not substitute a maintenance estimate for an observed server reopening,
replay either claimed profile, or infer visual playback from HTTP acceptance.

### ZZZ seven-version primary/mirror schedule test

[Run 46654832261](https://github.com/uesu/Game-Express/actions/runs/46654832261) verified
all seven official X program announcements and matching HoYoLAB update notices (2.7, 2.8 and
3.0–3.4), the distinct schedule and ZZZ-news mirror destinations, and then used the production
schedule planner to create **14 silent TEST posts** (one primary and one mirror per version).
The planner updated those same messages with the official maintenance notices (**14 confirmed
edits**); replay produced no extra posts or edits. All clocks and state were simulated/isolated;
this is Discord acceptance, not proof that every client rendered it. The separate permanent claim
`private-zzz-schedule-history-dedicated-v1` is `sent`; never reset or rerun it. The source-only
[fake-transport preflight 46654287979](https://github.com/uesu/Game-Express/actions/runs/46654287979)
preceded delivery. This supersedes the earlier missing ZZZ schedule/mirror row but does not prove
historical server reopening, playback, every banner field, or Endfield/NTE older-version coverage.

### Earlier NTE and Endfield dedicated milestone tests

[Run 46656292850](https://github.com/uesu/Game-Express/actions/runs/46656292850) confirmed
nine more silent, labelled TEST posts after official-source and route preflights: Endfield
1.3 and 1.4 observed-preload and maintenance (four posts), and NTE 1.1 through 1.5
maintenance (five posts). Endfield numbers are reviewed display labels; the publisher names
are the durable identities. Their preload observation times, and all rehearsal clocks/state,
were simulated; the notices do not establish exact preload start times. No servers-live or
historical media was asserted. Replay sent nothing. The independent permanent claim
`private-new-games-early-dedicated-v1` is `sent`; never reset or repeat it. Source-only
[fake-transport preflight 46655755006](https://github.com/uesu/Game-Express/actions/runs/46655755006)
preceded the delivery. Discord acceptance alone does not prove client rendering or playback.

### Follow-up: source/media selection and production safety hold

The seven-version ZZZ schedule rehearsal disabled banner lookup sources and is
not a full production banner-enrichment test. The earlier Endfield/NTE historical
milestone rehearsals also deliberately supplied `overrides={}` and a no-media
fetcher; their empty galleries do not demonstrate that the live media sources
were unavailable. Earlier synthetic/private video tests are not proof that a
particular video was available at the simulated historical clock.

The follow-up adds co-observed, version-associated ZZZ launcher video pairs to
one milestone, while preserving later observed-background delivery and media
fallbacks. NTE standalone maintenance keeps its date-keyed event ledger but can
display an unambiguous active official version; absent evidence, the card says
`[NTE]` rather than guessing a version. Official matching NTE/Endfield notice
images can be used as fallback media. Historical archive observation dates do
not prove video availability at preload.

Production monitor [run 46721328271](https://github.com/uesu/8mqzv4k2n7c/actions/runs/46721328271)
failed after acquiring the shared monitor hold, and a later run stopped at the
preflight. The persisted hold names `46721328271:1`; the failed run's artifact
`shared-state-held-46721328271-1` must be reconciled against Discord and the
remote ledger before resuming. Do not clear it blindly. The current sandbox
cannot retrieve the artifact or job logs from GitHub's signed blob host. An
open PR is not deployed; the main-only dedicated delivery workflows also cannot
run this proposed code until it is reviewed and merged.

The diagnostic upload commit `190a3b31` was recorded during that run (19:00:53
UTC, within 19:00:28–19:01:19 UTC). The existing exact-HEAD and publisher
checks make a concurrent upload a plausible cause of the stale-ledger and
persistence failures, but the unavailable logs leave their exact timing
unconfirmed. The uploaded state and seed match the held remote snapshots; this
alone cannot establish what Discord accepted during the failed monitor run.

The proposed shared-state change allows only the explicitly identified upload
files to advance independently; runtime, dependency, workflow, configuration,
and actual state changes remain fail-closed. It preserves the shared run hold,
and a later concurrent remote change can still cause a safe hold. This is not
a substitute for reconciling the existing failed run: pause all writers and
external schedulers, inspect affected Discord destinations, and review held
state before attended release. Prior TEST delivery claims must not be reset.

#### Banner-inclusive source preview

[Read-only run 46732698685](https://github.com/uesu/Game-Express/actions/runs/46732698685)
exercised the production schedule planner for ZZZ 2.7, 2.8 and 3.0–3.4 with
banner search, calendar, feed and wiki enabled. All seven versions produced
nonempty phase lineups in isolated planner state; the run made **no Discord
posts**. It uses current source responses at simulated historical clocks and
therefore cannot prove the displayed information was published at those
clocks. The hub freshness check uses real current time. The preview recorded
source provenance rather than treating community data as official.

A subsequent [official-detail probe 46733041314](https://github.com/uesu/Game-Express/actions/runs/46733041314)
confirmed that the matching official phase-two notices name Starlight - Billy
(2.8, article 45197151) and Dialyn (3.1, article 46329735); the parser omitted
both. The follow-up corrects the spaced-hyphen name and the exact ZZZ
rescreening-list lead, with regressions. Other differences still require their
own evidence. The old seven-version Discord delivery had banner sources
disabled and did not test this path.
The [follow-up source/planner preview 46733490024](https://github.com/uesu/Game-Express/actions/runs/46733490024)
confirmed both names now appear in the respective official phase-two readings.
It still used simulated clocks and a no-Discord transport; it is not a live
posting result or proof of historical first availability.

#### Held-run evidence supplied by the operator

The operator supplied the live job log as `76.txt` and showed the Game Express
cron-job.org entry inactive. The other pictured News Express jobs remain active;
the screenshot does not establish the status of every possible writer.
The live monitor step ran 19:00:52–19:01:11 UTC on December 1, 2026, and the
`error 3.txt` commit landed at 19:00:53 UTC, immediately after the shared hold
commit. This is consistent with the exact-HEAD check rejecting a concurrent
non-state commit; the log does not include the underlying Git commands and is
not conclusive proof of the individual failure points.

The live summary reports zero attempted regular news and explicitly says the
candidate ledger was unavailable or stale and made no posts. It contains no
ordinary schedule, code, or maintenance delivery receipt or warning. The
operator-supplied held state and seed match the remote hold snapshot; this is
supporting evidence, but neither absent receipts nor matching state alone is an
independent inspection of Discord. The persistence step reports only that its
shared-state safety check held. Continue to preserve the evidence and do not
assert Discord reconciliation or all-writers-paused from these facts alone.

#### Historical new-game media preview

Read-only Actions run [46736039616](https://github.com/uesu/Game-Express/actions/runs/46736039616)
replayed the early-version planner with current official source responses,
simulated historical clocks, isolated state and fake transport. The nine
preload/maintenance payloads for Endfield 1.3–1.4 and NTE 1.1–1.5 each
contained a publisher image from the corresponding notice. This preview sent
nothing to Discord and does not establish historical image availability or
prove playback or delivery. The already-executed dedicated rehearsal used a
no-media fetcher and its one-shot claim remains spent.

### Launcher video source audit and image-only transition

The user-supplied immutable [Endfield global launcher background archive](https://github.com/daydreamer-json/ak-endfield-api-archive/blob/042fd4a135a5065ce5c3fecb3b56fc2c98a08f6a/output/akEndfield/launcher/web/6/main_bg_image/en-us/all.json)
contains 12 observations: seven with an empty `video_url`, followed by five with MP4 URLs.
It is an archive of an unversioned publisher launcher slot, not an official statement of the
numbered version, phase, first availability, or playback. The previously reviewed 1.5–1.7
associations and observation thresholds remain in the manual catalogue above. Runtime queries
the live publisher proxy, checks the media, and conservatively associates a *fresh change*
only with a unique independently evidenced launch; otherwise it uses the normal artwork
fallback. An archive is research evidence, not a live production input or a reason to backfill.

A valid image-only response now retires a previously observed video candidate, records its
locator in bounded history, and establishes the image-only snapshot as a new observation
baseline. Its later reappearance is recognized as reuse, not a fresh launch. A genuinely new
video can still be considered under the existing association gates. A failed/malformed read
remains distinct and does not refresh or erase the prior baseline. This does not automatically
identify future phases or fix missed polls. NTE continues to use the bounded Peebify feed and
whole-file SHA-256 verification, with a narrow launch-window inference and publisher-image
fallback; its unversioned feed does not prove a version or phase.

The operator confirmed the earlier special-program rehearsal's appearance and edits. That
confirmation and its simulated clocks do not establish future source accuracy. The dedicated
ZZZ 3.4 schedule/mirror repeat is **not** performed by this change: prior rehearsal claims
remain spent and the 3.4 banner source discrepancy still needs independent resolution before
posting accurate banners. Existing historical TEST messages are not live detections.

### NTE version labels and still-image follow-up

A bounded, double-checked official listing scan can identify numbered patch notes up to 60 days
old solely to label an imminent standalone maintenance event. All selected details and their
maintenance timings must be readable and unambiguous. The most recent official launch not after the
event can provide an **inferred** display version; it does not create a launch milestone or establish
that the event itself is a version update. An existing unversioned card is edited silently in place,
with no replacement post or ping. Failed lookups/edits remain retryable and unknown results remain
unversioned. [Read-only preview 46759885890](https://github.com/uesu/Game-Express/actions/runs/46759885890)
used the real official 1.5 patch notes and a simulated existing message: one fake edit, no sends,
no replay edits. It did not touch production Discord or state.

The live Peebify NTE wallpaper feed also returned a `staticFile`, `staticFileType` and full
`staticFileHash` both at top level and on its sole background row; the launcher source caches that
still alongside the video. This is a third-party feed, not a publisher version or phase declaration.
Future stills may be used only as an explicitly unconfirmed fallback when **both** the video and
still change from a recent previous observation, the video has the existing unique official launch
window association, and the still has not appeared in the retained hash history. Only matching
single-row/top-level constrained HTTPS image URLs are accepted. The complete image is fetched without
redirects, bounded to 8 MiB, format-checked and SHA-256 verified before use and again after restart.
The initial ownerless observation, a still-only change, a reused still or an ambiguous launch is not
assigned. [Read-only preview 46760594107](https://github.com/uesu/Game-Express/actions/runs/46760594107)
verified the full current still digest without assigning a version or phase. This does not prove the still is official version-specific artwork, the feed is historically
complete, or that a mutable direct URL will serve the same bytes when Discord fetches it; normal
fallbacks remain. No historical still was invented or retroactively attributed from this observation.

### NTE unnumbered phase-two notices and reviewed version-level media

The official December 2 maintenance notice names the outgoing Elyms board and the incoming
Exe and Chaos boards without a version number. It remains a standalone maintenance event;
it must not replace the version launch window. An unnumbered phase-two candidate may join
only the uniquely latest recent official numbered launch with an officially owned phase-one
roster containing that explicitly ending operator. Ambiguous, missing, estimated or
conflicting launch/roster evidence remains unjoined. Both the original and mirror receive
the existing silent edit path; a replay adds nothing. This is not a guarantee that every
future wording will parse, or that a new installation already has a suitable anchor.

The October 1 official Endfield announcement names Sanctuary of Ink and is the historical
program source, not the October 3 reminder. Quoted official X program names now carry a
stable named identity; independently fetched update notices still have to match. Reviewed
community display numbers are not publisher version metadata.

For an exact reviewed NTE version, the optional version-level event video is gated by its
review time and a full-file hash; the official notice image is retained. It cannot establish
first availability, video phase, or reliable Discord playback of a mutable third-party URL.
See the [configuration guide](CONFIGURATION.md#confirmed-nte-15-launcher-video).

The standalone event may display `Phase 2` only when the same official maintenance notice
contains a supported explicit board transition at the exact event start, the outgoing board
matches an officially owned phase-one roster, and the latest numbered launch is unique. A
complete bounded official history scan can supply an in-memory anchor when schedule state is
empty; it does not reconstruct schedule state or backfill posts. The label is silently edited
into an already posted event only on successful evidence and PATCH, never on an outage,
conflicting launch, unmatched board, failed edit, or estimated timing. The phase label describes
the event transition; the reviewed version-level video is not thereby proven phase-specific.
The requested NTE card presentation omits the three former explanatory lines, but scheduled
ends still do not prove reopening, and inferred version and media remain subject to the same
source and verification gates. Peer state carries a successfully edited event phase only for
the same message and version.

NTE and Endfield schedule cards show `Pre-Install: TBA` while no opening time is known. An
official Endfield notice saying pre-download is already available can instead display
`Availability announced; start time unconfirmed`; its publication time is not made into an
exact start. Subsequent official times silently replace the placeholder. This availability
label alone does not prove a distinct pre-load start timestamp.

A read-only publisher-source audit found the NTE December 2 completion post through the
strict timeline/detail ID-and-author gate and parsed it as a dated global completion. Its
post time is an observation, not an exact reopening time. The same audit reconstructed a
1.5 phase-two transition from the official December notice and the complete bounded launch
history in an isolated ledger; this does not demonstrate a production edit or post.

The verified, dated completion intake also applies to numbered launches: a unique official
launch window on the same publisher-local date must already have a posted maintenance card.
The dated notice, not support advice or a scheduled article end, establishes reopening.
Regional-only notices cannot establish global reopening, and corrections create a sticky
hold shared with peers. The post timestamp is displayed as an observation and is not patched
into the maintenance card as an exact end. The scheduled article end remains visible there
as a schedule when completion evidence is absent; it does not trigger a `Servers Live` post.
These rules are conservative rather than a guarantee that every future publisher format or
social-feed outage can be detected.

The official Endfield [1.7 update notes](https://endfield.gryphline.com/en-us/news/0740)
identify Mimino as a new 5★ operator claimable through an event, not as a Chartered or
RE-Factor rate-up. A separate narrowly scoped event-reward reader can display that role
without putting the operator in a banner roster; it requires a named official update-note
New Events section and an explicit new-operator claim. Unsupported wording remains unknown.
A bounded publisher listing and recent verified social audit did not find
an Endfield global reopening statement; this limited scan does not prove none exists. The
synthetic Endfield completion test exercises a hypothetical notice, not a verified publisher
format. Neither scheduled end nor update notes alone prove the servers reopened.

Silver Palace's candidate official-news monitor is independent of schedule/code Reddit
intake. The Game-Express Reddit scope is built from active games; the Silver Palace game
is currently disabled, so its absence from the scoped `served` list is expected. The
News-Express Devvit source default separately includes `SilverPalaceOfficial`, but a source
default does not prove the deployed relay's current settings or health. Enabling a draft
game or claiming the remote relay is broken based only on the scoped log would be unsafe.
When candidate official news is enabled while Silver Palace is outside the active schedule/code
scope, the monitor now reports that scope explicitly without claiming the relay is healthy or
broken. If Silver Palace is later enabled, an absent relay listing cannot inherit an unrelated
subreddit's quiet status; ordinary Reddit fallback remains available.

### Endfield third-party wallpaper fallback

The optional Peebify Endfield feed is observed separately from the official GRYPHLINE slot;
switching between sources is not treated as a change. Only one consistent row with a constrained
HTTPS video URL and matching full SHA-256 is accepted, and the whole MP4 is verified without
redirects before selection and after restart. A fresh change with a recent previous observation,
unique official launch window, and independently named publisher launcher artwork may be used as
an explicitly timing-associated fallback when a preferred publisher video is not associated.
First sightings, reused hashes, stale observations, conflicts, and unverifiable files remain unknown.
A later mirror change is eligible only if a posted launch card already used a verified mirror
baseline and the publisher slot is unavailable. This avoids treating a publisher-to-mirror switch
as a new video when the two sources might contain identical bytes. Later updates are labelled as
observed background changes, not confirmed phases; gaps and outages may cause a change to be held.
The direct third-party URL is mutable after verification and neither a playback guarantee nor a
publisher version/phase statement. The optional mirror read cannot disable the publisher path.

The separate `new-games-refined-dedicated` manual profile has a fresh permanent claim, requires
main and the first workflow attempt, and re-runs the source-backed fake rehearsal and private route
checks before claiming. Its 31 labelled silent test posts and four in-run edits use isolated clocks,
not production state or proof of historical availability. A read-only `new-games-refined-preview`
can be run on the work branch; no Discord delivery occurs in that preview. Do not reuse or reset
previous permanent claims, and obtain the user's approval before merging or sending a new rehearsal.

### Complete official history scan (read-only, first to latest)

The manual `maintenance-history-research` workflow (read-only) walked both publishers'
complete public listings and every readable article detail, keyworded for pre-load,
pre-install, maintenance, and completion. The second run (head `29dfbde`) completed both
games. Visible listings are not proof of removed publisher history, and each scan reports
its own gaps instead of claiming exhaustive history.

NTE (`nte.perfectworld.com`): visible listing spans `2024-08-30` to the present,
106 items, 105 readable details, old ID `252941` unavailable; Endfield
(`endfield.gryphline.com`): visible listing spans `2023-12-08` to the present,
143 items, 137 readable details, six IDs unavailable (`4400`, `0753`, `0750`, `8999`,
`1326`, `4488`). Match counts (NTE 21, Endfield 32) include ordinary event articles whose
deadlines merely reference "before version update and maintenance"; those are event
cutoffs, not maintenance notices.

Established NTE observations (all times UTC+8, from readable official articles):

| Milestone | Date | Source article |
| --- | --- | --- |
| Containment Test pre-download | listing dated 2025-12-16 | Containment Test Pre-download is Now Live |
| Co-Ex Test pre-download | 2026-02-04 09:00 (test live Feb 6, ends Feb 20) | Co-Ex Test Invites & Pre-Download Now Live / PC Setup Guide |
| 1.0 launch pre-download | 2026-04-27 10:00 | NTE Pre-Download Now Live / Launch Events & Rewards |
| 1.0 launch | 2026-04-29 | Launch Events & Rewards At a Glance |
| Standalone maintenance | 2026-05-13, 06-24, 07-29, 09-09, 10-21, 12-02 — 06:00–11:00 | Server Maintenance Notice series |
| Regional (not global) | 2026-09-16, Asia & SEA only, DDoS recovery | Asia & SEA Server Maintenance Notice |
| 1.1 Dreamwalk Corridor | 2026-06-03, 06:00–11:00 | Version 1.1 Update Notes |
| 1.2 999 Nights | 2026-07-08, 06:00–11:00 | Version 1.2 Patch Notes |
| 1.3 Rising from the Moonlit Fog | 2026-08-19, 06:00–11:00 | Ver. 1.3 Patch Notes |
| 1.4 For Whom the Verses Mourn | 2026-09-30, 06:00–11:00 | Ver. 1.4 Patch Notes |
| 1.5 Once Upon a Glitched Call | 2026-11-11, 06:00–11:00 | Version 1.5 Patch Notes |

NTE patterns: every maintenance window is 06:00–11:00 (five hours), including standalone
notices; version updates 1.2→1.3→1.4→1.5 sit exactly 42 days apart (1.1→1.2 was 35 days).
On that cadence alone, 1.6 would be estimated around 2026-12-23 — an estimate, not an
announcement; the 2026-12-02 standalone maintenance is a mid-version event and does not
date 1.6. Official pre-download articles exist for the tests and launch, but no per-version
pre-download article was observed for 1.1–1.5 in the readable scan, so version pre-install
stays estimated/TBA until an official notice or observed availability. Completion is not
posted as a site article; the established official completion format is the `@NTE_GL` X
post ("Server Maintenance Complete: <date>", five verified in an earlier bounded audit).
The scheduled-end fallback card now covers the end-passed-with-no-completion-evidence gap without
claiming reopening.

Established Endfield observations (Asia UTC+8 with mirrored Americas/Europe UTC-5):

| Milestone | Date | Source article |
| --- | --- | --- |
| Beta Test sign-up | 2024-12-14 (preload notifications mentioned) | Beta Test Sign-up Now Open |
| Beta Test access distribution | 2025-01-09 (launcher pre-download TBA) | Beta Test Access Distribution Starts |
| Beta Test II pre-download | 2025-11-26 | Beta Test II Pre-Download Now Available |
| Global pre-launch pre-download | 2026-01-20 | Arknights: Endfield Pre-Download Now Available |
| Release celebration window | 2026-02-23 listing | Release Celebration [Hues of Passion] Details |
| Old Deep Water Dies, by Rising Tide It is Denied | preview 03-07, update 2026-03-12 06:00–12:00 | Update & Maintenance Preview / Update Notes |
| At the Wake of Spring | preview 04-13, update 2026-04-17 06:00–12:00 | Update & Maintenance Preview / Update Notes |
| Sketches of Lost Heirlooms | pre-download 06-03, update 2026-06-05 | Version Pre-Download & Update Notice / Update Notes |
| Homecoming | pre-download 07-14, update 2026-07-16 | Version Pre-Download & Update Notice / Update Notes |
| Dreamscape of Wind and Snow | pre-download 08-31, update 2026-09-02 | Version Pre-Download & Update Notice / Update Notes |
| Sanctuary of Ink | pre-download 10-13, update 2026-10-15 | Version Pre-Download & Update Notice / Update Notes |
| Meeting You in the World o'Shrooms (1.7) | pre-download 11-23, update 2026-11-25 | Version Pre-Download & Update Notice / Update Notes |

Endfield patterns: every post-launch version ships a `[Name] Version Pre-Download & Update
Notice` about two days before a six-hour Asia maintenance window; March and April versions
used an earlier `Update & Maintenance Preview` article instead. Version gaps are irregular
(36–49 days), so cadence proves no fixed schedule. The 2026-11-21 program revealed "2.0"
by name only (announcement post carries no date), so 2.0 is the established next major
label while its timing remains unknown; any date derived from the 36–49 day spread is
speculation, not an observation. No global reopening statement was found in this bounded
publisher listing scan — that remains an incomplete scan, not proof of absence.

Future-version summary (explicitly labeled): NTE's next numeric version is expected to be
1.6 following 1.5 "Once Upon a Glitched Call" (established numbering), timing estimated
from cadence only; Endfield's next label is 2.0 (established by the official reveal name),
timing unknown. Neither estimate may be posted as a date until an official notice matches.

### Pre-install research: Endfield has it, NTE does not (first to latest)

Endfield: every post-launch version ships an official `[Name] Version Pre-Download & Update
Notice` about two days before the six-hour Asia maintenance window, stating "Pre-download for
the [Name] version is now available." Availability is established by publication; the notice
carries no start clock, so no exact opening time is inferred. Community summaries (Game8 and
X posts) additionally describe a roughly 48-hour window, mobile pre-download closing about
30 minutes before maintenance begins, no Steam pre-download, a small mandatory client update
once maintenance starts, and 1.7 sizes near 7 GB PC / 55 GB PS5 / 4 GB mobile. Those
specifics are third-party observations, not official statements; only the availability
notices are treated as evidence, and the scheduled maintenance times remain the official
clocks.

NTE: the complete official listing scan (2024-08-30 to present, 105 readable details) found
pre-download articles only for the Containment Test, the Co-Ex Test, and the launch
(2026-04-27 10:00). No version patch 1.1–1.5 and no standalone maintenance had a pre-install
stage, and no official pre-download X posts were observed in the bounded audits. NTE patches
therefore go straight from maintenance to live. Operator-directed final behavior: NTE is
**maintenance-only**. The Pre-Install line never renders on its cards (not even from legacy
data), no pre-install timing is extracted from NTE posts or resurrected from legacy observed
state, and the preload milestone is never seeded, posted, or reposted for NTE — an explicit
`REPOST nte:<ver>:preload` target cannot produce a Pre-Load Started card. Maintenance and
Servers Live cards are unaffected. (The Scheduled Maintenance End card was removed entirely by
operator direction: the Maintenance Started card already carries the scheduled end time, the
milestone set is Pre-Load Started / Maintenance Started / Servers Live only, and Servers Live
posts as its own message on the publisher's completion evidence. On Endfield the maintenance
card's End Time is corrected in place to the actual reopening moment.) Reinstating a
future NTE pre-install stage requires a code change by design.

The third-party `ak-endfield-api-archive` (site and GitHub) live-mirrors the official
GRYPHLINE API: latest game packages per store channel (Global/Epic/Google Play/Bilibili with
packed and unpacked sizes), per-platform game-resource versions (Windows/Android/iOS/
PlayStation) with observation timestamps, and the launcher web endpoints (main_bg_image,
banner, announcement per channel). It corroborates version lifecycle and background history
but states no phase or version binding, so it stays corroboration — never a phase statement.

### Peebify endpoint-origin breakthrough (read-only, evidence-bound)

Peebify's own [api.json](https://peebify.net/launcher/api.json) now answers where the feeds
come from. Per client it names the upstream its server reads: WuWa's entry is marked
"fallback only — the server reads `functionCode.background` from the Kuro launcher index and
builds this URL itself, so it follows Kuro's rotations"; ZZZ and HSR list the official
HoYoPlay `sg-hyp-api.hoyoverse.com` hyp-connect APIs (`getAllGameBasicInfo` described as the
background/wallpaper/video source) with `wallpapers-slogan` described as the official
payload. The `nte` and `endfield` entries, however, contain **only** the Peebify-hosted
`wallpapers-slogan.json` — no official API is recorded for them. The [launcher-lite
client](https://github.com/Peebify-Launcher/peebify-launcher-lite/blob/6052988b2ea449ebc3e48e9e27ba10e9a2a5d0f7/launcher/src/backend/system/wallpaper_cache.rs)
proves the desktop app is a consumer only: it downloads `backgroundFile`/`staticFile`,
verifies the server's SHA-256 hashes, and caches under the game id — it contains no
official-endpoint logic. The conclusion, evidence-bound: where an official launcher API
exists, Peebify's server consumes it server-side and republishes a normalized payload;
Endfield's official upstream is independently established (GRYPHLINE launcher API, assets on
`gl-utils-public.hg-cdn.com`, mirrored by the archive — Peebify's `wallpaper_0.mp4` naming
mirrors the official background structure). For NTE no official launcher wallpaper API is
publicly exposed anywhere in this ecosystem: Peebify's config names none, the client holds
none, and the `-custom` asset suffixes (`wallpaper-custom.mp4`, `static-custom.webp`)
indicate Peebify-built payloads. Perfect World publishes no documented public launcher
wallpaper API for NTE, so Game-Express keeps the hash-verified Peebify feed as NTE's bounded
third-party mirror with the tier fallback for outages — the same publisher-first shape
Peebify itself documents for Kuro. If Perfect World ever exposes an official endpoint, the
existing tier ladder accepts it above the mirror without further design.

### awesome-arknights-endfield check (read-only)

[palmcivet/awesome-arknights-endfield](https://github.com/palmcivet/awesome-arknights-endfield)
with its generated [LIST.md](https://github.com/palmcivet/awesome-arknights-endfield/blob/main/LIST.md)
was walked end to end. It catalogues production/factory calculators, maps, fan creations,
themes, gacha tools, game utilities (including `Variante/endfield_research_kit` for local
client asset export, `rmxlinux/EndfieldData` game-data backups, `AugustLigh/LLauncher` as a
native Linux launcher that must call the same GRYPHLINE APIs, and `zigotan/endfield-schedule`
event calendar), and games & mods. **No additional official launcher or wallpaper endpoint is
listed beyond the sources already wired** (official GRYPHLINE APIs, the daydreamer archive
mirror, and the Peebify feeds). The list is useful future reference but changes nothing in
the current media tier wiring.
