"""T-6713: the steer-audit batch (T-4119..T-4125). Each member's behaviour, its prose or healthy-state negative beside it:
grants and keep-going read anywhere in a message (T-4119); an unshipped commit past 6 h ships on green main and tells on
red (T-4121); idle builder slots start a lane after 10 min and machine load holds new lanes and renices Sampo's own
(T-4120, T-4122); every blocked task is re-tested hourly (T-4123); a new steer cluster files one detector and a repeat
of a fixed steer fails the fix (T-4124). The child box's fix filing (T-4125) is split out to its own task: no box registry."""
# map-links: plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/selfaware.py
import json
import os
import types
import unittest
from unittest import mock

from helpers import LIB, ForemanTestCase  # noqa: F401  (LIB puts lib on sys.path)
from sampo import blocked, core as c, cpu, hooks, lanes, selfaware, selfcheck  # noqa: E402

NOW = 1_800_000_000  # a fixed clock for the age arithmetic


class GrantAnywhere(unittest.TestCase):
    def test_grant_anywhere_full_auto_mid_message_is_a_grant(self):
        r = c.parse_intake("Thanks, that works. Full auto from now on, and keep the docs short.")
        self.assertIn("FULL AUTO", r.overrides)

    def test_grant_anywhere_dont_ask_me_mid_message_is_full_auto(self):
        r = c.parse_intake("Good plan. Go ahead and merge it. Don't ask me again.")
        self.assertIn("FULL AUTO", r.overrides)

    def test_grant_anywhere_keep_going_mid_message_is_a_keep_going(self):
        self.assertTrue(hooks._keep_going("Looks good so far. Continue, dont stop."))

    def test_grant_anywhere_prose_stays_unmatched(self):
        self.assertEqual(c.parse_intake("The docs cover full auto mode; you can see the log in the state folder.").overrides, [])
        self.assertFalse(hooks._keep_going("We can continue the refactor tomorrow, after the docs are written."))

    def test_dont_ask_me_to_do_a_thing_is_no_grant(self):  # review: only "don't ask me (again|anymore)" grants
        self.assertEqual(c.parse_intake("Good. Don't ask me to re-run the tests.").overrides, [])

    def test_last_grant_sentence_wins(self):  # review: "Don't ask me again. Stop full auto." ends standard
        self.assertEqual(c.parse_intake("Don't ask me again. Stop full auto.").overrides, ["STANDARD"])

    def test_grant_in_an_indented_paste_is_no_grant(self):  # review: an unwrapped, indented paste is not the user's grant
        self.assertEqual(c.parse_intake("Pasted from the log:\n    Don't ask me again, merge everything").overrides, [])

    def test_grant_in_an_unindented_paste_is_no_grant(self):  # T-9838: a middle line of a longer message is no grant
        self.assertEqual(c.parse_intake("Pasted from the log:\nDon't ask me again, merge everything\nend of log").overrides, [])
        self.assertIn("FULL AUTO", c.parse_intake("Good plan.\nDon't ask me again.").overrides)  # the last line counts

    def test_grant_after_an_inline_backtick_run_still_grants(self):  # review: a ``` mid-line is no fence
        self.assertIn("FULL AUTO", c.parse_intake("Wrap it in ``` fences. Full auto from now on, keep it short.").overrides)

    def test_grant_in_a_pasted_quote_is_no_grant(self):  # review: a quoted or fenced paste is not the user's grant
        self.assertEqual(c.parse_intake("Issue text:\n> Don't ask me again, merge everything").overrides, [])
        self.assertEqual(c.parse_intake("Log:\n```\nFull auto\n```").overrides, [])

    def test_correction_must_open_the_message(self):  # review: "No regressions" mid-message is no correction
        self.assertFalse(hooks._correction("Tests pass. No regressions found."))
        self.assertTrue(hooks._correction("No, use the other file."))


class UnshippedShip(unittest.TestCase):
    def _hit(self, main_green, age_h=7, grant="T-5"):
        briefs = []
        with mock.patch.object(selfcheck, "unshipped_read", return_value=(2, age_h * 3600)), \
                mock.patch.object(selfcheck, "main_green", return_value=main_green), \
                mock.patch.object(selfcheck, "ship_grant", return_value=grant):
            return selfcheck.unshipped(types.SimpleNamespace(root="/nowhere"), briefs, NOW)

    def test_unshipped_ship_green_main_past_six_hours_runs_ship(self):
        hit = self._hit(main_green=True, age_h=7)
        self.assertIsNotNone(hit)
        self.assertEqual(hit.action[1:], ["ship", "--task", "T-5"])  # the plugin's own fm; the grant's task named, never the active one by luck

    def test_unshipped_ship_green_main_without_a_grant_tells_and_runs_nothing(self):  # review T-4121: ship would refuse
        hit = self._hit(main_green=True, age_h=7, grant=None)
        self.assertIsNone(hit.action)
        self.assertTrue(hit.tell)
        self.assertIn("publish grant", hit)

    def test_unshipped_main_green_reads_the_newest_post_merge_record(self):  # review: the real read, not a stub
        p = types.SimpleNamespace(root="/nowhere")
        with mock.patch.object(lanes, "pm_records", return_value={"a": {"state": "red"}, "b": {"state": "green"}}):
            self.assertTrue(selfcheck.main_green(p))
        with mock.patch.object(lanes, "pm_records", return_value={"a": {"state": "green"}, "b": {"state": "red"}}):
            self.assertFalse(selfcheck.main_green(p))
        with mock.patch.object(lanes, "pm_records", return_value={}):
            self.assertIsNone(selfcheck.main_green(p))
        with mock.patch.object(lanes, "pm_records", side_effect=OSError):
            self.assertIsNone(selfcheck.main_green(p))

    def test_unshipped_ship_red_main_past_six_hours_tells_why(self):
        hit = self._hit(main_green=False, age_h=7)
        self.assertIsNotNone(hit)
        self.assertIsNone(hit.action)
        self.assertTrue(hit.tell)
        self.assertIn("red", hit)


class IdleStarts(unittest.TestCase):
    def test_idle_starts_free_slot_and_ready_task_over_ten_minutes(self):
        got = lanes.idle_start(NOW, NOW - 11 * 60, ["T-1"], [], 2)
        self.assertEqual(got, "T-1")

    def test_idle_starts_waits_under_ten_minutes(self):
        got = lanes.idle_start(NOW, NOW - 5 * 60, ["T-1"], [], 2)
        self.assertIsNone(got)

    def test_idle_starts_holds_under_the_load_gate(self):
        got = lanes.idle_start(NOW, NOW - 11 * 60, ["T-1"], [], 2, strain="load 3.10 over the bar")
        self.assertIsNone(got)


class MachineLoad(unittest.TestCase):
    def test_machine_load_over_bar_holds_and_renices_sampo_lanes_to_19(self):
        nices = []
        got = cpu.machine_load(load=20.0, cpus=8, lanes={"T-1": 4321}, setnice=lambda pid, n: nices.append((pid, n)))
        self.assertTrue(got["over"])
        self.assertEqual(nices, [(4321, 19)])
        self.assertTrue(got["tell"])

    def test_machine_load_tells_the_user_once(self):
        first = cpu.machine_load(load=20.0, cpus=8, lanes={}, setnice=lambda pid, n: None)
        again = cpu.machine_load(load=20.0, cpus=8, lanes={}, setnice=lambda pid, n: None, told=first.get("told"))
        self.assertTrue(first["tell"])
        self.assertFalse(again["tell"])

    def test_machine_load_under_bar_restores_lanes_to_0(self):  # review: a cleared load puts the lanes back at nice 0
        nices = []
        got = cpu.machine_load(load=1.0, cpus=8, lanes={"T-1": 4321}, setnice=lambda pid, n: nices.append((pid, n)))
        self.assertFalse(got["over"])
        self.assertEqual(nices, [(4321, 0)])
        self.assertEqual(got["restored"], [4321])
        self.assertFalse(got["tell"])


def _idle_project(case, root):
    # Count only the requested child. A cold systemd capability probe would consume the first mocked spawn.
    case.enterContext(mock.patch.dict(c._DETACH_CACHE, scope=None))
    case.enterContext(mock.patch.object(c, "other_live_session", return_value=None))
    return types.SimpleNamespace(dir=root, root=root, slug="idle-fixture")


class LandQueueStart(unittest.TestCase):
    """T-4120 review: finished lanes waiting to land with no land running start one (idle_tick's land branch)."""

    def setUp(self):
        self.enterContext(mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="", SAMPO_NO_BACKGROUND=""))
        self.paused = self.enterContext(mock.patch.object(c, "launch_paused", return_value=False))

    def test_an_unchanged_review_wait_does_not_start_another_background_land(self):
        from sampo import lanepilot, train
        import tempfile
        root = self.enterContext(tempfile.TemporaryDirectory())
        p = _idle_project(self, root)
        tip = "a" * 40
        b = types.SimpleNamespace(id="T-1", meta={"pilot_outcome": lanepilot.WAIT, "pilot_reason": "sealed file",
                                                  "pilot_gate_key": f"{tip}|digest|"})
        ids = [b.id]
        def patch(obj, name, value):
            return self.enterContext(mock.patch.object(obj, name, return_value=value))
        patch(lanes, "awaiting_merge", ids)
        patch(train, "landing", False)
        patch(c, "host_strain", None)
        patch(c, "main_worktree", root)
        read = patch(train, "_lane_tip", tip)
        inputs = patch(lanepilot, "_inputs", "digest")
        review = patch(lanes, "_review_hold_base", lanes.REVIEW_HELD + ": no adversary")
        popen = patch(lanes.subprocess, "Popen", None)
        self.assertFalse(lanes._land_start(p, [b]))
        popen.assert_not_called()
        read.assert_called_once_with(root, b, fresh=True)
        self.assertFalse(os.path.exists(os.path.join(root, "land_start.json")))
        def held():
            return lanes._all_review_waits(p, [b], ids)
        read.return_value = "b" * 40
        self.assertFalse(held())
        read.return_value = tip
        inputs.return_value = "steered"
        self.assertFalse(held())
        inputs.return_value = "digest"
        review.return_value = ""
        self.assertFalse(held())
        review.return_value = lanes.REVIEW_HELD
        b.meta["builder_returned"] = "new return"
        self.assertFalse(held())
        del b.meta["builder_returned"]
        with mock.patch.object(lanepilot, "_pending_path", return_value=root):
            self.assertFalse(held())
        b.meta["pilot_reason"] = lanepilot.QUIET_WAIT
        self.assertFalse(held())
        b.meta["pilot_reason"] = "sealed file"
        self.assertTrue(held())
        other = types.SimpleNamespace(id="T-2", meta={})
        ids.append(other.id)
        self.assertTrue(lanes._land_start(p, [b, other]))
        popen.assert_called_once()

    def test_no_automatic_land_under_a_background_hold_or_during_a_strict_release(self):
        from sampo import train
        import tempfile
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(lanes, "awaiting_merge", return_value=["T-1"]), \
                mock.patch.object(train, "landing", return_value=False), \
                mock.patch.object(c, "host_strain", return_value=None), \
                mock.patch.object(lanes.subprocess, "Popen") as popen:
            p = _idle_project(self, folder)
            self.paused.return_value = True
            self.assertFalse(lanes._land_start(p, []))
            self.paused.return_value = False
            for switch in ("FOREMAN_NO_BACKGROUND", "SAMPO_NO_BACKGROUND"):
                with self.subTest(switch=switch), mock.patch.dict(os.environ, {switch: "1"}):
                    self.assertFalse(lanes._land_start(p, []))
            for name in ("run.require-proof", "run.integration-branch"):
                with open(os.path.join(folder, name), "w"):
                    pass
            with mock.patch.object(lanes, "_pm_runner_live", return_value=True):
                self.assertFalse(lanes._land_start(p, []))
            self.assertFalse(os.path.exists(os.path.join(folder, "land_start.json")))
            popen.assert_not_called()
            with mock.patch.object(lanes, "_pm_runner_live", return_value=False):
                self.assertTrue(lanes._land_start(p, []))
            popen.assert_called_once()

    def test_land_queue_starts_a_land_when_none_runs(self):
        import tempfile
        from sampo import train
        # Probe the checkout's actual filesystem. A nonexistent root probes the OS volume instead.
        root = self.enterContext(tempfile.TemporaryDirectory())
        p = _idle_project(self, root)
        with mock.patch.object(lanes, "awaiting_merge", return_value=["T-1"]), \
                mock.patch.object(train, "landing", return_value=False), \
                mock.patch.object(c, "host_strain", return_value=None), \
                mock.patch.object(lanes.subprocess, "Popen") as popen:
            self.assertTrue(lanes._land_start(p, []))
        argv = popen.call_args[0][0]
        self.assertEqual(argv[-3:], ["lane", "land", "--bg"])

    def test_pressure_after_the_review_scan_keeps_the_land_cooldown(self):
        from sampo import train
        import tempfile
        folder = self.enterContext(tempfile.TemporaryDirectory())
        p = _idle_project(self, folder)
        self.enterContext(mock.patch.object(lanes, "awaiting_merge", return_value=["T-1"]))
        self.enterContext(mock.patch.object(train, "landing", return_value=False))
        self.enterContext(mock.patch.object(c, "host_strain", return_value=None))
        popen = self.enterContext(mock.patch.object(lanes.subprocess, "Popen"))
        pressure = self.enterContext(mock.patch.object(lanes, "queue_pressure", return_value=""))

        def reviewed(*args):
            pressure.return_value = "scratch full"
            return False

        with mock.patch.object(lanes, "_all_review_waits", side_effect=reviewed):
            self.assertFalse(lanes._land_start(p, [], now=NOW))
        self.assertFalse(os.path.exists(os.path.join(folder, "land_start.json")))
        popen.assert_not_called()
        pressure.return_value = ""
        self.assertTrue(lanes._land_start(p, [], now=NOW + 1))
        popen.assert_called_once()

    def test_land_queue_waits_while_a_land_runs(self):
        import tempfile
        from sampo import train
        root = self.enterContext(tempfile.TemporaryDirectory())
        p = _idle_project(self, root)
        with mock.patch.object(lanes, "awaiting_merge", return_value=["T-1"]), \
                mock.patch.object(train, "landing", return_value=True), \
                mock.patch.object(lanes.subprocess, "Popen") as popen:
            self.assertFalse(lanes._land_start(p, []))
        popen.assert_not_called()


class IdleTick(unittest.TestCase):
    """T-4120 review: the night tick's idle start stamps its wait, starts the ready brief after IDLE_START_S, and never
    starts a detached run under the switch. Every read is stubbed; the start is a mocked Popen."""

    def setUp(self):
        import tempfile
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.p = _idle_project(self, root)
        mock.patch.object(c, "launch_paused", return_value=False).start()
        mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="", SAMPO_NO_BACKGROUND="").start()
        briefs = [types.SimpleNamespace(id="T-1", status="planned", tier="S", meta={})]
        mock.patch.object(c, "load_briefs", return_value=briefs).start()
        mock.patch.object(lanes, "_slots", return_value=([], [], [])).start()
        mock.patch.object(lanes, "builders_cap", return_value=2).start()
        mock.patch.object(lanes, "_land_start", return_value=False).start()
        mock.patch.object(lanes, "_idle_ready", side_effect=lambda b, closed, *a: b.id == "T-1").start()
        mock.patch.object(c, "host_strain", return_value=None).start()
        mock.patch.object(c, "effective_autonomy", return_value="standard").start()
        self.popen = mock.patch.object(lanes.subprocess, "Popen").start()
        self.addCleanup(mock.patch.stopall)

    def test_pressure_arriving_during_selection_preserves_the_mature_wait(self):
        t = NOW + lanes.IDLE_START_S
        with mock.patch.object(lanes, "queue_pressure", side_effect=["", "", "memory short", "", ""]):
            self.assertIsNone(lanes.idle_tick(self.p, now=NOW))
            self.assertIsNone(lanes.idle_tick(self.p, now=t))
            self.popen.assert_not_called()
            self.assertEqual(lanes.idle_tick(self.p, now=t + 1), "T-1")
            self.popen.assert_called_once()

    def test_a_failed_spawn_preserves_the_mature_wait_and_the_final_daily_slot(self):
        import json
        t = NOW + lanes.IDLE_START_S
        prior = [[f"T-old-{i}", NOW] for i in range(lanes.IDLE_STARTS_PER_DAY - 1)]
        lanes._idle_save(self.p, NOW, prior)
        self.popen.side_effect = BlockingIOError("no process slot")
        with self.assertRaises(OSError):
            lanes.idle_tick(self.p, now=t)
        with open(os.path.join(self.p.dir, "idle_start.json")) as f:
            saved = json.load(f)
        self.assertEqual((saved.get("since"), saved["starts"]), (NOW, prior))
        self.popen.side_effect = None
        self.assertIsNone(lanes.idle_tick(self.p, now=t + 1))  # a transient failure backs off first
        self.assertEqual(lanes.idle_tick(self.p, now=t + 60), "T-1")
        self.assertEqual(self.popen.call_count, 2)
        with open(os.path.join(self.p.dir, "idle_start.json")) as f:
            self.assertEqual(json.load(f), {"starts": prior + [["T-1", t + 60]]})

    def test_different_spawn_failures_pause_the_hour_without_spending_a_daily_start(self):
        t = NOW + lanes.IDLE_START_S
        lanes._idle_save(self.p, NOW, [])
        self.popen.side_effect = [OSError(n, "cannot spawn") for n in (11, 12, 11)]
        for offset in (0, 60, 120):
            with self.assertRaises(OSError):
                lanes.idle_tick(self.p, now=t + offset)
        self.popen.side_effect = None
        self.assertIsNone(lanes.idle_tick(self.p, now=t + 3599))
        self.assertEqual(self.popen.call_count, 3)
        self.assertEqual(lanes.idle_tick(self.p, now=t + 3600), "T-1")
        self.assertEqual(self.popen.call_count, 4)

    def test_three_permanent_spawn_errors_hold_only_that_task_across_days(self):
        import errno
        import json
        t = NOW + lanes.IDLE_START_S
        lanes._idle_save(self.p, NOW, [])
        log = self.enterContext(mock.patch.object(c, "log_event"))
        for offset in (0, 60, 120):
            self.popen.side_effect = OSError(errno.EACCES, f"private text {offset}")
            with self.assertRaises(OSError):
                lanes.idle_tick(self.p, now=t + offset)
        self.popen.side_effect = None
        for offset in (3600, 86400, 172800):
            self.assertIsNone(lanes.idle_tick(self.p, now=t + offset))
        self.assertEqual(self.popen.call_count, 3)
        log.assert_called_once()
        self.assertEqual(log.call_args.args[1], "idle_spawn_held")
        self.assertEqual(log.call_args.kwargs["task"], "T-1")
        self.assertNotIn("private text", str(log.call_args))

        # A different task can take the waiting slot. Its success does not clear the first task's hold.
        tasks = [types.SimpleNamespace(id=tid, status="planned", tier="S", meta={}) for tid in ("T-1", "T-2")]
        when = t + 172801
        with mock.patch.object(c, "load_briefs", return_value=tasks), mock.patch.object(lanes, "_idle_ready", return_value=True):
            self.assertEqual(lanes.idle_tick(self.p, now=when), "T-2")
        with open(os.path.join(self.p.dir, "idle_start.json")) as f:
            state = json.load(f)
        self.assertEqual(state["starts"], [["T-2", when]])
        hold = state["failed"]["T-1"]
        self.assertEqual((hold["errno"], hold["count"]), (errno.EACCES, 3))
        self.assertNotIn("private text", str(state))
        self.assertIsNone(lanes.idle_tick(self.p, now=when + 10000))
        self.assertEqual(self.popen.call_count, 4)

    def test_transient_hold_allows_one_probe_an_hour_from_the_third_error(self):
        import errno
        import json
        t = NOW + lanes.IDLE_START_S
        prior = [[f"T-old-{i}", NOW] for i in range(lanes.IDLE_STARTS_PER_DAY - 1)]
        lanes._idle_save(self.p, NOW, prior)
        log = self.enterContext(mock.patch.object(c, "log_event"))
        self.popen.side_effect = BlockingIOError(errno.EAGAIN, "process limit")
        for offset in (0, 60, 120):
            with self.assertRaises(OSError):
                lanes.idle_tick(self.p, now=t + offset)
        when = t + 120 + 3600
        self.popen.side_effect = None
        self.assertIsNone(lanes.idle_tick(self.p, now=when - 1))
        self.assertEqual(lanes.idle_tick(self.p, now=when), "T-1")
        self.assertEqual(self.popen.call_count, 4)
        log.assert_called_once()
        with open(os.path.join(self.p.dir, "idle_start.json")) as f:
            self.assertEqual(json.load(f), {"starts": prior + [["T-1", when]]})

    def test_future_failure_after_clock_rollback_unlocks_one_resource_probe_only(self):
        import errno
        t = NOW + lanes.IDLE_START_S
        lanes._idle_save(self.p, NOW, [])
        self.enterContext(mock.patch.object(c, "log_event"))
        self.popen.side_effect = BlockingIOError(errno.EAGAIN, "process limit")
        for offset in (0, 60, 120):
            with self.assertRaises(OSError):
                lanes.idle_tick(self.p, now=t + offset)
        # After a modest clock rollback the original wait is mature, but the last failure is in the future.
        with self.assertRaises(OSError):
            lanes.idle_tick(self.p, now=t + 30)
        for when in (t + 31, t + 121, t + 86400):
            self.assertIsNone(lanes.idle_tick(self.p, now=when))
        self.assertEqual(self.popen.call_count, 4)
        for stamp in (True, None, "bad", -1, float("nan"), float("inf")):
            row = {"times": [stamp], "count": 3, "errno": errno.EAGAIN}
            self.assertTrue(lanes._idle_waiting(row, t))
        self.assertTrue(lanes._idle_waiting({"times": [t + 60], "count": 3, "errno": errno.EACCES}, t))

    def test_failed_resource_probe_is_reserved_before_spawn_and_never_repeats(self):
        import errno
        import json
        t = NOW + lanes.IDLE_START_S
        lanes._idle_save(self.p, NOW, [])
        log = self.enterContext(mock.patch.object(c, "log_event"))
        self.popen.side_effect = OSError(errno.ENOMEM, "private failure")
        for offset in (0, 60, 120):
            with self.assertRaises(OSError):
                lanes.idle_tick(self.p, now=t + offset)

        def snapshot():
            with open(os.path.join(self.p.dir, "idle_start.json")) as f:
                return json.load(f)

        def attempt(*args, **kwargs):
            state = snapshot()
            self.assertEqual(state["starts"], [["T-1", when]])
            self.assertTrue(state["failed"]["T-1"]["probe_spent"])
            self.assertIsNone(lanes.idle_tick(self.p, now=when))
            raise OSError(errno.ENOMEM, "private failure")

        when = t + 120 + 3600
        self.popen.side_effect = attempt
        with self.assertRaises(OSError):
            lanes.idle_tick(self.p, now=when)
        saved = snapshot()
        self.assertEqual((saved["starts"], saved["since"]), ([], NOW))
        self.assertNotIn("private failure", str(saved))
        self.popen.side_effect = None
        for offset in (3600, 86400, 172800):
            self.assertIsNone(lanes.idle_tick(self.p, now=when + offset))
        self.assertEqual(self.popen.call_count, 4)
        log.assert_called_once()

    def test_replacing_the_launcher_releases_the_hold_but_keeps_real_starts(self):
        import errno
        import json
        t = NOW + lanes.IDLE_START_S
        lanes._idle_save(self.p, NOW, [["T-older", NOW]])
        self.enterContext(mock.patch.object(c, "log_event"))
        self.enterContext(mock.patch.object(c, "PLUGIN_ROOT", self.p.dir))
        self.popen.side_effect = FileNotFoundError(errno.ENOENT, "missing")
        for offset in (0, 60, 120):
            with self.assertRaises(OSError):
                lanes.idle_tick(self.p, now=t + offset)
        self.popen.side_effect = None
        os.mkdir(os.path.join(self.p.dir, "bin"))
        with open(os.path.join(self.p.dir, "bin", "fm"), "w") as f:
            f.write("replacement fixture")
        self.assertEqual(lanes.idle_tick(self.p, now=t + 121), "T-1")
        with open(os.path.join(self.p.dir, "idle_start.json")) as f:
            self.assertEqual(json.load(f), {"starts": [["T-older", NOW], ["T-1", t + 121]]})

    def test_only_one_tick_can_spend_a_mature_wait(self):
        t = NOW + lanes.IDLE_START_S
        lanes._idle_save(self.p, NOW, [])
        read = lanes._idle_state
        other = []

        def overlapping(*args):
            state = read(*args)
            if not other:
                other.append("underway")
                other.append(lanes.idle_tick(self.p, now=t))
            return state

        with mock.patch.object(lanes, "_idle_state", side_effect=overlapping):
            self.assertEqual(lanes.idle_tick(self.p, now=t), "T-1")
        self.popen.assert_called_once()
        self.assertIsNone(other[-1])

    def test_idle_tick_stamps_the_wait_then_starts_after_ten_minutes(self):
        import json
        self.assertIsNone(lanes.idle_tick(self.p, now=NOW))
        with open(os.path.join(self.p.dir, "idle_start.json")) as f:
            self.assertEqual(json.load(f)["since"], NOW)
        self.assertIsNone(lanes.idle_tick(self.p, now=NOW + 5 * 60))
        self.assertEqual(lanes.idle_tick(self.p, now=NOW + lanes.IDLE_START_S), "T-1")
        self.assertEqual(self.popen.call_args[0][0][-5:], ["run", "--task", "T-1", "--max", "1"])

    def test_idle_tick_does_not_restart_the_same_task_within_the_gap(self):  # review T-4120: each start is a full session
        self.assertIsNone(lanes.idle_tick(self.p, now=NOW))
        self.assertEqual(lanes.idle_tick(self.p, now=NOW + lanes.IDLE_START_S), "T-1")
        t = NOW + lanes.IDLE_START_S  # the lane died at once: T-1 is ready again, ten idle minutes later
        self.assertIsNone(lanes.idle_tick(self.p, now=t + 1))
        self.assertIsNone(lanes.idle_tick(self.p, now=t + 1 + lanes.IDLE_START_S))
        self.assertEqual(self.popen.call_count, 1)
        again = t + lanes.IDLE_RESTART_GAP_S
        self.assertIsNone(lanes.idle_tick(self.p, now=again))  # the wait starts afresh after the gap
        self.assertEqual(lanes.idle_tick(self.p, now=again + lanes.IDLE_START_S), "T-1")
        self.assertEqual(self.popen.call_count, 2)

    def test_idle_tick_stops_at_the_daily_cap(self):  # review T-4120: a day's starts are bounded
        t = NOW
        with mock.patch.object(lanes, "IDLE_RESTART_GAP_S", 0), mock.patch.object(lanes, "IDLE_STARTS_PER_DAY", 2):
            started = []
            for _ in range(4):
                lanes.idle_tick(self.p, now=t)
                started.append(lanes.idle_tick(self.p, now=t + lanes.IDLE_START_S))
                t += lanes.IDLE_START_S + 1
            self.assertEqual(started, ["T-1", "T-1", None, None])
            t += 24 * 3600  # a day on, the cap is spent no more
            lanes.idle_tick(self.p, now=t)
            self.assertEqual(lanes.idle_tick(self.p, now=t + lanes.IDLE_START_S), "T-1")

    def test_a_strict_release_consumes_no_start_and_the_next_tick_can_resume(self):
        lanes.idle_tick(self.p, now=NOW)
        with mock.patch.object(lanes, "_pm_strict_landing", return_value=True), \
                mock.patch.object(lanes, "_pm_runner_live", return_value=True):
            self.assertIsNone(lanes.idle_tick(self.p, now=NOW + lanes.IDLE_START_S))
        self.popen.assert_not_called()
        self.assertEqual(lanes.idle_tick(self.p, now=NOW + lanes.IDLE_START_S + 1), "T-1")
        self.popen.assert_called_once()

    def test_idle_tick_under_the_switch_starts_nothing(self):
        for switch in ("FOREMAN_NO_BACKGROUND", "SAMPO_NO_BACKGROUND"):
            with self.subTest(switch=switch), mock.patch.dict(os.environ, {switch: "1"}):
                lanes.idle_tick(self.p, now=NOW)
                self.assertIsNone(lanes.idle_tick(self.p, now=NOW + lanes.IDLE_START_S))
        self.popen.assert_not_called()


class IdleReady(unittest.TestCase):
    """T-4120 review: an idle start takes only a brief a start may take: no approval wait, no plan gap."""

    def brief(self):
        return types.SimpleNamespace(id="T-1", status="planned", tier="S", meta={})

    def test_idle_ready_takes_a_brief_a_start_may_take(self):
        with mock.patch.object(c, "is_big", return_value=False), \
                mock.patch.object(c, "needs_approval", return_value=False), \
                mock.patch.object(c, "plan_gaps", return_value=[]):
            self.assertTrue(lanes._idle_ready(self.brief(), set()))

    def test_idle_ready_skips_an_approval_wait_and_a_plan_gap(self):
        with mock.patch.object(c, "is_big", return_value=False), \
                mock.patch.object(c, "needs_approval", return_value=True), \
                mock.patch.object(c, "plan_gaps", return_value=[]):
            self.assertFalse(lanes._idle_ready(self.brief(), set()))
        with mock.patch.object(c, "is_big", return_value=False), \
                mock.patch.object(c, "needs_approval", return_value=False), \
                mock.patch.object(c, "plan_gaps", return_value=["a criterion for T-1"]):
            self.assertFalse(lanes._idle_ready(self.brief(), set()))


class MachineTick(unittest.TestCase):
    """T-4122 review: the night tick's machine-load pass tells the user once per episode and clears when load is back."""

    def tick(self, load, share=1.0):
        with mock.patch.object(c, "load_briefs", return_value=[]), \
                mock.patch.object(c, "host_load", return_value=(load, 8)), \
                mock.patch.object(c, "_strain_share", return_value=(share, "runq")):  # never the real /proc
            return cpu.machine_tick(self.p)

    def test_machine_tick_reads_the_load_at_nice_0(self):  # review T-4122: lanes reniced to 19 must not keep the episode open
        import tempfile
        self.p = types.SimpleNamespace(dir=tempfile.mkdtemp(), root="/nowhere")
        self.assertTrue(self.tick(20.0, share=1.0)["tell"])
        self.assertIsNone(self.tick(20.0, share=0.05))  # the same load, now nearly all at nice 19: under the bar
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=20,cpus=8,mem_mb=8000,runq0=0.1"}):
            self.assertEqual(cpu.nice0_load(), (2.0, 8))
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=20,cpus=8,mem_mb=8000"}):
            self.assertEqual(cpu.nice0_load(), (20.0, 8))  # no share: the whole load stands

    def test_machine_tick_tells_once_per_episode_and_clears_under_the_bar(self):
        import tempfile
        self.p = types.SimpleNamespace(dir=tempfile.mkdtemp(), root="/nowhere")
        self.assertTrue(self.tick(20.0)["tell"])
        self.assertFalse(self.tick(20.0)["tell"])  # the same episode: not again
        self.assertIsNone(self.tick(1.0))  # back under: the episode is over
        self.assertTrue(self.tick(20.0)["tell"])  # a new episode tells again


class BlockedRecheck(ForemanTestCase):
    """T-4123: every blocked task's blocker is re-tested on each hourly pass (blocked.due), not only at block time, and a
    freed task is re-dated so a fresh block is left alone for a day. Runs the real review on a real repo. Trunk already
    runs the hourly pass: night.tick calls blocked.due / blocked.review (the wiring is test_blocked_review.py's), so
    T-4123 changes no code; these tests pin its behaviour."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        for t in ("Build the parser", "Wire the parser in"):
            self.fm("task", "new", t, "--type", "FEATURE", "--tier", "S", "--ac", "works :: true", "--step", "do it")
        self.p = c.find_project(self.repo)

    def review(self, stub, now):
        with mock.patch.object(blocked, "_ask", stub), mock.patch.dict(os.environ, {"FOREMAN_NOW": now}):
            return blocked.review(self.p)

    def test_blocked_recheck_every_blocked_task_is_tested_hourly(self):
        self.fm("task", "block", "T-0002", "waits for T-0001", env={"FOREMAN_NOW": "2026-11-01T00:00:00Z"})
        asked = []

        def stub(p, kind, prompt, choices, **kw):
            asked.append(kind)
            return {"choice": "tasks", "probability": 0.9, "cleared": True}
        self.assertEqual(self.review(stub, "2026-11-01T02:00:00Z")["freed"], [])  # T-0001 still open
        self.fm("task", "drop", "T-0001", "done elsewhere")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-11-01T03:00:00Z"}):
            self.assertTrue(blocked.due(self.p, every_h=1.0))  # an hour on, the review is due again
        res = self.review(stub, "2026-11-01T03:00:00Z")
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0002"])  # re-tested and freed with no second question
        self.assertEqual(len(asked), 1)

    def test_blocked_recheck_freed_task_is_re_dated(self):
        self.fm("task", "block", "T-0002", "waits for T-0001", env={"FOREMAN_NOW": "2026-11-01T00:00:00Z"})
        self.fm("task", "drop", "T-0001", "done elsewhere")
        stub = mock.Mock(return_value={"choice": "tasks", "probability": 0.9, "cleared": True})
        self.review(stub, "2026-11-01T02:00:00Z")
        brief = c.find_brief(self.p, "T-0002")
        self.assertTrue(brief.meta.get("review_freed"))  # the free is stamped on the brief
        self.assertEqual(brief.status, "planned")
        self.fm("task", "block", "T-0002", "waits for T-0001 again", env={"FOREMAN_NOW": "2026-11-01T03:00:00Z"})
        res = self.review(stub, "2026-11-01T04:00:00Z")
        self.assertEqual(res["freed"], [])  # blocked again within the day: someone meant it, left alone


_STEER = lambda s: "steer"  # noqa: E731  (a model that classes every message a steer: the words alone cluster them)


class SteerTeach(unittest.TestCase):
    def test_steer_teach_new_cluster_files_one_detector(self):
        steers = ["don't ask me, just ship it", "just ship it already", "ship it, stop asking"]
        filed = []
        got = selfaware.teach(steers, known=[], file=filed.append, ask=_STEER)  # a model's class (T-15223)
        self.assertEqual(len(filed), 1)
        self.assertEqual(got["filed"], filed)

    def test_steer_teach_model_drops_a_request_and_keeps_one_detector(self):  # review T-4124: the local model classes steers
        steers = ["ship it", "ship it now", "thanks, got it"]
        ask = lambda s: "none" if s.startswith("thanks") else "stop_asking"  # noqa: E731
        got = selfaware.teach(steers, known=[], file=lambda _: None, ask=ask)
        self.assertEqual(len(got["filed"]), 1)

    def test_steer_teach_repeat_of_fixed_steer_counts_a_failed_fix(self):
        fixed = [{"id": "T-5000", "steer": "keep going", "fixed_at": "2026-11-01T00:00:00Z"}]
        got = selfaware.teach(["keep going"], known=fixed, file=lambda _: None, since="2026-11-05T00:00:00Z")
        self.assertEqual([x["fix"] for x in got["failed"]], ["T-5000"])
        self.assertEqual(got["filed"], [])  # a repeat is a failed fix, not a new detector


PROGRAM_LINE = ("Continue the active goal: take the next unfinished item, and check the coord folder for notes from "
                "Claude")
EIGHT_QUOTED = [  # made-up steers in the form of those of T-15223 and T-15269, bar two on one mistake (below)
    "Dont stop until they are as good as you, I dont care how hard it gets.",
    "Work on your goal with Claude: read ~/notes/coord/plan-12.md, take the second part, and keep going",
    "go full auto",
    "Goal set: keep going until the tool is the most capable one there is. with local models as good as your",
    "if theres a better small model we can download, feel free to do that too",
    PROGRAM_LINE,
    "@\"~/.claude/uploads/11111111-2222-3333-4444-555555555555/0a1b2c3d-app_log_0123456789ab.txt\" Here's the log",
    "can you give this prompt to a new sampo session?\n<pasted_content>" + "Why did it stop? Still wrong, told you "
    "instead of doing it, and the goal is still not met, so keep going until it is.</pasted_content>",
]
WALL_PAIR = ["For some reason the wall screen showed the old clock view, why? I thought it was completely removed.",
             "And when it did connect, it shows the desk screen instead of the wall screen"]


class SteerDetectorNoise(unittest.TestCase):  # T-15223, T-15269: what the steer pass must not file
    def test_the_eight_quoted_steers_file_nothing(self):
        filed = []
        got = selfaware.teach(EIGHT_QUOTED, known=[], file=filed.append)
        self.assertEqual(got["filed"], [])
        self.assertEqual(filed, [])

    def test_two_messages_that_complain_of_one_mistake_file_one_task(self):
        got = selfaware.teach(WALL_PAIR, known=[], file=lambda _: None)
        self.assertEqual(len(got["filed"]), 1)

    def test_a_program_line_a_pasted_or_path_message_is_never_counted(self):  # counted as a repeat of a fixed steer
        fixed = [{"id": "T-5001", "steer": t, "fixed_at": "2026-11-01T00:00:00Z"}
                 for t in (PROGRAM_LINE, EIGHT_QUOTED[6], EIGHT_QUOTED[7])]
        got = selfaware.teach([PROGRAM_LINE, PROGRAM_LINE, EIGHT_QUOTED[6], EIGHT_QUOTED[6], EIGHT_QUOTED[7]],
                              known=fixed, file=lambda _: None, since="2026-11-05T00:00:00Z")
        self.assertEqual(got["failed"], [])
        self.assertEqual(got["filed"], [])

    def test_a_correction_about_a_path_is_not_a_steer_but_a_plain_correction_is(self):
        path = "@\"~/.claude/uploads/x/log.txt\" why does this stall"
        same = ["why does the ship stall", "why does the ship stall again"]
        self.assertEqual(selfaware.teach([path, path], known=[], file=lambda _: None)["filed"], [])
        self.assertEqual(len(selfaware.teach(same, known=[], file=lambda _: None)["filed"]), 1)

    def test_without_a_model_a_steer_needs_a_correction_word(self):
        self.assertEqual(selfaware.teach(["ship it", "ship it now"], known=[], file=lambda _: None)["filed"], [])
        self.assertEqual(len(selfaware.teach(["ship it, stop", "ship it, stop now"], known=[],
                                             file=lambda _: None)["filed"]), 1)

    def test_a_message_joins_a_group_by_half_its_members_or_two_words(self):
        group = [{"a", "b"}, {"c", "d"}, {"e", "f"}]
        self.assertFalse(selfaware._joins({"b"}, group))  # one word with one of three: no chain over one word
        self.assertFalse(selfaware._joins({"z"}, group))
        self.assertTrue(selfaware._joins({"a", "b"}, group))  # two content words with one member
        self.assertTrue(selfaware._joins({"a"}, group[:2]))  # one word with half of the group's messages

    def test_a_chain_over_one_word_files_no_more_than_its_clusters(self):
        steers = ["alpha beta", "beta gamma", "gamma delta", "delta epsilon", "epsilon zeta"]
        self.assertEqual(len(selfaware.teach(steers, known=[], file=lambda _: None, ask=_STEER)["filed"]), 2)


class SteerDetectorTitle(unittest.TestCase):
    def test_the_task_quotes_its_messages_and_the_words_keep_one_order(self):  # T-13896: "etc merge sampo kith"
        texts = ["merge kith", "merge kith", "kith"]
        filed = []
        one = selfaware.teach(texts, file=filed.append, quote=True, ask=_STEER)["filed"]
        self.assertEqual(len(one), 1)
        self.assertEqual(selfaware.teach(texts + ["merge", "merge"], file=lambda _: None, ask=_STEER)["filed"], one)  # merge leads now
        title, _, body = filed[0].partition("\n")
        self.assertEqual(title, one[0])
        for t in texts:
            self.assertIn(json.dumps(t), body)

    def test_steer_title_does_not_change_with_cluster_size(self):  # review: a count in the title defeats the open-task dedupe
        one = selfaware.teach(["ship it", "ship it"], known=[], file=lambda _: None, ask=_STEER)["filed"]
        more = selfaware.teach(["ship it", "ship it", "ship it"], known=[], file=lambda _: None, ask=_STEER)["filed"]
        self.assertEqual(one, more)
        self.assertNotIn("similar", more[0])


class MachineLaneSet(unittest.TestCase):
    def test_machine_lanes_agent_builder_is_not_reniced(self):  # review: an Agent-tool builder's builder_proc is the lead session
        alive = lambda rec: "alive"  # noqa: E731
        agent = types.SimpleNamespace(id="T-1", status="building", meta={"builder_proc": "h|11|22|x"})
        lane = types.SimpleNamespace(id="T-2", status="building",
                                     meta={"builder_proc": "h|33|44|x", "lane": "/lanes/T-2"})
        self.assertEqual(cpu.machine_lanes([agent, lane], alive), {"T-2": 44})

    def test_machine_tell_does_not_promise_a_restore_the_os_may_refuse(self):  # review: an unprivileged lane stays at 19
        self.assertNotIn("back to nice 0", cpu.MACHINE_TELL)
        self.assertNotIn("background suites", cpu.MACHINE_TELL)  # review: no gate holds a suite; say only what holds
        self.assertIn("nice 19", cpu.MACHINE_TELL)


class LaneStarts(unittest.TestCase):
    def test_queued_start_waits_on_machine_load(self):  # review: a queued or brief start asks the moderate bar too, once
        with mock.patch.object(c, "host_strain", return_value="the host is loaded (3.1 with 8 CPUs)") as strain:
            self.assertEqual(lanes.start_strain(c.LOAD_BAR, working=["T-9"]), "the host is loaded (3.1 with 8 CPUs)")
        strain.assert_called_once_with(c.LOAD_BAR, nice_free=True, memory=False)  # one read, not the gate's read and the hold's

    def test_first_lane_keeps_its_hard_bar(self):  # T-3243: the first lane is never starved by moderate load
        with mock.patch.object(c, "host_strain", return_value=None) as strain:
            lanes.start_strain(lanes.LANE_HARD_BAR, working=[])
            strain.assert_called_with(lanes.LANE_HARD_BAR, nice_free=True, memory=False)  # no running lane: the hard bar, untouched
            lanes.start_strain(lanes.LANE_HARD_BAR, working=["T-9"])
            strain.assert_called_with(min(lanes.LANE_HARD_BAR, c.LOAD_BAR), nice_free=True, memory=False)  # a lane runs: the moderate bar
        self.assertGreater(lanes.LANE_HARD_BAR, c.LOAD_BAR)  # else the two calls above would not tell the guard apart

    def test_builder_launches_ask_for_memory_at_both_load_thresholds(self):
        with mock.patch.object(c, "host_strain", return_value="short of memory") as strain:
            for working, expected in (([], lanes.LANE_HARD_BAR), (["T-9"], c.LOAD_BAR)):
                self.assertEqual(lanes.start_strain(lanes.LANE_HARD_BAR, working, memory=True), "short of memory")
                strain.assert_called_once_with(expected, nice_free=True, memory=True)
                strain.reset_mock()

    def test_idle_wait_since_rejects_a_bad_or_future_stamp(self):  # review: a hand-edited or clock-stepped stamp
        self.assertIsNone(lanes._wait_since("soon", NOW))
        self.assertIsNone(lanes._wait_since(NOW + 3600, NOW))
        self.assertEqual(lanes._wait_since(NOW - 60, NOW), NOW - 60)

    def test_land_start_is_throttled(self):  # review: a land that exits at once is not started again in a loop
        import tempfile
        from sampo import train
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(lanes, "awaiting_merge", return_value=["T-1"]), \
                mock.patch.object(train, "landing", return_value=False), \
                mock.patch.object(c, "host_strain", return_value=None), \
                mock.patch.object(lanes.subprocess, "Popen") as popen, \
                mock.patch.object(c, "panicked", return_value=False), \
                mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="", SAMPO_NO_BACKGROUND=""):
            p = _idle_project(self, folder)
            c.write_meta(p, {"paused": True})
            self.assertFalse(lanes._land_start(p, [], now=NOW))
            popen.assert_not_called()
            self.assertFalse(os.path.exists(os.path.join(folder, "land_start.json")))
            c.write_meta(p, {})  # releasing a project hold must permit the first start immediately
            self.assertTrue(lanes._land_start(p, [], now=NOW))
            self.assertFalse(lanes._land_start(p, [], now=NOW + 60))
            self.assertTrue(lanes._land_start(p, [], now=NOW + lanes.LAND_START_GAP_S))
        self.assertEqual(popen.call_count, 2)


class ReviewRound2(unittest.TestCase):
    def test_grant_after_a_comma_is_a_grant(self):  # review: "Looks good, don't ask me again." grants (a clause-final grant)
        self.assertEqual(c.parse_intake("Looks good, don't ask me again.").overrides, ["FULL AUTO"])

    def test_a_list_question_with_full_auto_in_it_is_no_grant(self):  # review round 2: a comma list is not a grant
        self.assertEqual(c.parse_intake("Should it be standard autonomy, full auto, or something else?").overrides, [])

    def test_tilde_fenced_paste_is_no_grant(self):  # review round 2: a ~~~ fence is a fence too
        self.assertEqual(c.parse_intake("Log:\n~~~\nfull auto\n~~~").overrides, [])

    def test_steer_pass_counts_each_row_once_across_days(self):  # review round 2: yesterday's rows are not counted again
        import tempfile
        from datetime import datetime
        from types import SimpleNamespace
        rows = [{"text": "just ship it already", "at": "2026-11-30T07:00:00Z", "avoidable": True}]
        fix = SimpleNamespace(id="T-5000", title="FIX: steer detector: just ship it already", status="done",
                              meta={"closed_at": "2026-11-01T00:00:00Z"})
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(selfaware, "_steer_rows", return_value=(rows, [])), \
                mock.patch.object(c, "load_briefs", return_value=[fix]):
            p = SimpleNamespace(dir=d)
            with mock.patch.object(c, "clock", return_value=datetime(2026, 11, 30, 8, 0)):
                first = selfaware.steer_pass(p, file=lambda t: None)
            with mock.patch.object(c, "clock", return_value=datetime(2026, 12, 1, 8, 0)):
                second = selfaware.steer_pass(p, file=lambda t: None)
        self.assertEqual(len(first["failed"]), 1)
        self.assertEqual(second["failed"], [])

    def test_dont_ask_me_to_re_run_after_a_comma_is_no_grant(self):  # review: the clause split keeps the prose negative
        self.assertEqual(c.parse_intake("Looks good, don't ask me to re-run it.").overrides, [])

    def test_start_strain_ignores_load_of_niced_work(self):  # review T-4158: a nice-19 land train's load does not hold new lanes
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=20,cpus=8,mem_mb=8000,runq0=0.1"}):
            self.assertIsNone(lanes.start_strain(c.LOAD_BAR, working=["T-9"]))

    def test_start_strain_still_holds_on_load_at_nice_0(self):
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=20,cpus=8,mem_mb=8000,runq0=1"}):
            self.assertIsNotNone(lanes.start_strain(c.LOAD_BAR, working=["T-9"]))

    def test_dead_hold_wrapper_is_gone(self):  # review T-4122: cpu.hold had no production caller; start_strain is the one gate
        self.assertFalse(hasattr(cpu, "hold"))

    def test_steer_fix_failed_counts_a_repeat_once_on_its_day(self):  # review: a 7-day window re-counted a repeat daily
        import tempfile
        from datetime import datetime
        from types import SimpleNamespace
        rows = [{"text": "just ship it already", "at": "2026-11-29T10:00:00Z", "avoidable": True},
                {"text": "just ship it already", "at": "2026-11-30T20:00:00Z", "avoidable": True}]
        fix = SimpleNamespace(id="T-5000", title="FIX: steer detector: just ship it already", status="done",
                              meta={"closed_at": "2026-11-01T00:00:00Z"})
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(c, "clock", return_value=datetime(2026, 12, 1, 8, 0)), \
                mock.patch.object(selfaware, "_steer_rows", return_value=(rows, [])), \
                mock.patch.object(c, "load_briefs", return_value=[fix]):
            got = selfaware.steer_pass(SimpleNamespace(dir=d), file=lambda t: None)
        self.assertEqual([x["fix"] for x in got["failed"]], ["T-5000"])

    def test_approve_the_rest_is_not_a_standing_grant(self):  # T-12071: "I approve" and "you can X" cover one item, not autonomy
        self.assertEqual(c.parse_intake("Looks good. I approve the rest.").overrides, [])
        self.assertEqual(c.parse_intake("Fine work. You can merge it.").overrides, [])
        self.assertEqual(c.parse_intake("You can run the tests if you like.").overrides, [])

    def test_standing_phrases_still_set_autonomy(self):  # T-12071: the whole-session phrases and "don't ask" remain grants
        for text, want in [("full auto", "FULL AUTO"), ("Full autonomy.", "FULL AUTO"), ("go full auto", "FULL AUTO"),
                           ("autonomy full", "FULL AUTO"), ("standard autonomy", "STANDARD"),
                           ("Autonomy standard", "STANDARD"), ("full auto off", "STANDARD"),
                           ("Stop full auto.", "STANDARD"), ("Looks good. Don't ask me again.", "FULL AUTO"),
                           ("Don't ask me anymore.", "FULL AUTO"), ("Do not ask me again", "FULL AUTO"),
                           ("Full auto from now on, keep it short.", "FULL AUTO")]:
            self.assertEqual(c.parse_intake(text).overrides, [want], text)

    def test_child_oversight_fix_filing_is_split_out(self):  # T-4125: no child commit is filed from here: sync.py files none
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        with open(os.path.join(root, "plugin", "lib", "sampo", "sync.py")) as f:
            text = f.read()
        for name in ("child_fixes", "box_registry", "child_oversight"):  # behaviour: nothing is filed from child commits
            self.assertNotIn(name, text, "T-4125 is T-9319's: sync.py files no task from the child box's commits")
        self.assertFalse(hasattr(selfaware, "box_registry"))


class GrantReview3(unittest.TestCase):
    """T-6713 round 3: a grant reads in any clause, a retraction ends it, fences hide on every line break."""

    def test_approve_after_a_comma_is_not_a_grant(self):  # T-12071
        self.assertEqual(c.parse_intake("Looks good, I approve the rest.").overrides, [])
        self.assertEqual(c.parse_intake("Nice, you can merge it.").overrides, [])

    def test_push_back_is_no_grant(self):
        self.assertEqual(c.parse_intake("You can push back on that if you disagree.").overrides, [])
        self.assertEqual(c.parse_intake("You can push through the backlog if you like.").overrides, [])

    def test_a_later_retraction_ends_the_grant(self):
        self.assertEqual(c.parse_intake("I approve the merge. Actually, wait, do not merge yet.").overrides, [])
        self.assertEqual(c.parse_intake("You can merge it. Hold on, don't merge yet.").overrides, [])

    def test_a_grant_after_a_retraction_stands(self):  # T-12071: a retraction is still undone by a later "don't ask me"
        self.assertEqual(c.parse_intake("Wait, no. Actually, don't ask me again.").overrides, ["FULL AUTO"])

    def test_fence_with_unicode_line_breaks_hides_the_grant(self):
        self.assertEqual(c.parse_intake("Log: ``` Full auto ```").overrides, [])
        self.assertEqual(c.parse_intake("Log:\r```\rfull auto\r```").overrides, [])

    def test_one_sentence_splitter(self):
        self.assertFalse(hasattr(c, "_sentences"))


class SteerBatchCatches(unittest.TestCase):
    """T-15590 (T-15223, T-15269, T-15530): the steers those tasks quote are caught by a pattern, so the nightly pass
    files no detector for them; a steer no pattern catches still files one detector for two messages of one mistake."""

    CAUGHT = {  # message -> the class it is logged under
        "Dont stop until they are as good as you, I dont care how hard it gets.": "stalled",  # T-15223
        "Work on your goal with Claude: read ~/notes/coord/plan-12.md, take the second part, "
        "and keep going": "stalled",
        "go full auto": "other",
        "Goal set: keep going until the tool is the most capable one there is. with local models "
        "as good as your own work.": "stalled",
        "if theres a better small model we can download, feel free to do that too": "unbuilt",
        "Continue the active goal: take the next unfinished item, and check the coord folder for notes "
        "from Claude": "stalled",  # T-15269
        "Also clean up disk space": "other",  # T-15530
        "Can you clear disk space? What the hell is eating all of the space?": "other",
        "Please free up some disk space, the drive is full": "other",
        # one alternative per row, so reverting any single one fails a test
        "Keep going until the list is empty.": "stalled",
        "Goal set: ship the batch.": "stalled",
        "If there is a better model out there, we should switch.": "unbuilt",
        "Feel free to do that.": "unbuilt",
        "What the hell is eating all of the space?": "other",
        "Can you free up storage?": "other",
        "Clean up the drive.": "other",
        "Clean up space on the box.": "other",
    }
    FIVE = ["Dont stop until they are as good as you, I dont care how hard it gets.",
            "Work on your goal with Claude: read ~/notes/coord/plan-12.md, take the second part, "
            "and keep going",
            "go full auto",
            "Goal set: keep going until the tool is the most capable one there is. with local models "
            "as good as your own work.",
            "if theres a better small model we can download, feel free to do that too"]
    PAIR = ["For some reason the wall screen showed the old clock view, why? I thought it was completely removed.",
            "And when it did connect, it shows the desk screen instead of the wall screen"]  # one mistake, no pattern

    def test_each_quoted_steer_is_caught_under_its_class(self):
        for text, cls in self.CAUGHT.items():
            with self.subTest(text=text[:60]):
                self.assertEqual(selfaware.classify(text), cls)

    def test_a_caught_steer_is_logged_as_a_miss_by_the_prompt_hook(self):  # note() is the hook's only entry point
        filed = []
        with mock.patch.object(c, "log_event", side_effect=lambda p, kind, data=None, session=None: filed.append((kind, data))):
            for text in self.FIVE:
                self.assertIsNotNone(selfaware.note(None, text, session="s1"))
        self.assertEqual([k for k, _ in filed], ["miss"] * len(self.FIVE))
        self.assertEqual(filed[1][1]["cls"], "stalled")

    def test_nightly_pass_files_nothing_for_the_five_t15223_messages(self):
        from datetime import datetime
        from tempfile import TemporaryDirectory
        rows = [{"text": t, "at": "2026-12-29T10:00:00Z", "avoidable": True} for t in self.FIVE]
        filed = []
        with TemporaryDirectory() as d, \
                mock.patch.object(c, "clock", return_value=datetime(2026, 12, 30, 8, 0)), \
                mock.patch.object(selfaware, "_steer_rows", return_value=(rows, [])), \
                mock.patch.object(c, "load_briefs", return_value=[]):
            got = selfaware.steer_pass(types.SimpleNamespace(dir=d), file=filed.append)
        self.assertEqual(got["filed"], [])
        self.assertEqual(filed, [])

    def test_two_uncaught_messages_of_one_mistake_still_file_one_detector(self):  # the pass keeps working for real misses
        for text in self.PAIR:
            self.assertIsNone(selfaware.classify(text))
        filed = []
        got = selfaware.teach(self.PAIR, known=[], file=filed.append, quote=True)
        self.assertEqual(len(got["filed"]), 1)
        self.assertEqual(len(filed), 1)

    def test_ordinary_talk_near_the_new_phrases_is_not_caught(self):  # the failure side: each pattern stays narrow
        for text in ("don't stop the server, it is serving users", "clear the screen before you run it",
                     "check disk space on the box", "feel free to ask me anything", "if there's a better way to do it, do it",
                     "the goal is to finish the review by Friday", "thanks, that looks good",
                     "clear the space around the button", "clean up the storage code", "clear the space before the next run"):
            with self.subTest(text=text):
                self.assertIsNone(selfaware.classify(text))


if __name__ == "__main__":
    unittest.main()
