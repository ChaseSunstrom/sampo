"""T-5090. An explicitly staged live train proves interactions before landing."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/lanes.py plugin/lib/sampo/livegate.py
import os
from pathlib import Path
from unittest import mock

from test_lane_train import AffectedBase, OK
from test_reach_needs import commit
from sampo import core as c, greenref, lanes, train


class FrontCase(AffectedBase):
    def setUp(self):
        super().setUp()
        self.writes = Path(self.tmp, "front-runs")
        self.front = f"echo front >> {self.writes}"
        self.other = f"echo behind >> {self.writes}"
        self.enterContext(mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "sh suite.sh", "FOREMAN_NO_BACKGROUND": "1"}))
        c.update_meta(self.p, train_mode="live", front_checks=[self.front],
                      checks=["sh suite.sh", self.front, self.other])
        files = {"src/a.py": "A = 0\n", "src/b.py": "B = 0\n", "src/trunk.py": "T = 0\n"}
        for name, names in (("left", "a"), ("right", "b"), ("shared", "a b"), ("both", "a trunk")):
            files["test_" + name + ".py"] = ("# map-links: " + " ".join(f"src/{n}.py" for n in names.split()) +
                                              "\n" + OK.format(name.title()))
        commit(self.repo, files, "a shared map")

    def make(self, n, green=True):
        tid = self.lane(n, "src/" + ("a" if n == 1 else "b") + ".py", "X = 123\n", checked=green)
        if green:
            b = c.find_brief(self.p, tid)
            b.meta.update(check_tip=b.meta["accepted_tip"], check_state="green")
            c.save_brief(self.p, b)
        return tid


class Front(FrontCase):
    def test_live_train_reports_deferred_verification_without_counting_the_mode_as_modules(self):
        tid = self.make(1)
        result = self.train(tid)
        self.assertIn("Full verification is pending", result.stdout)
        self.assertNotIn("affected test module(s)", result.stdout)
        self.assertNotIn("reuses this pass", result.stdout)
        self.assertEqual(self.writes.read_text().splitlines(), ["front"])
        self.assertFalse(c.ledger_events(self.p, ("check_run",)))
        self.assertEqual([r["state"] for r in lanes.pm_records(self.p).values()], ["pending"])

    def test_live_without_front_checks_reports_zero_gates_and_keeps_the_full_run_pending(self):
        meta = c.read_meta(self.p)
        meta.pop("front_checks")
        c.write_meta(self.p, meta)
        result = self.train(self.make(1))
        self.assertIn("0 gate run(s)", result.stdout)
        self.assertIn("Full verification is pending", result.stdout)
        self.assertNotIn("affected test module(s)", result.stdout)
        self.assertNotIn("reuses this pass", result.stdout)
        self.assertFalse(self.writes.exists())
        self.assertFalse(c.ledger_events(self.p, ("check_run",)))

    def test_live_close_audit_does_not_attest_to_unrun_checks(self):
        self.assertNotIn("passed the gates", train.LAND_AUDIT)
        self.assertNotIn("re-ran its criteria", train.LAND_AUDIT)

    def test_shared_and_trunk_interactions_once_no_private_rerun_and_no_behind_command(self):
        left, right = self.make(1), self.make(2)
        commit(self.repo, {"src/trunk.py": "T = 1\n"}, "concurrent changes")
        got = train._run(self.p, self.repo, [left, right], defer_verify=True)
        self.assertCountEqual(got["merged"], [left, right])
        self.assertEqual(self.writes.read_text().splitlines(), ["front"])
        args, = self.gate_args()
        self.assertCountEqual(args.split(), ["test_shared", "test_both", "test_doctor", "test_rename_aliases"])
        self.assertTrue(got["verify_owed"])
        rows = list(lanes.pm_records(self.p).values())
        self.assertCountEqual([r["task"] for r in rows], [left, right])
        for row in rows:
            # The override might change before verification. Its exact command is owed until it runs.
            self.assertEqual(row["behind"], ["sh suite.sh", self.other])
            self.assertIn("test_shared.py", row["reach"])
            self.assertIn("test_left.py" if row["task"] == left else "test_right.py", row["reach"])
        self.assertFalse(c.ledger_events(self.p, ("check_run",)), "the front is no whole pass")

    def test_a_missing_tip_check_runs_all_the_lane_tests(self):
        tid = self.make(1, green=False)
        self.assertEqual(train._run(self.p, self.repo, [tid], defer_verify=True)["merged"], [tid])
        self.assertCountEqual(self.gate_args()[0].split(), ["test_shared", "test_both", "test_left",
                                                        "test_doctor", "test_rename_aliases"])

    def test_an_empty_intersection_runs_no_suite_in_front(self):
        tid = self.make(1)
        train._run(self.p, self.repo, [tid], defer_verify=True)
        self.assertEqual(self.writes.read_text().splitlines(), ["front"])
        self.assertFalse(Path(self.suite).exists(), "no intersection must not invoke a suite without selectors")

    def test_red_front_prevents_publication(self):
        tid = self.make(1)
        before = self.git("rev-parse", "HEAD")
        c.update_meta(self.p, front_checks=["false"])
        with self.assertRaisesRegex(c.PolicyError, "front"):
            train._run(self.p, self.repo, [tid], defer_verify=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertFalse(lanes.pm_records(self.p))

    def test_a_smoked_plugin_tip_is_marked_only_after_success_in_both_modes(self):
        commit(self.repo, {"plugin/hooks/hook": "# fixture hook\n"}, "fixture checkout")
        with mock.patch.object(train, "_hook_smoke", return_value="") as smoke, \
                mock.patch.object(c, "PLUGIN_ROOT", str(Path(self.repo, "plugin"))):
            for n, live in enumerate((True, False), 1):
                tid = self.make(n)
                c.update_meta(self.p, train_mode="live" if live else "gated")
                got = train._run(self.p, self.repo, [tid], defer_verify=True)
                self.assertEqual(greenref.read(self.repo), got["tip"])
            self.assertGreaterEqual(smoke.call_count, 2)
