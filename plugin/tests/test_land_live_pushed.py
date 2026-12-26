"""T-5004: a lane is live once its train merged on the build branch (the land_train event's `at` minus its accept time);
it is pushed once the first successful ship that started after that train ended. last_land returns both lists, land_line
prints both, and _train_times writes one lane_live ledger event per merged lane."""
# map-links: plugin/lib/sampo/train.py
import contextlib
import io
import json
import os
import shutil
import tempfile
import types
import unittest
from unittest import mock

import helpers  # noqa: F401 — puts plugin/lib on the import path

from sampo import core as c
from sampo import train

T0 = 1_000_000.0


def brief(accepted):
    return types.SimpleNamespace(id="T-0002", meta={"accepted_at": accepted} if accepted is not None else {})


class LivePushed(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.p = types.SimpleNamespace(dir=self.tmp, slug="proj-x")

    def train_event(self, land="land-1", n=1, lanes=("T-0001",), at=T0 + 600, accepted=None):
        acc = accepted if accepted is not None else {t: T0 for t in lanes}
        c.log_event(self.p, "land_train", data={"land": land, "train": n, "lanes": list(lanes), "seconds": 30,
                                                "gate_s": 20, "wait_s": 10, "at": at, "accepted": acc})

    def ship_event(self, start, end, exit=0):
        c.log_event(self.p, "ship_done", data={"start": start, "end": end, "exit": exit, "seconds": end - start})

    def test_live_is_the_merge_time_and_pushed_the_ships_end(self):
        self.train_event(at=T0 + 600)
        self.ship_event(T0 + 700, T0 + 1500)
        got = train.last_land(self.p)
        self.assertEqual(got["live"], [600.0])
        self.assertEqual(got["pushed"], [1500.0])

    def test_without_a_ship_there_is_a_live_time_and_no_pushed_time(self):
        self.train_event(at=T0 + 300)
        got = train.last_land(self.p)
        self.assertEqual(got["live"], [300.0])
        self.assertEqual(got["pushed"], [])

    def test_a_failed_ship_or_one_that_started_before_the_train_is_not_a_push(self):
        self.train_event(at=T0 + 600)
        self.ship_event(T0 + 100, T0 + 400)  # started before the train
        self.ship_event(T0 + 700, T0 + 800, exit=1)  # failed
        got = train.last_land(self.p)
        self.assertEqual(got["live"], [600.0])
        self.assertEqual(got["pushed"], [])

    def test_each_trains_lanes_pick_the_first_ship_after_their_own_train(self):
        self.train_event(n=1, lanes=("T-0001",), at=T0 + 600)
        self.train_event(n=2, lanes=("T-0002",), at=T0 + 1000)
        self.ship_event(T0 + 700, T0 + 900)
        self.ship_event(T0 + 1100, T0 + 1400)
        got = train.last_land(self.p)
        self.assertEqual(sorted(got["live"]), [600.0, 1000.0])
        self.assertEqual(sorted(got["pushed"]), [900.0, 1400.0])

    def test_a_lane_with_no_accept_time_counts_in_neither_list(self):
        self.train_event(accepted={})
        self.ship_event(T0 + 700, T0 + 800)
        got = train.last_land(self.p)
        self.assertEqual((got["live"], got["pushed"]), ([], []))

    def test_the_newest_land_is_found_past_a_busy_ledger_window(self):
        # the real ledger is ~13k lines past its newest land: a 3000-line tail missed it and status dropped the line
        self.train_event(at=T0 + 600)
        with open(os.path.join(self.tmp, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write('{"event":"noise"}\n' * 3100)
        got = train.last_land(self.p)
        self.assertEqual(got["live"], [600.0])
        self.assertIn("accept-to-live median 10.0 min", train.land_line(self.p))

    def test_a_land_whose_earlier_train_is_past_the_window_keeps_all_its_trains(self):
        # the newest train is in the first window, its older train is over 3000 lines back. The event index must
        # read wider so the older train's lanes are not dropped from live and pushed.
        self.train_event(n=1, lanes=("T-0001",), at=T0 + 600)
        with open(os.path.join(self.tmp, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write('{"event":"noise"}\n' * 3100)
        self.train_event(n=2, lanes=("T-0002",), at=T0 + 1000)
        self.ship_event(T0 + 1100, T0 + 1400)
        got = train.last_land(self.p)
        self.assertEqual(got["trains"], 2)
        self.assertEqual(got["lanes"], 2)
        self.assertEqual(sorted(got["live"]), [600.0, 1000.0])
        # both trains' lanes were accepted at T0 and the one ship after them ends at T0+1400
        self.assertEqual(sorted(got["pushed"]), [1400.0, 1400.0])

    def test_a_hand_written_land_line_with_non_dict_data_is_skipped(self):
        # a non-dict data line must be skipped: it used to raise in last_land and the status line vanished
        self.train_event(at=T0 + 600)
        with open(os.path.join(self.tmp, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": T0 + 700, "event": "land_train", "data": "oops"}) + "\n")
        got = train.last_land(self.p)
        self.assertEqual(got["live"], [600.0])
        self.assertIn("accept-to-live median 10.0 min", train.land_line(self.p))

    def test_a_land_record_with_junk_numbers_still_gives_its_status_line(self):
        c.log_event(self.p, "land_train", data={"land": "land-1", "train": 1, "lanes": "T-0001", "gate_s": "x",
                                                "wait_s": None, "at": T0 + 600, "accepted": {"T-0001": T0}})
        got = train.last_land(self.p)
        self.assertEqual((got["lanes"], got["gate"], got["wait"]), (0, 0.0, 0.0))
        self.assertEqual(got["live"], [600.0])

    def test_land_line_names_live_and_pushed_in_minutes(self):
        self.train_event(at=T0 + 600)
        self.ship_event(T0 + 700, T0 + 1800)
        self.assertEqual(train.land_line(self.p),
                         "Last land: 1 lane(s) in 1 train(s); accept-to-pushed median 30.0 min, accept-to-live median 10.0 min")

    def test_land_line_leaves_pushed_out_until_a_ship_finished(self):
        self.train_event(at=T0 + 600)
        line = train.land_line(self.p)
        self.assertIn("accept-to-live median 10.0 min", line)
        self.assertNotIn("pushed", line)

    def test_land_line_falls_back_to_gate_and_waiting_with_no_accept_times(self):
        self.train_event(accepted={})
        self.assertIn("gate 0.3 min, waiting 0.2 min", train.land_line(self.p))

    def test_train_times_writes_one_lane_live_event_per_merged_lane(self):
        by = {"T-0001": brief(T0), "T-0002": brief(T0 + 100), "T-0003": brief(None)}
        got = {"merged": ["T-0001", "T-0002", "T-0003"], "minutes": {"gate": 1, "confirm": 0}}
        with mock.patch.object(train.time, "time", return_value=T0 + 900):
            train._train_times(self.p, "land-9", 3, got, by, 120.0)
        evs = c.ledger_tail(self.p, 50, ["lane_live", "land_train"])
        live = {e["task"]: e["data"] for e in evs if e["event"] == "lane_live"}
        self.assertEqual(set(live), {"T-0001", "T-0002", "T-0003"})  # every merged lane has one
        self.assertEqual(live["T-0001"], {"seconds": 900.0, "land": "land-9", "train": 3})
        self.assertEqual(live["T-0002"]["seconds"], 800.0)
        self.assertIsNone(live["T-0003"]["seconds"])  # no accept time, no seconds
        self.assertEqual(len([e for e in evs if e["event"] == "land_train"]), 1)

    def test_live_uses_the_fast_forward_moment_not_the_bookkeeping_end(self):
        got = {"merged": ["T-0001"], "minutes": {}, "merged_at": T0 + 500}
        with mock.patch.object(train.time, "time", return_value=T0 + 900):
            train._train_times(self.p, "land-9", 1, got, {"T-0001": brief(T0)}, 10.0)
        evs = c.ledger_tail(self.p, 50, ["lane_live", "land_train"])
        live = [e["data"] for e in evs if e["event"] == "lane_live"]
        self.assertEqual(live[0]["seconds"], 500.0)
        self.assertEqual([e["data"]["at"] for e in evs if e["event"] == "land_train"], [T0 + 500])

    def test_bookkeeping_does_not_move_start_or_hide_a_push_after_merge(self):
        got = {"merged": ["T-0001"], "minutes": {}, "merged_at": T0 + 500}
        with mock.patch.object(train.time, "time", return_value=T0 + 900):
            row = train._train_times(self.p, "land-9", 1, got, {"T-0001": brief(T0)}, 700.0)
        self.assertEqual(row["live"], 8.3)
        self.ship_event(T0 + 550, T0 + 600)
        data = c.ledger_tail(self.p, 10, ["land_train"])[0]["data"]
        self.assertEqual((data["start"], data["at"]), (T0 + 200, T0 + 500))
        self.assertEqual(train.last_land(self.p)["pushed"], [600.0])

    def test_quick_and_fallback_trains_remember_their_individual_merge_times(self):
        from sampo import cli, fastmerge, lanes, measure
        quick = {"merged": ["T-1"], "merged_at": T0 + 100, "refused": {"T-2": fastmerge.Unblamed("retry")}}
        back = {"merged": ["T-2"], "merged_at": T0 + 500, "left_out": []}
        by = {t: brief(T0) for t in ("T-1", "T-2")}
        with mock.patch.object(c, "read_meta", return_value={"affected": ["tests"]}), \
                mock.patch.object(cli, "need_brief", side_effect=lambda p, i: by[i]), \
                mock.patch.object(lanes, "_return_shape", return_value=""), \
                mock.patch.object(fastmerge, "merge_now", return_value=quick), \
                mock.patch.multiple(train, _full_gate=lambda: False, paused_stop=lambda p: None, fast_land_off=lambda p: False,
                                    _lane_tip=lambda main, b: "a" * 40, pipeline_lane=lambda m, t: False, hook_lane=lambda m, t: False,
                                    _git=lambda *a, **kw: types.SimpleNamespace(stdout="b" * 40, returncode=0),
                                    train=lambda *a, **k: back):
            got = train._quick_land(self.p, self.tmp, list(by))
        train._train_times(self.p, "L", 1, got, by, 600)
        self.ship_event(T0 + 200, T0 + 300)
        self.ship_event(T0 + 600, T0 + 700)
        rows = c.ledger_events(self.p, ["land_train", "ship_done"])
        self.assertEqual(measure.accept_to_live(rows, T0), [100, 500])
        self.assertEqual(measure.accept_to_live(rows, T0 + 200), [500])
        self.assertEqual(measure.accept_to_pushed(rows, T0), [300, 700])
        self.assertEqual(train.last_land(self.p)["live"], [100, 500])
        self.assertEqual(train.last_land(self.p)["pushed"], [300, 700])
        marks = c.ledger_tail(self.p, 100, ["lane_live"])
        self.assertEqual({e["task"]: e["data"]["seconds"] for e in marks}, {"T-1": 100, "T-2": 500})

    def test_malformed_or_backwards_ship_does_not_count(self):
        self.train_event(at=T0 + 500)
        self.ship_event(T0 + 510, T0 + 520, exit=False)
        self.ship_event(T0 + 530, T0 + 525)
        self.assertFalse(train.last_land(self.p)["pushed"])

    def test_a_non_finite_accept_time_is_no_time(self):
        # float() reads "nan" and "inf" as numbers; neither is an accept epoch, so the lane gets no seconds
        for bad in ("nan", "inf", "-inf", True, False):  # a JSON true is not an epoch either
            self.assertIsNone(train._accepted(brief(bad)), bad)
        self.assertEqual(train._accepted(brief("1000000.5")), 1000000.5)
        got = {"merged": ["T-0001"], "minutes": {}, "merged_at": T0 + 500}
        train._train_times(self.p, "land-9", 1, got, {"T-0001": brief("nan")}, 10.0)
        evs = c.ledger_tail(self.p, 50, ["lane_live"])
        self.assertIsNone(evs[0]["data"]["seconds"])

    def test_a_failing_ledger_write_never_stops_the_land(self):
        got = {"merged": ["T-0001"], "minutes": {}}
        with mock.patch.object(c, "log_event", side_effect=OSError("disk full")):
            row = train._train_times(self.p, "land-9", 1, got, {"T-0001": brief(T0)}, 10.0)
        self.assertEqual(row["lanes"], ["T-0001"])

    def test_a_failing_lane_live_write_does_not_cost_the_next_lanes_record(self):
        # only T-0001's lane_live write fails: T-0002 must still get its record, and the land_train event is still written
        real = c.log_event

        def flaky(p, event, *a, **kw):
            if event == "lane_live" and kw.get("task") == "T-0001":
                raise OSError("disk full")
            return real(p, event, *a, **kw)
        got = {"merged": ["T-0001", "T-0002"], "minutes": {}}
        with mock.patch.object(c, "log_event", side_effect=flaky):
            train._train_times(self.p, "land-9", 1, got, {"T-0001": brief(T0), "T-0002": brief(T0)}, 10.0)
        evs = c.ledger_tail(self.p, 50, ["lane_live", "land_train"])
        self.assertEqual([e["task"] for e in evs if e["event"] == "lane_live"], ["T-0002"])
        self.assertEqual(len([e for e in evs if e["event"] == "land_train"]), 1)

    def test_an_accept_epoch_too_big_for_a_float_is_no_time(self):
        # a JSON integer of 401 digits: float() raises OverflowError, which must read as no accept time, not stop the land
        self.assertIsNone(train._accepted(brief(10 ** 400)))
        got = {"merged": ["T-0001"], "minutes": {}, "merged_at": T0 + 500}
        row = train._train_times(self.p, "land-9", 1, got, {"T-0001": brief(10 ** 400)}, 10.0)
        self.assertEqual(row["lanes"], ["T-0001"])
        evs = c.ledger_tail(self.p, 50, ["lane_live"])
        self.assertIsNone(evs[0]["data"]["seconds"])

    def test_a_land_older_than_the_30000_line_window_is_still_found(self):
        # the event index outlives the old fixed tail: a land 30100 lines back (a busy ledger) must still give its status line
        self.train_event(at=T0 + 600)
        with open(os.path.join(self.tmp, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write("".join(json.dumps({"ts": T0, "event": "noise", "data": {"i": i}}) + "\n" for i in range(30100)))
        got = train.last_land(self.p)
        self.assertEqual(got["live"], [600.0])

    def test_a_lane_merged_by_a_one_id_train_writes_its_lane_live(self):
        from sampo import lanes
        b = brief(T0)
        b.id = "T-0001"
        got = {"merged": [b.id], "merged_at": T0 + 500, "gate_runs": 1}
        with mock.patch.object(train, "train", return_value=got), mock.patch.object(c, "read_meta", return_value={}), \
                mock.patch.object(lanes, "drop_landed_target"), mock.patch.object(lanes, "merge"):
            lanes._merge_gated(self.p, b, self.tmp, "topic", "a" * 40, [])
            got["merged"] = []
            with self.assertRaises(c.PolicyError):
                lanes._merge_gated(self.p, b, self.tmp, "topic", "a" * 40, [])
        evs = c.ledger_tail(self.p, 50, ["lane_live"])
        self.assertEqual([e["data"]["seconds"] for e in evs], [500.0])

    def test_direct_train_reports_only_the_lanes_landed_on_trunk(self):
        args = types.SimpleNamespace(id="T-0001,T-0002")
        got = {"merged": ["T-0001"], "merged_at": T0 + 500, "tip": "a" * 40}  # a train that merged names its tip: with none, cmd says that nothing was
        with mock.patch.object(train, "train", return_value=got), mock.patch.object(train, "_cmd_report"), \
                mock.patch.object(c, "find_brief", return_value=brief(T0)), mock.patch.object(train, "start_verify"):
            train.cmd(self.p, args, self.tmp)
            got.update(target="integration")
            train.cmd(self.p, args, self.tmp)
        events = c.ledger_tail(self.p, 50, ["lane_live"])
        self.assertEqual([(e["task"], e["data"]["seconds"]) for e in events], [("T-0001", 500.0)])


class StatusLandLineErrors(unittest.TestCase):
    """T-14166: the status line's land block swallows a read error only, never a bug in the land code."""

    def run_state_line(self, land_error):
        from sampo import cli
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        p = types.SimpleNamespace(dir=tmp, slug="proj-x")
        args = types.SimpleNamespace(cmd="state", line=False, json=False, brief=False)
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(cli, "resolve", return_value=p))
            st.enter_context(mock.patch.object(cli, "_foresight_line"))
            st.enter_context(mock.patch.object(cli, "_holds_line"))
            st.enter_context(mock.patch.object(c, "reconcile_rewind", return_value=None))
            st.enter_context(mock.patch.object(c, "load_briefs", return_value=[]))
            st.enter_context(mock.patch.object(c, "state_dict", return_value={}))
            st.enter_context(mock.patch.object(c, "render_state", return_value="state"))
            st.enter_context(mock.patch.object(c, "unproven_summary", return_value={"n": 0, "counts": {}}))
            st.enter_context(mock.patch("sampo.triggers.noisiest", return_value=None))
            st.enter_context(mock.patch.object(train, "last_land", side_effect=land_error))
            return cli.cmd_state(args)

    def test_a_bug_in_the_land_code_surfaces(self):
        with self.assertRaises(TypeError):
            self.run_state_line(TypeError("last_land bug"))

    def test_a_read_error_leaves_the_status_quiet(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.run_state_line(OSError("ledger unreadable"))
        self.assertIn("state", out.getvalue())


if __name__ == "__main__":
    unittest.main()
