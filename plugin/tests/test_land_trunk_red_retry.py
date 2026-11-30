"""T-6137: a land retries a leftover hand close at each train boundary. A close refused only for classes red on trunk would
fail the same way again, so it waits for them (_red_retry, the same wait the land's start gives a leftover) instead of
going round again. A class that is not red on trunk, or one the lane's own tests add, is retried as before.
The land's observable (no close re-run at a train boundary) is test_train's LeftoverKnownRed, which runs a real land:
test_trunk_red_retry_skip_is_not_closed_again_at_each_train_boundary. The tests here pin the helper's answers only."""
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import train

WHY = "python3 plugin/tests/run.py test_docs on 2 affected test module(s), failing test_docs.Agents, test_docs.Tools"


class TrunkRedRetrySkip(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def red_on(self, red):
        return mock.patch.object(train, "_known_red", return_value=red)

    def own(self, own):
        return mock.patch.object(train, "_lane_own", return_value=own)

    def test_trunk_red_retry_skip_waits_only_for_classes_red_on_trunk(self):
        with self.red_on({"test_docs.Agents": 60.0, "test_docs.Tools": 60.0}), self.own([]):
            self.assertEqual(train._red_retry(self.p, self.repo, "T-0001", WHY), {"test_docs.Agents", "test_docs.Tools"})

    def test_trunk_red_retry_skip_is_not_taken_when_one_class_is_green_on_trunk(self):
        with self.red_on({"test_docs.Agents": 60.0}), self.own([]):
            self.assertEqual(train._red_retry(self.p, self.repo, "T-0001", WHY), set(), "a retry may still pass")

    def test_trunk_red_retry_skip_never_waits_out_a_lanes_own_test(self):
        with self.red_on({"test_docs.Agents": 60.0, "test_docs.Tools": 60.0}), self.own(["test_docs"]):
            self.assertEqual(train._red_retry(self.p, self.repo, "T-0001", WHY), set())

    def test_trunk_red_retry_skip_ignores_a_class_named_in_a_lint_or_build_line(self):
        # a class in prose is no failing test: the refusal's real failure is not a red one, so it is retried
        with self.red_on({"test_docs.Agents": 60.0}), self.own([]):
            self.assertEqual(train._red_retry(self.p, self.repo, "T-0001", "lint failed: test_docs.Agents went red"), set())

    def test_trunk_red_retry_skip_needs_a_named_class_and_an_unknown_lane_owns_every_test(self):
        with self.red_on({"test_docs.Agents": 60.0}), self.own([]):
            self.assertEqual(train._red_retry(self.p, self.repo, "T-0001", "lint failed: E501"), set())
        with self.red_on({"test_docs.Agents": 60.0}), self.own(None):  # T-5982: unknown ownership fails closed
            self.assertEqual(train._red_retry(self.p, self.repo, "T-0001", WHY), set())

    def test_a_skipped_close_reads_its_lane_tip_so_a_new_commit_can_make_the_skip_stale(self):  # T-6822
        # no lane for the task: no tip, so the skip stays as it was (nothing known changed); the land compares tips at each look
        self.assertEqual(train._skip_tip(self.p, "T-0001"), "")


if __name__ == "__main__":
    import unittest
    unittest.main()
