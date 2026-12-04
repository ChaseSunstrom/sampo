"""T-5334 (slice of T-4339, Depth): a candidate setup is graded by trial spans of real rounds. On a fixture project with fake
tower exam lines and live spans, results gives each setup only the scenarios closed by runs graded inside its own spans (the
train split; a scenario counts when every graded line of its run closed it); a setup never live is pending. The runner goes
through levelcache.run, so no setup and scenario pair is graded twice across rounds or processes. next names an untried
candidate first and none once all are graded."""
# map-links: plugin/lib/sampo/kalevala_trials.py
import json
import os

from helpers import CLEAN_READER, ForemanTestCase
from sampo import core as c
from sampo import kalevala
from sampo import kalevala_setups as ks
from sampo import kalevala_trials as kt
from sampo import levelcache as lc
from sampo import rune


def setUpModule():
    os.environ["PATH"] = CLEAN_READER + os.pathsep + os.environ["PATH"]


def tearDownModule():
    os.environ["PATH"] = os.environ["PATH"].replace(CLEAN_READER + os.pathsep, "", 1)


def T(n):
    return f"2026-12-01T00:00:{n:02d}Z"


class Trials(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        path = os.path.join(self.tmp, "gen0.md")
        with open(path, "w") as f:
            f.write("placeholder root charter\n")
        self.fm("genesis", "init", "--file", path)
        self.fm("kalevala", "start", "--depth", "3")
        self.p = c.find_project(self.repo, create=False)
        self.towers = sorted(kalevala.load(self.p)["towers"])
        self.t = self.towers[0]
        self.A = ks.make({"k": 3}, parent=ks.make({})["id"])
        self.B = ks.make({"k": 5}, parent=ks.make({})["id"])
        self.base = ks.make({})

    def grade(self, run, closed, at, tower=None, split="train", holdout=()):
        """One fake exam line of a tower's run, as fm exam grade writes it."""
        rune.set_tower(tower or self.t)
        try:
            os.makedirs(rune.home(self.p), exist_ok=True)
            with open(os.path.join(rune.home(self.p), "exam.jsonl"), "a") as f:
                x = {"agent": "foreman", "run": run, "model": "sonnet", "split": split,
                     "closed": {"train": list(closed), "holdout": list(holdout)}}
                if at:
                    x["at"] = at
                f.write(json.dumps(x) + "\n")
        finally:
            rune.set_tower(None)

    def live(self, level, setup, at):
        """One live span begins: a row as adopt writes it, with the time given."""
        os.makedirs(kalevala.home(self.p), exist_ok=True)
        with open(ks._path(self.p), "a") as f:
            f.write(json.dumps({"level": level, "setup": setup, "at": at, "act": "a1", "undo": False, "reason": "t"}) + "\n")

    def two_spans(self):
        self.live(2, self.A, T(3))
        self.live(2, self.B, T(7))

    def test_each_setup_gets_only_the_scenarios_closed_inside_its_own_spans(self):
        self.two_spans()
        self.grade("r0", ["s1"], T(1))            # before A: the defaults' span
        self.grade("r1", ["s1", "s2"], T(4))      # inside A
        self.grade("r2", ["s2", "s3"], T(5))      # inside A
        self.grade("r3", ["s9"], T(8))            # inside B
        got = kt.results(self.p, 2, [self.A, self.B])
        t = self.t
        self.assertEqual(got[self.A["id"]]["closed"], [f"{t}/s1", f"{t}/s2", f"{t}/s3"])
        self.assertEqual(got[self.A["id"]]["runs"], 2)
        self.assertEqual(got[self.B["id"]]["closed"], [f"{t}/s9"])
        self.assertEqual(got[self.base["id"]]["closed"], [f"{t}/s1"], "the defaults were live before the first adoption")
        self.assertFalse(got[self.A["id"]]["pending"])

    def test_a_scenario_counts_only_when_every_graded_line_of_its_run_closed_it(self):
        self.two_spans()
        self.grade("r1", ["s1", "s2"], T(4))
        self.grade("r1", ["s2"], T(4))  # a second graded line of the same run: s1 did not hold on it
        self.assertEqual(kt.results(self.p, 2, [self.A])[self.A["id"]]["closed"], [f"{self.t}/s2"])

    def test_holdout_lines_and_lines_without_a_time_never_count(self):
        self.two_spans()
        self.grade("r1", ["s1"], T(4), split="holdout")
        self.grade("r2", ["s2"], None)
        got = kt.results(self.p, 2, [self.A])[self.A["id"]]
        self.assertEqual((got["closed"], got["runs"], got["pending"]), ([], 0, True))

    def test_a_setup_never_live_is_pending_and_a_live_one_with_no_graded_run_too(self):
        self.two_spans()
        self.grade("r1", ["s1"], T(4))
        other = ks.make({"k": 6}, parent=self.base["id"])
        got = kt.results(self.p, 2, [self.A, self.B, other])
        self.assertTrue(got[other["id"]]["pending"])
        self.assertEqual(got[other["id"]]["closed"], [])
        self.assertTrue(got[self.B["id"]]["pending"], "live from T7 and no run graded since")
        self.assertFalse(got[self.A["id"]]["pending"])

    def test_a_tower_never_leaks_its_scenarios_into_another(self):
        self.two_spans()
        self.grade("r1", ["s1"], T(4), tower=self.towers[0])
        self.grade("r1", ["s1"], T(4), tower=self.towers[1])
        got = kt.results(self.p, 2, [self.A])[self.A["id"]]
        self.assertEqual(got["closed"], sorted(f"{t}/s1" for t in self.towers[:2]))

    def test_another_levels_spans_do_not_grade_this_level(self):
        self.live(3, self.A, T(3))
        self.grade("r1", ["s1"], T(4))
        got = kt.results(self.p, 2, [self.A])
        self.assertTrue(got[self.A["id"]]["pending"])

    def test_the_default_setup_is_live_throughout_when_nothing_was_adopted(self):
        self.grade("r1", ["s1"], T(4))
        got = kt.results(self.p, 2, [])
        self.assertEqual(got[self.base["id"]]["closed"], [f"{self.t}/s1"])

    def test_a_pair_is_graded_once_across_rounds_and_processes(self):
        calls = []

        def run(setup, scenario):
            calls.append((setup["id"], scenario["id"]))
            return {"score": 1.0}
        scn = kt.pair("full", f"{self.t}/s1")
        for _ in range(3):  # three rounds, each with a runner of its own, as a new process makes
            self.assertEqual(kt.runner(self.p, run)(self.A, scn), {"score": 1.0})
        self.assertEqual(calls, [(self.A["id"], f"{self.t}/s1")])
        self.assertEqual(lc.count(kt.cache_dir(self.p)), 1)
        kt.runner(self.p, run)(self.B, scn)  # another setup is another pair
        kt.runner(self.p, run)(self.A, kt.pair("screen", f"{self.t}/s1"))  # and so is another rung
        self.assertEqual(len(calls), 3)

    def test_a_runner_that_raises_stores_nothing_so_the_pair_is_tried_again(self):
        def boom(setup, scenario):
            raise RuntimeError("no session")
        scn = kt.pair("full", "x/s1")
        with self.assertRaises(RuntimeError):
            kt.runner(self.p, boom)(self.A, scn)
        self.assertEqual(lc.count(kt.cache_dir(self.p)), 0)
        self.assertEqual(kt.runner(self.p, lambda s, q: {"score": 0.0})(self.A, scn), {"score": 0.0})

    def test_next_names_an_untried_candidate_first_and_none_once_all_are_graded(self):
        scns = [kt.pair("full", "x/a"), kt.pair("full", "x/b")]
        run = kt.runner(self.p, lambda s, q: {"score": 1.0})
        cands = [self.A, self.B]
        self.assertEqual(kt.next(self.p, cands, scns)["id"], self.A["id"])
        run(self.A, scns[0])
        self.assertEqual(kt.next(self.p, cands, scns)["id"], self.A["id"], "half graded is still untried")
        run(self.A, scns[1])
        self.assertEqual(kt.next(self.p, cands, scns)["id"], self.B["id"])
        run(self.B, scns[0])
        run(self.B, scns[1])
        self.assertIsNone(kt.next(self.p, cands, scns))
        self.assertIsNone(kt.next(self.p, [], scns))

    def test_the_spans_runner_grades_from_the_spans_and_refuses_a_pending_setup(self):
        self.two_spans()
        self.grade("r1", ["s1"], T(4))
        run = kt.spans_run(self.p, 2)
        self.assertEqual(run(self.A, kt.pair("full", f"{self.t}/s1"))["score"], 1.0)
        self.assertEqual(run(self.A, kt.pair("full", f"{self.t}/s2"))["score"], 0.0)
        with self.assertRaises(kt.Pending):
            run(self.B, kt.pair("full", f"{self.t}/s1"))

    def test_scenarios_lists_every_closed_scenario_of_every_tower_once(self):
        self.grade("r1", ["s2", "s1"], T(4))
        self.grade("r2", ["s1"], T(5), tower=self.towers[1])
        self.assertEqual(kt.scenarios(self.p), sorted([f"{self.towers[0]}/s1", f"{self.towers[0]}/s2", f"{self.towers[1]}/s1"]))
