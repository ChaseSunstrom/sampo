"""T-7665: a post-merge verify starved for 21 h behind back-to-back red ships. Its summed wait for the ships of the project is
bounded by one ship_life per unit: the sum is kept on the unit's record (so a new pass, a code re-exec and a respawn keep
it), a verify yields only while the ship runs its suite or rerun (the phases that use the test slots), and a capped wait
is in the ledger with its seconds. A fake clock and a fake ship marker: no process, no real sleep."""
# map-links: plugin/lib/sampo/lanes.py
import json
import os
import types
import unittest.mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes as slanes
from sampo import release, train

SHA = "a" * 40
LIFE = 100.0
START = 1000.0
FOREVER = float("inf")


class FakeTime:
    """The clock lanes reads: sleep moves it on, so a wait of any length takes no time."""

    def __init__(self):
        self.t = START

    def monotonic(self):
        return self.t

    def time(self):
        return self.t

    def sleep(self, s):
        self.t += s


class Reexec(Exception):
    """Stands in for os.execv in the middle of a wait: the process would be replaced there."""


class PmYieldBound(ForemanTestCase):
    def setUp(self):
        super().setUp()
        # T-12639: only the project metadata and post-merge records participate in these waits.
        self.p = c.Project("fixture", self.repo, os.path.join(self.tmp, "state"))
        os.makedirs(slanes._pm_dir(self.p), exist_ok=True)
        c.write_meta(self.p, {})
        self.clock = FakeTime()
        self.phase = os.path.join(self.tmp, "ship-phase.txt")
        self.set_phase("suite")
        self.ship = {"pid": 1, "ticks": 0, "phase_file": self.phase}
        self.ships = [(START, FOREVER)]  # the intervals a ship runs in: back to back for good
        self.reexec_at = None  # the clock reading from which the next wake execs (None: never)
        self.write_record(state="pending")
        for target, attr, kw in (
                (slanes, "time", {"new": self.clock}),
                (release, "ship_life", {"return_value": LIFE}),
                (release, "_claim_alive", {"return_value": False}),
                (train, "_ship_alive", {"side_effect": self.alive}),
                # T-14535: ship_yield's poll waits through wait_ledger, a real select of up to SHIP_YIELD_POLL s that
                # neither the fake clock nor its sleep sees, so the unit's loop never got past its limit (a class in
                # poll at 0% CPU for the whole wall). The poll is the fake clock's sleep, as the test means it to be.
                (c, "wait_ledger", {"side_effect": self.wait_on_clock}),
                (slanes, "_reexec_if_code_changed", {"side_effect": self.wake})):
            patcher = unittest.mock.patch.object(target, attr, **kw)
            patcher.start()
            self.addCleanup(patcher.stop)
        log = unittest.mock.patch.object(c, "log_event")
        self.log = log.start()
        self.addCleanup(log.stop)

    def wait_on_clock(self, p, secs):
        """T-14535: a poll's wait on the fake clock: it moves the clock by secs (through its sleep, which a test may patch)
        and returns False as an unwoken wait does."""
        self.clock.sleep(secs)
        return False

    def alive(self, p):
        now = self.clock.t
        return self.ship if any(a <= now < b for a, b in self.ships) else None

    def wake(self, p=None):
        if self.reexec_at is not None and self.clock.t >= self.reexec_at:
            self.reexec_at = None
            raise Reexec()

    def set_phase(self, name):
        with open(self.phase, "w") as f:
            f.write(f"{name}\n" if name else "")

    def write_record(self, **kv):
        row = {"sha": SHA, "n": 1, "task": "T-0001", "state": "pending", **kv}
        with open(os.path.join(slanes._pm_dir(self.p), f"{SHA}.json"), "w") as f:
            json.dump(row, f)

    def rec(self):
        return slanes._pm_rec(self.p, SHA)

    def wait(self):
        """One wait of a pass on this unit, before the pass runs it: (seconds waited)."""
        return slanes._pm_yield_wait(self.p, SHA) or 0.0

    def wait_until_done(self, limit=50):
        """The waits a verify makes until it runs its unit; a wait that execs is cut short and the new process waits on."""
        total = 0.0
        for _ in range(limit):
            try:
                got = self.wait()
            except Reexec:
                continue
            if not got:
                return total
            total += got
        self.fail("the verify still yielded after its bound")

    # --- the bound: one ship_life of summed yield per unit, whatever restarts ----------------------------------------

    def test_back_to_back_ships_end_the_yield_after_one_ship_life(self):
        self.assertAlmostEqual(self.wait_until_done(), LIFE, places=2)
        self.assertAlmostEqual(self.clock.t, START + LIFE, places=2)
        self.assertEqual(self.wait(), 0.0, "the summed yield reached one ship_life: the unit runs now")

    def test_the_bound_survives_a_code_re_exec_in_the_middle_of_a_wait(self):
        self.reexec_at = START + 60.0  # the wake at 60 s execs: the new process finds the sum on the record
        self.assertAlmostEqual(self.wait_until_done(), LIFE - 60.0, places=2)
        self.assertAlmostEqual(self.clock.t, START + LIFE, places=2)

    def test_the_bound_survives_a_respawn_and_counts_only_the_yield(self):
        self.ships = [(START, START + 30.0), (START + 60.0, FOREVER)]  # a gap of 30 s with no ship between
        self.assertAlmostEqual(self.wait(), 30.0, msg="the first ship ends: the pass waited its 30 s")
        self.assertEqual(self.rec().get("yielded"), 30.0)
        self.clock.t = START + 60.0  # the respawned runner, the next ship starts back to back
        self.assertAlmostEqual(self.wait_until_done(), LIFE - 30.0, places=2,
                               msg="the gap spent none of the bound: 70 s more, 100 s in all")
        self.assertAlmostEqual(self.clock.t, START + 60.0 + LIFE - 30.0, places=2)

    def test_a_completed_unit_drops_its_sum_and_the_next_unit_starts_fresh(self):
        self.wait_until_done()
        slanes.pm_set(self.p, SHA, state="green")
        self.assertIsNone(self.rec().get("yielded"), "the unit ended: its sum is gone")
        self.write_record(state="pending")  # the same merge requeued: its own bound
        self.assertAlmostEqual(self.wait_until_done(), LIFE, places=2)

    def test_the_verify_pass_own_verdict_writer_drops_the_sum(self):  # T-10380: the clear runs in production, not only here
        self.wait_until_done()
        self.assertGreater(self.rec().get("yielded") or 0, 0)
        self.assertTrue(slanes._pm_green_record(self.p, SHA), "the writer pm_verify ends a green unit with")
        self.assertEqual(self.rec()["state"], "green")
        self.assertIsNone(self.rec().get("yielded"))

    def test_a_pending_hold_keeps_the_sum_because_the_unit_is_not_done(self):
        self.assertGreater(self.wait(), 0)
        before = self.rec().get("yielded")
        self.assertGreater(before, 0)
        slanes.pm_set(self.p, SHA, state="pending", holds=1)
        self.assertEqual(self.rec().get("yielded"), before)

    def test_no_ship_is_no_wait_and_no_record_write(self):
        self.ships = []
        self.assertEqual(self.wait(), 0.0)
        self.assertIsNone(self.rec().get("yielded"))

    def test_a_busy_record_lock_does_not_restart_the_wait(self):
        carry = {}
        busy = c.LockTimeout("record lock held")
        with unittest.mock.patch.object(c, "lock", side_effect=busy) as acquire:
            self.assertAlmostEqual(slanes._pm_yield_wait(self.p, SHA, carry), LIFE)
            self.assertNotIn("yielded", self.rec(), "no write without the record lock")
            self.assertEqual(slanes._pm_yield_wait(self.p, SHA, carry), 0.0)
        self.assertTrue(acquire.called)
        self.assertTrue(all(call.kwargs["timeout"] == 0 for call in acquire.call_args_list))
        self.assertEqual(slanes._pm_yield_wait(self.p, SHA, carry), 0.0)
        self.assertFalse(carry)
        self.assertEqual(self.rec()["yielded"], LIFE)
        self.assertEqual(self.rec()["state"], "pending")
        self.assertEqual(self.clock.t, START + LIFE)

    def test_next_poll_persists_the_whole_wait_after_a_busy_record_lock(self):
        lock = c.lock

        def once(*args, **kw):
            if self.clock.t == START + slanes.SHIP_YIELD_POLL:
                raise c.LockTimeout("record lock held")
            return lock(*args, **kw)

        self.reexec_at = START + 2 * slanes.SHIP_YIELD_POLL
        with unittest.mock.patch.object(c, "lock", side_effect=once), self.assertRaises(Reexec):
            self.wait()
        self.assertEqual(self.rec()["yielded"], 2 * slanes.SHIP_YIELD_POLL)
        self.wait_until_done()
        self.assertAlmostEqual(self.clock.t, START + LIFE)

    def test_a_concurrent_completion_does_not_regrow_a_spent_stamp(self):
        def completed(p, secs):
            self.clock.sleep(secs)
            self.write_record(state="green")
        with unittest.mock.patch.object(c, "wait_ledger", side_effect=completed):
            self.assertEqual(self.wait(), slanes.SHIP_YIELD_POLL)
        self.assertNotIn("yielded", self.rec())
        self.assertEqual(self.rec()["state"], "green")

    def test_a_malformed_stamp_cannot_skip_or_extend_a_wait(self):
        for bad in (-1, "101", True, float("inf"), float("nan")):
            with self.subTest(value=bad):
                self.write_record(yielded=bad)
                self.assertEqual(self.wait(), LIFE)
                self.assertEqual(self.wait(), 0.0)

    def test_a_capped_wait_is_in_the_ledger_with_the_seconds_the_unit_waited(self):
        self.wait_until_done()
        events = [call for call in self.log.call_args_list if call.args[1:2] == ("pm_yield_capped",)]
        self.assertEqual(len(events), 1)
        self.assertAlmostEqual(events[0].kwargs["data"]["waited"], LIFE, places=2)

    # --- the phases that use the test slots ---------------------------------------------------------------------------

    def test_an_unreadable_meta_holds_no_ship_claim_and_the_wait_still_returns(self):  # T-10380
        self.ships = []  # no train ship: only the hand ship's claim in meta could hold the slots
        with open(os.path.join(self.p.dir, "meta.json"), "w", encoding="utf-8") as f:
            f.write("{not json")
        self.assertEqual(self.wait(), 0.0)  # no raise: the corrupt meta is no claim
        os.remove(os.path.join(self.p.dir, "meta.json"))
        self.assertEqual(self.wait(), 0.0)  # and a missing one is none either

    def test_a_ship_outside_suite_and_rerun_is_no_wait(self):
        for name in ("prepare", "wait", "bench", "hold", "gates", "finish", ""):
            with self.subTest(phase=name):
                self.set_phase(name)
                t0 = self.clock.t
                self.assertEqual(self.wait(), 0.0)
                self.assertEqual(self.clock.t, t0)
                self.assertIsNone(self.rec().get("yielded"))

    def test_a_ship_in_suite_or_rerun_is_waited_for(self):
        self.set_phase("suite")
        self.assertGreater(self.wait(), 0)
        self.write_record(state="pending")
        self.set_phase("rerun")
        self.assertGreater(self.wait(), 0)

    def test_a_hand_ship_in_suite_is_waited_for_while_the_train_ship_is_outside_its_suite(self):
        self.set_phase("gates")  # the train's detached ship holds no slot, but a hand `sampo ship` runs its suite
        with unittest.mock.patch.object(release, "_claim_alive", return_value=True):
            self.assertAlmostEqual(self.wait_until_done(), LIFE, places=2)

    def test_a_ship_that_names_no_phase_file_still_holds_the_verify_as_before(self):
        self.ship = {"pid": 1, "ticks": 0}
        self.assertAlmostEqual(self.wait_until_done(), LIFE, places=2)

    def set_claim(self, **kv):
        meta = c.read_meta(self.p)
        meta["ship_claim"] = {"pid": 2, "ticks": 0, "started": START, "task": "T-0002", **kv}
        c.write_meta(self.p, meta)

    def test_a_hand_ship_holding_the_claim_yields_only_in_its_suite_or_rerun(self):
        self.ships = []  # no train ship: the hand ship's claim alone
        with unittest.mock.patch.object(release, "_claim_alive", return_value=True):
            for name in ("prepare", "wait", "bench", "hold", "gates", "finish", ""):
                with self.subTest(phase=name):
                    self.set_claim(phase=name)
                    self.assertEqual(self.wait(), 0.0, "a claim outside its suite holds no slot")
            self.set_claim(phase="rerun")
            self.assertGreater(self.wait(), 0)

    def test_a_train_ship_whose_phase_file_cannot_be_read_is_waited_for(self):
        self.ship = {"pid": 1, "ticks": 0, "phase_file": os.path.join(self.tmp, "gone.txt")}
        self.assertAlmostEqual(self.wait_until_done(), LIFE, places=2, msg="missing: the verify yields as before")

    def test_a_train_ship_whose_phase_file_is_a_link_is_waited_for(self):
        gates = os.path.join(self.tmp, "gates.txt")
        with open(gates, "w") as f:
            f.write("gates\n")
        link = os.path.join(self.tmp, "link.txt")
        os.symlink(gates, link)
        self.ship = {"pid": 1, "ticks": 0, "phase_file": link}
        self.assertAlmostEqual(self.wait_until_done(), LIFE, places=2, msg="a link is no phase file: it yields")

    def test_a_hand_ship_names_its_phase_on_its_own_claim_only(self):
        self.set_claim(pid=os.getpid())
        release._phase(types.SimpleNamespace(_project=self.p), "suite")
        self.assertEqual(c.read_meta(self.p)["ship_claim"].get("phase"), "suite")
        self.set_claim(pid=os.getpid() + 1)  # another ship's claim: this ship's phase is not written there
        release._phase(types.SimpleNamespace(_project=self.p), "gates")
        self.assertIsNone(c.read_meta(self.p)["ship_claim"].get("phase"))

    def test_a_ship_phase_file_is_fresh_under_a_random_name(self):
        a = train._new_phase_file(self.tmp)
        b = train._new_phase_file(self.tmp)
        self.assertNotEqual(a, b)
        self.assertEqual(os.path.dirname(a), self.tmp)
        self.assertEqual(os.path.getsize(a), 0, "empty: nothing of an earlier ship")
        self.assertTrue(os.path.basename(a).startswith("phase-"), "a random name, not the pid's")

    def test_a_ship_that_leaves_its_suite_during_a_wait_ends_the_wait_at_the_next_look(self):
        real_sleep = self.clock.sleep
        steps = []

        def sleep_then_finish(s):
            real_sleep(s)
            steps.append(s)
            self.set_phase("finish")  # the ship moves on to its finish, which takes no test slot

        with unittest.mock.patch.object(self.clock, "sleep", side_effect=sleep_then_finish):
            waited = self.wait()
        self.assertEqual(waited, sum(steps))
        self.assertLessEqual(waited, slanes.SHIP_YIELD_POLL + 0.01, "one poll at most")
        self.assertEqual(self.wait(), 0.0)


if __name__ == "__main__":
    unittest.main()
