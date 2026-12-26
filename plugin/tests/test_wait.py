"""T-13825: the standalone wait verb. The task wait default remains 100 s."""
import json
import os
import subprocess
import sys
import unittest

from helpers import ForemanTestCase

from sampo import cli

SLEEPER = [sys.executable, "-c", "import time; time.sleep(60)"]


class WaitVerb(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def sleeper(self):
        proc = subprocess.Popen(SLEEPER)
        self.addCleanup(lambda: (proc.kill(), proc.wait()))
        return proc

    def test_wait_verb_timeout_names_the_command_that_continues_its_own_condition(self):  # T-5659: each condition its own command
        proc = self.sleeper()
        job = json.loads(self.fm("jobs", "add", "slow import", "--why", "feeds the board", "--pid", str(proc.pid),
                                 "--json").stdout)["id"]
        self.assertIn(f"`sampo jobs wait {job}` again", self.fm("wait", job, "--timeout", "1", check=False).stdout)
        self.assertIn(f"`sampo wait --pid {proc.pid}` again", self.fm("wait", "--pid", str(proc.pid), "--timeout", "1",
                                                                       check=False).stdout)
        path = os.path.join(self.tmp, "build.log")
        self.assertIn(f"`sampo wait --file {path}` again", self.fm("wait", "--file", path, "--timeout", "1", check=False).stdout)
        self.assertIn("--grep", self.fm("wait", "--file", path, "--grep", "^DONE", "--timeout", "1", check=False).stdout)

    def test_wait_verb(self):
        # a job the user registered with its pid: it changes when that process ends
        proc = self.sleeper()
        job = json.loads(self.fm("jobs", "add", "slow import", "--why", "feeds the board", "--pid", str(proc.pid),
                                 "--json").stdout)["id"]
        busy = self.fm("wait", job, "--timeout", "1", "--json", check=False)
        self.assertEqual(busy.returncode, 124, busy.stdout)
        self.assertFalse(json.loads(busy.stdout)["changed"])
        proc.kill()
        proc.wait()
        done = self.fm("wait", job, "--timeout", "5", "--json", check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(json.loads(done.stdout)["changed"])
        # a job that already ended returns at once
        self.assertEqual(self.fm("wait", job, "--timeout", "1", check=False).returncode, 0)
        # an unknown job is a usage error, not a wait
        bad = self.fm("wait", "zzzzzz", check=False)
        self.assertEqual(bad.returncode, 1, bad.stdout)
        self.assertIn("no manual job", bad.stderr)
        # a pid: changes when the process is gone
        proc = self.sleeper()
        self.assertEqual(self.fm("wait", "--pid", str(proc.pid), "--timeout", "1", check=False).returncode, 124)
        proc.kill()
        proc.wait()
        self.assertEqual(self.fm("wait", "--pid", str(proc.pid), "--timeout", "5", check=False).returncode, 0)
        # a file: changes when it exists, or (with --grep) when a line matches
        path = os.path.join(self.tmp, "build.log")
        self.assertEqual(self.fm("wait", "--file", path, "--timeout", "1", check=False).returncode, 124)
        with open(path, "w", encoding="utf-8") as f:
            f.write("compiling\n")
        self.assertEqual(self.fm("wait", "--file", path, "--grep", "^DONE", "--timeout", "1", check=False).returncode, 124)
        self.assertEqual(self.fm("wait", "--file", path, "--timeout", "5", check=False).returncode, 0)
        with open(path, "a", encoding="utf-8") as f:
            f.write("DONE 0\n")
        done = self.fm("wait", "--file", path, "--grep", "^DONE", "--timeout", "5", "--json")
        self.assertTrue(json.loads(done.stdout)["changed"])
        self.assertNotIn("DONE 0", done.stdout)

    def test_wait_verb_does_not_treat_a_broken_record_as_finished(self):
        from sampo import jobsreg
        from unittest import mock
        with mock.patch.object(jobsreg, "_read", return_value=None), \
                mock.patch.object(jobsreg, "_find", return_value=("file", {"id": "test"})), \
                mock.patch.object(cli, "resolve"):
            with self.assertRaises(cli.UsageError):
                jobsreg.cmd_wait(cli.build_parser().parse_args(["wait", "test", "--timeout", "0"]))

    def test_wait_verb_reads_only_the_tail_and_keeps_the_first_full_line(self):
        import re
        from sampo import jobsreg
        from unittest import mock
        path = os.path.join(self.tmp, "work.log")
        with mock.patch.object(jobsreg, "_WAIT_READ", 4):
            for start, want in (("old\n", True), ("old ", False)):
                with open(path, "w", encoding="utf-8") as f:
                    f.write(start + "yes\n")
                self.assertEqual(jobsreg._changed_file(path, re.compile("^yes"), self.tmp)[0], want)
                self.assertFalse(jobsreg._changed_file(path, re.compile("old"), self.tmp)[0])

    def test_wait_verb_restores_the_alarm_after_a_slow_match(self):
        import signal
        from sampo import jobsreg
        from unittest import mock
        old = signal.getsignal(signal.SIGALRM)
        rx = mock.Mock()
        rx.search.side_effect = TimeoutError
        with self.assertRaisesRegex(cli.UsageError, "too long"):
            jobsreg._match_wait(["test"], rx)
        self.assertEqual(signal.getsignal(signal.SIGALRM), old)
        self.assertEqual(signal.getitimer(signal.ITIMER_REAL), (0, 0))

    def test_wait_verb_refuses_bad_input(self):
        for argv in (["wait"], ["wait", "zzzzzz", "--pid", "1"], ["wait", "--grep", "x"],
                     ["wait", "--pid", str(os.getpid()), "--timeout", "600"],
                     ["wait", "--file", os.path.join(self.tmp, "x"), "--grep", "("]):
            with self.subTest(argv=argv):
                r = self.fm(*argv, check=False)
                self.assertEqual(r.returncode, 1, r.stdout)

    def test_wait_verb_watches_only_a_regular_file(self):
        # a FIFO would block a read, a directory or a device never changes: each is a usage error, at once
        fifo = os.path.join(self.tmp, "pipe")
        os.mkfifo(fifo)
        link = os.path.join(self.tmp, "link")
        os.symlink(__file__, link)
        for path in (fifo, self.tmp, "/dev/null", link):
            for extra in ([], ["--grep", "x"]):
                with self.subTest(path=path, grep=bool(extra)):
                    r = self.fm("wait", "--file", path, *extra, "--timeout", "1", check=False)
                    self.assertEqual(r.returncode, 1, r.stdout)

    def test_wait_verb_never_reads_a_credential(self):
        # the adversary's case: a --grep on a key prints its line; a credential-named file is refused, as log_ok does
        key = os.path.join(self.tmp, ".env")
        with open(key, "w", encoding="utf-8") as f:
            f.write("TOKEN=abcdefghijklmnopqrstuvwxyz\n")
        r = self.fm("wait", "--file", key, "--grep", "TOKEN", "--timeout", "1", check=False)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertNotIn("TOKEN=", r.stdout + r.stderr)

    def test_wait_verb_grep_refuses_a_file_it_cannot_open_at_once(self):  # T-14541: no waiting to the timeout
        from sampo import jobsreg
        from unittest import mock
        path = os.path.join(self.tmp, "app.log")
        with open(path, "w", encoding="utf-8") as f:
            f.write("ready\n")
        with mock.patch.object(jobsreg.os, "open", side_effect=PermissionError("denied")), \
                self.assertRaisesRegex(cli.UsageError, "permission denied"):
            jobsreg._changed_file(path, jobsreg.re.compile("ready"), self.tmp)

    def test_wait_verb_pid_gone_at_the_first_look_says_it_was_not_running(self):  # T-14541: exit 0, said plainly
        proc = subprocess.Popen([sys.executable, "-c", "pass"])
        proc.wait()  # reaped: the pid is absent before the wait begins
        r = self.fm("wait", "--pid", str(proc.pid), "--timeout", "5", "--json", check=False)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("was not running when the wait began", json.loads(r.stdout)["what"])

    def test_wait_verb_file_exists_without_read_permission(self):
        if os.geteuid() == 0:
            self.skipTest("root reads a mode 000 file, so this shows nothing")
        # the edge case: existence needs no read; a file mode 000 that exists returns 0, not "unreadable" to the timeout
        path = os.path.join(self.tmp, "locked.log")
        with open(path, "w", encoding="utf-8") as f:
            f.write("x\n")
        os.chmod(path, 0)
        self.addCleanup(os.chmod, path, 0o600)
        self.assertEqual(self.fm("wait", "--file", path, "--timeout", "5", check=False).returncode, 0)


class WaitDefaults(unittest.TestCase):
    class Clock:
        elapsed = 0

        def monotonic(self):
            return self.elapsed

        def sleep(self, seconds):
            if seconds <= 0 or self.elapsed + seconds > 600:
                raise AssertionError("wait failed to make bounded progress")
            self.elapsed += seconds


    def test_task_wait_default_stays_100(self):
        # the default under a 120 s tool call
        import tempfile
        from unittest import mock
        from sampo import core as c
        args = cli.build_parser().parse_args(["task", "wait", "T-5593"])
        self.assertEqual(args.timeout, 100)
        clock, poll = self.Clock(), c.poll_until

        def timed(*a, **kw):
            return poll(*a, **kw, sleep=clock.sleep, clock=clock.monotonic)

        with tempfile.TemporaryDirectory() as root:
            p = c.Project("fixture", root, root)
            folder = cli._bg_dir(p, args.id)
            os.makedirs(folder)
            marker = os.path.join(folder, "1.json")
            with open(marker, "w") as f:
                json.dump({"start": 5, "pid": 123, "cmd": "check"}, f)
            with (mock.patch.object(cli, "need_brief"), mock.patch.object(cli, "_bg_start", return_value=5),
                  mock.patch.object(c, "poll_until", timed), mock.patch.object(cli, "out") as output,
                  mock.patch.object(cli, "_waiting_evidence", return_value=("100s", {}))):
                self.assertEqual(cli.task_wait(p, args), 124)
            self.assertEqual(clock.elapsed, 100)
            self.assertEqual(output.call_args.args[1]["pending"], 1)
            self.assertIn("still running", output.call_args.args[2])
            self.assertTrue(os.path.exists(marker))

    def test_wait_verb_grep_reads_a_file_again_only_when_it_changed(self):  # T-14541: it read up to 1 MiB every 0.5 s
        import tempfile
        from unittest import mock
        from sampo import core as c, jobsreg
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "run.log")
            with open(path, "w") as f:
                f.write("started\n")
            clock = self.Clock()
            tick = clock.sleep

            def sleep(seconds):
                tick(seconds)
                if clock.elapsed == 100:
                    with open(path, "a") as f:
                        f.write("all done\n")
            clock.sleep = sleep
            args = cli.build_parser().parse_args(["wait", "--file", path, "--grep", "done"])
            with (mock.patch.object(cli, "resolve", return_value=c.Project("fixture", root, root)),
                  mock.patch.object(jobsreg, "time", clock), mock.patch.object(cli, "out"),
                  mock.patch.object(jobsreg, "_match_wait", wraps=jobsreg._match_wait) as read):
                self.assertEqual(jobsreg.cmd_wait(args), 0)
            self.assertEqual((clock.elapsed, read.call_count), (100, 2))

    def test_wait_verb_default_is_570(self):
        from unittest import mock
        from sampo import jobsreg
        args = cli.build_parser().parse_args(["wait", "--pid", "1"])
        self.assertEqual(args.timeout, 570)
        clock = self.Clock()
        with (mock.patch.object(cli, "resolve"), mock.patch.object(jobsreg, "_alive", return_value=True),
              mock.patch.object(jobsreg, "time", clock), mock.patch.object(cli, "out") as output):
            self.assertEqual(jobsreg.cmd_wait(args), 124)
            self.assertEqual(clock.elapsed, 570)
            self.assertFalse(output.call_args.args[1]["changed"])
            self.assertIn("still waiting after 570 s", output.call_args.args[2])
            args.timeout = 571
            with self.assertRaises(cli.UsageError):
                jobsreg.cmd_wait(args)
            self.assertEqual(clock.elapsed, 570)
            args.timeout = 0.5
            self.assertEqual(jobsreg.cmd_wait(args), 124)
            self.assertEqual(clock.elapsed, 570.5)
            self.assertIn("still waiting after 0.5 s:", output.call_args.args[2])


class WaitRewrite(ForemanTestCase):  # T-13825: the PreToolUse guard gives a short wait the Bash tool's 10-minute timeout
    def bash(self, command, mode="bypassPermissions", background=False):
        ti = {"command": command}
        if background:
            ti["run_in_background"] = True
        p = self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": ti, "permission_mode": mode,
                                     "session_id": "t13825"})
        return json.loads(p.stdout or "{}").get("hookSpecificOutput") or {}

    def test_pre_tool_use_rewrites_short_waits(self):
        out = self.bash("timeout 300 tail --pid=1 -f /dev/null")
        upd = out.get("updatedInput") or {}
        self.assertIn("timeout 590 tail --pid=1", upd.get("command", ""), out)
        self.assertEqual(upd.get("timeout"), 600000, out)
        out = self.bash("sampo task wait T-5593")
        self.assertIn("sampo task wait --timeout 570 T-5593", (out.get("updatedInput") or {}).get("command", ""), out)
        out = self.bash("sampo wait --pid 1")
        self.assertEqual((out.get("updatedInput") or {}).get("timeout"), 600000, out)
        self.assertEqual(out.get("permissionDecision"), "allow", out)

    def test_no_rewrite_elsewhere(self):
        for mode, command, background in (
                ("acceptEdits", "timeout 300 tail --pid=1 -f /dev/null", False),  # outside bypass
                ("bypassPermissions", "timeout 300 tail --pid=1 -f /dev/null", True),  # a background run
                ("bypassPermissions", "timeout 600 tail --pid=1 -f /dev/null", False),  # already 590 s or more
                ("bypassPermissions", "git status --short", False)):  # not a wait
            with self.subTest(mode=mode, command=command, background=background):
                self.assertNotIn("updatedInput", self.bash(command, mode=mode, background=background))
        self.assertNotIn("updatedInput", self.bash("sampo task wait T-5593 --timeout 200", mode="acceptEdits"))

    def test_a_wait_phrase_in_quotes_or_a_heredoc_is_text_and_runs_unchanged(self):  # T-13825: the command that runs is the one written
        for command in ('git commit -m "document sampo task wait"', "cat > s.sh <<'EOF'\ntimeout 60 tail --pid 1\nEOF",
                        'grep -rn "sampo task wait" docs'):
            with self.subTest(command=command):
                upd = self.bash(command).get("updatedInput") or {}
                self.assertEqual(upd.get("command", command), command)
        upd = self.bash("sampo task wait T-5593").get("updatedInput") or {}
        self.assertIn("--timeout 570", upd.get("command", ""), "a wait that is a command word still gets its cap")
