"""T-5105: the 10% goal as data. plugin/data/cpu_budget.json holds the shares, the calls per agent-hour of each line and
its CPU estimate; sampo.cpubudget.load validates it (a malformed file is refused naming the key) and allowance(line)
is the CPU ms per call the goal leaves that line, its surface's share shared across the surface's lines."""
import copy
import json
import os

from helpers import ForemanTestCase

from sampo import core as c
from sampo import cpubudget as cb

SEED = os.path.join(c.PLUGIN_ROOT, "data", "cpu_budget.json")


def fixture():
    """Goal 10% of 16 cores at 100 agents; hooks 40% with two lines of 100 calls per agent-hour each."""
    return {
        "goal_pct": 10, "agents": 100, "cores_basis": 16,
        "shares": {"hooks": 40, "verbs": 20, "tests": 20, "merge": 10, "ui": 10},
        "rates": {"pre": {"surface": "hooks", "per_agent_hour": 100},
                  "post": {"surface": "hooks", "per_agent_hour": 100},
                  "next": {"surface": "verbs", "per_agent_hour": 50}},
        "estimates": {"pre": 63, "post": 63, "next": 275},
        "hot_verbs": [["task", "show"], ["next"]],
    }


class CpuBudget(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.path = os.path.join(self.tmp, "cpu_budget.json")

    def write(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            if isinstance(data, str):
                f.write(data)
            else:
                json.dump(data, f)
        return self.path

    def refused(self, data, key):
        with self.assertRaises(cb.BudgetError) as cm:
            cb.load(self.write(data))
        self.assertIn(key, str(cm.exception))

    def test_seeded_file_loads_and_every_line_has_an_allowance(self):
        budget = cb.load(SEED)
        self.assertEqual(sum(budget["shares"].values()), 100)
        for line in budget["rates"]:
            a = cb.allowance(line, budget)
            # a line with no measured calls has no allowance yet; every other line has a positive one
            if cb.surface_rate(budget, budget["rates"][line]["surface"]) > 0:
                self.assertGreater(a, 0, line)
            else:
                self.assertIsNone(a, line)

    def test_allowance_is_the_surface_share_of_the_goal_over_its_calls(self):
        b = fixture()
        # 40% of 10% of 16 cores = 0.64 cores = 2304000 ms per hour; over 100 agents at 200 calls per agent-hour
        self.assertAlmostEqual(cb.allowance("pre", b), 115.2)
        self.assertAlmostEqual(cb.allowance("post", b), 115.2)
        # verbs: 20% of 10% of 16 cores = 0.32 cores = 1152000 ms per hour; over 100 agents at 50 calls per agent-hour
        self.assertAlmostEqual(cb.allowance("next", b), 1152000 / (100 * 50))

    def test_two_lines_of_one_surface_together_hold_its_share(self):
        b = fixture()
        ms_per_hour = b["shares"]["hooks"] / 100 * b["goal_pct"] / 100 * b["cores_basis"] * 3600 * 1000
        held = sum(cb.allowance(line, b) * b["agents"] * b["rates"][line]["per_agent_hour"]
                   for line in ("pre", "post"))
        self.assertAlmostEqual(held, ms_per_hour)

    def test_a_surface_with_no_measured_calls_has_no_allowance(self):
        b = fixture()
        b["rates"]["ui"] = {"surface": "ui", "per_agent_hour": 0}
        b["estimates"]["ui"] = 575
        self.assertIsNone(cb.allowance("ui", b))

    def test_shares_must_sum_to_100(self):
        d = fixture()
        d["shares"]["ui"] = 9
        self.refused(d, "shares")

    def test_shares_must_name_the_five_surfaces(self):
        d = fixture()
        d["shares"]["gpu"] = d["shares"].pop("ui")
        self.refused(d, "shares")

    def test_hot_verbs_must_be_lists_of_argv_words(self):
        d = fixture()
        d["hot_verbs"] = ["task show"]
        self.refused(d, "hot_verbs")

    def test_estimates_must_cover_exactly_the_rate_lines(self):
        d = fixture()
        del d["estimates"]["next"]
        self.refused(d, "estimates")

    def test_a_line_on_an_unknown_surface_is_refused(self):
        d = fixture()
        d["rates"]["pre"]["surface"] = "gpu"
        self.refused(d, "rates")

    def test_a_missing_key_is_refused_by_name(self):
        d = fixture()
        del d["agents"]
        self.refused(d, "agents")

    def test_a_non_json_file_is_refused(self):
        self.refused("{not json", "cpu_budget.json")

    def test_a_non_finite_rate_is_refused(self):
        d = copy.deepcopy(fixture())
        d["rates"]["pre"]["per_agent_hour"] = float("inf")
        self.refused(d, "rates")

    def test_a_negative_estimate_is_refused(self):
        d = copy.deepcopy(fixture())
        d["estimates"]["pre"] = -1
        self.refused(d, "estimates")


class T3590Projection(ForemanTestCase):
    """T-3590: the budget projects the whole machine's CPU at 100 subagents (merge queue included): the seeded file fits
    the goal, and a surface over its share does not."""

    def test_t3590_the_seeded_budget_fits_the_goal_at_100_agents(self):
        r = cb.check(cb.load(SEED))
        self.assertEqual(r["agents"], 100)
        self.assertLess(r["pct"], r["goal_pct"])
        self.assertTrue(r["fits"])
        self.assertGreater(r["surfaces"]["merge"]["used_ms"], 0)  # the merge queue's lines are counted

    def test_t3590_a_surface_over_its_share_does_not_fit(self):
        d = copy.deepcopy(fixture())
        d["rates"]["pre"]["per_agent_hour"] = 100000  # hooks alone would take the whole machine
        r = cb.check(d)
        self.assertFalse(r["fits"])
        self.assertGreater(r["surfaces"]["hooks"]["used_ms"], r["surfaces"]["hooks"]["allowed_ms"])


class T3594Goal(ForemanTestCase):
    """T-3594: 10% CPU is the goal every efficiency change is measured against, not a cap: a cut is reported as progress
    even above the goal, a rise is reported and never blocked."""

    def test_t3594_a_cut_is_progress_even_above_the_goal(self):
        hot = copy.deepcopy(fixture())
        hot["rates"]["pre"]["per_agent_hour"] = 20000  # far above the goal
        cooler = copy.deepcopy(hot)
        cooler["rates"]["pre"]["per_agent_hour"] = 10000
        p = cb.progress(hot, cooler)
        self.assertLess(p["delta_pct"], 0)
        self.assertTrue(p["toward_goal"])
        self.assertFalse(p["at_goal"])
        self.assertFalse(p["blocks"])

    def test_t3594_a_rise_is_reported_and_never_blocked(self):
        cool = copy.deepcopy(fixture())
        hot = copy.deepcopy(cool)
        hot["rates"]["pre"]["per_agent_hour"] = 100000
        p = cb.progress(cool, hot)
        self.assertGreater(p["delta_pct"], 0)
        self.assertFalse(p["toward_goal"])
        self.assertFalse(p["blocks"])


class T4439Joint(ForemanTestCase):
    """T-4439: speed, quality and cost are one joint target: a change counts only when none of the three gets worse and at
    least one gets better. A change that buys speed with quality, or cost with speed, does not count."""

    def before(self):
        return {"speed_ms": 1000, "quality": 0.9, "cost_usd": 0.5}

    def test_t4439_a_change_better_on_one_axis_and_worse_on_none_counts(self):
        after = dict(self.before(), speed_ms=800)
        r = cb.joint(self.before(), after)
        self.assertTrue(r["counts"])
        self.assertEqual(r["better"], ["speed_ms"])
        self.assertEqual(r["worse"], [])

    def test_t4439_faster_but_lower_quality_does_not_count(self):
        after = dict(self.before(), speed_ms=500, quality=0.85)
        r = cb.joint(self.before(), after)
        self.assertFalse(r["counts"])
        self.assertEqual(r["worse"], ["quality"])

    def test_t4439_cheaper_but_slower_does_not_count(self):
        after = dict(self.before(), cost_usd=0.2, speed_ms=1200)
        r = cb.joint(self.before(), after)
        self.assertFalse(r["counts"])
        self.assertEqual(r["worse"], ["speed_ms"])

    def test_t4439_no_change_on_any_axis_does_not_count(self):
        r = cb.joint(self.before(), self.before())
        self.assertFalse(r["counts"])
        self.assertEqual(r["better"], [])

    def test_t4439_a_missing_axis_is_refused_by_name(self):
        with self.assertRaises(ValueError) as cm:
            cb.joint(self.before(), {"speed_ms": 1, "quality": 1})
        self.assertIn("cost_usd", str(cm.exception))
