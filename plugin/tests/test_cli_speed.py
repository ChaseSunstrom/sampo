"""T-3252: the tests' fm calls go through a fork server: one process imports Sampo once and each call is a fork of it,
which must behave exactly like a fresh `python3 fm ...` (argv, cwd, env, stdin, exit code, output) and cost far less."""
import ast
import json
import os
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from helpers import FM, ForemanTestCase

import forkcli

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "lib")


def base(**kw):
    """A small env a forked call can serve: PATH plus the locale and interpreter settings the server started with
    (without them forkcli runs the call fresh, and the comparison would prove nothing)."""
    # T-9215: the cover record reaches the fresh child too, so its reads are files, not the whole tree
    cover = {k: os.environ[k] for k in ("RUNPY_COVER", "RUNPY_COVER_ROOTS") if k in os.environ}
    return {**{k: v for k, v in os.environ.items() if k.startswith(forkcli.START_ENV)}, **cover,
            "PATH": os.environ["PATH"], **kw}


ECHO = r'''
import os, sys
data = sys.stdin.read()
print("argv", sys.argv[1:])
if sys.argv[1:2] == ["reexec"]:
    print("reexec", getattr(sys, "orig_argv", None))
print("cwd", os.getcwd())
print("env", os.environ.get("PROBE"), "HOME" in os.environ)
print("stdin", repr(data))
sys.stderr.write("to stderr\n")
if sys.argv[1:2] == ["sleep"]:
    import time; time.sleep(30)
if sys.argv[1:2] == ["crash"]:
    raise RuntimeError("boom")
if sys.argv[1:2] == ["neg"]:
    sys.exit(-1)
if sys.argv[1:2] == ["tmp"]:
    import tempfile; print("tmp", tempfile.gettempdir())
if sys.argv[1:2] == ["ppid"]:
    print("parent", os.getppid())
if sys.argv[1:2] == ["path"]:
    print("tests on path", any(p.rstrip("/").endswith("plugin/tests") for p in sys.path))
if sys.argv[1:2] == ["nap"]:
    import time; time.sleep(0.3)
if sys.argv[1:2] == ["real"]:  # the real parent, which os.getppid() hides in a fork
    try:
        real = open("/proc/self/stat").read().rsplit(")", 1)[1].split()[1]
    except OSError:  # no procfs (macOS): ps asks the kernel, not the patched os.getppid
        import subprocess
        real = subprocess.run(["ps", "-o", "ppid=", "-p", str(os.getpid())], capture_output=True, text=True).stdout.strip()
    print("real parent", real)
if sys.argv[1:2] == ["inherit"]:  # T-3678: nothing of the server's loop reaches a call: no socket, pipe, poll, handler
    import signal
    fds = []
    for fd in sorted(int(n) for n in os.listdir("/proc/self/fd") if int(n) > 2):
        try:
            fds.append(os.readlink(f"/proc/self/fd/{fd}").split(":")[0])
        except OSError:  # the listing's own folder, closed by now
            pass
    print("fds", [k for k in fds if k in ("socket", "pipe", "anon_inode")])
    print("signals", signal.getsignal(signal.SIGCHLD), signal.getsignal(signal.SIGTERM), signal.set_wakeup_fd(-1))
sys.exit(int(sys.argv[1]) if sys.argv[1:2] and sys.argv[1].isdigit() else 0)
'''


class FixtureCalls(ForemanTestCase):
    """T-13599: the stock key shim has a fork equivalent, custom startup settings do not."""

    def setUp(self):
        super().setUp()
        patch = mock.patch.dict(os.environ)
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop(forkcli.SHARED, None)
        os.environ.pop("FOREMAN_FORK_CLI", None)
        self.addCleanup(forkcli.stop)

    def test_both_fixture_scripts_use_the_server_with_the_same_visible_result_as_fresh(self):
        self.fm("task", "new", "fixture", "--type", "FIX", "--tier", "S")
        for call in (lambda: self.fm("task", "show", "T-0001", "--json"),
                     lambda: self.fm("no-such-verb", check=False),
                     lambda: self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "true"}})):
            before = forkcli.SPENT[0]
            got = call()
            self.assertGreater(forkcli.SPENT[0], before)
            with mock.patch.dict(os.environ, FOREMAN_FORK_CLI="0"):
                fresh = call()
            def result(r):
                return r.returncode, r.stdout, r.stderr
            self.assertEqual(result(got), result(fresh))
        self.assertNotIn("PYTHONPATH", os.environ)

    def test_custom_settings_or_alternate_key_map_stay_fresh(self):
        from helpers import KEY_SHIM
        with mock.patch.object(forkcli, "_server", side_effect=AssertionError("must start fresh")):
            for env in ({"PYTHONPATH": KEY_SHIM + os.pathsep + self.tmp}, {"PYTHONHASHSEED": "12345"},
                        {"TZ": "Pacific/Apia"}, {"FORKCLI_KEYFILES": "{}"}, {"FORKCLI_KEYSHIM": self.tmp}):
                self.fm("--help", env=env)
            self.fm("--help", real_state=True)
            with open(os.path.join(self.tmp, "sitecustomize.py"), "w") as f:
                f.write('import sys; print("startup probe", file=sys.stderr)\n')
            r = self.fm("--help", env={"PYTHONPATH": self.tmp})
            self.assertIn("startup probe", r.stderr)

    def test_fork_still_refuses_an_unmarked_fixture_home(self):
        unmarked = os.path.join(self.tmp, "unused", "home")
        os.makedirs(unmarked)
        with mock.patch.object(self, "mark_harness"):
            before = forkcli.SPENT[0]
            got = self.fm("--help", check=False, env={"FOREMAN_HOME": unmarked})
            self.assertGreater(forkcli.SPENT[0], before)
            self.assertNotEqual(got.returncode, 0)
            self.assertIn("test harness", got.stderr)
            with mock.patch.dict(os.environ, FOREMAN_FORK_CLI="0"):
                fresh = self.fm("--help", check=False, env={"FOREMAN_HOME": unmarked})
            self.assertEqual((got.returncode, got.stderr), (fresh.returncode, fresh.stderr))

    def test_discovery_shim_allows_shared_forks_but_another_startup_never_does(self):
        from helpers import KEY_SHIM
        for startup in (KEY_SHIM, self.tmp):
            with mock.patch.dict(os.environ, PYTHONPATH=startup):
                path = forkcli.share()
            self.assertTrue(path)
            before = forkcli.SPENT[0]
            with mock.patch.dict(os.environ, {forkcli.SHARED: json.dumps([forkcli.LIB, path])}):
                self.fm("--help")
            self.assertEqual(forkcli.SPENT[0] > before, startup == KEY_SHIM)
            forkcli.stop()

    def test_a_changed_shim_is_not_equivalent_to_the_worker(self):
        import helpers
        with tempfile.TemporaryDirectory(dir=self.tmp) as other:
            with open(os.path.join(other, "sitecustomize.py"), "w") as f:
                f.write(helpers._KEY_SHIM_CODE + '\nprint("changed shim", file=sys.stderr)\n')
            with mock.patch.object(helpers, "KEY_SHIM", other), \
                    mock.patch.object(forkcli, "_server", side_effect=AssertionError("must start fresh")):
                self.assertIn("changed shim", self.fm("--help").stderr)

    def test_each_fork_uses_its_own_key_paths_and_never_reuses_a_previous_map(self):
        from helpers import key_files
        probe = os.path.join(self.tmp, "probe.py")
        with open(probe, "w") as f:
            f.write("from sampo import selfgate, critic\nprint(selfgate._keyfile(), critic._keyfile(), sep='\\n')\n")
        for label in ("first", "second", "first"):
            keys = key_files(os.path.join(self.tmp, label))
            before = forkcli.SPENT[0]
            p = forkcli.run(probe, [], env=dict(os.environ, FORKCLI_KEYFILES=json.dumps(keys)), timeout=30)
            self.assertGreater(forkcli.SPENT[0], before)
            self.assertEqual(p.stdout.splitlines(), list(keys.values()), p.stderr)


class DeliveryTimeout(unittest.TestCase):
    def test_a_lost_pid_after_delivery_never_replays_the_call(self):
        conn = mock.Mock()
        ready = iter([b"\0\0\0\x0f", b'{"ready": true}'])

        def receive(size):
            if conn.sendall.called:
                raise socket.timeout()
            return next(ready)

        conn.recv.side_effect = receive
        with mock.patch.object(forkcli, "_server", return_value="fixture"), \
                mock.patch.object(forkcli.socket, "socket", return_value=conn), \
                mock.patch.object(forkcli.subprocess, "run") as fresh, mock.patch.object(forkcli, "_kill_tree") as kill:
            with self.assertRaises(subprocess.TimeoutExpired):
                forkcli.run("probe", [], timeout=2)
            conn.sendall.assert_called_once()
            self.assertLessEqual(max(call.args[0] for call in conn.settimeout.call_args_list), 2)
            conn.close.assert_called()
            fresh.assert_not_called()
            kill.assert_not_called()

    def test_acknowledgement_and_result_reads_share_the_original_deadline(self):
        conn = mock.Mock()
        clock = [0.0]
        chunks = iter([b"\0\0\0\x0f", b'{"ready": true}', b"\0\0\0\x0b", b'{"pid": 10}', b"\0\0\0\x0b", b'{"code": 0}'])

        def receive(size):
            clock[0] += 0.2
            return next(chunks)

        conn.recv.side_effect = receive
        with mock.patch.object(forkcli, "_server", return_value="fixture"), \
                mock.patch.object(forkcli.socket, "socket", return_value=conn), \
                mock.patch.object(time, "monotonic", side_effect=lambda: clock[0]), \
                mock.patch.object(forkcli.subprocess, "run") as fresh, mock.patch.object(forkcli, "_kill_tree") as kill:
            with self.assertRaises(subprocess.TimeoutExpired):
                forkcli.run("probe", [], timeout=0.9)
            fresh.assert_not_called()
            kill.assert_called_once_with(10)


class ForkServer(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.script = os.path.join(self.tmp, "echo.py")
        with open(self.script, "w") as f:
            f.write(ECHO)
        self.addCleanup(forkcli.stop)
        env = mock.patch.dict(os.environ)  # these test a class's own server, not the one run.py shares (T-3572)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop(forkcli.SHARED, None)

    def both(self, args, env, cwd, input=None):
        env = base(**env)
        fresh = subprocess.run([sys.executable, self.script, *args], cwd=cwd, env=env, input=input,
                               capture_output=True, text=True, timeout=30)
        forked = forkcli.run(self.script, args, cwd=cwd, env=env, input=input, timeout=30)
        self.assertIn(os.getpid(), forkcli._SERVER, "the call went through the server")
        return fresh, forked

    def test_a_changed_locale_runs_fresh(self):
        forkcli.run(self.script, ["0"], cwd=self.tmp, env=base(LC_ALL="C", TZ="Pacific/Apia"), timeout=30)
        self.assertNotIn(os.getpid(), forkcli._SERVER, "a call with another locale or zone never reaches the server")

    def test_a_forked_call_sees_what_a_fresh_one_does(self):
        cwd = os.path.join(self.tmp, "here")
        os.makedirs(cwd)
        for args, env, input in ((["7", "x"], {"PROBE": "one", "PATH": os.environ["PATH"]}, "in put\n"),
                                 (["0"], {"PROBE": "two", "HOME": self.tmp, "PATH": os.environ["PATH"]}, None),
                                 (["reexec", "--flag"], {"PATH": os.environ["PATH"]}, None),
                                 (["crash"], {"PATH": os.environ["PATH"]}, None)):
            fresh, forked = self.both(args, env, cwd, input)
            self.assertEqual(forked.returncode, fresh.returncode, forked.stderr)
            self.assertEqual(forked.stdout, fresh.stdout)
            self.assertEqual(forked.stderr.splitlines()[:1], fresh.stderr.splitlines()[:1])
            if args == ["crash"]:
                self.assertIn("RuntimeError: boom", forked.stderr)

    def test_exit_codes_temp_dir_and_path_match_a_fresh_process(self):
        # review (T-3297): sys.exit(-1) is 255 fresh; a call's own TMPDIR wins; the tests folder isn't on fm's path;
        # T-3572: its parent is the caller, as the hook's Claude Code lookup (T-1226) needs
        other = os.path.join(self.tmp, "othertmp")
        os.makedirs(other)
        for args, env in ((["neg"], {"PATH": os.environ["PATH"]}),
                          (["tmp"], {"PATH": os.environ["PATH"], "TMPDIR": other}),
                          (["path"], {"PATH": os.environ["PATH"]}), (["ppid"], {"PATH": os.environ["PATH"]}),
                          (["inherit"], {"PATH": os.environ["PATH"]})):
            fresh, forked = self.both(args, env, self.tmp)
            self.assertEqual((forked.returncode, forked.stdout), (fresh.returncode, fresh.stdout), args)

    @unittest.skipUnless(os.path.exists("/proc/self/comm"), "reads the parent chain from /proc")
    def test_the_walks_up_the_parent_chain_find_the_caller_through_a_server_another_process_started(self):
        """T-3298: run.py starts one server for all classes, so a call's real parents are the server and run.py and not
        the class. record_pid's walk (depth 4) and claude_pid must still meet the process that made the call."""
        walk = os.path.join(self.tmp, "walk.py")
        with open(walk, "w") as f:
            f.write(f"import os, sys\nsys.path.insert(0, {forkcli.LIB!r})\nfrom sampo import bus\n"
                    "print(bus.claude_pid(), *[p for p, _ in bus._chain(os.getppid(), 4)])\n")
        self.assertTrue(forkcli.share())
        caller = ("import os, sys, forkcli\nopen('/proc/self/comm', 'w').write('claude')\nr = forkcli.run(sys.argv[1], [], timeout=60)\n"
                  "assert not forkcli._SERVER, 'the shared server was not used'\nprint(os.getpid(), os.getppid(), r.stdout, r.stderr)\n")
        r = subprocess.run([sys.executable, "-c", caller, walk], cwd=HERE, env=dict(os.environ), capture_output=True, text=True, timeout=90)
        me, above, found, first, second, *_ = r.stdout.split() + [""] * 5
        self.assertEqual((found, first, second), (me, me, above), r.stdout + r.stderr)

    def test_a_call_is_one_fork_of_the_server(self):
        # T-3678: no manager per call (a fork and a waiting process fewer each): the worker is the server's own child
        r = forkcli.run(self.script, ["real"], cwd=self.tmp, env=base(), timeout=30)
        self.assertIn(f"real parent {forkcli._SERVER[os.getpid()][1].pid}\n", r.stdout)

    def test_concurrent_calls_keep_their_own_env_cwd_and_stdin_and_a_stalled_client_blocks_none(self):
        # T-3678: one server loop serves every call; a client that sent half a request holds up no other
        import socket
        from concurrent.futures import ThreadPoolExecutor
        forkcli.run(self.script, ["0"], cwd=self.tmp, env=base(), timeout=30)
        stalled = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.addCleanup(stalled.close)
        stalled.connect(forkcli._SERVER[os.getpid()][0])
        stalled.sendall(b"\0\0")  # half a length prefix, and never the rest
        dirs = [os.path.join(self.tmp, f"d{i}") for i in range(8)]
        for d in dirs:
            os.makedirs(d)
        with ThreadPoolExecutor(8) as pool:
            got = list(pool.map(lambda i: forkcli.run(self.script, ["nap", str(i)], cwd=dirs[i], env=base(PROBE=f"p{i}"),
                                                      input=f"in{i}", timeout=60), range(8)))
        for i, r in enumerate(got):
            self.assertEqual((r.returncode, r.stdout.splitlines()),
                             (0, [f"argv ['nap', '{i}']", f"cwd {dirs[i]}", f"env p{i} False", f"stdin 'in{i}'"]))

    def test_the_server_leaves_no_folder_behind(self):
        forkcli.run(self.script, ["0"], cwd=self.tmp, env=base(), timeout=30)
        path = forkcli._SERVER[os.getpid()][0]
        forkcli.stop()
        self.assertFalse(os.path.exists(os.path.dirname(path)))

    def test_server_stop_and_failed_start_close_the_directory_lock(self):
        import builtins
        locks = []

        def capture(path, *args, **kwargs):
            stream = builtins.open(path, *args, **kwargs)
            if os.path.basename(path) == ".runlock":
                locks.append(stream)
            return stream
        with mock.patch.object(forkcli, "open", capture, create=True):
            self.assertTrue(forkcli._server())
            self.assertFalse(locks[-1].closed)
            forkcli.stop()
            self.assertTrue(locks[-1].closed)
            with mock.patch.object(forkcli.subprocess, "Popen", side_effect=OSError("fixture")):
                self.assertIsNone(forkcli._server())
            self.assertEqual(len(locks), 2)
            self.assertTrue(locks[-1].closed)

    def _stalled_preload(self):
        # The real pipe is readable, but a blocking readline still waits for the rest.
        import threading
        read, write = os.pipe()
        proc = mock.Mock(stdout=self.enterContext(os.fdopen(read, "rb")))
        out = self.enterContext(os.fdopen(write, "wb", buffering=0))
        out.write(b"r")
        watchdog = threading.Timer(2, out.close)
        watchdog.start()
        self.addCleanup(watchdog.join)
        self.addCleanup(watchdog.cancel)
        return proc

    def test_a_partial_startup_line_consumes_the_callers_timeout_without_starting_a_fresh_call(self):
        proc = self._stalled_preload()
        with mock.patch.object(forkcli.subprocess, "Popen", return_value=proc), \
                mock.patch.object(forkcli.subprocess, "run") as fresh:
            with self.assertRaises(subprocess.TimeoutExpired):
                forkcli.run(self.script, [], cwd=self.tmp, env=base(), timeout=0.1)
            fresh.assert_not_called()
        proc.kill.assert_called_once()
        proc.wait.assert_called_once()
        self.assertTrue(proc.stdout.closed)
        self.assertNotIn(os.getpid(), forkcli._SERVER, "one short caller cannot disable the server for later calls")

    def test_a_server_exhausting_its_own_startup_budget_falls_back_before_submission_only_once_per_call(self):
        proc = self._stalled_preload()
        with mock.patch.object(forkcli.subprocess, "Popen", side_effect=[proc, AssertionError("retried startup")]) as start, \
                mock.patch.object(forkcli, "PID_WAIT_S", 0.1), mock.patch.object(forkcli.subprocess, "run") as fresh:
            for _ in range(2):
                forkcli.run(self.script, [], cwd=self.tmp, env=base())
            start.assert_called_once()
            self.assertEqual(fresh.call_count, 2)
        proc.kill.assert_called_once()
        proc.wait.assert_called_once()

    def test_waiting_for_a_start_in_another_thread_uses_the_same_deadline(self):
        import threading
        lock = threading.Lock()
        lock.acquire()
        watchdog = threading.Timer(2, lock.release)
        watchdog.start()
        self.addCleanup(watchdog.join)
        self.addCleanup(watchdog.cancel)
        with mock.patch.object(forkcli, "_LOCK", lock), \
                mock.patch.object(forkcli.subprocess, "Popen", side_effect=OSError("should not start")) as start, \
                mock.patch.object(forkcli.subprocess, "run") as fresh:
            with self.assertRaises(subprocess.TimeoutExpired):
                forkcli.run(self.script, [], cwd=self.tmp, env=base(), timeout=0.05)
            start.assert_not_called()
            fresh.assert_not_called()

    def test_a_slow_call_times_out_and_is_killed(self):
        start = time.monotonic()
        with self.assertRaises(subprocess.TimeoutExpired):
            forkcli.run(self.script, ["sleep"], cwd=self.tmp, env=base(), timeout=1)
        self.assertLess(time.monotonic() - start, 10)

    def test_a_server_that_never_forks_hands_the_call_to_a_fresh_run(self):
        """T-14261: a fork server idle with no worker never read the request, so it sent no pid, and run() waited in
        recv with no deadline (26 min under load). The greeting is due before submission: past PID_WAIT_S nothing was sent, so a fresh
        run is safe and the call still answers."""
        path = os.path.join(self.tmp, "silent.sock")
        # A nested class TMPDIR can exceed the Unix socket limit. Keep only the socket in a short private folder.
        if len(os.fsencode(path)) >= 100:
            path = os.path.join(self.enterContext(tempfile.TemporaryDirectory(dir="/tmp")), "silent.sock")
        srv = self.enterContext(socket.socket(socket.AF_UNIX, socket.SOCK_STREAM))
        srv.bind(path)
        srv.listen(4)
        fresh = subprocess.run([sys.executable, self.script, "0"], cwd=self.tmp, env=base(), capture_output=True,
                               text=True, timeout=30)
        start = time.monotonic()
        with mock.patch.object(forkcli, "_server", return_value=path), mock.patch.object(forkcli, "PID_WAIT_S", 1):
            got = forkcli.run(self.script, ["0"], cwd=self.tmp, env=base(), timeout=30)
        # A silent peer must receive no request before fallback. A failed connect would also run fresh.
        srv.settimeout(1)
        with srv.accept()[0] as peer:
            peer.settimeout(1)
            self.assertEqual(peer.recv(1), b"")
        self.assertLess(time.monotonic() - start, 15, "the wait for a pid is bounded, not the call's whole wall")
        self.assertEqual((got.returncode, got.stdout), (fresh.returncode, fresh.stdout))

    def test_fm_calls_match_and_cost_a_fraction(self):
        env = dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1")
        subprocess.run([sys.executable, FM, "init"], cwd=self.repo, env=env, capture_output=True, check=True)
        new = ["task", "new", "Speed", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s"]
        a = forkcli.run(FM, new, cwd=self.repo, env=env, timeout=60)
        self.assertEqual(a.returncode, 0, a.stderr)
        fresh = subprocess.run([sys.executable, FM, "task", "show", "T-0001"], cwd=self.repo, env=env,
                               capture_output=True, text=True)
        forked = forkcli.run(FM, ["task", "show", "T-0001"], cwd=self.repo, env=env, timeout=60)
        self.assertEqual((forked.returncode, forked.stdout), (fresh.returncode, fresh.stdout))
        bad = forkcli.run(FM, ["no-such-verb"], cwd=self.repo, env=env, timeout=60)
        self.assertEqual(bad.returncode, 2)

        def timed(call):
            t = time.perf_counter()
            call()
            return time.perf_counter() - t

        # T-3629: A/B samples alternate, so a load spike hits both arms alike (sequential arms flaked at load 50+)
        slows, fasts = [], []
        for _ in range(15):
            slows.append(timed(lambda: subprocess.run([sys.executable, FM, "task", "show", "T-0001"], cwd=self.repo,
                                                      env=env, capture_output=True)))
            fasts.append(timed(lambda: forkcli.run(FM, ["task", "show", "T-0001"], cwd=self.repo, env=env, timeout=60)))
        slow, fast = statistics.median(slows), statistics.median(fasts)
        # measured 2.4x both quiet (23 vs 55 ms) and at load 60 (85 vs 205 ms): the bar is a 40% cut
        self.assertLess(fast, slow * 0.6, f"forked {fast * 1000:.0f} ms, fresh {slow * 1000:.0f} ms")


# T-3572: a class process run by run.py: one call through forkcli, then which process served it and its own servers
CLASS = ("import json, sys, forkcli; p = forkcli.run(sys.argv[1], [], timeout=60); "
         "print(json.dumps([p.returncode, p.stdout.strip(), [v[0] for v in forkcli._SERVER.values()]]))")
# the real parent's argv[3] (os.getppid() reads as the caller in a fork): a forked call's parent is
# `python3 forkcli.py serve SOCKET PID` (T-3678); a fresh call's parent is `python3 -c CLASS SCRIPT`
PARENT = ("import os, subprocess\n"
          "try:\n"
          "    ppid = open('/proc/self/stat').read().rsplit(')', 1)[1].split()[1]\n"
          "    print(open(f'/proc/{ppid}/cmdline').read().split(chr(0))[3])\n"
          "except OSError:  # no procfs (macOS): ps names the real parent and its words (CLASS's own have spaces)\n"
          "    ps = lambda f, p: subprocess.run(['ps', '-o', f + '=', '-p', p], capture_output=True, text=True).stdout\n"
          "    w = ps('args', ps('ppid', str(os.getpid())).strip()).split()\n"
          "    print(w[w.index('serve') + 1] if 'serve' in w else w[-1])\n")


class SharedServer(ForemanTestCase):
    """T-3572: run.py starts one server and names it in its classes' environment; their calls fork it instead of each
    class starting its own (an interpreter start and ~50 ms of imports per class)."""

    def setUp(self):
        super().setUp()
        forkcli.stop()  # An earlier case in this process may already have a server using its own cache folder.
        self.addCleanup(forkcli.stop)
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        self.script = os.path.join(self.tmp, "parent.py")
        with open(self.script, "w") as f:
            f.write(PARENT)

    def klass(self):
        got = subprocess.run([sys.executable, "-c", CLASS, self.script], cwd=HERE, env=dict(os.environ),
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(got.returncode, 0, got.stderr)
        return json.loads(got.stdout)

    def test_a_class_calls_through_the_runs_server_and_starts_none(self):
        path = forkcli.share()
        self.assertEqual(json.loads(os.environ[forkcli.SHARED]), [forkcli.LIB, path])
        self.assertEqual(self.klass(), [0, path, []])

    def test_the_runs_server_keeps_the_librarys_compiled_modules_in_the_runs_own_folder(self):
        """T-14719: a check switches compiled files off (T-13855), so in a fresh copy every command a test started
        compiled Sampo's large modules again: one test took 25 s there, 9 s in the project."""
        keep, loads = os.path.join(self.tmp, "keep"), os.path.join(self.tmp, "command.py")
        mine = os.path.join(self.tmp, "t14719_mine.py")
        with open(loads, "w") as f:
            f.write(f"import os, sys\nsys.path.insert(0, {LIB!r})\n"
                    "from sampo import core, workhist\nimport t14719_mine as own\n"
                    "print(*(os.path.exists(m.__cached__) for m in (core, workhist, own)), own.VALUE, sys.dont_write_bytecode)\n"
                    "print(workhist.__cached__)\n")
        os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
        self.assertTrue(forkcli.share(keep))
        got = []
        for value in "12":  # the test's own module, rewritten at the same size and second between the two calls
            with open(mine, "w") as f:
                f.write(f"VALUE = {value}\n")
            os.utime(mine, (1, 1))
            p = forkcli.run(loads, [], timeout=60)
            self.assertEqual(p.returncode, 0, p.stderr)
            got.append(p.stdout.splitlines())
        self.assertEqual(os.path.commonpath([got[0][1], keep]), keep)
        self.assertEqual(got[0][0], "True False False 1 True", "what the server loads ahead is there for the first call")
        self.assertEqual(got[1][0], "True True False 2 True",
                         "and what the first call loaded for the second; a test's own module never is, so its edit is seen")
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "__pycache__")))

    def test_a_server_with_no_folder_of_its_own_keeps_the_callers_setting(self):
        loads = os.path.join(self.tmp, "flags.py")
        with open(loads, "w") as f:
            f.write("import sys\nprint(sys.dont_write_bytecode, sys.pycache_prefix)\n")
        os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
        os.environ.pop("PYTHONPYCACHEPREFIX", None)
        with mock.patch.object(sys, "pycache_prefix", None):  # the runner gave this class a folder
            self.assertTrue(forkcli.share())
        self.assertEqual(forkcli.run(loads, [], timeout=60).stdout.split(), ["True", "None"])

    def test_another_trees_server_or_a_gone_one_is_not_used(self):
        path = forkcli.share()  # another tree's server has another Sampo preloaded: the class's own code must run
        for lib, sock in (("/elsewhere/plugin/lib", path), (forkcli.LIB, path + ".gone")):
            os.environ[forkcli.SHARED] = json.dumps([lib, sock])
            code, served, own = self.klass()
            self.assertEqual(code, 0)
            self.assertEqual(own, [served], f"{lib}: the class starts its own server and calls through it")
            self.assertNotEqual(served, path)

    def test_a_killed_class_takes_its_running_call_with_it(self):
        # the run's server outlives a class run.py kills at its timeout; its hung call must not run on until the run ends
        forkcli.share()
        hang, pidfile = os.path.join(self.tmp, "hang.py"), os.path.join(self.tmp, "pid")
        with open(hang, "w") as f:
            f.write("import os, sys, time\nopen(sys.argv[1], 'w').write(str(os.getpid()))\ntime.sleep(120)\n")
        klass = subprocess.Popen([sys.executable, "-c", "import sys, forkcli; forkcli.run(sys.argv[1], sys.argv[2:])",
                                  hang, pidfile], cwd=HERE, env=dict(os.environ))
        self.addCleanup(klass.wait)
        self.addCleanup(klass.kill)
        until = time.monotonic() + 60
        while not (os.path.exists(pidfile) and open(pidfile).read()) and time.monotonic() < until:
            time.sleep(0.1)
        call = int(open(pidfile).read())
        klass.kill()
        while time.monotonic() < until:
            try:
                os.kill(call, 0)
            except ProcessLookupError:
                return
            time.sleep(0.1)
        os.kill(call, 9)
        self.fail("the call outlived its class")

    def test_off_names_no_server_and_runs_fresh(self):
        os.environ[forkcli.SHARED] = json.dumps([forkcli.LIB, "/inherited/s"])  # an outer run's: never passed on
        os.environ["FOREMAN_FORK_CLI"] = "0"
        self.assertIsNone(forkcli.share())
        self.assertNotIn(forkcli.SHARED, os.environ)
        self.assertEqual(self.klass(), [0, self.script, []])


class ImportAudit(unittest.TestCase):
    """What the server imports ahead must read nothing from the environment at import, or every fork inherits the
    server's value: a module-level statement may not call os.environ, getenv, expanduser or Path.home."""

    READS = ("os.environ", "sys.argv", "getenv", "expanduser", "Path.home", "getcwd", "gettempdir", "getuid")

    def import_reads(self, tree):
        """The banned reads that run at import in one module's tree: a module-level statement, a class body, a decorator
        or default argument (a def's body is not read until it is called). A read in a string is not a call; a
        `if __name__ == "__main__"` block runs only when the file is the script. Reads are found on calls and attributes:
        a call's function name and any attribute, never its arguments."""
        found = []

        def bad(part, where):
            for n in ast.walk(part):  # a call is judged by what it calls, never by its arguments' text
                text = ast.unparse(n.func) if isinstance(n, ast.Call) else ast.unparse(n) if isinstance(n, ast.Attribute) else ""
                if any(k in text for k in self.READS):
                    found.append(f"{where}: {ast.unparse(n)[:100]}")
                    return
        for node in tree.body:
            if isinstance(node, ast.If) and "__main__" in ast.unparse(node.test):
                continue
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for part in (*node.decorator_list, *node.args.defaults, *(x for x in node.args.kw_defaults if x)):
                    bad(part, f"{node.lineno}")
                continue
            if isinstance(node, ast.ClassDef):
                for part in node.decorator_list:
                    bad(part, f"{node.lineno}")
                for sub in node.body:
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        for part in (*sub.decorator_list, *sub.args.defaults, *(x for x in sub.args.kw_defaults if x)):
                            bad(part, f"{sub.lineno}")
                    else:
                        bad(sub, f"{sub.lineno}")
                continue
            if ast.unparse(node) in {f"{n}(os.environ)" for n in forkcli.REAPPLY}:  # done again in each forked call
                continue
            bad(node, f"{node.lineno}")
        return found

    @staticmethod
    def module_file(lib, mod):
        path = os.path.join(lib, *mod.split(".")) + ".py"
        return path if os.path.exists(path) else os.path.join(lib, *mod.split("."), "__init__.py")

    def sampo_closure(self, lib, mods):
        """The sampo modules the given ones import at import time, through any chain: a preloaded module's imports load
        with it. Imports inside a def are not followed (they run only when the function is called)."""
        seen, todo = set(), list(mods)
        while todo:
            mod = todo.pop()
            path = self.module_file(lib, mod)
            if mod in seen or not mod.startswith("sampo") or not os.path.exists(path):
                continue
            seen.add(mod)
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            stack = list(tree.body)  # the imports that run at import: not those inside a def, read only when called
            while stack:
                n = stack.pop()
                if isinstance(n, ast.Import):
                    todo += [a.name for a in n.names]
                elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
                    todo += [n.module] + [f"{n.module}.{a.name}" for a in n.names]
                elif not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                    stack += list(ast.iter_child_nodes(n))
        return seen

    def test_the_preloaded_modules_read_no_environment_at_import(self):
        bad = []
        for mod in sorted(self.sampo_closure(LIB, [m for m in forkcli.PRELOAD if m.startswith("sampo.")])):
            with open(self.module_file(LIB, mod), encoding="utf-8") as f:
                bad += [f"{mod}:{line}" for line in self.import_reads(ast.parse(f.read()))]
        self.assertEqual(bad, [])

    def test_the_audit_reports_each_import_time_form(self):  # T-3298
        forms = {"class attribute": "class A:\n    X = os.environ.get('Y')\n",
                 "decorator": "@deco(os.getcwd())\ndef f():\n    pass\n",
                 "default argument": "def f(x=os.getuid()):\n    pass\n",
                 "method default": "class A:\n    def f(self, x=sys.argv):\n        pass\n",
                 "temp folder": "T = tempfile.gettempdir()\n",
                 "module read": "HOME = os.path.expanduser('~')\n"}
        for form, src in forms.items():
            with self.subTest(form=form):
                self.assertEqual(len(self.import_reads(ast.parse(src))), 1, src)

    def test_the_audit_leaves_function_bodies_strings_and_the_main_guard_alone(self):  # T-3298
        src = ("def f():\n    return os.getuid(), os.environ\n"
               "class A:\n    def g(self):\n        return sys.argv\n"
               "NOTE = \"read os.environ at import is banned\"\n"
               "if __name__ == '__main__':\n    print(sys.argv)\n")
        self.assertEqual(self.import_reads(ast.parse(src)), [])

    def test_the_audit_follows_sampo_imports_from_preload_transitively(self):  # T-3298
        lib = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, lib, True)
        os.makedirs(os.path.join(lib, "sampo"))
        for mod, text in (("sampo/core.py", "from sampo import leaf\nimport sampo.mid\n"),
                          ("sampo/mid.py", "from sampo.leaf import X\n"),
                          ("sampo/leaf.py", "X = sys.argv\n"),
                          ("sampo/unused.py", "Y = sys.argv\n")):
            with open(os.path.join(lib, mod), "w") as f:
                f.write(text)
        self.assertEqual(self.sampo_closure(lib, ["sampo.core"]), {"sampo.core", "sampo.leaf", "sampo.mid"})
        leaf = os.path.join(lib, "sampo", "leaf.py")
        with open(leaf, encoding="utf-8") as f:
            self.assertEqual(len(self.import_reads(ast.parse(f.read()))), 1)

    def test_a_forked_call_maps_sampo_names_as_a_fresh_one_does(self):
        env = base(SAMPO_PROBE_X="1", FOREMAN_HOME="/nowhere")
        code = ("import os, sys; sys.path.insert(0, %r); import sampo.core; "
                "print(os.environ.get('FOREMAN_PROBE_X'), 'SAMPO_PROBE_X' in os.environ)") % LIB
        fresh = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
        probe_dir = forkcli.tempfile.mkdtemp()  # T-12837: the probe's folder goes with the test, never bare in the temp root
        self.addCleanup(shutil.rmtree, probe_dir, True)
        probe = os.path.join(probe_dir, "probe.py")
        with open(probe, "w") as f:
            f.write("import os; print(os.environ.get('FOREMAN_PROBE_X'), 'SAMPO_PROBE_X' in os.environ)\n")
        forked = forkcli.run(probe, [], env=env, timeout=30)
        forkcli.stop()
        self.assertEqual(forked.stdout, fresh.stdout)
        self.assertEqual(fresh.stdout.strip(), "1 False")


class UsageExample(ForemanTestCase):
    """T-4151: a usage error for a verb with required arguments prints one filled-in example line (e.g.: …), and that
    line parses: the model runs it instead of asking --help (605 --help calls in one session's 8,950 sampo calls)."""

    def test_a_usage_error_prints_a_runnable_example(self):
        import re
        import shlex
        from sampo import cli
        for argv in (["task", "ac", "T-0001"], ["task", "finish"], ["task", "prove"]):
            with self.subTest(verb=" ".join(argv)):
                r = self.fm(*argv, check=False)
                self.assertEqual(r.returncode, 2, r.stderr)
                m = re.search(r"e\.g\.: (.+)$", r.stderr, re.M)
                self.assertIsNotNone(m, r.stderr)
                example = shlex.split(m.group(1))
                self.assertIn(example[0], ("sampo", "fm"), example)
                self.assertEqual(example[1:3], argv[:2], example)
                cli.build_parser().parse_args(example[1:])  # a refused example raises SystemExit here

    def test_recovery_examples_select_one_backtest_and_finish_after_one_dev_check(self):
        import shlex
        from sampo import cli
        parser = cli.build_parser()
        sample = parser.parse_args(shlex.split(cli.usage_example("backtest", parser))[1:])
        self.assertTrue(sample.fix)
        self.assertFalse(sample.card or sample.rule)
        self.assertEqual(sample.days, 1)
        self.assertTrue(parser.parse_args(shlex.split(cli.usage_example("dev", parser))[1:]).once)

    def test_misplaced_report_or_watch_flags_give_one_static_route_without_echoing_a_supplied_command(self):
        import contextlib
        import io
        from sampo import cli
        parser = cli.build_parser()
        cases = (("queue", "--flow", "sampo backlog"), ("inbox", "--flow", "sampo backlog"),
                 ("check", "--watch", "sampo dev --once"), ("replay", "--rule", "sampo backtest --rule"),
                 ("replay", "--fix", "sampo backtest --fix"), ("replay", "--card", "sampo backtest --card"))
        with mock.patch.object(cli, "_SILENT", [True]), mock.patch.object(cli, "_turn_lost") as lost:
            for verb, flag, hint in cases:
                err = io.StringIO()
                with self.subTest(verb=verb, flag=flag), contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
                    parser.parse_args([verb, flag, "invented-command"])
                self.assertIn(hint, err.getvalue())
                if flag == "--watch":
                    self.assertEqual(err.getvalue().count("sampo dev"), 1)
                    self.assertIn("Ctrl-C", err.getvalue())
                self.assertNotIn("invented-command", err.getvalue())
                self.assertNotIn("invented-command", str(lost.call_args))
                self.assertNotIn("e.g.:", err.getvalue())
            self.assertEqual(parser.parse_args(["replay", "--cmd=--fix"]).cmd, "--fix")

    def test_the_verb_is_named_past_a_project_flag(self):
        # T-4151 review: `sampo -p SLUG task finish` must name task finish, or its example line is dropped
        from sampo import cli
        self.assertEqual(cli._typed_words(["-p", "SLUG", "task", "finish", "T-1"]), ["task", "finish", "T-1"])
        self.assertEqual(cli._typed_words(["task", "finish", "--project", "SLUG", "T-1"]), ["task", "finish", "T-1"])
        self.assertIn("--audit", cli.usage_example("task finish"))
        self.assertNotIn("<", cli.usage_example("task finish"))  # a filled-in call, not a placeholder (round 1)
        # T-8449: the example teaches the lens form and names no self-review placeholder
        self.assertIn("--lens", cli.usage_example("task finish"))
        self.assertNotIn("self-review", cli.usage_example("task finish"))
        # T-8047: the audit in the printed line was never done, so the line as printed closes and records nothing
        shown = cli._usage_line(cli.build_parser(), ["task", "finish"])
        self.assertIn("task finish T-1 --dry --run", shown)
        self.assertIn("your own test and findings, then drop --dry", shown)
        # T-8449 review: the example's lens results are read from the example itself, and none is a placeholder
        import shlex
        example = shlex.split(cli.usage_example("task finish"))
        lenses = [example[i + 1] for i, word in enumerate(example[:-1]) if word == "--lens"]
        self.assertEqual(len(lenses), 2, example)
        for spec in lenses:
            self.assertFalse(cli.lens_placeholder(spec.split(": ", 1)[1]), spec)
        # and the two placeholder wordings the example used to carry are still refused by the close
        self.assertTrue(cli.lens_placeholder("the input you tried, and what it did"))
        self.assertTrue(cli.lens_placeholder("the outside text you checked, and what it did"))
        # normalized forms and unfilled templates are refused too; a real result is not a placeholder
        self.assertTrue(cli.lens_placeholder("  The Input You Tried,  and what it did. "))
        self.assertTrue(cli.lens_placeholder("edge: <what you tried>"))
        self.assertTrue(cli.lens_placeholder("the input you tried and what it did"))  # the comma dropped
        self.assertFalse(cli.lens_placeholder("tried 3 empty inputs; all rejected with exit 2"))
        # a result that only mentions markup or a generic type is a real result, not an unfilled template
        for real in ("a <script> tag in the title was escaped", "List<int> with 0 and 2**31 both held", "n < 0 and n > 9 refused"):
            self.assertFalse(cli.lens_placeholder(real), real)


class HelpCallLog(unittest.TestCase):
    """T-8047: a worker's --help writes no help_call row to events.jsonl; a lead's --help still does."""

    def help_rows(self, worker):
        import contextlib
        import io
        from sampo import cli
        from sampo import core as c
        rows = []

        def grab(path, line, *a, **k):
            if '"help_call"' in line:
                rows.append(line)

        with mock.patch.dict(os.environ):
            if worker:
                os.environ["FOREMAN_WORKER_OF"] = "fm-code-T-0001"
            else:
                os.environ.pop("FOREMAN_WORKER_OF", None)
            with mock.patch.object(c, "append_line", side_effect=grab), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):  # argparse prints the help and exits
                    cli.main(["task", "ac", "--help"])
        return rows

    def test_a_worker_help_call_writes_nothing(self):
        self.assertEqual(self.help_rows(worker=True), [])

    def test_a_lead_help_call_is_logged(self):
        rows = self.help_rows(worker=False)
        self.assertEqual(len(rows), 1, rows)
        self.assertIn('"kind": "help_call"', rows[0])


if __name__ == "__main__":
    unittest.main()
