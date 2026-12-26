#!/usr/bin/env python3
# T-7910: a brief whose verify is `sampo smoke` in a repo with no smoke target can never pass there (T-3731, T-3739 closed
# with 'nothing to check yet'): the plan gate refuses it at brief time and names a command that runs, instead.
import ast
import json
import os
import unittest

from helpers import LIB, ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import core as c

ROOT_AT = {"plan_gaps": 2, "stage": 4, "next_action": 4}  # core's functions and the position of their root argument


def rootless_calls(source, in_core=False):
    """(line, name) of each call in `source` to core's plan_gaps, stage or next_action that names no root, by keyword or
    position. An attribute call on `c` or `core` counts anywhere; a bare name only inside core.py itself."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in ("c", "core"):
            name = f.attr
        elif isinstance(f, ast.Name) and in_core:
            name = f.id
        else:
            continue
        if name in ROOT_AT and not (any(k.arg == "root" for k in node.keywords) or len(node.args) > ROOT_AT[name]):
            found.append((node.lineno, name))
    return found


class RootNamed(unittest.TestCase):  # every caller in the plugin passes a root: a missing one judges no repo's own smoke target
    def test_every_call_to_plan_gaps_stage_or_next_action_in_the_plugin_names_its_root(self):
        found = []
        for dirpath, _, files in os.walk(os.path.join(LIB, "sampo")):
            for name in files:
                if name.endswith(".py"):
                    path = os.path.join(dirpath, name)
                    with open(path, encoding="utf-8") as f:
                        for line, fn in rootless_calls(f.read(), in_core=name == "core.py"):
                            found.append(f"{os.path.relpath(path, LIB)}:{line} {fn}")
        self.assertEqual(found, [])

    def test_the_check_reports_a_planted_rootless_call(self):
        self.assertEqual(rootless_calls("c.plan_gaps(b, 'standard')\n"), [(1, "plan_gaps")])
        self.assertEqual(rootless_calls("core.stage(b, 'standard', None, None)\n"), [(1, "stage")])
        self.assertEqual(rootless_calls("c.next_action(b, root=r)\n"), [])
        self.assertEqual(rootless_calls("c.plan_gaps(b, 'standard', r)\n"), [])
        self.assertEqual(rootless_calls("stage(b)\n"), [], "a bare name is another module's stage() outside core.py")
        self.assertEqual(rootless_calls("stage(b)\n", in_core=True), [(1, "stage")])


class SmokeStep(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def gaps(self, ac, root=True, step="show it"):
        args = ["task", "new", "Show the page", "--type", "FEATURE", "--tier", "S", "--ac", ac, "--step", step]
        tid = json.loads(self.fm(*args, "--json").stdout)["id"]
        b = c.find_brief(self.p, tid)
        return c.plan_gaps(b, c.effective_autonomy(self.p), self.repo if root else None)

    def test_a_smoke_verify_with_no_target_is_refused_at_brief_time(self):
        gaps = self.gaps("the page loads :: sampo smoke")
        self.assertTrue(any("criterion 1" in g and "no smoke target" in g for g in gaps), gaps)
        self.assertTrue(any("fm smoke set web" in g for g in gaps), gaps)  # the fix named, not only the refusal

    def test_fm_smoke_is_judged_the_same_way(self):
        self.assertTrue(any("no smoke target" in g for g in self.gaps("the page loads :: fm smoke")))

    def test_a_smoke_verify_with_a_target_is_no_gap(self):
        self.fm("smoke", "set", "cmd", "true")
        self.assertEqual([g for g in self.gaps("the page loads :: sampo smoke") if "smoke" in g], [])

    def test_a_runnable_verify_is_no_gap(self):
        self.assertEqual([g for g in self.gaps("the page loads :: true") if "smoke" in g], [])

    def test_a_step_that_runs_sampo_smoke_with_no_target_is_refused_too(self):
        # T-7910: the brief carries the smoke step itself, not only its verify
        gaps = self.gaps("the page loads :: true", step="sampo smoke")
        self.assertTrue(any("step 1" in g and "no smoke target" in g for g in gaps), gaps)

    def test_a_step_that_is_prose_is_no_gap(self):
        self.assertEqual([g for g in self.gaps("the page loads :: true", step="open the page") if "smoke" in g], [])

    def test_without_a_root_nothing_is_judged(self):
        # no project to read a target from: the gate says nothing rather than guessing one
        self.assertEqual([g for g in self.gaps("the page loads :: sampo smoke", root=False) if "smoke" in g], [])


if __name__ == "__main__":
    import unittest
    unittest.main()
