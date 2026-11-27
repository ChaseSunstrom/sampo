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
