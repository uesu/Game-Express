"""Read-only source examples for the still-disabled NTE/Endfield schedule work.

These are excerpts, not a claim that source intake or version association is complete.
"""
import asyncio
import json
import sys
import tempfile
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import AsyncMock, patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from gamexpress import cards, maintenance, schedule  # noqa: E402
from gamexpress.config import Ping, load_games  # noqa: E402
from gamexpress.models import Item  # noqa: E402
from gamexpress.sources import endfield, new_schedule, nte_candidate  # noqa: E402

GAMES = load_games()


def ts(value):
    return int(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp())


def item(game, title, text, *, source="x", published="2026-10-22T09:00:00", official=True):
    return Item(source=source, game=game, id="example", url="https://example.com/notice",
                title=title, text=text, published_ts=ts(published), official=official)


def test_nte_real_announcement_and_false_positives():
    g = GAMES["nte"]
    text = ('NTE Version 1.5 Preview Special Program | Airing Soon\n'
            'The NTE Version 1.5 "Once Upon a Glitched Call" Preview Special Program '
            'airs October 28, 2026, at 19:30 (UTC+8). Be sure to tune in, Appraiser!')
    post = item("nte", "", text)
    assert schedule.wants(g)(text)
    assert schedule.is_program_announcement(g, text)
    e = schedule.extract(g, post)
    assert e.version == "1.5"
    assert e.fields["program_ts"] == ts("2026-10-28T11:30:00")
    assert e.fields["version_name"] == "Once Upon a Glitched Call"
    assert not schedule.is_program_announcement(g, text.replace("airs October", "aired October"))
    assert not schedule.is_program_announcement(g, text + " Thanks for watching!")
    assert not schedule.is_program_announcement(g, text, title="Special Program Giveaway Event")


def test_nte_real_patch_notes_maintenance_no_invented_preload():
    g = GAMES["nte"]
    title = "Version 1.5 [Once Upon a Glitched Call] Patch Notes"
    body = ("Hey Appraiser,\nNTE will undergo maintenance on Nov 11, 06:00 – 11:00 (UTC+8). "
            "Once it's done, the all-new Version 1.5 goes live. "
            '"Pink Paws Heist" will be temporarily unavailable starting Nov 11, 05:30 (UTC+8).\n'
            "[Maintenance & Compensation]\n"
            "● Maintenance Period: Nov 11, 2026, 06:00 – 11:00 (UTC+8)\n"
            "● Maintenance Compensation: Annulith x300")
    post = item("nte", title, body, source="nte", published="2026-11-09T00:00:00")
    assert schedule.wants(g)(title)
    e = schedule.extract(g, post)
    assert e and e.version == "1.5" and e.kind == "maintenance"
    assert e.fields["maint_start_ts"] == ts("2026-11-10T22:00:00")
    assert e.fields["maint_end_ts"] == ts("2026-11-11T03:00:00")
    assert "preinstall_ts" not in e.fields
    assert schedule.classify(g, item("nte", title, body, source="reddit", official=False)) is None
    assert schedule.classify(g, item("nte", title, "New items and story quests.", source="nte")) is None


def test_endfield_real_notice_preload_end_is_not_a_start():
    g = GAMES["endfield"]
    title = "[Meeting You in the World o'Shrooms] Version Pre-Download & Update Notice"
    body = ("Pre-download for the [Meeting You in the World o'Shrooms] version of Arknights: Endfield "
            "is now available.\nAdditionally, we plan to begin maintenance for the game client "
            "version update on Nov. 25, 2026 at 06:00 (UTC+8).\n"
            "Mobile pre-download will end on Nov. 25, 2026 at 05:30 (UTC+8).\n"
            "Version Maintenance Time\nAsia Server: Nov. 25, 2026 at 06:00 – "
            "Nov. 25, 2026 at 12:00 (UTC+8)\nAmericas / Europe Server: "
            "Nov. 24, 2026 at 17:00 – Nov. 24, 2026 at 23:00 (UTC-5)")
    post = item("endfield", title, body, source="endfield", published="2026-11-22T23:00:00")
    e = schedule.extract(g, post)
    assert e and e.kind == "maintenance" and e.version is None
    assert e.fields["maint_start_ts"] == ts("2026-11-24T22:00:00")
    assert e.fields["maint_end_ts"] == ts("2026-11-25T04:00:00")
    assert "preinstall_ts" not in e.fields
    # A stable publisher-name identity, never a guessed number; availability is
    # first-observed, not the article publication or the mobile ending time.
    now = ts("2026-11-23T00:00:00")
    plans = maintenance.resolve_version_plans(g, {}, [post], {}, {}, now)
    key = "name:Meeting You in the World o'Shrooms"
    assert set(plans) == {key}
    plan = plans[key]
    assert plan["preinstall_ts"] == now and plan["preinstall_observed"]
    assert plan["preinstall_provenance"] == "observed"
    assert plan["maint_start_ts"] == ts("2026-11-24T22:00:00")
    assert plan["maint_end_ts"] == ts("2026-11-25T04:00:00")
    assert plan["live_ts"] is None
    saved = {key: {"observed_preinstall_ts": now}}
    later = maintenance.resolve_version_plans(g, {}, [post], {}, {}, now + 300, maintenance_versions=saved)
    assert later[key]["preinstall_ts"] == now
    payload = cards.maintenance_payload(g, key, "preload", start_ts=now, observed=True)
    assert "official notice" in json.dumps(payload) and "name:" not in json.dumps(payload)


def test_endfield_future_reveal_announcement_is_not_a_numeric_version():
    g = GAMES["endfield"]
    text = ("🎁Arknights: Endfield New Version & 2.0 Reveal Special Program "
            "will air on Nov. 21 at 19:30 (UTC+8).")
    post = item("endfield", "", text, published="2026-11-16T03:00:04")
    assert schedule.wants(g)(text)
    assert schedule.is_program_announcement(g, text)
    e = schedule.extract(g, post)
    assert e and e.version is None
    assert e.fields["program_ts"] == ts("2026-11-21T11:30:00")


def test_nte_patch_board_extraction_and_merge():
    g = GAMES["nte"]
    text = ("NTE will undergo maintenance on Nov 11, 06:00 – 11:00 (UTC+8).\n"
            "● Maintenance Period: Nov 11, 2026, 06:00 – 11:00 (UTC+8)\n"
            "● New Limited S-Class Character: Elyms\n"
            "Availability: Nov 11 (after update) – Dec 2, 05:59 (UTC+8)\n"
            'Board Details: The "Android Dreams" Limited Board features the S-class character Elyms, '
            "along with A-class characters Mint, Edgar, and Adler.\n"
            "● New Limited S-Class Arc: Echoes on Hold\n"
            "● Limited S-Class Character Rerun: Shinku\n"
            "Availability: Nov 11 (after update) – Dec 2, 05:59 (UTC+8)\n"
            'Board Details: The "Before the Dawn" Limited Board features the exclusive S-class '
            "character Shinku, along with A-class characters Mint, Edgar, and Adler.")
    post = item("nte", "Version 1.5 [Once Upon a Glitched Call] Patch Notes", text, source="nte")
    extracts = schedule.extract_all(g, post)
    assert [e.kind for e in extracts] == ["maintenance", "banner"]
    assert extracts[1].fields["banner_five"] == ["Elyms", "Shinku"]
    assert extracts[1].fields["banner_four"] == ["Mint", "Edgar", "Adler"]
    data = schedule.merge(g, "1.5", extracts, {}, {}, {}, ts("2026-11-09T00:00:00"), [])
    assert data["banners"]["phase1"] == ["Elyms", "Shinku"]
    assert data["banners"]["phase1_4"] == ["Mint", "Edgar", "Adler"]
    assert "preinstall_ts" not in data
    disagreement = text.rsplit("Mint, Edgar, and Adler", 1)[0] + "Mint, Edgar, and Skia."
    assert [e.kind for e in schedule.extract_all(g, replace(post, text=disagreement))] == ["maintenance"]
    no_phase = text.replace("after update", "during event")
    assert [e.kind for e in schedule.extract_all(g, replace(post, text=no_phase))] == ["maintenance"]


def test_endfield_named_and_unnamed_programs_never_guess():
    g = GAMES["endfield"]
    text = ("Arknights: Endfield Core Chapter [Sanctuary of Ink] Version Preview Special Program "
            "goes live on October 6 at 19:30 (UTC+8).")
    p = item("endfield", "", text, published="2026-10-04T10:00:00")
    m = item("endfield", "[Sanctuary of Ink] Version Pre-Download & Update Notice",
             "Pre-download for the [Sanctuary of Ink] version is now available. "
             "We plan to begin maintenance on Oct. 15, 2026 at 06:00 (UTC+8).",
             source="endfield", published="2026-10-12T00:00:00")
    es = [schedule.extract(g, p), schedule.extract(g, m)]
    schedule.assign_endfield_identities(g, es, {})
    assert [e.version for e in es] == ["name:Sanctuary of Ink"] * 2
    assert es[0].fields["version_name"] == "Sanctuary of Ink"
    unnamed = item("endfield", "", "New Version & 2.0 Reveal Special Program will air on "
                   "Nov. 21 at 19:30 (UTC+8).", published="2026-11-16T03:00:04")
    ue = schedule.extract(g, unnamed)
    schedule.assign_endfield_identities(g, [ue], {})
    assert ue.version == f"program:{ts('2026-11-21T11:30:00')}"
    assert "2.0" not in ue.version
    record = {ue.version: {"data": {"program_ts": ue.fields["program_ts"]}}}
    unrelated = schedule.extract(g, m)
    schedule.assign_endfield_identities(g, [unrelated], record)
    assert unrelated.version == "name:Sanctuary of Ink"
    payload_title = cards.program_title(g, {"version": ue.version})
    assert "Upcoming" in payload_title and "program:" not in payload_title


def test_flat_endfield_api_notice_and_regional_disagreement():
    from gamexpress.textutil import news_blocks

    # The actual API provides flat text with NBSP separators, not HTML paragraphs.
    raw = ("Dear Endministrator,\u00a0Pre-download for the [Meeting You in the World o'Shrooms] version "
           "of Arknights: Endfield is now available. You can pre-download the resources.\u00a0"
           "Additionally, we plan to begin maintenance for the game client version update on "
           "Nov. 25, 2026 at 06:00 (UTC+8).\u00a0"
           "※ Mobile pre-download will end on Nov. 25, 2026 at 05:30 (UTC+8).\u00a0"
           "▼// Version Maintenance Time\u00a0Asia Server: Nov. 25, 2026 at 06:00 – "
           "Nov. 25, 2026 at 12:00 (UTC+8)\u00a0Americas / Europe Server: "
           "Nov. 24, 2026 at 17:00 – Nov. 24, 2026 at 23:00 (UTC-5)▼// New Version Guide "
           "▼// Update & Maintenance Compensation · Compensation Details: [Oroberyl]×900 "
           "· Distribution Period: After maintenance")
    post = item("endfield", "[Meeting You in the World o'Shrooms] Version Pre-Download & Update Notice", "",
                source="endfield", published="2026-11-23T04:00:00")
    post.article_blocks = news_blocks(raw)
    post = new_schedule._normalize(post)
    fields = schedule.extract_maintenance(post)
    assert fields["maint_start_ts"] == ts("2026-11-24T22:00:00")
    assert fields["maint_end_ts"] == ts("2026-11-25T04:00:00")
    assert fields["preinstall_available"] and "preinstall_ts" not in fields
    assert fields["compensation"] == "Oroberyl ×900"
    disagreement = replace(post, text=post.text.replace("23:00 (UTC-5)", "22:00 (UTC-5)"))
    fields = schedule.extract_maintenance(disagreement)
    assert fields["regional_windows_unresolved"]
    assert "maint_start_ts" not in fields and "maint_end_ts" not in fields
    assert not maintenance.resolve_version_plans(GAMES["endfield"], {}, [disagreement], {}, {},
                                                 ts("2026-11-23T05:00:00"))["name:Meeting You in the World o'Shrooms"]["maint_start_ts"]


def test_endfield_banner_only_explicit_rate_up_with_update_identity():
    g = GAMES["endfield"]
    p = item("endfield", "[Rejuvenation] Chartered Headhunting",
             "During [Rejuvenation] Chartered Headhunting, the 6★ operator [Si] is Rate-UP!\n"
             "· Availability: After [Sanctuary of Ink] version update – Nov. 5, 2026 at 11:59 (server time)\n"
             "· [Rejuvenation] Chartered Headhunting features the Rate-UP 6★ operator [Si].\n"
             "6★ operators that may appear include: Si / Typhoeus / Ember.", source="endfield")
    e = schedule.extract(g, p)
    assert e and e.kind == "banner" and e.fields["banner_five"] == ["Si"]
    schedule.assign_endfield_identities(g, [e], {})
    assert e.version == "name:Sanctuary of Ink" and e.fields["banner_phase"] == 1
    assert schedule.extract(g, replace(p, text=p.text.replace("After [Sanctuary of Ink] version update", "Nov. 5"))) is None
    assert schedule.extract(g, replace(p, title="[Seal of Jade] Arsenal Issue", text=p.text)) is None
    assert schedule.extract(g, replace(p, text=p.text + "\nRate-UP 6★ operator [Ember]")) is None


def test_official_intake_validated_blocks_budget_and_day_hint():
    g = GAMES["nte"]
    row = {"id": "264948", "date": "2026-11-09", "title": "Version 1.5 [Once Upon a Glitched Call] Patch Notes",
           "url": "https://nte.perfectworld.com/en/article/news/gamenews/20261109/264948.html"}
    candidate = Item("nte", "nte", row["id"], row["url"], row["title"], "", 0,
                     article_blocks=[{"kind": "text", "text": "NTE will undergo maintenance on Nov 11, "
                         "06:00 – 11:00 (UTC+8)."}, {"kind": "image", "url": "https://example.com/art.jpg"}])
    async def run():
        with patch.object(nte_candidate, "snapshot", new=AsyncMock(return_value=[row])) as scan, \
             patch.object(nte_candidate, "news_article", new=AsyncMock(return_value=candidate)) as detail:
            result = await new_schedule.fetch_items(None, g, schedule.wants(g), ts("2026-11-08T00:00:00"),
                                                    ts("2026-11-10T00:00:00"))
            assert scan.await_count == 1 and detail.await_count == 1
            assert result[0].published_ts == 0 and result[0].reference_ts == ts("2026-11-09T00:00:00")
            assert result[0].images == ["https://example.com/art.jpg"]
            assert schedule.extract(g, result[0]).fields["maint_start_ts"] == ts("2026-11-10T22:00:00")
            assert candidate.text == ""  # feature 3's item remains untouched
        with patch.object(nte_candidate, "snapshot", new=AsyncMock(return_value=[row])), \
             patch.object(nte_candidate, "news_article", new=AsyncMock(return_value=None)):
            assert await new_schedule.fetch_items(None, g, schedule.wants(g), 0, ts("2026-11-10T00:00:00")) is None
        eg = GAMES["endfield"]
        rows = [{"id": str(i), "title": "Version Pre-Download Notice", "ts": ts("2026-11-22T00:00:00")}
                for i in range(25)]
        with patch.object(endfield, "snapshot", new=AsyncMock(return_value=rows)), \
             patch.object(endfield, "news_article", new=AsyncMock()) as detail:
            assert await new_schedule.fetch_items(None, eg, schedule.wants(eg), 0, ts("2026-11-23T00:00:00")) is None
            assert detail.await_count == 0
    asyncio.run(run())


def test_feature4_uses_notice_and_guards_completion():
    g = GAMES["nte"]
    start, end = ts("2026-11-10T22:00:00"), ts("2026-11-11T03:00:00")
    p = item("nte", "Version 1.5 [Once Upon a Glitched Call] Patch Notes",
             "NTE will undergo maintenance.\nMaintenance Period: Nov 11, 2026, 06:00 – 11:00 (UTC+8).",
             source="nte", published="2026-11-09T00:00:00")
    plans = maintenance.resolve_version_plans(g, {}, [p], {}, {}, start - 60)
    assert plans["1.5"]["maint_start_ts"] == start and plans["1.5"]["maint_end_ts"] == end
    assert plans["1.5"]["preinstall_ts"] is None and plans["1.5"]["live_ts"] is None
    preview = replace(p, text=p.text + " Compensation is sent after maintenance is complete.")
    assert not schedule.extract_maintenance(preview).get("maint_completed_ts")
    completed = item("nte", "Version 1.5 Maintenance Completion Notice",
                     "Version 1.5 update maintenance has been completed.", source="nte",
                     published="2026-11-11T02:00:00")
    plans = maintenance.resolve_version_plans(g, {}, [p, completed], {}, {}, end)
    assert plans["1.5"]["live_ts"] == ts("2026-11-11T02:00:00")
    live_card = cards.maintenance_payload(g, "1.5", "live", start_ts=end, ping=Ping(everyone=True))
    assert live_card["allowed_mentions"] == {"parse": []}


def test_nte_day_only_notice_persists_for_maintenance_only_runs():
    from test_smoke import HOOK, ScriptedWebhook, make_ctx

    from gamexpress.discord import SendResult

    notice = item("nte", "Version 1.5 [Once Upon a Glitched Call] Patch Notes",
                  "NTE will undergo maintenance.\nMaintenance Period: Nov 11, 2026, 06:00 – 11:00 (UTC+8).",
                  source="nte")
    notice = replace(notice, published_ts=0, reference_ts=ts("2026-11-09T00:00:00"))
    start = ts("2026-11-10T22:00:00")
    opts = {"ONLY": "maintenance", "MAINTENANCE_GAMES": "nte", "DISCORD_WEBHOOK_MAINTENANCE_NTE": HOOK}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "state.json"
        ctx = make_ctx(path, items={"nte": [notice]}, now=ts("2026-11-09T01:00:00"), **opts)
        ctx.games = [GAMES["nte"]]
        asyncio.run(maintenance.run(ctx))
        stored = ctx.state.maintenance_record("nte")["versions"]["1.5"]["timing_notice"]
        assert stored["ts"] == notice.reference_ts and stored["start_ts"] == start
        ctx.state.save()
        ctx = make_ctx(path, items={"nte": []}, now=start + 60, **opts)
        ctx.games = [GAMES["nte"]]
        ctx.webhook = ScriptedWebhook([], [SendResult(True, 200, message_id="m")])
        asyncio.run(maintenance.run(ctx))
        assert len(ctx.webhook.sends) == 1 and "Maintenance Started" in json.dumps(ctx.webhook.sends[0])
        assert ctx.state.maintenance_record("nte")["versions"]["1.5"]["maintenance"]["status"] == "posted"


def test_gather_new_official_source_and_reddit_failover():
    from test_smoke import make_ctx

    from gamexpress.runner import _gather_game

    class FakeX:
        reachable = {"nte_gl"}
        avatars = {}

        async def items(self, *args):
            return []

    class FakeReddit:
        reachable = {"r/nevernesstoeverness"}

        def __init__(self):
            self.calls = 0

        async def items(self, *args):
            self.calls += 1
            return [item("nte", "Version 1.5 Preview Special Program",
                         "The Version 1.5 Preview Special Program airs October 28, 2026, at 19:30 (UTC+8).",
                         source="reddit")]

    async def run():
        with tempfile.TemporaryDirectory() as tmp:
            ctx = make_ctx(Path(tmp) / "state.json", REDDIT_ENABLED="1")
            ctx.x, ctx.reddit = FakeX(), FakeReddit()
            official = item("nte", "Version 1.5 Patch Notes", "NTE will undergo maintenance.", source="nte")
            with patch.object(new_schedule, "fetch_items", new=AsyncMock(return_value=[official])):
                await _gather_game(ctx, GAMES["nte"], ctx.now - 86400)
            assert ctx.items["nte"] == [official] and ctx.reachable["nte"]
            assert ctx.reddit.calls == 0
            with patch.object(new_schedule, "fetch_items", new=AsyncMock(return_value=None)):
                await _gather_game(ctx, GAMES["nte"], ctx.now - 86400)
            assert ctx.reddit.calls == 1 and ctx.items["nte"][0].source == "reddit"
            assert ctx.reachable["nte"] and any("scan incomplete" in w for w in ctx.warnings)
    asyncio.run(run())


def test_schedule_nte_seed_post_edit_and_deduplicate():
    from test_smoke import ScriptedWebhook, make_ctx

    from gamexpress.discord import SendResult

    announcement = item("nte", "", 'NTE Version 1.5 Preview Special Program airs '
                        'October 28, 2026, at 19:30 (UTC+8).', published="2026-10-22T09:00:00")
    notice = item("nte", "Version 1.5 [Once Upon a Glitched Call] Patch Notes",
                  "NTE will undergo maintenance on Nov 11, 06:00 – 11:00 (UTC+8).\n"
                  "Maintenance Period: Nov 11, 2026, 06:00 – 11:00 (UTC+8).", source="nte",
                  published="2026-11-09T00:00:00")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "state.json"
        ctx = make_ctx(path, items={"nte": []}, now=ts("2026-10-22T08:00:00"))
        ctx.games = [GAMES["nte"]]
        ctx.reachable["nte"] = True
        asyncio.run(schedule.run(ctx))
        assert ctx.state.is_bootstrapped("schedule", "nte") and not ctx.webhook.sent
        ctx.state.save()
        ctx = make_ctx(path, items={"nte": [announcement]}, now=ts("2026-10-22T09:10:00"))
        ctx.games = [GAMES["nte"]]
        ctx.webhook = ScriptedWebhook([], [SendResult(True, 200, message_id="program-card")])
        asyncio.run(schedule.run(ctx))
        assert len(ctx.webhook.sends) == 1 and not ctx.errors
        assert "2026" not in ctx.webhook.sends[0]["components"][0]["components"][0]["content"]
        assert announcement.url in json.dumps(ctx.webhook.sends[0])
        ctx.state.save()
        ctx = make_ctx(path, items={"nte": [notice]}, now=ts("2026-11-09T01:00:00"))
        ctx.games = [GAMES["nte"]]
        ctx.webhook = ScriptedWebhook([SendResult(True, 200)])
        asyncio.run(schedule.run(ctx))
        assert len(ctx.webhook.edits) == 1 and not ctx.webhook.sends and not ctx.errors
        body = json.dumps(ctx.webhook.edits[0][1])
        assert str(ts("2026-11-10T22:00:00")) in body
        assert announcement.url in body  # maintenance may not steal the announcement link
        assert ctx.state.schedule_records("nte")["1.5"]["webhook_fp"]
        ctx.state.save()
        ctx = make_ctx(path, items={"nte": [notice]}, now=ts("2026-11-09T01:10:00"))
        ctx.games = [GAMES["nte"]]
        ctx.webhook = ScriptedWebhook([])
        asyncio.run(schedule.run(ctx))
        assert not ctx.webhook.sends and not ctx.webhook.edits and not ctx.errors


def test_endfield_maintenance_seed_observe_start_live_once():
    from test_smoke import HOOK, ScriptedWebhook, make_ctx

    from gamexpress.discord import SendResult

    key = "name:Meeting You in the World o'Shrooms"
    start = ts("2026-11-24T22:00:00")
    notice = item("endfield", "[Meeting You in the World o'Shrooms] Version Pre-Download & Update Notice",
                  "Pre-download for the [Meeting You in the World o'Shrooms] version is now available.\n"
                  "Maintenance Time: Nov. 25, 2026 at 06:00 – Nov. 25, 2026 at 12:00 (UTC+8).",
                  source="endfield", published="2026-11-22T23:00:00")
    completed = item("endfield", "[Meeting You in the World o'Shrooms] Version Update Completion Notice",
                     "Update maintenance has been completed.", source="endfield",
                     published="2026-11-25T02:00:00")
    opts = {"ONLY": "maintenance", "MAINTENANCE_ENABLED": "1", "MAINTENANCE_GAMES": "endfield",
            "DISCORD_WEBHOOK_MAINTENANCE_ENDFIELD": HOOK}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "state.json"
        def ctx_at(now, items, sends=(), edits=()):
            ctx = make_ctx(path, items={"endfield": items}, now=now, **opts)
            ctx.games = [GAMES["endfield"]]
            ctx.webhook = ScriptedWebhook(list(edits), list(sends))
            return ctx
        ctx = ctx_at(ts("2026-11-22T22:00:00"), [])
        asyncio.run(maintenance.run(ctx))
        assert not ctx.webhook.sends and ctx.state.maintenance_record("endfield")["seeded_at"] == ctx.now
        ctx.state.save()
        observed = ts("2026-11-23T00:00:00")
        ctx = ctx_at(observed, [notice], [SendResult(True, 200, message_id="pre")])
        asyncio.run(maintenance.run(ctx))
        assert len(ctx.webhook.sends) == 1 and not ctx.errors
        assert "Observed available in official notice" in json.dumps(ctx.webhook.sends[0])
        assert ctx.state.maintenance_record("endfield")["versions"][key]["observed_preinstall_ts"] == observed
        ctx.state.save()
        ctx = ctx_at(start + 60, [notice], [SendResult(True, 200, message_id="maint")])
        asyncio.run(maintenance.run(ctx))
        assert len(ctx.webhook.sends) == 1 and "Maintenance Started" in json.dumps(ctx.webhook.sends[0])
        ctx.state.save()
        ctx = ctx_at(ts("2026-11-25T02:00:00") + 60, [notice, completed],
                     [SendResult(True, 200, message_id="live")], [SendResult(True, 200)])
        asyncio.run(maintenance.run(ctx))
        assert len(ctx.webhook.sends) == 1 and "Servers Live" in json.dumps(ctx.webhook.sends[0])
        assert ctx.webhook.sends[0]["allowed_mentions"] == {"parse": []}
        assert len(ctx.webhook.edits) == 1  # actual reopening corrects the maintenance end
        ctx.state.save()
        ctx = ctx_at(ctx.now + 60, [notice, completed])
        asyncio.run(maintenance.run(ctx))
        assert not ctx.webhook.sends and not ctx.webhook.edits and not ctx.errors


def test_nte_same_day_conflicting_timing_never_depends_on_listing_order():
    g = GAMES["nte"]
    day = ts("2026-11-09T00:00:00")
    def notice(start):
        post = item("nte", "Version 1.5 Patch Notes",
                    f"NTE will undergo maintenance on Nov 11, {start} – 11:00 (UTC+8).",
                    source="nte")
        post.published_ts, post.reference_ts = 0, day
        return schedule.extract(g, post)
    a, b = notice("06:00"), notice("07:00")
    assert a and b
    for group in ([a, b], [b, a]):
        notes = []
        result = schedule.merge(g, "1.5", group, {}, {}, {}, day, notes)
        assert "maint_start_ts" not in result and "maint_end_ts" not in result
        assert any("conflicting day-only" in note for note in notes)
    rec = {}
    original = schedule.merge(g, "1.5", [a], rec, {}, {}, day, [])
    rec["data"] = original
    retained = schedule.merge(g, "1.5", [b], rec, {}, {}, day, [])
    assert retained["maint_start_ts"] == original["maint_start_ts"]


def test_nte_day_only_completion_requires_an_explicit_dated_clock():
    post = item("nte", "Version 1.5 Maintenance Completion Notice",
                "Version 1.5 maintenance has been completed.", source="nte")
    post = replace(post, published_ts=0, reference_ts=ts("2026-11-11T00:00:00"))
    assert not schedule.extract_maintenance(post).get("maint_completed_ts")
    bare = replace(post, text="Version 1.5 maintenance has been completed at 10:00 (UTC+8).")
    assert not schedule.extract_maintenance(bare).get("maint_completed_ts")
    dated = replace(post, text="Version 1.5 maintenance has been completed on Nov 11 at 10:00 (UTC+8).")
    assert schedule.extract_maintenance(dated)["maint_completed_ts"] == ts("2026-11-11T02:00:00")


def test_endfield_time_collision_does_not_join_conflicting_names():
    g = GAMES["endfield"]
    text = ("Arknights: Endfield Core Chapter [Other Patch] Version Preview Special Program "
            "goes live on October 6 at 19:30 (UTC+8).")
    post = item("endfield", "", text, published="2026-10-04T10:00:00")
    e = schedule.extract(g, post)
    pts = e.fields["program_ts"]
    records = {"name:Sanctuary of Ink": {"data": {"version_name": "Sanctuary of Ink", "program_ts": pts}}}
    schedule.assign_endfield_identities(g, [e], records)
    assert e.version is None


if __name__ == "__main__":
    for name, fn in sorted(globals().copy().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
