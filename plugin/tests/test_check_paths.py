"""T-0126: a gate can declare the paths it covers; fm check skips it when nothing under them changed since its last
pass (and says so), runs it when a covered file changed, and --fresh runs everything; a gate without paths always runs.
T-1101: another open task's red-first test file is left out of the suite gate, and fm check says so."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from helpers import ForemanTestCase

HERE = os.path.dirname(os.path.abspath(__file__))


class CheckPaths(ForemanTestCase):
    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def count(self, name):
        path = Path(self.tmp, name)
        return path.read_text().count("x") if path.exists() else 0

    def test_a_gate_runs_only_when_its_paths_changed(self):
        self.fm("init")
        self.write("src/app.py", "a = 1\n")
        self.fm("check", "add", f"echo x >> {os.path.join(self.tmp, 'src-gate')}")
        self.fm("check", "add", f"echo x >> {os.path.join(self.tmp, 'all-gate')}")
        self.fm("check", "paths", "1", "src/**")
        self.assertIn("src/**", self.fm("check", "list").stdout)
        self.fm("check")
        self.assertEqual((self.count("src-gate"), self.count("all-gate")), (1, 1))
        self.write("docs/notes.md", "n\n")  # outside src/
        out = self.fm("check").stdout
        self.assertEqual((self.count("src-gate"), self.count("all-gate")), (1, 2))
        self.assertIn("skipped: nothing under src/** changed", out)
        self.write("src/app.py", "a = 2\n")
        self.fm("check")
        self.assertEqual(self.count("src-gate"), 2)
        self.write("docs/notes.md", "m\n")
        self.fm("check", "--fresh")
        self.assertEqual(self.count("src-gate"), 3)

    def test_a_rename_out_of_the_paths_runs_it_and_skips_keep_the_real_runs_time(self):
        from sampo import core as c
        self.fm("init")
        self.write("src/app.py", "a = 1\n")
        self.fm("check", "add", f"echo x >> {os.path.join(self.tmp, 'src-gate')}")
        self.fm("check", "paths", "1", "src/**")
        self.fm("check")
        first = [e for e in c.ledger_tail(c.find_project(self.repo), 50) if e.get("event") == "check_run"][-1]["ts"]
        self.write("docs/a.md", "a\n")
        self.fm("check")  # skipped
        self.write("docs/a.md", "b\n")
        self.fm("check")  # skipped again: it still ages from the first, real run (review)
        last = [e for e in c.ledger_tail(c.find_project(self.repo), 50) if e.get("event") == "check_run"][-1]
        self.assertEqual(last["data"]["results"][0]["since"], first)
        os.makedirs(os.path.join(self.repo, "lib"))
        os.rename(os.path.join(self.repo, "src", "app.py"), os.path.join(self.repo, "lib", "app.py"))
        self.fm("check")
        self.assertEqual(self.count("src-gate"), 2, "a file moved out of src/ changed src/")

    def test_a_write_by_another_gate_under_its_paths_runs_it_next_time(self):
        self.fm("init")
        self.write("src/app.py", "a = 1\n")
        self.fm("check", "add", f"echo x >> {os.path.join(self.tmp, 'src-gate')}")
        self.fm("check", "add", "date +%N >> src/gen.py")  # a gate that writes (codegen)
        self.fm("check", "paths", "1", "src/**")
        self.fm("check")
        self.write("docs/a.md", "a\n")
        self.fm("check")  # gate 2 rewrote src/gen.py after gate 1 ran
        self.write("docs/a.md", "b\n")
        self.fm("check")
        self.assertEqual(self.count("src-gate"), 3, "T-1963: gate 1 never saw a src/gen.py gate 2 wrote, so it reruns")

    def test_T3578_an_affected_only_pass_is_no_pass_for_a_full_check(self):
        """T-3578: a merge train's affected-only row carries the gate's own command; it covered only the affected modules,
        so a hand-run full check must run the gate, not reuse that row as a full pass."""
        from sampo import cli
        from sampo import core as c
        self.fm("init")
        self.write("src/app.py", "a = 1\n")
        gate = f"echo x >> {os.path.join(self.tmp, 'src-gate')}"
        self.fm("check", "add", gate)
        self.fm("check", "paths", "1", "src/**")
        self.fm("check")  # the full pass
        p = c.find_project(self.repo)
        last = [e for e in c.ledger_tail(p, 50) if e.get("event") == "check_run"][-1]["data"]
        row = dict(last["results"][0], affected=["test_a"])  # the train's row: the same cmd, only its affected modules
        c.log_event(p, "check_run", data=dict(last, results=[row]))
        self.write("docs/notes.md", "n\n")  # outside src/, but the tree moves: the whole check's own cache can't answer
        for n, claim in enumerate((["test_a"], [])):  # T-3578: a train row that covered nothing (affected []) is no pass either
            with self.subTest(affected=claim):
                # src/ moved since the last whole pass (T-14043 reads on to it): only the affected-only row holds this tree
                self.write("src/app.py", f"a = {n + 2}\n")
                snap = c.worktree_tree(self.repo)  # the row is stamped with this tree, so the whole check's cache reaches it
                row = dict(last["results"][0], affected=claim)
                c.log_event(p, "check_run", data=dict(last, tree=snap[:12], code_tree=c.code_tree(self.repo, snap), results=[row]))
                self.assertIsNone(cli._paths_unchanged(p, gate, ["src/**"], snap[:12]),
                                  "an affected-only row is no pass for the gate's paths")
                before = self.count("src-gate")
                out = self.fm("check").stdout
                self.assertEqual(self.count("src-gate"), before + 1, "an affected-only pass must not skip the full gate\n" + out)


class GateSkip(ForemanTestCase):
    """T-4140: a project gate no changed file maps to is skipped with its reason; an unmapped one is never guessed at;
    the close (sampo check --fresh, which train and ship also run) runs every gate."""
    write = CheckPaths.write

    def count(self, name):
        path = Path(self.gdir, name)
        return path.read_text().count("x") if path.exists() else 0

    def gate(self, name):
        """T-4778: the gate's command names itself first: --affected shows a command cut to 100 characters, and macOS's
        temp root (/private/var/folders/..) put the end of `echo x >> <path>/mapped-gate` past the cut"""
        return f": {name}; echo x >> {os.path.join(self.gdir, name)}"

    def commit(self, files, msg):
        for rel, body in files.items():
            self.write(rel, body)
        for args in (["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", msg]):
            subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)

    def setUp(self):
        super().setUp()
        # T-4778: a deep marker folder, as macOS's temp root is: the gate's full command is over the 100 characters shown
        self.gdir = os.path.join(self.tmp, "deep-" + "d" * 60, "folder")
        os.makedirs(self.gdir)
        self.fm("init")
        self.fm("check", "add", self.gate("mapped-gate"))
        self.fm("check", "add", self.gate("unmapped-gate"))
        self.fm("check", "paths", "1", "src/**")
        self.fm("check", "affected", "true {tests}")
        self.commit({"src/app.py": "a = 1\n", "docs/a.md": "a\n"}, "seed")
        self.fm("task", "new", "edit", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")

    def test_gate_skip_the_full_check_skips_a_mapped_gate_and_says_why_and_fresh_runs_it(self):
        self.fm("check")
        self.write("docs/a.md", "b\n")
        out = self.fm("check").stdout
        self.assertEqual((self.count("mapped-gate"), self.count("unmapped-gate")), (1, 2))
        self.assertIn("skipped: nothing under src/** changed", out)
        self.fm("check", "--fresh")
        self.assertEqual((self.count("mapped-gate"), self.count("unmapped-gate")), (2, 3), "the close runs every gate")

    def gates(self, *extra):
        data = json.loads(self.fm("check", "--affected", "--json", *extra).stdout)
        return {g["cmd"].split(" ")[1].rstrip(";"): g for g in data["gates"]}

    def test_gate_skip_affected_names_each_gate_with_its_reason_and_runs_none(self):
        self.fm("check")  # a passing full run: the pass the skip is measured from (_paths_unchanged)
        self.write("docs/a.md", "b\n")
        by = self.gates()
        self.assertFalse(by["mapped-gate"]["run"])
        self.assertIn("nothing under src/** changed since its pass", by["mapped-gate"]["why"])
        self.assertTrue(by["unmapped-gate"]["run"])
        self.assertIn("sampo check paths 2", by["unmapped-gate"]["why"], "an unmapped gate says how to map it")
        self.assertEqual((self.count("mapped-gate"), self.count("unmapped-gate")), (1, 1), "--affected runs no gate")
        text = self.fm("check", "--affected").stdout
        self.assertIn("nothing under src/** changed since its pass", text)

    def test_gate_skip_without_a_recent_pass_the_full_check_runs_even_a_mapped_gate(self):
        # T-4155: "skipped" is said only when the full check really skips it (_paths_unchanged); no pass yet: it runs
        self.write("docs/a.md", "b\n")
        mapped = self.gates()["mapped-gate"]
        self.assertTrue(mapped["run"], mapped)
        self.assertIn("no recent pass", mapped["why"])
        self.assertNotIn("skipped", mapped["why"])

    def test_gate_skip_a_changed_file_under_its_paths_runs_it(self):
        self.fm("check")
        self.write("src/app.py", "a = 2\n")
        mapped = self.gates()["mapped-gate"]
        self.assertTrue(mapped["run"])
        self.assertIn("src/**", mapped["why"])

    def test_gate_skip_the_suite_gate_the_affected_template_runs_a_part_of_is_not_listed(self):
        # T-4155: matched by its template, as the close does: `python3 -m pytest -q` is not told to be path-mapped
        self.fm("check", "add", "python3 -m pytest -q")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        self.write("docs/a.md", "b\n")
        data = json.loads(self.fm("check", "--affected", "--json").stdout)
        cmds = [g["cmd"] for g in data["gates"]]
        self.assertFalse([x for x in cmds if "pytest" in x], cmds)
        self.assertEqual(len(cmds), 2, "the other two gates are still named")

    def test_gate_skip_the_lines_are_bounded_and_their_failure_is_said(self):
        # T-4155: many gates are counted past GATE_LINES; a gate-line failure is a gates_error, not an empty list
        from sampo import cli
        text = cli._gate_text([{"cmd": f"g{n}", "run": True, "why": "x"} for n in range(cli.GATE_LINES + 3)])
        self.assertEqual(text.count("\n  gate "), cli.GATE_LINES)
        self.assertIn("… 3 more gate(s)", text)
        self.assertIn("gate lines unavailable (KeyError: 'x')", cli._gate_text([], "KeyError: 'x'"))


RED = "import unittest\n\n\nclass Red(unittest.TestCase):\n    def test_red(self):\n        self.fail('not yet')\n"
OWN_RUNNER = ("import os, sys, unittest\n"
              "here = os.path.dirname(os.path.abspath(__file__))\nsys.path.insert(0, here)\n"
              "left = os.environ.get('FOREMAN_SKIP_TESTS', '').split(',')\n"
              "names = sys.argv[1:] or sorted(f[:-3] for f in os.listdir(here) if f.startswith('test_') and f.endswith('.py'))\n"
              "suite = unittest.defaultTestLoader.loadTestsFromNames([n for n in names if n not in left])\n"
              "sys.exit(not unittest.TextTestRunner().run(suite).wasSuccessful())\n")
GREEN = "import unittest\n\n\nclass Green(unittest.TestCase):\n    def test_green(self):\n        pass\n"


class CheckSkip(ForemanTestCase):
    """T-1101: another open task's red-first test file (new, failing in its step-1 evidence) doesn't fail this task's
    fm check: run.py leaves out the modules FOREMAN_SKIP_TESTS names, and fm check names what it left out."""
    RUNS_TEST_RUNNER = True

    write = CheckPaths.write

    def setUp(self):
        super().setUp()
        # the two small classes run at once: in the machine's own slot pool they queue behind every other test run
        os.environ["XDG_RUNTIME_DIR"] = os.path.join(self.tmp, "run")
        os.makedirs(os.environ["XDG_RUNTIME_DIR"], 0o700)

    def suite(self, commit_red=False):
        os.makedirs(os.path.join(self.repo, "tests"))
        shutil.copy(os.path.join(HERE, "run.py"), os.path.join(self.repo, "tests", "run.py"))
        self.write("tests/test_green.py", GREEN)
        self.write("tests/test_red.py", RED)  # task B's new test
        git = ["git", "-C", self.repo]
        subprocess.run(git + ["add", "tests" if commit_red else "tests/run.py", "tests/test_green.py"], check=True)
        subprocess.run(git + ["commit", "-qm", "suite"], check=True)

    def task(self, title, *extra):
        tid = self.fm_json("task", "new", title, "--type", "FEATURE", "--tier", "S", "--step", "red",
                           "--ac", "works :: true", *extra)["id"]
        self.fm("focus", tid)
        return tid

    def red_run(self, tid, cmd):
        """The red run on record at step 1. Typed: Sampo runs no copy of its test runner in a repo that is not its own (T-14024)."""
        self.fm("task", "evidence", tid, "--step", "1", cmd, "✗ exit 1 · the new test fails")
        self.assertIn(f"`{cmd}` → ✗ exit 1", self.fm("task", "show", tid).stdout)

    def red_elsewhere(self, *a_extra, commit_red=False, b_cmd="python3 tests/run.py test_red"):
        """Task B recorded test_red failing at step 1 and was checkpointed; task A is active: A's fm check."""
        self.fm("init")
        self.suite(commit_red)
        self.fm("check", "add", "python3 tests/run.py")
        b = self.task("B builds red")
        self.red_run(b, b_cmd)
        self.fm("checkpoint")
        self.task("A", *a_extra)
        return b, self.fm("check", check=False)

    def test_run_py_leaves_out_the_named_modules(self):
        self.suite()
        run = os.path.join(self.repo, "tests", "run.py")
        clean = {k: v for k, v in os.environ.items() if k != "FOREMAN_SKIP_TESTS"}
        r = subprocess.run([sys.executable, run], capture_output=True, text=True, env=clean)
        self.assertEqual(r.returncode, 1, r.stderr)
        r = subprocess.run([sys.executable, run], capture_output=True, text=True,
                           env=dict(clean, FOREMAN_SKIP_TESTS="test_red"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("test_red", r.stderr, "it says what it left out")

    def test_another_tasks_red_first_test_is_skipped_and_named(self):
        b, r = self.red_elsewhere()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"skipped 1 test file(s) that are only task {b}'s red-first tests: test_red", r.stdout)

    def test_a_red_run_that_sampo_made_itself_is_a_red_first_run_too(self):
        """evidence --run, with a small runner of the repo's own: a copy of Sampo's is refused there (T-14024)."""
        self.fm("init")
        self.suite()
        self.write("tests/run.py", OWN_RUNNER)
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "a runner of its own"], check=True)
        self.fm("check", "add", "python3 tests/run.py")
        b = self.task("B builds red")
        r = self.fm("task", "evidence", b, "--step", "1", "--run", "python3 tests/run.py test_red", check=False)
        self.assertNotIn("won't run", r.stdout + r.stderr)
        self.assertIn("`python3 tests/run.py test_red` → ✗ exit 1", self.fm("task", "show", b).stdout)
        self.fm("checkpoint")
        self.task("A")
        r = self.fm("check", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"skipped 1 test file(s) that are only task {b}'s red-first tests: test_red", r.stdout)

    def test_a_red_test_in_this_tasks_scope_still_runs(self):
        self.assertEqual(self.red_elsewhere("--scope", "tests/test_red.py")[1].returncode, 1)

    def test_a_committed_test_file_is_shared_and_still_runs(self):
        _, r = self.red_elsewhere(commit_red=True)
        self.assertEqual(r.returncode, 1, "other tests may live in it: only a new file is one task's alone")
        self.assertNotIn("skipped", r.stdout)

    def test_a_red_module_never_hides_a_committed_namesake_under_a_second_runner(self):
        self.fm("init")
        self.suite()
        self.write("other/tests/test_red.py", RED.replace("not yet", "independent regression"))
        self.write("other/tests/test_green.py", GREEN)
        shutil.copy(os.path.join(HERE, "run.py"), os.path.join(self.repo, "other/tests/run.py"))
        subprocess.run(["git", "-C", self.repo, "add", "other"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "second suite"], check=True)
        self.fm("check", "add", "python3 tests/run.py -j1")
        self.fm("check", "add", "python3 other/tests/run.py -j1")
        b = self.task("B builds red")
        self.red_run(b, "python3 tests/run.py test_red")
        self.fm("checkpoint")
        self.task("A")
        result = self.fm("check", check=False)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertNotIn("skipped 1 test file", result.stdout)

    def test_a_red_test_matching_the_active_tasks_scope_glob_still_runs(self):
        _, r = self.red_elsewhere("--scope", "tests/test_*.py")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)

    def test_a_shared_files_changed_test_and_new_test_both_run(self):
        # A failed module command cannot attribute individual tests to the other task.
        self.fm("init")
        self.suite()
        os.remove(os.path.join(self.repo, "tests", "test_red.py"))
        self.fm("check", "add", "python3 tests/run.py")
        b = self.task("B changes a shared module")
        self.write("tests/test_green.py", GREEN.replace("pass", "self.fail('existing regression')")
                   + "\n    def test_new(self):\n        self.fail('not yet')\n")
        self.red_run(b, "python3 tests/run.py test_green")
        self.fm("checkpoint")
        self.task("A")
        r = self.fm("check", check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn("skipped", r.stdout)
        self.assertIn("Ran 2 tests", r.stdout + r.stderr)

    def test_a_pass_with_tests_left_out_isnt_reused_once_they_count_again(self):
        b, r = self.red_elsewhere()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.fm("task", "drop", b, "not needed")
        r = self.fm("check", check=False)
        self.assertNotIn("passed on this exact tree already", r.stdout)
        self.assertEqual(r.returncode, 1, "the red file runs again (and fails) once B is gone")

    def test_a_look_alike_tests_folder_proves_nothing_about_the_gates_own(self):
        os.makedirs(os.path.join(self.repo, "other", "tests"))
        shutil.copy(os.path.join(HERE, "run.py"), os.path.join(self.repo, "other", "tests", "run.py"))
        self.write("other/tests/test_red.py", RED)  # B's new file, under another folder
        _, r = self.red_elsewhere(commit_red=True, b_cmd="python3 other/tests/run.py test_red")
        self.assertEqual(r.returncode, 1, "tests/test_red.py is the gate's own, committed file")
        self.assertNotIn("skipped", r.stdout)

    def test_an_inherited_skip_list_skips_nothing(self):
        self.fm("init")
        self.suite()
        self.fm("check", "add", "python3 tests/run.py")
        self.task("A")
        r = self.fm("check", check=False, env={"FOREMAN_SKIP_TESTS": "test_red"})
        self.assertEqual(r.returncode, 1, "only fm check's own red-first list leaves a file out")

    def test_gate_env_a_second_gate_still_sees_the_skip_list(self):
        """T-4285: the gate loop reused its environment variable for a failure note, so every gate after the first
        ran without FOREMAN_SKIP_TESTS and failed on another task's red-first test."""
        self.fm("init")
        self.suite()
        # the probe passes only when the environment names test_red, whichever of the two gates runs second
        self.write("probe.py", "import os, sys\nsys.exit(0 if os.environ.get('FOREMAN_SKIP_TESTS') == 'test_red' else 1)\n")
        self.fm("check", "add", "python3 tests/run.py")
        self.fm("check", "add", "python3 probe.py")
        b = self.task("B builds red")
        self.red_run(b, "python3 tests/run.py test_red")
        self.fm("checkpoint")
        self.task("A")
        r = self.fm("check", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"skipped 1 test file(s) that are only task {b}'s red-first tests: test_red", r.stdout)

    def test_gate_env_a_gate_after_an_environment_failure_still_runs(self):
        """T-4285: an environment failure in one gate made the next gate's environment a string, so sampo check
        crashed with a traceback instead of running that gate."""
        self.fm("init")
        self.write("src/app.py", "a = 1\n")
        marker = os.path.join(self.tmp, "second-gate")
        self.fm("check", "add", "echo 'ModuleNotFoundError: No module named zz' >&2; exit 1")
        self.fm("check", "add", f"echo x >> {marker}")
        r = self.fm("check", check=False)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertEqual(r.returncode, 1, "the first gate failed")
        self.assertEqual(open(marker).read().count("x") if os.path.exists(marker) else 0, 1,
                         "the second gate ran after the environment failure")


class CheckPython(ForemanTestCase):
    """T-1805: fm check --python VER runs the gates with that interpreter as python3 (oldest: the lowest Foreman
    supports), so a push or release catches a break only that version has; a version not on the machine is refused."""

    def test_the_gates_run_under_the_named_python(self):
        self.fm("init")
        bin_, mark = os.path.join(self.tmp, "bin"), os.path.join(self.tmp, "mark")
        os.makedirs(bin_)
        stub = os.path.join(bin_, "python3.12")
        with open(stub, "w") as f:  # answers fmpy's version probe as a supported 3.12; a gate's run leaves a mark
            f.write(f'#!/bin/sh\ncase "$*" in *version_info*) echo 3 12 9;; *) echo ran >> {mark};; esac\n')
        os.chmod(stub, 0o755)
        self.fm("check", "add", "python3 -c pass")
        env = {"PATH": bin_ + os.pathsep + os.environ["PATH"]}
        p = self.fm("check", "--python", "oldest", "--json", env=env)
        self.assertIn(stub, p.stderr, "it names the interpreter")
        self.assertEqual(json.loads(p.stdout)["failed"], 0, "--json stays one document")
        with open(mark) as f:
            self.assertEqual(f.read().count("ran"), 1, "the gate's python3 was the 3.12 one")
        r = self.fm("check", "--python", "3.99", env=env, check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)  # fm's usage error
        self.assertIn("python3.99", r.stderr)


class CheckCounts(ForemanTestCase):
    """T-8547: a check over more than 200 failing classes stores the count of every cause (the record keeps 200 of them)
    and its tail counts every failing name, not the first 200."""
    write = CheckPaths.write

    def test_T8547_a_check_record_counts_every_cause_and_the_tail_every_name(self):
        from sampo import core as c
        self.fm("init")
        os.makedirs(os.path.join(self.repo, "tests"))
        # Still run 250 distinct classes through the real CLI, including its retry.
        # T-12435 shares interpreter startup only within each synthetic gate.
        for script in ("run.py", "warmpool.py"):
            shutil.copy(os.path.join(HERE, script), os.path.join(self.repo, "tests", script))
        self.write("tests/test_many.py", "import unittest\n\n" + "".join(
            f"class C{i:03d}(unittest.TestCase):\n    def test_x(self):\n        self.fail('no')\n\n\n" for i in range(250)))
        self.fm("check", "add", "python3 tests/run.py")
        r = self.fm("check", check=False, timeout=900, env={"SAMPO_TEST_WARM": "1"})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"failing: [^\n]*\(\+245 more\)")  # the tail counts every name, not the first 200
        data = c.ledger_events(c.find_project(self.repo), ("check_run",))[-1]["data"]
        failed = data["results"][0]
        self.assertEqual((failed.get("failing_n"), len(failed.get("failing") or [])), (250, 200), failed)
        self.assertEqual(data.get("failed_causes_n"), 250, sorted(data))
        self.assertEqual(len(data.get("failed_causes") or []), 200)


class CutOffDeadlineFromRecorded(unittest.TestCase):
    """T-4879: an automatic lane check (sampo check --affected --hold) that is cut off under load is sized from the
    classes' recorded seconds. run.py --estimate counted only classes WITH a record (known), so a hub selection whose
    classes are mostly unrecorded was sized from a handful: 80 of 1017 classes ran in its deadline at load 27 (T-4921).
    A class with no record now counts at the median recorded class's seconds, so the deadline covers the whole module."""

    def test_unrecorded_classes_of_a_selected_module_add_their_estimated_seconds(self):
        import importlib.util
        tmp = tempfile.mkdtemp()
        try:
            with open(os.path.join(tmp, "mod_hub.py"), "w") as f:
                f.write("import unittest\n" + "".join(f"class C{i}(unittest.TestCase):\n    pass\n" for i in range(5)))
            spec = importlib.util.spec_from_file_location("run_for_estimate", os.path.join(HERE, "run.py"))
            run = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(run)
            got = run.estimate(["mod_hub"], {"mod_hub.C0": 100.0}, 8, tests_dir=tmp)
            self.assertEqual(got["known"], 1, got)
            self.assertEqual(got["unknown"], 4, got)
            self.assertEqual(got["seconds"], 500.0, "the four unrecorded classes count at the recorded median (100 s)")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_cut_off_check_gets_the_sized_deadline_and_its_verdict_names_the_partial_run(self):
        # review (intent): the cut-off automatic check's own deadline and the verdict line the user sees, not only the
        # estimate dict. One slot and no load scaling keep the numbers exact: 500 s of estimated work -> 750 s deadline.
        import importlib.util
        from unittest import mock
        tmp = tempfile.mkdtemp()
        try:
            with open(os.path.join(tmp, "mod_hub.py"), "w") as f:
                f.write("import unittest\n" + "".join(f"class C{i}(unittest.TestCase):\n    pass\n" for i in range(5)))
            spec = importlib.util.spec_from_file_location("run_for_estimate2", os.path.join(HERE, "run.py"))
            run = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(run)
            need = run.estimate(["mod_hub"], {"mod_hub.C0": 100.0}, 1, tests_dir=tmp)
            from sampo import cli
            with mock.patch.object(cli.c, "load_scaled", lambda t: t):
                limit = cli.sized_limit(600, need)
            self.assertEqual(limit, 750.0, "the deadline is the estimated 500 s over 1 slot, times SIZED_MARGIN (1.5)")
            # the cut-off run's deadline line and verdict: 1 of the 5 classes ran before the deadline
            verdict = cli._affected_verdict(124, [], True, cli.progress_of({"classes": 5, "classes_not_run": 4}), False)
            self.assertEqual(verdict, "cut off: 1 of 5 ran", verdict)
            self.assertFalse(verdict.startswith("green"), verdict)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class CutOffRetryAfterLoad(unittest.TestCase):
    """T-4879: a held affected check cut off at its deadline runs once more when the load falls below the bar; a check
    that is not cut off, or whose load is still over the bar after the wait, keeps its first result and runs nothing."""

    def _retry(self, result, hold, load_after_wait):
        # the real wait_for_load returns True after its full wait even when the load is still over the bar, so the
        # host reading after the wait decides; the wait itself is stubbed to return at once
        from unittest import mock
        from sampo import cli
        runs = []

        def run():
            runs.append(1)
            return 0, "ok"
        with mock.patch.object(cli.c, "wait_for_load", lambda who, *a, **k: True), \
                mock.patch.object(cli.c, "host_load", lambda: load_after_wait):
            got = cli._retry_after_load(run, result, hold)
        return got, runs

    def test_a_cut_off_held_check_runs_again_once_the_load_falls(self):
        got, runs = self._retry((124, "cut off"), True, (1.0, 8))
        self.assertEqual(got, (0, "ok"))
        self.assertEqual(len(runs), 1, "the cut-off run is retried once")

    def test_a_cut_off_check_keeps_its_result_while_the_load_is_still_over_the_bar(self):
        got, runs = self._retry((124, "cut off"), True, (40.0, 16))
        self.assertEqual(got, (124, "cut off"))
        self.assertEqual(runs, [], "a rerun at the same limit on a still-loaded host would be a second full deadline")

    def test_the_real_wait_that_found_the_load_already_low_does_not_stop_the_retry(self):
        """T-4879 review: wait_for_load returns False when it did not wait (the load had already fallen, or a 5-minute
        average over the bar went ahead at once): the retry reads the host after the wait, never that return value."""
        from unittest import mock
        from sampo import cli
        runs = []

        def run():
            runs.append(1)
            return 0, "ok"
        with mock.patch.object(cli.c, "host_load", lambda: (1.0, 8)), mock.patch.object(cli.c, "load_gate_off", lambda: False):
            self.assertFalse(cli.c.wait_for_load("t"), "the real wait says False: it had nothing to wait for")
            got = cli._retry_after_load(run, (124, "cut off"), True)
        self.assertEqual((got, len(runs)), ((0, "ok"), 1))

    def test_a_retry_only_follows_a_cut_off_held_check(self):
        from unittest import mock
        from sampo import cli
        runs, waits = [], []

        def run():
            runs.append(1)
            return 0, "ok"
        with mock.patch.object(cli.c, "wait_for_load", lambda who, *a, **k: waits.append(who) or True):
            self.assertEqual(cli._retry_after_load(run, (1, "red"), True), (1, "red"))
            self.assertEqual(cli._retry_after_load(run, (124, "cut off"), False), (124, "cut off"))
        self.assertEqual((waits, runs), ([], []), "no wait and no rerun for a red run or an unheld one")


class MovedState(ForemanTestCase):
    """T-15737 (SECURITY): a command that moves where Sampo reads its state (FOREMAN_STATE and the other names) is refused
    before anything runs: at prove's red and green runs, and at a stored verify as task finish runs it (cli.guard_stored)."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def commit(self, msg):
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", msg], check=True)

    def test_moved_state_prove_run_is_refused_before_any_run(self):
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        self.write("test_calc.py", "import calc\nassert calc.add(1, 2) == 3\n")
        self.commit("bug")
        self.fm("task", "new", "Fix add", "--type", "FIX", "--tier", "S", "--ac", "adds :: python3 test_calc.py",
                "--step", "fix", "--focus")
        self.write("calc.py", "def add(a, b):\n    return a + b\n")
        marker = os.path.join(self.tmp, "prove-ran")
        res = self.fm("task", "prove", "T-0001", "--run", f"FOREMAN_STATE={self.tmp}/state touch {marker}", check=False)
        self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
        self.assertIn("moves where Sampo reads its state", res.stdout + res.stderr)
        self.assertFalse(os.path.exists(marker), "the refused red or green run ran anyway")
        for flag in ("--run", "--same"):  # the guard's other refusals too: a force push (no remote here)
            with self.subTest(flag=flag):
                res = self.fm("task", "prove", "T-0001", flag, f"touch {marker}; git push --force origin main", check=False)
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertIn("won't run the stored command", res.stdout + res.stderr)
                self.assertFalse(os.path.exists(marker), "the refused command ran anyway")

    def test_moved_state_in_a_stored_verify_is_refused_at_finish(self):
        from sampo import cli, core as c
        marker = os.path.join(self.tmp, "finish-ran")
        self.fm("task", "new", "Tidy", "--type", "CLEAN", "--tier", "S", "--ac", "tidy :: true", "--step", "tidy", "--focus")
        p = c.find_project(self.repo)
        b = c.load_briefs(p)[0]
        bad = f"FOREMAN_STATE={self.tmp}/state touch {marker}"
        b.add_ac("the state stays", bad)  # stored past the hook, as an intake or a sync brings one in
        c.save_brief(p, b)
        with self.assertRaisesRegex(c.PolicyError, "moves where Sampo reads its state"):
            cli.guard_stored(p, b, bad)
        res = self.fm("task", "finish", b.id, "--audit", "self", "--run", "true", check=False, env={"FOREMAN_SENTINEL": "off"})
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("moves where Sampo reads its state", res.stdout + res.stderr)
        self.assertFalse(os.path.exists(marker), "the stored verify ran at finish")

    def changed_task(self):
        """A task with a change since its start: what bisect, whyred and prove need before they would run anything."""
        self.write("calc.py", "x = 1\n")
        self.commit("start")
        self.fm("task", "new", "Tidy", "--type", "CLEAN", "--tier", "S", "--ac", "tidy :: true", "--step", "tidy", "--focus")
        self.write("calc.py", "x = 2\n")

    def test_every_verb_that_runs_a_typed_command_asks_the_whole_guard(self):
        # T-15737 (SECURITY): the hook sees such a command only as an argument; finding, bisect, whyred and record ran a force push
        self.changed_task()
        marker = os.path.join(self.tmp, "typed-ran")
        bad = f"touch {marker}; git push --force origin main"  # no remote here
        for args in (("task", "finding", "T-0001", "adversary", "confirmed", "it fails", "--run", bad),
                     ("task", "finish", "T-0001", "--audit", "self", "--run", bad),
                     ("task", "evidence", "T-0001", "--step", "1", "--run", bad),
                     ("bisect", "--run", bad, "--good", "HEAD"), ("whyred", bad), ("record", bad)):
            with self.subTest(verb=" ".join(args[:2])[:14]):
                res = self.fm(*args, check=False)
                self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
                self.assertIn("won't run the stored command", res.stdout + res.stderr)
                self.assertFalse(os.path.exists(marker), "the refused command ran anyway")

    def test_prove_judges_the_start_trees_own_copy_of_a_script(self):
        # the red run reads the script as it was at the start, whatever the lane's copy says now
        marker, keep = os.path.join(self.tmp, "start-ran"), os.path.join(self.home, "keep")
        os.makedirs(keep)
        self.write("probe.sh", f"touch {marker}\nrm -rf ~/keep\n")  # ~ is this test's own home
        self.changed_task()
        self.write("probe.sh", "true\n")
        self.write("test_calc.py", "import calc\nassert calc.x == 2\n")
        for args in (("task", "prove", "T-0001", "--run", "bash probe.sh"), ("whyred", "bash probe.sh")):  # whyred: the change taken apart
            with self.subTest(verb=args[0]):
                res = self.fm(*args, check=False)
                self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
                self.assertIn("won't run the stored command", res.stdout + res.stderr)
                self.assertFalse(os.path.exists(marker), "the start tree's script ran")
                self.assertTrue(os.path.isdir(keep))


if __name__ == "__main__":
    unittest.main()
