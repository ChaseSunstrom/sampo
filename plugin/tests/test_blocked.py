"""T-12687: blocks the runner wrote itself are re-checked. A block whose reason the runner wrote ('fm run: ...') is freed
by the review once its cause is gone, read without a model: its named tasks are done or on trunk, or its brief's base is
on trunk (a refused start), or its lane has a commit since the block (no progress). A still-held one stays blocked. The
review and `sampo blocked` report the counts by reason. The model is replaced by a stub: blocked._ask is the one place a
model is asked."""
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import blocked
from sampo import core as c
from test_blocked_review import LATER, Stub, T0

START = "fm run: its lane start was refused: diverged from the brief's base"
NOPROG = "fm run: no progress in its lane (exit 1)"
NOT_ON_TRUNK = "a" * 40  # a base no commit of this repo has: the refusal still holds


class BlockedRecheck(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        for t in ("Build the parser", "Wire the parser in", "Ship the docs"):
            self.fm("task", "new", t, "--type", "FEATURE", "--tier", "S", "--ac", "works :: true", "--step", "do it")
        self.p = c.find_project(self.repo)
        self.head = c._git(self.repo, "rev-parse", "HEAD", proc=True).stdout.strip()

    def block(self, tid, reason, at=T0):
        # the runner's own block (serve._fm sets FOREMAN_RUN_BLOCK; a typed 'fm run:' reason is kept as 'user: ...')
        self.fm("task", "block", tid, reason, env={"FOREMAN_NOW": at, "FOREMAN_RUN_BLOCK": "1"})

    def review(self, stub=None, now=LATER, **kw):
        with mock.patch.object(blocked, "_ask", stub or Stub()), mock.patch.dict(os.environ, {"FOREMAN_NOW": now}):
            return blocked.review(self.p, **kw)

    def status(self, tid):
        return c.find_brief(self.p, tid).status

    def set_base(self, tid, sha):
        from sampo import cli
        cli.mutate(self.p, tid, lambda b: b.meta.__setitem__("base", sha), "task_set", {"base": sha})

    def test_machine_recheck_frees_a_refused_start_whose_base_is_on_trunk(self):
        self.set_base("T-0001", self.head)  # the brief's base is HEAD: on trunk, so the refused start's cause is gone
        self.block("T-0001", START)
        stub = Stub()
        res = self.review(stub)
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0001"])
        self.assertIn("machine cause cleared", res["freed"][0]["why"])
        self.assertEqual(self.status("T-0001"), "planned")
        self.assertEqual(stub.asked, [])  # freed without a model question

    def test_landed_depends_frees_a_runner_block_without_a_model(self):
        self.fm("task", "set", "T-0002", "depends_on+=T-0001")
        self.block("T-0002", START + " T-0001")  # the block names the task it waited on
        self.fm("task", "drop", "T-0001", "done elsewhere")
        stub = Stub(holds="real")  # would keep it if asked
        res = self.review(stub)
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0002"])
        self.assertEqual(self.status("T-0002"), "planned")
        self.assertEqual(stub.asked, [])

    def test_a_runner_block_that_names_no_dependency_is_not_freed_by_the_dependency(self):  # T-12687 review
        self.fm("task", "set", "T-0002", "depends_on+=T-0001")
        self.block("T-0002", START)  # no task named: a dropped dependency says nothing of this block's cause
        self.fm("task", "drop", "T-0001", "done elsewhere")
        res = self.review(Stub(holds="real"))
        self.assertEqual(res["freed"], [])
        self.assertEqual(self.status("T-0002"), "blocked")

    def test_a_plan_gap_is_not_freed_by_a_base_that_is_on_trunk(self):  # T-12687 review: the refusal names no base
        self.set_base("T-0001", self.head)
        self.block("T-0001", "fm run: its lane start was refused: the plan has no criterion for step 2")
        res = self.review(Stub(holds="real"))
        self.assertEqual(res["freed"], [])
        self.assertEqual(self.status("T-0001"), "blocked")

    def test_still_held_machine_block_stays_blocked(self):
        self.set_base("T-0001", NOT_ON_TRUNK)
        self.block("T-0001", START)
        stub = Stub(holds=None)  # no model answer: the block is kept
        res = self.review(stub)
        self.assertEqual(res["freed"], [])
        self.assertIn("T-0001", res["kept"])
        self.assertEqual(self.status("T-0001"), "blocked")

    def test_machine_recheck_frees_a_block_whose_lane_is_on_trunk(self):
        from sampo import cli
        c._git(self.repo, "branch", "foreman/T-0001", self.head, proc=True)  # the lane's branch, its work on trunk
        cli.mutate(self.p, "T-0001", lambda b: b.meta.__setitem__("lane_stop", "merged 2026-11-01T00:00:00Z"), "lane_stop", {})
        self.block("T-0001", NOPROG)
        stub = Stub(holds=None)
        res = self.review(stub)
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0001"])
        self.assertIn("its work is on trunk", res["freed"][0]["why"])
        self.assertEqual(stub.asked, [])

    def test_machine_recheck_frees_a_no_progress_block_once_its_lane_has_a_commit(self):
        tree = c._git(self.repo, "rev-parse", "HEAD^{tree}", proc=True).stdout.strip()
        sha = c._git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit-tree", tree, "-p", self.head,
                     "-m", "T-0002 work", proc=True).stdout.strip()
        c._git(self.repo, "branch", "foreman/T-0002", sha, proc=True)  # a commit of its own, newer than the block
        self.block("T-0002", NOPROG)
        res = self.review(Stub(holds=None))
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0002"])
        self.assertIn("its lane has a commit since the block", res["freed"][0]["why"])

    def test_machine_recheck_frees_a_conflict_park_whose_lane_moved_on(self):
        from sampo import cli
        c._git(self.repo, "branch", "foreman/T-0001", self.head, proc=True)  # the lane's branch, past the tip its verdict judged
        cli.mutate(self.p, "T-0001", lambda b: b.meta.__setitem__("lane_stop_tip", "b" * 40), "lane_stop", {})
        self.block("T-0001", "fm run: merge conflict park, the lane has moved on since (exit 1)")
        res = self.review(Stub(holds=None))
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0001"])
        self.assertIn("moved on since its merge conflict", res["freed"][0]["why"])

    def test_still_held_a_typed_fm_run_reason_is_a_persons_block(self):
        self.set_base("T-0001", self.head)  # the cause would clear, if this were the runner's block
        self.fm("task", "block", "T-0001", START, env={"FOREMAN_NOW": T0})  # typed: kept as 'user: fm run: ...'
        stub = Stub(holds=None)
        res = self.review(stub)
        self.assertEqual(res["freed"], [])
        self.assertEqual(self.status("T-0001"), "blocked")

    def test_still_held_when_its_depends_on_is_open(self):
        self.fm("task", "set", "T-0002", "depends_on+=T-0001")
        self.block("T-0002", NOPROG)
        stub = Stub(holds=None)
        res = self.review(stub)
        self.assertEqual(res["freed"], [])
        self.assertEqual(self.status("T-0002"), "blocked")

    def test_reason_counts_by_runner_class(self):
        self.block("T-0001", START)
        self.block("T-0002", NOPROG)
        self.block("T-0003", "waits for a decision from the user on the parser API")
        rows = blocked.blocked_items(self.p)
        self.assertEqual(blocked.reason_counts(rows), {"start_refused": 1, "no_progress": 1, "other": 1})
        res = self.review(Stub(holds=None), apply=False)
        self.assertEqual(res["counts"], {"start_refused": 1, "no_progress": 1, "other": 1})
        self.assertIn("start refused 1", blocked._render(res, "Would free"))
