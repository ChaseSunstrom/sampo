"""Gate and CLI friction (T-0274): a flaky test is recorded, never hidden (T-0272); an fm typo names the nearest real
command or flag (T-0273)."""
import os
import unittest

from helpers import ForemanTestCase


class FailureCauses(unittest.TestCase):
    def test_first_naming_line_is_indexed_once_for_every_name(self):
        from sampo import core

        class Lines(list):
            scans = 0

            def __iter__(self):
                self.scans += 1
                return super().__iter__()

        class Output(str):
            def splitlines(self):
                self.parts = Lines(super().splitlines())
                return self.parts

        output = Output("".join(f"FAIL: t (mod.C.test_{i})\nAssertionError: item {i}\n====\n" for i in range(512)))
        self.assertEqual(core.failure_causes(output),
                         sorted((f"mod.C.test_{i}", f"assertion: AssertionError: item {i}") for i in range(512)))
        self.assertEqual(output.parts.scans, 1)

    def test_excerpt_parity_for_names_before_headers_and_mixed_runners(self):
        from sampo import core
        output = ("étest.C.m trailing\ntest.C.mπ suffix\n====\n"
                  "earlier mention (test.C.m)\nValueError: first\n====\n"
                  "ERROR: t (test.C.many)\nTypeError: many\n====\n"
                  "FAIL: t (test.C.m)\nAssertionError: later\n====\n"
                  "FAIL: t (mod.C.m[one two])\nAssertionError: spaced\n====\n"
                  "FAILED foo/bar.py::Case::method[+x] - bad\n====\n"
                  "--- FAIL: TestThing/β (0.00s)\n====\ntest lib::thing ... FAILED\n====\n")
        expected = [(n, core._class_cause(core.failure_excerpt(output, n, 2000))) for n in core.failed_classes(output)]
        self.assertEqual(len(expected), 6)
        self.assertEqual(core.failure_causes(output), expected)
        self.assertIn(("test.C.m", "failed: ValueError: first"), expected)

    def test_an_unexplained_failed_class_never_borrows_a_neighbors_assertion(self):
        from sampo import core
        out = ("  failed class: m.D.t\n  failed class: m.C.t\n"
               "FAIL: t (m.C.t)\nAssertionError: other\nRan 2 tests\n")
        self.assertEqual(core.failure_excerpt(out, "m.D.t"), "")
        self.assertEqual(core.failure_excerpt(out, "m.C.t"), "FAIL: t (m.C.t)\nAssertionError: other")
        self.assertEqual(core.failure_causes(out), [
            ("m.D.t", "failed"), ("m.C.t", "assertion: AssertionError: other")])
        self.assertEqual(core.failure_excerpt("failed class: m.D.t\nFAIL: t (m.C.t)\n", "m.D.t"), "")

    def test_adjacent_failures_need_no_separator_and_do_not_absorb_the_summary(self):
        from sampo import core
        for following in ("ERROR: b (m.C.b)", "FAIL: b (m.C.b)", "--- FAIL: TestB (0.01s)",
                          "FAILED b.py::test_b", "test b ... FAILED", "  failed class: m.C.b"):
            with self.subTest(following=following):
                first = "FAIL: a (m.C.a)\nAssertionError: own"
                out = f"{first}\n{following}\nTypeError: other\n"
                self.assertEqual(core.failure_excerpt(out, "m.C.a"), first)
                self.assertEqual(core.failure_causes(out, names=["m.C.a"]), [
                    ("m.C.a", "assertion: AssertionError: own")])

    def test_split_method_excerpt_reaches_only_its_own_failure(self):
        from sampo import core
        name = "test_module.C.test_merge"
        section = f"FAIL: test_merge ({name})\nAssertionError: own"
        out = f"==== {name}\nF\n=======\n{section}\nERROR: other (m.C.other)\nTypeError: neighbor"
        self.assertEqual(core.failure_excerpt(out, name), section)
        self.assertEqual(core.failure_excerpt(out, name, most=3), "own")
        for barrier in ("==== test_other.C.test_merge", "Ran 1 test", "  failed class: other", "ERROR: t (m.C.t)"):
            blocked = f"==== {name}\n=======\n{barrier}\n{section}"
            self.assertNotIn("own", core.failure_excerpt(blocked, name))
        killed = f"==== {name}\nrun.py: still running after 30s: killed"
        self.assertEqual(core.failure_excerpt(killed, name), killed)

    def test_split_method_flake_reports_elapsed_limit_without_printing_the_command(self):
        import json
        import tempfile
        from pathlib import Path
        from sampo import core
        name = "test_land_merged.Merged.test_merge"
        cmd = "lane merge " + "x" * 900
        out = (f"==== {name}\nE\n=======\nERROR: test_merge ({name})\n-------\nTraceback:\n"
               f"subprocess.TimeoutExpired: Command '{cmd}' timed out after 40.28 seconds\n"
               "-------\nRan 1 test\nFAILED (errors=1)\n")
        with tempfile.TemporaryDirectory() as root:
            p = core.Project("fixture", root, root)
            notes = core.note_flakes(p, [("run.py", 1, out), ("run.py", 0, "ok")], "tree")
            why = json.loads(Path(root, "flakes.json").read_text())["flaky"][name]["why"]
        self.assertIn("timed out after 40.28 seconds", why)
        self.assertIn("TimeoutExpired", notes[-1])
        self.assertIn("40.28 seconds", notes[-1])
        self.assertNotIn("lane merge", notes[-1])

    def test_exact_block_before_first_ancestor_and_reported_order(self):
        from sampo import core
        output = ("==== mod\nERROR: t\nTypeError: broad\n"
                  "==== mod.C\nFAIL: t\nAssertionError: class\n"
                  "==== mod.C\nERROR: t\nTypeError: second\n"
                  "  failed class: mod.C.t\n  failed class: mod.C\n  failed class: absent\n  failed class: mod.C\n")
        self.assertEqual(core.failure_causes(output), [
            ("mod.C.t", "error: TypeError: broad"), ("mod.C", "assertion: AssertionError: class"),
            ("absent", "failed"), ("mod.C", "assertion: AssertionError: class")])
        self.assertEqual(core.failure_causes(None), [])


class Flakes(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.flag = os.path.join(self.tmp, "flag")  # outside the repo: the tree doesn't change between runs
        self.fm("check", "add", f"test -f {self.flag} || {{ echo 'FAIL: test_login (auth.tests.Login.test_login)'; "
                                f"echo 'FAILED api/test_api.py::test_list - AssertionError'; exit 1; }}")

    def test_a_fail_then_pass_on_the_same_tree_is_flaky(self):
        first = self.fm("check", check=False)
        self.assertNotEqual(first.returncode, 0)
        open(self.flag, "w").close()
        second = self.fm("check")
        self.assertIn("flaky", second.stdout)
        self.assertIn("auth.tests.Login.test_login", second.stdout)
        self.assertIn("api/test_api.py::test_list", second.stdout)
        os.remove(self.flag)
        third = self.fm("check", "--fresh", check=False)  # a cached pass on this tree would skip the run
        self.assertNotEqual(third.returncode, 0)  # a known flake still fails the gate
        self.assertIn("known flaky", third.stdout)

    def test_a_pass_on_the_in_run_rerun_records_the_names(self):
        self.fm("check", "rm", "1")
        marker = os.path.join(self.tmp, "ran-once")  # fails the first time it runs, passes the rerun
        self.fm("check", "add", f"test -f {marker} || {{ touch {marker}; echo 'FAIL: test_x (pkg.T.test_x)'; exit 1; }}")
        out = self.fm("check").stdout
        self.assertIn("flaky: pkg.T.test_x", out)
        import json  # T-1789: the record keeps how it failed, so a race can be found after the rerun passed
        from sampo import core as c
        with open(os.path.join(c.find_project(self.repo).dir, "flakes.json")) as f:
            flaky = json.load(f)["flaky"]
        self.assertIn("FAIL: test_x (pkg.T.test_x)", flaky["pkg.T.test_x"]["why"])

    def test_the_flaky_note_shows_the_assertion_not_unittests_closing_rule(self):
        # T-1898: the note printed the excerpt's last line, the ----- rule that closes a unittest failure
        self.fm("check", "rm", "1")
        marker = os.path.join(self.tmp, "ran-once")
        fail = (r"printf 'FAIL: test_x (pkg.T.test_x)\n----------\nTraceback:\nAssertionError: 1 != 2\n"
                r" : got poster\n\n----------\nRan 1 test\n'")
        self.fm("check", "add", f"test -f {marker} || {{ touch {marker}; {fail}; exit 1; }}")
        self.assertIn("  pkg.T.test_x: AssertionError: 1 != 2\n", self.fm("check").stdout)

    def test_a_failure_excerpt_ends_at_the_assertion_not_the_closing_rule(self):
        from sampo import core
        out = "FAIL: test_x (pkg.T.test_x)\n----------\nTraceback:\nAssertionError: 1 != 2\n\n----------\nRan 1 test\n"
        self.assertTrue(core.failure_excerpt(out, "test_x").endswith("AssertionError: 1 != 2"))

    def test_a_name_is_not_matched_inside_a_longer_name(self):
        # review: test_calc.C1 printed the cause of test_calc.C10, which sits first in a names-only run's output
        from sampo import core
        out = ("FAIL: test_calc.C10 (test_calc.C10)\nAssertionError: ten\n\n"
               "FAIL: test_calc.C1 (test_calc.C1)\nAssertionError: one\n\nRan 2 tests\n")
        excerpt = core.failure_excerpt(out, "test_calc.C1")
        self.assertTrue(excerpt.endswith("AssertionError: one"), excerpt)
        self.assertNotIn("ten", excerpt)

    def test_a_block_stops_at_a_four_rule_class_header(self):
        # T-11560: the block ended only at a five-rule line, so a '==== class' header carried on into the next class's block
        from sampo import core
        out = ("FAIL: test_a (m.A.test_a)\nAssertionError: a\n==== class B\nFAIL: test_b (m.B.test_b)\n"
               "AssertionError: b\n\nRan 2 tests\n")
        excerpt = core.failure_excerpt(out, "test_a")
        self.assertTrue(excerpt.endswith("AssertionError: a"), excerpt)
        self.assertNotIn("test_b", excerpt)

    def test_log_lines_are_not_test_names(self):
        from sampo import core as c
        self.assertEqual(c.failing_tests("ERROR: timeout (30)\nERROR: failed (retrying)\n"), [])
        self.assertEqual(c.failing_tests("FAIL: test_a (m.C.test_a) (i=1)\n--- FAIL: TestX (0.01s)\n"),
                         ["TestX", "m.C.test_a"])

    def test_a_fix_in_between_is_not_a_flake(self):
        self.fm("check", check=False)
        with open(os.path.join(self.repo, "fix.py"), "w") as f:
            f.write("x = 1\n")  # the tree changed: the pass is the fix, not luck
        open(self.flag, "w").close()
        self.assertNotIn("flaky", self.fm("check").stdout)


class Typos(ForemanTestCase):
    def test_a_parse_outside_main_still_gives_a_usage_error(self):  # found by fm task prove --hunks
        import contextlib
        import io
        from sampo import cli
        with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit):
            cli.build_parser().parse_args(["tsk"])
        self.assertIn("did you mean task", err.getvalue())

    def test_nested_parse_reports_its_own_typo_and_preserves_the_callers_words(self):
        import contextlib
        import io
        from unittest import mock
        from sampo import cli
        caller = ["queue", "--status"]
        with mock.patch.object(cli, "_ARGV", caller), mock.patch.object(cli, "_LEFTOVER", ["--status"]):
            with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit):
                cli.build_parser().parse_args(["tsk"])
            self.assertIn("did you mean task", err.getvalue())
            self.assertNotIn("blocked list", err.getvalue())
            self.assertIs(cli._ARGV, caller)
            self.assertEqual(cli._LEFTOVER, ["--status"])

    def test_nearest_subcommand_and_flag(self):
        self.fm("init")
        for argv, want in ((["tsk", "show", "T-0001"], "task"), (["task", "evidense", "T-1"], "evidence"),
                           (["check", "--evidance", "T-1"], "--evidence"), (["capture", "x", "--tyep", "FIX"], "--type"),
                           (["exam", "list"], "runs")):  # T-2735: "list" is nowhere near "runs" by spelling
            p = self.fm(*argv, check=False)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(f"did you mean {want}", p.stderr, argv)

    def test_a_mistyped_flag_is_matched_against_the_typed_commands_own_flags_only(self):
        # T-2475: fm night --print-timer suggested --print, which fm night doesn't take
        self.fm("init")
        p = self.fm("night", "--print-timer", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("did you mean --print?", p.stderr)
        p = self.fm("night", "--instal", check=False)
        self.assertIn("did you mean --install", p.stderr)  # its own flag still comes back

    def test_a_folded_verb_names_its_new_home_and_runs_nothing(self):
        # T-2461: six verbs folded into the verbs that hold their job; the old name is a hint, never an alias (an
        # alias would carry user-only words past the guard's per-verb table, e.g. prove's --yes-run)
        self.fm("init")
        for old, home in (("proof", "prove --rollup"), ("calibration", "outcomes --judgment"),
                          ("incident", "capture --incident"), ("sweep", "projects --sweep"),
                          ("instruments", "which --instruments"), ("suspects", "whyred --suspects")):
            p = self.fm(old, "x", check=False)
            self.assertEqual(p.returncode, 2, old)
            self.assertIn(f"did you mean {home}?", p.stderr, old)

    def test_version_prints_the_plugin_version(self):
        # T-3612: --version and version were the top unknown_word guesses (21 in events.jsonl)
        import json
        from sampo import core as c
        with open(os.path.join(c.PLUGIN_ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            want = json.load(f)["version"]
        for argv in (["--version"], ["version"]):
            p = self.fm(*argv, check=False)
            self.assertEqual(p.returncode, 0, (argv, p.stderr))
            self.assertIn(want, p.stdout, argv)

    def test_version_names_an_unreadable_plugin_json(self):
        # T-3616: a missing, malformed or non-object plugin.json ended --version in a raw OSError or ValueError trace
        import contextlib
        import io
        import sys
        import tempfile
        from unittest import mock
        from sampo import cli
        for body in (None, "{not json", "[]"):
            with tempfile.TemporaryDirectory() as root:
                if body is not None:
                    os.makedirs(os.path.join(root, ".claude-plugin"))
                    with open(os.path.join(root, ".claude-plugin", "plugin.json"), "w", encoding="utf-8") as f:
                        f.write(body)
                for argv in (["--version"], ["version"]):
                    out, err = io.StringIO(), io.StringIO()
                    with mock.patch.object(cli.c, "PLUGIN_ROOT", root), mock.patch.object(sys, "argv", ["/x/sampo"]), \
                            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                        try:
                            rc = cli.main(argv)
                        except SystemExit as e:  # --version exits as argparse's version action did
                            rc = e.code
                    self.assertEqual((rc or 0, out.getvalue()), (0, "sampo ?\n"), (body, argv))
                    self.assertIn("plugin.json", err.getvalue(), (body, argv))

    def test_version_builds_no_parser(self):
        # T-3677: --version built all ~230 subparsers (~34 ms) to print one line
        import contextlib
        import io
        import json
        import sys
        from unittest import mock
        from sampo import cli
        with open(os.path.join(cli.c.PLUGIN_ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            want = json.load(f)["version"]
        for argv in (["--version"], ["version"]):
            out, err = io.StringIO(), io.StringIO()
            with mock.patch.object(cli, "_PARSER", None), mock.patch.dict(cli._PARTS, clear=True), \
                    mock.patch.object(cli, "_build_parser", side_effect=AssertionError("built a parser")), \
                    mock.patch.object(sys, "argv", ["/x/sampo"]), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    rc = cli.main(argv)
                except SystemExit as e:  # --version exits as argparse's version action did
                    rc = e.code
            self.assertEqual((rc or 0, out.getvalue()), (0, f"sampo {want}\n"), argv)

    def test_the_sampo_launcher_answers_version_without_importing_cli(self):
        # T-3692: importing sampo.cli cost ~40 ms of CPU in a fresh process to print one line
        import json
        import subprocess
        import sys
        import tempfile
        from helpers import PLUGIN
        with open(os.path.join(PLUGIN, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            want = json.load(f)["version"]
        probe = ("import runpy, sys\nsys.argv = sys.argv[1:]\ntry:\n    runpy.run_path(sys.argv[0], run_name='__main__')\n"
                 "finally:\n    print('cli' if 'sampo.cli' in sys.modules else 'no cli')\n")
        env = {k: v for k, v in os.environ.items() if k not in ("SAMPO_LANE_CHILD", "FOREMAN_LANE_CHILD")}  # T-14089
        with tempfile.TemporaryDirectory() as tmp:
            run = lambda *argv: subprocess.run([sys.executable, "-c", probe, *argv], capture_output=True, text=True,  # noqa: E731
                                               cwd=tmp, env=env, timeout=60)
            p = run(os.path.join(PLUGIN, "bin", "sampo"), "--version")
            self.assertEqual((p.returncode, p.stdout), (0, f"sampo {want}\nno cli\n"), p.stderr)
            link = os.path.join(tmp, "fm")  # another name: cli answers, saying the name back
            os.symlink(os.path.join(PLUGIN, "bin", "sampo"), link)
            p = run(link, "--version")
            self.assertEqual((p.returncode, p.stdout), (0, f"fm {want}\ncli\n"), p.stderr)

    def test_guessed_verbs_name_the_real_one_and_run_nothing(self):
        # T-3612: the other top unknown_word guesses in events.jsonl; each named the wrong verb by spelling
        self.fm("init")
        for argv, home in ((["models", "list"], "code models"),  # T-3742: bare `models` is a verb now
                           (["where"], "wiring"), (["task", "scope", "T-1"], "task set ID scope+=a,b"),
                           (["scope"], "task set ID scope+=a,b"), (["lane", "awaiting"], "next"),
                           (["affected"], "check --affected"), (["task", "approve", "T-1"], "task set ID approved=true"),
                           (["task", "focus", "T-1"], "focus ID")):  # T-4933: a friction digest's unknown-verb miss
            p = self.fm(*argv, check=False)
            self.assertEqual(p.returncode, 2, argv)
            self.assertIn(f"did you mean {home}", p.stderr, argv)

    def test_common_guesses_run_the_real_command(self):
        # T-1180: builders and small models guess `fm task list`; the guess runs what it meant, with one quiet note
        self.fm("init")
        self.fm("task", "new", "Alpha", "--type", "FIX", "--tier", "S", "--step", "s", "--ac", "x :: true")
        for argv, ran in ((["task", "list"], "fm queue"), (["task", "ls"], "fm queue"), (["tasks"], "fm queue"),
                          (["ls"], "fm queue"), (["task", "get", "T-0001"], "fm task show"),
                          (["task", "view", "T-0001"], "fm task show"), (["lane", "ls"], "fm lane list"),
                          (["inbox", "list"], "fm inbox")):
            r = self.fm(*argv, check=False)
            self.assertEqual(r.returncode, 0, (argv, r.stderr))
            self.assertIn(f"(ran `{ran}", r.stderr, argv)
        self.assertIn("Alpha", self.fm("task", "view", "T-0001").stdout)
        self.assertNotEqual(self.fm("task", "nonsense", check=False).returncode, 0)

    def test_lane_show_status_alias(self):  # T-10056: 27 verbs' refusals, most `lane`; show and status run as lane list
        # T-10056 review: already true on the base (ALIASES, T-14360), so this is a regression guard, not a red-first proof;
        # no code change backs AC2.
        self.fm("init")
        for argv in (["lane", "show", "T-0001"], ["lane", "status"]):
            r = self.fm(*argv, check=False)
            self.assertEqual(r.returncode, 0, (argv, r.stderr))
            self.assertIn("(ran `fm lane list`", r.stderr, argv)  # one quiet note says what ran
            self.assertNotIn("invalid choice", r.stderr, argv)
            self.assertNotIn("usage:", r.stderr, argv)

    def test_an_unknown_command_skips_the_list_of_every_command(self):
        # T-1170: argparse's "choose from" named all ~170 commands (2 KB of output for one typo)
        p = self.fm("tsk", check=False)
        self.assertIn("did you mean task", p.stderr)
        self.assertIn("fm help", p.stderr)
        self.assertNotIn("choose from", p.stderr)
        self.assertLess(len(p.stderr), 400)
        self.assertIn("choose from", self.fm("loop", "bogus", check=False).stderr, "a short list still helps")

    def test_a_verb_sessions_reach_for_names_the_verb_that_holds_its_job(self):  # T-4199 (friction digest 2026-11-11)
        self.fm("init")
        for argv, want in ((["lane", "status"], "lane list"), (["lease", "status"], "lease list"),
                           (["lease", "ls"], "lease list")):
            p = self.fm(*argv)
            self.assertIn(f"ran `fm {want}`", p.stderr)
        for argv, want in ((["step", "T-1"], "task step"),
                           (["search", "foo"], "find"),
                           (["task", "new", "X", "--type", "FIX", "--tier", "S", "--priority", "high"], "capture --urgent"),
                           (["task", "new", "X", "--priority", "FIX"], "capture --urgent")):
            p = self.fm(*argv, check=False)
            self.assertNotEqual(p.returncode, 0, argv)
            self.assertIn(f"did you mean {want}", p.stderr, argv)
            self.assertNotIn("did you mean stats", p.stderr, argv)
            self.assertNotIn("did you mean taste", p.stderr, argv)

    def test_an_unknown_word_is_a_flag_argparse_could_not_place(self):  # T-4402 (friction digest 2026-11-11)
        self.fm("init")

        def words_logged():
            path = os.path.join(self.home, "state", "events.jsonl")
            if not os.path.exists(path):
                return []
            with open(path, encoding="utf-8") as f:
                return [__import__("json").loads(x)["word"] for x in f if '"unknown_word"' in x]

        self.fm("task", "step", "1", "--x is a word", check=False)
        self.assertNotIn("--x is a word", words_logged(), "prose is no unknown word")
        self.fm("task", "ac", "T-1", "add", "x", "--verify", "--not a flag", "--bogus", check=False)
        logged = words_logged()
        self.assertIn("--bogus", logged, "a real unknown flag is still counted")
        self.assertNotIn("--not a flag", logged, "an option's free-text value is not a flag")
        self.assertFalse([w for w in logged if w.startswith("--not")], logged)
