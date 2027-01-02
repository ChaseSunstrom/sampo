"""T-1877: fm task drop, defer and unblock take id ranges (T-3..T-7, T-3..7) and lists (T-3,T-9); one failure
doesn't stop the rest; unblock moves blocked work back."""
import json
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c


class Bulk(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.fm("task", "new", "A thing", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                "--step", "s", "--focus")
        for word in ("alpha", "bravo", "charlie", "delta", "echo", "foxtrot"):  # T-0002..T-0007
            self.fm("capture", f"Idea {word} in its own words", "--anyway")

    def status(self, *ids):
        return [c.find_brief(self.p, t).status for t in ids]

    def test_drop_defer_and_unblock_take_ranges_and_lists(self):
        self.assertIn("3 of 3 deferred.", self.fm("task", "defer", "T-0002..T-0004").stdout)
        self.assertEqual(self.status("T-0002", "T-0003", "T-0004", "T-0001"), ["deferred"] * 3 + ["active"])
        self.assertIn("2 of 2 dropped.", self.fm("task", "drop", "t-5,T-0007", "--reason", "duplicates").stdout)
        self.assertEqual(self.status("T-0005", "T-0006", "T-0007"), ["dropped", "captured", "dropped"])
        self.assertIn("dropped: duplicates", c.find_brief(self.p, "T-0007").section("Log"))
        r = self.fm("task", "drop", "T-0002..4", check=False)  # no reason: refused before any id is touched
        self.assertEqual((r.returncode, "needs a reason" in r.stderr), (1, True), r.stderr)
        self.assertEqual(self.status("T-0002", "T-0003", "T-0004"), ["deferred"] * 3)
        for tid in ("T-0003", "T-0004"):
            self.fm("task", "block", tid, "waits on the API")
        r = self.fm("task", "unblock", "T-0002..T-0004", "the API is back", check=False)
        self.assertEqual(r.returncode, 1, r.stderr)  # one failed, the rest went through
        self.assertIn("sampo: task unblock T-0002: T-0002 is deferred, not blocked", r.stderr)
        self.assertIn("2 of 3 unblocked.", r.stdout)
        self.assertEqual(self.status("T-0002", "T-0003", "T-0004"), ["deferred", "captured", "captured"])
        self.assertIn("unblocked: the API is back", c.find_brief(self.p, "T-0004").section("Log"))
        r = self.fm("task", "defer", "T-0006,T-0099", "--json", check=False)
        d = json.loads(r.stdout)
        self.assertEqual((r.returncode, d["ok"], [f["id"] for f in d["failed"]]), (1, ["T-0006"], ["T-0099"]))
        self.assertIn("no task T-0099", d["failed"][0]["error"])
        self.fm("task", "block", "T-0001", "a wall")
        self.assertIn("T-0001 unblocked: planned.", self.fm("task", "unblock", "T-0001").stdout)  # criteria: planned
        r = self.fm("task", "unblock", "T-0001", check=False)
        self.assertEqual((r.returncode, "T-0001 is planned, not blocked" in r.stderr), (2, True), r.stderr)
        for spec, said in (("T-0050..T-0060", "no task in that range"), ("T-0004..T-0002", "backwards")):
            r = self.fm("task", "drop", spec, "--reason", "x", check=False)
            self.assertEqual((r.returncode, said in r.stderr, "Traceback" in r.stderr), (1, True, False), r.stderr)
        r = self.fm("task", "drop", "T-1..T-" + "9" * 5000, "--reason", "x", check=False)  # never "state looks corrupt"
        self.assertEqual((r.returncode in (1, 2), "corrupt" in r.stderr, "Traceback" in r.stderr), (True, False, False))

    def test_an_unreadable_brief_fails_by_name_and_the_rest_still_run(self):
        # review: a brief that won't parse raised ValueError past the loop, so T-0004 was never tried
        with open(c.find_brief(self.p, "T-0003").path, "w") as f:
            f.write("not a brief\n")
        r = self.fm("task", "defer", "T-0002..T-0004", check=False)
        self.assertEqual((r.returncode, "Traceback" in r.stderr, "2 of 3 deferred." in r.stdout), (1, False, True),
                         r.stdout + r.stderr)
        self.assertIn("sampo: task defer T-0003: ", r.stderr)
        self.assertEqual(self.status("T-0002", "T-0004"), ["deferred"] * 2)

    def test_a_bulk_drop_rebuilds_the_views_once_and_runs_one_boundary(self):
        # T-13858: a 50-id drop rebuilt STATE/INBOX from every brief once per id (~3 s each), 322 drops an hour
        import contextlib
        import io
        real, built, bounds = c.render_inbox, [], []  # render_inbox runs only when the views are really rebuilt

        def regen(*a, **kw):
            built.append(1)
            return real(*a, **kw)
        with mock.patch.object(c, "render_inbox", side_effect=regen), \
                mock.patch.object(cli, "_boundary", side_effect=lambda p: bounds.append(p.dir)), \
                contextlib.chdir(self.repo), contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(cli.main(["task", "drop", "T-0002..T-0006", "--reason", "folded into T-0001"]), 0)
        self.assertIn("5 of 5 dropped.", said.getvalue())
        self.assertEqual(self.status("T-0002", "T-0003", "T-0004", "T-0005", "T-0006", "T-0007"),
                         ["dropped"] * 5 + ["captured"])
        self.assertEqual((len(built), len(bounds)), (1, 1), built)  # once for the batch, after the last id
        with open(os.path.join(self.p.dir, "INBOX.md"), encoding="utf-8") as f:
            inbox = f.read()
        self.assertEqual(("Idea foxtrot" in inbox, "Idea alpha" in inbox), (True, False), inbox)
        with mock.patch.object(cli, "_boundary", side_effect=lambda p: bounds.append(p.dir)), \
                contextlib.chdir(self.repo), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["task", "drop", "T-0007", "--reason", "one alone"]), 0)
        self.assertEqual(len(bounds), 2)  # a single drop keeps its own boundary
        self.assertEqual(c._VIEWS_LATER, {})  # nothing left deferred for the next verb in this process

    def test_views_later_rebuilds_once_even_when_the_block_fails(self):
        real, built = c.render_inbox, []
        with mock.patch.object(c, "render_inbox", side_effect=lambda *a, **kw: (built.append(1), real(*a, **kw))[1]):
            with self.assertRaises(RuntimeError), c.views_later(self.p):
                c.regen_views(self.p, mirror=False)
                c.regen_views(self.p, mirror=False)
                raise RuntimeError("boom")
        self.assertEqual(len(built), 1)  # two asks deferred, one rebuild on the way out
        self.assertEqual(c._VIEWS_LATER, {})

    def test_task_ids_dedupes_keeps_order_and_caps(self):
        self.assertEqual(cli.task_ids(self.p, "T-0003,T-2..3,T-0099"), ["T-0003", "T-0002", "T-0099"])
        with mock.patch.object(cli, "BULK_MAX", 2), self.assertRaises(cli.UsageError):
            cli.task_ids(self.p, "T-1..T-7")  # a typo'd range can't sweep the backlog


class CriterionGroup(ForemanTestCase):
    """T-14323: batch only the caller's selected criterion numbers, without expanding authority."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tid = self.fm_json("task", "new", "Check once", "--type", "FIX", "--tier", "S", "--focus",
                                "--ac", "first :: git rev-parse HEAD", "--ac", "second :: git diff --check",
                                "--ac", "third :: exit 7", "--step", "Run checks")["id"]

    def task(self):
        return c.find_brief(self.p, self.tid)

    def check(self, nums, *extra):
        return self.fm("task", "evidence", self.tid, "--ac", nums, *extra, check=False)

    def test_selected_only_and_in_order_without_close_or_automatic_approval(self):
        r = self.check("2,1", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d, {"id": self.tid, "results": [{"ac": 2, "exit": 0}, {"ac": 1, "exit": 0}], "remaining": []})
        b = self.task()
        self.assertEqual(b.status, "active")
        self.assertFalse(any(a.checked for a in b.acceptance()))
        self.assertEqual([line.split(")")[0] for line in b.evidence()], ["- (ac 2", "- (ac 1"])
        for n, line in zip((2, 1), b.evidence()):
            self.assertIn(dict(b.verify_cmds())[n], line)
            self.assertIn("[ran]", line)
            self.assertIn(f"[tree {c.worktree_id(self.repo)}]", line)

    def test_failed_check_keeps_its_evidence_exits_red_and_stops_before_next(self):
        r = self.check("1,3,2", "--json")
        self.assertEqual(r.returncode, 7, r.stderr)
        self.assertEqual(json.loads(r.stdout), {"id": self.tid, "results": [{"ac": 1, "exit": 0},
                         {"ac": 3, "exit": 7}], "remaining": [2]})
        lines = self.task().evidence()
        self.assertEqual(len(lines), 2)
        self.assertIn("exit 7", lines[-1])
        self.assertFalse(self.task().has_evidence(ac=2))

    def test_invalid_or_incompatible_request_never_starts_any_run(self):
        for args in [("1,9",), ("1,1",), ("1,,2",), ("1,0",), ("1,2", "--run", "true"),
                     ("1,2", "first", "PASS"), ("1,2", "--background"), ("1,2", "--smith-check"),
                     ("1,2", "--expect-fail"), ("1,2", "--bench", "true"), ("1,2", "--repeat", "3")]:
            with self.subTest(args=args):
                r = self.check(*args)
                self.assertNotEqual(r.returncode, 0)
                self.assertNotIn("Traceback", r.stderr)
                self.assertEqual(self.task().evidence(), [])

    def direct(self, nums="1,2"):
        return cli.cmd_task(cli.build_parser().parse_args(["task", "evidence", self.tid, "--ac", nums]))

    def test_guard_denial_on_later_selection_prevents_all_launches(self):
        with mock.patch.object(cli, "resolve", return_value=self.p), \
                mock.patch.object(cli, "guard_stored", side_effect=[None, c.PolicyError("refused check")]) as guard, \
                mock.patch.object(cli, "_repeat_runs") as run, self.assertRaisesRegex(c.PolicyError, "refused check"):
            self.direct()
        self.assertEqual([a.args[2] for a in guard.call_args_list], ["git rev-parse HEAD", "git diff --check"])
        run.assert_not_called()
        self.assertFalse(self.task().evidence())

    def test_reassignment_during_run_cannot_credit_another_owner(self):
        def transfer(*args):
            cli.mutate(self.p, self.tid, lambda b: b.meta.update(builder="another builder"), "task_set")
            return 0, "", ""
        with mock.patch.object(cli, "resolve", return_value=self.p), \
                mock.patch.object(cli, "_repeat_runs", side_effect=transfer) as run, \
                self.assertRaisesRegex(c.PolicyError, "changed"):
            self.direct()
        self.assertEqual(run.call_count, 1)
        self.assertFalse(self.task().evidence())

    def test_tree_change_cannot_be_recorded_as_a_pass(self):
        def edit(*args):
            with open(os.path.join(self.repo, "new.py"), "w") as f:
                f.write("pass\n")
            return 0, "", ""
        with mock.patch.object(cli, "resolve", return_value=self.p), \
                mock.patch.object(cli, "_repeat_runs", side_effect=edit) as run, \
                self.assertRaisesRegex(c.PolicyError, "changed"):
            self.direct()
        self.assertEqual(run.call_count, 1)
        self.assertFalse(self.task().evidence())

    def test_empty_suite_stops_even_when_the_process_exits_zero(self):
        import contextlib
        import io
        with mock.patch.object(cli, "resolve", return_value=self.p), contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(cli, "_repeat_runs", return_value=(0, "Ran 0 tests in 0.01s\nOK", "")) as run:
            self.assertNotEqual(self.direct(), 0)
        self.assertEqual(run.call_count, 1)
        self.assertFalse(self.task().has_evidence(ac=2))
        self.assertNotIn("git rev-parse HEAD", cli._recorded_checks(self.task())[0])

    def test_partial_check_invalidates_the_earlier_pass(self):
        import contextlib
        import io
        self.fm("task", "evidence", self.tid, "--ac", "1")
        self.assertIn("git rev-parse HEAD", cli._recorded_checks(self.task())[0])
        with mock.patch.object(cli, "resolve", return_value=self.p), contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(cli, "_repeat_runs", return_value=(0, "Ran 2 tests in 0.1s\nOK (skipped=1)", "")):
            self.assertNotEqual(self.direct(), 0)
        self.assertNotIn("git rev-parse HEAD", cli._recorded_checks(self.task())[0])

    def test_inconclusive_is_explicit_in_json(self):
        import contextlib
        import io
        args = cli.build_parser().parse_args(["task", "evidence", self.tid, "--ac", "1,2", "--json"])
        with mock.patch.object(cli, "resolve", return_value=self.p), contextlib.redirect_stdout(io.StringIO()) as said, \
                mock.patch.object(cli, "_repeat_runs", return_value=(0, "Ran 0 tests in 0.01s\nOK", "")):
            self.assertEqual(cli.cmd_task(args), 1)
        self.assertTrue(json.loads(said.getvalue())["results"][0]["inconclusive"])

    def test_replacing_the_branch_even_with_identical_files_stops_the_group(self):
        import subprocess
        def switch(*args):
            if run.call_count == 1:
                subprocess.run(["git", "-C", self.repo, "switch", "-qc", "replacement"], check=True)
            return 0, "", ""
        with mock.patch.object(cli, "resolve", return_value=self.p), \
                mock.patch.object(cli, "_repeat_runs", side_effect=switch) as run, \
                self.assertRaisesRegex(c.PolicyError, "changed"):
            self.direct()
        self.assertEqual(run.call_count, 1)
        self.assertFalse(self.task().evidence())

    def test_single_bulk_view_build_and_fresh_guard_for_each_check(self):
        import contextlib
        import io
        with mock.patch.object(cli, "resolve", return_value=self.p), contextlib.redirect_stdout(io.StringIO()) as out, \
                mock.patch.object(c, "render_inbox", wraps=c.render_inbox) as render, \
                mock.patch.object(cli, "guard_stored", wraps=cli.guard_stored) as guard:
            self.assertEqual(self.direct(), 0)
        self.assertEqual(guard.call_count, 6)  # three for each check: T-14024 judges it once more before it runs
        self.assertEqual(render.call_count, 1)
        self.assertIn("criterion 1", out.getvalue())
        self.assertIn("criterion 2", out.getvalue())


class UnblockWithDecision(ForemanTestCase):
    """T-14197: one verb records a decision and unblocks or drops the task in the same locked write, so a decision is
    never left behind by a shell loop, and a refused move records no decision at all."""
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.fm("task", "new", "A thing", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        self.fm("task", "block", "T-0001", "waits on the review")

    def decisions(self):
        path = os.path.join(self.p.dir, "decisions.md")
        if not os.path.exists(path):
            return ""
        with open(path, encoding="utf-8") as f:
            return f.read()

    def move(self, wait=1):
        from sampo import blocked
        return cli.mutate(self.p, "T-0001", lambda b: blocked.reopen(b, "unblock fixture"), "task_unblock",
                          wait=wait, decision=("Review complete", "proof read"))

    def test_a_busy_project_lock_is_retried_before_one_decision_and_one_move(self):
        import fcntl
        real = fcntl.flock
        attempts = []

        def briefly_busy(fd, op):
            attempts.append(op)
            if len(attempts) == 1:
                raise BlockingIOError
            return real(fd, op)

        with mock.patch.object(fcntl, "flock", side_effect=briefly_busy):
            self.move()
        self.assertGreaterEqual(len(attempts), 2)
        self.assertEqual(self.decisions().count("Review complete"), 1)
        self.assertEqual(c.find_brief(self.p, "T-0001").status, "planned")
        self.assertEqual(len(c.ledger_events(self.p, ["decision"])), 1)

    def test_no_lock_or_a_failed_brief_write_leaves_no_decision_or_log_line(self):
        before = c.find_brief(self.p, "T-0001").render()
        prior = self.decisions()
        with c.lock(self.p.dir):
            with self.assertRaises(c.LockTimeout):
                self.move(wait=0)
        self.assertEqual(self.decisions(), prior)
        cli._write_decision(self.p, "Prior decision")
        saved = self.decisions()
        with mock.patch.object(c, "save_brief", side_effect=OSError("failed fixture write")):
            with self.assertRaises(OSError):
                self.move()
        self.assertEqual(self.decisions(), saved)
        self.assertEqual(c.find_brief(self.p, "T-0001").render(), before)

    def test_a_late_ledger_failure_keeps_the_decision_and_move_together(self):
        with mock.patch.object(c, "log_event", side_effect=c.LockTimeout("ledger busy")):
            with self.assertRaises(c.LockTimeout):
                self.move()
        self.assertEqual(self.decisions().count("Review complete"), 1)
        self.assertEqual(c.find_brief(self.p, "T-0001").status, "planned")

    def test_a_reason_alone_is_refused(self):
        res = self.fm("task", "drop", "T-0001", "--reason", "duplicate", "--decide-why", "orphan", check=False)
        self.assertNotEqual(res.returncode, 0)
        self.assertEqual(c.find_brief(self.p, "T-0001").status, "blocked")

    def test_unblock_records_the_decision_and_moves_the_task(self):
        r = self.fm("task", "unblock", "T-0001", "--decide", "review passed: go on", "--decide-why", "checked by hand")
        self.assertIn("T-0001 unblocked: planned.", r.stdout)
        self.assertEqual(c.find_brief(self.p, "T-0001").status, "planned")
        self.assertIn("review passed: go on", self.decisions())
        self.assertIn("checked by hand", self.decisions())

    def test_unblock_with_a_part_missing_takes_open_tasks_only_and_needs_the_words(self):  # T-15430
        r = self.fm("task", "unblock", "T-0001", "--missing", " ", check=False)
        self.assertIn("needs the words", r.stderr)
        self.assertEqual(c.find_brief(self.p, "T-0001").status, "blocked")
        for _ in range(2):  # blocked first, then planned already
            self.fm("task", "unblock", "T-0001", "--missing", "the test")
            self.assertEqual(c.find_brief(self.p, "T-0001").status, "planned")
        self.fm("task", "drop", "T-0001", "--reason", "duplicate")
        self.assertIn("is dropped: only an open task", self.fm("task", "unblock", "T-0001", "--missing", "x", check=False).stderr)

    def test_drop_records_the_decision_and_drops_the_task(self):
        r = self.fm("task", "drop", "T-0001", "--reason", "duplicate", "--decide", "folded: keep one copy")
        self.assertEqual(c.find_brief(self.p, "T-0001").status, "dropped", r.stdout)
        self.assertIn("folded: keep one copy", self.decisions())

    def test_done_in_refuses_a_decision_it_would_drop(self):  # the done-in close writes no decision row: refuse, never drop it
        self.fm("task", "new", "Another", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        r = self.fm("task", "drop", "T-0001", "--done-in", "T-0002", "--decide", "folded", check=False)
        self.assertNotEqual(r.returncode, 0, r.stderr)  # a usage refusal, before anything moves
        self.assertIn("--decide and --done-in don't go together", r.stderr)
        self.assertNotIn("folded", self.decisions())
        self.assertEqual(c.find_brief(self.p, "T-0001").status, "blocked")

    def test_a_refused_move_records_no_decision(self):
        self.fm("task", "unblock", "T-0001")  # back to planned
        r = self.fm("task", "unblock", "T-0001", "--decide", "never written", check=False)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertNotIn("never written", self.decisions())

    def test_decide_takes_one_id_not_a_range(self):
        self.fm("task", "new", "Another", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        self.fm("task", "block", "T-0002", "waits too")
        r = self.fm("task", "unblock", "T-0001..T-0002", "--decide", "one decision for two", check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("--decide takes one task id", r.stderr)
        self.assertNotIn("one decision for two", self.decisions())


if __name__ == "__main__":
    unittest.main()
