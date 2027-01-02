"""T-6426 and T-6434: the runner fills its idle slots (a planning pass for a queued S/M task with no scope, the one named gap
for any other skip), records each lane's phase times, and names the slowest phase in its summary.

  python3 plugin/tests/run.py test_run -k Starve      (T-6426: the planning pass, the named gaps, the batch's inheritance)
  python3 plugin/tests/run.py test_run -k Sentinel    (T-6434: the phase summary and the idle share)
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from helpers import SampoTestCase, stub_claude

from sampo import cli
from sampo import core as c
from sampo import serve as sserve

SERVE_REPLY = json.dumps({"scope": ["src/app.py"], "verify": ["python3 -m unittest test_app"]})


class Starve(SampoTestCase):
    repo_seed = ("seed", (("src/app.py", "x = 1\n"), ("src/other.py", "y = 2\n"),
                          ("docs/café.md", "# c\n"), ('docs/a"b.md', "# q\n")))

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def task(self, title, *extra):
        return self.fm_json("task", "new", title, "--type", "FIX", "--ac", "works", "--step", "fix it", *extra)["id"]

    def brief(self, tid):
        return c.find_brief(self.p, tid)

    def test_plan_worker_exit_reason_names_the_error_from_the_result_json_when_stderr_is_empty(self):  # T-12732
        # claude -p --output-format json exits 1 with its error in stdout's result object and nothing on stderr (918
        # planning exits a day logged no reason): the run's gap names the subtype and the result text
        from sampo import budget
        tid = self.task("planning fails", "--tier", "S")
        tmp = tempfile.mkdtemp(prefix="t12732-")
        self.addCleanup(shutil.rmtree, tmp, True)
        reply = json.dumps({"type": "result", "subtype": "error_max_budget_usd", "is_error": True,
                            "result": "Credit balance is too low"})
        with mock.patch.dict(os.environ, stub_claude(tmp, reply, code=1)), \
                mock.patch.object(budget, "record"), self.assertRaises(RuntimeError) as got:
            sserve._plan_worker(self.p, tid, "sonnet")
        self.assertIn("error_max_budget_usd", str(got.exception), str(got.exception))
        self.assertIn("Credit balance is too low", str(got.exception), str(got.exception))
        self.assertEqual(sserve._claude_failure('{"type": "system", "subtype": "init"}', "boom"), "boom",
                         "with no result object, stderr names the failure")
        self.assertEqual(sserve._claude_failure("", ""), "no output")

    def test_a_planned_task_with_no_scope_is_planned_on_a_free_slot(self):
        tid = self.task("tidy the app", "--tier", "S")
        calls = []

        def ask(prompt):
            calls.append(prompt)
            return SERVE_REPLY
        gap = sserve.plan_head(self.p, self.brief(tid), ask=ask)
        self.assertEqual(gap, "")  # planned: no gap named
        self.assertEqual(len(calls), 1)  # one cheap call per task
        self.assertEqual(self.brief(tid).meta.get("scope"), ["src/app.py"])
        self.assertEqual(self.brief(tid).meta.get("plan_verify"), ["python3 -m unittest test_app"])
        # the picker now takes it: a free slot gets it, so the pool starts it rather than skipping it
        self.assertEqual([x.id for x in sserve._batch(self.p, self.brief(tid), set(), 1, [])], [tid])

    def test_a_reply_that_names_no_tracked_file_names_the_gap_and_writes_nothing(self):
        tid = self.task("tidy the app", "--tier", "S")
        gap = sserve.plan_head(self.p, self.brief(tid), ask=lambda prompt: "I cannot tell.")
        self.assertIn("no scope", gap)
        self.assertFalse(self.brief(tid).meta.get("scope"))

    def test_a_reply_naming_an_untracked_path_is_no_scope(self):
        tid = self.task("tidy the app", "--tier", "S")
        reply = json.dumps({"scope": ["nope/missing.py"], "verify": []})
        self.assertIn("no scope", sserve.plan_head(self.p, self.brief(tid), ask=lambda prompt: reply))
        self.assertFalse(self.brief(tid).meta.get("scope"))

    def test_a_big_task_names_its_gap_without_a_call(self):  # T-7190: an L task is planned like an M one
        from types import SimpleNamespace as NS
        calls = []
        big = NS(id="T-9", tier="XL", status="planned", meta={}, title="big rewrite", sections=[])
        gap = sserve.plan_head(self.p, big, ask=lambda prompt: calls.append(prompt) or SERVE_REPLY)
        self.assertIn("XL tier", gap)
        self.assertEqual(calls, [])

    def test_an_unplanned_task_names_its_gap_without_a_call(self):
        tid = self.task("captured only", "--tier", "S")
        b = self.brief(tid)
        b.meta["status"] = "captured"  # a capture the intake planner has not planned yet (status is meta's)
        c.save_brief(self.p, b)
        self.assertEqual(self.brief(tid).status, "captured")
        calls = []
        gap = sserve.plan_head(self.p, self.brief(tid), ask=lambda prompt: calls.append(prompt) or SERVE_REPLY)
        self.assertIn("unplanned", gap)
        self.assertIn("sampo task plan", gap)
        self.assertEqual(calls, [])

    def test_a_failed_model_call_names_the_gap(self):
        tid = self.task("tidy the app", "--tier", "S")

        def ask(prompt):
            raise OSError("claude is not installed")
        self.assertIn("no scope", sserve.plan_head(self.p, self.brief(tid), ask=ask))

    def test_a_failed_model_call_is_not_repeated_until_PLAN_RETRY_passes(self):  # T-6880: a failing planner is not re-called per pass
        tid = self.task("tidy the app", "--tier", "S")
        calls = []

        def ask(prompt):
            calls.append(prompt)
            raise OSError("claude is not installed")
        sserve._PLAN_FAILS.clear()
        self.assertIn("no scope", sserve.plan_head(self.p, self.brief(tid), ask=ask))
        self.assertIn("no scope", sserve.plan_head(self.p, self.brief(tid), ask=ask))
        self.assertEqual(len(calls), 1, "a failed call is remembered: the next pass does not call the planner again")
        sserve._PLAN_FAILS[(self.p.root, tid)] -= sserve.PLAN_RETRY  # the failure is PLAN_RETRY old
        sserve.plan_head(self.p, self.brief(tid), ask=ask)
        self.assertEqual(len(calls), 2, "after PLAN_RETRY the planner is tried again")

    def test_plan_backoff_doubles_the_wait_for_each_failed_round_in_a_row(self):
        # T-12724: on 2026-12-10 the run started 3,117 planning workers on 261 tasks (26 scoped), each failed task again
        # every 30 min; a task whose rounds keep failing now waits twice as long after each, up to PLAN_RETRY_MAX
        from concurrent.futures import Future
        tid = self.task("tidy the app", "--tier", "S")
        key = (self.p.root, tid)
        sserve._PLAN_FAILS.clear()
        sserve._PLAN_FAIL_N.clear()
        self.addCleanup(sserve._PLAN_HALT.clear)
        self.addCleanup(sserve._PLAN_YIELD.clear)

        rounds = iter(range(100))

        def failed_round():  # another reason each time: the same one twice is held at once, with no wait to double (T-12815)
            fut = Future()
            fut.set_exception(RuntimeError(f"no plan file, try {next(rounds)}"))
            sserve._plan_done(self.p, (tid, sserve.PLAN_WORKER_MODELS[-1]), fut)
        failed_round()
        self.assertEqual(sserve._plan_wait(self.p, tid), sserve.PLAN_RETRY, "the first failed round waits PLAN_RETRY")
        failed_round()
        self.assertEqual(sserve._plan_wait(self.p, tid), 2 * sserve.PLAN_RETRY, "the second in a row waits twice that")
        sserve._PLAN_FAILS[key] -= sserve.PLAN_RETRY + 1  # one PLAN_RETRY on: still inside the doubled wait
        self.assertTrue(sserve._plan_failed_recently(self.p, tid))
        for _ in range(40):
            failed_round()
        self.assertEqual(sserve._plan_wait(self.p, tid), max(sserve.PLAN_RETRY, sserve.PLAN_RETRY_MAX), "capped")

    def test_handoff_backoff_survives_a_re_exec(self):
        # T-12735: _PLAN_FAILS and _PLAN_FAIL_N are process state; a re-exec onto a merge forgot every failed round, so each
        # unplanned task was planned again at once (28 starts in the 11 min after 2026-12-10 22:48Z). The handoff carries them.
        from types import SimpleNamespace
        tid = self.task("tidy the app", "--tier", "S")
        key = (self.p.root, tid)
        sserve._PLAN_FAILS.clear()
        sserve._PLAN_FAIL_N.clear()
        sserve._plan_fail(self.p, tid)
        sserve._plan_fail(self.p, tid)
        when = sserve._PLAN_FAILS[key]
        with mock.patch.object(sserve, "_exec_ready", return_value=True), \
                mock.patch.object(sserve, "_exec_self", return_value=True):  # the exec "happened": the handoff stays
            self.assertTrue(sserve._hand_over(self.p, SimpleNamespace(), {}, set(), set(), 0, 0))
        sserve._PLAN_FAILS.clear()  # the new image starts with nothing in memory
        sserve._PLAN_FAIL_N.clear()
        self.assertIsNotNone(sserve._handoff_take(self.p))
        self.assertEqual(sserve._PLAN_FAIL_N.get(key), 2, "the failed-round count survives the re-exec")
        self.assertEqual(sserve._PLAN_FAILS.get(key), when, "the time of the last failure survives too")
        self.assertEqual(sserve._plan_wait(self.p, tid), 2 * sserve.PLAN_RETRY, "so the next worker waits the doubled wait")
        self.assertTrue(sserve._plan_failed_recently(self.p, tid))

    def test_plan_backoff_pauses_planning_when_no_round_in_the_window_scoped(self):
        # T-12724: a refusal class every worker hits (five came one after another on 2026-12-10) stops new workers after
        # PLAN_YIELD_N failed rounds, not after thousands; one scoped round in the window keeps planning going
        from concurrent.futures import Future
        sserve._PLAN_HALT.clear()
        sserve._PLAN_YIELD.clear()
        self.addCleanup(sserve._PLAN_HALT.clear)
        self.addCleanup(sserve._PLAN_YIELD.clear)
        started = []

        class Pool:
            def submit(self, *a):
                started.append(a)
                return object()
        for _ in range(sserve.PLAN_YIELD_N - 1):
            sserve._plan_round("RuntimeError: no plan file")
        sserve._plan_round("")
        self.assertTrue(sserve._plan_start(self.p, Pool(), {}, "T-1", "haiku"), "a scoped round in the window: planning goes on")
        for _ in range(sserve.PLAN_YIELD_N):
            sserve._plan_round("RuntimeError: no plan file")
        self.assertFalse(sserve._plan_start(self.p, Pool(), {}, "T-1", "haiku"), "a window of failures pauses planning")
        self.assertEqual(len(started), 1, "no worker started while paused")

    def test_plan_backoff_worker_prompt_asks_for_every_option_the_plan_gate_requires(self):
        # T-12724: the worker's system prompt is written apart from the gate's Approach rules; the do-less option the gate
        # requires was missing from it, and ~200 worker plans were refused for it after the other classes were fixed
        from sampo import core
        prompt = sserve.PLAN_WORKER_SYSTEM
        for name in ("_EXISTS_RE", "_LESS_RE", "_CHOICE_RE", "_OUTCOME_RE"):
            self.assertTrue(getattr(core, name).search(prompt), f"the worker prompt asks for nothing {name} accepts")
        for field in ('"functions"', '"criteria"', '"scope"', '"steps"', '"risks"', '"interpretation"'):
            self.assertIn(field, prompt)

    def test_a_tracked_file_with_quoted_or_non_ASCII_name_is_scoped(self):  # T-6880: ls-files -z, names come raw
        for name in ("docs/café.md", 'docs/a"b.md'):
            tid = self.task(f"tidy {name}", "--tier", "S")
            reply = json.dumps({"scope": [name], "verify": []})
            self.assertEqual(sserve.plan_head(self.p, self.brief(tid), ask=lambda prompt: reply), "", name)
            self.assertEqual(self.brief(tid).meta.get("scope"), [name])

    def test_a_batch_inherits_its_members_scopes_and_verify_commands(self):
        a = self.task("first", "--tier", "S", "--scope", "src/app.py")
        b = self.task("second", "--tier", "S", "--scope", "src/other.py")
        for tid, verify in ((a, "python3 -m unittest test_a"), (b, "python3 -m unittest test_b")):
            cli.mutate(self.p, tid, lambda x, v=verify: x.meta.__setitem__("plan_verify", [v]), None)
        host, _ids = cli._make_batch(self.p, [a, b], "Batch: first; second")
        h = self.brief(host.id)
        self.assertEqual(sorted(h.meta.get("scope")), ["src/app.py", "src/other.py"])
        self.assertEqual(sorted(h.meta.get("plan_verify")), ["python3 -m unittest test_a", "python3 -m unittest test_b"])

    def test_plan_worker_heads_take_the_gapped_heads_first_then_the_captured_deps_of_queued_tasks(self):  # T-9204
        gap = self.task("planned, no scope", "--tier", "S")
        held = self.task("captured, a queued task depends on it", "--tier", "S")
        self.task("scoped", "--tier", "S", "--scope", "src/other.py")
        top = self.task("waits on the captured one", "--tier", "S")
        cli.mutate(self.p, top, lambda x: x.meta.__setitem__("depends_on", [held]), None)
        b = self.brief(held)
        b.meta["status"] = "captured"  # a capture the intake planner has not planned: a planning worker plans it too
        c.save_brief(self.p, b)
        every = c.load_briefs(self.p)
        got = sserve._plan_worker_heads(self.p, every, set(), {}, 9)
        ids = [t for t, _m in got]
        self.assertEqual(got[0], (gap, "haiku"), "the first free slot's worker takes the first no-scope head, on haiku")
        self.assertEqual(set(ids[:2]), {gap, top}, "the no-scope heads come before any captured dependency")
        self.assertEqual(ids[-1], held, "the captured task a queued task depends on comes last")
        self.assertEqual(len(sserve._plan_worker_heads(self.p, every, set(), {}, 1)), 1, "at most the free slots")
        self.assertEqual(sserve._plan_worker_heads(self.p, every, set(), {gap: "haiku"}, 9)[0], (gap, "sonnet"),
                         "a refused plan escalates once, to the next model")
        self.assertNotIn(gap, [t for t, _m in sserve._plan_worker_heads(self.p, every, set(), {gap: "sonnet"}, 9)],
                         "a task the next model was tried on is not taken again this run")

    def test_a_planning_worker_a_lane_needs_is_stopped_and_judged_by_no_one(self):  # T-9204: preempted, not failed
        import subprocess
        from concurrent.futures import Future
        tid = self.task("the worker a lane takes the slot from", "--tier", "S")
        pr = subprocess.Popen(["sleep", "30"], start_new_session=True)  # a worker's process group, as _popen starts it
        sserve._PLAN_PROCS[tid] = pr
        fut = Future()
        fut.set_exception(RuntimeError("claude exit -9"))  # what a stopped worker's future holds
        try:
            self.assertTrue(sserve._plan_preempt({fut: (tid, "haiku")}), "a running worker gives up its slot")
            pr.wait(timeout=30)
            self.assertIn(tid, sserve._PLAN_PREEMPTED)
            sserve._plan_done(self.p, (tid, "haiku"), fut)
        finally:
            sserve._PLAN_PROCS.pop(tid, None)
            if pr.poll() is None:
                pr.kill()
        self.assertNotIn(tid, sserve._PLAN_PREEMPTED, "the mark is cleared once the worker is handled")
        self.assertNotIn((self.p.root, tid), sserve._PLAN_FAILS, "a preempted plan is not a failed one: no retry wait")
        self.assertFalse(sserve._plan_preempt({}), "no worker running: nothing to take a slot from")


class Sentinel(SampoTestCase):
    def phases(self, wait=0, plan=0, build=0, review=0, land=0):
        return {"wait": wait, "plan": plan, "build": build, "review": review, "land": land}

    def test_the_summary_names_the_slowest_phase(self):
        got = sserve.phase_summary({"T-1": self.phases(wait=60, plan=30, build=1800, review=120, land=300),
                                    "T-2": self.phases(wait=0, plan=20, build=900, review=60, land=200)})
        self.assertIn("slowest: build", got)

    def test_a_seeded_slow_land_is_the_top_sink(self):
        got = sserve.phase_summary({"T-1": self.phases(wait=5, plan=5, build=60, review=10, land=3600)})
        self.assertIn("slowest: land", got)
        self.assertIn("land 60.0", got)  # lane-minutes per phase, one decimal

    def test_the_summary_says_how_much_slot_time_sat_idle(self):
        got = sserve.phase_summary({"T-1": self.phases(build=600)}, idle_s=600, slot_s=1200)
        self.assertIn("idle 50%", got)

    def test_no_lanes_no_summary(self):
        self.assertEqual(sserve.phase_summary({}), "")


class MemoryGate(unittest.TestCase):  # T-9085: a run.py, lane or runner worker waits while the machine is short of memory
    def test_discovery_restores_only_explicit_environment_keys_in_the_worker_runner(self):
        import fmguard
        with open(self.run.__file__, encoding="utf-8") as source:
            self.assertEqual(fmguard._runner_moves(source.read()), set())

    def test_discovery_must_not_apply_fixture_memory_limits_to_the_controller(self):
        run = self.run
        keys = [prefix + name for prefix in ("SAMPO_", "FOREMAN_") for name in ("MEM_FLOOR_MB", "MEM_PSI_BAR")]
        for prefix in ("", "SAMPO_", "FOREMAN_"):
            for failure in (False, True):
                with self.subTest(prefix=prefix, failure=failure), mock.patch.dict(os.environ), \
                        mock.patch.object(sys, "path", sys.path.copy()):
                    for key in keys:
                        os.environ.pop(key, None)
                    if prefix:
                        os.environ[prefix + "MEM_FLOOR_MB"] = "12288"
                        os.environ[prefix + "MEM_PSI_BAR"] = "2"
                    original = {k: os.environ.get(k) for k in keys}

                    def discover(*args, **kwargs):
                        # helpers.py supplies these defaults to isolated test processes.
                        for name in keys:
                            os.environ[name] = "1" if "FLOOR" in name else "100"
                        if failure:
                            raise ImportError("synthetic failure")
                        return unittest.TestSuite()

                    with mock.patch.object(unittest.TestLoader, "discover", side_effect=discover):
                        if failure:
                            with self.assertRaises(ImportError):
                                run.classes(["test_fake.py"], [])
                        else:
                            self.assertEqual(run.classes(["test_fake.py"], []), [])
                    self.assertEqual({k: os.environ.get(k) for k in keys}, original)
                    self.assertTrue(run.mem_short(meminfo=self.meminfo(40000),
                                                  psi="full avg10=75.74 avg60=33.00 avg300=0.20 total=1024"))

    def setUp(self):
        import run
        self.run = run
        self.tmp = tempfile.mkdtemp(prefix="t9085-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        # T-9085 review round 5: 0 is not an off switch any more, so the gate never trips here by a floor of 1 MB free and a
        # pressure bar no stall (0 to 100%) passes
        env = {"XDG_RUNTIME_DIR": self.tmp, "SAMPO_SLOTS": "1", "SAMPO_MEM_FLOOR_MB": "1", "SAMPO_MEM_PSI_BAR": "100"}
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)
        for k in (run.SLOT_ENV, "FOREMAN_SLOT", "FOREMAN_SLOTS", "SAMPO_SLOT_PRIORITY", "FOREMAN_SLOT_PRIORITY"):
            os.environ.pop(k, None)
        for name, value in (("_HELD", {"n": 0, "until": 0.0}), ("_DEFER", {"first": None}),
                            ("_LOW", {"until": None}), ("_SAID", []), ("_MEM_SAID", [])):
            p = mock.patch.object(run, name, value)
            p.start()
            self.addCleanup(p.stop)

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux job sandbox")
    def test_read_only_slot_mount_shares_the_real_lock_and_never_writes_holder_data(self):
        import errno
        path = os.path.join(self.tmp, "0")
        with open(path, "wb") as f:
            f.write(b"unchanged")
        real = os.open

        def readonly(name, flags, *args):
            if flags & (os.O_RDWR | os.O_CREAT):
                raise OSError(errno.EROFS, "read-only mount")
            return real(name, flags, *args)

        with mock.patch.object(os, "open", side_effect=readonly):
            slot = self.run._take(self.tmp, [0])
        self.assertIsNotNone(slot)
        try:
            with self.assertRaises(OSError):
                os.write(slot[1], b"no")
            with open(path, "r+b") as other, self.assertRaises(BlockingIOError):
                self.run.fcntl.flock(other, self.run.fcntl.LOCK_EX | self.run.fcntl.LOCK_NB)
            with open(path, "rb") as f:
                self.assertEqual(f.read(), b"unchanged")
        finally:
            os.close(slot[1])
        with open(path, "r+b") as busy:
            self.run.fcntl.flock(busy, self.run.fcntl.LOCK_EX)
            with mock.patch.object(os, "open", side_effect=readonly):
                self.assertIsNone(self.run._take(self.tmp, [0]))
        os.symlink(path, os.path.join(self.tmp, "1"))
        with mock.patch.object(os, "open", side_effect=readonly):
            self.assertIsNone(self.run._take(self.tmp, [1, 2]))
        with mock.patch.object(os, "open", side_effect=OSError(errno.EACCES, "denied")) as denied:
            self.assertIsNone(self.run._take(self.tmp, [0]))
            self.assertEqual(denied.call_count, 1)

    def meminfo(self, avail_mb):
        return f"MemTotal:       63400000 kB\nMemAvailable:   {avail_mb * 1024} kB\n"

    def test_memory_floor_reads_meminfo_and_names_the_floor(self):
        why = self.run.mem_short(meminfo=self.meminfo(5120), psi="", floor=6144, bar=0)
        self.assertIsNotNone(why)
        self.assertIn("5120 MB available", why)
        self.assertIn("floor 6144 MB", why)
        self.assertIsNone(self.run.mem_short(meminfo=self.meminfo(8192), psi="", floor=6144, bar=0))

    def test_memory_pressure_full_avg10_over_the_bar_is_short(self):
        psi = "some avg10=40.00 avg60=1.00 avg300=9.00 total=1\nfull avg10=12.50 avg60=3.00 avg300=8.00 total=2\n"
        why = self.run.mem_short(meminfo=self.meminfo(40000), psi=psi, floor=0, bar=10.0)
        self.assertIsNotNone(why)
        self.assertIn("full avg10 12.5", why)
        calm = psi.replace("full avg10=12.50", "full avg10=4.00")
        self.assertIsNone(self.run.mem_short(meminfo=self.meminfo(40000), psi=calm, floor=0, bar=10.0))

    def test_memory_gate_is_off_at_zero_floor_and_zero_bar(self):
        psi = "full avg10=99.00 avg60=0 avg300=0 total=1\n"
        self.assertIsNone(self.run.mem_short(meminfo=self.meminfo(100), psi=psi, floor=0, bar=0))

    def test_default_floor_is_capped_at_half_the_machine_memory(self):  # edge: an 8 GB host's 6 GB floor was never reached
        # helpers.py sets SAMPO_MEM_FLOOR_MB=0 and core mirrors it to FOREMAN_MEM_FLOOR_MB: clear both, or _env reads the 0
        with mock.patch.dict(os.environ), mock.patch("builtins.open", mock.mock_open(read_data="MemTotal:       8000000 kB\n")):
            os.environ.pop("SAMPO_MEM_FLOOR_MB", None)
            os.environ.pop("FOREMAN_MEM_FLOOR_MB", None)
            self.assertLess(self.run.mem_floor_default(), self.run.MEM_FLOOR_MB)
            self.assertAlmostEqual(self.run.mem_floor(), 8000000 / 2048, places=3)

    def test_a_memory_start_waits_for_the_last_one_to_settle(self):  # race: waiters the reading cleared together all started
        os.environ["SAMPO_MEM_FLOOR_MB"] = "0"
        self.assertIsNone(self.run._mem_admit(self.tmp))
        why = self.run._mem_admit(self.tmp)
        self.assertIsNotNone(why)
        self.assertIn("settling", why)

    def test_memory_short_waiting_run_takes_no_slot_and_says_why(self):
        err = io.StringIO()
        with mock.patch.dict(os.environ, {"SAMPO_MEM_FLOOR_MB": str(10 ** 9)}), contextlib.redirect_stderr(err):
            with self.run.cpu_slot(wait=1.5, poll=0.05) as slot:
                self.assertIsNone(slot)  # the wait ran out: the class runs anyway, without a slot
        self.assertIn("waiting for memory", err.getvalue())
        self.assertIn("floor", err.getvalue())

    def test_memory_run_starts_once_memory_frees(self):
        err = io.StringIO()
        os.environ["SAMPO_MEM_FLOOR_MB"] = str(10 ** 9)

        def free():
            time.sleep(1.2)
            os.environ["SAMPO_MEM_FLOOR_MB"] = "0"
        threading.Thread(target=free, daemon=True).start()
        with contextlib.redirect_stderr(err):
            t0 = time.monotonic()
            with self.run.cpu_slot(wait=20, poll=0.05) as slot:
                self.assertIsNotNone(slot)
                self.assertGreaterEqual(time.monotonic() - t0, 1.0)
        self.assertIn("waiting for memory", err.getvalue())

    def test_memory_short_run_without_a_slot_folder_waits_too(self):  # edge: the no-folder path skipped the memory gate
        err = io.StringIO()
        os.environ["SAMPO_MEM_FLOOR_MB"] = str(10 ** 9)

        def free():
            time.sleep(0.6)
            os.environ["SAMPO_MEM_FLOOR_MB"] = "0"
        threading.Thread(target=free, daemon=True).start()
        with mock.patch.dict(os.environ, {"SAMPO_SLOTS": "0"}), contextlib.redirect_stderr(err):
            t0 = time.monotonic()
            with self.run.cpu_slot(wait=20, poll=0.05) as slot:
                self.assertIsNone(slot)
                self.assertGreaterEqual(time.monotonic() - t0, 0.5)
        self.assertIn("waiting for memory", err.getvalue())

    def test_a_small_run_waits_for_memory_past_its_slot_wait(self):  # edge: small runs gave up on memory at SMALL_WAIT
        err = io.StringIO()
        os.environ["SAMPO_MEM_FLOOR_MB"] = str(10 ** 9)

        def free():
            time.sleep(0.5)
            os.environ["SAMPO_MEM_FLOOR_MB"] = "0"
        threading.Thread(target=free, daemon=True).start()
        with mock.patch.object(self.run, "SMALL_WAIT", 0.05), contextlib.redirect_stderr(err):
            t0 = time.monotonic()
            with self.run.cpu_slot(wait=20, poll=0.05, small=True) as slot:
                self.assertGreaterEqual(time.monotonic() - t0, 0.45)
                self.assertIsNotNone(slot)
        self.assertIn("waiting for memory", err.getvalue())

    def test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss(self):
        def rss_mb():
            with open("/proc/self/status") as f:
                return int(next(x for x in f if x.startswith("VmRSS:")).split()[1]) / 1024
        holder_ready, release = threading.Event(), threading.Event()

        def hold():
            with self.run.cpu_slot(wait=30, poll=0.05) as slot:
                self.assertIsNotNone(slot)
                holder_ready.set()
                release.wait(30)
        t = threading.Thread(target=hold, daemon=True)
        t.start()
        self.assertTrue(holder_ready.wait(10))
        before = rss_mb()
        with contextlib.redirect_stderr(io.StringIO()), self.run.cpu_slot(wait=3, poll=0.05) as slot:
            self.assertIsNone(slot)  # the one slot is held: this run waits, then runs without one
        after = rss_mb()
        release.set()
        t.join(10)
        self.assertLess(after - before, 8.0, f"a waiting run grew {after - before:.1f} MB ({before:.1f} -> {after:.1f})")

    def test_a_run_with_no_slot_pool_is_admitted_one_at_a_time_too(self):  # edge: SAMPO_SLOTS=0 waiters were released together
        os.environ["SAMPO_MEM_FLOOR_MB"] = str(10 ** 9)

        def free():
            time.sleep(0.4)
            os.environ["SAMPO_MEM_FLOOR_MB"] = "0"
        threading.Thread(target=free, daemon=True).start()
        asked = []
        answers = ["a memory start 0.5 s ago is settling", None]

        def admit(folder):
            asked.append(folder)
            return answers.pop(0)
        with mock.patch.dict(os.environ, {"SAMPO_SLOTS": "0"}), mock.patch.object(self.run, "_mem_admit", admit), \
                contextlib.redirect_stderr(io.StringIO()):
            with self.run.cpu_slot(wait=30, poll=0.05) as slot:
                self.assertIsNone(slot)
        self.assertEqual(len(asked), 2, "the waiter asked the admission once per refusal and was let in on the second")

    def test_a_nested_run_does_not_wait_for_memory_its_parent_passed(self):  # edge: a nested run held its class for the whole wait
        with mock.patch.dict(os.environ, {self.run.SLOT_ENV: "1", "SAMPO_MEM_FLOOR_MB": str(10 ** 9)}):
            t0 = time.monotonic()
            with self.run.cpu_slot(wait=30, poll=0.05) as slot:
                self.assertIsNone(slot)
            self.assertLess(time.monotonic() - t0, 3.0)

    def test_a_stamp_in_the_future_is_not_settling_and_a_symlink_is_not_written_through(self):  # edge: clock set back; adversary
        stamp = os.path.join(self.tmp, "mem.admit")
        with open(stamp, "w") as f:
            f.write("1")
        future = time.time() + 3600
        os.utime(stamp, (future, future))
        self.assertIsNone(self.run._mem_admit(self.tmp), "a clock set back must not hold every start for an hour")
        victim = os.path.join(self.tmp, "victim")
        with open(victim, "w") as f:
            f.write("keep")
        os.unlink(stamp)
        os.symlink(victim, stamp)
        self.run._mem_admit(self.tmp)
        with open(victim) as f:
            self.assertEqual(f.read(), "keep")

    def test_a_zero_memory_setting_is_unset_not_an_off_switch(self):  # review r5 adversary: a builder's SAMPO_MEM_FLOOR_MB=0 switched it off
        with mock.patch.dict(os.environ, {"SAMPO_MEM_FLOOR_MB": "0", "SAMPO_MEM_PSI_BAR": "0",
                                          "FOREMAN_HOST": "load=0.1,cpus=8"}), \
                mock.patch.object(c, "_mem_available_mb", return_value=2000.0), mock.patch.object(c, "_memory_stall", return_value=99.0):
            self.assertEqual(self.run.mem_floor(), self.run.mem_floor_default())
            self.assertEqual(self.run.mem_bar(), self.run.MEM_PSI_BAR)
            self.assertIn("short of memory", c.host_strain(nice_free=True, sample=False, memory=True))

    def test_a_sandbox_never_inherits_the_memory_gate_settings(self):  # review r5 adversary: sandbox_env passed them through
        base = {"SAMPO_MEM_FLOOR_MB": "0", "SAMPO_MEM_PSI_BAR": "0", "SAMPO_LANE_MEM_WAIT": "0", "SAMPO_OTHER": "1"}
        env = c.sandbox_env(base)
        self.assertNotIn("SAMPO_MEM_FLOOR_MB", env)
        self.assertNotIn("SAMPO_MEM_PSI_BAR", env)
        self.assertNotIn("SAMPO_LANE_MEM_WAIT", env)
        self.assertEqual(env.get("SAMPO_OTHER"), "1")

    def test_the_memory_wait_line_says_how_long_it_may_last(self):  # review r5 edge: the wait was silent to its bound
        err = io.StringIO()
        with mock.patch.object(self.run, "_MEM_SAID", []), contextlib.redirect_stderr(err):
            self.run._say_memory("the host is short of memory (100 MB available, floor 6144 MB)", 3600)
        self.assertIn("waiting for memory", err.getvalue())
        self.assertIn("at most 3600 s", err.getvalue())

    def test_a_small_run_whose_memory_wait_ends_past_its_slot_wait_still_gets_a_slot(self):  # review r5 edge: deadline past
        held, release = [], threading.Event()

        def hold(small):
            with self.run.cpu_slot(wait=30, poll=0.05, small=small) as slot:
                held.append(slot)
                release.wait(30)
        threads = []
        for small in (True, True, False):  # n=1: the express slots x0 and x1 and the pool's 0, all held
            t = threading.Thread(target=hold, args=(small,), daemon=True)
            t.start()
            threads.append(t)
            deadline = time.monotonic() + 10
            while len(held) < len(threads) and time.monotonic() < deadline:
                time.sleep(0.01)
        self.assertEqual(sum(s is not None for s in held), 3, f"the holders hold every slot first: {held}")
        os.environ["SAMPO_MEM_FLOOR_MB"] = str(10 ** 9)

        def clear_then_free():
            time.sleep(1.2)  # memory clears after the small run's SMALL_WAIT (1.0 s) has passed
            os.environ["SAMPO_MEM_FLOOR_MB"] = "1"
            time.sleep(0.4)  # a slot frees (1.6 s) before the deadline the run gets from the clearing (about 2.2 s)
            release.set()
        threading.Thread(target=clear_then_free, daemon=True).start()
        err = io.StringIO()
        with mock.patch.object(self.run, "SMALL_WAIT", 1.0), mock.patch.object(self.run, "MEM_POLL", 0.05), \
                contextlib.redirect_stderr(err):
            with self.run.cpu_slot(wait=20, poll=0.05, small=True) as slot:
                self.assertIsNotNone(slot, "a small run that waited for memory gets its full slot wait, not one attempt")
        for t in threads:
            t.join(10)

    def test_a_run_that_finds_no_free_slot_when_memory_clears_stamps_nothing(self):  # review r5 edge: stamped without a slot
        release = threading.Event()
        ready = []

        def hold():
            with self.run.cpu_slot(wait=30, poll=0.05):
                ready.append(True)
                release.wait(30)
        t = threading.Thread(target=hold, daemon=True)
        t.start()
        deadline = time.monotonic() + 10
        while not ready and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertTrue(ready)
        os.environ["SAMPO_MEM_FLOOR_MB"] = str(10 ** 9)

        def clear():
            time.sleep(0.2)
            os.environ["SAMPO_MEM_FLOOR_MB"] = "1"
        threading.Thread(target=clear, daemon=True).start()
        with contextlib.redirect_stderr(io.StringIO()):
            with self.run.cpu_slot(wait=1, poll=0.05) as slot:
                self.assertIsNone(slot)
        stamp = os.path.join(self.run._slot_folder(), "mem.admit")
        self.assertTrue(not os.path.exists(stamp) or os.path.getsize(stamp) == 0,
                        "a run that took no slot must not hold the next memory start off for MEM_SETTLE")
        release.set()
        t.join(10)

    def test_a_negative_memory_setting_keeps_the_default_gate_on(self):  # a typo's minus sign read as 0 switched the gate off
        with mock.patch.dict(os.environ, {"SAMPO_MEM_FLOOR_MB": "-5", "SAMPO_MEM_PSI_BAR": "-1"}):
            self.assertEqual(self.run.mem_floor(), self.run.mem_floor_default())
            self.assertEqual(self.run.mem_bar(), self.run.MEM_PSI_BAR)
            self.assertEqual(c._env_number("SAMPO_MEM_FLOOR_MB", 6144), 6144.0)

    def test_the_runner_asks_lane_new_not_to_wait_and_treats_a_memory_refusal_as_retry(self):  # speed: no 600 s sleep in a pilot
        from sampo import lanes, serve
        calls = []
        with mock.patch.object(serve, "_fm", lambda *a, **k: calls.append(k) or mock.Mock(returncode=0, stderr="", stdout="{}")):
            serve._new_lane(mock.Mock(root="."), "T-1")
        self.assertEqual(calls[0].get("env", {}).get("SAMPO_LANE_MEM_WAIT"), "0")
        short = "the host is short of memory (100 MB available, floor 6144 MB)"
        with mock.patch.dict(os.environ, {"SAMPO_LANE_MEM_WAIT": "0"}):
            self.assertEqual(lanes._wait_for_memory(lambda: short, wait=30, poll=0.01), short)
        self.assertTrue(serve.lane_refused_for_host("host is short of memory: no new lane until at least 512 MB of memory is free"))
        self.assertTrue(serve.lane_refused_for_host("host is loaded: no new lane until it eases"))
        self.assertFalse(serve.lane_refused_for_host("lane exists"))
        lift = lanes._lift(short, [], [], [])  # the refusal names the memory floor, not the old 512 MB one
        self.assertIn("memory frees", lift)
        self.assertTrue(serve.lane_refused_for_host(lift))

    def host_memory(self, avail_mb, stall=None):  # the host's own readings (FOREMAN_HOST's mem_mb does not reach the gate)
        return mock.patch.multiple(c, _mem_available_mb=mock.Mock(return_value=float(avail_mb)),
                                   _memory_stall=mock.Mock(return_value=stall))

    def test_memory_short_host_refuses_a_lane_or_runner_start(self):  # the start refusal host_strain gives lanes and workers
        env = {"FOREMAN_HOST": "load=0.1,cpus=8", "SAMPO_MEM_FLOOR_MB": str(10 ** 9)}
        with mock.patch.dict(os.environ, env), self.host_memory(20000):
            why = c.host_strain(nice_free=True, sample=False, memory=True)
        self.assertIsNotNone(why)
        self.assertIn("short of memory", why)
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=0.1,cpus=8", "SAMPO_MEM_FLOOR_MB": "6144"}), \
                self.host_memory(20000):
            self.assertIsNone(c.host_strain(nice_free=True, sample=False, memory=True))

    def test_memory_floor_is_for_starts_only_hooks_and_other_callers_keep_their_limits(self):
        env = {"FOREMAN_HOST": "load=0.1,cpus=8,mem_mb=2000", "SAMPO_MEM_FLOOR_MB": "6144"}
        with mock.patch.dict(os.environ, env), self.host_memory(2000):
            self.assertIsNone(c.host_strain(nice_free=True, sample=False), "a hook or ambient run is not refused for memory")
            self.assertIn("short of memory", c.host_strain(nice_free=True, sample=False, memory=True))

    def test_a_small_host_floor_is_capped_at_half_its_memory_for_starts(self):  # edge: an 8 GB host's 6 GB floor refused every start
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=0.1,cpus=8"}), \
                mock.patch.object(c, "_mem_total_mb", return_value=8000.0), mock.patch.object(c, "_memory_stall", return_value=None):
            os.environ.pop("SAMPO_MEM_FLOOR_MB", None)
            os.environ.pop("FOREMAN_MEM_FLOOR_MB", None)
            with mock.patch.object(c, "_mem_available_mb", return_value=5000.0):
                self.assertIsNone(c.host_strain(nice_free=True, sample=False, memory=True), "5 GB free clears the 4 GB floor")
            with mock.patch.object(c, "_mem_available_mb", return_value=3000.0):
                why = c.host_strain(nice_free=True, sample=False, memory=True)
        self.assertIn("floor 4000 MB", why)

    def test_a_builder_start_refuses_at_once_on_a_short_host_and_never_sleeps(self):  # intent+speed: only lane new waits
        from sampo import lanes
        with open(lanes.__file__, encoding="utf-8") as f:
            src = f.read()
        brief = src[src.index("def builder_brief("):]
        brief = brief[:brief.index("\ndef ", 1)]
        self.assertIn("start_strain(bar, working, memory=True)", brief)
        self.assertNotIn("_wait_for_memory(", brief)
        self.assertIn("_wait_for_memory(lambda: start_strain(c.LOAD_BAR, slots[0], memory=True))", src)  # lane new waits

    def test_foreman_host_mem_mb_never_turns_the_memory_gate_off(self):  # adversary: mem_mb=99999 read as plenty
        env = {"FOREMAN_HOST": "load=0.1,cpus=8,mem_mb=99999", "SAMPO_MEM_FLOOR_MB": "6144"}
        with mock.patch.dict(os.environ, env), self.host_memory(2000):
            self.assertIn("short of memory", c.host_strain(nice_free=True, sample=False, memory=True))
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=0.1,cpus=8", "SAMPO_MEM_FLOOR_MB": "1",
                                          "SAMPO_MEM_PSI_BAR": "10"}), \
                self.host_memory(2000, stall=50.0):
            self.assertIsNotNone(c.host_strain(nice_free=True, sample=False, memory=True), "a pressure stall still refuses")

    def test_a_malformed_foreman_host_never_turns_the_memory_gate_off(self):  # adversary: cpus=x raised out before the memory check
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=0.1,cpus=x", "SAMPO_MEM_FLOOR_MB": "6144"}), \
                self.host_memory(2000):
            self.assertIn("short of memory", c.host_strain(nice_free=True, sample=False, memory=True))

    def test_a_loaded_and_short_host_reports_the_memory_its_start_waits_for(self):  # edge: load read first skipped the wait
        env = {"FOREMAN_HOST": "load=30,cpus=4", "SAMPO_MEM_FLOOR_MB": "6144"}
        with mock.patch.dict(os.environ, env), self.host_memory(2000):
            why = c.host_strain(nice_free=True, sample=False, memory=True)
        self.assertIn("short of memory", why)
        self.assertNotIn("loaded", why)
        with mock.patch.dict(os.environ, env), self.host_memory(20000):  # memory clear: the load reason stands
            self.assertIn("loaded", c.host_strain(nice_free=True, sample=False, memory=True))

    def test_a_lane_start_waits_for_memory_and_refuses_other_strain_at_once(self):  # T-9085: lane new waited for nothing
        from sampo import lanes
        short = "the host is short of memory (100 MB available, floor 6144 MB)"
        seq = [short, short, None]
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertIsNone(lanes._wait_for_memory(lambda: seq.pop(0), wait=30, poll=0.01))
            bounded = lanes._wait_for_memory(lambda: short, wait=0.05, poll=0.01)
        self.assertTrue(bounded.startswith(short), bounded)  # the bound is said: a retry starts once memory frees
        self.assertIn("still short after", bounded)
        loaded = "the host is loaded (9.0 with 4 CPUs)"
        self.assertEqual(lanes._wait_for_memory(lambda: loaded, wait=30, poll=0.01), loaded)

    def test_the_lane_new_wait_line_says_at_once_how_long_it_may_last(self):  # review r5 edge: a 600 s wait said nothing of its bound
        from sampo import lanes
        short = "the host is short of memory (100 MB available, floor 6144 MB)"
        seq = [short, None]
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertIsNone(lanes._wait_for_memory(lambda: seq.pop(0), wait=30, poll=0.01))
        self.assertIn("sampo lane new: waiting for memory", err.getvalue())
        self.assertIn("at most 30 s", err.getvalue())

    def test_a_nan_or_inf_memory_setting_keeps_the_default_gate_on(self):  # nan read as 0 switched the gate off
        for bad in ("nan", "inf", "-inf"):
            env = {"FOREMAN_HOST": "load=0.1,cpus=8,mem_mb=2000", "SAMPO_MEM_FLOOR_MB": bad, "SAMPO_MEM_PSI_BAR": bad}
            with mock.patch.dict(os.environ, env), self.host_memory(2000):
                self.assertEqual(c._env_number("SAMPO_MEM_FLOOR_MB", c.MEM_FLOOR_MB), float(c.MEM_FLOOR_MB), bad)
                self.assertIn("short of memory", c.host_strain(nice_free=True, sample=False, memory=True), bad)
                self.assertEqual(self.run.mem_floor(), self.run.mem_floor_default(), bad)
                self.assertEqual(self.run.mem_bar(), self.run.MEM_PSI_BAR, bad)

    def test_memory_defaults_match_core_so_run_py_and_the_starts_agree(self):  # run.py runs alone: its copy is pinned here
        self.assertEqual(self.run.MEM_FLOOR_MB, c.MEM_FLOOR_MB)
        self.assertEqual(self.run.MEM_PSI_BAR, c.MEM_PSI_BAR)


class SmallRunWait(unittest.TestCase):  # T-3913: worker and CPU admission share the small run's slot wait
    def setUp(self):
        import run
        self.run = run
        self.now = 0.0
        self.clock = mock.Mock(wraps=time)
        self.clock.monotonic.side_effect = self.clock.time.side_effect = lambda: self.now
        self.clock.sleep.side_effect = self.advance
        self.gate, self.pool = mock.Mock(), mock.Mock(first=False)
        self.pool.take.return_value = self.pool.browser_reason.return_value = None
        self.gate.acquire.side_effect = self.acquire
        self.free = 100
        self.local = mock.Mock(return_value=("T", 0, "green", 1, 0.0))
        self.slot = mock.Mock(return_value=contextlib.nullcontext())
        for name, value in (("WORKER_POOL", [self.pool]), ("WORKER_GATE", [self.gate]), ("time", self.clock),
                            ("SMALL_WAIT", 0.2), ("_run_one", self.local), ("cpu_slot", self.slot),
                            ("WAITED", {}), ("WAIT_SPANS", []), ("REMOTE_RAN", set())):
            p = mock.patch.object(run, name, value)
            p.start()
            self.addCleanup(p.stop)

    def advance(self, delay):
        self.now += delay

    def acquire(self, timeout):
        self.advance(min(timeout, max(0, self.free - self.now)))
        return self.now >= self.free

    def test_a_small_run_stops_waiting_for_a_worker_or_gate_slot_at_small_wait(self):
        got = self.run.run_one("T", [], deadline=30, small=True)
        self.assertAlmostEqual(self.now, 0.2)
        self.local.assert_not_called()
        self.slot.assert_not_called()
        self.gate.release.assert_not_called()
        self.assertNotEqual(got[1], 0)
        self.assertIn("admission", got[2])
        self.assertEqual(self.run.split_failures([got]), ([], [got]))
        self.assertEqual(self.run.timed_results([got], {"T"}, {}), {})

    def test_a_small_run_with_time_left_waits_longer_than_small_wait_for_a_place(self):  # T-15752: 5 of 18 tests never started
        self.free = 3  # past SMALL_WAIT (0.2 here), within its share of 1,170 s: 0.2 * 1170 / 60 = 3.9
        self.assertEqual(self.run.run_one("T", [], deadline=1170, small=True), self.local.return_value)
        self.assertAlmostEqual(self.now, 3)
        self.gate.release.assert_called_once()
        for deadline in (60, None):  # a minute's run, and one with no deadline to take a share of
            with self.subTest(deadline=deadline):
                self.now = 0.0
                self.assertIn("admission", self.run.run_one("T", [], deadline=deadline, small=True)[2])
                self.assertAlmostEqual(self.now, 0.2)

    def test_a_small_run_with_time_left_still_ends_its_wait(self):  # T-15752: a share of the run, never all of it
        self.assertIn("admission", self.run.run_one("T", [], deadline=1170, small=True)[2])
        self.assertAlmostEqual(self.now, 3.9)

    def test_local_lead_keeps_the_cpu_and_worker_gate_without_starting_a_remote_request(self):
        self.free = 0
        self.assertEqual(self.run.run_one("T", [], deadline=30, local_lead=True), self.local.return_value)
        self.pool.take.assert_not_called()
        self.gate.acquire.assert_called_once()
        self.slot.assert_called_once()
        self.gate.release.assert_called_once()

    def test_workers_first_does_not_take_a_free_local_slot_when_wait_expires(self):
        self.pool.first = True
        self.pool.serves.return_value = True
        self.free = 0
        got = self.run.run_one("T", [], deadline=30, small=True)
        self.assertAlmostEqual(self.now, 0.2)
        self.gate.acquire.assert_not_called()
        self.local.assert_not_called()
        self.assertIn("admission", got[2])

    def test_a_small_runs_slot_wait_gets_only_what_the_pool_left_of_small_wait(self):
        self.free = 0.125
        got = self.run.run_one("T", [], deadline=30, small=True)
        self.assertEqual(got[2], "green")
        self.assertAlmostEqual(self.slot.call_args.kwargs.get("slot_cap", 0.2), 0.075)
        self.assertEqual(self.slot.call_args.args[0], 29.875)  # memory still has all remaining time
        self.gate.release.assert_called_once()

    def test_a_big_run_still_waits_for_a_worker_or_gate_slot(self):
        self.free = 2
        got = self.run.run_one("T", [], deadline=30)
        self.assertEqual(got[2], "green")
        self.assertEqual(self.now, 2)
        self.assertIsNone(self.slot.call_args.kwargs.get("slot_cap"))
        self.assertEqual(self.slot.call_args.args[0], 28)

    def test_a_big_run_with_under_a_second_left_never_requeues(self):
        got = self.run.run_one("T", [], deadline=1)
        self.assertEqual(got[2], self.run.NOT_STARTED)
        self.gate.acquire.assert_called_once()
        self.local.assert_not_called()

    def worker_box(self):
        from sampo import workers
        pool = self.pool
        pool.first, pool.until, pool.closed = True, 30, False
        pool.lock = threading.Lock()
        pool.execute.side_effect = lambda *a, **kw: workers.Pool.execute(pool, *a, **kw)
        box = mock.Mock(busy=1, classes=0, seconds=0.0)
        box.tp.run_pyargs.return_value = workers.Result(workers.NO_SLOT, "", 0.0, False)
        pool.take.return_value = workers.Lease(pool, box)
        for module, key, value in ((workers, "time", self.clock), (self.run, "_pod_yields", lambda: False)):
            p = mock.patch.object(module, key, value)
            p.start()
            self.addCleanup(p.stop)
        return box

    def test_a_busy_browser_yields_its_local_place_then_reacquires_with_the_remaining_budget(self):
        if not self.run.fcntl:
            self.skipTest("shared browser slots need flock")
        self.free = 0
        job = "test_factory_ui.Page"
        calls = []

        def take(*args, **kwargs):
            calls.append(self.gate.release.call_count)
            if len(calls) == 3:
                return "browser0", 405

        with mock.patch.object(self.run, "_slot_folder", return_value="fixture"), \
                mock.patch.object(self.run, "_take", side_effect=take), mock.patch.object(os, "close") as close:
            got = self.run.run_one(job, [], deadline=30, small=True)
            close.assert_called_once_with(405)
        self.assertEqual(calls, [0, 1, 1])
        self.assertEqual(got, self.local.return_value)
        self.assertEqual(self.gate.acquire.call_count, 2)
        self.assertAlmostEqual(self.gate.acquire.call_args.kwargs["timeout"], 0.2 - self.now)
        self.assertEqual(self.gate.release.call_count, 2)

    def test_a_browser_cannot_run_when_another_job_keeps_the_yielded_place(self):
        if not self.run.fcntl:
            self.skipTest("shared browser slots need flock")
        self.free = 0
        self.gate.release.side_effect = lambda: setattr(self, "free", 9)
        with mock.patch.object(self.run, "_slot_folder", return_value="fixture"), \
                mock.patch.object(self.run, "_take", side_effect=[None, ("browser0", 405)]), \
                mock.patch.object(os, "close") as close:
            got = self.run.run_one("test_factory_ui.Page", [], deadline=30, small=True)
            close.assert_called_once_with(405)
        self.assertEqual(got[2], self.run.ADMISSION_STOP)
        self.assertAlmostEqual(self.now, 0.2)
        self.gate.release.assert_called_once()
        self.local.assert_not_called()

    def test_a_local_browser_wait_only_has_the_short_queue_budget_left_after_worker_selection(self):
        if not self.run.fcntl:
            self.skipTest("shared browser slots need flock")
        self.free = 0.125
        with mock.patch.object(self.run, "_slot_folder", return_value="fixture"), \
                mock.patch.object(self.run, "_take", return_value=None) as take:
            got = self.run.run_one("test_factory_ui.Page", [], deadline=30, small=True)
        self.assertTrue(take.called)
        self.assertAlmostEqual(self.now, 0.2)
        self.assertEqual(got[2], self.run.ADMISSION_STOP)
        self.slot.assert_not_called()
        self.local.assert_not_called()
        self.gate.release.assert_called_once()

    def test_an_actual_worker_red_leaves_time_for_local_confirmation(self):
        from sampo import workers
        box = self.worker_box()

        def red(*args):
            self.advance(5)
            return workers.Result(1, "red", 5.0, False)

        box.tp.run_pyargs.side_effect = red
        self.free = 5.125
        self.pool.remote_red.return_value = False
        with contextlib.redirect_stderr(io.StringIO()):
            got = self.run.run_one("T", [], deadline=30, small=True)
        self.assertEqual(got[2], "green")
        self.assertAlmostEqual(self.slot.call_args.kwargs["slot_cap"], 0.075)
        self.assertEqual(self.slot.call_args.args[0], 24.875)
        self.pool.remote_red.assert_called_once()

    def test_a_full_worker_box_cannot_retry_past_small_wait_or_restart_locally(self):
        box = self.worker_box()
        joins = mock.Mock()
        with contextlib.redirect_stderr(io.StringIO()):
            got = self.run.run_one("T", [], deadline=30, small=True, joins=joins)
        self.assertAlmostEqual(self.now, 0.2)
        box.tp.run_pyargs.assert_called_once()
        self.assertEqual(box.tp.run_pyargs.call_args.args[-1], 30)  # the class's timeout is not the short queue wait
        self.assertEqual(box.busy, 0)
        joins.done.assert_called_once_with(got)
        self.gate.acquire.assert_not_called()
        self.local.assert_not_called()
        self.assertIn("admission", got[2])
