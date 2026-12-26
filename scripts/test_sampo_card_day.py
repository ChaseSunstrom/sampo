"""Only attributable project events may enter the builder-day diagnostic."""
import datetime
import json
import tempfile
import unittest
from pathlib import Path

import sampo_card_day as report


class CardDay(unittest.TestCase):
    day = datetime.date(2026, 12, 17)
    key = "1" * 24

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.state = Path(temp.name)
        self.path = self.state / "projects" / report.PROJECT / "ledger.jsonl"
        self.path.parent.mkdir(parents=True)

    def event(self, event, at="12:00:00Z", key=None, tid="T-1", project=None, **fields):
        key = key or self.key
        row = dict(event=event, ts=f"{self.day}T{at}", project=project or report.PROJECT, task=tid,
                   session_id=key if event == "outline_call" else "private-session",
                   data=fields if event == "outline_call" else dict(fields, session_hash=key))
        with self.path.open("a") as f:
            f.write(json.dumps(row) + "\n")

    def test_real_sessions_without_outcomes_are_unknown(self):
        self.event("run_serial")
        self.event("read_route", read="outline")
        self.event("enforce", kind="card_injected")
        self.event("run_session")
        r = report.measure(self.state, self.day)
        self.assertEqual((r["paired_builders"], r["library_notes"], r["read_routes"]), (1, 1, 1))
        self.assertEqual(r["builder_outline"]["observed_sessions"], 0)
        for k in ("calls", "pass_rate", "saved_tokens"):
            self.assertIsNone(r["builder_outline"][k])
        self.assertFalse(r["replay"])

    def test_only_task_and_session_matches_inside_the_build_window_count(self):
        self.event("run_lane", "11:30:00Z")
        self.event("outline_call", "11:00:00Z", passed=1, usable=1, machine=0)
        self.event("outline_call", passed=1, usable=0, machine=0)
        self.event("outline_call", passed=1, usable=1, machine=0)
        self.event("outline_call", passed=0, usable=0, machine=0)
        self.event("outline_call", passed=0, usable=0, machine=1)
        self.event("outline_call", tid="T-2", passed=1, usable=1, machine=0)
        self.event("outline_call", key="a"*24, passed=1, usable=1, machine=0)
        self.event("outline_call", passed=True, usable=1, machine=0)
        self.event("outline_call", passed=0, usable=1, machine=0)
        self.event("outline_call", passed=1, usable=1, machine=0, text="secret")
        self.event("run_session", "14:00:00+01:00")
        self.event("run_serial", "23:00:00-01:00")
        r = report.measure(self.state, self.day)
        self.assertEqual((r["started"], r["invalid_outlines"], r["unmatched_outlines"]), (1, 3, 3))
        self.assertEqual(r["builder_outline"], dict(observed_sessions=1, calls=4, passes=2, usable=1,
                                                   machine=1, pass_rate=0.5, saved_tokens=None))
        for word in ("secret", "private", self.key, "T-1"):
            self.assertNotIn(word, json.dumps(r))

    def test_ambiguous_duplicate_foreign_and_partial_rows(self):
        self.event("run_lane")
        self.event("run_lane")
        self.event("run_serial", project="other")
        self.event("outline_call", passed=1, usable=1, machine=0)
        self.event("run_session")
        with self.path.open("ab") as f:
            f.write(b"x" * (report.MAX_ROW + 1) + b"\n{}\nnull\n{")
        r = report.measure(self.state, self.day)
        self.assertEqual((r["started"], r["paired_builders"], r["unmatched_outlines"]), (2, 0, 1))
        self.assertEqual(r["skipped_rows"], 4)
        self.assertIsNone(r["builder_outline"]["calls"])

    def test_truncated_tail_and_symlink_are_never_silent(self):
        self.event("run_lane")
        self.event("run_session")
        r = report.measure(self.state, self.day, limit=48)
        self.assertTrue(r["prefix_omitted"])
        self.assertEqual(r["paired_builders"], 0)
        self.path.rename(self.state / "other")
        self.path.symlink_to(self.state / "other")
        with self.assertRaises(OSError):
            report.measure(self.state, self.day)

    def test_same_second_uses_ledger_order_and_each_session_needs_exactly_one_return(self):
        self.event("outline_call", passed=0, usable=0, machine=0)
        self.event("run_lane")
        self.event("outline_call", passed=1, usable=1, machine=0)
        self.event("run_session")
        self.event("outline_call", passed=0, usable=0, machine=0)
        other = "f" * 24
        self.event("run_serial", key=other)
        self.event("outline_call", key=other, passed=1, usable=1, machine=0)
        self.event("run_session", key=other)
        self.event("run_session", key=other)
        r = report.measure(self.state, self.day)
        self.assertEqual((r["paired_builders"], r["unmatched_outlines"]), (1, 3))
        self.assertEqual(r["builder_outline"]["calls"], 1)

    def test_no_data_over_a_day_never_means_no_calls(self):
        self.event("run_lane", "00:30:00+01:00")
        self.event("run_session", "23:30:00-01:00")
        r = report.measure(self.state, self.day)
        self.assertEqual((r["has_earlier_rows"], r["has_later_rows"]), (True, True))
        self.assertEqual(r["rows"], 0)
        self.assertIsNone(r["builder_outline"]["calls"])

    def test_reproduce_the_same_bounded_cut_after_appends_or_reject_a_shorter_ledger(self):
        self.event("run_lane")
        before = report.measure(self.state, self.day)
        self.event("run_session")
        complete = report.measure(self.state, self.day)
        self.assertEqual(complete["paired_builders"], 1)
        self.assertNotEqual(before["tail_sha256"], complete["tail_sha256"])
        self.assertEqual(before, report.measure(self.state, self.day, end_byte=before["end_byte"]))
        with self.assertRaises(ValueError):
            report.measure(self.state, self.day, end_byte=complete["end_byte"] + 1)
        with self.assertRaises(ValueError):
            report.measure(self.state, self.day, end_byte=-1)

    def test_link_context_to_real_builder_window_without_crediting_calls(self):
        import hashlib
        sid = "01234567-89ab-cdef-0123-456789abcdef"
        key = hashlib.sha256(sid.encode()).hexdigest()[:24]
        self.event("read_route")
        self.event("run_lane", key=key)
        self.event("read_route", tid=None)
        self.event("enforce", kind="card_injected")
        self.event("enforce", kind="card_injected", tid="T-2")
        self.event("run_session", key=key)
        self.path.write_text(self.path.read_text().replace("private-session", sid))
        r = report.measure(self.state, self.day)
        self.assertEqual(r["builder_context"], dict(read_routes=1, read_sessions=1, library_notes=1, note_sessions=1))
        self.assertIsNone(r["builder_outline"]["pass_rate"])
        self.assertNotIn(sid, json.dumps(r))

    def test_touches_do_not_need_an_offer_and_an_offer_is_not_a_delivery(self):
        import hashlib
        def window(tid, index, rows):
            sid = f"01234567-89ab-cdef-0123-{index:012x}"
            key = hashlib.sha256(sid.encode()).hexdigest()[:24]
            self.event("run_lane", tid=tid, key=key)
            for kind, data in rows:
                self.event(kind, tid=tid, **data)
            self.event("run_session", tid=tid, key=key)
            self.path.write_text(self.path.read_text().replace("private-session", sid))

        touch = ("touched", dict(file="/fixture/private/data.py", tool="Edit"))
        offer = ("enforce", dict(kind="card_injected", card="private-lib", file="other.py"))
        window("T-1", 1, [touch, touch, offer])
        window("T-1", 2, [offer])  # same task and card despite a new builder session
        window("T-2", 3, [touch, ("lib", {"cards": ["private-lib"]})])  # independent touch, manual read only
        window("T-3", 4, [offer])  # pre-tool offer, no observed edit
        window("T-4", 5, [("touched", dict(file=[], tool="Edit")),
                           ("enforce", dict(kind="card_injected", card="plugin:skill"))])
        self.event("touched", file="/fixture/private/old.py", tool="Bash")  # no attributable builder
        report_day = report.measure(self.state, self.day)
        self.assertEqual(report_day["builder_cards"], dict(
            touched_tasks=2, offered_tasks=2, task_card_pairs=2, repeat_offers=1, unidentified_offers=1,
            eligible_tasks=None, received_once=None, coverage=None, at_least_70_percent=None))
        for raw in ("private-lib", "other.py", "data.py", "T-1", "01234567"):
            self.assertNotIn(raw, json.dumps(report_day))

    def test_even_all_observed_touches_with_matching_offers_do_not_establish_coverage(self):
        import hashlib
        sid = "01234567-89ab-cdef-0123-456789abcdef"
        key = hashlib.sha256(sid.encode()).hexdigest()[:24]
        self.event("run_serial", key=key)
        self.event("enforce", kind="card_injected", card="python", file="a.py")
        self.event("touched", tool="Write", file="/fixture/a.py")
        self.event("run_session", key=key)
        self.path.write_text(self.path.read_text().replace("private-session", sid))
        cards = report.measure(self.state, self.day)["builder_cards"]
        self.assertEqual((cards["touched_tasks"], cards["offered_tasks"]), (1, 1))
        self.assertIsNone(cards["coverage"])
        self.assertIsNone(cards["at_least_70_percent"])
