"""T-5072 (c4 of T-4313): a guided run that its deadline stops with a green step keeps that step as a commit and says so in
the stop reason. The step is green when the keep check passed on the tree the clock stopped the run on, or on the newest
state a red stop put the run back to (T-4614). --no-commit keeps the green step uncommitted, and the stop says that. A red
step is put back and nothing is committed on its account. The cases drive fm code as a real subprocess with test_code's
scripted fake model; its loopback endpoint makes the run guided. The keep check and the stop's put-back are
test_smith_time_restore's."""
import glob
import os
import re
import subprocess

from helpers import busy_factor
from test_code import PLAN, CodeCase, call, plan

SEED = ("seed with a green suite", (
    ("calc.py", "def add(a, b):\n    return a - b\n"),
    ("test_calc.py", "import unittest\nimport calc\n\n\nclass T(unittest.TestCase):\n    def test_zero(self):\n"
                     "        self.assertEqual(calc.add(1, 0), 1)\n")))
TWO_STEPS = dict(PLAN, steps=["fix calc.add", "tidy the rest"],
                 criteria=[{"text": "calc.add adds", "verify": "python3 -c 'import calc; assert calc.add(2, 3) == 5'"}])
SLEEPS = [call("run", cmd="sleep 1")] * 12  # the clock (--deadline 6) runs out during the second step's sleeps


class DeadlineKeep(CodeCase):
    """A two-step plan: step 1's edit is the step under test; step 2 runs until the deadline stops the run."""
    repo_seed = SEED

    def run_script(self, *script, extra=()):
        # the first step alone takes over 6 s on a box at three times its cores: the clock grows with the load, and the sleeps
        self.deadline = round(6 * busy_factor())
        self.serve("openai", plan(TWO_STEPS), *script, *SLEEPS[:1] * (2 * self.deadline - len(SLEEPS)))
        return self.code("fix add", "--model", "fake", "--json", "--deadline", str(self.deadline), *extra, check=False)

    def head(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True).stdout

    def patches(self):
        return glob.glob(os.path.join(os.path.dirname(os.path.dirname(self.task("T-0001")["path"])), "code",
                                      "T-0001.dropped*.patch"))

    def test_a_green_step_at_the_deadline_is_committed_and_the_stop_says_so(self):
        before = self.head("rev-parse", "HEAD")
        r = self.run_script(call("edit", file="calc.py", old="a - b", new="a + b"), call("done", summary="add fixed"),
                            *SLEEPS)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("out of time", r.stdout + r.stderr)
        after = self.head("rev-parse", "HEAD")
        self.assertNotEqual(after, before, "the green step is a new commit")
        self.assertIn("T-0001", self.head("log", "-1", "--format=%s"))
        self.assertIn("calc.py", self.head("show", "--name-only", "--format=", "HEAD"))
        self.assertIn("a + b", self.head("show", "HEAD:calc.py"))
        self.assertEqual(self.status(), "", "nothing is left loose")
        m = re.search(r"committed as ([0-9a-f]{7,})", r.stderr)
        self.assertIsNotNone(m, r.stderr)  # the stop reason says so, and names the commit
        self.assertTrue(after.startswith(m.group(1)), (m.group(1), after))
        self.assertEqual(self.patches(), [], "no change was dropped: the green state is the tree it stopped on")

    def test_with_no_commit_the_green_step_stays_loose_and_the_stop_says_so(self):
        before = self.head("rev-parse", "HEAD")
        r = self.run_script(call("edit", file="calc.py", old="a - b", new="a + b"), call("done", summary="add fixed"),
                            *SLEEPS, extra=("--no-commit",))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.head("rev-parse", "HEAD"), before)
        self.assertIn("a + b", self.calc())
        self.assertIn("calc.py", self.status())
        self.assertIn("uncommitted (--no-commit)", r.stdout + r.stderr)

    def test_a_red_step_is_put_back_to_the_green_step_and_that_state_is_committed(self):
        before = self.head("rev-parse", "HEAD")
        r = self.run_script(call("edit", file="calc.py", old="a - b", new="a + b"), call("done", summary="add fixed"),
                            call("edit", file="calc.py", old="a + b", new="a * b"), *SLEEPS)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("a + b", self.head("show", "HEAD:calc.py"), "the green state, not the red edit, is committed")
        self.assertNotEqual(self.head("rev-parse", "HEAD"), before)
        self.assertIn("committed as", r.stderr)
        patch = self.patches()
        self.assertEqual(len(patch), 1, r.stdout + r.stderr)
        self.assertIn("+    return a * b", open(patch[0]).read())

    def test_a_red_step_with_no_green_step_before_it_commits_nothing(self):
        before = self.head("rev-parse", "HEAD")
        r = self.run_script(call("edit", file="calc.py", old="a - b", new="a * b"), *SLEEPS)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.head("rev-parse", "HEAD"), before)
        self.assertIn("a - b", self.calc(), "back where the keep check was green")
        self.assertNotIn("committed as", r.stderr)
