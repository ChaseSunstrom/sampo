"""T-4480. A split Smith run uses the planner's cases before its first local action."""
# map-links: plugin/lib/sampo/smith.py plugin/lib/sampo/louhi.py
import hashlib
import json
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from test_code import CodeCase, CLOSE, FIX, PLAN, call, plan, journal_text
from sampo import louhi, models, smith, smithbench


def proposal(want=5):
    return dict(PLAN, tests={"module": "calc", "function": "add", "cases": [[[2, 3], want], [[0, 2], 2]]},
                steps=["Write test_planned.py", "Fix calc.add in calc.py"],
                criteria=[{"text": "adding two numbers gives the sum", "verify": "python3 test_planned.py"},
                          *PLAN["criteria"]])


class Planned(CodeCase):
    def attempt(self, proposal, *extra):
        big = self.serve("anthropic", plan(proposal), CLOSE, name="big")
        small = self.serve("anthropic", *extra, *FIX, name="small")
        result = self.code("fix add", "--planner", "big", "--model", "small", "--json", check=False)
        return result, big, small

    def test_harness_owns_the_red_step_and_both_checks_run_green(self):
        r, big, small = self.attempt(proposal())
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout[-1800:])
        self.assertIn("test_planned.py", big.said(0))
        self.assertIn("Now do step 2", small.said(0))
        self.assertIn("AssertionError: planned case 1", small.said(0))
        evs = [json.loads(line) for line in r.stdout.splitlines() if line.startswith("{")]
        self.assertEqual([(e["criterion"], e["exit"]) for e in evs if e["event"] == "verify" and e["label"] == "verify"],
                         [(1, 0), (2, 0)])
        self.assertTrue(any(e.get("planned_tests") == 2 and "planning_usd" in e for e in evs))
        self.assertEqual([e["action"] for e in evs if e["event"] == "action"], ["edit", "done"])
        self.assertIn('"phase": "step:1"', journal_text(self, "T-0001"))
        self.assertEqual(self.task()["status"], "done")

    def test_a_passing_test_cannot_supply_the_first_red(self):
        v = proposal(-1)
        v["tests"]["cases"].pop()
        r, _, small = self.attempt(v)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(small.seen, [])
        self.assertIn("planned assertion", r.stdout + r.stderr)

    def test_worker_cannot_rewrite_or_bypass_the_planners_check(self):
        r, _, small = self.attempt(proposal(), call("write", file="test_planned.py", content="pass\n"),
                                   call("run", cmd="echo pass > test_planned.py"))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout[-1400:])
        self.assertIn("refused", small.said(1))
        self.assertIn("refused", small.said(2))
        with open(os.path.join(self.repo, "test_planned.py")) as f:
            self.assertIn("calc.add(2, 3)", f.read())

    def test_a_missing_function_never_becomes_a_false_red(self):
        v = proposal()
        v["tests"]["function"] = "missing"
        r, _, small = self.attempt(v)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(small.seen)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "test_planned.py")))

    def test_no_overwrite_of_a_preexisting_test(self):
        path = os.path.join(self.repo, "test_planned.py")
        with open(path, "w") as f:
            f.write("raise SystemExit(7)\n")
        r, _, small = self.attempt(proposal())
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(small.seen, [])
        with open(path) as f:
            self.assertEqual(f.read(), "raise SystemExit(7)\n")


class Contract(unittest.TestCase):
    def test_no_implicit_paths_shell_or_phantom_implementation_step(self):
        for patch in ({"module": "../calc"}, {"function": "add()"}, {"cases": []}, {"cases": [[[2], 2]] * 50},
                      {"file": "calc.py"}, {"cases": [[["x" * 30000], "x"]]}):
            v = proposal()
            v["tests"].update(patch)
            self.assertTrue(smith.check_plan(v), patch.keys())
        v = proposal()
        v["criteria"][0]["verify"] += " || exit 0"
        self.assertTrue(smith.check_plan(v))
        self.assertTrue(smith.check_plan(dict(proposal(), steps=["fix calc.add"])))

    def test_resume_requires_a_matching_recorded_red_and_exact_test_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = SimpleNamespace(plan=proposal(), root=tmp, planner={"name": "big"}, worker=None, own_plan=False,
                                  read_only=False, escalate=None, waived=set(), baseline="failed", done={"step:1"},
                                  hidden=lambda path: None, guard=lambda *a: None)
            local = {"kind": "openai", "base_url": "http://127.0.0.1"}
            for model in ({**local, "price": [1, 1]}, {"kind": "cli"}, {**local, "base_url": "https://example.org"}):
                self.assertFalse(smith._cascade(run, model))
            source = smith._planned_source(run.plan)
            with open(os.path.join(tmp, "calc.py"), "w") as f:
                f.write("def add(a, b): return a + b")
            path = os.path.join(tmp, smith.PLANNED_FILE)
            with open(path, "w") as f:
                f.write(source)
            with self.assertRaisesRegex(smith.Blocked, "no matching red"):
                smith._planned_begin(run, local)
            run.planned_red = hashlib.sha256(source.encode("ascii")).hexdigest()
            smith._planned_begin(run, local)
            refused = smith.Run.search_apply(run, tmp, [("write", {"file": "test_planned.py", "content": "pass"})], {})
            self.assertIn("implementation module", refused)
            with open(path, "a") as f:
                f.write("# changed")
            with self.assertRaisesRegex(smith.Blocked, "changed"):
                smith._planned_begin(run, local)

    def test_only_the_external_grader_records_the_hidden_result(self):
        script = """import json
for row in [dict(event='step', planned_tests=2), dict(event='verify', criterion=1, exit=0, label='verify'),
            dict(event='closed', text='finished')]:
    print(json.dumps(row))
"""
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(models, "resolve", return_value={"name": "fake"}), \
                mock.patch.object(louhi, "_smith_grade", return_value=False), \
                mock.patch.object(louhi, "_smith_findings", return_value=[]):
            base, events = os.path.join(tmp, "base"), os.path.join(tmp, "events")
            os.makedirs(os.path.join(base, "repo"))
            fake = os.path.join(tmp, "worker.py")
            with open(fake, "w") as f:
                f.write(script)
            with mock.patch.object(smithbench, "FM", fake):
                ans = louhi._smith_arm(base, {"request": "fix", "kind": "bug"}, os.path.join(tmp, "work"),
                                       "small", None, events, "big")
            with open(events) as f:
                rows = [json.loads(s) for s in f]
            self.assertIs(rows[0]["hidden_passed"], False)
            self.assertNotIn("hidden_passed", ans)
