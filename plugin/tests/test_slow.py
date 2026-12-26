"""T-10234: `sampo slow [ID]`, the per-task answer to "why is it taking so long": the task's stage, its age in that stage
against the stage's median and p90 over the last 30 days, what blocks it and an ETA; with no id the open tasks past their
stage median, worst first. A scratch project, hand-written ledger events at pinned times (as test_flow_report does)."""
import contextlib
import io
import json
import os
import types
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import slow

NOW = "2026-11-25T12:00:00Z"
H = 3600


def at(hours_ago):
    return c.iso(c.parse_ts(NOW).timestamp() - hours_ago * H)


class Slow(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.addCleanup(lambda: os.environ.pop("FOREMAN_NOW", None))
        # three closed tasks fix the typical stage times: build median 1 h (p90 5.6 h), review median 2 h (p90 4 h),
        # land median 30 min, close median 10 min, wait median 10 min
        base = c.parse_ts("2026-11-20T01:00:00Z").timestamp()
        self.lane("T-0901", base, 600, 1800, 3600, 1800, 600)
        self.lane("T-0902", base, 600, 3600, 7200, 1800, 600)
        self.lane("T-0903", base, 600, 20000, 14400, 1800, 600)

    def ev(self, ts, event, task=None, data=None):
        os.environ["FOREMAN_NOW"] = ts
        try:
            c.log_event(self.p, event, task=task, data=data or {})
        finally:
            os.environ.pop("FOREMAN_NOW", None)

    def lane(self, tid, made, *gaps):
        t, stamps = made, []
        for g in (0,) + gaps:
            t += g
            stamps.append(c.iso(t))
        names = ("task_new", "focus", "builder_mark", "accepted", "lane_landed", "task_done")
        for name, ts in zip(names, stamps):
            self.ev(ts, name, tid, {"returned": True} if name == "builder_mark" else {})

    def new(self, title, made):
        """An open task whose task_new is stamped `made` (an iso time); returns its id."""
        got = self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "do it",
                      "--json", env={"FOREMAN_NOW": made})
        return json.loads(got.stdout)["id"]

    def mark(self, tid, **when):
        for name, ts in when.items():
            self.ev(ts, name, tid, {"returned": True} if name == "builder_mark" else {})

    def meta(self, tid, **kv):
        b = c.find_brief(self.p, tid)
        b.meta.update(kv)
        c.save_brief(self.p, b)

    def row(self, tid):
        return json.loads(self.fm("slow", tid, "--json", env={"FOREMAN_NOW": NOW}).stdout)

    def seed(self):
        a = self.new("Build slowly", at(5))  # focused 3 h ago: three times the build median, under its p90
        self.mark(a, focus=at(3))
        b = self.new("Parked lane", at(6))  # returned 1 h ago, its last merge conflicted
        self.mark(b, focus=at(5), builder_mark=at(1))
        self.meta(b, lane_stop=f"conflict {at(0.5)} src/x.py", lane="/nowhere/lane")
        d = self.new("Past p90 in review", at(9))  # returned 5 h ago: past the review p90 of 4 h
        self.mark(d, focus=at(8), builder_mark=at(5))
        self.meta(d, changes_asked="lane-pilot", pilot_reason="the new test asserts nothing")
        e = self.new("No marks", "2026-01-01T00:00:00Z")  # its task_new is before the ledger window: no mark at all
        self.meta(e, created=at(1))  # a brief that does not say it is that old, so the window is not widened for it
        return a, b, d, e

    def test_a_task_in_build_three_times_its_median_is_past_median(self):
        a, *_ = self.seed()
        r = self.row(a)
        self.assertEqual((r["id"], r["stage"], r["age_s"], r["median_s"], r["p90_s"]), (a, "build", 3 * H, H, 20000.0))
        self.assertEqual((r["x_median"], r["verdict"]), (3.0, "past median"))
        # the ETA is the later stages' medians (review 2 h, land 30 min, close 10 min): the build median is already spent
        self.assertEqual(r["eta_s"], 7200 + 1800 + 600)
        self.assertEqual(r["eta_at"], c.iso(c.parse_ts(NOW).timestamp() + 9600))
        text = self.fm("slow", a, env={"FOREMAN_NOW": NOW}).stdout
        for word in (a, "build", "3.0x", "past median", "ETA"):
            self.assertIn(word, text)

    def test_a_returned_lane_parked_by_lane_stop_names_that_stop_as_the_blocker(self):
        _, b, *_ = self.seed()
        r = self.row(b)
        self.assertEqual((r["stage"], r["verdict"]), ("review", "normal"))
        self.assertIn("conflict", r["blocker"])
        self.assertIn("src/x.py", r["blocker"])
        self.assertIn("conflict", self.fm("slow", b, env={"FOREMAN_NOW": NOW}).stdout)

    def test_t14807_a_lease_park_is_named_as_a_lease_not_a_red_land(self):
        _, b, *_ = self.seed()
        self.meta(b, lane_stop=f"refused {at(0.5)} leased")
        blocker = self.row(b)["blocker"]
        self.assertIn("tried again at the next land: another builder's lease, or a merge git could not make", blocker)
        self.assertNotIn("red_after_merge", blocker)
        self.assertNotIn("recover", blocker)

    def test_a_task_past_p90_in_review_says_so_and_names_the_asked_changes(self):
        _, _, d, _ = self.seed()
        r = self.row(d)
        self.assertEqual((r["stage"], r["verdict"], r["p90_s"]), ("review", "past p90", 14400.0))
        self.assertIn("changes", r["blocker"])
        self.assertIn("asserts nothing", r["blocker"])
        self.assertIn("past p90", self.fm("slow", d, env={"FOREMAN_NOW": NOW}).stdout)

    def test_a_task_with_no_marks_says_unknown_and_guesses_nothing(self):
        *_, e = self.seed()
        r = self.row(e)
        self.assertEqual((r["stage"], r["verdict"]), (None, "unknown"))
        for k in ("age_s", "x_median", "eta_s", "eta_at", "median_s"):
            self.assertIsNone(r[k], k)
        self.assertIn("unknown", self.fm("slow", e, env={"FOREMAN_NOW": NOW}).stdout)

    def test_json_carries_the_same_keys_for_every_verdict(self):
        a, b, d, e = self.seed()
        keys = [set(self.row(t)) for t in (a, b, d, e)]
        self.assertTrue(all(k == keys[0] for k in keys), keys)
        for k in ("id", "title", "status", "stage", "since", "age_s", "median_s", "p90_s", "n", "x_median", "verdict",
                  "blocker", "eta_s", "eta_at"):
            self.assertIn(k, keys[0])
        listed = json.loads(self.fm("slow", "--json", env={"FOREMAN_NOW": NOW}).stdout)
        self.assertEqual(set(listed["tasks"][0]), keys[0])
        self.assertEqual(self.row(a)["flame"], [])
        self.assertTrue(all(r["flame"] is None for r in listed["tasks"]))

    def test_no_id_lists_the_open_tasks_past_their_median_worst_first(self):
        a, b, d, e = self.seed()
        listed = json.loads(self.fm("slow", "--json", env={"FOREMAN_NOW": NOW}).stdout)
        # build 3.0x, review 2.5x; the parked lane (0.5x) and the task with no marks are not past a median
        self.assertEqual([r["id"] for r in listed["tasks"]], [a, d])
        self.assertEqual(listed["stages"]["build"]["median_s"], H)
        text = self.fm("slow", env={"FOREMAN_NOW": NOW}).stdout
        self.assertLess(text.index(a), text.index(d))
        self.assertNotIn(b, text)

    def test_a_closed_task_and_an_unknown_id_are_answered_not_raised(self):
        self.seed()
        r = self.row("T-0901")
        self.assertEqual((r["stage"], r["verdict"]), (None, "closed"))
        got = self.fm("slow", "T-7777", check=False, env={"FOREMAN_NOW": NOW})
        self.assertEqual(got.returncode, 1)
        self.assertIn("T-7777", got.stdout + got.stderr)
        self.assertNotIn("Traceback", got.stdout + got.stderr)

    def test_the_stage_is_the_one_the_latest_mark_starts_even_for_a_reopened_task(self):
        t = c.parse_ts(NOW).timestamp()
        marks = {"task_new": t - 9 * H, "focus": t - 8 * H, "builder_mark": t - 7 * H, "accepted": t - 6 * H,
                 "lane_landed": t - 5 * H, "task_done": t - 4 * H}
        self.assertEqual(slow.stage_of(marks), (None, t - 4 * H))  # closed
        marks["focus"] = t - 3 * H  # reopened and focused again: the open task is in build, not closed
        self.assertEqual(slow.stage_of(marks), ("build", t - 3 * H))
        self.assertEqual(slow.stage_of({}), (None, None))
        self.assertEqual(slow.stage_of({"task_new": t - H}), ("wait", t - H))

    def test_a_project_with_no_history_names_the_stage_and_age_and_no_eta(self):
        # no closed task: no median, so no verdict and no ETA: the age alone is said
        fresh = self.new("Alone", at(2))
        os.environ["FOREMAN_NOW"] = NOW
        try:
            r = slow.report(self.p, [fresh], days=0.001)[0]  # a window with no closed task in it
        finally:
            os.environ.pop("FOREMAN_NOW", None)
        self.assertEqual((r["stage"], r["verdict"], r["median_s"], r["eta_s"]), ("wait", "no typical", None, None))
        self.assertEqual(r["age_s"], 2 * H)

    def test_a_ledger_that_cannot_be_read_is_said_not_reported_as_nothing_slow(self):
        args = types.SimpleNamespace(id=None, days=30, json=False, project=self.p.slug)
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(slow.flowreport, "stage_marks", side_effect=OSError("disk gone")), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = slow.cmd_slow(args)
        self.assertEqual(code, 1)
        self.assertIn("disk gone", err.getvalue())
        self.assertNotIn("No open task", out.getvalue())

    def test_a_window_that_is_not_a_usable_number_falls_back_instead_of_reading_nothing(self):
        a = self.new("Build slowly", at(5))
        self.mark(a, focus=at(3))
        for days in ("inf", "nan", "1e12"):
            r = json.loads(self.fm("slow", a, "--days", days, "--json", env={"FOREMAN_NOW": NOW}).stdout)
            self.assertEqual((r["stage"], r["median_s"]), ("build", H), days)

    def test_an_open_task_older_than_the_lookback_still_has_its_stage(self):
        old = self.new("Ancient", at(24 * 200))
        self.mark(old, focus=at(24 * 199))
        self.assertEqual((self.row(old)["stage"], self.row(old)["age_s"]), ("build", 24 * 199 * H))


if __name__ == "__main__":
    import unittest
    unittest.main()
