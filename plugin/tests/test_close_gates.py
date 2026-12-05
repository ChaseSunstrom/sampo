"""T-1117: Foreman keeps the suite green itself. A close runs the tests linked to what it changed and refuses a new
failure; a red full-gate run becomes one urgent baseline task; full runs start in the background after closes.
reruns: python3 plugin/tests/run.py test_close_gates test_accept_check test_ptier_audits (MergedTrunkLaneGates needs test_close_gates named in the AC)"""
import inspect
import json
import os
import re
import shutil
import subprocess
import time
import unittest
from unittest import mock

import test_accept_check as tac  # T-6658 review: AcceptStampsLandProof drives the real accept
from helpers import ForemanTestCase, valid_m_plan
from test_lane_train import TrainCase

from sampo import cli
from sampo import core as c
from sampo import doctor
from sampo import train

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "def add(a, b):\n    return a + b\n"
TEST = ("import unittest\nimport sys, os\nsys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))\nimport calc\n\n\n"
        "class Calc(unittest.TestCase):\n    def test_add(self):\n        self.assertEqual(calc.add(1, 2), 3)\n")
OTHER = "import unittest\n\n\nclass Other(unittest.TestCase):\n    def test_other(self):\n        pass\n"


class CloseSetup(ForemanTestCase):
    """The repo and helpers the close tests share; it holds no test, so a class built on it re-runs none of CloseGates's."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        os.makedirs(os.path.join(self.repo, "tests"))
        shutil.copy(os.path.join(HERE, "run.py"), os.path.join(self.repo, "tests", "run.py"))
        self.write("calc.py", SRC)
        self.write("tests/test_calc.py", TEST)
        self.write("tests/test_other.py", OTHER)
        self.write(".gitignore", "__pycache__/\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "suite"], check=True)
        self.fm("check", "add", "python3 tests/run.py")
        self.fm("check", "affected", "python3 tests/run.py {names}")
        self.p = c.find_project(self.repo)

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def task(self, title="Change add"):
        tid = self.fm_json("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", "works :: true", "--step",
                           "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        return tid

    def finish(self, tid, *extra):
        return self.fm("task", "finish", tid, "--audit", "self", "--run", "true", *extra, check=False,
                       env={"FOREMAN_SENTINEL": "off"})

    def events(self, kind):
        return [e for e in c.ledger_events(self.p, (kind,))]


class CloseGates(CloseSetup):
    def test_a_close_that_breaks_a_linked_test_is_refused(self):
        tid = self.task()
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        r = self.finish(tid)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("test_calc", r.stdout + r.stderr)
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")
        self.write("calc.py", SRC + "\n")
        r = self.finish(tid)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_close_runs_no_tests_for_another_tasks_files_its_own_are_none(self):
        # T-1968: a ship task closed while another task's edit to calc.py was uncommitted ran that file's tests
        ship = self.fm_json("task", "new", "Ship it", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                            "--step", "s", "--scope", "README.md")["id"]
        self.fm("focus", ship)
        self.fm("checkpoint")
        other = self.task()
        c.log_event(self.p, "touched", task=other, data={"file": os.path.join(self.repo, "calc.py")})
        self.write("calc.py", "def add(a, b):\n    return a - b\n")  # other's work in progress breaks test_calc
        r = self.finish(ship)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.events("close_affected"), [], "nothing of its own was linked to a test")

    def test_a_failure_already_red_in_the_last_full_run_is_noted_not_refused(self):
        self.write("calc.py", "def add(a, b):\n    return a - b\n")  # broken before the task
        self.fm("check", check=False, env={"FOREMAN_SENTINEL": "off"})
        tid = self.task()
        self.write("calc.py", "def add(a, b):\n    return a - b  # still\n")
        r = self.finish(tid)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("already red", r.stdout + r.stderr)

    def test_a_red_full_run_captures_one_urgent_baseline_task(self):
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        out = self.fm("check", check=False).stdout
        base = [b for b in c.load_briefs(self.p) if b.meta.get("baseline")]
        self.assertEqual(len(base), 1, out)
        self.assertEqual(base[0].type, "FIX")
        self.assertEqual(base[0].priority, "urgent")
        self.assertIn("test_calc", base[0].title + base[0].section("Raw request"))
        self.assertIn(base[0].id, out)
        self.fm("check", check=False)
        self.assertEqual(len([b for b in c.load_briefs(self.p) if b.meta.get("baseline")]), 1, "once per failing set")
        self.write("calc.py", SRC)
        self.assertIn(f"baseline is green again: {base[0].id}", self.fm("check").stdout)

    def test_a_known_flake_is_not_a_baseline(self):
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        out = self.fm("check", check=False).stdout
        names = [n for r in self.events("check_run")[-1]["data"]["results"] for n in r.get("failing") or []]
        for b in c.load_briefs(self.p):
            if b.meta.get("baseline"):
                self.fm("task", "drop", b.id, "reset for the flake case")
        with open(os.path.join(self.p.dir, "flakes.json"), "w") as f:
            json.dump({"pending": {}, "flaky": {n: {"seen": 2} for n in names}}, f)
        self.fm("check", check=False)
        self.assertEqual([b for b in c.load_briefs(self.p) if b.meta.get("baseline") and b.status != "dropped"], [], out)

    def test_a_tasks_own_red_mid_work_is_not_a_baseline(self):
        # a task writing its failing test first runs fm check red: that's its work, not a broken baseline
        self.task()
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        self.fm("check", check=False)
        self.assertEqual([b for b in c.load_briefs(self.p) if b.meta.get("baseline")], [])

    def test_a_gate_that_names_no_failing_test_is_left_to_say_so_itself(self):
        self.fm("check", "add", "false")
        self.fm("check", check=False)
        self.assertEqual([b for b in c.load_briefs(self.p) if b.meta.get("baseline")], [])

    def test_a_close_is_not_judged_by_its_own_earlier_red_run(self):
        # review: the task's own red fm check was read as "the last full run", so its own break closed with a note
        tid = self.task()
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        self.fm("check", check=False, env={"FOREMAN_SENTINEL": "off"})
        r = self.finish(tid)
        self.assertNotEqual(r.returncode, 0, r.stdout)

    def test_a_slow_close_names_its_slowest_run(self):
        tid = self.task()
        self.write("calc.py", SRC + "# touch\n")
        env = {"FOREMAN_SENTINEL": "off", "FOREMAN_SLOW_CLOSE_S": "0.5"}
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "sleep 1", check=False, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # train 1115k: at load 28 the linked tests took 2 s and outlasted the sleep; the line names whichever was slowest
        self.assertRegex(r.stdout, r"Slowest: (?:sleep 1|python3 tests/run\.py \S+) \d+ s \(of \d+ s\)")
        self.assertIn("s", self.events("close_affected")[-1]["data"])

    def test_a_flaky_linked_test_gets_one_rerun(self):
        tid = self.task()
        flag = os.path.join(self.repo, "once")
        self.write("tests/test_flaky.py", "import os, unittest\n\n\nclass F(unittest.TestCase):\n    def test_f(self):\n"
                   f"        if not os.path.exists({flag!r}):\n            open({flag!r}, 'w').close()\n"
                   "            self.fail('first run')\n")
        self.write("calc.py", SRC + "# touch\n")
        self.write(".gitignore", "__pycache__/\nonce\n")
        self.fm("task", "set", tid, "scope=calc.py,tests/test_flaky.py,.gitignore")
        r = self.finish(tid)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_json_output_stays_json(self):
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        self.fm("check", check=False, env={"FOREMAN_SENTINEL": "off"})
        tid = self.task()
        self.write("calc.py", "def add(a, b):\n    return a - b  # still\n")
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", "--json", check=False,
                    env={"FOREMAN_SENTINEL": "off"})
        json.loads(r.stdout)

    def test_a_sentinel_run_on_a_tree_edited_since_the_close_captures_nothing(self):
        tid = self.task()
        self.write("calc.py", SRC + "# tidy\n")
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_SENTINEL": "off"})
        self.task("Next")
        self.write("calc.py", "def add(a, b):\n    return a - b\n")  # the next task's red-first edit
        self.fm("check", check=False, env={"FOREMAN_SENTINEL_RUN": "1", "FOREMAN_SENTINEL_TREE": "0" * 12})
        self.assertEqual([b for b in c.load_briefs(self.p) if b.meta.get("baseline")], [])

    @unittest.skipUnless(shutil.which("nice"), "no nice on this host: the sentinel starts as before")
    def test_the_background_sentinel_runs_at_low_priority(self):
        # T-1463: started at full priority, it competed for CPU with the next task's foreground finish and tests
        from sampo import cli
        from unittest import mock
        started, real = [], cli.subprocess.Popen
        env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_SENTINEL", "FOREMAN_NO_BACKGROUND")}
        # subprocess is shared: only the sentinel's own start is faked, git and the rest run for real
        late = mock.Mock(side_effect=cli.subprocess.TimeoutExpired("check", 1))  # T-4015: past the close's short wait
        fake = lambda argv, **kw: (started.append(argv) or mock.Mock(pid=1, wait=late)) if "sentinel" in argv \
            else real(argv, **kw)
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(c, "host_strain", lambda: False), \
                mock.patch.object(cli.subprocess, "Popen", fake):
            self.assertEqual(cli._sentinel(self.p), "started")
        self.assertEqual(started[0][:3], ["nice", "-n", "10"])

    def test_quick_gates_are_waited_for_and_slow_ones_left_running(self):
        # T-4015: on a two-file repo the gates take seconds, yet the close said "still running" and the session
        # reported a result it never saw; a close waits up to SENTINEL_WAIT_S when the last full run was that quick
        from sampo import cli
        from unittest import mock
        real = cli.subprocess.Popen
        env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_SENTINEL", "FOREMAN_NO_BACKGROUND")}

        def run(wait):
            fake = lambda argv, **kw: mock.Mock(pid=1, wait=wait) if "sentinel" in argv else real(argv, **kw)  # noqa: E731
            with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(c, "host_strain", lambda: False), \
                    mock.patch.object(cli, "_full_pass", lambda p: False), mock.patch.object(cli, "_pm_covers", lambda p: False), \
                    mock.patch.object(cli.subprocess, "Popen", fake):
                result = cli._sentinel(self.p)
            for name in ("sentinel.pid", "sentinel.start"):  # the fake run never ends: the real shell would have removed these
                if os.path.exists(os.path.join(self.p.dir, name)):
                    os.unlink(os.path.join(self.p.dir, name))
            return result
        self.assertEqual(run(mock.Mock(return_value=0)), "green")  # no full run on record: a short wait is the probe
        self.assertEqual(run(mock.Mock(return_value=1)), "red")
        late = mock.Mock(side_effect=cli.subprocess.TimeoutExpired("check", cli.SENTINEL_WAIT_S))
        self.assertEqual(run(late), "started")
        c.log_event(self.p, "check_run", data={"results": [{"cmd": "python3 tests/run.py", "exit": 0, "s": 600.0}]})
        for _ in range(cli.SENTINEL_CLOSES):
            c.log_event(self.p, "task_done", task="T-0009")
        slow = mock.Mock(return_value=0)
        self.assertEqual(run(slow), "started")  # a 10-minute suite is never waited on
        slow.assert_not_called()

    def test_a_run_that_ended_before_its_pid_is_written_leaves_no_pid_file(self):  # T-10249: the pid is written after Popen
        """The wrapper shell removes sentinel.pid on its own exit, but Python writes the pid only after Popen returns: a
        run that has already ended must not leave its dead pid behind, where it would read as a live run until the age bound."""
        from sampo import cli
        real = cli.subprocess.Popen

        def ended(argv, **kw):  # a real child, exited and reaped before _sentinel sees its pid
            if "sentinel" not in argv:
                return real(argv, **kw)
            pr = real(["sh", "-c", "exit 0"], **kw)
            pr.wait()
            return pr
        env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_SENTINEL", "FOREMAN_NO_BACKGROUND")}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(c, "host_strain", lambda: False), \
                mock.patch.object(cli, "_full_pass", lambda p: False), mock.patch.object(cli, "_pm_covers", lambda p: False), \
                mock.patch.object(cli.subprocess, "Popen", ended):
            self.assertIsNotNone(cli._sentinel(self.p))
        for name in ("sentinel.pid", "sentinel.start"):
            self.assertFalse(os.path.exists(os.path.join(self.p.dir, name)), f"{name} names a run that has already ended")

    def test_only_one_sentinel_runs_at_a_time(self):
        from sampo import cli
        with open(os.path.join(self.p.dir, "sentinel.pid"), "w") as f:
            f.write(str(os.getpid()))  # a live run
        with open(os.path.join(self.p.dir, "sentinel.start"), "w") as f:  # T-9933: its start stamp proves it is that run
            f.write(str(c.proc_ticks(os.getpid())))
        os.environ["FOREMAN_SENTINEL"] = "sync"
        try:
            self.assertIsNone(cli._sentinel(self.p))
        finally:
            del os.environ["FOREMAN_SENTINEL"]

    def test_a_file_its_scope_log_names_is_committed_with_it(self):
        # T-1122: a doc edited in the same command as the finish has no touched record yet; another task touched it
        # since this one's first focus, so the commit left it out though the task's own scope reason named it
        self.write("CHANGELOG.md", "# Changelog\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "changelog"], check=True)
        a = self.task()
        self.fm("checkpoint")
        b = self.task("Other")
        self.hook("PostToolUse", {"tool_name": "Edit", "tool_input": {"file_path": os.path.join(self.repo, "CHANGELOG.md")},
                                  "tool_response": {}})
        self.fm("checkpoint")
        self.fm("focus", a)
        self.write("calc.py", SRC + "# a\n")
        self.write("CHANGELOG.md", "# Changelog\n- a\n")
        self.fm("task", "log", a, "scope: CHANGELOG.md — its release note")
        r = self.fm("task", "finish", a, "--audit", "self", "--run", "true", "--commit", "A", check=False,
                    env={"FOREMAN_SENTINEL": "off"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        shown = subprocess.run(["git", "-C", self.repo, "show", "--name-only", "--format=", "HEAD"], capture_output=True,
                               text=True).stdout.split()
        self.assertIn("CHANGELOG.md", shown, r.stdout)
        self.assertIn("calc.py", shown)

    def test_a_close_starts_a_full_run_when_the_last_one_is_old(self):
        tid = self.task()
        self.write("calc.py", SRC + "# tidy\n")
        before = len(self.events("check_run"))
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False,
                    env={"FOREMAN_SENTINEL": "sync"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        runs = self.events("check_run")
        self.assertEqual(len(runs), before + 1, "no full run yet: one starts after the close")
        self.assertEqual({x["cmd"] for x in runs[-1]["data"]["results"]}, {"python3 tests/run.py"})
        tid = self.task("Again")
        self.write("calc.py", SRC + "# again\n")
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_SENTINEL": "sync"})
        self.assertEqual(len(self.events("check_run")), before + 1, "a fresh full run: none started")

    # T-3576: a train's merges get the full suite in the background (lanes.pm_run): the batch's one full run, so the
    # sentinel after its closes would repeat it
    def pm(self, sha, state, **kv):  # a post-merge verify record, as lanes.pm_record writes it
        os.makedirs(os.path.join(self.p.dir, "postmerge"), exist_ok=True)
        with open(os.path.join(self.p.dir, "postmerge", f"{sha}.json"), "w") as f:
            json.dump({"sha": sha, "task": "T-0001", "state": state, "n": time.time_ns(), "at": c.now(), **kv}, f)

    def sentinel(self):
        from sampo import cli
        from unittest import mock
        with mock.patch.dict(os.environ, {"FOREMAN_SENTINEL": "sync"}), mock.patch.object(c, "host_strain", lambda: False):
            return cli._sentinel(self.p)

    def head(self):
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def test_the_sentinel_waits_for_a_pending_or_running_post_merge_verify(self):
        self.pm("a" * 40, "pending")
        self.assertIsNone(self.sentinel())
        self.pm("a" * 40, "running", pid=os.getpid())
        self.assertIsNone(self.sentinel())

    def test_a_post_merge_verify_of_this_code_tree_stands_for_the_sentinel(self):
        self.pm(self.head(), "green")
        self.write("CHANGELOG.md", "- a close's note\n")  # a close's own edit: the code tree is unchanged
        self.assertIsNone(self.sentinel())

    def test_a_recent_post_merge_verify_counts_as_the_last_full_run(self):
        c.log_event(self.p, "lane_verified", task="T-0001", data={"sha": "b" * 40})
        self.assertIsNone(self.sentinel())

    def test_a_partial_post_merge_verify_is_no_full_run_for_the_sentinel(self):
        # T-5936: a head's behind verify ran its affected classes only: it says nothing of the rest of the suite
        c.log_event(self.p, "lane_verified", task="T-0001", data={"sha": "b" * 40, "partial": True})
        self.assertEqual(self.sentinel(), "ran")

    def test_the_sentinel_still_runs_when_no_verify_covers_this_tree(self):
        old = self.head()
        self.write("calc.py", SRC + "# changed\n")
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "change"], check=True)
        self.pm(old, "green")  # verified, but an older code tree
        self.pm("c" * 40, "pending", at="2026-01-01T00:00:00Z")  # stuck: landed long ago, no runner took it
        self.pm("d" * 40, "running", pid=4194305)  # its runner is gone (past any pid_max)
        self.assertEqual(self.sentinel(), "ran")


MARKED = ("import os, unittest\n\n\nclass Marked(unittest.TestCase):\n    def test_marked(self):\n"
          "        open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "
          "'ran.marker'), 'w').close()\n")


class PostMergeProof(ForemanTestCase):
    """T-5368: a criterion whose command is exactly `python3 plugin/tests/run.py NAMES` is proven by a green post-merge full
    suite (lanes.pm_records) on this very code tree, recorded as [ran] evidence citing the merge, and runs no test; any
    other record (red, pending, reverted, another tree) or command (-k, flags, a name that is no test) runs as before.
    The tests' own file writes `ran.marker` when it runs."""
    CMD = "python3 plugin/tests/run.py test_marked"

    def setUp(self):
        super().setUp()
        self.fm("init")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        shutil.copy(os.path.join(HERE, "run.py"), os.path.join(self.repo, "plugin", "tests", "run.py"))
        self.write("calc.py", SRC)
        self.write("plugin/tests/test_marked.py", MARKED)
        self.write(".gitignore", "__pycache__/\nran.marker\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "suite"], check=True)
        self.p = c.find_project(self.repo)

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def head(self):
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def pm(self, sha, state, **kv):  # a post-merge verify record, as lanes.pm_record writes it
        os.makedirs(os.path.join(self.p.dir, "postmerge"), exist_ok=True)
        with open(os.path.join(self.p.dir, "postmerge", f"{sha}.json"), "w") as f:
            json.dump({"sha": sha, "task": "T-0001", "state": state, "n": time.time_ns(), "at": c.now(), **kv}, f)

    def close(self, cmd, *records, extra=()):
        """A new task whose one criterion is `cmd`, finished with these post-merge records on file ((sha, state, kv));
        (exit code, the evidence text, whether the test ran)."""
        marker = os.path.join(self.repo, "ran.marker")
        if os.path.exists(marker):
            os.remove(marker)
        shutil.rmtree(os.path.join(self.p.dir, "postmerge"), ignore_errors=True)
        for sha, state, kv in records:
            self.pm(sha, state, **kv)
        tid = self.fm_json("task", "new", "Change add", "--type", "FEATURE", "--tier", "S", "--ac", f"works :: {cmd}",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        # SAMPO_NO_SUITE_SLOT: a bare `run.py` criterion (exact-names test) is a full suite over this one-test fixture; it
        # must not queue on the machine's suite slot behind a ship's full suite (it waited 20+ min and timed out the finish)
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", *extra, check=False,
                    env={"FOREMAN_SENTINEL": "off", "SAMPO_NO_SUITE_SLOT": "1"})
        ev = "\n".join(c.find_brief(self.p, tid).evidence())
        return r, ev, os.path.exists(marker)

    def test_post_merge_green_on_this_tree_proves_the_criterion_and_runs_no_test(self):
        sha = self.head()
        r, ev, ran = self.close(self.CMD, (sha, "green", {}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(ran, "the full suite already ran it on this code: no rerun")
        self.assertIn("post-merge full suite", ev)
        self.assertIn(sha[:9], ev, "the evidence cites the merge it verified")
        self.assertIn("[ran]", ev)

    def test_post_merge_green_that_covered_this_tree_by_a_later_commit_proves_it(self):
        sha = self.head()
        r, ev, ran = self.close(self.CMD, ("e" * 40, "green", {"covered_by": sha, "narrowed": False}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(ran)
        self.assertIn("post-merge full suite", ev)

    def test_post_merge_red_pending_running_or_reverted_proves_nothing(self):
        sha = self.head()
        for what in ({"state": "red", "classes": ["x.Y"]}, {"state": "pending"}, {"state": "running", "pid": os.getpid()},
                     {"state": "reverted"}, {"state": "conflict"}, {"state": "green", "after_reverts": ["a" * 40]}):
            with self.subTest(what):
                r, ev, ran = self.close(self.CMD, (sha, what.pop("state"), what))
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertTrue(ran, "no green record for this code: the criterion runs")
                self.assertNotIn("post-merge full suite", ev)

    def test_post_merge_green_on_another_code_tree_or_long_ago_proves_nothing(self):
        old = self.head()
        self.write("calc.py", SRC + "# changed\n")
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "change"], check=True)
        # T-5732: a green record of THIS task's own merge proves its criterion on a later tree (test_land_settle), so the
        # other-tree record here belongs to another task: only the T-5368 same-tree rule judges it.
        r, ev, ran = self.close(self.CMD, (old, "green", {"task": "T-9999"}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(ran, "an older code tree: the criterion runs")
        r, ev, ran = self.close(self.CMD, (self.head(), "green", {"at": "2020-01-01T00:00:00Z"}))
        self.assertTrue(ran, "a record past CACHE_DAYS proves nothing")

    def test_post_merge_proof_is_for_the_exact_names_command_only(self):
        sha = self.head()
        for cmd in ("python3 plugin/tests/run.py test_marked -k marked", "python3 plugin/tests/run.py -k marked",
                    "python3 plugin/tests/run.py", "python3 plugin/tests/run.py test_marked && true",
                    "python3 plugin/tests/run.py test_marked; true", "python3 plugin/tests/run.py $(true) test_marked",
                    "python3 plugin/tests/run.py ../test_marked", "python3 plugin/tests/run.py test_marked --fast",
                    "SAMPO_CACHE_FULL=1 python3 plugin/tests/run.py test_marked", "python3 other/run.py test_marked"):
            with self.subTest(cmd):
                r, ev, ran = self.close(cmd, (sha, "green", {}))
                self.assertNotIn("post-merge full suite", ev, cmd)

    def test_post_merge_proof_needs_the_named_test_to_exist(self):
        r, ev, ran = self.close("python3 plugin/tests/run.py test_nothing", (self.head(), "green", {}))
        self.assertNotEqual(r.returncode, 0, "a name that is no test file is not covered by a suite that never ran it")
        self.assertNotIn("post-merge full suite", ev)

    def test_a_dotted_name_or_a_module_with_no_test_is_run_not_proven(self):
        # T-5368 review: Module.Class (or a name matching nothing) fails "no test matches" when run: a green suite
        # that never ran that name proves nothing for it
        self.write("plugin/tests/test_empty.py", "import unittest\n\n\ndef helper():\n    return 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "empty"], check=True)
        sha = self.head()  # committed: a record proves only the tree the close runs on
        for cmd in ("python3 plugin/tests/run.py test_marked.Marked", "python3 plugin/tests/run.py test_marked.Nothing",
                    "python3 plugin/tests/run.py test_empty", "python3 plugin/tests/run.py test_marked test_empty"):
            with self.subTest(cmd):
                r, ev, ran = self.close(cmd, (sha, "green", {}))
                self.assertNotIn("post-merge full suite", ev, cmd)

    def test_a_record_covered_by_a_narrowed_run_proves_nothing(self):
        # T-5368 review: _pm_cover(how=...) marks merges green on a red-classes-alone run: the full suite never ran there
        sha = self.head()
        r, ev, ran = self.close(self.CMD, ("e" * 40, "green", {"covered_by": sha, "narrowed": True}))
        self.assertTrue(ran, "a narrowed cover is no full suite on this tree: the criterion runs")
        self.assertNotIn("post-merge full suite", ev)

    def test_a_cover_record_proves_only_with_an_explicit_not_narrowed(self):
        # T-5368 re-review: records written before the flag existed carry no `narrowed` key: they may be narrowed covers
        sha = self.head()
        r, ev, ran = self.close(self.CMD, ("e" * 40, "green", {"covered_by": sha}))
        self.assertTrue(ran, "an old cover record (no flag) is not known to be a full suite: the criterion runs")
        self.assertNotIn("post-merge full suite", ev)
        r, ev, ran = self.close(self.CMD, ("e" * 40, "green", {"covered_by": sha, "narrowed": False}))
        self.assertFalse(ran)
        self.assertIn("post-merge full suite", ev)

    def test_a_green_excused_by_unrelated_or_flaky_proves_no_criterion_naming_the_excused_module(self):
        # T-5368 re-review: lanes.pm_run sets green with unrelated=/flaky= for classes that were red: running them fails
        sha = self.head()
        for kv in ({"unrelated": ["test_marked.Marked"]}, {"unrelated": ["test_other.Other"]},
                   {"flaky": ["test_marked.Marked"]}, {"flaky": ["test_marked"], "unrelated": []}):
            with self.subTest(kv):
                r, ev, ran = self.close(self.CMD, (sha, "green", kv))
                self.assertTrue(ran, "an excused red class was never green here: the criterion runs")
                self.assertNotIn("post-merge full suite", ev)
        r, ev, ran = self.close(self.CMD, (sha, "green", {"flaky": ["test_other.Other"], "unrelated": []}))
        self.assertFalse(ran, "a flaky class of another module leaves this module's proof whole")
        self.assertIn("post-merge full suite", ev)

    def test_a_deferred_close_is_refused_when_the_trunk_code_tree_cannot_be_read(self):
        # T-5368 re-review: a None tree before the run must not switch the trunk-moved guard off
        from sampo import cli
        self.assertTrue(cli._trunk_unsteady(self.p, None))
        self.assertFalse(cli._trunk_unsteady(self.p, c.code_tree(self.p.root, "HEAD")))
        self.assertTrue(cli._trunk_unsteady(self.p, "0" * 40))

    def test_a_typed_note_equal_to_a_close_mark_cannot_forge_it(self):
        # T-5368 re-review: `task log` text goes to the Log: a note reading as the pending mark would owe a commit
        from sampo import train
        tid = self.fm_json("task", "new", "Change add", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("task", "log", tid, c.CLOSE_PENDING)
        self.fm("task", "log", tid, c.CLOSE_COMMITTED)
        b = c.find_brief(self.p, tid)
        self.assertFalse(train._commit_pending(b))
        self.fm("task", "log", tid, c.CLOSE_PENDING)
        self.assertFalse(train._commit_pending(c.find_brief(self.p, tid)), "a typed pending mark owes nothing")
        b = c.find_brief(self.p, tid)
        b.append_mark(c.CLOSE_PENDING)
        self.assertTrue(train._commit_pending(b), "fm's own write path still marks")

    def test_a_deferred_close_whose_trunk_moved_while_its_criteria_ran_records_nothing(self):
        # T-5368 review: phase 1 holds no lock now: a train's fast-forward can move trunk mid-run, and evidence stamped
        # after it would claim a tree the criteria never ran on
        mover = "echo '# moved' >> calc.py && git commit -qam moved"  # in the task's scope: only the move can refuse it
        r, ev, ran = self.close(mover, (self.head(), "green", {}), extra=("--defer-changelog",))
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("trunk moved", r.stdout + r.stderr)
        self.assertNotIn("calc.py", ev, "no evidence on a tree the criterion did not run on")
        self.assertNotEqual(c.find_brief(self.p, "T-0001").status, "done")

    def test_a_deferred_close_whose_trunk_moved_during_its_affected_run_is_refused_not_done(self):
        # T-5368 final review: the first check runs before the linked tests, which take minutes: a train may move trunk there
        import contextlib
        import io
        from unittest import mock
        from sampo import cli
        tid = self.fm_json("task", "new", "Change add", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)

        def moves(*a, **k):  # what a train's fast-forward does while the linked tests run
            self.write("calc.py", SRC + "# moved\n")
            subprocess.run(["git", "-C", self.repo, "commit", "-qam", "moved"], check=True)
        env = {"FOREMAN_HOME": self.home, "FOREMAN_INHIBITED": "1", "FOREMAN_DOCTOR_BENCH": "0",
               "FOREMAN_DOCTOR_BUILD": "0", "FOREMAN_SENTINEL": "off"}
        here, err = os.getcwd(), io.StringIO()
        os.chdir(self.repo)
        try:
            with mock.patch.dict(os.environ, env), mock.patch.object(cli, "_close_affected", moves), \
                    contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                rc = cli.main(["task", "finish", tid, "--audit", "self", "--run", "true", "--defer-changelog"])
        finally:
            os.chdir(here)
        self.assertNotEqual(rc, 0, err.getvalue())
        self.assertIn(cli.TREE_MOVED, err.getvalue())
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_a_deferred_close_on_a_steady_trunk_still_closes(self):
        r, ev, ran = self.close("true", extra=("--defer-changelog",))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(c.find_brief(self.p, "T-0001").status, "done")
        self.assertIn(c.CLOSE_PENDING, c.find_brief(self.p, "T-0001").section("Log"), "done and its commit owed, in one write")

    def test_the_evidence_is_labelled_a_post_merge_record_the_close_still_accepts(self):
        # T-5368 review: not a bare [ran] (which says fm ran the command): a distinct mark naming the merge
        sha = self.head()
        r, ev, ran = self.close(self.CMD, (sha, "green", {}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        line = next(l for l in ev.splitlines() if "post-merge full suite" in l)
        self.assertIn(f"[post-merge record {sha[:9]}]", line)
        self.assertIn("[ran]", line, "the gates read a [ran] pass: the criterion counts as proven")
        typed = c._unmarked("x [post-merge record abc] y")
        self.assertNotIn("[post-merge record", typed, "typed text can't forge the mark")


class ChildClosesTickParentStep(CloseSetup):
    """T-3524: a child task's close ticks the parent step that names it ('child T-N') with the child's own proof, and
    the parent names what is left open."""

    def test_a_child_close_ticks_the_parent_step_that_names_it_with_its_evidence(self):
        child = self.task("Change add")
        parent = self.fm_json("task", "new", "Parent: add and docs", "--type", "FEATURE", "--tier", "S",
                              "--ac", "works :: true", "--step", f"calc part from child {child}",
                              "--step", "write the docs", "--scope", "calc.py")["id"]
        r = self.finish(child)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        pb = c.find_brief(self.p, parent)
        steps = pb.steps()
        self.assertTrue(steps[0].done, r.stdout + r.stderr)
        self.assertTrue(pb.has_evidence(step=1), "the child's proof is the parent step's evidence")
        self.assertIn(child, " ".join(pb.evidence()), "the evidence names the child it came from")
        self.assertFalse(steps[1].done)
        self.assertNotEqual(pb.status, "done", "the parent is not closed while a step is left")
        self.assertIn("write the docs", r.stdout + r.stderr, "the close names what is left")
        self.assertIn("write the docs", pb.section("Log"), "the parent's log keeps what is left: a land discards stdout")

    def parent_of(self, child):
        return self.fm_json("task", "new", f"Parent of {child}", "--type", "FEATURE", "--tier", "S", "--ac",
                            "works :: true", "--step", f"part from child {child}", "--scope", "calc.py")["id"]

    def test_a_childs_close_that_ticks_the_last_step_names_the_parents_finish(self):  # T-6658 review: the all-done branch
        child = self.task("Change add")
        parent = self.parent_of(child)
        r = self.finish(child)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        pb = c.find_brief(self.p, parent)
        self.assertTrue(all(s.done for s in pb.steps()), r.stdout + r.stderr)
        self.assertEqual(pb.status, "verifying", "the parent's stat moves: its steps are done and only its finish is left")
        self.assertIn(f"sampo task finish {parent}", pb.section("Log"), "the parent's log names its close")

    def test_a_child_with_no_passing_run_ticks_nothing_and_says_so(self):  # T-6658 review: the no-proof branch
        from sampo import split
        child = self.task("Change add")
        parent = self.parent_of(child)
        out = split.tick_named_steps(self.p, c.find_brief(self.p, child))  # no run recorded on the child yet
        self.assertFalse(c.find_brief(self.p, parent).steps()[0].done)
        self.assertTrue(any("left no passing run" in line for line in out), out)

    def test_a_typed_evidence_section_cannot_carry_a_run_mark_the_tick_would_read(self):  # T-6658 review: task set --section
        from sampo import split
        child = self.task("Change add")
        parent = self.parent_of(child)
        forged = f"- (step 1) `true` → exit 0 [ran] [tree abc]"
        self.fm("task", "set", child, "--section", "Verification evidence", "--text", forged)
        cb = c.find_brief(self.p, child)
        self.assertNotIn(c._RAN_MARK, cb.section("Verification evidence"), "typed text can't forge a run")
        out = split.tick_named_steps(self.p, cb)
        self.assertFalse(c.find_brief(self.p, parent).steps()[0].done, out)

    def test_a_close_with_no_parent_naming_the_child_takes_no_project_lock(self):  # T-6658 review: check first, lock after
        from sampo import split
        child = self.task("Change add")
        with mock.patch.object(c, "lock", side_effect=AssertionError("locked")):
            self.assertEqual(split.tick_named_steps(self.p, c.find_brief(self.p, child)), [])

    def test_a_held_project_lock_ticks_nothing_and_says_so(self):  # T-6658 review: the LockTimeout branch
        from sampo import split
        child = self.task("Change add")
        parent = self.parent_of(child)
        with mock.patch.object(c, "lock", side_effect=c.LockTimeout("held")):
            out = split.tick_named_steps(self.p, c.find_brief(self.p, child))
        self.assertFalse(c.find_brief(self.p, parent).steps()[0].done)
        self.assertTrue(any("project lock was held" in line for line in out), out)


class FinishListsAll(ForemanTestCase):
    """T-4147: one refusal of sampo task finish names every field the close still lacks, each with its fix, before a
    gate or a verify command starts; --dry prints the same list and changes nothing, --json carries it as an array."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.marker = os.path.join(self.tmp, "gate-ran")
        self.p = c.find_project(self.repo)

    def m_fix(self):
        """An M FIX with its criterion's check touching the marker: a gate that ran would leave the marker behind."""
        interpretation, approach = valid_m_plan()
        tid = self.fm_json("task", "new", "Fix add", "--type", "FIX", "--tier", "M", "--interpretation", interpretation,
                           "--approach", approach, "--ac", f"works :: touch {self.marker}", "--step", "s",
                           "--scope", "src/**")["id"]
        self.fm("focus", tid)
        return tid

    def items(self, text):
        return [line.strip() for line in text.splitlines() if re.match(r"\s+\d+\. ", line)]

    def test_the_refusal_lists_all_the_missing_fields_with_their_fixes(self):
        tid = self.m_fix()
        r = self.fm("task", "finish", tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        items = self.items(r.stderr)
        for want in ("--audit", "audit missing: --lens", "give --run", "docs impact missing", "no red→green proof"):
            self.assertTrue(any(want in item for item in items), (want, r.stderr))
        self.assertIn(f"{len(items)} things missing", r.stderr, "the first line counts the list")
        self.assertIn("nothing ran", r.stderr)
        self.assertFalse(os.path.exists(self.marker), "a gate ran although the close was refused")
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_dry_lists_all_the_same_items_and_changes_nothing(self):
        tid = self.m_fix()
        full = self.fm("task", "finish", tid, check=False)
        before = len(c.ledger_tail(self.p, 100000))
        dry = self.fm("task", "finish", tid, "--dry", check=False)
        self.assertNotEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertEqual(self.items(dry.stdout + dry.stderr), self.items(full.stderr))
        self.assertEqual(len(c.ledger_tail(self.p, 100000)), before, "a dry listing wrote to the ledger")
        self.assertFalse(os.path.exists(self.marker))

    def test_json_lists_all_as_kind_text_fix_rows(self):
        tid = self.m_fix()
        text = self.fm("task", "finish", tid, check=False).stderr
        r = self.fm("task", "finish", tid, "--dry", "--json", check=False)
        rows = json.loads(r.stdout)
        self.assertEqual(len(rows), len(self.items(text)))
        self.assertEqual({tuple(sorted(row)) for row in rows}, {("fix", "kind", "text")})
        kinds = {row["kind"] for row in rows}
        self.assertTrue({"audit", "lens", "docs", "red_green", "evidence", "lesson", "why_not_caught"} <= kinds, kinds)
        self.assertTrue(all(row["fix"] and row["fix"] != row["text"] for row in rows if row["kind"] != "other"), rows)

    def listed(self, tid, *extra):
        """The one refusal's rows for a close with these flags (--dry --json: the same list, as data)."""
        r = self.fm("task", "finish", tid, "--dry", "--json", *extra, check=False)
        return json.loads(r.stdout)

    def of_kind(self, rows, kind):
        return [row for row in rows if row["kind"] == kind]

    def test_a_missing_audit_and_a_missing_lens_are_different_kinds(self):
        rows = self.listed(self.m_fix())
        (audit,), lens = self.of_kind(rows, "audit"), self.of_kind(rows, "lens")
        self.assertIn("--audit missing", audit["text"])
        self.assertTrue(lens and all("--lens" in row["text"] for row in lens), rows)

    def test_a_bad_lens_is_reported_once_not_also_as_a_missing_lens(self):
        tid = self.m_fix()
        rows = self.listed(tid, "--audit", "x", "--lens", "intent:")  # a known lens with no result
        mentions = [row for row in rows if "intent" in row["text"]]
        self.assertEqual(len(mentions), 1, mentions)
        self.assertIn("--lens takes", mentions[0]["text"])

    def test_the_red_full_check_joins_the_one_list(self):
        tid = self.m_fix()
        tree = c.worktree_tree(self.repo)[:12]
        c.log_event(self.p, "check_run", data={"tree": tree, "results": [
            {"cmd": "python3 tests/run.py", "exit": 1, "failing": ["test_x.X.test_y"]}]})
        rows = self.listed(tid)
        (red,) = [row for row in rows if "newest full sampo check" in row["text"]]
        self.assertIn("test_x.X.test_y", red["text"])
        self.assertGreater(len(rows), 1, "listed alone: the other missing fields went unsaid")

    def test_a_lane_close_without_its_changelog_line_joins_the_one_list(self):
        self.write_repo("CHANGELOG.md", "# Changelog\n\n## Unreleased\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "changelog"], check=True)
        tid = self.m_fix()
        subprocess.run(["git", "-C", self.repo, "checkout", "-q", "-b", f"foreman/{tid}"], check=True)
        rows = self.listed(tid)
        (log,) = self.of_kind(rows, "changelog")
        self.assertIn("--changelog", log["fix"])
        self.assertGreater(len(rows), 1)
        self.assertEqual(self.of_kind(self.listed(tid, "--changelog", "Fixed add (T-9)"), "changelog"), [])

    def test_a_credential_in_the_files_to_commit_joins_the_one_list(self):
        tid = self.m_fix()
        os.makedirs(os.path.join(self.repo, "src"), exist_ok=True)
        self.write_repo("src/leak.py", 'KEY = "' + "AKIA" + "Q7ZT4M2XK9" + "PL3VBN" + '"\n')
        rows = self.listed(tid, "--commit", "fix add")
        (leak,) = self.of_kind(rows, "commit")
        self.assertIn("credential", leak["text"])
        self.assertNotIn("AKIA", json.dumps(rows), "the key itself is never printed")
        self.assertGreater(len(rows), 1)

    def test_dry_with_commit_leaves_what_the_user_staged_staged(self):
        tid = self.m_fix()
        os.makedirs(os.path.join(self.repo, "src"), exist_ok=True)
        self.write_repo("src/a.py", "x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "src/a.py"], check=True)
        r = self.fm("task", "finish", tid, "--dry", "--commit", "fix add", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        staged = subprocess.run(["git", "-C", self.repo, "diff", "--cached", "--name-only"], capture_output=True,
                                text=True, check=True).stdout.split()
        self.assertEqual(staged, ["src/a.py"], "the dry probe touched the real index")
        self.assertFalse(os.path.exists(os.path.join(self.repo, ".git", "index.lock")))

    def test_dry_on_a_done_task_lists_nothing_as_text_and_as_json(self):
        tid = self.fm_json("task", "new", "Tiny", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true", "--step",
                           "s", "--scope", "src/**")["id"]
        self.fm("focus", tid)
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", env={"FOREMAN_SENTINEL": "off"})
        self.assertEqual(c.find_brief(self.p, tid).status, "done")
        text = self.fm("task", "finish", tid, "--dry", "--commit", "x", check=False)
        self.assertEqual(text.returncode, 0, text.stdout + text.stderr)
        self.assertIn("is done", text.stdout)
        as_json = self.fm("task", "finish", tid, "--dry", "--commit", "x", "--json", check=False)
        self.assertEqual(json.loads(as_json.stdout), [])

    def test_a_label_with_a_colon_inside_its_parentheses_keeps_its_whole_fix(self):
        from sampo import cli
        row = cli._gap_row("step 1 (Fix: parse): its last run failed; record a passing run (sampo task evidence T-1 "
                           "--step 1 --run CMD, or finish with --run CMD)")
        self.assertTrue(row["fix"].startswith("its last run failed; record a passing run"), row)
        row = cli._gap_row("edited outside scope [a: b, c]: x.py; widen it (sampo task set T-1 scope=…)")
        self.assertTrue(row["fix"].startswith("x.py; widen it"), row)

    def write_repo(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)


class GateEvidence(ForemanTestCase):
    """T-6049: sampo gates --evidence joins every gate refusal and review finding in the ledger to what followed (the task
    changed, its merge went red) and prints per gate: refusals, refusals followed by a change, later reds, and a removal
    candidate mark under a threshold. A refusal with no gate id is listed as unmeasured. Read-only."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def log(self, event, task=None, **data):
        c.log_event(self.p, event, task=task, data=data)

    def plan_refused(self, task, kind):
        self.log("plan_gate_refused", task, kinds=[kind], where="lane")

    def landed(self, task):
        self.log("lane_landed", task, base="a" * 9, tip="b" * 9, tasks=[task])

    def build(self):
        # a gate that cries wolf: six refusals, the task edited nothing after any of them (T-1 edited BEFORE its refusal)
        self.log("touched", "T-1", file="x.py", tool="Edit")
        for n in range(1, 7):
            self.plan_refused(f"T-{n}", "criteria")
            self.landed(f"T-{n}")
        # a useful gate: six refusals, each followed by an edit; one of the merges went red afterwards
        for n in range(11, 17):
            self.log("gate_refused", f"T-{n}", gate="close:docs", where="land")
            self.log("touched", f"T-{n}", file="docs.md", tool="Edit")
            self.landed(f"T-{n}")
        self.log("enforce", "T-11", kind="merge_refused", reason="red after merge: test_x.X", sha="c" * 9)
        # a gate that moved 1 of 5 refusals: 20%, not under the default threshold, under a looser one
        for n in range(51, 56):
            self.plan_refused(f"T-{n}", "approach")
        self.log("touched", "T-51", file="y.py", tool="Edit")
        # too few refusals to judge: never a removal candidate
        for n in (21, 22):
            self.plan_refused(f"T-{n}", "steps")
            self.landed(f"T-{n}")
        # review findings are gates too: lens tests, each followed by an edit
        for n in range(31, 36):
            self.log("finding", f"T-{n}", lens="tests", verdict="reported", text="a gap")
            self.log("step_edit", f"T-{n}", step=1)
        # two refusals with no gate id, and a self-change row no gate owns: unmeasured
        self.log("gate_refused", "T-41", gate="", where="land")
        self.log("gate_refused", "T-42", where="land")
        self.log("self_change_refused", rows=["a row of a gate nobody named"], sha="d" * 9)

    def report(self, *extra):
        self.build()
        got = self.fm_json("gates", "--evidence", *extra)
        return {r["gate"]: r for r in got["gates"]}, got

    def test_a_gate_that_never_changes_an_outcome_is_a_removal_candidate_and_a_useful_one_is_not(self):
        rows, got = self.report()
        wolf = rows["plan:criteria"]
        self.assertEqual((wolf["refusals"], wolf["changed"], wolf["red"], wolf["candidate"]), (6, 0, 0, True), wolf)
        useful = rows["close:docs"]
        self.assertEqual((useful["refusals"], useful["changed"], useful["red"], useful["candidate"]), (6, 6, 1, False), useful)
        self.assertNotIn("enforce", {r["gate"] for r in got["gates"]})  # a red after merge is a red, not a refusal
        self.assertNotIn("merge refused", rows)

    def test_a_small_sample_is_never_a_removal_candidate(self):
        rows, _ = self.report()
        self.assertEqual((rows["plan:steps"]["refusals"], rows["plan:steps"]["candidate"]), (2, False))

    def test_a_finding_counts_as_a_refusal_of_its_lens_and_an_edit_after_it_is_a_change(self):
        rows, _ = self.report()
        self.assertEqual((rows["review:tests"]["refusals"], rows["review:tests"]["changed"]), (5, 5))
        self.assertFalse(rows["review:tests"]["candidate"])

    def test_refusals_with_no_gate_id_are_listed_as_unmeasured_not_as_a_gate(self):
        rows, got = self.report()
        self.assertEqual(got["unmeasured"]["refusals"], 3, got["unmeasured"])
        self.assertNotIn("", rows)
        text = self.fm("gates", "--evidence").stdout
        self.assertIn("unmeasured", text)
        self.assertIn("removal candidate", text)
        self.assertIn("plan:criteria", text)

    def test_the_threshold_decides_the_mark_and_the_report_writes_nothing(self):
        self.build()
        ledger = os.path.join(self.p.dir, "ledger.jsonl")
        with open(ledger, "rb") as f:
            before = f.read()
        rows = {r["gate"]: r for r in self.fm_json("gates", "--evidence")["gates"]}
        row = rows["plan:approach"]
        self.assertEqual((row["refusals"], row["rate"], row["candidate"]), (5, 0.2, False))  # 1 of 5 moved: not under 20%
        rows = {r["gate"]: r for r in self.fm_json("gates", "--evidence", "--threshold", "0.5")["gates"]}
        self.assertTrue(rows["plan:approach"]["candidate"], rows["plan:approach"])
        self.assertFalse(rows["close:docs"]["candidate"], rows["close:docs"])
        with open(ledger, "rb") as f:
            self.assertEqual(f.read(), before)

    def test_a_threshold_that_is_not_a_share_is_refused_and_one_without_evidence_too(self):
        self.build()
        for bad in ("nan", "inf", "-inf", "0", "-0.1", "1.5"):
            r = self.fm("gates", "--evidence", "--threshold", bad, check=False)
            self.assertNotEqual(r.returncode, 0, bad)
            self.assertIn("--threshold", r.stdout + r.stderr, bad)
        r = self.fm("gates", "--threshold", "0.5", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--evidence", r.stdout + r.stderr)
        self.assertEqual(self.fm("gates", "--evidence", "--threshold", "1").returncode, 0)

    def test_refusals_logged_together_share_the_edit_that_follows_them(self):
        # T-6049: five findings of one lens in one batch, then one edit: all five were followed by a change (the window is
        # the task's, not the event's, so a batch is not scored 'no change' for lack of an event between its members)
        for _ in range(5):
            self.log("finding", "T-1", lens="tests", verdict="reported", text="a gap")
        self.log("step_edit", "T-1", step=1)
        for _ in range(5):
            self.log("gate_refused", "T-2", gate="close:docs", where="land")
        self.log("touched", "T-2", file="docs.md", tool="Edit")
        from sampo import gatemap
        rows = {r["gate"]: r for r in gatemap.evidence(self.p)["gates"]}
        for gate in ("review:tests", "close:docs"):
            self.assertEqual((rows[gate]["refusals"], rows[gate]["changed"], rows[gate]["candidate"]), (5, 5, False), gate)

    def test_a_repeat_refusal_with_no_edit_between_still_scores_no_change(self):
        for n in range(5):
            self.log("gate_refused", "T-1", gate="close:docs", where="land")
            self.log("gate_refused", "T-1", gate="close:docs", where="land")
        from sampo import gatemap
        row = {r["gate"]: r for r in gatemap.evidence(self.p)["gates"]}["close:docs"]
        self.assertEqual((row["refusals"], row["changed"], row["candidate"]), (10, 0, True))

    def test_a_hand_finish_refusal_logs_each_gap_with_its_explicit_gate_id(self):
        tid = self.fm_json("task", "new", "Change add", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        r = self.fm("task", "finish", tid, "--lens", "tests: ran it", check=False, env={"FOREMAN_SENTINEL": "off"})
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        ev = [e for e in c.ledger_events(self.p, ("gate_refused",)) if e.get("task") == tid]
        self.assertTrue(ev, r.stdout + r.stderr)
        self.assertEqual({e["data"]["where"] for e in ev}, {"finish"})
        self.assertTrue(all(e["data"]["gate"].startswith("close:") for e in ev), ev)
        self.assertEqual(len({e["data"]["gate"] for e in ev}), len(ev), "one refusal per gate, not per gap")
        self.assertIn("close:audit", {e["data"]["gate"] for e in ev}, r.stdout + r.stderr)
        rows = {g["gate"]: g for g in self.fm_json("gates", "--evidence")["gates"]}
        self.assertEqual(rows["close:audit"]["refusals"], 1)

    def test_a_real_plan_edit_after_a_refusal_reads_as_a_change(self):
        # T-6049 round 3: the events the plan verbs really log (ac_edit, ac_add, step_add, step_reword, task_set, dissent,
        # ...) answer a refusal; a list written from memory missed them and marked a fixed gate a removal candidate
        from sampo import gatemap
        edits = {"ac_edit": ("task", "ac", "{}", "edit", "1", "better :: true"),
                 "ac_add": ("task", "ac", "{}", "add", "another :: true"),
                 "step_add": ("task", "step", "{}", "add", "one more step"),
                 "step_reword": ("task", "step", "{}", "edit", "1", "reworded"),
                 "task_set": ("task", "set", "{}", "title=Renamed"),
                 "dissent": ("task", "dissent", "{}", "add", "an objection")}
        for gate, cmd in edits.items():
            tid = self.fm_json("task", "new", f"Edit {gate}", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                               "--step", "s", "--scope", "calc.py")["id"]
            self.log("gate_refused", tid, gate=f"close:{gate}", where="land")
            r = self.fm(*[x.format(tid) for x in cmd], check=False)
            self.assertEqual(r.returncode, 0, f"{cmd}: {r.stdout}{r.stderr}")
            self.assertIn(gate, [e["event"] for e in c.ledger_events(self.p) if e.get("task") == tid], gate)
        rows = {r["gate"]: r for r in gatemap.evidence(self.p)["gates"]}
        for gate in edits:
            self.assertEqual(rows[f"close:{gate}"]["changed"], 1, (gate, rows[f"close:{gate}"]))

    def test_only_a_reported_finding_is_a_refusal_of_its_lens(self):
        # a confirmed or rejected verdict judges a finding already reported (one more event for the same finding), and a
        # finding with no verdict is no call for a change: counting them inflates the gate's refusals
        from sampo import gatemap
        for n, verdict in enumerate(("reported", "reported", "confirmed", "rejected", None, "ok")):
            self.log("finding", f"T-{n}", lens="tests", **({"verdict": verdict} if verdict else {}), text="a gap")
        self.log("finding", "T-9", kind="tripwire", flag="x", verdict="reported")
        self.log("finding", "T-9", kind="tripwire", flag="x", verdict="rejected")
        rows = {r["gate"]: r for r in gatemap.evidence(self.p)["gates"]}
        self.assertEqual(rows["review:tests"]["refusals"], 2, rows["review:tests"])
        self.assertEqual(rows["review:tripwire"]["refusals"], 1, rows["review:tripwire"])

    def test_the_ledger_read_is_bounded_and_days_narrows_it(self):
        from sampo import gatemap
        for n in range(40):
            self.log("gate_refused", f"T-{n}", gate="close:docs", where="land")
        with mock.patch.object(gatemap, "WINDOW", 10):
            row = {r["gate"]: r for r in gatemap.evidence(self.p)["gates"]}["close:docs"]
        self.assertEqual(row["refusals"], 10, "the last WINDOW ledger events, not the whole ledger")
        old = {"ts": "2020-01-01T00:00:00Z", "event": "gate_refused", "task": "T-1",
               "data": {"gate": "close:audit", "where": "land"}}
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(old) + "\n")
        self.log("gate_refused", "T-2", gate="close:audit", where="land")
        rows = {r["gate"]: r for r in self.fm_json("gates", "--evidence")["gates"]}
        self.assertEqual(rows["close:audit"]["refusals"], 2)
        rows = {r["gate"]: r for r in self.fm_json("gates", "--evidence", "--days", "30")["gates"]}
        self.assertEqual(rows["close:audit"]["refusals"], 1, "--days leaves the event of 2020 out")
        for bad in ("0", "-3", "x", "99999999"):
            r = self.fm("gates", "--evidence", "--days", bad, check=False)
            self.assertNotEqual(r.returncode, 0, bad)
            self.assertIn("--days", r.stdout + r.stderr, bad)
        r = self.fm("gates", "--days", "30", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--evidence", r.stdout + r.stderr)

    def test_a_land_close_refusal_the_finish_logged_exits_with_its_own_code_and_a_hand_finish_keeps_1(self):
        from sampo import cli, train
        tid = self.fm_json("task", "new", "Change add", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        env = {"FOREMAN_SENTINEL": "off"}
        hand = self.fm("task", "finish", tid, "--lens", "tests: ran it", check=False, env=env)
        land = self.fm("task", "finish", tid, "--lens", "tests: ran it", "--defer-changelog", check=False, env=env)
        self.assertEqual(hand.returncode, 1, hand.stdout + hand.stderr)
        self.assertEqual(land.returncode, cli.LOGGED_RC, land.stdout + land.stderr)
        self.assertIn("nothing ran", land.stderr)
        src = inspect.getsource(train._close) + inspect.getsource(train._commit_close)
        self.assertNotIn("nothing ran", src, "the land reads the finish's exit code, never its text")
        self.assertIn("LOGGED_RC", src)

    def test_a_refusal_names_its_gate_by_the_call_that_logs_it_never_by_its_text(self):
        c.log_gate_refused(self.p, "close:lesson", task="T-2", where="land", why="no DOCS line; no CHANGELOG line")
        c.log_gate_refused(self.p, "", task="T-3")
        c.log_gate_refused(self.p, "close:audit\x1b[31m" + "x" * 99, task="T-4")
        gates = [e["data"]["gate"] for e in c.ledger_events(self.p, ("gate_refused",))]
        self.assertEqual(gates[0], "close:lesson")
        self.assertEqual(gates[1], "")
        self.assertLessEqual(len(gates[2]), 60)
        self.assertNotIn("\x1b", gates[2])
        self.assertFalse(hasattr(c, "close_gate_id"), "the text guess is gone")


class MergedTrunkLaneGates(TrainCase):
    """T-7297: a lane that merged trunk is judged by its close gates on its own change. task_base is where the task
    started, so trunk's commits since then read as the lane's; lane_base is the merge-base with trunk, and the gates
    that diff from the task's start must read from it."""

    def merged_lane(self, tid, trunk_file, trunk_text):
        """Trunk moves (trunk_file), then the lane merges trunk. Returns the lane's project and its brief."""
        lane = c.find_brief(c.find_project(self.repo), tid).meta["lane"]
        path = os.path.join(self.repo, trunk_file)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(trunk_text)
        self.git("add", trunk_file)
        self.git("commit", "-qm", f"trunk: {trunk_file}")
        subprocess.run(["git", "-C", lane, "merge", "-q", "--no-ff", "-m", "merge main", "main"], check=True,
                       capture_output=True)
        lp = c.find_project(lane)
        return lp, c.find_brief(lp, tid)

    def test_the_own_change_leaves_out_the_files_trunk_changed_after_the_start(self):
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "trunk/t.txt", "trunk\n")
        files = cli._own_view(lp, b, c.lane_base(lp.root, b)).files  # the base the closing gates read from
        self.assertIn("lane1.txt", files)
        self.assertNotIn("trunk/t.txt", files, "trunk's file is not the lane's change")

    def test_the_tests_only_gate_judges_the_lanes_tests_not_trunks_code(self):
        tid = self.lane(1, "tests/test_lane1.py")  # the lane's own change: a test file
        lp, b = self.merged_lane(tid, "calc.py", "X = 1\n")
        b.meta["tests_only"] = "fix"  # the plan let the change through as test-only
        c.save_brief(lp, b)
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}):  # the gate is off when the env says so
            self.assertEqual(cli._tests_only_gaps(lp, b), [])

    def test_the_self_docs_gate_ignores_the_cli_change_trunk_made(self):
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "plugin/lib/sampo/cli.py", "# trunk\n")
        with mock.patch.object(doctor, "check_self_docs", return_value=mock.Mock(status="FAIL", detail="stale")):
            self.assertEqual(cli._self_docs_gaps(lp, b), [])

    def test_the_self_docs_gate_still_counts_the_lanes_own_cli_change(self):
        tid = self.lane(1, "plugin/lib/sampo/cli.py")
        lp, b = self.merged_lane(tid, "trunk.txt", "x\n")
        with mock.patch.object(doctor, "check_self_docs", return_value=mock.Mock(status="FAIL", detail="stale")):
            self.assertEqual(len(cli._self_docs_gaps(lp, b)), 1)

    def test_the_self_docs_gate_counts_a_lanes_new_verb_file(self):  # T-10731 review: a verb is one file in verbs/ now
        tid = self.lane(1, "plugin/lib/sampo/verbs/zed.py")
        lp, b = self.merged_lane(tid, "trunk.txt", "x\n")
        with mock.patch.object(doctor, "check_self_docs", return_value=mock.Mock(status="FAIL", detail="stale")):
            self.assertEqual(len(cli._self_docs_gaps(lp, b)), 1)

    def test_the_self_docs_gate_reads_the_lane_tree_it_is_given_not_the_running_checkout(self):
        tid = self.lane(1, "plugin/lib/sampo/cli.py")
        lp, b = self.merged_lane(tid, "trunk.txt", "x\n")
        with mock.patch.object(doctor, "check_self_docs", return_value=mock.Mock(status="PASS", detail="")) as check:
            cli._self_docs_gaps(lp, b, tree=lp.root)
        check.assert_called_once_with(lp.root, os.path.join(lp.root, "plugin"))

    def test_self_docs_gate_ignores_a_dirty_main_master_naming_a_fake_command(self):
        self.write_master()  # committed, clean on the lane's base
        tid = self.lane(1, "plugin/lib/sampo/cli.py")
        with open(os.path.join(self.repo, "MASTER.md"), "w") as f:  # the main checkout's uncommitted doc line
            f.write("# Master\n`fm fakecmd` does a thing\n")
        lp, b = self.merged_lane(tid, "trunk.txt", "x\n")

        # stands in for the verdict only: the minimal fixture can't pass the real check (no README, install.sh or map),
        # so this test pins which tree is judged; the real judgement is test_doctor's self-docs tests
        def fake_check(home=None, plugin=None):  # reads the MASTER.md of whichever tree it is asked about
            with open(os.path.join(home or self.repo, "MASTER.md")) as f:
                text = f.read()
            stale = "fm fakecmd" in text
            return mock.Mock(status="FAIL" if stale else "PASS", detail="fakecmd is not an fm command")

        with mock.patch.object(doctor, "check_self_docs", side_effect=fake_check):
            self.assertEqual(cli._self_docs_gaps(lp, b, tree=lp.root), [],
                             "the lane's own MASTER.md is clean; main's dirty copy must not refuse its close")

    def test_the_accept_close_refusals_pass_the_lane_path_as_the_self_docs_tree(self):
        tid = self.lane(1, "plugin/lib/sampo/cli.py")
        lp, b = self.merged_lane(tid, "trunk.txt", "x\n")
        p = c.find_project(self.repo)
        with mock.patch.object(cli, "_self_docs_gaps", return_value=[]) as gate:
            train._close_refusals(p, c.find_brief(p, tid), lp.root)
        self.assertEqual(gate.call_args.kwargs.get("tree"), lp.root, "accept reads the lane's docs, not the main checkout's")

    def test_self_docs_escapes_control_characters_in_names_it_echoes(self):
        self.assertEqual(doctor._printable("plugin/skills/evil\x1b]0;x\x07.md"), "plugin/skills/evil\\x1b]0;x\\x07.md")

    def test_the_file_map_gate_ignores_a_plugin_entry_only_trunk_added(self):
        self.write_master()
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "plugin/trunkpkg/mod.py", "x = 1\n")
        detail = "on disk but not in the map: plugin/trunkpkg"
        with mock.patch.object(doctor, "check_file_map", return_value=mock.Mock(status="FAIL", detail=detail)):
            self.assertEqual(cli._file_map_gaps(lp, b), [])

    def test_the_task_view_diff_leaves_out_the_files_trunk_changed(self):
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "trunk/t.txt", "trunk\n")
        touches, risky, gone, diff = cli._task_view(lp, b)
        self.assertIn("lane1.txt", diff or "")
        self.assertNotIn("trunk/t.txt", diff or "", "trunk's file is not in the lane's diff")

    def test_the_tier_drift_gate_does_not_size_a_trunk_file_as_the_lanes(self):
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "trunk/big.txt", "x\n" * 2000)  # a large file trunk added, not the lane
        self.assertIsNone(cli._tier_drift(lp, b, ["lane1.txt", "trunk/big.txt"]))

    def test_the_proof_gate_ignores_a_fmproved_path_only_trunk_changed(self):
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "trunk/t.txt", "trunk\n")
        with open(os.path.join(lp.root, ".fmproved"), "w") as f:
            f.write("trunk/*\n")
        self.assertEqual(cli._proved_gaps(lp, b), [])

    def test_the_infra_gate_lists_only_the_lanes_own_files(self):
        from sampo import infra
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "infra/main.tf", "# trunk\n")
        self.assertNotIn("infra/main.tf", infra.touched(lp, b), "trunk's infra file is not the lane's to validate")
        self.assertIn("lane1.txt", infra.touched(lp, b))

    def test_the_done_gate_docs_check_judges_the_lanes_own_docs_base(self):
        tid = self.lane(1, "lane1.txt", tier="M")  # an M close owes its docs impact
        lp, b = self.merged_lane(tid, "docs/trunk.md", "# Trunk\n")
        from sampo import docs as sdocs
        with mock.patch.object(sdocs, "task_docs", wraps=sdocs.task_docs) as spy:
            cli._done_only_gaps(lp, b, mock.Mock(docs="docs/trunk.md"))
        trunk_head = subprocess.run(["git", "-C", self.repo, "rev-parse", "main"], capture_output=True, text=True,
                                    check=True).stdout.strip()
        self.assertEqual(spy.call_args.args[2], trunk_head, "the docs check diffs from the trunk the lane merged")

    def test_the_landed_line_names_no_trunk_file_once_the_lane_merged_trunk(self):
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "trunk/t.txt", "trunk\n")
        landed = cli._landed(lp, b)
        self.assertNotIn("trunk/t.txt", landed)
        self.assertNotIn("unknown", landed, "the lane's start point still reads from its merge with trunk")

    def test_the_done_verb_docs_check_diffs_from_the_trunk_the_lane_merged(self):
        tid = self.lane(1, "lane1.txt", tier="M")  # an M close owes its docs impact
        lp, b = self.merged_lane(tid, "docs/trunk.md", "# Trunk\n")
        import contextlib
        import io
        from sampo import docs as sdocs
        trunk_head = subprocess.run(["git", "-C", self.repo, "rev-parse", "main"], capture_output=True, text=True,
                                    check=True).stdout.strip()
        env = {"FOREMAN_HOME": self.home, "FOREMAN_INHIBITED": "1", "FOREMAN_DOCTOR_BENCH": "0",
               "FOREMAN_DOCTOR_BUILD": "0", "FOREMAN_SENTINEL": "off"}
        here, err = os.getcwd(), io.StringIO()
        os.chdir(lp.root)
        try:
            with mock.patch.dict(os.environ, env), mock.patch.object(sdocs, "check_docs", wraps=sdocs.check_docs) as spy, \
                    contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                cli.main(["task", "done", tid])
        finally:
            os.chdir(here)
        self.assertTrue(spy.called, err.getvalue())
        self.assertEqual(spy.call_args.args[2], trunk_head, "the docs check diffs from the trunk the lane merged")

    def test_owed_companions_do_not_claim_a_trunk_file_for_the_lane(self):
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "plugin/lib/sampo/trunkmod.py", "x = 1\n")
        self.assertEqual(cli._owed_companions(lp, b, {"plugin/lib/sampo/trunkmod.py"}), set())

    def test_commit_task_commits_only_the_lanes_own_uncommitted_file(self):
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "trunk/t.txt", "trunk\n")
        with open(os.path.join(lp.root, "extra.txt"), "w") as f:
            f.write("extra\n")
        cli._commit_task(lp, b, "lane extra")
        files = subprocess.run(["git", "-C", lp.root, "show", "--name-only", "--format=", "HEAD"], capture_output=True,
                               text=True, check=True).stdout.split()
        self.assertEqual(files, ["extra.txt"])

    def test_a_lane_the_trunk_already_holds_still_names_its_own_files(self):
        """A lane merged into main with no later commit: its tip is main's ancestor, so lane_base is the tip itself,
        and a read from it found nothing. Its own files are what the lane brought in."""
        tid = self.lane(1, "lane1.txt")
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "--no-ff", "-m", f"Merge {tid}: lane 1", "foreman/lane1"],
                       check=True, capture_output=True)
        lp = c.find_project(c.find_brief(c.find_project(self.repo), tid).meta["lane"])
        b = c.find_brief(lp, tid)
        self.assertNotIn("no file changes", cli._landed(lp, b))
        self.assertIn("lane1.txt", cli._task_files(lp, b)[0])

    def test_a_landed_lane_names_no_trunk_file_trunk_changed_after_its_merge_with_trunk(self):
        """The lane merged trunk, then trunk moved on, then the lane landed in main: its tip is main's ancestor, so
        the base must still be the trunk point the lane merged, not its start (which counts trunk's commits)."""
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "trunk/t.txt", "trunk\n")  # lane merged trunk's first change
        self.git("commit", "-q", "--allow-empty", "-m", "trunk: later")
        self.git("merge", "-q", "--no-ff", "-m", f"Merge {tid}: lane 1", "foreman/lane1")  # the lane lands in main
        files = cli._own_view(lp, b, c.lane_base(lp.root, b)).files  # the base the closing gates read from
        self.assertIn("lane1.txt", files)
        self.assertNotIn("trunk/t.txt", files, "trunk's file is not the lane's change, even after the landing")

    def test_audit_prep_diff_leaves_out_the_files_trunk_changed(self):
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "trunk/t.txt", "trunk\n")
        out = self.fm("audit", "prep", tid, cwd=lp.root).stdout
        diff_path = next(line.split("Diff: ", 1)[1] for line in out.splitlines() if line.startswith("Diff: "))
        with open(diff_path) as f:
            diff = f.read()
        self.assertIn("lane1.txt", diff)
        self.assertNotIn("trunk/t.txt", diff, "trunk's file is not the lane's audit diff")

    def test_audit_tree_past_merges_keeps_the_lanes_tree_when_trunk_only_moved(self):
        tid = self.lane(1, "lane1.txt")
        lp, b = self.merged_lane(tid, "trunk/t.txt", "trunk\n")
        tree = subprocess.run(["git", "-C", lp.root, "rev-parse", "HEAD^{tree}"], capture_output=True, text=True,
                              check=True).stdout.strip()
        self.assertIn(tree, c.audit_tree_past_merges(lp, b, tree))

    def write_master(self):
        with open(os.path.join(self.repo, "MASTER.md"), "w") as f:
            f.write("# Master\n")
        self.git("add", "MASTER.md")
        self.git("commit", "-qm", "master")


class AcceptStampsLandProof(tac.AcceptCase):
    """T-6658 review: the land runs a criterion only if the real accept stamped it (accepted_verify): these tests drive
    train.accept, not a hand-set stamp, and fail if the accept stops writing it."""

    def launched(self, kind="FEATURE"):
        from sampo import bus
        tid = self.a_lane(1)
        self.record_clean_run(tid)
        b = self.brief(tid)
        b.meta["builder_proc"] = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"
        b.meta["type"] = kind
        for k in ("accepted_tip", "reviewed_tip", "accepted_verify"):
            b.meta.pop(k, None)
        c.save_brief(self.p, b)
        return tid

    def settle(self, tid):
        runs = []

        def fake(argv, cwd=None, timeout=None):
            runs.append(" ".join(argv))
            return subprocess.CompletedProcess(argv, 1, "", "")
        with mock.patch.object(train, "_prove_run", side_effect=fake):
            train._settle_proof(self.p, tid)
        return runs

    def test_the_accept_stamps_the_criteria_it_saw_and_the_land_runs_only_those(self):
        tid = self.launched()
        seen = [cmd for _, cmd in self.brief(tid).verify_cmds() if cmd]
        self.assertTrue(seen)
        self.assertNotIn("not queued", self.accept(tid, no_check=True))
        self.assertEqual(self.meta_of(tid).get("accepted_verify"), seen, "the accept stamps the criteria it reviewed")
        later = self.brief(tid)
        later.add_ac("added after the accept", "touch planted.txt")
        c.save_brief(self.p, later)
        runs = self.settle(tid)
        self.assertTrue(any(seen[0] in r for r in runs), runs)
        self.assertFalse(any("touch planted.txt" in r for r in runs), runs)

    def test_a_lane_with_no_stamp_has_no_criterion_run_by_the_land(self):
        tid = self.launched()
        self.assertEqual(self.settle(tid), [])

    def test_a_non_fix_task_gets_the_same_proof_run(self):  # T-6658 review: the proof applies to any type
        tid = self.launched("CHORE")
        self.assertNotIn("not queued", self.accept(tid, no_check=True))
        self.assertTrue(self.settle(tid))


if __name__ == "__main__":
    unittest.main()
