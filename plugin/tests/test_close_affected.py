"""T-3526: a close whose linked tests are a gate's runner plus module names, after the gates' full pass on the same
code tree (a merge train's), runs nothing: the suite already ran them. No pass, or another runner: they run once."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "def add(a, b):\n    return a + b\n"


class CloseAffectedReuse(ForemanTestCase):
    RUNS_TEST_RUNNER = True

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.count = os.path.join(self.tmp, "count")  # outside the repo: a run must not change the tree it's judged on
        os.makedirs(os.path.join(self.repo, "tests"))
        shutil.copy(os.path.join(HERE, "run.py"), os.path.join(self.repo, "tests", "run.py"))
        self.write("calc.py", SRC)
        self.write("tests/test_calc.py",
                   "import os, sys, unittest\nsys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))\n"
                   "import calc\n\n\nclass Calc(unittest.TestCase):\n    def test_add(self):\n"
                   f"        open({self.count!r}, 'a').write('x\\n')\n        self.assertEqual(calc.add(1, 2), 3)\n")
        self.write(".gitignore", "__pycache__/\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "suite"], check=True)
        self.fm("check", "add", "python3 tests/run.py")
        self.fm("check", "affected", "python3 tests/run.py {names}")
        self.p = c.find_project(self.repo)

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def runs(self):
        try:
            with open(self.count) as f:
                return len(f.read().split())
        except OSError:
            return 0

    def close(self):
        tid = self.fm_json("task", "new", "Change add", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        self.write("calc.py", SRC + "# tidy\n")
        return tid

    def finish(self, tid):
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False,
                    env={"FOREMAN_SENTINEL": "off"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout, c.ledger_events(self.p, ("close_affected",))[-1]["data"]

    def test_a_green_full_pass_on_the_same_tree_covers_the_linked_tests(self):
        tid = self.close()
        self.fm("check", env={"FOREMAN_SENTINEL": "off"})  # the train's full pass, on the merged code
        before = self.runs()
        out, ev = self.finish(tid)
        self.assertEqual(self.runs(), before, "the linked tests ran again on code the gates just passed")
        self.assertIn("linked tests: covered by the gates' pass (run ", out)
        self.assertEqual(ev["exit"], 0)
        self.assertIn("code_tree", ev["reused"])

    def test_no_pass_runs_them_once(self):
        out, ev = self.finish(self.close())
        self.assertEqual(self.runs(), 1)
        self.assertNotIn("reused", ev)
        self.assertNotIn("covered by the gates", out)

    def test_a_missed_reuse_names_the_files_that_differ(self):
        # T-3548: an untracked scripts/ kept every close off the train's pass, and each reran its tests silently
        tid = self.close()
        self.fm("check", env={"FOREMAN_SENTINEL": "off"})
        self.write("calc.py", SRC + "# tidy\n# and again, after the pass\n")  # T-4822: a file the linked test reads
        out, ev = self.finish(tid)
        self.assertEqual(self.runs(), 2, "the code the test reads moved: the linked tests run")
        self.assertIn("linked tests: no reusable gate pass: the newest full gate run (", out)
        self.assertIn("was on another code tree: 1 file(s) differ: calc.py", out)
        self.assertIn("calc.py", ev["miss"])

    def test_a_stray_file_no_test_links_leaves_the_pass_standing(self):
        # T-4822: it differs from the pass's tree, but what could it break? The close judges it as it judges the task's
        # own change: by the tests linked to it, here none
        tid = self.close()
        self.fm("check", env={"FOREMAN_SENTINEL": "off"})
        os.makedirs(os.path.join(self.repo, "scripts"))
        self.write("scripts/stray.py", "x = 1\n")
        self.fm("task", "log", tid, "scope: a stray untracked file, not this task's")
        out, ev = self.finish(tid)
        self.assertEqual(self.runs(), 1, "nothing depends on the stray file: the pass's run stands")
        self.assertIn("covered by the gates' pass", out)
        self.assertEqual(ev["residual"]["ran"], [])

    def test_no_pass_at_all_says_so(self):
        out, _ = self.finish(self.close())
        self.assertIn("linked tests: no reusable gate pass: no full gate run is recorded", out)

    def again(self, rows=lambda r: r, **data):
        """The last check_run logged again as a newer run, each result row through `rows`, fields replaced by `data`."""
        d = c.ledger_events(self.p, ("check_run",))[-1]["data"]
        c.log_event(self.p, "check_run", data=dict(d, results=[rows(r) for r in d["results"]], **data))

    def ui_close(self, gated):
        """A task that changed calc.py and its .tsx test (another runner's) after another close committed a mirror .md
        file, then a train's pass on that code that ran test_calc only. `gated`: a gate runs the .tsx runner."""
        os.makedirs(os.path.join(self.repo, "ui"))
        os.makedirs(os.path.join(self.repo, c.MIRROR), exist_ok=True)
        self.write("ui/calc.test.tsx", "test('adds', () => {})\n")
        self.write(f"{c.MIRROR}/T-0099.md", "# another task\n")
        self.write("tests/test_mirror.py", "import unittest\n\n\nclass Mirror(unittest.TestCase):\n"
                   f"    def test_dir(self):\n        self.assertTrue({c.MIRROR!r})\n")  # links the mirror folder
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "ui and mirror"], check=True)
        if gated:  # spelled as this repo's are: the gate `claude plugin test mods/sampo-ui`, the runner `cd … && … .`
            self.fm("check", "add", f"echo ui >> {self.count}")
        self.fm("check", "affected", "--for", ".tsx", "--literal", f"cd ui && echo . >> {self.count}")
        tid = self.close()
        self.write("ui/calc.test.tsx", "test('adds two', () => {})\n")
        self.fm("task", "log", tid, "scope: ui/calc.test.tsx, the test of what it changed")
        self.write(f"{c.MIRROR}/T-0099.md", "# another task, closed\n")  # another close's commit
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "T-0099 closed"], check=True)
        self.fm("check", env={"FOREMAN_SENTINEL": "off"})
        self.again(lambda r: dict(r, affected=["test_calc"]) if "run.py" in r["cmd"] else r, train=[tid])  # its part
        return tid

    def test_a_train_pass_covers_another_runners_tests_and_the_mirrors_noise(self):
        # T-3566: a train's pass reused 0 of 6 closes: each close command carried the .tsx runner's part, and the
        # mirror .md files other closes had committed linked tests the train never selected
        tid = self.ui_close(gated=True)
        before = self.runs()
        out, ev = self.finish(tid)
        self.assertEqual(self.runs(), before, "a test the train's selection covers ran again")
        self.assertIn("the suite on 1 affected module(s)", ev.get("reused", ""), out)

    def test_a_whole_suite_gates_test_the_difference_reaches_still_runs(self):
        # T-4822 review: a test whose extension a gate runs in full is no module name, so the residual never asked
        # whether the files differing since the pass reach it: it must run again, the one module the pass held must not
        tid = self.ui_close(gated=True)
        self.write("ui/calc.test.tsx", "test('adds three', () => {})\n")  # after the train's pass
        self.fm("task", "log", tid, "scope: ui/calc.test.tsx, the test of what it changed, edited after the pass")
        before = self.runs()
        out, ev = self.finish(tid)
        self.assertEqual(self.runs(), before + 1, "only the .tsx runner: test_calc's pass stands: " + out)
        self.assertIn("ui/calc.test.tsx", ev["residual"]["ran"])
        self.assertNotIn("test_calc", ev["residual"]["ran"])

    def test_another_runners_tests_no_gate_runs_are_run(self):
        # T-3566 review: with no gate for the .tsx runner no pass ran those tests, so the close runs them
        tid = self.ui_close(gated=False)
        before = self.runs()
        out, ev = self.finish(tid)
        self.assertEqual(self.runs(), before + 2, out)  # test_calc and the .tsx runner
        self.assertIn("linked tests: no reusable gate pass: no gate runs the .tsx tests", out)
        self.assertNotIn("reused", ev)

    def test_a_runner_is_the_gate_it_spells_differently(self):
        os.makedirs(os.path.join(self.repo, "mods", "ui"))
        self.write("tool", "#!/bin/sh\n")
        os.chmod(os.path.join(self.repo, "tool"), 0o755)
        gates = ["./tool mods/ui", "./tool"]
        self.assertEqual(cli.suite_gate(self.repo, "cd mods/ui && ../../tool .", gates), "./tool mods/ui")
        self.assertEqual(cli.suite_gate(self.repo, os.path.join(self.repo, "tool") + " {names}", gates), "./tool")
        self.assertIsNone(cli.suite_gate(self.repo, "cd mods/ui && ../../tool", gates), "another directory's suite")
        self.assertIsNone(cli.suite_gate(self.repo, "./tool mods/ui && ./tool", gates), "two commands")

    def test_a_newer_run_on_other_code_leaves_the_pass_on_this_code_standing(self):
        # T-3566: a lane's sentinel run logged after the train's hid its pass from five closes
        tid = self.close()
        self.fm("check", env={"FOREMAN_SENTINEL": "off"})
        self.again(tree="0" * 12, code_tree="0" * 40)
        before = self.runs()
        out, ev = self.finish(tid)
        self.assertEqual(self.runs(), before, out)
        self.assertIn("covered by the gates' pass", out)

    def test_a_newer_red_run_on_this_code_still_misses(self):
        self.fm("check", env={"FOREMAN_SENTINEL": "off"})
        self.again(lambda r: dict(r, exit=1))
        self.again(tree="0" * 12, code_tree="0" * 40)  # and a newer one on other code: skipped, the red one decides
        self.assertNotIn("cached", self.fm("check", env={"FOREMAN_SENTINEL": "off"}).stdout)

    def test_another_runner_runs_them_once_despite_the_pass(self):
        self.fm("check", "affected", "python3 -B tests/run.py {names}")
        tid = self.close()
        self.fm("check", env={"FOREMAN_SENTINEL": "off"})
        before = self.runs()
        out, ev = self.finish(tid)
        self.assertEqual(self.runs(), before + 1)
        self.assertNotIn("reused", ev)


class CloseSized(ForemanTestCase):
    """T-4832: the close sizes its linked-test run from the recorded seconds, as ship's affected stage does: a set over
    the ceiling is refused at once (no test runs), one under it runs with the sized limit. The layout is Sampo's own
    (plugin/tests/run.py with the suite beside it), so the record is read the way it is for this repo."""
    RUNS_TEST_RUNNER = True

    def setUp(self):
        super().setUp()
        self.fm("init")
        tests = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(tests)
        shutil.copy(os.path.join(HERE, "run.py"), os.path.join(tests, "run.py"))
        self.count = os.path.join(self.tmp, "count")  # outside the repo: a run must not change the tree it's judged on
        self.times = os.path.join(self.tmp, "times.json")  # the run record the close reads (FM_TEST_TIMES)
        self.write("calc.py", SRC)
        self.write("plugin/tests/test_calc.py",
                   "import os, sys, unittest\nsys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname("
                   "os.path.abspath(__file__)))))\nimport calc\n\n\nclass Calc(unittest.TestCase):\n    def test_add(self):\n"
                   f"        open({self.count!r}, 'a').write('x\\n')\n        self.assertEqual(calc.add(1, 2), 3)\n")
        for i in range(4):  # the rest of the suite: linked to nothing the close changes, so never run here
            # T-10996: a header naming a scope declares it, so the module is no standing rule (a header-less one ran on every
            # change: "5 of 5 test files" in every case above)
            self.write(f"plugin/tests/test_other{i}.py", "# map-links: calc_later.py\nimport unittest\n\n\nclass Other(unittest.TestCase):\n"
                       "    def test_it(self):\n        pass\n")
        self.write(".gitignore", "__pycache__/\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "suite"], check=True)
        self.fm("check", "add", "python3 plugin/tests/run.py")
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")
        self.p = c.find_project(self.repo)

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def record(self, calc, others, cpus=8):
        """The run record: test_calc.Calc took `calc` s, each other module `others` s; the host has `cpus` CPUs."""
        d = {"test_calc.Calc": calc, **{f"test_other{i}.Other": others for i in range(4)}}
        with open(self.times, "w") as f:
            json.dump(d, f)
        self.host = {"FM_TEST_TIMES": self.times, "FOREMAN_HOST": f"load=0,cpus={cpus}"}

    def runs(self):
        try:
            with open(self.count) as f:
                return len(f.read().split())
        except OSError:
            return 0

    def close(self, check="true"):
        tid = self.fm_json("task", "new", "Change add", "--type", "FEATURE", "--tier", "S", "--ac", "works :: " + check,
                           "--step", "s", "--scope", "calc.py")["id"]
        self.fm("focus", tid)
        self.write("calc.py", SRC + "# tidy\n")
        return tid

    def finish(self, tid, check=False):
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False,
                    env=dict({"FOREMAN_SENTINEL": "off"}, **self.host))
        if not check:
            return r
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def edited_test(self, *, mixed=True, check="true", cost=1.0):
        self.record(calc=2.0, others=cost, cpus=1)
        test = "plugin/tests/test_other0.py"
        tid = self.fm_json("task", "new", "Exercise a change", "--type", "FEATURE", "--tier", "S",
                           "--ac", "works :: " + check, "--step", "s", "--scope", test + " calc.py")["id"]
        self.fm("focus", tid)
        if mixed:
            self.write("calc.py", SRC + "# tidy\n")
        self.write(test, "import unittest\n\n\nclass New(unittest.TestCase):\n    def test_new(self):\n        pass\n")
        return tid

    def test_skip_affected_keeps_the_changed_module_and_refuses_its_red(self):
        tid = self.edited_test()
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(1, "FAIL: test_new (test_other0.New.test_new)"))
        self.assertNotEqual(code, 0, out)
        self.assertTrue(seen, out)
        self.assertEqual(self.last_close()["cmd"], "python3 plugin/tests/run.py test_other0")
        self.assertIn("test_other0", out)
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_skip_affected_runs_only_the_edited_test_and_records_the_rest(self):
        tid = self.edited_test()
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(0, "Ran 1 test in 0.1s\nOK"))
        self.assertEqual(code, 0, out)
        self.assertEqual(len(seen), 1, out)
        self.assertEqual(self.last_close()["cmd"], "python3 plugin/tests/run.py test_other0")
        self.assertIn("affected tests skipped: slow", out)
        self.assertIn("affected tests waived: slow", c.find_brief(self.p, tid).section("Log"))

    def test_skip_affected_does_not_claim_a_waiver_when_only_the_edited_test_ran(self):
        tid = self.edited_test(mixed=False)
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(0, "Ran 1 test in 0.1s\nOK"))
        self.assertEqual(code, 0, out)
        self.assertEqual(len(seen), 1, out)
        self.assertNotIn("affected tests skipped", out)
        self.assertNotIn("affected tests waived", c.find_brief(self.p, tid).section("Log"))

    def test_skip_affected_does_not_repeat_a_criterion_that_ran_the_edited_module(self):
        tid = self.edited_test(check="python3 plugin/tests/run.py test_other0")
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(0, "Ran 1 test in 0.1s\nOK"))
        self.assertEqual(code, 0, out)
        self.assertEqual(len(seen), 1, out)
        self.assertIn("affected tests skipped: slow", out)

    def test_skip_affected_can_still_waive_only_linked_tests(self):
        self.record(calc=2, others=1)
        tid = self.close()
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(1, "FAIL: unrelated"))
        self.assertEqual(code, 0, out)
        self.assertEqual(seen, [], out)
        self.assertIn("affected tests skipped: slow", out)

    def test_skip_affected_requires_completion_even_without_a_strict_project(self):
        tid = self.edited_test()
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(1, "ModuleNotFoundError: No module named 'yaml'"))
        self.assertNotEqual(code, 0, out)
        self.assertTrue(seen, out)
        self.assertIn("verification incomplete", out)
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_skip_affected_does_not_defer_the_edited_module_on_a_green_shape_alone(self):
        tid = self.edited_test(cost=1500.0)
        with mock.patch.object(cli, "_close_limit", return_value=(None, "over the ceiling")):
            code, out, seen = self.finish_inproc(tid, skip="slow", shape=(0, "Ran 1 test in 0.1s\nOK"))
        self.assertNotEqual(code, 0, out)
        self.assertFalse(seen, out)
        self.assertIn("test_other0", out)
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def reached_task(self, prior=None, *, data=False, stale=False, lane=False):
        self.record(calc=2.0, others=100)
        target = "plugin/data/fixture_target.json" if data else "plugin/lib/sampo/fixture_target.py"
        os.makedirs(os.path.dirname(os.path.join(self.repo, target)))
        self.write(target, "1\n" if data else "def value():\n    return 1\n")
        if not data:
            self.write("plugin/tests/test_driver.py",
                       "# map-class-imports: fixture_target\n# map-links: plugin/lib/sampo/unrelated.py\n"
                       "import unittest\nclass Actual(unittest.TestCase):\n"
                       "    def test_value(self):\n        from sampo import fixture_target\n"
                       "        self.assertTrue(fixture_target.value())\n"
                       "class Sibling(unittest.TestCase):\n    def test_other(self): pass\n")
        self.write("plugin/tests/test_reader.py",
                   f"# map-links: {target}\nimport unittest\nfrom pathlib import Path\nclass Text(unittest.TestCase):\n"
                   f"    def test_file(self):\n        self.assertTrue(Path({target!r}).read_text())\n")
        self.write("plugin/tests/test_broad.py",
                   f"# map-links: {target}\nimport unittest\nclass Broad(unittest.TestCase):\n"
                   "    def test_unrelated(self): pass\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "test edges"], check=True)
        self.fm("graph", "build")
        tid = self.fm_json("task", "new", "Check direct callers", "--type", "FEATURE", "--tier", "S",
                           "--ac", "works :: test -f " + target, "--step", "s",
                           "--scope", target)["id"]
        root = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"] if lane else self.repo
        self.fm("focus", tid, cwd=root)
        self.write(os.path.join(root, target), "2\n" if data else "def value():\n    return 2\n")
        if prior:
            b = c.find_brief(self.p, tid)
            b.add_evidence(prior, c.run_result(0, "Ran 2 tests in 0.1s\nOK"), ran=True, step=1,
                           tree="0" * 12 if stale else c.worktree_id(root), world=c.world(root)[0])
            c.save_brief(self.p, b)
        c.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "")
        return tid

    def test_reached_classes_need_proof_before_waiving_other_links(self):
        tid = self.reached_task()
        command, _, _ = cli.affected(self.p, c.find_brief(self.p, tid))
        self.assertIn("test_broad", command)
        self.assertIn("test_driver::Actual", command)
        code, out, seen = self.finish_inproc(tid, skip="slow")
        self.assertNotEqual(code, 0, out)
        self.assertIn("test_driver::Actual", out)
        self.assertIn("test_reader", out)
        self.assertNotIn("test_broad", out)
        self.assertEqual(seen, [])
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_reached_class_cannot_be_covered_by_its_sibling(self):
        tid = self.reached_task("python3 plugin/tests/run.py test_driver.Sibling test_reader")
        code, out, seen = self.finish_inproc(tid, skip="slow")
        self.assertNotEqual(code, 0, out)
        self.assertIn("test_driver::Actual", out)
        self.assertNotIn("test_reader", out)
        self.assertNotIn("test_broad", out)
        self.assertEqual(seen, [])
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_a_finish_whose_check_filters_with_k_names_the_class_it_left_out(self):  # T-13860: the finish itself, no part mocked
        tid = self.reached_task("python3 plugin/tests/run.py test_driver test_reader -k Sibling")
        code, out, seen = self.finish_inproc(tid, skip="slow")
        self.assertNotEqual(code, 0, out)
        self.assertIn("test_driver::Actual", out)
        self.assertEqual(seen, [])
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_oversized_lane_cannot_hand_unrun_readers_to_a_future_merge(self):
        tid = self.reached_task(data=True, lane=True)
        b = c.find_brief(self.p, tid)
        lane = c.find_project(b.meta["lane"])
        args = types.SimpleNamespace(timeout=60, timeout_sized=True, json=True)
        with mock.patch.object(cli, "_close_limit", return_value=(None, "over the ceiling")), \
                mock.patch.object(cli, "_merge_verified", return_value=True) as merge, \
                mock.patch.object(c, "run_command", side_effect=AssertionError("oversized run")):
            with self.assertRaises(c.PolicyError) as caught:
                cli._close_affected(lane, b, {}, args)
            self.assertIn("reached tests", str(caught.exception))
            self.assertIn("test_reader", str(caught.exception))
            self.assertEqual(merge.call_count, 1, str(caught.exception))
            self.assertNotIn("test_broad", str(caught.exception))
            refusal = c.ledger_events(self.p, ("close_affected",))[-1]["data"]
            self.assertNotIn("deferred", refusal)
            self.assertEqual(refusal["reached_unrun"], ["test_reader"])
            b.add_evidence("python3 plugin/tests/run.py test_reader",
                           c.run_result(0, "Ran 1 test in 0.1s\nOK"), ran=True, step=1,
                           tree=c.worktree_id(lane.root), world=c.world(lane.root)[0])
            cli._close_affected(lane, b, {}, args)
            deferred = c.ledger_events(self.p, ("close_affected",))[-1]["data"]
            self.assertEqual(deferred["deferred"], "land gate")
            self.assertFalse(deferred["reached_unrun"])

    def test_reached_class_cannot_be_deferred_on_a_shape_pass_or_stale_reader_proof(self):
        tid = self.reached_task("python3 plugin/tests/run.py test_reader", data=True, stale=True)
        with mock.patch.object(cli, "_close_limit", return_value=(None, "over the ceiling")):
            code, out, seen = self.finish_inproc(tid, shape=(0, "Ran 2 tests in 0.1s\nOK"))
        self.assertNotEqual(code, 0, out)
        self.assertIn("test_reader", out)
        self.assertNotIn("test_broad", out)
        self.assertEqual(seen, [])
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def sized(self, small):
        """The whole linked set is over the ceiling; the readers of the change alone get `small` as their limit."""
        return mock.patch.object(cli, "_close_limit", side_effect=lambda p, tests, cmd, env: (
            (None, "over the ceiling") if any("test_broad" in t for t in tests) else small))

    def test_a_capped_close_runs_the_readers_of_the_change_itself_and_defers_the_rest(self):  # T-14119 (T-12307)
        tid = self.reached_task(data=True)
        with self.sized((60, "")):
            code, out, seen = self.finish_inproc(tid, linked=(0, "Ran 1 test in 0.1s\nOK"), shape=(0, "Ran 2 tests in 0.1s\nOK"))
        self.assertEqual(code, 0, out)
        self.assertEqual(len(seen), 1, "the readers ran once")
        self.assertIn("running the 1 that read the change: test_reader", out)
        self.assertEqual(self.last_close()["deferred"], "next full gate")
        self.assertIn("`python3 plugin/tests/run.py test_reader` → exit 0", "\n".join(c.find_brief(self.p, tid).evidence()))

    def test_a_capped_close_stays_open_when_a_reader_is_red_or_ran_nothing(self):  # T-14119 (T-12307)
        for linked in ((1, "FAIL: test_file (test_reader.Reader)\nRan 1 test in 0.1s\nFAILED (failures=1)"), (0, "")):
            with self.subTest(linked=linked):
                tid = self.reached_task(data=True)
                with self.sized((60, "")):
                    code, out, _ = self.finish_inproc(tid, linked=linked, shape=(0, "Ran 2 tests in 0.1s\nOK"))
                self.assertNotEqual(code, 0, out)
                self.assertIn("reached tests still need a passing check", out)
                self.assertNotEqual(c.find_brief(self.p, tid).status, "done")
                self.tearDown()
                self.setUp()

    def test_reached_class_and_whole_reader_allow_other_links_to_be_waived(self):
        tid = self.reached_task("python3 plugin/tests/run.py test_driver.Actual test_reader")
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(0, "Ran 2 tests in 0.1s\nOK"))
        self.assertEqual(code, 0, out)
        self.assertEqual(seen, [], "the step already covered both direct readers")
        self.assertIn("affected tests skipped: slow", out)

    def test_reached_class_accepts_a_full_gate_receipt_without_a_new_command(self):
        tid = self.reached_task()
        with mock.patch.object(cli, "_gates_cover", return_value="full gate on this tree") as gate:
            code, out, seen = self.finish_inproc(tid, skip="slow")
        self.assertEqual(code, 0, out)
        self.assertEqual(seen, [])
        self.assertEqual(gate.call_args.args[1], ["plugin/tests/test_driver.py", "plugin/tests/test_reader.py"])

    def test_reached_class_normal_finish_still_runs_the_linked_set_once(self):
        tid = self.reached_task(data=True)
        code, out, seen = self.finish_inproc(tid, linked=(0, "Ran 2 tests in 0.1s\nOK"))
        self.assertEqual(code, 0, out)
        self.assertEqual(len(seen), 1, out)

    def test_sized_under_the_ceiling_runs_with_the_sized_limit(self):
        self.record(calc=2.0, others=100.0)  # 2 of 402 recorded s: a small set, a limit of the floor
        tid = self.close()
        before = self.runs()
        r = self.finish(tid, check=True)
        self.assertEqual(self.runs(), before + 1, "the linked test runs once, under its sized limit")
        self.assertIn("limit 300 s", r.stdout)
        ev = c.ledger_events(self.p, ("close_affected",))[-1]["data"]
        self.assertEqual(ev["sized_s"], 300, "the record's sized limit is kept beside the one that ran")
        self.assertEqual(ev["limit"], 600, "the run gets the fixed 600 s when that is more: never sooner than before")

    def test_LaneDefers_a_lane_close_over_the_ceiling_leaves_the_set_to_the_lands_gate(self):
        # T-7702: in a lane the refusal had no way out: a builder can't run sampo check (T-6441) and the land's gate
        # runs the batch's affected classes before trunk moves (T-7666), so the lane was left for a hand close
        self.record(calc=1000.0, others=600.0, cpus=1)
        tid = self.fm_json("task", "new", "Change add", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "calc.py")["id"]
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        self.fm("focus", tid, cwd=path)
        with open(os.path.join(path, "calc.py"), "w") as f:
            f.write(SRC + "# tidy\n")
        before = self.runs()
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", "--commit", "Change add", cwd=path,
                    check=False, env=dict({"FOREMAN_SENTINEL": "off"}, **self.host))
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, out)
        self.assertEqual(self.runs(), before, "nothing runs in the close: the land's gate runs it")
        self.assertIn("linked tests: deferred to the land's gate", out)
        ev = c.ledger_events(self.p, ("close_affected",))[-1]["data"]
        self.assertEqual(ev["deferred"], "land gate", ev)
        self.assertIn("over the 1500 s limit", ev["sized"])

    def test_a_lane_close_defers_only_when_the_merge_is_verified(self):
        # T-7702 review: deferring is safe only when a suite runs on the merge (lanes.pm_cmd); with none it refuses
        self.assertTrue(cli._merge_verified(self.p, self.repo), "the repo's own runner verifies the merge")
        bare = os.path.join(self.tmp, "bare")
        os.makedirs(bare)
        self.assertFalse(cli._merge_verified(self.p, bare), "gated, no runner: nothing would run the set")
        self.fm("lane", "mode", "live")
        self.assertTrue(cli._merge_verified(c.find_project(self.repo), bare), "a live project's gates verify it")

    def test_sized_over_the_ceiling_with_red_shape_classes_refuses_and_runs_no_linked_test(self):
        # T-12039: over the ceiling, the repo-shape classes stand in for the set; red ones refuse the close, naming them
        self.record(calc=1000.0, others=600.0, cpus=1)  # 1000 s on one worker: about 1560 s, over the 1500 s ceiling
        tid = self.close()
        code, out, seen = self.finish_inproc(tid, shape=(1, "FAIL: test_x (test_docs.PluginFiles.test_x)\n"))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(seen, [], "a set that cannot finish under the ceiling runs no linked test")
        self.assertIn("the repo-shape classes are red", out)
        self.assertIn("test_docs.PluginFiles.test_x", out)

    def test_a_slow_failed_shape_run_does_not_start_a_second_complete_run(self):
        self.record(calc=1000.0, others=600.0, cpus=1)
        tid = self.close()
        failure = "FAIL: test_x (test_docs.PluginFiles.test_x)\n"
        replies = iter([(1, failure), (0, "a second run would hide the failure")])
        with mock.patch.object(cli, "_slow_gate", return_value=0):
            code, out, _ = self.finish_inproc(tid, shape=replies)
        self.assertNotEqual(code, 0, out)
        self.assertIn("test_docs.PluginFiles.test_x", out)
        self.assertEqual(next(replies)[0], 0)
        self.assertEqual(self.last_close()["exit"], 1)

    def test_shape_retry_keeps_the_first_record_and_does_not_repeat_a_missing_selector(self):
        self.record(calc=1000.0, others=600.0, cpus=1)
        tid = self.close()
        code, out, _ = self.finish_inproc(tid, shape=iter([(1, "run.py: no test matches missing; stop")]))
        self.assertNotEqual(code, 0, out)
        self.assertIn("no test matches", out)
        record = {"ok": False, "failed": [{"class": "test_demo.C", "test": "test_x", "first": "ValueError: old"}]}
        with mock.patch.object(c, "run_record", return_value=record) as read:
            code, out, _ = self.finish_inproc(tid, shape=iter([(1, "cut output"), (0, "green")]))
        self.assertEqual(code, 0, out)
        row = self.last_close()
        self.assertTrue(row["first_run_id"])
        self.assertEqual(read.call_args.args[-1], row["first_run_id"])
        self.assertIn("ValueError: old", str(row["first_failures"]))

    def test_sized_over_the_ceiling_with_green_shape_classes_defers_to_the_next_full_gate(self):
        # T-12039: the close finishes with its linked set deferred, and the next full check covers it (the test below)
        self.record(calc=1000.0, others=600.0, cpus=1)
        tid = self.close()
        code, out, seen = self.finish_inproc(tid, shape=(0, ""))
        self.assertEqual(code, 0, out)
        self.assertEqual(seen, [], "the linked set is not run here")
        self.assertIn("the next full gate covers the set", out)
        self.assertEqual(self.last_close()["deferred"], "next full gate")

    def test_T3313_a_refusal_names_every_failing_class_with_its_cause_and_stores_them(self):
        """T-3313: a timeout (killed at the class cap) reads as a timeout, not as an assertion, and every failing class is
        in the refusal and in the close's record, none cut at a few hundred characters."""
        out = ("==== test_calc.Broken\nERROR: test_x (test_calc.Broken.test_x)\n-----\nTraceback (most recent call last):\n"
               "ValueError: bad input\n\n==== test_calc.Off\nFAIL: test_add (test_calc.Off.test_add)\n-----\n"
               "AssertionError: 2 != 3\n\n==== test_calc.Slow\nstill running after 480s: killed (T-1808)\n\n"
               "  failed class: test_calc.Broken\n  failed class: test_calc.Off\n  failed class: test_calc.Slow\n\n"
               "Ran 3 tests in 480.2s\n\nFAILED (3 classes)\n")
        self.record(calc=1.0, others=1.0, cpus=1)  # the record sets self.host (the close reads it)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertNotEqual(code, 0, text)
        self.assertIn("test_calc.Slow: killed at 480 s (the class's cap, T-1808)", text)
        self.assertIn("test_calc.Off: assertion: AssertionError: 2 != 3", text)
        self.assertIn("test_calc.Broken: error: ValueError: bad input", text)
        stored = self.last_close()
        self.assertEqual(stored["causes"], [["test_calc.Broken", "error: ValueError: bad input"],
                                            ["test_calc.Off", "assertion: AssertionError: 2 != 3"],
                                            ["test_calc.Slow", "killed at 480 s (the class's cap, T-1808)"]])
        self.assertEqual(len(stored["failing"]), 2, stored)  # the two tests named by FAIL/ERROR lines
        self.assertEqual((stored["failing_n"], stored["causes_n"]), (2, 3), stored)  # the counts: the killed class has a cause, no test name

    def test_T12201_a_named_failure_that_quotes_an_environment_phrase_is_refused(self):
        """T-12201: a test that ran and failed is red, whatever its output quotes: the linked run's env excuse reads only
        an output that names no failing test, as the shape run's guard does (T-12039)."""
        out = ("FAIL: test_add (test_calc.Off.test_add)\nAssertionError: 'No module named yaml' != ''\n\n"
               "FAILED (failures=1)\n")
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertNotEqual(code, 0, text)
        self.assertNotIn("not held against the close", text)
        self.assertIn("test_calc.Off.test_add", text)
        self.assertEqual(self.last_close()["exit"], 1)

    def test_T12201_a_failing_class_named_FailedTest_is_refused(self):
        """T-12201: a class named _FailedTest ran and failed; only unittest's loader import failure is no test that ran."""
        out = ("FAIL: test_add (test_calc._FailedTest.test_add)\nAssertionError: 'No module named yaml' != ''\n\n"
               "FAILED (failures=1)\n")
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertNotEqual(code, 0, text)
        self.assertNotIn("not held against the close", text)
        self.assertIn("test_calc._FailedTest.test_add", text)

    def test_T12201_a_bare_fail_line_is_refused(self):
        """T-12201: a bare FAIL: line is a named failure (the shape run's own pattern), whatever the excuse it quotes."""
        out = "FAIL: test_add\nAssertionError: 'No module named yaml' != ''\n\nFAILED (failures=1)\n"
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertNotEqual(code, 0, text)
        self.assertNotIn("not held against the close", text)

    def test_T12201_a_dotted_module_import_failure_is_still_an_environment_excuse(self):
        """T-12201: unittest names a dotted module's import failure under the loader too: no test ran, so still the environment's."""
        out = ("ERROR: pkg.test_x (unittest.loader._FailedTest.pkg.test_x)\n"
               "ImportError: Failed to import test module: pkg.test_x\nModuleNotFoundError: No module named 'yaml'\n\n"
               "FAILED (errors=1)\n")
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertEqual(code, 0, text)
        self.assertIn("not held against the close", text)

    def test_T12201_another_tools_error_line_is_still_an_environment_excuse(self):
        """T-12201: an ERROR line that names no test (another tool's output) is no failing test: the environment's excuse stands."""
        out = "ERROR: could not reach registry: Connection refused\n"
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertEqual(code, 0, text)
        self.assertIn("not held against the close", text)

    def test_T12201_a_tool_error_naming_a_module_failure_is_still_an_environment_excuse(self):
        """T-12201: a tool's ERROR line whose parenthesis holds a message names no test, so the environment's excuse stands."""
        out = ("ERROR: runner (ModuleNotFoundError: No module named 'yaml')\n\n"
               "FAILED (errors=1)\n")
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertEqual(code, 0, text)
        self.assertIn("not held against the close", text)

    def test_T12201_a_tool_error_with_a_plain_message_in_parens_is_an_environment_excuse(self):
        """T-12201: a parenthesis holding a message (no colon, spaces) is no test id, so the ERROR line names no test."""
        out = "ERROR: registry (Connection refused)\n\nFAILED (errors=1)\n"
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertEqual(code, 0, text)
        self.assertIn("not held against the close", text)

    def test_T12201_a_setUpClass_error_from_a_missing_module_is_an_environment_excuse(self):
        """T-12201: a class fixture is no test that ran; its missing module is the environment's, not a named failure."""
        out = ("ERROR: setUpClass (test_c.C)\nModuleNotFoundError: No module named 'yaml'\n\n"
               "FAILED (errors=1)\n")
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertEqual(code, 0, text)
        self.assertIn("not held against the close", text)

    def test_T12201_a_setUpModule_error_from_a_missing_module_is_an_environment_excuse(self):
        """T-12201: a module fixture is no test that ran either; its missing module is the environment's (as setUpClass's)."""
        out = ("ERROR: setUpModule (test_m)\nModuleNotFoundError: No module named 'yaml'\n\n"
               "FAILED (errors=1)\n")
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertEqual(code, 0, text)
        self.assertIn("not held against the close", text)

    def test_T12201_a_failing_test_with_a_bracket_id_outside_the_set_is_refused(self):
        """T-12201: a failing test whose bracketed id holds a character the id pattern lacks still names a test that ran."""
        out = ("FAIL: test_x (test_c.C.test_x[x?y])\nAssertionError: 'No module named yaml' != ''\n\n"
               "FAILED (failures=1)\n")
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertNotEqual(code, 0, text)
        self.assertNotIn("not held against the close", text)

    def test_T12201_an_import_failure_is_still_an_environment_excuse(self):
        """T-12201: an import failure names no test that ran (unittest's _FailedTest), so a missing module is still the
        environment's, not held against the close."""
        out = ("ERROR: test_x (unittest.loader._FailedTest.test_x)\n"
               "ImportError: Failed to import test module: test_x\nModuleNotFoundError: No module named 'yaml'\n\n"
               "FAILED (errors=1)\n")
        self.record(calc=1.0, others=1.0, cpus=1)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertEqual(code, 0, text)
        self.assertIn("not held against the close", text)

    def test_T3313_a_refusal_prints_every_class_past_fifty(self):
        """T-3313: a run with more than the printed-lines default (50) failing classes names every one in the refusal."""
        classes = [f"test_calc.C{i:03d}" for i in range(60)]
        out = "".join(f"==== {k}\nFAIL: test_x ({k}.test_x)\n-----\nAssertionError: 1 != 2\n\n" for k in classes)
        out += "".join(f"  failed class: {k}\n" for k in classes) + "\nFAILED (60 classes)\n"
        self.record(calc=1.0, others=1.0, cpus=1)  # the record sets self.host (the close reads it)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertNotEqual(code, 0, text)
        for k in classes:
            self.assertIn(f"{k}: assertion: AssertionError: 1 != 2", text)
        self.assertNotIn("(+", text)  # no "(+N left out)" note

    def test_T6638_a_unittest_style_run_with_no_class_block_counts_and_causes_every_name(self):
        """T-6638: a run that names its failing tests only (no `failed class:` block) keeps every name in the count and in
        the causes: the fallback to the test names is not cut at 200 while the record counts 250."""
        out = "".join(f"FAIL: test_x (test_calc.C{i:03d}.test_x)\n-----\nAssertionError: 1 != 2\n\n" for i in range(250))
        out += "\nFAILED (failures=250)\n"
        self.record(calc=1.0, others=1.0, cpus=1)  # the record sets self.host (the close reads it)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertNotEqual(code, 0, text)
        stored = self.last_close()
        self.assertEqual((stored["failing_n"], stored["causes_n"]), (250, 250), stored)

    def test_T8547_a_refusal_counts_every_name_past_the_ledgers_200(self):
        """T-8547: the refusal's "K left out" counts every failing name, not the 200 the ledger keeps (251 reds: 245 left
        out after the six shown, not 194)."""
        out = "".join(f"FAIL: test_x (test_calc.C{i:03d}.test_x)\n-----\nAssertionError: 1 != 2\n\n" for i in range(251))
        out += "\nFAILED (failures=251)\n"
        self.record(calc=1.0, others=1.0, cpus=1)  # the record sets self.host (the close reads it)
        tid = self.close()
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertNotEqual(code, 0, text)
        self.assertIn("245 left out", text)
        self.assertNotIn("194 left out", text)

    def test_T8547_a_baseline_whose_ledger_row_is_cut_at_200_excuses_no_name(self):
        """T-8547: the baseline excuse must not pass a red that the baseline's ledger row can't prove: the row keeps 200 of
        its 250 names, so a new name past the cut (test_calc.Zz sorts last) is not known to be the baseline's."""
        base = [f"test_calc.C{i:03d}.test_x" for i in range(250)]
        out = "".join(f"FAIL: test_x ({n})\n-----\nAssertionError: 1 != 2\n\n" for n in base + ["test_calc.Zz.test_x"])
        out += "\nFAILED (failures=251)\n"
        self.record(calc=1.0, others=1.0, cpus=1)  # the record sets self.host (the close reads it)
        tid = self.close()
        # the baseline's run, written last: the close reads the newest check_run another task wrote
        c.log_event(self.p, "check_run", task="T-9999", data={"results": [
            {"cmd": "python3 tests/run.py", "exit": 1, "failing": base[:200], "failing_n": 250}]}, session="t")
        code, text, _ = self.finish_inproc(tid, linked=(1, out))
        self.assertNotEqual(code, 0, text)
        self.assertNotIn("already red", text)

    def finish_inproc(self, tid, linked=(0, ""), timeout=None, shape=(0, ""), skip=None):
        """The close in this process, so c.run_command can be stubbed for the linked tests (the run.py command): it
        answers `linked` (code, output) and records the limit it was given. `shape` (T-12039) answers the repo-shape
        run an oversized set falls back to. Returns (exit code, text, limits seen)."""
        seen = []
        real = c.run_command
        shape_cmd = c.repo_shape_cmd(c.repo_shape_classes())

        def stub(root, cmd, timeout_s, env=None, **kw):
            if "run.py" not in cmd:
                return real(root, cmd, timeout_s, env=env, **kw)
            if cmd == shape_cmd:
                return next(shape) if hasattr(shape, "__next__") else shape
            seen.append(timeout_s)
            return next(linked) if hasattr(linked, "__next__") else linked
        argv = ["task", "finish", tid, "--audit", "self", "--run", "true"] + (["--timeout", str(timeout)] if timeout else [])
        if skip:
            argv += ["--skip-affected", skip]
        out, err, cwd = io.StringIO(), io.StringIO(), os.getcwd()
        os.chdir(self.repo)
        try:
            with mock.patch.dict(os.environ, dict({"FOREMAN_SENTINEL": "off"}, **self.host)), \
                    mock.patch.object(c, "run_command", side_effect=stub), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    code = cli.main(argv)
                except SystemExit as e:
                    code = e.code
        finally:
            os.chdir(cwd)
        return code, out.getvalue() + err.getvalue(), seen

    def last_close(self):
        return c.ledger_events(self.p, ("close_affected",))[-1]["data"]

    def strict_result(self, result, *, shape=False):
        self.record(calc=1000.0 if shape else 2.0, others=100.0, cpus=1)
        tid = self.close('python3 -c "import calc; assert calc.add(1, 2) == 3"')
        c.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "")
        code, out, _ = self.finish_inproc(tid, **({"shape": result} if shape else {"linked": result}))
        self.assertNotEqual(code, 0, out)
        self.assertIn("verification incomplete", out)
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")
        record = self.last_close()
        self.assertNotIn("deferred", record)
        self.assertIn("incomplete", record["refused"])
        return out, record["reason"]

    def native_criterion(self):
        self.record(calc=2.0, others=100)
        cmd = "python3 plugin/tests/run.py test_calc"
        tid = self.close(cmd)
        c.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "")
        return tid, cmd

    def test_strict_matching_criterion_does_not_turn_silence_into_a_linked_pass(self):
        tid, cmd = self.native_criterion()
        code, out, seen = self.finish_inproc(tid, linked=(0, ""))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(len(seen), 1)
        self.assertIn("no test execution", out)
        b = c.find_brief(self.p, tid)
        self.assertNotEqual(b.status, "done")
        self.assertNotIn(cmd, cli._recorded_checks(b)[0])

    def test_strict_matching_criterion_rejects_a_missed_selector_even_beside_a_count(self):
        tid, cmd = self.native_criterion()
        code, out, seen = self.finish_inproc(tid, linked=(0, "run.py: no test matches missing\nRan 1 test in 0.1s\nOK"))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(len(seen), 1)
        self.assertIn("selector", out)
        self.assertNotIn(cmd, cli._recorded_checks(c.find_brief(self.p, tid))[0])

    def test_strict_matching_criterion_preserves_an_exact_post_merge_pass(self):
        tid, cmd = self.native_criterion()
        with mock.patch.object(cli, "_pm_proof", side_effect=lambda p, check, *a, **kw:
                               {"sha": "a" * 40} if check == cmd else None):
            code, out, seen = self.finish_inproc(tid, linked=(1, "FAIL: should not run"))
        self.assertEqual(code, 0, out)
        self.assertEqual(seen, [], out)
        b = c.find_brief(self.p, tid)
        self.assertIn(cmd, cli._recorded_checks(b)[0])
        b.add_evidence(cmd, c.run_result(0, ""), ac=1, ran=True)
        self.assertNotIn(cmd, cli._recorded_checks(b)[0], "a newer silence supersedes the receipt")

    def test_skip_affected_matching_criterion_still_needs_the_edited_tests_to_run(self):
        tid = self.edited_test(check="python3 plugin/tests/run.py test_other0")
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(0, ""))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(len(seen), 1)
        self.assertIn("no test execution", out)
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_strict_matching_criterion_reruns_a_historical_silent_pass(self):
        tid, cmd = self.native_criterion()
        b = c.find_brief(self.p, tid)
        b.add_evidence(cmd, c.run_result(0, ""), ac=1, ran=True, tree=c.worktree_id(self.repo),
                       world=c.world(self.repo)[0])
        c.save_brief(self.p, b)
        self.assertNotIn(cmd, cli._recorded_checks(b)[0])
        code, out, seen = self.finish_inproc(tid, linked=(1, "FAIL: test_add (test_calc.Calc.test_add)"))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(len(seen), 1, out)
        self.assertNotEqual(c.find_brief(self.p, tid).status, "done")

    def test_strict_matching_criterion_preserves_a_cache_or_join_receipt(self):
        tid, cmd = self.native_criterion()
        b = c.find_brief(self.p, tid)
        for suffix in ("2 more green in the cache", "joined 1 class from a run beside this one"):
            b.add_evidence(cmd, c.run_result(0, f"Ran 0 tests in 0.1s; {suffix}\nOK"), ac=1, ran=True,
                           tree=c.worktree_id(self.repo), world=c.world(self.repo)[0])
            self.assertIn(cmd, cli._recorded_checks(b)[0])
        c.save_brief(self.p, b)
        code, out, seen = self.finish_inproc(tid, linked=(1, "FAIL: should not run"))
        self.assertEqual(code, 0, out)
        self.assertEqual(seen, [], out)
        self.assertIn(cmd, cli._recorded_checks(c.find_brief(self.p, tid))[0])

    def test_native_reuse_note_needs_the_same_tree_and_world_as_the_run(self):
        cmd = "python3 plugin/tests/run.py test_calc"
        tree, world = "1" * 12, "a" * 10
        note = c.run_result(0, "reused: the same command passed on this tree and world at " + c.now())
        for before, env in ((tree, world), ("2" * 12, world), (tree, "b" * 10), (None, world), (tree, "")):
            with self.subTest(before=before, env=env):
                b = c.Brief.new("T-0001", "Check calc", "FEATURE", "S")
                b.add_evidence(cmd, c.run_result(0, "Ran 2 tests in 0.1s\nOK"), ran=True, tree=before, world=env)
                b.add_evidence(cmd, note, ran=True, tree=tree, world=world)
                self.assertEqual(cmd in cli._recorded_checks(b, tree)[0], (before, env) == (tree, world))

    def test_printed_post_merge_marker_and_last_stage_alone_are_no_native_receipt(self):
        cmd = "python3 plugin/tests/run.py test_calc"
        for check, text in ((cmd, "exit 0 · [post-merge record aaaaaaaaa]"),
                            (cmd + " && python3 plugin/tests/run.py test_other0", "exit 0 · Ran 1 test in 1.0s / OK")):
            with self.subTest(check=check):
                b = mock.Mock()
                b.evidence.return_value = [f"- (ac 1) `{check}` → {text} [ran] [tree 12345678] [world abc]"]
                b._verify_gapped.return_value = False
                self.assertNotIn(check, cli._recorded_checks(b)[0])

    def native_pair(self):
        self.record(calc=2.0, others=100)
        cmd = "python3 plugin/tests/run.py test_calc && python3 plugin/tests/run.py test_other0"
        tid = self.close(cmd)
        c.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "")
        return tid, cmd

    def test_native_pair_needs_all_the_runner_summaries(self):
        tid, cmd = self.native_pair()
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(0, "Ran 1 test in 0.1s\nOK"))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(len(seen), 1, out)
        self.assertIn("verification incomplete", out)
        self.assertNotIn(cmd, cli._recorded_checks(c.find_brief(self.p, tid))[0])

    def test_native_pair_cannot_use_a_later_cached_pass_for_a_zero_test_stage(self):
        tid, cmd = self.native_pair()
        text = "Ran 0 tests in 0.1s\n\nOK\nRan 0 tests in 0.1s; 2 more green in the cache\n\nOK\n"
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(0, text))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(len(seen), 1, out)
        self.assertIn("verification incomplete", out)
        self.assertNotIn(cmd, cli._recorded_checks(c.find_brief(self.p, tid))[0])

    def test_native_pair_preserves_both_observations_across_the_evidence_cut(self):
        tid, cmd = self.native_pair()
        text = ("Ran 2 tests in 0.1s\n\nOK\n" + "progress\n" * 100 +
                "Ran 0 tests in 0.1s; joined 1 class from a run beside this one\n\nOK\n")
        code, out, seen = self.finish_inproc(tid, skip="slow", linked=(0, text))
        self.assertEqual(code, 0, out)
        self.assertEqual(len(seen), 1, out)
        b = c.find_brief(self.p, tid)
        self.assertIn(cmd, cli._recorded_checks(b)[0])
        self.assertIn("Ran 2 tests", b.section("Verification evidence"))
        self.assertIn("joined 1 class", b.section("Verification evidence"))

    def test_strict_linked_checks_with_a_real_runner_summary_still_close(self):
        self.record(calc=2.0, others=100.0, cpus=1)
        tid = self.close('python3 -c "import calc; assert calc.add(1, 2) == 3"')
        c.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "")
        code, out, _ = self.finish_inproc(tid, linked=(0, "Ran 1 test in 0.1s\nOK"))
        self.assertEqual(code, 0, out)
        self.assertEqual(c.find_brief(self.p, tid).status, "done")

    def test_strict_silent_runner_is_not_a_pass(self):
        self.strict_result((0, ""))

    def test_strict_skipped_tests_are_not_a_pass(self):
        out, reason = self.strict_result((0, "Ran 2 tests in 0.1s\nOK (skipped=1)"))
        for text in (out, reason):
            self.assertIn("skipped=1", text)

    def test_partial_counts_are_taken_from_runner_summaries_only(self):
        result = ("progress; skipped=91\nRan 23 tests in 0.1s (4 jobs); skipped=2; expected failures=1\n\nOK\n"
                  "Ran 8 tests in 0.1s\nOK (skipped=3, expected failures=2)\n")
        out, reason = self.strict_result((0, result), shape=True)
        for text in (out, reason):
            self.assertIn("skipped=5", text)
            self.assertIn("expected failures=3", text)
            self.assertNotIn("skipped=91", text)

    def test_partial_counts_cannot_echo_unbounded_digits_or_invent_an_omission(self):
        for output in ("exit 0 (partial tests)", "Ran 2 tests in 0.1s\nOK (skipped=" + "9" * 5000 + ")"):
            gap = cli._linked_gap(self.p, None, "python3 plugin/tests/run.py test_calc", 0, output, None, required=True)
            self.assertIn("incomplete", gap)
            self.assertNotIn("skipped=", gap)


    def test_strict_linked_environment_failure_cannot_certify_a_close(self):
        self.strict_result((1, "ModuleNotFoundError: No module named 'yaml'"))

    def test_strict_shape_environment_failure_cannot_certify_a_close(self):
        self.strict_result((1, "ModuleNotFoundError: No module named 'yaml'"), shape=True)

    def test_strict_linked_empty_selection_cannot_certify_a_close(self):
        self.strict_result((0, "Ran 0 tests in 0.0s\nOK"))

    def test_strict_shape_partial_selection_does_not_create_a_deferral(self):
        self.strict_result((0, "run.py: no test matches missing; Ran 2 tests in 0.2s\nOK"), shape=True)

    def test_strict_linked_retry_cannot_replace_a_failure_with_an_empty_selection(self):
        self.strict_result(iter([(1, "failure"), (0, "Ran 0 tests in 0.0s\nOK")]))


    def test_missing_plugin_runner_refuses_before_starting_the_linked_suite(self):
        self.record(calc=2.0, others=100.0)
        tid = self.close()
        os.makedirs(os.path.join(self.repo, "mods", "sampo-ui"))
        head = "python3 plugin/tests/run.py test_calc"
        ui = "cd mods/sampo-ui && ~/.local/bin/claude plugin test ."
        cmd = f"{head} && ({ui}) && python3 plugin/tests/run.py test_other0"
        home = os.path.join(self.tmp, "empty-home")
        os.makedirs(home)
        with mock.patch.dict(os.environ, HOME=home), mock.patch.object(
                cli, "affected", return_value=(cmd, ["plugin/tests/test_calc.py"], ["calc.py"])):
            code, out, seen = self.finish_inproc(tid, linked=(127, "bash: no such file"))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(seen, [], out)
        self.assertIn("~/.local/bin/claude", out)
        event = self.last_close()
        self.assertEqual((event["attempts"], event["refused"]), (0, "missing plugin runner"))
        self.assertNotIn(c.find_brief(self.p, tid).status, c.CLOSED)

    def test_plugin_preflight_recognizes_only_the_literal_combo_and_respects_home(self):
        os.makedirs(os.path.join(self.repo, "mods", "sampo-ui"))
        prefix = "python3 plugin/tests/run.py test_calc::Calc && "
        ui = "cd mods/sampo-ui && ~/.local/bin/claude plugin test ."
        env = {"HOME": self.tmp}
        issue = lambda s: cli._missing_plugin_runner(self.repo, s, env)
        self.assertTrue(issue(prefix + ui))
        self.assertFalse(issue("echo '" + prefix + ui + "'"))
        self.assertFalse(issue(prefix + ui + " || echo fallback"))
        self.assertFalse(issue(prefix + ui.replace("~/.local/bin/claude", "claude")))
        binary = os.path.join(self.tmp, ".local", "bin", "claude")
        os.makedirs(os.path.dirname(binary))
        with open(binary, "w") as out:
            out.write("#!/bin/sh\nexit 0\n")
        self.assertTrue(issue(prefix + ui))
        os.chmod(binary, 0o700)
        self.assertFalse(issue(prefix + ui))
        self.assertFalse(issue(prefix + f"({ui}) && python3 plugin/tests/run.py test_other0"))
        self.assertTrue(issue(prefix + ui.replace("sampo-ui", "absent")))

    def test_a_slow_red_does_not_spend_the_whole_linked_budget_twice(self):
        self.record(calc=2.0, others=100.0)
        tid = self.close()
        with mock.patch.object(cli, "_slow_gate", return_value=0):
            code, out, seen = self.finish_inproc(tid, linked=(1, "FAIL: test_x (test_calc.C.test_x)\n"))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(len(seen), 1)
        self.assertIn("test_calc.C.test_x", out)
        self.assertEqual(self.last_close()["attempts"], 1)

    def test_a_selector_miss_is_not_a_flake(self):
        self.record(calc=2.0, others=100.0)
        tid = self.close()
        code, out, seen = self.finish_inproc(tid, linked=(1, "run.py: no test matches test_calc\n"))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(len(seen), 1)
        self.assertIn("no test matches test_calc", out)

    def test_a_fast_failure_gets_at_most_one_retry_and_both_attempts_are_recorded(self):
        self.record(calc=2.0, others=100.0)
        tid = self.close()
        with mock.patch.object(cli, "_slow_gate", return_value=120):
            code, out, seen = self.finish_inproc(tid, linked=(1, "FAIL: test_x (test_calc.C.test_x)\n"))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(len(seen), 2)
        self.assertEqual(self.last_close()["attempts"], 2)
        self.assertEqual(self.last_close()["first_exit"], 1)

    def test_a_second_failure_cannot_erase_the_first_failed_test(self):
        self.record(calc=2.0, others=100.0)
        tid = self.close()
        replies = iter([(1, "FAIL: test_x (test_calc.C.test_x)\n"), (1, "Permission denied\n")])
        code, out, seen = self.finish_inproc(tid, linked=replies)
        self.assertNotEqual(code, 0, out)
        self.assertEqual(len(seen), 2)
        self.assertIn("test_calc.C.test_x", out)
        self.assertEqual(self.last_close()["retry_exit"], 1)

    def test_a_quick_flake_still_needs_a_full_successful_rerun(self):
        self.record(calc=2.0, others=100.0)
        tid = self.close()
        code, out, seen = self.finish_inproc(tid, linked=iter([(1, "FAIL: test_x\n"), (0, "OK\n")]))
        self.assertEqual(code, 0, out)
        self.assertEqual(len(seen), 2)
        self.assertEqual(self.last_close()["retry_exit"], 0)

    def test_sized_timeout_refuses_with_the_next_gate_advice(self):
        self.record(calc=2.0, others=100.0)  # sized 300 s; the run gets the fixed 600 s, which is more
        tid = self.close()
        code, out, seen = self.finish_inproc(tid, linked=(124, ""))
        self.assertNotEqual(code, 0, out)
        self.assertEqual(seen, [600], "the run gets the fixed limit, not the sized one, when that is more")
        self.assertIn("timed out at 600 s", out)
        self.assertIn("The next full gate (a train or sampo check) covers this tree", out)
        self.assertIn("--skip-affected", out)
        ev = self.last_close()
        self.assertEqual((ev["exit"], ev["limit"], ev["sized_s"]), (124, 600, 300))

    def test_explicit_timeout_is_the_limit_and_nothing_is_sized(self):
        self.record(calc=1000.0, others=600.0, cpus=1)  # over the ceiling: sized, this set would be refused
        tid = self.close()
        code, out, seen = self.finish_inproc(tid, timeout=700)
        self.assertEqual(code, 0, out)
        self.assertEqual(seen, [700], "the explicit --timeout is the limit")
        self.assertNotIn("too many to run", out)
        ev = self.last_close()
        self.assertEqual(ev["limit"], 700)
        self.assertNotIn("sized_s", ev, "no sizing was done")

    def test_empty_record_keeps_the_old_timeout_and_refuses_nothing(self):
        with open(self.times, "w") as f:  # a record with nothing in it: no seconds to size by
            json.dump({}, f)
        self.host = {"FM_TEST_TIMES": self.times, "FOREMAN_HOST": "load=0,cpus=8"}
        tid = self.close()
        code, out, seen = self.finish_inproc(tid, linked=(0, ""))
        self.assertEqual(code, 0, out)
        self.assertEqual(seen, [600], "the old timeout applies")
        self.assertNotIn("too many to run", out)
        self.assertNotIn("sized_s", self.last_close())

    def test_sized_refusal_is_covered_by_the_next_full_gate(self):
        # the refusal's own advice: a full check covers the tree, and the close finishes after it, running nothing
        # (T-12039: the refusal here is a red shape run, stubbed, so the layout's real suite never decides it)
        self.record(calc=1000.0, others=600.0, cpus=1)
        tid = self.close()
        code, out, _ = self.finish_inproc(tid, shape=(1, "FAIL: test_x (test_docs.PluginFiles.test_x)\n"))
        self.assertNotEqual(code, 0, out)
        self.fm("check", env=dict({"FOREMAN_SENTINEL": "off"}, **self.host))
        before = self.runs()
        r = self.finish(tid, check=True)
        self.assertEqual(self.runs(), before, "the full check's pass covers the linked test: nothing runs again")
        self.assertIn("covered by the gates' pass", r.stdout)


if __name__ == "__main__":
    unittest.main()
