"""T-0705 (Frontier 05, first slice): ambient verification. Affected tests run after each edit, out of the model's
turns; only a flip reaches it, once; a pass never closes a step (T-0994)."""
import json
import os
import subprocess
import sys
import unittest

from test_hooks import HookCase, parse

from sampo import core as c

SYNC = {"FOREMAN_AMBIENT_SYNC": "1"}
GOOD = "def add(a, b):\n    return a + b\n"
TEST = "import unittest\nimport calc\n\n\nclass T(unittest.TestCase):\n    def test_add(self):\n" \
       "        self.assertEqual(calc.add(1, 2), 3)\n"


class AmbientVerdict(unittest.TestCase):
    def test_an_unconfirmed_first_red_has_no_verdict_even_with_a_missing_footer(self):
        from sampo import ambient
        output = ("run.py: unconfirmed failure: test_calc.T (exit 1), confirmation did not finish\n"
                  "INCOMPLETE (unconfirmed failure)\nrun.py: unconfirmed failure, confirmation did not finish\n")
        for text in (output, "", None):
            with self.subTest(text=text):
                cut = ambient._no_verdict(125, text, 120)
                self.assertIn("unconfirmed", cut or "")
                self.assertIn("no verdict", cut)
        self.assertIsNone(ambient._no_verdict(1, output, 120), "only the reserved exit marks it unconfirmed")

    def test_a_confirmed_failure_line_still_wins_over_exit_125(self):
        from sampo import ambient
        for red in ("FAIL: test_calc.T.test_x", "ERROR: test_calc.T.test_x", "  failed class: test_calc.T",
                    "FAILED (1 classes: test_calc.T)", "FAILED test_calc.py::test_x"):
            self.assertIsNone(ambient._no_verdict(125, red + "\nINCOMPLETE (unconfirmed failure)", 120), red)

    def test_each_kill_code_is_an_outside_end_with_no_verdict(self):  # T-11666: -2, -9, -15 and 137 are the same external stops
        from sampo import ambient
        for code in (-2, -9, -15, 137):
            with self.subTest(code=code):
                self.assertTrue(ambient.ended_from_outside(code, ""))
                self.assertIn("ended from outside (no verdict)", ambient._no_verdict(code, "", 120))
                red = "FAIL: test_calc.T.test_x\n"
                self.assertFalse(ambient.ended_from_outside(code, red), "a red line is a red, whatever ended the run")
                self.assertIsNone(ambient._no_verdict(code, red, 120))
        self.assertFalse(ambient.ended_from_outside(-11, ""), "a signal exit with no run.py INCOMPLETE line is no outside end")



class CheckHandoff(unittest.TestCase):
    """T-4259. No subprocess, sleeps or checkouts. Consume only a live peer's exact successful run."""
    def setUp(self):
        import tempfile
        from types import SimpleNamespace
        from unittest import mock
        from sampo import ambient
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = SimpleNamespace(dir=tmp.name, root=tmp.name, lane=None)
        self.a = ambient
        self.cmd, self.tests, self.env = "test command private-argument", ["unit"], {"PATH": "fixture-private"}
        for name, value in (("env_id", "environment"), ("worktree_tree", "tree"), ("read_meta", {"ambient": True})):
            patch = mock.patch.object(c, name, return_value=value)
            self.addCleanup(patch.stop)
            setattr(self, name, patch.start())

    def offer(self):
        token = self.a.begin_check(self.p, self.cmd, self.env, tests=self.tests)
        self.assertTrue(token)
        return token

    def joins(self, during, **changes):
        from unittest import mock

        def wait(busy, *args, **kwargs):
            if not busy():
                return False
            during()
            return True

        with mock.patch.object(c, "wait_while", wait):
            return self.a._joined(self.p, changes.get("cmd", self.cmd), changes.get("tests", self.tests),
                                  changes.get("env", self.env), changes.get("tree", "tree"))

    def test_silence_skips_truncation_missing_and_old_passes_do_not_count(self):
        valid = "Ran 3 tests in 0.1s\n\nOK"
        for code, out in ((0, ""), (0, "OK"), (0, "collected 3 items\nOK"), (0, "Ran 0 tests in 1s\nOK"),
                          (0, valid + " (skipped=1)"), (0, valid + "\nINCOMPLETE"), (1, valid), (124, valid)):
            with self.subTest(output=out, code=code):
                token = self.offer()
                self.assertFalse(self.joins(lambda: self.a.end_check(self.p, token, self.cmd, code, out)))
        token = self.offer()
        self.a.end_check(self.p, token, self.cmd, 0, valid)
        self.assertFalse(self.joins(lambda: None), "completed before this join")
        self.offer()
        self.assertFalse(self.joins(lambda: None), "missing completion, even with a previous pass")
        self.assertIsNone(self.a.begin_check(self.p, self.cmd, {"FOREMAN_SKIP_TESTS": "unit"}))

    def test_disabled_idle_ambient_adds_no_snapshot(self):
        self.read_meta.return_value = {}
        self.assertIsNone(self.a.begin_check(self.p, self.cmd, self.env, tests=self.tests))
        self.worktree_tree.assert_not_called()
        self.env_id.assert_not_called()

    def test_a_snapshot_taken_before_waiting_cannot_advertise_a_different_tree(self):
        self.worktree_tree.return_value = "after"
        self.assertIsNone(self.a.begin_check(self.p, self.cmd, self.env, tree="before"))
        self.env_id.assert_not_called()
        self.assertTrue(self.a.begin_check(self.p, self.cmd, self.env, tree="after"))
        self.assertEqual(self.worktree_tree.call_count, 2)

    def test_different_inputs_and_unready_gate_never_wait(self):
        from unittest import mock
        def unexpected():
            self.fail("unrelated or waiting gate must not be joined")
        with mock.patch.object(c, "gates_live", return_value={"pid": os.getpid(), "root": self.p.root}):
            self.assertFalse(self.joins(unexpected))  # gate still waiting for ambient
        self.offer()
        for changed in ({"cmd": "other"}, {"tests": ["two"]}, {"env": {"PATH": "elsewhere"}}, {"tree": "other"}):
            self.assertFalse(self.joins(unexpected, **changed))
        with mock.patch.object(sys, "executable", "/different/python"):
            self.assertFalse(self.joins(unexpected))
        with mock.patch.object(c, "proc_ticks", return_value=0):
            self.assertFalse(self.joins(unexpected))
        with open(os.path.join(self.a._dir(self.p), "checking.json")) as f:
            receipt = f.read()
        self.assertNotIn("private", receipt)

    def test_late_arrivals_and_reused_process_ids_never_begin_waiting(self):
        from unittest import mock
        token = self.offer()
        current = self.a._sharing(self.p, "checking.json")
        def unexpected():
            self.fail("no live check to wait for")
        with mock.patch.object(c, "proc_ticks", return_value=current["ticks"] + 1):
            self.assertFalse(self.joins(unexpected))
        self.a.end_check(self.p, token, self.cmd, 0, "Ran 1 test in 0.1s\nOK")
        self.assertFalse(self.joins(unexpected))

    def test_do_not_follow_links_or_read_oversized_receipts(self):
        path = os.path.join(self.a._dir(self.p), "checking.json")
        with open(path, "w") as f:
            f.write('{"id":"test"}' + ' ' * 2048)
        self.assertEqual(self.a._sharing(self.p, "checking.json"), {})
        with open(path, "w") as f:
            f.write('{"id":"test"}')
        os.symlink(path, os.path.join(self.a._dir(self.p), "checked.json"))
        self.assertEqual(self.a._sharing(self.p, "checked.json"), {})

    def test_change_during_wait_or_a_new_owner_forces_a_fresh_run(self):
        from unittest import mock
        for change in ("tree", "env", "dirty", "edit-revert", "replaced", "none"):
            token = self.offer()
            def finish():
                if change == "tree":
                    self.worktree_tree.return_value = "changed"
                if change == "env":
                    self.env_id.return_value = "changed"
                if change == "dirty":
                    open(os.path.join(self.a._dir(self.p), "dirty"), "w").close()
                if change == "edit-revert":
                    with mock.patch.object(c, "read_meta", return_value={}):
                        self.a.after_edit(self.p, os.path.join(self.p.root, "example"))
                if change == "replaced":
                    self.offer()
                self.a.end_check(self.p, token, self.cmd, 0, "Ran 3 tests in 0.1s\n\nOK")
            with self.subTest(change=change):
                self.assertEqual(self.joins(finish), change == "none")
            self.worktree_tree.return_value = "tree"
            self.env_id.return_value = "environment"
            if change == "dirty":
                os.remove(os.path.join(self.a._dir(self.p), "dirty"))


class Ambient(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.write("calc.py", GOOD)
        self.write("test_calc.py", TEST)
        self.write(".gitignore", "__pycache__/\n")  # a test run's bytecode is not a change to the tree
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "calc"], check=True)
        self.fm("check", "affected", "python3 -m unittest -q {names}")
        self.tid = self.task(type_="FEATURE", steps=("change add", "wire it"))

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def edit(self, text):
        self.write("calc.py", text)
        self.hook("PostToolUse", {"tool_name": "Edit", "tool_input": {"file_path": os.path.join(self.repo, "calc.py")},
                                  "tool_response": {}}, env=SYNC, timeout=60)

    def note(self):
        r = parse(self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "ls"}})) or {}
        return (r.get("hookSpecificOutput") or {}).get("additionalContext") or ""

    def test_an_edit_in_a_lane_starts_no_run_that_would_be_refused(self):  # T-4287
        from unittest import mock
        from sampo import ambient
        self.fm("check", "ambient", "on")
        lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "lane", lane], check=True)
        self.assertIn("main session's to change", self.fm("check", "ambient", "run", cwd=lane, check=False).stderr)
        env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_NO_BACKGROUND", "FOREMAN_AMBIENT_SYNC")}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(c, "host_strain", return_value=False), \
                mock.patch.object(ambient.subprocess, "Popen") as started:
            inside, main = c.find_project(lane), self.project()
            self.assertTrue(inside.lane)
            ambient.after_edit(inside, os.path.join(inside.root, "calc.py"))
            started.assert_not_called()
            ambient.after_edit(main, os.path.join(main.root, "calc.py"))
            self.assertEqual(started.call_count, 1, "the main checkout still runs")

    def test_off_by_default(self):
        self.edit("def add(a, b):\n    return a - b\n")
        self.assertNotIn("Ambient", self.note())

    def test_a_flip_is_reported_once_and_a_pass_never_closes_the_step(self):
        self.fm("check", "ambient", "on")
        self.edit("def add(a, b):\n    return a - b\n")
        first = self.note()
        self.assertIn("now fail", first)
        self.assertIn("test_calc", first)
        self.assertNotIn("Ambient", self.note(), "a flip is said once")
        self.edit("def add(a, b):\n    return a - b  # still wrong\n")
        self.assertNotIn("Ambient", self.note(), "still failing is not a flip")
        self.edit(GOOD)
        back = self.note()
        self.assertIn("pass again", back)
        # T-0994: a pass mid-step says nothing about the step being done (it closed T-0989's 'docs' step); the note
        # says how to record it when it is
        self.assertIn(f"fm task evidence {self.tid} --step 1 --run", back)
        b = c.find_brief(self.project(), self.tid)
        self.assertFalse(b.has_evidence(step=1), b.evidence())

    def verdict(self):
        try:
            with open(os.path.join(self.project().dir, "ambient", "verdict.json")) as f:
                return json.load(f)
        except OSError:
            return None

    def focus_task(self):
        """A task whose criterion passes, focused before any edit (its base is the tree it starts from)."""
        tid = self.fm_json("task", "new", "Add", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        return tid

    def close(self, tid):
        """The close runs (or reuses) the affected tests for the edits since the task's base."""
        return self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False,
                       env={"FOREMAN_SENTINEL": "off"})

    def close_events(self):
        return c.ledger_events(self.project(), ("close_affected",))

    def test_a_clean_ambient_run_records_a_pass_for_the_tree_it_ran_on(self):
        # T-3270: the close reuses this verdict only for the same command on the same working tree
        self.fm("check", "ambient", "on")
        self.edit(GOOD + "# touched\n")
        v = self.verdict()
        self.assertIsNotNone(v)
        self.assertEqual(v["exit"], 0)
        self.assertIn("test_calc", v["cmd"])
        self.assertEqual(v["tree"], c.worktree_tree(self.repo))

    def test_the_ambient_run_is_niced_so_it_never_competes_with_a_gate(self):  # T-4267
        self.fm("check", "affected", "python3 -c 'import os; open(\"nice.txt\", \"w\").write(str(os.nice(0)))' {names}")
        self.fm("check", "ambient", "on")
        self.edit(GOOD + "# touched\n")
        with open(os.path.join(self.repo, "nice.txt")) as f:
            self.assertEqual(int(f.read()), min(19, os.nice(0) + c.NICE_LANE), "ran at the lane gates' nice, over ours")

    def test_only_a_prior_green_here_allows_relative_edit_scope(self):
        from sampo import ambient
        p = self.project()
        path = os.path.join(ambient._dir(p), "last.json")
        edits = ["src/one.py", "src/two.py"]
        self.assertIsNone(ambient._scope(p, edits))
        for last in ({"root": p.root, "exit": 1}, {"root": "/other", "exit": 0}, {"exit": 0}, {}):
            c.write_atomic(path, json.dumps(last))
            self.assertIsNone(ambient._scope(p, edits))
        c.write_atomic(path, json.dumps({"root": p.root, "exit": 0}))
        self.assertEqual(ambient._scope(p, edits), edits)
        self.assertIsNone(ambient._scope(p, []))

    def test_AmbientEditScopesToLinkedTests(self):  # T-4287: an edit runs its own linked tests, not the lane's set
        names = os.path.join(self.tmp, "names.txt")
        self.fm("check", "affected", "python3 -c 'import sys; open(\"%s\", \"w\").write(\" \".join(sys.argv[1:]))' {names}"
                % names)
        self.fm("check", "ambient", "on")
        self.write("other.py", "def twice(x):\n    return 2 * x\n")
        self.write("test_other.py", "import unittest\nimport other\n\n\nclass T(unittest.TestCase):\n    def test_twice(self):\n"
                                    "        self.assertEqual(other.twice(2), 4)\n")
        self.hook("PostToolUse", {"tool_name": "Edit", "tool_input": {"file_path": os.path.join(self.repo, "other.py")},
                                  "tool_response": {}}, env=SYNC, timeout=60)  # an earlier change in the same task
        self.edit(GOOD + "# touched\n")  # the edit under test: calc.py, linked to test_calc only
        with open(names) as f:
            ran = f.read().split()
        self.assertIn("test_calc", ran)
        self.assertNotIn("test_other", ran, "an edit's ambient run carries the lane's other tests (T-4287)")

    def test_the_ambient_run_asks_for_its_slots_at_the_background_class(self):  # T-5589
        seen = os.path.join(self.tmp, "slot-class")
        self.fm("check", "affected", "python3 -c 'import os; open(\"%s\", \"w\").write(os.environ.get(\"FOREMAN_SLOT_LOW\", \"no\"))' {names}"
                % seen)
        self.fm("check", "ambient", "on")
        self.edit(GOOD + "# touched\n")
        with open(seen) as f:
            self.assertEqual(f.read(), "1", "an edit's early warning yields freed slots to a gate and a lane's criteria")

    def test_a_run_that_moves_the_tree_records_no_verdict(self):
        # T-3270: a test that writes a file changes the tree during its run: that run proves nothing about any tree
        self.fm("check", "ambient", "on")
        self.write("test_calc.py", TEST + "\n    def test_writes(self):\n        open('scratch.txt', 'w').write('x')\n")
        self.edit(GOOD + "# touched\n")
        self.assertIsNone(self.verdict())

    def test_a_run_an_edit_landed_in_writes_no_pass(self):
        # review: an edit then a revert during the run leaves the tree id unchanged; the dirty marker still says it moved
        from sampo import ambient
        p = self.project()
        os.makedirs(os.path.join(p.dir, "ambient"), exist_ok=True)
        open(os.path.join(p.dir, "ambient", "dirty"), "w").close()
        ambient._write_pass(p, "python3 -m unittest -q test_calc", c.worktree_tree(self.repo), 0)
        self.assertIsNone(self.verdict())

    def stored(self, cmd, **over):
        """A pass for the tree as it is now, written the way _write_pass writes it, with some fields overridden."""
        from sampo import ambient
        v = {"cmd": cmd, "key": ambient._key(cmd), "tree": c.worktree_tree(self.repo), "exit": 0, "env": c.env_id(),
             "ts": c.now()}
        v.update(over)
        os.makedirs(os.path.join(self.project().dir, "ambient"), exist_ok=True)
        with open(os.path.join(self.project().dir, "ambient", "verdict.json"), "w") as f:
            json.dump(v, f)

    def test_a_pass_from_another_environment_is_not_reused(self):
        from sampo import ambient
        cmd = "python3 -m unittest -q test_calc"
        self.stored(cmd, env="0badenv0")
        self.assertFalse(ambient.passed(self.project(), cmd))
        self.stored(cmd)  # control: the same pass in this environment is reused
        self.assertTrue(ambient.passed(self.project(), cmd))

    def test_a_pass_older_than_the_cache_window_is_not_reused(self):
        from sampo import ambient
        cmd = "python3 -m unittest -q test_calc"
        self.stored(cmd, ts="2020-01-01T00:00:00Z")
        self.assertFalse(ambient.passed(self.project(), cmd))
        self.stored(cmd)  # control: a fresh pass is reused
        self.assertTrue(ambient.passed(self.project(), cmd))

    def test_a_close_does_not_reuse_an_ambient_pass_from_another_home(self):
        from unittest import mock
        self.fm("check", "ambient", "on")
        tid = self.focus_task()
        self.edit(GOOD + "# touched\n")
        self.assertEqual(self.verdict()["exit"], 0)
        with mock.patch.dict(os.environ, HOME=os.path.join(self.tmp, "otherhome")):
            r = self.close(tid)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIs(self.close_events()[-1]["data"].get("cached"), False)

    def test_a_close_reuses_the_ambient_pass_for_the_same_command_and_tree(self):
        from unittest import mock
        self.fm("check", "ambient", "on")
        tid = self.focus_task()
        # The hook harness isolates HOME. The control must run the close under that same home.
        with mock.patch.dict(os.environ, HOME=os.path.join(self.tmp, "nohome")):
            self.edit(GOOD + "# touched\n")
            r = self.close(tid)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        last = self.close_events()[-1]["data"]
        self.assertIs(last.get("cached"), True, last)
        self.assertEqual(last.get("exit"), 0)

    def test_a_close_reruns_when_the_tree_moved_since_the_pass(self):
        self.fm("check", "ambient", "on")
        tid = self.focus_task()
        self.edit(GOOD + "# touched\n")
        self.write("calc.py", "def add(a, b):\n    return a - b\n")  # no ambient run: the tree moved and is red
        r = self.close(tid)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("test_calc", r.stdout + r.stderr)
        self.assertIs(self.close_events()[-1]["data"].get("cached"), False)

    def test_a_close_reruns_after_a_red_ambient_run(self):
        self.fm("check", "ambient", "on")
        tid = self.focus_task()
        self.edit("def add(a, b):\n    return a - b\n")
        self.assertEqual(self.verdict()["exit"], 1)
        r = self.close(tid)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIs(self.close_events()[-1]["data"].get("cached"), False)

    def test_a_run_joins_a_live_check_on_its_tree_instead_of_running_again(self):
        result = self._check_beside_ambient()
        self.assertEqual(result, (1, 0, 1))
        self.assertIsNone(self.verdict(), "a join never certifies a close")

    def test_the_join_waits_a_bounded_time_then_goes_ahead(self):
        self.assertEqual(self._check_beside_ambient(timeout=True), (1, 1, 0))

    def _check_beside_ambient(self, timeout=False):
        from concurrent.futures import ThreadPoolExecutor
        from types import SimpleNamespace
        from unittest import mock
        import threading
        from sampo import ambient, cli

        p = self.project()
        c.update_meta(p, ambient=True)
        if not timeout:
            ambient.editverdict.queue(p, os.path.join(p.root, "calc.py"))
        cmd = "python3 -m unittest -q test_calc"
        args = SimpleNamespace(evidence=None, timeout=60, json=True)
        launched, release = threading.Event(), threading.Event()
        runs, waits = [], []
        passed = "Ran 3 tests in 0.03s\n\nOK"

        def execute(root, command, limit, **kw):
            if kw.get("low"):
                runs.append(kw)
            else:
                launched.set()
                self.assertTrue(release.wait(10))
            return 0, passed

        def wait(busy, what, who, limit):
            self.assertEqual(limit, 300)
            self.assertTrue(busy())
            waits.append(what)
            if not timeout:
                release.set()
                future.result(10)
                self.assertFalse(busy())
            return True

        with ThreadPoolExecutor(1) as pool, \
                mock.patch.object(cli, "affected", return_value=(cmd, ["test_calc.py"], {"calc.py"})), \
                mock.patch.object(cli, "guard_stored"), mock.patch.object(cli, "_gate_lines", return_value=[]), \
                mock.patch.object(cli, "_self_docs_affected", return_value=None), mock.patch.object(cli, "out"), \
                mock.patch.object(ambient, "_limit", return_value=(30, "")), mock.patch.object(c, "run_command", execute), \
                mock.patch.object(c, "wait_while", wait), mock.patch.object(c, "log_event") as events:
            future = pool.submit(cli._check_affected, p, args)
            try:
                self.assertTrue(launched.wait(5) or future.result(1))
                ambient.run(p)
            finally:
                release.set()
                self.assertEqual(future.result(10), 0)
            if not timeout:
                self.assertFalse(os.path.exists(ambient.editverdict._mine(p)))
                self.assertEqual(ambient.editverdict.take(p), ["calc.py"])
                ambient.editverdict.done(p)
                self.assertEqual(ambient.editverdict.take(p), [])
            for kwargs in runs:
                self.assertTrue(kwargs["niced"])
            self.assertFalse(os.path.exists(os.path.join(ambient._dir(p), "error.txt")))
            return len(waits), len(runs), sum(call.args[1] == "ambient_joined" for call in events.call_args_list)

    def test_a_full_check_waits_for_an_ambient_run(self):
        # T-1964: a full fm check started while an ambient run was going ran two suites at once
        import threading
        self.fm("check", "add", "true")
        busy = subprocess.Popen(["sleep", "2"])
        threading.Thread(target=busy.wait, daemon=True).start()  # reaped when it ends, so its pid dies
        d = os.path.join(self.project().dir, "ambient")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "run.pid"), "w") as f:
            f.write(str(busy.pid))
        r = self.fm("check")
        self.assertIn("waiting for the ambient test run", r.stderr)
        self.assertIsNotNone(busy.poll(), "it ran only after the ambient run ended")

    def test_a_full_check_waits_for_another_on_this_tree(self):
        # T-1971: a second full fm check ran a suite beside the first one and cleared its gates_running marker
        import threading
        self.fm("check", "add", "true")
        busy = subprocess.Popen(["sleep", "2"])
        threading.Thread(target=busy.wait, daemon=True).start()
        p = self.project()
        c.update_meta(p, gates_running={"task": None, "pid": busy.pid, "at": c.now(), "root": p.root})
        r = self.fm("check")
        self.assertIn("waiting for another sampo check", r.stderr)
        self.assertIsNotNone(busy.poll(), "it ran only after the other check ended")

    def test_a_full_check_waits_for_fm_ships_test_run_but_not_inside_it(self):
        # T-1978: fm ship's suite in its scratch tree had no marker, so a full check here ran a second suite beside it
        import threading
        self.fm("check", "add", "true")
        p = self.project()
        busy = subprocess.Popen(["sleep", "30"])
        try:  # the ship's own fm check runs in its scratch tree: it never waits for itself
            c.update_meta(p, ship_testing={"pid": busy.pid, "at": c.now(), "root": p.root})
            self.assertNotIn("fm ship", self.fm("check", "--fresh").stderr)
        finally:
            busy.kill()
            busy.wait()
        busy = subprocess.Popen(["sleep", "2"])
        threading.Thread(target=busy.wait, daemon=True).start()
        c.update_meta(p, ship_testing={"pid": busy.pid, "at": c.now(), "root": "/elsewhere/ship"})
        self.assertIn("waiting for sampo ship's test run", self.fm("check", "--fresh").stderr)
        self.assertIsNotNone(busy.poll(), "it ran only after the ship's test run ended")

    def test_a_check_whose_tree_changed_mid_run_starts_an_ambient_run(self):
        # T-1973: an edit made while full gates ran got no ambient run (T-1965) and no pass (T-1963): nothing tested it
        self.fm("check", "ambient", "on")
        self.write("brk.py", "open('calc.py', 'w').write('def add(a, b):\\n    return a - b\\n')\n")
        self.fm("check", "add", "python3 brk.py")  # stands in for an edit made while the gates ran
        self.fm("check", "--fresh", env=SYNC, check=False)
        self.assertIn("now fail", self.note())

    def test_an_edit_during_fm_ships_test_run_starts_no_ambient_run(self):
        # T-1984: fm ship's suite runs in its scratch tree; an ambient run beside it was two suites at once
        self.fm("check", "ambient", "on")
        p = self.project()
        c.update_meta(p, ship_testing={"pid": os.getpid(), "at": c.now(), "root": "/elsewhere/ship"})
        self.edit("def add(a, b):\n    return a - b\n")
        self.assertNotIn("Ambient", self.note(), "fm ship starts one after its run")
        c.update_meta(p, ship_testing=None)

    def test_an_edit_during_full_gates_starts_no_ambient_run(self):
        # T-1965: an edit while fm check ran started an ambient suite beside it
        self.fm("check", "ambient", "on")
        p = self.project()
        c.update_meta(p, gates_running={"task": None, "pid": os.getpid(), "at": c.now(), "root": p.root})
        self.edit("def add(a, b):\n    return a - b\n")
        self.assertNotIn("Ambient", self.note(), "the gates answer for this edit")
        c.update_meta(p, gates_running={})
        self.edit("def add(a, b):\n    return a - b\n")
        self.assertIn("now fail", self.note())

    def test_a_failing_note_names_the_failing_tests_not_the_runners_timing(self):
        # T-1275: 'Ran 44 tests in 1.6s (12 classes …)' made these notes 23 KB over 92 edits
        self.fm("check", "ambient", "on")
        self.write("test_calc.py", TEST + "\n    def test_sub(self):\n        self.assertEqual(calc.add(3, 1), 4)\n")
        self.edit("def add(a, b):\n    return a - b\n")
        first = self.note()
        self.assertIn("test_add", first)
        self.assertIn("test_sub", first)
        self.assertNotIn("Ran ", first)
        self.assertNotIn("classes", first)
        self.assertLessEqual(len(first.split("Ambient tests:")[1]) + len("Ambient tests:"), 220, first)
        self.edit(GOOD)
        back = self.note()
        self.assertIn("pass again", back)
        self.assertLessEqual(len(back), 200, back)
        from sampo import ambient  # pytest's summary lines name the failures too
        out = "FAILED tests/test_a.py::test_one - AssertionError: x\nFAILED tests/test_b.py::test_two\n"
        self.assertEqual([m.group(1) or m.group(2) for m in ambient.FAILED.finditer(out)],
                         ["tests/test_a.py::test_one", "tests/test_b.py::test_two"])

    def test_a_test_the_runner_cant_run_is_left_out(self):
        # T-0994: a .tsx test went to 'python3 plugin/tests/run.py widget.test', which ran nothing and read as a pass
        import json
        self.write("widget.test.tsx", "test('x', () => {})\n")
        self.write("calc.py", "def add(a, b):\n    return a + b  # touched\n")
        out = json.loads(self.fm("check", "--affected", "--json").stdout)
        self.assertIn("test_calc.py", out["tests"])
        self.assertNotIn("widget.test.tsx", out["tests"])

    def last(self):
        try:
            with open(os.path.join(self.project().dir, "ambient", "last.json")) as f:
                return json.load(f)
        except OSError:
            return None

    def test_a_timed_out_ambient_run_is_no_verdict(self):  # T-4823
        # a run its limit ends (exit 124) is no red: its note says it timed out, and last.json and the pass record keep
        # the previous verdict; a run run.py ended from outside ('ended from outside') is no verdict either
        from unittest import mock
        from sampo import ambient, release
        p = self.project()
        self.fm("check", "ambient", "on")
        self.edit(GOOD + "# touched\n")  # green: the verdict the timed-out runs must leave alone
        green, verdict = self.last(), self.verdict()
        self.assertEqual((green["exit"], verdict["exit"]), (0, 0))
        self.fm("check", "affected", "python3 -c 'import time; time.sleep(60)' {names}")
        self.write("calc.py", GOOD + "# slow\n")
        with mock.patch.object(release, "_affected_limit", return_value=(2, "limit 2 s")):
            ambient.run(p)
        text = ambient.note(p) or ""
        self.assertIn("timed out after 2 s (no verdict)", text)
        self.assertNotIn("now fail", text)
        self.assertEqual(self.last(), green)
        self.assertEqual(self.verdict(), verdict)
        self.fm("check", "affected", "python3 -c \"import sys; print('INCOMPLETE (ended from outside)'); "
                                     "sys.exit(143)\" {names}")
        self.write("calc.py", GOOD + "# ended\n")
        ambient.run(p)
        text = ambient.note(p) or ""
        self.assertIn("ended from outside (no verdict)", text)
        self.assertNotIn("now fail", text)
        self.assertEqual(self.last(), green)
        self.assertEqual(self.verdict(), verdict)

    def test_a_run_killed_after_a_red_line_is_recorded_red(self):  # T-4823
        # a runner that printed a FAIL line and then hung past its limit (exit 124) has failed: its red is recorded
        from unittest import mock
        from sampo import ambient, release
        p = self.project()
        self.fm("check", "ambient", "on")
        self.edit(GOOD + "# touched\n")  # green first: the red must replace it
        self.assertEqual(self.last()["exit"], 0)
        self.fm("check", "affected", "python3 -c \"import time; print('FAIL: test_calc.T.test_x', flush=True); "
                                     "time.sleep(60)\" {names}")
        self.write("calc.py", GOOD + "# slow red\n")
        with mock.patch.object(release, "_affected_limit", return_value=(2, "limit 2 s")):
            ambient.run(p)
        text = ambient.note(p) or ""
        self.assertIn("now fail", text)
        self.assertIn("test_calc.T.test_x", text)
        self.assertNotIn("no verdict", text)
        self.assertNotEqual(self.last()["exit"], 0)

    def test_a_failing_test_that_says_ended_from_outside_is_a_red(self):  # T-4823
        # a test's own message may say 'ended from outside' (run.py's T-4399 tests do): an exit 1 is a red, not an end
        from unittest import mock
        from sampo import ambient, release
        p = self.project()
        self.fm("check", "ambient", "on")
        self.edit(GOOD + "# touched\n")
        self.fm("check", "affected", "python3 -c \"print('FAIL: test_calc.T.test_x'); "
                                     "print('AssertionError: ended from outside'); import sys; sys.exit(1)\" {names}")
        self.write("calc.py", GOOD + "# red\n")
        with mock.patch.object(release, "_affected_limit", return_value=(60, "limit 60 s")):
            ambient.run(p)
        text = ambient.note(p) or ""
        self.assertIn("now fail", text)
        self.assertNotIn("no verdict", text)
        self.assertEqual(self.last()["exit"], 1)

    def test_a_skip_or_timeout_note_never_replaces_an_unread_red(self):  # T-4823
        # a red in a detached run's first pass, an edit during it, and a rerun that times out: the unread red note stays
        from unittest import mock
        from sampo import ambient, release
        p = self.project()
        self.fm("check", "ambient", "on")
        self.edit(GOOD + "# touched\n")
        self.write("calc.py", GOOD + "# red\n")
        dirty = os.path.join(p.dir, "ambient", "dirty")
        seen = []

        def runs(root, cmd, limit, **kw):
            seen.append(limit)
            if len(seen) == 1:
                open(dirty, "w").close()  # an edit landed during this run: the rerun follows
                return 1, "FAIL: test_calc.T.test_x\n"
            return 124, ""

        with mock.patch.object(release, "_affected_limit", return_value=(2, "limit 2 s")), \
                mock.patch.object(c, "run_command", side_effect=runs):
            ambient.run(p)
        self.assertEqual(len(seen), 2)
        text = ambient.note(p) or ""
        self.assertIn("now fail", text)
        self.assertNotIn("timed out", text)

    def test_an_over_ceiling_set_is_noted_once(self):  # T-4823
        # the skip note says so once for the set; the later skips of the same command are only logged, until a run
        from unittest import mock
        from sampo import ambient, release
        p = self.project()
        self.fm("check", "ambient", "on")
        self.write("calc.py", GOOD + "# touched\n")
        suite = {"test_calc"} | {f"m{i}" for i in range(9)}
        host = {"FOREMAN_HOST": "load=0,cpus=16"}
        big = {"test_calc.T": 16000.0, **{f"m{i}.T": 10000.0 for i in range(9)}}
        small = {"test_calc.T": 3000.0, **{f"m{i}.T": 1000.0 for i in range(9)}}

        def run_with(record, ran):
            with mock.patch.dict(os.environ, host), mock.patch.object(release, "_run_times", **record), \
                    mock.patch.object(c, "run_command", side_effect=ran) as run:
                ambient.run(p)
            return run

        first = run_with({"return_value": (big, suite, 16)}, lambda *a, **k: (0, ""))
        first.assert_not_called()
        self.assertIn("over the 1500 s limit", ambient.note(p) or "")
        again = run_with({"return_value": (big, suite, 16)}, lambda *a, **k: (0, ""))
        again.assert_not_called()
        self.assertIsNone(ambient.note(p), "the same over-ceiling set is not noted twice")
        run_with({"return_value": (small, suite, 16)}, lambda *a, **k: (0, ""))  # a run ends the set's skipping
        run_with({"return_value": (big, suite, 16)}, lambda *a, **k: (0, ""))
        self.assertIn("over the 1500 s limit", ambient.note(p) or "", "a set that runs again is noted again")

    def test_the_ambient_limit_is_sized_from_the_recorded_seconds(self):  # T-4823
        # the limit comes from release._affected_limit over the set's recorded seconds, as ship's affected stage sizes
        # it (T-4788); a set that would not finish under its ceiling is skipped with one note and no run; a sizing
        # that raises gets the old limit, never a crash in the detached run
        from unittest import mock
        from sampo import ambient, release
        p = self.project()
        self.fm("check", "ambient", "on")
        self.write("calc.py", GOOD + "# touched\n")
        suite = {"test_calc"} | {f"m{i}" for i in range(9)}
        host = {"FOREMAN_HOST": "load=0,cpus=16"}
        big = {"test_calc.T": 16000.0, **{f"m{i}.T": 10000.0 for i in range(9)}}
        small = {"test_calc.T": 3000.0, **{f"m{i}.T": 1000.0 for i in range(9)}}

        def run_with(record):
            with mock.patch.dict(os.environ, host), mock.patch.object(release, "_run_times", **record), \
                    mock.patch.object(c, "run_command", wraps=c.run_command) as run:
                ambient.run(p)
            return run

        run = run_with({"return_value": (big, suite, 16)})  # 16000 s over 16 workers: about 1560 s, over the ceiling
        run.assert_not_called()
        self.assertIn("over the 1500 s limit", ambient.note(p) or "", "one note, and no run")
        self.assertIsNone(self.last(), "a skipped set records no verdict")
        run = run_with({"return_value": (small, suite, 16)})  # 3000 s over 16 workers x 1.5 + 60 s: 341 s
        self.assertEqual(run.call_args[0][2], 341)
        self.assertEqual(self.last()["exit"], 0)
        run = run_with({"side_effect": RuntimeError("boom")})
        self.assertEqual(run.call_args[0][2], release.AFFECTED_OLD, "a sizing that raises gets the old limit")

    def test_a_failing_run_whose_command_holds_a_secret_is_not_rerun_and_says_so(self):  # T-6300 review
        from sampo import ambient
        p = self.project()
        d = os.path.join(p.dir, "ambient")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "last.json"), "w") as f:
            json.dump({"cmd": "TOKEN=[REDACTED] python3 -m unittest -q test_calc", "tests": ["test_calc"], "exit": 1}, f)
        self.assertEqual(ambient._last_failing(p), (None, []), "the redacted command can't be run again")
        self.assertIn("secret", ambient.note(p) or "", "and the run says so, never silently")
        with open(os.path.join(d, "last.json"), "w") as f:
            json.dump({"cmd": "python3 -m unittest -q test_calc", "tests": ["test_calc"], "exit": 1}, f)
        self.assertEqual(ambient._last_failing(p), ("python3 -m unittest -q test_calc", ["test_calc"]))

    def test_a_pass_for_one_secret_value_is_not_reused_for_another(self):  # T-6300 review: the key is the raw command's hash
        from sampo import ambient
        cmd = "TOKEN=aaa python3 -m unittest -q test_calc"
        self.stored(cmd)
        self.assertTrue(ambient.passed(self.project(), cmd))
        self.assertFalse(ambient.passed(self.project(), "TOKEN=bbb python3 -m unittest -q test_calc"))

    def _run_pid(self):
        from sampo import ambient
        return os.path.join(ambient._dir(self.project()), "run.pid")

    def _stub(self, entered):
        def affected(p_, only=None):  # the run's tests: nothing selected, but the run was entered
            entered.append(1)
            return None, [], None
        return affected

    def test_two_stale_contenders_cannot_both_enter(self):  # T-4881
        # both read the same stale run.pid; the second contender starts inside the first's window (between its stale
        # read and its takeover) and must stand down: exactly one run enters
        import threading
        from unittest import mock
        from sampo import ambient, cli
        p = self.project()
        dead = subprocess.Popen(["true"])
        dead.wait()
        with open(self._run_pid(), "w") as f:
            f.write(f"{dead.pid} {c.proc_ticks(dead.pid)}")
        entered, threads, fired = [], [], []
        orig = ambient.running

        def affected(p_, only=None):
            entered.append(threading.current_thread().name)
            threading.Event().wait(1)  # a run keeps its claim while its tests run
            return None, [], None

        def spy(p_):
            stale = orig(p_)
            if not fired:
                fired.append(1)
                t = threading.Thread(target=ambient.run, args=(p_,), name="contender-b", daemon=True)
                threads.append(t)
                t.start()
                t.join(0.5)
            return stale

        with mock.patch.object(cli, "affected", side_effect=affected), \
                mock.patch.object(ambient, "running", side_effect=spy):
            ambient.run(p)
            for t in threads:
                t.join(5)
        self.assertEqual(len(entered), 1, f"both stale contenders entered: {entered}")

    def test_a_live_owner_is_never_taken_over(self):  # T-4881
        from unittest import mock
        from sampo import ambient, cli
        live = f"{os.getpid()} {c.proc_ticks(os.getpid())}"  # this process: alive, its start time recorded
        with open(self._run_pid(), "w") as f:
            f.write(live)
        entered = []
        with mock.patch.object(cli, "affected", side_effect=self._stub(entered)):
            ambient.run(self.project())
        self.assertEqual(entered, [], "a live run's run.pid was taken over")
        with open(self._run_pid()) as f:
            self.assertEqual(f.read(), live)

    def test_an_interrupted_owner_is_recovered(self):  # T-4881
        from unittest import mock
        from sampo import ambient, cli
        dead = subprocess.Popen(["true"])
        dead.wait()
        with open(self._run_pid(), "w") as f:
            f.write(f"{dead.pid} {c.proc_ticks(dead.pid)}")
        entered = []
        with mock.patch.object(cli, "affected", side_effect=self._stub(entered)):
            ambient.run(self.project())
        self.assertEqual(len(entered), 1, "the next run did not recover the dead owner's run.pid")
        self.assertFalse(os.path.exists(self._run_pid()), "a finished run left its run.pid behind")

    def test_a_killed_claim_holder_frees_the_next_run(self):  # T-4881: the kernel drops a dead owner's lock
        from unittest import mock
        from sampo import ambient, cli
        p = self.project()
        lock = os.path.join(ambient._dir(p), "run.lock")
        holder = subprocess.Popen([sys.executable, "-c", "import fcntl, os, sys, time\n"
                                   "fd = os.open(sys.argv[1], os.O_CREAT | os.O_RDWR)\n"
                                   "fcntl.flock(fd, fcntl.LOCK_EX)\nprint('locked', flush=True)\ntime.sleep(60)",
                                   lock], stdout=subprocess.PIPE)
        try:
            self.assertEqual(holder.stdout.readline().strip(), b"locked")
            entered = []
            with mock.patch.object(cli, "affected", side_effect=self._stub(entered)):
                ambient.run(p)
                self.assertEqual(entered, [], "a live claim holder did not stand the run down")
                holder.kill()
                holder.wait()
                ambient.run(p)
            self.assertEqual(len(entered), 1, "a killed claim holder blocked the next run")
        finally:
            holder.kill()
            holder.wait()
            holder.stdout.close()

    def test_short_pid_write_never_becomes_a_live_legacy_claim(self):
        from unittest import mock
        from sampo import ambient, cli
        real_write = os.write
        entered = []

        def short(fd, data):
            return real_write(fd, data.split()[0])

        with mock.patch.object(cli, "affected", side_effect=self._stub(entered)):
            with mock.patch.object(ambient.os, "write", side_effect=short):
                ambient.run(self.project())
            self.assertFalse(os.path.exists(self._run_pid()))
            self.assertEqual(entered, [])
            ambient.run(self.project())
        self.assertEqual(entered, [1])

    def test_a_failed_pid_write_preserves_a_replacement(self):
        from unittest import mock
        from sampo import ambient
        p, path = self.project(), self._run_pid()

        def replaced(fd, data):
            os.unlink(path)
            with open(path, "w") as f:
                f.write("another owner")
            raise OSError("interrupted")

        with mock.patch.object(ambient.os, "write", side_effect=replaced):
            self.assertIsNone(ambient._claim(p, path, "123 456"))
        with open(path) as f:
            self.assertEqual(f.read(), "another owner")

    def test_a_killed_real_owner_leaves_a_recoverable_pid_and_lock(self):
        import select
        from unittest import mock
        from sampo import ambient, cli
        p = self.project()
        code = """import sys, time
from types import SimpleNamespace
from sampo import ambient, cli
def stop(*args, **kw):
    print("entered", flush=True)
    time.sleep(45)
cli.affected = stop
ambient.run(SimpleNamespace(dir=sys.argv[1], root=sys.argv[2]))
"""
        env = dict(os.environ, PYTHONPATH=os.path.dirname(os.path.dirname(ambient.__file__)))
        with subprocess.Popen([sys.executable, "-B", "-c", code, p.dir, p.root], env=env,
                              stdout=subprocess.PIPE) as holder:
            try:
                self.assertTrue(select.select([holder.stdout], [], [], 15)[0])
                self.assertEqual(holder.stdout.readline().strip(), b"entered")
                self.assertTrue(ambient.running(p))
                entered = []
                with mock.patch.object(cli, "affected", side_effect=self._stub(entered)):
                    ambient.run(p)
                    self.assertFalse(entered)
                    holder.kill()
                    holder.wait(timeout=10)
                    self.assertFalse(ambient.running(p))
                    ambient.run(p)
                self.assertEqual(entered, [1])
                self.assertFalse(os.path.exists(self._run_pid()))
            finally:
                holder.kill()

    def test_cleanup_cannot_remove_a_successor(self):  # T-4881
        from unittest import mock
        from sampo import ambient, cli
        successor = f"{os.getppid()} {c.proc_ticks(os.getppid())}"  # another live process: never this run's token

        def affected(p_, only=None):  # a successor's run.pid replaces this run's while its tests run
            with open(self._run_pid(), "w") as f:
                f.write(successor)
            return None, [], None

        with mock.patch.object(cli, "affected", side_effect=affected):
            ambient.run(self.project())
        self.assertTrue(os.path.exists(self._run_pid()), "a finishing run removed its successor's run.pid")
        with open(self._run_pid()) as f:
            self.assertEqual(f.read(), successor)
