"""T-13989. Inspect synthetic checks and recipes as data. Nothing here executes them."""
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401
from sampo import core as c


CHECK = "python3 -m unittest test_probe"


class VerifyCase(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        self.root = fixture.name
        Path(self.root, "test_probe.py").write_text(
            "import unittest\nclass Probe(unittest.TestCase):\n    def test_probe(self): pass\n")

    def gaps(self, cmd):
        b = c.Brief.new("T-0001", "Probe", "FIX", "S")
        b.add_ac("the probe passes", verify=cmd)
        return c.verify_gaps(b, self.root)


class PipeAndRunner(VerifyCase):
    def test_a_pipe_needs_an_effective_pipefail_before_it(self):
        for prefix in ("", "set +o pipefail; ", "set -o pipefail; set +o pipefail; ",
                       "false && set -o pipefail; ", "set args -o pipefail; "):
            with self.subTest(prefix=prefix):
                cmd = prefix + CHECK + " | tail -1"
                self.assertTrue(any("pipefail" in x for x in self.gaps(cmd)))
                self.assertTrue(any("pipefail" in x for x in c.lint_verify(cmd, self.root)))
                self.assertFalse(c.ran_green([cmd], "test_probe.py"))
        for cmd in (CHECK, "set -euo pipefail; " + CHECK + " 2>&1 | tail -1"):
            self.assertEqual(self.gaps(cmd), [])
            self.assertTrue(c.ran_green([cmd], "test_probe.py"))

    def test_make_checks_the_requested_recipe_again_on_each_gate(self):
        path = Path(self.root, "Makefile")
        path.write_text("test: check\ncheck:\n\t@" + CHECK + " | tail -1\n")
        for problems in (self.gaps("make test"), c.lint_verify("make test", self.root)):
            self.assertTrue(any("pipefail" in issue for issue in problems))
        path.write_text("test: check\ncheck:\n\t@" + CHECK + "\nother:\n\tfalse | cat\n")
        self.assertEqual(self.gaps("make test"), [])
        for bad in ("test:\n\t-" + CHECK, ".IGNORE:\ntest:\n\t" + CHECK, "test: ; true"):
            path.write_text(bad + "\n")
            self.assertTrue(self.gaps("make test"))

    def test_just_and_package_scripts_must_wait_for_their_checks(self):
        path = Path(self.root, "justfile")
        path.write_text("check:\n    " + CHECK + " &\n")
        self.assertTrue(self.gaps("just check"))
        path.write_text("check:\n    " + CHECK + "\n")
        self.assertEqual(self.gaps("just check"), [])
        package = Path(self.root, "package.json")
        for cmd in ("npm test", "npm run test", "pnpm test", "yarn test"):
            package.write_text(json.dumps({"scripts": {"test": CHECK, "pretest": CHECK + " | tail"}}))
            self.assertTrue(any("pipefail" in g for g in self.gaps(cmd)))
            package.write_text(json.dumps({"scripts": {"test": CHECK}}))
            self.assertEqual(self.gaps(cmd), [])
        package.write_text(json.dumps({"scripts": {"test": "npm test"}}))
        self.assertTrue(self.gaps("npm test"))

    def test_runners_whose_recipe_cannot_be_read_are_not_proof(self):  # T-13989
        for cmd in ("tox", "tox -e py312", "nox -s tests", "invoke test", "bazel test //pkg:all"):
            with self.subTest(cmd=cmd):
                self.assertEqual(c._verify_status(cmd, self.root), [c._RECIPE_UNKNOWN])
                self.assertTrue(self.gaps(cmd))

    def test_opaque_or_unbounded_recipe_is_not_proof(self):
        path = Path(self.root, "Makefile")
        path.write_text("test:\n\t" + CHECK + "\n" + "#" * 300000)
        self.assertTrue(self.gaps("make test"))
        recipe = Path(self.root, "fixture")
        path.rename(recipe)
        recipe.write_text("test:\n\t" + CHECK + "\n")
        path.symlink_to(recipe)
        with mock.patch.object(c, "open_regular", wraps=c.open_regular) as opened:
            self.assertTrue(self.gaps("make test"))
            self.assertTrue(opened.called)
            self.assertTrue(all(Path(call.args[0]).parent == Path(self.root) for call in opened.call_args_list))

    def test_the_gap_survives_as_inconclusive_evidence(self):
        cmd = CHECK + " | tail -1"
        b = c.Brief.new("T-0001", "Probe", "FIX", "S")
        b.meta["plan_verify"] = [cmd]
        b.meta["verify_gaps"] = c.verify_gaps(b, self.root)
        b.add_evidence(cmd, c.run_result(0, ""), ran=True, world="fixture")
        self.assertEqual(b.evidence(), [])
        self.assertEqual(len(b.inconclusive()), 1)


class Wrappers(VerifyCase):
    def test_quoted_program_and_wrappers_do_not_hide_a_manual_only_check(self):
        with mock.patch.object(c, "_LIVE", re.compile(r"(fixturecloud)\b")):
            for cmd in ("'fixturecloud' status", "nice -n 5 fixturecloud status"):
                with self.subTest(cmd=cmd):
                    self.assertTrue(any("live service" in x for x in self.gaps(cmd)))
                    self.assertTrue(any("live service" in x for x in c.lint_verify(cmd, self.root)))
            self.assertEqual(self.gaps("test -s fixturecloud"), [])

    def test_queries_and_backgrounded_checks_cannot_prove_success(self):
        for cmd in (CHECK + " &", "setsid --fork " + CHECK, "command -v " + CHECK,
                    "command -pv " + CHECK, "sudo --background " + CHECK, "env --help " + CHECK):
            with self.subTest(cmd=cmd):
                self.assertTrue(self.gaps(cmd))
                self.assertFalse(c.ran_green([cmd], "test_probe.py"))
        self.assertEqual(self.gaps("nice -n 10 " + CHECK), [])
        self.assertTrue(c.ran_green(["nice -n 10 " + CHECK], "test_probe.py"))


class AddedSegment(unittest.TestCase):
    def test_a_green_edit_cannot_append_an_executable_segment(self):
        for suffix in ("python3 check.py", "make test", "npm test", "pytest test_probe.py", "'python3' check.py"):
            with self.subTest(suffix=suffix):
                b = c.Brief.new("T-0001", "Probe", "FIX", "S")
                b.meta["base"] = "a" * 40
                old = "test -s result.txt"
                new = old + " && " + suffix
                b.add_ac("result.txt exists", verify=old)
                for cmd, status in ((old, 1), (new, 1), (new, 0)):
                    b.add_evidence(cmd, c.run_result(status, ""), ac=1, ran=True, tree="abcd",
                                   base_red=b.meta["base"] if status else None)
                with self.assertRaises(c.PolicyError):
                    b.edit_ac(1, verify=new)
                self.assertEqual(b.verify_cmds(), [(1, old)])


class SteeringScope(unittest.TestCase):
    def test_steering_scopes_keep_the_same_review_floor_at_plan_and_close(self):
        for path in ("docs/skills/tests/test_rule.py", "docs/tools/SKILL.md", "docs/AGENTS.override.md",
                     ".codex/notes.md", "docs/templates/**/task.md", ".github/instructions"):
            with self.subTest(path=path):
                self.assertTrue(c._AGENT_DRIVING.search(path))
                self.assertFalse(c._scope_is_docs_and_tests([path]))
                self.assertEqual(c.process_tier("M", "FEATURE", [path], "+Instructions.", {})[0], "normal")
        self.assertTrue(c._scope_is_docs_and_tests(["docs/guide/*.md", "tests/test_rule.py"]))
