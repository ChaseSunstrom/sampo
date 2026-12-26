"""T-12435 (T-5570): a warm worker pool for run.py's test classes.

A class costs a fresh interpreter and its stdlib imports (about a second under load) before its first test runs. The
pool starts ONE long-lived worker (a fork server) per run that has imported the stdlib modules classes use; each class
is then a fork of that worker, so it starts with those modules already loaded. The worker keeps its own state clean:
it imports only stdlib modules (no repo module, so no import-time read of a class's environment), and a forked class
takes its own environment, working folder, TMPDIR, bytecode folder, session and stderr file from its request.

What a class sees is what `python -X faulthandler -c BOOT ...` gives it, bar the interpreter's own start-up (the
-X flags and PYTHON* variables the interpreter reads at launch). The switch is SAMPO_TEST_WARM=1 (off by default), and
run.py falls back to a plain Popen for a class whenever the pool cannot start or answer.

Protocol, one unix-socket connection per class: the client sends a length-prefixed JSON request with the class's stderr
file as an SCM_RIGHTS descriptor; the worker forks and answers `S <pid>\\n` at once, then `X <exit code>\\n` when the class
ends (a negative code is a signal, as with Popen). `Proc` is the Popen-shaped handle run.py waits on and signals."""
import atexit
import contextlib
import json
import os
import select
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time

# stdlib modules classes import (no repo module: a repo module may read its environment at import)
PRELOAD = ("unittest", "unittest.mock", "json", "re", "subprocess", "shutil", "tempfile", "threading", "hashlib",
           "socket", "ast", "contextlib", "textwrap", "argparse", "signal", "ctypes", "faulthandler", "difflib",
           "traceback", "io", "collections", "pathlib", "datetime", "http.server", "urllib.request", "sqlite3", "zlib",
           "fcntl", "glob", "fnmatch", "base64", "uuid", "logging", "shlex", "inspect", "dataclasses", "typing")
READY_WAIT_S = 30.0  # the worker's start (its imports) may take this long under load
PARENT_POLL_S = 1.0  # the worker ends within this long of its starter's end
MAX_REQUEST = 1 << 22


class WarmError(Exception):
    """The pool cannot start or answer; the caller starts the class the plain way."""


def _read_line(sock, timeout):
    """One '\\n'-ended line from sock within timeout seconds, or None when the peer closed before it."""
    sock.settimeout(timeout)
    buf = b""
    while not buf.endswith(b"\n"):
        try:
            got = sock.recv(256)
        except socket.timeout:
            raise subprocess.TimeoutExpired("warm worker", timeout)
        if not got:
            return None
        buf += got
    return buf.decode("utf-8", "replace").strip()


class Proc:
    """The Popen-shaped handle of one class started in the pool: pid, returncode, poll, wait(timeout), send_signal.
    The class led its own session (pid == pgid), so run.py's killpg on pid reaches whatever it started."""

    def __init__(self, sock, pid):
        self._sock = sock
        self.pid = pid
        self.returncode = None
        self._buf = b""

    def _take(self, timeout):
        """Read the exit line within timeout (None: poll); sets returncode when it came."""
        deadline = None if timeout is None else time.monotonic() + timeout
        while self.returncode is None:
            left = None if deadline is None else max(0.0, deadline - time.monotonic())
            ready, _, _ = select.select([self._sock], [], [], left)
            if not ready:
                return
            try:
                got = self._sock.recv(256)
            except OSError:
                got = b""
            if not got:  # the worker went with the class (it dies with the worker): read as a kill
                self.returncode = -signal.SIGKILL
                break
            self._buf += got
            if b"\n" in self._buf:
                tag, _, rest = self._buf.partition(b"\n")[0].decode().partition(" ")
                self.returncode = int(rest) if tag == "X" and rest.lstrip("-").isdigit() else -signal.SIGKILL
        self._sock.close()

    def poll(self):
        if self.returncode is None:
            self._take(0)
        return self.returncode

    def wait(self, timeout=None):
        if self.returncode is None:
            self._take(timeout)
        if self.returncode is None:
            raise subprocess.TimeoutExpired("warm class", timeout)
        return self.returncode

    def send_signal(self, sig):
        if self.poll() is None:
            try:
                os.kill(self.pid, sig)
            except ProcessLookupError:
                pass


class Pool:
    """One worker per run, started on the first class and reused by every later one (`starts` counts the workers
    started, `served` the classes forked from them, `start_s` the seconds each class waited for its fork)."""

    def __init__(self, python=None, preload=PRELOAD):
        self.python = python or sys.executable
        self.preload = tuple(preload)
        self.starts = 0
        self.served = 0
        self.start_s = []
        self.worker_pid = None
        self._lock = threading.Lock()
        self._proc = None
        self._dir = None
        self._path = None
        self._closed = False
        atexit.register(self.close)

    def _alive(self):
        return self._proc is not None and self._proc.poll() is None

    def _start(self):
        if self._dir is None:
            self._dir = tempfile.mkdtemp(prefix="fmtest-warm-")
            self._path = os.path.join(self._dir, "w.sock")
        with contextlib.suppress(OSError):
            os.unlink(self._path)
        argv = [self.python, os.path.abspath(__file__), "--serve", self._path, str(os.getpid()), *self.preload]
        env = {k: v for k, v in os.environ.items() if k != "PYTHONSTARTUP"}
        try:
            proc = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                    start_new_session=True, env=env)
        except OSError as e:
            raise WarmError(f"the worker did not start: {e}")
        ready, _, _ = select.select([proc.stdout], [], [], READY_WAIT_S)
        line = proc.stdout.readline().decode().strip() if ready else ""
        proc.stdout.close()
        if not line.startswith("ready "):
            with contextlib.suppress(OSError):
                proc.kill()
            proc.wait()
            raise WarmError(f"the worker did not say it was ready: {line!r}")
        self._proc = proc
        self.worker_pid = proc.pid
        self.starts += 1

    def spawn(self, args, env, cwd, errfd, boot):
        """Fork one class: BOOT's text runs in the fork with sys.argv = ['-c', *args], env as its environment, cwd as its
        folder, errfd as its stderr and /dev/null as stdin and stdout. Returns the class's Proc; raises WarmError when
        the worker cannot be reached (the caller then starts the class the plain way)."""
        t0 = time.monotonic()
        body = json.dumps({"args": list(args), "env": dict(env), "cwd": cwd, "boot": boot}).encode()
        for attempt in (0, 1):
            with self._lock:
                if self._closed:
                    raise WarmError("the pool is closed")
                if not self._alive():
                    self._start()
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                sock.settimeout(READY_WAIT_S)
                sock.connect(self._path)
                socket.send_fds(sock, [struct.pack(">I", len(body)) + body], [errfd])
                line = _read_line(sock, READY_WAIT_S)
            except (OSError, subprocess.TimeoutExpired) as e:
                sock.close()
                if attempt == 0 and not self._alive():  # the worker died between the check and the connect: one new one
                    continue
                raise WarmError(f"the worker did not answer: {e}")
            if line and line.startswith("S ") and line[2:].isdigit():
                self.served += 1
                self.start_s.append(time.monotonic() - t0)
                return Proc(sock, int(line[2:]))
            sock.close()
            raise WarmError(f"the worker refused the class: {line!r}")
        raise WarmError("the worker could not be reached")

    def summary(self):
        """The run's one line: classes started from the pool and how many workers that took."""
        if not self.served:
            return ""
        mean = sum(self.start_s) / len(self.start_s)
        return (f"warm pool: {self.served} classes forked from {self.starts} worker{'s' * (self.starts != 1)} "
                f"({mean * 1000:.0f} ms to start one on average)")

    def close(self):
        with self._lock:
            self._closed = True
            proc, self._proc = self._proc, None
        if proc is not None:
            with contextlib.suppress(OSError):
                proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                with contextlib.suppress(OSError):
                    proc.kill()
                proc.wait()
        if self._dir:
            import shutil
            shutil.rmtree(self._dir, ignore_errors=True)
            self._dir = None


# ---- the worker (python warmpool.py --serve SOCKET PARENT_PID MODULE...) ----

def _recv_request(conn):
    """(request dict, [fds]) from one connection."""
    data, fds, _, _ = socket.recv_fds(conn, 1 << 16, 4)
    while len(data) < 4:
        more = conn.recv(1 << 16)
        if not more:
            raise OSError("closed before the request")
        data += more
    want = struct.unpack(">I", data[:4])[0]
    if want > MAX_REQUEST:
        raise OSError("request too large")
    while len(data) < 4 + want:
        more = conn.recv(1 << 16)
        if not more:
            raise OSError("closed inside the request")
        data += more
    return json.loads(data[4:4 + want].decode()), fds


def _run_class(req, errfd, keep_closed, worker, mask):
    """In the fork: become the class. Never returns. The worker's handlers and descriptors go first, then the signals
    (blocked since before the fork) come back with their default actions."""
    code = 1
    try:
        os.setsid()
        signal.set_wakeup_fd(-1)
        for fd in keep_closed:
            with contextlib.suppress(OSError):
                os.close(fd)
        signal.signal(signal.SIGCHLD, signal.SIG_DFL)
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        signal.pthread_sigmask(signal.SIG_SETMASK, mask)
        try:  # dies with the worker, as BOOT's own prctl has it die with run.py
            import ctypes
            ctypes.CDLL(None).prctl(1, signal.SIGKILL)
        except Exception:
            pass
        if os.getppid() != worker:
            os._exit(1)
        null = os.open(os.devnull, os.O_RDWR)
        os.dup2(null, 0)
        os.dup2(null, 1)
        os.dup2(errfd, 2)
        for fd in (null, errfd):
            if fd > 2:
                os.close(fd)
        os.chdir(req["cwd"])
        os.environ.clear()
        os.environ.update(req["env"])
        sys.argv = ["-c", *req["args"]]
        sys.path[0] = ""  # as -c has it
        sys.pycache_prefix = req["env"].get("PYTHONPYCACHEPREFIX") or None
        sys.dont_write_bytecode = bool(req["env"].get("PYTHONDONTWRITEBYTECODE"))
        tf = sys.modules.get("tempfile")
        if tf is not None:
            tf.tempdir = None  # the class's own TMPDIR, not the worker's
        import faulthandler
        faulthandler.enable()
        import types
        main = types.ModuleType("__main__")
        sys.modules["__main__"] = main
        exec(compile(req["boot"], "<warm-boot>", "exec"), main.__dict__)
        code = 0
    except SystemExit as e:
        c = e.code
        if c is None:
            code = 0
        elif isinstance(c, int):
            code = c
        else:
            sys.stderr.write(f"{c}\n")
            code = 1
    except BaseException:
        import traceback
        traceback.print_exc()
        code = 1
    finally:
        for stream in (sys.stdout, sys.stderr):
            with contextlib.suppress(Exception):
                stream.flush()
        os._exit(code & 0xFF if code >= 0 else 1)


def serve(path, parent, modules):
    import importlib
    import selectors
    for m in modules:
        try:
            importlib.import_module(m)
        except Exception:  # a module this Python lacks: the class imports it itself
            pass
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(path)
    os.chmod(path, 0o600)
    srv.listen(128)
    srv.setblocking(False)
    wake_r, wake_w = os.pipe()
    os.set_blocking(wake_r, False)
    os.set_blocking(wake_w, False)
    signal.set_wakeup_fd(wake_w)
    signal.signal(signal.SIGCHLD, lambda *_: None)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))  # close(): the finally below ends the worker's classes
    sel = selectors.DefaultSelector()
    sel.register(srv, selectors.EVENT_READ, "srv")
    sel.register(wake_r, selectors.EVENT_READ, "wake")
    sys.stdout.write(f"ready {os.getpid()} {len(sys.modules)}\n")
    sys.stdout.flush()
    null = os.open(os.devnull, os.O_RDWR)
    os.dup2(null, 1)  # the ready line's pipe ends here; sys.stdout stays a usable object for the forks
    os.close(null)
    children = {}  # pid -> its connection
    worker = os.getpid()

    def reap():
        while True:
            try:
                pid, status = os.waitpid(-1, os.WNOHANG)
            except ChildProcessError:
                return
            if not pid:
                return
            conn = children.pop(pid, None)
            if conn is not None:
                with contextlib.suppress(OSError):
                    conn.sendall(b"X %d\n" % os.waitstatus_to_exitcode(status))
                conn.close()

    def accept():
        while True:
            try:
                conn, _ = srv.accept()
            except (BlockingIOError, InterruptedError):
                return
            conn.setblocking(True)
            conn.settimeout(10)
            try:
                req, fds = _recv_request(conn)
            except (OSError, ValueError):
                conn.close()
                continue
            held = [c.fileno() for c in children.values()] + [conn.fileno(), srv.fileno(), wake_r, wake_w, sel.fileno()]
            # no signal reaches the fork before it is the class: a SIGTERM there would run the worker's own end in it
            old = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGCHLD, signal.SIGINT})
            try:
                pid = os.fork()
            except OSError:
                signal.pthread_sigmask(signal.SIG_SETMASK, old)
                for fd in fds:
                    os.close(fd)
                with contextlib.suppress(OSError):
                    conn.sendall(b"E fork\n")
                conn.close()
                continue
            if pid == 0:
                _run_class(req, fds[0] if fds else 2, held, worker, old)
            signal.pthread_sigmask(signal.SIG_SETMASK, old)
            for fd in fds:
                os.close(fd)
            children[pid] = conn
            conn.settimeout(None)
            with contextlib.suppress(OSError):
                conn.sendall(b"S %d\n" % pid)

    try:
        while True:
            if os.getppid() != parent:
                break
            for key, _ in sel.select(PARENT_POLL_S):
                if key.data == "wake":
                    with contextlib.suppress(OSError):
                        os.read(wake_r, 4096)
                else:
                    accept()
            reap()
    finally:  # the starter is gone: its classes go with it
        for pid in list(children):
            with contextlib.suppress(OSError):
                os.killpg(pid, signal.SIGKILL)
        with contextlib.suppress(OSError):
            os.unlink(path)


if __name__ == "__main__":
    try:  # T-14266: the fork server signals its classes' groups (serve's cleanup): the runner's guard on os.kill/killpg
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # here too, as run.py installs it in each class
        import killguard  # stdlib only (os, sys): the worker still holds no repo module a class's environment could steer
        killguard.install()
    except ModuleNotFoundError as e:  # warmpool.py copied alone: no guard file beside it
        if e.name != "killguard":
            raise
    if len(sys.argv) >= 4 and sys.argv[1] == "--serve":
        serve(sys.argv[2], int(sys.argv[3]), sys.argv[4:])
