"""T-10454: the trunk heartbeat runs the suite on trunk HEAD when no merge is pending, writes one trunk_heartbeat ledger row
per run, and files each failing class through the one trunk-red FIX (a repeat files none). The suite itself is never
started here: lanes._pm_cmd_at is stubbed with the verdict under test. Temp repos."""
import contextlib
import json
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import eco

CLASSES = ["test_docs.Agents", "test_map.Tree"]
RED = ("FAIL: test_agents (test_docs.Agents.test_agents)\n"  # unittest's form: name (module.Class.method)
       "FAIL: test_tree (test_map.Tree.test_tree)\n")


class TrunkHeartbeat(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        for mod in ("test_docs", "test_map"):
            os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
            with open(os.path.join(self.repo, "plugin", "tests", f"{mod}.py"), "w") as f:
                f.write("import unittest\n")
        os.makedirs(os.path.join(self.repo, "plugin", "lib", "sampo"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "lib", "sampo", "docs.py"), "w") as f:
            f.write("X = 1\n")
        with open(os.path.join(self.p.dir, "map.json"), "w") as f:  # the map links test_docs to docs.py
            json.dump({"tests": {"plugin/tests/test_docs.py": ["plugin/lib/sampo/docs.py"]}}, f)
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", "trunk"], check=True)
        from sampo import lanes
        self.lanes = lanes
        self.verdict = (0, "")
        self.ran = []
        for pt in (mock.patch.object(lanes, "pm_cmd", return_value="python3 plugin/tests/run.py"),
                   mock.patch.object(lanes, "_pm_cmd_at", side_effect=self._suite)):
            pt.start()
            self.addCleanup(pt.stop)

    def _suite(self, main, sha, cmd, limit=900, **_):
        self.ran.append(sha)
        if isinstance(self.verdict, BaseException):  # a run that raises: ended from outside, or a lost tree
            raise self.verdict
        return self.verdict

    def beat(self, every_hours=0):
        return self.lanes.trunk_heartbeat(self.p, self.repo, every_hours=every_hours)

    def rows(self):
        return c.ledger_events(self.p, ("trunk_heartbeat",))

    def red_fixes(self):
        return [b for b in c.load_briefs(self.p) if b.meta.get("trigger") == eco.TRUNK_RED]

    def test_red_run_writes_one_row_and_files_one_fix(self):
        self.verdict = (1, RED)
        self.assertTrue(self.beat()["ran"])
        self.assertEqual(len(self.rows()), 1, "one ledger row per run")
        self.assertEqual(self.rows()[0]["data"]["result"], "red")
        self.assertEqual(self.rows()[0]["data"]["classes"], CLASSES)
        fixes = self.red_fixes()
        self.assertEqual(len(fixes), 1, "the failing classes are filed as one trunk-red FIX")
        self.assertEqual(fixes[0].meta.get("trunk_red"), CLASSES)

    def test_a_second_red_run_files_no_duplicate(self):
        self.verdict = (1, RED)
        first = self.beat()
        again = self.beat()
        self.assertTrue(again["ran"])
        self.assertEqual(len(self.rows()), 2, "each run writes its row")
        self.assertEqual([b.id for b in self.red_fixes()], [first["task"]], "a repeat files no second FIX")

    def test_a_green_run_files_nothing(self):
        self.verdict = (0, "")
        self.assertTrue(self.beat()["ran"])
        self.assertEqual(self.rows()[0]["data"]["result"], "green")
        self.assertEqual(self.red_fixes(), [], "a green run files nothing")

    def test_a_run_ended_from_outside_or_on_a_lost_tree_writes_no_row_and_raises_nothing(self):
        for err in (self.lanes._PmEnded("a ship took the slot"), c.PolicyError("the verify tree is gone")):
            self.verdict = err
            got = self.beat()
            self.assertFalse(got["ran"], "no verdict: the night job says why, nothing is judged")
            self.assertIn("why", got)
        self.assertEqual(self.rows(), [], "an ended run writes no row, so the next call runs it again")
        self.assertEqual(self.red_fixes(), [], "an ended run files nothing")

    def test_every_end_of_the_heartbeat_leaves_its_own_kind_of_row(self):  # T-16030
        for err, words in ((self.lanes._PmEnded("a ship took the slot"), "a ship"), (c.PolicyError("the tree is gone"), "gone"),
                           (c.VerifyInterrupted(143), "SIGTERM"), (RuntimeError("boom"), "RuntimeError: boom"), (KeyboardInterrupt(), "KeyboardInterrupt")):
            with self.subTest(err=repr(err)):
                self.verdict, before = err, len(c.ledger_events(self.p, ("postmerge_ended",)))
                with contextlib.suppress(RuntimeError, c.VerifyInterrupted, KeyboardInterrupt):
                    self.beat()
                rows = [e["data"] for e in c.ledger_events(self.p, ("postmerge_ended",))][before:]
                self.assertEqual([(r["heartbeat"], r["result"]) for r in rows], [(True, "no_verdict")])
                self.assertIn(words, rows[0]["why"])
                self.assertIn("ran_s", rows[0])
        self.assertEqual(self.rows(), [], "none of them holds the next heartbeat back")

    def test_a_heartbeat_out_of_time_is_told_from_one_without_a_worktree(self):  # T-16030
        for said in ("the suite did not end in its time", ""):
            def none(*a, why=(), **kw):
                why.extend([said] if said else [])
            with mock.patch.object(self.lanes, "_pm_cmd_at", side_effect=none):
                self.assertEqual(self.beat()["result"], "no_verdict")
            row = self.rows()[-1]["data"]
            self.assertIn(said or "could not make the scratch worktree", row["why"])
            self.assertIn("ran_s", row)

    def test_a_pending_merge_skips_the_run(self):
        pm = self.lanes._pm_dir(self.p)
        os.makedirs(pm, exist_ok=True)
        with open(os.path.join(pm, "a" * 40 + ".json"), "w") as f:
            json.dump({"sha": "a" * 40, "state": "pending", "n": 1}, f)
        got = self.beat()
        self.assertFalse(got["ran"])
        self.assertIn("pending", got["why"])
        self.assertEqual(self.ran, [], "the suite is not started while a merge's verify is pending")
        self.assertEqual(self.rows(), [], "a skipped run writes no row")

    def test_the_every_hours_guard_skips_a_run_inside_the_window(self):
        self.assertTrue(self.beat(every_hours=20)["ran"])
        self.assertFalse(self.beat(every_hours=20)["ran"], "a run inside the window is not repeated")
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(len(self.ran), 1)

    def test_the_night_job_files_a_red_as_a_finding_not_a_failed_job(self):
        from sampo import night
        self.assertIn("trunk heartbeat", night.NAMES)
        self.assertIn("trunk heartbeat", [n for n, _, _ in night.jobs(self.p)])
        self.verdict = (1, RED)
        row = night._heartbeat(self.p)
        self.assertEqual(row["exit"], 0, "a red suite never trips the night's breaker")
        self.assertIn("trunk-red FIX", row["tail"])
        self.assertEqual(len(self.red_fixes()), 1)

    def test_the_night_job_says_why_it_skipped(self):
        from sampo import night
        self.verdict = (0, "")
        self.beat(every_hours=20)  # a run inside the window: the night's own call (the default window) skips it
        row = night._heartbeat(self.p)
        self.assertEqual(row["exit"], 0)
        self.assertIn("skipped", row["tail"])
