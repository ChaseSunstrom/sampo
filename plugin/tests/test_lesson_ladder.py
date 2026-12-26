"""K10 (recurrence batch 6): a lesson names its detector, and one that keeps recurring without one climbs to a FIX."""
import json
import os
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import recall


class LessonEvidence(unittest.TestCase):
    """T-14686: use the actual focus and tripwire event formats, with no real project or captures."""
    source, viewer = "T-0001", "T-0002"
    before, shown, later = "2030-01-01T00:00:00Z", "2030-01-02T00:00:00Z", "2030-01-03T00:00:00Z"
    sig = "valueerror: bad field"

    def setUp(self):
        self.p = SimpleNamespace(dir="/fixture", slug="fixture")
        self.text = "guard field parsing in plugin/tests/test_parse.py"
        self.brief = SimpleNamespace(id=self.source, status="done", title="parse", meta={"updated": self.before},
                                     section=lambda name: self.text if name == "Lessons" else "")
        self.focus, self.trips, self.failures = [], [], []
        for target, result in (("sampo.core.ledger_tail", self.focus), ("sampo.recall.retired_lessons", {})):
            self.enterContext(mock.patch(target, return_value=result))
        self.loads = self.enterContext(mock.patch.object(c, "load_briefs", return_value=[self.brief]))
        self.enterContext(mock.patch.object(c, "tail_jsonl", side_effect=lambda path, n:
                                            self.trips if path.endswith("events.jsonl") else self.failures))
        self.capture = self.enterContext(mock.patch("sampo.eco.capture_once", return_value=(None, False)))

    def trip(self, viewer, lesson="T-0001.1", at=shown):
        self.trips.append(dict(kind="lesson_shown", task=self.source, project=self.p.slug, file="parse.py",
                               lesson=lesson, viewer=viewer, ts=at))

    def failure(self, task, at, sig=sig, file="parse.py"):
        self.failures.append(dict(task=task, sig=sig, at=at, file=file))

    def rows(self):
        return recall.lessons(self.p, briefs=[self.brief], failures=self.failures)

    def test_routine_messages_do_not_file_lesson_fixes_or_scan_the_archive(self):
        self.trip(self.viewer)
        for sig in ("command timed out after 0m 0s", "t-0: logged.", "missing file"):
            self.failure(self.source, self.before, sig, "")
            self.failure(self.viewer, self.later, sig, "")
        self.assertEqual(recall.lesson_ladder(self.p, review=True), [])
        self.capture.assert_not_called()
        self.loads.assert_not_called()
        self.assertEqual(self.rows()[0]["recurred"], [])
        self.assertIsNone(self.rows()[0]["score"], "no specific source failure to judge")

    def test_the_same_failure_text_in_another_file_is_not_the_same_cause(self):
        self.trip(self.viewer)
        self.failure(self.source, self.before)
        self.failure(self.viewer, self.later, file="build.py")
        self.assertEqual(self.rows()[0]["recurred"], [])
        self.failure(self.viewer, self.later)
        self.assertEqual(self.rows()[0]["recurred"], [self.viewer])

    def test_a_tripwire_shown_to_one_task_cannot_explain_another_tasks_failure(self):
        self.trip(self.viewer)
        self.failure(self.source, self.before)
        self.failure("T-0003", self.later)
        self.failure(self.viewer, self.before)
        recall.lesson_ladder(self.p, review=True)
        self.capture.assert_not_called()
        self.failure(self.viewer, self.later)
        recall.lesson_ladder(self.p, review=True)
        self.capture.assert_called_once()
        self.assertIn("in T-0002 after", self.capture.call_args.args[1])

    def test_each_viewer_has_its_own_first_show_for_just_the_lesson_it_saw(self):
        self.text += "\nquote fields containing commas"
        self.trip("T-0003")
        self.trip(self.viewer, at=self.later)
        self.focus.append(dict(event="lesson_shown", task=self.viewer, ts=self.shown,
                               data=dict(of=self.source, via="focus", lesson="T-0001.2")))
        self.failure(self.source, self.before)
        self.failure(self.viewer, self.later)  # too early for .1, after .2
        a, b = self.rows()
        self.assertEqual((a["shown"], a["recurred"]), (2, []))
        self.assertEqual((b["shown"], b["recurred"]), (1, [self.viewer]))
        recall.lesson_ladder(self.p, review=True)
        self.capture.assert_called_once()
        self.assertEqual(self.capture.call_args.kwargs["key"], "lesson-ladder T-0001.2")

    def test_a_missing_viewer_or_delivery_time_is_not_evidence_against_a_lesson(self):
        self.trip(None)
        self.trip(self.viewer, at=None)
        self.failure(self.source, self.before)
        self.failure(self.viewer, self.later)
        row, = self.rows()
        self.assertEqual((row["shown"], row["recurred"], row["score"]), (2, [], None))

    def test_do_not_guess_a_sibling_for_a_legacy_show_or_use_an_empty_focus_id(self):
        self.text += "\nquote fields"
        self.focus.append(dict(event="lesson_shown", task=self.viewer, ts=self.shown,
                               data=dict(of=self.source, via="focus")))
        self.trip(self.viewer, lesson="")
        self.failure(self.source, self.before)
        self.failure(self.viewer, self.later)
        self.assertEqual([(r["shown"], r["score"]) for r in self.rows()], [(0, None), (0, None)])

    def test_legacy_anonymous_shows_do_not_override_a_known_recipient(self):
        self.focus.append(dict(event="lesson_shown", ts=self.before, data=dict(of=self.source, via="focus")))
        self.trip(self.viewer)
        self.failure(self.source, self.before)
        self.failure("T-0003", self.later)
        self.assertEqual(self.rows()[0]["recurred"], [])

    def test_ignore_a_post_delivery_failure_of_the_source_and_invalid_delivery_evidence(self):
        self.trip(self.viewer)
        self.failure(self.source, self.later)
        self.failure(self.viewer, self.later)
        self.assertEqual(self.rows()[0]["recurred"], [])
        self.trips.clear()
        self.trip(self.viewer, lesson=[])
        self.trip(self.viewer, at="0")
        self.failure(self.source, self.before)
        self.assertEqual(self.rows()[0]["recurred"], [])

    def test_an_unshown_post_close_match_stays_visible_but_cannot_trigger_review(self):
        self.failure(self.source, self.shown)
        self.failure(self.viewer, self.later)
        row, = self.rows()
        self.assertEqual((row["shown"], row["recurred"], row["score"]), (0, [self.viewer], None))
        recall.lesson_ladder(self.p, review=True)
        self.capture.assert_not_called()


class LessonLadder(ForemanTestCase):
    SHOWN, LATER = "2030-01-01T00:00:00Z", "2030-02-01T00:00:00Z"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def new(self, title):
        return json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", f"{title} works :: true",
                                  "--step", "do it", "--json").stdout)["id"]

    def finish(self, tid, lesson, sig):
        self.fm("focus", tid)
        self.fm("task", "step", tid, "done", "1", "--evidence", "true", "ok")
        self.fm("task", "ac", tid, "check", "1", "--evidence", "true", "ok")
        for lens in ("self", "intent", "edge"):
            self.fm("task", "audit", tid, lens, "x", "ok")
        self.fm("task", "set", tid, "--section", "Docs impact", "--text", "none: test")
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture")
        self.fm("task", "done", tid, "--lesson", lesson)
        self.log_failure(tid, sig, "2029-01-01T00:00:00Z")  # the failure the lesson was written after (before any show)

    def log_failure(self, tid, sig, at):
        rec = {"sig": sig, "task": tid, "at": at, "file": "x.py"}
        c.append_line(os.path.join(self.p.dir, "failures.jsonl"), json.dumps(rec) + "\n")

    def shown(self, tid):
        c.log_event(self.p, "lesson_shown", data={"of": tid, "via": "focus"}, ts=self.SHOWN)

    def caps(self):
        return [b for b in c.load_briefs(self.p, include_archive=True) if b.title.startswith("Lesson without a detector")]

    def test_doctor_shares_the_replay_limit_even_when_all_attempts_join(self):
        from sampo import doctor, eco
        for i in range(recall.REPLAY_CAP):
            for t in ("T-0911", "T-0912", "T-0913"):
                self.log_failure(t, f"tool{'x' * i}: cannot open file for reading", self.LATER)
        rows = [{"id": "T-0911.1", "text": "retry with backoff", "score": "recurred"}] * 5
        with mock.patch.object(recall, "lessons", return_value=rows) as scan, \
                mock.patch.object(doctor, "recent_hook_errors", return_value=[]), \
                mock.patch.object(eco, "capture_once", return_value=(mock.Mock(section=lambda name: ''), False)) as calls, \
                mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as loads:
            doctor.feed_self_failures(self.p, [], "fixture")
            self.assertEqual(calls.call_count, recall.REPLAY_CAP)
            scan.assert_not_called()
            loads.assert_not_called()
            doctor.feed_self_failures(self.p, [], "fixture")
            self.assertEqual(calls.call_count, recall.REPLAY_CAP + 1, "one attempt per lesson even if joined")

    def test_no_repeated_signature_needs_no_archive_read(self):
        self.log_failure("T-0911", "missing file", self.LATER)
        with mock.patch.object(c, "load_briefs") as loads:
            with mock.patch.object(recall, "lessons") as score:
                self.assertEqual(recall.lesson_ladder(self.p, review=True), [])
                score.assert_not_called()
            loads.assert_not_called()

    def test_doctor_bounds_new_fix_attempts_and_skips_retired_or_empty_lessons(self):
        for t in ("T-0911", "T-0912"):
            self.log_failure(t, "missing file", self.LATER)
        from sampo import doctor, eco
        rows = [{"id": f"T-10{i:02d}.1", "text": "retry with backoff", "score": "recurred"}
                for i in range(recall.REPLAY_CAP + 2)]
        rows += [dict(rows[0], id="T-0001.1", retired="obsolete"), dict(rows[0], id="T-0002.1", text="none")]
        with mock.patch.object(recall, "lessons", return_value=rows), \
                mock.patch.object(doctor, "recent_hook_errors", return_value=[]), \
                mock.patch.object(eco, "capture_once", wraps=eco.capture_once) as captures:
            counts = [len(doctor.feed_self_failures(self.p, [], "fixture")) for _ in range(3)]
        self.assertEqual(counts, [recall.REPLAY_CAP, 2, 0])
        self.assertEqual(captures.call_count, recall.REPLAY_CAP + 2, "do not replay an already filed lesson")

    def test_a_lesson_names_its_detector_when_a_test_a_verb_or_a_file_guards_it(self):
        self.assertTrue(recall.detector_of("retry with backoff, guarded by Recurring in plugin/tests/test_recall.py"))
        self.assertTrue(recall.detector_of("run sampo doctor and read the result before a land"))
        self.assertEqual(recall.detector_of("retry the token refresh with backoff"), "", "prose alone names no detector")

    def test_a_recurred_lesson_with_no_detector_climbs_to_one_fix_once(self):
        a = self.new("Fix login timeout")
        self.finish(a, "retry the token refresh with backoff", sig="assertionerror: 1 != 2")
        self.shown(a)
        self.log_failure(self.new("Retry again"), "assertionerror: 1 != 2", self.LATER)  # the recurrence
        made = recall.lesson_ladder(self.p)
        self.assertEqual(len(made), 1, "the lesson recurred after it was shown and names no detector")
        self.assertEqual(self.caps()[0].meta["type"], "FIX")
        self.assertIn(f"{a}.1", self.caps()[0].title)
        self.assertEqual(recall.lesson_ladder(self.p), [], "once per lesson, not once per call")

    def test_a_recurred_lesson_with_a_detector_climbs_nowhere(self):
        a = self.new("Fix login timeout")
        self.finish(a, "retry with backoff, guarded by plugin/tests/test_recall.py", sig="assertionerror: 1 != 2")
        self.shown(a)
        self.log_failure(self.new("Retry again"), "assertionerror: 1 != 2", self.LATER)  # the recurrence
        self.assertEqual(recall.lesson_ladder(self.p), [])
        self.assertEqual(self.caps(), [])

    def test_a_detector_review_shares_the_score_pass_and_never_retires_the_lesson(self):
        from sampo import doctor
        a = self.new("Handle timeout")
        self.finish(a, "retry, guarded by plugin/tests/test_recall.py", sig="timeout")
        self.shown(a)
        other = self.new("Retry")
        self.log_failure(other, "timeout", self.LATER)
        with mock.patch.object(doctor, "recent_hook_errors", return_value=[]), \
                mock.patch.object(recall, "lessons", wraps=recall.lessons) as score:
            made = doctor.feed_self_failures(self.p, [], "fixture")
            self.assertEqual(len(made), 1)
            self.assertEqual(score.call_count, 1)
            self.assertEqual(doctor.feed_self_failures(self.p, [], "again"), [])
        row = next(b for b in c.load_briefs(self.p) if b.id == made[0])
        self.assertIn(f"Reword or retire lesson {a}.1", row.title)
        self.assertIn(other, row.title)
        self.assertEqual(row.meta["trigger"], "lesson-review")
        self.assertEqual(recall.retired_lessons(self.p), {})

    def test_reviews_are_daily_and_the_filing_lock_rechecks_another_writer(self):
        from sampo import eco
        for t in ("T-0001", "T-0002"):
            self.log_failure(t, "timeout", self.LATER)
        row = dict(id="T-0001.1", text="run sampo doctor", shown=1, recurred=["T-0002"], score="recurred")
        with mock.patch.object(recall, "lessons", return_value=[row, dict(row, id="T-0001.2")]), \
                mock.patch.object(eco, "capture_once", wraps=eco.capture_once) as captures:
            first, = recall.lesson_ladder(self.p, review=True)
            self.assertEqual(recall.lesson_ladder(self.p, review=True), [])
            self.assertEqual(captures.call_count, 1)
            joined, new = eco.capture_once(self.p, "Another review", "FIX", "discovered",
                                           trigger="lesson-review", key="other", one_per_day=True)
            self.assertFalse(new)
            self.assertEqual(joined.id, first)
            b = next(b for b in c.load_briefs(self.p) if b.id == first)
            b.meta["created"] = "2001-01-01T00:00:00Z"
            c.save_brief(self.p, b)
            second, = recall.lesson_ladder(self.p, review=True)
            self.assertNotEqual(first, second)
            self.assertIn("T-0001.2", captures.call_args.args[1])

    def test_no_detector_fixes_have_priority_even_if_a_review_appears_first(self):
        from sampo import eco
        for t in ("T-0001", "T-0002"):
            self.log_failure(t, "timeout", self.LATER)
        row = dict(id="T-0001.1", text="run sampo doctor", shown=1, recurred=["T-0002"], score="recurred")
        rows = [row, dict(row, id="T-0001.2", text="retry with backoff")]
        with mock.patch.object(recall, "lessons", return_value=rows), \
                mock.patch.object(eco, "capture_once", return_value=(None, False)) as capture, \
                mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as loads:
            self.assertEqual(recall.lesson_ladder(self.p, limit=1, review=True), [])
            loads.assert_called_once_with(self.p, include_archive=True)
            self.assertEqual(capture.call_count, 1)
            self.assertEqual(capture.call_args.kwargs["trigger"], "lesson-ladder")

    def test_reviews_skip_ineffective_evidence_and_legacy_filings(self):
        from sampo import eco
        for t in ("T-0001", "T-0002"):
            self.log_failure(t, "timeout", self.LATER)
        row = dict(id="T-0001.1", text="run sampo doctor", shown=1, recurred=["T-0002"], score="recurred")
        self.fm("capture", "Reword or retire lesson T-0001.1: prior review", "--source", "discovered")
        old = next(b for b in c.load_briefs(self.p) if b.title.startswith("Reword or retire"))
        old.meta["created"] = "2001-01-01T00:00:00Z"
        c.save_brief(self.p, old)
        rows = [row, dict(row, id="T-0001.2", retired="merged"), dict(row, id="T-0001.3", score="effective"),
                dict(row, id="T-0001.4", score=None), dict(row, id="T-0001.5", recurred=["other text"])]
        with mock.patch.object(recall, "lessons", return_value=rows), mock.patch.object(eco, "capture_once") as capture:
            self.assertEqual(recall.lesson_ladder(self.p, review=True), [])
            capture.assert_not_called()

    def test_a_lesson_that_never_recurred_climbs_nowhere(self):
        a = self.new("Fix export quoting")
        self.finish(a, "csv module handles quoting", sig="valueerror: bad field")
        self.shown(a)
        self.assertEqual(recall.lesson_ladder(self.p), [])
