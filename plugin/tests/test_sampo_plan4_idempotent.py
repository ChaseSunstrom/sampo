"""T-7288: running `sampo plan4` again with the same arguments does not double-log, add a second copy of a step or
criterion, or overwrite a field with the same value (a re-run after a half-finished one must not stack the calls)."""
import json
import unittest

import helpers  # noqa: F401
from helpers import ForemanTestCase
from sampo import core as c

ARGS = ["--verify", "1=python3 -c 'print(1)'", "--section", "Approach=Option A: use what exists. Choice A (80%).",
        "--step", "write the test", "--log", "planned by hand", "--set", "priority=urgent"]


class Idempotent(ForemanTestCase):
    def new_task(self):
        r = self.fm("task", "new", "Plan4 idempotent fixture", "--type", "FIX", "--tier", "S", "--raw", "idempotent",
                    "--ac", "alpha works :: python3 -c 'print(1)'", "--step", "do it", "--json")
        return json.loads(r.stdout)["id"]

    def brief(self, tid):
        return c.find_brief(c.find_project(self.repo), tid)

    def state(self, tid):
        b = self.brief(tid)
        return {
            "steps": [(s.n, s.text) for s in b.steps()],
            "acs": b.verify_cmds(),
            "approach": b.section("Approach").strip(),
            "log": b.section("Log").count("planned by hand"),
            "priority": b.meta.get("priority"),
        }

    def test_second_run_with_the_same_arguments_changes_nothing(self):
        tid = self.new_task()
        first = self.fm("plan4", tid, *ARGS)
        self.assertEqual(first.returncode, 0, first.stderr + first.stdout)
        once = self.state(tid)
        self.assertEqual(once["log"], 1)
        self.assertEqual(len(once["steps"]), 2, once)
        second = self.fm("plan4", tid, *ARGS)
        self.assertEqual(second.returncode, 0, second.stderr + second.stdout)
        self.assertEqual(self.state(tid), once)

    def test_a_partly_done_run_finishes_without_repeating_its_calls(self):
        tid = self.new_task()
        self.fm("plan4", tid, "--step", "write the test", "--log", "planned by hand")
        r = self.fm("plan4", tid, *ARGS)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        got = self.state(tid)
        self.assertEqual(got["log"], 1)
        self.assertEqual([t for _, t in got["steps"]].count("write the test"), 1, got)
        self.assertEqual(got["approach"], "Option A: use what exists. Choice A (80%).")

    def test_a_criterion_or_log_line_that_only_contains_the_text_is_not_skipped(self):
        """Exact text only: 'alpha' is inside 'alpha works', so a new criterion 'alpha' is a new call, not a repeat."""
        tid = self.new_task()
        r = self.fm("plan4", tid, "--ac", "alpha :: python3 -c 'print(5)'", "--log", "planned by hand")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        r = self.fm("plan4", tid, "--ac", "alpha :: python3 -c 'print(5)'", "--log", "planned")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        b = self.brief(tid)
        self.assertEqual(len(b.verify_cmds()), 2, b.verify_cmds())
        lines = [ln for ln in b.section("Log").splitlines() if ln.startswith("- ")]
        self.assertEqual(sum(ln.endswith(" planned") for ln in lines), 1, lines)

    def test_dash_p_names_the_project_from_outside_any(self):
        tid = self.new_task()
        slug = c.find_project(self.repo).slug
        r = self.fm("-p", slug, "plan4", tid, "--log", "via dash p", cwd=self.tmp)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.brief(tid).section("Log").count("via dash p"), 1)


if __name__ == "__main__":
    unittest.main()
