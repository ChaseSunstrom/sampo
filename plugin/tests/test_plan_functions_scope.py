"""T-13191: a plan that names path::name in a repo file its own scope did not list is written, with that file joined to the
plan's named scope and logged one line each. A path that is unsafe (absolute, climbing out of the repo) or not a file in
the repo is still refused, and a refusal writes nothing."""
import json
import os

from helpers import ForemanTestCase


class PlanFunctionsScope(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.a = json.loads(self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        self.write_repo_file("src/login.py", "def login():\n    return 1\n")
        self.write_repo_file("src/other.py", "def run():\n    return 2\n")

    def write_repo_file(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def plan(self, functions, scope=("src/login.py",)):
        entry = {"id": self.a, "interpretation": "the login path drops the session",
                 "approach": "keep the session token until logout",
                 "criteria": ["session survives a reload :: pytest -k reload"],
                 "steps": ["failing test", "fix the expiry"],
                 "scope": list(scope), "functions": list(functions)}
        path = os.path.join(self.tmp, "PLANS.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump([entry], f)
        return self.fm("task", "plan", "--file", path, check=False)

    def test_a_function_in_an_unlisted_repo_file_joins_the_named_scope(self):
        r = self.plan(["src/login.py::login", "src/other.py::run"])
        self.assertEqual(r.returncode, 0, r.stderr)
        shown = self.fm("task", "show", self.a).stdout
        self.assertIn("session survives a reload", shown, "the plan is written, not refused")
        self.assertIn("src/other.py", shown, "the file is logged as joined to the plan's named scope")
        self.assertIn("The functions list named src/other.py. It was added to the plan's scope. "
                      "The task's scope is unchanged.", shown)

    def test_the_joined_file_is_kept_on_the_brief_as_a_function_the_plan_changes(self):
        self.assertEqual(self.plan(["src/other.py::run"]).returncode, 0)
        b = self.fm("task", "show", self.a).stdout
        self.assertIn("src/other.py::run", b)

    def test_a_task_scope_is_not_changed_by_a_joined_file(self):
        self.assertEqual(self.plan(["src/other.py::run"]).returncode, 0)
        self.assertFalse(
            json.loads(self.fm("task", "show", self.a, "--json").stdout).get("scope"),
            "a plan's named scope never becomes the task's scope (the one-way gate)")

    def test_an_absolute_path_is_still_refused_and_nothing_is_written(self):
        r = self.plan(["/etc/passwd::root"])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("functions", r.stderr)
        self.assertNotIn("session survives a reload", self.fm("task", "show", self.a).stdout)

    def test_a_path_that_climbs_out_of_the_repo_is_still_refused(self):
        r = self.plan(["../outside.py::run"])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("functions", r.stderr)
        self.assertNotIn("session survives a reload", self.fm("task", "show", self.a).stdout)

    def test_a_control_character_in_an_entry_is_refused_and_nothing_is_written(self):
        # T-13191 review: a line break in a functions entry would write a front matter line of its own
        for bad in ("src/login.py::login\nstatus: done", "src/login.py::lo\x1b[2Kgin", "src/login.py::login x"):
            r = self.plan([bad])
            self.assertNotEqual(r.returncode, 0, repr(bad))
            self.assertIn("control character", r.stderr)
            b = self.fm("task", "show", self.a).stdout
            self.assertNotIn("session survives a reload", b)
            self.assertNotIn("status: done", b)

    def test_a_file_that_is_not_in_the_repo_is_still_refused(self):
        r = self.plan(["src/missing.py::run"])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("src/missing.py", r.stderr)
        self.assertNotIn("session survives a reload", self.fm("task", "show", self.a).stdout)


if __name__ == "__main__":
    import unittest
    unittest.main()
