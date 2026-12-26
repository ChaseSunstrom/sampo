"""T-10646: a red in a LOAD_SENSITIVE repo-shape class gets one rerun, alone on an idle slot, before its lane is parked. A
class that passes alone on the very tree that was red parks no lane and goes into the flake ledger as a load flake; one that
stays red, or gives no verdict, keeps the lane parked. Rule classes are never rerun. The cull event carries the first
result, the rerun's and the host's load per CPU."""
# map-links: plugin/lib/sampo/train.py
import contextlib
import json
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import train

LOAD = "test_fast_equiv.Passthrough"
RULE = "test_run.ClosureReuse"
Verdict = train.ShapeVerdict


def red_on(lane, names=LOAD):
    """A shape run that is red on `names` whenever `lane` is in the subset."""
    return lambda sel, fresh=False: Verdict("red", names, 1.0) if lane in sel else Verdict("green", "", 1.0)


class LoadRerun(unittest.TestCase):
    def cull(self, ids, shape, verdict="green", **kw):
        """(the parks, the reruns asked for, the rows logged); `verdict` answers each rerun, a function of its lanes too."""
        asked, loads = [], []

        def rerun(sel, k):
            asked.append((tuple(sel), k))
            return Verdict(verdict(sel) if callable(verdict) else verdict, "", 1.0)
        with mock.patch.object(c, "wait_for_load", return_value=False), mock.patch.object(c, "host_load", return_value=(3.0, 4)):
            got = train._shape_cull(ids, shape, load_rerun=rerun, loads=loads, **{"own": (), **kw})
        return got, asked, loads

    def test_a_class_red_under_load_that_passes_alone_parks_no_lane(self):
        got, asked, loads = self.cull(["a", "b", "c"], red_on("b"))
        self.assertEqual(got, {})
        self.assertEqual(asked, [(("a", "b"), LOAD), (("a", "b", "c"), LOAD)],
                         "the tree that was red, then the whole batch: it lands with no other run")
        self.assertEqual({k: loads[0][k] for k in ("class", "lanes", "tree", "first", "rerun", "load", "load_after")},
                         {"class": LOAD, "lanes": ["b"], "tree": ["a", "b"], "first": "red", "rerun": "green", "load": 0.75,
                          "load_after": 0.75})

    def test_a_class_that_stays_red_or_gives_no_verdict_keeps_the_lane_parked(self):
        for verdict in ("red", "cut"):
            got, asked, loads = self.cull(["a", "b", "c"], red_on("b"), verdict)
            self.assertEqual({i: names for i, (_, names) in got.items()}, {"b": LOAD}, verdict)
            self.assertEqual((asked, loads[0]["first"], loads[0]["rerun"]), ([(("a", "b"), LOAD)], "red", verdict))

    def test_a_rule_class_is_never_rerun(self):
        got, asked, loads = self.cull(["a", "b", "c"], red_on("b", RULE))
        self.assertEqual((list(got), asked, loads), (["b"], [], []))
        self.assertFalse({"test_run.EnvClassified", "test_rename_aliases.RenameAliases", RULE} & set(train.LOAD_SENSITIVE))
        got, asked, _ = self.cull(["a", "b"], red_on("b", f"{LOAD}, {RULE}"))
        self.assertEqual((got["b"][1], asked), (RULE, [(("a", "b"), LOAD)]), "only the load class leaves the park")

    def test_a_red_that_needs_two_lanes_is_run_with_both(self):
        pair = lambda sel, fresh=False: Verdict("red" if {"a", "c"} <= set(sel) else "green", LOAD, 1.0)  # noqa: E731
        got, asked, loads = self.cull(["a", "b", "c"], pair, lambda sel: pair(sel).verdict)
        self.assertEqual((sorted(got), asked, loads[0]["lanes"]), (["a", "c"], [(("a", "b", "c"), LOAD)], ["a", "c"]))

    def test_a_green_smaller_tree_does_not_speak_for_the_whole_batch(self):
        got, _, _ = self.cull(["a", "b", "c"], red_on("b"), lambda sel: "red" if "c" in sel else "green")
        self.assertEqual({i: names for i, (_, names) in got.items()}, {"b": LOAD})

    def test_a_pair_red_on_a_rule_class_beside_the_load_red_keeps_the_park(self):
        def shape(sel, fresh=False):
            ran.append((tuple(sel), fresh))
            names = [LOAD] * ("a" in sel) + [RULE] * ({"a", "b"} <= set(sel) and pair)
            return Verdict("red" if names else "green", ", ".join(names), 1.0)
        for pair in (True, False):
            ran = []
            got, _, _ = self.cull(["a", "b"], shape, alone=lambda i: shape([i]))
            self.assertEqual(list(got), ["a"] if pair else [], "only the load class was run again; the rule class is red still")
            self.assertEqual((("a", "b"), True) in ran, pair, "one fresh run of the whole batch, when a class is owed one")

    def test_a_whole_batch_run_with_no_verdict_or_a_spent_search_keeps_the_park(self):
        def shape(sel, fresh=False):
            if len(sel) < 2:
                return Verdict("green", "", 1.0)
            return Verdict("cut", "", 1.0) if fresh else Verdict("red", f"{LOAD}, {RULE}", 1.0)
        got, _, _ = self.cull(["a", "b"], shape, alone=lambda i: Verdict("red" if i == "a" else "green", LOAD, 1.0))
        self.assertEqual(list(got), ["a"])
        self.assertTrue(train._whole_red(["a"], lambda sel, fresh=False: Verdict("red" if not fresh else "green", RULE), set(), True))

    def test_the_lane_that_changed_the_class_itself_is_not_rerun_and_a_spent_search_runs_nothing(self):
        got, asked, _ = self.cull(["a", "b"], red_on("b"), own_sel=lambda sel: ["test_fast_equiv"] if "b" in sel else [])
        self.assertEqual((list(got), asked), (["b"], []))
        parked = {"b": (f"why ({LOAD})", LOAD)}
        train._load_rerun(parked, None, [], {"b": ("b",)}, ["a", "b"], spent=lambda: True)
        self.assertEqual(list(parked), ["b"])

    def test_a_lane_red_in_the_alone_probe_is_rerun_alone(self):
        _, asked, _ = self.cull(["a", "b"], red_on("b"), "red", alone=lambda i: red_on("b")([i]))
        self.assertEqual(asked, [(("b",), LOAD)])

    def test_the_rerun_merges_the_red_trees_lanes_and_runs_the_one_class(self):
        """On the bare base a lane's real break would pass, so the lanes are merged first."""
        for merged, want in (("m", "red"), (None, "cut")):
            calls = []
            with mock.patch.multiple(train, verify_scratch=mock.Mock(return_value="/nonexistent/x-tree"),
                                     _git=mock.Mock(return_value=mock.Mock(returncode=0)), _shape_tree=mock.Mock(return_value=True),
                                     _merge_in=lambda *a: calls.append(("merge", a[1], a[2])) or merged,
                                     _shape_run=lambda wt, wall, k, **kw: calls.append(("run", k)) or ("red", k),
                                     _step_sink=lambda p: contextlib.nullcontext(),
                                     _shape_step=lambda *a: contextlib.nullcontext()), \
                    mock.patch.object(c, "scratch_release"):
                v = train._alone_class_run(None, "main", "base1", LOAD, [("B1", "T1"), ("B2", "T2")])
            self.assertEqual(v.verdict, want)
            self.assertEqual(calls, [("merge", "B1", "T1"), ("merge", "B2", "T2"), ("run", LOAD)] if merged else [("merge", "B1", "T1")])


class LoadLedger(ForemanTestCase):
    def test_a_load_flake_is_on_the_ledger_and_excuses_no_later_red(self):
        self.fm("init")
        p = c.find_project(self.repo, create=False)
        path = os.path.join(p.dir, "flakes.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write("[]")  # a damaged ledger is replaced
        for _ in range(3):  # three times is a known flake for any other test
            train._tag_load_flaky(p, LOAD, 0.75)
        with open(path, encoding="utf-8") as f:
            row = json.load(f)["flaky"][LOAD]
        self.assertEqual((row["fails"], row["passes"], row["load"], row["load_per_cpu"]), (3, 3, True, 0.75))
        self.assertNotIn(LOAD, train._flaky_classes(p))

    def test_the_cull_event_carries_the_reruns(self):
        rows = [{"class": LOAD, "first": "red", "rerun": "red", "load": 0.75}]
        with mock.patch.object(c, "log_event") as log:
            train._log_shape_cull(None, {"T-1": ["x.py"]}, [], [LOAD], 1, "/nonexistent", rows)
            train._log_shape_cull(None, {"T-1": ["x.py"]}, [], [RULE], 1, "/nonexistent")
        self.assertEqual([x.kwargs["data"].get("reruns") for x in log.call_args_list], [rows, None])


if __name__ == "__main__":
    unittest.main()
