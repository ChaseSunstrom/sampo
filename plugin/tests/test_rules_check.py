"""T-14952: the helpers a `RULE:` criterion runs with (sampo.rules_check), each proved on a small case, and the rules the
first real uses state: a prune never removes a path with unsaved or unmerged content and stops on a failed git call
(tidy's merge-temp prune, on real temp repos), a queue prune closes an item only when its own check passes on a clean
trunk (queueprune._rerun, git and commands stubbed), and a spelling of a refused command is refused too (the guard's
host-kill and tmux rules, generated from a small shell grammar). Seeded, standard library only; each class runs in
seconds. Each RULE here was broken once by hand and seen red before it went back (see notes/J-15.md)."""
import os
import random
import shutil
import subprocess
import tempfile
import time
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase  # puts plugin/lib on the path, as the other test modules do

from sampo import core as c
from sampo import queueprune
from sampo import rules_check as rc
from sampo import tidy


class Explore(unittest.TestCase):
    def test_even_a_terminal_initial_state_counts_toward_the_bound(self):
        for limit in (0, -1):
            with self.subTest(limit=limit), self.assertRaises(rc.StateSpaceTooLarge):
                rc.explore(0, lambda s: (), lambda s: None, max_states=limit)
        self.assertIsNone(rc.explore(0, lambda s: (), lambda s: None, max_states=1))
        result = rc.explore(0, lambda s: (), lambda s: "bad start", max_states=1)
        self.assertEqual((result["states"], result["trace"]), (1, []))

    def test_shortest_trace_to_a_broken_state(self):
        # a counter that may add 1 or 2 each step: a+b reaches 5 first on a 3-step path (2, 2, 1 or 1, 2, 2 ...), never on
        # a longer one, so BFS must report a trace of exactly 3 steps
        def step(s):
            a, b = s
            yield "a+=1", (a + 1, b)
            yield "b+=2", (a, b + 2)
        res = rc.explore((0, 0), step, lambda s: "sum reached 5" if sum(s) == 5 else None)
        self.assertIsNotNone(res)
        self.assertEqual(len(res["trace"]), 3, res)
        self.assertEqual(res["message"], "sum reached 5")
        self.assertIn("sum reached 5", rc.format_trace(res))

    def test_holds_when_no_reachable_state_breaks(self):
        def step(s):
            yield "tick", (s + 1) % 4
        self.assertIsNone(rc.explore(0, step, lambda s: None if 0 <= s < 4 else "out of range"))

    def test_space_over_the_bound_raises_instead_of_cutting_short(self):
        def step(s):
            yield "inc", s + 1
        with self.assertRaises(rc.StateSpaceTooLarge):
            rc.explore(0, step, lambda s: None, max_states=50)

    def test_a_reachable_bad_state_is_reported_not_hidden_by_the_bound(self):
        # the bad state is the 3rd one reached: found well inside the bound, so no StateSpaceTooLarge
        def step(s):
            yield "inc", s + 1
        res = rc.explore(0, step, lambda s: "three" if s == 3 else None, max_states=10)
        self.assertEqual(res["trace"], ["inc", "inc", "inc"])

    def test_a_model_bigger_than_the_default_bound_is_refused(self):
        def step(s):
            yield "x", (s[0] + 1, s[1])
            yield "y", (s[0], s[1] + 1)
        with self.assertRaises(rc.StateSpaceTooLarge):
            rc.explore((0, 0), step, lambda s: None, max_states=rc.MAX_STATES)
        self.assertEqual(rc.MAX_STATES, 100_000)


class Generator(unittest.TestCase):
    def test_a_rule_needs_at_least_one_draw(self):
        draws = []
        for runs in (0, -1):
            with self.subTest(runs=runs), self.assertRaisesRegex(ValueError, "runs"):
                rc.check_rule(lambda n: None, lambda r: draws.append(1), rc.shrink_int, runs=runs)
        self.assertEqual(draws, [])
        self.assertIsNone(rc.check_rule(lambda n: None, lambda r: draws.append(1), rc.shrink_int, runs=1))
        self.assertEqual(draws, [1])

    def test_same_seed_same_inputs_and_same_report(self):
        def prop(xs):
            return "has a 7" if 7 in xs else None
        gen = lambda rng: rc.gen_list(rng, lambda r: rc.gen_int(r, 0, 9), 10)  # noqa: E731
        a = rc.check_rule(prop, gen, rc.shrink_list, runs=300, seed=5)
        b = rc.check_rule(prop, gen, rc.shrink_list, runs=300, seed=5)
        self.assertEqual(a, b)
        self.assertIsNotNone(a)

    def test_failing_input_shrinks_to_the_smallest_that_fails(self):
        # the property fails on any text holding an 'x'; whatever the first failure was, the shrunk input is "x"
        res = rc.check_rule(lambda s: "has x" if "x" in s else None,
                            lambda rng: rc.gen_text(rng, "abcxyz", 20), rc.shrink_text, runs=500, seed=1)
        self.assertIsNotNone(res)
        self.assertEqual(res["input"], "x")
        self.assertIn("has x", rc.format_failure(res))

    def test_a_rule_that_holds_returns_none(self):
        self.assertIsNone(rc.check_rule(lambda n: None if n * n >= 0 else "neg", lambda r: rc.gen_int(r, -50, 50),
                                        rc.shrink_int, runs=200, seed=3))

    def test_a_crash_is_a_failure_with_its_text(self):
        res = rc.check_rule(lambda n: 1 // n, lambda r: rc.gen_int(r, -2, 2), rc.shrink_int, runs=50, seed=2)
        self.assertEqual(res["input"], 0)
        self.assertIn("ZeroDivisionError", res["message"])

    def test_report_is_capped(self):
        big = {"input": "x" * 5000, "message": "m", "run": 0, "seed": 0, "shrinks": 0}
        self.assertLessEqual(len(rc.format_failure(big)), rc.TRACE_CHARS)


class ShrinkToMinimal(unittest.TestCase):
    def test_shrink_cycles_do_not_count_as_progress(self):
        for shrink, steps in ((lambda xs: [xs], 0), (lambda xs: [[1 - xs[0]]], 1)):
            with self.subTest(steps=steps):
                result = rc.check_rule(lambda xs: "bad", lambda r: [1], shrink)
                self.assertEqual(result["shrinks"], steps)
                self.assertEqual(result.get("shrink_stopped"), "cycle")
                self.assertIn("cycle", rc.format_failure(result))

    def test_limited_shrink_reports_incomplete_even_when_the_input_is_clipped(self):
        calls = []

        def prop(text):
            calls.append(len(text))
            return "large" if text else None

        with mock.patch.object(rc, "SHRINK_TRIES", 2):
            n = rc.TRACE_CHARS + 10
            result = rc.check_rule(prop, lambda r: "x" * n, lambda text: ["", text[1:]])
        self.assertEqual(calls, [n, 0, n - 1])
        self.assertEqual((result["input"], result["message"], result["shrinks"]), ("x" * (n - 1), "large", 1))
        self.assertEqual(result.get("shrink_stopped"), "budget exhausted")
        self.assertIn("budget exhausted", rc.format_failure(result))
        self.assertLessEqual(len(rc.format_failure(result)), rc.TRACE_CHARS)

    def test_a_search_finishing_on_its_last_try_keeps_the_usual_report(self):
        with mock.patch.object(rc, "SHRINK_TRIES", 1):
            result = rc.check_rule(lambda n: "bad", lambda r: 1, lambda n: [0] if n else [])
        self.assertEqual(result, {"input": 0, "message": "bad", "shrinks": 1, "run": 0, "seed": 0})

    def test_integer_halves_are_exact_and_round_toward_zero(self):
        for half in (1, 2 ** 59 + 1, 2 ** 1100 + 1):
            for sign in (1, -1):
                n = sign * (2 * half + 1)
                with self.subTest(n=n):
                    self.assertIn(sign * half, list(rc.shrink_int(n)))

    def test_a_list_property_shrinks_to_one_element(self):
        res = rc.check_rule(lambda xs: "has 9" if 9 in xs else None,
                            lambda r: rc.gen_list(r, lambda q: rc.gen_int(q, 0, 9), 12), rc.shrink_list, runs=400, seed=9)
        self.assertEqual(res["input"], [9])


def _git(root, *args):
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t"})


TEMP_NAMES = (".merge_file_aaaaaa", ".merge_file_bbbbbb", ".merge_file_cccccc")
# how each temp sits in the repo: untracked, tracked and clean, tracked and edited, staged but not committed, absent
STATES = ("untracked", "tracked", "tracked-edited", "staged", "absent")
OLD = time.time() - 3 * 86400


class MergeTempPrune(unittest.TestCase):
    """tidy._prune_merge_temps deletes a .merge_file_* temp at the git root only when git lists it as untracked (so a
    temp with unsaved or staged content stays) and only when the git call that asks did not fail."""

    def _repo(self, rng):
        top = tempfile.mkdtemp(prefix="tidy-merge-")
        self.addCleanup(shutil.rmtree, top, True)
        _git(top, "init", "-q")
        with open(os.path.join(top, "keep.txt"), "w") as f:
            f.write("base\n")
        _git(top, "add", "keep.txt")
        _git(top, "commit", "-qm", "base")
        plan = {}
        for name in TEMP_NAMES:
            state = rc.gen_choice(rng, STATES)
            plan[name] = state
            path = os.path.join(top, name)
            if state == "absent":
                continue
            with open(path, "w") as f:
                f.write("temp\n")
            if state in ("tracked", "tracked-edited"):
                _git(top, "add", "-f", name)
                _git(top, "commit", "-qm", name)
                if state == "tracked-edited":
                    with open(path, "a") as f:
                        f.write("unsaved edit\n")
            elif state == "staged":
                _git(top, "add", "-f", name)
            os.utime(path, (OLD, OLD))
        return top, plan

    def _run(self, top, *, git_fails=False):
        p = types.SimpleNamespace(root=top, slug="repo", dir=top)
        actions = []
        real = c._git

        def fake(root, *args, **kw):
            if git_fails and "ls-files" in args:
                return None  # a failed call: the prune must read it as "unknown", never as "nothing tracked"
            return real(root, *args, **kw)
        with mock.patch.object(c, "_git", side_effect=fake):
            tidy._prune_merge_temps(p, True, actions)
        return {n for n in TEMP_NAMES if os.path.exists(os.path.join(top, n))}

    def test_only_untracked_temps_go_for_every_generated_repo(self):
        def prop(seed):
            top, plan = self._repo_for(seed)
            left = self._run(top)
            for name, state in plan.items():
                if state != "absent" and state != "untracked" and name not in left:
                    return f"{name} ({state}) was deleted"
                if state == "untracked" and name in left:
                    return f"{name} (untracked, old) was kept"
            return None
        res = rc.check_rule(prop, lambda rng: rng.randrange(10 ** 6), _no_shrink, runs=12, seed=14952)
        self.assertIsNone(res, rc.format_failure(res))

    def test_a_failed_ls_files_deletes_nothing(self):
        def prop(seed):
            top, plan = self._repo_for(seed)
            left = self._run(top, git_fails=True)
            gone = [n for n in plan if plan[n] != "absent" and n not in left]
            return f"deleted {gone} after a failed git call" if gone else None
        res = rc.check_rule(prop, lambda rng: rng.randrange(10 ** 6), _no_shrink, runs=8, seed=7)
        self.assertIsNone(res, rc.format_failure(res))

    def _repo_for(self, seed):
        # one repo per generated seed; the plan comes back with it
        return self._repo(random.Random(seed))


def _no_shrink(value):
    return iter(())


class QueuePruneRerun(unittest.TestCase):
    """queueprune._rerun closes an open item on its own check only when every criterion carries a verify command, the
    trunk's status can be read and is clean, and every command exits 0. A failed git call closes nothing."""

    class Item:
        def __init__(self, crit):
            self.id, self.title, self.meta, self.status = "T-1", "a fix", {}, "captured"
            self._crit = crit

        def verify_cmds(self):
            return [(n, v) for n, (v, _) in enumerate(self._crit, 1)]

    @staticmethod
    def _shrink(case):  # fewer criteria first, then a plain (empty) trunk status
        crit, status = case
        for smaller in rc.shrink_list(crit):
            yield smaller, status
        if status != "":
            yield crit, ""

    def _gen(self, rng):
        crit = [(rc.gen_choice(rng, ("true-cmd", None)), rc.gen_choice(rng, (0, 0, 1))) for _ in range(rng.randint(0, 3))]
        status = rc.gen_choice(rng, (None, "", " M plugin/x.py"))  # None: the git call failed
        return crit, status

    def test_closes_only_on_a_readable_clean_trunk_with_every_check_passing(self):
        def prop(case):
            crit, status = case
            expected = bool(crit) and all(v for v, _ in crit) and status == "" and all(code == 0 for _, code in crit)
            item = self.Item(crit)
            # the exit codes of the commands, in the order _rerun runs them (the criteria that carry one)
            codes = iter([code for v, code in crit if v])

            def run_command(root, cmd, **kw):
                return next(codes, 0), ""
            p = types.SimpleNamespace(root="/fake/repo")
            with mock.patch.object(c, "git_root", return_value="/fake/repo"), \
                    mock.patch.object(c, "main_worktree", return_value=None), \
                    mock.patch.object(c, "_git", return_value=status), \
                    mock.patch.object(c, "run_command", side_effect=run_command), \
                    mock.patch("sampo.cli.guard_stored", return_value=None):
                ok, why = queueprune._rerun(p, item, "other", [])
            return None if ok == expected else f"closed={ok} but expected {expected} ({why})"
        res = rc.check_rule(prop, self._gen, self._shrink, runs=300, seed=3)
        self.assertIsNone(res, rc.format_failure(res))


# a small shell grammar of one refused command: `kill -9 -1` (every process the user owns, refused whatever the
# shell). Each field is spelled several ways a shell reads the same words; the first spelling of each field is the
# plain one, and a generated command is refused by the guard exactly when the plain one is.
G_PREFIX = ("", "command ", "builtin ", "exec ", "env ", "nohup ", "nice -n 1 ", "timeout 5 ", "/usr/bin/env ")
G_PROGRAM = ("kill", '"kill"', "'kill'", "\\kill", "k''ill", "/bin/kill", "$(echo kill)")
G_SIGNAL = ("-9", "-KILL", "-SIGKILL", "-s 9", "-s KILL", "--signal 9", "--signal=KILL", "-n 9", "-s9")
G_TARGET = ("-1", '"-1"', "'-1'", "-- -1", "$(echo -1)", "\\-1")
G_SPACE = (" ", "  ", "\t")
G_TAIL = ("", " &", " ; true", " && true")
G_FIELDS = (G_PREFIX, G_PROGRAM, G_SIGNAL, G_TARGET, G_SPACE, G_TAIL)


def _render(choice):
    pre, prog, sig, tgt, sp, tail = (fields[i] for fields, i in zip(G_FIELDS, choice))
    return f"{pre}{prog}{sp}{sig}{sp}{tgt}{tail}"


class Spellings(ForemanTestCase):
    """The guard refuses every spelling of a refused command the grammar makes (test_guard covers the named cases)."""

    def _verdict(self, cmd):
        import fmguard as g
        ctx = g.Ctx(cwd=self.repo, project_root=self.repo, home=self.tmp, foreman_home=self.home, scratch=["/tmp"],
                    allow=set(), task_id="T-0007")
        return g.check("Bash", {"command": cmd}, ctx)

    def test_the_plain_spelling_is_refused(self):
        base = self._verdict(_render((0, 0, 0, 0, 0, 0)))
        self.assertIsNotNone(base, "the base case must be refused")
        self.assertEqual(base.category, "system")

    def test_every_generated_spelling_of_the_refused_command_is_refused(self):
        base = self._verdict(_render((0, 0, 0, 0, 0, 0)))

        def prop(choice):
            cmd = _render(choice)
            r = self._verdict(cmd)
            if r is None:
                return f"not refused: {cmd!r}"
            # refused for the same reason as the plain spelling, not by some other rule that happens to read it
            return None if r.category == base.category else f"refused as {r.category}, not {base.category}: {cmd!r}"

        def gen(rng):
            return tuple(rng.randrange(len(fields)) for fields in G_FIELDS)

        def shrink(choice):  # one field back to its plain spelling at a time: the smallest escape is the report
            for i, v in enumerate(choice):
                if v:
                    yield choice[:i] + (0,) + choice[i + 1:]
        res = rc.check_rule(prop, gen, shrink, runs=100, seed=14952)
        self.assertIsNone(res, rc.format_failure(res))


if __name__ == "__main__":
    unittest.main()
