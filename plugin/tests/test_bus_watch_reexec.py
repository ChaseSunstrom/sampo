"""T-5199 (child c3 of T-4311): the mail monitor (fm bus watch) takes new Sampo code without a restart. It stops at a
poll boundary once the committed plugin code moves, re-execs itself with its mail cursor, and the new watch prints each
later line once and no earlier one."""
import contextlib
import io
import os
import subprocess
import sys
import threading
import time
from unittest import mock

from helpers import busy_factor
from test_hooks import HookCase

from sampo import bus, reach

SID = "sess-r"


class WatchReexec(HookCase):
    def run_watch(self, ids, during=None, **kw):
        """bus.watch until it stops by itself (or 5 s); reach.code_id answers ids in turn, then the last one again.
        during(n) runs at the n-th code-id call. Returns (what watch returned, the printed lines)."""
        calls, got, buf, done = [], {}, io.StringIO(), threading.Event()

        def code_id(root, ref="HEAD"):
            calls.append(root)
            if during:
                during(len(calls))
            value = ids[min(len(calls), len(ids)) - 1]
            if isinstance(value, Exception):
                raise value
            return value

        def go():
            got["cursor"] = bus.watch(SID, interval=0.01, out=buf, stop=done.is_set, **kw)

        with mock.patch.object(reach, "code_id", code_id), mock.patch.object(bus, "CODE_CHECK_S", 0):
            t = threading.Thread(target=go)
            t.start()
            t.join(5)
            done.set()
            t.join(5)
        self.calls = calls
        return got.get("cursor"), buf.getvalue().splitlines()

    def test_it_stops_when_the_code_moves_and_the_next_watch_prints_only_later_lines(self):
        start = time.time()
        bus.send(SID, "before the watch", sender="sess-1")

        def during(n):
            if n == 2:  # read in this poll or not at all: the cursor decides which watch prints it
                bus.send(SID, "while the old code ran", sender="sess-1")

        cursor, first = self.run_watch(["aaa", "aaa", "aaa", "bbb"], during, since=start)
        self.assertIsInstance(cursor, float, "it asks for a re-exec by returning its cursor")
        bus.send(SID, "between the two watches", sender="sess-1")
        _, second = self.run_watch(["bbb", "ccc"], since=cursor)
        text = "\n".join(first + second)
        for line in ("before the watch", "while the old code ran", "between the two watches"):
            self.assertEqual(text.count(line), 1, (line, first, second))
        self.assertEqual(len(second), 1, second)
        self.assertIn("between the two watches", second[0])

    def test_the_same_code_never_stops_it(self):
        done = threading.Event()
        with mock.patch.object(reach, "code_id", return_value="aaa"), mock.patch.object(bus, "CODE_CHECK_S", 0):
            got = {}
            t = threading.Thread(target=lambda: got.update(r=bus.watch(SID, interval=0.01, out=io.StringIO(),
                                                                       stop=done.is_set)))
            t.start()
            time.sleep(0.2)
            self.assertTrue(t.is_alive())
            done.set()
            t.join(5)
        self.assertEqual(got, {"r": None})

    def test_an_unreadable_code_id_is_not_new_code(self):
        cursor, _ = self.run_watch(["aaa", ValueError("git busy"), "aaa", "bbb"])
        self.assertIsNotNone(cursor)
        self.assertEqual(len(self.calls), 4, "neither the failed read nor the same id stopped it")
        cursor, _ = self.run_watch([ValueError("not up yet"), "aaa", "bbb"])
        self.assertEqual((cursor is not None, len(self.calls)), (True, 3), "the first id read is the baseline")

    def test_the_code_is_read_at_most_every_check_interval(self):
        done = threading.Event()
        with mock.patch.object(reach, "code_id", return_value="aaa") as code_id:
            t = threading.Thread(target=bus.watch, kwargs={"sid": SID, "interval": 0.01, "out": io.StringIO(),
                                                           "stop": done.is_set})
            t.start()
            time.sleep(0.2)
            done.set()
            t.join(5)
        self.assertEqual(bus.CODE_CHECK_S, 30)
        self.assertEqual(code_id.call_count, 1, "the baseline only")

    def test_the_heartbeat_stays_over_a_re_exec(self):
        self.run_watch(["aaa", "bbb"])
        self.assertTrue(bus.watched(SID), "a wake in the restart gap types nothing into the pane")

    def cli(self, env, watches, execv=None, loads=True):
        """cmd_bus watch with watch() answering `watches` in turn; returns (watch's keyword calls, execv calls)."""
        seen, execs = [], []

        def watch(sid=None, **kw):
            seen.append(dict(kw, sid=sid))
            return watches[len(seen) - 1]

        def fake_execv(exe, argv):
            execs.append((exe, list(argv), os.environ.get(bus.CURSOR_ENV)))
            if execv:
                raise execv

        with mock.patch.dict(os.environ, env), mock.patch.object(bus, "watch", watch), \
                mock.patch.object(os, "execv", fake_execv), mock.patch.object(sys, "argv", ["/p/bin/fm", "bus", "watch"]), \
                mock.patch.object(bus, "_loads", lambda: loads), \
                mock.patch("signal.signal"), contextlib.redirect_stdout(io.StringIO()):
            for k in ("FOREMAN_NO_BACKGROUND", bus.CURSOR_ENV):
                if k not in env:
                    os.environ.pop(k, None)
            bus.cmd_bus(mock.Mock(action="watch", words=[]))
            self.left = os.environ.get(bus.CURSOR_ENV)
        return seen, execs

    def test_the_command_execs_the_same_argv_with_the_cursor(self):
        seen, execs = self.cli({}, [1234.5678901, None])
        self.assertEqual(execs, [(sys.executable, [sys.executable, "/p/bin/fm", "bus", "watch"], "1234.5678901")])
        self.assertEqual((seen[0]["since"], seen[0]["reload"]), (None, True))

    def test_the_command_starts_from_the_cursor_the_exec_set_and_takes_it_out_of_the_environment(self):
        seen, execs = self.cli({bus.CURSOR_ENV: "1234.5678901"}, [None])
        self.assertEqual((seen[0]["since"], execs, self.left), (1234.5678901, [], None))
        for bad in ("", "nan", "inf", "soon"):
            self.assertIsNone(self.cli({bus.CURSOR_ENV: bad}, [None])[0][0]["since"], bad)

    def test_no_re_exec_without_background_work(self):
        seen, execs = self.cli({"FOREMAN_NO_BACKGROUND": "1"}, [None])
        self.assertEqual((seen[0]["reload"], execs), (False, []))
        done = threading.Event()
        with mock.patch.object(reach, "code_id") as code_id, mock.patch.object(bus, "CODE_CHECK_S", 0):
            t = threading.Thread(target=bus.watch, kwargs={"sid": SID, "interval": 0.01, "out": io.StringIO(),
                                                           "stop": done.is_set, "reload": False})
            t.start()
            time.sleep(0.1)
            done.set()
            t.join(5)
        self.assertEqual(code_id.call_count, 0)

    def test_a_refused_exec_keeps_watching_the_old_code_from_the_cursor(self):
        seen, execs = self.cli({}, [99.5, None], execv=OSError("no"))
        self.assertEqual(len(execs), 1)
        self.assertEqual((seen[1]["since"], seen[1]["reload"], self.left), (99.5, False, None))

    def test_new_code_that_does_not_import_is_not_execd_and_the_next_change_is_looked_for(self):
        seen, execs = self.cli({}, [99.5, None], loads=False)
        self.assertEqual(execs, [], "the exec would end the monitor")
        self.assertEqual((seen[1]["since"], seen[1]["reload"], self.left), (99.5, True, None))

    def test_the_import_check_reads_the_working_tree(self):
        self.assertTrue(bus._loads())
        pkg = os.path.join(self.tmp, "broken", "lib", "sampo")
        os.makedirs(pkg)
        for name, text in (("__init__.py", ""), ("bus.py", ""), ("cli.py", "def (:\n")):
            with open(os.path.join(pkg, name), "w") as f:
                f.write(text)
        with mock.patch.object(bus.c, "PLUGIN_ROOT", os.path.dirname(os.path.dirname(pkg))):
            self.assertFalse(bus._loads())

    def test_the_code_id_is_read_from_the_running_plugins_repo(self):
        with mock.patch.object(reach, "code_id", return_value="abc") as code_id:
            self.assertEqual(bus._code_id(), "abc")
        code_id.assert_called_once_with(os.path.dirname(bus.c.PLUGIN_ROOT))

    def test_a_message_sent_while_another_held_the_lock_is_not_older_than_it(self):
        # the watcher's cursor is the newest time it read: a line written later with an earlier time was never printed
        real, first = bus.c.lock, []

        @contextlib.contextmanager
        def lock(path, *a, **kw):
            if not first:
                first.append(None)
                first[0] = bus.send(SID, "got the lock first", sender="sess-2")
                time.sleep(0.01)
            with real(path, *a, **kw):
                yield

        with mock.patch.object(bus.c, "lock", lock):
            second = bus.send(SID, "waited for it", sender="sess-1")
        self.assertGreater(second["t"], first[0]["t"])

    def test_a_real_exec_runs_the_same_script_again_with_the_cursor_in_its_place(self):
        # no os.execv stub: a child interpreter really re-execs; the second run must start from the handed-over cursor
        lib = os.path.dirname(os.path.dirname(os.path.abspath(bus.__file__)))
        script = os.path.join(self.tmp, "watcher.py")
        with open(script, "w") as f:
            f.write(
                "import os, sys\n"
                f"sys.path.insert(0, {lib!r})\n"
                "from sampo import bus\n"
                "bus._loads = lambda: True\n"
                "calls = []\n"
                "def watch(sid=None, since=None, reload=True, **kw):\n"
                "    calls.append(since)\n"
                "    print('watch since=%r env=%r' % (since, os.environ.get(bus.CURSOR_ENV)), flush=True)\n"
                "    return 42.5 if since is None else None\n"  # T-11807: calls starts empty in each exec'd run
                "bus.watch = watch\n"
                "bus.watch_reexec('sess-x')\n"
                "print('done', flush=True)\n")
        env = dict(os.environ)
        env.pop("FOREMAN_NO_BACKGROUND", None)
        env.pop(bus.CURSOR_ENV, None)
        # T-11715: two real interpreter starts (each imports sampo) under this machine's load: the hang guard scales with it
        out = subprocess.run([sys.executable, script], capture_output=True, text=True, timeout=60 * busy_factor(), env=env)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.splitlines(), ["watch since=None env=None",
                                                   "watch since=42.5 env=None",
                                                   "done"])
