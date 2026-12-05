"""One-shot current-version milestone media rehearsal for Endfield and NTE 1.5.

Every milestone card must carry real, live-verified media while a source has
content, and fall through the documented tier chain when a higher tier is
unreachable — never a media-less card while any source still has one. The
official launch notices, the official program-art pins, the operator-reviewed
archive launch videos, the live Peebify NTE feed (full-file SHA-256 at
selection), and the official NTE completion detail are fetched and verified
live in preflight. Milestone clocks, prior feed states, and isolated state are
simulated; fallback scenarios mark exactly the reviewed videos dead so the
documented lower tier (program art + notice article image) is proven with every
other read still real. The publisher has hard-deleted every Endfield historical
Version Update Completion Notice (verified across the live listing, the
launcher bulletin archive and the web archives), so the 1.6/1.5 ladders run on
their real listed pre-download/notes/Chartered notices and end at their silent
Maintenance Started card (1.6 additionally delivers its operator-reviewed
phase-two clip as the "[AKE - 1.6] Phase 2: Dynamic Background" card), while
1.7's Servers Live delivers from the operator-reviewed reopening authorization
in the catalog. The NTE two-window cycle runs Phase 1 (program art + article
cover galleries, the silent in-place video+KV upgrade when the feed changes,
Phase 1 Servers Live on the official completion post) and the mid-patch Phase 2
machinery with its numbered label. Requires a fresh permanent main-only claim.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import sys
import tempfile
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gamexpress import cards, maintenance, nte_maintenance, runner, schedule  # noqa: E402
from gamexpress.cards import Ping, mark_test, schedule_payload, validate_payload  # noqa: E402
from gamexpress.config import load_games, load_overrides, load_settings  # noqa: E402
from gamexpress.discord import SendResult, payload_media_urls  # noqa: E402
from gamexpress.http import BROWSER_UA, NTE_REVIEWED_VIDEO, Fetcher  # noqa: E402
from gamexpress.maintenance import _verify_launch_artwork, _verify_launch_video  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.runner import Ctx  # noqa: E402
from gamexpress.sources import endfield, launcher, new_schedule, nte_candidate, nte_launcher  # noqa: E402
from gamexpress.sources.twitter import XClient  # noqa: E402
from gamexpress.state import State  # noqa: E402
from tools import dedicated_routes_probe as routes_probe  # noqa: E402
from tools.new_games_history_dedicated import ROUTES, verify_routes  # noqa: E402
from tools.nte_dedicated_completion_delivery import trusted_main  # noqa: E402

PROFILE = "new-games-milestones-dedicated"
# The corrected 3-card model delivers under its own fresh one-shot claim key;
# the original claim was consumed on 2026-12-03 by the delivery of the
# pre-correction 4-card model, and the -2 claim was burned the same day by the
# dateless-phase2-notice hold (a held claim blocks for ever, by design). Each
# profile name runs this same tool; every claim key is single-use.
CLAIM_PROFILES = (PROFILE, "new-games-milestones-dedicated-2", "new-games-milestones-dedicated-3",
                  "new-games-milestones-dedicated-4", "new-games-milestones-dedicated-5",
                  "new-games-milestones-dedicated-6", "new-games-milestones-dedicated-7",
                  "new-games-milestones-dedicated-8", "new-games-milestones-dedicated-9", "new-games-milestones-dedicated-10")
NOTE = ("🧪 MILESTONE MEDIA TEST — real publisher/launcher media verified this run; "
        "simulated observation/clock and isolated state")
END_NAME = "Meeting You in the World o'Shrooms"
END_NOTICE_ID = "3835"
END_VERSION = "1.7"
NTE_NOTICE_ID = "264948"
NTE_VERSION = "1.5"
END_NOTES_ID = "0740"
# The publisher program tweets that announce each current version's Special
# Program (the approved schedule-card pattern). The air times are re-extracted
# from the live tweets every run; nothing is pinned.
PROGRAM_IDS = {"nte": ("NTE_GL", "2113193643674681498"),
               "endfield": ("AKEndfield", "2122162758519025850")}
# Historical Special Program announcements delivered on the schedule routing
# this run. The 1.6 id is the override-bound announcement; the 1.5 id is the
# real August 18 announcement of the [Dreamscape of Wind and Snow] preview
# program (aired Aug 21), operator-verified through api.fxtwitter.com on
# 2026-12-03 (author, air time and key art). Each program binds to its
# numbered version only through its own update notice, resolved from the live
# publisher listing by title (never hardcoded).
PROGRAM_HISTORY = {"1.6": ("AKEndfield", "2105508003554189727"),
                   "1.5": ("AKEndfield", "2089547840687427988")}
# The December mid-patch completion post (the publisher's own evidence for the
# Phase 2 window's Servers Live promotion). Live rehearsals fetch its strict
# matching ID/author detail; the fixture is never used as live evidence.
NTE_COMPLETION_ID_2 = "2127924566454661130"
# The schedule routing: the program card is a schedule feature, so it posts on
# the #schedule primary and the game's mirror exactly like production. The
# placeholders are replaced by verify_schedule_routes before any phase runs.
SCHEDULE_ROUTES = {"primary": "https://discord.com/api/webhooks/111111111111111111/test",
                   "nte": "https://discord.com/api/webhooks/222222222222222222/test",
                   "endfield": "https://discord.com/api/webhooks/333333333333333333/test"}
# The community archive of the launcher's main-background responses: its
# per-entry updatedAt + video_url history is the phase-1 provenance evidence
# (1.7's single 2026-11-24 entry carries the reviewed 1aaccbf6 video).
ARCHIVE_URL = ("https://raw.githubusercontent.com/daydreamer-json/ak-endfield-api-archive/"
               "042fd4a135a5065ce5c3fecb3b56fc2c98a08f6a/output/akEndfield/launcher/web/6/"
               "main_bg_image/en-us/all.json")
# The official completion post whose verified detail drove the production
# Servers Live card for this launch ("Server Maintenance Complete: Nov 11, 2026");
# the live detail fetch must still parse as completion evidence for this exact
# publisher-local day. 2127924566454661130 is the later December completion.
NTE_COMPLETION_ID = "2120313364949995882"
# Simulated earlier feed state: a well-formed predecessor wallpaper that is only
# the "previous" observation which lets the real, live-verified current feed
# wallpaper be associated with the launch window. Its bytes are never fetched.
NTE_PRIOR_VIDEO = "https://peebify.net/launcher/wallpaper/neverness-to-everness/wallpaper-1-4.mp4?v=aaaaaaaa"
NTE_PRIOR_DIGEST = "a" * 64

_STAGE = "init"


def require(ok, label="unlabelled"):
    if not ok:
        print(f"::error::milestones-held stage={_STAGE} check={label}", file=sys.stderr, flush=True)
        raise ValueError(f"milestone media dedicated rehearsal held: {label}")


@contextmanager
def stage(name):
    """Emit the failing stage into check-run annotations when log fetch is unavailable."""
    global _STAGE
    previous, _STAGE = _STAGE, name
    print(f"[milestones] stage={name}", file=sys.stderr, flush=True)
    try:
        yield
    except Exception as exc:  # noqa: BLE001 - surfaced as an annotation, then re-raised
        print(f"::error::milestones-exception stage={name} {type(exc).__name__}: "
              f"{str(exc)[:300]}", file=sys.stderr, flush=True)
        raise
    finally:
        _STAGE = previous


def _media_urls(marked):
    return payload_media_urls(marked)


def ts(text):
    """UTC wall-clock instant for an ISO timestamp written in UTC."""
    return int(datetime.fromisoformat(text).replace(tzinfo=timezone.utc).timestamp())


def _archive_phase_provenance(rows, video, not_before, not_after):
    """Phase-1 provenance from the launcher-background archive history.

    The community archive lists every observed launcher main-background
    response with its updatedAt and the video_url served at that moment. The
    reviewed launch video is phase 1 when the archive shows it first appearing
    inside the version window and no later entry switching away again before
    the window closes — the archive supplies the dates, never the phase label.
    """
    if not isinstance(rows, list):
        return False
    seen = []
    for row in rows:
        if not isinstance(row, dict):
            return False
        rsp = row.get("rsp")
        url = ""
        if isinstance(rsp, dict):
            bg = rsp.get("main_bg_image")
            if isinstance(bg, dict):
                url = str(bg.get("video_url") or "")
        updated = str(row.get("updatedAt") or "")
        try:
            moment = datetime.fromisoformat(updated).timestamp()
        except ValueError:
            return False
        seen.append((moment, url))
    if not seen:
        return False
    seen.sort()
    hits = [(moment, url) for moment, url in seen if url == video]
    if not hits or hits[0][0] < not_before or hits[0][0] > not_after:
        return False
    return not any(moment < not_after for moment, url in seen
                   if url != video and moment > hits[0][0])


def script_program_phase(game, version, version_name, edit_check, noun="Special Program"):
    """The approved program phase: the program card posts from the real
    program tweet, then the same card is edited in place when the version's
    official notices land (the combined-schedule approved pattern).

    The schedule card's headline is the publisher-facing "{game} Version {v}
    {noun}" where `noun` is the publisher's own word for the stream
    ("Special Program" for the 1.6/1.7-era and NTE tweets, "Preview Program"
    for the Endfield 1.5 announcement): the Endfield card reads "Version
    Upcoming" until the notices merge and bind the numbered identity, so the
    edit step checks the bound headline while the send checks the honest
    pre-merge one. A tweet-carried version name is asserted on the record,
    not the render: NTE stores "Once Upon a Glitched Call" without printing
    it."""
    def program_check(_marked, flat):
        # The per-step title fragment carries the real headline check: honest
        # "Version Upcoming" before the Endfield notices bind, the numbered
        # headline for NTE and for the merged Endfield edit.
        return True

    if game == "endfield" and not version_name:
        # The current Endfield reveal tweet names no version: the numbered
        # identity binds when the publisher's notices merge, so the pre-merge
        # card honestly reads "Version Upcoming Special Program". Historical
        # program tweets name their version, and so does NTE's.
        send_title, edit_title = "Version Upcoming Special Program", f"Version {version} {noun}"
    else:
        send_title = edit_title = f"Version {version} {noun}"
    return [(game, version, "send", "Special Program", "", program_check, send_title),
            (game, version, "edit", "Special Program", "Special Program", edit_check, edit_title)]


async def verify_schedule_routes(session):
    """Verify and bind the schedule fan-out routes before any phase runs.

    The program card is a schedule feature: production posts it on the
    #schedule primary and the game's own mirror in the same pass. Both routes
    must be real, distinct channels with the production names, or nothing is
    bound — the same read-only probe the dedicated routes use."""
    bot = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    require(bool(bot), "schedule-bot-token")
    primary = os.environ.get("DISCORD_WEBHOOK_SCHEDULE", "").strip()
    require(bool(routes_probe.WEBHOOK.fullmatch(primary)), "schedule-primary-hook")
    row = await routes_probe.read_json(session, primary, label="schedule-primary")
    channel = row.get("channel_id") if isinstance(row, dict) else None
    require(isinstance(channel, str) and channel.isdecimal(), "schedule-primary-channel")
    detail = await routes_probe.read_json(session, f"https://discord.com/api/v10/channels/{channel}",
                                          headers={"Authorization": f"Bot {bot}"})
    require(isinstance(detail, dict) and detail.get("name") in {"schedule", "🥮┊schedule"},
            "schedule-primary-name")
    seen, hooks = {channel}, {}
    for game, names in (("nte", {"neverness-news", "🚧┊neverness-news"}),
                        ("endfield", {"endfield-news", "🚧┊endfield-news"})):
        hook = os.environ.get(f"DISCORD_WEBHOOK_SCHEDULE_MIRROR_{game.upper()}", "").strip()
        require(bool(routes_probe.WEBHOOK.fullmatch(hook)), f"schedule-mirror-hook-{game}")
        row = await routes_probe.read_json(session, hook, label=f"schedule-mirror-{game}")
        channel = row.get("channel_id") if isinstance(row, dict) else None
        require(isinstance(channel, str) and channel.isdecimal() and channel not in seen,
                f"schedule-mirror-channel-{game}")
        detail = await routes_probe.read_json(session, f"https://discord.com/api/v10/channels/{channel}",
                                              headers={"Authorization": f"Bot {bot}"})
        require(isinstance(detail, dict) and detail.get("name") in names,
                f"schedule-mirror-name-{game}")
        seen.add(channel)
        hooks[game] = hook
    SCHEDULE_ROUTES.update({"primary": primary, "nte": hooks["nte"], "endfield": hooks["endfield"]})
    return dict(SCHEDULE_ROUTES)


class ProgramBoundary:
    """Exact scripted program cards on the schedule fan-out; deviation holds.

    Production posts the program card on the #schedule primary and then, in
    the same pass, rebuilds it silently for the game's mirror (an empty ping,
    a separate message id). Updates edit the mirror FIRST, then the primary —
    that is the order schedule.run actually issues them. This boundary expands
    every scripted step into that exact fan-out sequence, marks every payload
    TEST and silent, and binds each edit to the mirror or primary message id
    recorded for its target card. Anything else holds."""

    def __init__(self, request, edit, script):
        self.request, self.edit_cb = request, edit
        self.expected = []
        for step in script:
            game, version, kind, card, target, check = step[:6]
            title = step[6] if len(step) > 6 else f"[{'AKE' if game == 'endfield' else 'NTE'} - {version}] {card}"
            if kind == "send":
                self.expected.append(("send", "primary", game, version, card, target, check, title))
                self.expected.append(("send", game, game, version, card, target, check, title))
            else:
                # Updates edit the game mirror first, then the primary card.
                self.expected.append(("edit", game, game, version, card, target, check, title))
                self.expected.append(("edit", "primary", game, version, card, target, check, title))
        self.attempts, self.ids, self.held = 0, {}, False

    def _mark(self, payload):
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        return marked, json.dumps(marked, ensure_ascii=False)

    def _held(self, why, flat=""):
        print(f"::error::milestones-program-unexpected {self.attempts} why={why} head={flat[:140]}",
              file=sys.stderr, flush=True)
        self.held = True
        return SendResult(False, 0, ambiguous=True)

    async def send(self, route, payload, **_kwargs):
        if self.held or self.attempts >= len(self.expected):
            return self._held("exhausted") if not self.held else SendResult(False, 0, ambiguous=True)
        kind, want, game, version, card, _target, check, title = self.expected[self.attempts]
        if kind != "send" or route != SCHEDULE_ROUTES[want]:
            return self._held(f"route={route[-8:]} want={want}")
        marked, flat = self._mark(payload)
        if (validate_payload(marked) or NOTE not in flat or title not in flat
                or not check(marked, flat)):
            return self._held(f"send-step={card}", flat)
        self.attempts += 1
        try:
            result = await self.request(want, marked)
        except Exception:  # noqa: BLE001 - no credential-bearing exception output
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or not isinstance(result.message_id, str)
                or not result.message_id.isdecimal() or result.message_id in self.ids.values()):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.ids[(game, version, card, want)] = result.message_id
        return result

    async def edit(self, route, message_id, payload, **_kwargs):
        if self.held or self.attempts >= len(self.expected):
            return self._held("exhausted") if not self.held else SendResult(False, 0, ambiguous=True)
        kind, want, game, version, card, target, check, title = self.expected[self.attempts]
        if (kind != "edit" or route != SCHEDULE_ROUTES[want]
                or not re.fullmatch(r"[0-9]+", str(message_id))
                or self.ids.get((game, version, target, want)) != message_id):
            return self._held(f"edit-route={route[-8:]} want={want} target={target}")
        marked, flat = self._mark(payload)
        if (validate_payload(marked) or NOTE not in flat or title not in flat
                or not check(marked, flat)):
            return self._held(f"edit-step={card}", flat)
        self.attempts += 1
        try:
            result = await self.edit_cb(want, message_id, marked)
        except Exception:  # noqa: BLE001
            result = SendResult(False, 0, ambiguous=True)
        if not result.ok or result.ambiguous:
            self.held = True
        return result


async def run_program_phase(program_factory, key, version, program, notice_posts, latest_notice,
                            edit_check, *, later_posts=(), later_clock=None, later_check=None):
    """Deliver and verify the Special Program phase through schedule.run.

    The real program tweet is extracted by the production extractor, the card
    is posted by the production schedule pipeline before the program airs - on
    the #schedule primary and the game's mirror, exactly like production - and
    the publisher's notices then merge into the same card in place on both
    routes, proving and delivering the approved program phase with its
    maintenance details and operator line-ups. The Endfield pass additionally
    proves the debut-operator fix: the publisher's own `■ New Operators`
    section (1.7: 6★ Kay and 5★ Mimino) must reach the delivered card.
    """
    with stage(f"{key}-program-phase"):
        games = load_games()
        settings = load_settings({"ONLY": "schedule",
                                  "DISCORD_WEBHOOK_SCHEDULE": SCHEDULE_ROUTES["primary"],
                                  "DISCORD_WEBHOOK_SCHEDULE_MIRROR_NTE": SCHEDULE_ROUTES["nte"],
                                  "DISCORD_WEBHOOK_SCHEDULE_MIRROR_ENDFIELD": SCHEDULE_ROUTES["endfield"],
                                  "COUNTDOWN_ESTIMATES": "0", "PROGRAM_MEDIA": "0",
                                  "BANNER_FEED": "0", "BANNER_SEARCH": "0",
                                  "BANNER_CALENDAR": "0", "GACHA_WIKI": "0"})
        game = replace(games[key], enabled=True, codes={**games[key].codes, "codes_only": False})
        program_post = program["post"]
        version_name = program["version_name"]
        if key == "nte":
            require(bool(version_name), f"{key}-program-version-name")
        extract = schedule.extract(game, program_post)
        # A mismatch holds only when both sides name a version. The extract
        # layer never names an Endfield program tweet — the identity layer
        # does that at run time — so a history program carrying the mapped
        # name compares against an empty extract name by design; the merged
        # record assert below proves the real binding.
        extract_name = str(extract.fields.get("version_name") or "") if extract else ""
        require(extract is not None and extract.kind == "program"
                and int(extract.fields.get("program_ts") or 0) == program["air"]
                and (not extract_name or not version_name or extract_name == version_name),
                f"{key}-program-extract")
        # The card renders the publisher's own noun for the stream; the script
        # and the bound-title assert read it from the same extract, so the
        # rehearsal checks exactly what production delivers.
        noun = str((extract.fields.get("program_name") if extract else "") or "Special Program")
        script = script_program_phase(key, version, version_name, edit_check, noun)
        if later_posts:
            require(type(later_clock) is int and later_clock > latest_notice and callable(later_check),
                    "program-later-evidence")
            script.append((key, version, "edit", "Special Program", "Special Program", later_check,
                           f"Version {version} {noun}"))
        boundary = program_factory(script)
        air = program["air"]
        before = max(int(program_post.published_ts or program_post.reference_ts or 0) + 1, air - 3600)
        require(before < air, f"{key}-program-clock")
        require(latest_notice > air, f"{key}-program-notice-clock")
        with tempfile.TemporaryDirectory(prefix=f"{key}-program-phase-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            state.mark_bootstrapped("schedule", key)
            state.save()

            async def step(now, posts):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path), fetcher=None,
                          webhook=boundary, x=None, code_sources=None, overrides=load_overrides(),
                          now=now, versions={key: {}}, items={key: list(posts)}, reachable={key: True})
                await schedule.run(ctx)
                require(not ctx.errors and not ctx.warnings and not boundary.held,
                        f"{key}-program-step-clean@{now}:{(ctx.errors or ctx.warnings or ['held'])[0]}")
                ctx.state.save()
                return ctx

            await step(before, [program_post])
            ctx = await step(latest_notice, notice_posts)
            await step(latest_notice + 60, notice_posts)   # stability: no duplicate card
            if later_posts:
                await step(later_clock, [*notice_posts, *later_posts])
                await step(later_clock + 60, [*notice_posts, *later_posts])
            records = ctx.state.schedule_records(key)
            require(len(records) == 1, f"{key}-program-records")
            data = next(iter(records.values())).get("data") or {}
            require(data.get("program_ts") == air and type(data.get("maint_start_ts")) is int,
                    f"{key}-program-merged")
            require(not version_name or data.get("version_name") == version_name,
                    f"{key}-program-name-in-record")
            rendered = schedule_payload(game, data, settings, Ping())
            marked = mark_test(rendered, NOTE)
            flat = json.dumps(marked, ensure_ascii=False)
            if key == "endfield":
                # The debut-operator evidence is the current launch's ground
                # truth; historical phases assert only their own bound headline.
                if version == "1.5":
                    require(data.get("endfield_chartered_count") == 1, "ef-single-chartered-evidence")
                    require("✦ Chartered Headhunting: Typhoeus" in flat and "Second Chartered" not in flat,
                            "ef-single-chartered-rendered")
                    require("5★ Purrchena (Event Reward)" in flat, "ef-debut-event-reward")
                if version == END_VERSION:
                    debuts = data.get("endfield_new_operators")
                    require(debuts == {"6": ["Kay"], "5": ["Mimino"]}, "ef-new-operators")
                    require("Kay" in flat and "Mimino" in flat, "ef-program-operators-rendered")
                require(f"Version {version} {noun}" in flat, "ef-program-bound-title")
            else:
                require(f"Version {version} {noun}" in flat, "nte-program-title")
                require("Elyms" in flat and "Shinku" in flat, "nte-program-operators-rendered")
    require(boundary.attempts == len(boundary.expected),
            f"{key}-program-script-complete")


class DeadVideoFetcher(Fetcher):
    """Real-session fetcher with exactly the reviewed videos marked unreachable.

    Everything else — article images, banner art, the completion detail — stays
    live, so the fallback scenario proves the real lower tier, not a stub.
    """

    def __init__(self, session, dead):
        super().__init__(session)
        self.dead = frozenset(dead)

    async def verify_media(self, url):
        if url in self.dead:
            return False
        return await super().verify_media(url)

    async def verify_reviewed_nte_video(self, url):
        if url in self.dead:
            return False
        return await super().verify_reviewed_nte_video(url)

    async def verify_nte_feed_video(self, url, _digest):
        if url in self.dead:
            return False
        return await super().verify_nte_feed_video(url, _digest)


class Boundary:
    """Exact scripted milestone cards and edits; any deviation or extra holds.

    Edit entries target the message recorded for `target` — the late-media
    upgrade edits the Maintenance Started card, the Servers Live promotion
    edits the Scheduled Maintenance End card in place. One documented exception
    is tolerated per scenario: the late-media heal edit that swaps or drops a
    milestone card's media after the machinery re-verified that source
    unreachable. A tolerated edit must keep the same card heading, never carry
    a forbidden (dead) video, never carry media outside the scenario's verified
    set, never ping, and count against no script step.
    """

    def __init__(self, request, edit, expected, tolerate=None):
        self.request, self.edit_cb, self.expected = request, edit, expected
        self.tolerate = tolerate or {}
        self.heals = {}
        self.attempts, self.ids, self.held = 0, {}, False

    def _tolerated(self, game, version, card, marked, flat):
        rule = self.tolerate.get((game, version))
        if rule is None or card != rule["card"] or self.heals.get((game, version)):
            return False
        if f"[{'AKE' if game == 'endfield' else 'NTE'} - {version}] {card}" not in flat:
            return False
        urls = _media_urls(marked)
        return urls <= rule["allowed"]

    def _mark(self, payload):
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        return marked, json.dumps(marked, ensure_ascii=False)

    async def send(self, route, payload, **_kwargs):
        if self.held or self.attempts >= len(self.expected):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        step = self.expected[self.attempts]
        game, version, kind, card, _target, check = step[:6]
        if kind != "send":
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        marked, flat = self._mark(payload)
        tag = "AKE" if game == "endfield" else "NTE"
        # An optional 7th element overrides the built-in title fragment: the
        # program card's title binds to the numbered version only once the
        # publisher's notices merge, so the pre-merge send checks the program
        # label instead of a version that does not exist yet.
        title = step[6] if len(step) > 6 else f"[{tag} - {version}] {card}"
        if (route != ROUTES[game] or validate_payload(marked) or NOTE not in flat
                or title not in flat or not check(marked, flat)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.request(game, marked)
        except Exception:  # noqa: BLE001 - no credential-bearing exception output
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or not isinstance(result.message_id, str)
                or not result.message_id.isdecimal() or result.message_id in self.ids.values()):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.ids[(game, version, card)] = result.message_id
        return result

    async def edit(self, route, message_id, payload, **_kwargs):
        if self.held:
            return SendResult(False, 0, ambiguous=True)
        flat = json.dumps(payload, ensure_ascii=False)
        step = self.expected[self.attempts] if self.attempts < len(self.expected) else None
        game, version, kind, card, target, check = (step[:6] if step else ("", "", "", "", "", None))
        scripted = (kind == "edit" and re.fullmatch(r"[0-9]+", str(message_id))
                    and self.ids.get((game, version, target)) == message_id)
        if not scripted:
            # The only accepted out-of-script edit is the documented late-media
            # heal of an already-posted milestone card.
            guessed = next(((g, v) for (g, v), rule in self.tolerate.items()
                            if f"[{'AKE' if g == 'endfield' else 'NTE'} - {v}] {rule['card']}" in flat), None)
            marked, marked_flat = self._mark(payload)
            if (guessed is None or validate_payload(marked) or NOTE not in marked_flat
                    or not self._tolerated(guessed[0], guessed[1],
                                           self.tolerate[guessed]["card"], marked, marked_flat)):
                print(f"::error::milestones-unexpected-edit attempts={self.attempts} "
                      f"media={sorted(_media_urls(payload))[:3]} "
                      f"head={flat[:140]}", file=sys.stderr, flush=True)
                self.held = True
                return SendResult(False, 0, ambiguous=True)
            self.heals[guessed] = self.heals.get(guessed, 0) + 1
            try:
                result = await self.edit_cb(guessed[0], message_id, marked)
            except Exception:  # noqa: BLE001
                result = SendResult(False, 0, ambiguous=True)
            if not result.ok or result.ambiguous:
                self.held = True
            return result
        if message_id != self.ids.get((game, version, target)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        marked, flat = self._mark(payload)
        tag = "AKE" if game == "endfield" else "NTE"
        title = (step[6] if step and len(step) > 6 else f"[{tag} - {version}] {card}")
        if (validate_payload(marked) or NOTE not in flat
                or title not in flat or not check(marked, flat)):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        self.attempts += 1
        try:
            result = await self.edit_cb(game, message_id, marked)
        except Exception:  # noqa: BLE001
            result = SendResult(False, 0, ambiguous=True)
        if not result.ok or result.ambiguous:
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        return result


def _flat_or_empty(marked):
    return json.dumps(marked, ensure_ascii=False)


def script_endfield(version, video, lower, expect_video, promote, *, phase2=None,
                    correct_end=None):
    """Ordered milestone script for one Endfield launch: preload, maintenance,
    optional in-place video upgrade, then Servers Live as its own message on the
    publisher's own completion evidence (an official notice, or the operator's
    reviewed reopening authorization when the publisher published none). There
    is no Scheduled Maintenance End card: the Maintenance Started card already
    carries the scheduled end time, so a separate filler card would only
    duplicate it (operator-directed). The reviewed or observed second launcher
    clip posts its own "[AKE - <v>] Phase 2: Dynamic Background" card after the
    ladder. The End-Time correction edit fires only when the actual reopening
    differs from the scheduled end."""
    def lower_media(marked, _flat):
        urls = _media_urls(marked)
        return bool(urls) and urls <= lower | {video} and video not in urls

    def video_media(marked, _flat):
        urls = _media_urls(marked)
        return video in urls and urls <= {video, *lower}

    steps = [
        ("endfield", version, "send", "Pre-Load Started", "", lower_media),
        ("endfield", version, "send", "Maintenance Started", "", lower_media),
    ]
    if expect_video:
        steps.append(("endfield", version, "edit", "Maintenance Started", "Maintenance Started",
                      video_media))
    if phase2:
        steps.append(("endfield", version, "send", "Phase 2: Dynamic Background", "",
                      lambda m, _f: _media_urls(m) == {phase2}))
    if promote:
        steps.append(("endfield", version, "send", "Servers Live", "",
                      video_media if expect_video else lower_media))
        # The useful part of the retired Scheduled Maintenance End card,
        # transferred: right after Servers Live posts, the Maintenance Started
        # card's End Time is corrected in place to the actual reopening moment
        # — skipped when the reviewed reopening IS the scheduled end.
        if correct_end is None or correct_end:
            steps.append(("endfield", version, "edit", "Maintenance Started", "Maintenance Started",
                          lambda m, _f: "End Time" in _flat_or_empty(m)))
    return steps


def script_nte(video, lower, expect_video, *, program_art=None, kv=None, late_upgrade=False):
    """Ordered milestone script for NTE 1.5: the Phase 1 maintenance card, then
    Servers Live as its own message on the publisher's completion post. NTE has
    no pre-install stage by design, and no Scheduled Maintenance End filler.
    The Phase 1 card carries the approved two-gallery ladder: the feed video
    with its own static KV image when the feed changed, otherwise the official
    program art with the notice's article cover. A feed change after the card
    posted upgrades it in place — program art → video, article cover → KV —
    while the late-media window is open (the operator's scenario 3)."""
    def fallback_media(marked, _flat):
        urls = _media_urls(marked)
        allowed = {u for u in (program_art, *lower) if u}
        return bool(urls) and urls <= allowed and video not in urls and kv not in urls

    def video_media(marked, _flat):
        urls = _media_urls(marked)
        allowed = {u for u in (video, kv, program_art, *lower) if u}
        return video in urls and urls <= allowed

    steps = [("nte", NTE_VERSION, "send", "Phase 1: Maintenance Started", "",
              video_media if expect_video else fallback_media)]
    if late_upgrade:
        steps.append(("nte", NTE_VERSION, "edit", "Phase 1: Maintenance Started", "Phase 1: Maintenance Started",
                      video_media))
    # When the late upgrade ran, the feed video is bound before the completion
    # arrives, so the Servers Live card carries the tier-1 feed media exactly
    # like the expect_video scenarios (claim -5 trace: the fallback check
    # forbade the video and held the live send).
    steps.append(("nte", NTE_VERSION, "send", "Phase 1: Servers Live", "",
                  video_media if (expect_video or late_upgrade) else fallback_media))
    return steps


async def _run_endfield(boundary, fetcher, version, post, completion, video, lower, expect_video, promote,
                        *, notes_post=None, phase2=None, phase2_clock=None, correct_end=None):
    games = load_games()
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "endfield",
                              "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD": ROUTES["endfield"]})
    items = [post] + ([notes_post] if notes_post is not None else [])
    probe = maintenance.resolve_version_plans(games["endfield"], {}, items, {},
                                              load_overrides().get("endfield") or {},
                                              post.published_ts + 4 * 86400)
    ver_key = next((k for k, p in probe.items() if k.startswith("name:") and p.get("maint_start_ts")), None)
    require(ver_key and ver_key.startswith("name:") and probe[ver_key].get("maint_start_ts"), "ef-ver-key")
    start = int(probe[ver_key]["maint_start_ts"])
    end = start + 21600
    require(int(probe[ver_key].get("maint_end_ts") or 0) == end, "ef-window-6h-run")
    if promote:
        # Servers Live evidence: the publisher's own completion notice when one
        # exists, otherwise the operator-reviewed reopening authorization in
        # the catalog (the publisher hard-deleted the notice family).
        require(completion is not None or bool(probe[ver_key].get("live_ts")),
                "ef-promotion-needs-evidence")
        if completion is None:
            require(probe[ver_key].get("live_provenance") == "override"
                    and probe[ver_key].get("live_source") == "reviewed operator authorization",
                    "ef-override-live-provenance")
            require(int(probe[ver_key]["live_ts"]) == end, "ef-override-live-at-scheduled-end")
    with tempfile.TemporaryDirectory(prefix="endfield-milestones-") as tmp:
        path = Path(tmp) / "state.json"

        async def step(clock, items):
            ctx = Ctx(settings=settings, games=[games["endfield"]], state=State.load(path),
                      fetcher=fetcher, webhook=boundary, x=None, code_sources=None, now=clock,
                      overrides=load_overrides(), versions={"endfield": {}},
                      items={"endfield": list(items)})
            await maintenance.run(ctx)
            require(not ctx.errors and not ctx.warnings and not boundary.held,
                    f"ef-step-clean@{clock}:{(ctx.errors or ctx.warnings or ['held'])[0]}")
            ctx.state.save()
            return ctx

        observe = max(post.published_ts + 60, start - 36 * 3600)
        require(observe < start, "ef-observe-before-start")
        await step(observe - 60, [])
        await step(observe, items)            # Pre-Load Started (lower tier)
        await step(observe + 60, items)
        await step(start + 60, items)         # Maintenance Started (lower tier)
        if expect_video:
            # The reviewed archive clip was recorded just after maintenance
            # started: the late-media window upgrades the card in place to it.
            await step(start + 1500, items)
        before = boundary.attempts
        if promote:
            # Official completion evidence — or the operator-reviewed reopening
            # authorization — posts Servers Live as its own message (no
            # Scheduled Maintenance End filler exists to promote in place).
            ctx = await step(end + 1260, items + ([completion] if completion is not None else []))
            record = ctx.state.maintenance_record("endfield")["versions"][ver_key]
            require(record["live"]["status"] == "posted", "ef-live-posted")
            if expect_video:
                require((record.get("launch_media") or {}).get("video") == video, "ef-launch-video")
                require(record["live"]["media_tier"] == 1 and record["live"]["media_url"] == video, "ef-live-media-tier1")
            else:
                require(not (record.get("launch_media") or {}).get("video"), "ef-no-video-in-fallback")
                require(record["live"]["media_url"] in lower and record["live"]["media_tier"] in (2, 3, 4),
                        "ef-live-lower-tier")
        else:
            # Reality for the historical launches: the publisher has deleted
            # every completion notice. The ladder ends at the silent
            # Maintenance Started card; nothing else is ever sent or fabricated.
            ctx = await step(end + 1260, items)
            record = ctx.state.maintenance_record("endfield")["versions"][ver_key]
            require(not record.get("live"), "ef-no-live-without-evidence")
            require(boundary.attempts == before, "ef-no-extra-cards")
        if phase2:
            # The operator-reviewed second launcher clip posts its own card
            # inside its own observation window (simulated clock): the
            # override-driven reviewed phase-two path, not a feed guess.
            require(bool(phase2_clock), "ef-phase2-clock")
            ctx = await step(phase2_clock, items)
            record = ctx.state.maintenance_record("endfield")["versions"][ver_key]
            require((record.get("phase2") or {}).get("status") == "posted", "ef-phase2-posted")
    require(boundary.attempts == len(script_endfield(version, video, lower, expect_video, promote,
                                                     phase2=phase2, correct_end=correct_end)),
            "ef-script-complete")


async def run_endfield(boundary, fetcher, version, post, completion, video, lower, expect_video, promote,
                       **kwargs):
    with stage(f"endfield-{version}-video={expect_video}-promote={promote}"):
        await _run_endfield(boundary, fetcher, version, post, completion, video, lower, expect_video, promote,
                            **kwargs)


class DeferredSourceFetcher(Fetcher):
    """Real-session fetcher holding two sources back until `release()`.

    The Peebify feed read returns nothing and the reviewed override video
    verifies false — every other read stays live, so the maintenance card is
    selected from the documented lower tier (program art + article cover) for
    real. After `release()` both sources answer live again: the feed change
    binds to the launch and the late-media window upgrades the card in place
    (program art → feed video, article cover → feed KV). Never released, this
    is exactly the "no edit for now on that, only" scenario on live sources.
    """

    def __init__(self, session):
        super().__init__(session)
        self.released = False

    def release(self):
        self.released = True

    async def get_json(self, url, **kwargs):
        if not self.released and getattr(nte_launcher, "NTE_FEED", "") and url == nte_launcher.NTE_FEED:
            return None
        return await super().get_json(url, **kwargs)

    async def verify_reviewed_nte_video(self, url):
        if not self.released:
            return False
        return await super().verify_reviewed_nte_video(url)


async def _run_nte(boundary, fetcher, post, video, images, expect_video, *, x=None, evidence=(),
                   program_art=None, kv=None, pre_change_fetcher=None, late_upgrade=False):
    games = load_games()
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": ROUTES["nte"]})
    extract = schedule.extract(games["nte"], post)
    require(extract is not None and extract.kind == "maintenance" and extract.version == NTE_VERSION, "nte-extract")
    start = int(extract.fields["maint_start_ts"])
    end = int(extract.fields["maint_end_ts"])
    require(0 < end - start <= 24 * 3600, "nte-window")
    with tempfile.TemporaryDirectory(prefix="nte-milestones-") as tmp:
        path = Path(tmp) / "state.json"

        # Simulated prior feed state: the wallpaper the launcher advertised before
        # the launch, seeded before any run reads the live feed. The run itself
        # then observes the real feed change, associates it with the one official
        # launch in the window, and the tier-1 candidate is verified against the
        # live CDN bytes at selection.
        state = State.load(path)
        record = state.maintenance_record("nte")
        require(maintenance._nte_background_observation(record, {"video": NTE_PRIOR_VIDEO,
                                                                "sha256": NTE_PRIOR_DIGEST}, start - 2 * 86400),
                "nte-prior-feed-seeded")
        state.save()

        async def step(clock, items=(), discover=False, feed_fetcher=None):
            ctx = Ctx(settings=settings, games=[games["nte"]], state=State.load(path),
                      fetcher=feed_fetcher or fetcher, webhook=boundary, x=x, code_sources=None, now=clock,
                      overrides=load_overrides(), versions={"nte": {}}, items={"nte": list(items)})
            if discover:
                if x is not None:
                    await runner.gather_nte_completion(ctx)
                else:
                    ctx.nte_completion_items = list(evidence)
            await maintenance.run(ctx)
            require(not ctx.errors and not ctx.warnings and not boundary.held,
                    f"nte-step-clean@{clock}:{(ctx.errors or ctx.warnings or ['held'])[0]}")
            ctx.state.save()
            return ctx

        # The launch observes the launcher feed — live, or held back by the
        # deferred session — and a fresh change binds to the one official
        # launch in the window; the fresh wallpaper becomes the tier-1
        # candidate.
        ctx = await step(start - 3600, [post], feed_fetcher=pre_change_fetcher)
        if pre_change_fetcher is None:
            require(ctx.state.maintenance_record("nte")["nte_background"]["owner"] == NTE_VERSION,
                    "nte-feed-owner")
        await step(start + 60, [post], feed_fetcher=pre_change_fetcher)
        # Official completion evidence posts Servers Live as its own message —
        # never a fabricated claim — and it must carry the same real media.
        if late_upgrade:
            # The held sources land after the card: the late-media window
            # upgrades the card in place (program art → feed video, article
            # cover → feed KV) — the only edit the ladder ever makes.
            if hasattr(pre_change_fetcher, "release"):
                pre_change_fetcher.release()
            await step(start + 2 * 3600, [post])
        ctx = await step(start + 12 * 3600, [post], discover=True,
                         feed_fetcher=None if late_upgrade else pre_change_fetcher)
        record = ctx.state.maintenance_record("nte")["versions"][NTE_VERSION]
        require(record["live"]["status"] == "posted", "nte-live-posted")
        if expect_video or late_upgrade:
            require((record.get("launch_media") or {}).get("video") == video, "nte-launch-video")
            require(record["live"]["media_tier"] == 1 and record["live"]["media_url"] == video, "nte-live-media-tier1")
        else:
            require(not (record.get("launch_media") or {}).get("video"), "nte-no-video-in-fallback")
            # The documented lower tier is the official program art as the
            # card's primary with the notice's article cover as its second
            # gallery; without a live pin the cover is the primary. (Claim -5's
            # trace: the live run has the pin, the offline fixtures did not.)
            lower_ok = (record["live"]["media_url"] == program_art if program_art
                        else record["live"]["media_url"] in images)
            require(lower_ok and record["live"]["media_tier"] == 4, "nte-live-lower-tier")
    require(boundary.attempts == len(script_nte(video, images, expect_video,
                                                program_art=program_art, kv=kv, late_upgrade=late_upgrade)),
            "nte-script-complete")


async def run_nte(boundary, fetcher, post, video, images, expect_video, *, x=None, evidence=(), **kwargs):
    with stage(f"nte-run-video={expect_video}"):
        await _run_nte(boundary, fetcher, post, video, images, expect_video, x=x, evidence=evidence, **kwargs)


class Phase2Boundary:
    """The NTE Phase 2 segment, scripted on the standalone-event machinery.

    Production observes the mid-patch maintenance notice, posts the standalone
    event card at the window start (unversioned, or already Phase 2 labelled
    when the association resolved before the post), and binds the numbered
    identity through one in-place edit; the publisher's own completion then
    promotes it to a "[NTE - 1.5] Phase 2: Servers Live" post. This boundary
    accepts exactly that shape in either variant, holds on anything else, and
    keeps every payload TEST-labelled, silent, and inside the scenario's media
    set."""

    def __init__(self, request, edit, media):
        self.request, self.edit_cb, self.media = request, edit, frozenset(media)
        self.card_done = self.labeled = self.live_done = self.held = False
        self.card_id = None
        self.card_media = None

    def _mark(self, payload):
        marked = mark_test(payload, NOTE)
        marked["allowed_mentions"] = {"parse": []}
        return marked, json.dumps(marked, ensure_ascii=False)

    def _held(self, why, flat=""):
        print(f"::error::milestones-phase2-unexpected why={why} head={flat[:140]}",
              file=sys.stderr, flush=True)
        self.held = True
        return SendResult(False, 0, ambiguous=True)

    async def send(self, route, payload, **_kwargs):
        if self.held or route != ROUTES["nte"]:
            return SendResult(False, 0, ambiguous=True) if self.held else self._held(f"route={route[-8:]}")
        marked, flat = self._mark(payload)
        urls = set(_media_urls(marked))
        if not self.card_done:
            hit = next((title for title in ("[NTE - 1.5] Phase 2: Maintenance Started",
                                            "[NTE] Maintenance Started") if title in flat), None)
            if hit is None or not urls <= self.media or validate_payload(marked) or NOTE not in flat:
                return self._held(f"card media={sorted(urls)[:3]}", flat)
            self.card_done = True
            self.card_media = urls
            if hit.startswith("[NTE - 1.5]"):
                self.labeled = True
        elif not self.live_done:
            if ("[NTE - 1.5] Phase 2: Servers Live" not in flat or not urls <= self.media
                    or urls != self.card_media or not urls
                    or validate_payload(marked) or NOTE not in flat):
                return self._held(f"live media={sorted(urls)[:3]}", flat)
            self.live_done = True
        else:
            return self._held("extra-send", flat)
        try:
            result = await self.request("nte", marked)
        except Exception:  # noqa: BLE001
            result = SendResult(False, 0, ambiguous=True)
        if (not result.ok or result.ambiguous or not isinstance(result.message_id, str)
                or not result.message_id.isdecimal()):
            self.held = True
            return SendResult(False, 0, ambiguous=True)
        if self.card_id is None:
            self.card_id = result.message_id
        return result

    async def edit(self, route, message_id, payload, **_kwargs):
        if self.held or route != ROUTES["nte"]:
            return SendResult(False, 0, ambiguous=True) if self.held else self._held(f"route={route[-8:]}")
        marked, flat = self._mark(payload)
        if (self.card_done and self.card_id is not None and not self.labeled
                and str(message_id) == self.card_id
                and "[NTE - 1.5] Phase 2: Maintenance Started" in flat
                and set(_media_urls(marked)) <= self.media
                and not validate_payload(marked) and NOTE in flat):
            self.labeled = True
            self.card_media = set(_media_urls(marked))
        else:
            return self._held("edit", flat)
        try:
            result = await self.edit_cb("nte", message_id, marked)
        except Exception:  # noqa: BLE001
            result = SendResult(False, 0, ambiguous=True)
        if not result.ok or result.ambiguous:
            self.held = True
        return result


def _nte_phase2_fixtures():
    """The offline two-window fixtures, in the publisher's documented shapes.

    Phase 2 is NTE's documented per-version cadence: the mid-patch window is
    announced days ahead by a standalone maintenance notice, and the completion
    post lands inside the window. The fixtures exist only for the offline
    rehearsal against the fake webhook; the live run resolves its notice from
    the live listing and stops before the completion until it is published."""
    notice = Item("nte", "nte", "265321",
                  "https://nte.perfectworld.com/en/article/news/gamebroad/20261130/265321.html",
                  "Server Maintenance Notice: December 2",
                  "NTE will undergo maintenance on December 2, from 06:00 to 11:00 (UTC+8).\n"
                  "[Maintenance & Compensation]\n● Duration: December 2, 2026, 06:00 – 11:00 (UTC+8)\n"
                  "● Compensation: Annulith x300\n"
                  '※ Elyms\'s "Android Dreams" Limited Board is available until December 2, 2026, 05:59 (UTC+8).\n'
                  "● New Limited S-Class Character: Exe\n"
                  "Available: December 2 (after update) – December 23, 05:59 (UTC+8)\n"
                  'Board Details: The "Offline Equations" Limited Board features the exclusive S-class '
                  "character Exe, along with A-class characters Haniel, Aurelia, and Skia.",
                  0, reference_ts=ts("2026-11-30T00:00:00"))
    completion = Item("x", "nte", NTE_COMPLETION_ID_2, f"https://x.com/NTE_GL/status/{NTE_COMPLETION_ID_2}",
                      "", "Server Maintenance Complete: Dec 2, 2026 🎉\nHey Appraiser,\n"
                          "Maintenance is complete and the servers are back online. "
                          "If you run into any issues, contact support.",
                      ts("2026-12-02T00:35:00"))
    return notice, completion


async def run_nte_two_windows(boundary_factory, fetcher, data, *, live=False):
    """The full two-window cycle on one state: the launch maintenance ladder
    (Phase 1 card, silent scheduled end, in-place Servers Live promotion on the
    publisher's own completion post) and, three weeks later, the mid-patch
    window delivered through the standalone nte_events machinery (the Phase 2
    card, the in-place numbered label, the Phase 2 Servers Live promotion), with
    the confirmed window mirrored into the version's schedule record so the
    schedule card carries both maintenance lines. NTE's documented per-version
    cadence, on the real sources."""
    games = load_games()
    settings = load_settings({"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte",
                              "DISCORD_WEBHOOK_MAINTENANCE_NTE": ROUTES["nte"]})
    game = games["nte"]
    if live:
        post, evidence, x = data["nte_post"], [], data["x"]
        phase2_notice = data["phase2_notice"]
        completion2 = data.get("phase2_completion")
    else:
        # The offline fixtures mirror the publisher's documented shapes; every
        # delivery in this pass lands on the fake webhook, never Discord.
        start = ts("2026-11-10T22:00:00")
        post = Item("nte", "nte", NTE_NOTICE_ID,
                    "https://nte.perfectworld.com/en/article/news/gamenews/20261109/264948.html",
                    "Version 1.5 [Once Upon a Glitched Call] Patch Notes",
                    "NTE will undergo maintenance.\n"
                    "Maintenance Period: Nov 11, 2026, 06:00 – 11:00 (UTC+8).\n"
                    '※ Elyms\'s "Android Dreams" Limited Board is available until December 2, 2026, 05:59 (UTC+8).\n'
                    "● New Limited S-Class Character: Elyms\n"
                    "Available: Nov 11 (after update) – Dec 2, 05:59 (UTC+8)\n"
                    'Board Details: The "Android Dreams" Limited Board features the S-class character Elyms, '
                    "along with A-class characters Mint, Edgar, and Adler.",
                    start - 2 * 86400)
        evidence = [Item("x", "nte", NTE_COMPLETION_ID, f"https://x.com/NTE_GL/status/{NTE_COMPLETION_ID}",
                         "", "Server Maintenance Complete: Nov 11, 2026 🎉\nHey Appraiser,\n"
                             "Maintenance is complete and the servers are back online. "
                             "If you run into any issues, contact support.",
                         start + 9660)]
        x = None
        phase2_notice, completion2 = _nte_phase2_fixtures()
        data_video, data_images = NTE_REVIEWED_VIDEO, set()
    if phase2_notice is None:
        require(live, "p2-fixture-required-offline")
        print("::notice title=Milestone media preflight::no standalone NTE mid-patch notice is "
              "listed yet; the two-window cycle delivers Phase 1 this run and the Phase 2 card "
              "when the publisher publishes the notice", flush=True)
        return
    extract = schedule.extract(game, post)
    require(extract is not None and extract.kind == "maintenance" and extract.version == NTE_VERSION,
            "p2-launch-extract")
    start = int(extract.fields["maint_start_ts"])
    end = int(extract.fields["maint_end_ts"])
    extract2 = schedule.extract(game, phase2_notice)
    require(extract2 is not None and extract2.kind == "maintenance" and not extract2.version,
            "p2-notice-extract")
    p2_start = int(extract2.fields["maint_start_ts"])
    p2_end = int(extract2.fields["maint_end_ts"])
    require(p2_start > end and 0 < p2_end - p2_start <= 24 * 3600, "p2-window-order")
    with stage("nte-two-windows"):
        video = data_video if not live else data["video_nte"]
        images = set(data_images if not live else data["nte_images"])
        # Even the fixture-clock preview uses the real fetcher. Carry its
        # verified feed pair into the boundary: production now correctly pairs
        # the video with this KV instead of the old notice cover (#226).
        program_art = data.get("program_art_nte")
        kv = data.get("kv_nte")
        expect_video = bool(data.get("video_nte_live")) if live else True
        media_pool = {u for u in (video, kv, program_art, *images) if u}
        boundary = boundary_factory(script_nte(video, images, expect_video,
                                               program_art=program_art, kv=kv))
        with tempfile.TemporaryDirectory(prefix="nte-two-windows-") as tmp:
            path = Path(tmp) / "state.json"
            state = State.load(path)
            record = state.maintenance_record("nte")
            require(maintenance._nte_background_observation(record, {"video": NTE_PRIOR_VIDEO,
                                                                    "sha256": NTE_PRIOR_DIGEST},
                                                           start - 2 * 86400),
                    "p2-prior-feed-seeded")
            state.save()

            async def step(clock, items=(), discover=False, webhook=None, completions=None):
                ctx = Ctx(settings=settings, games=[game], state=State.load(path),
                          fetcher=fetcher, webhook=webhook or boundary, x=x, code_sources=None,
                          now=clock, overrides=load_overrides(), versions={"nte": {}},
                          items={"nte": list(items)})
                if discover:
                    if completions is not None:
                        ctx.nte_completion_items = list(completions)
                    elif x is not None:
                        await runner.gather_nte_completion(ctx)
                    else:
                        ctx.nte_completion_items = list(evidence)
                await maintenance.run(ctx)
                require(not ctx.errors and not ctx.warnings and not (webhook or boundary).held,
                        f"p2-step-clean@{clock}:{(ctx.errors or ctx.warnings or ['held'])[0]}")
                ctx.state.save()
                return ctx

            # Phase 1: the launch ladder, exactly as the single-window scenario.
            # The run observes the real feed change and associates it with the
            # launch; the fresh wallpaper is the tier-1 media candidate.
            ctx = await step(start - 3600, [post])
            if expect_video:
                require(ctx.state.maintenance_record("nte")["nte_background"]["owner"] == NTE_VERSION,
                        "p2-feed-owner")
            await step(start + 60, [post])          # Phase 1 card
            ctx = await step(start + 12 * 3600, [post], discover=True)
            record = ctx.state.maintenance_record("nte")["versions"][NTE_VERSION]
            require(record["live"]["status"] == "posted", "p2-phase1-live")
            if expect_video:
                require((record.get("launch_media") or {}).get("video") == video, "p2-phase1-video")
                require(record["live"]["media_tier"] == 1 and record["live"]["media_url"] == video,
                        "p2-phase1-tier1")
            else:
                # The launcher feed really did not change inside the window: the
                # card carries the documented lower tier for real.
                require(not (record.get("launch_media") or {}).get("video"), "p2-phase1-no-video")
                require(record["live"]["media_url"] in media_pool and record["live"]["media_tier"] in (2, 4),
                        "p2-phase1-lower-tier")

            # Phase 2: the mid-patch window through the standalone machinery.
            # The version's schedule record exists (the launch was delivered to
            # the schedule channel earlier), so the confirmed window mirrors
            # into it and the schedule card carries both maintenance lines.
            state = State.load(path)
            state.data.setdefault("schedule", {}).setdefault("nte", {})[NTE_VERSION] = {"data": {}, "prov": {}}
            state.save()
            phase2 = Phase2Boundary(boundary.request, boundary.edit_cb,
                                    media_pool | set(phase2_notice.images or []))
            await step(p2_start - 600, [post, phase2_notice], webhook=phase2)   # observed, not posted
            await step(p2_start + 60, [post, phase2_notice], webhook=phase2)    # card
            await step(p2_start + 120, [post, phase2_notice], webhook=phase2)   # in-place label if pending
            require(phase2.card_done and phase2.labeled and not phase2.live_done,
                    "p2-card-delivered")
            record = State.load(path).maintenance_record("nte")
            event = next((e for e in (record.get("nte_events") or {}).values()
                          if isinstance(e, dict) and e.get("start_ts") == p2_start), None)
            require(event is not None and event.get("status") == "posted", "p2-event-posted")
            require(event.get("event_phase") == 2, "p2-event-phase")
            mirrored = State.load(path).data["schedule"]["nte"][NTE_VERSION]["data"]
            require(mirrored.get("maint_phase2_start_ts") == p2_start
                    and mirrored.get("maint_phase2_end_ts") == p2_end, "p2-window-mirrored")
            block = cards.maintenance_block(game, mirrored)
            require("Maintenance Phase 1:" in block and "Maintenance Phase 2:" in block, "p2-block-lines")
            if completion2 is not None:
                ctx = await step(completion2.published_ts + 60, [post, phase2_notice], discover=True,
                                 webhook=phase2, completions=[completion2])  # Phase 2 Servers Live
                require(phase2.live_done, "p2-live-promoted")
                record = State.load(path).maintenance_record("nte")
                event = next((e for e in (record.get("nte_events") or {}).values()
                              if isinstance(e, dict) and e.get("start_ts") == p2_start), None)
                require(event.get("live_status") == "posted", "p2-live-posted")
                expected = {u for u in (event.get("milestone_media_url"), event.get("additional_media_url")) if u}
                actual = {u for u in (event.get("live_media_url"), event.get("live_additional_media_url")) if u}
                require(actual == expected and bool(actual), "p2-live-media-pair-retained")
            else:
                print("::notice title=Milestone media preflight::the publisher's Phase 2 completion "
                      "detail is unavailable or unverified this run; no live Phase 2 Servers Live "
                      "claim is made (the offline fixture is not publisher evidence)", flush=True)
    print("::notice title=Milestone media preflight::NTE two-window cycle complete — Phase 1 ladder "
          "and the Phase 2 standalone machinery (card, numbered label, mirrored window) verified",
          flush=True)


async def run_nte_feature4(boundary_factory, fetcher, data):
    """The two feature-4 scenarios on their own state, both on the real sources.

    "No edit for now on that, only": the launcher feed has not changed and the
    reviewed override clip is unreachable at the card, so the Phase 1 card
    carries the documented lower tier for real — the official program art with
    the notice's article cover as its second gallery — and nothing is ever
    edited in place. The second scenario releases the same two sources after
    the card: the feed change binds to the launch and the late-media window
    upgrades the card in place (program art → feed video, article cover → feed
    KV), the only edit the milestone ladder ever makes.
    """
    post = data["nte_post"]
    video, images = data["video_nte"], set(data["nte_images"])
    program_art, kv = data.get("program_art_nte"), data.get("kv_nte")
    with stage("nte-feature4-no-feed-change"):
        boundary = boundary_factory(script_nte(video, images, False, program_art=program_art, kv=kv))
        deferred = DeferredSourceFetcher(fetcher.session)
        await _run_nte(boundary, fetcher, post, video, images, False,
                       program_art=program_art, kv=kv, pre_change_fetcher=deferred,
                       x=data["x"])
    with stage("nte-feature4-late-feed-change"):
        boundary = boundary_factory(script_nte(video, images, False, program_art=program_art, kv=kv,
                                               late_upgrade=True))
        deferred = DeferredSourceFetcher(fetcher.session)
        await _run_nte(boundary, fetcher, post, video, images, False,
                       program_art=program_art, kv=kv, pre_change_fetcher=deferred,
                       late_upgrade=True, x=data["x"])
    print("::notice title=Milestone media preflight::NTE feature-4 scenarios complete — the "
          "no-feed-change fallback card and the in-place late upgrade verified", flush=True)


async def sources(session, *, preview=False):
    fetcher = Fetcher(session)
    games = load_games()
    overrides = load_overrides()
    if preview:
        # The preview posts nothing: the schedule fan-out routes stay
        # placeholder and are bound for real only on the live run.
        routes = dict(SCHEDULE_ROUTES)
        print("::notice title=Milestone media preflight::preview mode — schedule fan-out "
              "routes are placeholders; the live run binds and verifies them", flush=True)
    else:
        with stage("schedule-routes"):
            # The program card is a schedule feature: verify the #schedule
            # primary and both game mirrors, and bind them for every program
            # phase below.
            routes = await verify_schedule_routes(session)
    with stage("publishers-snapshot"):
        end_rows, nte_rows = await asyncio.gather(endfield.snapshot(fetcher, games["endfield"]),
                                                  nte_candidate.snapshot(fetcher))
        require(isinstance(end_rows, list) and isinstance(nte_rows, list), "snapshot-rows-list")
    ends = {r["id"]: r for r in end_rows}
    ntes = {r["id"]: r for r in nte_rows}
    with stage("notice-rows"):
        require(END_NOTICE_ID in ends and NTE_NOTICE_ID in ntes, "notice-ids-in-listing")
        completion_row = next((r for r in end_rows if END_NAME in str(r.get("title") or "")
                               and "Version Update Completion Notice" in str(r.get("title") or "")), None)
        # The feature-4 matrix covers the three launches the reviewed registry
        # names — the current launch (1.7) and the two newest historical ones
        # (1.6, 1.5), each resolved BY NAME from the live listing through
        # reviewed_display_versions (the name is the patch's identity; nothing
        # is hardcoded per run). The publisher has hard-deleted every
        # historical Version Update Completion Notice — verified 2026-11-27
        # across the live listing, the launcher bulletin archive and the web
        # archives — so the historical ladders end at their silent Maintenance
        # Started card (the reality-honest shape) and never fabricate a
        # completion claim.
        ef_names = {}
        for nm, ver in (games["endfield"].reviewed_display_versions or {}).items():
            ef_names.setdefault(str(ver), nm)
        legacy_launches = []
        for ver in ("1.6", "1.5"):
            name = ef_names.get(ver, "")
            pre = next((r for r in end_rows
                        if str(r.get("title") or "") == f"[{name}] Version Pre-Download & Update Notice"), None) if name else None
            notes = next((r for r in end_rows
                          if str(r.get("title") or "") == f"[{name}] Version Update Notes"), None) if name else None
            require(pre is not None and notes is not None, f"legacy-name-rows-{ver}")
            legacy_launches.append({"version": ver, "name": name, "pre": pre, "notes": notes})
        with stage("articles"):
            notes_row = ends.get(END_NOTES_ID)
            require(notes_row is not None, "ef-notes-row-in-listing")
            fetches = {
                "end": endfield.news_article(fetcher, games["endfield"], ends[END_NOTICE_ID]),
                "notes": endfield.news_article(fetcher, games["endfield"], notes_row),
                "nte": nte_candidate.news_article(fetcher, games["nte"], ntes[NTE_NOTICE_ID]),
            }
            if completion_row is not None:
                fetches["end_completion"] = endfield.news_article(fetcher, games["endfield"], completion_row)
            for i, launch in enumerate(legacy_launches):
                fetches[f"legacy_pre_{i}"] = endfield.news_article(fetcher, games["endfield"], launch["pre"])
                fetches[f"legacy_notes_{i}"] = endfield.news_article(fetcher, games["endfield"], launch["notes"])
            keys = list(fetches)
            results = await asyncio.gather(*(fetches[k] for k in keys))
            raw = dict(zip(keys, results, strict=True))
        end_post = new_schedule._normalize(raw["end"])
        nte_post = new_schedule._normalize(
            raw["nte"],
            int(datetime.fromisoformat(str(ntes[NTE_NOTICE_ID]["date"])).replace(tzinfo=timezone.utc).timestamp()))
        notes_post = new_schedule._normalize(raw["notes"])
        completion = new_schedule._normalize(raw["end_completion"]) if completion_row is not None else None
        for i, launch in enumerate(legacy_launches):
            launch["pre_post"] = new_schedule._normalize(raw[f"legacy_pre_{i}"])
            launch["notes_post"] = new_schedule._normalize(raw[f"legacy_notes_{i}"])
        require(end_post is not None and nte_post is not None and notes_post is not None,
                "normalized-posts")
        if completion_row is not None:
            require(completion is not None, "normalized-completion")
        for i, launch in enumerate(legacy_launches):
            require(launch["pre_post"] is not None and launch["notes_post"] is not None,
                    f"normalized-legacy-posts-{i}")
        # Each historical launch's mid-version Chartered notices, resolved from
        # the version's own Update Notes sections (the numbered "1. [Name]
        # Chartered Headhunting" lines) to the live listing rows by exact
        # title. The gold-standard card's Second Chartered row comes from the
        # date-anchored mid-version notice itself, never from a guess.
        chartered_fetches = {}
        for i, launch in enumerate(legacy_launches):
            names = []
            for match in schedule._ENDFIELD_SECTION.finditer(launch["notes_post"].text or ""):
                banner_name, family = match.group(1).strip(), match.group(2).lower()
                if family.startswith("chartered") and banner_name not in names:
                    names.append(banner_name)
            require(bool(names), f"legacy-chartered-names-{i}")
            if launch["version"] == "1.6":
                # 1.6 really ran two Chartered banners (Rejuvenation at launch,
                # The Hearth Fire Beckons the Starry Flow mid-version — the
                # date-anchored second phase); 1.5's second banner is a
                # RE-Factor issue, so its card honestly carries one Chartered
                # row. The row count must match the publisher's own sections.
                require(len(names) == 2, "legacy-1.6-two-chartered")
            launch["chartered"] = []
            for banner_name in names[:2]:
                row = next((r for r in end_rows
                            if str(r.get("title") or "").strip() == f"[{banner_name}] Chartered Headhunting"), None)
                require(row is not None, f"legacy-chartered-row-{i}")
                launch["chartered"].append(row)
                chartered_fetches[f"legacy_chartered_{i}_{len(launch['chartered']) - 1}"] = \
                    endfield.news_article(fetcher, games["endfield"], row)
        if chartered_fetches:
            ckeys = list(chartered_fetches)
            cresults = await asyncio.gather(*(chartered_fetches[k] for k in ckeys))
            craw = dict(zip(ckeys, cresults, strict=True))
            for key, article in craw.items():
                index = int(key.rsplit("_", 1)[1])
                launch_index = int(key.split("_")[2])
                launch = legacy_launches[launch_index]
                launch[f"chartered_post_{index}"] = new_schedule._normalize(article)
                require(launch[f"chartered_post_{index}"] is not None,
                        f"normalized-legacy-chartered-{launch_index}-{index}")

    with stage("planner-plans"):
        probe = maintenance.resolve_version_plans(games["endfield"], {}, [end_post, notes_post], {},
                                                  load_overrides().get("endfield") or {},
                                                  end_post.published_ts + 6 * 86400)
        plan = next((p for p in probe.values() if p.get("maint_start_ts")), None)
        require(plan is not None and plan.get("maint_provenance") == "official", "ef-plan-official")
        start_end = int(plan["maint_start_ts"])
        require(int(plan.get("maint_end_ts") or 0) == start_end + 21600, "ef-window-6h")
        # Servers Live evidence for the current launch: the publisher's own
        # completion notice when one exists, otherwise the operator-reviewed
        # reopening authorization in the catalog (the publisher hard-deleted
        # the notice family — verified 2026-11-27).
        if completion is None:
            require(plan.get("live_provenance") == "override"
                    and plan.get("live_source") == "reviewed operator authorization"
                    and int(plan.get("live_ts") or 0) == start_end + 21600, "ef-override-live-plan")
        end_clock = start_end + 21600 + 1260        # Endfield promotion clock
        extract = schedule.extract(games["nte"], nte_post)
        require(extract is not None and extract.kind == "maintenance" and extract.version == NTE_VERSION
                and 0 < int(extract.fields["maint_end_ts"]) - int(extract.fields["maint_start_ts"]) <= 24 * 3600,
                "nte-extract")
        start_nte = int(extract.fields["maint_start_ts"])
        nte_clock = start_nte + 12 * 3600           # NTE promotion clock
        for i, launch in enumerate(legacy_launches):
            probe_l = maintenance.resolve_version_plans(games["endfield"], {},
                                                        [launch["pre_post"], launch["notes_post"]], {},
                                                        load_overrides().get("endfield") or {}, end_clock)
            key_l = next((k for k, p in probe_l.items()
                          if k.startswith("name:") and p.get("maint_start_ts")), None)
            plan_l = probe_l.get(key_l) if key_l else None
            require(plan_l is not None and plan_l.get("maint_provenance") == "official",
                    f"legacy-plan-official-{i}")
            legacy_start = int(plan_l["maint_start_ts"])
            launch["start"] = legacy_start
            require(int(plan_l.get("maint_end_ts") or 0) == legacy_start + 21600, f"legacy-window-6h-{i}")
            # The publisher deleted every historical completion notice: the
            # historical plans carry NO live evidence, and the ladder must not
            # fabricate a Servers Live claim from a clock.
            require(not plan_l.get("live_ts"), f"legacy-no-fabricated-live-{i}")

    # Real media, verified against the live CDNs at the simulated promotion clocks.
    video_end = str(((overrides.get("endfield") or {}).get("_reviewed_launch_media") or {})
                    .get(END_NAME, {}).get("launch_video") or "")
    for launch in legacy_launches:
        launch["video"] = str(((overrides.get("endfield") or {}).get("_reviewed_launch_media") or {})
                              .get(launch["name"], {}).get("launch_video") or "")
    # 1.6's operator-reviewed mid-version clip — the launcher KV swap the
    # archive recorded on Nov 5 — posts its own Phase 2: Dynamic Background
    # card; 1.5 has no second launcher clip in its window and its card is
    # honestly absent (the gold-standard scenario's "no Phase 2" case).
    ef_media = (overrides.get("endfield") or {}).get("_reviewed_launch_media") or {}
    with stage("video-verify"):
        require(video_end.startswith("https://"), "reviewed-video-url")
        video_end_live = await _verify_launch_video(fetcher, video_end, end_clock)
        for launch in legacy_launches:
            launch["video_live"] = bool(launch["video"]) and await _verify_launch_video(
                fetcher, launch["video"], end_clock)
        require(video_end_live or any(lg["video_live"] for lg in legacy_launches), "any-reviewed-video-live")
        for launch in legacy_launches:
            launch["phase2_media"], launch["phase2_clock"] = "", 0
            if launch["version"] != "1.6":
                continue
            p2_record = (ef_media.get(launch["name"], {}) or {}).get("phase2_media") or {}
            p2_video = str(p2_record.get("video") or "")
            require(p2_video.startswith("https://"), "legacy-1.6-phase2-video")
            require(await _verify_launch_video(fetcher, p2_video, end_clock), "legacy-1.6-phase2-live")
            launch["phase2_media"] = p2_video
            try:
                launch["phase2_clock"] = int(datetime.fromisoformat(
                    str(p2_record.get("observed_at")).replace("Z", "+00:00")).timestamp())
            except (ValueError, TypeError):
                launch["phase2_clock"] = 0
            require(launch["start"] < launch["phase2_clock"] <= launch["start"] + 45 * 86400,
                    "legacy-1.6-phase2-clock")

    with stage("archive-provenance"):
        archive = await fetcher.get_json(ARCHIVE_URL, source="endfield-launcher-archive",
                                         headers={"User-Agent": BROWSER_UA,
                                                  "Referer": "https://github.com/daydreamer-json"},
                                         retries=0, timeout=15, allow_redirects=False)
        require(isinstance(archive, list) and len(archive) >= 10, "ef-archive-history")
        window_open, window_close = start_end - 21 * 86400, start_end + 3 * 86400
        require(_archive_phase_provenance(archive, video_end, window_open, window_close),
                "ef-archive-phase1-provenance")
        for i, launch in enumerate(legacy_launches):
            if launch["video"]:
                require(_archive_phase_provenance(archive, launch["video"],
                                                  launch["start"] - 21 * 86400, launch["start"] + 3 * 86400),
                        f"ef-archive-phase1-provenance-legacy-{i}")

    with stage("special-programs"):
        x_programs = XClient(fetcher, load_settings({}))
        programs = {}
        for key, (handle, tweet_id) in PROGRAM_IDS.items():
            # No account: resolve the pinned announcement id deterministically
            # (fxtwitter by id). A nitter timeline answer for a weeks-old tweet
            # is not stable enough to rehearse against, and a degraded answer
            # held the whole delivery on 2026-12-03.
            tweet = await x_programs.tweet(tweet_id)
            require(isinstance(tweet, dict) and str(tweet.get("author") or "").lower() == handle.lower()
                    and type(tweet.get("ts")) is int and bool(tweet.get("text")), f"{key}-program-tweet")
            # The tweet is already a complete X item: _normalize rebuilds text
            # from news article_blocks and would drop tweet text entirely.
            program_post = Item(
                "x", key, tweet_id, f"https://x.com/{handle}/status/{tweet_id}", "",
                tweet["text"], tweet["ts"], images=tweet.get("photos") or [],
                links=tweet.get("links") or [])
            require(program_post.text == tweet["text"]
                    and program_post.published_ts == tweet["ts"], f"{key}-program-post")
            extract = schedule.extract(games[key], program_post)
            require(extract is not None and extract.kind == "program"
                    and type(extract.fields.get("program_ts")) is int, f"{key}-program-extract")
            version_name = str(extract.fields.get("version_name") or "").strip()
            if key == "nte":
                # The Endfield tweet names no version ("New Version & 2.0 Reveal
                # Special Program"): the numbered identity binds when the
                # publisher's notices merge, and the pre-merge card honestly
                # reads "Version Upcoming Special Program".
                require(bool(version_name), f"{key}-program-version-name")
            programs[key] = {"post": program_post, "air": int(extract.fields["program_ts"]),
                             "version_name": version_name}

    with stage("program-history"):
        # The historical Special Programs are real tweets fetched live; each is
        # bound to its numbered version through its own update notice resolved
        # from the live listing by title (the publisher's name carries the
        # version through reviewed_display_versions). A version whose notices
        # are no longer listed still delivers its program card; the merge edit
        # is proven on the versions the listing still carries.
        history_programs = {}
        name_by_version = {}
        for nm, ver in (games["endfield"].reviewed_display_versions or {}).items():
            name_by_version.setdefault(str(ver), nm)
        for version, (handle, tid) in PROGRAM_HISTORY.items():
            # Deterministic by-id resolution, same rationale as the pinned
            # current programs above: the author require below still proves
            # the answer belongs to the publisher's account.
            tweet = await x_programs.tweet(tid)
            require(isinstance(tweet, dict) and str(tweet.get("author") or "").lower() == handle.lower()
                    and type(tweet.get("ts")) is int and bool(tweet.get("text")), f"ef-{version}-program-tweet")
            program_post = Item("x", "endfield", tid, f"https://x.com/{handle}/status/{tid}", "",
                                tweet["text"], tweet["ts"], images=tweet.get("photos") or [],
                                links=tweet.get("links") or [])
            extract = schedule.extract(games["endfield"], program_post)
            require(extract is not None and extract.kind == "program"
                    and type(extract.fields.get("program_ts")) is int, f"ef-{version}-program-extract")
            name = name_by_version.get(version, "")
            # The cached id must announce THIS version: a tweet that names another
            # launch (the reviewed mapping knows every historical name) is a wrong
            # id and would deliver that other version's card under this number.
            # The identity layer, not extract(), names a program tweet at run time,
            # so read the name exactly as assign_endfield_identities does — the
            # bracketed pattern, then the quoted fallback for an official X
            # announcement ("Sanctuary of Ink" Special Program).
            match = schedule._ENDFIELD_NAME.search((program_post.full or "")[:800])
            if not match:
                match = schedule._ENDFIELD_QUOTED_PROGRAM.search((program_post.full or "")[:800])
            tweet_name = match.group(1).strip() if match else ""
            require(not tweet_name or tweet_name == name, f"ef-{version}-program-name")
            notices = []
            # The historical program merges the SAME real notices the milestone
            # ladder uses: pre-download, update notes (banners, debuts, event
            # rewards) and the launch's own Chartered notices (the date-anchored
            # second phase included). No completion notice exists any more.
            launch = next((lg for lg in legacy_launches if lg["version"] == version), None)
            if launch is not None:
                for notice in (launch["pre_post"], launch["notes_post"],
                               launch.get("chartered_post_0"), launch.get("chartered_post_1")):
                    if notice is not None:
                        notices.append(notice)
            require(bool(notices), f"ef-{version}-notice-post")
            # The card's announcement post is the program TWEET itself — never a
            # notice from the merge list (claim -5 held on 2026-12-04 when the
            # notices loop's variable shadowed the tweet item: the live listing
            # carries no second Chartered notice, so the card's post became None).
            history_programs[version] = {"post": program_post, "air": int(extract.fields["program_ts"]),
                                         "version_name": name if tweet_name else "",
                                         "notices": notices}

    with stage("nte-phase2-notice"):
        # The mid-patch maintenance notice for the two-window cycle, resolved
        # from the live listing: a standalone maintenance window (no version
        # number) whose board anchors it to the launch. NTE publishes it days
        # before the window; until then the live run stops after Phase 1 and
        # the offline cycle proves the machinery on the documented shapes.
        phase2_notice = None
        candidates = [r for r in nte_rows if str(r.get("id") or "") != NTE_NOTICE_ID
                      and "aintenance" in str(r.get("title") or "")]
        for row in candidates[:6]:
            art = await nte_candidate.news_article(fetcher, games["nte"], row)
            # The listing supplies a calendar day; carry it into the item as the
            # reference date exactly like the launch notice. Without it the
            # normalized notice has no date identity: the standalone-event
            # observer requires 0 < (published_ts or reference_ts) <= now and
            # brackets the window by that day, so a dateless notice passes the
            # extract checks but never creates the event and never posts.
            try:
                ref = int(datetime.fromisoformat(str(row.get("date") or "")).replace(tzinfo=timezone.utc).timestamp())
            except ValueError:
                continue
            if ref <= 0:
                continue
            normalized = new_schedule._normalize(art, ref)
            if normalized is None:
                continue
            extract = schedule.extract(games["nte"], normalized)
            if extract is not None and extract.kind == "maintenance" and not extract.version:
                phase2_notice = normalized
                break

    with stage("banner"):
        banner = ""
        try:
            art = await launcher.gryphline_version_art(fetcher, end_clock)
            candidate = (art or {}).get(END_NAME) or {}
            if (isinstance(candidate, dict) and candidate.get("artwork")
                    and await _verify_launch_artwork(fetcher, str(candidate["artwork"]), end_clock)):
                banner = str(candidate["artwork"])
        except Exception:  # noqa: BLE001 — the optional banner read must not stop the rehearsal
            banner = ""

    with stage("notice-images"):
        end_images = {u for u in (end_post.images or []) if isinstance(u, str) and u.startswith("https://")
                      and await _verify_launch_artwork(fetcher, u, end_clock)}
        end_images |= {u for u in (notes_post.images or []) if isinstance(u, str)
                       and u.startswith("https://")
                       and await _verify_launch_artwork(fetcher, u, end_clock)}
        for launch in legacy_launches:
            imgs = {u for u in (launch["pre_post"].images or [])
                    if isinstance(u, str) and u.startswith("https://")
                    and await _verify_launch_artwork(fetcher, u, end_clock)}
            imgs |= {u for u in (launch["notes_post"].images or [])
                     if isinstance(u, str) and u.startswith("https://")
                     and await _verify_launch_artwork(fetcher, u, end_clock)}
            for j in (0, 1):
                cp = launch.get(f"chartered_post_{j}")
                if cp is not None:
                    imgs |= {u for u in (cp.images or [])
                             if isinstance(u, str) and u.startswith("https://")
                             and await _verify_launch_artwork(fetcher, u, end_clock)}
            launch["images"] = imgs
        nte_images = {u for u in (nte_post.images or []) if isinstance(u, str) and u.startswith("https://")
                      and await _verify_launch_artwork(fetcher, u, nte_clock)}
        require((end_images or banner) and nte_images, "notice-images-verify")
        for i, launch in enumerate(legacy_launches):
            require(launch["images"], f"legacy-images-verify-{i}")
    lower_end = end_images | ({banner} if banner else set())

    with stage("nte-feed"):
        feed = await nte_launcher.background(fetcher)
        require(isinstance(feed, dict) and nte_launcher.valid_video(feed.get("video"), feed.get("sha256")),
                "nte-feed-live")
        # The operator-reviewed 1.5 video takes precedence in the ladder (the
        # feed path only supplies media when no reviewed override exists); the
        # selected URL is verified against the live CDN bytes at this clock.
        video_nte = str(((overrides.get("nte") or {}).get(NTE_VERSION, {}) or {}).get("launch_video")
                        or feed["video"])
        video_nte_live = await _verify_launch_video(fetcher, video_nte, nte_clock)
        require(video_nte_live, "nte-video-bytes")
        # The feed's own static KV — the video's poster pair — feeds the
        # milestone card's second gallery (verified like every other read).
        # The peebify artwork branch verifies the still's bytes against the
        # feed's sha256, so the pair must be carried into the verification
        # (claim -4 held here on 2026-12-04 when the sha was dropped: the
        # branch rejects a sha-less call even on perfectly healthy live media).
        kv_nte = ""
        if (nte_launcher.valid_image(feed.get("image"), feed.get("image_sha256"))
                and await _verify_launch_artwork(fetcher, str(feed["image"]), nte_clock,
                                                 expected_sha256=str(feed.get("image_sha256") or ""))):
            kv_nte = str(feed["image"])
        require(bool(kv_nte), "nte-feed-kv-live")
        # The official program-art pin: the fallback card's primary when the
        # launcher feed carries nothing for this launch (verified live).
        pins = maintenance._program_pins()
        program_art_nte = str(((pins.get("nte") or {}).get(NTE_VERSION) or {}).get("image") or "")
        require(program_art_nte.startswith("https://"), "nte-program-art-pin")
        require(await _verify_launch_artwork(fetcher, program_art_nte, nte_clock), "nte-program-art-live")

    with stage("completion-detail"):
        x = XClient(fetcher, load_settings({}))
        promotion_clock = nte_clock
        x._timelines["NTE_GL"] = [{"id": NTE_COMPLETION_ID, "ts": start_nte + 2 * 3600 + 1800,
                                   "text": "maintenance"}]
        evidence_items = await x.official_code_items(
            games["nte"], lambda text: bool(re.search(r"\bmaintenance\b", text, re.I)),
            promotion_clock - 72 * 3600)
        require(len(evidence_items) == 1, "x-completion-detail")
        expected_day = datetime.fromtimestamp(start_nte + 8 * 3600, timezone.utc).date().isoformat()
        identity = nte_maintenance.completion_identity(evidence_items[0], promotion_clock)
        require(identity is not None and identity[0] == expected_day and identity[2] == "complete",
                "nte-completion-identity")
        phase2_completion = None
        if phase2_notice is not None:
            window = schedule.extract_maintenance(phase2_notice)
            p2_start = window.get("maint_start_ts")
            if type(p2_start) is int:
                checked = await x.official_post(games["nte"], "NTE_GL", NTE_COMPLETION_ID_2, p2_start)
                if checked is not None:
                    observed = checked.published_ts
                    identity2 = nte_maintenance.completion_identity(checked, observed + 60)
                    require(identity2 is not None and identity2[0] == nte_maintenance._key(p2_start)
                            and identity2[2] == "complete"
                            and p2_start + maintenance.LIVE_MIN_DOWNTIME_S <= observed
                            <= p2_start + maintenance.LIVE_WINDOW_S, "nte-phase2-completion-identity")
                    phase2_completion = checked


    latest_notice_ef = max(int(end_post.published_ts or 0), int(notes_post.published_ts or 0)) + 3600
    # NTE displays only a calendar day: the normalized notice keeps that day in
    # reference_ts, exactly as the combined-schedule clock fallback reads it.
    latest_notice_nte = int(nte_post.published_ts or nte_post.reference_ts or 0) + 3600
    print("::notice title=Milestone media preflight::Endfield launch + update-notes notices, "
          "reviewed videos with archive phase provenance, banner, notice images, live NTE feed "
          "with its KV pair and the official program-art pin, the official NTE completion detail "
          "and both Special Program tweets verified",
          flush=True)
    return {
        "end_post": end_post, "notes_post": notes_post, "programs": programs,
        "latest_notice_ef": latest_notice_ef, "latest_notice_nte": latest_notice_nte,
        "completion": completion, "legacy_launches": legacy_launches,
        "video_end": video_end, "video_end_live": video_end_live,
        "lower_end": lower_end, "nte_post": nte_post,
        "video_nte": video_nte, "video_nte_live": video_nte_live, "nte_images": nte_images,
        "program_art_nte": program_art_nte, "kv_nte": kv_nte,
        "evidence_items": evidence_items, "x": x,
        "routes": routes, "history_programs": history_programs, "phase2_notice": phase2_notice,
        "phase2_completion": phase2_completion,
    }


def _tolerance(game, version, lower):
    """One documented late-media heal edit may swap or drop a posted milestone
    card's media when the machinery re-verifies that source unreachable; it must
    keep the same heading and never introduce media outside the verified set."""
    return {(game, version): {"card": "Maintenance Started", "allowed": frozenset(lower)}}


async def _exercise_all(data, boundary_factory, program_factory, fetcher_a, fetcher_b, live=False):
    end_post = data["end_post"]
    # The approved program phases on the schedule fan-out, oldest first: the
    # historical specials (1.5, 1.6) deliver their cards from the real tweets,
    # then the current 1.7 and NTE 1.5. Each is updated in place when the
    # version's notices land, with the publisher's debut-operator line reaching
    # the Endfield card.
    for version in sorted(data["history_programs"]):
        program = data["history_programs"][version]
        if program is None:
            continue
        if not program["notices"]:
            # Without its notices the card can never bind its numbered identity;
            # deliver nothing rather than an unbindable half-phase.
            print(f"::notice title=Milestone media preflight::no update notices listed for the "
                  f"Endfield {version} special program; its merged phase is skipped this run",
                  flush=True)
            continue
        latest = max((int(n.published_ts or 0) for n in program["notices"]), default=0) + 3600
        if program["notices"]:
            latest = max(latest, program["air"] + 3600)
        await run_program_phase(program_factory, "endfield", version, program,
                                program["notices"], latest,
                                lambda marked, flat, _v=version: "Maintenance" in flat and (_v != "1.5" or (
                                    "✦ Chartered Headhunting: Typhoeus" in flat and "Second Chartered" not in flat
                                    and "5★ Purrchena (Event Reward)" in flat)))
    await run_program_phase(program_factory, "endfield", END_VERSION, data["programs"]["endfield"],
                            [end_post, data["notes_post"]], data["latest_notice_ef"],
                            lambda marked, flat: "Kay" in flat and "Mimino" in flat and "Maintenance" in flat)
    later = data.get("phase2_notice")
    later_clock, later_check = None, None
    if later is not None:
        boards = schedule._nte_midversion_board(later)
        require(len(boards) == 1, "nte-later-board-evidence")
        fields = boards[0].fields
        expected_names = [*fields["banner_five"], *fields["banner_four"]]
        p2_start, p2_end = fields["nte_transition_start"], fields["nte_transition_end"]
        later_clock = max(int(later.published_ts or later.reference_ts) + 3600,
                          data["latest_notice_nte"] + 120)
        def later_check(_marked, flat):
            return (all(name in flat for name in expected_names)
                    and f"<t:{p2_start}:" in flat and f"<t:{p2_end}:" in flat)
    await run_program_phase(program_factory, "nte", NTE_VERSION, data["programs"]["nte"],
                            [data["nte_post"]], data["latest_notice_nte"],
                            lambda marked, flat: "Elyms" in flat and "Shinku" in flat and "Maintenance" in flat,
                            later_posts=[later] if later else (), later_clock=later_clock, later_check=later_check)
    completion = data["completion"]
    video_end, lower_end = data["video_end"], data["lower_end"]
    # The 1.7 reality: the full milestone ladder on the live sources, promoting
    # Servers Live on the publisher's completion notice when published and
    # otherwise on the operator-reviewed reopening authorization in the catalog
    # (the reviewed reopening IS the scheduled end, so the End-Time correction
    # edit is proven skipped).
    await run_endfield(boundary_factory(script_endfield(END_VERSION, video_end, lower_end,
                                                        data["video_end_live"], True, correct_end=False),
                                        _tolerance("endfield", END_VERSION, lower_end)),
                       fetcher_a, END_VERSION, end_post, completion, video_end, lower_end,
                       data["video_end_live"], True,
                       notes_post=data["notes_post"], correct_end=False)
    # The deliberate dead-video fallback: both games still carry real lower-tier
    # assets on every milestone card, and never the dead video — and the ladder
    # still promotes Servers Live on the reviewed reopening authorization.
    await run_endfield(boundary_factory(script_endfield(END_VERSION, video_end, lower_end, False, True,
                                                        correct_end=False),
                                        _tolerance("endfield", END_VERSION, lower_end)),
                       fetcher_b, END_VERSION, end_post, None, video_end, lower_end, False, True,
                       notes_post=data["notes_post"], correct_end=False)
    nte_lower = set(data["nte_images"]) | ({data["program_art_nte"]} if data.get("program_art_nte") else set())
    await run_nte(boundary_factory(script_nte(data["video_nte"], nte_lower, data["video_nte_live"],
                                              program_art=data.get("program_art_nte"), kv=data.get("kv_nte")),
                                   _tolerance("nte", NTE_VERSION, nte_lower)),
                  fetcher_a, data["nte_post"], data["video_nte"], nte_lower, data["video_nte_live"],
                  x=data["x"], program_art=data.get("program_art_nte"), kv=data.get("kv_nte"))
    await run_nte(boundary_factory(script_nte(data["video_nte"], nte_lower, False,
                                              program_art=data.get("program_art_nte"), kv=data.get("kv_nte")),
                                   _tolerance("nte", NTE_VERSION, nte_lower)),
                  fetcher_b, data["nte_post"], data["video_nte"], nte_lower, False,
                  x=data["x"], program_art=data.get("program_art_nte"), kv=data.get("kv_nte"))
    # The historical ladders on the live notices (1.6 and 1.5): the publisher
    # has hard-deleted every completion notice, so each ends at its silent
    # Maintenance Started card — and 1.6 delivers its operator-reviewed
    # mid-version clip as the "[AKE - 1.6] Phase 2: Dynamic Background" card
    # inside its own observation window, while 1.5 proves the no-second-clip
    # case honestly.
    for legacy in data["legacy_launches"]:
        await run_endfield(boundary_factory(script_endfield(legacy["version"], legacy["video"],
                                                            legacy["images"], legacy["video_live"], False,
                                                            phase2=legacy.get("phase2_media") or None),
                                            _tolerance("endfield", legacy["version"], legacy["images"])),
                           fetcher_a, legacy["version"], legacy["pre_post"], None,
                           legacy["video"], legacy["images"], legacy["video_live"], False,
                           notes_post=legacy["notes_post"],
                           phase2=legacy.get("phase2_media") or None,
                           phase2_clock=legacy.get("phase2_clock") or None)
    # The NTE feature-4 scenarios: the "no edit for now on that, only" card on
    # held sources, and the single documented in-place upgrade once they land.
    await run_nte_feature4(boundary_factory, fetcher_a, data)
    # The NTE two-window cycle: the Phase 1 ladder and the mid-patch Phase 2
    # through the standalone nte_events machinery, the confirmed window mirrored
    # into the version's schedule record. The offline pass proves the whole
    # cycle on the documented shapes; the live pass delivers Phase 1 and the
    # Phase 2 card when the mid-patch notice is listed.
    await run_nte_two_windows(boundary_factory, fetcher_a, data, live=live)


async def main(preview):
    if not preview:
        require(trusted_main(os.environ)
                and os.environ.get("REHEARSAL_CLAIM_PROFILE") in CLAIM_PROFILES)
    async with aiohttp.ClientSession(trust_env=False, timeout=aiohttp.ClientTimeout(total=35)) as session:
        data = await sources(session, preview=preview)
        count = 0

        async def fake(_game, _payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))

        async def fake_edit(_game, message_id, _payload):
            return SendResult(True, 204, message_id=message_id)

        dead = {data["video_end"], data["video_nte"]}
        dead.update(lg["video"] for lg in data["legacy_launches"] if lg["video"])
        program_routes = data["routes"]

        async def fake_program_send(route_key, payload):
            nonlocal count
            count += 1
            return SendResult(True, 200, message_id=str(count))

        async def fake_program_edit(route_key, message_id, payload):
            return SendResult(True, 204, message_id=message_id)

        await _exercise_all(data, lambda script, tolerate=None: Boundary(fake, fake_edit, script, tolerate),
                            lambda script: ProgramBoundary(fake_program_send, fake_program_edit, script),
                            Fetcher(session), DeadVideoFetcher(session, dead))
        print("::notice title=Milestone media preflight::all scripted cards and in-place edits "
              "verified across both media scenarios; replay none; no Discord", flush=True)
        if preview:
            return
        hooks = await verify_routes(session)

        async def send(game, payload):
            await asyncio.sleep(1.25)
            async with session.post(hooks[game], params={"with_components": "true", "wait": "true"},
                                    json=payload, allow_redirects=False,
                                    timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)

        async def edit(game, message_id, payload):
            await asyncio.sleep(1.25)
            async with session.patch(f"{hooks[game]}/messages/{message_id}", json=payload, allow_redirects=False,
                                     params={"with_components": "true"},
                                     timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status not in (200, 204):
                    return SendResult(False, response.status, ambiguous=True)
                return SendResult(True, response.status, message_id=message_id)

        async def program_send(route_key, payload):
            await asyncio.sleep(1.25)
            async with session.post(program_routes[route_key],
                                    params={"with_components": "true", "wait": "true"},
                                    json=payload, allow_redirects=False,
                                    timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status != 200:
                    return SendResult(False, response.status, ambiguous=True)
                row = await response.json(content_type=None)
                return SendResult(True, 200, message_id=str(row.get("id") or "") if isinstance(row, dict) else None)

        async def program_edit(route_key, message_id, payload):
            await asyncio.sleep(1.25)
            async with session.patch(f"{program_routes[route_key]}/messages/{message_id}",
                                     json=payload, allow_redirects=False,
                                     params={"with_components": "true"},
                                     timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status not in (200, 204):
                    return SendResult(False, response.status, ambiguous=True)
                return SendResult(True, response.status, message_id=message_id)

        await _exercise_all(data, lambda script, tolerate=None: Boundary(send, edit, script, tolerate),
                            lambda script: ProgramBoundary(program_send, program_edit, script),
                            Fetcher(session), DeadVideoFetcher(session, dead), live=True)
        print("::notice title=Milestone media dedicated delivery::silent TEST cards and in-place "
              "TEST edits confirmed across both media scenarios, the schedule fan-out carried the "
              "program phases, and the NTE two-window cycle ran; simulated clocks; replay none", flush=True)


async def _guarded(coro):
    try:
        await coro
    except Exception as exc:  # noqa: BLE001 - annotate even outside any stage
        print(f"::error::milestones-fatal stage={_STAGE} {type(exc).__name__}: "
              f"{str(exc)[:300]}", file=sys.stderr, flush=True)
        raise


if __name__ == "__main__":
    if sys.argv[1:] == ["--preview"]:
        asyncio.run(_guarded(main(True)))
    elif sys.argv[1:] == ["--check-route"]:
        require(trusted_main(os.environ))
        async def check():
            async with aiohttp.ClientSession(trust_env=False) as session:
                await verify_routes(session)
            print("::notice title=Dedicated routes::NTE and Endfield routes verified distinct")
        asyncio.run(_guarded(check()))
    elif not sys.argv[1:]:
        asyncio.run(_guarded(main(False)))
    else:
        raise SystemExit("usage: new_games_milestones_dedicated.py [--preview|--check-route]")
