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
        self.fm("task", "new", "CSV export", "--type", "FEATURE", "--tier", "M", "--ac", "csv opens :: true", "--step", "work in notes.md")
        self.fm("capture", "Merge the date helpers")

    def wall(self):
        start = time.perf_counter()
        self.fm("next")
        return time.perf_counter() - start

    def test_next_shares_one_lane_scan_and_keeps_both_hints(self):
        # T-2059. The two hints now both come from next_for. cmd_next must not scan again.
        import contextlib
        import io
        import os
        from unittest import mock
        from sampo import cli, core as c, lanes
        p = c.find_project(self.repo)
        os.makedirs(os.path.join(p.dir, "postmerge"), exist_ok=True)
        b = c.load_briefs(p)[0]  # the FIX task gets a builder out (briefed, no lane yet): the slot check then reads the finished lanes
        b.meta["builder"] = c.now()
        c.save_brief(p, b)
        out = io.StringIO()
        with contextlib.chdir(self.repo), contextlib.redirect_stdout(out), \
                mock.patch.object(lanes, "awaiting_merge", return_value=["T-9172"]) as pending, \
                mock.patch.object(lanes, "recovery_line", return_value="resume T-9173") as recovery, \
                mock.patch.object(c, "finished_lanes", return_value=[]) as capacity:
            cli.main(["next"])
        self.assertEqual((pending.call_count, recovery.call_count), (1, 1))
        # The slot check deliberately uses a different quiet interval from the merge decision (quiet 0). T-4310 (744aa5411f)
        # lanes._slots reads the finished lanes only when a builder is out: the fixture above stamps one, so the call happens.
        self.assertEqual([call.kwargs["quiet_min"] for call in capacity.call_args_list], [0])
        self.assertIn("T-9172", out.getvalue())
        self.assertIn("resume T-9173", out.getvalue())

    def test_budget_300ms_sampo_next_stays_under_its_wall_budget(self):
        self.fm("next")  # the first run writes the caches every later run reads
        best = min(self.wall() for _ in range(3))  # the best of three: the machine's load shows in the rest
        self.assertLess(best, BUDGET_S, f"sampo next took {best * 1000:.0f} ms, budget {BUDGET_S * 1000:.0f} ms")
