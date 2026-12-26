"""T-8403: hand a plain --task request to the one queue writer. All work stays in a disposable repo."""
import contextlib
import fcntl
import io
import json
import os
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase
from sampo import cli, core as c, recover, serve


class TaskWhileQueue(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.first = self.task("First")
        self.urgent = self.task("Requested")
        self.holder = open(os.path.join(self.p.dir, "run.lock"), "a+")
        self.addCleanup(self.holder.close)
        fcntl.flock(self.holder, fcntl.LOCK_EX | fcntl.LOCK_NB)
        serve._publish_run(self.p, 10, 0, 0)

    def test_a_session_view_of_a_runner_never_follows_a_link_or_waits_on_a_pipe(self):
        path = os.path.join(self.p.dir, serve.RUN_STATE)
        os.rename(path, path + ".saved")
        os.symlink(path + ".saved", path)
        self.assertIsNone(serve._run_state(self.p))
        os.unlink(path)
        os.mkfifo(path)
        self.assertIsNone(serve._run_state(self.p))

    def test_reused_runner_pid_cannot_receive_a_cap_change(self):
        original = serve._run_state(self.p)
        self.assertEqual(original["pid"], os.getpid())
        with mock.patch.object(c, "proc_ticks", return_value=original["queue_start"] + 1):
            self.assertIsNone(serve._run_state(self.p))
        serve._publish_run(self.p, 10, 0, 1, args=SimpleNamespace(task=self.urgent))
        task = serve._run_state(self.p)
        self.assertNotIn("queue_start", task)
        with mock.patch.object(c, "proc_ticks", return_value=original["queue_start"] + 1):
            self.assertIsNone(serve._run_state(self.p))

    def task(self, title):
        return json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--scope", title + ".py",
                                  "--ac", "works :: true", "--step", "fix it", "--json").stdout)["id"]

    def ask(self, **flags):
        args = SimpleNamespace(**dict(dict(task=self.urgent, sandbox=False, no_sandbox=False, wait=6, parallel=None,
                                            max=None, timeout=60, stall=20, skip=[]), **flags))
        out = io.StringIO()
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(serve, "_inhibit"), \
                mock.patch.object(serve, "_sandbox_wanted", return_value=False), \
                mock.patch.object(serve, "_models", side_effect=AssertionError("a second runner started")), \
                contextlib.redirect_stdout(out):
            serve._cmd_run(args)
        return out.getvalue()

    def pick(self, *skip):
        return serve._next_runnable(self.p, set(skip), set())

    def test_request_takes_the_next_free_queue_slot_without_a_second_writer(self):
        self.assertEqual(self.pick().id, self.first)
        line = self.ask()
        self.assertIn(self.urgent, line)
        self.assertIn("queued", line)
        self.assertIn("not started", line)
        head = self.pick()
        self.assertEqual(head.id, self.urgent)
        self.assertEqual([b.id for b in serve._batch(self.p, head, set(), 1, running=[])], [self.urgent])
        self.assertEqual(self.pick(self.urgent).id, self.first)
        self.assertTrue(serve._run_active(self.p))

    def test_other_process_requests_a_slot_and_cannot_start_a_second_writer(self):
        self.holder.write("holder")
        self.holder.flush()
        result = self.fm("run", "--task", self.urgent, env={"FOREMAN_INHIBITED": "1"})
        self.assertIn("queued for the next eligible slot", result.stdout)
        self.assertEqual(self.pick().id, self.urgent)
        self.holder.seek(0)
        self.assertEqual(self.holder.read(), "holder")

    def test_duplicate_request_and_second_queue_are_refused_without_overwriting_the_request(self):
        self.ask()
        with self.assertRaises(cli.UsageError):
            self.ask()
        with self.assertRaises(cli.UsageError):
            self.ask(task=None)
        self.assertEqual(self.pick().id, self.urgent)

    def test_a_task_never_raises_the_queue_cap_or_silently_drops_run_options(self):
        for flags in ({"max": 100}, {"max": 1, "wait": 0}, {"parallel": 3}, {"max_usd": 1}, {"no_sandbox": True}):
            with self.subTest(flags=flags), self.assertRaises(cli.UsageError):
                self.ask(**flags)
        self.assertEqual(serve._run_cap(self.p, 10), 10)
        self.assertEqual(self.pick().id, self.first)

    def test_measured_or_exhausted_runs_and_excluded_tasks_do_not_accept_requests(self):
        serve._set_measured(self.p, True)
        with self.assertRaises(cli.UsageError):
            self.ask()
        serve._set_measured(self.p, False)
        serve._publish_run(self.p, 5, 3, 2)
        with self.assertRaises(cli.UsageError):
            self.ask()
        for args in (SimpleNamespace(task=self.first), SimpleNamespace(skip=[self.urgent])):
            serve._publish_run(self.p, 5, 0, 0, args=args)
            with self.assertRaises(cli.UsageError):
                self.ask()

    def test_stale_pid_and_blocked_or_currently_assigned_work_never_jump_the_queue(self):
        with mock.patch.object(c, "proc_ticks", return_value=0), self.assertRaises(cli.UsageError):
            self.ask()
        b = c.find_brief(self.p, self.urgent)
        b.meta["lane"] = self.tmp
        c.save_brief(self.p, b)
        with self.assertRaises(cli.UsageError):
            self.ask()
        b.meta.pop("lane")
        b.meta["depends_on"] = [self.first]
        c.save_brief(self.p, b)
        with self.assertRaises(cli.UsageError):
            self.ask()
        self.assertEqual(self.pick().id, self.first)

    def test_reused_pid_or_later_dependency_cannot_promote_the_request(self):
        self.ask()
        with mock.patch.object(c, "proc_ticks", return_value=1):
            self.assertEqual(self.pick().id, self.first)
        b = c.find_brief(self.p, self.urgent)
        b.meta["depends_on"] = [self.first]
        c.save_brief(self.p, b)
        self.assertEqual(self.pick().id, self.first)

    def test_failed_spawn_and_unrelated_launch_keep_priority(self):
        self.ask()
        with mock.patch.object(serve.subprocess, "Popen", side_effect=OSError), self.assertRaises(OSError):
            serve._launch_session(self.p, self.urgent, ["true"])
        with mock.patch.object(serve.subprocess, "Popen") as spawn:
            self.assertIs(serve._launch_session(self.p, self.first, ["true"]), spawn.return_value)
        self.assertEqual(self.pick().id, self.urgent)

    def test_metadata_write_error_does_not_lose_the_running_worker(self):
        self.ask()
        err = io.StringIO()
        with mock.patch.object(serve.subprocess, "Popen") as spawn, mock.patch.object(c, "write_meta", side_effect=OSError), \
                contextlib.redirect_stderr(err):
            self.assertIs(serve._launch_session(self.p, self.urgent, ["true"]), spawn.return_value)
        self.assertIn("could not clear", err.getvalue())

    def test_launch_does_not_clear_a_replacement_even_for_the_same_task(self):
        self.ask()
        replacement = dict(c.read_meta(self.p)["run_next"], id="new")

        def replace(cmd):
            meta = c.read_meta(self.p)
            meta["run_next"] = replacement
            c.write_meta(self.p, meta)
            return 42

        with mock.patch.object(serve.subprocess, "Popen", side_effect=replace):
            self.assertEqual(serve._launch_session(self.p, self.urgent, ["true"]), 42)
        self.assertEqual(c.read_meta(self.p)["run_next"], replacement)

    def test_serial_launch_consumes_priority_even_when_the_task_returns_to_planned(self):
        self.ask()
        self.assertEqual(self.pick().id, self.urgent)
        self.holder.close()
        args = SimpleNamespace(all_projects=False, task=None, sandbox=False, no_sandbox=False, project=self.p.slug,
                               runner=None, wait=1.0, stall_usd=None, max_usd=None, parallel=1, max=1, timeout=1,
                               stall=20, models=None, fit=False, once=False, serve=False)
        err = io.StringIO()
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(serve, "_inhibit"), \
                mock.patch.object(serve, "_session_cmd", return_value=["/bin/true"]) as cmd, \
                mock.patch.object(c, "code_changed", return_value=False), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            serve._cmd_run(args)
        self.assertIn("no progress", err.getvalue())
        self.assertEqual(cmd.call_args.args[1].id, self.urgent)
        b = c.find_brief(self.p, self.urgent)
        b.meta["status"] = "planned"
        c.save_brief(self.p, b)
        self.assertEqual(self.pick().id, self.first)
        self.assertNotIn("run_next", c.read_meta(self.p))


class RecoverArgvDry(unittest.TestCase):
    def test_restarted_jobs_keep_dry_and_drop_only_the_background_switch(self):
        for kind, argv in (("land", ["lane", "land", "T-6413"]), ("ship", ["ship"])):
            with self.subTest(kind=kind):
                self.assertEqual(recover._job_argv({"kind": kind, "argv": argv + ["--dry", "--bg"]}), argv + ["--dry"])
