"""T-7036: sampo next stays under its wall budget. It runs on every turn and in the hooks, so a fold of the ledger or a git
call per task shows up on every prompt; this test keeps the budget on a project with tasks, captures and a concern."""
import time

from helpers import ForemanTestCase

BUDGET_S = 0.3  # the target: under 300 ms wall


class NextBudget(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "Login times out", "--type", "FIX", "--tier", "S", "--ac", "slow wifi logs in :: true",
                "--step", "red test", "--focus")
        self.fm("task", "new", "CSV export", "--type", "FEATURE", "--tier", "M", "--ac", "csv opens :: true", "--step", "build")
        self.fm("capture", "Merge the date helpers")

    def wall(self):
        start = time.perf_counter()
        self.fm("next")
        return time.perf_counter() - start

    def test_budget_300ms_sampo_next_stays_under_its_wall_budget(self):
        self.fm("next")  # the first run writes the caches every later run reads
        best = min(self.wall() for _ in range(3))  # the best of three: the machine's load shows in the rest
        self.assertLess(best, BUDGET_S, f"sampo next took {best * 1000:.0f} ms, budget {BUDGET_S * 1000:.0f} ms")
