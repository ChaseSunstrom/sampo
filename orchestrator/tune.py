"""Lossless-first tuner (T-12981 step 4).

Coordinate ascent over the canonical knobs the probe says this build has. Every trial launches the engine with the
incumbent config plus one change, runs the agent-traffic bench at the SAME concurrency as the baseline, and keeps the
change only when the quality gate passes and tok/s beats the incumbent by `min_gain`. Lossy knobs (kv_dtype) are tried
only with allow_lossy and still go through the gate. The winner is launched once more and must beat the baseline again
(a best-of-many pick is biased upward). A config that cannot launch (out of memory, an unexpressible flag) is a recorded
trial, not a crash. Nothing here edits a running service: it returns a config and its argv, and the caller applies it.
"""
import os
import signal
import socket
import subprocess
import time

from . import _files, bench, engines, gate


class LaunchError(RuntimeError):
    """An engine could not be started with a config (out of memory, a rejected flag, never became ready)."""


def _current(config, probe, knob):
    info = probe["knobs"].get(knob) or {}
    return config.get(knob, info.get("default"))


def _measure(launcher, config, model, cases, concurrency, api_key, runs=1, timeout=120):
    """Launch `config`, run the bench `runs` times, stop the engine. Returns the list of bench results."""
    with launcher(config) as endpoint:
        return [bench.run_bench(endpoint, model, cases, concurrency, api_key=api_key, timeout=timeout) for _ in range(runs)]


def tune(adapter, model, current, launcher, probe, cases, concurrency, api_key=None, allow_lossy=False, knobs=None,
         max_trials=30, min_gain=0.05, margin=0.01, host="127.0.0.1", port=8000, timeout=120):
    """Find a config that beats `current` on tok/s at `concurrency` with the gate passing.

    launcher(config) is a context manager yielding the endpoint of an engine running `config` (ProcessLauncher for a real
    engine, FakeLauncher in the tests). `knobs` restricts the search to those canonical names."""
    a, b = _measure(launcher, current, model, cases, concurrency, api_key, runs=2, timeout=timeout)
    baseline = gate.make_baseline(a, b, margin)
    base_toks = (a["tok_s"] + b["tok_s"]) / 2
    best, best_toks, trials, notes = dict(current), base_toks, [], []
    if base_toks <= 0:
        raise gate.GateError("the baseline produced no tokens: nothing to tune against")

    for knob, values in adapter.candidates(probe, lossless_only=not allow_lossy):
        if knobs is not None and knob not in knobs:
            continue
        accepted_here = False
        for value in values:
            if value == _current(best, probe, knob):
                continue
            if len(trials) >= max_trials:
                notes.append(f"trial budget {max_trials} reached")
                break
            cfg = {**best, knob: value}
            t = {"knob": knob, "value": value, "config": cfg}
            trials.append(t)
            try:
                (res,) = _measure(launcher, cfg, model, cases, concurrency, api_key, timeout=timeout)
            except (LaunchError, engines.ConfigError) as e:
                t.update(status="launch_failed", error=str(e)[:300])
                continue
            v = gate.check(baseline, res)
            t.update(tok_s=res["tok_s"], ttft_p50=res["ttft_p50"], errors=res["errors"], agreement=v["agreement"])
            if not v["passed"]:
                t.update(status="gate_failed", reasons=v["reasons"])
            elif res["tok_s"] > best_toks * (1 + min_gain):
                t["status"] = "accepted"
                best, best_toks, accepted_here = cfg, res["tok_s"], True
            else:
                t["status"] = "not_faster"
                if accepted_here:
                    break  # ordered candidates: the knob has passed its peak

    out = {"model": model, "concurrency": concurrency, "lossy_allowed": allow_lossy, "trials": trials, "notes": notes,
           "baseline": {"config": dict(current), "tok_s": base_toks, "self_agreement": baseline["self_agreement"]},
           "config": dict(current), "tok_s": base_toks, "gain": 1.0, "improved": False, "gate": None}
    if best != current:
        try:
            (conf,) = _measure(launcher, best, model, cases, concurrency, api_key, timeout=timeout)
            v = gate.check(baseline, conf)
            if v["passed"] and conf["tok_s"] > base_toks * (1 + min_gain):
                out.update(config=best, tok_s=conf["tok_s"], gain=conf["tok_s"] / base_toks, improved=True, gate=v)
            else:
                notes.append("the winner did not hold up on a confirming run (" + ("; ".join(v["reasons"]) or f"{conf['tok_s']:.1f} tok/s") + "): keeping the current config")
        except (LaunchError, engines.ConfigError) as e:
            notes.append(f"the winner failed to relaunch for the confirming run ({str(e)[:200]}): keeping the current config")
    try:
        # the adapter decides: a base adapter with no launch command raises ConfigError, an OpenAICompat one builds from its template
        out["argv"] = adapter.command(model, host, port, out["config"], probe)
    except engines.ConfigError as e:
        out["argv"] = None
        notes.append(f"argv not built: {e}")
    return out


# ---- launching a real engine ---------------------------------------------------------------------------------------
def free_port(host="127.0.0.1"):
    with socket.socket() as s:
        s.bind((host, 0))
        return s.getsockname()[1]


def _listener_inodes(port):
    """Socket inodes of the TCP sockets listening on `port` (any local address), from /proc/net/tcp and tcp6.
    None when /proc cannot be read (not Linux)."""
    inodes, seen = set(), False
    for name in ("tcp", "tcp6"):
        try:
            with open(f"/proc/net/{name}") as f:
                rows = f.read().splitlines()[1:]
        except OSError:
            continue
        seen = True
        for row in rows:
            cols = row.split()
            if len(cols) > 9 and cols[3] == "0A" and int(cols[1].rsplit(":", 1)[1], 16) == port:
                inodes.add(cols[9])
    return inodes if seen else None


def _tree(pid):
    """`pid`, its descendants, and every process in its session (the launcher gives the engine its own session)."""
    kids, sessions = {}, {}
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open(f"/proc/{d}/stat") as f:
                rest = f.read().rsplit(")", 1)[1].split()  # after "pid (comm)": state ppid pgrp session ...
        except (OSError, IndexError):
            continue
        kids.setdefault(int(rest[1]), []).append(int(d))
        sessions.setdefault(int(rest[3]), []).append(int(d))
    out, todo = set(), [pid]
    while todo:
        p = todo.pop()
        if p not in out:
            out.add(p)
            todo.extend(kids.get(p, []))
    out.update(sessions.get(pid, []))
    return out


def owns_port(pid, port):
    """True when a socket listening on `port` is held by `pid` or one of its children or its session, by matching the
    socket inode in /proc/net/tcp(6) against /proc/<pid>/fd. False on a mismatch, and False when it cannot tell
    (no /proc, no permission): a caller sending a key checks this first, so an unknown answer must not pass."""
    try:
        want = _listener_inodes(port)
        if not want:
            return False
        marks = {f"socket:[{i}]" for i in want}
        for p in _tree(pid):
            try:
                fds = os.listdir(f"/proc/{p}/fd")
            except OSError:
                continue
            for fd in fds:
                try:
                    if os.readlink(f"/proc/{p}/fd/{fd}") in marks:
                        return True
                except OSError:
                    continue
    except OSError:
        pass
    return False


def _group_gone(p, wait):
    """Wait up to `wait` seconds for the leader `p` and then for every process left in its group. A zombie still counts
    as left until its parent or init reaps it."""
    try:
        p.wait(wait)  # reaps the leader; returns at once when poll() reaped it already
    except subprocess.TimeoutExpired:
        return False
    end = time.monotonic() + wait
    while True:
        try:
            os.killpg(p.pid, 0)
        except (ProcessLookupError, PermissionError):
            return True
        if time.monotonic() > end:
            return False
        time.sleep(0.1)


class ProcessLauncher:
    """Starts an engine as its own process group, waits until /v1/models answers, stops the whole group on exit.

    The readiness probe sends NO key (a 200, or a 401/403 from an engine that wants auth, both mean it is up), and the
    listening socket must belong to the process launched before the endpoint is handed back: free_port() frees the port
    before the engine binds it, so another local process could grab it, and every later request carries the key.

    argv_for(config, host, port) builds the command line (the adapter's `command`, or a test script)."""

    def __init__(self, argv_for, host="127.0.0.1", ready_timeout=600, api_key=None, log_dir=None, env=None):
        self.argv_for, self.host, self.ready_timeout, self.api_key, self.env = argv_for, host, ready_timeout, api_key, env
        self.log_dir = log_dir or _files.private_dir()  # a fresh 0700 directory per launcher, never a shared /tmp name

    def __call__(self, config):
        return _Running(self, config)


class _Running:
    def __init__(self, launcher, config):
        self.l, self.config, self.proc, self.log = launcher, config, None, None

    def __enter__(self):
        # __exit__ never runs when __enter__ raises, so any failure or interrupt (Ctrl-C, SIGTERM) while the engine
        # starts stops it here: an engine left running holds the GPU in its own session
        try:
            return self._start()
        except BaseException:
            self._stop()
            raise

    def _start(self):
        l = self.l
        port = free_port(l.host)
        try:
            argv = l.argv_for(self.config, l.host, port)
        except engines.ConfigError as e:
            raise LaunchError(str(e)) from e
        path = os.path.join(l.log_dir, f"orchestrator-engine-{os.getpid()}-{port}.log")
        try:
            self.log = _files.create_new(path)  # O_EXCL|O_NOFOLLOW, 0600: a pre-placed file or symlink is refused
        except OSError as e:
            raise LaunchError(f"cannot create the engine log {path}: {e}") from e
        try:
            self.proc = subprocess.Popen(argv, stdout=self.log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                         start_new_session=True, env=l.env)
        except OSError as e:
            self.log.close()
            raise LaunchError(f"cannot start {argv[0]}: {e}") from e
        endpoint = f"http://{l.host}:{port}"
        deadline = time.monotonic() + l.ready_timeout
        while True:
            if self.proc.poll() is not None:
                tail = self._tail(path)
                self._stop()
                raise LaunchError(f"engine exited rc={self.proc.returncode} before it was ready: {tail}")
            up = engines.health(endpoint, timeout=3)  # no key: who answers is not yet known to be the engine
            if up["ok"] or up["status"] in (401, 403):
                if not owns_port(self.proc.pid, port):
                    self._stop()
                    raise LaunchError(f"port {port} answers, but its listener is not the engine it launched (pid {self.proc.pid}): "
                                      "another process took the port, so no request or key was sent to it")
                return endpoint
            if time.monotonic() > deadline:
                self._stop()
                raise LaunchError(f"engine not ready after {l.ready_timeout}s (log {path})")
            time.sleep(0.25)

    @staticmethod
    def _tail(path):
        try:
            with open(path, "rb") as f:
                return f.read()[-400:].decode("utf-8", "replace").strip().replace("\n", " | ")
        except OSError:
            return ""

    def _stop(self):
        p = self.proc
        if p is not None and p.pid > 1:
            # The group outlives its leader: when the leader exited first, poll() has reaped it, but its workers still run.
            for sig, wait in ((signal.SIGTERM, 20), (signal.SIGKILL, 10)):
                try:
                    os.killpg(p.pid, sig)  # start_new_session: the group is the engine and its workers, not us
                except (ProcessLookupError, PermissionError):
                    break
                if _group_gone(p, wait):
                    break
        if self.log is not None:
            self.log.close()
            self.log = None

    def __exit__(self, *a):
        self._stop()


