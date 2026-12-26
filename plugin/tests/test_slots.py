"""T-3252: every run.py on the machine shares one pool of CPU slots, so four runners don't put 64 workers on 16 CPUs."""
import json
import os
import subprocess
import sys
import threading
import time
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase

import run
from sampo import workers


class Slots(ForemanTestCase):
    def setUp(self):
        super().setUp()
        env = {"XDG_RUNTIME_DIR": self.tmp, "SAMPO_SLOTS": "1"}
        self.patch = mock.patch.dict(os.environ, env)
        self.patch.start()
        for k in (run.SLOT_ENV, "FOREMAN_SLOT", "FOREMAN_SLOTS", "SAMPO_SLOT_PRIORITY", "FOREMAN_SLOT_PRIORITY"):
            os.environ.pop(k, None)  # this test's own runner set one of them
        self.addCleanup(self.patch.stop)
        for name, value in (("_HELD", {"n": 0, "until": 0.0}), ("_DEFER", {"first": None}),  # T-4789: one process, many tests
                            ("_LOW", {"until": None}),  # T-5589: the background class's yield window starts afresh
                            ("_SAID", [])):  # T-3421: the waiting line is once per process: each test starts unsaid
            patched = mock.patch.object(run, name, value)
            patched.start()
            self.addCleanup(patched.stop)

    def priority_waiter(self, flag):
        """T-3614: a priority run.py's class waiting for a slot in another process; it touches flag once it has one."""
        code = ("import sys, time; sys.path.insert(0, %r); import run\n"
                "with run.cpu_slot(wait=30, poll=0.2):\n"
                "    open(%r, 'w').close(); time.sleep(0.3)\n") % (run.HERE, flag)
        p = subprocess.Popen([sys.executable, "-c", code], env=dict(os.environ, SAMPO_SLOT_PRIORITY="1"))
        self.addCleanup(lambda: (p.kill(), p.wait()))
        return p

    def marks(self, until=5.0):
        """The priority waiters' markers in the pool's folder, once one shows (or until s pass)."""
        folder, end = os.path.join(self.tmp, f"sampo-slots-{os.getuid()}"), time.monotonic() + until
        while time.monotonic() < end:
            got = [x for x in os.listdir(folder) if x.startswith("prio-")]
            if got:
                return got
            time.sleep(0.02)
        return []

    def test_a_waiting_priority_run_gets_the_freed_slot_before_a_lane_run(self):
        # T-3614: the merge train's gate drew from the same pool as ~10 builders' runs and got 1/N of the freed slots
        flag, seen = os.path.join(self.tmp, "priority-had-it"), []

        def lane():  # a low run that retries 40x as often as the priority one: without priority it wins the race
            with run.cpu_slot(wait=30, poll=0.005):
                seen.append(os.path.exists(flag))

        with run.cpu_slot() as s:
            self.assertEqual(s, 0)
            t = threading.Thread(target=lane)
            t.start()
            p = self.priority_waiter(flag)
            self.assertTrue(self.marks(), "a waiting priority run marks the pool")
        t.join(30)
        p.wait(30)
        self.assertEqual(seen, [True], "the lane run took the slot only after the priority run had it")
        self.assertEqual(self.marks(until=0), [], "a priority run drops its marker once it holds a slot")

    def test_a_freed_slot_goes_to_the_gate_then_the_ordinary_run_then_the_background_one_whoever_asked_first(self):
        # T-5589: the background class asks FIRST and polls hardest; the run someone waits on still has the slot first
        flag, order, lock = os.path.join(self.tmp, "gate-had-it"), [], threading.Lock()
        holder = subprocess.Popen(
            [sys.executable, "-c", "import sys; sys.path.insert(0, %r); import run\n"
             "with run.cpu_slot(wait=5, poll=0.01):\n    print('held', flush=True)\n    sys.stdin.read()\n" % run.HERE],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.addCleanup(lambda: (holder.kill(), holder.wait(), holder.stdout.close()))
        self.assertEqual(holder.stdout.readline().strip(), "held", "the slot was not free")

        def asks(label, low):
            with run.cpu_slot(wait=60, poll=0.005, low=low):
                with lock:
                    order.append((label, os.path.exists(flag), [x for x, _, _ in order]))
                time.sleep(0.15)  # holds it: the next one cannot take it meanwhile

        background = threading.Thread(target=asks, args=("background", True), daemon=True)
        background.start()
        time.sleep(0.1)
        ordinary = threading.Thread(target=asks, args=("ordinary", False), daemon=True)
        ordinary.start()
        gate = self.priority_waiter(flag)
        self.assertTrue(self.marks(), "a waiting priority run marks the pool")
        time.sleep(0.2)  # all three poll for the slot
        holder.stdin.close()
        gate.wait(30)
        ordinary.join(30)
        background.join(30)
        self.assertEqual([o[0] for o in order], ["ordinary", "background"])
        self.assertTrue(order[0][1], "the ordinary run took the slot only after the gate had it")
        self.assertEqual(order[1][2], ["ordinary"], "the background run went last, though it asked first")

    def test_a_background_run_still_gets_a_slot_within_the_bound_beside_a_waiting_run_that_is_never_served(self):
        # T-5589: the age bump: a priority run and an ordinary one that wait for ever (their markers live, no slot taken)
        # leave the background run no more than LOW_MAX and DEFER_MAX behind them, then it competes as any run does
        for prefix in ("prio-", "wait-"):
            mark = run._mark(run._slot_folder(), prefix)
            self.addCleanup(lambda m=mark: (os.close(m[0]), os.path.exists(m[1]) and os.unlink(m[1])))
        start = time.monotonic()
        with mock.patch.object(run, "LOW_MAX", 0.3), mock.patch.object(run, "DEFER_MAX", 0.3):
            with run.cpu_slot(wait=5, poll=0.01, low=True) as s:
                self.assertEqual(s, 0, "the slot came before the wait ran out, not as a give-up")
        self.assertLess(time.monotonic() - start, 5, "a broken age bump would leave the background run waiting its whole wait")

    def test_a_lane_run_defers_to_a_priority_run_for_half_its_wait_only(self):
        # a lane's run under a deadline would otherwise wait out a long gate and end NOT_STARTED
        mark = run._mark(run._slot_folder())  # a live priority waiter's marker; the slot itself is free
        self.addCleanup(os.close, mark[0])
        start = time.monotonic()
        with run.cpu_slot(wait=2, poll=0.01) as s:  # T-3620: a second of room, so a loaded host stays inside the bound
            waited = time.monotonic() - start
            self.assertEqual(s, 0)
        self.assertGreaterEqual(waited, 1)
        self.assertLess(waited, 2)

    def test_a_dead_priority_waiters_marker_blocks_nobody(self):
        with run.cpu_slot():
            p = self.priority_waiter(os.path.join(self.tmp, "never"))
            self.assertTrue(self.marks())
            p.kill()
            p.wait()
        start = time.monotonic()
        with run.cpu_slot(wait=5) as s:
            self.assertEqual(s, 0)
        self.assertLess(time.monotonic() - start, 2)
        self.assertEqual(self.marks(until=0), [], "the dead waiter's leftover marker is removed")

    def test_a_slot_mark_renamed_by_importing_sampo_still_counts(self):
        # T-3442: sampo.core's mirror_env turns SAMPO_SLOT into FOREMAN_SLOT in every test process, so a nested
        # run.py queued behind the whole machine's pool: CheckSkip took 323-344 s with timeouts, 4 s once it was seen
        with run.cpu_slot() as outer:
            with mock.patch.dict(os.environ, {"FOREMAN_SLOT": str(outer)}):
                start = time.monotonic()
                with run.cpu_slot(wait=30) as inner:
                    self.assertIsNone(inner)
                self.assertLess(time.monotonic() - start, 1)
        os.environ.pop("SAMPO_SLOTS")
        with mock.patch.dict(os.environ, {"FOREMAN_SLOTS": "3"}):
            self.assertEqual(run.slot_count(), 3)

    def test_a_class_that_ran_without_a_slot_still_marks_its_children(self):
        # T-3442: a class whose wait ran out (or a pool that is off) gave its children no mark: theirs queued again
        seen = []
        real = subprocess.Popen

        def spy(argv, **kw):
            seen.append(kw["env"].get(run.SLOT_ENV))
            return real([sys.executable, "-c", "pass"], **{k: v for k, v in kw.items() if k != "cwd"})

        with mock.patch.dict(os.environ, {"SAMPO_SLOTS": "0"}), mock.patch.object(run.subprocess, "Popen", spy):
            run.run_one("test_nothing.Nothing", [])
        self.assertTrue(seen and seen[0], seen)

    def test_a_second_holder_waits_for_the_first(self):
        held, order = threading.Event(), []

        def first():
            with run.cpu_slot() as s:
                order.append(("first", s))
                held.set()
                time.sleep(0.4)
            order.append(("first done", None))

        t = threading.Thread(target=first)
        t.start()
        held.wait(5)
        start = time.monotonic()
        with run.cpu_slot() as s:
            waited = time.monotonic() - start
            order.append(("second", s))
        t.join()
        self.assertGreaterEqual(waited, 0.25)
        self.assertEqual([o[0] for o in order], ["first", "first done", "second"])
        self.assertEqual(order[0][1], 0)

    def test_a_full_pool_says_so_once_then_when_it_got_a_slot(self):
        import io
        held, buf = threading.Event(), io.StringIO()

        def first():
            with run.cpu_slot():
                held.set()
                time.sleep(0.5)

        t = threading.Thread(target=first)
        t.start()
        held.wait(5)
        with mock.patch.object(run, "SAY_WAIT", 0.1), mock.patch.object(run.sys, "stderr", buf), run.cpu_slot():
            pass
        t.join()
        lines = buf.getvalue().splitlines()
        self.assertEqual(len(lines), 2, lines)  # never a line per poll: one at the start of the wait, one at its end
        self.assertRegex(lines[0], rf"^run\.py: waiting for a CPU slot, \d+ s \(holder PIDs {os.getpid()}\)$")
        self.assertRegex(lines[1], r"^run\.py: got a CPU slot after \d+ s$")

    def test_slot_wait_once_per_run_py_however_many_classes_wait(self):
        # T-3639: a busy pool drew one 'waiting' line per waiting test class (dozens); one per run.py invocation is the ask
        import io
        held, buf = threading.Event(), io.StringIO()

        def first():
            with run.cpu_slot():
                held.set()
                time.sleep(0.6)

        t = threading.Thread(target=first)
        t.start()
        held.wait(5)

        def waiter():
            with run.cpu_slot(wait=10, poll=0.01):
                pass
        with mock.patch.object(run, "SAY_WAIT", 0.05), mock.patch.object(run.sys, "stderr", buf):
            waiters = [threading.Thread(target=waiter) for _ in range(8)]
            for w in waiters:
                w.start()
            for w in waiters:
                w.join()
        t.join()
        lines = buf.getvalue().splitlines()
        self.assertEqual(sum("waiting for a CPU slot" in x for x in lines), 1, lines)
        self.assertEqual(sum("got a CPU slot" in x for x in lines), 1, lines)

    def test_a_short_wait_is_silent(self):
        import io
        held, buf = threading.Event(), io.StringIO()

        def first():
            with run.cpu_slot():
                held.set()
                time.sleep(0.3)

        t = threading.Thread(target=first)
        t.start()
        held.wait(5)
        with mock.patch.object(run.sys, "stderr", buf), run.cpu_slot():
            pass
        t.join()
        self.assertEqual(buf.getvalue(), "")

    def test_the_wait_is_recorded_from_the_runs_summary_line(self):
        # T-3421: check_run keeps the gate's wall wait as wait_s, read from run.py's own 'waited W s of R s wall' sum
        from sampo import core
        summary = "Ran 9 tests in 70.0s; waited 44 s of 70 s wall for a slot (63%), 90 s summed over jobs"
        self.assertEqual(core.slot_wait(f"x\n{summary}\n"), 44)
        self.assertEqual(core.slot_wait(f"{summary}\n{summary}\n"), 88)  # two run.py calls in one gate
        self.assertEqual(core.slot_wait("Ran 9 tests in 1.0s\nOK"), 0)
        self.assertEqual(core.slot_wait(None), 0)
        self.assertEqual(run.waited_note({"a": 90.0}, [(0.0, 44.0)], 70.0), summary[summary.index(";"):])

    def test_a_free_pool_prints_nothing(self):
        import io
        buf = io.StringIO()
        with mock.patch.object(run.sys, "stderr", buf), run.cpu_slot():
            pass
        self.assertEqual(buf.getvalue(), "")

    def test_a_dead_holder_frees_its_slot(self):
        code = ("import sys, time; sys.path.insert(0, %r); import run\n"
                "with run.cpu_slot():\n    print('held', flush=True); time.sleep(60)\n") % run.HERE
        p = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True, env=dict(os.environ))
        self.assertEqual(p.stdout.readline().strip(), "held")
        p.kill()
        p.wait()
        start = time.monotonic()
        with run.cpu_slot(wait=5) as s:
            self.assertEqual(s, 0)
        self.assertLess(time.monotonic() - start, 2)

    def test_a_runner_inside_a_slot_never_waits_on_its_parent(self):
        with run.cpu_slot() as outer:
            with mock.patch.dict(os.environ, {run.SLOT_ENV: str(outer)}):
                start = time.monotonic()
                with run.cpu_slot(wait=30) as inner:
                    self.assertIsNone(inner)
                self.assertLess(time.monotonic() - start, 1)

    def test_off_and_a_wait_that_runs_out_run_without_a_slot(self):
        with mock.patch.dict(os.environ, {"SAMPO_SLOTS": "0"}):
            with run.cpu_slot() as s:
                self.assertIsNone(s)
        with run.cpu_slot():
            start = time.monotonic()
            with run.cpu_slot(wait=0.3) as s:
                self.assertIsNone(s)  # never hangs: it runs anyway once the wait is up
            self.assertLess(time.monotonic() - start, 2)

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux login runtime")
    def test_headless_and_login_runners_contend_for_one_slot(self):
        login = os.path.join(self.tmp, str(os.getuid()))
        os.mkdir(login, 0o700)
        os.environ["XDG_RUNTIME_DIR"] = login
        folder = run._slot_folder()
        # The second runner starts with a fresh interpreter and a different temporary directory.
        code = """import json, os, sys, tempfile
sys.path.insert(0, sys.argv[1])
import run
run._USER_RUN_ROOT = tempfile.tempdir = sys.argv[2]
folder = run._slot_folder()
print(json.dumps([folder, run._take(folder, [0]) is not None]))
"""
        env = os.environ.copy()
        env.pop("XDG_RUNTIME_DIR")

        def headless():
            return json.loads(subprocess.check_output([sys.executable, "-B", "-c", code, run.HERE, self.tmp],
                                                      env=env, timeout=15))

        with run.cpu_slot(wait=1) as held:
            self.assertEqual(held, 0)
            self.assertEqual(headless(), [folder, False])
        self.assertEqual(headless(), [folder, True])

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux login runtime")
    def test_slot_lookup_preserves_private_runtimes_and_rejects_an_unsafe_default(self):
        login = os.path.join(self.tmp, str(os.getuid()))
        fallback = os.path.join(self.tmp, f"sampo-slots-{os.getuid()}")
        with mock.patch.object(run, "_USER_RUN_ROOT", self.tmp), \
                mock.patch.object(run.tempfile, "gettempdir", return_value=self.tmp):
            os.environ.pop("XDG_RUNTIME_DIR")
            self.assertEqual(run.slot_path(), fallback)
            os.symlink(self.tmp, login)
            self.assertEqual(run.slot_path(), fallback)
            os.unlink(login)
            os.mkdir(login)
            os.chmod(login, 0o755)
            self.assertEqual(run.slot_path(), fallback)
            os.chmod(login, 0o700)
            wanted = os.path.join(login, os.path.basename(fallback))
            self.assertEqual(run.slot_path(), wanted)
            self.assertFalse(os.path.exists(wanted))
            os.environ["XDG_RUNTIME_DIR"] = self.tmp
            self.assertEqual(run.slot_path(), fallback)

    def test_an_unusable_slot_folder_runs_without_a_slot(self):
        # review (T-3297): a squatted or unwritable folder must not abort the run
        blocker = os.path.join(self.tmp, f"sampo-slots-{os.getuid()}")
        with open(blocker, "w") as f:
            f.write("not a folder")
        with run.cpu_slot(wait=1) as s:
            self.assertIsNone(s)
        os.remove(blocker)
        os.makedirs(blocker)
        os.chmod(blocker, 0o777)  # a folder others may write is someone else's to plant files in
        with run.cpu_slot(wait=1) as s:
            self.assertIsNone(s)

    def test_the_pool_is_the_cpus_this_cgroup_may_use(self):
        os.environ.pop("SAMPO_SLOTS")
        root = os.path.join(self.tmp, "cg")
        os.makedirs(os.path.join(root, "a", "b"))
        for rel, quota in (("a", "800000 100000"), ("a/b", "max 100000")):
            with open(os.path.join(root, rel, "cpu.max"), "w") as f:
                f.write(quota + "\n")
        with mock.patch.object(run, "_cgroup_dir", lambda: os.path.join(root, "a", "b")), \
                mock.patch.object(run, "CGROUP_ROOT", root), mock.patch("os.cpu_count", lambda: 16):
            self.assertEqual(run.slot_count(), 8)  # a 50% cap on 16 CPUs, set on the parent
        with mock.patch.object(run, "_cgroup_dir", lambda: None), mock.patch("os.cpu_count", lambda: 16):
            self.assertEqual(run.slot_count(), 14)  # T-5485: leave two free on a 16-core host

    def test_each_class_runs_in_a_slot_and_tells_its_children(self):
        seen = []
        real = subprocess.Popen

        def spy(argv, **kw):
            seen.append(kw["env"].get(run.SLOT_ENV))
            return real([sys.executable, "-c", "pass"], **{k: v for k, v in kw.items() if k != "cwd"})

        with mock.patch.object(run.subprocess, "Popen", spy):
            run.run_one("test_nothing.Nothing", [])
        self.assertEqual(seen, ["0"])

    def hold(self, small=False):
        """T-4247: a slot held by a thread until the returned event is set: (its name, the event)."""
        held, free, box = threading.Event(), threading.Event(), []

        def body():
            with run.cpu_slot(wait=5, poll=0.01, small=small) as s:
                box.append(s)
                held.set()
                free.wait(30)

        t = threading.Thread(target=body, daemon=True)
        t.start()
        self.addCleanup(lambda: (free.set(), t.join(30)))
        self.assertTrue(held.wait(5), "the slot was not free")
        return box[0], free

    def test_a_small_run_takes_an_express_slot_while_the_pool_is_held_and_a_priority_run_waits(self):
        # T-4247: a run of one or two classes starts at once beside a gate that holds every pool slot and waits
        self.assertEqual(self.hold()[0], 0)
        self.priority_waiter(os.path.join(self.tmp, "never"))
        self.assertTrue(self.marks(), "the priority run waits for the pool")
        start = time.monotonic()
        with run.cpu_slot(wait=5, poll=0.01, small=True) as s:
            self.assertEqual(s, "x0")
        self.assertLess(time.monotonic() - start, 1)
        self.assertTrue(run.small_selection(["test_a.A", "test_a.B", "test_a.A"]))
        self.assertFalse(run.small_selection(["test_a.A", "test_b.B", "test_c.C"]))

    def test_a_third_small_run_falls_back_to_the_pool_once_express_is_full(self):
        _, free_pool = self.hold()
        self.assertEqual(self.hold(small=True)[0], "x0")
        self.assertEqual(self.hold(small=True)[0], "x1")
        got = []

        def third():
            with run.cpu_slot(wait=10, poll=0.01, small=True) as s:
                got.append(s)

        t = threading.Thread(target=third)
        t.start()
        time.sleep(0.3)
        self.assertEqual(got, [], "both express slots are taken: the third run waits for the pool")
        free_pool.set()
        t.join(10)
        self.assertEqual(got, [0])

    def test_a_large_run_never_takes_an_express_slot(self):
        self.hold()  # the pool is held; both express files are free
        with run.cpu_slot(wait=0.5, poll=0.01) as s:
            self.assertIsNone(s, "a larger run waits out its wait, never an express file")
            free = run._take(run._slot_folder(), run.EXPRESS)
            self.assertIsNotNone(free, "an express file is still free")
            os.close(free[1])

    def test_a_dead_express_holder_frees_its_slot(self):
        code = ("import sys, time; sys.path.insert(0, %r); import run\n"
                "with run.cpu_slot(small=True) as s:\n    print(s, flush=True); time.sleep(60)\n") % run.HERE
        p = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True, env=dict(os.environ))
        self.addCleanup(lambda: (p.kill(), p.wait()))
        self.assertEqual(p.stdout.readline().strip(), "x0")
        self.assertEqual(self.hold(small=True)[0], "x1")  # x0 is the child's until it is killed
        p.kill()
        p.wait()
        start = time.monotonic()
        with run.cpu_slot(wait=5, poll=0.01, small=True) as s:
            self.assertEqual(s, "x0", "the killed holder's express file is free again")
        self.assertLess(time.monotonic() - start, 2)

    def test_defer_is_half_the_wait_capped_at_defer_max(self):
        self.assertEqual(run.defer_for(3600.0), 300.0)  # DEFER_MAX
        self.assertEqual(run.defer_for(1.0), 0.5)

    def test_a_non_priority_run_defers_to_a_priority_waiter_for_defer_max_at_most(self):
        mark = run._mark(run._slot_folder())  # a live priority waiter's marker; the pool is free
        self.addCleanup(os.close, mark[0])
        start = time.monotonic()
        with mock.patch.object(run, "DEFER_MAX", 0.3):
            with run.cpu_slot(wait=10, poll=0.01) as s:
                waited = time.monotonic() - start
        self.assertEqual(s, 0)
        self.assertGreaterEqual(waited, 0.3)
        self.assertLess(waited, 3)

    def test_a_run_says_how_long_it_waited_for_a_slot_when_over_5s(self):
        self.assertEqual(run.waited_note({"test_a.A": 4.0}, [(0.0, 4.0)], 50.0), "")
        self.assertEqual(run.waited_note({"test_a.A": 4.0, "test_b.B": 3.0}, [(0.0, 4.0), (1.0, 4.0)], 50.0), "")
        # T-4582: the wall wait (the spans' union) leads, the sum over jobs follows, labelled
        self.assertEqual(run.waited_note({"test_a.A": 6.0, "test_b.B": 6.0}, [(0.0, 6.0), (0.0, 6.0)], 50.0),
                         "; waited 6 s of 50 s wall for a slot (12%), 12 s summed over jobs")

    def test_run_one_keeps_the_seconds_its_class_waited_for_a_slot(self):
        _, free = self.hold()
        threading.Timer(0.6, free.set).start()
        seen = []
        with mock.patch.object(run, "_run_one", lambda cid, k, t, d, slot: seen.append(slot) or (cid, 0, "", 0, 0.0)):
            run.WAITED.pop("test_w.W", None)
            run.run_one("test_w.W", [])
        self.assertEqual(seen, [0])
        self.assertGreaterEqual(run.WAITED["test_w.W"], 0.4)
        self.hold()  # the pool is held again: a small class's run_one takes express at once, passing small through
        with mock.patch.object(run, "_run_one", lambda cid, k, t, d, slot: seen.append(slot) or (cid, 0, "", 0, 0.0)):
            before = run.WAITED["test_w.W"]
            run.run_one("test_w.W", [], small=True)
        self.assertEqual(seen, [0, "x0"])
        self.assertLess(run.WAITED["test_w.W"] - before, 0.5)


class LandYield(ForemanTestCase):
    """T-11013: a land run (origin land, a priority run) holds a land- marker for as long as one of its classes waits or
    runs. While one is live an ordinary run (neither priority nor low) takes no slot and waits, for LAND_MAX s from its
    first yield, then competes as any run does; a dead land's marker (its holder gone) is ignored and removed."""

    def setUp(self):
        super().setUp()
        env = {"XDG_RUNTIME_DIR": self.tmp, "XDG_CACHE_HOME": os.path.join(self.tmp, "cache"), "SAMPO_SLOTS": "1"}
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)
        for k in (run.SLOT_ENV, "FOREMAN_SLOT", "SAMPO_SLOT_PRIORITY", "FOREMAN_SLOT_PRIORITY", run.LOW_ENV, "FOREMAN_SLOT_LOW"):
            os.environ.pop(k, None)
        self.folder = run._slot_folder()
        for d, new in ((run._LEFT, {}), (run._LAND_YIELD, {"first": None}), (run._LAND, {"n": 0, "mark": None})):
            patch = mock.patch.dict(d, new, clear=True)
            patch.start()
            self.addCleanup(patch.stop)

    def land_marker(self):
        mark = run._mark(self.folder, "land-")
        self.assertIsNotNone(mark)
        self.addCleanup(run._unmark, mark)
        return mark

    def slot(self, wait=1.0):
        with run.cpu_slot(wait=wait, poll=0.02) as got:
            return got

    def test_a_live_land_marker_leaves_an_ordinary_run_no_slot_and_the_summary_says_so(self):
        self.land_marker()
        start = time.monotonic()
        got = self.slot(wait=2.0)
        self.assertIsNone(got, "the ordinary run started no class beside a land")
        self.assertGreaterEqual(time.monotonic() - start, 1.9, "and waited for its slot the whole wait")
        self.assertIn(run.LEFT_LAND, run.left_now())
        self.assertIn("yielded to a land", run.left_note(run.left_now(), 2.0))

    def test_a_builder_after_the_grace_can_take_only_one_idle_reserved_slot(self):
        self.land_marker()
        with mock.patch.object(run, "slot_count", return_value=8), \
                mock.patch.dict(os.environ, {run.RESERVE_ENV: "1"}), \
                mock.patch.object(run, "LAND_RESERVE_AFTER", 0, create=True):
            with run.cpu_slot(wait=0.3, poll=0.01) as got:
                self.assertEqual(got, 6)
                self.assertIsNone(self.slot(wait=0.15), "slot 7 and the ordinary pool stay untouched")
            self.assertEqual(self.slot(wait=0.3), 6)

    def test_a_waiting_wide_gate_cannot_use_the_reserve_but_a_small_priority_run_can(self):
        self.land_marker()
        wide = run._mark(self.folder, suffix=run.GATE_SUFFIX)
        self.addCleanup(run._unmark, wide)
        with mock.patch.object(run, "slot_count", return_value=8), \
                mock.patch.dict(os.environ, {run.RESERVE_ENV: "1"}), \
                mock.patch.object(run, "LAND_RESERVE_AFTER", 0):
            self.assertEqual(self.slot(wait=0.2), 6)
            small = run._mark(self.folder)
            self.addCleanup(run._unmark, small)
            self.assertIsNone(self.slot(wait=0.12))
            self.assertTrue(run._prio_waiting(self.folder, suffix=run.GATE_SUFFIX))

    def test_consecutive_classes_share_one_grace_period_only_while_the_land_is_continuous(self):
        self.land_marker()
        with mock.patch.object(run, "slot_count", return_value=8), \
                mock.patch.dict(os.environ, {run.RESERVE_ENV: "1"}):
            run._LAND_YIELD["first"] = time.monotonic() - run.LAND_RESERVE_AFTER - 1
            for _ in range(2):
                self.assertEqual(self.slot(wait=0.2), 6)
            with mock.patch.object(run, "_prio_waiting", return_value=False):
                self.assertFalse(run._land_yield(self.folder))
            self.assertIsNone(self.slot(wait=0.12), "a later land gets its own grace period")

    def test_builder_reserve_respects_priority_grace_and_small_pools(self):
        self.land_marker()
        with mock.patch.object(run, "slot_count", return_value=8), \
                mock.patch.dict(os.environ, {run.RESERVE_ENV: "1"}):
            self.assertIsNone(self.slot(wait=0.12))
            with mock.patch.object(run, "LAND_RESERVE_AFTER", 0, create=True):
                with mock.patch.object(run, "slot_count", return_value=4):
                    self.assertIsNone(self.slot(wait=0.12))
                with mock.patch.dict(os.environ, {run.PRIO_ENV: run.SHIP_PRIO}):
                    self.assertIsNone(self.slot(wait=0.12))
                mark = run._mark(self.folder)
                self.addCleanup(run._unmark, mark)
                self.assertIsNone(self.slot(wait=0.12))

    def test_no_land_marker_leaves_the_only_slot_to_the_ordinary_run(self):
        self.assertIsNotNone(self.slot())

    def test_a_dead_land_marker_is_ignored_and_removed(self):
        fd, path = run._mark(self.folder, "land-")
        os.close(fd)  # its holder is gone: the lock went with it and the file stays
        self.assertIsNotNone(self.slot(), "a dead land's marker blocks nobody")
        self.assertFalse(os.path.exists(path), "and it is removed")

    def test_the_land_marker_yields_only_for_land_max_then_the_ordinary_run_proceeds(self):
        self.land_marker()
        with mock.patch.object(run, "LAND_MAX", 0.3):
            start = time.monotonic()
            got = self.slot(wait=10.0)
            took = time.monotonic() - start
        self.assertIsNotNone(got, "past the bound the ordinary run competes for the slot")
        self.assertLess(took, 5, "and does not wait out its whole wait")

    def test_a_land_run_holds_a_marker_while_it_runs_and_none_once_it_ends(self):
        with mock.patch.dict(run._ORIGIN, {"v": "land"}):
            with run.cpu_slot(wait=5.0, poll=0.02) as got:
                self.assertIsNotNone(got, "a land is not held off by its own marker")
                self.assertTrue([x for x in os.listdir(self.folder) if x.startswith("land-")], "it marks itself while it runs")
        self.assertEqual([x for x in os.listdir(self.folder) if x.startswith("land-")], [], "and unmarks when it ends")

    def test_a_ship_suite_is_a_priority_run_with_no_land_beside_it(self):
        """T-11038: a ship's own suite (SAMPO_SLOT_PRIORITY=ship) takes freed slots first, as a =1 run does, while no land waits."""
        with mock.patch.dict(os.environ, {run.PRIO_ENV: run.SHIP_PRIO}):
            self.assertTrue(run.wants_priority())
            self.assertIsNotNone(self.slot(), "the ship's suite gets its slot")

    def test_a_ship_suite_yields_to_a_live_land_marker_like_an_ordinary_run(self):
        """T-11038: a ship's suite class starting while a land- marker is live takes no slot and waits as an ordinary run
        does (LAND_MAX from its first yield), so the land's classes go first."""
        self.land_marker()
        with mock.patch.dict(os.environ, {run.PRIO_ENV: run.SHIP_PRIO}):
            start = time.monotonic()
            got = self.slot(wait=2.0)
        self.assertIsNone(got, "the ship's suite class started beside a land")
        self.assertGreaterEqual(time.monotonic() - start, 1.9)
        self.assertIn(run.LEFT_LAND, run.left_now())

    def test_a_ship_suite_class_that_starts_after_the_land_ends_is_a_priority_again(self):
        """T-11038: the yield is per class: once the land's marker is gone, the next class of the ship's suite is priority."""
        mark = run._mark(self.folder, "land-")
        with mock.patch.dict(os.environ, {run.PRIO_ENV: run.SHIP_PRIO}):
            self.assertIsNone(self.slot(wait=0.3), "beside the live land it yields")
            run._unmark(mark)
            self.assertIsNotNone(self.slot(), "with no land left it takes its slot")

    def test_a_ship_suite_class_already_waiting_yields_when_a_land_starts(self):
        """T-11038 review: a ship's class that was waiting before the land's marker appeared takes no freed slot either."""
        held = run._take(self.folder, run.lanes(1)[1])
        self.assertIsNotNone(held)

        def land_then_free():
            self.land_marker()
            os.close(held[1])

        later = threading.Timer(0.3, land_then_free)
        with mock.patch.dict(os.environ, {run.PRIO_ENV: run.SHIP_PRIO}):
            later.start()
            got = self.slot(wait=1.5)
        later.join()
        self.assertIsNone(got, "the waiting ship class took the slot beside the land")


class LandSuite(ForemanTestCase):
    """T-10676: a full suite whose origin is land (the train's gate) ranks between a builder's and the ship's on the machine's
    suite lock: while it waits, ordinary full-suite waiters stand off the lock for at most SUITE_STANDOFF, so it takes the
    lock when the holder ends instead of racing ~29 builders' suites for it; only a ship ever asks a low holder to end."""

    def setUp(self):
        super().setUp()
        env = {"XDG_RUNTIME_DIR": self.tmp, "XDG_CACHE_HOME": os.path.join(self.tmp, "cache"), "SAMPO_SLOTS": "1"}
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)
        for k in (run.SLOT_ENV, "FOREMAN_SLOT", run.SUITE_ENV, "FOREMAN_NO_SUITE_SLOT", "SAMPO_SLOT_PRIORITY", "FOREMAN_SLOT_PRIORITY",
                  run.LOW_ENV, "FOREMAN_SLOT_LOW"):
            os.environ.pop(k, None)
        self.folder = run._slot_folder()

    # Independent suites run in sibling processes. A child of the holder (or a
    # thread in the holder) must hit RecursiveSuite, which SuiteSlot tests separately.
    PEER = """
import select, sys, time
sys.path.insert(0, sys.argv[1])
import run
rank, name, path = sys.argv[2:]
with run.suite_slot(time.time() + 120, rank):
    if name:
        with open(path, "a") as log:
            print(name, file=log)
    else:
        print("held", flush=True)
        while not run.ENDED and not select.select([sys.stdin], [], [], 0.1)[0]:
            pass
        print("asked" if run.ENDED else "released")
"""

    def peer(self, rank, name):
        proc = subprocess.Popen([sys.executable, "-c", self.PEER, run.HERE, rank, name, self.order_path],
                                stdin=subprocess.PIPE if not name else subprocess.DEVNULL, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        def cleanup():
            if proc.poll() is None:
                proc.kill()
            proc.communicate(timeout=10)

        self.addCleanup(cleanup)
        return proc

    def hold(self, rank=run.RANK_NORMAL):
        import select
        self.order_path = os.path.join(self.tmp, f"order-{time.monotonic_ns()}")
        self.holder = self.peer(rank, "")
        self.assertTrue(select.select([self.holder.stdout], [], [], 10)[0], "the lock was not free")
        self.assertEqual(self.holder.stdout.readline().strip(), "held")

    def release(self, asked=False):
        if asked:
            self.assertTrue(self.wait_for(lambda: self.holder.poll() is not None), "the low holder did not yield")
        else:
            self.assertIsNone(self.holder.poll(), "the holder ended before release")
        out, err = self.holder.communicate(timeout=10)  # closing stdin releases a holder
        self.assertEqual(self.holder.returncode, 0, err)
        self.assertEqual(out.strip(), "asked" if asked else "released", err)

    def finished(self, *peers):
        for proc in peers:
            _, err = proc.communicate(timeout=30)
            self.assertEqual(proc.returncode, 0, err)
        with open(self.order_path) as f:
            return f.read().splitlines()

    def markers(self, suffix=""):
        return [x for x in os.listdir(self.folder) if x.startswith("suite-") and x.endswith(suffix)]

    def wait_for(self, what, secs=5):
        end = time.monotonic() + secs
        while time.monotonic() < end:
            if what():
                return True
            time.sleep(0.01)
        return what()

    def test_the_land_rank_sits_between_normal_and_ship(self):
        self.assertEqual(run.suite_rank("land"), run.RANK_LAND)
        order = [run.RANK_LOW, run.RANK_NORMAL, run.RANK_LAND, run.RANK_SHIP]
        self.assertEqual(len(set(order)), 4)
        self.assertEqual(run.RANKS, tuple(order))
        self.assertEqual([run.suite_rank(o) for o in ("verify", "builder", "land", "ship")], order)
        self.assertEqual(run.suite_rank("probe"), run.RANK_NORMAL)

    def test_a_low_run_is_still_low_when_it_is_the_verify(self):
        with mock.patch.dict(os.environ, {run.LOW_ENV: "1"}):
            self.assertEqual(run.suite_rank("builder"), run.RANK_LOW)

    def test_full_suites_with_separate_caches_share_the_same_runtime_pool(self):
        self.hold()
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": os.path.join(self.tmp, "fixture-cache")}):
            low = self.peer(run.RANK_LOW, "background")
        self.assertTrue(self.wait_for(self.markers))
        self.assertIsNone(low.poll(), "different cache homes let two full suites run together")
        self.release()
        self.assertEqual(self.finished(low), ["background"])
        self.assertEqual(self.markers(), [])

    def test_private_runtime_pools_do_not_block_each_other(self):
        self.hold()
        with mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": os.path.join(self.tmp, "private")}):
            private = self.peer(run.RANK_NORMAL, "private")
        self.assertTrue(self.wait_for(lambda: private.poll() is not None))
        self.assertEqual(self.finished(private), ["private"])
        self.release()

    def test_the_holder_writes_the_rank_it_holds_at(self):
        self.hold(run.RANK_LAND)
        lock = os.path.join(self.folder, "suite", "suite.lock")
        with open(lock) as f:
            stamp = json.load(f)
        self.assertEqual((stamp["rank"], stamp["pid"]), ("land", self.holder.pid))
        self.release()

    def test_a_waiting_land_suite_leaves_a_marker_of_its_own_and_removes_it(self):
        self.hold()
        land = self.peer(run.RANK_LAND, "land")
        self.assertTrue(self.wait_for(lambda: self.markers(run.LAND_SUFFIX)), "the waiting land suite says so")
        self.release()
        self.assertEqual(self.finished(land), ["land"])
        self.assertEqual(self.markers(), [], "nobody waits: no marker is left")

    def test_an_ordinary_waiter_stands_off_the_lock_while_a_land_suite_waits_but_only_for_the_bound(self):
        mark = run._mark(self.folder, "suite-", run.LAND_SUFFIX)  # a land suite waits (and never gets the lock: a stuck one)
        self.addCleanup(run._unmark, mark)
        self.assertEqual(run.SUITE_STANDOFF, 300.0)
        for rank in (run.RANK_NORMAL, run.RANK_LOW):
            with mock.patch.object(run, "SUITE_STANDOFF", 0.6):
                start = time.monotonic()
                with run.suite_slot(time.time() + 120, rank):
                    took = time.monotonic() - start
            self.assertGreaterEqual(took, 0.5, f"{rank}: the free lock is left to the waiting land suite first")
            self.assertLess(took, 10, f"{rank}: and only for the bound")

    def test_a_land_or_ship_suite_never_stands_off_for_a_land_suite(self):
        mark = run._mark(self.folder, "suite-", run.LAND_SUFFIX)
        self.addCleanup(run._unmark, mark)
        for rank in (run.RANK_LAND, run.RANK_SHIP):
            start = time.monotonic()
            with run.suite_slot(time.time() + 120, rank):
                self.assertLess(time.monotonic() - start, 0.5, rank)

    def test_a_land_suite_takes_the_lock_before_eight_ordinary_waiters_when_the_holder_ends(self):
        for _ in range(3):  # without the stand-off the nine poll at random phases and land wins one in nine
            self.hold()
            land = self.peer(run.RANK_LAND, "land")
            self.assertTrue(self.wait_for(lambda: self.markers(run.LAND_SUFFIX)))
            names = [f"run{i}" for i in range(8)]
            others = [self.peer(run.RANK_NORMAL, name) for name in names]
            self.assertTrue(self.wait_for(lambda: len(self.markers()) == 9, secs=20), "all peers must be queued")
            self.release()
            order = self.finished(land, *others)
            self.assertCountEqual(order, ["land", *names])
            self.assertEqual(order[0], "land", "the land suite takes the lock first")

    def test_only_a_ship_asks_a_low_holder_to_end(self):
        for rank, asks in ((run.RANK_LAND, False), (run.RANK_NORMAL, False), (run.RANK_SHIP, True)):
            with self.subTest(rank=rank):
                self.hold(run.RANK_LOW)
                peer = self.peer(rank, "w")
                if not asks:
                    self.assertTrue(self.wait_for(self.markers))
                    time.sleep(1.5)
                self.release(asked=asks)
                self.assertEqual(self.finished(peer), ["w"])

    def test_a_land_suite_waiting_makes_no_holder_end_and_the_holder_keeps_running(self):
        self.hold(run.RANK_LOW)
        land = self.peer(run.RANK_LAND, "land")
        self.assertTrue(self.wait_for(lambda: self.markers(run.LAND_SUFFIX)))
        time.sleep(1.2)  # past the holder's end-request poll
        self.assertIsNone(land.poll(), "the land suite still waits")
        self.assertEqual([x for x in os.listdir(os.path.join(self.folder, "suite")) if x.startswith(run.END_ASK)], [])
        self.release()
        self.assertEqual(self.finished(land), ["land"])


@unittest.skipUnless(hasattr(os, "sched_getscheduler"), "scheduler policies (SCHED_IDLE) are Linux only")
class Idle(unittest.TestCase):
    def on_thread(self, fn):  # sched_setscheduler(0) changes the calling thread only: the test process stays normal
        out = []
        t = threading.Thread(target=lambda: out.append(fn()))
        t.start()
        t.join()
        return out[0]

    def child(self, name):
        from sampo import night
        if os.sched_getscheduler(0) == os.SCHED_IDLE:  # T-13065: a background run's class: its children can't leave the policy
            self.skipTest("this class runs at SCHED_IDLE, which its children inherit")
        code = "import os;print(os.sched_getscheduler(0), os.nice(0))"
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, preexec_fn=night.priority(name))
        return [int(x) for x in r.stdout.split()]

    def test_a_class_yields_to_a_land_only_from_a_run_that_sits_at_nice_19(self):  # T-14081 (T-13065)
        for nice, land, want in ((19, False, True), (19, True, False), (10, False, False), (0, False, False)):
            with mock.patch.object(run.os, "getpriority", return_value=nice), mock.patch.object(run, "is_land", return_value=land):
                self.assertEqual(run.yields_to_a_land(), want, (nice, land))
        with mock.patch.object(run.os, "getpriority", side_effect=OSError):
            self.assertFalse(run.yields_to_a_land())

    def test_the_class_process_takes_the_policy_the_run_names(self):  # the real BOOT, in a folder with one test
        import shutil
        import tempfile
        tmp = tempfile.mkdtemp(prefix="idle-")
        self.addCleanup(shutil.rmtree, tmp, True)
        with open(os.path.join(tmp, "probe_idle.py"), "w") as f:
            f.write("import os, subprocess, sys, unittest\n\nclass Probe(unittest.TestCase):\n    def test_policy(self):\n"
                    "        kid = subprocess.run([sys.executable, '-c', 'import os; print(os.sched_getscheduler(0))'],\n"
                    "                             capture_output=True, text=True).stdout\n"
                    "        self.assertNotIn('RUNPY_IDLE', os.environ)\n"
                    "        self.assertEqual((os.sched_getscheduler(0), int(kid)), (int(os.environ['WANT']),) * 2)\n")

        def rc(want, idle):
            env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "RUNPY_TESTS": tmp, "TMPDIR": tmp, "WANT": str(want)}
            env.update({"RUNPY_IDLE": "1"} if idle else {})
            r = subprocess.run([sys.executable, "-c", run.BOOT, "0", "-q", "probe_idle.Probe"], cwd=tmp, env=env,
                               capture_output=True, text=True)
            return r.returncode, r.stderr[-600:]

        code, err = rc(os.SCHED_IDLE, True)
        self.assertEqual(code, 0, err)
        if os.sched_getscheduler(0) != os.SCHED_IDLE:
            self.assertEqual(rc(os.SCHED_OTHER, False)[0], 0)
            self.assertNotEqual(rc(os.SCHED_IDLE, False)[0], 0, "the probe fails when the policy is another")

    def test_generator_jobs_run_at_nice_19_and_never_sched_idle(self):
        # T-3296: the moons jobs take the project lock per row; SCHED_IDLE would stretch each hold under load
        for name in ("moons grow", "moons funnel"):
            policy, nice = self.child(name)
            self.assertEqual((policy, nice), (os.SCHED_OTHER, 19), name)

    def test_other_jobs_stay_at_the_normal_policy_and_nice_10_at_most(self):
        for name in ("queue", "compost", "sentinel", "model bench"):
            policy, nice = self.child(name)
            self.assertEqual(policy, os.SCHED_OTHER, name)
            self.assertLessEqual(nice, max(10, os.nice(0)), name)  # a niced parent keeps its own nice


class Callers(ForemanTestCase):
    """T-5589: which runs ask for their slots at the high class: the land's gate and probe, and the check `sampo lane
    accept` starts, which someone waits on. A builder's own runs, `--evidence` ones included, stay ordinary."""
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.seen = os.path.join(self.tmp, "slot-class")
        self.lane = os.path.join(self.tmp, "lane")
        for name, text in (("calc.py", "def add(a, b):\n    return a + b\n"),
                           ("test_calc.py", "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_a(self):\n"
                                            "        self.assertTrue(True)\n")):
            with open(os.path.join(self.repo, name), "w") as f:
                f.write(text)
        self.git("add", "-A")
        self.git("commit", "-qm", "calc")
        probe = "import os; open(%r, 'a').write(os.environ.get('FOREMAN_SLOT_PRIORITY') or 'normal'); open(%r, 'a').write(chr(10))"
        self.fm("check", "add", f'python3 -c "{probe % (self.seen, self.seen)}"')
        self.fm("check", "affected", f'python3 -c "{probe % (self.seen, self.seen)}" {{names}}')
        self.git("worktree", "add", "-q", "-b", "foreman/lane", self.lane)
        self.tid = json.loads(self.fm("task", "new", "Lane", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                      "--step", "s", "--json", "--focus", cwd=self.lane).stdout)["id"]
        with open(os.path.join(self.lane, "calc.py"), "a") as f:
            f.write("# changed\n")
        self.git("add", "calc.py", cwd=self.lane)
        self.git("commit", "-qm", "lane", cwd=self.lane)

    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, *args], capture_output=True, text=True, check=True).stdout

    def classes(self):
        return open(self.seen).read().split() if os.path.exists(self.seen) else []

    ENV = {"FOREMAN_SLOT_PRIORITY": "", "SAMPO_SLOT_PRIORITY": ""}  # this test's own runner may run with one

    def test_a_builders_own_evidence_runs_stay_ordinary(self):
        # a builder records evidence on every step: those runs must not stand level with the land's gate
        self.fm("check", "--fresh", cwd=self.lane, env=self.ENV)
        self.fm("check", "--fresh", "--evidence", self.tid, "--step", "1", cwd=self.lane, env=self.ENV)
        self.fm("check", "--affected", cwd=self.lane, env=self.ENV, check=False)
        self.fm("check", "--affected", "--evidence", self.tid, "--step", "1", cwd=self.lane, env=self.ENV, check=False)
        self.assertEqual(self.classes(), ["normal"] * 4)

    def test_the_check_sampo_lane_accept_starts_asks_at_the_high_class(self):
        from sampo import train
        probe = [sys.executable, "-c", "import os; print(os.environ.get('FOREMAN_SLOT_PRIORITY') or 'normal')"]
        with mock.patch.dict(os.environ, {"FOREMAN_SLOT_PRIORITY": ""}):
            done, _ = train._run_check(probe, self.tmp)
            self.assertEqual(done.stdout.strip(), "1", "someone waits on the accept's check")
        with mock.patch.dict(os.environ, {"FOREMAN_SLOT_PRIORITY": "0"}):
            done, _ = train._run_check(probe, self.tmp)
            self.assertEqual(done.stdout.strip(), "0", "an opt-out is kept")

    def test_the_lands_gate_asks_at_the_high_class(self):
        self.stamp_review(self.tid)  # T-5968: a lane trains once its review is recorded at its tip
        self._check_merging([self.tid], None)  # T-4963: and its check
        self.fm("lane", "train", self.tid, env=self.ENV)
        # whatever ran before it in the lane stays ordinary; the gate on the merged tree is the last run
        self.assertEqual(self.classes()[-1:], ["1"], "the train's gate ran at the high class")


class FullBox:
    """T-13148: a stand-in kith pod, full (every try answers NO_SLOT) until its free_at (monotonic); it counts the tries it got."""

    def __init__(self, free_at=0.0):
        self.free_at, self.calls = free_at, 0

    def run_pyargs(self, session, rel, pyargs, env, timeout):
        self.calls += 1
        if time.monotonic() < self.free_at:
            return workers.Result(workers.NO_SLOT, "", 0.0, False)
        return workers.Result(0, "", 0.0, False)


def lease_on(tp):
    """A lease on a stand-in worker: the fields Pool.execute keeps counts in, and the transport it sends the class to."""
    w = types.SimpleNamespace(name="stand-in", tp=tp, session={}, classes=0, seconds=0.0, timed=0, timed_s=0.0, est_s=0.0, no_private=False)
    return types.SimpleNamespace(w=w)


class LandOnPod(ForemanTestCase):
    """T-13148: a land's class on a full kith pod waits about as long as a short pause (a local land's wait is one poll of
    cpu_slot), and an ordinary class leaves a pod to a live land- marker here as it leaves a local slot to one (LandYield)."""

    def setUp(self):
        super().setUp()
        env = {"XDG_RUNTIME_DIR": self.tmp, "XDG_CACHE_HOME": os.path.join(self.tmp, "cache"), "SAMPO_SLOTS": "1"}
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)
        for k in (run.SLOT_ENV, "FOREMAN_SLOT", "SAMPO_SLOT_PRIORITY", "FOREMAN_SLOT_PRIORITY", run.LOW_ENV, "FOREMAN_SLOT_LOW"):
            os.environ.pop(k, None)
        self.folder = run._slot_folder()
        for d, new in ((run._LEFT, {}), (run._LAND_YIELD, {"first": None}), (run._LAND, {"n": 0, "mark": None})):
            patch = mock.patch.dict(d, new, clear=True)
            patch.start()
            self.addCleanup(patch.stop)
        self.pool = workers.Pool([], self.tmp, "tests")  # no workers: Pool.execute only counts and retries
        self.pool.first = True  # workers first: a full box is tried again (the run's own mode)

    def land_marker(self):
        mark = run._mark(self.folder, "land-")
        self.assertIsNotNone(mark)
        self.addCleanup(run._unmark, mark)
        return mark

    def test_pod_yields_is_the_local_land_rule(self):
        self.assertFalse(run._pod_yields(), "no land is live")
        self.land_marker()
        self.assertTrue(run._pod_yields(), "an ordinary class yields to a live land")
        with mock.patch.dict(run._ORIGIN, {"v": "land"}):
            self.assertFalse(run._pod_yields(), "a land never yields to a land")
        with mock.patch.dict(os.environ, {run.LOW_ENV: "1"}):
            self.assertFalse(run._pod_yields(), "a low class leaves its slots to ordinary runs, not to a land")

    def test_an_ordinary_class_sends_nothing_to_a_pod_while_a_land_is_live(self):
        self.land_marker()
        tp = FullBox()  # a free pod: only the live land holds the ordinary class off it
        r = self.pool.execute(lease_on(tp), ["-c", "pass"], {}, 30, yields=run._pod_yields)
        self.assertEqual(r.rc, workers.NO_SLOT, r)
        self.assertEqual(tp.calls, 0, "beside a live land the ordinary class is not sent to the pod at all")

    def test_an_ordinary_class_keeps_retrying_a_full_pod_when_no_land_is_live(self):
        tp = FullBox(free_at=time.monotonic() + 0.2)
        with mock.patch.object(workers, "NO_SLOT_PAUSE", 0.05):
            r = self.pool.execute(lease_on(tp), ["-c", "pass"], {}, 30, yields=run._pod_yields)
        self.assertEqual(r.rc, 0, r.err)
        self.assertGreater(tp.calls, 1, "with no land live it keeps trying the full pod")

    def test_a_land_class_gets_a_freed_pod_slot_within_a_short_pause(self):
        """T-13148: a land's pause before the next try is LAND_NO_SLOT_PAUSE_MAX at most (an ordinary class's is up to
        NO_SLOT_PAUSE_MAX, 15 s), so its wait for a freed slot is about its local wait, not a pause of 0.75-1 s or more."""
        free = time.monotonic() + 0.3
        tp = FullBox(free_at=free)
        r = self.pool.execute(lease_on(tp), ["-c", "pass"], {}, 30, land=True, yields=run._pod_yields)
        overshoot = time.monotonic() - free
        self.assertEqual(r.rc, 0, r.err)
        self.assertLess(overshoot, 0.3, f"the land got the freed pod slot {overshoot:.2f} s after it was freed ({tp.calls} tries)")


if __name__ == "__main__":
    unittest.main()
