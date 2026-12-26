"""T-4632: the close's Landed line (cli._landed) and the owed-companions check (cli._owed_companions) judge a task the
trunk already holds by its own landing (core.landed_change, as T-4625 did for the linked tests and T-4628 for the scope
check), not by base..tree, which also holds every commit other tasks put on the trunk since the base. A task nothing
landed is judged from its recorded base as before."""
# map-links: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py
import os
import subprocess
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c
from sampo import shape


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        for f in ("a.py", "b.py"):
            self.write(f, "VALUE = 1\n")
        self.write(".gitignore", "__pycache__/\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "suite")
        self.main = self.git("rev-parse", "--abbrev-ref", "HEAD").strip()
        self.p = c.find_project(self.repo)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@localhost", *args],
                              check=True, capture_output=True, text=True).stdout

    def write(self, rel, text):
        os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def head(self):
        return self.git("rev-parse", "HEAD").strip()

    def task(self, scope="a.py"):
        tid = self.fm_json("task", "new", "Change a", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", scope)["id"]
        self.fm("focus", tid)
        return tid, self.head()

    def merge(self, tid, files, base):
        self.git("checkout", "-q", "-b", f"lane-{tid}", base)
        for f in files:
            self.write(f, f"VALUE = 1\n# {tid}\n")
        self.git("add", "-A")
        self.git("commit", "-qm", f"{tid} work")
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", f"Merge {tid}: change", f"lane-{tid}")

    def direct(self, tid, files):
        for f in files:
            self.write(f, f"VALUE = 1\n# {tid}\n")
        self.git("add", "-A")
        self.git("commit", "-qm", f"Other work ({tid})")

    def brief(self, tid):
        return c.find_brief(self.p, tid)


class LandedLine(Base):
    def sha(self, *files):
        return self.git("log", "-1", "--format=%h", "--", *files).strip()

    def test_a_later_commit_of_another_task_is_not_the_landed_sha(self):
        tid, base = self.task()
        self.merge(tid, ["a.py"], base)
        self.direct("T-0999", ["b.py"])  # landed after the task: not its change
        line = cli._landed(self.p, self.brief(tid))
        self.assertIn(f"its work is {self.sha('a.py')} ", line)  # T-14283: "committed" is a commit this close made
        self.assertNotIn(self.sha("b.py"), line)

    def test_another_tasks_commit_before_the_landing_is_not_counted_either(self):
        tid, base = self.task()
        self.direct("T-0999", ["b.py"])
        self.merge(tid, ["a.py"], base)
        line = cli._landed(self.p, self.brief(tid))
        self.assertIn(f"its work is {self.sha('a.py')} ", line)
        self.assertNotIn(self.sha("b.py"), line)

    def test_an_uncommitted_edit_after_the_landing_is_still_counted(self):
        tid, base = self.task()
        self.merge(tid, ["a.py"], base)
        self.direct("T-0999", ["b.py"])
        self.write("a.py", "VALUE = 2\n")
        self.assertEqual(cli._landed(self.p, self.brief(tid)), "Landed: not committed (1 file uncommitted)")

    def test_a_task_nothing_landed_is_judged_from_its_base_as_before(self):
        tid, base = self.task()
        self.write("a.py", "VALUE = 2\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "plain commit")  # no task id on it: not a landing
        self.direct("T-0999", ["b.py"])
        line = cli._landed(self.p, self.brief(tid))
        # T-14795: b.py, which only a commit naming another task changed, is that task's; a.py's commit was made by hand (T-14283)
        self.assertEqual(line, f"Landed: nothing to commit; its work is {self.sha('a.py')} · not pushed")

    def test_a_task_with_no_change_says_so(self):
        tid, _ = self.task()
        self.assertEqual(cli._landed(self.p, self.brief(tid)), "Landed: no file changes in git")


class OwedCompanions(Base):
    """reruns: a Base fixture (repo, task, landing helpers), not another test class's tests."""

    OWED = [{"template": "tests/test_<stem>.py"}]

    def owed(self, tid, outside=("tests/test_n.py",)):
        with mock.patch.object(shape, "owed", return_value=self.OWED):
            return cli._owed_companions(self.p, self.brief(tid), list(outside))

    def test_a_file_another_task_added_since_the_base_is_not_this_tasks_to_accompany(self):
        tid, _ = self.task("n.py")
        self.direct("T-0999", ["n.py"])  # another task adds the file named in scope
        self.direct(tid, ["n.py"])  # the landing only changes it
        self.assertEqual(self.owed(tid), set())

    def test_a_file_its_own_landing_adds_owes_its_companions(self):
        tid, _ = self.task("n.py")
        self.direct("T-0999", ["b.py"])
        self.direct(tid, ["n.py"])
        self.assertEqual(self.owed(tid), {"tests/test_n.py"})

    def test_a_task_nothing_landed_owes_from_its_base_as_before(self):
        tid, _ = self.task("n.py")
        self.write("n.py", "VALUE = 1\n")
        self.assertEqual(self.owed(tid), {"tests/test_n.py"})

    def test_a_plain_commit_of_the_file_by_another_task_is_no_landing_so_the_base_rules(self):
        tid, _ = self.task("n.py")
        self.direct("T-0999", ["n.py"])  # plain commit, not a landing: judged from the base, as before
        self.assertEqual(self.owed(tid), {"tests/test_n.py"})


class CreditedCommits(Base):
    """T-13502 and T-14286: direct task names, trailers and explicit SHA attribution share a single
    newest-twenty window. No conflicting task may share credit. Tests exercise ownership whenever
    another task already edited the file and the normal step check therefore needs a recorded diff."""

    def step_task(self, step="write b.py", scope="a.py"):  # b.py is outside the scope claim: its commit says it's ours
        tid = self.fm_json("task", "new", "Checklists", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", step, "--scope", scope)["id"]
        self.fm("focus", tid)
        return tid, self.head()

    def test_finish_of_unfocused_repair_sees_its_existing_regression_test(self):
        tid = self.fm_json("task", "new", "Recover ordering", "--type", "FIX", "--tier", "S",
                           "--ac", "order :: python3 -m unittest test_order", "--step", "verify ordering",
                           "--scope", "test_order.py")["id"]
        self.write("test_order.py", "import unittest\nclass Order(unittest.TestCase):\n"
                   "    def test_order(self): self.assertEqual(sorted([2, 1]), [1, 2])\n")
        self.git("add", "test_order.py")
        self.git("commit", "-qm", f"Recover ordering ({tid})")
        sha = self.head()
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "test_order checks reversed input")
        before = self.brief(tid)
        self.assertFalse(before.meta.get("base"))
        args = ("task", "finish", tid, "--audit", "checked both orders", "--run", "python3 -m unittest test_order",
                "--why-not-caught", "The fixture only exercised an input that was already sorted")
        self.fm(*args, "--dry")
        self.assertEqual(self.brief(tid).render(), before.render())
        self.fm(*args)
        after = self.brief(tid)
        self.assertEqual(after.status, "done")
        self.assertEqual(after.meta.get("base"), sha)
        self.assertIn("test_order.py", after.section("Files touched"))
        self.assertIn(sha[:9], after.section("Log"))
        self.assertFalse([b.id for b in c.load_briefs(self.p) if b.id != tid and tid in b.title])

    def test_retrospective_start_needs_a_single_owner_on_the_integration_branch(self):
        tid = self.fm_json("task", "new", "Unfocused", "--type", "FEATURE", "--tier", "S",
                           "--step", "verify order", "--ac", "order :: true")["id"]
        b = self.brief(tid)
        self.commit(f"Two owners ({tid}, T-0999)")
        self.assertIsNone(cli._finish_start(self.p, b)[1])
        self.git("checkout", "-qb", "pending")
        self.commit(f"One owner ({tid})")
        self.assertIsNone(cli._finish_start(self.p, b)[1])
        self.git("checkout", "-q", self.main)
        self.git("merge", "--ff-only", "pending")
        self.assertEqual(cli._finish_start(self.p, b)[1], self.head())
        self.assertNotIn("base", b.meta)
        b.meta["base_tree"] = self.git("rev-parse", "HEAD^{tree}").strip()
        self.assertIsNone(cli._finish_start(self.p, b)[1])

    def other_task_edited(self, rel, tid="T-0999"):
        c.log_event(self.p, "touched", task=tid, data={"file": os.path.join(self.repo, rel)})  # another task's edit

    def commit(self, subject, rel="b.py", trailer=None):
        self.write(rel, f"VALUE = 2\n# {subject}\n")
        self.git("add", "-A")
        self.git("commit", "-qm", subject + (f"\n\nSampo-Task: {trailer}" if trailer else ""))
        return self.head()

    def tick(self, tid):
        cli.mutate(self.p, tid, lambda b: b.set_section("Steps", "".join(f"{s.n}. [x] {s.text}\n" for s in b.steps())),
                   "test_tick")

    def gaps(self, tid):
        b = self.brief(tid)
        touches, _, _, _ = cli._task_view(self.p, b)
        return cli._step_diff_gaps(self.p, b, touches)

    def test_a_missing_input_condition_still_needs_an_owned_change(self):
        tid, _ = self.step_task("make the parser treat a tree without build.py as empty")
        self.tick(tid)
        b = self.brief(tid)
        self.assertTrue(self.gaps(tid))
        self.assertTrue(cli._step_diff_gaps(self.p, b, ["build.py"]))
        self.assertTrue(cli._step_diff_gaps(self.p, b, ["b.py"], (set(), {"b.py"})))
        self.commit(f"{tid}: handle missing input")
        self.assertEqual(self.gaps(tid), [])

    def test_a_change_step_naming_an_existing_path_needs_a_diff_on_that_path(self):  # T-10873: a path the lane left alone is a gap
        self.write("b.py", "x = 1\n")
        self.git("add", "b.py")
        self.git("commit", "-qm", "base b.py")
        tid, _ = self.step_task("change b.py to return the parsed value")
        self.tick(tid)
        b = self.brief(tid)
        self.assertTrue(cli._step_diff_gaps(self.p, b, ["other.py"], (set(), set())), "the step names b.py, which has no diff")
        self.assertEqual(cli._step_diff_gaps(self.p, b, ["b.py"], (set(), set())), [])

    def test_finish_checks_pending_change_steps_before_spending_a_run(self):
        tid, _ = self.step_task(scope="b.py")
        args = ("task", "finish", tid, "--audit", "self", "--run", "true")
        for flag in [("--dry",), ()]:
            with self.subTest(flag=flag):
                res = self.fm(*args, *flag, check=False)
                self.assertIn("b.py has no diff in this task", res.stdout + res.stderr)
                b = self.brief(tid)
                self.assertFalse(b.steps()[0].done)
                self.assertFalse(b.evidence())
        # A named commit can supply that proof without a prior tick or an extra edit.
        self.commit(f"{tid}: checklists for b.py")
        res = self.fm(*args, "--dry", check=False)
        self.assertNotIn("has no diff in this task", res.stdout + res.stderr)

    def test_empty_finish_command_is_never_step_evidence(self):
        tid, _ = self.step_task(scope="b.py")
        for run in ("", "   "):
            res = self.fm("task", "finish", tid, "--run", run, "--audit", "self", "--dry", check=False)
            self.assertIn("--run needs a nonblank command", res.stdout + res.stderr)
        self.assertFalse(self.brief(tid).evidence())

    def test_preflight_includes_an_evidenced_but_unticked_step(self):
        tid, _ = self.step_task(scope="b.py")
        self.fm("task", "evidence", tid, "--step", "1", "--run", "true")
        # Reopening the step keeps its prior evidence. finish would tick it again without running a command.
        cli.mutate(self.p, tid, lambda b: b.set_section("Steps", "1. [ ] write b.py\n"), "test_reopen")
        before = self.brief(tid)
        self.assertFalse(before.steps()[0].done)
        res = self.fm("task", "finish", tid, "--audit", "self", "--dry", check=False)
        self.assertIn("b.py has no diff in this task", res.stdout + res.stderr)
        self.assertEqual(self.brief(tid).evidence(), before.evidence())

    def test_a_trunk_commit_naming_the_task_is_its_diff_for_the_step(self):
        tid, _ = self.step_task()
        self.other_task_edited("b.py")  # the file another task edited, as T-12163's checklists were
        self.commit(f"{tid}: checklists for b.py")
        self.tick(tid)
        self.assertEqual(self.gaps(tid), [])

    def test_an_ancestry_only_join_does_not_pay_for_a_discarded_step(self):
        tid, _ = self.step_task()
        self.git("checkout", "-qb", "side")
        self.commit(f"{tid}: checklists")
        self.git("checkout", "-q", self.main)
        self.git("merge", "-s", "ours", "--no-ff", "-qm", "retain the history", "side")
        self.tick(tid)
        self.assertEqual(c.credited_commits(self.repo, self.brief(tid)), ([], 0))
        self.assertTrue(self.gaps(tid))

    def test_a_join_that_takes_a_different_blob_is_no_trailer_credit(self):
        tid, _ = self.step_task()
        self.git("checkout", "-qb", "side")
        self.commit("checklists", trailer=tid)
        self.write("b.py", "REPLACED = True\n")
        self.git("commit", "-qam", "replace the file for another owner")
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", "unrelated integration", "side")
        self.assertEqual(c.credited_commits(self.repo, self.brief(tid)), ([], 0))

    def test_a_followup_in_the_same_batch_preserves_the_surviving_file_credit(self):
        tid, _ = self.step_task()
        self.git("checkout", "-qb", "side")
        sha = self.commit("checklists", trailer=tid)
        self.write("b.py", "VALUE = 2\nEXTRA = 3\n")
        self.git("commit", "-qam", "followup on the same path")
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", "Merge T-0999: batch", "side")
        rows, _ = c.credited_commits(self.repo, self.brief(tid))
        self.assertEqual([(r["sha"], r["files"]) for r in rows], [(sha, ["b.py"])])

    def test_another_landing_can_carry_exact_side_work_before_a_sync(self):
        tid, _ = self.step_task()
        self.git("checkout", "-qb", "side")
        sha = self.commit("checklists", trailer=tid)
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", "Merge T-0999: batch", "side")
        self.commit("later work")
        b = self.brief(tid)
        b.meta["base"] = self.head()
        rows, _ = c.credited_commits(self.repo, b)
        self.assertEqual([(r["sha"], r["files"]) for r in rows], [(sha, ["b.py"])])

    def test_unavailable_line_history_cannot_poison_or_fabricate_credit_at_the_same_head(self):
        tid, _ = self.step_task()
        self.git("checkout", "-qb", "side")
        sha = self.commit("checklists", trailer=tid)
        self.write("b.py", "VALUE = 2\nEXTRA = 3\n")
        self.git("commit", "-qam", "followup on the same path")
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", "Merge T-0999: batch", "side")
        b = self.brief(tid)
        real = c._git

        def read(root, *args, **kwargs):
            if "blame" in args and "--incremental" in args:
                seen.append(True)
                return broken
            return real(root, *args, **kwargs)

        for broken in (None, "", f"{sha} 1 1 1\nauthor x\n"):
            seen = []
            with self.subTest(reply=broken), mock.patch.dict(c._LANDED, clear=True):
                with mock.patch.object(c, "_git", side_effect=read):
                    self.assertIsNone(c.landed_change(self.repo, b))
                self.assertEqual(seen, [True])
                credit = {}
                self.assertIsNotNone(c.landed_change(self.repo, b, credit=credit))
                self.assertEqual([row["sha"] for row in credit["rows"]], [sha])
                with mock.patch.object(c, "_git", side_effect=AssertionError("repeated a successful query")):
                    self.assertIsNotNone(c.landed_change(self.repo, b))

    def test_a_separator_inside_a_trailer_does_not_hide_a_second_owner(self):
        tid, _ = self.step_task()
        sha = self.commit("Checklists", trailer=f"{tid}\x1eT-0999")
        b = self.brief(tid)
        self.assertEqual(c.credited_commits(self.repo, b), ([], 0))
        b.meta["credit"] = [sha]
        self.assertEqual(c.credited_commits(self.repo, b), ([], 0))

    def test_sha_and_subject_for_the_same_task_count_once(self):
        tid, _ = self.step_task()
        sha = self.commit(f"{tid}: checklists for b.py")
        b = self.brief(tid)
        b.meta["credit"] = [sha]  # the opt-in: the task's meta names the commit by sha
        out = {}
        c.landed_change(self.repo, b, credit=out)
        self.assertEqual([(r["sha"], r["by_sha"]) for r in out["rows"]], [(sha, True)])

    def test_a_commit_the_task_names_by_sha_is_credited(self):
        tid, base = self.step_task()
        sha = self.commit("checklists for b.py")
        b = self.brief(tid)
        view = lambda: cli._own_view(self.p, b, base).credited()
        self.assertEqual(view(), [])
        for raw in ([sha], sha[:10], f"{sha[:10]}, {sha}"):
            b.meta["credit"] = raw
            self.assertEqual([r["sha"] for r in view()], [sha])
        # A warm cache must not remember an opt-in that went away or became ambiguous.
        for raw in (None, sha[:6], sha + "^", [None], {"sha": sha}, 12345678):
            b.meta["credit"] = raw
            self.assertEqual(view(), [])
        b.meta["credit"] = sha[:10]
        git = c._git
        def ambiguous(root, *args, **kwargs):
            if "--disambiguate=" + sha[:10] in args:
                return sha + "\n" + sha[:10] + "0" * 30 + "\n"
            return git(root, *args, **kwargs)
        with mock.patch.object(c, "_git", side_effect=ambiguous):
            self.assertEqual(view(), [])

    def test_explicit_credit_rejects_a_different_task_side_branch_or_merge(self):
        tid, base = self.step_task()
        other = self.commit("T-0999: other task")
        trailer = self.commit("another task", trailer="T-0999")
        self.git("checkout", "-qb", "side")
        side = self.commit("not on trunk")
        self.git("checkout", "-q", self.main)
        for sha in (other, trailer, side):
            res = self.fm("task", "finish", tid, "--credit", sha, "--dry", check=False)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("not eligible", res.stderr)
        self.git("merge", "--no-ff", "-qm", "Merge T-0999: other", "side")
        b = self.brief(tid)
        b.meta["credit"] = [other, trailer, side, self.head()]
        self.assertEqual(c.credited_commits(self.repo, b), ([], 0))

    def test_another_thread_cannot_borrow_a_close_selection(self):
        from concurrent.futures import ThreadPoolExecutor
        tid, base = self.step_task()
        b = self.brief(tid)
        sha = self.commit("checklists")
        with ThreadPoolExecutor(max_workers=1) as pool, c.close_credit(self.repo, tid, (sha,)):
            def selection():
                return cli._own_view(self.p, b, base).credited()

            self.assertEqual(len(selection()), 1)
            self.assertEqual(pool.submit(selection).result(timeout=30), [])
            self.assertEqual(len(selection()), 1)

    def test_a_warm_explicit_selection_is_lost_off_trunk_even_at_the_same_head(self):
        tid, base = self.step_task()
        b = self.brief(tid)
        sha = self.commit("checklists")
        with c.close_credit(self.repo, tid, (sha,)):
            self.assertEqual(len(cli._own_view(self.p, b, base).credited()), 1)
            self.git("checkout", "-qb", "unrelated")
            self.assertEqual(cli._own_view(self.p, b, base).credited(), [])
        self.git("checkout", "-q", self.main)
        self.assertEqual(cli._own_view(self.p, b, base).credited(), [])

    def test_build_needs_explicit_integration_and_an_unambiguous_contained_default(self):
        tid, base = self.step_task()
        self.git("checkout", "-qb", "foreman/build")
        sha = self.commit("ported checklists")
        b = self.brief(tid)
        b.meta["credit"] = [sha]

        def credited():
            return [r["sha"] for r in cli._own_view(self.p, b, base).credited()]

        self.assertEqual(credited(), [])
        c.write_atomic(os.path.join(self.p.dir, "run.integration-branch"), "foreman/build\n")
        self.assertEqual(credited(), [sha])
        self.git("branch", "master", base)
        self.assertEqual(credited(), [])  # no origin/HEAD to tell us which default to use
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        self.assertEqual(credited(), [])  # dangling
        self.git("update-ref", "refs/remotes/origin/main", base)
        self.assertEqual(credited(), [sha])
        self.git("checkout", "-q", self.main)
        self.commit("newer trunk change", rel="a.py")
        self.git("checkout", "-q", "foreman/build")
        self.assertEqual(credited(), [])  # integration is behind main

    def test_explicit_credit_shares_the_cap_with_named_commits(self):
        tid, _ = self.step_task()
        older = self.commit("anonymous")
        named = self.commit(f"{tid}: step 2")
        newest = self.commit("checklists")
        b = self.brief(tid)
        b.meta["credit"] = [older, newest, named]
        with mock.patch.object(c, "CREDIT_CAP", 2):
            rows, left = c.credited_commits(self.repo, b)
            self.assertEqual(([row["sha"] for row in rows], left), ([named, newest], 1))
            self.assertIn("1 more not credited", cli._credit_note(tid, dict(rows=rows, left=left)))

    def test_explicit_credit_survives_sync_and_still_owes_scope(self):
        tid, _ = self.step_task()
        self.other_task_edited("b.py")
        sha = self.commit("checklists")
        b = self.brief(tid)
        b.meta.update(base=sha, credit=[sha])
        touches = cli._task_view(self.p, b)[0]
        self.assertIn("b.py", touches)
        self.assertTrue(cli._scope_gaps(self.p, b, touches))

    def test_finish_credit_records_the_actual_commit_and_keeps_dry_read_only(self):
        tid, _ = self.step_task(scope="b.py")
        self.git("checkout", "-qb", "foreman/build")
        c.write_atomic(os.path.join(self.p.dir, "run.integration-branch"), "foreman/build\n")
        self.other_task_edited("b.py")
        sha = self.commit("checklists")
        self.tick(tid)
        self.fm("task", "evidence", tid, "--step", "1", "--run", "true")
        before = self.brief(tid).section("Log")
        args = ("task", "finish", tid, "--audit", "self", "--run", "true", "--credit", sha[:10])
        self.fm(*args, "--dry", check=False)
        self.assertEqual(self.brief(tid).section("Log"), before)
        self.fm(*args)
        b = self.brief(tid)
        self.assertEqual(b.status, "done")
        self.assertIn(sha[:9] + " (by SHA)", b.section("Log"))
        self.assertIn("b.py", b.section("Files touched"))
        self.assertNotIn("credit", b.meta)
        closes = [e for e in c.ledger_tail(self.p, c.TASK_WINDOW, kinds=("task_done",)) if e.get("task") == tid]
        self.assertEqual([e["data"]["credited"] for e in closes], [[sha]])
        self.assertEqual([e["data"]["credited_by_sha"] for e in closes], [[sha]])

    def test_a_commit_before_base_is_credited(self):  # T-14286: a lane sync moved the base past the task's own commit
        tid, _ = self.step_task()
        self.commit(f"{tid}: checklists for b.py")
        self.commit("Other work for b.py")
        b = self.brief(tid)
        b.meta["base"] = self.head()
        c.save_brief(self.p, b)
        rows, _ = c.credited_commits(self.repo, self.brief(tid))
        self.assertEqual([r["subject"] for r in rows], [f"{tid}: checklists for b.py"])

    def test_creation_boundary_cannot_supply_a_named_or_explicit_credit(self):
        tid, _ = self.step_task()
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z"}):
            old = self.commit(f"{tid}: outside the task window")
        current = self.commit(f"{tid}: new work")
        b = self.brief(tid)
        b.meta["credit"] = [old]
        rows, left = c.credited_commits(self.repo, b)
        self.assertEqual(([r["sha"] for r in rows], left), ([current], 0))

    def test_a_commit_ending_with_the_id_is_credited(self):  # T-14286: "subject (T-N)" names the task wherever the id sits
        tid, _ = self.step_task()
        self.commit(f"Checklists for b.py ({tid})")
        rows, _ = c.credited_commits(self.repo, self.brief(tid))
        self.assertEqual(len(rows), 1)

    def test_a_commit_naming_another_task_is_not_credited(self):
        tid, _ = self.step_task()
        self.other_task_edited("b.py")
        self.commit("T-0999: checklists for b.py")
        self.tick(tid)
        self.assertEqual(len(self.gaps(tid)), 1)

    def test_a_sampo_task_trailer_credits_the_commit(self):
        tid, _ = self.step_task()
        self.other_task_edited("b.py")
        self.commit("Checklists for b.py", trailer=tid)
        self.tick(tid)
        self.assertEqual(self.gaps(tid), [])

    def test_a_commit_naming_two_tasks_is_not_credited(self):
        tid, _ = self.step_task()
        self.other_task_edited("b.py")
        self.commit(f"{tid}: checklists, with T-0999's review")
        self.tick(tid)
        self.assertEqual(len(self.gaps(tid)), 1)

    def test_a_commit_off_trunk_is_not_credited(self):
        tid, base = self.step_task()
        self.other_task_edited("b.py")
        self.git("checkout", "-q", "-b", "side", base)
        self.commit(f"{tid}: checklists on a side branch")
        self.git("checkout", "-q", self.main)  # never merged: not on trunk
        self.tick(tid)
        self.assertEqual(len(self.gaps(tid)), 1)

    def test_the_credit_is_capped_at_the_newest_twenty_and_the_rest_is_counted(self):
        tid, _ = self.step_task()
        commits = [self.commit(f"{tid}: step {i}") for i in range(22)]
        out = self.assertWindow(tid, commits)
        self.assertEqual(out["rows"][-1]["subject"], f"{tid}: step 21")  # newest kept, oldest first

    def test_trailers_keep_the_same_newest_twenty_and_first_parent(self):
        tid, _ = self.step_task()
        commits = [self.commit(f"step {i}", trailer=tid) for i in range(22)]
        self.assertWindow(tid, commits)

    def assertWindow(self, tid, commits):
        out = {}
        landed = c.landed_change(self.repo, self.brief(tid), credit=out)
        self.assertEqual(len(out["rows"]), 20)
        self.assertEqual(out["left"], 2)
        self.assertEqual([row["sha"] for row in out["rows"]], commits[2:])
        self.assertEqual(landed[1], commits[1])
        return out

    def test_a_commit_already_inside_a_landing_is_not_credited_twice(self):
        tid, base = self.step_task("write a.py", "a.py")
        self.git("checkout", "-q", "-b", f"lane-{tid}", base)
        self.write("a.py", "VALUE = 3\n")
        self.git("add", "-A")
        self.git("commit", "-qm", f"{tid}: inner work")
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", f"Merge {tid}: change", f"lane-{tid}")
        out = {}
        landed = c.landed_change(self.repo, self.brief(tid), credit=out)
        self.assertEqual(len(landed[2]), 1)  # the merge alone; its inner commit is that merge's change
        self.assertEqual(out.get("rows", []), [])

    def test_the_close_names_the_commits_it_credited(self):
        self.assertCloseCredit(trailer=False)

    def test_the_close_names_the_commit_with_a_task_trailer(self):
        self.assertCloseCredit(trailer=True)

    def assertCloseCredit(self, trailer):
        tid, _ = self.step_task(scope="b.py")  # in scope, so the close's scope check is not what this tests
        self.other_task_edited("b.py")
        sha = self.commit(f"{tid}: checklists for b.py", trailer=tid if trailer else None)
        self.tick(tid)
        self.fm("task", "evidence", tid, "--step", "1", "--run", "true")
        res = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False)
        out = res.stdout + res.stderr
        self.assertNotIn("has no diff in this task", out)
        self.assertIn(sha[:9], "".join(self.brief(tid).section("Log").splitlines()))
        closes = [e for e in c.ledger_tail(self.p, c.TASK_WINDOW, kinds=("task_done",)) if e.get("task") == tid]
        self.assertEqual([(e.get("data") or {}).get("credited") for e in closes], [[sha]])  # the close record names it


class StepDiffTrunk(Base):
    """T-14286: a task whose lane already merged is judged on its lane's span, which drops the trunk commits credited to
    it (T-13502). The step-diff check must read the credited files too, as the laneless close does, so a ticked step
    whose named file changed only in a 'T-N:' trunk commit is accepted; with no such commit it is still refused."""

    def lane_merged_task(self, step="write b.py"):
        tid = self.fm_json("task", "new", "Checklists", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                           "--step", step, "--scope", "a.py")["id"]
        self.fm("focus", tid)
        base = self.head()
        self.merge(tid, ["a.py"], base)  # the lane merged: its own change is a.py, judged on its span
        b = self.brief(tid)
        b.meta["lane_branch"] = f"lane-{tid}"
        c.save_brief(self.p, b)
        return tid

    def credited_commit(self, tid, rel="b.py"):
        self.write(rel, f"VALUE = 2\n# {tid}\n")
        self.git("add", "-A")
        self.git("commit", "-qm", f"{tid}: checklists for {rel}")

    def tick(self, tid):
        cli.mutate(self.p, tid, lambda b: b.set_section("Steps", "".join(f"{s.n}. [x] {s.text}\n" for s in b.steps())),
                   "test_tick")

    def gaps(self, tid):
        b = self.brief(tid)
        touches, _, _, _ = cli._task_view(self.p, b)  # the lane's span: a.py only
        return cli._step_diff_gaps(self.p, b, touches, cli._credited_files(self.p, b))

    def stacked_landing(self, labels, *, step="write b.py", lane=False):
        tid = self.fm_json("task", "new", "Change files", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                           "--step", step, "--scope", "a.py")["id"]
        self.fm("focus", tid)
        branch = f"lane-{tid}"
        self.git("checkout", "-qb", branch)
        for n, (rel, label) in enumerate(labels):
            self.write(rel, f"VALUE = {n + 2}\n")
            self.git("add", rel)
            self.git("commit", "-qm", label.replace("TASK", tid))
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", f"Merge {tid}: change", branch)
        if lane:
            b = self.brief(tid)
            b.meta["lane_branch"] = branch
            c.save_brief(self.p, b)
        self.tick(tid)
        return tid

    def test_foreign_merge_files_still_owe_scope_and_tests_but_do_not_prove_a_step(self):
        tid = self.stacked_landing([("b.py", "T-0999: other change"), ("a.py", "TASK: own change")])
        b = self.brief(tid)
        view = cli._own_view(self.p, b, b.meta["base"])
        self.assertEqual(view.files, ["a.py", "b.py"])
        self.assertIn("b.py", view.text())
        touches = cli._task_view(self.p, b)[0]
        self.assertIn("b.py", touches)
        self.assertTrue(cli._scope_gaps(self.p, b, touches))
        self.assertEqual(len(self.gaps(tid)), 1)
        for verb, args in (("finish", ["--dry"]), ("done", [])):
            got = self.fm("task", verb, tid, *args, check=False)
            self.assertIn("b.py has no diff in this task", got.stdout + got.stderr)

    def test_mixed_landing_cannot_assign_a_foreign_rewrite_to_a_discarded_side_commit(self):
        # The unchanged first parent's tree can sit outside the task's creation window.
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z"}):
            self.git("commit", "--allow-empty", "-qm", "old base")
        tid, base = self.task()
        self.git("checkout", "-qb", "side")
        self.direct(tid, ["b.py"])
        self.direct(tid, ["c.py"])
        self.git("checkout", "-qb", "combined", base)
        self.git("merge", "--no-ff", "-s", "ours", "-qm", "preserve the old history", "side")
        # Another owner independently writes the same paths. Even an identical object can be reintroduced.
        self.write("c.py", f"VALUE = 1\n# {tid}\n")
        self.direct("T-0999", ["b.py"])
        self.direct(tid, ["a.py"])
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", f"Merge {tid}: batch", "combined")
        b = self.brief(tid)
        b.set_section("Steps", "1. [x] write b.py\n2. [x] write a.py\n3. [x] write c.py\n")
        c.save_brief(self.p, b)
        self.assertEqual(cli._own_view(self.p, b, base).files, ["a.py", "b.py", "c.py"])
        self.assertEqual(cli._credited_files(self.p, b), ({"a.py"}, {"b.py", "c.py"}))
        gaps = self.gaps(tid)
        self.assertEqual(len(gaps), 2)
        self.assertIn("b.py has no diff in this task", gaps[0])
        self.assertIn("c.py has no diff in this task", gaps[1])
        b.meta["base"] = self.head()  # same provenance after a lane sync advances past the named landing
        self.assertEqual(cli._credited_files(self.p, b)[0], {"a.py"})

    def test_mixed_landing_credits_a_surviving_line_and_an_exact_deletion_without_extra_walks(self):
        tid, base = self.task()
        self.git("checkout", "-qb", "combined")
        self.git("rm", "-q", "a.py")
        self.direct(tid, ["b.py"])
        self.git("commit", "--allow-empty", "-qm", f"{tid}: no additional change")
        self.write("b.py", f"VALUE = 1\n# {tid}\nMORE = 2\n")
        self.direct("T-0999", ["other.py"])
        self.git("checkout", "-q", self.main)
        self.git("merge", "--no-ff", "-qm", f"Merge {tid}: batch", "combined")
        landing = self.head()
        paths = {"a.py", "b.py", "other.py"}
        with mock.patch.object(c, "_git", wraps=c._git) as read:
            self.assertEqual(c.landing_step_files(self.repo, tid, landing, base, paths), {"a.py", "b.py"})
        self.assertEqual(sum("blame" in call.args for call in read.call_args_list), 1)
        self.assertLessEqual(read.call_count, 3)

        real = c._git
        for broken, expected in (("blame", {"a.py"}), ("--raw", set())):
            def unreadable(root, *args, **kw):
                if broken in args:
                    return real(root, *args, **kw)[:-1]  # a truncated line or raw delta
                return real(root, *args, **kw)
            with self.subTest(broken=broken), mock.patch.object(c, "_git", side_effect=unreadable):
                self.assertEqual(c.landing_step_files(self.repo, tid, landing, base, paths), expected)

    def test_mixed_subject_or_foreign_trailer_is_not_lane_step_proof(self):
        tid = self.stacked_landing([("b.py", "TASK: also T-0999"), ("shared.py", "TASK: shared\n\nSampo-Task: T-0999"),
                                    ("a.py", "fix\n\nSampo-Task: TASK")], lane=True)
        self.assertEqual(len(self.gaps(tid)), 1)
        b = self.brief(tid)
        b.set_section("Steps", "1. [x] write shared.py\n2. [x] write a.py\n")
        c.save_brief(self.p, b)
        gaps = self.gaps(tid)
        self.assertEqual(len(gaps), 1)
        self.assertIn("shared.py", gaps[0])

    def test_legacy_unlabeled_side_still_counts_without_a_foreign_owner(self):
        tid = self.stacked_landing([("b.py", "ordinary implementation")])
        self.assertEqual(self.gaps(tid), [])

    def linked_close(self, labels):
        tid = self.stacked_landing(labels)
        b = self.brief(tid)
        lane = os.path.join(self.tmp, "lane")
        self.git("worktree", "add", "-q", "-b", "foreman/" + tid, lane, b.meta["base"])
        b.meta.update(lane=lane, lane_branch="foreman/" + tid)
        c.save_brief(self.p, b)
        linked = c.find_project(lane)
        self.assertTrue(linked.lane)
        self.assertEqual(c.main_view(linked).root, self.p.root)
        self.assertNotIn("b.py", cli._task_view(linked, b)[0])
        return linked, b

    def test_linked_lane_close_sees_its_trunk_landing_outside_the_lane_log(self):
        linked, b = self.linked_close([("b.py", "TASK: finished on trunk")])
        self.assertEqual(cli._step_diff_gaps(linked, b, []), [])
        for verb, args in (("finish", ["--dry"]), ("done", [])):
            got = self.fm("task", verb, b.id, *args, cwd=linked.root, check=False)
            output = got.stdout + got.stderr
            self.assertNotIn("has no diff in this task", output)
            self.assertIn("audit", output)
        self.git("checkout", "-qb", "unrelated")
        self.assertEqual(len(cli._step_diff_gaps(linked, b, [])), 1)

    def test_linked_lane_close_needs_readable_committed_evidence(self):
        linked, b = self.linked_close([("b.py", "TASK: finished on trunk")])
        real = c._git

        def unreadable(root, *args, **kwargs):
            if args[:2] == ("log", "-z"):
                return None
            return real(root, *args, **kwargs)

        with mock.patch.object(c, "_git", unreadable):
            self.assertEqual(len(cli._step_diff_gaps(linked, b, [])), 1)
        self.write("pending.py", "VALUE = 3\n")
        b.set_section("Steps", "1. [x] write pending.py\n")
        self.assertEqual(len(cli._step_diff_gaps(linked, b, [])), 1)

    def test_linked_lane_close_rejects_inherited_trunk_work(self):
        linked, b = self.linked_close([("b.py", "T-0999: stacked"), ("a.py", "TASK: own change")])
        for verb, args in (("finish", ["--dry"]), ("done", [])):
            got = self.fm("task", verb, b.id, *args, cwd=linked.root, check=False)
            self.assertIn("b.py has no diff in this task", got.stdout + got.stderr)

    def test_credit_reaches_finish_landed_file_even_when_its_touch_log_is_empty(self):
        tid = self.stacked_landing([("b.py", "work (TASK)")])
        self.other_task_edited("b.py")
        self.assertNotIn("b.py", cli._task_view(self.p, self.brief(tid))[0])
        self.assertEqual(self.gaps(tid), [])
        got = self.fm("task", "finish", tid, "--dry", check=False)
        self.assertNotIn("has no diff in this task", got.stdout + got.stderr)

    def test_credited_trunk_commit_accepts_step(self):
        tid = self.lane_merged_task()
        self.other_task_edited("b.py")
        self.credited_commit(tid)
        self.tick(tid)
        self.assertEqual(self.gaps(tid), [])

    def test_the_lane_merged_close_does_not_refuse_the_credited_step(self):
        tid = self.lane_merged_task()
        self.other_task_edited("b.py")
        self.credited_commit(tid)
        self.tick(tid)
        self.fm("task", "evidence", tid, "--step", "1", "--run", "true")
        res = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False)
        self.assertNotIn("has no diff in this task", res.stdout + res.stderr)

    def test_uncredited_step_still_refused(self):
        tid = self.lane_merged_task()
        self.tick(tid)  # b.py has no diff in this task: no trunk commit names it
        self.assertEqual(len(self.gaps(tid)), 1)

    def test_a_reverted_landing_is_no_proof_until_it_is_reapplied(self):  # T-14361: a revert names the work it undoes
        tid = self.stacked_landing([("b.py", "TASK: change b")])
        self.assertEqual(self.gaps(tid), [])
        self.git("revert", "-m", "1", "--no-edit", "HEAD")  # 'Revert "Merge T-N: change"' on trunk
        self.assertEqual(len(self.gaps(tid)), 1, "the reverted landing no longer changes b.py")
        self.git("revert", "--no-edit", "HEAD")  # the revert of the revert is the reapply
        self.assertEqual(self.gaps(tid), [], "after the reapply the landing counts again")
        self.git("revert", "--no-edit", "HEAD")
        self.assertEqual(len(self.gaps(tid)), 1, "the reapply was reverted: b.py is unchanged again")
        self.git("revert", "--no-edit", "HEAD")
        self.assertEqual(self.gaps(tid), [], "and reapplied once more")

    def test_an_undone_revert_or_reapply_has_no_say(self):  # T-14361: both titles git gives a revert of a revert
        tid = self.stacked_landing([("b.py", "TASK: change b")])
        merged = self.git("log", "-1", "--format=%s").strip()
        base = self.git("rev-parse", "HEAD").strip()
        old = (f'Revert "{merged}"', f'Revert "Revert "{merged}""', f'Revert "Revert "Revert "{merged}"""')
        new = (f'Revert "{merged}"', f'Reapply "{merged}"', f'Revert "Reapply "{merged}""', f'Reapply "Reapply "{merged}""')
        for history in (old, new):
            self.git("reset", "-q", "--hard", base)
            for n, subject in enumerate(history, 1):
                self.git("checkout", f"{base}^" if n % 2 else base, "--", "b.py")
                self.git("commit", "-qm", subject)
                self.assertEqual(len(self.gaps(tid)), n % 2, subject)

    def test_a_reapplied_merge_is_credited_to_its_own_task_whatever_its_title_mentions(self):  # T-14743: kith T-1671
        tid = self.lane_merged_task()

        def credit(subject):
            self.write("b.py", f"VALUE = {len(subject)}\n# {subject}\n")
            self.git("add", "-A")
            self.git("commit", "-qm", subject)
            return subject in [row["subject"] for row in c.credited_commits(self.repo, self.brief(tid))[0]]
        self.assertTrue(credit(f'Reapply "Merge {tid}: a node cut off (T-0999 review, HIGH) keeps a…"'))
        self.assertFalse(credit(f'Reapply "Merge T-0999: a node cut off ({tid} review)"'), "another task's merge")
        self.assertFalse(credit(f"{tid}: with T-0999's part"), "a plain commit of two tasks is still neither's")

    def test_a_credited_commit_whose_reapply_was_reverted_is_no_credit(self):  # T-14361
        tid = self.lane_merged_task()
        self.credited_commit(tid)
        mine = self.git("log", "-1", "--format=%s").strip()

        def credit():
            return [row["subject"] for row in c.credited_commits(self.repo, self.brief(tid))[0]]
        self.assertIn(mine, credit())
        for subject, live in ((f'Revert "{mine}"', False), (f'Reapply "{mine}"', True), (f'Revert "Reapply "{mine}""', False),
                              (f'Reapply "Reapply "{mine}""', True)):
            self.git("commit", "-q", "--allow-empty", "-m", subject)
            self.assertEqual(mine in credit(), live, (subject, credit()))

    def other_task_edited(self, rel, tid="T-0999"):
        c.log_event(self.p, "touched", task=tid, data={"file": os.path.join(self.repo, rel)})


if __name__ == "__main__":
    unittest.main()
