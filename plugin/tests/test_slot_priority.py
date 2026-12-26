"""T-4570: a waiting builder's run goes before a queued post-merge-verify class, up to a bound; and every run's record
says how long it ran, waited and held slots, and of which kind, so who held the slots is on disk, not rebuilt."""
import os
import subprocess
import sys
import threading
import time
from unittest import mock

from helpers import ForemanTestCase

import run
from sampo import core as c


class SlotCase(ForemanTestCase):
    """A pool of one slot in the test's own folder, and the process-wide slot state reset."""

    def setUp(self):
        super().setUp()
        env = {"XDG_RUNTIME_DIR": self.tmp, "SAMPO_SLOTS": "1"}  # one pool slot
        self.patch = mock.patch.dict(os.environ, env)
        self.patch.start()
        for k in (run.SLOT_ENV, "FOREMAN_SLOT", "FOREMAN_SLOTS", "SAMPO_SLOT_PRIORITY", "FOREMAN_SLOT_PRIORITY",
                  run.LOW_ENV, "FOREMAN_SLOT_LOW"):
            os.environ.pop(k, None)
        self.addCleanup(self.patch.stop)
        for name, val in (("_SAID", []), ("_LOW", {"until": None}), ("_DEFER", {"first": None}),
                          ("_HELD", {"n": 0, "until": 0.0})):
            m = mock.patch.object(run, name, val)
            m.start()
            self.addCleanup(m.stop)
        self.folder = run._slot_folder()

    def hold(self):
        """The one pool slot, held by a thread until the returned event is set."""
        held, free = threading.Event(), threading.Event()

        def body():
            with run.cpu_slot(wait=5, poll=0.01):
                held.set()
                free.wait(30)

        t = threading.Thread(target=body, daemon=True)
        t.start()
        self.addCleanup(lambda: (free.set(), t.join(30)))
        self.assertTrue(held.wait(5), "the slot was not free")
        return free

    def hold_elsewhere(self):
        """T-4993: the one pool slot, held by another process until the returned event-like's set(): a holder in this
        process counted the waiting builder (same pid) as already holding one, so the low class saw nobody needy and
        raced it for the freed slot (it won on a macOS runner). Another run is what holds a slot in real use."""
        child = subprocess.Popen(
            [sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import run\n"
             "with run.cpu_slot(wait=5, poll=0.01):\n    print('held', flush=True)\n    sys.stdin.read()\n",
             os.path.dirname(os.path.abspath(run.__file__))],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

        class Free:
            def set(self):
                if child.stdin and not child.stdin.closed:
                    child.stdin.close()
                child.wait(30)
        free = Free()
        self.addCleanup(lambda: (free.set(), child.stdout.close()))
        self.assertEqual(child.stdout.readline().strip(), "held", "the slot was not free")
        return free

    def markers(self, prefix):
        return [x for x in os.listdir(self.folder) if x.startswith(prefix)]

    def wait_for(self, what, secs=5):
        end = time.monotonic() + secs
        while time.monotonic() < end:
            if what():
                return True
            time.sleep(0.01)
        return what()


class LowYieldsToBuilders(SlotCase):
    def test_a_waiting_builder_takes_a_freed_slot_before_a_queued_low_class(self):
        for _ in range(3):  # without the yield the two poll for it and either may win: three rounds
            free, order, lock = self.hold_elsewhere(), [], threading.Lock()

            def builder():
                with run.cpu_slot(wait=10, poll=0.01):
                    with lock:
                        order.append("builder")
                    time.sleep(0.2)  # holds it: the low class cannot take it meanwhile

            def low():
                with run.cpu_slot(wait=10, poll=0.01, low=True):
                    with lock:
                        order.append("low")

            tb = threading.Thread(target=builder, daemon=True)
            tb.start()
            self.assertTrue(self.wait_for(lambda: self.markers("wait-")), "a waiting builder leaves its marker")
            tl = threading.Thread(target=low, daemon=True)
            tl.start()
            time.sleep(0.1)  # both poll for it
            free.set()
            tb.join(10)
            tl.join(10)
            self.assertEqual(order, ["builder", "low"])

    def test_a_low_class_waits_for_a_builder_no_longer_than_the_bound(self):
        # a builder marker that is never served (a stuck waiter): the verify class must still start
        mark = run._mark(self.folder, "wait-")
        self.addCleanup(lambda: (os.close(mark[0]), os.path.exists(mark[1]) and os.unlink(mark[1])))
        self.assertEqual(run.LOW_MAX, 600.0)
        with mock.patch.object(run, "LOW_MAX", 0.4):
            start = time.monotonic()
            with run.cpu_slot(wait=60, poll=0.01, low=True) as s:
                waited = time.monotonic() - start
                self.assertEqual(s, 0, "the free slot is taken once the bound is past")
        self.assertGreaterEqual(waited, 0.3, "it yielded to the waiting builder first")
        self.assertLess(waited, 10)

    def test_the_bound_is_one_window_per_process_not_one_per_class(self):
        # a class after the window has passed does not yield again: 100 classes cannot each yield LOW_MAX
        mark = run._mark(self.folder, "wait-")
        self.addCleanup(lambda: (os.close(mark[0]), os.path.exists(mark[1]) and os.unlink(mark[1])))
        with mock.patch.object(run, "LOW_MAX", 0.3):
            with run.cpu_slot(wait=60, poll=0.01, low=True):
                pass
            start = time.monotonic()
            with run.cpu_slot(wait=60, poll=0.01, low=True) as s:
                self.assertEqual(s, 0)
        self.assertLess(time.monotonic() - start, 0.2, "the window is spent: the second class takes the slot at once")

    def test_a_normal_run_ignores_a_builder_marker(self):
        mark = run._mark(self.folder, "wait-")
        self.addCleanup(lambda: (os.close(mark[0]), os.path.exists(mark[1]) and os.unlink(mark[1])))
        start = time.monotonic()
        with run.cpu_slot(wait=60, poll=0.01) as s:
            self.assertEqual(s, 0)
        self.assertLess(time.monotonic() - start, 0.2)

    def test_a_waiting_priority_run_still_goes_before_a_builder_and_a_low_class(self):
        mark = run._mark(self.folder, "prio-")
        self.addCleanup(lambda: (os.close(mark[0]), os.path.exists(mark[1]) and os.unlink(mark[1])))
        for low in (False, True):
            # T-4789: the bound is one priority episode's for the whole process, so the second call (the same waiter, the
            # same process) would not wait again: each round stands for a separate waiter's episode
            run._DEFER["first"] = None
            start = time.monotonic()
            with mock.patch.object(run, "DEFER_MAX", 0.3):
                with run.cpu_slot(wait=1000, poll=0.01, low=low) as s:
                    self.assertEqual(s, 0)
            self.assertGreaterEqual(time.monotonic() - start, 0.25, "a gate waiting leaves the slot to it first")

    def test_a_pass_that_sees_no_priority_waiter_ends_the_episode_so_the_next_waiter_is_waited_for(self):
        # the production clear of _DEFER["first"] (nothing here resets it by hand)
        marks = []

        def waiter_arrives():
            marks.append(run._mark(self.folder, "prio-"))

        def waiter_leaves():
            fd, path = marks.pop()
            os.close(fd)
            os.path.exists(path) and os.unlink(path)

        self.addCleanup(lambda: [waiter_leaves() for _ in list(marks)])

        def call():
            start = time.monotonic()
            with mock.patch.object(run, "DEFER_MAX", 0.3), run.cpu_slot(wait=1000, poll=0.01, low=True) as s:
                self.assertEqual(s, 0)
            return time.monotonic() - start

        waiter_arrives()
        self.assertGreaterEqual(call(), 0.25, "episode one: the waiter goes first")
        self.assertIsNotNone(run._DEFER["first"], "and the process has spent a deferral on it")
        waiter_leaves()
        self.assertLess(call(), 0.2, "no priority waiter: the slot is taken at once")
        self.assertIsNone(run._DEFER["first"], "and that pass ended the episode")
        waiter_arrives()
        self.assertGreaterEqual(call(), 0.25, "episode two: the next waiter is waited for again")

    def test_a_process_with_many_waiters_leaves_one_marker_and_removes_it(self):
        free = self.hold()
        done = []

        def waiter():
            with run.cpu_slot(wait=10, poll=0.01):
                time.sleep(0.05)
            done.append(1)

        threads = [threading.Thread(target=waiter, daemon=True) for _ in range(3)]
        for t in threads:
            t.start()
        self.assertTrue(self.wait_for(lambda: self.markers("wait-")))
        time.sleep(0.1)
        self.assertEqual(len(self.markers("wait-")), 1, "one marker for this process, however many classes wait")
        free.set()
        for t in threads:
            t.join(10)
        self.assertEqual(len(done), 3)
        self.assertEqual(self.markers("wait-"), [], "no waiter left: the marker is gone")

    def test_a_dead_builders_marker_is_not_waited_for(self):
        path = os.path.join(self.folder, "wait-1-deadbeef")
        open(path, "w").close()  # nobody holds a lock on it
        self.assertFalse(run._prio_waiting(self.folder, "wait-"))
        self.assertFalse(os.path.exists(path), "swept")

    def test_the_verify_command_is_low_and_a_gate_is_not(self):
        env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_SLOT_LOW", "SAMPO_SLOT_LOW")}
        code, out = c.run_command(self.tmp, "echo low=$FOREMAN_SLOT_LOW", 30, env=env, low=True)
        self.assertEqual((code, out.strip()), (0, "low=1"))
        code, out = c.run_command(self.tmp, "echo low=$FOREMAN_SLOT_LOW", 30, env=env)
        self.assertEqual((code, out.strip()), (0, "low="))

    def test_the_low_switch_is_an_operator_switch_never_a_tests(self):
        self.assertIn("SLOT_LOW", run.OPERATOR_SWITCHES)


class GateKeepsFirstClaim(SlotCase):
    """T-5050: a gate (a priority run that is not small) keeps first claim on a freed ordinary slot for its whole wait, not
    only DEFER_MAX: one waiting 78 min beside ~10 testing builders drew 1/N of the freed slots after the first 5 min. A plain
    prio- marker (a small priority run's) keeps T-4247's bound, and small and narrow runs still take the reserve's slots."""

    def setUp(self):
        super().setUp()
        m = mock.patch.object(run, "DEFER_MAX", 0.3)  # the bound a plain priority marker keeps, short for the test
        m.start()
        self.addCleanup(m.stop)
        self.left = set()

    def marker(self, suffix):
        """A live waiter's prio- marker ending `suffix`, removed at the test's end unless leave() took it back first."""
        mark = run._mark(self.folder, "prio-", suffix)
        self.assertIsNotNone(mark)
        self.addCleanup(self.leave, mark)
        return mark

    def leave(self, mark):
        if mark[1] not in self.left:  # once, by its path (an fd number is reused): a second close could close another's fd
            self.left.add(mark[1])
            run._unmark(mark)

    def take(self, **kw):
        # Every use here gets a slot within about two seconds. A stuck marker must fail this test before the class's
        # time limit kills it, and a busy machine must not: 20 s is room for both.
        with run.cpu_slot(wait=20, poll=0.01, **kw) as s:
            return s

    def test_an_ordinary_run_leaves_a_freed_slot_to_a_gate_past_the_deferral_bound(self):
        mark = self.marker("-g")
        got = []
        t = threading.Thread(target=lambda: got.append(self.take()), daemon=True)
        t.start()
        time.sleep(1.0)  # over three times DEFER_MAX
        self.assertEqual(got, [], "a gate still waiting keeps the free slot from an ordinary run past DEFER_MAX")
        self.assertIsNone(run._DEFER["first"], "waiting for a gate spent the next ordinary marker's deferral")
        self.leave(mark)  # the gate got its slot or ended: its marker goes with it
        t.join(25)
        self.assertEqual(got, [0], "the gate gone, the ordinary run takes the slot")

    def test_a_plain_priority_marker_still_ends_at_the_bound(self):
        self.marker("")
        self.assertTrue(run._prio_waiting(self.folder))
        self.assertFalse(run._prio_waiting(self.folder, suffix=run.GATE_SUFFIX))
        start = time.monotonic()
        self.assertEqual(self.take(), 0)
        waited = time.monotonic() - start
        self.assertGreaterEqual(waited, 0.25, "it left the slot to the priority run first")
        self.assertLess(waited, 5, "and for DEFER_MAX only (T-4247): a small priority run's marker is no gate's")

    def test_a_gate_beside_many_ordinary_waiters_takes_the_freed_slot_first(self):
        for _ in range(3):  # before the fix the gate drew one in nine: three rounds pass by luck 1 time in 729, not 1 in 25
            free, order, lock = self.hold(), [], threading.Lock()

            def body(who):
                with run.cpu_slot(wait=1000, poll=0.01):
                    with lock:
                        order.append(who)
                    time.sleep(0.05)

            with mock.patch.dict(os.environ, {"SAMPO_SLOT_PRIORITY": "1"}):  # read at the call: the gate's alone
                gate = threading.Thread(target=body, args=("gate",), daemon=True)
                gate.start()
                self.assertTrue(self.wait_for(lambda: self.markers("prio-")), "the waiting gate leaves its marker")
            others = [threading.Thread(target=body, args=(f"run{i}",), daemon=True) for i in range(8)]
            for t in others:
                t.start()
            time.sleep(0.6)  # past DEFER_MAX: the ordinary waiters' bounded deferral is over
            free.set()
            for t in [gate, *others]:
                t.join(10)
            self.assertEqual(len(order), 9)
            self.assertEqual(order[0], "gate", "the gate takes the freed slot before the ordinary waiters")
            run._DEFER["first"] = None

    def test_the_gates_marker_is_marked_and_a_small_priority_runs_is_not(self):
        express = [run._take(self.folder, run.EXPRESS) for _ in run.EXPRESS]  # a small run's fast slots held too
        self.addCleanup(lambda: [os.close(e[1]) for e in express if e])
        seen = {}
        for small in (False, True):
            free = self.hold()
            with mock.patch.dict(os.environ, {"SAMPO_SLOT_PRIORITY": "1"}):
                t = threading.Thread(target=lambda: self.take(small=small), daemon=True)
                t.start()
                self.assertTrue(self.wait_for(lambda: self.markers("prio-")))
            seen[small] = self.markers("prio-")
            free.set()
            t.join(10)
        self.assertTrue(all(m.endswith(run.GATE_SUFFIX) for m in seen[False]), seen)
        self.assertFalse(any(m.endswith(run.GATE_SUFFIX) for m in seen[True]), seen)

    def test_small_and_narrow_runs_still_take_the_reserve_beside_a_gate(self):
        self.marker("-g")
        with mock.patch.dict(os.environ, {"SAMPO_SLOTS": "8"}):  # 6 ordinary slots, 2 reserved (6 and 7)
            fast, _ = run.lanes(8)
            for kw in ({"small": True}, {"narrow": True}):
                start = time.monotonic()
                s = self.take(**kw)
                self.assertIn(s, fast, kw)
                self.assertLess(time.monotonic() - start, 0.25, f"{kw}: a lane run under a deadline is not held by a gate")

    def test_an_ordinary_run_takes_the_reserve_only_past_half_its_wait_beside_a_gate(self):
        self.marker("-g")
        with mock.patch.dict(os.environ, {"SAMPO_SLOTS": "8"}):  # the pool's 6 ordinary slots all held, the reserve free
            fast, ordinary = run.lanes(8)
            held = [run._take(self.folder, ordinary) for _ in ordinary]
            self.addCleanup(lambda: [os.close(h[1]) for h in held if h])
            self.assertTrue(all(held))
            start = time.monotonic()
            with run.cpu_slot(wait=3.0, poll=0.01) as s:
                waited = time.monotonic() - start
        self.assertIn(s, fast, "the reserve, which a gate never takes")
        self.assertGreaterEqual(waited, 1.4, "a gate keeps the pool's slots: the reserve comes after half the run's wait")
        self.assertLess(waited, 2.9, "and then at once, not at the end of the wait")


class LandRank(SlotCase):
    """T-10676: a run whose origin is land (the train's gate, the fast merge's runs) takes a freed slot ahead of the ordinary
    runs whatever SAMPO_SLOT_PRIORITY it inherited: train._spawn_check sets it to 0 for a low-priority check, and a land run
    with that =0 waited behind ~29 builders' runs (1012 of 1038 s). An ordinary run with the same =0 stays ordinary."""

    def setUp(self):
        super().setUp()
        m = mock.patch.object(run, "DEFER_MAX", 0.3)
        m.start()
        self.addCleanup(m.stop)
        m = mock.patch.dict(run._ORIGIN, {"v": "builder"})
        m.start()
        self.addCleanup(m.stop)

    def test_a_land_run_with_an_inherited_zero_takes_the_freed_slot_before_eight_ordinary_waiters(self):
        for _ in range(3):  # without the rank the nine poll for it and the land run draws one in nine: three rounds
            free, order, lock = self.hold(), [], threading.Lock()

            def body(who):
                with run.cpu_slot(wait=1000, poll=0.01):
                    with lock:
                        order.append(who)
                    time.sleep(0.05)

            with mock.patch.dict(os.environ, {"SAMPO_SLOT_PRIORITY": "0"}):  # inherited from a low-priority check
                with mock.patch.dict(run._ORIGIN, {"v": "land"}):  # read at the call: this run's alone
                    land = threading.Thread(target=body, args=("land",), daemon=True)
                    land.start()
                    self.assertTrue(self.wait_for(lambda: self.markers("prio-")), "the waiting land run leaves its marker")
                others = [threading.Thread(target=body, args=(f"run{i}",), daemon=True) for i in range(8)]
                for t in others:
                    t.start()
                time.sleep(0.6)  # past DEFER_MAX: the ordinary waiters' bounded deferral is over
                free.set()
                for t in [land, *others]:
                    t.join(10)
            self.assertEqual(len(order), 9)
            self.assertEqual(order[0], "land", "the land run takes the freed slot before the ordinary waiters")
            run._DEFER["first"] = None

    def test_an_ordinary_run_with_the_same_zero_is_not_a_priority_run(self):
        free = self.hold()
        with mock.patch.dict(os.environ, {"SAMPO_SLOT_PRIORITY": "0"}):
            self.assertEqual(run.slot_kind(), "normal")
            t = threading.Thread(target=lambda: run.cpu_slot(wait=10, poll=0.01).__enter__(), daemon=True)
            t.start()
            self.assertTrue(self.wait_for(lambda: self.markers("wait-")), "it waits as an ordinary run")
            time.sleep(0.1)
            self.assertEqual(self.markers("prio-"), [], "no priority marker for an ordinary run")
        free.set()
        t.join(10)

    def test_the_kind_of_a_land_run_is_priority_whatever_it_inherited(self):
        for inherited in (None, "0", "1"):
            env = {} if inherited is None else {"SAMPO_SLOT_PRIORITY": inherited}
            with mock.patch.dict(os.environ, env), mock.patch.dict(run._ORIGIN, {"v": "land"}):
                if inherited is None:
                    os.environ.pop("SAMPO_SLOT_PRIORITY", None)
                self.assertEqual(run.slot_kind(), "priority", inherited)

    def test_a_land_run_that_waits_leaves_a_gate_marker_and_the_ship_and_ordinary_runs_are_not_land(self):
        for origin, marked in (("land", True), ("builder", False), ("ship", False), ("verify", False), ("probe", False)):
            self.assertEqual(run.is_land(origin), marked, origin)
        self.assertFalse(run.is_land())  # the process's origin here is builder (setUp)


class HeldSlotsAreRecorded(ForemanTestCase):
    def setUp(self):
        super().setUp()
        env = {"XDG_RUNTIME_DIR": self.tmp, "SAMPO_SLOTS": "2"}
        self.patch = mock.patch.dict(os.environ, env)
        self.patch.start()
        for k in (run.SLOT_ENV, "FOREMAN_SLOT", "FOREMAN_SLOTS", "SAMPO_SLOT_PRIORITY", "FOREMAN_SLOT_PRIORITY",
                  run.LOW_ENV, "FOREMAN_SLOT_LOW"):
            os.environ.pop(k, None)
        self.addCleanup(self.patch.stop)

    def test_a_class_that_ran_in_a_slot_has_its_held_seconds_kept(self):
        with mock.patch.object(run, "HELD", {}), mock.patch.object(run, "WAITED", {}), \
                mock.patch.object(run, "_run_one", lambda *a: (time.sleep(0.2), ("cls", 1, "", 1, 0.2))[1]):
            res = run.run_one("cls", None)
            self.assertEqual(res[0], "cls")
            self.assertGreaterEqual(run.HELD["cls"], 0.19)
            self.assertLess(run.HELD["cls"], 5)
            self.assertIn("cls", run.WAITED)

    def test_a_class_run_with_no_slot_holds_none(self):
        os.environ["SAMPO_SLOTS"] = "0"
        with mock.patch.object(run, "HELD", {}), mock.patch.object(run, "WAITED", {}), \
                mock.patch.object(run, "_run_one", lambda *a: ("cls", 1, "", 1, 0.0)):
            run.run_one("cls", None)
            self.assertEqual(run.HELD.get("cls", 0), 0)

    def test_the_kind_of_a_run_is_its_priority_class(self):
        self.assertEqual(run.slot_kind(), "normal")
        with mock.patch.dict(os.environ, {"SAMPO_SLOT_PRIORITY": "1"}):
            self.assertEqual(run.slot_kind(), "priority")
        with mock.patch.dict(os.environ, {"SAMPO_SLOT_LOW": "1"}):
            self.assertEqual(run.slot_kind(), "low")

    def test_the_record_carries_started_seconds_waited_held_and_kind(self):
        with mock.patch.object(run, "HELD", {"a": 3.0, "b": 4.5}), mock.patch.object(run, "WAITED", {"a": 10.0, "b": 2.5}), \
                mock.patch.object(run, "WAIT_SPANS", [(0.0, 10.0), (4.0, 6.5)]):
            got = run.slot_fields(100.0, 160.0)
        self.assertEqual(got, {"started": 100.0, "seconds": 60.0, "waited_s": 12.5, "waited_wall_s": 10.0,
                               "held_s": 7.5, "kind": "normal"})

    def test_held_by_kind_adds_up_a_days_records_and_counts_the_unrecorded(self):
        recs = [{"t": 1_700_000_000, "kind": "low", "held_s": 100.0, "waited_s": 5.0, "seconds": 20.0},
                {"t": 1_700_000_100, "kind": "low", "held_s": 50.0, "waited_s": 0.0, "seconds": 10.0},
                {"t": 1_700_000_200, "kind": "priority", "held_s": 400.0, "waited_s": 1.0, "seconds": 60.0},
                {"t": 1_700_000_300},  # before the record had these fields
                {"t": 1_600_000_000, "kind": "low", "held_s": 9999.0}]  # another day
        got, unrecorded = run.held_by_kind(recs, "2023-11-14")
        self.assertEqual(got["low"], {"runs": 2, "held_s": 150.0, "waited_s": 5.0, "seconds": 30.0})
        self.assertEqual(got["priority"]["held_s"], 400.0)
        self.assertEqual(unrecorded, 1)
