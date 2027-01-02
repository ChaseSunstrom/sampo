"""T-3380: sampo lane train merges N reviewed lanes in a scratch integration worktree, gates once, bisects a red set to
the culprit lanes, fast-forwards the main checkout's branch, and records a gate pass `sampo check` reuses while the code
tree (minus CHANGELOG.md and the sync mirror) is the same."""
# map-links: plugin/lib/sampo/train.py
import contextlib
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import threading
import time
import types
import unittest
from unittest import mock

from helpers import KEY_SHIM, ForemanTestCase

from sampo import core as c
from sampo import cli, eco, lanes, pilotsig, train

first = lambda text: json.JSONDecoder().raw_decode(text)[0]  # noqa: E731


# T-3644: the red run prints its failing class and an error line; its command text names neither (so only its output does)
RED_OUT = ('python3 -c "import sys; print(\'FAIL: test_it (test_red.\' + \'Red.test_it)\'); '
           'print(\'Assertion\' + \'Error: bo\' + \'om\'); sys.exit(1)"')
class PluginTestReason(ForemanTestCase):
    """T-4703: a train's left-out line for a red `claude plugin test` gate names the gate only: its output names no class
    _red reads, and the first error sat above the last 15 lines the reason keeps."""

    def test_plugin_totals_expose_a_masked_failure_or_an_empty_run(self):
        red = " 266 pass\n 10 fail\nRan 276 tests across 14 files. [39.27s]\n"
        empty = " 0 pass\n 0 fail\nRan 0 tests across 0 files. [1ms]\n"
        green = " 1 pass\n 0 fail\nRan 1 test across 1 file. [0.5ms]\n"
        for report in (red, red.replace("\n", "\r\n"), green + red, "\t1 fail\nRan 1 test across 1 file."):
            self.assertTrue(c.failed_summary(report))
            self.assertEqual(c.judged(0, report)[0], 1)
        self.assertEqual(c.judged(0, empty)[0], 5)
        for report in (green, green + empty, "a report\n 10 fail\nin the last month\n", "1 failed operation"):
            self.assertEqual(c.judged(0, report), (0, report))
        self.assertEqual(c.judged(23, red), (23, red))

    def test_precheck_keeps_the_first_case_and_its_assertion_in_the_failed_step(self):
        cmd = "claude plugin test mods/sampo-ui"
        out = ("(fail) missing wait state [1ms]\n AssertionError: not visible\n"
               " Expected: visible\n Received: hidden\n(fail) other check\n Error: different\n"
               + "(pass) unrelated check\n" * 20 + " 20 pass\n 2 fail\nRan 22 tests across 2 files.")
        brief = types.SimpleNamespace(id="T-0001", meta={}, verify_cmds=lambda: [(2, cmd)])
        runs = []
        with mock.patch.object(c, "run_command", return_value=(1, out)), self.assertRaises(lanes.CriterionRed) as red:
            lanes._verify(brief, runs=runs, where=self.repo, load_wait=False)
        self.assertEqual(runs[0][:2], (2, cmd))
        self.assertIn("2 fail", runs[0][2])
        self.assertFalse(c.passing_result(runs[0][2]))
        for text in (str(red.exception), runs[0][2]):
            self.assertIn("missing wait state", text)
            self.assertIn("Expected: visible", text)
            self.assertNotIn("different", text)
        self.assertIn("other check", str(red.exception))
        self.assertNotIn("unrelated check", runs[0][2])

    def test_current_mod_format_preserves_the_case_and_concrete_assertion(self):
        out = ("tests/demo.test.tsx:\n(pass) a pass [2ms]\n(fail) a failing shape [0.97ms]\n"
               "  AssertionError: expect(received).toEqual()\n\n  Expected: 2\n  Received: 1\n"
               "(fail) an error [0.18ms]\n  Error: missing palette\n" + "(pass) final pass\n" * 20)
        row = dict(cmd="claude plugin test mods/sampo-ui", exit=1, affected=[], failing=[], out=out,
                   tail=out.splitlines()[-15:])
        why = train._why_red(row)
        for part in ("a failing shape", "AssertionError", "Expected: 2", "Received: 1"):
            self.assertIn(part, why)
        errors = train.mod_failures(out)
        self.assertEqual(len(errors), 2)
        self.assertIn("missing palette", errors[1])
        self.assertNotIn("pass", " ".join(errors))
        self.assertNotIn("missing palette", errors[0])

    def test_plugin_test_reason_names_the_first_error_above_the_tail(self):
        out = "running hooks\n  ✗ hooks.test_guard\n    AssertionError: guard said no\n" + "  ok line\n" * 20
        row = {"cmd": "claude plugin test mods/x", "exit": 1, "affected": [], "failing": [], "out": out,
               "tail": out.rstrip().splitlines()[-15:]}
        why = train._why_red(row, "the lane")
        self.assertIn("AssertionError: guard said no", why)
        self.assertIn("claude plugin test mods/x", why)

    def test_plugin_test_reason_names_the_failing_test_of_a_cross_mark_line(self):
        """T-4703 (T-6673 review): `claude plugin test` prints "✗ name", no FAIL:/ERROR: line: the name is kept too."""
        out = "running hooks\n  ✗ hooks.test_guard\n    AssertionError: guard said no\n" + "  ok line\n" * 20
        row = {"cmd": "claude plugin test mods/x", "exit": 1, "affected": [], "failing": [], "out": out,
               "tail": out.rstrip().splitlines()[-15:]}
        why = train._why_red(row, "the lane")
        self.assertIn("hooks.test_guard", why)
        self.assertIn("AssertionError: guard said no", why)


class CriterionRetry(unittest.TestCase):
    """T-6673: the trial and train must finish their own remaining criteria after a green retry."""

    def test_lane_merge_flake_retries_in_the_trial_and_stops_at_the_next_failure(self):
        import tempfile
        cmds = [(1, "first"), (3, "flaky"), (5, "later"), (7, "last")]
        b = types.SimpleNamespace(id="T-0001", meta={}, verify_cmds=lambda: cmds)
        replies = [(0, ""), (1, "transient"), (0, ""), (1, "later failed")]
        with tempfile.TemporaryDirectory() as root, mock.patch.object(c, "load_scaled", return_value=30), \
                mock.patch.object(c, "run_command", side_effect=replies) as run, self.assertRaises(lanes.CriterionRed) as red:
            lanes._verify_once(b, None, where=root, load_wait=False)
        self.assertEqual([call.args[:2] for call in run.call_args_list],
                         [(root, cmd) for cmd in ("first", "flaky", "flaky", "later")])
        self.assertEqual(red.exception.n, 5)
        self.assertIn("trial merge with trunk", str(red.exception))

    def test_a_red_criterion_left_out_after_retry_keeps_its_names_and_tail_and_skips_covered_commands(self):
        import tempfile
        cmds = [(1, "first"), (3, "flaky"), (4, "covered"), (7, "later")]
        output = ("FAIL: test_one (test_red.First.test_one)\nERROR: test_two (test_red.Second.test_two)\n"
                  "  failed class: test_red.First\n" + "detail\n" * 24 + "AssertionError: missing field\nlast diagnostic\n")
        replies = [(0, ""), (1, "transient"), (0, ""), (1, output)]
        with tempfile.TemporaryDirectory() as root, mock.patch.object(c, "read_meta", return_value={}), \
                mock.patch.object(train, "_covered", return_value={4: ("covered", ["test_covered.py"])}), \
                mock.patch.object(lanes, "_lane_tree", return_value=None), mock.patch.object(c, "load_scaled", return_value=30), \
                mock.patch.object(c, "run_command", side_effect=replies) as run, mock.patch.object(train, "_probe") as probe, \
                mock.patch.object(train, "_quarantine", return_value=(None, "")), mock.patch.object(c, "worktree_id"):
            b = types.SimpleNamespace(id="T-0001", meta={"lane": root}, verify_cmds=lambda: cmds)
            why, _ = train._check(types.SimpleNamespace(root=root), root, "base", b, "tip", False)
        self.assertEqual([call.args[1] for call in run.call_args_list], ["first", "flaky", "flaky", "later"])
        probe.assert_not_called()
        headline = why.splitlines()[0]
        self.assertIn("criterion 7 is red", headline)
        self.assertIn("test_red.First, test_red.Second", headline)
        self.assertEqual(headline.count("test_red.First"), 1)
        self.assertIn("AssertionError: missing field", why)
        self.assertIn("last diagnostic", why)
        self.assertNotIn("transient", why)

    def test_plugin_test_reason_names_an_early_failure_even_without_a_plugin_case_marker(self):
        output = "AssertionError: missing control\nFAIL: palette has focus\n" + "unrelated output\n" * 25
        reason = train._why_red(dict(cmd="claude plugin test mods/demo", failing=[], out=output,
                                    tail=output.splitlines()[-15:]))
        self.assertIn("palette has focus", reason.splitlines()[0])
        self.assertIn("AssertionError: missing control", reason.splitlines()[0])

    def test_plugin_test_reason_keeps_the_second_failed_case_above_a_long_passing_tail(self):
        import tempfile
        cmd = "claude plugin test mods/demo"
        output = ("(fail) missing menu\n  AssertionError: expected trigger\n"
                  "(fail) missing dialog\n  AssertionError: expected button\n" + "(pass) next case\n" * 30)
        b = types.SimpleNamespace(id="T-0001", meta={}, verify_cmds=lambda: [(1, cmd)])
        with tempfile.TemporaryDirectory() as root, mock.patch.object(c, "load_scaled", return_value=30), \
                mock.patch.object(c, "run_command", return_value=(1, output)), self.assertRaises(lanes.CriterionRed) as red:
            lanes._verify(b, where=root, load_wait=False)
        reason = str(red.exception)
        self.assertIn("missing menu", reason)
        self.assertIn("expected trigger", reason)
        self.assertIn("missing dialog", reason)
        self.assertNotIn("expected button", reason)
        self.assertNotIn("next case", reason)


class TrainCase(ForemanTestCase):
    """The fixtures: an initialised repo with one gate that counts its runs and fails when BREAK exists."""
    def setUp(self):
        super().setUp()
        self.unreviewed_ids = set()  # T-5968: lanes made with reviewed=False: train() leaves them as they are
        self.unchecked_ids = set()  # T-4963: and those made with checked=False, or with a check of their own (LandCase)
        self.fm("init")
        self.runs = os.path.join(self.tmp, "gate-runs")
        self.fm("check", "add", f"echo x >> {self.runs}; test ! -e BREAK -o -e FIX.txt")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, *args], capture_output=True, text=True).stdout.strip()

    def assert_red_merge(self, tid, path):
        rows = c.ledger_events(c.find_project(self.repo), ("lane_train_red",))
        (sha,) = [r["data"]["merge"] for r in rows if r["task"] == tid]
        self.assertIn(path, self.git("diff", "--name-only", sha + "^1", sha).splitlines())

    def gate_runs(self):
        if not os.path.exists(self.runs):
            return 0
        with open(self.runs) as runs:
            return len(runs.read().split())

    def stamp_accepted(self, tid, path=None):
        """A fresh review cannot refresh an older affected check."""
        return self._stamp_tip(tid, path, reviewed=True, checked=False)

    def _stamp_tip(self, tid, path, *, reviewed, checked):
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        tip = self._mark_tip(b, path, reviewed=reviewed, checked=checked)
        c.save_brief(p, b)
        return tip

    def _mark_tip(self, b, path, *, reviewed, checked):
        tip = self.git("rev-parse", "HEAD", cwd=path or b.meta["lane"])
        if reviewed:
            b.meta["accepted_tip"] = tip
            self.unreviewed_ids.discard(b.id)
        if checked:
            b.meta.update(check_state="green", check_tip=tip)
        return tip

    def lane(self, n, name, text=None, ac="true", when=None, tier="S", reviewed=True, bare=False, step=None, *, checked=True):
        """A lane worktree with a task and one commit writing `name` (dated `when`, else now); its task id. T-5968: it is
        accepted at that commit unless `reviewed=False` (the review hold's own tests). T-9061: its subject names the task
        as a builder's does, so its close line is derived; `bare=True` keeps the plain 'lane N' subject (no close line)."""
        path = os.path.join(self.tmp, f"lane{n}")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", f"foreman/lane{n}", path], check=True)
        plan = (["--interpretation", "Reading 1: the lane's change. Reading 2: none.",
                 "--approach", "1) use what exists: the close's own rule. fails if: the rule needs state the merge "
                               "makes. 2) do less: say it in the help. fails if: the close still refuses. 3) relax the "
                               "close. fails if: an unaudited change lands. Choice 1 (80%): the rule is already code."]
                if tier != "S" else [])  # M/L plan gate
        if step is None:
            step = "s" if tier == "S" else f"edit {name}: apply the lane change"
        tid = first(self.fm("task", "new", f"Lane {n}", "--type", "FEATURE", "--tier", tier, "--ac", f"ok :: {ac}",
                            *plan, "--step", step, "--json", "--focus", cwd=path).stdout)["id"]
        os.makedirs(os.path.dirname(os.path.join(path, name)), exist_ok=True)  # T-5735: a lane may write a nested path
        with open(os.path.join(path, name), "w") as f:
            f.write(text or f"{n}\n")
        self.git("add", "-f", name, cwd=path)  # T-8609: -f, so a lane can commit a note the exclude hides (ANDON.md)
        subject = f"lane {n}" if bare else f"lane {n} ({tid})"  # T-9061: builder's "<what> (<ID>)" subject
        subprocess.run(["git", "-C", path, "commit", "-qm", subject], check=True, capture_output=True,
                       env=dict(os.environ, GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when) if when else None)
        # Simulate both green inputs at this fixture commit with one write. The land fixtures use their own evidence.
        if reviewed or checked:
            self._stamp_tip(tid, path, reviewed=reviewed, checked=checked)
        if not reviewed:
            self.unreviewed_ids.add(tid)
        if not checked:
            self.unchecked_ids.add(tid)
        return tid

    def untitle(self, tid):
        """T-12816: the brief's '# ' title blanked to '.', so no CHANGELOG line derives from it: a close with no other
        close field is then refused, as a lane with no derivable line is."""
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.preamble = re.sub(r"(?m)^# .*$", "# .", b.preamble, count=1)
        c.save_brief(p, b)

    def train(self, *ids, check=True, env=None):
        for tid in ids:  # T-5968: a test that commits to a lane after making it still trains a lane its review covers
            if tid not in self.unreviewed_ids:
                self._stamp_tip(tid, None, reviewed=True, checked=tid not in self.unchecked_ids)  # T-4963: and its check
        return self.fm("lane", "train", ",".join(ids), check=check, env=env)

    def meta(self, tid):
        return json.loads(self.fm("task", "show", tid, "--json").stdout)["meta"]


class TrainInterruption(TrainCase):
    """Cut the publisher process itself. An exception would still run the lock and worktree cleanup."""

    def interrupt(self, phase, expected):
        import sys
        from pathlib import Path
        from helpers import FM

        ids = (self.lane(1, "same.txt", "one\n", ac="grep -qx one same.txt", step="write same.txt"),
               self.lane(2, "same.txt", "two\n", ac="grep -qx two same.txt", step="write same.txt"),
               self.lane(3, "d.txt", "three\n", ac="grep -qx three d.txt", step="write d.txt"))
        base = self.git("rev-parse", "HEAD")
        tips = [self.git("rev-parse", f"foreman/lane{i}") for i in (1, 2, 3)]
        args = ["lane", "train", ",".join(ids)]
        child = """
import os, runpy, sys
lib, phase = sys.argv[1:3]
sys.path.insert(0, lib)
sys.argv = sys.argv[3:]
from sampo import train

def claimed(*args, **kwargs):
    os._exit(81)

forward = train._fast_forward
def cut(*args, **kwargs):
    if phase == 'marked':
        os._exit(82)
    result = forward(*args, **kwargs)
    if result[0].returncode == 0:
        os._exit(83)
    return result

if phase == 'claimed':
    train._run_held = claimed
else:
    train._fast_forward = cut
runpy.run_path(sys.argv[0], run_name='__main__')
"""
        env = dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1")
        self._isolate_state(env)
        lib = str(Path(FM).resolve().parents[1] / "lib")
        run = subprocess.run([sys.executable, "-B", "-c", child, lib, phase, FM, *args], cwd=self.repo, env=env,
                             timeout=90, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(run.returncode, expected, run.stdout[-1000:])
        stopped = self.git("rev-parse", "HEAD")
        self.assertEqual(stopped == base, phase != "published")
        for i, tid in enumerate(ids):
            meta = self.meta(tid)
            self.assertNotEqual(meta["status"], "done")
            self.assertEqual(meta.get("lane_stop", "").startswith("merged "), phase != "claimed" and i != 1)

        # Resume twice in fresh processes. TrainCase.train would refresh the acceptance stamps.
        previous = stopped if phase == "published" else None
        for _ in range(2):
            self.fm(*args, real_state=True)
            head = self.git("rev-parse", "HEAD")
            if previous:
                self.assertEqual(head, previous)
            previous = head
            # One merge per independent tip, including the first replay after a pre-publication cut.
            self.assertEqual(self.git("rev-list", "--first-parent", "--count", f"{base}..{head}"), "2")
            for i, tip in enumerate(tips):
                self.assertEqual(self.git("merge-base", head, tip) == tip, i != 1)
            self.assertEqual((Path(self.repo) / "same.txt").read_text(), "one\n")
            self.assertEqual((Path(self.repo) / "d.txt").read_text(), "three\n")
            self.assertEqual(self.git("status", "--porcelain"), "")
            conflict = self.meta(ids[1])
            self.assertNotEqual(conflict["status"], "done")
            self.assertFalse(conflict.get("lane_stop", "").startswith("merged "))

    def test_resume_after_train_lock(self):
        self.interrupt("claimed", 81)

    def test_resume_after_marks_before_fast_forward(self):
        self.interrupt("marked", 82)

    def test_resume_after_fast_forward(self):
        self.interrupt("published", 83)


class PlantedRedSettles(TrainCase):
    """T-14437: a real train and a behind-verify pass in a disposable repository."""

    def plant(self, classes):
        self.p = c.find_project(self.repo)
        tid = first(self.fm("task", "new", "Earlier merge", "--type", "FEATURE", "--tier", "S",
                            "--ac", "ok :: true", "--step", "s", "--json").stdout)["id"]
        self.git("commit", "--allow-empty", "-qm", "earlier change")
        self.sha = self.git("rev-parse", "HEAD")
        self.since = int(c.clock().timestamp())
        env = mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": RED_OUT, "FM_POSTMERGE_RERUN": RED_OUT})
        env.start()
        self.addCleanup(env.stop)
        lanes.pm_record(self.p, self.sha, tid, self.repo, spawn=False)
        lanes.pm_set(self.p, self.sha, state="conflict", classes=classes, reached_all=["plugin/tests/test_red.py"],
                     red_at=c.iso(self.since))

    def test_unrelated_lane_merges_while_conflict_is_held(self):
        self.plant(["suite exit 1"])
        tid = self.lane(1, "other.txt")
        r = self.train(tid, check=False, env={"FOREMAN_NO_BACKGROUND": "1"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.git("show", "HEAD:other.txt"), "1")
        self.assertEqual(lanes.pm_records(self.p)[self.sha]["state"], "conflict")
        with self.assertRaises(c.PolicyError):
            lanes._pm_check(self.p, self.repo, files=["plugin/tests/test_red.py"])

    def test_planted_red_settles_within_15_min(self):
        self.plant(["test_red.Red"])
        lanes.pm_run(self.p, self.repo)
        self.assertEqual(lanes.pm_records(self.p)[self.sha]["state"], "conflict")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": c.iso(self.since + 601)}):
            self.assertTrue(lanes.pm_conflict_due(self.p, self.repo))
            lanes.pm_run(self.p, self.repo)
        row = lanes.pm_records(self.p)[self.sha]
        self.assertEqual(row["state"], "inherited", row)
        self.assertLess(c.parse_ts(row["quarantined_at"]).timestamp() - self.since, 900)
        self.assertEqual(lanes.trunk_red_owner(self.p, row["classes"]), row["fix"])

    def test_conflict_files_a_task_or_quarantines(self):
        self.plant(["test_red.Red"])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": c.iso(self.since + 601)}):
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
        row = lanes.pm_records(self.p)[self.sha]
        self.assertEqual(row["state"], "inherited", row)
        self.assertEqual(lanes.trunk_red_owners(self.p, ["test_red.Red"]), [(row["fix"], 1)])
        self.assertEqual(c.find_brief(self.p, row["fix"]).meta["type"], "FIX")

    def rebuild_conflict(self, check):
        # The earlier revert applied at HEAD after the follow-up restored the file. It cannot
        # be replayed at the requeued intermediate change, which modified that same file.
        self.p = c.find_project(self.repo)
        task = cli._create(self.p, "Requeued change", "FEATURE", "S", "done", raw="Requeued change", net=False)
        commits = []
        for value in ("original", "modified", "original"):
            with open(os.path.join(self.repo, "result.txt"), "w") as f:
                f.write(value)
            self.git("add", "result.txt")
            self.git("commit", "-qm", value)
            commits.append(self.git("rev-parse", "HEAD"))
        earlier, self.sha, _ = commits
        self.git("revert", "--no-edit", earlier)
        head = self.git("rev-parse", "HEAD")
        self.assertNotEqual(head, commits[-1])
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": check, "FM_POSTMERGE_RERUN": check}):
            lanes.pm_record(self.p, self.sha, task.id, self.repo, spawn=False)
            lanes.pm_set(self.p, self.sha, after_reverts=[earlier], requeued=True)
            lanes.pm_verify(self.p, self.repo, self.sha)
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual(c.find_brief(self.p, task.id).status, "done")
        return [b for b in c.load_briefs(self.p) if b.meta["type"] == "FIX"]

    def test_a_failed_rebuild_that_still_holds_the_train_files_one_fix(self):
        fixes = self.rebuild_conflict(RED_OUT)
        row = lanes.pm_records(self.p)[self.sha]
        self.assertEqual(row["state"], "conflict", row)
        with self.assertRaises(c.PolicyError):
            lanes._pm_check(self.p, self.repo, files=["other.txt"])
        self.assertEqual(len(fixes), 1)
        request = fixes[0].section("Raw request")
        for ident in (row["task"], self.sha[:9], row["after_reverts"][0][:9]):
            self.assertIn(ident, request)

    def test_a_failed_rebuild_settled_on_green_trunk_files_no_fix(self):
        self.assertEqual(self.rebuild_conflict("true"), [])
        self.assertEqual(lanes.pm_records(self.p)[self.sha]["state"], "settled")

    def test_a_failed_rebuild_capture_cannot_release_the_hold(self):
        with mock.patch("sampo.eco.capture_once", side_effect=OSError("no space")):
            self.assertEqual(self.rebuild_conflict(RED_OUT), [])
        self.assertEqual(lanes.pm_records(self.p)[self.sha]["state"], "conflict")
        self.assertTrue(c.ledger_events(self.p, ["postmerge_capture_failed"]))

    def test_a_rebuild_reset_during_settlement_files_no_fix(self):
        def reset(p, main, sha):
            lanes.pm_reset(p, sha)
            return False
        with mock.patch.object(lanes, "_pm_settle", side_effect=reset):
            self.assertEqual(self.rebuild_conflict(RED_OUT), [])
        self.assertEqual(lanes.pm_records(self.p)[self.sha]["state"], "reverted")

    def culprit_history(self, trailer=""):
        """Model 52946de740 (side tip) and a552cdf922 (integration) in a private Git history.
        A later task encounters the red. Its change and the unrelated parent must survive."""
        self.p = c.find_project(self.repo)
        env = mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "python3 -m unittest test_red.Red",
                                           "FM_POSTMERGE_RERUN": "python3 -m unittest {classes}"})
        env.start()
        self.addCleanup(env.stop)

        def commit(path, text, subject):
            with open(os.path.join(self.repo, path), "w", encoding="utf8") as f:
                f.write(text)
            self.git("add", path)
            self.git("commit", "-qm", subject)
            return self.git("rev-parse", "HEAD")

        base, author, observer = [cli._create(self.p, title, "FIX", "S", "done", raw=title, net=False).id
                                  for title in ("Green base", "Change result", "Unrelated work")]
        commit("calc.py", "def result(): return 1\n", "baseline")
        green = commit("test_red.py", "import unittest, calc\nclass Red(unittest.TestCase):\n"
                       "    def test_result(self): self.assertEqual(calc.result(), 1)\n", "passing test")
        lanes.pm_record(self.p, green, base, self.repo, spawn=False)
        lanes.pm_set(self.p, green, state="green")
        main = self.git("branch", "--show-current")
        self.git("checkout", "-qb", "topic")
        side = commit("calc.py", "def result(): return 0\n", f"Review change ({author})")
        self.git("checkout", "-q", main)
        parent = commit("before.txt", "before\n", "independent work")
        self.git("merge", "--no-ff", "-q", "-m", f"Merge {author}: change result" + trailer, "topic")
        merged = self.git("rev-parse", "HEAD")
        self.assertEqual(self.git("show", "-s", "--format=%P", merged).split(), [parent, side])
        lanes.pm_record(self.p, merged, author, self.repo, spawn=False)
        commit("after.txt", "after\n", "intervening work")
        newest = commit("other.py", "other = 1\n", f"Unrelated change ({observer})")
        lanes.pm_record(self.p, newest, observer, self.repo, spawn=False)
        lanes.pm_set(self.p, newest, state="conflict", classes=["test_red.Red"],
                     red_at=c.iso(c.clock().timestamp() - lanes.CONFLICT_HOLD_S - 1))
        return merged, author, newest, observer

    def test_bisect_reads_the_author_from_the_integrating_record_without_a_trailer(self):
        merged, author, newest, observer = self.culprit_history()
        self.assertTrue(lanes.pm_quarantine(self.p, self.repo, newest))
        records = lanes.pm_records(self.p)
        self.assertEqual(records[merged]["state"], "pending", "a bisect alone cannot order a revert")
        report = c.ledger_events(self.p, ["trunk_red_bisect"])[-1]["data"]
        self.assertEqual((report["culprit"], report["lane"]), (merged, author))
        self.assertEqual(records[newest]["culprit_task"], author)
        self.assertIn(f"the lane {author}", c.find_brief(self.p, records[newest]["fix"]).section("Raw request"))

    def test_bisect_cannot_redirect_the_revert_by_a_conflicting_trailer(self):
        merged, author, newest, observer = self.culprit_history("\n\nSampo-Task: T-9999")
        self.assertTrue(lanes.pm_quarantine(self.p, self.repo, newest))
        records = lanes.pm_records(self.p)
        self.assertEqual(records[newest]["culprit"], merged)
        self.assertFalse(records[newest].get("culprit_task"))
        self.assertFalse(c.ledger_events(self.p, ["trunk_red_bisect"])[-1]["data"]["lane"])
        self.assertEqual(self.git("rev-parse", "HEAD"), newest)
        self.assertEqual(c.find_brief(self.p, author).status, "done")


    def test_a_different_signature_in_the_same_class_keeps_the_hold(self):
        merged, author, newest, observer = self.culprit_history()
        self.assertTrue(lanes.pm_quarantine(self.p, self.repo, newest))
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_RERUN": RED_OUT}):
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(lanes.pm_records(self.p)[merged]["state"], "pending")
        self.assertEqual(c.find_brief(self.p, author).status, "done")
        self.assertEqual(self.git("rev-parse", "HEAD"), newest)

    def test_a_green_suite_disagreeing_with_the_culprit_probe_cannot_authorize_a_verdict(self):
        merged, author, newest, observer = self.culprit_history()
        self.assertTrue(lanes.pm_quarantine(self.p, self.repo, newest))
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": f"echo checked >> {self.runs}"}):
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.gate_runs(), 1, "the attributed failure must reach a whole-suite check")
        self.assertEqual(lanes.pm_records(self.p)[merged]["state"], "pending")
        self.assertEqual(self.git("rev-parse", "HEAD"), newest)
        self.assertFalse(lanes.pm_full_passes(self.p))

    def test_a_changed_owner_cannot_use_another_tasks_attribution(self):
        merged, author, newest, observer = self.culprit_history()
        self.assertTrue(lanes.pm_quarantine(self.p, self.repo, newest))
        lanes.pm_set(self.p, merged, task=observer)
        lanes.pm_run(self.p, self.repo)
        self.assertEqual(lanes.pm_records(self.p)[merged]["state"], "pending")
        self.assertEqual(c.find_brief(self.p, observer).status, "done")
        self.assertEqual(self.git("rev-parse", "HEAD"), newest)

    def test_planted_culprit_is_kept_and_tasked_and_a_person_can_take_it_back(self):
        merged, author, newest, observer = self.culprit_history()
        c.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "")
        c.write_atomic(os.path.join(self.p.dir, "run.integration-branch"), self.git("branch", "--show-current"))
        lanes.pm_run(self.p, self.repo)
        records = lanes.pm_records(self.p)
        conflict = records[newest]
        self.assertEqual(conflict["state"], "inherited", records)
        self.assertEqual(conflict["culprit"], merged)
        self.assertEqual(records[merged]["state"], "kept", records)
        self.assertEqual((self.git("rev-parse", "HEAD"), c.find_brief(self.p, author).status), (newest, "done"), "it stays on trunk")
        self.assertEqual(records[merged]["fix"], conflict["fix"], "one cause, one fix")
        with mock.patch("sampo.hitl.agent_session", return_value=""), mock.patch.object(lanes.sys, "stdin", mock.Mock(isatty=lambda: True)):
            lanes.pm_revert_asked(self.p, self.repo, merged)
        self.assertEqual(lanes.pm_records(self.p)[merged]["state"], "reverted")
        # A real revert commit on top of the reporting task, reversing only the integrating merge.
        self.assertEqual(self.git("rev-parse", "HEAD^1"), newest)
        self.assertIn(f"This reverts commit {merged}", self.git("log", "-1", "--format=%B"))
        self.assertEqual(self.git("diff", "--name-only", newest, "HEAD"), "calc.py")
        self.assertEqual(self.git("show", "HEAD:calc.py"), "def result(): return 1")
        task = c.find_brief(self.p, author)
        self.assertEqual((task.status, task.meta.get("postmerge_sha")), ("planned", merged))
        self.assertIn("test_red.Red", lanes.recovery_after(self.p, task))
        self.assertEqual(c.find_brief(self.p, observer).status, "done")
        report = c.ledger_events(self.p, ["trunk_red_bisect"])[-1]["data"]
        self.assertGreaterEqual(report["probes"], 2)
        self.assertEqual((report["culprit"], report["lane"]), (merged, author))
        fix = c.find_brief(self.p, conflict["fix"])
        self.assertIn(f"the lane {author}", fix.section("Raw request"))
        self.assertEqual(lanes.trunk_red_owners(self.p, ["test_red.Red"]), [(fix.id, 1)])
        lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.git("rev-list", "--count", newest + "..HEAD"), "1")
        self.assertEqual([e["task"] for e in c.ledger_events(self.p, ["lane_red_after_merge"])], [author, author], "kept, then taken back")

class PrefetchHolds(unittest.TestCase):
    """T-5742. Exercise prefetch admission through its real hold filter, with no real child."""

    def run_prefetch(self, held, *, pressure=False, jobs=4, job=None):
        from sampo import train
        rows = [(types.SimpleNamespace(id=f"T-{i}"), f"tip{i}") for i in range(8)]
        project = object()
        with mock.patch("sampo.lanes.land_holds", side_effect=held), \
                mock.patch.object(train, "hold_jobs", return_value=jobs), \
                mock.patch.object(train, "_precheck_crit", return_value="criteria"), \
                mock.patch.object(c, "host_strain", return_value=pressure), \
                mock.patch.object(train, "_git", return_value=types.SimpleNamespace(stdout="tree")), \
                mock.patch.object(train, "_child_argv", side_effect=lambda p, m, b, tid, tip, probe: [tid, tip]), \
                mock.patch.object(train, "_fan") as launch, mock.patch.object(c, "log_event") as error:
            train.prefetch_run(project, "main", "base", rows, False, job)
        return launch, error

    def test_prefetch_holds_four_at_once_in_order_and_only_then_launches_eligible_rows(self):
        barrier = threading.Barrier(4, timeout=3)
        seen = []

        def held(p, b, main, tip, *, timing):
            self.assertFalse(timing)
            seen.append(tip)
            barrier.wait()
            return "hold" if b.id in ("T-0", "T-5") else ""

        launch, error = self.run_prefetch(held)
        error.assert_not_called()
        self.assertCountEqual(seen, [f"tip{i}" for i in range(8)])
        self.assertEqual([argv[-2:] for argv in launch.call_args.args[0]],
                         [[f"T-{i}", f"tip{i}"] for i in (1, 2, 3, 4, 6, 7)])

    def test_a_cut_during_holds_starts_no_children_and_pressure_serializes_the_filter(self):
        from sampo import train
        for pressure, jobs in ((True, 4), (False, 1)):
            job = train._Prefetch([])
            seen = []

            def held(*args, **kwargs):
                seen.append(threading.current_thread())
                if len(seen) == 2:
                    job.cut = True
                return ""

            launch, error = self.run_prefetch(held, pressure=pressure, jobs=jobs, job=job)
            self.assertEqual(seen, [threading.current_thread()] * 2)
            error.assert_not_called()
            launch.assert_not_called()

    def test_a_failed_hold_aborts_the_entire_prefetch(self):
        launch, error = self.run_prefetch(c.PolicyError("cannot read the lane"))
        launch.assert_not_called()
        error.assert_called_once()
        self.assertEqual(error.call_args.args[1], "precheck_prefetch_failed")


class Train(TrainCase):
    def test_medium_fixture_names_the_file_its_commit_changes(self):
        tid = self.lane(1, "src/actual.py", tier="M")
        b = c.find_brief(c.find_project(self.repo), tid)
        self.assertEqual(b.step_files(), ["src/actual.py"])

    def test_hand_train_and_merge_both_hold_an_accepted_lane_without_a_check(self):
        self.merge_checked = False  # the hold itself
        tid = self.lane(1, "missing.txt", checked=False)
        for action in ("train", "merge"):
            with self.subTest(action=action):
                r = self.fm("lane", action, tid, check=False)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("no passing affected check at its tip", r.stderr)
                self.assertFalse(os.path.exists(os.path.join(self.repo, "missing.txt")))
                self.assertEqual(self.gate_runs(), 0)

    def test_new_commit_outlives_its_fixture_check_even_after_review(self):
        tid = self.lane(1, "stale.txt")
        path = os.path.join(self.tmp, "lane1")
        checked = self.git("rev-parse", "HEAD", cwd=path)
        self.git("commit", "--allow-empty", "-qm", "another revision", cwd=path)
        current = self.stamp_accepted(tid)
        self.assertNotEqual(current, checked)
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).meta["check_tip"], checked)
        r = self.fm("lane", "train", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no passing affected check at its tip", r.stderr)
        self.assertEqual(self.gate_runs(), 0)

    def test_live_land_merges_every_lane_with_no_front_gate_and_records_each_for_the_behind_verify(self):
        # T-5444: 83 finished lanes waited at 2 per 2 h behind 2-5 h front gates; live lands them at once
        from sampo import lanes
        self.fm("lane", "mode", "live")
        ids = [self.lane(1, "a.txt"), self.lane(2, "b.txt"), self.lane(3, "BREAK")]
        r = self.train(*ids, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        self.assertEqual(self.gate_runs(), 0, "no gate runs in front of a live train")
        for name in ("a.txt", "b.txt", "BREAK"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), f"{name} landed: {r.stdout}{r.stderr}")
        p = c.find_project(self.repo)
        self.assertEqual(sorted(r["task"] for r in lanes.pm_records(p).values()), sorted(ids),
                         "each merge waits for the behind verify, which reverts a red one")
        for row in lanes.pm_records(p).values():
            self.assertEqual(row["behind"], c.read_meta(p)["checks"], "an override suite never excuses the project gate")

    def test_T_5083_live_train_keeps_its_skipped_checks_even_when_the_suite_is_their_join(self):
        from sampo import lanes
        self.fm("lane", "mode", "live")
        self.fm("check", "add", "test -f merged.txt")
        p = c.find_project(self.repo)
        checks = c.read_meta(p)["checks"]
        tid = self.lane(1, "merged.txt")
        self.train(tid, env={"FM_POSTMERGE_CMD": "", "FOREMAN_NO_BACKGROUND": "1"})
        self.assertEqual(self.gate_runs(), 0)
        sha = self.git("rev-parse", "HEAD")
        self.assertEqual(lanes.pm_records(p)[sha]["behind"], checks)
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": ""}), mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            self.assertTrue(lanes.pm_verify(p, self.repo, sha))
            self.assertEqual([call.args[1] for call in run.call_args_list], [lanes.pm_cmd(self.repo, p=p)])
        self.assertEqual(lanes.pm_records(p)[sha]["state"], "green")

    def test_a_live_land_closes_its_leftovers_wide_whatever_the_load(self):
        """T-5444: a live land's close waives the affected re-run (the behind suite judges the merge), so its leftovers
        run LEFTOVER_CLOSERS at once even on a loaded host; a gated land keeps the load's budget (T-5912). Load 40 on 16
        CPUs is the 2026-11-26 land (25-50 in runner.err), where the budget gave 1: one close at a time, 25-47 s each."""
        p = object()
        with mock.patch("os.cpu_count", return_value=16), mock.patch("os.getloadavg", return_value=(40.0, 0, 0)):
            with mock.patch.object(train, "live_mode", return_value=True):
                self.assertEqual(train._close_par(p), train.LEFTOVER_CLOSERS)
            with mock.patch.object(train, "live_mode", return_value=False):
                self.assertEqual(train._close_par(p), 1)

    def test_a_live_land_of_100_leftover_closes_fits_the_30_minute_budget(self):
        """T-5444: the request is 100+ lanes landed in under 30 minutes. A model, not a measurement: at the 47 s the
        slowest close took under load 40 (25-47 s), 100 closes one at a time take 78 min; at the live width they take
        ceil(100 / width) waves, inside 30 min. The end-to-end land on the real repo is the measurement still owed."""
        p = object()
        with mock.patch("os.cpu_count", return_value=16), mock.patch("os.getloadavg", return_value=(40.0, 0, 0)):
            with mock.patch.object(train, "live_mode", return_value=True):
                width = train._close_par(p)
        self.assertGreater(100 * 47, 30 * 60, "one close at a time would miss the budget")
        self.assertLessEqual(-(-100 // width) * 47, 30 * 60, f"{width} at a time: the 100 closes must fit 30 min")

    def test_live_land_never_lands_a_tree_that_does_not_compile(self):
        from sampo import train
        self.fm("lane", "mode", "live")
        os.makedirs(os.path.join(self.repo, "plugin", "lib", "sampo"))
        with open(os.path.join(self.repo, "plugin", "lib", "sampo", "ok.py"), "w") as f:
            f.write("x = 1\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo-shaped tree")
        bad = os.path.join("plugin", "lib", "sampo", "broken.py")
        tid = self.lane(1, bad, "def f(:\n")
        self.assertIn("SyntaxError", train._live_smoke(os.path.join(self.tmp, "lane1")))
        self.assertEqual(train._live_smoke(self.repo), "")
        r = self.train(tid, check=False, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("does not compile", r.stderr + r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.repo, bad)))

    def test_the_live_smoke_does_not_run_a_compileall_planted_in_the_tree(self):  # T-7315: -I keeps the cwd off sys.path
        from sampo import train
        wt = os.path.join(self.tmp, "smoke")
        for d in ("plugin/lib/sampo", "plugin/hooks"):
            os.makedirs(os.path.join(wt, d))
        with open(os.path.join(wt, "plugin", "lib", "sampo", "ok.py"), "w") as f:
            f.write("x = 1\n")
        marker = os.path.join(self.tmp, "planted-ran")
        with open(os.path.join(wt, "compileall.py"), "w") as f:
            f.write(f"open({marker!r}, 'w').close()\nraise SystemExit(3)\n")
        self.assertEqual(train._live_smoke(wt), "", "the real compileall compiles the tree")
        self.assertFalse(os.path.exists(marker), "a compileall.py planted in the tree is never run")

    def test_live_shape_runs_the_repo_shape_classes_once_and_only_on_a_sampo_tree(self):
        # T-5590: the live train's one repo-shape run on the merged tree: '' for green or a non-Sampo tree, else the why
        from sampo import train
        plain = os.path.join(self.tmp, "plain")
        shape = os.path.join(self.tmp, "shape")
        os.makedirs(os.path.join(shape, "plugin", "tests"))
        with open(os.path.join(shape, "plugin", "tests", "run.py"), "w") as f:
            f.write("# a stand-in runner\n")
        with mock.patch.object(train, "_shape_run", return_value=("green", "")) as run:
            self.assertEqual(train._live_shape(plain).verdict, "green", "another project's tree is not held to the classes")
            run.assert_not_called()
            self.assertEqual(train._live_shape(shape).verdict, "green")
            run.assert_called_once()
        with mock.patch.object(train, "_shape_run", return_value=("red", "test_docs, test_run")):
            got = train._live_shape(shape)
            self.assertEqual((got.verdict, got.names), ("red", "test_docs, test_run"))
            self.assertIn("breaks the repo-shape classes: test_docs, test_run", got.why)
        with mock.patch.object(train, "_shape_run", return_value=("cut", "")):
            got = train._live_shape(shape)
            self.assertEqual(got.verdict, "cut")
            self.assertIn("was cut", got.why)
            self.assertIn("SAMPO_SHAPE_BATCH_WALL_S", got.why)

    def test_live_shape_base_red_classes_do_not_stop_a_train_only_new_ones_do(self):
        # T-5805: a class red on the base is trunk's, not the batch's: the train lands, and one express FIX names the set
        from sampo import train
        p = c.find_project(self.repo)
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("# the trunk's stand-in runner\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo tree with its runner")
        base = self.git("rev-parse", "HEAD").strip()
        shape = os.path.join(self.tmp, "shape")
        os.makedirs(os.path.join(shape, "plugin", "tests"))
        with open(os.path.join(shape, "plugin", "tests", "run.py"), "w") as f:
            f.write("# a stand-in runner\n")
        def runs(merged, basev):
            replies = iter([merged, basev])

            def shape_run(*args, tests, **kwargs):
                status, names = next(replies)
                tests.extend(name.strip() + ".test_old" for name in names.split(",") if name)
                return status, names
            return mock.patch.object(train, "_shape_run", side_effect=shape_run)

        with runs(("red", "test_docs, test_run"), ("red", "test_docs, test_run")) as run:
            self.assertEqual(train._live_shape(shape, p, self.repo, base).verdict, "green", "all red on the base: nothing new")
            self.assertEqual(run.call_count, 2)
        with runs(("red", "test_docs"), ("red", "test_docs")) as run:  # the base's verdict is cached per sha
            self.assertEqual(train._live_shape(shape, p, self.repo, base).verdict, "green")
            self.assertEqual(run.call_count, 1, "the base ran once for its sha")
        trunk = [b for b in c.load_briefs(p) if "Trunk red" in b.title]
        self.assertEqual(len(trunk), 1, "one trunk-red FIX per class set")
        self.assertEqual(trunk[0].priority, "urgent")
        self.assertIn("test_docs", trunk[0].title)
        c.update_meta(p, live_shape_base=None)
        with runs(("red", "test_docs, test_new"), ("red", "test_docs")):
            got = train._live_shape(shape, p, self.repo, base)
            self.assertEqual(got.verdict, "red")
            self.assertIn("breaks the repo-shape classes: test_new", got.why)
            self.assertNotIn("test_docs", got.why)
        c.update_meta(p, live_shape_base=None)
        with runs(("red", "test_docs"), ("green", "")):
            self.assertIn("breaks the repo-shape classes: test_docs", train._live_shape(shape, p, self.repo, base).why)
        c.update_meta(p, live_shape_base=None)
        with runs(("red", "test_docs"), ("cut", "")):
            self.assertIn("breaks the repo-shape classes: test_docs", train._live_shape(shape, p, self.repo, base).why,
                          "a base with no verdict forgives nothing")

    def test_shape_base_test_level(self):
        # T-5811: a new failing test inside a class already red on the base is the batch's and is refused, naming it.
        # The base is red on test_a; the merged tree is red on test_a and test_b in the same class.
        from sampo import train
        p = c.find_project(self.repo)
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("# base\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo tree with its runner")
        base = self.git("rev-parse", "HEAD").strip()
        wt = os.path.join(self.tmp, "merged")
        os.makedirs(os.path.join(wt, "plugin", "tests"))
        with open(os.path.join(wt, "plugin", "tests", "run.py"), "w") as f:
            f.write("# merged\n")
        recs = {}

        def fake_run(root, cmd, timeout=600, niced=False, run_id=None, **kw):
            with open(os.path.join(root, "plugin", "tests", "run.py")) as f:
                merged = "merged" in f.read()
            fails = ["test_a", "test_b"] if merged else ["test_a"]
            recs[run_id] = {"ok": False, "not_run": [], "failed": [
                {"class": "test_docs.Class", "test": t, "first": "boom", "text": ""} for t in fails]}
            return 1, "  failed class: test_docs.Class\n"

        with mock.patch.object(c, "run_command", side_effect=fake_run), \
                mock.patch.object(c, "run_record", side_effect=lambda root, cmd, run_id=None: recs.get(run_id)), \
                mock.patch.object(c, "repo_shape_modules", return_value=["test_docs"]):
            got = train._repo_shape_verdict(wt, p, self.repo, base)
        self.assertEqual(got.verdict, "red", "a new test in a class red on the base is refused")
        self.assertIn("test_b", got.tests, "the refusal names the new test")
        self.assertNotIn("test_a", got.tests, "the test the base is red on is forgiven")

    def test_shape_base_entry_with_a_non_string_id_is_no_entry(self):  # T-6681 review: a hand-edited meta reruns the base
        from sampo import train
        p = c.find_project(self.repo)
        c.update_meta(p, live_shape_base={"sha": "abc", "red": ["test_docs"], "tests": [7]})
        self.assertIsNone(train._base_shape_entry(p, "abc"))
        self.assertEqual(train._base_shape_tests(p, "abc"), [])
        c.update_meta(p, live_shape_base={"sha": "abc", "red": ["test_docs"], "tests": ["test_docs.C.test_a"]})
        self.assertEqual(train._base_shape_tests(p, "abc"), ["test_docs.C.test_a"])

    def test_shape_red_class_with_no_failing_ids_is_refused_not_forgiven(self):
        # T-3982 review (this test is T-5811's): a merged red in a base-red class whose failing ids the run did not carry is not proven the base's
        from sampo import train
        fresh_cls, fresh_tests = train._fresh_shape("test_x", [], {"test_x"}, ["test_x.A"], ())  # () : no lane owns a module
        self.assertEqual(fresh_cls, ["test_x"], "refused, not forgiven, when no failing id proves it the base's")
        self.assertEqual(fresh_tests, [])
        self.assertEqual(train._fresh_shape("test_x", ["test_x.A"], {"test_x"}, ["test_x.A"], ()), ([], []),
                         "the base's own failing id is still forgiven")

    def test_base_with_no_ids_for_a_class_refuses_a_new_failing_id_in_it(self):  # T-6681 review: no base record is no forgiveness
        from sampo import train
        self.assertEqual(train._fresh_shape("test_x", ["test_x.B"], {"test_x"}, [], ()), (["test_x"], ["test_x.B"]),
                         "a new failing id in a class the base kept no ids for is the batch's, refused by name")
        self.assertEqual(train._fresh_shape("test_x", [], {"test_x"}, [], ()), (["test_x"], []),
                         "T-8989: two missing failure ids cannot establish the same failure")
        self.assertEqual(train._fresh_shape("test_x, test_y", ["test_y.old"], {"test_x", "test_y"},
                                            ["test_y.old"], ()), (["test_x"], []),
                         "only the class with a matching id receives credit")

    def test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class(self):
        # T-5805: the whole land, with a trunk whose runner is red on test_docs
        self.fm("private", "add", "zorblat-private.example")  # T-8010: a made-up term list, so the scan never reads this machine's (absent) one
        self.fm("lane", "mode", "live")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            # T-8989: return the same recorded failure id on the base and the unchanged merged runner.
            f.write("import json, sys\n"
                    "if '--last' in sys.argv:\n"
                    "    rid = sys.argv[sys.argv.index('--run-id') + 1]\n"
                    "    print(json.dumps({'run_id':rid, 'failed':[{'class':'test_docs', 'test':'test_old', 'first':'same failure'}]}))\n"
                    "    sys.exit(0)\n"
                    "print('  failed class: test_docs')\nsys.exit(1)\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo tree red on test_docs")
        env = {"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"}
        head = self.git("rev-parse", "HEAD")
        worse = "import sys\nprint('  failed class: test_docs')\nprint('  failed class: test_run')\nsys.exit(1)\n"
        bad = self.lane(1, os.path.join("plugin", "tests", "run.py"), worse)
        r = self.train(bad, check=False, env=env)
        self.assertNotEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("test_run", r.stderr + r.stdout)
        self.assertEqual(self.git("rev-parse", "HEAD"), head, "a new red class lands nothing")
        ok = self.lane(2, "b.txt")
        r = self.train(ok, check=False, env=env)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotEqual(self.git("rev-parse", "HEAD"), head, "a batch red only where its base is red landed")

    def test_live_land_refuses_a_batch_whose_merged_tree_breaks_or_cuts_the_repo_shape_classes(self):
        # T-5590: red or cut on the merged tree lands nothing; green lands. Each lane's stand-in runner is its own change.
        self.fm("lane", "mode", "live")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("# the trunk's stand-in runner\nimport sys\nsys.exit(0)\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo tree with its runner")
        stubs = {"red": "import sys\nprint('  failed class: test_docs')\nsys.exit(1)\n",
                 "cut": "import sys\nsys.exit(1)\n", "green": "import sys\nsys.exit(0)\n"}
        env = {"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"}
        for n, verdict in enumerate(("red", "cut", "green"), 1):
            with self.subTest(verdict=verdict):
                head = self.git("rev-parse", "HEAD")
                tid = self.lane(n, os.path.join("plugin", "tests", "run.py"), stubs[verdict])
                r = self.train(tid, check=False, env=env)
                out = r.stderr + r.stdout
                if verdict == "green":
                    self.assertEqual(r.returncode, 0, out)
                    self.assertNotEqual(self.git("rev-parse", "HEAD"), head, "the green batch landed")
                    continue
                self.assertNotEqual(r.returncode, 0, out)
                self.assertIn("nothing landed", out)
                self.assertEqual(self.git("rev-parse", "HEAD"), head, "a refused batch lands nothing")
                if verdict == "red":
                    self.assertIn("test_docs", out)
                else:
                    self.assertIn("has no verdict: exit 1 with no failing class in the record", out)  # T-14833: its real cause

    def add_to_lane(self, n, name, text="x\n"):
        """T-7666: a second commit in lane n's worktree (a lane that changes two files, as one review covers)."""
        path = os.path.join(self.tmp, f"lane{n}")
        with open(os.path.join(path, name), "w") as f:
            f.write(text)
        self.git("add", name, cwd=path)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"lane {n}: {name}"], check=True, capture_output=True)

    def recording(self, body):
        """The text of a stand-in run.py that leaves a record of each failing test, as the real one does (a red that names no
        test excuses nothing). `body` sets `red`, a list of module.Class.test, from the files in the tree and `args`."""
        store = os.path.join(self.tmp, "shape-records")
        os.makedirs(store, exist_ok=True)
        return ("import json, os, sys\n"
                "args = sys.argv[1:]\n"
                f"at = lambda n: os.path.join({store!r}, n)\n"
                'if "--last" in args:\n'
                '    path = at(args[args.index("--run-id") + 1])\n'
                "    if not os.path.exists(path):\n        sys.exit(3)\n"
                "    print(open(path).read())\n    sys.exit(0)\n"
                "if '--known-red' in args:\n    sys.exit(3)\n"
                "first = 'AssertionError: x'\n"
                f"{body}"
                "rid = os.environ.get('SAMPO_TEST_RUN_ID') or os.environ.get('FOREMAN_TEST_RUN_ID') or 'none'\n"
                "rows = [{'class': t.rpartition('.')[0], 'test': t.rpartition('.')[2], 'first': first} for t in red]\n"
                "json.dump({'run_id': rid, 'ok': not red, 'failed': rows, 'not_run': [], 'lines': []}, open(at(rid), 'w'))\n"
                "for k in sorted({r['class'] for r in rows}):\n    print('  failed class: ' + k)\n"
                "sys.exit(1 if red else 0)\n")

    def scan_trunk(self, base_red=(), after_red=""):
        """T-7666: a live project whose trunk has a stand-in repo-shape runner. It fails each class `RED-<module>.<Class>`
        marker file at the root names, when its module is on its argv (the classes a run names). The whole-tree scans and
        two behavioural modules (test_bx, linked to x.py; test_by, linked to y.py) are in the tree; `base_red` markers
        are on trunk."""
        self.fm("lane", "mode", "live")
        tests = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(tests)
        os.makedirs(os.path.join(self.repo, "plugin", "lib", "sampo"))
        runner = self.recording("argv = ' '.join(args)\n"
                                "red = [f[len('RED-'):] + '.test_marked' for f in sorted(os.listdir('.')) if f.startswith('RED-')\n"
                                "       and f[len('RED-'):].partition('.')[0] in argv]\n" + after_red)
        with open(os.path.join(tests, "run.py"), "w") as f:
            f.write(runner)
        for name in ("test_state_write_inventory.py", "test_docs.py"):
            open(os.path.join(tests, name), "w").close()
        for mod, src in (("test_bx", "x.py"), ("test_by", "y.py")):
            with open(os.path.join(tests, mod + ".py"), "w") as f:
                f.write(f"# map-links: plugin/lib/sampo/{src}\n")
        for src in ("x.py", "y.py"):
            open(os.path.join(self.repo, "plugin", "lib", "sampo", src), "w").close()
        for mark in base_red:
            open(os.path.join(self.repo, mark), "w").close()
        self.git("add", "-A")
        self.git("commit", "-qm", "a Sampo tree with its stand-in runner and its scans")
        return os.path.join(self.repo, "plugin", "tests")

    def test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it(self):
        # T-7666: a combined merge turns the whole-tree scan red although each lane is green alone: the scan culls the lane
        self.scan_trunk()
        env = {"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"}
        a, bad, b = self.lane(1, "a.txt"), self.lane(2, "RED-test_state_write_inventory.StateWriteInventory"), self.lane(3, "b.txt")
        r = self.train(a, bad, b, env=env)
        out = r.stdout + r.stderr
        for name in ("a.txt", "b.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), f"{name} landed: {out}")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "RED-test_state_write_inventory.StateWriteInventory")),
                         "trunk never gets the scan's red")
        self.assertRegex(out, rf"left out {bad}: .*test_state_write_inventory")
        self.assertNotRegex(out, rf"left out ({a}|{b})")

    def test_a_multi_id_trains_left_out_lane_gets_a_lane_stop_record(self):
        """T-8268 step 9 (T-6302): a lane a multi-id train leaves out is parked on its brief (lane_stop), so the stop, the
        conflict count and the pilot read the same record the land's own park writes."""
        self.scan_trunk()
        env = {"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"}
        a, bad, b = self.lane(1, "a.txt"), self.lane(2, "RED-test_state_write_inventory.StateWriteInventory"), self.lane(3, "b.txt")
        r = self.train(a, bad, b, env=env)
        self.assertRegex(r.stdout + r.stderr, rf"left out {bad}: ")
        stop = str(c.find_brief(c.find_project(self.repo), bad).meta.get("lane_stop") or "")
        self.assertTrue(stop.startswith("refused"), (stop, r.stdout + r.stderr))
        self.assertEqual(str(c.find_brief(c.find_project(self.repo), a).meta.get("lane_stop") or "").startswith("refused"), False)

    def test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none(self):
        # T-7666: the batch's affected behavioural classes (the map's links of the changed files) gate the merge; a class
        # red on the base (test_by, linked to y.py) is forgiven and blames no lane; a class new on the merged tree culls
        self.scan_trunk(base_red=("RED-test_by.Old",))
        env = {"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"}
        a = self.lane(1, os.path.join("plugin", "lib", "sampo", "y.py"), "y\n")
        bad = self.lane(2, os.path.join("plugin", "lib", "sampo", "x.py"), "x\n")
        self.add_to_lane(2, "RED-test_bx.New")
        c3 = self.lane(3, "c.txt")
        r = self.train(a, bad, c3, env=env)
        out = r.stdout + r.stderr
        self.assertTrue(os.path.exists(os.path.join(self.repo, "c.txt")), out)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "plugin", "lib", "sampo", "y.py")), f"the base-red lane landed: {out}")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "RED-test_bx.New")), f"trunk never gets the new red: {out}")
        self.assertRegex(out, rf"left out {bad}: .*test_bx")
        self.assertNotRegex(out, rf"left out ({a}|{c3})")

    def test_a_flake_label_cannot_land_a_persistent_failure_on_a_green_base(self):
        self.scan_trunk()
        with open(os.path.join(c.find_project(self.repo).dir, "flakes.json"), "w") as f:
            json.dump({"flaky": {"test_bx.New": {"fails": 3, "passes": 1, "last": c.now()}}}, f)
        bad = self.lane(1, os.path.join("plugin", "lib", "sampo", "x.py"), "x\n")
        self.add_to_lane(1, "RED-test_bx.New")
        good = self.lane(2, "ok.txt")
        r = self.train(bad, good, check=False, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        self.assertTrue(os.path.exists(os.path.join(self.repo, "ok.txt")), out)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "RED-test_bx.New")), out)
        self.assertRegex(out, rf"left out {bad}: .*test_bx")
        self.assertNotRegex(out, rf"left out {good}")

    def test_a_known_flake_does_not_hide_a_different_assertion_in_a_base_red_test(self):
        self.scan_trunk(base_red=("RED-test_bx.New",),
                        after_red="if os.path.exists('changed'): first = 'AssertionError: new'\n")
        with open(os.path.join(c.find_project(self.repo).dir, "flakes.json"), "w") as f:
            json.dump({"flaky": {"test_bx.New": {"fails": 3, "passes": 1, "last": c.now()}}}, f)
        bad = self.lane(1, os.path.join("plugin", "lib", "sampo", "x.py"), "x\n")
        self.add_to_lane(1, "changed")
        good = self.lane(2, "ok.txt")
        r = self.train(bad, good, check=False, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        self.assertEqual([n for n in ("changed", "ok.txt") if os.path.exists(os.path.join(self.repo, n))], ["ok.txt"], out)
        self.assertRegex(out, rf"left out {bad}: .*test_bx")
        self.assertNotRegex(out, rf"left out {good}")

    def test_live_shape_a_class_red_on_the_merged_tree_that_the_flake_ledger_knows_culls_no_lane(self):
        # T-10409 and T-15170: require the class to pass on a fresh run. The other two fixtures stay red.
        self.scan_trunk(after_red="if red:\n"
                                  "    if os.path.exists(at('failed_once')):\n"
                                  "        red = []\n"
                                  "        open(at('passed_again'), 'w').close()\n"
                                  "    else:\n"
                                  "        open(at('failed_once'), 'w').close()\n")
        p = c.find_project(self.repo)
        with open(os.path.join(p.dir, "flakes.json"), "w") as f:
            json.dump({"flaky": {"test_bx.New": {"fails": 3, "passes": 1, "last": c.now()}}}, f)
        env = {"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"}
        a = self.lane(1, os.path.join("plugin", "lib", "sampo", "y.py"), "y\n")
        flaky = self.lane(2, os.path.join("plugin", "lib", "sampo", "x.py"), "x\n")
        self.add_to_lane(2, "RED-test_bx.New")
        c3 = self.lane(3, "c.txt")
        r = self.train(a, flaky, c3, env=env)
        out = r.stdout + r.stderr
        self.assertNotRegex(out, r"left out T-")
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "shape-records", "passed_again")), out)
        for name in ("c.txt", os.path.join("plugin", "lib", "sampo", "x.py"), "RED-test_bx.New"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), f"{name} landed: {out}")

    def test_live_shape_extra_run_is_one_parallel_call_and_names_what_its_cap_leaves_unrun(self):
        # T-10104: the extra names run as ONE run.py call (its -j workers run them in parallel), not serial LIVE_EXTRA_CHUNK
        # chunks; a cut run keeps the classes its record shows red and names the rest unrun; a spent wall runs none
        from sampo import train
        names = ["test_a.A", "test_b", "test_c", "test_d", "test_e", "test_f"]
        with mock.patch.object(train, "_shape_run", return_value=("green", "")) as run:
            self.assertEqual(train._extra_run("wt", names, 0)[:2], ([], names), "a spent wall runs none, names all")
            run.assert_not_called()
        with mock.patch.object(train, "_shape_run", return_value=("green", "")) as run:
            self.assertEqual(train._extra_run("wt", names, 1000)[:2], ([], []), "all green: no red, no unrun")
        self.assertEqual(run.call_count, 1, "N names make one run, not a serial run per chunk")
        self.assertEqual(run.call_args.args[1:3], (1000, "test_a::A, test_b, test_c, test_d, test_e, test_f"),
                         "the one run gets the whole wall and every name")

        def cut(path, wall, classes, priority=False, failed=None, sigs=None):
            failed += ["test_a.A"]  # the record shows this class red before the wall ran out
            return "cut", ""
        with mock.patch.object(train, "_shape_run", side_effect=cut):
            red, unrun, _secs = train._extra_run("wt", names, 1000)
        self.assertEqual(red, ["test_a.A"], "a cut run keeps the class its record shows red")
        self.assertEqual(unrun, names[1:], "the names it did not show red are named unrun, never forgiven or blamed")
        with mock.patch.object(train, "_shape_run", return_value=("red", "test_b")):
            self.assertEqual(train._extra_run("wt", names[:2], 1000)[0], ["test_b"])

    def test_live_shape_names_what_a_cut_run_or_a_deleted_module_leaves_unrun_and_the_base_gets_the_rest_of_the_wall(self):
        # T-7666: a cut repo-shape run names its extras unrun; a module the lane deleted is named unrun, never run green;
        # the base's re-run gets what the merged tree's extras left of the one wall, and a red it could not judge is
        # named and blamed on no lane
        from sampo import train
        files = ["plugin/lib/sampo/x.py"]
        self.scan_trunk()  # test_budget (a whole-tree scan) is not in this tree
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("cut", "", 0)), \
                mock.patch.object(train, "_live_unrun") as unrun, mock.patch.object(train, "_extra_run") as run:
            self.assertEqual(train._live_shape(self.repo, None, None, None, files=files).verdict, "cut")
        run.assert_not_called()
        self.assertEqual(list(unrun.call_args.args[1]),
                         list(train._live_extra_names(None, files, plugin=os.path.join(self.repo, "plugin"))),
                         "a cut run names its extras")
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green", "", 0)), \
                mock.patch.object(train, "_live_unrun") as unrun, \
                mock.patch.object(train, "_extra_run", return_value=([], [], 0)) as run:
            self.assertEqual(train._live_shape(self.repo, None, None, None, files=files).verdict, "green")
        self.assertIn("test_state_write_inventory", run.call_args.args[1])
        self.assertNotIn("test_budget", run.call_args.args[1], "a module the tree lacks is not run green")
        self.assertIn("test_budget", unrun.call_args_list[0].args[1], "and it is named unrun")
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green", "", 0)), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_state_write_inventory"]), \
                mock.patch.object(train, "_live_unrun") as unrun, \
                mock.patch.object(train, "_extra_run", return_value=(["test_state_write_inventory.X"], [], 40)), \
                mock.patch.object(train, "_base_extra_red", return_value=([], ["test_state_write_inventory"])) as base:
            got = train._live_shape(self.repo, object(), "main", "base", files=files)
        self.assertEqual(base.call_args.args[3], train.LIVE_BASE_EXTRA_WALL_S, "the base re-run gets its own wall (T-10104)")
        # T-12137: a base that ran out of time on a module the merged tree turned red is no proof either way: named unrun
        # (the post-merge verify runs it), not failed for time. The lane's own module stays red.
        self.assertEqual(got.verdict, "green", "a red the base ran out of time on is named unrun, not failed for time")
        self.assertIn("test_state_write_inventory", unrun.call_args.args[1])
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green", "", 0)), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_state_write_inventory"]), \
                mock.patch.object(train, "_live_unrun"), \
                mock.patch.object(train, "_extra_run", return_value=(["test_state_write_inventory.X"], [], 40)), \
                mock.patch.object(train, "_base_extra_red", return_value=([], ["test_state_write_inventory"])):
            got = train._live_shape(self.repo, object(), "main", "base", files=files,
                                    own=["test_state_write_inventory"])
        self.assertEqual((got.verdict, got.names), ("red", "test_state_write_inventory.X"),
                         "a red in a module the lane owns is never excused by a base time-out")

    def test_live_shape_extra_base_judgment_gets_its_own_wall_after_the_extras_spend_theirs(self):
        # T-10104: the extras' one run may spend the whole LIVE_EXTRA_WALL_S (a 900 s wall ran out with no verdict and the
        # base's red was never judged): the base's judgment of a red extra still gets its own bounded wall, never 0 s
        from sampo import train
        files = ["plugin/lib/sampo/x.py"]
        self.scan_trunk()
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green", "", 0)), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_state_write_inventory"]), \
                mock.patch.object(train, "_live_unrun"), \
                mock.patch.object(train, "_extra_run", return_value=(["test_state_write_inventory.X"], [],
                                                                    train.LIVE_EXTRA_WALL_S)) as run, \
                mock.patch.object(train, "_base_extra_red", return_value=([], [])) as base:
            train._live_shape(self.repo, object(), "main", "base", files=files)
        self.assertEqual(run.call_args.args[2], train.LIVE_EXTRA_WALL_S, "the extras run under their own wall, in one call")
        self.assertEqual(base.call_args.args[3], train.LIVE_BASE_EXTRA_WALL_S, "the base judgment's own wall")
        self.assertGreater(train.LIVE_BASE_EXTRA_WALL_S, 0, "and it is never what the extras left (0 s)")

    def shape_trunk(self, red_when, lease=None):
        """T-5806: a live project whose trunk has a stand-in shape runner: red (class test_docs) when `red_when(files)` holds
        of the data files present in its tree. Returns the file that counts each run.
        T-8258: `lease` = (file, symbol) is a builder's lease of another session the runner writes into the bus on its
        first run, as a builder takes one while the batch is judged: a lane that changes it is left out of a subset build."""
        self.fm("lane", "mode", "live")
        count = os.path.join(self.tmp, "shape-runs")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        first_run = ""
        if lease:
            from sampo import bus
            rec = {"session": "sess-other", "task": "T-9999", "project": c.find_project(self.repo).slug, "file": lease[0],
                   "symbol": lease[1], "until": time.time() + 3600, "advisory": False, "by": "scope"}
            path = os.path.join(bus._dir(), "leases.json")  # the bus dir: the runner's process reads the same state
            first_run = (f"if not os.path.exists({count!r}):\n"
                         f"    open({path!r}, 'w').write({json.dumps({'other': rec})!r})\n")
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("import os, sys\n"
                    f"{first_run}"
                    f"open({count!r}, 'a').write(os.getcwd() + ' ' + ','.join(sorted(os.listdir('.'))) + '\\n')\n"
                    f"if {red_when}:\n    print('  failed class: test_docs')\n    sys.exit(1)\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo tree with its runner")
        return count

    def test_live_shape_bisect_parks_the_one_lane_that_adds_the_red_class_and_lands_the_rest(self):
        # T-5806: a merged batch with one lane that adds a new repo-shape red stopped the whole land
        count = self.shape_trunk("os.path.exists('RED.txt')")
        a, bad, b = self.lane(1, "a.txt"), self.lane(2, "RED.txt"), self.lane(3, "b.txt")
        r = self.train(a, bad, b, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        for name in ("a.txt", "b.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), f"{name} landed: {out}")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "RED.txt")), "the culprit is not landed")
        self.assert_red_merge(bad, "RED.txt")
        self.assertRegex(out, rf"left out {bad}: .*test_docs")
        self.assertNotRegex(out, rf"left out ({a}|{b})")
        with open(count) as f:  # a red run reruns its failures: so count the judged trees
            trees = {line.split(" ", 1)[1] for line in f.read().splitlines()}
        # the batch, the base (T-5805: once, for the red), then the bisect: 6 trees at most, never one twice
        self.assertLessEqual(len(trees), 6, "a bisect of three lanes judges a few trees, each once: " + str(sorted(trees)))

    def test_live_shape_pair_parks_both_lanes_of_a_red_that_needs_them_together_and_lands_the_third(self):
        # T-5806: no lane is red alone: a lane-by-lane check would land both and turn trunk red
        self.shape_trunk("os.path.exists('P1.txt') and os.path.exists('P2.txt')")
        p1, c3, p2 = self.lane(1, "P1.txt"), self.lane(2, "c.txt"), self.lane(3, "P2.txt")
        r = self.train(p1, c3, p2, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        self.assertTrue(os.path.exists(os.path.join(self.repo, "c.txt")), out)
        for name in ("P1.txt", "P2.txt"):
            self.assertFalse(os.path.exists(os.path.join(self.repo, name)), f"{name} parked: {out}")
        self.assertRegex(out, rf"left out {p1}: .*test_docs")
        self.assertRegex(out, rf"left out {p2}: .*test_docs")
        self.assertNotRegex(out, rf"left out {c3}")

    def test_live_shape_a_lane_another_builder_leases_after_admission_lands_and_the_red_one_is_left_out(self):
        # T-8258, T-8969 AC1: 16:40 2026-11-29: a lane whose change lands in a symbol a live session leases refused a subset
        # build, and the subset's "does not merge" cut stopped the land with 0 of 31 lanes landed. The lease is taken after
        # the lanes were admitted (the first build), so the lane is not parked by it: it lands over the lease (an event
        # names it); the red lane alone is left out
        self.shape_trunk("os.path.exists('RED.txt')", lease=("b.txt", "*"))
        a, bad, b = self.lane(1, "a.txt"), self.lane(2, "RED.txt"), self.lane(3, "b.txt")
        r = self.train(a, bad, b, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")), f"a.txt landed: {out}")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "RED.txt")), "the culprit is not landed")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "b.txt")), f"the lane leased after admission lands: {out}")
        self.assertRegex(out, rf"left out {bad}: .*test_docs")
        self.assertNotRegex(out, rf"left out {b}")
        self.assertNotRegex(out, rf"left out {a}")
        self.assertNotRegex(out, r"does not merge", "a subset that merged its other lanes is judged, not cut")

    def test_live_shape_a_leased_lane_first_in_the_merge_order_is_a_prefix_of_its_own_and_the_rest_lands(self):
        # T-8258, T-8969 AC1: a prefix of the merge order that is only the leased lane merges nothing: it is the base's tree,
        # judged green, not a cut that stops the land (the search's prefixes are the lanes in merge order). The lease is
        # taken after admission, so the leased lane lands as it was admitted
        self.shape_trunk("os.path.exists('RED.txt')", lease=("b.txt", "*"))
        b, a, bad = self.lane(1, "b.txt"), self.lane(2, "a.txt"), self.lane(3, "RED.txt")
        r = self.train(b, a, bad, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")), f"a.txt landed: {out}")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "RED.txt")), "the culprit is not landed")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "b.txt")), f"the lane leased after admission lands: {out}")
        self.assertRegex(out, rf"left out {bad}: .*test_docs")
        self.assertNotRegex(out, rf"left out {b}")
        self.assertNotRegex(out, r"does not merge", "a subset that merged nothing is no cut")

    def test_live_shape_a_lane_leased_after_the_first_build_is_not_parked_and_the_land_goes_on(self):
        # T-9437, T-8969 AC1: 06:33 2026-12-01: a one-lane train merged, its repo-shape run was red, and a builder's lease taken
        # while it ran refused the lane in every subset build: the whole pool refused read as a cut and stopped the land with
        # "nothing landed and no lane parked". Admitted before the lease, the lane is judged by its red alone: it is left out
        # for the red class, never for the lease, and the land goes on
        self.shape_trunk("os.path.exists('RED.txt')", lease=("RED.txt", "*"))
        bad = self.lane(1, "RED.txt")
        r = self.train(bad, check=False, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        self.assertFalse(os.path.exists(os.path.join(self.repo, "RED.txt")), "the red lane is not landed")
        self.assertRegex(out, rf"{bad}: .*test_docs")
        self.assertNotRegex(out, r"does not merge|no lane parked", "a whole pool a lease refused is no cut")

    def test_shape_cull_tries_the_lanes_the_red_classes_name_first_and_stops_on_a_cut(self):
        # T-5806: the culprit-first split costs one run beyond the red one, and the batch's red is run once more (a rerun)
        from sampo import train
        red = lambda *names: train.ShapeVerdict("red", "test_docs") if set(names) & {"b"} else \
            train.ShapeVerdict("green", "")  # noqa: E731
        seen = []
        got = train._shape_cull(["a", "b", "c"], lambda s, **kw: seen.append(list(s)) or red(*s), suspects={"b"})
        self.assertEqual(list(got), ["b"])
        self.assertEqual(seen, [["a", "c"], ["a", "b", "c"], ["a", "b", "c"]],
                         "the rest of the batch first, then the suspect on it, then the batch's red once more")
        self.assertIn("test_docs", got["b"][0])
        self.assertEqual(got["b"][1], "test_docs")
        cut = lambda s, **kw: train.ShapeVerdict("cut", "")  # noqa: E731
        with self.assertRaises(c.PolicyError):
            train._shape_cull(["a", "b"], cut)

    def test_shape_cull_lands_a_batch_whose_red_no_prefix_reproduces_and_a_rerun_clears(self):
        # T-5806 review: a transient red on the batch run (every prefix green) parked the last two lanes
        from sampo import train
        calls = []

        def shape(sel, fresh=False):
            calls.append((list(sel), fresh))
            return train.ShapeVerdict("red", "test_docs") if len(sel) == 2 and not fresh else train.ShapeVerdict("green")
        self.assertEqual(train._shape_cull(["a", "b"], shape), {}, "nothing parked: the batch is green on its rerun")
        self.assertEqual(calls[-1], (["a", "b"], True), "the rerun is a fresh run, not the cached verdict")
        whole = lambda s, fresh=False: train.ShapeVerdict("green" if fresh or len(s) < 3 else "red", "test_docs")  # noqa: E731
        self.assertEqual(train._shape_cull(["a", "b", "c"], whole), {}, "three lanes, a transient red on the whole batch")
        self.assertEqual(train._shape_cull(["a", "b", "c"], whole, suspects={"c"}), {}, "and with a suspect named")

    def test_shape_cull_records_each_parked_lanes_own_classes(self):
        # T-5806 review: the lane_train_red event named the batch's classes for every parked lane
        from sampo import train
        cls = {"a": "test_x", "c": "test_y"}

        def shape(sel, fresh=False):
            names = [cls[i] for i in sel if i in cls]
            return train.ShapeVerdict("red", ", ".join(names)) if names else train.ShapeVerdict("green")
        got = train._shape_cull(["a", "b", "c"], shape)
        self.assertEqual({i: w[1] for i, w in got.items()}, {"a": "test_x", "c": "test_y"})

    def test_shape_cull_caps_the_fresh_seconds_it_spends_and_counts_no_cache_hit(self):
        # T-5806 review: 24 runs of a 1800 s wall held the train lock 12 h: the cap is summed fresh seconds
        from sampo import train
        every = lambda s, fresh=False: train.ShapeVerdict("red", "test_docs", secs=100.0)  # noqa: E731
        with self.assertRaises(c.PolicyError) as e:
            train._shape_cull(["a", "b", "c", "d", "e"], every, budget=250)
        self.assertRegex(str(e.exception), r"no lane parked")
        self.assertIn("250", str(e.exception))
        cached = lambda s, fresh=False: train.ShapeVerdict("red" if "f" in s else "green", "test_docs")  # noqa: E731
        got = train._shape_cull(list("abcdef"), cached, budget=1)
        self.assertEqual(list(got), ["f"], "runs from the cache cost no seconds")

    def narrow_trunk(self):
        """T-5853: a live project whose stand-in shape runner logs the classes each run was given (one line a run; a run
        naming `module::Class` runs only those) and is red on up to three classes: test_docs.Cls (RED.txt is in the tree),
        test_run.Other (OTH.txt, RED.txt not: a red the first run masks) and test_run.Wide (W.txt, neither of the others:
        again masked, and only a whole run sees it). Returns the log's path."""
        self.fm("lane", "mode", "live")
        log = os.path.join(self.tmp, "shape-args")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("import os, sys\n"
                    "args = sys.argv[1:]\n"
                    "if '--last' in args or '--known-red' in args:\n    sys.exit(3)\n"  # both only read a record: no run
                    f"open({log!r}, 'a').write(' '.join(args) + '\\n')\n"
                    "want = lambda k: not any('::' in a for a in args) or k.replace('.', '::') in args\n"
                    "has = os.path.exists\n"
                    "red = [k for k, on in (('test_docs.Cls', has('RED.txt')),\n"
                    "                       ('test_run.Other', has('OTH.txt') and not has('RED.txt')),\n"
                    "                       ('test_run.Wide', has('W.txt') and not has('RED.txt') and not has('OTH.txt'))) "
                    "if on and want(k)]\n"
                    "for k in red:\n    print('  failed class: ' + k)\n"
                    "sys.exit(1 if red else 0)\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo tree with its runner")
        return log

    def shape_runs(self, log):
        with open(log) as f:
            return [line.split() for line in f.read().splitlines()]

    def test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full(self):
        # T-5853: 11 subset trees at about 4 min each held a train for 40 min; the red classes alone run in seconds
        log = self.narrow_trunk()
        full = list(c.repo_shape_modules())
        ids = [self.lane(1, "a.txt"), self.lane(2, "RED.txt"), self.lane(3, "b.txt"), self.lane(4, "d.txt")]
        r = self.train(*ids, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        for name in ("a.txt", "b.txt", "d.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), f"{name} landed: {out}")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "RED.txt")), "the culprit is not landed")
        runs = self.shape_runs(log)
        narrow = [x for x in runs if x != full]
        self.assertTrue(narrow, f"the cull ran subset trees: {runs}")
        self.assertTrue(all(x == ["test_docs::Cls"] for x in narrow), f"a subset tree runs only the red class: {narrow}")
        self.assertEqual(len(runs) - len(narrow), 3, f"whole runs: the batch, the base, the kept build once: {runs}")

    def test_live_shape_cull_probes_leave_unrun_extras_to_whole_candidates(self):
        # T-14056 (T-12243): a diagnostic tree must neither spend nor drain the landing tree's carry.
        log = self.narrow_trunk()
        with open(os.path.join(self.repo, "plugin", "tests", "test_slow.py"), "w") as f:
            f.write("# pending from an earlier train\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a pending test")
        base = self.git("rev-parse", "HEAD")
        ids = [self.lane(1, "a.txt"), self.lane(2, "RED.txt")]
        p = c.find_project(self.repo)
        c.update_meta(p, **{train.LIVE_UNRUN_KEY: ["test_slow"]})
        attempts = []

        def overrun(path, names, wall, sigs=None, tests=None):
            attempts.append((self.git("rev-parse", "HEAD^{tree}", cwd=path), names, train._live_count_state(p)))
            return [], list(names), 1.0

        with mock.patch.object(train, "_live_extra_names", return_value=[]), \
                mock.patch.object(train, "_extra_run", side_effect=overrun), \
                mock.patch.object(train, "_live_timing", side_effect=c.PolicyError("stop before publish")), \
                self.assertRaisesRegex(c.PolicyError, "stop before publish"):
            train.train(p, self.repo, ids, defer_verify=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), base)
        self.assertIn(["test_docs::Cls"], self.shape_runs(log))
        self.assertEqual([names for _, names, _ in attempts], [["test_slow"], ["test_slow"]])
        (batch, _, _), (kept, _, prior) = attempts
        self.assertNotEqual(batch, kept)
        self.assertEqual(prior, {"base": base, "tree": batch, "n": {"test_slow": 1}})
        self.assertEqual(train._live_count_state(p), {"base": base, "tree": kept, "n": {"test_slow": 1},
                                                      "earlier": [{"tree": batch, "n": {"test_slow": 1}}]})
        self.assertEqual(train._live_carried(p), ["test_slow"])

    def test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it(self):
        # T-5853: the narrowed subsets never ran test_run.Other: the kept build's whole run does, and splits it once
        log = self.narrow_trunk()
        full = list(c.repo_shape_modules())
        ids = [self.lane(1, "a.txt"), self.lane(2, "RED.txt"), self.lane(3, "OTH.txt"), self.lane(4, "d.txt")]
        r = self.train(*ids, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        for name in ("a.txt", "d.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), f"{name} landed: {out}")
        for name in ("RED.txt", "OTH.txt"):
            self.assertFalse(os.path.exists(os.path.join(self.repo, name)), f"{name} parked: {out}")
        self.assertRegex(out, rf"left out {ids[1]}: .*test_docs.Cls")
        self.assertRegex(out, rf"left out {ids[2]}: .*test_run.Other")
        runs = self.shape_runs(log)
        self.assertEqual({tuple(x) for x in runs if x != full}, {("test_docs::Cls",), ("test_run::Other",)},
                         f"each split narrows to its own classes: {runs}")
        self.assertEqual(runs.count(full), 4, f"whole runs: the batch, the base, the kept build of each split: {runs}")

    def named_trunk(self, body):
        """A live project with a recording() runner. `body` sets `red` from the files in the tree and `want`, the classes a
        narrowed run was asked for."""
        self.fm("lane", "mode", "live")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write(self.recording("want = [a.replace('::', '.') for a in args if '::' in a]\n"
                                   "red = []\n"
                                   f"{body}"
                                   "red = [t for t in red if not want or t.rpartition('.')[0] in want]\n"))
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo tree with its runner")

    def test_live_shape_changed_assertion_with_the_same_test_name_parks_only_its_lane(self):
        self.named_trunk("red = ['test_docs.Cls.test_old']\n"
                         "if os.path.exists('a.txt'): first = 'AssertionError: new item'\n")
        a, b = self.lane(1, "a.txt"), self.lane(2, "b.txt")
        r = self.train(a, b, check=False, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        self.assertEqual([n for n in ("a.txt", "b.txt") if os.path.exists(os.path.join(self.repo, n))], ["b.txt"], out)
        self.assertRegex(out, rf"left out {a}: .*test_docs\.Cls\.test_old")
        self.assertNotRegex(out, rf"left out {b}")

    def test_live_shape_a_new_red_test_in_a_class_red_on_trunk_parks_its_lane_and_lands_the_rest(self):
        # second review of T-10646: trunk is red on Cls.test_old; lane A breaks Cls.test_new. A was put back, as its class is
        # red on trunk, and the final check then stopped every land without naming it
        self.named_trunk("red = ['test_docs.Cls.test_old'] + ['test_docs.Cls.test_new'] * os.path.exists('a.txt')\n")
        a, b = self.lane(1, "a.txt"), self.lane(2, "b.txt")
        r = self.train(a, b, check=False, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        landed = [n for n in ("a.txt", "b.txt") if os.path.exists(os.path.join(self.repo, n))]
        self.assertEqual(landed, ["b.txt"], out)
        self.assertRegex(out, rf"left out {a}: .*test_docs\.Cls\.test_new")
        self.assertNotRegex(out, rf"left out {b}")

    def test_live_shape_cull_all_red_a_class_red_in_every_subset_tree_parks_no_lane_and_the_land_says_so(self):
        # T-5880: 16 of 16 lanes parked at 10:05 for a class that flaked under load: the base is run on it once, alone
        # the base is green on its whole run (the first) and red on the narrowed rerun
        self.named_trunk("if any(map(os.path.exists, ('a.txt', 'b.txt', 'd.txt'))) or want:\n    red = ['test_docs.Cls.test_old']\n")
        ids = [self.lane(1, "a.txt"), self.lane(2, "b.txt"), self.lane(3, "d.txt")]
        r = self.train(*ids, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        for name in ("a.txt", "b.txt", "d.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), f"{name} landed: {out}")
        self.assertNotRegex(out, r"left out ")
        self.assertIn("repo-shape class test_docs.Cls red in all 3 subset trees: base rerun red, no lane parked for it", out)
        for tid in ids:
            self.assertNotIn("left out of a merge train", json.dumps(json.loads(
                self.fm("task", "show", tid, "--json").stdout).get("log", "")), f"{tid} is not parked")

    def test_live_shape_a_load_flake_on_a_lane_never_lands_the_pair_red_beside_it(self):
        # T-10646 review: a lane parked for a load flake was put back, and the whole batch landed with the other class still red
        self.fm("lane", "mode", "live")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("import os, sys\n"
                    "args = sys.argv[1:]\n"
                    "if '--last' in args or '--known-red' in args:\n    sys.exit(3)\n"
                    "a, b = os.path.exists('a.txt'), os.path.exists('b.txt')\n"
                    "red = []\n"
                    # red beside other classes (the load), green when it is the only class asked for
                    "if a and args != ['test_fast_equiv::Passthrough']:\n    red.append('test_fast_equiv.Passthrough')\n"
                    "if a and b and 'test_fast_equiv::Passthrough' != ' '.join(args):\n    red.append('test_docs.Cls')\n"
                    "for k in red:\n    print('  failed class: ' + k)\n"
                    "sys.exit(1 if red else 0)\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo tree with its runner")
        ids = [self.lane(1, "a.txt"), self.lane(2, "b.txt")]
        r = self.train(*ids, check=False, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        self.assertIn("test_fast_equiv.Passthrough was red under load, run again alone: green", out)
        landed = [n for n in ("a.txt", "b.txt") if os.path.exists(os.path.join(self.repo, n))]
        self.assertEqual(landed, ["b.txt"], f"the two together are red on test_docs.Cls: {out}")

    def test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked(self):
        # T-5853: one more split, then the land stops: a lane parked in the first round is not parked for a refused land
        self.narrow_trunk()
        ids = [self.lane(1, "a.txt"), self.lane(2, "RED.txt"), self.lane(3, "OTH.txt"), self.lane(4, "W.txt")]
        head = self.git("rev-parse", "HEAD")
        r = self.train(*ids, check=False, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertEqual(self.git("rev-parse", "HEAD"), head, "nothing landed")
        self.assertIn("test_run.Wide", out)
        self.assertIn("nothing landed", out)
        self.assertNotRegex(out, r"left out ")
        for tid in ids:
            self.assertNotIn("left out of a merge train", json.dumps(json.loads(
                self.fm("task", "show", tid, "--json").stdout).get("log", "")), f"{tid} is not parked")

    def test_shape_run_names_the_classes_it_is_given_and_a_class_the_tree_lacks_is_not_red(self):
        # T-5853: `module.Class` runs as run.py's `module::Class`; a name no test matches fails the whole run there
        from sampo import train
        cmds = []

        def run(path, cmd, wall, **kw):
            cmds.append(cmd)
            if "test_gone::Cls" in cmd:
                return 1, "run.py: no test matches test_gone::Cls\n"
            return 0, ""
        with mock.patch.object(c, "run_command", side_effect=run), mock.patch.object(c, "run_record", return_value=None):
            self.assertEqual(train._shape_run("/t", 5, "test_docs.Cls, test_run.Other"), ("green", ""))
            self.assertTrue(cmds[0].endswith("run.py test_docs::Cls test_run::Other"), cmds[0])
            cmds.clear()
            self.assertEqual(train._shape_run("/t", 5, "test_gone.Cls, test_run.Other"), ("green", ""))
            self.assertEqual(len(cmds), 2, "the name no test matches is dropped and the rest run")
            self.assertTrue(cmds[1].endswith("run.py test_run::Other"), cmds[1])
            cmds.clear()
            self.assertEqual(train._shape_run("/t", 5, "test_gone.Cls"), ("green", ""), "a class the tree lacks: no red")
            self.assertEqual(len(cmds), 1)
            cmds.clear()
            train._shape_run("/t", 5, "bad name; rm -rf x, a.b.c")
            self.assertEqual(len(cmds), 1)
            self.assertIn(" ".join(c.repo_shape_modules()), cmds[0], "a name that is no class id runs the whole set")
            self.assertNotIn("rm", cmds[0])

    def test_shape_run_of_the_land_takes_freed_slots_ahead_of_builders(self):
        # T-8484: train 1's batch run waited 30 min for a test slot as an ordinary run behind five builders' runs and was
        # cut at its 1800 s wall: nothing landed. The land's runs (batch, base, extra) ask for priority; a lane's own
        # stage and the builder return check stay ordinary (a check child carries its own priority in its environment).
        from sampo import train
        import tempfile
        prio = []
        with mock.patch.object(c, "run_command", side_effect=lambda *a, **kw: prio.append(kw.get("priority", False)) or (0, "")), \
                mock.patch.object(c, "run_record", return_value=None):
            train._shape_run("/t", 5)
            train._shape_run("/t", 5, "test_docs.Cls", priority=True)
        self.assertEqual(prio, [False, True])
        asked = []

        def shape(path, wall=None, classes=None, priority=False, failed=None, tests=None, sigs=None):  # tests: T-6681's own modules
            asked.append(priority)
            return "green", ""
        with mock.patch.object(train, "_shape_run", side_effect=shape), \
                mock.patch.object(train, "_shape_tree", return_value=True), \
                mock.patch.object(train, "_git", return_value=mock.Mock(returncode=0)), \
                mock.patch.object(train, "_base_shape_cached", return_value=None), \
                mock.patch.object(c, "scratch_tree", return_value="/nonexistent-t8484"), \
                mock.patch.object(c, "scratch_release"), mock.patch.object(c, "lock"), \
                mock.patch.object(c, "read_meta", return_value={}), mock.patch.object(c, "write_meta"):
            train._repo_shape_verdict("/t")
            train._repo_shape_verdict("/t", classes="test_docs.Cls")
            train._extra_run("/t", ["test_docs.Cls"], 60)
            p = type("Project", (str,), {"dir": "/p"})("/p")  # the base's entry is written under the project's lock
            train._base_shape_red(p, "/main", "abc")
            train._base_shape_rerun(p, "/main", "abc", "test_docs.Cls")
        self.assertEqual(asked, [True] * 5, "every run the land makes asks for a freed slot first")

    def test_shape_run_a_red_class_that_prints_the_no_match_phrase_stays_red(self):
        # T-5853 review: the phrase is only run.py's own early exit (no test ran); a class's output may echo it
        from sampo import train
        cmds = []

        def run(path, cmd, wall, **kw):
            cmds.append(cmd)
            return 1, ("run.py: no test matches test_run::Other\n.F\nRan 3 tests in 0.1s\nFAILED (failures=1)\n"
                       "  failed class: test_run.Other\n")
        with mock.patch.object(c, "run_command", side_effect=run), mock.patch.object(c, "run_record", return_value=None):
            self.assertEqual(train._shape_run("/t", 5, "test_run.Other"), ("red", "test_run.Other"))
        self.assertEqual(len(cmds), 1, "the name was not dropped")

    def test_shape_run_a_module_that_fails_to_import_is_run_bare_not_dropped_as_green(self):
        # T-5853 review: run.py names a failed import `unittest.loader._FailedTest.<module>`, so `module::Class` matches
        # nothing there: the module exists in the tree, so it runs whole and its import failure is the red
        from sampo import train
        tree = os.path.join(self.tmp, "tree")
        os.makedirs(os.path.join(tree, "plugin", "tests"))
        with open(os.path.join(tree, "plugin", "tests", "test_bad.py"), "w") as f:
            f.write("import nothing_here\n")
        cmds = []

        def run(path, cmd, wall, **kw):
            cmds.append(cmd)
            if "::" in cmd:
                return 1, "run.py: no test matches " + ", ".join(w for w in cmd.split() if "::" in w) + "\n"
            return 1, "  failed class: unittest.loader._FailedTest\n"
        with mock.patch.object(c, "run_command", side_effect=run), mock.patch.object(c, "run_record", return_value=None):
            got = train._shape_run(tree, 5, "test_bad.Cls, test_gone.Cls")
        self.assertEqual(got[0], "red", got)
        self.assertEqual(len(cmds), 2, cmds)
        self.assertTrue(cmds[1].endswith("run.py test_bad"), "the bare module stays, the class of no module is dropped")

    def test_shape_run_keeps_a_red_runs_output_where_it_is_asked_and_a_green_run_keeps_none(self):  # T-7901
        keep = os.path.join(self.tmp, "kept", "precheck-shape-T-9.log")

        def red(path, cmd, wall, **kw):
            return 1, "F\nRan 1 test\nFAILED (failures=1)\n  failed class: test_docs.MapShards\nAssertionError: a line\n"
        with mock.patch.object(c, "run_command", side_effect=red), mock.patch.object(c, "run_record", return_value=None):
            self.assertEqual(train._shape_run("/t", 5, "test_docs.MapShards", keep=keep), ("red", "test_docs.MapShards"))
        with open(keep, encoding="utf-8") as f:
            self.assertIn("AssertionError: a line", f.read(), "the red run's own output is kept for the refusal to name")
        green = os.path.join(self.tmp, "kept", "green.log")
        with mock.patch.object(c, "run_command", return_value=(0, "ok\n")):
            self.assertEqual(train._shape_run("/t", 5, "test_docs.MapShards", keep=green), ("green", ""))
        self.assertFalse(os.path.exists(green))

    def test_sig_line_tags_the_per_run_values_and_keeps_the_numbers_that_grow(self):  # T-9056 review
        same = [
            "AssertionError: '/run/user/1000/tmpfqp72q4v/repo' unexpectedly found",
            "AssertionError: '/tmp/fmtest-812-q0ab/repo'   unexpectedly\tfound",
            "AssertionError: '/var/tmp/x/y' unexpectedly found",
        ]
        self.assertEqual(len({train._sig_line(t) for t in same}), 1, "a temp folder is no part of the red's text")
        self.assertEqual(train._sig_line("ran in 3.2s, pid 4121, 0x7f3a2c10, at 2026-12-01T10:00:00Z"),
                         "ran in <dur>, pid <n>, <hex>, at <time>")
        self.assertEqual(train._sig_line("uuid 1b4e28ba-2fa1-41d2-883f-0016d3cca427 gone"), "uuid <uuid> gone")
        self.assertNotEqual(train._sig_line("SessionStart injected 1200 bytes"),
                            train._sig_line("SessionStart injected 1506 bytes"), "a number that grew is a new text")

    def _return_shape_with(self, merged_red, trunk_red):
        """lanes._return_shape over a faked merge: the merged tree runs red on `merged_red`, trunk's own tree on
        `trunk_red` (None: trunk's tree is never run). (the refusal, the runs made as (tree, classes, keep))"""
        runs, keep = [], os.path.join(self.tmp, "precheck-shape-T-9.log")

        def extract(wt, rev, dst, **kw):
            os.makedirs(os.path.join(dst, "plugin", "tests"))
            with open(os.path.join(dst, "plugin", "tests", "run.py"), "w") as runner:
                runner.write("raise AssertionError('fixture uses train._shape_run')\n")
            with open(os.path.join(dst, "REV"), "w") as f:
                f.write(rev)

        def shape(path, wall=None, classes=None, priority=False, keep=None, tests=None, sigs=None):
            with open(os.path.join(path, "REV")) as f:
                rev = f.read()
            runs.append((rev, classes, keep))
            red = merged_red if rev == "mergedtree" else trunk_red
            if keep:
                with open(keep, "w") as f:
                    f.write("the run's output\n")
            return ("red", ", ".join(red)) if red else ("green", "")
        with mock.patch.object(lanes, "_git", return_value=mock.Mock(returncode=0, stdout="mergedtree\n")), \
                mock.patch.object(lanes, "_extract_archive", side_effect=extract), \
                mock.patch.object(train, "_shape_run", side_effect=shape):
            return lanes._return_shape("/wt", "lane", "trunksha", "T-9", keep=keep), runs, keep

    def test_shape_run_at_precheck_forgives_a_class_red_on_trunks_own_tree_and_names_the_kept_output(self):  # T-7901
        why, runs, keep = self._return_shape_with(["test_docs.MapShards", "test_run.EnvClassified"],
                                                  ["test_docs.MapShards"])
        self.assertEqual([r[0] for r in runs], ["mergedtree", "trunksha"], "the red classes run again on trunk's tree")
        self.assertEqual(runs[0][2], keep, "the merged run keeps its output")
        self.assertEqual(runs[1][1], "test_docs.MapShards, test_run.EnvClassified", "only the red classes run again")
        self.assertIn("test_run.EnvClassified", why)
        self.assertNotIn("(test_docs.MapShards", why, "a class trunk's own tree fails too is not the lane's")
        self.assertIn(keep, why, "the refusal names the kept output")
        why, runs, _ = self._return_shape_with(["test_docs.MapShards"], ["test_docs.MapShards"])
        self.assertEqual(why, "", "every red class is red on trunk too: the lane breaks nothing (the land lets it by)")
        why, runs, _ = self._return_shape_with(["test_docs.MapShards"], [])
        self.assertIn("test_docs.MapShards", why, "green on trunk's tree: the merge turned it red")
        why, runs, _ = self._return_shape_with([], None)
        self.assertEqual((why, len(runs)), ("", 1), "a green merge runs nothing more")

    def test_a_plain_merge_refuses_a_shape_run_it_cannot_judge_when_strict(self):  # T-11542: no gate ran, so a cut tree is no pass
        def cut(*a, **kw):
            raise ValueError("past the archive cap")
        with mock.patch.object(lanes, "_git", return_value=mock.Mock(returncode=0, stdout="mergedtree\n")), \
                mock.patch.object(lanes, "_extract_archive", side_effect=cut), \
                mock.patch.object(train, "_shape_run", side_effect=AssertionError("no run on a cut tree")):
            self.assertEqual(lanes._return_shape("/wt", "lane", "trunksha", "T-9"), "", "the default: a cut is no verdict")
            why = lanes._return_shape("/wt", "lane", "trunksha", "T-9", strict=True)
        self.assertIn("T-9", why)
        self.assertIn("could not be run", why)

    def test_the_shape_run_no_gate_repeats_gets_time_for_the_load(self):  # T-15695: cut at 300 s at load 50, a merge was refused
        walls = []

        def extract(wt, rev, dst, **kw):
            os.makedirs(os.path.join(dst, "plugin", "tests"))
            open(os.path.join(dst, "plugin", "tests", "run.py"), "w").close()

        def shape(path, wall, *a, **kw):
            walls.append(wall)
            return "green", ""
        with mock.patch.object(lanes, "_git", return_value=mock.Mock(returncode=0, stdout="mergedtree\n")), \
                mock.patch.object(lanes, "_extract_archive", side_effect=extract), \
                mock.patch.object(c, "load_factor", return_value=3), mock.patch.object(train, "_shape_run", side_effect=shape):
            for strict in (True, False):
                self.assertEqual(lanes._return_shape("/wt", "lane", "trunksha", "T-9", strict=strict), "")
        self.assertEqual(walls, [3 * lanes._RETURN_SHAPE_WALL_S, lanes._RETURN_SHAPE_WALL_S], "a cut the land's gate makes good stays short")

    def test_live_shape_refuses_a_batch_when_the_base_has_no_shape_verdict_and_parks_no_lane(self):
        # T-5806 review: a base cut says so (no lane is blamed for a class the base may carry), and names no wall it was not cut at
        self.shape_trunk("os.path.exists('RED.txt') or (not os.path.exists('a.txt') and sys.exit(1))")  # the bare base: no class named
        a, bad = self.lane(1, "a.txt"), self.lane(2, "RED.txt")
        head = self.git("rev-parse", "HEAD")
        r = self.train(a, bad, check=False, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertEqual(self.git("rev-parse", "HEAD"), head, "nothing landed")
        self.assertRegex(out, r"base .*no verdict")
        self.assertNotRegex(out, rf"left out {bad}")

    def test_live_shape_an_extra_module_only_red_on_a_base_with_no_verdict_carries_no_repo_reds_and_is_not_refused(self):
        # T-7756: the symptom "the repo-shape run of the base ... has no verdict" came from a red of the extra modules alone;
        # the batch's guard refuses only a red with repo_reds, so this red must carry none (test_train.ShapeExtraRed covers the split)
        rep = train.ShapeVerdict("green", "", 1.0)
        with mock.patch.object(train, "_repo_shape_verdict", return_value=rep), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_suite_hygiene"]), \
                mock.patch.object(train.os.path, "isfile", return_value=True), \
                mock.patch.object(train, "_extra_run", return_value=(["test_suite_hygiene.SuiteHygiene"], [], 1.0)), \
                mock.patch.object(train, "_base_extra_red", return_value=([], [])), \
                mock.patch.object(train, "_base_shape_cached", return_value=None), \
                mock.patch.object(train, "_live_unrun"), mock.patch.object(train, "_trunk_red_capture"):
            got = train._live_shape(self.repo, object(), "main", "base", files=["plugin/lib/sampo/x.py"], own=[])
        self.assertEqual((got.verdict, got.repo_reds), ("red", ""), got)

    def test_live_mode_is_a_project_switch_and_full_gate_forces_gated(self):
        from sampo import train
        p = c.find_project(self.repo)
        self.assertFalse(train.live_mode(p), "a project is gated until it says live")
        self.assertIn("gated", self.fm("lane", "mode").stdout)
        self.fm("lane", "mode", "live")
        self.assertTrue(train.live_mode(p))
        with mock.patch.dict(os.environ, {"FOREMAN_FULL_GATE": "1"}):
            self.assertFalse(train.live_mode(p))
        self.assertNotEqual(self.fm("lane", "mode", "fast", check=False).returncode, 0)
        self.fm("lane", "mode", "gated")
        self.assertFalse(train.live_mode(p))

    def test_a_lane_cannot_flip_the_project_to_live(self):  # adversary: a builder in its own lane must not set train_mode=live
        from sampo import train
        p = c.find_project(self.repo)
        self.lane(1, "a.txt")
        r = self.fm("lane", "mode", "live", cwd=os.path.join(self.tmp, "lane1"), check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertFalse(train.live_mode(p))

    def test_live_mode_behind_verify_runs_the_projects_gates_when_the_repo_has_no_sampo_runner(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        c.update_meta(p, checks=["cargo fmt --check", "cargo test"])
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": ""}):
            self.assertEqual(lanes.pm_cmd(self.repo, p=p), "", "a gated project with no runner lands unverified as before")
            self.fm("lane", "mode", "live")
            self.assertEqual(lanes.pm_cmd(self.repo, p=p), "( cargo fmt --check ) && ( cargo test )")
            self.assertEqual(lanes.pm_cmd(self.repo), "", "no project, no fallback")

    def test_live_selfgate_times_each_lane_only_after_the_merged_batch_was_held(self):
        # T-5446: the paired hook bench ran 5-12 min per lane; a live train times the merged batch once
        from sampo import lanes, selfgate, train
        p = c.find_project(self.repo)
        b = mock.Mock(id="T-1", meta={})
        seen = []
        with mock.patch.object(lanes, "land_holds", lambda *a, **k: seen.append(k.get("timing")) or ""):
            train._held(p, b, self.repo, "HEAD")
            self.fm("lane", "mode", "live")
            train._held(p, b, self.repo, "HEAD")
            base = self.git("rev-parse", "HEAD").strip()
            with mock.patch.object(selfgate, "gate", lambda *a, **k: ["hook Stop p95 100.0 -> 140.0 ms"]):
                self.assertTrue(train._live_timing(p, self.repo, self.repo, base, ["plugin/lib/sampo/x.py"]))  # T-5935: a benched file
            self.assertTrue(c.read_meta(p).get(train.LIVE_TIMING_HOLD))
            train._held(p, b, self.repo, "HEAD")
            with mock.patch.object(selfgate, "gate", lambda *a, **k: []):
                self.assertEqual(train._live_timing(p, self.repo, self.repo, base, ["plugin/lib/sampo/x.py"]), [])
            self.assertFalse(c.read_meta(p).get(train.LIVE_TIMING_HOLD))
            train._held(p, b, self.repo, "HEAD")
        self.assertEqual(seen, [True, False, True, False],
                         "gated times each lane; live times none until a merged hold, then each until one lands")

    def test_holds_run_four_at_once_and_keep_the_candidate_order(self):
        # T-5465: 55 lanes' holds one by one took about 18 min at about 20 s a lane
        p = c.find_project(self.repo)
        live, peak, lock = [0], [0], threading.Lock()
        # Two groups of four must rendezvous. The timeout guards a broken pool, not scheduler speed.
        barrier = threading.Barrier(4, timeout=10)
        seen = []

        def held(p_, b, main, tip):
            with lock:
                seen.append(tip)
                live[0] += 1
                peak[0] = max(peak[0], live[0])
            barrier.wait()
            with lock:
                live[0] -= 1
            return f"held {b.id}" if b.id in ("T-2", "T-5") else ""
        lanes_tips = [(mock.Mock(id=f"T-{i}"), f"tip{i}") for i in range(1, 9)]
        with mock.patch.dict(os.environ), mock.patch.object(train, "_held", held):
            # Direct unittest runs inherit operator settings that run.py normally strips.
            os.environ.pop("SAMPO_HOLD_JOBS", None)
            os.environ.pop("FOREMAN_HOLD_JOBS", None)
            got = train._holds(p, self.repo, lanes_tips)
        self.assertCountEqual(seen, [tip for _, tip in lanes_tips])
        self.assertEqual(got, ["", "held T-2", "", "", "held T-5", "", "", ""])
        self.assertEqual(peak[0], 4)
        with mock.patch.object(train, "_held", side_effect=c.PolicyError("boom")), self.assertRaises(c.PolicyError):
            train._holds(p, self.repo, lanes_tips[:3])

    def test_live_mode_holds_only_a_red_check(self):
        from sampo import train
        p = c.find_project(self.repo)
        b = mock.Mock(meta={"accepted_tip": "sha"}, path="")  # T-5968: reviewed at that tip (no ledger: no pilot verdicts, T-6223)
        # T-12571: a brief with no lane folder is held by its sync groups, so the review is stubbed: this test is the check's hold
        with mock.patch.object(train, "live_mode", return_value=True), \
                mock.patch.object(lanes, "review_hold", return_value=""):
            for line, held in (("held: check queued behind 2 running at most (pid 1)", False),
                               ("held: check running (pid 1); it joins the land when green", False),
                               ("held: check red: test_x.X; the checker's code has changed since it ran: accept", False),
                               ("held: check red: test_x.X; left out, no retry until the tip moves", True)):
                with mock.patch.object(train, "_check_hold", return_value=line):
                    self.assertEqual(bool(train._lane_hold(p, b, "sha", self.repo)), held, line)
            with mock.patch.object(train, "_check_hold", return_value=None), \
                    mock.patch.object(train, "_unchecked", return_value="held: no passing affected check"):
                self.assertIsNone(train._lane_hold(p, b, "sha", self.repo), "no check on record: the behind suite judges it")

    def test_gate_runs_hold_tests_to_the_projects_cpu_baseline(self):  # T-3757
        seen = os.path.join(self.tmp, "cpu-env")
        self.fm("check", "add", f'echo "$SAMPO_CPU_BASE $SAMPO_CPU_GATE" >> {seen}')
        self.train(self.lane(1, "a.txt"))
        base, gate = open(seen).read().split()[:2]
        self.assertTrue(base.endswith(os.sep + "test-cpu.json") and os.path.isabs(base), base)
        self.assertEqual(gate, "1")

    def test_a_breaking_lane_is_named_and_left_out_within_the_gate_budget(self):
        ids = [self.lane(1, "a.txt"), self.lane(2, "b.txt"), self.lane(3, "c.txt"), self.lane(4, "BREAK")]
        r = self.train(*ids)
        self.assertIn(ids[3], r.stdout)
        self.assertLessEqual(self.gate_runs(), 1 + math.ceil(math.log2(4)), r.stdout)
        for name in ("a.txt", "b.txt", "c.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), name)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "BREAK")))
        for tid in ids[:3]:
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), self.meta(tid))
        self.assertFalse(self.meta(ids[3]).get("lane_stop", "").startswith("merged"))
        self.assertNotIn("train", self.git("worktree", "list"), "the scratch worktree is gone")

    def test_a_middle_culprit_costs_one_regate_more(self):
        ids = [self.lane(1, "a.txt"), self.lane(2, "BREAK"), self.lane(3, "c.txt"), self.lane(4, "d.txt")]
        r = self.train(*ids)
        self.assertLessEqual(self.gate_runs(), 2 + math.ceil(math.log2(4)), r.stdout)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "d.txt")))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "BREAK")))

    def test_check_reuses_the_train_pass_when_only_changelog_and_mirror_changed(self):
        # T-10769: a changed CHANGELOG reuses a gate pass only when a runner reads it clean (as test_train.ReusePass)
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("import sys\nsys.exit(0)  # a stand-in: test_docs.Judgment reads clean\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a runner that reads the changelog")
        self.train(self.lane(1, "a.txt"), self.lane(2, "b.txt"))
        self.assertEqual(self.gate_runs(), 1)
        with open(os.path.join(self.repo, "CHANGELOG.md"), "w") as f:
            f.write("- a line the close adds\n")
        os.makedirs(os.path.join(self.repo, ".sampo"), exist_ok=True)
        with open(os.path.join(self.repo, ".sampo", "STATE.md"), "w") as f:
            f.write("mirror\n")
        self.assertIn("cached", self.fm("check").stdout)
        self.assertEqual(self.gate_runs(), 1, "no gate ran")
        with open(os.path.join(self.repo, "a.txt"), "w") as f:
            f.write("changed code\n")
        self.fm("check")
        self.assertEqual(self.gate_runs(), 2, "a code change reruns the gates")

    def test_a_conflicting_lane_is_skipped_with_its_files_and_main_only_fast_forwards(self):
        from pathlib import Path
        a = self.lane(1, "same.txt", "one\n", ac="grep -qx one same.txt", step="write same.txt")
        b = self.lane(2, "same.txt", "two\n", ac="grep -qx two same.txt", step="write same.txt")
        d = self.lane(3, "d.txt", "three\n", ac="grep -qx three d.txt", step="write d.txt")
        r = self.train(a, b, d)
        self.assertIn(b, r.stdout)
        self.assertIn("same.txt", r.stdout)
        self.assertEqual(Path(self.repo, "same.txt").read_text(), "one\n")
        self.assertEqual(Path(self.repo, "d.txt").read_text(), "three\n")
        self.assertFalse(os.path.exists(os.path.join(self.repo, ".git", "MERGE_HEAD")))
        self.assertEqual(self.git("reflog", "-n", "1", "--format=%gs").split()[0], "merge", "one fast-forward")
        self.assertFalse(self.meta(b).get("lane_stop", "").startswith("merged"))
        published = self.git("rev-parse", "HEAD")
        for n in (1, 2, 3):
            tip = self.git("rev-parse", f"foreman/lane{n}")
            self.assertEqual(self.git("merge-base", published, tip) == tip, n != 2)
        self.assertNotEqual(self.meta(b)["status"], "done")
        # Replay the exact request in a fresh process, without renewing the reviews.
        self.fm("lane", "train", ",".join((a, b, d)))
        self.assertEqual(self.git("rev-parse", "HEAD"), published)
        self.assertNotEqual(self.meta(b)["status"], "done")
        self.assertFalse(self.meta(b).get("lane_stop", "").startswith("merged"))

    def test_a_local_change_to_a_merged_file_is_set_aside_and_put_back(self):  # T-4007
        lines = "".join(f"{i}\n" for i in range(10))
        with open(os.path.join(self.repo, "log.txt"), "w") as f:
            f.write(lines)
        self.git("add", "log.txt")
        self.git("commit", "-qm", "log")
        a = self.lane(1, "log.txt", lines.replace("0\n", "zero\n", 1))
        with open(os.path.join(self.repo, "log.txt"), "w") as f:  # someone's own stash, which the train never touches
            f.write("theirs\n")
        self.git("stash", "push", "-q", "-m", "someone else's")
        with open(os.path.join(self.repo, "log.txt"), "w") as f:  # uncommitted, far from the lane's line
            f.write(lines.replace("9\n", "nine\n"))
        r = self.train(a)
        self.assertIn(a, r.stdout)
        self.assertEqual(open(os.path.join(self.repo, "log.txt")).read().split()[::9], ["zero", "nine"])
        self.assertEqual(self.git("diff", "--name-only"), "log.txt", "the local change is back, still uncommitted")
        self.assertEqual(self.git("stash", "list", "--format=%gs"), "On main: someone else's")
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"))

    def test_a_local_change_the_train_conflicts_with_is_kept_as_a_named_stash(self):  # T-4007
        with open(os.path.join(self.repo, "same.txt"), "w") as f:
            f.write("one\n")
        self.git("add", "same.txt")
        self.git("commit", "-qm", "same")
        a = self.lane(1, "same.txt", "two\n")
        with open(os.path.join(self.repo, "same.txt"), "w") as f:
            f.write("mine\n")
        r = self.train(a)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout + r.stderr)
        self.assertEqual(open(os.path.join(self.repo, "same.txt")).read(), "two\n", "the landed file, no markers")
        self.assertEqual(self.git("ls-files", "-u"), "")
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=no"), "")
        self.assertIn("sampo train", self.git("stash", "list"))
        self.assertIn("mine", self.git("stash", "show", "-p"))
        self.assertIn("kept as stash", r.stdout)
        self.assertIn("same.txt", r.stdout)

    def test_a_lane_conflicting_with_the_base_is_left_out_before_any_gate_run(self):
        """T-3474: git merge-tree names a conflict with the base in milliseconds, not as 'an earlier lane'."""
        a = self.lane(1, "same.txt", "lane\n")
        with open(os.path.join(self.repo, "same.txt"), "w") as f:
            f.write("base\n")
        self.git("add", "same.txt")
        self.git("commit", "-qm", "base moves")
        r = self.train(a, check=False)
        self.assertIn("conflicts with the base: same.txt", r.stdout + r.stderr)
        self.assertEqual(self.gate_runs(), 0, "no gate run on a lane merge-tree rules out")

    MAP = "docs/map/ops.md"
    ENTRY = "- `ops.py`: does the work.\n"

    def map_base(self, name=MAP, text=ENTRY):
        """T-4375: a committed map entry (one long line) two lanes can each add a sentence to."""
        os.makedirs(os.path.dirname(os.path.join(self.repo, name)), exist_ok=True)
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)
        self.git("add", name)
        self.git("commit", "-qm", "map entry")

    def read(self, name):
        with open(os.path.join(self.repo, name)) as f:
            return f.read()

    def followups(self):
        p = c.find_project(self.repo)
        return [b for b in c.load_briefs(p) if b.meta.get("source") == "followup"]

    TESTF = "plugin/tests/test_thing.py"
    TBASE = "import unittest\n\n\nclass Old(unittest.TestCase):\n    def test_old(self):\n        self.assertTrue(True)\n"

    @staticmethod
    def tcls(name, body="True"):
        return f"\n\nclass {name}(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue({body})\n"

    def tbase(self, name=TESTF, text=TBASE):
        """T-5824: a committed test file two lanes can each append a class to."""
        self.map_base(name, text)

    def test_insertion_union_lands_two_lanes_that_each_append_a_class_at_one_spot(self):
        """T-5824: the 2026-11-22 shape (T-5497, T-5725, T-5793): both lanes only added lines at the end of one test
        file, so the train keeps ours then theirs and the gate judges; no park, no builder round."""
        self.tbase()
        a = self.lane(1, self.TESTF, self.TBASE + self.tcls("LaneOne"))
        b = self.lane(2, self.TESTF, self.TBASE + self.tcls("LaneTwo"))
        r = self.train(a, b)
        self.assertNotIn("left out", r.stdout)
        for tid in (a, b):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)
        text = self.read(self.TESTF)
        self.assertEqual(text, self.TBASE + self.tcls("LaneOne") + self.tcls("LaneTwo"))
        self.assertIn(f"merged {b} keeping both sides' added lines in {self.TESTF}", r.stdout)
        self.assertEqual(self.git("ls-files", "-u"), "")
        self.assertEqual(self.followups(), [], "a union of added lines needs no read")

    def test_insertion_union_parks_a_lane_that_edits_a_line_the_other_changed(self):
        """T-5824: a hunk with base lines in it is a disagreement, not an addition: the later lane parks as before."""
        self.tbase()
        a = self.lane(1, self.TESTF, self.TBASE.replace("assertTrue(True)", "assertTrue(1)"))
        b = self.lane(2, self.TESTF, self.TBASE.replace("assertTrue(True)", "assertTrue(2)"))
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}: conflicts with an earlier lane in the train: {self.TESTF}", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)
        self.assertIn("assertTrue(1)", self.read(self.TESTF))

    def test_insertion_union_parks_an_insertion_beside_a_changed_line(self):
        """T-5824: one hunk that both added a block and changed a base line stays a conflict."""
        self.tbase()
        a = self.lane(1, self.TESTF, self.TBASE.replace("assertTrue(True)", "assertTrue(1)") + self.tcls("LaneOne", "'one'"))
        b = self.lane(2, self.TESTF, self.TBASE.replace("assertTrue(True)", "assertTrue(2)") + self.tcls("LaneTwo", "'two'"))
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}: conflicts with an earlier lane", r.stdout)

    def test_insertion_union_parks_two_appended_classes_with_one_name(self):
        """T-5824: the second class would shadow the first, so the union is refused and the lane parks."""
        self.tbase()
        a = self.lane(1, self.TESTF, self.TBASE + self.tcls("Same", "1"))
        b = self.lane(2, self.TESTF, self.TBASE + self.tcls("Same", "2"))
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}: conflicts with an earlier lane in the train: {self.TESTF}", r.stdout)
        self.assertEqual(self.read(self.TESTF).count("class Same"), 1)

    def test_insertion_union_parks_a_conflict_in_a_file_that_is_not_python(self):
        """T-5824, T-5937: the same append-append clash in a non-python file parks: only .py and map files are unioned."""
        code = "plugin/lib/thing.txt"
        self.map_base(code, "x = 1\n")
        a = self.lane(1, code, "x = 1\ny = 2\n")
        b = self.lane(2, code, "x = 1\nz = 3\n")
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}: conflicts with an earlier lane in the train: {code}", r.stdout)

    def test_insertion_union_parks_a_class_beside_a_method_added_to_the_last_class(self):
        """T-5824 review: one lane appends a class at indent 0, the other a method at indent 4 to the last class; both
        land at the end of the file, and the union would make the method a member of the first lane's class."""
        self.tbase()
        meth = "\n    def test_two(self):\n        self.assertTrue('two')\n"
        a = self.lane(1, self.TESTF, self.TBASE + self.tcls("LaneOne", "'one'"))
        b = self.lane(2, self.TESTF, self.TBASE + meth)
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}: conflicts with an earlier lane in the train: {self.TESTF}", r.stdout)
        self.assertNotIn("test_two", self.read(self.TESTF))

    def test_insertion_union_keeps_two_methods_added_at_one_indent_to_the_last_class(self):
        """T-5824 review: the indent rule parks a mismatch, not two blocks that start at the same indent."""
        self.tbase()
        m1 = "\n    def test_one(self):\n        self.assertTrue('one')\n"
        m2 = "\n    def test_two(self):\n        self.assertTrue('two')\n"
        a = self.lane(1, self.TESTF, self.TBASE + m1)
        b = self.lane(2, self.TESTF, self.TBASE + m2)
        r = self.train(a, b)
        self.assertNotIn("left out", r.stdout)
        self.assertEqual(self.read(self.TESTF), self.TBASE + m1 + m2)

    def test_insertion_union_parks_what_it_cannot_prove_safe(self):
        """T-5824 review: a merge-file that times out, a name bound twice (a top-level assignment, an import, a tab-indented
        def), and a union that does not parse each return None, never a raise."""
        from sampo import train
        base = b"import unittest\n"
        two = lambda x, y: (base + x, base, base + y)  # noqa: E731
        self.assertEqual(train._insertion_union(*two(b"A = 1\n", b"B = 2\n")), b"import unittest\nA = 1\nB = 2\n")
        for name, pair in {
                "assignment": two(b"FIXTURE = 1\n", b"FIXTURE = 2\n"),
                "import": two(b"from os import path as p\n", b"from sys import path as p\n"),
                "tab def": (b"class C:\n\tdef a(self): pass\n\tdef f(self): pass\n", b"class C:\n\tdef a(self): pass\n",
                            b"class C:\n\tdef a(self): pass\n\tdef f(self): return 2\n"),
                "annotated": two(b"X: int = 1\n", b"X: int = 2\n"),
                "does not parse": two(b"def broken(:\n", b"Z = 1\n")}.items():
            self.assertIsNone(train._insertion_union(*pair), name)
        with mock.patch.object(train.subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 60)):
            self.assertIsNone(train._insertion_union(*two(b"A = 1\n", b"B = 2\n")))

    def test_insertion_union_parks_when_one_test_file_is_unioned_and_another_is_not(self):
        """T-5824: every conflicted file must be a pure-insertion test file, or the merge is aborted whole."""
        self.tbase()
        other = "plugin/tests/test_other.py"
        self.map_base(other, "a = 1\n")
        a = self.lane(1, self.TESTF, self.TBASE + self.tcls("LaneOne"))
        b = self.lane(2, self.TESTF, self.TBASE + self.tcls("LaneTwo"))
        with open(os.path.join(self.tmp, "lane1", other), "w") as f:
            f.write("a = 2\n")
        self.git("commit", "-qam", "edit other", cwd=os.path.join(self.tmp, "lane1"))
        with open(os.path.join(self.tmp, "lane2", other), "w") as f:
            f.write("a = 3\n")
        self.git("commit", "-qam", "edit other", cwd=os.path.join(self.tmp, "lane2"))
        for n, tid in ((1, a), (2, b)):  # the later commit has its own review and check (T-4963)
            self._stamp_tip(tid, os.path.join(self.tmp, f"lane{n}"), reviewed=True, checked=True)
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}: conflicts with an earlier lane in the train", r.stdout)
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_probe_does_not_park_a_test_class_that_clashes_with_main_by_insertion(self):
        """T-5826: a lane appending a test class to a test file that main also appended a class to at the same spot is
        a pure insertion the train unions (T-5824), so the preflight _probe names no refusal for it."""
        self.tbase()
        a = self.lane(1, self.TESTF, self.TBASE + self.tcls("LaneOne"))
        with open(os.path.join(self.repo, self.TESTF), "w") as f:
            f.write(self.TBASE + self.tcls("Trunk"))
        self.git("commit", "-qam", "trunk adds a class")
        from sampo import core as c
        p, base = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        why = train._probe(p, self.repo, base, None, self.git("rev-parse", f"foreman/lane{1}"), [], tests=False)
        self.assertEqual(why, "", why)

    def test_probe_insertion_train_lands_a_test_class_that_clashes_with_main_by_insertion(self):
        self.tbase()
        a = self.lane(1, self.TESTF, self.TBASE + self.tcls("LaneOne"))
        with open(os.path.join(self.repo, self.TESTF), "w") as f:
            f.write(self.TBASE + self.tcls("Trunk"))
        self.git("commit", "-qam", "trunk adds a class")
        r = self.train(a, check=False)
        self.assertNotIn("left out", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)

    def test_map_only_conflict_keeps_both(self):
        """T-4375: two lanes that each add a sentence to the same docs/map entry both land; T-5472: the key-aware map
        merge puts both sentences on the one entry line, so there is no copy to read and no follow-up."""
        self.map_base()
        a = self.lane(1, self.MAP, self.ENTRY.rstrip("\n") + " Lane one adds this.\n")
        b = self.lane(2, self.MAP, self.ENTRY.rstrip("\n") + " Lane two adds that.\n")
        r = self.train(a, b)
        self.assertNotIn("left out", r.stdout)
        for tid in (a, b):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)
        self.assertEqual(self.read(self.MAP), self.ENTRY.rstrip("\n") + " Lane one adds this. Lane two adds that.\n")
        self.assertNotIn("keeping both", r.stdout)
        self.assertEqual(self.followups(), [])
        self.assertEqual(self.git("ls-files", "-u"), "")
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=no"), "")

    PROSE = "Ops notes: the work is done here.\n"

    def test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so(self):
        """T-4375, T-5472: two lanes that rewrite the same words of one prose line both land, both versions kept (the
        lane's after trunk's), and the train names the lane and file for a read. T-8440: a prose line, because a module
        entry rewritten on both sides is refused instead (T-6754: the next test)."""
        self.map_base(text=self.PROSE)
        a = self.lane(1, self.MAP, "Ops notes: lane one's words.\n")
        b = self.lane(2, self.MAP, "Ops notes: lane two's words.\n")
        r = self.train(a, b)
        self.assertNotIn("left out", r.stdout)
        self.assertEqual(self.read(self.MAP), "Ops notes: lane one's words.\nOps notes: lane two's words.\n")
        self.assertIn(f"merged {b} keeping both sides' lines in {self.MAP}", r.stdout)
        self.assertNotIn(f"merged {a} keeping", r.stdout, "the first lane merged cleanly")
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_a_module_entry_rewritten_on_both_sides_leaves_the_second_lane_out(self):
        """T-6754, T-8440: two lanes that rewrite one module's entry would list the module twice, one copy stale: the
        second lane is left out naming the map, trunk keeps the first lane's entry once, and nothing is captured."""
        self.map_base()
        a = self.lane(1, self.MAP, "- `ops.py`: Lane one's words.\n")
        b = self.lane(2, self.MAP, "- `ops.py`: Lane two's words.\n")
        r = self.train(a, b)
        self.assertIn(f"left out {b}: conflicts with an earlier lane in the train: {self.MAP}", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)
        self.assertFalse(self.meta(b).get("lane_stop", "").startswith("merged"), r.stdout)
        self.assertEqual(self.read(self.MAP), "- `ops.py`: Lane one's words.\n")
        self.assertNotIn("keeping both", r.stdout)
        self.assertEqual(self.followups(), [])
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_a_lane_beside_a_master_line_main_repointed_keeps_no_stale_copy(self):
        """T-5472: the 2026-11-21 case: main repointed a module's MASTER.md line, the lane (made before) added its own
        module's line beside the old one. A union kept both copies; the train's map driver keeps main's line once."""
        self.map_base(".gitattributes", "MASTER.md merge=sampo-map\n")
        self.map_base("MASTER.md", "- `a.py` one [→ old](docs/map/old.md)\n- `b.py` two\n")
        a = self.lane(1, "MASTER.md", "- `a.py` one [→ old](docs/map/old.md)\n- `n.py` the lane's\n- `b.py` two\n")
        self.map_base("MASTER.md", "- `a.py` one [→ new](docs/map/new.md)\n- `b.py` two\n")
        r = self.train(a)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)
        self.assertEqual(self.read("MASTER.md"), "- `a.py` one [→ new](docs/map/new.md)\n- `n.py` the lane's\n- `b.py` two\n")
        self.assertNotIn("keeping both", r.stdout)
        self.assertIn("mapmerge.py", self.git("config", "--get", "merge.sampo-map.driver"),
                      "the train wrote the driver its merges use")

    def test_map_only_conflict_with_the_base_keeps_both(self):
        """T-4375: the 2026-11-11 case: main moved and added a line to the same entry; the lane is not parked."""
        self.map_base()
        a = self.lane(1, self.MAP, self.ENTRY.rstrip("\n") + " Lane adds this.\n")
        with open(os.path.join(self.repo, self.MAP), "w") as f:
            f.write(self.ENTRY.rstrip("\n") + " Main adds that.\n")
        self.git("add", self.MAP)
        self.git("commit", "-qm", "main moves")
        r = self.train(a)
        self.assertNotIn("left out", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)
        text = self.read(self.MAP)
        self.assertIn("Lane adds this.", text)
        self.assertIn("Main adds that.", text)
        self.assertNotRegex(text, r"(?m)^(<<<<<<<|=======|>>>>>>>)")
        self.assertEqual(text.count("`ops.py`"), 1, "one entry line carries both (T-5472)")

    def union_conflict(self, merged=True, rel=None, texts=None, outside="outside"):
        """T-5836: a scratch repo whose merge of two lanes is conflicted in MAP alone (the key-aware union's case, both
        sides rewrote the entry), plus a folder outside it holding a file a write through a link would change.
        (the scratch tree, the outside file). T-5847: `rel` and `texts` (base, lane one, lane two) build the same repo
        for another file; `outside` names the folder beside the tree (the file is named after `rel`'s own name)."""
        rel = rel or self.MAP
        base, one, two = texts or (self.ENTRY, "- `ops.py`: one.\n", "- `ops.py`: two.\n")
        wt = os.path.join(self.tmp, "union-wt")
        os.makedirs(wt)
        ident = ("-c", "user.name=t", "-c", "user.email=t@localhost")

        def git(*a):
            return subprocess.run(["git", "-C", wt, *ident, *a], capture_output=True, text=True)
        git("init", "-q", "-b", "main")
        os.makedirs(os.path.dirname(os.path.join(wt, rel)))
        for branch, text in (("main", base), ("one", one), ("two", two)):
            git(*(("checkout", "-q", "-b", branch, "main") if branch != "main" else ("checkout", "-q", "main")))
            with open(os.path.join(wt, rel), "w") as f:
                f.write(text)
            git("add", rel)
            git("commit", "-qm", branch)
        git("checkout", "-q", "one")
        if merged:
            self.assertEqual(git("merge", "--no-ff", "-m", "m", "two").returncode, 1)
        folder = os.path.join(self.tmp, outside)
        os.makedirs(folder)
        target = os.path.join(folder, os.path.basename(rel))
        with open(target, "w") as f:
            f.write("outside\n")
        return wt, target

    def test_union_symlink_parent_folder_is_refused_and_the_target_unchanged(self):
        """T-5836: the leaf is no link but its folder is (docs/map -> a folder outside the scratch tree): a write
        through it changed a file outside. The union parks (None) and the file there stays as it was."""
        from sampo import train
        wt, target = self.union_conflict()
        shutil.rmtree(os.path.join(wt, "docs", "map"))
        os.symlink(os.path.dirname(target), os.path.join(wt, "docs", "map"))
        self.assertIsNone(train._union_map(wt, [self.MAP]))
        self.assertEqual(open(target).read(), "outside\n")

    def test_union_symlink_leaf_is_refused_and_the_target_unchanged(self):
        """T-5836: the conflicted map file itself replaced by a link to a file outside the scratch tree."""
        from sampo import train
        wt, target = self.union_conflict()
        os.remove(os.path.join(wt, self.MAP))
        os.symlink(target, os.path.join(wt, self.MAP))
        self.assertIsNone(train._union_map(wt, [self.MAP]))
        self.assertEqual(open(target).read(), "outside\n")

    def test_union_symlink_non_regular_target_is_refused(self):
        """T-5836: a folder where the file was parks the lane; it never raises out of the train's merge."""
        from sampo import train
        wt, _ = self.union_conflict()
        os.remove(os.path.join(wt, self.MAP))
        os.mkdir(os.path.join(wt, self.MAP))
        self.assertIsNone(train._union_map(wt, [self.MAP]))

    def test_union_symlink_write_helper_never_follows_a_link_swapped_in_after_the_check(self):
        """T-5836: the open itself refuses a link (O_NOFOLLOW), so a swap between check and write changes nothing."""
        from sampo import train
        wt, target = self.union_conflict()
        real = train._plain_file

        def swap(root, rel):
            got = real(root, rel)  # the check passes on the real file ...
            os.remove(os.path.join(root, rel))  # ... then a link takes its place
            os.symlink(target, os.path.join(root, rel))
            return got
        with mock.patch.object(train, "_plain_file", swap):
            self.assertFalse(train._write_plain(wt, self.MAP, b"changed\n"))
        self.assertEqual(open(target).read(), "outside\n")

    def test_union_symlink_hard_linked_target_is_refused_and_the_target_unchanged(self):
        """T-5836 review: the conflicted file made a hard link of a file outside the scratch tree: a write through it
        changes that file too, so it is refused."""
        from sampo import train
        wt, target = self.union_conflict()
        os.remove(os.path.join(wt, self.MAP))
        os.link(target, os.path.join(wt, self.MAP))
        self.assertIsNone(train._union_map(wt, [self.MAP]))
        self.assertEqual(open(target).read(), "outside\n")

    def test_union_symlink_a_hard_link_made_after_the_check_is_refused_at_the_write(self):
        """T-5836 review: the same inode gets a second link between check and open: only the opened file's link count
        sees it, and nothing is written."""
        from sampo import train
        wt, target = self.union_conflict()
        real = train._plain_file

        def link(root, rel):
            got = real(root, rel)
            os.link(os.path.join(root, rel), target + ".link")
            return got
        before = open(os.path.join(wt, self.MAP)).read()
        with mock.patch.object(train, "_plain_file", link):
            self.assertFalse(train._write_plain(wt, self.MAP, b"changed\n"))
        self.assertEqual(open(os.path.join(wt, self.MAP)).read(), before)

    def test_union_symlink_a_folder_swapped_for_a_link_after_the_check_is_refused_by_the_inode_compare(self):
        """T-5836 review: docs/map becomes a link to a folder outside once the check has passed. The leaf is no link,
        so O_NOFOLLOW lets the open through; the file it got is not the one checked, and nothing is written."""
        from sampo import train
        wt, target = self.union_conflict()
        real = train._plain_file

        def swap(root, rel):
            got = real(root, rel)
            shutil.rmtree(os.path.join(root, "docs", "map"))
            os.symlink(os.path.dirname(target), os.path.join(root, "docs", "map"))
            return got
        with mock.patch.object(train, "_plain_file", swap):
            self.assertFalse(train._write_plain(wt, self.MAP, b"changed\n"))
        self.assertEqual(open(target).read(), "outside\n")

    def test_union_symlink_a_failing_write_parks_the_lane_and_aborts_the_merge(self):
        """T-5836 review: no space (or any OSError) on the write is a refusal, not an exception out of the train's
        merge: _merge_in logs the conflict, aborts, and leaves no half-written file or merge behind."""
        from sampo import train
        wt, _ = self.union_conflict(merged=False)
        log = []
        b = types.SimpleNamespace(id="T-1", title="lane")

        def full(*a, **k):
            raise OSError(28, "No space left on device")
        with mock.patch.object(train.os, "fdopen", full):
            self.assertIsNone(train._merge_in(wt, b, "two", log, kept={}))
        self.assertEqual(log[0][0], "T-1")
        self.assertIn("conflicts", log[0][1])
        self.assertEqual(self.git("ls-files", "-u", cwd=wt), "")
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=no", cwd=wt), "")
        self.assertEqual(open(os.path.join(wt, self.MAP)).read(), "- `ops.py`: one.\n")

    def test_union_symlink_a_lane_whose_map_file_is_a_link_parks_and_the_target_is_unchanged(self):
        """T-5836: two lanes that each turn the map entry into a link to a file outside the repo conflict; the train
        parks the second (a link is no plain file) and writes through neither."""
        self.map_base()
        outs, ids = [], []
        for n in (1, 2):
            outs.append(os.path.join(self.tmp, f"outside-ops{n}.md"))
            with open(outs[-1], "w") as f:
                f.write("outside\n")
            tid = self.lane(n, self.MAP, f"lane {n}\n")
            path = os.path.join(self.tmp, f"lane{n}")
            os.remove(os.path.join(path, self.MAP))
            os.symlink(outs[-1], os.path.join(path, self.MAP))
            self.git("add", self.MAP, cwd=path)
            self.git("commit", "-qm", "link", cwd=path)
            ids.append(tid)
        r = self.train(*ids, check=False)
        for outside in outs:
            self.assertEqual(open(outside).read(), "outside\n")
        self.assertFalse((self.meta(ids[1]).get("lane_stop") or "").startswith("merged"), r.stdout)
        self.assertIn("conflicts", r.stdout + r.stderr)

    def py_union_conflict(self):
        """T-5847: union_conflict for the .py file TESTF: both lanes appended a class at its end, so git leaves the
        file's three stages (the scratch tree, the outside file)."""
        return self.union_conflict(rel=self.TESTF, outside="outside-py", texts=(
            self.TBASE, self.TBASE + self.tcls("LaneOne"), self.TBASE + self.tcls("LaneTwo")))

    def test_union_files_symlink_leaf_is_refused_and_the_target_unchanged(self):
        """T-5847: the conflicted .py file itself replaced by a link to a file outside the scratch tree: _union_files
        refuses it (None, the caller aborts the merge) and the outside file keeps its text."""
        from sampo import train
        wt, target = self.py_union_conflict()
        os.remove(os.path.join(wt, self.TESTF))
        os.symlink(target, os.path.join(wt, self.TESTF))
        self.assertIsNone(train._union_files(wt, [self.TESTF]))
        self.assertEqual(open(target).read(), "outside\n")

    def test_union_files_symlink_parent_folder_is_refused_and_the_target_unchanged(self):
        """T-5847: the conflicted .py file's folder replaced by a link to a folder outside the scratch tree: a write
        through it would change the file there, so _union_files refuses it (None) and that file keeps its text."""
        from sampo import train
        wt, target = self.py_union_conflict()
        folder = os.path.dirname(os.path.join(wt, self.TESTF))
        shutil.rmtree(folder)
        os.symlink(os.path.dirname(target), folder)
        self.assertIsNone(train._union_files(wt, [self.TESTF]))
        self.assertEqual(open(target).read(), "outside\n")

    def test_union_files_symlink_a_lane_whose_py_file_is_a_link_parks_and_the_target_is_unchanged(self):
        """T-5847: a lane that turns its .py file into a link to a file outside the repo, beside a lane that appended a
        class to it: the train parks the link lane (a link is no plain file) and writes through neither."""
        self.tbase()
        out = os.path.join(self.tmp, "outside-py-lane.py")
        with open(out, "w") as f:
            f.write("outside\n")
        a = self.lane(1, self.TESTF, self.TBASE + self.tcls("LaneOne"))
        b = self.lane(2, self.TESTF, self.TBASE + self.tcls("LaneTwo"))
        path = os.path.join(self.tmp, "lane2")
        os.remove(os.path.join(path, self.TESTF))
        os.symlink(out, os.path.join(path, self.TESTF))
        self.git("add", self.TESTF, cwd=path)
        self.git("commit", "-qm", "link", cwd=path)
        self._stamp_tip(b, path, reviewed=True, checked=True)  # the later commit has its own review and check (T-4963)
        r = self.train(a, b, check=False)
        self.assertEqual(open(out).read(), "outside\n")
        self.assertFalse((self.meta(b).get("lane_stop") or "").startswith("merged"), r.stdout)
        self.assertIn(f"left out {b}", r.stdout)
        self.assertNotIn("LaneTwo", self.read(self.TESTF))

    def cap_base(self, left):
        """T-4980: a map file `left` bytes under its cap: two entries with a filler line between, so two lanes each
        growing one entry merge cleanly."""
        filler = "x" * (c.MAP_FILE_BYTES - left - len("- `a.py`: a.\n- `b.py`: b.\n") - 1)
        self.map_base(text=f"- `a.py`: a.\n{filler}\n- `b.py`: b.\n")
        return filler

    def test_two_lanes_that_together_take_a_map_file_over_its_cap_leave_the_second_out_before_a_gate(self):
        """T-4980: on 2026-11-15 two trains each spent about 40 minutes on a gate and its bisection to find one map
        line that took docs/map/files-lib-4.md over its cap once merged with another lane's line."""
        filler = self.cap_base(300)
        a = self.lane(1, self.MAP, f"- `a.py`: a. {'A' * 200}\n{filler}\n- `b.py`: b.\n")
        b = self.lane(2, self.MAP, f"- `a.py`: a.\n{filler}\n- `b.py`: b. {'B' * 200}\n")
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}: takes {self.MAP} (", r.stdout)
        self.assertIn(f"over its {c.MAP_FILE_BYTES}-byte cap", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)
        self.assertFalse((self.meta(b).get("lane_stop") or "").startswith("merged"), r.stdout)
        self.assertNotIn("B" * 200, self.read(self.MAP))
        self.assertEqual(self.gate_runs(), 1, "one gate run, on the lanes that fit; no bisection")

    def test_two_lanes_that_each_add_a_module_bullet_to_a_full_shard_both_land_the_second_one_moved(self):
        """T-5381: the 2026-11-19 case in small: each lane fits alone, together they take files-lib-1 over its cap; the
        second lane's new bullet moves to files-lib-2 with its MASTER.md index link, the lane lands, the report says so."""
        head = ("# Sampo map: File map, plugin/lib modules\n\nIntro.\n\n### plugin/lib modules, a to z\n\n<details>\n"
                "<summary>every module, one line each</summary>\n\n")
        foot = "\n</details>\n"

        def shard(*bullets):
            return head + "".join(bullets) + foot

        def master(*names):
            return "# M\n\n" + "".join(f"- `{n}` (words…) [→ files-lib-{s}](docs/map/files-lib-{s}.md)\n" for n, s in names)

        old = [("fmold", 1), ("fmother", 2)]
        fill = c.MAP_FILE_BYTES - 300 - len(shard("- `fmold` (\n", ")\n"))
        self.map_base("docs/map/files-lib-1.md", shard(f"- `fmold` ({'x' * fill})\n"))
        self.map_base("docs/map/files-lib-2.md", shard("- `fmother` (y)\n"))
        self.map_base("MASTER.md", master(*old))

        def add(n, name, size):
            tid = self.lane(n, "docs/map/files-lib-1.md", shard(f"- `fmold` ({'x' * fill})\n", f"- `{name}` ({'z' * size})\n"))
            path = os.path.join(self.tmp, f"lane{n}")
            with open(os.path.join(path, "MASTER.md"), "w") as f:
                f.write(master(*old, (name, 1)))
            self.git("add", "MASTER.md", cwd=path)
            subprocess.run(["git", "-C", path, "commit", "-qm", f"index {name}"], check=True, capture_output=True)
            return tid

        a, b = add(1, "fmnewa", 200), add(2, "fmnewb", 200)
        r = self.train(a, b)
        self.assertNotIn("left out", r.stdout)
        self.assertIn(f"moved {b}: 1 new map entry (fmnewb) moved from docs/map/files-lib-1.md to docs/map/files-lib-2.md", r.stdout)
        self.assertTrue(self.meta(b)["lane_stop"].startswith("merged"), r.stdout)
        self.assertIn(f"`fmnewa` ({'z' * 200})", self.read("docs/map/files-lib-1.md"))
        self.assertNotIn("fmnewb", self.read("docs/map/files-lib-1.md"))
        self.assertIn(f"`fmnewb` ({'z' * 200})", self.read("docs/map/files-lib-2.md"))
        self.assertIn("`fmnewb` (words…) [→ files-lib-2](docs/map/files-lib-2.md)", self.read("MASTER.md"))
        self.assertLessEqual(os.path.getsize(os.path.join(self.repo, "docs/map/files-lib-1.md")), c.MAP_FILE_BYTES)

    def test_a_map_file_the_base_has_over_its_cap_blames_no_lane_at_its_merge(self):
        """T-4980: the base's own breach is the gate's to name, never a lane's leave-out."""
        filler = self.cap_base(-100)
        a = self.lane(1, self.MAP, f"- `a.py`: a. more\n{filler}\n- `b.py`: b.\n")
        r = self.train(a, check=False)
        self.assertNotIn("cap", r.stdout.split("left out")[-1] if "left out" in r.stdout else "")
        self.assertNotIn(f"left out {a}: takes", r.stdout)

    def test_map_and_code_conflict_is_left_out(self):
        """T-4375: a lane that conflicts in a map file and in a code file is left out as before, its files named, the
        train's tree holds nothing of it, and nothing is captured."""
        self.map_base()
        with open(os.path.join(self.repo, "same.txt"), "w") as f:
            f.write("base\n")
        self.git("add", "same.txt")
        self.git("commit", "-qm", "code")
        a = self.lane(1, self.MAP, self.ENTRY.rstrip("\n") + " Lane one adds this.\n")
        with open(os.path.join(self.tmp, "lane1", "same.txt"), "w") as f:
            f.write("one\n")
        self.git("add", "same.txt", cwd=os.path.join(self.tmp, "lane1"))
        subprocess.run(["git", "-C", os.path.join(self.tmp, "lane1"), "commit", "-qm", "code one"], check=True)
        b = self.lane(2, self.MAP, self.ENTRY.rstrip("\n") + " Lane two adds that.\n")
        with open(os.path.join(self.tmp, "lane2", "same.txt"), "w") as f:
            f.write("two\n")
        self.git("add", "same.txt", cwd=os.path.join(self.tmp, "lane2"))
        subprocess.run(["git", "-C", os.path.join(self.tmp, "lane2"), "commit", "-qm", "code two"], check=True)
        r = self.train(a, b)
        self.assertIn(f"left out {b}: conflicts with an earlier lane in the train: ", r.stdout)
        self.assertIn(self.MAP, r.stdout.split(f"left out {b}")[1])
        self.assertIn("same.txt", r.stdout.split(f"left out {b}")[1])
        self.assertNotIn("both sides", r.stdout)
        self.assertEqual(self.read("same.txt"), "one\n")
        text = self.read(self.MAP)
        self.assertIn("Lane one adds this.", text)
        self.assertNotIn("Lane two adds that.", text)
        self.assertNotRegex(text, r"(?m)^(<<<<<<<|=======|>>>>>>>)")
        self.assertFalse(self.meta(b).get("lane_stop", "").startswith("merged"))
        self.assertEqual(self.followups(), [], "nothing was merged that way: nothing to read")
        self.assertFalse(os.path.exists(os.path.join(self.repo, ".git", "MERGE_HEAD")))

    def test_map_union_follow_up(self):
        """T-4375: one follow-up per train that merged this way, naming each lane and file; a train with no such merge
        captures none."""
        self.map_base(text=self.PROSE)
        self.map_base("docs/map/files.md", "- `f.py`: files.\n")
        a = self.lane(1, self.MAP, "Ops notes: One.\n")  # T-5472: rewrites of one span, so both are kept (T-8440: prose)
        b = self.lane(2, self.MAP, "Ops notes: Two.\n")
        d = self.lane(3, self.MAP, "Ops notes: Three.\n")
        r = self.train(a, b, d)
        got = self.followups()
        self.assertEqual(len(got), 1, [x.title for x in got])
        raw = got[0].section("Raw request")
        for tid in (b, d):
            self.assertIn(tid, raw)
        self.assertIn(self.MAP, raw)
        self.assertNotIn(a, raw, "the first lane merged cleanly")
        self.assertIn(got[0].id, r.stdout)
        # a second train with only clean lanes captures nothing more
        e = self.lane(4, "e.txt")
        self.train(e)
        self.assertEqual(len(self.followups()), 1)

    def test_a_lane_whose_affected_test_fails_is_left_out_before_the_gate_run(self):
        """T-3474: each lane's affected tests run on base+lane first; a red one is named by class, a green one lands
        through one gate run (the gate itself never runs these tests)."""
        self.fm("check", "affected", "python3 -m unittest {tests}")
        test = "import unittest\nclass {0}(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue({1})\n"
        good = self.lane(1, "test_good.py", test.format("Good", "True"))
        bad = self.lane(2, "test_bad.py", test.format("Bad", "False"))
        r = self.train(good, bad)
        self.assertIn(f"left out {bad}: its affected tests fail with the lane merged onto the base: test_bad.Bad", r.stdout)
        self.assertEqual(self.gate_runs(), 1, r.stdout)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "test_good.py")))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "test_bad.py")))
        self.assertNotIn("probe", self.git("worktree", "list"), "the probe worktrees are gone")

    def test_an_affected_test_the_lane_edits_that_is_red_on_the_base_holds_the_lane(self):
        """T-5982: a red the base has is excused only for a test the lane did not touch: the lane that edits the red test
        file owns it (a red base would otherwise let any lane through by editing a red test)."""
        self.fm("check", "affected", "python3 -m unittest {tests}")
        red = "import unittest\nclass Old(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(False)\n"
        with open(os.path.join(self.repo, "test_old.py"), "w") as f:
            f.write(red)
        self.git("add", "test_old.py")
        self.git("commit", "-qm", "a red test on the base")
        a = self.lane(1, "test_old.py", red + "# touched\n")
        r = self.train(a, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("test_old.Old", r.stdout + r.stderr)
        self.assertNotIn("left to the gates", r.stdout)
        self.assertFalse(self.meta(a).get("lane_stop", "").startswith("merged"), "the lane is not let through")

    def test_an_affected_test_red_on_the_base_itself_is_left_to_the_gates(self):
        """T-3474 review: a class red on the bare base too isn't the lane's fault: an info line, and the lane goes on.
        T-5982: for a test the lane did not touch (a source it changes links the test)."""
        self.fm("check", "affected", "python3 -m unittest {tests}")
        red = "# map-links: lib.py\nimport unittest\nclass Old(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(False)\n"
        with open(os.path.join(self.repo, "test_old.py"), "w") as f:
            f.write(red)
        with open(os.path.join(self.repo, "lib.py"), "w") as f:
            f.write("N = 1\n")
        self.git("add", "test_old.py", "lib.py")
        self.git("commit", "-qm", "a red test on the base")
        a = self.lane(1, "lib.py", "N = 2\n")
        r = self.train(a)
        self.assertIn("its affected tests are red on the base itself: test_old.Old; left to the gates", r.stdout)
        self.assertNotIn(f"left out {a}", r.stdout)
        self.assertEqual(self.gate_runs(), 1, r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"))

    def test_a_flaky_affected_test_is_rerun_once_and_the_lane_goes_on(self):
        """T-3474 review: red once, green on the rerun of its class: named as flaky, never blamed on the lane."""
        self.fm("check", "affected", "python3 -m unittest {tests}")
        count = os.path.join(self.tmp, "flaky-runs")
        flaky = ("import os, unittest\nclass Flaky(unittest.TestCase):\n    def test_it(self):\n"
                 f"        with open({count!r}, 'a') as f:\n            f.write('x')\n"
                 f"        self.assertGreater(os.path.getsize({count!r}), 1)\n")
        a = self.lane(1, "test_flaky.py", flaky)
        r = self.train(a)
        self.assertIn("flaky", r.stdout)
        self.assertIn("test_flaky.Flaky", r.stdout)
        self.assertNotIn(f"left out {a}", r.stdout)
        self.assertEqual(self.gate_runs(), 1, r.stdout)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "test_flaky.py")))

    def test_a_train_lane_criteria_do_not_wait_for_load_and_the_gate_waits_once(self):
        # T-3924: a transient spike with no sleep budget makes every load wait print its line immediately.
        busy = {"FOREMAN_HOST": "load=40,load5=8,cpus=16,mem_mb=8192",
                "FOREMAN_LOAD_GATE": "1", "FOREMAN_LOAD_WAIT": "0"}
        gate = "sampo lane train: waiting for the machine's load"
        a, b = self.lane(1, "a.txt"), self.lane(2, "b.txt")
        brief = c.find_brief(c.find_project(self.repo), a)
        with mock.patch.object(c, "wait_for_load") as wait:
            lanes._verify(brief, load_wait=False)
            wait.assert_not_called()
            lanes._verify(brief)
            wait.assert_called_once_with(f"fm lane merge {a}")
        err = self.train(a, b, env=busy).stderr
        for tid in (a, b):
            self.assertNotIn(f"fm lane merge {tid}: waiting for the machine's load", err, err)
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"))
        self.assertEqual(err.count(gate), 1, err)
        self.assertEqual(self.gate_runs(), 1)

        # A standalone merge keeps its own wait even if it goes on to run the configured gate.
        checked = self.lane(3, "checked.txt")
        err = self.fm("lane", "merge", checked, env=busy).stderr
        self.assertEqual(err.count(f"fm lane merge {checked}: waiting for the machine's load"), 1, err)
        self.assertEqual(err.count(gate), 1, err)
        self.assertEqual(self.gate_runs(), 2)
        self.fm("check", "rm", "1")
        plain = self.lane(4, "plain.txt")
        err = self.fm("lane", "merge", plain, env=busy).stderr
        self.assertEqual(err.count(f"fm lane merge {plain}: waiting for the machine's load"), 1, err)
        self.assertNotIn(gate, err)
        self.assertEqual(self.gate_runs(), 2)

    def test_train_flaky_criterion_reruns_and_checks_the_tail_without_waiting_for_load(self):
        # T-3924: assert at the call site too, including the remaining criteria after a green retry.
        count = os.path.join(self.tmp, "ac-runs")
        tid = self.lane(1, "a.txt", ac=f"echo x >> {count}; test $(wc -c < {count}) -gt 2")
        self.fm("task", "ac", tid, "add", "a later criterion that is red", "--verify", "false")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        with mock.patch.object(c, "wait_for_load") as wait:
            why, _ = train._check(p, self.repo, self.git("rev-parse", "HEAD"), b, b.meta["accepted_tip"], False)
        self.assertIn("criterion 2 is red", why)
        with open(count) as runs:
            self.assertEqual(len(runs.read().splitlines()), 2)
        wait.assert_not_called()

    def test_a_criterion_red_once_and_green_on_a_rerun_does_not_leave_the_lane_out(self):
        """T-3629: the acceptance re-run is retried once, like a probe: a load flake gets a note, not a left-out lane."""
        count = os.path.join(self.tmp, "ac-runs")
        a = self.lane(1, "a.txt", ac=f"echo x >> {count}; test $(wc -c < {count}) -gt 2")
        r = self.train(a)
        self.assertIn("flaky (red once, green on a rerun)", r.stdout)
        self.assertNotIn(f"left out {a}", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)

    def test_the_rerun_of_a_red_criterion_runs_that_criterion_alone(self):
        """T-3629 review: criterion 1 passed, so the rerun of criterion 2 doesn't run it (or wait for load) again."""
        first, count = os.path.join(self.tmp, "first-runs"), os.path.join(self.tmp, "second-runs")
        a = self.lane(1, "a.txt", ac=f"echo x >> {first}")
        self.fm("task", "ac", a, "add", "second", "--verify", f"echo x >> {count}; test $(wc -c < {count}) -gt 2")
        r = self.train(a)
        self.assertIn("flaky (red once, green on a rerun)", r.stdout)
        self.assertEqual(len(open(first).read().split()), 1, "criterion 1 ran once")
        self.assertEqual(len(open(count).read().split()), 2, "criterion 2 ran, then once more")

    def test_a_red_criterion_left_out_names_its_failing_class_and_the_output_tail(self):  # T-3644
        """T-3644: a red criterion that doesn't reproduce can't be diagnosed from its left-out line: the reason keeps the
        red run's failing class names and the last lines of its output (the train log, the report)."""
        a, b = self.lane(1, "a.txt"), self.lane(2, "b.txt", ac=RED_OUT)
        r = self.train(a, b)
        self.assertIn(f"left out {b}", r.stdout)
        self.assertIn("test_red.Red", r.stdout, "the failing class is named in the left-out reason")
        self.assertIn("AssertionError: boom", r.stdout, "the output's last lines are kept")

    def test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does(self):
        """T-3531: up to 3 probes at once, each in its own scratch tree (a barrier only 3 concurrent runs pass); the
        left-out list stays in candidate order, as a serial run (a host over 2x its CPUs) gives it, though the first
        lane finishes last."""
        self.fm("check", "affected", "python3 -m unittest {tests}")
        arrive, log, wait = (os.path.join(self.tmp, n) for n in ("arrive", "probe-log", "barrier-wait"))
        os.makedirs(arrive)

        def red(n, name, after):  # touches arrive/<name>, waits for 3 there (or the barrier-wait file's seconds)
            src = ("import os, time, unittest\nclass {0}(unittest.TestCase):\n    def test_it(self):\n"
                   "        open(os.path.join({1!r}, {0!r}), 'w').close()\n"
                   "        with open({2!r}) as f:\n            seconds = float(f.read())\n"
                   "        end = time.monotonic() + seconds\n"
                   "        while len(os.listdir({1!r})) < 3 and time.monotonic() < end:\n            time.sleep(0.02)\n"
                   "        count = len(os.listdir({1!r}))\n"
                   "        with open({3!r}, 'a') as f:\n            f.write('%s %d\\n' % ({0!r}, count))\n"
                   "        if count == 3:\n            time.sleep({4})\n        self.assertTrue(False)\n").format(name, arrive, wait, log, after)
            return self.lane(n, f"test_{name.lower()}.py", src)

        ids = [red(1, "One", 0.6), self.lane(2, "same.txt", "lane\n"), red(3, "Two", 0.3), red(4, "Three", 0)]
        with open(os.path.join(self.repo, "same.txt"), "w") as f:
            f.write("base\n")
        self.git("add", "same.txt")
        self.git("commit", "-qm", "base moves")

        def run(load, secs):  # (the left-out line, what each lane's first run saw at the barrier)
            for f in os.listdir(arrive):
                os.remove(os.path.join(arrive, f))
            open(log, "w").close()
            with open(wait, "w") as f:
                f.write(str(secs))
            # The simulated host needs room for all three probe commands. A one-slot caller
            # otherwise serializes even the idle run, leaving two probes waiting 30 s each.
            r = self.train(*ids, check=False, env={"FOREMAN_HOST": f"load={load},cpus=4,mem_mb=8192",
                                                   "FOREMAN_LOAD_WAIT": "0", "SAMPO_SLOTS": "3",
                                                   "XDG_RUNTIME_DIR": self.tmp})
            seen = {}
            with open(log) as f:
                for line in f:
                    seen.setdefault(*line.split())
            return next(l for l in (r.stdout + r.stderr).splitlines() if "nothing to merge" in l), seen

        serial, alone = run(99, 0.3)
        both, seen = run(0.1, 30)
        self.assertEqual(alone, {"One": "1", "Two": "2", "Three": "3"}, "a host over 2x its CPUs probes one lane at a time")
        self.assertEqual(seen, {"One": "3", "Two": "3", "Three": "3"}, "three probes ran at once")
        self.assertEqual(both, serial)
        self.assertLess(both.index(ids[0]), both.index(ids[1]))
        self.assertLess(both.index(ids[2]), both.index(ids[3]))
        self.assertIn("conflicts with the base: same.txt", both)
        self.assertNotIn("probe", self.git("worktree", "list"), "every probe's scratch tree is gone")

    def test_a_lane_red_alone_on_the_base_is_probed_stacked_on_the_lanes_ahead(self):
        """T-3642: a lane whose test imports a lane ahead of it in the same train (the base lacks that code until the
        train lands it) is red on base + itself alone; probed again on base + the green lane ahead, it is green and
        both land, in train order. A lane red on its own code still stays out."""
        self.fm("check", "affected", "python3 -m unittest {tests}")
        helper = self.lane(1, "helper.py", "def value():\n    return 1\n")
        user = self.lane(2, "test_uses_helper.py", "import unittest\nfrom helper import value\n\n"
                         "class Uses(unittest.TestCase):\n    def test_it(self):\n        self.assertEqual(value(), 1)\n")
        r = self.train(helper, user, check=False)
        # .get: on base the red lane never writes lane_stop, so the assertion must fail as a failure, not a KeyError
        self.assertTrue(self.meta(user).get("lane_stop", "").startswith("merged"), (r.stdout, r.stderr))
        self.assertTrue(self.meta(helper).get("lane_stop", "").startswith("merged"), (r.stdout, r.stderr))
        self.assertIn(f"note {user}: T-3642: red alone, green stacked", r.stdout)

    def _green_lane(self, base_change, links="", evidence="python3 -m unittest test_x.py"):
        """A lane adding test_x.py (counting its runs), its green run recorded as evidence in the lane, then the base
        moving `base_change`; (task id, the run count after the evidence, the train's result, the count file)."""
        self.fm("check", "affected", "python3 -m unittest {tests}")
        count = os.path.join(self.tmp, "x-runs")
        src = (f"{links}import unittest\nclass X(unittest.TestCase):\n    def test_it(self):\n"
               f"        open({count!r}, 'a').write('x')\n")
        a = self.lane(1, "test_x.py", src)
        self.fm("task", "evidence", a, "--step", "1", "--run", evidence, cwd=os.path.join(self.tmp, "lane1"))
        ran = os.path.exists(count) and os.path.getsize(count)
        with open(os.path.join(self.repo, base_change), "a") as f:
            f.write("moved\n")
        self.git("add", base_change)
        self.git("commit", "-qm", "the base moves")
        return a, ran, self.train(a), count

    def test_a_lane_whose_own_green_run_still_holds_skips_its_probe(self):
        """T-3531: the lane's evidence ran its affected tests green on a tree whose diff to base+lane touches none of
        them nor the sources they cover: the probe's test run is skipped, one note line, and the lane lands."""
        a, ran, r, count = self._green_lane("other.txt")
        self.assertIn(f"note {a}: probe skipped", r.stdout)
        self.assertEqual(os.path.getsize(count), ran, "the probe ran no test")
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"))

    def test_ran_green_probe_skip_needs_a_real_runner_run(self):
        """T-5862: evidence that only names the test (an echo) is no green run of it: the probe runs, nothing skips."""
        a, ran, r, count = self._green_lane("other.txt", evidence="echo python3 -m unittest test_x.py")
        self.assertNotIn("probe skipped", r.stdout)
        self.assertGreater(os.path.getsize(count), ran, "the probe ran the test")
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"))

    def test_the_report_line_names_the_minutes_of_each_phase(self):
        """T-3596: the probe, gate and land minutes of a train are in its result and its report, so the slow phase shows."""
        a, ran, r, count = self._green_lane("other.txt")
        self.assertRegex(r.stdout, r"Minutes: probe \d+\.\d, criteria \d+\.\d min, covered \d+ of \d+, gate \d+\.\d, confirm \d+\.\d, "
                                    r"land \d+\.\d; 1 of 1 probe\(s\) skipped")

    def test_a_lane_whose_tested_source_moved_on_the_base_is_probed(self):
        """T-3531: the base changed a source the affected test covers (map-links): its green run no longer holds."""
        with open(os.path.join(self.repo, "lib.py"), "w") as f:
            f.write("X = 1\n")
        self.git("add", "lib.py")
        self.git("commit", "-qm", "a source")
        a, ran, r, count = self._green_lane("lib.py", "# map-links: lib.py\n")
        self.assertNotIn("probe skipped", r.stdout)
        self.assertGreater(os.path.getsize(count), ran, "the probe ran the test again")
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"))

    def test_a_lane_whose_own_criterion_is_red_is_left_out_named(self):
        a, b = self.lane(1, "a.txt"), self.lane(2, "b.txt", ac="false")
        r = self.train(a, b)
        self.assertIn(b, r.stdout)
        self.assertIn("criterion", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "b.txt")))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")))

    def test_a_bare_train_names_no_lane_and_lands_nothing(self):
        self.lane(1, "a.txt")
        r = self.fm("lane", "train", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")))

    def test_a_repeated_id_merges_once(self):
        a = self.lane(1, "a.txt")
        self.train(a, a)
        self.assertEqual(self.gate_runs(), 1)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")))

    def test_space_separated_ids_all_train(self):
        # T-4833: `sampo lane train T-1 T-2` read only the first id and landed T-1 alone, naming no other
        a, b = self.lane(1, "a.txt"), self.lane(2, "b.txt")
        r = self.fm("lane", "train", a, b)
        self.assertIn(a, r.stdout)
        self.assertIn(b, r.stdout)
        for name in ("a.txt", "b.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), name)
        self.assertEqual(self.gate_runs(), 1)

    def test_a_red_base_stops_the_train_instead_of_blaming_a_lane(self):
        with open(os.path.join(self.repo, "BREAK"), "w") as f:
            f.write("x\n")
        self.git("add", "BREAK")
        self.git("commit", "-qm", "red base")
        a = self.lane(1, "a.txt")
        r = self.train(a, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("base", r.stderr + r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")))
        self.assertFalse(self.meta(a).get("lane_stop", "").startswith("merged"))


OK = "import unittest\nclass {0}(unittest.TestCase):\n    def test_it(self):\n        pass\n"
# T-3602's fixtures: a scan red when a lane bans a word another lane's .txt file holds (its message names that file);
# a rule test red when two lanes each add an x-file (its message names none); a test only lane a's a.txt keeps green
# once b.txt exists (map-linked to a.txt, so a's diff reaches it)
LIVE = ("import os, unittest\n\n\nclass Snapshot(unittest.TestCase):\n    def test_it(self):\n"  # T-3705: the file it names
        "        self.assertFalse(os.path.exists('a.txt'), 'plugin/tests/test_live.py: the tree is not clean')\n")
SCAN = ("import os, unittest\n\n\ndef hits(word):\n"
        "    return sorted(f for f in os.listdir('.') if f.endswith('.txt') and word in open(f).read().split())\n\n\n"
        "class Foo(unittest.TestCase):\n    def test_it(self):\n        ban = os.path.exists('ban-foo')\n"
        "        self.assertEqual(hits('foo') if ban else [], [])\n\n\n"
        "class Bar(unittest.TestCase):\n    def test_it(self):\n        ban = os.path.exists('ban-bar')\n"
        "        self.assertEqual(hits('bar') if ban else [], [])\n")
PAIR = ("import os, unittest\n\n\nclass Aliases(unittest.TestCase):\n    def test_it(self):\n"
        "        self.assertLess(len([f for f in os.listdir('.') if f.startswith('x')]), 2)\n")
TWO_PAIRS = PAIR + ("\n\nclass Pairs(unittest.TestCase):\n    def test_it(self):\n"
                    "        self.assertLess(len([f for f in os.listdir('.') if f.startswith('y')]), 2)\n")
SEEN = "import os, unittest\n\n\nclass Doctor(unittest.TestCase):\n    def test_it(self):\n        os.environ['SEEN'] = '1'\n"
ORDER = ("import os, unittest\n\n\nclass Aliases(unittest.TestCase):\n    def test_it(self):\n"
         "        n = len([f for f in os.listdir('.') if f.startswith('x')])\n"
         "        self.assertLess(n if os.environ.get('SEEN') else 0, 2)\n")
DEP = ("# map-links: a.txt\nimport os, unittest\n\n\nclass Dep(unittest.TestCase):\n    def test_it(self):\n"
       "        self.assertTrue(os.path.exists('a.txt') or not os.path.exists('b.txt'))\n")


class DirtyCheckout(TrainCase):  # T-4010 (T-6708): a dirty main checkout loses no lane; -k Dirty matches this class
    def test_dirty_main_checkout_does_not_lose_any_lane_of_the_train(self):
        # T-4007's train threw a train's work away when the main checkout was dirty, and no train test had one.
        # Every lane lands, and the uncommitted work in the main checkout (tracked and untracked) is still there after.
        with open(os.path.join(self.repo, "log.txt"), "w") as f:
            f.write("base\n")
        self.git("add", "log.txt")
        self.git("commit", "-qm", "log")
        a, b = self.lane(1, "a.txt"), self.lane(2, "b.txt")
        with open(os.path.join(self.repo, "log.txt"), "w") as f:  # tracked, uncommitted, no lane touches it
            f.write("local edit\n")
        with open(os.path.join(self.repo, "notes.txt"), "w") as f:  # untracked
            f.write("my notes\n")
        r = self.train(a, b)
        out = r.stdout + r.stderr
        for tid, name in ((a, "a.txt"), (b, "b.txt")):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), out)
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), f"{name} landed: {out}")
        self.assertEqual(open(os.path.join(self.repo, "log.txt")).read(), "local edit\n", "the tracked edit is back")
        self.assertEqual(open(os.path.join(self.repo, "notes.txt")).read(), "my notes\n", "the untracked file is untouched")


class OneId(TrainCase):
    """T-4756: `lane merge` with one id is a train of one: the same gate, named in its output. (T-4742 reached the trunk
    ungated through a helper that passed one id: the plain merge ran no gate.)"""
    def merged(self, name):
        return os.path.exists(os.path.join(self.repo, name))

    def test_a_lane_that_turns_the_gate_red_does_not_reach_the_trunk(self):
        before = self.git("rev-parse", "HEAD")
        tid = self.lane(1, "BREAK")
        r = self.fm("lane", "merge", tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(self.merged("BREAK"))
        self.assertEqual(self.git("rev-parse", "HEAD"), before, "the trunk did not move")
        self.assertIn(tid, r.stdout + r.stderr)
        self.assertIn("gate", (r.stdout + r.stderr).lower())
        self.assertFalse(self.meta(tid).get("lane_stop", "").startswith("merged"))

    def test_a_lane_whose_affected_test_fails_is_refused_naming_the_test(self):
        self.fm("check", "affected", "python3 -m unittest {tests}")
        bad = self.lane(1, "test_bad.py", "import unittest\nclass Bad(unittest.TestCase):\n"
                                          "    def test_it(self):\n        self.assertTrue(False)\n")
        r = self.fm("lane", "merge", bad, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("test_bad.Bad", r.stdout + r.stderr)
        self.assertFalse(self.merged("test_bad.py"))

    def test_a_green_lane_lands_through_one_gate_run_and_the_output_names_the_gate(self):
        tid = self.lane(1, "a.txt")
        r = self.fm("lane", "merge", tid)
        self.assertTrue(self.merged("a.txt"))
        self.assertEqual(self.gate_runs(), 1, r.stdout)
        self.assertIn("gate", r.stdout)
        self.assertIn("train of one", r.stdout)
        self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), self.meta(tid))
        self.assertIn("fm lane rm", r.stdout, "the single-lane next steps stay")

    def test_lane_merge_flake_a_criterion_red_once_and_green_on_a_rerun_merges_the_lane(self):
        """T-3634: `lane merge` gives a red criterion the train's one rerun of that criterion alone (T-3629): a load flake
        is a note, not a refused merge."""
        count = os.path.join(self.tmp, "merge-ac-runs")
        tid = self.lane(1, "a.txt", ac=f"echo x >> {count}; test $(wc -c < {count}) -gt 2")
        r = self.fm("lane", "merge", tid, check=False)
        self.assertIn("flaky (red once, green on a rerun)", r.stdout + r.stderr)
        self.assertTrue(self.merged("a.txt"), r.stdout + r.stderr)
        self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), self.meta(tid))

    def test_lane_merge_flake_a_flaky_criterion_does_not_excuse_a_red_one_after_it(self):
        """T-6673: a flaky-red criterion's green rerun stands for itself only; the criteria after it never ran, so a red
        one among them refuses the merge instead of landing unverified."""
        count = os.path.join(self.tmp, "merge-ac-runs-after")
        tid = self.lane(1, "a.txt", ac=f"echo x >> {count}; test $(wc -c < {count}) -gt 2")
        self.fm("task", "ac", tid, "add", "a later criterion that is red", "--verify", "false")
        r = self.fm("lane", "merge", tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("criterion 2 is red", r.stdout + r.stderr)  # the later one ran; without the fix it never did
        self.assertFalse(self.merged("a.txt"), r.stdout + r.stderr)

    def test_big_tier_lane_base_behind_a_landed_change_is_verified_on_the_trial_merge(self):
        """T-4257: a lane whose criterion is green on its own base and red on trunk with its own change merged is refused
        at merge, not later in a train: the lane's files moved on trunk, so its criteria re-run on the trial merge."""
        base = "def g():\n    return 1\n\n\ndef k():\n    return 0\n\n\ndef tail():\n    return 0\n"
        with open(os.path.join(self.repo, "mod.py"), "w") as f:
            f.write(base)
        self.git("add", "mod.py")
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True, capture_output=True)
        behind = self.lane(1, "mod.py", text=base + "\n\ndef h():\n    return g()\n",
                           ac='python3 -c "import mod; assert mod.h() == 1"')  # green on its own base
        landed = self.lane(2, "mod.py", text=base.replace("return 1", "return 2"))
        self.assertTrue(self.fm("lane", "merge", landed).returncode == 0)
        r = self.fm("lane", "merge", behind, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("trial merge", r.stdout + r.stderr)
        self.assertNotIn("def h", open(os.path.join(self.repo, "mod.py")).read(), "the trunk did not take the lane")
        self.assertFalse(self.meta(behind).get("lane_stop", "").startswith("merged"))

    def test_an_unverified_waiver_does_not_waive_the_gate(self):
        tid = self.lane(1, "BREAK", ac="false")
        r = self.fm("lane", "merge", tid, "--unverified", "the criterion needs a service this box lacks", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(self.merged("BREAK"))

    def test_a_commit_to_the_lane_between_the_judgment_and_the_train_does_not_land(self):
        """T-4756 review: `lane merge` judges the lane at one tip; a commit the criteria's own run adds to the branch
        (the gap between that judgment and the train's read of the tip) was judged by nothing: refused, not merged."""
        late = ("echo late > late.txt && git add late.txt && git -c user.name=t -c user.email=t@localhost "
                "commit -qm late")
        tid = self.lane(1, "a.txt", ac=late)
        r = self.fm("lane", "merge", tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("the lane moved while merging: run it again", r.stdout + r.stderr)
        self.assertFalse(self.merged("late.txt"))
        self.assertFalse(self.merged("a.txt"))
        self.assertEqual(self.gate_runs(), 0, "no gate ran on commits nothing judged")
        self.assertFalse(self.meta(tid).get("lane_stop", "").startswith(("merged", "refused")), self.meta(tid))
        refused = [e for e in c.ledger_tail(c.find_project(self.repo), 300)
                   if e.get("task") == tid and (e.get("data") or {}).get("kind") == "merge_refused"]
        self.assertEqual(refused, [], "a moved lane is not a refusal: a plain retry must not count as one")

    def test_a_one_id_conflict_writes_the_conflict_event_and_brief(self):
        """T-4756 review: the plain merge's conflict leaves a lane_conflict event, the conflict brief and a conflict
        stop mark; the gated one-id merge leaves the same."""
        tid = self.lane(1, "same.txt", "lane\n")
        with open(os.path.join(self.repo, "same.txt"), "w") as f:
            f.write("trunk\n")
        self.git("add", "same.txt")
        self.git("-c", "user.name=t", "-c", "user.email=t@localhost", "commit", "-qm", "trunk same")
        before = self.git("rev-parse", "HEAD")
        r = self.fm("lane", "merge", tid, check=False)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("same.txt", out)
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertTrue(self.meta(tid)["lane_stop"].startswith("conflict"), self.meta(tid))
        brief = out.split("Conflict brief: ")[1].split()[0]
        text = open(brief).read()
        self.assertIn("same.txt", text)
        self.assertIn("<<<<<<<", text, "the hunks the builder must resolve")
        [ev] = [e for e in c.ledger_tail(c.find_project(self.repo), 300) if e.get("event") == "lane_conflict"]
        self.assertEqual(ev["task"], tid)
        self.assertIn("same.txt", ev["data"]["files"])

    def test_the_report_names_the_gate_and_the_functions_changed_of_the_trains_merge(self):
        """T-4756 review: the train fast-forwards a merge commit built in a scratch tree: the report says so (no
        `--no-ff` claim), HEAD is that merge commit (first parent the old trunk, second the lane tip), and the
        functions-changed lines read it."""
        before = self.git("rev-parse", "HEAD")
        tid = self.lane(1, "mod.py", "def hello():\n    return 1\n")
        tip = self.git("rev-parse", f"foreman/lane{1}")
        r = self.fm("lane", "merge", tid)
        self.assertNotIn("--no-ff", r.stdout)
        self.assertIn("gate: a train of one", r.stdout)
        self.assertIn("Functions changed:", r.stdout)
        self.assertIn("hello", r.stdout)
        self.assertEqual(self.git("rev-parse", "HEAD^1"), before)
        self.assertEqual(self.git("rev-parse", "HEAD^2"), tip)

    def test_a_project_with_no_checks_merges_plainly_and_says_no_gate_ran(self):
        self.fm("check", "rm", "1")
        tid = self.lane(1, "a.txt")
        r = self.fm("lane", "merge", tid)
        self.assertTrue(self.merged("a.txt"))
        self.assertIn("no gate ran", r.stdout)


class PrivateTerm(TrainCase):
    """T-4783: the private-term check `lane merge` runs (T-3999) runs for every lane of a train, in the hold step, before
    any probe or gate: a lane that adds a term is left out naming file and line (never the term); the others land.
    The list is an invented one, set the way test_release sets its own (sampo private add)."""
    TERM = "zorblat-private.example"

    def setUp(self):
        super().setUp()
        self.fm("private", "add", self.TERM)

    def dirty(self, n, name="remote.py"):
        return self.lane(n, name, f'A = 1\nHOST = "llm.{self.TERM}"\nB = 2\n')

    def counted(self):
        """(calls, patch): release._private_hits wrapped to count its calls (this process only)."""
        from unittest import mock
        from sampo import release
        calls, real = [], release._private_hits
        return calls, mock.patch.object(release, "_private_hits",
                                        side_effect=lambda *a, **k: calls.append(a[2]) or real(*a, **k))

    def test_a_train_leaves_out_the_lane_that_adds_a_term_naming_file_and_line_and_lands_the_other(self):
        bad, good = self.dirty(1), self.lane(2, "ok.txt")
        r = self.train(bad, good)
        out = r.stdout + r.stderr
        self.assertIn(bad, out)
        self.assertIn("remote.py", out)
        self.assertRegex(out, r"remote\.py:2\b", "the line, as the merge note names it")
        self.assertNotIn("zorblat", out, "the term itself is never printed")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "ok.txt")))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "remote.py")))
        self.assertNotIn("zorblat", self.git("log", "-p", "--format=%B", "HEAD"), "it never reached the trunk")
        self.assertTrue(self.meta(good)["lane_stop"].startswith("merged"), self.meta(good))
        self.assertFalse(self.meta(bad).get("lane_stop", "").startswith("merged"))
        self.assertEqual(self.gate_runs(), 1, "one gate run, on the lane that stayed")

    def test_a_train_of_only_that_lane_lands_nothing_and_runs_no_gate(self):
        bad = self.dirty(1)
        r = self.train(bad, self.dirty(2, "other.py"), check=False)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("remote.py", out)
        self.assertIn("other.py", out)
        self.assertNotIn("zorblat", out)
        self.assertEqual(self.gate_runs(), 0)

    def test_a_term_in_a_commit_the_lane_later_cleans_still_leaves_it_out(self):
        tid = self.dirty(1)
        path = os.path.join(self.tmp, "lane1")
        with open(os.path.join(path, "remote.py"), "w") as f:
            f.write("A = 1\n")
        self.git("commit", "-qam", "clean it", cwd=path)  # the first commit still carries the term
        r = self.train(tid, self.lane(2, "ok.txt"))
        out = r.stdout + r.stderr
        self.assertIn("private term", out)
        self.assertIn(self.git("rev-parse", "--short=8", "foreman/lane1~1"), out, "the commit that carries it")
        self.assertNotIn("zorblat", out)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "remote.py")))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "ok.txt")))

    def test_a_one_id_merge_of_that_lane_is_refused_once_with_no_gate_run(self):
        bad = self.dirty(1)
        calls, patch = self.counted()
        from sampo import core as c, lanes
        p = c.find_project(self.repo)
        with patch, self.assertRaises(c.PolicyError) as ctx:
            lanes.merge(p, c.find_brief(p, bad), self.repo)
        self.assertEqual(len(calls), 1, "asked once: not twice, not never")
        msg = str(ctx.exception)
        self.assertIn("remote.py:2", msg)
        self.assertNotIn("zorblat", msg)
        self.assertEqual(self.gate_runs(), 0)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "remote.py")))

    def test_a_clean_one_id_merge_asks_once_and_the_train_of_one_does_not_ask_again(self):
        tid = self.lane(1, "a.txt")
        calls, patch = self.counted()
        from sampo import core as c, lanes
        p = c.find_project(self.repo)
        with patch:
            lanes.merge(p, c.find_brief(p, tid), self.repo)
        self.assertEqual(len(calls), 1, "merge asked; the judged tip is not asked again in the train")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")))

    def test_every_lane_of_a_multi_id_train_is_asked_in_the_hold_step(self):
        ids = [self.lane(1, "a.txt"), self.lane(2, "b.txt"), self.lane(3, "c.txt")]
        calls, patch = self.counted()
        from sampo import core as c, train
        with patch:
            train.train(c.find_project(self.repo), self.repo, ids)
        self.assertEqual(len(calls), 3)
        self.assertEqual(sorted(calls), sorted(self.git("rev-parse", f"foreman/lane{n}") for n in (1, 2, 3)))

    def refusal(self, tid, n=1):
        """lanes.private_refusal for the task tid's lane n: (kind, why)."""
        from sampo import core as c, lanes
        p = c.find_project(self.repo)
        return lanes.private_refusal(p, c.find_brief(p, tid), self.repo, self.git("rev-parse", f"foreman/lane{n}"))

    def failing(self, verb, rc=124):
        """lanes._git where only the `verb` call (rev-list, diff) fails as a timeout does: empty stdout, a return code."""
        import subprocess
        from unittest import mock
        from sampo import lanes
        real = lanes._git
        return mock.patch.object(lanes, "_git", side_effect=lambda root, *a, **k: subprocess.CompletedProcess(
            ["git", *a], rc, "", "boom: output text") if a[:1] == (verb,) else real(root, *a, **k))

    def failing_listing_again(self):
        """lanes._git where the file listing (diff --name-only) fails from its second call with the same arguments on:
        the private check's own listing passes, the guard's listing after it fails (T-4783)."""
        import subprocess
        from unittest import mock
        from sampo import lanes
        real, seen = lanes._git, {}

        def run(root, *a, **k):
            if "--name-only" in a and "--diff-filter=U" not in a:
                seen[a] = seen.get(a, 0) + 1
                if seen[a] > 1:
                    return subprocess.CompletedProcess(["git", *a], 128, "", "boom: output text")
            return real(root, *a, **k)
        return mock.patch.object(lanes, "_git", side_effect=run)

    def scan_events(self):
        from sampo import core as c
        return [e for e in c.ledger_tail(c.find_project(self.repo), 300) if e.get("event") == "private_scan_failed"]

    def test_a_failing_rev_list_holds_the_lane_and_says_the_scan_could_not_run(self):
        tid = self.lane(1, "ok.txt")
        with self.failing("rev-list"):
            kind, why = self.refusal(tid)
        self.assertEqual(kind, "scan", why)
        self.assertIn("could not run: run it again", why)
        self.assertNotIn("redact", why, "no advice to amend commits for a scan that did not run")
        self.assertNotIn("boom", why)
        [ev] = self.scan_events()
        self.assertEqual(ev["task"], tid)
        self.assertEqual(ev["data"].get("cause"), "git exit 124")
        self.assertNotIn("boom", json.dumps(ev), "git's output text is never logged")

    def test_a_failing_diff_holds_the_lane(self):
        tid = self.lane(1, "ok.txt")
        with self.failing("diff", rc=1):
            kind, why = self.refusal(tid)
        self.assertEqual(kind, "scan", why)
        self.assertEqual(self.scan_events()[0]["data"].get("cause"), "file listing failed")

    def holds(self, tid, n=1, base="HEAD", review=True):
        """lanes.land_holds (T-4785) for the task tid's lane n: the reason, or ''. review=False leaves out the review
        hold (T-5968) so a test of the private and guard checks reads their own reasons."""
        from sampo import core as c, lanes
        p = c.find_project(self.repo)
        return lanes.land_holds(p, c.find_brief(p, tid), self.repo, self.git("rev-parse", f"foreman/lane{n}"), base=base,
                                review=review)

    def test_land_holds_is_empty_for_a_clean_lane_and_names_a_term_without_printing_it(self):  # T-4785
        self.assertEqual(self.holds(self.lane(1, "ok.txt")), "")
        why = self.holds(self.dirty(2, "remote.py"), 2)
        self.assertIn("remote.py:2", why)
        self.assertNotIn("zorblat", why)
        self.assertIn("redact it in the lane", why, "the train's own wording")

    def test_land_holds_compares_against_the_base_it_is_given_not_only_the_checkouts_head(self):  # T-4785 (c): a PR's base
        tid = self.dirty(1, "remote.py")
        self.assertNotEqual(self.holds(tid), "")
        self.assertEqual(self.holds(tid, base=self.git("rev-parse", "foreman/lane1")), "", "nothing ahead of itself")
        self.git("branch", "pr-base", "main")
        self.assertIn("remote.py:2", self.holds(tid, base="pr-base"))

    def test_land_holds_holds_when_a_git_call_fails_and_when_the_guard_refuses_a_file(self):  # T-4785
        tid = self.lane(1, "ok.txt")
        for verb in ("rev-list", "diff"):
            with self.failing(verb, rc=128):
                self.assertIn("could not run", self.holds(tid), verb)
        bad = self.lane(2, ".git-credentials", "https://invented-user:invented-token@example.test\n")
        self.assertIn("the guard refuses .git-credentials", self.holds(bad, 2, review=False))

    def test_a_listing_that_fails_after_the_private_check_holds_the_one_id_merge(self):
        tid = self.lane(1, "ok.txt")
        from sampo import core as c, lanes
        p = c.find_project(self.repo)
        with self.failing_listing_again(), self.assertRaises(c.PolicyError) as ctx:
            lanes.merge(p, c.find_brief(p, tid), self.repo)
        self.assertIn("could not run: run it again", str(ctx.exception))
        self.assertNotIn("boom", str(ctx.exception))
        self.assertEqual(self.scan_events()[0]["data"].get("cause"), "file listing failed")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "ok.txt")))
        self.assertEqual(self.gate_runs(), 0)

    def test_a_listing_that_fails_after_the_private_check_holds_the_lane_of_a_train_not_lands_it_unguarded(self):
        from sampo import core as c, train
        ids = [self.lane(1, "a.txt"), self.lane(2, "b.txt")]
        with self.failing_listing_again(), self.assertRaises(c.PolicyError) as ctx:
            train.train(c.find_project(self.repo), self.repo, ids)
        self.assertEqual([i for i, _ in ctx.exception.left], ids)
        for _, why in ctx.exception.left:
            self.assertIn("could not run: run it again", why)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")))
        self.assertEqual(self.gate_runs(), 0)

    def test_a_listing_that_times_out_is_none_not_an_empty_list(self):
        from unittest import mock
        from sampo import cli, lanes
        tip = self.git("rev-parse", "HEAD")
        self.assertEqual(lanes.lane_files(self.repo, tip), [])
        with mock.patch.object(lanes, "_git", side_effect=cli.UsageError("git timed out")):
            self.assertIsNone(lanes.lane_files(self.repo, tip))

    def test_a_train_holds_both_lanes_when_the_files_cannot_be_listed(self):
        from sampo import core as c, train
        ids = [self.lane(1, "a.txt"), self.lane(2, "b.txt")]
        with self.failing("diff"), self.assertRaises(c.PolicyError) as ctx:
            train.train(c.find_project(self.repo), self.repo, ids)
        self.assertEqual([i for i, _ in ctx.exception.left], ids)
        for _, why in ctx.exception.left:
            self.assertIn("could not run: run it again", why)
            self.assertNotIn("redact", why)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")))
        self.assertEqual(self.gate_runs(), 0)

    def test_an_os_error_in_the_scan_holds_the_lane_and_the_train_goes_on(self):
        from unittest import mock
        from sampo import core as c, release, train
        ids = [self.lane(1, "a.txt"), self.lane(2, "b.txt")]
        real, seen = release.tempfile.mkdtemp, []

        def flaky(*a, **k):
            if k.get("prefix") == "sampo-private-" and not seen:  # the scratch folder of the first lane's scan only
                seen.append(1)
                raise OSError(28, "no space left")
            return real(*a, **k)
        with mock.patch.object(release.tempfile, "mkdtemp", side_effect=flaky):
            got = train.train(c.find_project(self.repo), self.repo, ids)
        # T-5465 runs the holds four at a time, so either lane's scan may be the first (3 of 6 runs failed on order)
        out = [i for i, _ in got["left_out"]]
        self.assertEqual(len(out), 1, got)
        self.assertEqual(sorted(got["merged"] + out), sorted(ids))
        self.assertIn("could not run: run it again", got["left_out"][0][1])
        self.assertEqual(self.scan_events()[0]["data"].get("cause"), "OSError")

    def test_a_scan_that_fails_in_a_one_id_merge_is_refused_with_the_rerun_advice(self):
        tid = self.lane(1, "ok.txt")
        from sampo import core as c, lanes
        p = c.find_project(self.repo)
        with self.failing("rev-list"), self.assertRaises(c.PolicyError) as ctx:
            lanes.merge(p, c.find_brief(p, tid), self.repo)
        self.assertIn("could not run: run it again", str(ctx.exception))
        self.assertNotIn("amend", str(ctx.exception))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "ok.txt")))

    def test_a_term_only_in_a_commit_message_leaves_the_lane_out_naming_the_commit(self):
        tid = self.lane(1, "ok.txt")
        path = os.path.join(self.tmp, "lane1")
        self.git("commit", "-q", "--amend", "-m", f"fix the host llm.{self.TERM}", cwd=path)
        kind, why = self.refusal(tid)
        self.assertEqual(kind, "hit", why)
        self.assertIn(self.git("rev-parse", "--short=8", "foreman/lane1"), why)
        self.assertNotIn(" file", why, "no file holds it")
        self.assertNotIn("zorblat", why)
        r = self.train(tid, self.lane(2, "b.txt"))
        self.assertNotIn("zorblat", r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "ok.txt")))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "b.txt")))

    def test_a_merge_commit_inside_the_lane_that_brings_the_term_leaves_it_out(self):
        tid = self.lane(1, "ok.txt")
        path = os.path.join(self.tmp, "lane1")
        who = ("-c", "user.name=t", "-c", "user.email=t@localhost")
        self.git("checkout", "-q", "-b", "side", "HEAD~1", cwd=path)
        with open(os.path.join(path, "side.py"), "w") as f:
            f.write(f'HOST = "llm.{self.TERM}"\n')
        self.git("add", "side.py", cwd=path)
        self.git(*who, "commit", "-qm", "side", cwd=path)
        self.git("checkout", "-q", "foreman/lane1", cwd=path)
        self.git(*who, "merge", "-q", "--no-ff", "-m", "bring the side in", "side", cwd=path)
        self.assertEqual(len(self.git("rev-list", "--merges", "HEAD~1..foreman/lane1", cwd=path).split()), 1)
        self.git("branch", "-q", "-D", "side", cwd=path)
        r = self.train(tid, self.lane(2, "b.txt"))
        out = r.stdout + r.stderr
        self.assertIn("side.py:1", out)
        self.assertNotIn("zorblat", out)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "side.py")))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "b.txt")))

    def test_unverified_on_a_one_id_merge_still_runs_the_private_check(self):
        tid = self.dirty(1, "remote.py")
        r = self.fm("lane", "merge", tid, "--unverified", "the criterion needs a service this box lacks", check=False)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("remote.py:2", out)
        self.assertNotIn("zorblat", out)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "remote.py")))

    def test_no_term_list_asks_nothing_of_a_clean_lane_and_the_train_says_so(self):
        self.fm("private", "rm", self.TERM)
        tid = self.lane(1, "a.txt")
        self.assertEqual(self.refusal(tid), ("", ""))
        r = self.train(tid)
        out = r.stdout + r.stderr
        self.assertIn("the private-term check had a term list with no usable term", out)  # rm left an empty list, not none
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")))

    def test_an_unreadable_term_list_holds_the_lane_and_says_so(self):  # T-4785 (d): it was passed, with a notice
        from sampo import core as c
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "w") as f:
            f.write("{not json")
        tid = self.lane(1, "a.txt")
        self.assertEqual(self.refusal(tid)[0], "scan", "the check every path calls holds on it")
        self.assertIn("term list", self.refusal(tid)[1])
        r = self.train(tid, check=False)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("term list", out)
        self.assertNotIn(c.PRIVATE_TERMS, out, "no path in the line")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")))
        self.assertEqual(self.gate_runs(), 0)
        self.assertTrue([e for e in self.scan_events() if e["data"].get("cause") == "term list unreadable"])

    def test_an_unreadable_term_list_holds_every_lane_and_the_train_says_so_once(self):
        # T-4804: unreadable is not unset: a scan that read no terms from a damaged list would merge what it can't judge
        from sampo import core as c
        with open(os.path.join(c.state_dir(), c.PRIVATE_TERMS), "w") as f:
            f.write("{not json")
        r = self.train(self.lane(1, "a.txt"), check=False)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(out.count("the private-term list exists but cannot be read"), 1, out)
        self.assertNotIn("had no term list", out, "unreadable is not 'none set'")
        self.assertNotIn(c.PRIVATE_TERMS, out, "no path in the line")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")), "held: nothing was merged")

    def test_no_term_list_but_a_secrets_file_says_that_only_its_values_were_scanned(self):
        self.fm("private", "rm", self.TERM)
        path = os.path.join(self.tmp, "invented-secrets.env")
        with open(path, "w") as f:
            f.write("INVENTED_API_KEY=invented-value-0123456789\n")
        os.chmod(path, 0o600)
        r = self.train(self.lane(1, "a.txt"), env={"SAMPO_SECRETS": path})
        out = r.stdout + r.stderr
        self.assertIn("had a term list with no usable term", out)
        self.assertIn("only the secrets-file values were scanned", out)
        self.assertNotIn("invented-value", out)

    def test_a_train_with_a_term_list_prints_no_such_line(self):
        r = self.train(self.lane(1, "a.txt"))
        self.assertNotIn("had no term list", r.stdout + r.stderr)
        self.assertNotIn("no usable term", r.stdout + r.stderr)  # T-4785 re-check: nor the empty-list wording


class AffectedBase(TrainCase):
    """T-3544's fixture (T-4705 shares it): a suite whose runs are logged, set as the gate and the affected template."""
    def setUp(self):
        super().setUp()
        self.suite = os.path.join(self.tmp, "suite-runs")  # one line per suite run: its folder and its arguments
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        files = {"suite.sh": f'echo "${{PWD##*/}} $*" >> {self.suite}\nPYTHONPATH=plugin/tests exec python3 -m unittest "$@"\n',
                 "plugin/tests/test_doctor.py": OK.format("Doctor"),  # rule tests (cli.RULE_TESTS)
                 "plugin/tests/test_rename_aliases.py": OK.format("Aliases"), "test_other.py": OK.format("Other")}
        for rel, text in files.items():
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        self.git("add", "-A")
        self.git("commit", "-qm", "a suite")
        self.fm("check", "add", "sh suite.sh")
        self.fm("check", "affected", "sh suite.sh {names}")
        from sampo import core as c
        self.p = c.find_project(self.repo)

    def gate_args(self):
        """The suite's arguments on each run in the train's scratch tree (the probes run in their own)."""
        with open(self.suite) as f:
            return [ln.split(" ", 1)[1].strip() for ln in f if ln.startswith("sampo-train-")]

    def probe_runs(self):
        """The suite's runs in a probe's scratch tree (T-3474's pre-filter), not the train's."""
        with open(self.suite) as f:
            return [ln for ln in f if ln.startswith("sampo-probe-")]


class AffectedGate(AffectedBase):
    """T-3544: the train's full-suite gate (the affected template's runner with no names) runs only the tests the
    batch's merged changes reach plus the rule tests; the full suite moves to the post-merge verify."""

    def test_a_gate_that_runs_the_affected_tests_needs_no_probe_of_them(self):  # T-3770
        """The gate is the affected suite, so it runs each lane's tests on the merged tree once; no lane's tests run
        again in a probe of its own first."""
        a, b = self.lane(1, "test_a.py", OK.format("A")), self.lane(2, "test_b.py", OK.format("B"))
        r = self.train(a, b)
        self.assertEqual(self.probe_runs(), [], r.stdout)
        self.assertEqual(self.gate_args(), ["test_doctor test_rename_aliases test_a test_b"], r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged") and self.meta(b)["lane_stop"].startswith("merged"))

    def test_a_red_lane_is_still_left_out_by_the_gate_with_no_probe(self):  # T-3770
        bad = "import unittest\nclass Bad(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(False)\n"
        a, b = self.lane(1, "test_a.py", OK.format("A")), self.lane(2, "test_bad.py", bad)
        r = self.train(a, b)
        self.assertEqual(self.probe_runs(), [], r.stdout)
        self.assertIn(f"left out {b}: its merge turns the gates red", r.stdout)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "test_a.py")))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "test_bad.py")))

    def test_the_probes_come_back_with_their_switch(self):  # T-3770
        a = self.lane(1, "test_a.py", OK.format("A"))
        r = self.train(a, env={"FOREMAN_TRAIN_PROBES": "1"})
        self.assertNotEqual(self.probe_runs(), [], r.stdout)

    def test_the_gate_names_only_the_affected_modules_and_the_rule_tests(self):
        """A lane adding a module gets test_rename_aliases though no map link names it (T-3316's miss); the other
        gates run as configured, the pass records its modules, and each landed merge awaits the full suite."""
        from sampo import core as c, lanes
        a, b = self.lane(1, "test_a.py", OK.format("A")), self.lane(2, "plugin/newmod.py", "X = 1\n")
        r = self.train(a, b, env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        self.assertEqual(self.gate_args(), ["test_doctor test_rename_aliases test_a"], r.stdout)
        self.assertEqual(self.gate_runs(), 1, "the other gate ran once, as configured")
        row = [e for e in c.ledger_events(self.p, ("check_run",)) if e["data"].get("train")][-1]["data"]["results"][1]
        self.assertEqual((row["cmd"], row["affected"]), ("sh suite.sh", ["test_doctor", "test_rename_aliases", "test_a"]))
        self.assertEqual(sorted(x["task"] for x in lanes.pm_records(self.p).values()), sorted([a, b]))
        self.assertIn("3 affected test module(s)", r.stdout)

    def test_a_red_gate_names_the_failing_class_on_the_left_out_lane(self):
        """Each lane is green alone (its probe passes); together they fail: the culprit's reason and brief name the
        failing class and the gate's last lines, so nobody reruns a full suite to learn them."""
        pair = "import os, unittest\nclass Pair(unittest.TestCase):\n    def test_it(self):\n        self.assertFalse(os.path.exists('b.txt'))\n"
        a, b = self.lane(1, "test_pair.py", pair), self.lane(2, "b.txt")
        r = self.train(a, b)
        self.assertIn(f"left out {b}: its merge turns the gates red: sh suite.sh on 3 affected test module(s), "
                      "failing test_pair.Pair; blamed: bisection, 1 probe(s) of only test_pair.Pair", r.stdout)
        self.assertIn("FAILED (failures=1)", r.stdout, "the gate's last lines")
        self.assert_red_merge(b, "b.txt")
        log = self.fm("task", "show", b).stdout
        self.assertIn("test_pair.Pair", log)
        self.assertIn("FAILED (failures=1)", log)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "test_pair.py")))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "b.txt")))
        from sampo import core as c
        row = [e for e in c.ledger_events(self.p, ("check_run",)) if e["data"].get("train")][-1]["data"]["results"][1]
        self.assertEqual(row["affected"], ["test_pair", "test_pair.Pair"],
                         "T-3602: the batch's modules (passed with every lane in) and what the confirm reran; T-5365: less "
                         "the left-out lane's reach (the rule tests), which the landed tree does not claim")

    def base(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)
        self.git("add", rel)
        self.git("commit", "-qm", f"base: {rel}")

    def test_a_culprit_the_failure_output_names_but_green_alone_is_bisected_to_its_lane(self):
        """T-3602/T-3705: the red run's failure text names b.txt, which only lane b changed, but Foo is green on base +
        b alone (it needs lane z's ban): the name is not confirmed, so the bisection of Foo's prefixes finds b, which is
        left out with its red name only (T-5365: not b's reach, the post-merge verify's)."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        z, a, b, d = (self.lane(1, "ban-foo"), self.lane(2, "a.txt", "fine\n"), self.lane(3, "b.txt", "foo\n"),
                      self.lane(4, "d.txt", "fine\n"))
        r = self.train(z, a, b, d)
        out = next(ln for ln in r.stdout.splitlines() if ln.startswith(f"  left out {b}:"))
        self.assertIn("failing test_rename_scan.Foo; blamed: bisection, 2 probe(s) of only test_rename_scan.Foo", out)
        # T-3705: the alone run on base + the lane, the bisection's probes, and the confirm (red name only)
        self.assertEqual(self.gate_args()[1:], ["test_rename_scan.Foo"] * 6, r.stdout)
        self.assertEqual(self.gate_runs(), 2, "the other gate: the full run and the confirm")
        self.assertIn("in 2 gate run(s) and 5 probe(s)", r.stdout)
        for name, landed in (("ban-foo", True), ("a.txt", True), ("d.txt", True), ("b.txt", False)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)

    def test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class(self):
        """T-3602: the failure names no lane's file and every lane reaches the rule test: a prefix bisection whose
        probes run only the failing class, then a confirm of that class's module and the left-out lane's reach."""
        self.base("plugin/tests/test_rename_aliases.py", PAIR)
        l1, l2, l3, l4 = self.lane(1, "x1"), self.lane(2, "c.txt"), self.lane(3, "x2"), self.lane(4, "d.txt")
        r = self.train(l1, l2, l3, l4)
        self.assertEqual(self.gate_args()[1:], ["test_rename_aliases.Aliases"] * 5, r.stdout)  # T-5365: its red class only
        self.assertIn(f"left out {l3}: its merge turns the gates red", r.stdout)
        self.assertIn("blamed: bisection, 2 probe(s) of only test_rename_aliases.Aliases", r.stdout)
        self.assertIn("4 probe(s)", r.stdout.splitlines()[0])  # alone, two bisection probes, the bare base
        self.assertEqual(self.gate_runs(), 2)
        for name, landed in (("x1", True), ("c.txt", True), ("d.txt", True), ("x2", False)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)

    def test_blame_confirmed_by_run(self):
        """T-3705: lane b changed test_live.py, the file the red output names, but lane a alone turns the test red. b's
        name-based blame is run alone on base + b first: green there, so b is not left out and the bisection finds a."""
        self.base("plugin/tests/test_live.py", LIVE)
        b = self.lane(1, "plugin/tests/test_live.py", LIVE + "# touched\n")
        a = self.lane(2, "a.txt")
        r = self.train(b, a, check=False)
        out = r.stdout + r.stderr
        self.assertIn(f"left out {a}: its merge turns the gates red", out)
        self.assertNotIn(f"left out {b}:", out)
        self.assertTrue(self.meta(b)["lane_stop"].startswith("merged"), out)

    def test_two_ambiguous_culprits_go_from_one_red_run(self):
        """T-4986: two classes red, each by its own lane, and the failure names neither lane's file: the bisection blames
        the first, then bisects the class still green at its prefix over the lanes after it, in the same round. Both are
        left out with one confirm after (train 3b took one 40-100 minute round per culprit), each for its own class."""
        self.base("plugin/tests/test_rename_aliases.py", TWO_PAIRS)
        l1, l2, l3, l4, l5, l6 = (self.lane(1, "x1"), self.lane(2, "y1"), self.lane(3, "x2"), self.lane(4, "c.txt"),
                                  self.lane(5, "y2"), self.lane(6, "d.txt"))
        r = self.train(l1, l2, l3, l4, l5, l6)
        out = {t: next((ln for ln in r.stdout.splitlines() if ln.startswith(f"  left out {t}:")), "") for t in (l3, l5)}
        self.assertIn("blamed: bisection", out[l3], r.stdout)
        self.assertIn("of only test_rename_aliases.Aliases", out[l3], r.stdout)
        self.assertIn("blamed: bisection", out[l5], r.stdout)
        self.assertIn("of only test_rename_aliases.Pairs", out[l5], r.stdout)
        self.assertNotIn("Pairs", out[l3], "each lane is left out for its own class only")
        self.assertNotIn("Aliases", out[l5], "each lane is left out for its own class only")
        self.assertEqual(self.gate_runs(), 2, "the full run and one confirm: no second round for the second culprit")
        for name, landed in (("x1", True), ("y1", True), ("c.txt", True), ("d.txt", True), ("x2", False), ("y2", False)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)

    def test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run(self):
        """T-4986 review: the failure names b.txt for Foo and no file for Aliases: Foo's name is not confirmed alone on
        base + b (T-3705; it needs lane z), so both lanes are found by bisection in the same round, not left red for the next."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        self.base("plugin/tests/test_rename_aliases.py", PAIR)
        z, l1, b, l3, d = (self.lane(1, "ban-foo"), self.lane(2, "x1"), self.lane(3, "b.txt", "foo\n"), self.lane(4, "x2"),
                           self.lane(5, "d.txt", "fine\n"))
        r = self.train(z, l1, b, l3, d)
        out = {t: next((ln for ln in r.stdout.splitlines() if ln.startswith(f"  left out {t}:")), "") for t in (b, l3)}
        self.assertIn("blamed: bisection, 2 probe(s) of only test_rename_scan.Foo", out[b], r.stdout)
        self.assertIn("blamed: bisection", out[l3], r.stdout)
        self.assertIn("of only test_rename_aliases.Aliases", out[l3], r.stdout)
        self.assertEqual(self.gate_runs(), 2, "the full run and one confirm")
        for name, landed in (("ban-foo", True), ("x1", True), ("d.txt", True), ("b.txt", False), ("x2", False)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)

    def test_two_independent_culprits_go_from_one_red_run(self):
        """T-3602/T-3705: two failing classes, each naming its own lane's file; neither name is red alone on base + its lane
        (each class needs lane z or lane y's ban), so both lanes are found by bisection, each for its own class."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        ids = [self.lane(1, "ban-foo"), self.lane(2, "ban-bar"), self.lane(3, "b.txt", "foo\n"),
               self.lane(4, "d.txt", "bar\n"), self.lane(5, "e.txt", "fine\n")]
        r = self.train(*ids)
        self.assertIn(f"left out {ids[2]}: its merge turns the gates red", r.stdout)
        self.assertIn("blamed: bisection, 2 probe(s) of only test_rename_scan.Foo", r.stdout)
        self.assertIn(f"left out {ids[3]}: its merge turns the gates red", r.stdout)
        self.assertIn("blamed: bisection, 1 probe(s) of only test_rename_scan.Bar", r.stdout)
        # T-3705: the bisection probes both names together, then each class alone for its lane; no reach (T-5365)
        self.assertEqual(self.gate_args()[1:], ["test_rename_scan.Bar test_rename_scan.Foo", "test_rename_scan.Bar test_rename_scan.Foo",
                                                "test_rename_scan.Bar", "test_rename_scan.Foo", "test_rename_scan.Bar test_rename_scan.Foo",
                                                "test_rename_scan.Bar test_rename_scan.Foo", "test_rename_scan.Bar",
                                                "test_rename_scan.Bar test_rename_scan.Foo"], r.stdout)
        for name, landed in (("ban-foo", True), ("ban-bar", True), ("e.txt", True), ("b.txt", False), ("d.txt", False)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)

    def test_the_confirm_after_a_left_out_lane_reruns_the_red_names_only(self):  # T-5365
        """T-5365: lane a is left out for test_rename_scan.Foo; its diff reaches four modules (test_dep links a.txt, and
        the rule tests). The confirm reruns only the red name, never that reach: the post-merge verify owns the reach."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        self.base("plugin/tests/test_dep.py", DEP)
        z, a, b, e = (self.lane(1, "ban-foo"), self.lane(2, "a.txt", "foo\n"), self.lane(3, "b.txt", "fine\n"),
                      self.lane(4, "e.txt", "fine\n"))
        r = self.train(z, a, b, e)
        self.assertIn(f"left out {a}: its merge turns the gates red", r.stdout)
        # T-3705: the alone run on base + the lane, the bisection's probes, and the confirm (red name only)
        self.assertEqual(self.gate_args()[1:], ["test_rename_scan.Foo"] * 6, r.stdout)
        self.assertEqual(self.gate_runs(), 2, "the full run and one confirm")

    def test_a_lane_needing_a_left_out_lane_lands_and_the_verify_owns_it(self):  # T-5365 (T-3602 caught it in a confirm)
        """T-5365: lane a is named and left out; lane b only works with a (test_dep, which a's diff reaches). The confirm
        no longer reruns a's reach, so b lands; the post-merge verify runs the full suite on that merge and reverts it."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        self.base("plugin/tests/test_dep.py", DEP)
        z, a, b, e = (self.lane(1, "ban-foo"), self.lane(2, "a.txt", "foo\n"), self.lane(3, "b.txt", "fine\n"),
                      self.lane(4, "e.txt", "fine\n"))
        r = self.train(z, a, b, e)
        self.assertIn(f"left out {a}: its merge turns the gates red", r.stdout)
        self.assertIn("failing test_rename_scan.Foo; blamed: bisection, 2 probe(s) of only test_rename_scan.Foo", r.stdout)
        self.assertNotIn(f"left out {b}:", r.stdout)
        self.assertTrue(self.meta(b)["lane_stop"].startswith("merged"), "b lands: its test_dep is not rerun on its account")
        self.assertEqual(self.gate_runs(), 2, "the full run and one confirm")
        for name, landed in (("ban-foo", True), ("e.txt", True), ("a.txt", False), ("b.txt", True)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)

    def test_a_confirm_after_a_left_out_lane_claims_no_reach_as_green(self):  # T-5365
        """T-5365: the train's pass (the suite row's affected, which a close reuses through cli._cached_pass) is the
        batch's tests with every lane in, less the left-out lane's reach; the confirm's red names are added back. A close
        naming test_dep then reruns it on the landed tree instead of reading it green."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        self.base("plugin/tests/test_dep.py", DEP)
        z, a, b, e = (self.lane(1, "ban-foo"), self.lane(2, "a.txt", "foo\n"), self.lane(3, "b.txt", "fine\n"),
                      self.lane(4, "e.txt", "fine\n"))
        r = self.train(z, a, b, e)
        from sampo import core as c
        row = [ev for ev in c.ledger_events(self.p, ("check_run",)) if ev["data"].get("train")][-1]["data"]["results"][1]
        self.assertNotIn("test_dep", row["affected"], r.stdout)
        self.assertIn("test_rename_scan.Foo", row["affected"], "the red name's confirm ran it")

    def test_a_close_on_the_landed_tree_does_not_reuse_the_pass_for_the_left_out_reach(self):  # T-5365 review
        """T-5365 review: a close reads the train's pass through cli._cached_pass on the landed tree (lane a is gone from
        it). Asked for test_dep, the pass must not stand (a miss naming it); the red name alone is covered by the confirm."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        self.base("plugin/tests/test_dep.py", DEP)
        z, a, b, e = (self.lane(1, "ban-foo"), self.lane(2, "a.txt", "foo\n"), self.lane(3, "b.txt", "fine\n"),
                      self.lane(4, "e.txt", "fine\n"))
        r = self.train(z, a, b, e)
        self.assertIn(f"left out {a}:", r.stdout)
        snap = c.worktree_tree(self.repo)
        checks = list(c.read_meta(self.p).get("checks") or [])
        why = []
        with mock.patch.dict(os.environ, {"PYTHONPATH": KEY_SHIM}):  # the env the train's fm children ran in (env_id)
            got = cli._cached_pass(self.p, checks, snap[:12], (), c.code_tree(self.repo, snap), names=["test_dep"], why=why)
        if got:  # the post-merge verify may have run the full suite green on this tree: then the claim is its, not the train's
            self.assertIn("post-merge", got, r.stdout)
        else:
            self.assertTrue(any("test_dep" in m for m in why), why)
        with mock.patch.dict(os.environ, {"PYTHONPATH": KEY_SHIM}):
            red = cli._cached_pass(self.p, checks, snap[:12], (), c.code_tree(self.repo, snap), names=["test_rename_scan.Foo"])
        self.assertIsNotNone(red, "the red name's confirm ran on the landed tree: its pass stands")

    def test_a_lane_left_out_by_a_later_gate_claims_no_reach_as_green_either(self):  # T-5365 review: the suite passed first
        """T-5365 review: the suite is green on the batch, then lint (a later gate) blames lane a, so the suite is not
        rerun; the pass a close reuses must still drop a's reach (test_dep), since the landed tree lacks a."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        self.base("plugin/tests/test_dep.py", DEP)
        self.base("lint.sh", 'if [ -f a.txt ]; then echo "lint: a.txt is not allowed"; exit 1; fi\n')
        self.fm("check", "add", "sh lint.sh")
        a, e = self.lane(2, "a.txt", "fine\n"), self.lane(4, "e.txt", "fine\n")
        r = self.train(a, e)
        self.assertIn(f"left out {a}:", r.stdout)
        from sampo import core as c
        ev = [x for x in c.ledger_events(self.p, ("check_run",)) if x["data"].get("train")][-1]["data"]
        suite_row = next(x for x in ev["results"] if "suite.sh" in x["cmd"])
        self.assertNotIn("test_dep", suite_row["affected"], r.stdout)

    def test_a_left_out_reach_covering_the_whole_claim_records_an_empty_claim(self):  # T-5365 review
        """T-5365 review: when the left-out lane's reach covers every module the batch's suite claims, the train's pass
        records the claim as an empty list (present, so a close reads it as no pass of its own, never the whole suite)."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        self.base("plugin/tests/test_dep.py", DEP)
        z, a = self.lane(1, "ban-foo"), self.lane(2, "a.txt", "foo\n")
        r = self.train(z, a)
        self.assertIn(f"left out {a}:", r.stdout)
        from sampo import core as c
        ev = [x for x in c.ledger_events(self.p, ("check_run",)) if x["data"].get("train")][-1]["data"]
        suite_row = next(x for x in ev["results"] if "suite.sh" in x["cmd"])
        self.assertIn("affected", suite_row, r.stdout)
        self.assertNotIn("test_dep", suite_row["affected"], r.stdout)

    def test_a_whole_suite_pass_a_later_gate_leaves_a_lane_out_of_records_an_empty_claim(self):  # T-7023
        """T-7023: the suite ran whole (FOREMAN_FULL_GATE: no affected list), then lint (a later gate) blames lane a. The
        whole pass the train kept is no claim of the landed tree, so its row records an empty affected list."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        self.base("plugin/tests/test_dep.py", DEP)
        self.base("lint.sh", 'if [ -f a.txt ]; then echo "lint: a.txt is not allowed"; exit 1; fi\n')
        self.fm("check", "add", "sh lint.sh")
        a, e = self.lane(2, "a.txt", "fine\n"), self.lane(4, "e.txt", "fine\n")
        for tid in (a, e):  # the review stamp train() gives; --unverified skips the affected-run hold FULL_GATE brings back
            self.stamp_accepted(tid)
        r = self.fm("lane", "train", f"{a},{e}", "--unverified", "whole suite: FOREMAN_FULL_GATE", env={"FOREMAN_FULL_GATE": "1"})
        self.assertIn(f"left out {a}:", r.stdout)
        from sampo import core as c
        ev = [x for x in c.ledger_events(self.p, ("check_run",)) if x["data"].get("train")][-1]["data"]
        suite_row = next(x for x in ev["results"] if "suite.sh" in x["cmd"])
        self.assertEqual(suite_row.get("affected"), [], r.stdout)

    def test_an_empty_claim_still_owes_the_post_merge_verify(self):  # T-5365 review: [] is present, not absent
        """T-5365 review: the empty claim (present as []) must not read as no suite run: the landed merges still get
        their post-merge verify, which is what covers the left-out reach."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        self.base("plugin/tests/test_dep.py", DEP)
        z, a = self.lane(1, "ban-foo"), self.lane(2, "a.txt", "foo\n")
        r = self.train(z, a, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        self.assertIn(f"left out {a}:", r.stdout)
        from sampo import lanes  # the test's own import: the module never had one at its top (T-5365 added this line bare)
        self.assertEqual([x["task"] for x in lanes.pm_records(self.p).values()], [z], r.stdout)

    def test_the_confirm_minutes_say_the_left_out_reach_is_left_to_the_verify(self):  # T-5365
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        self.base("plugin/tests/test_dep.py", DEP)
        z, a, b, e = (self.lane(1, "ban-foo"), self.lane(2, "a.txt", "foo\n"), self.lane(3, "b.txt", "fine\n"),
                      self.lane(4, "e.txt", "fine\n"))
        r = self.train(z, a, b, e)
        self.assertIn("the left-out lanes' reach is left to the post-merge verify, which files the fix for a merge it finds red",
                      r.stdout)

    def test_a_class_green_alone_bisects_with_the_whole_suite_gate(self):
        """T-3602 review: Aliases fails only after Doctor ran in the same process (order): run alone it passes on the
        red tree, so no narrowed probe or confirm could see it; the bisection and the confirm run the suite gate as
        the train does, and the lane that turns it red is left out, never landed."""
        self.base("plugin/tests/test_doctor.py", SEEN)
        self.base("plugin/tests/test_rename_aliases.py", ORDER)
        l1, l2, l3, l4 = self.lane(1, "x1"), self.lane(2, "c.txt"), self.lane(3, "x2"), self.lane(4, "d.txt")
        r = self.train(l1, l2, l3, l4)
        self.assertEqual(self.gate_args()[1:], ["test_rename_aliases.Aliases"] * 2 + ["test_doctor test_rename_aliases"] * 3,
                         r.stdout)  # T-4676: the bare base, T-4700: before the blame (the bisection) rather than after it
        self.assertIn(f"left out {l3}: its merge turns the gates red", r.stdout)
        self.assertIn("blamed: bisection, 2 probe(s) of the whole red gate", r.stdout)
        for name, landed in (("x1", True), ("c.txt", True), ("d.txt", True), ("x2", False)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)

    def test_a_gate_that_passed_before_the_red_one_reruns_in_the_confirm(self):
        """T-3602 review: the first gate passes with every lane in (BREAK, but FIX.txt too); the suite names FIX.txt,
        so lane a goes; the confirm reruns the first gate, which is red without FIX.txt, and lane b (BREAK) goes too:
        the passing row from the full run is never recorded for a tree it didn't run on."""
        self.base("plugin/tests/test_rename_scan.py", SCAN)
        z, a, b, e = (self.lane(1, "ban-foo"), self.lane(2, "FIX.txt", "foo\n"), self.lane(3, "BREAK"),
                      self.lane(4, "e.txt", "fine\n"))
        r = self.train(z, a, b, e)
        # T-3705: FIX.txt's name is not confirmed (Foo is green alone on base + FIX.txt), so the bisection blames it
        self.assertIn(f"left out {a}: its merge turns the gates red", r.stdout)
        self.assertIn("failing test_rename_scan.Foo; blamed: bisection, 2 probe(s) of only test_rename_scan.Foo", r.stdout)
        out = next(ln for ln in r.stdout.splitlines() if ln.startswith(f"  left out {b}:"))
        self.assertIn("test ! -e BREAK", out)
        self.assertIn("blamed: bisection", out)
        for name, landed in (("ban-foo", True), ("e.txt", True), ("FIX.txt", False), ("BREAK", False)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)

    def test_other_runner_only_drops_out_when_its_gate_covers_the_selected_tests(self):
        meta = {"affected": "sh suite.sh {names}", "affected_by": {".tsx": "npm test {tests}"}}
        selection = ([], ["test_a.py", "ui/app.test.tsx"], None)
        with mock.patch.object(c, "read_meta", return_value=meta), \
                mock.patch.object(cli, "affected", return_value=selection) as select, \
                mock.patch.object(c, "log_event"), mock.patch.dict(os.environ, FOREMAN_FULL_GATE=""):
            checks = ["sh suite.sh"]
            with self.assertRaisesRegex(c.PolicyError, r"no gate runs the \.tsx tests"):
                train._affected_gate(self.p, self.repo, "HEAD", checks)
            expected = (checks[0], meta["affected"], ["test_a.py"])
            self.assertEqual(train._affected_gate(self.p, self.repo, "HEAD", checks + ["npm test"]), expected)
            select.return_value = ([], ["test_a.py"], None)
            self.assertEqual(train._affected_gate(self.p, self.repo, "HEAD", checks), expected)

    def test_zero_full_gate_keeps_the_affected_gate(self):
        from sampo import train
        meta = {"affected": "sh suite.sh {names}", "train_mode": "live"}
        checks = ["sh suite.sh"]
        with mock.patch.object(c, "read_meta", return_value=meta), \
                mock.patch.object(cli, "affected", return_value=([], ["test_a.py"], None)) as select, \
                mock.patch.object(c, "log_event"):
            for value, forced in (("0", False), ("", False), ("1", True), ("anything", True)):
                with self.subTest(value=value), mock.patch.dict(os.environ, FOREMAN_FULL_GATE=value):
                    self.assertEqual(train.live_mode(self.p), not forced)
                    sub = train._affected_gate(self.p, self.repo, "HEAD", checks)
                    self.assertEqual(sub, None if forced else ("sh suite.sh", meta["affected"], ["test_a.py"]))
            self.assertEqual(select.call_count, 2)

    def test_forcing_a_front_gate_keeps_the_pending_live_verify(self):
        meta = {"checks": ["sh suite.sh"], "train_mode": "live"}
        with mock.patch.object(c, "read_meta", return_value=meta), \
                mock.patch.dict(os.environ, FOREMAN_FULL_GATE="1", FM_POSTMERGE_CMD=""):
            self.assertFalse(train.live_mode(self.p))
            self.assertEqual(lanes.pm_cmd(self.repo, p=self.p), "( sh suite.sh )")

    def test_full_gate_runs_the_bare_full_suite(self):
        from sampo import lanes
        self.train(self.lane(1, "test_a.py", OK.format("A")), env={"FOREMAN_FULL_GATE": "1", "FM_POSTMERGE_CMD": "sh suite.sh"})
        self.assertEqual(self.gate_args(), [""])
        self.assertEqual(lanes.pm_records(self.p), {}, "the full suite already ran: no post-merge verify")

    def test_a_close_after_the_train_reuses_its_affected_pass(self):
        """T-3526's close skips its linked tests when the train's pass ran every one of them."""
        a = self.lane(1, "test_a.py", OK.format("A"))
        self.train(a)
        with open(self.suite) as f:
            before = f.read()
        r = self.fm("task", "finish", a, "--audit", "self", "--run", "true", check=False, env={"FOREMAN_SENTINEL": "off"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("covered by the gates' pass", r.stdout)
        with open(self.suite) as f:
            self.assertEqual(f.read(), before, "the linked tests ran again")

    def red_base(self):
        with open(os.path.join(self.repo, "plugin", "tests", "test_doctor.py"), "w") as f:
            f.write("import unittest\nclass Doctor(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(False)\n")
        self.git("commit", "-qam", "red base")

    def test_a_red_base_is_reported_from_its_affected_classes_before_the_full_gate(self):  # T-3625
        self.red_base()
        r = self.train(self.lane(1, "test_a.py", OK.format("A")), check=False, env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("is red", r.stderr + r.stdout)
        self.assertIn("Doctor", r.stderr + r.stdout)
        self.assertEqual(self.gate_runs(), 0, "no gate run: the base's affected classes found it")
        self.assertEqual(self.gate_args(), [], "the scratch tree never ran the suite")

    def test_the_base_check_runs_only_when_the_env_differs_from_the_last_green_gate(self):  # T-3625
        from pathlib import Path
        from sampo import train
        base = self.git("rev-parse", "HEAD")
        sub = ("sh suite.sh", "sh suite.sh {names}", ["plugin/tests/test_doctor.py"])
        def n():
            return len(Path(self.suite).read_text().splitlines()) if os.path.exists(self.suite) else 0
        self.assertEqual(train._base_red(self.p, self.repo, base, sub), "")
        self.assertEqual(n(), 1, "no green gate recorded yet: it runs")
        train._mark_green(self.p)
        self.git("commit", "--allow-empty", "-qm", "the base moved")
        self.assertEqual(train._base_red(self.p, self.repo, self.git("rev-parse", "HEAD"), sub), "")
        self.assertEqual(n(), 1, "same env, another base: not run again")
        os.environ["FOREMAN_LOAD_GATE"] = "0"
        try:
            self.assertEqual(train._base_red(self.p, self.repo, base, sub), "")
        finally:
            del os.environ["FOREMAN_LOAD_GATE"]
        self.assertEqual(n(), 2, "a different env runs again")

    def test_a_callers_identity_never_changes_the_env_digest(self):  # T-3625
        import run
        from sampo import train
        self.assertLessEqual(train._DIGEST_ENV, run.OPERATOR_SWITCHES)
        before = train._env_digest()
        os.environ["FOREMAN_DRIVE_TASK"] = "T-9"
        try:
            self.assertEqual(train._env_digest(), before)
        finally:
            del os.environ["FOREMAN_DRIVE_TASK"]

    def test_a_flaky_base_class_is_rerun_once_and_the_train_goes_on(self):  # T-3625
        from sampo import train
        flaky = os.path.join(self.tmp, "flaked")
        with open(os.path.join(self.repo, "plugin", "tests", "test_doctor.py"), "w") as f:
            f.write("import os, unittest\nclass Doctor(unittest.TestCase):\n    def test_it(self):\n"
                    f"        first = not os.path.exists({flaky!r})\n        open({flaky!r}, 'w').close()\n"
                    "        self.assertFalse(first)\n")
        self.git("commit", "-qam", "flaky")
        sub = ("sh suite.sh", "sh suite.sh {names}", ["plugin/tests/test_doctor.py"])
        self.assertEqual(train._base_red(self.p, self.repo, self.git("rev-parse", "HEAD"), sub), "")


class Covered(AffectedBase):
    """T-3809: a lane criterion that is the suite gate on named test modules is not run in the lane before the gate: the
    gate runs those modules on the merged tree, and a red one leaves out the lane that owns it as any red module does."""

    def lane_runs(self):
        """The suite's runs inside a lane's own folder (a criterion run there), not the train's or a probe's."""
        with open(self.suite) as f:
            return [ln for ln in f if ln.startswith("lane")]

    def test_a_suite_criterion_is_covered_by_the_gate_and_its_modules_join_the_gate(self):
        marker = os.path.join(self.tmp, "criterion-ran")
        a = self.lane(1, "x.txt", ac="sh suite.sh test_other")  # an old module no change reaches: only the criterion names it
        b = self.lane(2, "test_a.py", OK.format("A"), ac="sh suite.sh test_a")
        d = self.lane(3, "d.txt", ac=f"echo x >> {marker} && test -e d.txt", step="Create d.txt")  # not the suite: still run in the lane
        r = self.train(a, b, d)
        self.assertEqual(self.lane_runs(), [], r.stdout)
        self.assertEqual(self.probe_runs(), [], r.stdout)
        self.assertEqual(sorted(self.gate_args()[0].split()), ["test_a", "test_doctor", "test_other", "test_rename_aliases"])
        with open(marker) as f:
            self.assertEqual(f.read().split(), ["x"], "the other criterion ran once, in the lane")
        self.assertIn(f"note {a}: criterion 1 covered by the gate", r.stdout)
        self.assertIn(f"note {b}: criterion 1 covered by the gate", r.stdout)
        self.assertNotIn(f"note {d}: criterion 1 covered", r.stdout)
        for tid in (a, b, d):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)

    def test_a_red_covered_module_still_leaves_out_its_lane(self):
        bad = "import unittest\nclass Other(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(False)\n"
        a = self.lane(1, "test_other.py", bad, ac="sh suite.sh test_other")
        b = self.lane(2, "b.txt", ac="sh suite.sh test_doctor")
        r = self.train(a, b)
        self.assertEqual(self.lane_runs(), [], r.stdout)
        self.assertIn(f"left out {a}: its merge turns the gates red", r.stdout)
        self.assertTrue(self.meta(b)["lane_stop"].startswith("merged"), r.stdout)
        self.assertFalse(self.meta(a).get("lane_stop", "").startswith("merged"))

    def test_a_landed_lane_records_the_gate_run_as_its_criterion_evidence(self):
        a = self.lane(1, "x.txt", ac="sh suite.sh test_other")
        b = self.lane(2, "y.txt", ac="sh suite.sh test_other")
        r = self.train(a, b)
        show = self.fm("task", "show", a).stdout
        self.assertRegex(show, r"- \[x\] ok")
        self.assertRegex(show, r"\(ac 1\) `sh suite\.sh test_other` → exit 0 · covered by the train's gate run: "
                               r"'sh suite\.sh' ran test_other(, \w+)* on tree [0-9a-f]{12}")
        self.assertIn("covered by the train's gate run", self.fm("task", "show", b).stdout, r.stdout)

    def test_a_lane_left_out_gets_no_gate_evidence(self):
        bad = "import unittest\nclass Other(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(False)\n"
        a = self.lane(1, "test_other.py", bad, ac="sh suite.sh test_other")
        b = self.lane(2, "b.txt")
        self.train(a, b)
        self.assertNotIn("covered by the train's gate run", self.fm("task", "show", a).stdout)

    def test_a_pattern_the_module_lacks_or_a_missing_module_is_run_in_the_lane(self):
        a = self.lane(1, "a.txt", ac="sh suite.sh test_other -k test_it")  # the pattern is in the module: covered
        b = self.lane(2, "b.txt", ac="sh suite.sh test_other -k nowhere_in_it")
        d = self.lane(3, "d.txt", ac="sh suite.sh test_nothing_here")
        r = self.train(a, b, d, check=False)
        self.assertIn(f"note {a}: criterion 1 covered by the gate", r.stdout)
        self.assertNotIn(f"note {b}: criterion 1 covered", r.stdout)
        self.assertNotIn(f"note {d}: criterion 1 covered", r.stdout)
        self.assertEqual(sorted({ln.split()[0] for ln in self.lane_runs()}), ["lane2", "lane3"])

    def test_the_minutes_line_reports_the_criteria_stage_apart(self):
        a = self.lane(1, "x.txt", ac="sh suite.sh test_other")
        b = self.lane(2, "y.txt", ac="sh suite.sh test_doctor")
        d = self.lane(3, "d.txt", ac="test -e d.txt", step="Create d.txt")
        r = self.train(a, b, d)
        self.assertRegex(r.stdout, r"Minutes: probe \d+\.\d, criteria \d+\.\d min, covered 2 of 3, gate \d+\.\d, "
                                   r"confirm \d+\.\d, land \d+\.\d;")

    def test_full_gate_runs_every_module_so_it_covers_too(self):
        a = self.lane(1, "x.txt", ac="sh suite.sh test_other")
        r = self.train(a, env={"FOREMAN_FULL_GATE": "1"})
        self.assertEqual(self.lane_runs(), [], r.stdout)
        self.assertIn(f"note {a}: criterion 1 covered by the gate", r.stdout)
        # the whole suite ran (no module list on its row): the evidence says so
        self.assertRegex(self.fm("task", "show", a).stdout,
                         r"covered by the train's gate run: 'sh suite\.sh' ran the whole suite on tree [0-9a-f]{12}")

    XDEP = ("# map-links: b.txt\nimport os, unittest\n\n\nclass X(unittest.TestCase):\n    def test_it(self):\n"
            "        self.assertFalse(os.path.exists('bad' + '.txt'), 'boom')\n")  # the failure never names the file

    def base_file(self, rel, text):
        os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)
        self.git("add", rel)
        self.git("commit", "-qm", f"base: {rel}")

    MAP = Train.MAP
    ENTRY = Train.ENTRY

    def map_base(self, text=ENTRY):
        self.base_file(self.MAP, text)

    def followups(self):
        p = c.find_project(self.repo)
        return [b for b in c.load_briefs(p) if b.meta.get("source") == "followup"]

    def test_the_owner_of_a_red_covered_module_is_blamed_not_the_lane_the_map_links_to_it(self):
        """T-3809 review: lane b's file only touches test_xdep through the map; lane d changed only a source (bad.txt)
        and its criterion names the module. The gate is red in it: base + d alone is red, so d is left out, b lands."""
        self.base_file("test_xdep.py", self.XDEP)
        b = self.lane(1, "b.txt")
        d = self.lane(2, "bad.txt", ac="sh suite.sh test_xdep")
        r = self.train(b, d)
        self.assertIn(f"left out {d}: its merge turns the gates red", r.stdout)
        self.assertTrue(self.meta(b)["lane_stop"].startswith("merged"), r.stdout)
        self.assertFalse(self.meta(d).get("lane_stop", "").startswith("merged"), r.stdout)

    def test_a_module_the_covering_lane_leaves_green_alone_keeps_the_map_blame(self):
        """The same red, but the covering lane (d) adds nothing the module dislikes: the map-linked lane b is still the one."""
        self.base_file("test_xb.py", self.XDEP.replace("'bad' + '.txt'", "'b' + '.txt'"))  # red with b.txt in the tree
        b = self.lane(1, "b.txt")
        d = self.lane(2, "d.txt", ac="sh suite.sh test_xb")
        r = self.train(b, d)
        self.assertIn(f"left out {b}: its merge turns the gates red", r.stdout)
        self.assertTrue(self.meta(d)["lane_stop"].startswith("merged"), r.stdout)

    def test_a_green_owner_probe_keeps_the_map_follow_up_of_a_lane_merged_before_the_blamed_one(self):
        """T-3809 review: the probe merges the owner (d) alone on the base, which pops its kept-both-sides entry; it is
        put back, so the follow-up of the train still names d (it merged on a's line of the same entry)."""
        self.map_base(Train.PROSE)
        self.base_file("test_xb.py", self.XDEP.replace("'bad' + '.txt'", "'b' + '.txt'"))  # red with b.txt in the tree
        a = self.lane(1, self.MAP, "Ops notes: One.\n")  # T-5472: rewrites of one span, so both are kept (T-8440: prose)
        d = self.lane(2, self.MAP, "Ops notes: Two.\n", ac="sh suite.sh test_xb")
        b = self.lane(3, "b.txt")
        r = self.train(a, d, b)
        self.assertIn(f"left out {b}: its merge turns the gates red", r.stdout)
        self.assertIn(f"merged {d} keeping both sides' lines in {self.MAP}", r.stdout)
        got = self.followups()
        self.assertEqual(len(got), 1, r.stdout)
        self.assertIn(d, got[0].section("Raw request"))

    def test_the_owner_swap_hands_the_blamed_lanes_other_names_back_to_the_bisection(self):
        """T-3809 review: lane b is the weak (map) blame for test_xdep and for test_xz2; lane d owns test_xdep and is
        red alone, so d takes that blame. test_xz2, which b's file turns red, is bisected in the same round (not left
        for a second red gate): d and b are both left out in one round, and e lands on a gate run that stays green."""
        self.base_file("test_xdep.py", self.XDEP)
        self.base_file("test_xz2.py", self.XDEP.replace("'bad' + '.txt'", "'b' + '.txt'"))
        b = self.lane(1, "b.txt")
        d = self.lane(2, "bad.txt", ac="sh suite.sh test_xdep")
        e = self.lane(3, "e.txt")
        r = self.train(b, d, e)
        self.assertIn(f"left out {d}: its merge turns the gates red", r.stdout)
        self.assertIn(f"left out {b}: its merge turns the gates red", r.stdout)
        self.assertRegex(r.stdout, r"landed on main \(\w+\) in 2 gate run\(s\)")

    def test_two_weak_blames_with_one_owner_leave_only_the_owner_out(self):
        """T-3809 review: lanes b1 and b2 are each map-linked to a module lane d carries and turns red alone: d is the
        one left out, and neither of them."""
        for n in (1, 2):
            self.base_file(f"test_xm{n}.py", self.XDEP.replace("# map-links: b.txt", f"# map-links: b{n}.txt"))
        b1, b2 = self.lane(1, "b1.txt"), self.lane(2, "b2.txt")
        d = self.lane(3, "bad.txt", ac="sh suite.sh test_xm1 test_xm2")
        r = self.train(b1, b2, d)
        self.assertIn(f"left out {d}: its merge turns the gates red", r.stdout)
        self.assertEqual(r.stdout.count("left out"), 1, r.stdout)
        for x in (b1, b2):
            self.assertTrue(self.meta(x)["lane_stop"].startswith("merged"), r.stdout)

    def test_a_pattern_is_a_test_or_class_name_not_a_word_in_the_file(self):
        with open(os.path.join(self.repo, "test_other.py"), "a") as f:
            f.write("# only_in_a_comment\n")
        self.git("commit", "-qam", "a comment")
        a = self.lane(1, "a.txt", ac="sh suite.sh test_other -k only_in_a_comment")
        b = self.lane(2, "b.txt", ac="sh suite.sh test_other -k Other")  # a class name
        d = self.lane(3, "d.txt", ac="sh suite.sh test_other -k test_it")  # a test name
        r = self.train(a, b, d, check=False)
        self.assertNotIn(f"note {a}: criterion 1 covered", r.stdout)
        self.assertIn(f"note {b}: criterion 1 covered by the gate", r.stdout)
        self.assertIn(f"note {d}: criterion 1 covered by the gate", r.stdout)
        self.assertEqual(sorted({ln.split()[0] for ln in self.lane_runs()}), ["lane1"])

    def test_only_a_python_file_of_the_module_name_joins_the_gate(self):
        a = self.lane(1, "test_other.json", "{}\n", ac="sh suite.sh test_other")
        self.train(a)
        self.assertEqual(self.gate_args()[0].split().count("test_other"), 1, self.gate_args())

    def test_a_criterion_whose_evidence_cannot_be_recorded_says_so_and_is_left_for_the_close(self):
        from unittest import mock

        from sampo import cli, train

        class Refusing:  # a brief that refuses the evidence line of criterion 1 and the box of criterion 2
            def add_evidence(self, cmd, result, ac=None, **kw):
                if ac == 1:
                    raise c.PolicyError("T-1 refuses this line")

            def check_ac(self, n):
                raise c.PolicyError(f"T-1 acceptance criterion {n} has no evidence")
        lane = types.SimpleNamespace(id="T-1")
        with mock.patch.object(cli, "mutate", lambda p, i, fn, ev, data: fn(Refusing())):
            notes = train._covered_evidence(None, lane, {1: ("sh suite.sh test_a", ["test_a.py"]),
                                                         2: ("sh suite.sh test_b", ["test_b.py"])},
                                            {"cmd": "s", "exit": 0}, "abc123")
        self.assertEqual([n[0] for n in notes], ["T-1", "T-1"], notes)
        self.assertIn("criterion 1: covered, but its evidence was not recorded: ", notes[0][1])
        self.assertIn("criterion 2: covered, but its evidence is recorded, but the box is not ticked: ", notes[1][1])

    def test_a_whole_suite_run_cut_to_the_red_names_leaves_the_close_the_criterion(self):
        """FOREMAN_FULL_GATE: the first gate (the whole suite) is red in lane d's module, the lane is left out, and the
        confirm no longer runs the whole suite: the landed lane b's criterion is proven by neither its row's module
        list nor a whole run, or is proven by the whole run it got; either way it is never ticked without a run naming it."""
        bad = "import unittest\nclass A(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(False)\n"
        b = self.lane(1, "b.txt", ac="sh suite.sh test_other")
        d = self.lane(2, "test_a.py", bad, ac="sh suite.sh test_a")
        r = self.train(b, d, env={"FOREMAN_FULL_GATE": "1"})
        self.assertIn(f"left out {d}", r.stdout)
        show = self.fm("task", "show", b).stdout
        self.assertTrue(self.meta(b)["lane_stop"].startswith("merged"), r.stdout)
        if "covered by the train's gate run" in show:
            self.assertRegex(show, r"ran (the whole suite|test_other\S*) on tree")
        self.assertNotIn("covered by the train's gate run", self.fm("task", "show", d).stdout)

    def test_a_red_first_gate_then_green_keeps_the_evidence_of_a_module_it_ran(self):
        """The first gate (a narrowed run) is red in lane d's module; d is left out; b's module ran green in that run, and
        the final row lists it: b's criterion has the gate's evidence."""
        bad = "import unittest\nclass A(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(False)\n"
        b = self.lane(1, "b.txt", ac="sh suite.sh test_other")
        d = self.lane(2, "test_a.py", bad, ac="sh suite.sh test_a")
        r = self.train(b, d)
        self.assertIn(f"left out {d}", r.stdout)
        self.assertRegex(self.fm("task", "show", b).stdout,
                         r"covered by the train's gate run: 'sh suite\.sh' ran test_other\S* on tree|ran the whole suite on tree")

    def test_a_failure_recording_the_evidence_after_the_landing_is_a_note_not_a_crash(self):
        from unittest import mock

        from sampo import train
        lane = types.SimpleNamespace(id="T-1")
        with mock.patch.object(train, "_covered_evidence", side_effect=OSError("disk full")):
            notes = train._record_covered(None, [(lane, "sha")], {"T-1": {1: ("cmd", ["test_a.py"])}}, {"cmd": "s", "exit": 0},
                                          "abc123")
        self.assertEqual(len(notes), 1, notes)
        self.assertEqual(notes[0][0], "T-1")
        self.assertIn("left for the close to run: OSError: disk full", notes[0][1])


class MergedAffected(AffectedBase):
    """T-6160: a train's gate runs, on the merged tip, the test modules that depend on a module the batch changes: one
    that mock.patches a path in it, one that imports it and one that names its data file. Past half the test modules
    the gate is the full suite (as with no map); a red dependent parks the lane."""
    MOD = 'DATA = "data_m.json"\n\n\ndef f():\n    return 1\n'
    PATCHED = ("import unittest\nfrom unittest import mock\n\n\nclass Patched(unittest.TestCase):\n    def test_it(self):\n"
               "        with mock.patch('mod_m.f'):\n            pass\n")
    IMPORTED = ("import unittest\n\nimport mod_m\n\n\nclass Imported(unittest.TestCase):\n    def test_it(self):\n"
                "        self.assertEqual(mod_m.f(), 1)\n")
    NAMED = ("import json\nimport unittest\n\n\nclass Named(unittest.TestCase):\n    def test_it(self):\n"
             "        self.assertEqual(json.load(open('data_m.json')), {'f': 1})\n")
    CHANGED = 'DATA = "data_m.json"\n\n\ndef f():\n    value = 1\n    return value\n'  # f's body changes, its value does not: the tests that write f are the gate's

    def setUp(self):
        super().setUp()
        files = {"mod_m.py": self.MOD, "data_m.json": '{"f": 1}\n', "test_patched.py": self.PATCHED,
                 "test_imported.py": self.IMPORTED, "test_named.py": self.NAMED}
        for rel, text in files.items():
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        self.git("add", "-A")
        self.git("commit", "-qm", "a module and the tests that depend on it")
        # T-6160: the budget is seconds over the gate's slots: pin both, so a test sees the same estimate on any machine
        self.times = os.path.join(self.tmp, "times.json")
        self.set_times({})
        self.pinned = {"FM_TEST_TIMES": self.times, "SAMPO_SLOTS": "1"}

    def set_times(self, times):
        with open(self.times, "w") as f:
            json.dump(times, f)

    def train(self, *ids, check=True, env=None):
        return super().train(*ids, check=check, env=dict(self.pinned, **(env or {})))

    def logged(self):
        return [e["data"] for e in c.ledger_tail(c.find_project(self.repo), 300) if e.get("event") == "lane_train_dependents"]

    def test_a_module_change_runs_the_patching_importing_and_data_naming_tests_on_the_merged_tip(self):
        a = self.lane(1, "mod_m.py", self.CHANGED)
        r = self.train(a)
        args = self.gate_args()
        self.assertEqual(len(args), 1, r.stdout)
        names = set(args[0].split())
        self.assertLessEqual({"test_patched", "test_imported", "test_named"}, names, r.stdout)
        self.assertNotIn("test_other", names, "a test that reaches none of the module is not run")
        logged = self.logged()
        self.assertEqual([(d["picked"], d["modules"], d["full"]) for d in logged], [(3, 6, False)], r.stdout)  # T-6160
        self.assertEqual(logged[0]["line"], "3 dependents in the gate (0.0 s est), 0 to verify", r.stdout)
        self.assertGreaterEqual(logged[0]["wall"], 0)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)

    def test_a_change_to_a_new_name_alone_sends_the_importers_to_the_verify_not_the_gate(self):
        """mod_m.py gains g and keeps f: test_patched patches f and test_imported calls it, so neither names a changed name;
        they are the post-merge verify's, and the gate runs only test_named, which names the data file (rank 3, so it
        comes first). test_named has 30 s recorded on one slot and each importer 40 s: 30 + 40 is past the 60 s budget, so
        the two importers (rank 5) go to the verify, logged with the estimate and the line the train log says."""
        self.set_times({"test_named": 30.0, "test_patched": 40.0, "test_imported": 40.0})
        a = self.lane(1, "mod_m.py", self.MOD + "\n\ndef g():\n    return 2\n")
        r = self.train(a)
        names = set(self.gate_args()[0].split())
        self.assertIn("test_named", names, r.stdout)
        self.assertFalse({"test_patched", "test_imported"} & names, r.stdout)  # the rule tests (test_doctor...) run as always
        logged = self.logged()
        self.assertEqual([(d["picked"], d["verify"], d["full"]) for d in logged], [(1, 2, False)], r.stdout)  # T-6160
        self.assertEqual((logged[0]["est"], logged[0]["width"]), (30.0, 1), r.stdout)
        self.assertEqual(logged[0]["line"], "1 dependents in the gate (30.0 s est), 2 to verify", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)

    def test_a_red_patch_target_parks_the_lane(self):
        """mod_m.py loses f: test_patched, which patches mod_m.f, is red on the merged tip; the lane is left out."""
        b = self.lane(1, "mod_m.py", 'DATA = "data_m.json"\n\n\ndef g():\n    return 1\n')
        # The removal is deliberate. The affected test must run on this patch.
        p = c.find_project(self.repo)
        brief = c.find_brief(p, b)
        brief.set_section("Approach", "Replace f with g in mod_m.py.\nremoves: f\n")
        c.save_brief(p, brief)
        o = self.lane(2, "other.txt")  # an unrelated lane lands beside it, so the train has a batch to park from
        r = self.train(b, o)
        self.assertIn(f"left out {b}: its merge turns the gates red", r.stdout)
        self.assertTrue(self.meta(o)["lane_stop"].startswith("merged"), r.stdout)
        with open(os.path.join(self.repo, "mod_m.py")) as f:
            self.assertIn("def f", f.read(), "trunk keeps its module")

    def test_a_red_data_file_the_module_names_parks_the_lane(self):
        """The data file mod_m names changes: test_named, which names it, is red on the merged tip; the lane is left out."""
        d = self.lane(1, "data_m.json", '{"f": 2}\n')
        o = self.lane(2, "other.txt")
        r = self.train(d, o)
        self.assertIn(f"left out {d}: its merge turns the gates red", r.stdout)
        self.assertTrue(self.meta(o)["lane_stop"].startswith("merged"), r.stdout)

    def test_past_the_cap_the_train_runs_the_full_suite(self):
        """Six test modules make a cap of three; three more importers make nine dependents' cap four, and six dependents
        pass it, so the gate is the full suite (no names)."""
        for n in (1, 2, 3):
            with open(os.path.join(self.repo, f"test_more{n}.py"), "w") as f:
                f.write(self.IMPORTED.replace("Imported", f"More{n}"))
        self.git("add", "-A")
        self.git("commit", "-qm", "three more importers of the module")
        a = self.lane(1, "mod_m.py", self.CHANGED)
        r = self.train(a)
        self.assertEqual(self.gate_args(), [""], r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)


class MergedAffectedMap(ForemanTestCase):
    """T-6160: cli.dependents names the test modules that depend on a changed file: an import (ast), a mock.patch target
    (ast), a name of the file's path, or a data file the module names; read from the tree, cached per tree hash."""

    def setUp(self):
        super().setUp()
        self.root = os.path.join(self.tmp, "map")
        os.makedirs(self.root)
        subprocess.run(["git", "init", "-q", self.root], check=True)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def commit(self):
        for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q",
                                     "--allow-empty", "-m", "t"]):
            subprocess.run(["git", *args], cwd=self.root, check=True)

    def head(self):
        return subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=self.root, capture_output=True, text=True,
                              check=True).stdout.strip()

    def dependents(self, *changed):
        self.commit()
        return cli.dependents(self.root, list(changed), self.head())

    def test_an_import_a_patch_target_a_named_path_or_a_named_data_file_is_a_dependent(self):
        self.write("pkg/mod.py", 'DATA = "data_x.json"\n\n\ndef f():\n    return 1\n')
        self.write("pkg/__init__.py", "")
        self.write("test_import.py", "from pkg import mod\n")
        self.write("test_patch.py", "from unittest import mock\nmock.patch('pkg.mod.f')\n")
        self.write("test_names.py", "# the module is pkg/mod.py\n")
        self.write("test_data.py", "open('data_x.json')\n")
        self.write("test_plain.py", "import os\n")
        self.write("test_prefix.py", "import pkg.modx\n")
        self.write("test_word.py", "# xpkg/mod.py\n")
        picked, total = self.dependents("pkg/mod.py")
        self.assertEqual(picked, {"test_import.py", "test_patch.py", "test_names.py", "test_data.py"})
        self.assertEqual(total, 7, "every test module of the tree is counted, for the cap")

    def test_a_changed_web_file_is_a_dependent_of_the_test_that_names_it(self):
        self.write("web/board.js", "1\n")
        self.write("test_board.py", "read('board.js')\n")
        self.write("test_other.py", "import os\n")
        picked, _ = self.dependents("web/board.js")
        self.assertEqual(picked, {"test_board.py"})

    def test_a_train_py_change_does_not_pick_a_test_that_only_mentions_another_train_py(self):
        self.write("plugin/lib/sampo/train.py", "X = 1\n")
        self.write("other/train.py", "Y = 1\n")
        self.write("test_other_only.py", "from other import train\n# other/train.py and train.py\nopen('other/train.py')\n")
        self.write("test_sampo_import.py", "from sampo import train\n")
        self.write("test_path.py", "# plugin/lib/sampo/train.py\n")
        picked, _ = self.dependents("plugin/lib/sampo/train.py")
        self.assertEqual(picked, {"test_sampo_import.py", "test_path.py"})

    def test_a_generic_init_change_does_not_pick_a_test_that_mentions_only_init(self):
        self.write("pkg/__init__.py", "")
        self.write("other/__init__.py", "")
        self.write("test_init_text.py", "# __init__.py and other/__init__.py\n")
        self.write("test_pkg_import.py", "import pkg\n")
        picked, _ = self.dependents("pkg/__init__.py")
        self.assertEqual(picked, {"test_pkg_import.py"})

    def test_the_map_reads_the_committed_blobs_not_the_working_files(self):
        self.write("pkg/mod.py", "def f():\n    return 1\n")
        self.write("test_blob.py", "from pkg import mod\n")
        self.commit()
        self.write("test_blob.py", "import os\n")  # dirty: the tree the train merged still says pkg.mod
        picked, _ = cli.dependents(self.root, ["pkg/mod.py"], self.head())
        self.assertEqual(picked, {"test_blob.py"})

    def budget_tree(self, seconds):
        """T-6160: pkg/mod.py's f changes; test_patch patches it (rank 1), test_write calls it (rank 2), test_import only
        imports the module (rank 5); `seconds` are their recorded times, read through FM_TEST_TIMES."""
        self.write("pkg/mod.py", "def f():\n    return 1\n")
        self.write("test_patch.py", "from unittest import mock\nmock.patch('pkg.mod.f')\n")
        self.write("test_write.py", "from pkg import mod\nmod.f()\n")
        self.write("test_import.py", "from pkg import mod\n")
        times = os.path.join(self.tmp, "times.json")
        with open(times, "w") as f:
            json.dump(seconds, f)
        self.commit()
        return times

    def test_the_budget_keeps_the_rank_one_dependent_and_sends_the_rest_to_verify(self):
        """T-6160: the budget is spent by test_write's 1 s after test_patch's 1000 s, which is in whatever it costs (the
        T-6095 shape: a rank 1 patch of a changed symbol); the rest of the dependents go to verify."""
        times = self.budget_tree({"test_patch": 1000.0, "test_write": 1.0, "test_import": 1.0})
        verify, budget = set(), {"width": 1, "limit": cli.GATE_BUDGET_S}
        with mock.patch.dict(os.environ, {"FM_TEST_TIMES": times}):
            picked, _ = cli.dependents(self.root, ["pkg/mod.py"], self.head(), symbols={"pkg/mod.py": {"f"}}, verify=verify,
                                       budget=budget)
        self.assertEqual(picked, {"test_patch.py"})
        self.assertEqual(verify, {"test_write.py", "test_import.py"})
        self.assertEqual(budget["est"], 1000.0)

    def test_a_budget_the_dependents_fit_in_takes_them_all(self):
        times = self.budget_tree({"test_patch": 1.0, "test_write": 1.0})
        verify, budget = set(), {"width": 2, "limit": cli.GATE_BUDGET_S}
        with mock.patch.dict(os.environ, {"FM_TEST_TIMES": times}):
            picked, _ = cli.dependents(self.root, ["pkg/mod.py"], self.head(), symbols={"pkg/mod.py": {"f"}}, verify=verify,
                                       budget=budget)
        self.assertEqual(picked, {"test_patch.py", "test_write.py", "test_import.py"})
        self.assertEqual((verify, budget["est"]), (set(), 1.0), "the estimate is the recorded seconds over the slots: 2 s on 2")

    def test_a_module_that_would_cross_the_budget_goes_to_verify_and_a_smaller_one_still_fits(self):
        """T-6160: a hard stop. test_patch (rank 1, 1 s) is in; test_write (rank 2, 70 s) would take the estimate past the
        60 s limit, so it goes to verify, and test_import (rank 5, 2 s) still fits (1 + 2 <= 60) and is picked."""
        times = self.budget_tree({"test_patch": 1.0, "test_write": 70.0, "test_import": 2.0})
        verify, budget = set(), {"width": 1, "limit": 60.0}
        with mock.patch.dict(os.environ, {"FM_TEST_TIMES": times}):
            picked, _ = cli.dependents(self.root, ["pkg/mod.py"], self.head(), symbols={"pkg/mod.py": {"f"}}, verify=verify,
                                       budget=budget)
        self.assertEqual(picked, {"test_patch.py", "test_import.py"})
        self.assertEqual(verify, {"test_write.py"})
        self.assertEqual(budget["est"], 3.0, "the estimate never passes the limit: 1 + 2 s")

    def test_past_the_file_bound_the_map_is_not_read_and_the_train_runs_the_full_suite(self):
        self.write("a.py", "x = 1\n")
        self.write("b.py", "x = 2\n")
        self.write("test_a.py", "import a\n")
        self.commit()
        with mock.patch.object(cli, "DEPENDENT_FILES", 1):
            picked, _ = cli.dependents(self.root, ["a.py", "b.py"], self.head())
        self.assertIsNone(picked)

    def test_a_tree_git_cannot_list_is_the_full_suite_not_no_dependents(self):
        self.write("a.py", "x = 1\n")
        self.commit()
        self.assertEqual(cli.dependents(self.root, ["a.py"], "0" * 40), (None, 0))

    def split(self, symbols, *changed):
        """(the gate's dependents, the verify-only ones) of `changed`, given the changed symbols per file."""
        self.commit()
        verify = set()
        picked, _ = cli.dependents(self.root, list(changed), self.head(), symbols=symbols, verify=verify)
        return picked, verify

    def test_a_dependent_that_names_no_changed_symbol_is_for_the_verify_not_the_gate(self):
        self.write("pkg/mod.py", "def f():\n    return 1\n\n\ndef g():\n    return 2\n")
        self.write("test_names_f.py", "from pkg import mod\nmod.f()\n")
        self.write("test_only_imports.py", "from pkg import mod\n")
        self.write("test_names_g.py", "from pkg import mod\nmod.g()\n")  # g is not a changed symbol
        picked, verify = self.split({"pkg/mod.py": {"f"}}, "pkg/mod.py")
        self.assertEqual(picked, {"test_names_f.py"})
        self.assertEqual(verify, {"test_only_imports.py", "test_names_g.py"})

    def test_a_path_or_data_dependent_stays_in_the_gate_without_a_changed_symbol(self):
        self.write("pkg/mod.py", 'DATA = "data_x.json"\n\n\ndef f():\n    return 1\n')
        self.write("test_names_path.py", "# the module is pkg/mod.py\n")
        self.write("test_data.py", "open('data_x.json')\n")
        self.write("test_only_imports.py", "from pkg import mod\n")
        picked, verify = self.split({"pkg/mod.py": {"f"}}, "pkg/mod.py")
        self.assertEqual(picked, {"test_names_path.py", "test_data.py"})
        self.assertEqual(verify, {"test_only_imports.py"})

    def test_the_t6095_shape_a_test_patching_os_killpg_around_the_changed_killsafe_is_in_the_gate(self):
        self.write("plugin/lib/sampo/proc.py", "import os\n\n\ndef killsafe(pid):\n    os.killpg(pid, 9)\n")
        self.write("test_killsafe_shape.py",
                   "from unittest import mock\nfrom sampo import proc\n\n\ndef test_kill():\n"
                   "    with mock.patch('os.killpg'), mock.patch.object(proc, 'killsafe'):\n        proc.killsafe(7)\n")
        self.write("test_only_imports.py", "from sampo import proc\n")
        picked, verify = self.split({"plugin/lib/sampo/proc.py": {"killsafe"}}, "plugin/lib/sampo/proc.py")
        self.assertEqual(picked, {"test_killsafe_shape.py"})
        self.assertEqual(verify, {"test_only_imports.py"})

    def test_a_changed_module_with_no_symbol_map_keeps_its_importers_in_the_gate(self):
        self.write("pkg/mod.py", "def f():\n    return 1\n")
        self.write("test_imports.py", "from pkg import mod\n")
        self.assertEqual(self.split(None, "pkg/mod.py"), ({"test_imports.py"}, set()))
        self.assertEqual(self.split({}, "pkg/mod.py"), ({"test_imports.py"}, set()))

    def test_a_changed_module_that_changes_no_symbol_sends_its_importers_to_the_verify(self):
        self.write("pkg/mod.py", "# a comment only\n")
        self.write("test_imports.py", "from pkg import mod\n")
        self.assertEqual(self.split({"pkg/mod.py": set()}, "pkg/mod.py"), (set(), {"test_imports.py"}))

    def test_the_blob_facts_are_saved_and_a_later_read_parses_no_unchanged_test_module(self):
        self.write("pkg/mod.py", "def f():\n    return 1\n")
        self.write("test_names.py", "from pkg import mod\nmod.f()\n")
        self.write("test_plain.py", "import os\n")
        facts = os.path.join(self.tmp, "facts.json")
        with mock.patch.object(cli, "_facts_path", return_value=facts):
            first = self.split({"pkg/mod.py": {"f"}}, "pkg/mod.py")
            self.assertTrue(os.path.isfile(facts), "the blob facts are saved for the next train")
            cli._DEPENDENTS.clear()  # a new process: the in-memory map is gone, the disk facts stay
            with mock.patch.object(cli, "_reach", side_effect=AssertionError("a cached blob is parsed again")):
                again = self.split({"pkg/mod.py": {"f"}}, "pkg/mod.py")
        self.assertEqual(first, ({"test_names.py"}, set()))
        self.assertEqual(again, first)

    def test_an_edited_test_module_is_read_again_under_its_new_blob(self):
        self.write("pkg/mod.py", "def f():\n    return 1\n")
        self.write("test_names.py", "from pkg import mod\nmod.f()\n")
        self.assertEqual(self.split({"pkg/mod.py": {"f"}}, "pkg/mod.py"), ({"test_names.py"}, set()))
        self.write("test_names.py", "import os\n")
        self.assertEqual(self.split({"pkg/mod.py": {"f"}}, "pkg/mod.py"), (set(), set()))

    def test_a_corrupt_facts_file_is_read_as_empty_and_the_map_is_still_right(self):
        self.write("pkg/mod.py", "def f():\n    return 1\n")
        self.write("test_names.py", "from pkg import mod\nmod.f()\n")
        facts = os.path.join(self.tmp, "facts.json")
        with open(facts, "w") as f:
            f.write("{not json")
        with mock.patch.object(cli, "_facts_path", return_value=facts):
            self.assertEqual(self.split({"pkg/mod.py": {"f"}}, "pkg/mod.py"), ({"test_names.py"}, set()))


class VerifyScheduling(unittest.TestCase):
    def test_verify_lowers_its_own_priority_before_launching_any_children(self):
        project = types.SimpleNamespace(root="/fixture")
        for reset in (None, "head"):
            calls = []
            with mock.patch.object(cli, "resolve", return_value=project), mock.patch.object(cli, "out"), \
                    mock.patch.object(c, "main_worktree", return_value=project.root), \
                    mock.patch.object(lanes, "pm_reset", return_value=True), \
                    mock.patch.object(lanes, "pm_records", return_value={}), \
                    mock.patch.object(lanes, "_pm_tool_homes", return_value=contextlib.nullcontext()), \
                    mock.patch.object(c, "lower_nice", side_effect=lambda level: calls.append(level)), \
                    mock.patch.object(lanes.sys, "platform", "linux"), \
                    mock.patch.object(lanes.subprocess, "run", side_effect=FileNotFoundError) as io, \
                    mock.patch.object(lanes, "pm_run", side_effect=lambda *_: calls.append("run")):
                lanes._cmd_lane(types.SimpleNamespace(action="verify", reset=reset))
            self.assertEqual(calls, [] if reset else [19, "run"])
            if reset:
                io.assert_not_called()
            else:
                # The optional tool's absence must never suppress the gate.
                self.assertEqual(io.call_args.args[0], ["/usr/bin/ionice", "-c", "3", "-p", str(os.getpid())])


class PostMergeVerify(ForemanTestCase):
    """T-6160: the post-merge run asks cli.affected for the import-only dependents too (dependent["with_verify"]), with no
    budget; a map past DEPENDENT_FILES is the full run, as the train's gate would have it."""

    def partial(self, fills):
        from sampo import lanes
        os.makedirs(os.path.join(self.tmp, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.tmp, "plugin", "tests", "run.py"), "w") as f:
            f.write("")  # the operator's own runner: _pm_partial selects only when it is there
        p = types.SimpleNamespace(slug="s", dir=self.tmp, lane="T-1")
        seen = []

        def affected(project, since=None, also=None, dependent=None):
            seen.append(dict(dependent))
            dependent.update(fills)
            return "cmd", ["test_a.py"], None

        with mock.patch.dict(os.environ), mock.patch.object(cli, "affected", side_effect=affected), \
                mock.patch.object(lanes, "_pm_sweep_due", return_value=False), mock.patch.object(lanes, "_pm_own_files",
                                                                                              return_value=set()):
            os.environ.pop("FM_POSTMERGE_CMD", None)
            got = lanes._pm_partial(p, self.tmp, self.tmp, "base", tasks=())
        return got, seen

    def test_the_post_merge_run_asks_for_the_import_only_dependents_and_takes_no_budget(self):
        got, seen = self.partial({})
        self.assertEqual(got, ("cmd", ["test_a.py"]))
        self.assertEqual(seen, [{"with_verify": True}], "no budget: the post-merge run takes every candidate it reaches")

    def test_a_map_past_the_cap_is_the_full_run(self):
        got, seen = self.partial({"skipped": True})
        self.assertIsNone(got)
        self.assertEqual(seen, [{"with_verify": True}])


class GateNames(unittest.TestCase):
    """T-3809: which criteria are the suite gate on named modules (train._gate_names): anything else runs in the lane."""
    SUITE = "python3 plugin/tests/run.py"

    def names(self, cmd, suite=None):
        from sampo import train
        return train._gate_names(cmd, suite or self.SUITE)

    def test_modules_classes_patterns_and_a_deadline_are_names(self):
        self.assertEqual(self.names("python3 plugin/tests/run.py test_a test_b.Cls -k pat --deadline 30"),
                         (["test_a", "test_b.Cls"], ["pat"]))
        self.assertEqual(self.names("python3 plugin/tests/run.py test_a.Cls.test_x"), (["test_a.Cls.test_x"], []))

    def test_anything_else_is_not_one(self):
        for cmd in ("python3 plugin/tests/run.py",  # the whole suite: no modules named
                    "python3 plugin/tests/run.py test_a && echo hi", "python3 plugin/tests/run.py test_a | tail",
                    "python3 plugin/tests/run.py test_a -j 4", "python3 plugin/tests/run.py -k pat",
                    "python3 plugin/tests/run.py test_a -k", "python3 plugin/tests/run.py test_a --deadline soon",
                    "python3 plugin/tests/run.py ../test_a", "python3 plugin/tests/run.py test_a $(id)",
                    "env X=1 python3 plugin/tests/run.py test_a", "python3 other/run.py test_a", "pytest test_a",
                    "python3 plugin/tests/run.py 'test a'", "python3 plugin/tests/run.py test_a 'it's",
                    "python3 plugin/tests/run.py test_a\ntouch x", "python3 plugin/tests/run.py test_a\rtouch x"):
            self.assertIsNone(self.names(cmd), repr(cmd))  # a newline is a second command to the shell


class RedNames(unittest.TestCase):
    """T-3602 review: the names a red run fails, complete or none (then the gate reruns whole, never narrowed)."""
    def red(self, out):
        from sampo import train
        return train._red(out)

    def test_each_unittest_red_line_gives_its_class_module_or_fixture(self):
        out = ("FAIL: test_a (test_x.X.test_a)\nERROR: setUpModule (test_m)\nERROR: setUpClass (test_c.C)\n"
               "ERROR: test_gone (unittest.loader._FailedTest.test_gone)\n")
        self.assertEqual(self.red(out), ["test_c.C", "test_gone", "test_m", "test_x.X"])

    def test_run_py_lines_add_classes_that_never_started_and_a_wrong_count_gives_none(self):
        listed = "\n  failed class: test_x.X\n  failed class: test_late.L\n"
        self.assertEqual(self.red("FAIL: test_a (test_x.X.test_a)" + listed + "\nFAILED (2 classes: …)\n"),
                         ["test_late.L", "test_x.X"])
        self.assertEqual(self.red("FAIL: test_a (test_x.X.test_a)" + listed + "\nFAILED (3 classes: …)\n"), [])

    def test_classes_the_deadline_cut_are_named_beside_the_failed_one(self):  # T-3936
        out = ("FAIL: test_a (test_x.X.test_a)\n\n  failed class: test_x.X\n\nFAILED (1 classes: test_x.X)\n"
               "not run (deadline): 2\n  not run class: test_late.L\n  not run class: test_later.M\n")
        self.assertEqual(self.red(out), ["test_late.L", "test_later.M", "test_x.X"])

    def test_a_red_line_naming_no_class_gives_none_and_a_split_job_folds_into_its_class(self):
        self.assertEqual(self.red("FAIL: test_a (test_x.X.test_a)\nERROR: oddity (nowhere)\n"), [])
        self.assertEqual(self.red("FAIL: test_a (test_x.X.test_a)\n  failed class: test_x.X.test_a\n"
                                  "\nFAILED (1 classes: test_x.X.test_a)\n"), ["test_x.X"])


class SlotPriority(TrainCase):
    def test_the_train_and_the_main_checks_runs_take_slots_first_and_a_lanes_do_not(self):
        """T-3614: tests/run.py gives freed CPU slots to a waiting run with SAMPO_SLOT_PRIORITY=1 first."""
        seen = os.path.join(self.tmp, "priority")
        self.fm("check", "add", f'echo "${{FOREMAN_SLOT_PRIORITY:-low}}" >> {seen}')
        unset = {"FOREMAN_SLOT_PRIORITY": ""}  # this test's own runner may run with it
        tid = self.lane(1, "a.txt")
        self.fm("check", "--fresh", cwd=os.path.join(self.tmp, "lane1"), env=unset)
        self.fm("check", "--fresh", env=unset)
        self.fm("check", "--fresh", env={"FOREMAN_SLOT_PRIORITY": "0"})  # an opt-out stays low
        self.train(tid, env=unset)
        self.assertEqual(open(seen).read().split(), ["low", "1", "0", "1"])


class TrainHold(TrainCase):
    """T-5077: a train leaves a record of itself while it runs (its process with its start time, the checkout it holds, its
    lanes), which the guard reads to refuse a trunk-moving git command there. Nothing here runs a real train but one whose
    gate looks at the record; the rest writes the record the way a train would, naming a process of the test's own."""
    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)
        self.record = os.path.join(self.p.dir, "train", "running.json")

    def child(self):
        """A live process of the test's own, and the record a train of that pid would write."""
        from sampo import bus
        proc = subprocess.Popen(["sleep", "60"])
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        return proc, f"{bus.host_id()}|{proc.pid}|{bus._proc(proc.pid)[1]}"

    def write(self, proc, text, root=None, at=None):
        os.makedirs(os.path.dirname(self.record), exist_ok=True)
        with open(self.record, "w") as f:
            json.dump({"proc": text, "pid": proc.pid, "root": root or self.repo, "lanes": ["T-0001", "T-0002"],
                       "at": at or time.time() - 600}, f)

    def test_a_running_train_writes_its_record_and_takes_it_away(self):
        tid = self.lane(1, "a.txt")
        seen = os.path.join(self.tmp, "seen.json")
        self.fm("check", "add", f"cp {self.record} {seen}")  # the gate runs while the train holds its lock
        self.assertFalse(os.path.exists(self.record))
        self.train(tid)
        got = json.load(open(seen))
        self.assertEqual(got["root"], self.repo)
        self.assertEqual(got["lanes"], [tid])
        self.assertIn(f"|{got['pid']}|", got["proc"], "host|ns|pid|start: a reused pid is told by its start")
        self.assertNotEqual(got["pid"], os.getpid(), "the train is the sampo process, not the test")
        self.assertFalse(os.path.exists(self.record), "the train over: nothing holds trunk")

    def test_train_hold_reads_a_live_train_only(self):
        from sampo import train as strain
        self.assertIsNone(strain.train_hold(self.p), "no record")
        proc, text = self.child()
        self.write(proc, text)
        got = strain.train_hold(self.p)
        self.assertEqual((got["pid"], got["root"], got["lanes"]), (proc.pid, self.repo, ["T-0001", "T-0002"]))
        self.assertAlmostEqual(got["held"], 600, delta=60)
        self.write(proc, text.rsplit("|", 1)[0] + "|1")  # a reused pid: another start time
        self.assertIsNone(strain.train_hold(self.p))
        self.write(proc, text.replace(text.split("|")[0], "another-host"))  # another machine: nothing known of it
        self.assertIsNone(strain.train_hold(self.p))
        self.write(proc, text)
        proc.kill()
        proc.wait()
        self.assertIsNone(strain.train_hold(self.p), "a killed train's leftover record is no train")
        with open(self.record, "w") as f:
            f.write("{not json")
        self.assertIsNone(strain.train_hold(self.p))
        with open(self.record, "w") as f:
            f.write("[]")
        self.assertIsNone(strain.train_hold(self.p))

    def test_the_trains_own_process_tree_is_not_held(self):
        from sampo import train as strain
        proc, text = self.child()
        self.write(proc, text)
        self.assertIsNotNone(strain.train_hold(self.p))
        self.assertIsNone(strain.train_hold(self.p, chain=[os.getpid(), proc.pid]), "a child of the train")

    def test_a_trains_end_leaves_a_later_trains_record(self):
        from sampo import train as strain
        proc, text = self.child()
        with strain._train_running(self.p, self.repo, ["T-1"]):
            self.write(proc, text)  # another train's record, written over ours
        self.assertTrue(os.path.exists(self.record), "only the record of the ending train goes")

    def test_the_hook_hands_the_guard_the_reader_and_a_commit_on_trunk_is_refused(self):
        import fmguard
        from sampo import hooks
        ctx = hooks._guard_ctx({"cwd": self.repo}, fmguard)[0]
        self.assertIsNone(ctx.train_hold())
        self.assertIsNone(fmguard.check("Bash", {"command": "git commit -m x"}, ctx))
        proc, text = self.child()
        self.write(proc, text)
        blk = fmguard.check("Bash", {"command": "git commit -m x"}, ctx)
        self.assertEqual(blk.category, "confirm", blk)
        self.assertIn("merge train", fmguard.message(blk, ctx))
        lane = os.path.join(self.tmp, "lane-x")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/x", lane], check=True)
        ctx = hooks._guard_ctx({"cwd": lane}, fmguard)[0]
        self.assertIsNotNone(ctx.train_hold(), "a lane sees the same train")
        self.assertIsNone(fmguard.check("Bash", {"command": "git commit -m x"}, ctx), "and commits freely in its own tree")
        self.write(proc, text, root=os.path.join(self.tmp, "elsewhere"))
        ctx = hooks._guard_ctx({"cwd": self.repo}, fmguard)[0]
        self.assertIsNone(fmguard.check("Bash", {"command": "git commit -m x"}, ctx), "a train that holds another checkout")


OLD = "2026-01-01T00:00:00"  # a lane quiet this long counts as finished (core.finished_lanes)
CLEAN_CMD = c.repo_shape_cmd()  # a clean run's command: the repo-shape modules the train judges (train._held_shape, T-10628)


def _report(tid, what="Lane work"):
    return (f"Branch foreman/x, commit abc1234.\n\n**CHANGELOG:** {what} lands with one gate run ({tid}).\n"
            f"TITLE: {what} ({tid})\n- LESSON: a report line the close reads is one nobody retypes.\n"
            f"NUMBERS: none: no metric moves\nDOCS: none: an internal lane\n")


class SelfResolve(TrainCase):
    """T-6102: a lane the land parked for a code conflict gets its headless resolve from the land (pilotsig.resolve_run, run
    in-process here under the claim the detached pilot takes), is re-queued into the same land's train once it is green,
    with no lead call; a resolve that fails twice leaves a hand row naming both sides' hunks; OVERLAP pairs train in
    successive passes with the merge between them. (A LandCase subclass would import test_lane_land, which imports this
    module: the few helpers it needs are here.)"""

    def setUp(self):
        super().setUp()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        self.p = c.find_project(self.repo)
        self.calls = []
        with open(os.path.join(self.repo, "CHANGELOG.md"), "w") as f:
            f.write("# Changelog\n\n## Unreleased\n### Highlights\n\n- big\n\n### Everything else\n\n- older (T-9999).\n")
        self.git("add", "CHANGELOG.md")
        self.git("commit", "-qm", "changelog")

    def lane(self, n, name, text=None, ac="true", when=None, tier="S", reviewed=True, bare=False):
        tid = super().lane(n, name, text=text, ac=ac, when=when, tier=tier, reviewed=reviewed, bare=bare, checked=False)
        self.record_clean_run(tid)  # the land holds a lane with no passing affected run at its tip
        return tid

    def record_clean_run(self, tid):
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.add_evidence(c.AFFECTED_LABEL + CLEAN_CMD, "exit 0 · 10 tests / OK", step=1, affected=True, ran=True,
                       ts=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        c.save_brief(p, b)

    def returned(self, tid, what="Lane work"):
        r = self.hook("SubagentStop", {"agent_type": "sampo:builder", "agent_id": "a1b2c3d4",
                                       "last_assistant_message": _report(tid, what)})
        self.assertEqual(r.returncode, 0, r.stderr)

    def audited(self, *ids):
        for tid in ids:
            self.fm("task", "audit", tid, "self", "one reviewer pass on the branch", "no findings")

    def brief(self, tid):
        return c.find_brief(c.find_project(self.repo), tid)

    @contextlib.contextmanager
    def in_project(self):
        """T-5368: the sampo verbs train._sampo spawns find this test's project, as fm() gives its own subprocesses."""
        env = {"FOREMAN_HOME": self.home, "FOREMAN_INHIBITED": "1", "FOREMAN_DOCTOR_BENCH": "0", "FOREMAN_DOCTOR_BUILD": "0"}
        here = os.getcwd()
        os.chdir(self.repo)
        try:
            with mock.patch.dict(os.environ, env):
                yield
        finally:
            os.chdir(here)

    def head(self):
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    def conflict(self):
        """A lane and main that both add same.txt with other text: the conflict the land parks before any criteria run."""
        with open(os.path.join(self.repo, "same.txt"), "w") as f:
            f.write("main\n")
        a = self.lane(1, "same.txt", "lane\n", when=OLD)
        self.git("add", "same.txt")
        self.git("commit", "-qm", "main moves")
        return a

    def run_land(self, resolver, claim=None, on_held=None, watch=None, wait=None):
        """train.land in this process: the headless run is `resolver(tid, lane)`, the pilot's claim is taken as the detached
        pilot would take it, and the train calls are recorded (one list of ids per train, in order). claim(p, tid) replaces
        the claim-and-resolve (a resolve that never finishes); on_held runs once, the first time a claim reads as held (a
        lane accepted meanwhile); watch's claim is read at each train (self.held_at_train); wait replaces RESOLVE_WAIT_S."""
        from sampo import pilotsig
        seen, real_train, real_held = [], train.train, pilotsig.held
        pending = [on_held] if on_held else []
        self.held_at_train = []

        def trained(p, main, ids, *args, **kw):
            seen.append(list(ids))
            if watch:
                self.held_at_train.append(real_held(c.find_brief(p, watch)))
            return real_train(p, main, ids, *args, **kw)

        def held_watch(b):
            res = real_held(b)
            if res and pending:
                pending.pop()()
            return res

        launch, self.reservations = pilotsig.resolve, []

        def claim_and_resolve(p, tid):
            # Use the real admission and durable path reservation. Only the detached process is a stand-in.
            with mock.patch.object(pilotsig, "_start", return_value=mock.Mock(pid=os.getpid())), \
                    mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "", "SAMPO_LANE_PILOT": "on"}):
                if launch(p, tid) != os.getpid():
                    return None
            self.reservations.append(c.find_brief(p, tid).meta.get("pilot_conflicts"))
            return pilotsig.resolve_run(p, tid)

        def headless(p, tid, lane, agent, prompt, left):
            self.calls.append(tid)
            return resolver(tid, lane)
        bound = mock.patch.object(train, "RESOLVE_WAIT_S", wait, create=True) if wait is not None else contextlib.nullcontext()
        with bound, mock.patch.object(train, "train", trained), \
                mock.patch.object(pilotsig, "held", held_watch), \
                mock.patch.object(pilotsig, "resolve", side_effect=claim or claim_and_resolve), \
                mock.patch.object(pilotsig, "_headless", side_effect=headless), \
                mock.patch.object(pilotsig, "spawn", return_value=1), \
                mock.patch.object(pilotsig, "tick", return_value=[]), \
                mock.patch.object(pilotsig, "claude_found", return_value=True), \
                mock.patch.object(pilotsig, "budget_high", return_value=False), self.in_project():
            got = train.land(self.p, self.repo, None)
        return got, seen

    def test_a_conflict_park_is_resolved_and_merged_by_the_same_land_with_no_lead_call(self):
        a = self.conflict()
        b = self.lane(2, "b.txt", when=OLD)
        self.audited(a, b)
        self.returned(a, "Lane one")
        self.returned(b, "Lane two")
        main = self.head()

        def resolver(tid, lane):  # the resolver's run: trunk merged in, both sides kept, committed, its own checks run
            subprocess.run(["git", "-C", lane, "merge", "-q", "--no-edit", main], capture_output=True)
            with open(os.path.join(lane, "same.txt"), "w") as f:
                f.write("main\nlane\n")
            subprocess.run(["git", "-C", lane, "add", "same.txt"], check=True)
            subprocess.run(["git", "-C", lane, "commit", "-qm", "resolve the conflict"], check=True, capture_output=True)
            self.audited(tid)
            self.record_clean_run(tid)
            from sampo import pilotsig
            return pilotsig._Run(True, "")
        got, seen = self.run_land(resolver)
        self.assertEqual(self.calls, [a], "the resolver ran once, for the parked lane")
        self.assertEqual(len(self.reservations), 1)
        self.assertRegex(self.reservations[0], r"^[a-f0-9]{24}$", "the single incoming file was reserved")
        self.assertEqual(seen, [[b], [a]], "the parked lane is re-queued into the same land's next train: " + str(seen))
        self.assertEqual([t for t, _ in got["parked"]], [], got)
        subjects = subprocess.run(["git", "-C", self.repo, "log", "--format=%s", "HEAD"], capture_output=True, text=True)
        self.assertIn("resolve the conflict", subjects.stdout, "the resolved lane's commit landed on trunk")

    def test_two_failed_tries_leave_a_hand_row_that_names_both_sides_hunks(self):
        a = self.conflict()
        self.audited(a)
        self.returned(a, "Lane one")
        from sampo import pilotsig
        # Both attempts fit in one reservation when the first run took longer than the retry delay.
        with mock.patch.object(c, "clock", return_value=c.clock()) as clock:
            def no_change(tid, lane):
                clock.return_value += datetime.timedelta(seconds=pilotsig.RESTART_S + 1)
                return pilotsig._Run(True, "")
            got, _ = self.run_land(no_change)
        self.assertEqual(len(self.calls), 2, "two tries, then the pilot gives up: " + str(self.calls))
        self.assertEqual(len(self.reservations), 1, "one reservation covers both bounded attempts")
        self.assertEqual([t for t, _ in got["parked"]], [a], got)
        log = self.brief(a).section("Log")
        self.assertIn("gave up on the merge conflict after 2 tries", log)
        self.assertIn("hunks: same.txt (main L1; lane L1)", log, "the hand row names both sides' hunks: " + log)

    def test_overlapping_lanes_train_in_two_passes_with_the_merge_between(self):
        a = self.lane(1, "a1.py", "def shared_step():\n    return 1\n", when=OLD)
        b = self.lane(2, "b1.py", "def shared_step():\n    return 2\n", when=OLD)
        self.audited(a, b)
        self.returned(a, "Lane one")
        self.returned(b, "Lane two")
        got, seen = self.run_land(lambda tid, lane: self.fail("no resolve for a lane nothing parked"))
        self.assertEqual(seen, [[a], [b]], "an OVERLAP pair (both add shared_step) trains one after the other: " + str(seen))
        self.assertEqual([t for t, _ in got["parked"]], [], got)

    def test_two_lanes_adding_names_to_one_list_train_in_separate_passes_though_each_merges_clean_and_it_is_logged(self):
        """T-10639: the two edits sit far apart in one list, so git merges them clean (no def or conflict overlap); the shared
        list is the rule key that puts the second lane in the next pass, and the grouping is a ledger event."""
        names = [f"NAME{i:02d}" for i in range(14)]
        body = "ENVS = [\n" + "".join(f'    "{n}",\n' for n in names) + "]\n"
        with open(os.path.join(self.repo, "envs.py"), "w") as f:
            f.write(body)
        self.git("add", "envs.py")
        self.git("commit", "-qm", "a list")
        first = body.replace('    "NAME01",\n', '    "NAME01",\n    "ADDED_BY_ONE",\n')
        last = body.replace('    "NAME12",\n', '    "NAME12",\n    "ADDED_BY_TWO",\n')
        a = self.lane(1, "envs.py", first, when=OLD)
        b = self.lane(2, "envs.py", last, when=OLD)
        self.audited(a, b)
        self.returned(a, "Lane one")
        self.returned(b, "Lane two")
        got, seen = self.run_land(lambda tid, lane: self.fail("no resolve for a lane nothing parked"))
        self.assertEqual(seen, [[a], [b]], "two lanes on one list never share a train: " + str(seen))
        self.assertEqual([t for t, _ in got["parked"]], [], got)
        ev = [e["data"] for e in c.ledger_events(self.p, ("lane_train_rule_split",))]
        self.assertEqual(len(ev), 1, ev)
        self.assertEqual((ev[0]["kept"], list(ev[0]["held"])), ([a], [b]))
        self.assertEqual(ev[0]["held"][b]["with"], a)
        self.assertEqual(ev[0]["held"][b]["rules"], ["list:envs.py::ENVS"])
        with open(os.path.join(self.repo, "envs.py")) as f:
            landed = f.read()
        self.assertIn("ADDED_BY_ONE", landed)
        self.assertIn("ADDED_BY_TWO", landed, "the deferred lane still lands in the next pass")

    def test_the_resolve_wait_is_twenty_minutes_not_the_pilots_two_hours(self):  # T-6102 review
        self.assertEqual(train.RESOLVE_WAIT_S, 20 * 60, "a land waits for a running resolve 20 minutes at most")

    def test_a_lane_accepted_mid_wait_trains_without_waiting_for_a_resolve_that_never_finishes(self):  # T-6102 review
        """The resolve's claim stays held for the whole test (a stub that never finishes: its claim is held for 30 s more,
        far short of the pilot's cap), and the land waits for it only up to RESOLVE_WAIT_S (0.5 s here). A lane accepted
        while the land waits is trained at once, while the resolve still runs; the parked lane stays parked at the bound."""
        from sampo import pilotsig
        a = self.conflict()
        self.audited(a)
        self.returned(a, "Lane one")
        c_ = self.lane(3, "c.txt", "lane3\n", when=OLD)
        self.audited(c_)
        self.returned(c_, "Lane three")
        lane3 = os.path.join(self.tmp, "lane3")
        with open(os.path.join(lane3, "c.txt"), "w") as f:  # an edit not committed: not finished, so not queued at the start
            f.write("lane3 edited\n")

        def never_finishes(p, tid):
            with c.lock(p.dir, timeout=5.0):
                b = c.find_brief(p, tid)
                b.meta["pilot_kind"] = pilotsig.KIND
                b.meta["claude_starting"] = str(int(time.time() - pilotsig.VERB_WALL_S + 30))
                c.save_brief(p, b)

        def accept_c():  # `sampo lane accept` meanwhile: the edit is committed (the tree is clean), the lane is --first
            subprocess.run(["git", "-C", lane3, "checkout", "--", "c.txt"], check=True)
            train.first_ids(self.p, [c_])
        got, seen = self.run_land(lambda tid, lane: self.fail("no resolve runs: the claim never finishes"),
                                  claim=never_finishes, on_held=accept_c, watch=a, wait=0.5)
        self.assertEqual(seen, [[c_]], "the lane accepted mid-wait trains while the resolve still runs: " + str(seen))
        self.assertEqual(self.held_at_train, [True], "the resolve was still held at that train: " + str(self.held_at_train))
        self.assertEqual([t for t, _ in got["parked"]], [a], "the resolve that never finished stays parked at the bound: " + str(got))


class AndonNeverLands(ForemanTestCase):
    """T-6950: a lane's ANDON.md is its own stop-the-line note, never trunk's. A fixer's `git add -A` committed one
    (a9f28350d) and every lane opened after it showed a false andon. The repo's exclude keeps the note out of a lane's
    commits, and a merge (the train's or a plain lane merge) leaves ANDON.md exactly as trunk had it."""
    IDENT = ("-c", "user.name=t", "-c", "user.email=t@localhost")

    def git(self, wt, *a):
        return subprocess.run(["git", "-C", wt, *self.IDENT, *a], capture_output=True, text=True)

    def write(self, wt, name, text):
        os.makedirs(os.path.dirname(os.path.join(wt, name)), exist_ok=True)
        with open(os.path.join(wt, name), "w") as f:
            f.write(text)

    def scratch(self, base, main=None, lane=None):
        """A repo whose main commits `base`, then branch `lane` commits `lane` and main commits `main` ({name: text},
        None deletes it). The tree, on main."""
        wt = os.path.join(self.tmp, "andon-wt")
        os.makedirs(wt)
        self.git(wt, "init", "-q", "-b", "main")

        def commit(files, msg):
            for name, text in files.items():
                if text is None:
                    self.git(wt, "rm", "-q", name)
                else:
                    self.write(wt, name, text)
                    self.git(wt, "add", "-f", name)
            self.git(wt, "commit", "-q", "--allow-empty", "-m", msg)
        commit(base, "base")
        self.git(wt, "checkout", "-q", "-b", "lane")
        commit(lane or {}, "lane")
        self.git(wt, "checkout", "-q", "main")
        commit(main or {}, "main")
        return wt

    def merged(self, wt):
        log = []
        sha = train._merge_in(wt, types.SimpleNamespace(id="T-1", title="lane"), "lane", log, kept={})
        return sha, log, self.git(wt, "ls-files").stdout.split()

    def new_lane(self):
        self.fm("init")  # no checks: `lane merge` is lanes.merge's own git merge, not a train of one
        tid = first(self.fm("task", "new", "Lane", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                            "--step", "s", "--json").stdout)["id"]
        return tid, first(self.fm("lane", "new", tid, "--json").stdout)["path"]

    def test_the_exclude_holds_both_lines_once(self):
        c._keep_scratch_out_of_git(self.repo)
        c._keep_scratch_out_of_git(self.repo)
        where = self.git(self.repo, "rev-parse", "--git-path", "info/exclude").stdout.strip()
        with open(os.path.join(self.repo, where)) as excluded:
            lines = excluded.read().splitlines()
        self.assertEqual([lines.count("/.fm-scratch/"), lines.count("/ANDON.md")], [1, 1], lines)

    def test_a_new_lanes_note_is_never_staged(self):
        _, lane = self.new_lane()
        self.write(lane, "ANDON.md", "stop: the brief is wrong\n")
        self.write(lane, "b.py", "b = 1\n")
        self.git(lane, "add", "-A")
        staged = self.git(lane, "diff", "--cached", "--name-only").stdout.split()
        self.assertEqual(("b.py" in staged, "ANDON.md" in staged), (True, False), staged)

    def test_a_note_the_lane_added_never_lands(self):
        wt = self.scratch({"a.py": "a = 1\n"}, lane={"ANDON.md": "stop\n", "b.py": "b = 1\n"})
        sha, log, tracked = self.merged(wt)
        self.assertTrue(sha, log)
        self.assertEqual((log, "ANDON.md" in tracked, "b.py" in tracked), ([], False, True))
        self.assertFalse(os.path.exists(os.path.join(wt, "ANDON.md")))
        self.assertEqual(len(self.git(wt, "rev-list", "--parents", "-n1", "HEAD").stdout.split()), 3, "still a merge")

    def test_a_note_trunk_deleted_and_the_lane_changed_resolves_to_trunks(self):
        wt = self.scratch({"a.py": "a = 1\n", "ANDON.md": "old\n"}, main={"ANDON.md": None},
                          lane={"ANDON.md": "new\n", "b.py": "b = 1\n"})
        sha, log, tracked = self.merged(wt)
        self.assertTrue(sha, log)
        self.assertEqual((log, "ANDON.md" in tracked, "b.py" in tracked), ([], False, True))

    def test_trunks_own_note_stays_as_trunk_has_it(self):
        """Any repo: one that tracks its own ANDON.md keeps it; only the lane's change to it is left out."""
        wt = self.scratch({"a.py": "a = 1\n", "ANDON.md": "trunk's\n"}, main={"a.py": "a = 2\n"},
                          lane={"ANDON.md": "lane's\n", "b.py": "b = 1\n"})
        sha, log, tracked = self.merged(wt)
        self.assertTrue(sha, log)
        self.assertEqual((self.git(wt, "show", "HEAD:ANDON.md").stdout, "b.py" in tracked), ("trunk's\n", True))

    def test_a_real_conflict_beside_the_note_still_parks(self):
        wt = self.scratch({"c.txt": "base\n"}, main={"c.txt": "main\n"}, lane={"c.txt": "lane\n", "ANDON.md": "stop\n"})
        head = self.git(wt, "rev-parse", "HEAD").stdout
        sha, log, tracked = self.merged(wt)
        self.assertEqual((sha, [t for t, _ in log], "ANDON.md" in tracked), (None, ["T-1"], False))
        self.assertEqual(self.git(wt, "rev-parse", "HEAD").stdout, head)

    def test_a_plain_lane_merge_leaves_the_note_out(self):
        tid, lane = self.new_lane()
        self.write(lane, "ANDON.md", "stop\n")
        self.write(lane, "b.py", "b = 1\n")
        self.git(lane, "add", "-f", "ANDON.md", "b.py")
        self.git(lane, "commit", "-qm", "lane work")
        self.fm("lane", "merge", tid)
        tracked = self.git(self.repo, "ls-files").stdout.split()
        self.assertEqual(("ANDON.md" in tracked, "b.py" in tracked), (False, True))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "ANDON.md")))

    def test_a_note_folder_the_lane_added_never_lands(self):
        wt = self.scratch({"a.py": "a = 1\n"}, lane={"ANDON.md/why.md": "stop\n", "b.py": "b = 1\n"})
        sha, log, tracked = self.merged(wt)
        self.assertTrue(sha, log)
        self.assertEqual((log, [f for f in tracked if f.startswith("ANDON.md")], "b.py" in tracked), ([], [], True))

    def test_a_merge_git_will_not_set_back_leaves_the_lane_out(self):
        """Fail closed: when git refuses to put trunk's ANDON.md back, the lane is left out, never landed with it."""
        wt = self.scratch({"a.py": "a = 1\n"}, lane={"ANDON.md": "stop\n", "b.py": "b = 1\n"})
        head = self.git(wt, "rev-parse", "HEAD").stdout
        with mock.patch.object(train, "andon_dropped", return_value=False):
            sha, log, tracked = self.merged(wt)
        self.assertEqual((sha, [t for t, _ in log], "ANDON.md" in tracked, "b.py" in tracked), (None, ["T-1"], False, False))
        self.assertIn("ANDON.md", log[0][1])
        self.assertEqual(self.git(wt, "rev-parse", "HEAD").stdout, head)

    def test_a_plain_lane_merge_settles_a_note_only_conflict_with_its_own_message(self):
        self.write(self.repo, "ANDON.md", "trunk's\n")
        self.git(self.repo, "add", "-f", "ANDON.md")
        self.git(self.repo, "commit", "-qm", "trunk tracks its own note")
        tid, lane = self.new_lane()
        self.write(lane, "ANDON.md", "lane's\n")
        self.write(lane, "b.py", "b = 1\n")
        self.git(lane, "add", "-f", "ANDON.md", "b.py")
        self.git(lane, "commit", "-qm", "lane work")
        self.write(self.repo, "ANDON.md", "trunk's, newer\n")
        self.git(self.repo, "commit", "-qam", "trunk moves its note")
        self.fm("lane", "merge", tid)
        self.assertEqual((self.git(self.repo, "show", "HEAD:ANDON.md").stdout,
                          self.git(self.repo, "log", "-1", "--format=%s").stdout.startswith(f"Merge {tid}: "),
                          "b.py" in self.git(self.repo, "ls-files").stdout.split()), ("trunk's, newer\n", True, True))


class TrialMerge(ForemanTestCase):
    """T-4257 (T-6673 review): the trial merge `lane merge` runs when trunk moved a file the lane changes, through
    _trial_verify directly on a scratch repo (the criteria themselves are stubbed: only where and whether they run)."""
    IDENT, git, write, scratch, new_lane = (AndonNeverLands.IDENT, AndonNeverLands.git, AndonNeverLands.write,
                                            AndonNeverLands.scratch, AndonNeverLands.new_lane)  # the same fixtures
    BASE ="".join(f"line {i}\n" for i in range(1, 9))

    def repo_moved(self, lane_andon="lane's\n", main_andon="main's\n"):
        """base: f.py (8 lines), ANDON.md; the lane edits f.py's first line and the note; trunk edits its last line (so f.py
        moved on trunk, and merges clean) and the note."""
        wt = self.scratch({"f.py": self.BASE, "ANDON.md": "base\n"},
                          lane={"f.py": self.BASE.replace("line 1\n", "lane 1\n"), "ANDON.md": lane_andon},
                          main={"f.py": self.BASE.replace("line 8\n", "main 8\n"), "ANDON.md": main_andon})
        return wt, self.git(wt, "rev-parse", "lane").stdout.strip()

    def trial(self, wt, tip):
        from pathlib import Path
        ran = []
        with mock.patch.object(lanes, "_verify_once", side_effect=lambda b, p, **w: ran.append(
                {k: Path(w["where"], k).read_text() for k in ("f.py", "ANDON.md")})):
            got = lanes._trial_verify(types.SimpleNamespace(id="T-1"), None, wt, tip, ["f.py", "ANDON.md"])
        return got, ran

    def test_the_criteria_run_on_the_merged_tree(self):
        wt, tip = self.repo_moved(lane_andon="base\n")  # the note unchanged by the lane: no conflict at all
        got, ran = self.trial(wt, tip)
        self.assertEqual(got, self.git(wt, "rev-parse", "HEAD").stdout.strip())
        self.assertEqual(len(ran), 1)
        self.assertIn("lane 1\n", ran[0]["f.py"])
        self.assertIn("main 8\n", ran[0]["f.py"])

    def test_a_conflict_on_the_note_alone_still_runs_the_criteria_with_trunks_note(self):
        """trunk and the lane both edit ANDON.md and trunk moved f.py too: the merge settles the note to trunk's side (the
        lane's never lands), so the criteria run on the merged tree, not skipped."""
        wt, tip = self.repo_moved()
        got, ran = self.trial(wt, tip)
        self.assertEqual(got, self.git(wt, "rev-parse", "HEAD").stdout.strip(), "a trial ran")
        self.assertEqual(len(ran), 1, "the criteria ran on the trial tree")
        self.assertEqual(ran[0]["ANDON.md"], "main's\n")
        self.assertIn("lane 1\n", ran[0]["f.py"])

    def test_a_real_conflict_is_left_to_the_merge_and_runs_no_criterion(self):
        wt = self.scratch({"f.py": "base\n"}, lane={"f.py": "lane\n"}, main={"f.py": "main\n"})
        got, ran = self.trial(wt, self.git(wt, "rev-parse", "lane").stdout.strip())
        self.assertEqual((got, ran), (None, []))

    def test_a_failed_trial_without_proven_conflicts_cannot_skip_verification(self):
        wt, tip = self.repo_moved()
        git = lanes._git
        for fail in ("merge", "conflict list", "empty"):
            def broken(root, *args, **kw):
                if "--no-commit" in args:
                    return subprocess.CompletedProcess(args, 128 if fail == "merge" else 1, "", "failed")
                if "--diff-filter=U" in args and fail == "conflict list":
                    return subprocess.CompletedProcess(args, 124, "", "timed out")
                return git(root, *args, **kw)
            with self.subTest(fail=fail), mock.patch.object(lanes, "_git", broken), mock.patch.object(lanes, "_verify_once") as ran:
                with self.assertRaisesRegex(c.PolicyError, "trial merge"):
                    lanes._trial_verify(types.SimpleNamespace(id="T-1"), None, wt, tip, ["f.py"])
                ran.assert_not_called()

    def test_a_git_failure_reading_the_trial_refuses_instead_of_passing(self):
        """A timed-out or failed git read is not "nothing moved": the lane is refused (nothing is merged untried)."""
        wt, tip = self.repo_moved()
        real = lanes._git
        for sub in ("merge-base", "rev-parse", "diff"):
            def flaky(root, *a, _sub=sub, **k):
                if a[:1] == (_sub,) and root == wt:
                    return subprocess.CompletedProcess(["git", *a], 124, "", "timed out")
                return real(root, *a, **k)
            with self.subTest(sub), mock.patch.object(lanes, "_git", flaky), mock.patch.object(lanes, "_verify_once") as ran:
                with self.assertRaises(c.PolicyError) as ctx:
                    lanes._trial_verify(types.SimpleNamespace(id="T-1"), None, wt, tip, ["f.py"])
                self.assertIn(sub, str(ctx.exception))
                ran.assert_not_called()

    def test_an_explicitly_unverified_merge_has_no_trial_head_to_compare(self):
        tid, lane = self.new_lane()
        self.write(lane, "b.py", "b = 1\n")
        self.git(lane, "add", "b.py")
        self.git(lane, "commit", "-qm", "lane work")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["accepted_tip"] = self.git(lane, "rev-parse", "HEAD").stdout.strip()
        c.save_brief(p, b)
        with mock.patch.object(lanes, "_trial_verify") as trial:
            lanes.merge(p, c.find_brief(p, tid), self.repo, unverified="fixture")
        trial.assert_not_called()
        self.assertEqual(self.git(self.repo, "show", "HEAD:b.py").stdout, "b = 1\n")

    def test_a_merge_whose_trial_ran_on_an_older_trunk_is_refused_untouched(self):
        """lane merge: the trial's green is for the trunk HEAD it ran on; trunk moved under the lock = nothing merged."""
        tid, lane = self.new_lane()
        self.write(lane, "b.py", "b = 1\n")
        self.git(lane, "add", "b.py")
        self.git(lane, "commit", "-qm", "lane work")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        tip = self.git(lane, "rev-parse", "HEAD").stdout.strip()
        b.meta.update(accepted_tip=tip, check_state="green", check_tip=tip)  # reviewed (T-5968) and checked (T-4963) at this tip
        c.save_brief(p, b)
        with mock.patch.object(lanes, "_trial_verify", return_value="0" * 40), mock.patch.object(lanes, "_verify_once"):
            with self.assertRaises(cli.UsageError) as ctx:
                lanes.merge(p, c.find_brief(p, tid), self.repo)
        self.assertIn("trunk moved", str(ctx.exception))
        self.assertNotIn("b.py", self.git(self.repo, "ls-files").stdout.split(), "nothing was merged")


class StallRoot(ForemanTestCase):
    """T-6966 class C, through the hold line: an exception outcome at an unchanged tip is asked again after the cooldown,
    three tries at a tip at most, and the hold line says which of the three it is. A lane with no return is served by
    its tip, so its exception is held the same way."""
    TID = "T-0001"
    AGENT = "a1b2c3d4e5f6"
    RETURNED = "2026-11-22T10:00:00Z"
    TIP = "d" * 40

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "Build it", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true", "--step", "do it")
        self.p = c.find_project(self.repo)
        b = c.find_brief(self.p, self.TID)
        b.meta["lane"] = os.path.join(self.tmp, "worktrees", f"agent-{self.AGENT}")
        os.makedirs(b.meta["lane"], exist_ok=True)
        c.save_brief(self.p, b)
        patch = mock.patch.dict(os.environ)
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop("FOREMAN_NO_BACKGROUND", None)

    def brief(self):
        return c.find_brief(self.p, self.TID)

    def set_meta(self, **kw):
        b = self.brief()
        b.meta.update(kw)
        c.save_brief(self.p, b)

    def ago(self, minutes):
        """A stamp (the Z format of core.now) that many minutes before the clock."""
        return (c.clock() - datetime.timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")

    def exception(self, tries, minutes, returned=True):
        """An exception settled at this tip `minutes` ago, `tries` times there."""
        from sampo import lanepilot
        meta = dict(pilot_done_tip=self.TIP, pilot_outcome="exception", pilot_done_at=self.ago(minutes),
                    pilot_exc_tip=self.TIP, pilot_exc_tries=str(tries), pilot_exc_code=lanepilot._code_digest())
        if returned:
            meta.update(builder_returned=self.RETURNED, pilot_done_for=self.RETURNED)
        else:
            meta.update(pilot_done_for=f"tip:{self.TIP}")
        self.set_meta(**meta)

    def ask(self):
        with mock.patch.object(pilotsig, "held", return_value=False), \
                mock.patch.object(pilotsig, "spawn", return_value=4300) as sp:
            got = train._review_ask(self.p, self.brief(), self.TIP, True, set())
        return got, sp

    def test_C_the_hold_line_of_an_exception_waits_out_the_cooldown(self):
        self.exception(tries=1, minutes=5)
        got, sp = self.ask()
        self.assertEqual(got, (" [lane pilot: reported exception at this tip; asked again after a 45 min cooldown, 3 times at most]", False))
        sp.assert_not_called()

    def test_C_the_hold_line_asks_again_once_the_cooldown_has_passed(self):
        self.exception(tries=1, minutes=46)
        got, sp = self.ask()
        self.assertEqual(got, (" [lane pilot: asked again, the exception at this tip was not final]", True))
        sp.assert_called_once()

    def test_C_the_hold_line_says_the_three_tries_are_spent(self):
        self.exception(tries=3, minutes=600)
        got, sp = self.ask()
        self.assertEqual(got, (" [lane pilot: reported exception at this tip 3 times; not asked again (the limit is 3)]", False))
        sp.assert_not_called()

    def test_B_a_lane_with_no_return_is_held_by_its_exception_at_its_tip_the_same_way(self):
        self.exception(tries=1, minutes=5, returned=False)
        got, sp = self.ask()
        self.assertEqual(got, (" [lane pilot: reported exception at this tip; asked again after a 45 min cooldown, 3 times at most]", False))
        sp.assert_not_called()

    def test_B_a_quiet_lane_whose_builder_never_returned_gets_a_pilot_started_by_the_land(self):
        # T-6966, the observable: the land starts a pilot for the finished lane (no hold note of "not reviewed")
        got, sp = self.ask()
        self.assertEqual(got, (" [lane pilot: asked]", True))
        sp.assert_called_once()


class RegistryNoConflict(TrainCase):
    """T-6304 (T-5513 part 2): two lanes that each add a CHANGELOG line and a MASTER.md and docs/map entry merge with no
    conflict: CHANGELOG by union, the map files by their key-aware driver. The lanes' second file is committed after
    lane() and accepted at its new tip, so the review hold sees the tip the train merges."""
    ATTRS = "CHANGELOG.md merge=union\nMASTER.md merge=sampo-map\ndocs/map/*.md merge=sampo-map\n"
    CL = "# Changelog\n\n## Unreleased\n\n- old line\n"
    MASTER = "# Map\n\n- `ops.py` ops [→ ops](docs/map/ops.md)\n"
    OPS = "# Ops\n\n- `ops.py`: does the work.\n"

    def setUp(self):
        super().setUp()
        self.base("CHANGELOG.md", self.CL)
        self.base("MASTER.md", self.MASTER)
        self.base("docs/map/ops.md", self.OPS)
        self.base(".gitattributes", self.ATTRS)

    def base(self, rel, text):
        os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", rel], check=True, capture_output=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", f"base: {rel}"], check=True, capture_output=True)

    def read(self, name):
        with open(os.path.join(self.repo, name)) as f:
            return f.read()

    def add(self, n, tid, rel, text):
        """The lane's second file: committed in its worktree, then accepted at the tip that now holds both."""
        path = os.path.join(self.tmp, f"lane{n}")
        os.makedirs(os.path.dirname(os.path.join(path, rel)), exist_ok=True)
        with open(os.path.join(path, rel), "w") as f:
            f.write(text)
        subprocess.run(["git", "-C", path, "add", rel], check=True, capture_output=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"lane {n}: {rel}"], check=True, capture_output=True)
        self.stamp_accepted(tid, path)

    def test_T6304_RegistryNoConflict_two_lanes_each_adding_a_changelog_line_and_map_entries_merge_clean(self):
        a = self.lane(1, "CHANGELOG.md", self.CL.replace("- old line", "- lane one line\n- old line"), reviewed=False)
        self.add(1, a, "MASTER.md", self.MASTER + "- `n1.py` lane one [→ ops](docs/map/ops.md)\n")
        self.add(1, a, "docs/map/ops.md", self.OPS + "- `m1.py`: lane one's module.\n")
        b = self.lane(2, "CHANGELOG.md", self.CL.replace("- old line", "- lane two line\n- old line"), reviewed=False)
        self.add(2, b, "MASTER.md", self.MASTER + "- `n2.py` lane two [→ ops](docs/map/ops.md)\n")
        self.add(2, b, "docs/map/ops.md", self.OPS + "- `m2.py`: lane two's module.\n")
        r = self.train(a, b)
        self.assertNotIn("left out", r.stdout)
        for tid in (a, b):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)
        self.assertIn("- lane one line", self.read("CHANGELOG.md"))
        self.assertIn("- lane two line", self.read("CHANGELOG.md"))
        self.assertIn("- `n1.py` lane one", self.read("MASTER.md"))
        self.assertIn("- `n2.py` lane two", self.read("MASTER.md"))
        self.assertIn("- `m1.py`: lane one's module.", self.read("docs/map/ops.md"))
        self.assertIn("- `m2.py`: lane two's module.", self.read("docs/map/ops.md"))
        self.assertEqual(self.git("ls-files", "-u"), "", "no unmerged path left behind")


class FinishCommitWaitsForTrain(ForemanTestCase):
    """T-6500: `sampo task finish --commit` makes its trunk commit only once a running train's lock is free (bounded by
    lanes.TRUNK_WAIT_S), so a commit never moves foreman/build under a train. The lock here is held by this test as a train
    holds it; the finish must not commit while it is held."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "T", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        with open(os.path.join(self.repo, "work.py"), "w") as f:
            f.write("x = 1\n")

    def head(self):
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def test_a_finish_commit_waits_for_a_held_train_lock_before_it_moves_trunk(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        before = self.head()
        out = []
        t = threading.Thread(target=lambda: out.append(self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "true",
                                                               "--commit", "Do it", check=False)))
        with lanes.train_lock(p, timeout=5):  # a train running: its lock held
            t.start()
            time.sleep(2)  # the finish is waiting, not committing
            self.assertEqual(self.head(), before, "trunk did not move while the train held its lock")
        t.join(timeout=120)
        self.assertFalse(t.is_alive())
        self.assertNotEqual(self.head(), before, out[0].stdout + out[0].stderr if out else "no finish output")

    def test_a_refused_trunk_commit_names_the_train_and_how_long_its_gate_ran(self):  # T-5307: the pid, lanes and gate age
        from sampo import bus
        p = c.find_project(self.repo)
        sleeper = subprocess.Popen(["sleep", "30"])  # stands for the running train's process (not in this test's chain)
        try:
            rec = {"proc": f"{bus.host_id()}|{sleeper.pid}|{bus._proc(sleeper.pid)[1]}", "pid": sleeper.pid,
                   "root": self.repo, "lanes": ["T-0009"], "at": time.time() - 120}
            os.makedirs(os.path.join(p.dir, "train"), exist_ok=True)
            with open(os.path.join(p.dir, "train", train.TRAIN_RUNNING), "w") as f:
                json.dump(rec, f)
            with lanes.train_lock(p, timeout=5), mock.patch.object(lanes, "TRUNK_WAIT_S", 0.3):
                with self.assertRaises(cli.UsageError) as cm:
                    with cli._trunk_turn(p):
                        pass
            msg = str(cm.exception)
            self.assertIn(f"pid {sleeper.pid}", msg)
            self.assertIn("T-0009", msg)
            self.assertRegex(msg, r"gate has run 1[0-9]{2}s")
        finally:
            sleeper.kill()
            sleeper.wait()

    def test_a_finish_commit_refuses_a_staged_file_the_task_did_not_change(self):  # T-3905: refused, never left staged
        with open(os.path.join(self.repo, "other.py"), "w") as f:  # staged before the focus: the task never changed it
            f.write("y = 2\n")
        subprocess.run(["git", "-C", self.repo, "add", "other.py"], check=True)
        self.fm("task", "new", "U", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        before = self.head()
        r = self.fm("task", "finish", "T-0002", "--audit", "self", "--run", "true", "--commit", "Do it", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("staged file(s) it didn't change", r.stdout + r.stderr)
        self.assertEqual(self.head(), before, "nothing was committed")

    def test_a_finish_commit_refuses_a_staged_file_another_task_touched(self):  # T-6620: theirs is refused too, never left staged
        p = c.find_project(self.repo)
        path = os.path.join(self.repo, "other.py")
        with open(path, "w") as f:
            f.write("y = 2\n")
        c.log_event(p, "touched", task="T-0002", data={"file": path})
        subprocess.run(["git", "-C", self.repo, "add", "other.py"], check=True)
        before = self.head()
        r = self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "true", "--commit", "Do it", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("staged file(s) it didn't change", r.stdout + r.stderr)
        self.assertEqual(self.head(), before, "nothing was committed")


class LeaseClashSkip(ForemanTestCase):
    """T-3178 (the train's side): a lane whose change lands in a symbol another lane's builder leases is left out, the same
    refusal lanes.merge makes; without the check _merge_in would merge it (the merge is the git call it never makes)."""

    IDENT, git, write, scratch = (AndonNeverLands.IDENT, AndonNeverLands.git, AndonNeverLands.write,
                                  AndonNeverLands.scratch)

    def test_train_admission_exempts_only_the_union_file_from_builder_leases(self):
        from sampo import bus
        wt = self.scratch({".gitattributes": "notes.md merge=union\n"}, lane={"notes.md": "one\n"})
        p = types.SimpleNamespace(root=wt, slug="sample")
        b = types.SimpleNamespace(id="T-2")
        leases, log, admitted = {}, [], set()
        bus._claim(leases, p, "other", "T-1", "notes.md", "*", 600, by="lane")
        with mock.patch.object(bus, "_leases", return_value=leases):
            self.assertFalse(train._lease_clashed(p, b, wt, "lane", log, admitted))
            self.assertEqual((admitted, log), ({"T-2"}, []))
            # Same change and lease, fresh admission on a trunk that merges the file as text.
            self.write(wt, ".gitattributes", "notes.md merge=text\n")
            admitted.clear()
            self.assertTrue(train._lease_clashed(p, b, wt, "lane", log, admitted))
            self.assertFalse(admitted)
            self.assertIn("notes.md::*", log[0][1])

    def test_a_clash_is_named_in_the_log_and_a_clean_lane_passes(self):
        from sampo import lanes as slanes
        b = types.SimpleNamespace(id="T-9")
        git = types.SimpleNamespace(returncode=0, stdout="mod.py\n", stderr="")
        log = []
        with mock.patch.object(train, "_git", return_value=git), \
                mock.patch.object(slanes, "functions_changed", return_value={"f"}), \
                mock.patch.object(slanes, "_lease_clashes", return_value=["mod.py::f"]):
            self.assertTrue(train._lease_clashed(object(), b, "wt", "tip", log))
        self.assertEqual(log[0][0], "T-9")
        with mock.patch.object(train, "_git", return_value=git), \
                mock.patch.object(slanes, "functions_changed", return_value={"f"}), \
                mock.patch.object(slanes, "_lease_clashes", return_value=[]):
            self.assertFalse(train._lease_clashed(object(), b, "wt", "tip", []))

    def test_merge_in_merges_nothing_from_a_clashing_lane(self):
        b = types.SimpleNamespace(id="T-9", title="t")
        with mock.patch.object(train, "_lease_clashed", return_value=True), mock.patch.object(train, "_git") as g:
            self.assertIsNone(train._merge_in("wt", b, "tip", [], p=object()))
        self.assertFalse(any("merge" in str(call) for call in g.call_args_list), g.call_args_list)


class TrunkTurnLock(ForemanTestCase):
    """T-6500, T-6620: `_trunk_turn` refuses a trunk commit that a train's lock outlasts (naming the wait) and lets the
    closing train's own commit through (its CLOSE_MARK names this process) without waiting on itself."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_a_trunk_turn_held_past_the_wait_is_refused(self):
        from sampo import lanes
        with mock.patch.object(lanes, "TRUNK_WAIT_S", 0.3), lanes.train_lock(self.p, timeout=5):
            with self.assertRaises(cli.UsageError) as ctx:
                with cli._trunk_turn(self.p):
                    self.fail("the trunk turn ran under a held train lock")
        self.assertIn("a train holds trunk", str(ctx.exception))

    def test_each_trunk_commit_of_a_release_waits_for_the_train(self):  # T-14434: only finish --commit was tested
        import ast
        from sampo import lanes, release
        with mock.patch.object(lanes, "TRUNK_WAIT_S", 0.3), lanes.train_lock(self.p, timeout=5):
            git = mock.Mock(return_value="an older commit\n")
            ctx = {"root": self.repo, "version": "9.9.9", "ui": "", "p": self.p, "state": {}}
            with mock.patch.object(release, "_git", git), self.assertRaisesRegex(cli.UsageError, "a train holds trunk"):
                release._commit(ctx)
        self.assertNotIn("commit", [a.args[1] for a in git.call_args_list], "nothing was committed under the train")
        # both commit sites (Sampo's own release and a project's) sit inside the turn
        with open(release.__file__, encoding="utf-8") as f:
            tree = ast.parse(f.read())

        def commits(node):
            return {n.lineno for n in ast.walk(node) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "_git"
                    and len(n.args) > 1 and getattr(n.args[1], "value", "") == "commit"}
        held = set().union(*(commits(n) for n in ast.walk(tree) if isinstance(n, ast.With)
                             and any(getattr(getattr(i.context_expr, "func", None), "id", "") == "_trunk_turn" for i in n.items)))
        self.assertGreaterEqual(len(held), 2)
        self.assertEqual(commits(tree), held, "a commit in release.py outside the trunk turn")

    def test_a_reused_pid_cannot_take_a_hand_closes_trunk_turn(self):
        from sampo import lanes, board
        mark = os.path.join(self.p.dir, "train", lanes.CLOSE_MARK)
        pid = os.getpid()
        with mock.patch.object(lanes, "TRUNK_WAIT_S", 0.1), lanes.train_lock_closing(self.p):
            self.assertTrue(lanes.hand_closing(self.p))
            with cli._trunk_turn(self.p):
                pass
            with open(mark) as f:
                self.assertEqual(f.read().split(), [str(pid), str(c.proc_ticks(pid))])
            with open(mark, "w") as f:
                f.write(f"{pid} {c.proc_ticks(pid) + 1}")
            self.assertFalse(lanes.hand_closing(self.p))
            self.assertTrue(board._train_runs(self.p))
            with self.assertRaises(cli.UsageError), cli._trunk_turn(self.p):
                self.fail("an old marker bypassed a live lock")

    def test_a_close_marked_with_this_pid_does_not_wait_on_its_own_lock(self):
        from sampo import lanes
        os.makedirs(os.path.join(self.p.dir, "train"), exist_ok=True)
        with open(os.path.join(self.p.dir, "train", lanes.CLOSE_MARK), "w") as f:
            f.write(str(os.getpid()))
        with mock.patch.object(lanes, "TRUNK_WAIT_S", 0.3), lanes.train_lock(self.p, timeout=5):
            with cli._trunk_turn(self.p):  # the close's own commit: no wait, no refusal
                pass


class SpendBudget(ForemanTestCase):
    """T-6504: a spend budget per (group, project, period) in dollars, checked before a paid launch; a launch over it
    waits and says why. The group is the ledger's feature (fix, review, builder...), the project the ledger's slug."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def ledger_row(self, feature, usd, day=None, project=None):
        import datetime
        row = {"ts": "x", "day": (day or datetime.date.today()).isoformat(), "feature": feature, "usd": usd, "runs": 1,
               "tokens": None, "project": self.p.slug if project is None else project, "detail": ""}
        with open(os.path.join(c.state_dir(), "spend.jsonl"), "a") as f:
            f.write(json.dumps(row) + "\n")

    def test_spend_budget_refuses_a_launch_over_the_cap_and_names_the_group_project_and_period(self):
        from sampo import budget
        budget.set_spend("fix", 1.0, project=self.p.slug, period="day")
        self.ledger_row("fix", 0.9)
        why = budget.spend_refusal("fix", self.p.slug, 0.2)
        self.assertIn("fix in " + self.p.slug, why)
        self.assertIn("$0.90 of its $1.00 day cap", why)
        self.assertIn("waits", why)
        self.assertIn("sampo budget set --group fix --of-project", why, "the way to raise it is named")

    def test_spend_budget_lets_a_launch_that_fits_through(self):
        from sampo import budget
        budget.set_spend("fix", 1.0, project=self.p.slug, period="day")
        self.ledger_row("fix", 0.5)
        self.assertEqual(budget.spend_refusal("fix", self.p.slug, 0.2), "")

    def test_spend_budget_counts_only_its_own_group_and_project(self):
        from sampo import budget
        budget.set_spend("fix", 1.0, project=self.p.slug, period="day")
        self.ledger_row("review", 5.0)  # another group
        self.ledger_row("fix", 5.0, project="other-project")  # another project
        self.assertEqual(budget.spend_refusal("fix", self.p.slug, 0.2), "")
        self.assertEqual(budget.spend_refusal("review", self.p.slug, 0.2), "", "no review budget is set")

    def test_spend_budget_with_no_project_sums_every_project(self):
        from sampo import budget
        budget.set_spend("fix", 1.0, project="", period="day")  # all projects
        self.ledger_row("fix", 0.7, project="a-project")
        self.ledger_row("fix", 0.4, project="b-project")
        self.assertIn("all projects", budget.spend_refusal("fix", "a-project", 0.1))

    def test_spend_budget_period_counts_only_the_rows_inside_it(self):
        import datetime
        from sampo import budget
        old = datetime.date.today() - datetime.timedelta(days=40)  # before this week, this month and today
        budget.set_spend("fix", 1.0, project=self.p.slug, period="week")
        budget.set_spend("fix", 1.0, project=self.p.slug, period="month")
        self.ledger_row("fix", 5.0, day=old)
        self.assertEqual(budget.spend_refusal("fix", self.p.slug, 0.2), "", "a row 40 days back is in no period")
        self.ledger_row("fix", 0.95)  # today: in the day, week and month periods
        why = budget.spend_refusal("fix", self.p.slug, 0.2)
        self.assertIn("week cap", why, "the first budget over its cap is named")

    def test_spend_budget_is_set_and_listed_from_the_cli(self):
        self.fm("budget", "set", "--group", "fix", "--of-project", self.p.slug, "--period", "week", "--usd", "20")
        shown = self.fm("budget").stdout
        self.assertIn("fix in " + self.p.slug, shown)
        self.assertIn("$20.00 week", shown)
        bad = self.fm("budget", "set", "--group", "fix", "--period", "year", "--usd", "5", check=False)
        self.assertNotEqual(bad.returncode, 0, "a period is day, week or month")

    def test_spend_budget_stops_a_fix_session_with_its_reason(self):
        from sampo import budget, lanepilot
        budget.set_spend("fix", 0.5, project=self.p.slug, period="day")
        self.ledger_row("fix", 0.5)
        why = lanepilot._fix_refusal(self.p)
        self.assertIn("fix in " + self.p.slug, why, "the fix launch waits and names the budget")

    def test_spend_budget_stops_a_headless_builder_whose_estimate_would_pass_the_cap(self):
        from sampo import budget, lanes
        budget.set_spend("builder", 1.0, project=self.p.slug, period="day")
        self.ledger_row("builder", 0.99)  # one recent run at 0.99: the next run's estimate (0.99) passes the cap
        with self.assertRaises(c.PolicyError) as got:  # the launch itself refuses before any process starts
            lanes._headless_spawn(self.p, None, "", "")
        self.assertIn("builder in " + self.p.slug, str(got.exception), "the launch waits and names the budget")

    def test_spend_budget_counts_every_row_of_the_period_not_the_newest_20000(self):
        from sampo import budget
        budget.set_spend("fix", 1.0, project=self.p.slug, period="day")
        self.ledger_row("fix", 0.9)  # the row sits before the newest 20,000 lines once these filler rows follow it
        filler = {"ts": "x", "day": self.today(), "feature": "other", "usd": 0, "runs": 0, "tokens": None,
                  "project": None, "detail": ""}
        with open(os.path.join(c.state_dir(), "spend.jsonl"), "a") as f:
            f.write((json.dumps(filler) + "\n") * 20001)
        self.assertIn("$0.90", budget.spend_refusal("fix", self.p.slug, 0.2))

    def today(self):
        import datetime
        return datetime.date.today().isoformat()


class PipelineCanary(TrainCase):
    """T-7160: the merge-time canary for the pipeline's own modules (serve, lanes, lanepilot, train, board). A fixture
    repo goes through the lane flow end to end: the brief (task new), the stub builder's return (a commit), the stub
    review (the accepted stamp), the land (lane train) and the count check. plugin/tests/test_canary.py imports this
    class into a repo-shape module, so the merge-time shape run (core.REPO_SHAPE) runs it and refuses a merge whose
    counts are wrong."""
    NAMES = ("canary_a.txt", "canary_b.txt")

    def landed(self):
        return [n for n in self.NAMES if os.path.exists(os.path.join(self.repo, n))]

    def live_train(self, *ids, check=True):
        self.fm("lane", "mode", "live")
        return self.train(*ids, check=check, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})

    def test_canary_lands_every_reviewed_lane_and_the_count_matches_the_lanes_made(self):
        ids = [self.lane(1, self.NAMES[0]), self.lane(2, self.NAMES[1])]
        r = self.live_train(*ids)
        self.assertEqual(self.landed(), list(self.NAMES), f"every lane made lands once: {r.stdout}{r.stderr}")
        self.assertEqual(len(self.landed()), len(ids), "the count of merges equals the count of lanes made")

    def test_canary_refuses_to_merge_a_lane_its_review_does_not_cover(self):
        ids = [self.lane(1, self.NAMES[0]), self.lane(2, self.NAMES[1], reviewed=False)]
        self.live_train(*ids, check=False)
        self.assertEqual(self.landed(), [self.NAMES[0]], "the unreviewed lane is held out, so the count is one short")

    def test_canary_planning_pass_scopes_a_queued_task_in_a_disposable_copy(self):  # T-7160: the stub planner, no model call
        from sampo import serve
        copy = os.path.join(self.tmp, "copy")
        subprocess.run(["git", "clone", "-q", self.repo, copy], check=True, capture_output=True)
        self.fm("init", cwd=copy)
        with open(os.path.join(copy, "src_app.py"), "w") as f:
            f.write("print(1)\n")
        subprocess.run(["git", "-C", copy, "add", "src_app.py"], check=True)
        subprocess.run(["git", "-C", copy, "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit",
                        "-qm", "app"], check=True, capture_output=True)
        p = c.find_project(copy)
        tid = first(self.fm("task", "new", "Plan the app", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                            "--step", "s", "--json", cwd=copy).stdout)["id"]

        def ask(prompt):
            return json.dumps({"plans": [{"id": tid, "scope": ["src_app.py"], "verify": ["true"]}]})
        gaps = serve.plan_heads(p, [c.find_brief(p, tid)], ask=ask)
        scoped = [t for t, gap in gaps.items() if gap == ""]
        self.assertGreater(len(scoped), 0, f"the planning pass scoped no task: {gaps}")
        self.assertEqual(c.find_brief(p, tid).meta.get("scope"), ["src_app.py"])

    def test_canary_takes_back_an_orphaned_lane_whose_builder_died_with_work(self):  # T-7160: resumed, not left for lost
        from sampo import bus, serve
        tid = self.lane(3, self.NAMES[0], reviewed=False)
        path = os.path.join(self.tmp, "lane3")
        with open(os.path.join(path, "unfinished.txt"), "w") as f:
            f.write("half done\n")  # uncommitted work: the builder died before its commit
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(status="active", builder=c.now(), builder_proc=f"{bus.host_id()}|999999999|1", run_kept=path)
        c.save_brief(p, b)
        taken = serve._kept_lanes(p, set())
        self.assertEqual([(x.id, lane) for x, lane in taken], [(tid, path)], "the orphaned lane was not taken back")
        self.assertTrue(os.path.isfile(os.path.join(path, "unfinished.txt")), "the take-back removed the work")


class BlockedTrain(TrainCase):
    def block(self, p, tid):
        cli.mutate(p, tid, lambda b: b.meta.update(status="blocked"), "test_block")

    def test_blocked_approved_tip_cannot_be_admitted_by_cached_or_explicit_trains(self):
        tid = self.lane(1, "blocked.txt")
        p = c.find_project(self.repo)
        self.block(p, tid)
        b = c.find_brief(p, tid)
        before = self.git("rev-parse", "HEAD")
        tip = self.git("rev-parse", b.meta["lane_branch"])
        with self.subTest(path="autotrain"):
            self.assertNotIn(tid, lanes.awaiting_merge(p, [b], quiet_min=0, fresh=True))
        with self.subTest(path="live hold"):
            self.assertIn("blocked", train._lane_hold(p, b, tip, self.repo) or "")
        with self.subTest(path="review waiver"):
            self.assertIn("blocked", lanes.land_holds(p, b, self.repo, tip, review=False))
        with self.assertRaisesRegex(c.PolicyError, "blocked"):
            train._run(p, self.repo, [tid], judged={tid: tip})
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertFalse(os.path.exists(self.runs))

    def test_a_block_after_postmerge_wait_aborts_the_gated_train(self):
        tid = self.lane(1, "late.txt")
        p = c.find_project(self.repo)
        before = self.git("rev-parse", "HEAD")
        with mock.patch.object(train, "pm_wait", side_effect=lambda *a, **kw: self.block(p, tid)), \
                self.assertRaisesRegex(c.PolicyError, "blocked"):
            train._run(p, self.repo, [tid])
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertNotIn("merged", c.find_brief(p, tid).meta.get("lane_stop", ""))
        self.assertEqual(c.find_brief(p, tid).status, "blocked")

    def test_a_block_while_waiting_for_publication_cannot_move_trunk(self):
        tid = self.lane(1, "last.txt")
        p = c.find_project(self.repo)
        prior = c.find_brief(p, tid)
        before = self.git("rev-parse", "HEAD")
        acquire = train.publication_lock

        def intervene(*args, **kwargs):
            self.block(p, tid)
            return acquire(*args, **kwargs)

        with mock.patch.object(train, "publication_lock", side_effect=intervene), \
                self.assertRaisesRegex(c.PolicyError, "blocked"):
            train._run(p, self.repo, [tid])
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertNotIn("merged", c.find_brief(p, tid).meta.get("lane_stop", ""))
        self.assertEqual(c.find_brief(p, tid).status, "blocked")
        after = c.find_brief(p, tid)
        for key in ("base", "base_tree", "paused_tree", "lane_stop"):
            self.assertEqual(after.meta.get(key), prior.meta.get(key), key)


class FastForwardMoment(TrainCase):
    """T-7441 (T-5004 follow-up): _run returns the moment its fast-forward landed the lanes as merged_at, not the time
    the gate ran or the summary was written."""
    def test_run_returns_the_fast_forward_moment_as_merged_at(self):
        a = self.lane(1, "a.txt")
        p = c.find_project(self.repo)
        real, publication = train._fast_forward, train.publication_lock
        # Advance only the train's wall clock. Real lock contention and scheduler
        # delays can easily exceed a millisecond between publication and unlock.
        clock = mock.Mock(wraps=time)
        clock.time.return_value = round(time.time(), 3)
        landed = clock.time.return_value + 10

        @contextlib.contextmanager
        def lock(*args, **kwargs):
            with publication(*args, **kwargs):
                yield
            clock.time.return_value = landed + 10

        def stamped(main, tip):
            out = real(main, tip)
            clock.time.return_value = landed
            return out

        with mock.patch.object(train, "time", clock), mock.patch.object(train, "publication_lock", lock), \
                mock.patch.object(train, "_fast_forward", side_effect=stamped) as fast_forward:
            got = train._run(p, self.repo, [a])
        self.assertEqual(got["merged"], [a])
        fast_forward.assert_called_once()
        self.assertEqual(clock.time.return_value, landed + 10)
        self.assertEqual(got["merged_at"], round(landed, 3), "stamp the successful return before releasing publication")

    def test_the_wall_waits_from_the_merge_marks_to_the_records(self):
        from sampo import cli
        a, held =self.lane(1, "a.txt"), []

        def seen(name, real):
            def call(*args, **kwargs):
                if name == "fast-forward" or (name in args and "'train':" in repr((args, kwargs))):  # the train's own row, no gate's
                    held.append((name, train._PUBLISH.depth))
                return real(*args, **kwargs)
            return call
        with mock.patch.object(cli, "mutate", seen("lane_merge", cli.mutate)), \
                mock.patch.object(train, "_fast_forward", seen("fast-forward", train._fast_forward)), \
                mock.patch.object(c, "log_event", seen("check_run", c.log_event)):  # written after each merge's record
            got = train._run(c.find_project(self.repo), self.repo, [a], defer_verify=True)
        self.assertEqual(got["merged"], [a])
        self.assertEqual(held, [("lane_merge", 1), ("fast-forward", 1), ("check_run", 1)])
        self.assertEqual(train._PUBLISH.depth, 0)

    def test_a_fast_forward_that_moved_trunk_and_then_said_no_is_a_landing(self):
        a, real = self.lane(1, "a.txt"), train._fast_forward

        def cut(main, tip):
            real(main, tip)
            return subprocess.CompletedProcess([], 124, "", "timed out"), ""
        with mock.patch.object(train, "_fast_forward", cut):
            got = train._run(c.find_project(self.repo), self.repo, [a])
        self.assertEqual((got["merged"], got["tip"]), ([a], self.git("rev-parse", "HEAD").strip()))
        self.assertTrue(got["merged_at"])
        self.assertTrue(c.find_brief(c.find_project(self.repo), a).meta["lane_stop"].startswith("merged"))


class ParkRejudgesNewTip(TrainCase):
    def test_a_refused_merge_records_the_tip_it_judged_so_a_fix_committed_after_is_not_parked(self):
        """T-4840: a park records the tip its gate judged (lane_stop_tip). The single-lane merge's refusals carried no
        tip, so parked() fell back to the commit date against the park time: a fix committed while the gate judged the
        older sha (dated before the park) stayed parked forever and land --first called it 'still building'."""
        from sampo import lanes
        tid = self.lane(1, "BREAK", when=OLD)
        self.fm("lane", "merge", tid, check=False)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        judged = self.git("rev-parse", "HEAD", cwd=b.meta["lane"])
        self.assertEqual(b.meta.get("lane_stop_tip"), judged, b.meta)
        self.assertTrue(lanes.parked(b), "the tip it judged stays parked")
        path = b.meta["lane"]
        self.git("rm", "-q", "BREAK", cwd=path)
        subprocess.run(["git", "-C", path, "commit", "-qm", "fix"], check=True, capture_output=True,
                       env=dict(os.environ, GIT_AUTHOR_DATE=OLD, GIT_COMMITTER_DATE=OLD))
        self.assertFalse(lanes.parked(c.find_brief(p, tid)), "a fix committed after the judged tip waits on a merge again")


class UrgentRank(ForemanTestCase):
    """T-7575: urgent ranks against planned work too. An unplanned urgent capture is the next action ahead of a planned
    normal task (the T-4201 ask rule's precedent); the runner never takes it otherwise, so it waited days."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def capture(self, text, *flags):
        return json.loads(self.fm("capture", text, "--json", "--source", "discovered", *flags).stdout)["id"]

    def plan(self, tid):
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "planned"
        c.save_brief(self.p, b, touch=False)

    def offered(self):
        b, _, _ = c._next_for(c.find_project(self.repo))
        return b.id if b else None

    def test_urgent_rank_an_unplanned_urgent_capture_comes_before_planned_normal_work(self):
        self.plan(self.capture("FIX: a planned normal fix", "--type", "FIX", "--tier", "S"))
        urgent = self.capture("FIX: the gates are red on main", "--urgent")
        self.assertEqual(self.offered(), urgent)

    def test_urgent_rank_a_planned_urgent_task_leads_a_planned_normal_one(self):
        self.plan(self.capture("FIX: a planned normal fix", "--type", "FIX", "--tier", "S"))
        urgent = self.capture("FIX: a planned urgent fix", "--urgent")
        self.plan(urgent)
        self.assertEqual(self.offered(), urgent)

    def test_urgent_rank_a_task_the_user_asked_for_stays_first_over_an_unplanned_urgent(self):
        ask = self.capture("FIX: the user asked for this fix")
        self.capture("FIX: the gates are red on main", "--urgent")
        link = {"id": "K-AAAAAA", "said": 2, "opened": "2026-12-01T10:00:00Z", "text": "fix it"}
        b, _, _ = c._next_for(c.find_project(self.repo), concerns={ask: link})
        self.assertEqual(b.id, ask, "the T-8428 urgent override does not take the task the user's ask picked")


class RepeatCheckSpread(ForemanTestCase):
    """T-7576: a repeat counts by its reason's first clause with the shas and the parenthesised or bracketed lists
    (lane tips, lens names) dropped, so failures whose reasons differ only in those still raise the one andon."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def seed(self, why):
        c.log_event(self.p, "pilot_done", task="T-0001",
                    data={"outcome": "exception", "rounds": 0, "why": why, "seconds": 1.0})
        return c.repeat_check(self.p, "pilot")

    def test_repeat_check_tip_moved_with_a_new_sha_each_time_is_one_repeat(self):
        for sha in ("3f2a9c1", "8b7d0e2", "c41f0aa"):
            self.seed(f"tip moved during review (lane was at {sha}, now 9d8e7f6)")
        andons = c.repeat_andons(self.p)
        self.assertEqual(len(andons), 1, andons)
        self.assertIn("tip moved during review", andons[0])
        self.assertNotIn("3f2a9c1", andons[0])

    def test_repeat_check_lens_lists_do_not_split_a_repeat(self):
        for why in ("changes needed: intent, adversary", "changes needed (lenses: edge, intent)",
                    "changes needed [adversary, edge]"):
            self.seed(why)
        andons = c.repeat_andons(self.p)
        self.assertEqual(len(andons), 1, andons)
        self.assertIn("changes needed", andons[0])

    def test_repeat_check_a_reason_that_is_only_a_list_or_a_sha_still_repeats(self):
        for why in ("(no reason)", "(no reason)", "(no reason)"):
            self.seed(why)
        andons = c.repeat_andons(self.p)
        self.assertEqual(len(andons), 1, andons)
        self.assertIn("(no reason)", andons[0])

    def test_repeat_check_a_reason_that_is_only_a_sha_still_repeats(self):
        for why in ("3f2a9c1", "3f2a9c1", "3f2a9c1"):
            self.seed(why)
        andons = c.repeat_andons(self.p)
        self.assertEqual(len(andons), 1, andons)
        self.assertIn("3f2a9c1", andons[0])

    def test_repeat_reason_a_deeply_nested_why_is_bounded_and_fast(self):
        import time
        started = time.monotonic()
        c.repeat_reason("(" * 50000 + ")" * 50000 + ": tail")
        self.assertLess(time.monotonic() - started, 2.0)

    def test_repeat_check_two_spread_repeats_and_a_different_reason_raise_nothing(self):
        self.seed("tip moved during review (lane was at 3f2a9c1, now 8b7d0e2)")
        self.seed("tip moved during review (lane was at c41f0aa, now 9d8e7f6)")
        self.seed("changes needed: intent")
        self.assertEqual(c.repeat_andons(self.p), [])


class ParallelBlame(TrainCase):
    """T-10486: a red repo-shape check of a merged train probes every lane alone (the base plus that lane) for the red
    classes, all at once in scratch trees of their own, and parks exactly the lanes red alone; the rest is judged in one
    rebuild. A red that no lane shows alone (a pair, a budget) falls back to the prefix halving. 2026-12-03: three
    culprits on a 72-lane train cost about 50 min by halving, one culprit a round of about 7 rebuilds."""
    IDS = list("abcdef")

    def harness(self, red_alone=(), pair=(), cut=(), boom=None, hold=0.0):
        """(shape, alone, calls): `shape(subset)` is red when it holds a red-alone lane or both of `pair`; `alone(id)` is red
        for a red-alone lane (cut: no verdict). `calls` records the subsets judged, the lanes probed alone and the peak
        number of probes running at once."""
        calls = types.SimpleNamespace(shape=[], alone=[], now=0, peak=0, lock=threading.Lock())

        def shape(sel, fresh=False):
            calls.shape.append(list(sel))
            bad = bool(set(sel) & set(red_alone)) or (bool(pair) and set(pair) <= set(sel))
            return train.ShapeVerdict("red", "test_docs.Cls", ids=("test_docs.Cls.t",)) if bad else train.ShapeVerdict("green")

        def alone(i):
            with calls.lock:
                calls.alone.append(i)
                calls.now += 1
                calls.peak = max(calls.peak, calls.now)
            try:
                time.sleep(hold)
                if boom:
                    raise boom
                if i in cut:
                    return train.ShapeVerdict("cut", "no tree")
                return train.ShapeVerdict("red", "test_docs.Cls", ids=("test_docs.Cls.t",)) if i in red_alone else train.ShapeVerdict("green")
            finally:
                with calls.lock:
                    calls.now -= 1
        return shape, alone, calls

    def test_two_red_alone_of_six_are_parked_in_one_round_and_the_rest_judged_in_one_rebuild(self):
        shape, alone, calls = self.harness(red_alone={"b", "e"}, hold=0.05)
        got = train._shape_cull(self.IDS, shape, alone=alone, jobs=3)
        self.assertEqual(sorted(got), ["b", "e"])
        self.assertEqual(sorted(calls.alone), self.IDS, "every lane is probed alone, once")
        self.assertEqual(calls.shape, [["a", "c", "d", "f"]], "one rebuild: the lanes not red alone, together")
        self.assertGreaterEqual(calls.peak, 2, "the probes ran at once")
        self.assertLessEqual(calls.peak, 3, "and no more than the jobs allow")
        self.assertIn("test_docs.Cls", got["b"][0])
        self.assertEqual(got["e"][1], "test_docs.Cls")

    def test_without_the_probe_the_halving_runs_as_before(self):
        shape, _, calls = self.harness(red_alone={"b", "e"})
        got = train._shape_cull(self.IDS, shape)
        self.assertEqual(sorted(got), ["b", "e"])
        self.assertGreater(len(calls.shape), 3, "halving: a run per step, more than the one rebuild")

    def test_a_red_no_lane_shows_alone_falls_back_to_halving(self):
        shape, alone, calls = self.harness(pair={"c", "d"})
        got = train._shape_cull(self.IDS, shape, alone=alone, jobs=4)
        self.assertEqual(sorted(got), ["c", "d"], "the pair, found by halving")
        self.assertEqual(sorted(calls.alone), self.IDS)
        self.assertEqual(calls.shape[0], self.IDS, "the whole batch judged first, no lane parked by a probe")
        self.assertGreater(len(calls.shape), 1)

    def test_a_lane_red_alone_leaves_the_halving_only_the_rest(self):
        shape, alone, calls = self.harness(red_alone={"b"}, pair={"d", "e"})
        got = train._shape_cull(self.IDS, shape, alone=alone, jobs=4)
        self.assertEqual(sorted(got), ["b", "d", "e"])
        self.assertFalse([s for s in calls.shape if "b" in s], f"the lane red alone is in no later run: {calls.shape}")

    def test_a_probe_with_no_verdict_parks_nothing_and_leaves_the_lane_to_halving(self):
        shape, alone, calls = self.harness(red_alone={"b"}, cut={"b"})
        got = train._shape_cull(self.IDS, shape, alone=alone, jobs=4)
        self.assertEqual(sorted(got), ["b"], "the halving still finds it")
        self.assertEqual(calls.shape[0], self.IDS)

    def test_a_probe_that_breaks_is_no_verdict_but_a_policy_error_stops_the_cull(self):
        shape, alone, _ = self.harness(red_alone={"b"}, boom=RuntimeError("tree"))
        self.assertEqual(sorted(train._shape_cull(self.IDS, shape, alone=alone, jobs=2)), ["b"])
        shape, alone, _ = self.harness(red_alone={"b"}, boom=c.PolicyError("trunk moved"))
        with self.assertRaises(c.PolicyError):
            train._shape_cull(self.IDS, shape, alone=alone, jobs=2)

    def test_a_class_red_alone_in_every_lane_is_still_judged_on_the_base(self):
        # T-5880 holds: 16 of 16 lanes red for one class is a flake or the base's, never 16 culprits
        shape, alone, calls = self.harness(red_alone=set(self.IDS))
        notes, asked = [], []
        got = train._shape_cull(self.IDS, shape, alone=alone, jobs=4, notes=notes,
                                base_rerun=lambda k: asked.append(k) or train.ShapeVerdict("red", k, ids=(f"{k}.t",)))
        self.assertEqual(got, {}, "no lane parked for a class the base is red on")
        self.assertEqual(asked, ["test_docs.Cls"])
        self.assertEqual(notes, [("test_docs.Cls", "red", 6)])
        self.assertEqual(calls.shape, [self.IDS], "every lane parked by a probe: only the batch's own verdict is read again")

    def test_the_jobs_are_seventy_percent_of_the_free_cpus_at_least_one_at_most_the_lanes(self):
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=4,cpus=16"}):
            self.assertEqual(train._alone_jobs(72), 8, "12 free CPUs, 70%")
            self.assertEqual(train._alone_jobs(3), 3, "never more than the lanes")
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=40,cpus=16"}):
            self.assertEqual(train._alone_jobs(72), 1, "a loaded host still gets one")

    def test_a_class_known_to_be_no_lanes_is_no_reason_to_park_a_lane_red_alone_on_it(self):
        # T-10409 holds for the probe too: a class red on trunk, a known flake, is dropped from the alone verdicts
        shape, alone, calls = self.harness(red_alone={"b", "e"})
        got = train._shape_cull(self.IDS, shape, alone=alone, jobs=3,
                                known=lambda names: {n: "a known flake" for n in names if n == "test_docs.Cls"})
        self.assertEqual(got, {})
        self.assertEqual(calls.shape, [self.IDS], "the whole batch judged once, green for the known class")

    def test_the_probe_pass_stops_starting_probes_once_the_cull_s_seconds_are_spent(self):
        shape, alone, calls = self.harness(red_alone={"b"}, hold=0.2)
        got = train._shape_cull(self.IDS, shape, alone=alone, jobs=1, budget=0.3)
        self.assertLess(len(calls.alone), len(self.IDS), "the lanes after the budget were never probed alone")
        self.assertEqual(sorted(got), ["b"] if "b" in calls.alone else [], "the halving is bounded by the same cap")

    def test_the_live_probe_gets_each_lane_a_scratch_tree_of_its_own_and_removes_it(self):
        log = self.runner()
        ids = [self.lane(1, "a.txt"), self.lane(2, "RED.txt")]
        r = self.train(*ids, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")), r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "RED.txt")), r.stdout + r.stderr)
        with open(log) as f:
            probed = [line for line in f.read().splitlines() if line.strip() == "test_docs::Cls"]
        self.assertGreaterEqual(len(probed), 2, "each of the two lanes was probed alone")
        listed = self.git("worktree", "list", "--porcelain")
        self.assertNotIn("sampo-alone-", listed, "no probe tree is left registered")

    def runner(self):
        """A live project whose stand-in shape runner is red on test_docs.Cls when RED.txt or RED2.txt is in the tree
        (a run naming classes runs only those); returns the log of each run's arguments."""
        self.fm("lane", "mode", "live")
        log = os.path.join(self.tmp, "shape-args")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("import os, sys\n"
                    "args = sys.argv[1:]\n"
                    "if '--last' in args or '--known-red' in args:\n    sys.exit(3)\n"
                    f"open({log!r}, 'a').write(' '.join(args) + '\\n')\n"
                    "want = not any('::' in a for a in args) or 'test_docs::Cls' in args\n"
                    "red = want and any(os.path.exists(n) for n in ('RED.txt', 'RED2.txt'))\n"
                    "if red:\n    print('  failed class: test_docs.Cls')\n"
                    "sys.exit(1 if red else 0)\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo tree with its runner")
        return log

    def test_a_live_train_parks_both_red_lanes_of_six_and_lands_the_rest(self):
        log = self.runner()
        full = list(c.repo_shape_modules())
        ids = [self.lane(1, "a.txt"), self.lane(2, "RED.txt"), self.lane(3, "b.txt"), self.lane(4, "c.txt"),
               self.lane(5, "RED2.txt"), self.lane(6, "d.txt")]
        r = self.train(*ids, env={"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"})
        out = r.stdout + r.stderr
        for name in ("a.txt", "b.txt", "c.txt", "d.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, name)), f"{name} landed: {out}")
        for name in ("RED.txt", "RED2.txt"):
            self.assertFalse(os.path.exists(os.path.join(self.repo, name)), f"{name} parked: {out}")
        self.assertRegex(out, rf"left out {ids[1]}: .*test_docs.Cls")
        self.assertRegex(out, rf"left out {ids[4]}: .*test_docs.Cls")
        with open(log) as f:
            runs = [line.split() for line in f.read().splitlines()]
        narrow = [x for x in runs if x != full]
        self.assertTrue(all(x == ["test_docs::Cls"] for x in narrow), f"subset trees run only the red class: {narrow}")
        self.assertEqual(len(runs) - len(narrow), 3, f"whole runs: the batch, the base, the kept build once: {runs}")
        # six probes alone, the rest once, the parked lanes' class on the base once: halving took a run a step per culprit
        self.assertLessEqual(len(narrow), 8, f"one round: {narrow}")


class CleanFirst(TrainCase):
    """T-10474: a train merges its conflict-free lanes first: a lane that clashes with an earlier lane of the same train waits
    for the next train (logged, never parked) when at least CLEAN_FIRST_MIN clean lanes remain, instead of a serial union
    proof; a lane that clashes with trunk alone keeps the union path."""
    F = "plugin/tests/test_thing.py"
    BASE = Train.TBASE

    @staticmethod
    def cls(name):
        return Train.tcls(name, "True")

    def base_file(self):
        full = os.path.join(self.repo, self.F)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(self.BASE)
        self.git("add", self.F)
        self.git("commit", "-qm", "test file")

    def read(self):
        with open(os.path.join(self.repo, self.F)) as f:
            return f.read()

    def test_a_lane_clashing_with_an_earlier_lane_waits_for_the_next_train_when_four_clean_lanes_remain(self):
        self.base_file()
        a = self.lane(1, self.F, self.BASE + self.cls("LaneOne"))
        b = self.lane(2, self.F, self.BASE + self.cls("LaneTwo"))  # clashes with A alone: both append at one spot
        rest = [self.lane(n, f"file{n}.txt") for n in (3, 4, 5)]
        r = self.train(a, b, *rest)
        for tid in (a, *rest):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)
        self.assertFalse(str(self.meta(b).get("lane_stop") or "").startswith("merged"), r.stdout)
        self.assertIn(f"left out {b}: deferred to the next train", r.stdout)
        self.assertNotIn("keeping both sides", r.stdout)  # no union ran
        self.assertEqual(self.read(), self.BASE + self.cls("LaneOne"))
        self.assertFalse(self.meta(b).get("parked"), "a deferral parks nothing")
        r2 = self.train(b)  # the next train: B now clashes with nothing earlier in its train
        self.assertTrue(self.meta(b)["lane_stop"].startswith("merged"), r2.stdout)

    def test_a_clashing_lane_stays_in_the_train_when_fewer_than_four_clean_lanes_remain(self):
        self.base_file()
        a = self.lane(1, self.F, self.BASE + self.cls("LaneOne"))
        b = self.lane(2, self.F, self.BASE + self.cls("LaneTwo"))
        c3 = self.lane(3, "file3.txt")
        r = self.train(a, b, c3)
        for tid in (a, b, c3):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)
        self.assertNotIn("deferred", r.stdout)
        self.assertEqual(self.read(), self.BASE + self.cls("LaneOne") + self.cls("LaneTwo"))

    def test_a_lane_clashing_with_trunk_alone_still_takes_the_union_path(self):
        self.base_file()
        t = self.lane(1, self.F, self.BASE + self.cls("TrunkLane"))  # branched before trunk moves
        with open(os.path.join(self.repo, self.F), "w") as f:
            f.write(self.BASE + self.cls("OnTrunk"))
        self.git("add", self.F)
        self.git("commit", "-qm", "trunk appends")
        rest = [self.lane(n, f"file{n}.txt") for n in (2, 3, 4, 5)]
        r = self.train(t, *rest)
        for tid in (t, *rest):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)
        self.assertNotIn("deferred", r.stdout)
        self.assertIn(f"merged {t} keeping both sides' added lines in {self.F}", r.stdout)

    def test_the_clean_lanes_merge_before_a_lane_that_clashes_with_trunk(self):
        self.base_file()
        t = self.lane(1, self.F, self.BASE + self.cls("TrunkLane"))
        with open(os.path.join(self.repo, self.F), "w") as f:
            f.write(self.BASE + self.cls("OnTrunk"))
        self.git("add", self.F)
        self.git("commit", "-qm", "trunk appends")
        rest = [self.lane(n, f"file{n}.txt") for n in (2, 3, 4, 5)]
        self.train(t, *rest)
        order = self.git("log", "--first-parent", "--format=%s", "--reverse", "-n", "5").splitlines()
        self.assertEqual([s.split(":")[0] for s in order], [f"Merge {x}" for x in (*rest, t)],
                         "the lane that clashes with trunk merges after the clean ones")


    def cands(self, *ids):
        p = c.find_project(self.repo)
        out = []
        for tid in ids:
            b = c.find_brief(p, tid)
            out.append((b, self.git("rev-parse", b.meta["lane_branch"] if b.meta.get("lane_branch") else f"foreman/{tid}")))
        return out

    def test_clean_first_orders_by_simulation_and_a_simulation_that_cannot_say_changes_nothing(self):
        self.base_file()
        a = self.lane(1, self.F, self.BASE + self.cls("LaneOne"))
        b = self.lane(2, self.F, self.BASE + self.cls("LaneTwo"))
        rest = [self.lane(n, f"file{n}.txt") for n in (3, 4, 5)]
        base = self.git("rev-parse", "HEAD")
        want = self.cands(a, b, *rest)
        ordered, deferred = train._clean_first(self.repo, base, want)
        self.assertEqual([x.id for x, _ in ordered], [a, *rest])
        self.assertEqual([x.id for x, _ in deferred], [b])
        self.assertIn("deferred to the next train", deferred[0][1])
        with mock.patch.object(train.subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 1)):
            same, none = train._clean_first(self.repo, base, want)
        self.assertEqual(([x.id for x, _ in same], none), ([x.id for x, _ in want], []))
        with mock.patch.object(train, "CLEAN_FIRST_MIN", 5):  # too few clean lanes to spare a clash: B stays, after the clean ones
            kept, none = train._clean_first(self.repo, base, want)
        self.assertEqual(([x.id for x, _ in kept], none), ([a, *rest, b], []))


class Coupling(unittest.TestCase):
    """T-8999: lanes whose files co-change in the repo's history train in one batch (train._couple); the history reader is
    foresight.coupled over the pair counts of the last commits."""

    PAIRS = {("a.py", "b.py"), ("a.py", "d.py"), ("a.py", "CHANGELOG.md"), ("c.py", "CHANGELOG.md")}

    def setUp(self):
        from sampo import foresight
        self.foresight = foresight
        one, two = {}, {}
        for x, y in self.PAIRS:
            for f, g in ((x, y), (y, x)):
                one[f], two[(f, g)] = 6, 6
        p = mock.patch.object(foresight, "_pair_counts", return_value=(one, two))
        p.start()
        self.addCleanup(p.stop)

    def couple(self, ready, cut, files, only=None):
        from sampo import lane_overlap
        by = {t: mock.Mock(meta={"lane": t}) for t in ready}
        with mock.patch.object(c, "_git", return_value="base\n"), \
                mock.patch.object(lane_overlap, "facts", side_effect=lambda lane, base: {"files": files.get(lane, [])}):
            return train._couple("/nowhere", ready, cut, by, only=only)

    def test_coupling_puts_coupled_lanes_in_one_batch_and_the_uncoupled_one_stays_out(self):
        files = {"L1": ["a.py"], "L2": ["z.py"], "L3": ["b.py"]}
        self.assertEqual(self.couple(["L1", "L2", "L3"], 2, files), (["L1", "L3"], ["L2"]))

    def test_coupling_a_pair_that_does_not_fit_the_cap_moves_together(self):
        files = {"L1": ["z.py"], "L2": ["a.py"], "L3": ["b.py"], "L4": ["y.py"]}
        ids, rest = self.couple(["L1", "L2", "L3", "L4"], 2, files)
        self.assertEqual((ids, rest), (["L1", "L4"], ["L2", "L3"]))  # never L2 now and L3 later

    def test_coupling_a_deferred_group_cannot_return_as_a_smaller_pair(self):
        # A couples with B and D, which do not couple with each other. With two
        # slots left, reconsidering B as the lead used to take just A and B.
        files = {"Z": ["z.py"], "A": ["a.py"], "B": ["b.py"], "D": ["d.py"],
                 "X": ["x.py"], "Y": ["y.py"]}
        ids, rest = self.couple(list(files), 3, files)
        self.assertEqual((ids, rest), (["Z", "X", "Y"], ["A", "B", "D"]))
        self.assertEqual(self.couple(rest, 3, files), (["A", "B", "D"], []))

    def test_coupling_a_group_over_the_cut_trains_cut_sized_in_order(self):
        files = {"L1": ["a.py"], "L2": ["b.py"], "L3": ["b.py"], "L4": ["z.py"]}
        self.assertEqual(self.couple(["L1", "L2", "L3", "L4"], 2, files)[0], ["L1", "L2"])

    def test_coupling_leaves_a_batch_that_holds_every_lane_or_a_cut_of_one_alone(self):
        files = {"L1": ["a.py"], "L2": ["z.py"], "L3": ["b.py"]}
        self.assertEqual(self.couple(["L1", "L2", "L3"], 3, files), (["L1", "L2", "L3"], []))
        self.assertEqual(self.couple(["L1", "L2", "L3"], 1, files), (["L1"], ["L2", "L3"]))

    def test_coupling_never_pairs_hub_files_or_a_shared_file(self):
        files = {"L1": ["a.py"], "L2": ["z.py"], "L3": ["CHANGELOG.md"]}  # a.py goes with CHANGELOG.md in the history
        self.assertEqual(self.couple(["L1", "L2", "L3"], 2, files), (["L1", "L2"], ["L3"]))
        files = {"L1": ["a.py"], "L2": ["z.py"], "L3": ["a.py"]}  # the same file is lane_overlap's rule, not a pair
        self.assertEqual(self.couple(["L1", "L2", "L3"], 2, files), (["L1", "L2"], ["L3"]))

    def test_coupling_only_reads_the_lanes_it_is_given(self):
        files = {"L1": ["a.py"], "L2": ["z.py"], "L3": ["b.py"]}
        self.assertEqual(self.couple(["L1", "L2", "L3"], 2, files, only={"L1", "L2"}), (["L1", "L2"], ["L3"]))

    def test_coupling_with_a_git_that_cannot_answer_leaves_the_plain_cut(self):
        by = {t: mock.Mock(meta={"lane": t}) for t in ("L1", "L2", "L3")}
        with mock.patch.object(c, "_git", return_value=""):
            self.assertEqual(train._couple("/nowhere", ["L1", "L2", "L3"], 2, by), (["L1", "L2"], ["L3"]))


class CouplingHistory(unittest.TestCase):
    """T-8999: foresight.coupled over a real repository's history."""

    def test_coupling_reads_one_pinned_history_for_all_pairs_in_a_cut(self):
        from sampo import foresight, lane_overlap
        base = "a" * 40
        ready = [f"L{i}" for i in range(8)]
        by = {t: mock.Mock(meta={"lane": t}) for t in ready}

        def read_git(root, verb, *args, **kw):
            return base if verb == "rev-parse" else ""

        with mock.patch.dict(foresight._PAIRS, clear=True), mock.patch.object(c, "_git", side_effect=read_git) as git, \
                mock.patch.object(lane_overlap, "facts", side_effect=lambda t, b: {"files": [t + ".py"]}):
            self.assertEqual(train._couple("/nowhere", ready, 4, by), (ready[:4], ready[4:]))
        self.assertEqual([call.args[1] for call in git.call_args_list], ["rev-parse", "log"])
        self.assertIn(base, git.call_args_list[1].args)
        with mock.patch.object(c, "_git") as bad:
            self.assertFalse(foresight.coupled("/nowhere", ["a.py"], ["b.py"], head="--all"))
            bad.assert_not_called()

    def test_coupling_history_counts_commits_that_changed_files_together(self):
        import tempfile
        from sampo import foresight
        with tempfile.TemporaryDirectory() as d:
            def git(*a):
                subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True,
                               capture_output=True)
            git("init", "-q")
            for n in range(6):
                for f in ("a.py", "b.py", "CHANGELOG.md"):
                    with open(os.path.join(d, f), "w") as fh:
                        fh.write(f"{n}\n")
                git("add", "-A")
                git("commit", "-qm", f"c{n}")
            with open(os.path.join(d, "z.py"), "w") as fh:
                fh.write("1\n")
            git("add", "-A")
            git("commit", "-qm", "z")
            self.assertTrue(foresight.coupled(d, ["a.py"], ["b.py"]))
            self.assertFalse(foresight.coupled(d, ["a.py"], ["z.py"]))
            self.assertFalse(foresight.coupled(d, ["a.py"], ["CHANGELOG.md"]), "a hub file never couples")
            self.assertFalse(foresight.coupled(d, ["a.py"], ["a.py"]))


def _watch_row(n, seconds=1800, lanes=1, holds=0, gate=0, blame=0):
    return {"land": "L-1", "train": n, "lanes": [f"T-{n * 100 + i}" for i in range(lanes)],
            "seconds": seconds, "blame_s": blame, "stages": {"precheck": holds, "gate": gate}}


class LandWatch(unittest.TestCase):
    def test_last_three_trains_include_empty_trains_and_weight_by_wall_time(self):
        rows = [_watch_row(1, 20, 80), _watch_row(2, 200, 9), _watch_row(3, 2300, 0), _watch_row(4, 1100, 9)]
        self.assertIsNone(train.land_watch_read(rows[1:3]))
        w = train.land_watch_read(rows)
        self.assertEqual((w["rate"], w["stage"], w["file"]), (18.0, None, None))
        self.assertIn("under 24.8", w["why"])
        # 31 lanes / 1.25 hours is exactly the floor.
        at = [_watch_row(1, 1500, 10), _watch_row(2, 1500, 10), _watch_row(3, 1500, 11)]
        self.assertIsNone(train.land_watch_read(at))
        self.assertIsNone(train.land_watch_read([dict(row, seconds=1200) for row in at]))

    def test_separate_inclusive_gate_from_confirmation_and_apply_strict_budgets(self):
        self.assertIsNone(train.land_watch_read([_watch_row(1, holds=600, gate=1800, blame=600)]))
        for field, row in [("blame", _watch_row(1, gate=1800, blame=700)),
                           ("gate", _watch_row(1, gate=1800, blame=599)),
                           ("holds", _watch_row(1, holds=601))]:
            with self.subTest(stage=field):
                w = train.land_watch_read([row])
                self.assertEqual(w["stage"], field)
                self.assertIn("budget", w["why"])

    def test_report_longest_overrun_by_minutes_and_break_the_streak_on_a_fast_train(self):
        first = _watch_row(1, gate=1320)
        slow = _watch_row(2, holds=1020)
        last = _watch_row(3, gate=900, blame=840)
        w = train.land_watch_read([first, slow, last])
        self.assertEqual((w["stage"], w["minutes"]), ("blame", 14))
        title, body = w["file"]
        self.assertIn("gate", title)
        self.assertIn("22.0 min", title)
        self.assertIn("holds", body)
        self.assertIn("blame", body)
        self.assertIsNone(train.land_watch_read([first, slow, _watch_row(4), last])["file"])

    def test_ignore_corruption_and_duplicates_when_counting_distinct_trains(self):
        a, b, d = [_watch_row(i) for i in (1, 2, 3)]
        bad = [None, [], "x", {}, dict(a, train=True), dict(a, land={})]
        for value in (None, 1, "T-01", [False], [[]], ["T-1", "T-1"]):
            bad.append(dict(a, train=9, lanes=value))
        for value in (False, "6000", None, -1, float("nan"), float("inf"), 10**401):
            bad.extend([dict(a, train=9, seconds=value), dict(a, train=9, blame_s=value),
                        dict(a, train=9, stages={"gate": value})])
        for junk in bad:
            with self.subTest(bad=repr(junk)[:80]):
                self.assertIsNone(train.land_watch_read([a, b, b, junk]))
                self.assertEqual(train.land_watch_read([a, b, junk, d])["rate"], 2.0)
        self.assertIsNone(train.land_watch_read([a, b, dict(d, seconds=0)]))


class LandWatchCost(unittest.TestCase):
    def test_busy_ledger_counts_train_records_and_rejects_stale_or_missing_evidence(self):
        import tempfile
        with tempfile.TemporaryDirectory() as home:
            p = types.SimpleNamespace(dir=home)
            self.assertIsNone(train.land_watch(p, "L-1", 3))
            with open(os.path.join(home, "ledger.jsonl"), "w", encoding="utf8") as f:
                for n in range(1, 4):
                    print(json.dumps({"event": "land_train", "data": _watch_row(n, holds=840)}), file=f)
                f.write(('{"event": "focus", "data":{"text":"' + 'x' * 200 + '"}}\n') * 4000)
                f.write('{"event":"land_train", damaged\n')
                print(json.dumps({"event": "land_train", "data": dict(_watch_row(4), lanes=1)}), file=f)
            deny = AssertionError("the watch may only read the ledger")
            with mock.patch.object(subprocess, "Popen", side_effect=deny), mock.patch.object(train, "train", side_effect=deny):
                durations = []
                for _ in range(3):
                    start = time.monotonic()
                    w = train.land_watch(p, "L-1", 3)
                    durations.append(time.monotonic() - start)
                self.assertEqual((w["stage"], w["rate"]), ("holds", 2.0))
                self.assertLess(sorted(durations)[1], 0.05, durations)
                self.assertIsNone(train.land_watch(p, "L-1", 4))
                self.assertIsNone(train.land_watch(p, "L-2", 3))
                self.assertIsNone(train.land_watch(p, "L-1", 2))
            with mock.patch.object(train, "_speed_history", side_effect=OSError("disk")):
                self.assertIsNone(train.land_watch(p, "L-1", 3))


class LandWatchFiling(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def observe(self, n):
        c.log_event(self.p, "land_train", data=_watch_row(n, holds=620 + 30 * n))
        return train._observe_train(self.p, "L-1", n)

    def test_a_lost_capture_retries_on_the_next_train_and_uses_the_original_title(self):
        with mock.patch.object(train, "capture_fix", side_effect=[("", False), ("T-42", True)]) as capture:
            for n in (1, 2):
                self.assertNotIn("report", self.observe(n))
            self.assertIn("failed", self.observe(3)["report"])
            self.assertIn("failed", train._observe_train(self.p, "L-1", 3)["report"])
            self.assertIn("T-42", self.observe(4)["report"])
            for n in (5, 6, 7):
                self.observe(n)
            self.assertEqual(capture.call_count, 2)
            self.assertEqual(capture.call_args_list[0], capture.call_args_list[1])
            self.assertIn("11.8 min", capture.call_args.args[1])

    def test_a_lock_timeout_in_capture_fix_leaves_one_recorded_failure(self):
        with mock.patch.object(train.c, "lock", side_effect=c.LockTimeout("busy")):
            self.assertEqual(train.capture_fix(self.p, "Title", "text", "land_watch"), ("", False))
        fails = c.ledger_tail(self.p, 30, ["capture.failed"])
        self.assertEqual(len(fails), 1)
        self.assertEqual(fails[0]["data"], {"origin": "land_watch", "error": "LockTimeout"})

    def test_three_failed_attempts_are_escalated_and_never_claim_an_open_task(self):
        with mock.patch.object(train, "capture_fix", return_value=("", False)) as capture:
            for n in range(1, 8):
                status = self.observe(n).get("report", "")
                self.assertNotIn("open", status)
                if n == 5:
                    self.assertIn("manual", status)
            self.assertEqual(capture.call_count, 3)
            events = c.ledger_tail(self.p, 30, ["land_watch_report"])
            self.assertEqual(len(events), 3)
            self.assertIn("manual", events[-1]["data"]["status"])

    def test_one_open_task_for_a_streak_even_after_the_longest_stage_changes(self):
        with mock.patch.object(train, "capture_fix", return_value=("T-123", False)) as capture:
            for n in range(1, 10):
                verdict = self.observe(n)
                if n == 3:
                    self.assertIn("already open", verdict["report"])
            capture.assert_called_once()


class LandWatchWiring(TrainCase):
    """Exercise the land loop and its existing quick dispatcher on disposable lanes. Neither merge backend runs."""

    def dispatch(self, gated):
        import io
        from sampo import fastmerge
        from test_lane_land import LandCase, OLD
        self.fm("check", "affected", "python3 -m unittest {tests}")
        p = c.find_project(self.repo)
        a, b, held = [self.lane(i, f"{i}.txt", when=OLD, checked=i != 3) for i in (1, 2, 3)]  # the third has no green check
        for tid in (a, b):
            LandCase.record_clean_run(self, tid)
        old_quick, old_times = train._quick_land, train._train_times

        def quick(p, main, ids):
            return None if ids == [a] else old_quick(p, main, ids)

        def gate(p, main, ids, **kwargs):
            self.assertTrue(kwargs["defer_verify"])
            return {"merged": ids, "left_out": [], "stage_s": {"gate": 850}, "blame_s": 700}

        def times(p, land, n, got, by, wall, **kw):
            return old_times(p, land, n, got, by, 900.0, **kw)

        log = io.StringIO()
        env = {"FOREMAN_FULL_GATE": "1" if gated else "0", "FOREMAN_NO_BACKGROUND": "1"}
        with LandCase.in_project(self), mock.patch.dict(os.environ, env), contextlib.redirect_stderr(log), \
                mock.patch.object(train, "_train_times", times), mock.patch.object(train, "_quick_land", quick), \
                mock.patch.object(train, "train", side_effect=gate) as normal, mock.patch.object(train, "start_verify"), \
                mock.patch.object(train, "_ship", return_value=None), mock.patch.object(lanes, "pm_ensure"), \
                mock.patch.object(train, "close_landed", return_value=([], [])), \
                mock.patch.object(fastmerge, "merge_now", return_value={"merged": [b], "refused": {}}) as fast:
            result = train._land_trains(p, self.repo, 1, [False])
        self.assertEqual(result["landed"], [a, b], log.getvalue())
        self.assertNotIn(held, result["landed"])
        self.assertEqual(normal.call_count, 2 if gated else 1)
        if gated:
            fast.assert_not_called()
        else:
            fast.assert_called_once()
            self.assertEqual(fast.call_args.args[1], [b])
            self.assertFalse(fast.call_args.kwargs["past_review"])
            self.assertTrue(fast.call_args.kwargs["default"])
            self.assertEqual(set(fast.call_args.kwargs["printed"]), {b})
        watch = result["train_times"][0]["watch"]
        self.assertEqual((watch["stage"], watch["next_ids"]), ("blame", [b]))
        self.assertIn("landing watch", log.getvalue())
        self.assertIn("blame", train.train_line(result["train_times"][0]))
        return watch

    def test_the_next_ready_batch_uses_the_existing_pinned_quick_dispatch(self):
        self.assertEqual(self.dispatch(False)["route"], "quick")

    def test_a_required_gate_still_trains_and_the_watch_names_the_blocked_fast_path(self):
        self.assertEqual(self.dispatch(True)["route"], "gated")


class SharedStash(TrainCase):
    """A stash position belongs to the whole repository, including unrelated worktrees."""

    def setUp(self):
        super().setUp()
        self.file = os.path.join(self.repo, "shared.txt")
        self.before = "".join(f"{i}\n" for i in range(14))
        self.write(self.before)
        self.git("add", "shared.txt")
        self.git("commit", "-qm", "shared base")
        self.git("checkout", "-qb", "checked")
        self.write(self.before.replace("0\n", "checked\n", 1))
        self.git("commit", "-qam", "checked change")
        self.tip = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "main")
        self.write(self.before.replace("13\n", "stranger\n"))
        self.stranger = self.git("stash", "create")
        self.write(self.before.replace("13\n", "ours\n"))

    def write(self, text):
        with open(self.file, "w") as f:
            f.write(text)

    def race(self, step):
        git = train._git
        def shifting(root, *args, **kw):
            if args[:2] == ("stash", step):
                self.git("stash", "store", "-m", "another worktree", self.stranger)
            return git(root, *args, **kw)
        with mock.patch.object(train, "_git", side_effect=shifting):
            ff, note = train._fast_forward(self.repo, self.tip)
        self.assertEqual(ff.returncode, 0, note)
        with open(self.file) as f:
            self.assertEqual(f.read().splitlines()[::13], ["checked", "ours"])
        self.assertEqual(self.git("rev-parse", "HEAD"), self.tip)

    def test_a_new_top_between_lookup_and_apply_is_never_restored_here(self):
        self.race("apply")
        self.assertIn("another worktree", self.git("stash", "list"))

    def test_a_shift_before_drop_cannot_delete_another_worktrees_backup(self):
        self.git("stash", "store", "-m", "existing", self.stranger)
        self.race("drop")
        self.assertEqual(self.git("stash", "list", "--format=%gs"), "existing")

    def test_an_unrelated_file_survives_a_shift_in_the_mixed_case(self):
        with open(os.path.join(self.repo, "unrelated"), "w") as f:
            f.write("unrelated\n")
        self.race("apply")
        with open(os.path.join(self.repo, "unrelated")) as f:
            self.assertEqual(f.read(), "unrelated\n")
        self.assertIn("another worktree", self.git("stash", "list"))

    def test_no_checkout_after_a_missing_backup(self):
        git = train._git
        def missing(root, *args, **kw):
            if args[:2] in (("stash", "create"), ("stash", "push")):
                return subprocess.CompletedProcess(args, 1, "", "unable to save")
            return git(root, *args, **kw)
        with mock.patch.object(train, "_git", side_effect=missing):
            ff, note = train._fast_forward(self.repo, self.tip)
        self.assertNotEqual(ff.returncode, 0)
        self.assertNotEqual(self.git("rev-parse", "HEAD"), self.tip)
        with open(self.file) as f:
            self.assertEqual(f.read().splitlines()[::13], ["0", "ours"])

    def test_the_merged_file_keeps_its_staged_and_unstaged_hunks(self):
        self.git("add", "shared.txt")
        self.write(self.before.replace("13\n", "not staged\n"))
        ff, note = train._fast_forward(self.repo, self.tip)
        self.assertEqual(ff.returncode, 0, note)
        self.assertEqual(self.git("show", ":shared.txt").splitlines()[::13], ["checked", "ours"])
        with open(self.file) as f:
            self.assertEqual(f.read().splitlines()[::13], ["checked", "not staged"])

    def test_brackets_in_the_name_cannot_save_or_restore_a_different_file(self):
        file = os.path.join(self.repo, "[a].txt")
        neighbour = os.path.join(self.repo, "a.txt")
        for path in (file, neighbour):
            with open(path, "w") as f:
                f.write(self.before)
        self.git("add", "--all")
        self.git("commit", "-qm", "literal base")
        self.git("checkout", "-qb", "literal")
        with open(file, "w") as f:
            f.write(self.before.replace("0\n", "merged\n", 1))
        self.git("commit", "-qam", "change")
        tip = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "main")
        for path in (file, neighbour):
            with open(path, "w") as f:
                f.write(self.before.replace("13\n", "local\n"))
        ff, note = train._fast_forward(self.repo, tip)
        self.assertEqual(ff.returncode, 0, note)
        for path, expected in ((file, "merged"), (neighbour, "0")):
            with open(path) as f:
                self.assertEqual(f.read().splitlines()[::13], [expected, "local"])

    def test_failed_apply_does_not_discard_a_new_edit(self):
        git = train._git
        def replaced(root, *args, **kw):
            if args[:2] == ("stash", "apply"):
                self.write("a newer edit\n")
                return subprocess.CompletedProcess(args, 1, "", "not clean")
            return git(root, *args, **kw)
        with mock.patch.object(train, "_git", side_effect=replaced):
            ff, note = train._fast_forward(self.repo, self.tip)
        self.assertEqual(ff.returncode, 0)
        self.assertIn("kept as stash", note)
        self.assertIn("+ours", self.git("stash", "show", "-p"))
        with open(self.file) as f:
            self.assertEqual(f.read(), "a newer edit\n")

    def test_conflicting_edit_remains_reachable_if_stash_store_fails(self):
        self.write(self.before.replace("0\n", "local conflict\n", 1))
        git = train._git
        def store_failed(root, *args, **kw):
            if args[:2] == ("stash", "store"):
                return subprocess.CompletedProcess(args, 1, "", "ref busy")
            return git(root, *args, **kw)
        with mock.patch.object(train, "_git", side_effect=store_failed):
            ff, note = train._fast_forward(self.repo, self.tip)
        self.assertEqual(ff.returncode, 0)
        self.assertEqual(self.git("ls-files", "-u"), "")
        ref = self.git("for-each-ref", "--format=%(refname)", "refs/foreman/train-saved/")
        self.assertTrue(ref and ref in note)
        self.assertIn("local conflict", self.git("show", ref + ":shared.txt"))
        with open(self.file) as f:
            self.assertEqual(f.readline(), "checked\n")


class ClashFilesStructured(unittest.TestCase):
    """T-8268 step 10 (T-6302): the park's lane_stop files come from the clash's own list; the reason shows at most 8
    files (joinmore), so a parse of the reason misses a clash of nine or more."""

    def test_the_structured_list_is_used_past_the_reason_cut(self):
        from sampo import train
        files = [f"f{n}.py" for n in range(11)]
        why = "conflicts with foreman/T-1: f0.py, f1.py, f2.py, f3.py, f4.py, f5.py, f6.py, f7.py, 3 left out"
        self.assertEqual(train.clash_files(why), files[:8], "the reason alone names eight")
        self.assertEqual(train.clash_files(why, files), files, "the clash's own list names all eleven")

    def test_a_structured_list_that_is_empty_names_no_file(self):
        from sampo import train
        self.assertEqual(train.clash_files("conflicts with x: a.py", []), [])
        self.assertEqual(train.clash_files("refused: something else", None), [])
        self.assertEqual(train.clash_files("refused: something else", ["a.py"]), [], "a park that is no clash names no file")


class HandHold(unittest.TestCase):  # T-4963: a hand merge or train holds an unchecked lane by the land's rule
    def test_hand_hold_is_the_lands_check_rule(self):
        from types import SimpleNamespace as N
        p, b = N(), N(id="T-1")
        held = "held: no passing affected check at its tip (it has no affected run on record)"
        with mock.patch.object(train, "_check_hold", return_value=None), mock.patch.object(train, "_unchecked", return_value=held), \
                mock.patch.object(train, "live_mode", return_value=False):
            self.assertEqual(train.hand_hold(p, b, "/repo", "abc"), held)  # gated: an unchecked lane is held by hand
        with mock.patch.object(train, "_check_hold", return_value=None), mock.patch.object(train, "_unchecked", return_value=held), \
                mock.patch.object(train, "live_mode", return_value=True):
            self.assertEqual(train.hand_hold(p, b, "/repo", "abc"), "")  # live: the behind suite judges it after the merge
        with mock.patch.object(train, "_check_hold", return_value="held: check running (pid 9)"), \
                mock.patch.object(train, "live_mode", return_value=True):
            self.assertEqual(train.hand_hold(p, b, "/repo", "abc"), "")  # live: only a red check holds
        with mock.patch.object(train, "_check_hold", return_value="held: check red: tests"), \
                mock.patch.object(train, "live_mode", return_value=True):
            self.assertEqual(train.hand_hold(p, b, "/repo", "abc"), "held: check red: tests")
        with mock.patch.object(train, "_check_hold", return_value=None), mock.patch.object(train, "_unchecked", return_value=None), \
                mock.patch.object(train, "live_mode", return_value=False):
            self.assertEqual(train.hand_hold(p, b, "/repo", "abc"), "")  # a green check merges by hand


class HoldCodes(ForemanTestCase):  # T-7426: every land hold has a stable code, counted per train and filed only on request
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def rows(self, *held):
        return [(types.SimpleNamespace(id=tid), None, lanes.Hold("held: x", kind) if kind else "") for tid, kind in held]

    def test_each_hold_kind_has_one_stable_code_and_a_plain_reason_has_none(self):
        self.assertEqual(lanes.hold_code(lanes.Hold("r", "review")), "LAND-HOLD-REVIEW")
        self.assertEqual(lanes.hold_code(lanes.Hold("r", "guard")), "LAND-HOLD-GUARD")
        self.assertEqual(lanes.hold_code("no branch foo/T-1"), "")
        self.assertEqual(sorted(lanes.HOLD_CODES.values()), sorted(f"LAND-HOLD-{k.upper()}" for k in lanes.HOLD_KINDS))

    def test_a_train_records_its_codes_with_their_lanes_in_one_row(self):
        train._log_hold_codes(self.p, self.rows(("T-1", "review"), ("T-2", "review"), ("T-3", "scan"), ("T-4", None)))
        rows = c.ledger_tail(self.p, 30, ["hold_codes"])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["data"]["codes"], {"LAND-HOLD-REVIEW": ["T-1", "T-2"], "LAND-HOLD-SCAN": ["T-3"]})

    def test_nothing_is_filed_without_the_switch(self):
        with mock.patch.dict(os.environ, {eco.HOLD_FILE_ENV: ""}), mock.patch.object(eco, "capture_once") as capture:
            for n in range(1, 5):
                train._log_hold_codes(self.p, self.rows((f"T-{n}", "review")))
            self.assertEqual(eco.file_hold_codes(self.p), {})
        capture.assert_not_called()

    def test_three_lanes_under_one_code_in_an_hour_file_one_fix(self):
        with mock.patch.dict(os.environ, {eco.HOLD_FILE_ENV: "1"}), \
                mock.patch.object(eco, "capture_once", return_value=(types.SimpleNamespace(id="T-99"), True)) as capture:
            for n in (1, 2):
                train._log_hold_codes(self.p, self.rows((f"T-{n}", "review")))
            capture.assert_not_called()
            train._log_hold_codes(self.p, self.rows(("T-3", "review")))
            self.assertEqual(capture.call_count, 1)
            title = capture.call_args.args[1]
            self.assertIn("LAND-HOLD-REVIEW", title)
            self.assertIn("3 lanes", title)

    def test_the_filing_switch_survives_startup_normalization(self):
        with mock.patch.dict(os.environ, FOREMAN_HOLD_FILING="1"), \
                mock.patch.object(eco, "capture_once", return_value=(types.SimpleNamespace(id="T-99"), True)) as capture:
            os.environ.pop(eco.HOLD_FILE_ENV, None)
            train._log_hold_codes(self.p, self.rows(("T-1", "review"), ("T-2", "review"), ("T-3", "review")))
            capture.assert_called_once()
            os.environ[eco.HOLD_FILE_ENV] = "0"
            self.assertEqual(eco.file_hold_codes(self.p), {})

    def test_one_lane_held_again_and_again_is_one_lane(self):
        with mock.patch.dict(os.environ, {eco.HOLD_FILE_ENV: "1"}), \
                mock.patch.object(eco, "capture_once", return_value=(types.SimpleNamespace(id="T-99"), True)) as capture:
            for _ in range(5):
                train._log_hold_codes(self.p, self.rows(("T-1", "review")))
        capture.assert_not_called()


class Reached(Exception):
    """Raised by a stubbed brief read: a close that got past its held gate."""


class ChangelogEditHold(unittest.TestCase):  # T-15767: a close's own changelog write settles inside one wait; a write that stays holds the rest
    HOLD = ("T-10626 is active in the main checkout with uncommitted changes to CHANGELOG.md (last written 01:29:58), which "
            "the land writes: finish T-10626 (or sampo task set T-10626 status=planned), then land")

    def setUp(self):
        patch = mock.patch.multiple(train, HELD_WAIT_S=0.2, HELD_POLL_S=0.01)
        patch.start()
        self.addCleanup(patch.stop)

    def close(self, hold=None):
        """One lane's close as the pass runs it: its refusal (why, ''), or None when it got past the held gate."""
        extra = {} if hold is None else {"hold": hold}
        with mock.patch.object(train, "_gate_refused", side_effect=lambda p, tid, gate, why: (why, "")), \
                mock.patch.object(cli, "need_brief", side_effect=Reached):
            try:
                return train._close("p", "/main", "T-10628", **extra)
            except Reached:
                return None

    def test_changelog_edit_that_goes_inside_the_wait_lets_the_close_go_on(self):
        reads = []

        def held(*a, **k):
            reads.append(1)
            return self.HOLD if len(reads) <= 2 else ""

        with mock.patch.object(train, "held_by_active", side_effect=held):
            got = self.close()
        self.assertIsNone(got, "the close's own write settled inside the wait: the close goes on, it is not refused")
        self.assertEqual(len(reads), 3, "read again after each poll until the write is gone")

    def test_a_changelog_edit_that_stays_holds_this_lane_and_the_next_on_one_wait(self):
        with mock.patch.object(train, "held_by_active", return_value=self.HOLD) as held:
            hold = train._HeldPass()
            first = self.close(hold)
            after_first = held.call_count
            second = self.close(hold)
        self.assertIn("CHANGELOG.md", first[0], "a write that stays refuses the lane it was read for")
        self.assertIn("CHANGELOG.md", second[0], "and the next lane reads the same write, so it holds too")
        self.assertGreater(after_first, 2, "the first lane waited for the write to settle before it refused")
        self.assertEqual(held.call_count - after_first, 2, "the next lane reads again, once, with no second wait")

    def test_a_closer_that_closes_task_by_task_waits_out_a_changelog_edit_that_stays_once(self):
        import tempfile
        hold = train._HeldPass()
        with tempfile.TemporaryDirectory() as d, mock.patch.object(train, "held_by_active", return_value=self.HOLD), \
                mock.patch.object(train, "_land_prerun"), mock.patch.object(train, "_real_refusal", return_value=False), \
                mock.patch.object(train, "_gate_refused", side_effect=lambda p, tid, gate, why: (why, "")), \
                mock.patch.object(train, "_held_settled", wraps=train._held_settled) as settled:
            p = types.SimpleNamespace(dir=d, root=d)
            left = [train.close_landed(p, d, [f"T-{n}"], hold=hold)[1] for n in (1, 2, 3)]
        self.assertEqual([bool(x) for x in left], [True] * 3, "each lane is left open, named")
        self.assertEqual(settled.call_count, 1, "one wait over the three calls")

    def test_every_changelog_edit_that_goes_is_waited_for_not_only_the_passs_first(self):
        """A pass of many lanes meets the open write of a sibling's close again and again: each one goes, so none refuses."""
        reads = iter([self.HOLD, self.HOLD, "", self.HOLD, self.HOLD, "", ""])
        hold = train._HeldPass()
        with mock.patch.object(train, "held_by_active", side_effect=lambda *a, **k: next(reads)):
            self.assertEqual([self.close(hold) for _ in range(3)], [None, None, None])

    def test_a_changelog_edit_after_one_that_stayed_and_went_is_waited_for_again(self):
        hold = train._HeldPass()
        with mock.patch.object(train, "held_by_active", return_value=self.HOLD):
            self.assertIsNotNone(self.close(hold))
        later = self.HOLD.replace("01:29:58", "01:31:20")  # no close read the clean file in between: it is another write all the same
        reads = iter([later, later, later, "", later, ""])
        with mock.patch.object(train, "held_by_active", side_effect=lambda *a, **k: next(reads)):
            self.assertEqual([self.close(hold) for _ in range(2)], [None, None])

    def test_a_changelog_edit_that_stays_holds_every_split_parent_on_one_wait(self):
        """The split parents a pass finishes read the hold the same way: one wait for all of them, not one each."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "closing"))
            p = types.SimpleNamespace(dir=d, root=d)
            part = types.SimpleNamespace(id="T-0", status="done")
            parents = [(types.SimpleNamespace(id=f"T-{n}", title="Parent"), ["T-0"]) for n in (1, 2, 3)]
            with mock.patch.object(train.c, "main_worktree", return_value=d), \
                    mock.patch.object(train.c, "load_briefs", return_value=[part]), \
                    mock.patch.object(train.c, "ready_parents", return_value=parents), \
                    mock.patch.object(train, "held_by_active", return_value=self.HOLD), \
                    mock.patch.object(train, "_held_settled", wraps=train._held_settled) as settled:
                lines, left = train.close_ready_parents(p, ["T-0"])
        self.assertEqual(lines, [])
        self.assertEqual(len(left), 3, "each parent stays open, named")
        self.assertIn("CHANGELOG.md", left[0][1])
        self.assertEqual(settled.call_count, 1, "the three parents share one wait for the write, not one each")

    def test_a_focus_hold_that_is_not_the_changelog_is_refused_without_a_wait(self):
        focus = "T-9 is active in the main checkout: finish T-9, then land"
        with mock.patch.object(train, "held_by_active", return_value=focus) as held:
            got = self.close(train._HeldPass())
        self.assertEqual(got[0], "T-9 is active in the main checkout, so land closes nothing more")
        self.assertEqual(held.call_count, 1, "only a write the land makes is waited for")


if __name__ == "__main__":
    unittest.main()
