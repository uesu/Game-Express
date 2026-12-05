# Development and production repository setup

## Current repository map

Owner-confirmed on 2026-10-25. Changes are developed and reviewed on `main` in the
named development repositories, then delivered through their existing sync processes.

| Development repository | Production repository | Purpose |
|---|---|---|
| [uesu/Game-Express](https://github.com/uesu/Game-Express) | [uesu/8mqzv4k2n7c](https://github.com/uesu/8mqzv4k2n7c) | Game monitor |
| [uesu/News-Express](https://github.com/uesu/News-Express) | [uesu/7jkxmy9nvbc](https://github.com/uesu/7jkxmy9nvbc) | Reddit monitor |
| [uesu/News-Express](https://github.com/uesu/News-Express) | [uesu/wvkhabh2s22](https://github.com/uesu/wvkhabh2s22) | Twitter monitor |

This guide describes setup and later synchronization; it does not assert that production
secrets, scheduler settings or deployments have been verified by local tests. Game-Express's
sync workflow targets its own production repository. News-Express deployments belong to that
sibling project's workflow. PR acceptance does not authorize a merge or production update.

## The family model

The named repositories hold development code, tests and documentation. Production runs in the
separate repositories listed above. For Game-Express, `8mqzv4k2n7c` is the sole live instance
for Features 1–4 and holds the posting records; Feature 5 is off. The development repository is
not a standby, and no standby is needed for this installation.

What that means in practice:

| | development repo | production repo |
|---|---|---|
| name | `Game-Express` — development; visibility is your choice | separate opaque name, public standard hosted runners |
| posts to Discord | development only; not the live or standby instance | yes, on the chosen schedule (currently 10 minutes) |
| holds | code, tests, `docs/`, `README.md`, CI, Dependabot, this guide | runtime, config, authoritative posting state, operational workflows and synced offline tests |
| Markdown in it | the whole manual | **none required** — see §1 |
| pull requests | all of them | none; it only receives syncs |

The production repository is deliberately documentation-free: `docs/` and project Markdown
manuals stay in development. Automated sync also copies offline tests and non-Markdown test
fixtures for production CI; these are test data, not operational documentation. Production's
`variables and secrets.txt` is an inventory of names, not a place to store credential values.

---

## 0. Read this before anything else: the prod repo must be PUBLIC

This is not a style preference, it is billing.

- **Public repos: GitHub Actions is free and unlimited.**
- **Private repos: billed per minute, rounded UP to a whole minute per job.**

A whole monitor job takes about 15 s end to end (measured 2026-10-05: 15 s of job, 5.5 s of
actual run), so every dispatch still costs **1 billed minute**. At a 5-minute
cadence that is 288 runs/day ≈ **8,640 minutes/month**, against 2,000 free on the Free plan
(3,000 on Pro). A private prod repo stops running about six days into every month.

So: random unguessable name + public = free unlimited Actions. ***An opaque repository name is only a naming convention, not a security boundary.*** The *dev* repo going private is free — CI only runs on pull requests, a few minutes
a week.

Nothing sensitive ends up in the public repo. Webhook URLs live in repository **secrets**
(never in files), and `state/state.json` was checked: it holds payload hashes and Discord
**message IDs** only — no webhook URLs, no tokens. Message IDs are not secrets.

---

## 0b. Before you start: `main` must be green and current

Everything this guide describes is already on `main`. There is no pending stack to land first and
no scratch patch to apply — earlier revisions of this guide told you to merge PR #26 and to apply
`game-express-speculation.patch`; both landed long ago and neither file exists any more. Confirm
the tree is green in a clean checkout of `main`:

```bash
python -m compileall -q gamexpress tests .github/scripts
python -m gamexpress validate
python tests/test_smoke.py
python tests/test_schedule_epithet_and_settled.py
python tests/test_gachawiki_placeholder.py
python -m gamexpress preview --out /tmp/previews
ruff check .
```

**Do the dev repo first, then prod.** Copying an unmerged working tree straight into prod means
prod runs code that `main` has never seen, and the next dev→prod sync (§8) silently reverts it.

### A new session on the prod repo

Create the empty public prod repo on GitHub first, then open a second session pointed at it with:

> This repo is the production deployment of the public repo `uesu/Game-Express`. Clone
> `https://github.com/uesu/Game-Express` into a temp folder, copy in ONLY the runtime manifest
> from its `docs/PROD-REPO-SETUP.md` §1 (the `gamexpress/` package, `config/games.json`,
> `config/overrides.json`, `config/youtube_channels.json`, `config/program_announcements.json`, `state/.gitkeep`,
> `state/state.json`, `requirements.txt`, `.gitignore`, `.github/workflows/game_express.yml`,
> `PRIVACY_POLICY.md`, `TERMS_OF_SERVICE.md`), write the 3-line prod README from §2, then open a
> pull request. Do not copy `tests/`, `docs/`, `ci.yml`, `ruff.toml`, `AGENTS.md`, `README.md`,
> or any `APPLY-*` scratch file.

That session can reach GitHub, so it can push and open the PR for you. **Nothing in this flow
touches the Game-Express working tree** — step 2 only reads a clone of it.

Then come back here for §3 (secrets), §4 (state), §6 (cutover order) and §9 (rollback), which are
still manual: an agent cannot set your repository secrets or your cron-job.org schedule.

---

> **The fan-out uses up to six optional per-game secrets** — already set on dev; see §3. The
> settled-card safeguards and 10008 reporting are code changes in `gamexpress/schedule.py`, already
> in the runtime package list below, so they add no runtime file, secret or variable. Settled
> versions never receive a brand-new primary card or mirror copy without an explicit `repost`;
> resolvable existing cards and copies may still receive silent edits until their normal freeze.
> If a stored ID for a settled version no longer resolves, the retirement summary names it;
> Discord 10008 does not establish who removed it.
> The per-game rhythm remains in `config/games.json`, and the read-only
> `python -m gamexpress speculate` command works in prod as soon as the files are there.

## 1. The file manifest

### Copy to prod (runtime)

Create a fresh repository and upload these paths; a fork/clone relationship is not required. The package filenames below are illustrative: copy the entire current `gamexpress/` tree, including all source adapters, not a frozen count. Do not upload `.env`, `.git`, virtualenvs, bytecode, previews or local logs. Secrets/Variables are repository settings, not copied files.

```
gamexpress/                      the whole package, including sources/ (no fixed file count)
  __init__.py  __main__.py  benchmark.py  cards.py  codeposter.py  config.py
  candidate_news_catchup.py  candidate_news_checkpoint.py  candidate_news_delivery.py  candidate_news_recovery.py
  candidate_news_runner.py  day_news_candidate.py  discord.py  news_animation.py
  http.py  maintenance.py  media.py  models.py  news_timestamps.py  nte_maintenance.py  preview_html.py
  runner.py  samples.py  schedule.py  state.py  textutil.py  timeparse.py
  sources/__init__.py  banner_search.py  bannerfeed.py  calendarfeed.py  codes.py
          countdown.py  endfield.py  gachawiki.py  hoyolab.py  kuro.py  launcher.py  newspage.py
          candidate_thumbnail.py  nte_candidate.py
          reddit.py  silverpalace.py  twitter.py
config/games.json                game definitions, X accounts, code sources
config/overrides.json            manual corrections
config/youtube_channels.json     Feature 6 channel identities (discovery foundation; not active yet)
config/program_announcements.json  discovered tweet ids — the workflow commits to this
state/.gitkeep
state/state.json                 what has been posted (see §4 — copy it, do not start empty)
requirements.txt
.github/workflows/game_express.yml    monitor
.github/workflows/candidate_news_recovery.yml  attended, no-post candidate recovery
.github/workflows/candidate_news_catchup.yml   attended candidate catch-up (sends live)
.gitignore
```

### Optionally copy: the weekly Python bump

```
.github/workflows/python_version_bump.yml
.github/scripts/python_version_bump.py
```

**Why you may want this in prod.** Prod's `game_express.yml` pins an exact Python patch (currently `python-version: '3.15.2'`). Nothing
else updates it. If you sync from dev regularly the pin rides along with `game_express.yml` and you
can skip this — but if dev goes quiet for a few months, prod keeps running an ageing
interpreter with no one telling it.

**It is safe to run in a documentation-free repo.** The script can update only `ci.yml`, `game_express.yml`, `python_version_bump.yml`, `sync_prod.yml`,
`candidate_news_recovery.yml`, `candidate_news_catchup.yml` and `ruff.toml`; it skips files that are absent. In an automated
sync, applicable production workflows and `ruff.toml` are included; the dev-only sync workflow
is not. It reads the current pin from whichever
workflow is present. **It never opens a Markdown file for writing**, so there is no README and
no `docs/` for it to invent or corrupt; the PR body it composes is written to the runner's temp
directory, not into the repo. The set of files staged in the PR is whatever the script reports
having rewritten, not a hard-coded list, which is why the same workflow file works in both
repos with no prod-only edit. `tests/test_smoke.py` asserts all of this against a simulated
prod repo on every CI run.

Two consequences if you do copy it:

- It needs its own **`BUMP_PAT`** secret in the prod repo (§3) — the built-in token may not
  write under `.github/workflows/`.
- `AUTO_MERGE_PYTHON_BUMP` is legacy/ignored. All Python patch/minor PRs wait
  for attended review/merge; no variable value bypasses that policy. After a
  live-workflow update, confirm a real run executes and review any GitHub hold.

If you skip it, delete nothing else — just don't copy these two files, and rely on §8 syncs to
carry the pin.

### Also copy (public-facing, not runtime)

```
PRIVACY_POLICY.md
TERMS_OF_SERVICE.md
```

**Why:** if your Discord developer portal links to
`github.com/uesu/Game-Express/blob/main/PRIVACY_POLICY.md`, those links **404 the moment the
repo goes private**. Either move them to the public repo and update the two links in the
Discord portal, or publish them somewhere else (Gist, site). Don't leave them dangling.

### Leave behind (dev only)

```
tests/                     the suite, fixtures, golden cards (grows every release —
                           deliberately not counted here)
docs/                      the whole manual: README (index), CONFIGURATION, ACCURACY,
                           SOURCES, BANNER_DATABASE, SCHEDULER, ROLLOUT, TESTING,
                           TROUBLESHOOTING, SECURITY, TIMESTAMP-PATTERNS, DEPENDABOT,
                           PYTHON_VERSION, CREDITS, PROD-REPO-SETUP and changelog/
                           (this guide lives in docs/ too — it describes the move,
                           it is not part of what moves)
.github/workflows/ci.yml           PRs happen in dev
.github/dependabot.yml             prod receives syncs, it does not raise PRs
ruff.toml                          lint config; prod never lints
README.md                  write a 3-line prod README instead (see §2)
.env.example
APPLY-*.md  APPLY-*.sh         hand-off scratch files for a pull-request session
AGENTS.md
```

### The copy command

Run from a clean checkout of dev `main`:

```bash
cd /path/to/Game-Express
git checkout main && git pull

mkdir -p /tmp/prod && cd /tmp/prod && rm -rf ./* .github 2>/dev/null
cd /path/to/Game-Express
cp -r --parents \
  gamexpress \
  config/games.json config/overrides.json config/youtube_channels.json config/program_announcements.json \
  state/.gitkeep state/state.json \
  requirements.txt .gitignore \
  .github/workflows/game_express.yml \
  PRIVACY_POLICY.md TERMS_OF_SERVICE.md \
  /tmp/prod/

find /tmp/prod -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null
find /tmp/prod -type f | wc -l     # expect 66 (64 runtime + 2 policy files)
                                  # 68 if you also copied the two python-bump files
```

**Don't trust that number on its own — verify the package instead.** The count goes stale the
day a new module is added (`sources/gachawiki.py` was exactly that), and a missing module is not
a quiet problem: prod imports it on the first run and the monitor dies. This check keeps working
no matter how many files the package grows to:

```bash
diff <(cd /path/to/Game-Express && find gamexpress -name '*.py' -not -path '*__pycache__*' | sort) \
     <(cd /tmp/prod          && find gamexpress -name '*.py' -not -path '*__pycache__*' | sort) \
  && echo "package complete"
```

---

## 2. Create the prod repo

```bash
cd /tmp/prod
git init -b main
gh repo create uesu/<random-name> --public --source=. --remote=origin \
  --description "automation" --disable-wiki
printf '%s\n' '# automation' > README.md    # keep it boring and uninformative
git add -A && git commit -m "init" && git push -u origin main
```

Then **Settings → Actions → General**:

| Setting | Value | Why |
|---|---|---|
| Actions permissions | Allow all actions | the workflow pins 3 third-party actions by SHA |
| **Workflow permissions** | **Read and write** | **mandatory** — the last step pushes `state/state.json` back. New repos default to read-only and the push fails with 403 |
| Allow Actions to create/approve PRs | off | not needed in prod |

Also **Settings → General → Features**: turn off Issues, Projects, Wiki. Less surface, less
to look at.

---

## 3. Secrets and variables

### Secrets (Settings → Secrets and variables → Actions → Secrets)

Copy the **values** from the dev repo — GitHub never shows them again, so pull them from your
password manager or re-copy each webhook from Discord (Channel → Edit → Integrations →
Webhooks).

| Secret | Required | Notes |
|---|---|---|
| `DISCORD_WEBHOOK_SCHEDULE` | yes | version/program cards |
| `DISCORD_WEBHOOK_CODES_GENSHIN` | yes | |
| `DISCORD_WEBHOOK_CODES_STARRAIL` | yes | |
| `DISCORD_WEBHOOK_CODES_ZZZ` | yes | |
| `DISCORD_WEBHOOK_CODES_WUWA` | yes | |
| `DISCORD_WEBHOOK_CODES_HNA` | yes | |
| `DISCORD_WEBHOOK_CODES_ANANTA` | yes | |
| `DISCORD_WEBHOOK_NEWS_NTE` / `DISCORD_WEBHOOK_NEWS_ENDFIELD` | candidate news routes | The guarded Feature 2 draft also uses each respective news route for code cards; optional `DISCORD_WEBHOOK_CODES_NTE` / `DISCORD_WEBHOOK_CODES_ENDFIELD` override it. This does not activate the draft. |
| `DISCORD_WEBHOOK_SCHEDULE_MIRROR_GI` | **set on dev** | fan-out: the schedule card is **copied** to `#gi-news` as well |
| `DISCORD_WEBHOOK_SCHEDULE_MIRROR_HSR` | **set on dev** | |
| `DISCORD_WEBHOOK_SCHEDULE_MIRROR_ZZZ` | **set on dev** | |
| `DISCORD_WEBHOOK_SCHEDULE_MIRROR_WUWA` | **set on dev** | |
| `DISCORD_WEBHOOK_SCHEDULE_MIRROR_HNA` | **set on dev** | |
| `DISCORD_WEBHOOK_SCHEDULE_MIRROR_ANANTA` | **set on dev** | |
| `NITTER_RSS_TOKEN` | optional | same single token as News-Express — automatically unlocks **both** `nitter.miningtcup.me` (X) and `redlib.miningtcup.me` (Reddit/Redlib). No separate secret name is needed for `miningtcup` |
| `REDDIT_FEED_TOKEN` | optional | from `old.reddit.com/prefs/feeds/`: paste `<40-char-key>&user=<your_username>` (everything after `?feed=`, exact same format as News-Express; `?feed=…` or any full `.rss?feed=…` / `.json?feed=…` link on `old.reddit.com` / `www.reddit.com` / `reddit.com` also normalizes automatically) |
| `DISCORD_WEBHOOK_MAINTENANCE_<GAME>` | optional | dedicated webhook per game listed in `MAINTENANCE_GAMES` (`GENSHIN`, `STARRAIL`, `ZZZ`, `WUWA`, `HNA`, `ANANTA`); the feature itself is on by default |
| `BUMP_PAT` | yes, if you keep `python_version_bump.yml` | a PAT with **Workflows: read and write**. Without it the weekly bump validates fine and then fails on the push — see below |
| `DISCORD_WEBHOOK_CODES` | optional | catch-all for games without their own channel |
| `DISCORD_WEBHOOK_URL` | optional | global catch-all |

**`BUMP_PAT` is per-repository and easy to forget.** The Python bump workflow rewrites
`python-version:` inside `.github/workflows/`, and the built-in `GITHUB_TOKEN` is never allowed
to push a file under that directory — so a brand-new repo gets a weekly red run that says
`refusing to allow a GitHub App to create or update workflow … without workflows permission`,
even though every test passed. One PAT can cover all your repositories, but **the secret itself
must be created separately in each one**. Full permission list and reasoning:
[`PYTHON_VERSION.md`](PYTHON_VERSION.md#publication-credentials).

**The six `_MIRROR_` secrets are what makes each game's schedule card also land in that game's
own news channel**, while `#schedule` keeps receiving everything. Omit them in prod and you get
the old single-channel behaviour with no code change; copy them and prod matches dev. Read
[`ROLLOUT.md`](ROLLOUT.md) before adding them — the first run back-fills only eligible tracked
cards for that game. A settled version never gets a brand-new mirror automatically (use
`repost = <game>:<version>` deliberately), so add secrets one game at a time and check the summary.

Two names to avoid: `DISCORD_WEBHOOK_SCHEDULE_<GAME>` *moves* that game out of `#schedule`
instead of copying it, and `DISCORD_WEBHOOK_SCHEDULE_MIRROR` with no game suffix mirrors
established games without a game-specific mirror into one channel. Draft NTE and Endfield require
their own mirror secrets and do not use that fallback.

The monitor does not export the whole repository secret context. GitHub supplies its
automatic Actions token to the pinned checkout for guarded state persistence; do not create
a separate `github_token` repository secret or put deployment/admin tokens in runtime variables.

### Optional official news destinations

Copy the intended `DISCORD_WEBHOOK_NEWS_{GENSHIN,STARRAIL,HNA,ZZZ,WUWA}` secrets individually.
These are separate from schedule mirrors, and do not use generic or FORCE_WEBHOOK fallback.
You may choose any channel names. For only GI/WuWa, use their two dedicated secrets and
`NEWS_GAMES=genshin,wuwa`. Do not add ANANTA/Wangyue news destinations as supported adapters.

### Variables (same page → Variables)

| Variable | Prod value | Notes |
|---|---|---|
| `PING_SCHEDULE` | `<@&…>` | dev currently pings a real role. Copy the same value to keep behaviour identical, or set `none` for a silent prod |
| `ENABLED_FEATURES` | preserve intended selection, or unset | default `schedule,codes`; never `none` on the live instance |
| `REDDIT_ENABLED` | default `1` (on) | automatic failover backup on `schedule` (`0` user-feed requests when X + primary APIs succeed) + unverified 2nd-witness family on `codes`; set `0` for `0` Reddit HTTP calls |
| `NEWS_ENABLED` | **delete it**; default `1` (on) | `0` would switch news off for this instance |
| `NEWS_GAMES` | default `genshin,starrail,zzz,wuwa,hna` | independent news subset |
| `NEWS_TIMESTAMPS` | default `0` | `1` converts unambiguous official body timestamps into Discord `<t:…>` tokens |
| `NEWS_EXPAND_FULL` | default `0` | `1` renders full long official articles across multiple Components V2 pages instead of a single excerpt card |
| `NEWS_GROUP_LONG_STRIPS` | default `0` | preserve your chosen setting; no rollout implied |
| `MAINTENANCE_ENABLED` | **delete it**; default `1` (on) | `0` would switch Pre-Load Started / Maintenance Started / Servers Live off; `MAINTENANCE_GAMES` still decides which games run |
| `MAINTENANCE_GAMES` | default unset (none) | explicit game keys for maintenance alerts, e.g. `all` or `genshin,starrail,zzz,wuwa,hna,ananta` |
| `AUTO_MERGE_DEPENDABOT` | **do not copy** | dev-only, there is no Dependabot in prod |
| `AUTO_MERGE_PYTHON_BUMP` | not needed | legacy/ignored in all instances |

⚠️ `PING_SCHEDULE` is resolved first-set-wins (`PING_<FEATURE>_<GAME>` → `PING_<FEATURE>` →
`PING_ROLE_ID`), and the literal string `none` **counts as set** — it will beat a correct
`PING_ROLE_ID` sitting next to it. Set the one variable you mean; do not stack them.

Only `#schedule` is ever pinged. The game-channel copies are deliberately silent, so a role ID
here does not multiply the notification across six more channels.

Emojis need no variables — `EMOJI_YOUTUBE` / `EMOJI_TWITCH` fall back to the defaults baked
into `gamexpress/config.py`, which is where your current values already live.

The banner switches (`BANNER_FEED`, `BANNER_SEARCH`, `BANNER_CALENDAR`, `GACHA_WIKI`) are all on by default,
so prod needs no variable for them. `BANNER_CALENDAR` reads `api.ennead.cc`, the same host the codes source
already uses, with no key and no secret. Set `BANNER_CALENDAR=0` only to switch the calendar off.

---

## 4. The state file is the thing that prevents a re-post storm

`state/state.json` is what makes the monitor idempotent: every posted card is recorded by key
**and** by a hash of its payload.

- **Copy it.** Carrying it over means prod continues exactly where dev stopped — and because
  the stored Discord message IDs come with it, `EDIT_ON_UPDATE` can still silently edit cards
  that the *old* repo posted. Same webhooks, same messages.
- Starting empty would not spam (the first run silently seeds, it does not post history), but
  you would lose the ability to edit existing cards, and the seed boundary could swallow an
  announcement that was mid-flight.
- **The locks come with it.** A posted card records `announcement_locked`, with `announcement_source` and
  `announcement_ts`, and a banner name that is locked records it in `banners_settled`. Copying the state keeps
  those locks, so a card stays on the announcement that opened it, and its locked banners do not move, after
  cutover. The wiki read stamp (`banners_checked_ts`) comes with the state too, so cutover does not re-read every
  open banner at once. An official name already on a card is locked by the first merge after cutover.
- **Historical ZZZ 3.3 repair:** the 2026-10-09 incorrect-art/banner incident explains
  why stored hashes and locks must not be hand-edited. Whether any repair still applies
  depends on the actual current state and live messages; a future cutover does not promise
  a new repair edit. Do not reset hashes to force one.
- The title-search clock (`banners_search_ts`, see [BANNER_DATABASE.md](BANNER_DATABASE.md#finding-the-notice-by-title)) comes
  with the state too. Copying the state therefore keeps the search from re-asking every banner at once after cutover.
- Copy it **after** pausing the scheduler (§6), so it cannot go stale between copy and cutover.

`config/program_announcements.json` matters for the same reason — it holds discovered tweet
IDs so a card can be re-rendered later, after the nitter timeline has rolled past it. The X seed is read first,
by id, from `nitter.cf`'s status feed, so an announcement can be recovered from X even after the timeline has
moved on.

---

## 5. Keep development from posting live

In the **dev** repo: Settings → Secrets and variables → Actions → Variables →

```
ENABLED_FEATURES = none
```

`game_express.yml` gates the whole job on `vars.ENABLED_FEATURES != 'none' || inputs.mode == 'test'`,
so every live run is skipped even if something triggers it by accident — while `mode=test`
runs still work, which is exactly what you want in dev.

Do this **before** the first prod live run. Two repos posting from the same webhooks would
double-post; they do not share state.

The switch is optional defense in depth after the scheduler move, not cross-repository locking.
A `mode=test` run bypasses this live gate and can still post real test messages. For a strict
non-posting development repository, omit production webhook secrets too and use offline tests.
Never configure the development copy as a live standby accidentally.

---

## 6. Cutover order (no double post, no missed announcement)

1. **Pause the cron-job.org job** that points at `Game-Express`. The monitor is now stopped.
2. **Wait for the old monitor to finish**, including its state commit/push. Then copy the
   freshest `state/state.json` and `config/program_announcements.json` from that live tip,
   along with the reviewed runtime manifest. No two instances may post during the move.
3. **Create the prod repo** (§2), push, set Actions permissions.
4. **Add secrets + variables** (§3).
5. **Dev repo**: optionally set `ENABLED_FEATURES=none` (§5) as a live-run safeguard.
   Visibility is your choice; privacy is not required for the split.
6. **Prod smoke tests** — Actions → Game-Express Monitor → Run workflow:
   - `mode=test`, `test=webhooks` → one "✅ connected" card per channel. Any missing or
     misnamed **primary** secret shows up here. Never writes state.
     ⚠️ **This does not test the `_MIRROR_` secrets** — `check-webhooks` only walks the primary
     `webhook_source()` chain. To verify the fan-out, read the `Show resolved config` step of
     any run instead: each game must show `🪞 also DISCORD_WEBHOOK_SCHEDULE_MIRROR_<GAME>`. A
     misspelled name shows no `🪞` at all, a channel link instead of a webhook URL shows
     `✗ … is not a webhook URL`, and pasting the `#schedule` URL shows
     `⚠ … is the same channel as DISCORD_WEBHOOK_SCHEDULE — no copy sent`.
   - `mode=test`, `test=schedule` → the real current card with real art and timestamps.
   - Delete the 🧪 TEST cards afterwards.
7. **First live run**: `mode=live`, `only=all`. It may deliver a genuinely new eligible item,
   silently edit a changed tracked card, or report nothing new; do not promise a no-op.
   With news enabled, existing copied news state continues normally. A newly enabled game
   establishes a silent baseline after successful discovery, never historical backfill.
   No news-only UI choice exists; test modes do not post news samples.
8. **cron-job.org**: create the new job (or edit the old one):
   - URL `https://api.github.com/repos/uesu/<random-name>/actions/workflows/game_express.yml/dispatches`
   - headers and body exactly as in `docs/SCHEDULER.md`
   - the token: a **fine-grained PAT scoped to the one prod repo** with *Actions: Read and
     write* is tighter than the classic `repo` token and works for dispatch. Classic `repo`
     also works if you'd rather reuse the existing one.
   - Resume. Watch for **204** in the job History.
9. **Delete or leave paused** the old cron job. Never let both run.

A gap of a few minutes during cutover is harmless: `LOOKBACK_HOURS=72` means the first prod
run still sees anything announced in the last three days.

---

## 7. Gotchas specific to this split

**The bot's User-Agent points at a repo that will 404.**
`gamexpress/http.py`:

```python
BOT_UA = "Game-Express (+https://github.com/uesu/Game-Express)"
```

(There is deliberately no version in it — a bare product token is valid and can never go stale.
The same name also appears in `sources/codes.py` (`Game-Express (code monitor)`) and
`sources/twitter.py` (`X_UA`); change all three together or none.)

Once dev is private, every site you fetch sees a dead link. Two options — pick one and change
it in **dev** so both repos stay in sync:

- point it at a neutral contact you don't mind publishing (a Discord invite), **or**
- point it at the new public repo — but that leaks the "random" name in an HTTP header to
  every site the monitor touches, which defeats the obscurity.

I'd use the Discord invite.

**`PEER_STATE_URL` two-instance failover stops working against a private repo.** It fetches
`raw.githubusercontent.com/...` unauthenticated. If you ever want dev as a standby, both
instance repos have to be public.

**Production CI is not a substitute for review.** The synced CI can run for code changes, but
production is deploy-only: make code changes in dev, verify the gates and sync rather than
hand-editing runtime files in production.

**The state commit is `[skip ci]`**; the synced production CI is not intended to run for these
state-only auto-commits.

**`concurrency: cancel-in-progress: false`** must stay false — a run can sit between "posted to
Discord" and "state committed", and cancelling there allows a re-post.

---

## 8. Keeping prod in sync afterwards

Prod will drift from dev in two data files: the workflow keeps committing `state/state.json`
and `config/program_announcements.json`. So sync code **into** prod, never the reverse.

### Option A — Automated GitHub Actions sync (`.github/workflows/sync_prod.yml`, recommended)

Every push to `main` (and any manual **Actions → Sync to Production (8mqzv4k2n7c) → Run workflow**
dispatch) automatically validates the listed offline pre-sync checks and runs `.github/scripts/sync_prod.py`
to synchronize the runtime subset (`gamexpress/`, `tests/`, `.github/scripts/`, `config/games.json`,
`config/overrides.json`, `.github/workflows/{ci,monitor,python_version_bump,candidate_news_recovery,candidate_news_catchup}.yml`,
`.github/dependabot.yml`, `.github/zizmor.yml`, `.gitignore`, `requirements.txt`, `ruff.toml`,
`state/.gitkeep`) to `uesu/8mqzv4k2n7c`:

- **Live state and inventory are protected:** `state/state.json`, the candidate ledger
  `state/candidate_news.json`, and production's inventory/log files (`variables and secrets.txt`,
  `variables and secrets for game express.txt`, `variables and secrets for news express.txt`,
  `news express twitter and reddit.txt`) are never created, overwritten, staged, or deleted by sync. The
  candidate ledger is not provisioned automatically; do not create or reset it during research.
  Attended first-install initialization was validated in production; actual ambiguous-page
  recovery remains unvalidated there. Candidate delivery requires explicit configuration and a route-bound ledger. The attended
  recovery workflow is copied by sync but is manual-only;
  it requires matching primary authority, the dedicated destination and explicit operator review. Candidate checkpoint commits include a per-write random nonce;
  local competing-writer tests and a local monitor-state rebase test pass, but they do not prove
  real cross-repository failover or actual production recovery. The sync preflight runs the candidate
  offline test files. A local production-shaped tree passed the synced CI test commands without
  copying dev-only research tools; those research tests run in development CI only. The exact
  production variables and secrets cannot be inferred from a public repository view; check their
  presence privately without sharing values.
- **State unification is not a file move:** `state/state.json` includes schedule, codes,
  maintenance, beta and legacy news, whose time-window, cutoff, route and pruning rules differ
  from the isolated candidate ledger's durable page intents, signatures and retained IDs. The
  candidate checkpoint writer validates a strict separate-file schema and uses a detached Git
  worktree; the monitor independently writes the legacy file. Moving either file or merging JSON
  without changing and testing both writers can overwrite live state or repost historical news.
  In a separate-mode installation both files are authoritative; after attended migration the single
  shared state is authoritative. Do not reset, manually merge, prune candidate IDs or rewrite Git
  history. Candidate sources already share one ledger. A future source needs an implemented adapter and a
  reviewed per-source route-binding/onboarding operation; do not rerun first-install initialization
  on an established ledger. The compatible transition runtime was synced by
  [run 46243253266](https://github.com/uesu/Game-Express/actions/runs/46243253266), but the sync
  did not migrate state. A subsequent [attended migration](https://github.com/uesu/8mqzv4k2n7c/actions/runs/46245140442)
  committed shared state. The initial live monitor attempt was blocked before any job ran; its
  [second attempt](https://github.com/uesu/8mqzv4k2n7c/actions/runs/46245197647) completed and
  published state. Independent destination and external-writer checks, new shared-mode candidate
  delivery, and live failure recovery remain unverified. Its attended `migrate` and `rollback` modes reuse the signature input for
  the full expected branch-head SHA, require the writer-pause and evidence attestations, and require
  `MIGRATE_SHARED_STATE` or `ROLLBACK_SHARED_STATE` in the confirmation field. Both are no-send
  operations. Before a transition, independently verify every writer is paused, back up both current
  state files and record the exact production head, check route bindings and Discord destinations,
  and review the rollback and uncertain-push procedures. Verify the current head again immediately
  before dispatch; do not assert `evidence_verified` for checks that could not be performed. After a
  confirmed migration, independently inspect the authoritative shared state and retained IDs before
  any separately authorized live run. If dispatch is denied or the result is uncertain, stop and
  inspect the remote before retrying; never assume a failed client request means no push occurred.
  Do not use either mode until the complete cutover plan has been reviewed.
  Rollback must split the *latest* shared state, not revert to a pre-migration commit: a revert
  could discard newer Discord message IDs and cause duplicates. If any source exceeds 10,000 IDs or
  has reduced-detail records, rollback uses separate schema 2; older readers cannot run this format.
  Do not downgrade the runtime or resume any old writer. The draft retains exact article and message
  IDs, but removes older completed payload signatures after the 20,000-record threshold. Its
  50,000-ID/source and independent byte bounds do not promise unlimited capacity. Audited read-only
  source failures and safe budget deferrals warn and retry on the next tick without a permanent
  global hold, across source adapters rather than a game allowlist; delivery/unknown warnings
  remain fail-closed. A confirmed publication that retains a failed run's hold reports `result=held`,
  not an unconfirmed save. Shared-mode persistence failure or a confirmed retained hold
  attempts to upload the locally saved state, announcement seed and checkout base as a GitHub
  Actions artifact retained for seven days; its access follows repository Actions permissions.
  It is evidence, not an automatic restoration.
  It can fail or be unavailable after a cancellation or crash. Inspect remote state and Discord
  before any retry or use of that evidence. The attended `release-monitor-hold` mode removes only
  an exact reviewed hold at an exact branch head, and refuses unresolved candidate page intents.
  It cannot reconstruct missing ordinary state or establish Discord outcomes: follow the detailed
  reconciliation procedure in [CONFIGURATION](CONFIGURATION.md), and do not release while any
  outcome or external writer is uncertain. Keep old and standby runtimes paused during cutover.
- **Attended first-install initialization:** after release and explicit approval of historical
  backfill, configure the three distinct dedicated webhook secrets and primary authority variables
  listed in [CONFIGURATION](CONFIGURATION.md). Pause all writers/schedulers everywhere. In the
  manual `Candidate news recovery (attended)` workflow on the authority branch, select `initialize`,
  confirm writers are paused, and type `FIRST_INSTALL_BACKFILL` only if these destinations have
  never used candidate news anywhere and the available history is approved for posting. `source`
  is ignored for initialization. The workflow checks distinct routes, an up-to-date full Git
  history and that no ledger appears in fetched history; it checkpoints empty records bound to
  the three distinct route fingerprints and sends nothing. Distinct webhook fingerprints do not
  prove different Discord channels: independently verify the destination of each secret before
  initializing. Both primary and standby hold before discovery if a source record is missing or
  its route no longer matches. This is not a way to restore a lost ledger: force-pushed/unavailable history and other
  repositories cannot be detected. If there is any uncertainty, stop and investigate; if the push
  outcome is unclear, inspect the authoritative remote before any retry. The current production
  ledger has already been initialized: never repeat first-install initialization for it.
- **Single-production activation order:** On `uesu/8mqzv4k2n7c`, first verify the three
  intended Discord channels are distinct and that no previous candidate posts in them need
  deduplication. If unsure, stop; an empty ledger cannot reconstruct old posts. In cron-job.org,
  pause the Game-Express production job and wait for any active/queued monitor runs to finish.
  In production GitHub Settings → Secrets and variables → Actions, add the three dedicated
  candidate webhook **secrets** and the two authority **variables** listed in
  [CONFIGURATION](CONFIGURATION.md); leave `NEWS_CANDIDATES_BACKFILL` unset. Never paste a
  webhook URL into chat, a variable, a workflow input, or a repository file. In production
  Actions → `Candidate news recovery (attended)` → Run workflow, choose branch `main`, mode
  `initialize`, check `writers_paused`, enter `FIRST_INSTALL_BACKFILL` and run it once. `source`
  is ignored in this mode. If it fails or the result is uncertain, inspect the authoritative
  ledger before any retry. After a successful initialization, run the no-send `preview` for each
  source while still paused and inspect holds. Then append `nte,endfield,silverpalace` to the
  existing `NEWS_GAMES` variable (preserve existing keys), and set `NEWS_CANDIDATES_BACKFILL=1`
  **last**. Keep all writers paused. To catch up continuously, run `Candidate news catch-up
  (attended live)` on the authority branch, check `writers_paused`, and type
  `START_CANDIDATE_BACKFILL`. This sends real messages. It cycles through all three sources,
  delivering up to one article per source per cycle with paced requests (up to the 120-page
  article safety bound), until all three authoritative records have no pending or partial article.
  It checks every route
  and held page before sending, checkpoints before and after each POST, and stops on any warning,
  ambiguous outcome, no progress, or a five-hour internal time budget. GitHub's job timeout is
  six hours; an interrupted POST can leave an in-flight hold requiring independent review. Check
  the job summary, ledger, and channels; do not blindly retry. A successful run means the checked
  source snapshots were drained, not that no newer article can appear afterward or that upstream
  provided every historic post. Backfill is oldest-first **per source**; same-day order for
  day-only feeds is a deterministic ID tie-break, not proven publication order. Once all three
  are complete, resume the same cron job; no additional scheduler is needed. Normal monitoring
  reuses one checked snapshot per source and works through its queues in fair source rounds,
  stopping before another page intent when its shared ten-minute best-effort budget is exhausted.
  An individual article remains bounded to 120 pages. Slow rendering, network calls, or a hard
  workflow timeout can exceed the budget; an interrupted POST still requires attended review.
  A held source is not retried in the same run, and later source failures cannot be silently treated
  as successful. Each candidate summary reports the checked snapshot size (`discovered`), IDs not
  already queued or recorded (`new`), article delivery calls (`attempted`), articles whose completed
  state was confirmed in this run (`completed`), the last observed queue (`pending-observed`), the
  total recorded articles and the status. `up-to-date` means that the checked source snapshot left
  no observed candidate queue; it is a normal per-run status, not a historical migration notice.
  A run can report both newly completed articles and `up-to-date`. The counters and status refresh
  each run, while historical logs remain unchanged. `unknown` is not zero: inspection failed or
  did not run, and an empty snapshot alone does not establish complete source health.
  A held or uncertain push requires inspection of the remote ledger and possibly Discord; the
  observed queue is not proof it was persisted. These counts do not apply legacy news's 48-hour
  eligibility rule. Production initialization, previews, catch-up and a caught-up normal monitor
  have succeeded; ongoing delivery of a genuinely new production article after those runs has not
  been observed yet.
- **No-send live-source preview:** after approved initialization, pause all schedulers/writers,
  select `preview` and a source in the same attended workflow, and attest that writers are paused.
  It checks the bound destination and existing ledger, fetches a fresh bounded official listing,
  renders the next queued article including GIF planning, and reports counts/IDs only. It makes no
  Discord request and no ledger checkpoint. An in-flight page, changed partial payload, future day,
  route mismatch, unavailable media or failed Git verification holds. Preview does not prove
  Discord acceptance, rendering or upstream completeness. It shares the monitor concurrency group
  and may take up to 15 minutes; pausing avoids delaying or replacing scheduled runs. The preview
  must not be confused with posting history.
- **Experimental candidate standby:** the shared-ledger path described in
  [CONFIGURATION](CONFIGURATION.md) is opt-in and not needed for the current single-repository
  installation. If separately approved, it must use
  the same authoritative branch, same dedicated destinations and a narrowly scoped credential;
  only attended first-install initialization establishes source routes. Existing peer-heartbeat logic decides
  whether a standby is active, and an unavailable peer leaves it passive. A stale checkout,
  changed route, failed/uncertain Git operation or held page stops that source. Cross-repository
  Actions and real production failover have not been validated. Do not activate it as part of
  initialization. Disable or pause **all** writers before reconciliation; never reset/copy a
  ledger to manufacture failover, and never force-push over authoritative state.
- **Attended candidate recovery (not automatic failover):** the manual-only `Candidate news
  recovery (attended)` workflow can inspect a validated existing ledger without sending. Before
  using `resolve`, pause every scheduler and writer in every repository and independently inspect
  the exact Discord destination. Supply the inspected article ID, page and payload signature;
  choose `delivered` only with its actual message ID, or `absent` only when non-delivery is
  established—not when the outcome is unknown. Both operator attestations are required. The
  workflow shares the monitor concurrency group within this repository but cannot verify that
  outside writers are paused, and it never posts or resumes the scheduler. If the checkpoint
  outcome is unclear, inspect the authoritative branch before any retry. This workflow does not
  change a destination or resume the scheduler. Its real production use
  and cross-repository operations remain unvalidated.
- **Program announcement seeds are union-merged:** `config/program_announcements.json` preserves any
  tweet IDs discovered live by the production monitor while adding/updating entries from dev.
- **Dev-only files stay in dev:** `docs/`, `README.md`, `AGENTS.md`, `PRIVACY_POLICY.md`,
  `TERMS_OF_SERVICE.md`, `.env.example`, `previews/`, `archive/`, and `.github/workflows/sync_prod.yml`
  are never copied to production.
- **Concurrent monitor commits:** `cancel-in-progress: false` serializes active sync jobs in
  the development repository, although GitHub may replace an older pending job. If a monitor
  commit lands mid-push, `sync_prod.py` fetches the fresh remote tip, resets to `FETCH_HEAD`, and
  reapplies the sync with bounded retries. This is not a cross-repository lock or a guarantee
  against an ultimately failed push.
- **One-time credential check:** `sync_prod.yml` uses `secrets.PROD_SYNC_PAT` if set, or falls back to
  `secrets.BUMP_PAT`. Make sure that token has **Contents: Read and write** and **Workflows: Read and
  write** access to `uesu/8mqzv4k2n7c` (or override the target repository name via the `PROD_REPO`
  repository variable).

### Option B — Manual CLI sync fallback

```bash
# in dev, on green main
cd /path/to/Game-Express && git checkout main && git pull

git clone https://github.com/uesu/<random-name>.git /tmp/prodsync
cd /tmp/prodsync
rm -rf gamexpress .github/workflows/game_express.yml
cp -r /path/to/Game-Express/gamexpress .
cp /path/to/Game-Express/config/games.json config/
cp /path/to/Game-Express/config/overrides.json config/
cp /path/to/Game-Express/requirements.txt .
mkdir -p .github/workflows && cp /path/to/Game-Express/.github/workflows/game_express.yml .github/workflows/
find . -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null

git add -A && git diff --cached --stat        # review before pushing
git commit -m "sync: <dev commit sha>" && git push
```

Note it **never** copies `state/state.json` or `config/program_announcements.json` — those
belong to prod now.

### Check the Python pin before you push the sync

That `cp … game_express.yml` overwrites prod's workflow with dev's, **including its
`python-version:` line**. Once prod becomes the repo that posts, two things make that
dangerous:

1. **GitHub disables a scheduled workflow after 60 days of repository inactivity.** A dev repo
   that nobody has pushed to all quarter stops running its weekly bump, so dev's pin freezes
   while prod's — if you copied the bump into prod — keeps moving.
2. A blind sync then **silently downgrades production's interpreter**, and nothing fails: an
   older pin still installs, still passes, still posts. You would only notice months later.

One line, before `git add`:

```bash
diff <(grep -m1 "python-version:" /path/to/Game-Express/.github/workflows/game_express.yml) \
     <(git show HEAD:.github/workflows/game_express.yml | grep -m1 "python-version:") \
  && echo "pin unchanged — safe to sync"
```

If it prints a difference, read which way it goes. Dev **ahead** of prod is a normal upgrade:
push it. Dev **behind** prod means dev went dormant — restore prod's line before committing, or
drop `game_express.yml` from the sync entirely and copy only `gamexpress/` and the config files.

A dormant dev repo is worth fixing at the source: open Actions in the dev repo and re-enable
any workflow GitHub has greyed out, or push any commit to reset the 60-day clock.

Tag the dev commit you shipped (`git tag prod-$(date +%F)`, then push the tag) so "what is
running right now" is always answerable.

---

## 9. Rollback

Everything is reversible in two moves: pause the prod cron job, remove
`ENABLED_FEATURES=none` from dev, repoint the cron URL at `Game-Express`. Copy
`state/state.json` back from prod first, or dev will re-seed and you'll lose edit-ability on
the cards prod posted.

### News article-count policy

Each run attempts all discovered eligible unposted articles; there is no fixed per-run
article count or ten-attempt game cap. Source pagination, freshness/future checks,
state capacity, dedup/partial progress, media holds and job timeouts remain. No state
reset or route change is needed. By default (`NEWS_EXPAND_FULL=0`), the maximum two
messages per article is unchanged; setting `NEWS_EXPAND_FULL=1` lifts that ceiling up to
12 pages / 120,000 characters / 120 media before excerpt fallback.
The retired `NEWS_MAX_POSTS_PER_RUN` variable is ignored; remove it from repository
variables/local environment if present. It is not an active throttle switch.
