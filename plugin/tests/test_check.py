"""T-4882: hand reruns share the project turn queue with the accept runner."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/cli.py
import fcntl
import io
import os
import types
from unittest import mock

import test_accept_shape
from helpers import ForemanTestCase
from test_accept_check import stub
from sampo import cli
from sampo import core as c
from sampo import train


class HoldRerunQueuesInAcceptRunner(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.enterContext(mock.patch.dict(os.environ, {train.LANE_CHECKS_ENV: "1"}))
        self.enterContext(mock.patch.object(cli, "_check_project", return_value=self.p))
        self.run_check = self.enterContext(mock.patch.object(cli, "_gated_check", return_value=7))
        self.err = self.enterContext(mock.patch("sys.stderr", io.StringIO()))
        self.args = types.SimpleNamespace(action="run", hold=True, affected=True, evidence="T-0001", timeout=60)
        d = os.path.join(self.p.dir, "check")
        os.makedirs(d, exist_ok=True)
        self.busy = self.enterContext(open(os.path.join(d, "turn-0.lock"), "a"))
        fcntl.flock(self.busy, fcntl.LOCK_EX)

    def test_a_hand_run_waits_then_runs_once_inside_the_slot_and_releases_it(self):
        def release(watches, timeout):
            self.run_check.assert_not_called()
            self.assertIn((os.path.dirname(self.busy.name), os.path.basename(self.busy.name)), watches)
            self.assertEqual(timeout, train.TURN_POLL_S)
            fcntl.flock(self.busy, fcntl.LOCK_UN)

        def verify(args):
            self.assertFalse(train._take_slot([self.busy]))
            return 7

        self.run_check.side_effect = verify
        # Bound a missed notification inside this fixture instead of waiting for the class timeout.
        with (mock.patch.object(train, "HOLD_ACCEPT_WAIT_S", 3),
              mock.patch.object(c, "wait_watch", side_effect=release) as wait):
            self.assertEqual(cli.cmd_check(self.args), 7)
        self.assertEqual(self.err.getvalue().count("queued"), 1)
        wait.assert_called_once()
        self.run_check.assert_called_once()
        self.assertTrue(train._take_slot([self.busy]))

    def test_a_saturated_pool_cannot_give_unadmitted_work_a_verdict(self):
        with mock.patch.object(train, "HOLD_ACCEPT_WAIT_S", 0), self.assertRaisesRegex(c.PolicyError, "nothing ran"):
            cli.cmd_check(self.args)
        self.run_check.assert_not_called()
        self.assertFalse(os.listdir(os.path.join(self.p.dir, "check", "queue-turn")))

    def test_accept_child_reuses_only_the_actual_parents_turn(self):
        parent = os.getppid()
        row = types.SimpleNamespace(meta={"check_state": "running", "check_pid": str(parent), "check_ticks": "42"})
        with mock.patch.object(c, "find_brief", return_value=row), mock.patch.object(train, "_ticks", return_value=42), \
                mock.patch.object(train, "HOLD_ACCEPT_WAIT_S", 0):
            self.assertEqual(cli.cmd_check(self.args), 7)
            for pid, ticks in ((parent, "41"), (parent + 1, "42"), (parent, "0")):
                row.meta.update(check_pid=str(pid), check_ticks=ticks)
                with self.assertRaises(c.PolicyError):
                    cli.cmd_check(self.args)
        self.run_check.assert_called_once()

    def test_plain_checks_and_checks_without_evidence_take_no_turn(self):
        with mock.patch.object(train, "_check_turn", side_effect=AssertionError("unexpected slot")):
            for hold, evidence in ((False, "T-0001"), (True, None), (False, None)):
                self.args.hold, self.args.evidence = hold, evidence
                self.assertEqual(cli.cmd_check(self.args), 7)

    def test_default_follows_usable_cpus_but_an_explicit_limit_wins(self):
        for k in (train.LANE_CHECKS_ENV, "FOREMAN_LANE_CHECKS"):
            os.environ.pop(k, None)
        for cpus, want in ((1, 1), (4, 1), (8, 2), (64, 2)):
            with mock.patch.object(c, "usable_cpus", return_value=cpus):
                self.assertEqual(train.lane_checks(), want)
        os.environ[train.LANE_CHECKS_ENV] = "5"
        self.assertEqual(train.lane_checks(), 5)


class ReproShapeBatchesWaitingLanes(test_accept_shape.ShapeBatchCase):
    """T-5697: 2026-11-19 had ~70 lanes shape queued behind 3 slots, each running the same repo-wide modules in its own
    tree. The batch (T-5380) clears them in a few runs: two leaders for 2 * BATCH_MAX waiting lanes, not one run per lane;
    green marks every member, red falls back to each lane alone. The rest of ShapeBatch's tests run in test_accept_shape."""

    def test_a_queue_of_waiting_lanes_costs_a_run_per_batch_not_per_lane(self):
        self.enterContext(mock.patch.object(train, 'BATCH_MAX', 3))
        n = 2 * train.BATCH_MAX
        ids = self.waiting(*range(1, n + 1))
        self.child(ids[0], 1, stub(0))
        self.child(ids[train.BATCH_MAX], train.BATCH_MAX + 1, stub(0))
        self.assertEqual(len(self.ran), 2, f"{n} lanes waiting, two leaders: two module runs")
        self.assertEqual(self.shaped(*ids), [self.tip(i) for i in range(1, n + 1)], "every member is marked at its tip")
        for path, _ in self.ran:
            self.assertNotRegex(os.path.basename(path), r"^lane\d+$", "a merged scratch tree, not one lane's")

    def test_a_red_queue_falls_back_to_each_lane_alone(self):
        ids = self.waiting(1, 2, 3)
        self.red_on = {"f3.txt"}
        self.child(ids[0], 1, stub(0))
        self.assertEqual(self.shaped(*ids), [self.tip(1), None, None], "red marks no member; the leader ran its own")
        self.assertEqual([self.meta_of(t).get("check_shape_solo") for t in ids[1:]], [self.tip(2), self.tip(3)])
