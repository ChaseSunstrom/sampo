"""T-7667: a trunk-red (baseline) task proves only the classes it was filed for. Its filer names those classes as Module.Class
ids in its criterion's verify command, not whole modules; its close forgives the classes red on the base that it was not
filed for (named as outside its scope); and a pilot fix round that made no commit is escalated in sampo next, not left
changes_asked."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/lanepilot.py
import os
import subprocess
import types
from unittest import mock

from helpers import ForemanTestCase, valid_m_plan

from sampo import cli
from sampo import core as c
from sampo import lanepilot
from test_lanepilot_fix import FixCase

RED = ("FAIL: test_add (test_calc.Calc.test_add)\n"
       "FAIL: test_sub (test_calc.Calc.test_sub)\n"
       "FAIL: test_other (test_other.Other.test_other)\n")
# a gate that prints every red named in tests/reds.txt, whatever its verify selected (a whole-module red)
FAKE_GATE = """import sys
reds = [x.strip() for x in open("tests/reds.txt") if x.strip()]
for n in reds:
    print(f"FAIL: t ({n})")
if reds:
    print(f"FAILED (failures={len(reds)})")
sys.exit(1 if reds else 0)
"""
LENS = ["--lens", "intent: a baseline's close forgives only what it was not filed for", "--lens", "edge: a red it can't "
        "prove refuses", "--lens", "adversary: a filed class red refuses the close"]


def red_run(*names):
    """A criterion run's output: one FAIL line per red test, and the summary that counts them (as run.py prints it)."""
    return "".join(f"FAIL: test_x ({n})\n" for n in names) + f"FAILED (failures={len(names)})\n"


class BaselineFiler(ForemanTestCase):
    """criterion 1: the filer writes the red classes, one Module.Class id each, into the verify command."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def filed(self, out=RED, cmd="python3 tests/run.py"):
        cli._baseline(self.p, [(cmd, 1, out, None)])
        return [b for b in c.load_briefs(self.p) if b.meta.get("baseline")]

    def test_a_baseline_names_its_red_classes_as_module_class_ids(self):
        base = self.filed()
        self.assertEqual(len(base), 1)
        verify = [v for _, v in base[0].verify_cmds() if v]
        self.assertEqual(verify, ["python3 tests/run.py test_calc.Calc test_other.Other"],
                         base[0].section("Acceptance criteria"))

    def test_the_verify_names_no_whole_module_and_no_shell_text(self):
        hostile = "FAIL: t (test_calc.Calc.test_add)\nFAIL: t (x; rm -rf ~.Y.test_z)\n"
        base = self.filed(hostile)
        verify = [v for _, v in base[0].verify_cmds() if v]
        self.assertEqual(verify, ["python3 tests/run.py test_calc.Calc"], "a name that is not a plain dotted id is dropped")

    def test_every_filed_class_of_a_long_red_run_is_kept(self):
        """T-7667 fix: the event used to keep 20 names, so classes past the 20th were never filed."""
        long_out = "".join(f"FAIL: t (test_m{i}.C{i}.test_x)\n" for i in range(25))
        base = self.filed(long_out)
        self.assertEqual(len(cli._baseline_red(self.p, base[0])[1]), 25)

    def test_a_unittest_class_keeps_its_package_prefix(self):
        """T-7667 review: `python3 -m unittest test_calc.Calc` is unimportable from tests/; the id keeps its package."""
        base = self.filed("FAIL: t (tests.test_calc.Calc.test_add)\n", cmd="python3 -m unittest")
        verify = [v for _, v in base[0].verify_cmds() if v]
        self.assertEqual(verify, ["python3 -m unittest tests.test_calc.Calc"])

    def test_a_gate_that_takes_no_class_ids_runs_whole(self):
        """T-7667 review: `make test test_calc.Calc` is nonsense to make: a gate with no class selection keeps its own command,
        and its criterion says it runs whole, so the close's forgiveness is what keeps its other reds out."""
        base = self.filed(RED, cmd="make test")
        verify = [v for _, v in base[0].verify_cmds() if v]
        self.assertEqual(verify, ["make test"])
        self.assertIn("this gate runs whole", base[0].section("Acceptance criteria"))

    def test_a_long_red_run_files_its_classes_in_bounded_criteria(self):
        """T-7667 review: the verify's argv stays bounded: 25 classes a criterion, every filed class named in one of them."""
        out = "".join(f"FAIL: t (test_m{i}.C{i}.test_x)\n" for i in range(60))
        base = self.filed(out)
        verify = [v for _, v in base[0].verify_cmds() if v]
        self.assertEqual([len(v.split()) - 2 for v in verify], [25, 25, 10], verify)  # minus `python3 tests/run.py`
        self.assertTrue(all(f"test_m{i}.C{i}" in " ".join(verify) for i in range(60)))


class CloseForgivesBaseRed(ForemanTestCase):
    """criterion 2: a baseline's close passes when its filed classes are green; the classes red on the base that it was
    not filed for are forgiven and named as outside its scope."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        cli._baseline(self.p, [("python3 tests/run.py", 1, RED, None)])
        self.b = [b for b in c.load_briefs(self.p) if b.meta.get("baseline")][0]
        # the last full run: test_extra was red on the base as well (a clean run no open task made), a class this baseline
        # wasn't filed for
        c.log_event(self.p, "check_run", task=None,
                    data={"code_tree": "c0de", "clean": True, "head": c._git_head(self.repo), "results": [{"failing": ["test_extra.Extra.test_x"]}]})

    def test_a_run_of_an_open_task_is_never_the_base(self):
        """T-7667 review: another open task's in-flight red run (its own unmerged work) is no base."""
        c.log_event(self.p, "check_run", task="T-0002",
                    data={"code_tree": "c2", "clean": True, "head": c._git_head(self.repo), "results": [{"failing": ["test_open.Open.test_x"]}]})
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_open.Open.test_x")), [],
                         "an open task's red is not the base, so it is not forgiven")

    def test_a_criterion_red_only_in_a_base_red_class_is_forgiven_and_named(self):
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x")), ["test_extra.Extra"])

    def test_a_base_red_in_a_test_the_baseline_itself_changed_is_never_forgiven(self):
        """T-7922: a test module the baseline's own diff touched is its own, as _close_affected judges it; red on the base
        or not, it refuses. An unlistable diff (None from the view) forgives nothing."""
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x"),
                                                changed=["tests/test_extra.py"]), [], "its own changed test")
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x"),
                                                changed=["tests/test_other.py", "src/calc.py"]), ["test_extra.Extra"])
        with mock.patch.object(cli, "_own_view", side_effect=RuntimeError("no git")):
            self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x")), [],
                             "a diff that can't be listed counts every test as its own")
        os.makedirs(os.path.join(self.repo, "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "tests", "test_extra.py"), "w") as f:
            f.write("# edited by the baseline\n")
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x")), [],
                         "its own view's files are read when none are handed in")

    def test_a_forgiven_red_is_named_as_outside_the_baseline_scope_in_the_close(self):
        forgiven = cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x"))
        self.assertEqual(forgiven, ["test_extra.Extra"])
        self.assertNotIn("test_calc.Calc", forgiven)

    def test_a_filed_class_still_red_is_never_forgiven(self):
        out = red_run("test_calc.Calc.test_add", "test_other.Other.test_other")
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, out), [], "one filed class red refuses the close")

    def test_a_class_red_on_no_base_is_never_forgiven(self):
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_new.New.test_new")), [],
                         "a new red is the task's own")

    def test_a_new_method_of_a_base_red_class_is_never_forgiven(self):
        """T-7667 review: the verify's class match runs the whole class, so a new red method of a base-red class is the
        task's own: the base is judged per test, not per class."""
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_y")), [],
                         "test_y was green on the base, though its class was red")

    def test_a_red_with_no_line_that_the_summary_counts_is_never_forgiven(self):
        """T-7667 review: a filed class red without a parsable line (its process killed) must refuse, not pass."""
        out = "FAIL: test_x (test_extra.Extra.test_x)\nFAILED (failures=2)\n"
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, out), [], "the summary counts a red test with no line")

    def test_a_run_that_did_not_exit_as_a_test_failure_is_never_forgiven(self):
        """T-7667 review: the printed output alone is no proof: a run killed at its cap (124) or by a signal after its
        summary, or exiting 2, forgives nothing; only the test failure's own exit 1 does."""
        out = red_run("test_extra.Extra.test_x")
        for code in (124, 2, -9, 137):
            self.assertEqual(cli._baseline_forgiven(self.p, self.b, out, code=code), [], f"exit {code} forgives nothing")
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, out, code=1), ["test_extra.Extra"])

    def test_a_run_that_names_no_test_is_never_forgiven(self):
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, "exit 1, no summary\n"), [])

    def test_the_filed_classes_survive_a_ledger_that_lost_its_baseline_red_event(self):
        """T-7667 fix: the filed set is read from the brief, not from a 5000-event ledger window."""
        with mock.patch.object(c, "ledger_tail", return_value=[]):
            _, filed = cli._baseline_red(self.p, self.b)
        self.assertEqual(filed, {"test_calc.Calc", "test_other.Other"})

    def test_a_baseline_filed_before_filed_classes_reads_its_event_from_the_whole_ledger(self):
        self.b.meta.pop("filed_classes", None)
        _, filed = cli._baseline_red(self.p, self.b)
        self.assertEqual(filed, {"test_calc.Calc", "test_other.Other"})

    def test_a_ledger_that_lost_the_filed_classes_forgives_nothing(self):
        self.b.meta.pop("filed_classes", None)
        with mock.patch.object(c, "ledger_events", return_value=[]):
            self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x")), [],
                             "unknown filed classes: none is forgiven")

    def test_a_clean_red_run_of_an_archived_done_task_is_the_base(self):  # T-7790
        """an archived closed task settles its run (find_brief reads only live briefs); an unknown id still does not"""
        c.log_event(self.p, "check_run", task="T-0003",
                    data={"code_tree": "c3", "clean": True, "head": c._git_head(self.repo), "results": [{"failing": ["test_arch.Arch.test_x"]}]})
        archived = {"T-0003": os.path.join(self.repo, "archive", "T-0003-done.md")}
        with mock.patch.object(c, "archived_paths", return_value=archived), \
                mock.patch.object(c, "_read_brief", return_value=types.SimpleNamespace(status="done")):
            base, seen = cli._base_in(self.p, self.b, c.ledger_tail(self.p, 3000))
        self.assertTrue(seen)
        self.assertEqual(base, {"test_arch.Arch.test_x"})

    def test_a_clean_red_run_of_an_unknown_task_is_no_base(self):  # T-7790
        c.log_event(self.p, "check_run", task="T-9999",
                    data={"code_tree": "c9", "clean": True, "head": c._git_head(self.repo), "results": [{"failing": ["test_ghost.Ghost.test_x"]}]})
        base, _ = cli._base_in(self.p, self.b, c.ledger_tail(self.p, 3000))
        self.assertNotIn("test_ghost.Ghost.test_x", base or set())

    def test_a_clean_run_on_another_branch_or_with_no_commit_named_is_no_base(self):  # T-7790
        git = lambda *a: subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@localhost", *a],
                                        check=True, capture_output=True, text=True).stdout.strip()
        trunk = git("rev-parse", "--abbrev-ref", "HEAD")
        git("checkout", "-q", "-b", "feature")
        git("commit", "-q", "--allow-empty", "-m", "feature work")
        for head in (git("rev-parse", "HEAD"), None):
            c.log_event(self.p, "check_run", task=None,
                        data={"code_tree": "f1", "clean": True, "head": head, "results": [{"failing": ["test_feat.Feat.test_x"]}]})
        git("checkout", "-q", trunk)
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_feat.Feat.test_x")), [], "red on the feature only")
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x")), ["test_extra.Extra"],
                         "the older run on this branch is still the base")

    def test_the_search_for_a_base_asks_git_once_a_commit_and_gives_up_after_a_bound(self):  # T-7790 review
        rows = [{"event": "check_run", "task": None, "data": {"clean": True, "head": f"{n % 60:040x}", "results": [{"failing": ["test_a.A.x"]}]}}
                for n in range(300)]
        gone = subprocess.CompletedProcess([], 1, "", "")
        with mock.patch.object(c, "_git", return_value=gone) as git:
            self.assertEqual(cli._base_in(self.p, self.b, rows[:80]), (None, True), "unknown: nothing is forgiven")
            self.assertEqual(git.call_count, cli.BASE_COMMITS)
            git.reset_mock()
            self.assertEqual(cli._base_in(self.p, self.b, rows[:20] * 5), (None, False))
            self.assertEqual(git.call_count, 20)

    def test_a_check_run_records_the_commit_it_judged(self):  # T-7790
        self.fm("check", "rm", "1", check=False)
        self.fm("check", "add", "true")
        self.fm("check")
        run = [e["data"] for e in c.ledger_tail(self.p, 200) if e.get("event") == "check_run"][-1]
        self.assertEqual(run["head"], c._git_head(self.repo))

    def test_a_dirty_tree_run_of_another_task_is_no_base(self):
        """T-7667 fix: a run on a dirty tree is another task's in-flight work, so its red classes are not forgiven."""
        c.log_event(self.p, "check_run", task=None,
                    data={"code_tree": "dirty", "clean": False, "results": [{"failing": ["test_dirty.Dirty.test_x"]}]})
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_dirty.Dirty.test_x")), [],
                         "a run with uncommitted edits is no base, even with no task")

    def test_a_legacy_baseline_whose_event_kept_twenty_names_forgives_nothing(self):
        """T-7667 review: a baseline filed before filed_classes kept 20 names per event: its filed set is cut, so none is forgiven."""
        self.b.meta.pop("filed_classes", None)
        cut = [{"event": "baseline_red", "task": self.b.id, "data": {"failing": [f"test_m{i}.M{i}.test_x" for i in range(20)]}}]
        with mock.patch.object(c, "ledger_events", return_value=cut):
            self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x")), [])

    def test_a_base_run_whose_failing_list_was_cut_forgives_nothing(self):
        """T-7667 review: the base run kept fewer names than it counted: the base is unknown, so none is forgiven."""
        c.log_event(self.p, "check_run", task=None,
                    data={"code_tree": "c9", "clean": True, "head": c._git_head(self.repo), "results": [{"failing": ["test_extra.Extra.test_x"], "failing_n": 60}]})
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x")), [])

    def test_the_base_is_read_past_the_last_3000_events(self):
        """T-7667 review: a busy ledger puts the clean base run past its last 3000 events: the window widens."""
        real = c.ledger_tail
        calls = []

        def tail(p, n=200, kinds=None):
            calls.append(n)
            return [] if n < 30000 else real(p, n, kinds=kinds)

        with mock.patch.object(c, "ledger_tail", side_effect=tail):
            self.assertEqual(cli._baseline_forgiven(self.p, self.b, red_run("test_extra.Extra.test_x")), ["test_extra.Extra"])
        self.assertEqual(calls[:2], [3000, 30000])

    def test_the_close_names_the_base_red_classes_outside_its_scope(self):
        """T-7667 review: a class red on the base that the criteria do not run is still named outside the baseline's scope."""
        lines = cli._baseline_scope(self.p, self.b, {}, [("ac", 1, "python3 tests/run.py", 1, "")])
        self.assertIn("test_extra.Extra", " ".join(lines))

    def test_a_criterion_checked_after_its_forgiveness_ticks_past_the_red_run(self):
        """T-7667 review: the close records the forgiven red run first; check_ac would refuse that newest run, _tick does not."""
        self.b.add_evidence("python3 tests/run.py", "✗ exit 1 · FAILED", ran=True, ac=1)
        with self.assertRaises(c.PolicyError):
            self.b.check_ac(1)
        self.b._tick(1)

    def test_a_criterion_run_cut_at_200_names_forgives_nothing(self):
        """T-7667 fix: failing_tests cuts at 200, so a cut list could hide a class: none is forgiven."""
        out = red_run(*[f"test_extra.Extra.test_{i}" for i in range(201)])
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, out), [])

    def test_a_red_criterion_that_is_not_forgiven_says_why(self):
        """T-7667 review: a red the forgiveness refuses (here a run with no summary) is named with its reason, never silent."""
        lines = cli._baseline_scope(self.p, self.b, {}, [("ac", 1, "python3 tests/run.py", 1, "")])
        self.assertTrue(any("is red and not forgiven" in x and "FAILED (" in x for x in lines), lines)


class CloseThroughFinish(ForemanTestCase):
    """T-7667 review: the baseline's close runs through `sampo task finish`, not only its helpers: a red outside the filed
    classes, red on the base, passes and is named outside the scope; a red filed class refuses."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        cli._baseline(self.p, [("python3 tests/run.py", 1, RED, None)])
        self.b = [b for b in c.load_briefs(self.p) if b.meta.get("baseline")][0]
        c.log_event(self.p, "check_run", task=None,
                    data={"code_tree": "c0de", "clean": True, "head": c._git_head(self.repo), "results": [{"failing": ["test_extra.Extra.test_x"]}]})
        os.makedirs(os.path.join(self.repo, "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "tests", "run.py"), "w") as f:
            f.write(FAKE_GATE)
        interp, approach = valid_m_plan()  # T-8020: a baseline brief is an M fix; focus needs its plan
        self.fm("task", "set", self.b.id, "--section", "Interpretation", "--text", interp)
        self.fm("task", "set", self.b.id, "--section", "Approach (options → choice → why)", "--text", approach)
        self.fm("task", "step", self.b.id, "add", "edit tests/reds.txt: repair the filed classes, re-run the gate")  # T-8920: names a file
        self.fm("task", "set", self.b.id, "--section", "Regression test", "--text", "none: the filed classes are its tests")
        self.fm("focus", self.b.id)

    def reds(self, *names):
        with open(os.path.join(self.repo, "tests", "reds.txt"), "w") as f:
            f.write("\n".join(names) + "\n")

    def close(self):
        # T-8020: every other close field given, so only the baseline's own criteria decide the close
        return self.fm("task", "finish", self.b.id, "--audit", "self check", "--docs", "none: test only",
                       "--lesson", "none: test only", "--why-not-caught", "none: test only", "--run", "true",
                       "--cause", "none: test only", "--sites-checked", "none: test only",  # T-10710
                       "--callers-tested", "none: test only", *LENS, check=False)

    def test_a_close_forgives_a_base_red_class_outside_the_filed_ones_and_names_it(self):
        self.reds("test_extra.Extra.test_x")
        r = self.close()
        self.assertEqual(c.find_brief(self.p, self.b.id).status, "done", r.stdout + r.stderr)
        self.assertIn("test_extra.Extra", r.stdout)
        self.assertIn("outside its scope", r.stdout)

    def test_a_close_refuses_a_red_filed_class(self):
        self.reds("test_calc.Calc.test_add")
        r = self.close()
        self.assertNotEqual(c.find_brief(self.p, self.b.id).status, "done", r.stdout + r.stderr)
        self.assertIn("test_calc.Calc", r.stdout + r.stderr, "refused for the red filed class, not a missing field")


class BaselineCutsNever(ForemanTestCase):
    """T-7667 review: a baseline filed for more than 20 classes keeps every one filed, and a criterion's red names past the
    first 200 are all checked, so a late new red refuses."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.names = [f"test_m{i:03d}.M.test_x" for i in range(250)]
        cli._baseline(self.p, [("python3 tests/run.py", 1, "".join(f"FAIL: t ({n})\n" for n in self.names), None)])
        self.b = [b for b in c.load_briefs(self.p) if b.meta.get("baseline")][0]
        c.log_event(self.p, "check_run", task=None,
                    data={"code_tree": "t1", "clean": True, "head": c._git_head(self.repo), "results": [{"failing": self.names}]})

    def test_a_class_past_the_twentieth_name_stays_filed(self):
        out = red_run("test_m249.M.test_x")
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, out), [], "a filed class red refuses, past the first 20 names too")

    def test_a_new_red_past_the_200_name_cut_refuses_the_close(self):
        out = red_run(*self.names, "test_zz.Late.test_x")
        self.assertEqual(cli._baseline_forgiven(self.p, self.b, out), [], "a new red past the 200th name is the task's own")


class EscalatedNoCommitRound(FixCase):
    """criterion 3: a fix round that made no commit is escalated (exception, sampo next names it), never changes_asked."""
    fix = "decline"
    bad = "edge lowstuck:intent"

    def test_a_fix_round_with_no_commit_is_not_left_changes_asked(self):
        r = self.pilot()
        self.assertEqual(r["outcome"], "exception", r)
        self.assertFalse(self.accepted())
        self.assertNotIn("changes_asked", self.brief().meta, "no changes_asked mark: sampo next escalates the exception")
        self.assertIn("made no commit", r["reason"])
        self.assertIn("escalat", r["reason"])
        self.assertEqual(self.events("changes_asked"), [], "no relay line either")
        self.assertTrue(self.brief().meta.get("pilot_escalated"), "sampo next names the escalated lane from this mark")

    def test_an_earlier_relay_mark_does_not_survive_the_escalation(self):
        """T-7667 review: a changes_asked mark a relay left is removed by the escalation: an escalation is not changes_asked."""
        cli.mutate(c.find_project(self.repo), self.brief().id, lambda x: x.meta.update(
            changes_asked="lane-pilot", changes_asked_at="t0", changes_asked_tree="t"), "test_stale_mark", {})
        self.pilot()
        self.assertNotIn("changes_asked", self.brief().meta, "a stale relay mark is not an escalation's")
        self.assertTrue(self.brief().meta.get("pilot_escalated"))


class EscalationClears(FixCase):
    """T-7667 review: the escalation mark goes with the stamp it sits on, so a clean sweep at that tip clears it."""
    fix = "decline"
    bad = "edge lowstuck:intent"

    def test_a_clean_sweep_at_the_escalated_tip_clears_the_escalation(self):
        self.pilot()
        b = self.brief()
        self.assertTrue(b.meta.get("pilot_escalated"))
        lanepilot._unstamp(c.find_project(self.repo), b, b.meta["pilot_tip"], "tip reviewed clean")
        self.assertNotIn("pilot_escalated", self.brief().meta, "a stale escalation names a lane nobody escalated")


class EscalationLockTimeout(ForemanTestCase):
    """T-7667 review: when the escalation's stamp waits on a busy lock, the outcome does not say sampo next names the lane."""

    def test_an_escalation_whose_stamp_stayed_busy_does_not_claim_sampo_next_names_it(self):
        from sampo.lanepilot import NO_COMMIT_WHY
        self.fm("init")
        p = c.find_project(self.repo)
        b = types.SimpleNamespace(id="T-1", meta={})

        def done(outcome, reason, *, verdict):
            self.assertFalse(verdict, "the busy lock prevented the escalation from being recorded")
            return outcome, reason

        with mock.patch.object(lanepilot.lanes, "review_tree", return_value="t"), \
                mock.patch.object(lanepilot, "_inputs", return_value="i"), \
                mock.patch.object(lanepilot, "_stamp_aside"), \
                mock.patch.object(lanepilot, "_busy", side_effect=c.LockTimeout("lock busy")):
            out, reason = lanepilot._hand_back(p, b, "a" * 40, "t0", ["edge"], 1, NO_COMMIT_WHY + ": answer", done,
                                               False, tainted=False, clean=())
        self.assertEqual(out, "exception")
        self.assertNotIn("sampo next names it", reason)
        self.assertIn("busy", reason)
