"""T-5193: the drive starts express work first, past the unmerged cap. A planned express task (a PERFORMANCE or SECURITY
task, or an urgent one: train.is_express) is offered ahead of earlier ordinary side work, and a lane counts free for it
where the unmerged cap is reached, as `sampo lane brief` takes it there (T-5024); the builders cap, host strain and the
weekly cutoff still hold, and an ordinary task still gets no lane past the cap."""
# map-links: plugin/lib/sampo/hooks.py
import types
import unittest
import unittest.mock as mock

import helpers  # noqa: F401 (puts plugin/lib on the path)
from sampo import core as c
from sampo import hooks
from sampo import lanes as slanes
from sampo import train


class Brief:
    """Just what _side_work reads of a brief."""

    def __init__(self, id_, planned=True):
        self.id, self.meta, self.planned = id_, {}, planned

    def steps(self):
        return []

    def section(self, name):
        return "reviewed" if name == "Plan review" and self.planned else ""


def entry(id_, type_="FEATURE", tier="S", priority="normal", status="planned"):
    return {"id": id_, "type": type_, "tier": tier, "priority": priority, "status": status, "title": f"Task {id_}"}


class SideWork(unittest.TestCase):
    """_side_work with the lanes_free answer set per call: past the unmerged cap only an express candidate has a lane."""

    def pick(self, queue, cap_reached=True, **kw):
        briefs = [Brief(x["id"], x["status"] != "captured") for x in queue]
        seen = []

        def lanes_free(_briefs, _p=None, express=False):
            seen.append(express)
            return express or not cap_reached

        with mock.patch.object(hooks, "lanes_free", side_effect=lanes_free), mock.patch.object(hooks, "_economy", return_value=False), \
                mock.patch.object(hooks, "_gates_running", return_value=None), mock.patch.object(c, "_round_held", return_value=set()), \
                mock.patch.object(hooks, "_live_closes", return_value=set()), \
                mock.patch.object(hooks, "_trunk_named", return_value=set()), \
                mock.patch.object(c, "open_deps", return_value=[]):
            got = hooks._side_work({"queue": queue, "inbox": []}, briefs, {"id": None}, True, [], object(), **kw)
        return got, seen

    def test_a_planned_express_task_is_offered_ahead_of_an_earlier_ordinary_one_past_the_unmerged_cap(self):
        ordinary, perf = entry("T-1"), entry("T-2", "PERFORMANCE")
        got, _ = self.pick([ordinary, perf])
        self.assertEqual(got["id"], "T-2")
        sec, _ = self.pick([ordinary, entry("T-3", "SECURITY")])
        self.assertEqual(sec["id"], "T-3")
        urgent, _ = self.pick([ordinary, entry("T-4", priority="urgent")])
        self.assertEqual(urgent["id"], "T-4")

    def test_an_ordinary_task_still_gets_no_lane_past_the_cap_and_is_offered_below_it(self):
        ordinary = entry("T-1")
        got, _ = self.pick([ordinary])
        self.assertIsNone(got, "planned, no lane free: nothing left to do on it from here")
        got, _ = self.pick([ordinary, entry("T-2", "PERFORMANCE")], cap_reached=False)
        self.assertEqual(got["id"], "T-2", "express work goes first below the cap too")
        got, _ = self.pick([ordinary], cap_reached=False)
        self.assertEqual(got["id"], "T-1")

    def test_express_candidates_go_in_queue_order_and_only_planned_s_or_m_ones_take_the_lane(self):
        queue = [entry("T-1", "PERFORMANCE", tier="L"), entry("T-2", "SECURITY", status="captured"),
                 entry("T-3", "SECURITY", tier="M"), entry("T-4", "PERFORMANCE")]
        got, _ = self.pick(queue)
        self.assertEqual(got["id"], "T-3")
        got, _ = self.pick(queue[:1])
        self.assertIsNone(got, "an L task is no lane's work")
        got, _ = self.pick(queue[:2])
        self.assertEqual(got["id"], "T-2", "a captured one is offered to be planned first, as before: not the lane path")

    def test_only_the_winning_priority_class_needs_a_capacity_read(self):
        _, seen = self.pick([entry("T-1"), entry("T-2", "PERFORMANCE")], cap_reached=False)
        self.assertEqual(seen, [True], "ask directly for the priority lane")
        _, seen = self.pick([entry("T-1"), entry("T-2", "PERFORMANCE")])
        self.assertEqual(seen, [True])
        _, seen = self.pick([entry("T-1")])
        self.assertEqual(seen, [False], "no express candidate: the ordinary answer stands")
        _, seen = self.pick([entry("T-1")], startable=True)
        self.assertEqual(seen, [], "focus needs no lane")
        _, seen = self.pick([])
        self.assertEqual(seen, [])

    def test_the_drive_reads_only_candidates_that_can_win(self):
        queue = [entry("T-1"), entry("T-2", "PERFORMANCE"), entry("T-3", "PERFORMANCE"), entry("T-4")]
        for startable, expected in ((True, "T-1"), (False, "T-2")):
            with self.subTest(startable=startable), mock.patch.object(hooks, "_on_trunk", return_value=False) as check:
                got, _ = self.pick(queue, cap_reached=False, startable=startable)
                self.assertEqual(got["id"], expected)
                self.assertEqual([args[1].id for args, _ in check.call_args_list], [expected])

    def test_when_express_work_is_ineligible_the_ordinary_fallback_keeps_its_place(self):
        queue = [entry("T-1"), entry("T-2", "PERFORMANCE"), entry("T-3", "PERFORMANCE")]
        with mock.patch.object(hooks, "_on_trunk", side_effect=lambda p, b: b.id != "T-1") as check:
            got, _ = self.pick(queue, cap_reached=False)
            self.assertEqual(got["id"], "T-1")
            self.assertEqual(check.call_count, 3)

    def test_a_task_the_session_would_start_itself_keeps_queue_order(self):
        got, _ = self.pick([entry("T-1"), entry("T-2", "PERFORMANCE")], startable=True)
        self.assertEqual(got["id"], "T-1")


class LanesFree(unittest.TestCase):
    """The unmerged cap is the one rule an express candidate skips."""

    def why(self, express, **patches):
        base = dict(builders_cap=9, unmerged_max=0)
        base.update(patches)
        with mock.patch.object(slanes, "cargo_shortfall", return_value=0), \
                mock.patch.object(slanes, "builders_cap", return_value=base["builders_cap"]), \
                mock.patch.object(slanes, "unmerged_max", return_value=base["unmerged_max"]), \
                mock.patch.object(c, "finished_lanes", return_value=[]), mock.patch.object(slanes, "_stalled_ids", return_value=set()), \
                mock.patch.object(c, "host_strain", return_value=base.get("strain", False)), \
                mock.patch.object(slanes, "weekly_cutoff_hold", return_value=base.get("cutoff", False)):
            return hooks.lanes_free_why([], object(), express)

    def test_past_the_unmerged_cap_only_an_express_candidate_has_a_lane(self):
        self.assertEqual(self.why(False), "unmerged_cap")
        self.assertIsNone(self.why(True))

    def test_the_builders_cap_host_strain_and_the_weekly_cutoff_still_hold_for_it(self):
        self.assertEqual(self.why(True, builders_cap=0), "builders_cap")
        self.assertEqual(self.why(True, strain=True), "host_strain")
        self.assertEqual(self.why(True, cutoff=True), "weekly_cutoff")

    def test_the_hook_reads_express_as_the_trains_rule_does(self):
        for type_, priority in (("FEATURE", "normal"), ("FIX", "normal"), ("PERFORMANCE", "normal"), ("SECURITY", "normal"),
                                ("FEATURE", "urgent"), ("FIX", "high")):
            b = types.SimpleNamespace(type=type_, priority=priority, meta={})
            self.assertEqual(hooks._express({"type": type_, "priority": priority}), train.is_express(b), (type_, priority))


if __name__ == "__main__":
    unittest.main()
