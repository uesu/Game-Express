"""Read-only source examples for the still-disabled NTE/Endfield schedule work.

These are excerpts, not a claim that source intake or version association is complete.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from gamexpress import maintenance, schedule  # noqa: E402
from gamexpress.config import load_games  # noqa: E402
from gamexpress.models import Item  # noqa: E402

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
    # No version association is available here. A bare reveal of 2.0 is not evidence
    # that the current unnamed patch is 2.0.
    assert not maintenance.resolve_version_plans(g, {}, [post], {}, {}, ts("2026-11-23T00:00:00"))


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


if __name__ == "__main__":
    test_nte_real_announcement_and_false_positives()
    test_nte_real_patch_notes_maintenance_no_invented_preload()
    test_endfield_real_notice_preload_end_is_not_a_start()
    test_endfield_future_reveal_announcement_is_not_a_numeric_version()
    print("new-game schedule research: 4 tests passed")
