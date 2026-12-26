"""T-5259: deferral conditions beyond a date: closed T-X, usage under N and match. deferral.parse stores or refuses one
(a date more than FAR_DAYS ahead included, the ValueError naming every kind); deferral.due and core.deferral_due say
whether it has come."""
import datetime
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase
from sampo import budget as sbudget
from sampo import core as c
from sampo import deferral


class Parse(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_the_new_kinds_are_stored_in_one_form(self):
        self.assertEqual(deferral.parse(self.repo, "closed t-2"), "closed T-2")
        self.assertEqual(deferral.parse(self.repo, "closed T-2 , T-3,T-2"), "closed T-2,T-3")
        self.assertEqual(deferral.parse(self.repo, "usage under 60"), "usage under 60")
        self.assertEqual(deferral.parse(self.repo, "match Rate Limit reset"), "match rate limit reset")
        self.assertEqual(deferral.parse(self.repo, "match"), "match")
        self.assertEqual(deferral.parse(self.repo, "usage under 60%"), "usage under 60")

    def test_the_older_kinds_still_parse(self):
        self.assertEqual(deferral.parse(self.repo, "installed git"), "installed git")
        today = datetime.date.today().isoformat()
        self.assertEqual(deferral.parse(self.repo, today), today)
        self.assertEqual(deferral.parse(self.repo, f"{today}T23:59"), f"{today}T23:59")
        open(os.path.join(self.repo, "a.txt"), "w").close()
        self.assertTrue(deferral.parse(self.repo, "when a.txt changes").startswith("when a.txt changes @"))
        self.assertEqual(deferral.parse(self.repo, "exists a.txt"), "exists a.txt")

    def test_a_date_past_far_days_is_refused_naming_every_kind(self):
        far = (datetime.date.today() + datetime.timedelta(days=deferral.FAR_DAYS + 2)).isoformat()
        with self.assertRaises(ValueError) as cm:
            deferral.parse(self.repo, far)
        for kind in deferral.KINDS:
            self.assertIn(kind, str(cm.exception))
        near = (datetime.date.today() + datetime.timedelta(days=deferral.FAR_DAYS - 1)).isoformat()
        self.assertEqual(deferral.parse(self.repo, near), near)

    def test_nonsense_is_refused(self):
        for bad in ("", "soon", "closed", "closed T-x", "usage under 0", "usage under 101", "usage under sixty",
                    "match ???", "installed a;b", "exists /etc/passwd", "2026-13-45"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                deferral.parse(self.repo, bad)

    def test_task_defer_stores_a_condition_and_refuses_a_far_date(self):
        self.fm("task", "new", "Waits", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "do it")
        self.fm("task", "defer", "T-0001", "later", "--until", "closed T-0002")
        self.assertIn("revisit: closed T-0002", self.fm("task", "show", "T-0001").stdout)
        far = (datetime.date.today() + datetime.timedelta(days=60)).isoformat()
        r = self.fm("task", "defer", "T-0001", "later", "--until", far, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("closed T-X", r.stderr + r.stdout)


class Cli(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "Waits", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "do it")
        self.p = c.find_project(self.repo)

    def test_block_and_defer_reject_far_dates_before_mutation_and_accept_the_boundary(self):
        today = datetime.date.today()
        near = (today + datetime.timedelta(days=7)).isoformat()
        far = (today + datetime.timedelta(days=8)).isoformat()
        for verb in ("block", "defer"):
            args = ("task", verb, "T-0001", "needs the key", "--until")
            before = c.find_brief(self.p, "T-0001").render()
            failed = self.fm(*args, far, check=False)
            self.assertNotEqual(failed.returncode, 0)
            for kind in deferral.KINDS:
                self.assertIn(kind, failed.stderr + failed.stdout)
            self.assertEqual(c.find_brief(self.p, "T-0001").render(), before)
            for condition in (near, "closed T-2", "usage under 60", "match", "exists a  b"):
                self.fm(*args, condition)
                self.assertEqual(c.find_brief(self.p, "T-0001").meta.get("revisit"), condition)

    def test_both_help_pages_describe_the_same_conditions(self):
        for action in ("defer", "block"):
            help_text = " ".join(self.fm("task", action, "--help").stdout.split())
            for kind in deferral.KINDS:
                self.assertIn(kind, help_text)
            self.assertIn("7 days", help_text)


class Due(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        for n in range(2):
            self.fm("task", "new", f"Task {n}", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "do it")

    def today(self):
        return datetime.date.today().isoformat()

    def test_closed_is_due_once_every_named_task_is_done_or_dropped(self):
        cond = "closed T-0001,T-0002"
        self.assertFalse(deferral.due(self.repo, cond))
        self.fm("task", "drop", "T-0001", "--reason", "no longer needed")
        self.assertFalse(deferral.due(self.repo, cond), "one still open")
        self.assertTrue(deferral.due(self.repo, "closed T-0001"))
        self.assertTrue(deferral.due(self.repo, "closed T-1"))
        self.fm("task", "drop", "T-0002", "--reason", "no longer needed")
        self.assertTrue(deferral.due(self.repo, cond))
        self.assertTrue(c.deferral_due(self.repo, cond, self.today()), "core.deferral_due delegates the kind")

    def test_an_archived_task_counts_closed_and_an_unknown_one_does_not(self):
        p = c.find_project(self.repo)
        self.assertFalse(deferral.due(self.repo, "closed T-0009"))
        os.makedirs(os.path.join(p.dir, "archive"), exist_ok=True)
        open(os.path.join(p.dir, "archive", "T-0009-old.md"), "w").close()
        self.assertTrue(deferral.due(self.repo, "closed T-0009"))
        self.assertTrue(c.deferral_due(self.repo, "closed T-9", self.today()))

    def test_usage_under_is_due_only_on_a_fresh_reading_below_the_number(self):
        for reading, want in (({"seven_day": {"used": 42.0, "resets_at": 9e9}}, True),
                              ({"seven_day": {"used": 60.0, "resets_at": 9e9}}, False),
                              ({"seven_day": {"used": 80.0, "resets_at": 9e9}}, False), ({}, False)):
            with mock.patch.object(sbudget, "forecast", return_value=reading):
                self.assertEqual(deferral.due(self.repo, "usage under 60"), want, reading)
                self.assertEqual(c.deferral_due(self.repo, "usage under 60", self.today()), want)

    def test_match_is_never_due_by_itself(self):
        self.assertFalse(deferral.due(self.repo, "match rate limit"))
        self.assertFalse(c.deferral_due(self.repo, "match rate limit", self.today()))
        self.assertTrue(deferral.handles("match rate limit"))
        self.assertTrue(deferral.handles("match"))
        self.assertFalse(c.deferral_due(self.repo, "match", self.today()))

    def test_next_offers_a_condition_and_a_closed_brief_is_seen_by_its_short_id(self):
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0002")
        b.meta["status"] = "done"
        c.save_brief(p, b)
        self.fm("task", "defer", "T-0001", "later", "--until", "closed T-2")
        self.assertIn("--until <condition>", self.fm("next").stdout)

    def test_unusable_or_expired_readings_wait(self):
        for reading in ({"used": False}, {"used": -1}, {"used": 50, "resets_at": 1000}, {"used": "50"}):
            with mock.patch.object(sbudget, "forecast", return_value={"seven_day": reading}):
                self.assertFalse(deferral.due(self.repo, "usage under 60", now=1001))

    def test_the_old_kinds_are_not_this_modules_answer(self):
        self.assertFalse(deferral.handles("2026-01-01"))
        self.assertFalse(deferral.due(self.repo, "installed git"))
        self.assertTrue(c.deferral_due(self.repo, "installed git", self.today()))


if __name__ == "__main__":
    unittest.main()
