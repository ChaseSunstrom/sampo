"""T-11014: a review hold that turns while a train's gate runs (the review starts, the pilot asks for changes) is judged
again before the train lands anything: the train refuses, and the held lane never reaches trunk.
# map-links: plugin/lib/sampo/train.py
"""
import types
import unittest
from unittest import mock

import test_lane_land
import test_train
from sampo import cli
from sampo import core as c
from sampo import lanes as slanes
from sampo import train


class ReviewTurnsDuringGate(test_train.LeftoverBase):
    def test_a_review_that_turns_during_the_gate_refuses_the_train_before_anything_lands(self):
        tid = self.lane(1, "rev1.txt", when=test_lane_land.OLD)  # reviewed at its tip: it trains, unless the gate turns it
        real_gate, real_rh = train._affected_gate, slanes.review_hold
        gated = []

        def gate(*a, **k):
            out = real_gate(*a, **k)
            gated.append(True)
            return out

        def review_hold(b, tip, memo=None):
            if gated and b.id == tid:
                return "held: not reviewed at this tip: the review is running (test)"
            return real_rh(b, tip, memo)

        with mock.patch.object(train, "_affected_gate", gate), mock.patch.object(slanes, "review_hold", review_hold):
            got, err, events = self.run_land()
        # ponytail: the gate may still run before the turn is seen (known waste); this test pins the refusal, not the gate.
        self.assertNotIn("rev1.txt", self.git("ls-files"), err)
        self.assertIn("review is running", err + repr(got))


class StampDuringGate(test_train.LeftoverBase):
    def test_a_pilot_stamp_written_to_the_brief_during_the_gate_refuses_the_train(self):
        """T-11014 (maintainer audit): the re-judge reads the brief fresh, so a changes_asked mark the pilot writes to
        disk while the gate runs holds the lane; the land's copy from its start does not see it."""
        tid = self.lane(1, "rev1.txt", when=test_lane_land.OLD)
        real_gate = train._affected_gate

        def gate(*a, **k):
            out = real_gate(*a, **k)
            cli.mutate(c.find_project(self.repo), tid, lambda x: x.meta.update(
                changes_asked="lane-pilot", changes_asked_at="t1", changes_asked_tree=""), "test_stamp", {})
            return out

        with mock.patch.object(train, "_affected_gate", gate):
            got, err, events = self.run_land()
        self.assertNotIn("rev1.txt", self.git("ls-files"), err)
        self.assertIn("asked for changes", err + repr(got))


class StampBeforeFastForward(test_train.LeftoverBase):
    def test_a_changes_asked_turn_after_the_re_judge_leaves_trunk_unmoved(self):  # T-14134: the publication lock re-reads the hold
        tid = self.lane(1, "rev1.txt", when=test_lane_land.OLD)
        real_publish, calls = slanes.publication_check, []

        def publish(p, items, *a, **k):
            calls.append(1)
            if len(calls) == 1:  # after the re-judge and before the fast-forward: the pilot asks for changes now (no lock held)
                cli.mutate(c.find_project(self.repo), tid, lambda x: x.meta.update(
                    changes_asked="lane-pilot", changes_asked_at="t2", changes_asked_tree=""), "test_stamp", {})
            return real_publish(p, items, *a, **k)

        with mock.patch.object(slanes, "publication_check", side_effect=publish):
            got, err, events = self.run_land()
        self.assertNotIn("rev1.txt", self.git("ls-files"), err)
        self.assertIn("asked for changes", err + repr(got))


class BriefGone(unittest.TestCase):
    def test_a_brief_that_cannot_be_read_now_holds_its_lane(self):
        """T-11014 (adversary audit): the re-judge never falls back to the start's copy; an unreadable brief is a hold."""
        b = types.SimpleNamespace(id="T-1", meta={}, path="")
        with mock.patch.object(c, "find_brief", return_value=None):
            why = slanes.review_hold_now(None, b, "0" * 40)
        self.assertTrue(why)
        self.assertIn("could not be read", why)
        with mock.patch.object(c, "find_brief", side_effect=OSError("gone")):
            self.assertIn("could not be read", slanes.review_hold_now(None, b, "0" * 40))
        with mock.patch.object(c, "find_brief", side_effect=ValueError("corrupt")):
            self.assertIn("could not be read", slanes.review_hold_now(None, b, "0" * 40))


class HeldAtStart(test_train.LeftoverBase):
    """T-11014: the start check is the train's own: a lane held before the land starts is refused before any gate runs,
    so the gate never sees it (the pre-existing path the fast merge's HoldFirst pins for its own side)."""

    def test_a_lane_held_at_the_start_never_reaches_the_gate(self):
        tid = self.lane(1, "rev1.txt", when=test_lane_land.OLD)  # reviewed at its tip: only the hold below stops it
        real_gate, real_rh = train._affected_gate, slanes.review_hold
        gated = []

        def gate(*a, **k):
            gated.append(True)
            return real_gate(*a, **k)

        def review_hold(b, tip, memo=None):
            if b.id == tid:
                return "held: not reviewed at this tip: the review is running (test)"
            return real_rh(b, tip, memo)

        with mock.patch.object(train, "_affected_gate", gate), mock.patch.object(slanes, "review_hold", review_hold):
            got, err, events = self.run_land()
        self.assertFalse(gated, "a held lane never enters the gate")
        self.assertNotIn("rev1.txt", self.git("ls-files"), err)
        self.assertIn("review is running", err + repr(got))
