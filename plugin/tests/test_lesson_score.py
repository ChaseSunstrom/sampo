"""T-8640: lessons and playbook steps are measured and pruned. Each lesson shown is recorded against the task that saw it;
sampo lessons score sets its one-shot rate with it shown against without, flags the ones with no effect and retires
only those; playbook steps get a follow rate over the tasks that loaded their book."""
import json
import os
import time
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase
from test_playbook_machinery import put

from sampo import core as c
from sampo import hooks, playbooks as pb, recall

BODY = ("Use when the widget parser stalls on large inputs.\n\n## The procedure\n\n1. Profile the parser warmup.\n"
        "2. Check the cache invalidation keys.\n3. Measure the parser again after the change.\n")


class Seen(ForemanTestCase):
    """Focus and edit tripwires record which lesson each viewing task saw; a task shown nothing is a no-lesson task."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def new(self, title):
        return json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", f"{title} works :: true",
                                  "--step", "do it", "--json").stdout)["id"]

    def finish(self, tid, lesson, files=()):
        self.fm("focus", tid)
        if files:
            self.fm("task", "set", tid, "--section", "Files touched", "--text", "\n".join(f"- {f}" for f in files))
        self.fm("task", "step", tid, "done", "1", "--evidence", "true", "ok")
        self.fm("task", "ac", tid, "check", "1", "--evidence", "true", "ok")
        for lens in ("self", "intent", "edge"):
            self.fm("task", "audit", tid, lens, "x", "ok")
        self.fm("task", "set", tid, "--section", "Docs impact", "--text", "none: test")
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: fixture")
        self.fm("task", "done", tid, "--lesson", lesson)

    def seen(self, task):
        return [e.get("data") or {} for e in c.ledger_tail(self.p, 500, kinds=("lesson_seen",))
                if e.get("event") == "lesson_seen" and e.get("task") == task]

    def test_focus_records_the_lesson_each_viewing_task_saw(self):
        old = self.new("Fix login flake on retry")
        self.finish(old, "retry the login token refresh once before failing")
        fresh = self.new("Fix login flake again")
        self.fm("focus", fresh)
        self.assertEqual(self.seen(fresh), [{"lessons": [f"{old}.1"], "via": "focus"}])

    def test_a_task_shown_nothing_is_recorded_as_a_no_lesson_task(self):
        lone = self.new("Rename the zebra colour constant")
        self.fm("focus", lone)
        self.assertEqual(self.seen(lone), [{"lessons": [], "via": "focus"}])

    def test_edit_tripwire_records_the_viewing_task_with_its_lesson(self):
        old = self.new("Fix login flake on retry")
        rel = "plugin/lib/login.py"
        self.finish(old, "retry the login token refresh once before failing", files=[rel])
        recall.write_tripwires(self.p)  # the index is written from the finished task's Files touched
        self.assertIsNotNone(recall.tripwire(self.p, rel))
        path = os.path.join(self.repo, rel)
        pl = {"tool_name": "Edit", "tool_input": {"file_path": path}, "session_id": "sess-seen"}
        act = types.SimpleNamespace(id="T-9999")
        note = hooks._tripwire_note(pl, self.p, act)
        self.assertIsNotNone(note)
        with open(os.path.join(c.state_dir(), "events.jsonl"), encoding="utf-8") as events:
            rows = [json.loads(x) for x in events if '"lesson_shown"' in x]
        self.assertEqual([r.get("viewer") for r in rows], ["T-9999"], rows)
        self.assertEqual([r.get("lesson") for r in rows], [f"{old}.1"], rows)


class Measured(ForemanTestCase):
    """Shared by the score tests: briefs with lessons, and ledger rows that say which task saw which lesson and how
    each task closed."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def new(self, title, step="do it"):
        return json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", f"{title} works :: true",
                                  "--step", step, "--json").stdout)["id"]

    def finish(self, tid, lesson):
        Seen.finish(self, tid, lesson)

    def view(self, task, lessons):
        c.log_event(self.p, "lesson_seen", task=task, data={"lessons": list(lessons), "via": "focus"})

    def close(self, task, first_pass):
        c.log_event(self.p, "finish", task=task, data={"failed": not first_pass})

    def cohort(self, lesson, with_pass, with_n, without_pass, without_n, base):
        """with_n tasks (ids from base) that saw lesson, with_pass of them closed on the first finish; without_n more
        (ids from base + 500) that saw none, without_pass of them closed on the first finish."""
        for i in range(with_n):
            t = f"T-{base + i}"
            self.view(t, [lesson])
            self.close(t, i < with_pass)
        for i in range(without_n):
            t = f"T-{base + 500 + i}"
            self.view(t, [])
            self.close(t, i < without_pass)

    def score(self, *words):
        return json.loads(self.fm("lessons", "score", "--json", *words, check=False).stdout)


class Score(Measured):
    """sampo lessons score: one-shot rate with a lesson shown and without, the gap, review rounds, and the flag."""

    def test_score_survives_a_busy_week_and_retained_rotations(self):
        import gzip
        from pathlib import Path
        from sampo import outcomes
        lesson = "T-6123.1"
        day = "2026-01-01T00:00:00Z"
        archive = Path(self.p.dir, "archive")
        archive.mkdir(exist_ok=True)

        def event(name, tid, data):
            return json.dumps(dict(ts=day, event=name, task=tid, data=data)) + "\n"

        with (archive / "ledger-2026-01.jsonl").open("w") as f:
            f.write(event("lesson_seen", "T-7101", {"lessons": [lesson]}))
            f.write(event("gate_refused", "T-7101", {"gate": "verify"}))
            f.write(event("changes_asked", "T-7101", {}))
            f.write(event("finish", "T-7101", {"failed": True}))
        logs = Path(c.state_dir(), "logs")
        logs.mkdir(exist_ok=True)
        with gzip.open(logs / "events-20260101-000000.jsonl.gz", "wt") as f:
            f.write(json.dumps(dict(ts=day, kind="lesson_shown", project=self.p.slug, task="T-6123",
                                    viewer="T-7102", lesson=lesson)) + "\n")
        self.close("T-7102", True)
        self.view("T-7103", [])
        self.close("T-7103", True)
        with open(c.ledger_files(self.p)[-1], "ab") as f:
            f.write(b'{"event":"other"}\n' * 50001)
        self.close("T-7101", True)
        self.assertFalse(outcomes._first_finish(self.p)["T-7101"], "a later success must not replace the first result")
        scored = recall.lesson_score(self.p, [{"id": lesson, "text": "check"}])
        row, = scored["lessons"]
        self.assertEqual((row["views"], row["with"], row["control"], row["without"]), (2, .5, 1, 1.0))
        self.assertEqual((row["rounds"], row["refused_with"], row["status"]), (.5, .5, "too few"))
        self.assertTrue(recall._week_record(self.p, scored))
        with open(c.ledger_files(self.p)[-1], "ab") as f:
            f.write(b'{"event":"other"}\n' * 501)
        self.assertFalse(recall._week_record(self.p, scored))

    def test_control_only_while_live_and_a_late_view_cannot_explain_a_previous_finish(self):
        lid = "T-6123.1"

        def day(n):
            return f"2026-01-{n:02d}T00:00:00Z"

        with open(c.ledger_files(self.p)[-1], "a") as f:
            def event(n, name, tid, **data):
                f.write(json.dumps(dict(ts=day(n), event=name, task=tid, data=data)) + "\n")

            event(1, "lesson_seen", "T-8001", lessons=[])
            event(2, "finish", "T-8001", failed=True)
            event(4, "lesson_seen", "T-8002", lessons=[])
            event(5, "finish", "T-8002", failed=True)
            event(6, "lesson_seen", "T-8002", lessons=[lid])
            event(7, "lesson_retired", None, lesson=lid)
            event(8, "lesson_seen", "T-8003", lessons=[])
            event(9, "finish", "T-8003", failed=True)
            event(10, "lesson_unretired", None, lesson=lid)
            event(11, "lesson_seen", "T-8004", lessons=[lid])
            event(12, "finish", "T-8004", failed=False)
        row, = recall.lesson_score(self.p, [dict(id=lid, text="check", available=day(3))])["lessons"]
        self.assertEqual((row["views"], row["with"], row["control"], row["without"]), (1, 1.0, 1, 0.0))

    def test_same_second_ledger_order_and_repeated_views_across_retirement(self):
        source, lid = "T-6123", "T-6123.1"
        stamp = "2026-01-04T12:00:00Z"
        sections = {"Lessons": "- check retries", "Log": f"- {stamp} done"}
        brief = types.SimpleNamespace(id=source, status="done", section=lambda name: sections.get(name, ""),
                                      meta={"updated": "2026-01-09T00:00:00Z"})

        def event(name, task=None, **data):
            c.log_event(self.p, name, task=task, ts=stamp, data=data)

        event("lesson_seen", "T-8101", lessons=[])
        event("task_done", source)
        event("finish", "T-8101", failed=True)  # too early to have seen the lesson
        event("lesson_seen", "T-8102", lessons=[lid, lid])
        event("lesson_retired", lesson=lid)
        event("lesson_seen", "T-8102", lessons=[])  # the earlier view still counts
        event("finish", "T-8102", failed=False)
        event("lesson_seen", "T-8103", lessons=[lid])  # while retired
        event("finish", "T-8103", failed=True)
        event("lesson_seen", "T-8104", lessons=[])
        event("lesson_unretired", lesson=lid)
        event("lesson_seen", "T-8104", lessons=[])
        event("finish", "T-8104", failed=True)
        event("lesson_seen", "T-8104", lessons=[lid])  # after the first attempt
        event("finish", "T-8104", failed=False)
        with mock.patch.object(c, "load_briefs", return_value=[brief]):
            row, = recall.lesson_score(self.p)["lessons"]
        self.assertEqual((row["views"], row["with"], row["control"], row["without"]), (1, 1.0, 1, 0.0))

    def test_live_controls_count_a_refocused_task_once_and_exclude_late_tripwires(self):
        lid = "T-6123.1"

        def day(n):
            return f"2026-01-{n:02d}T00:00:00Z"

        def event(n, name, tid, **data):
            c.log_event(self.p, name, task=tid, ts=day(n), data=data)

        event(1, "lesson_seen", "T-8201", lessons=[])
        event(1, "lesson_seen", "T-8202", lessons=[])
        event(2, "gate_refused", "T-8201")
        event(4, "lesson_seen", "T-8202", lessons=[])
        event(5, "lesson_seen", "T-8202", lessons=[])
        event(5, "plan_gate_refused", "T-8202")
        event(6, "finish", "T-8201", failed=False)
        event(6, "finish", "T-8202", failed=True)
        event(6, "finish", "T-8203", failed=False)
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            for n, task in ((4, "T-8203"), (6, "T-8202"), (7, "T-8201")):
                f.write(json.dumps(dict(ts=day(n), kind="lesson_shown", project=self.p.slug, task="T-6123",
                                        viewer=task, lesson=lid)) + "\n")
        row, = recall.lesson_score(self.p, [dict(id=lid, text="check", available=day(3))])["lessons"]
        self.assertEqual((row["views"], row["with"], row["control"], row["without"]), (1, 1.0, 1, 0.0))
        self.assertEqual((row["refused_with"], row["refused_without"]), (0, 1))

    def test_coverage_explains_zero_judgments_without_guessing_missing_viewers(self):
        from sampo import lessonscore
        a, b, legacy = "T-6123.1", "T-6123.2", "T-6123.3"
        rows = [dict(id=lid, text="check") for lid in (a, b, legacy)]
        self.view("T-8301", [a])
        self.close("T-8301", True)
        self.view("T-8302", [])
        self.close("T-8302", False)
        self.close("T-8303", True)
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            def trip(lid, **details):
                data = dict(ts="2026-01-01T00:00:00Z", kind="lesson_shown", project=self.p.slug,
                            task="T-6123", lesson=lid, session_id="same")
                f.write(json.dumps({**data, **details}) + "\n")

            trip(a, viewer="T-8301")  # also seen at focus
            trip(a, viewer="T-8303")
            trip(b, viewer="T-8303")
            trip(legacy)  # the shared session does not identify the viewer
            trip(legacy, viewer=None)
            trip(legacy, viewer="")
            trip(legacy, project="elsewhere")
        got = recall.lesson_score(self.p, rows)
        self.assertEqual((got["judged"], got["min_views"]), (0, 8))
        self.assertEqual(got["coverage"], dict(tripwires=6, tripwires_without_viewer=3, eligible_views=3,
                                               lessons_with_views=2, max_eligible_views=2))
        self.assertEqual([r["views"] for r in got["lessons"]], [2, 1, 0])
        text = lessonscore.render(got, [])
        self.assertIn("3 of 6 edit tripwires had no recorded viewing task", text)
        self.assertIn("3 eligible views across 2 of 3 lessons", text)
        self.assertIn("most viewed lesson had 2", text)
        self.assertIn("8 eligible views and 8 controls", text)

    def test_partial_hook_history_cannot_retire_a_lesson_or_fill_the_week(self):
        old = self.new("Fix login flake on retry")
        self.finish(old, "retry the login token refresh once before failing")
        lid = f"{old}.1"
        self.cohort(lid, with_pass=15, with_n=20, without_pass=15, without_n=20, base=8000)
        logs = os.path.join(c.state_dir(), "logs")
        os.makedirs(logs, exist_ok=True)
        with open(os.path.join(logs, "events-20260101-000000.jsonl"), "w") as f:
            f.write('{"kind":"lesson_shown",broken}\n')
        got = self.score("--retire-flagged")
        self.assertIn(lid, got["flagged"])  # otherwise enough data for a flat verdict
        self.assertEqual(got["history_skipped"], {"invalid_rows": 1})
        self.assertEqual(got["retired"], [])
        self.assertNotIn(lid, recall.retired_lessons(self.p))
        self.assertEqual(c.ledger_events(self.p, ("lesson_score",)), [])

    def test_score_prints_each_lessons_rates_gap_and_no_effect_flag(self):
        old = self.new("Fix login flake on retry")
        self.finish(old, "retry the login token refresh once before failing")
        self.cohort(f"{old}.1", with_pass=15, with_n=20, without_pass=15, without_n=20, base=8000)
        got = self.score()
        row = next(r for r in got["lessons"] if r["id"] == f"{old}.1")
        self.assertEqual((row["views"], row["with"], row["without"]), (20, 0.75, 0.75), row)
        self.assertEqual(row["gap"], 0.0)
        self.assertEqual(row["status"], "no effect")
        self.assertIn(f"{old}.1", got["flagged"])
        text = self.fm("lessons", "score", check=False).stdout
        self.assertEqual(got["coverage"]["max_eligible_views"], 20)
        self.assertIn("most viewed lesson had 20", text)
        self.assertIn("75%", text)
        self.assertIn("no effect", text)

    def test_a_lesson_with_fewer_views_than_the_minimum_is_too_few_to_judge(self):
        old = self.new("Fix login flake on retry")
        self.finish(old, "retry the login token refresh once before failing")
        self.cohort(f"{old}.1", with_pass=3, with_n=3, without_pass=0, without_n=12, base=8100)
        got = self.score()
        row = next(r for r in got["lessons"] if r["id"] == f"{old}.1")
        self.assertEqual(row["status"], "too few", row)  # a 100% vs 0% gap, but three views: never flagged
        self.assertNotIn(f"{old}.1", got["flagged"])
        self.assertIn(f"{old}.1", got["too_few"])

    def test_a_single_control_task_is_no_baseline_so_eight_views_are_too_few(self):
        old = self.new("Fix login flake on retry")
        self.finish(old, "retry the login token refresh once before failing")
        self.cohort(f"{old}.1", with_pass=8, with_n=8, without_pass=1, without_n=1, base=8800)
        row = next(r for r in self.score()["lessons"] if r["id"] == f"{old}.1")
        self.assertEqual(row["status"], "too few", row)  # 8 views all one-shot vs one control: gap 0, not "no effect"
        self.assertEqual(row["control"], 1)

    def test_a_flat_gap_on_eight_views_is_unclear_not_no_effect(self):
        old = self.new("Fix login flake on retry")
        self.finish(old, "retry the login token refresh once before failing")
        self.cohort(f"{old}.1", with_pass=8, with_n=8, without_pass=8, without_n=8, base=8900)
        got = self.score()
        row = next(r for r in got["lessons"] if r["id"] == f"{old}.1")
        self.assertEqual(row["status"], "unclear", row)
        self.assertNotIn(f"{old}.1", got["flagged"])  # never retired on eight views

    def test_a_gap_inside_the_noise_of_both_arms_is_unclear(self):
        old = self.new("Fix login flake on retry")
        self.finish(old, "retry the login token refresh once before failing")
        self.cohort(f"{old}.1", with_pass=6, with_n=8, without_pass=5, without_n=8, base=9000)  # 75% vs 62%: 2 SE ~ 46 pts
        row = next(r for r in self.score()["lessons"] if r["id"] == f"{old}.1")
        self.assertEqual(row["status"], "unclear", row)

    def test_refusals_are_counted_for_the_tasks_that_saw_the_lesson_and_the_control(self):
        old = self.new("Fix login flake on retry")
        self.finish(old, "retry the login token refresh once before failing")
        self.cohort(f"{old}.1", with_pass=15, with_n=20, without_pass=15, without_n=20, base=8800)
        for i in range(20):  # one gate refusal for each task that saw the lesson
            c.log_event(self.p, "gate_refused", task=f"T-{8800 + i}", data={"gate": "verify"})
        got = self.score()
        row = next(r for r in got["lessons"] if r["id"] == f"{old}.1")
        self.assertEqual((row["refused_with"], row["refused_without"]), (1.0, 0.0), row)
        text = self.fm("lessons", "score", check=False).stdout
        self.assertIn("refusals 1 with vs 0 without", text)

    def test_a_lesson_that_moves_the_rate_is_not_flagged(self):
        old = self.new("Fix login flake on retry")
        self.finish(old, "retry the login token refresh once before failing")
        self.cohort(f"{old}.1", with_pass=11, with_n=12, without_pass=4, without_n=12, base=8200)
        got = self.score()
        row = next(r for r in got["lessons"] if r["id"] == f"{old}.1")
        self.assertEqual(row["status"], "helps", row)
        self.assertNotIn(f"{old}.1", got["flagged"])


class Steps(ForemanTestCase):
    """A playbook_use event says which steps each loaded book's run followed; step scores count those over the loads."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.lib = os.path.join(self.tmp, "lib")
        put(self.lib, "references/fix/alpha.md", "# Alpha widget parser\n\n" + BODY)

    def use(self, marks, n=1):
        for i in range(n):
            c.log_event(self.p, "playbook_use", task=f"T-{i + 1:04d}", data={"books": [{
                "playbook": "references/fix/alpha.md", "followed": sum(marks), "steps": len(marks), "marks": marks}]})

    def test_a_close_records_which_steps_it_followed(self):
        tid = json.loads(self.fm("task", "new", "Fix the widget parser stalls", "--type", "FIX", "--tier", "S", "--ac",
                                 "parser works :: true", "--step", "Profile the parser warmup", "--json").stdout)["id"]
        b = c.find_brief(self.p, tid)
        os.makedirs(c.state_dir(), exist_ok=True)
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": c.iso(time.time()), "kind": "tool", "tool": "Bash", "project": self.p.slug,
                                "target": "fm playbooks show alpha"}) + "\n")
        got = pb.followed(self.p, b, self.lib)
        self.assertEqual(got[0]["marks"], [1, 0, 0], got)  # step 1 shares its words with the run; 2 and 3 do not
        self.assertEqual(got[0]["followed"], sum(got[0]["marks"]))

    def test_step_score_flags_a_step_followed_in_under_a_fifth_of_twenty_loads(self):
        self.use([1, 0, 1], n=20)
        rows = pb.step_score(self.p, root=self.lib)
        two = next(r for r in rows if r["step"] == 2)
        self.assertEqual((two["loads"], two["followed"], two["rate"]), (20, 0, 0.0), two)
        self.assertTrue(two["candidate"], two)
        one = next(r for r in rows if r["step"] == 1)
        self.assertFalse(one["candidate"], one)

    def test_a_step_with_fewer_than_twenty_loads_is_not_a_candidate(self):
        self.use([1, 0, 1], n=19)
        rows = pb.step_score(self.p, root=self.lib)
        self.assertFalse(any(r["candidate"] for r in rows), rows)


class Prune(Measured):
    """sampo lessons score --retire-flagged retires only the flagged lessons, through the retire list; a weekly record."""

    def test_retire_flagged_retires_only_flagged_lessons_with_their_rates(self):
        flat = self.new("Fix login flake on retry")
        self.finish(flat, "retry the login token refresh once before failing")
        thin = self.new("Fix cache flake on retry")
        self.finish(thin, "clear the cache key before the second read")
        # one population: the flat lesson's "without" also holds the thin lesson's viewers, as lessons score counts it
        for i in range(20):
            self.view(f"T-{8300 + i}", [f"{flat}.1"])
            self.close(f"T-{8300 + i}", i < 15)
        for i in range(3):
            self.view(f"T-{8400 + i}", [f"{thin}.1"])
            self.close(f"T-{8400 + i}", i < 2)
        for i in range(20):
            self.view(f"T-{8500 + i}", [])
            self.close(f"T-{8500 + i}", i < 15)
        self.fm("lessons", "score", "--retire-flagged")
        retired = recall.retired_lessons(self.p)
        self.assertIn(f"{flat}.1", retired)
        self.assertNotIn(f"{thin}.1", retired, "too few to judge: never retired")
        self.assertIn("one-shot", retired[f"{flat}.1"])
        self.assertIn("75%", retired[f"{flat}.1"])

    def test_unretire_puts_a_retired_lesson_back(self):
        flat = self.new("Fix login flake on retry")
        self.finish(flat, "retry the login token refresh once before failing")
        self.cohort(f"{flat}.1", with_pass=15, with_n=20, without_pass=15, without_n=20, base=8500)
        self.fm("lessons", "score", "--retire-flagged")
        self.assertIn(f"{flat}.1", recall.retired_lessons(self.p))  # unretire needs a retired lesson
        self.fm("lessons", "unretire", f"{flat}.1")
        self.assertNotIn(f"{flat}.1", recall.retired_lessons(self.p))

    def test_a_week_keeps_one_score_record_with_each_lessons_row(self):
        flat = self.new("Fix login flake on retry")
        self.finish(flat, "retry the login token refresh once before failing")
        self.cohort(f"{flat}.1", with_pass=15, with_n=20, without_pass=15, without_n=20, base=8600)
        self.fm("lessons", "score")
        self.fm("lessons", "score", "--retire-flagged")
        weeks = [e for e in c.ledger_tail(self.p, 500, kinds=("lesson_score",)) if e.get("event") == "lesson_score"]
        self.assertEqual(len(weeks), 1, weeks)
        data = weeks[0].get("data") or {}
        self.assertTrue(data.get("week"))
        row = next(x for x in data["lessons"] if x["id"] == f"{flat}.1")  # the trend needs each lesson, not a count
        self.assertEqual((row["views"], row["with"], row["without"], row["status"]), (20, 0.75, 0.75, "no effect"), row)
        self.assertEqual((row["refused_with"], row["refused_without"]), (0.0, 0.0), row)  # none refused: a zero, not None

    def test_a_lesson_of_an_archived_brief_is_still_logged_as_shown(self):
        old = self.new("Fix login flake on retry")
        self.finish(old, "retry the login token refresh once before failing")
        src = c._task_paths(self.p)[old]
        dst_dir = os.path.join(self.p.dir, "archive", "2026-01")  # tidy moves a done brief here after 14 days
        os.makedirs(dst_dir, exist_ok=True)
        os.replace(src, os.path.join(dst_dir, os.path.basename(src)))
        hits = [(1.0, "brief", "Fix login flake — lesson: retry the login token refresh once", None, {"id": old})]
        recall.log_shown(self.p, hits, "T-9999")
        shown = [e.get("data") or {} for e in c.ledger_tail(self.p, 500, kinds=("lesson_shown",))
                 if e.get("event") == "lesson_shown"]
        self.assertEqual(shown, [{"of": old, "via": "focus", "lesson": f"{old}.1"}], shown)


class Rewrite(Measured):
    """The bottom flagged lessons are listed with the lesson text, its rates and the tasks it recurred in."""

    def test_flagged_lesson_is_listed_for_a_rewrite_or_retire_with_its_rates_and_recurrences(self):
        flat = self.new("Fix login flake on retry")
        self.finish(flat, "retry the login token refresh once before failing")
        later = self.new("Fix login flake again")
        for rec in ({"sig": "login: token expired", "task": flat, "at": "2029-01-01T00:00:00Z", "file": "login.py"},
                    {"sig": "login: token expired", "task": later, "at": "2031-01-01T00:00:00Z", "file": "login.py"}):
            c.append_line(os.path.join(self.p.dir, "failures.jsonl"), json.dumps(rec) + "\n")
        self.cohort(f"{flat}.1", with_pass=15, with_n=20, without_pass=15, without_n=20, base=8700)
        got = self.score()
        rows = got["rewrite"]
        self.assertEqual([r["id"] for r in rows], [f"{flat}.1"], rows)
        self.assertIn("retry the login token refresh", rows[0]["text"])
        self.assertEqual(rows[0]["recurred"], [later], rows[0])
        self.assertEqual((rows[0]["with"], rows[0]["without"]), (0.75, 0.75))
        self.assertIn("rewrite or retire", rows[0]["proposal"].lower())
        text = self.fm("lessons", "score", check=False).stdout
        self.assertIn("Rewrite or retire", text)
        self.assertIn("retry the login token refresh", text)

    def test_recurrence_list_reports_every_omitted_task(self):
        from sampo import lessonscore
        row = dict(id="T-0010.1", text="check", views=20, proposal="rewrite",
                   recurred=[f"T-000{i}" for i in range(1, 7)], **{"with": .5, "without": .5})
        text = lessonscore.render(dict(judged=1, too_few=[], min_views=20, lessons=[], rewrite=[row]), [])
        self.assertIn("T-0001, T-0002, T-0003, T-0004, 2 left out", text)
        self.assertNotIn("T-0005", text)


class NonePlaceholder(unittest.TestCase):  # T-14996: a drafted 'none:' lesson is no lesson; its number stays put
    def test_a_placeholder_is_skipped_where_a_lesson_is_shown_and_the_real_one_keeps_its_number(self):
        from sampo import lessonscore

        class Brief:
            def section(self, name):
                return "- none: nothing was learned (T-7329)\n- use the cache\n" if name == "Lessons" else ""

        self.assertEqual(lessonscore.lesson_lines(Brief()), ["use the cache"])
        entry = {"id": "T-1", "status": "done", "head": "T-1 head", "words": "head", "lw": ["none nothing", "use cache"],
                 "lessons": ["none: nothing was learned (T-7329)", "use the cache"], "tier": "S", "at": None,
                 "files": [], "steps": 0, "cites": [], "used": None, "late": []}
        doc = recall._brief_doc(entry, skip=None, retired=set())
        self.assertIn("lesson: use the cache", doc[1])
        self.assertNotIn("none", doc[1])
        self.assertNotIn("nothing", " ".join(doc[2]))


if __name__ == "__main__":
    unittest.main()
