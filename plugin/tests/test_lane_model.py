"""T-14952 (a): a bounded state model of one lane through the merge train, searched in full (sampo.rules_check.explore).

The protocol: a lane's tip is accepted (stamp accepted), merged into trunk (the trunk write), stamped merged (the stamp
write), and a red gate reverts it on trunk (stamp red) or a hold parks it (stamp held); a resume makes a new tip, and
`lane rm` drops a lane's branch once its work is on trunk. Every merge is two writes, trunk then stamp, so a crash can land
between them: the in-memory step is lost and what is durable is the trunk history, the lane branches and the stamp. The
recovery step (reconcile) reads trunk, as lanes.landed does, and only then decides whether the lane needs its merge again.

The properties, checked on every reachable state, for every interleaving with crashes:
  - work is never lost: every tip the lane had is on a lane branch, or it reached trunk (git keeps a reverted commit in
    trunk's history, so a revert alone does not lose it)
  - never landed twice: between two reverts a tip is merged onto trunk at most once
  - the stamp tells the truth: merged means its tip is on trunk now, red means it is not

The model is the protocol the code's docstrings state (lanes.landed, train's merge and red handling), not a run of the
code. TestLandedBinding checks the one decision the model leans on, lanes.landed, on real git, and the reopen a revert
runs, so a reverted lane cannot read as landed. A variant of the protocol with one safety step removed must be caught:
that is the proof the search can fail.
"""
import os
import shutil
import subprocess
import tempfile
import types
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path, as the other test modules do)
from sampo import rules_check as rc

MAX_TIPS = 2  # tips a lane gets in the model: a first accept and one resume is the case that matters
NONE, ACCEPTED, HELD, MERGED, RED = "none", "accepted", "held", "merged", "red"


def on_trunk(main, tip):
    """A tip is on trunk now when its last event on trunk is a merge (a revert after it takes it off again)."""
    last = None
    for kind, t in main:
        if t == tip:
            last = kind
    return last == "m"


def in_history(main, tip):
    """A tip reached trunk at some point: git keeps its commits in trunk's history after a revert."""
    return any(kind == "m" and t == tip for kind, t in main)


def _state(tip=0, stamp=NONE, main=(), branches=frozenset(), half=False, made=0):
    return (tip, stamp, main, branches, half, made)


def steps(state, unsafe=frozenset()):
    """(label, next state) for each step the protocol may take from state. unsafe names protocol safety steps a variant
    removes; the real model passes none of them."""
    tip, stamp, main, branches, half, made = state
    # the merge is written only for a tip trunk does not hold yet; the variant without reconcile writes it again
    if stamp == ACCEPTED and not half and (not on_trunk(main, tip) or "reconcile" in unsafe):
        yield "merge: trunk takes tip %d" % tip, _state(tip, stamp, main + (("m", tip),), branches, True, made)
    if half:
        yield "stamp merged", _state(tip, MERGED, main, branches, False, made)
        yield "crash between trunk write and stamp", _state(tip, ACCEPTED, main, branches, False, made)
    if stamp == ACCEPTED and not half and "reconcile" not in unsafe and on_trunk(main, tip):
        yield "reconcile: tip %d is on trunk, so stamp merged" % tip, _state(tip, MERGED, main, branches, False, made)
    if tip and stamp == NONE:
        yield "accept tip %d" % tip, _state(tip, ACCEPTED, main, branches, half, made)
    if stamp == ACCEPTED and not half:
        yield "hold tip %d" % tip, _state(tip, HELD, main, branches, half, made)
    if stamp == MERGED:
        yield "gate red: revert tip %d on trunk" % tip, _state(tip, RED, main + (("r", tip),), branches, half, made)
    if stamp in (HELD, RED) and made < MAX_TIPS:
        new = made + 1
        yield "resume: new tip %d" % new, _state(new, ACCEPTED, main, branches | {new}, half, new)
    if not tip and made < MAX_TIPS:
        new = made + 1
        yield "builder commits tip %d" % new, _state(new, NONE, main, branches | {new}, half, new)
    # lane rm keeps a branch until its work is on trunk; the variant removes it for unmerged work too
    for t in sorted(branches):
        if on_trunk(main, t) or "rm_unmerged" in unsafe:
            yield "lane rm: drop tip %d's branch" % t, _state(tip, stamp, main, branches - {t}, half, made)


def invariants(state):
    tip, stamp, main, branches, half, made = state
    for t in range(1, made + 1):
        if t not in branches and not in_history(main, t):
            return f"work lost: tip {t} has no branch and never reached trunk"
        open_merges = 0
        for kind, u in main:
            if u == t:
                open_merges = open_merges + 1 if kind == "m" else 0
                if open_merges > 1:
                    return f"landed twice: tip {t} merged onto trunk twice without a revert between"
    if stamp == MERGED and not on_trunk(main, tip):
        return f"stamp says merged but tip {tip} is not on trunk"
    if stamp == RED and on_trunk(main, tip):
        return f"stamp says red but tip {tip} is still on trunk"
    return None


def search(unsafe=frozenset()):
    return rc.explore(_state(tip=0, stamp=NONE, made=0), lambda s: steps(s, unsafe), invariants)


class LaneTrainModel(unittest.TestCase):
    def test_no_reachable_interleaving_loses_or_double_lands_work(self):
        res = search()
        self.assertIsNone(res, rc.format_trace(res))

    def test_the_search_reaches_the_crash_resume_and_revert_states(self):
        seen = set()

        def probe(state):
            seen.update(label.split(":")[0] for label, _ in steps(state))
            return None
        self.assertIsNone(rc.explore(_state(tip=0, stamp=NONE, made=0), lambda s: steps(s), probe))
        for kind in ("merge", "crash between trunk write and stamp", "reconcile", "gate red", "resume", "hold",
                     "lane rm"):
            self.assertTrue(any(s.startswith(kind) for s in seen), kind)

    def test_a_merge_written_again_after_a_crash_is_caught(self):
        # the variant: no reconcile, so after a crash the lane is merged again, as if trunk were not read
        res = search(unsafe=frozenset({"reconcile"}))
        self.assertIsNotNone(res, "the model must catch a double land after a crash")
        self.assertIn("landed twice", res["message"])
        self.assertIn("crash between trunk write and stamp", res["trace"])

    def test_removing_an_unmerged_lane_branch_is_caught(self):
        res = search(unsafe=frozenset({"rm_unmerged"}))
        self.assertIsNotNone(res)
        self.assertIn("work lost", res["message"])
        self.assertIn("lane rm: drop tip 1's branch", res["trace"])

    def test_the_model_stays_under_the_state_bound(self):
        count = []
        rc.explore(_state(tip=0, stamp=NONE, made=0), lambda s: steps(s), lambda s: count.append(s) and None)
        self.assertLess(len(count), rc.MAX_STATES)


def _git(root, *args):
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True,
                          env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})


class TestLandedBinding(unittest.TestCase):
    """lanes.landed decides "on trunk" as the model does, on real git: a merged tip is landed, a reverted one is not,
    and the reopen that a red revert runs leaves it so (before T-14952 it left reviewed_tip, and a reverted lane read as
    landed: its tip is still an ancestor of trunk's HEAD after git revert)."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="lane-model-")
        self.addCleanup(shutil.rmtree, self.root, True)
        _git(self.root, "init", "-q", "-b", "main")
        with open(os.path.join(self.root, "f.txt"), "w") as f:
            f.write("base\n")
        _git(self.root, "add", "f.txt")
        _git(self.root, "commit", "-qm", "base")
        _git(self.root, "checkout", "-qb", "foreman/T-1")
        with open(os.path.join(self.root, "f.txt"), "a") as f:
            f.write("lane\n")
        _git(self.root, "commit", "-qam", "lane work")
        self.tip = _git(self.root, "rev-parse", "HEAD").stdout.strip()
        _git(self.root, "checkout", "-q", "main")

    def _landed(self, meta):
        from sampo import lanes

        class B:
            id = "T-1"

            def __init__(self, meta):
                self.meta = meta
        return lanes.landed(self.root, B(meta))

    def test_accepted_and_not_on_trunk_is_not_landed(self):
        self.assertFalse(self._landed({"reviewed_tip": self.tip}))

    def test_merged_on_trunk_is_landed(self):
        _git(self.root, "merge", "-q", "--no-edit", "foreman/T-1")
        self.assertTrue(self._landed({"reviewed_tip": self.tip}))

    def test_the_reopen_a_revert_runs_leaves_the_reverted_tip_not_landed(self):
        from sampo import lanes
        _git(self.root, "merge", "-q", "--no-edit", "foreman/T-1")
        merge = _git(self.root, "rev-parse", "HEAD").stdout.strip()
        _git(self.root, "revert", "--no-edit", "-m", "1", merge)
        self.assertTrue(self._landed({"reviewed_tip": self.tip}), "the premise: git revert keeps the tip an ancestor")

        class Brief:  # the task as the merge left it: done, its lane stamped merged and reviewed at the lane's tip
            id = "T-1"
            status = "done"

            def __init__(self, tip):
                self.meta = {"reviewed_tip": tip, "lane_stop": "merged 2026-12-21T00:00:00Z"}
                self.log = []

            def append_log(self, line):
                self.log.append(line)
        brief = Brief(self.tip)

        def mutate(p, tid, fn, *a, **k):
            fn(brief)
            return None, True
        with mock.patch.object(lanes, "pm_records", return_value={merge: {"task": "T-1"}}), \
                mock.patch.object(lanes, "_pm_landed_since", return_value=False), \
                mock.patch.object(lanes.c, "find_brief", return_value=brief), \
                mock.patch("sampo.cli.mutate", side_effect=mutate):
            reopened = lanes._pm_reopen(types.SimpleNamespace(root=self.root), self.root, merge, "red gate")
        self.assertTrue(reopened)
        self.assertEqual(brief.meta["status"], "planned")
        self.assertFalse(self._landed(brief.meta), "a reverted lane must not read as landed")


if __name__ == "__main__":
    unittest.main()
