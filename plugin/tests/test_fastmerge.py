"""T-10590: sampo lane merge --now IDS --why REASON lands chosen accepted lanes in minutes while the pipeline is stuck
(2026-12-03: three classes red on trunk made every train blame and cull every lane). It keeps the guard replay, the private
terms, the conflict check and a compile smoke; it runs only the touched classes, on trunk and on the merged tree at once,
forgives a class red on both and refuses a lane only for a class the merge newly turns red, named by an alone-probe, while the
others land. It needs the force-merge grant (the user's standing core yes), logs a fast_merge event, and its post-merge verify
runs behind: a red it finds files an urgent fix task. Toy repos: the gate is a counter, the affected tests are unittest files."""
# map-links: plugin/lib/sampo/fastmerge.py
import os
import time
import unittest
from unittest import mock

from test_lane_train import TrainCase

from sampo import cli
from sampo import core as c
from sampo import fastmerge, lanes, selfgate

TEST = "import unittest\nclass {0}(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue({1})\n"
OLD = TEST.format("Old", "False")  # the class trunk is red on


class FastBase(TrainCase):
    def setUp(self):
        super().setUp()
        self.fm("check", "affected", "python3 -m unittest {tests}")
        self.p = c.find_project(self.repo)
        for k, v in (("FOREMAN_NO_BACKGROUND", "1"), ("FM_POSTMERGE_CMD", "true")):
            os.environ[k] = v
            self.addCleanup(os.environ.pop, k, None)

    def grant(self, on=True):
        c.update_meta(self.p, standing={"core": {"at": c.now(), "task": "T-0", "why": "test"}} if on else {})

    def trunk_red(self):
        """test_old.py: a class red on trunk, so a lane that touches it runs it on both sides."""
        with open(os.path.join(self.repo, "test_old.py"), "w") as f:
            f.write(OLD)
        self.git("add", "test_old.py")
        self.git("commit", "-qm", "a red class on trunk")

    def head(self):
        return self.git("rev-parse", "HEAD")

    def now(self, *ids, why="trunk is red on three classes"):
        return fastmerge.merge_now(self.p, list(ids), why)


class FastMerge(FastBase):
    def test_a_clean_lane_lands_a_new_red_is_named_and_a_weakened_guard_is_refused_while_trunk_red_is_forgiven(self):
        self.trunk_red()
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched\n")  # the class red on trunk, red on the merge too: forgiven
        b = self.lane(2, "test_bad.py", TEST.format("Bad", "False"))  # a class the merge newly turns red
        d = self.lane(3, "test_fine.py", TEST.format("Fine", "True"))
        e = self.lane(4, "test_weak.py", TEST.format("Weak", "True"))  # its guard replay finds a weakened guard

        def gate(p, lane, main, ref, files, **kw):
            self.assertIs(kw.get("timing"), False, "the hook bench is left out")
            return ["guard: rm -rf x: base block, branch allow"] if lane.id == e else []
        before = self.head()
        with mock.patch.object(selfgate, "gate", gate):
            got = self.now(a, b, d, e)
        self.assertEqual(sorted(got["merged"]), sorted([a, d]), got)
        self.assertEqual(sorted(got["refused"]), sorted([b, e]), got)
        self.assertIn("test_bad.Bad", got["refused"][b], "the alone-probe names the lane and the class")
        self.assertIn("guard", got["refused"][e])
        self.assertIn("test_old.Old", got["forgiven"], "a class red on trunk and on the merge is forgiven")
        for name, landed in (("test_fine.py", True), ("test_bad.py", False), ("test_weak.py", False)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)
        self.assertEqual(self.git("rev-list", "--count", f"{before}..HEAD") != "0", True, "trunk moved forward")
        for tid in (a, d):
            self.assertTrue(self.meta(tid).get("lane_stop", "").startswith("merged"), self.meta(tid))
        for tid in (b, e):
            self.assertFalse(self.meta(tid).get("lane_stop", "").startswith("merged"))
        self.assertNotIn("sampo-fast", self.git("worktree", "list"), "the scratch trees are gone")

    def test_a_conflicting_lane_is_refused_and_the_rest_land(self):
        self.grant()
        a = self.lane(1, "same.txt", "one\n")
        b = self.lane(2, "same.txt", "two\n")
        got = self.now(a, b)
        self.assertEqual(got["merged"], [a])
        self.assertIn("conflict", got["refused"][b])

    def test_it_refuses_without_the_force_merge_grant_and_lands_nothing(self):
        a = self.lane(1, "test_ok.py", TEST.format("Ok", "True"))
        before = self.head()
        with self.assertRaises(c.PolicyError) as cm:
            self.now(a)
        self.assertIn("grant", str(cm.exception))
        self.assertEqual(self.head(), before)
        r = self.fm("lane", "merge", "--now", a, "--why", "stuck", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "test_ok.py")))

    def test_it_needs_a_reason(self):
        self.grant()
        a = self.lane(1, "test_ok.py", TEST.format("Ok", "True"))
        with self.assertRaises(c.PolicyError):
            fastmerge.merge_now(self.p, [a], "  ")
        r = self.fm("lane", "merge", "--now", a, check=False)
        self.assertNotEqual(r.returncode, 0)

    def test_the_cli_lands_the_lanes_and_the_ledger_holds_a_fast_merge_event_with_the_reason(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        d = self.lane(2, "test_d.py", TEST.format("D", "True"))
        r = self.fm("lane", "merge", "--now", f"{a},{d}", "--why", "pipeline blamed every lane")
        self.assertIn(a, r.stdout)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "test_d.py")), r.stdout + r.stderr)
        ev = c.ledger_events(self.p, ["fast_merge"])
        self.assertEqual(len(ev), 1)
        data = ev[0].get("data") or ev[0]
        self.assertIn("pipeline blamed every lane", str(data))
        self.assertEqual(sorted(data["merged"]), sorted([a, d]))
        recs = lanes.pm_records(self.p)
        self.assertEqual(sorted(r["task"] for r in recs.values()), sorted([a, d]), "each merge waits for the verify behind")
        self.assertTrue(all(r.get("fast_merge") for r in recs.values()))

    def test_no_lane_blamed_alone_refuses_them_all_naming_the_interaction(self):
        """Each lane is green alone; together they turn a class red: nothing lands on a guess."""
        self.grant()
        a = self.lane(1, "test_x.py", TEST.format("X", "not __import__('os').path.exists('y.flag')"))
        b = self.lane(2, "y.flag", "1\n")
        got = self.now(a, b)
        self.assertEqual(got["merged"], [])
        self.assertTrue(got["refused"][a] and got["refused"][b])
        self.assertIn("together", got["refused"][a])

    def test_a_red_found_behind_the_merge_files_an_urgent_fix(self):
        self.grant()
        suite = "grep -qx a bad.txt 2>/dev/null && echo 'FAIL: t (m.B.t)' && exit 1; exit 0"
        for k in ("FM_POSTMERGE_CMD", "FM_POSTMERGE_RERUN"):
            os.environ[k] = suite
            self.addCleanup(os.environ.pop, k, None)
        a = self.lane(1, "bad.txt", "a\n")
        self.now(a)
        lanes.pm_run(self.p, self.repo)
        fixes = [b for b in c.load_briefs(self.p) if b.meta.get("trigger") == "trunk-red" or "m.B" in b.title]
        self.assertTrue(fixes, [b.title for b in c.load_briefs(self.p)])
        self.assertEqual(fixes[0].meta.get("priority"), "urgent")
        self.assertIn("fast merge", fixes[0].title.lower())


class Speed(FastBase):
    def test_ten_toy_lanes_land_in_under_a_minute(self):
        self.trunk_red()
        self.grant()
        ids = [self.lane(n, f"test_l{n}.py", TEST.format(f"L{n}", "True")) for n in range(1, 11)]
        t0 = time.monotonic()
        got = self.now(*ids)
        took = time.monotonic() - t0
        self.assertEqual(sorted(got["merged"]), sorted(ids), got)
        self.assertEqual(got["refused"], {})
        self.assertLess(took, 60, f"ten lanes took {took:.1f} s")
        self.assertEqual(self.gate_runs(), 0, "the hook bench, the gate and the bisection are left out")


if __name__ == "__main__":
    unittest.main()
