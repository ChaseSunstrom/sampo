"""T-15386: what Sampo's own passes find in small is one line each in the project's record, under one open task."""
# map-links: plugin/lib/sampo/eco.py plugin/lib/sampo/steerrecur.py plugin/lib/sampo/repeats.py plugin/lib/sampo/tidy.py
import os
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, eco, repeats, steerrecur


class Record(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def open(self):
        return [b for b in c.load_briefs(self.p) if b.status not in c.CLOSED]

    def test_a_night_of_findings_is_one_open_task_and_a_line_each(self):
        kinds = ("repeats", "scripts", "automations", "census", "anomaly", "steer-recur")
        got = [eco.small_finding(self.p, f"{kind}:{n}", f"{kind} finding {n}", kind) for kind in kinds for n in range(5)]
        self.assertTrue(all(new for _, new in got))
        self.assertEqual({b.id for b, _ in got}, {self.open()[0].id})
        self.assertEqual(len(self.open()), 1)
        self.assertEqual([row["key"] for row in eco.small_rows(self.p)], [f"{kind}:{n}" for kind in kinds for n in range(5)])

        self.assertEqual(eco.small_finding(self.p, "census:0", "census finding 0", "census"), (None, False), "the next night")
        b, new = eco.small_finding(self.p, "census:9", "census finding 9", "census")
        self.assertEqual((b.id, new), (self.open()[0].id, True))
        self.assertEqual((len(self.open()), len(eco.small_rows(self.p))), (1, 31))

    def test_a_new_finding_after_the_task_was_closed_opens_another_and_an_old_one_opens_none(self):
        first, _ = eco.small_finding(self.p, "a:1", "a one", "repeats")
        self.fm("task", "drop", first.id, "read")
        self.assertEqual(eco.small_finding(self.p, "a:1", "a one", "repeats"), (None, False))
        self.assertEqual(self.open(), [])
        second, _ = eco.small_finding(self.p, "a:2", "a two", "repeats")
        self.assertEqual([b.id for b in self.open()], [second.id])
        self.assertNotEqual(first.id, second.id)

    def test_a_finding_whose_task_could_not_be_filed_comes_again(self):
        with mock.patch.object(eco, "capture_once", side_effect=c.LockTimeout("busy")), self.assertRaises(c.LockTimeout):
            eco.small_finding(self.p, "a:1", "a one", "repeats")
        self.assertEqual(eco.small_rows(self.p), [])
        self.assertTrue(eco.small_finding(self.p, "a:1", "a one", "repeats")[1])

    def test_a_failure_first_seen_as_small_becomes_a_task_once_it_is_seen_often(self):
        def found(sessions):
            return {"classes": [{"key": "make: broken", "shape": "make", "error": "broken", "count": sessions, "sessions": sessions, "retried": 0,
                                 "projects": 1, "pretool_refusals": 0, "other_errors": sessions}], "sequences": []}
        types = []
        for sessions in (3, 5, 11, 20):
            with mock.patch.object(repeats, "all_report", return_value=found(sessions)):
                repeats.file_all(self.p)
            types.append(sorted(b.type for b in self.open()))
        self.assertEqual(types, [["RESEARCH"], ["RESEARCH"], ["FIX", "RESEARCH"], ["FIX", "RESEARCH"]])

    def test_the_list_shows_them_by_kind_newest_first_and_passes_a_torn_line(self):
        self.assertIn("No small finding", self.fm("repeats", "--small").stdout)
        eco.small_finding(self.p, "a:1", "an older routine", "repeats")
        c.append_line(os.path.join(self.p.dir, "small-findings", "rows.jsonl"), '{"key": "torn')
        eco.small_finding(self.p, "a:2", "a newer routine", "repeats")
        eco.small_finding(self.p, "b:1", "an unused verb", "census")
        out = self.fm("repeats", "--small").stdout
        self.assertIn("repeats: 2", out)
        self.assertIn("census: 1", out)
        self.assertLess(out.index("a newer routine"), out.index("an older routine"))
        self.assertEqual(len(self.fm_json("repeats", "--small", "--days", "1")["small"]), 3)
        for days in ("1e9", "nan", "0"):  # a window no date can be made of is a usage error, never a traceback
            self.assertIn("at most 3650", self.fm("repeats", "--small", "--days", days, check=False).stderr)

    def test_the_rules_that_recur_in_a_day_are_lines_not_tasks(self):
        rules = [{"root": f"R{n}", "times": 2, "rule": "Fix the cause", "check": "Check sibling paths."} for n in range(1, 6)]
        got = steerrecur._steer(self.p, 1798440000.0, {"sessions": [], "proposed_rules": rules}, [])
        self.assertEqual(len(got["filed"]), 5)
        self.assertEqual(len(self.open()), 1)
        again = steerrecur._steer(self.p, 1798440000.0, {"sessions": [], "proposed_rules": rules}, [])
        self.assertEqual((again["filed"], len(eco.small_rows(self.p))), ([], 5))

    def test_a_failure_in_many_sessions_is_a_task_of_its_own_and_a_refusal_or_a_rare_one_is_not(self):
        def failure(n, sessions, refused=False):
            return {"key": f"make {n}: broken", "shape": f"make {n}", "error": "broken", "count": sessions, "sessions": sessions, "retried": 0,
                    "projects": 1, "pretool_refusals": sessions if refused else 0, "other_errors": 0 if refused else sessions}
        found = {"classes": [failure(1, 12), failure(2, 9), failure(3, 40, refused=True)], "sequences": []}
        with mock.patch.object(repeats, "all_report", return_value=found):
            got = repeats.file_all(self.p)
        self.assertEqual([x["key"] for x in got["filed"]], [x["key"] for x in found["classes"]])
        self.assertEqual(sorted(b.type for b in self.open()), ["FIX", "RESEARCH"], "the first alone, and the record's task")
        self.assertEqual([row["key"] for row in eco.small_rows(self.p)], ["make 2: broken", "make 3: broken"])
