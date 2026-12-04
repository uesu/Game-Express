# Troubleshooting

Symptom → fix. Start with the **job summary** of the run in question
(*Actions → Game-Express Monitor → the run*): it lists what was posted, what was skipped and
why, and the health of every source.

- [Nothing is posted](#nothing-is-posted)
- [Shared-state monitor holds](#shared-state-monitor-holds)
- [The card looks wrong](#the-card-looks-wrong)
- [Sources and codes](#sources-and-codes)
- [cron-job.org](#cron-joborg)
- [Still stuck](#still-stuck)

---

## Nothing is posted

| Symptom | Fix |
|---|---|
| Nothing posted for days | Normal. It posts only on official announcements and new codes. Check the job summary: *"nothing new"* plus source health. |
| First Monitor runs posted nothing | Correct: the first run per game is a **silent seed** (`🌱 … seeded silently`). Use `repost = starrail:4.6` to post a current card now |
| `repost` posted nothing | the version isn't tracked yet (not announced, or never seen). The summary says `version … isn't tracked` and lists the ones that are |
| A maintenance / pre-install / banner notice appeared, but no card | Correct: only a *Special Program* / *Special Broadcast* opens a card. The notice's data is recorded and lands on the card the moment the announcement is seen; the version shows as `tracked` in the summary |
| An announcement was found but no card appeared | the programme has already aired (over 36 h ago, or its maintenance began over 12 h ago), so it is history, not news — the summary says `🗂 … already out`. This is why versions that shipped before the bot existed stay out of the channel. `repost = <game>:<version>` posts one deliberately |
| A card that used to update stopped updating | the version is **frozen**: edits end `CARD_FREEZE_D` (45) days past maintenance, and the summary says `🧊 … card frozen` once. `repost = <game>:<version>` publishes a fresh card |
| A card can never get its air time or link | the record was built from a notice and there is **no cached tweet id** to replay, so nothing can repair it. The summary says `🩹 …` and names the fix (see below) |
| `🗂 … its card is not re-created` | the stored card id no longer resolves (Discord `10008`); the summary names the saved id even though the record drops it in the same retirement pass. The response does not prove who removed it or why. Because the programme has already aired, no new card is posted; the record stays tracked and silent. `repost = <game>:<version>` publishes one deliberately |
| `🗂 … copy not created — copy <id> was deleted (10008)` | a mirror id was recorded, but the edit returned Discord `10008` (`Unknown Message`). The summary names the id and uses “was deleted” as its report wording; `10008` only proves that the id no longer resolves, not who removed it or why. A settled version is not re-posted. If no copy id was recorded, the shorter `— already out` line means no copy was ever made |
| Runs are skipped (grey) | the variable `ENABLED_FEATURES=none` is set. That's only for a development copy; remove it on the repo that posts |
| Workflow stopped after 60 days | GitHub pauses idle repos. The daily heartbeat commit prevents this; re-enable it in the Actions tab if it happened |

The 🩹 case is the one the bot cannot fix by itself: the record has no air time, no announcement
link, and no cached tweet id to replay. Add the announcement's tweet id for that version to
`config/program_announcements.json` (see
[ACCURACY.md](ACCURACY.md#the-announcements-own-link-and-key-art)) and the next run edits the card
in place — air time, link and key art all come back together.

---

## Shared-state monitor holds

A successful cron-job.org HTTP response only proves that its dispatch request succeeded, not
that the GitHub job ran successfully. Keep the scheduler paused while reconciling an existing hold.

- **Source discovery/article/media unavailable, invalid listing, or safe budget deferral:**
  audited retryable warnings do not by themselves require a permanent hold. This is generic
  across the standard news readers, candidate adapters, maintenance collection and audited beta
  availability/fallback paths, not a GI/ZZZ exception. The affected ordinary-news baseline stays
  untouched and checkpointed candidate queues remain intact; the next normal tick retries within
  existing source/lookback limits, while healthy features may complete. Empty candidate listings
  are not proof of no news. An unresolved in-flight page or ambiguous ordinary partial remains
  blocking even when its source is unavailable. Unknown exceptions, changed signatures, route
  conflicts, exhausted state capacity and unconfirmed POST/Git outcomes still require inspection.
- **State persistence confirmed; monitor hold retained:** the ordinary snapshot was verified
  remotely, but the live run failed or was cancelled. Inspect its warnings, errors, and delivery
  evidence. Do not restore an artifact or rerun the old attempt merely because the save succeeded.
- **Persistence not confirmed:** preserve the artifact, if available, and inspect the current
  remote. A lost push response may mean the commit was accepted. Never blindly replay a POST.
- **Check live state storage stops immediately:** a prior run's hold prevents new sends. A code
  update intentionally does **not** clear that hold. Compare the current state and announcement
  seed with the artifact and logs, verify Discord delivery outcomes, resolve any in-flight pages,
  then use the attended [hold-release procedure](CONFIGURATION.md).
  If any outcome is unknown, leave the hold in place. Never delete/reinitialize state or copy an
  old snapshot over the latest candidate records.

The owner-uploaded evidence for production run **47361815505**, attempt **1** (2026-12-04),
showed GI and ZZZ discovery warnings escalated by the old blanket warning policy. Its uploaded
`shared state held/state.json` matched the production state inspected during diagnosis; commit
`08b674e8fa` had published the state with hold `47361815505:1` retained. Thus that run's
"persistence not confirmed" message was misleading, not evidence of a rejected Git push.
This is historical file/log evidence, not independent verification of Discord or authorization
to release the hold. Operator uploads outside runtime-owned paths are not production inputs.

Normal production sync refuses a committed monitor hold; do not bypass that deployment guard.
While every writer remains paused, reconcile/release the old hold using the installed attended
recovery workflow, verify the remote, then deploy the reviewed fix (retry the sync if its bounded
wait expired). Confirm both runtime **and** workflow updates arrived; the recovery protocol pin
must match the installed monitor. Then perform one authorized **new** manual live run while cron
remains paused. Review actual execution and persistence, not just dispatch acceptance. Only then
re-enable the single existing scheduler; never enable a second scheduler or rerun a potentially
delivered held attempt.

---

## The card looks wrong

| Symptom | Fix |
|---|---|
| `400 … components` in the log | a card broke a Discord limit. `python -m gamexpress validate` pinpoints it (CI also catches this) |
| No ping | `PING_ROLE_ID` unset or `none`; the role must be mentionable, or the webhook needs *Mention @everyone, @here and All Roles* |
| Ping works, but the card shows no role colour / orange highlight | the message itself does not mention the role: it was posted before the ping was configured, or updated by an older build (an edit used to re-send `{"parse": []}`, demoting the mention to plain text). The next edit of that card restores it; `REPOST=<game>:<version>` publishes a fresh card immediately, but that is a **new message**, so it notifies the role once |
| Emojis show as `:name:` | the webhook's channel needs *Use External Emojis* for `@everyone`, or change `EMOJI_*` |
| Card not edited after an override | the card must have been posted by a webhook with the same URL (the fingerprint is stored) |
| Title link or key art changed to a different post after posting | a posted Special Program card is locked to the post that opened it ([ACCURACY.md](ACCURACY.md#once-posted-the-card-keeps-its-announcement)). It can only switch if its record has neither `announcement_locked` nor `program_seen`, so check that in `state/state.json`. Pin the right post with `title_url` and `image` in `config/overrides.json`; the next run edits the card back, and the log names the change (`schedule card updated — key art, link`) |
| Title link came from HoYoLAB although X has the post | a card that opened while X could not be read is upgraded **once**, to the X post, when X answers with the same air time (the log says `schedule card updated — key art, link`). If X is still unreadable, the HoYoLAB link stays until then |
| A banner line shows a channel title (`Into the Flames of Life`, `Graceful Gale`) instead of the agents | the notice was read in a dialect the reader did not know — ZZZ's X posts quote the *channel* and name the *agent* bare. Fixed on 2026-10-09 (`CHANNEL_MODE`, game-wide); the card heals itself on the next run by re-reading the same posts, so no override is needed. If it ever reappears, pin the names in `config/overrides.json` |
| Phase lines show full names (`Velina Airgid`) even when a second source uses short names (`Velina`) | intended, and since 2026-10-10 the card unifies them for display: the wiki's full names render on every phase line (`banners_display`), while the stored data keeps each source's own form (`※ Re-runs:` was removed from the rendered card on 2026-10-24 while `reruns` remains in `data["banners"]`) |
| the card has a third `Watch` button next to Youtube / Twitch | intended. The first two buttons are always the game's channel pages; the `Watch` button appears when the announcement post itself links one specific livestream video (HSR 4.6, WW 3.7). No link in the post → no button (GI 7.1, ZZZ 3.3) |
| No livestream date line | the record never got the announcement, so there is no air time to show (a misleading `TBA` would be worse). If the tweet id is cached, the next run replays it once and date, key art and title link come back together; if not, see the `🩹` line above |
| `webhooks` test shows ✗ / `not a webhook URL` | the secret holds something else (a channel link, extra spaces). Copy the webhook URL again |

---

## Sources and codes

| Symptom | Fix |
|---|---|
| `every code source was unreachable` | a transient outage. The next run catches up because codes are compared against the state, not the time |
| X silent | nitter fleet down. HoYoLAB / Kuro sources and the official Reddit backup (`REDDIT_ENABLED=1`, optional `REDDIT_FEED_TOKEN` fast path + 27-entry Reddit/Redlib fleet) still work automatically; add `NITTER_RSS_TOKEN` or a fresh `NITTER_INSTANCES` |
| A code isn't posted | it's *pending*: only one source family has it (`ennead` and `ogc` share one family), or a source lists it as expired. The job summary shows the current reason (`only ennead, ogc`). Official / redeem-validated codes post immediately, and transient single-poll upstream outages retain previously witnessed pending families and rewards |
| A banner name that a newer notice contradicts does not change | the name is locked on purpose: an official notice locked it, or two reputable sources (the hub, the official calendar, the wiki) agreed ([BANNER_DATABASE.md](BANNER_DATABASE.md#confirmation-and-the-lock)). A later official notice that names someone else is logged as a conflict in the run summary, not applied. To change it, put the right name in `config/overrides.json`; the next run edits the card |
| `4 Star Characters: TBA` although the names are known | the official text didn't list exactly the expected number, or two posts disagreed. Put the names in `config/overrides.json`; the card is edited on the next run |

---

## cron-job.org

| Symptom | Fix |
|---|---|
| cron-job.org shows **401** | the token expired or is wrong: make a new classic token (`repo` scope) and paste it into the job's header ([SCHEDULER.md](SCHEDULER.md)) |
| cron-job.org shows **404** | wrong owner / repo / file name in the URL, or the token can't see the repo |
| cron-job.org shows **422** | the branch in the body doesn't exist (`{"ref":"main"}`) or the workflow has no `workflow_dispatch` |

Full scheduler setup, the classic token and the response codes: **[SCHEDULER.md](SCHEDULER.md)**.

---

## A banner stays TBA although its notice is out

Look for these lines in the run log:

- `[<game>] <version> banner search: N notice(s) by title, M new` — the search ran. `N = 0` means the notice
  is not out yet, or its title differs from the template in `config/games.json` (`banner_titles`).
- `[<game>] HoYoLAB search unavailable — paging the official news list` — the keyword search did not answer, so
  the official news list was read instead. Harmless unless the banner never appears.
- `Kuro banner menu failed` / `Kuro banner menu gave nothing — trying the GitHub mirror` — Wuthering Waves only;
  the GitHub mirror is a fallback.
- `<game> banner search failed for <version>` — the request raised; the search is retried only when due again.

A banner is not searched when its block is settled, when the card is frozen (past `CARD_FREEZE_D` days), or when
`BANNER_SEARCH=0`. A notice that is out but was not matched can be pinned in `config/overrides.json`, which always wins.

## Still stuck

Reproduce it offline before changing anything — none of these posts to Discord or writes state:

```bash
python -m gamexpress validate                               # routing, pings, emojis, card limits
python tests/test_smoke.py                                  # the main offline suite
python -m pytest -q tests                                   # every test file in one go
python -m gamexpress preview --out /tmp/previews            # render every card locally
DRY_RUN=1 STATE_PATH=/tmp/s.json python -m gamexpress run   # a real pass that posts nothing
```

Then check **[TESTING.md](TESTING.md)** for the end-to-end checklist, and
**[ACCURACY.md](ACCURACY.md)** for why a specific value came out the way it did.
