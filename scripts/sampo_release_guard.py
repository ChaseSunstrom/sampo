"""Run a trusted Sampo verifier or controlled worker session in a bounded Linux user scope.

From the live Sampo checkout, with foreground reservations configured:
    python3 -B scripts/sampo_release_guard.py -- python3 -B /path/to/probe.py
Keep this controller outside the scope. Its stderr carries aggregate samples.
Exit 75 means interrupted or unavailable. Only native receipts prove delivery.
"""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugin/lib"))
from sampo import core, cpu

MIB = 1 << 20
PROPERTIES = ("MemoryHigh=7G", "MemoryMax=9G", "MemorySwapMax=0", "OOMPolicy=kill",
              "TasksMax=768", "CPUQuota=600%", "CPUWeight=10", "IOWeight=10",
              "KillMode=control-group", "TimeoutStopSec=10s")
LIMITS = {"memory.high": 7168 * MIB, "memory.max": 9216 * MIB, "memory.swap.max": 0,
          "memory.oom.group": 1, "pids.max": 768, "cpu.weight": 10}


def require_limits(folder, unit):
    if folder.name != unit or not unit.startswith("sampo-release-"):
        raise ValueError("unexpected verifier scope")
    for key, expected in LIMITS.items():
        if int((folder / key).read_text()) != expected:
            raise ValueError(key)
    quota, period = map(int, (folder / "cpu.max").read_text().split())
    if period <= 0 or quota != 6 * period:
        raise ValueError("cpu.max")
    if "default 10" not in (folder / "io.weight").read_text().splitlines():
        raise ValueError("io.weight")


def release_cpus(allowed, root=Path("/sys/devices/system/cpu")):
    """Limit concurrent execution as well as aggregate CPU time.

    A browser with 16 runnable threads can exhaust a six-CPU quota well before
    the end of a 100 ms period. Prefer separate cores within the inherited mask.
    """
    if len(allowed) <= 6:
        return set(allowed)
    cores = {}
    for cpu_id in sorted(allowed):
        try:
            key = (root / f"cpu{cpu_id}" / "topology" / "thread_siblings_list").read_text().strip()
        except (OSError, ValueError):
            key = ""
        cores.setdefault(key or cpu_id, cpu_id)
    chosen = set(list(cores.values())[-6:])
    if len(chosen) < 6:
        chosen.update(sorted(set(allowed) - chosen)[:6 - len(chosen)])
    return chosen


def protect_desktop(proc=Path("/proc/self")):
    """T-6009. Only the new scope's child and descendants, never the monitor or operator's session."""
    path = proc / "oom_score_adj"
    if int(path.read_text()) < 500:
        cpu._write_control(path, 500)
        if int(path.read_text()) < 500:
            raise ValueError("child OOM score unchanged")


def sample():
    # Use the live config, even when the verifier has its own temporary HOME.
    rules = cpu._app_state(writing=True)[2].get("rules")
    if not isinstance(rules, list) or not rules or not all(
            isinstance(r, dict) and isinstance(r.get("match"), str) and r["match"] for r in rules):
        raise ValueError("missing application reservations")
    stall = core._memory_stall()
    if stall is None or not math.isfinite(stall) or not 0 <= stall <= 100:
        raise ValueError("unavailable memory PSI")
    tmp = os.statvfs("/tmp")
    return dict(time=core.now(), available_mib=int(core._mem_available_mb()), full10=stall,
                reserved=cpu.app_scan(rules)[0] is not None,
                tmp_used_mib=(tmp.f_blocks - tmp.f_bfree) * tmp.f_frsize // MIB)


def pressure(row, *, starting=False, previous=False):
    if row["reserved"]:
        return "foreground reservation"
    if row["available_mib"] < (24576 if starting else 9216):
        return "host reserve"
    if row["available_mib"] < 12288 or row["full10"] > 3:
        return "memory pressure" if starting or previous else "watch"
    return None


def usage(folder):
    fields = dict(line.split() for line in (folder / "memory.stat").read_text().splitlines())
    for key in ("current", "peak"):
        fields[key] = (folder / ("memory." + key)).read_text().strip()
    return {k + "_mib": int(fields[k]) // MIB for k in ("anon", "file", "shmem", "slab", "current", "peak")}


def emit(**fields):
    print(json.dumps(fields, sort_keys=True), file=sys.stderr, flush=True)


def command(unit, argv):
    return ["systemd-run", "--user", "--scope", "--quiet", "--unit=" + unit,
            *("--property=" + x for x in PROPERTIES), "--", sys.executable, "-B",
            str(Path(__file__).resolve()), "--inside", unit, *argv]


def stop(unit, proc):
    # A normal parent exit can still leave detached descendants in the scope.
    result = subprocess.run(["systemctl", "--user", "stop", unit], timeout=20,
                            capture_output=True, text=True)
    if result.returncode:
        # A fully drained transient unit disappears before stop. Check by state,
        # never use a textual match against unrelated processes.
        state = subprocess.check_output(["systemctl", "--user", "show", unit,
                                         "--property=ActiveState", "--value"], timeout=5, text=True)
        if state.strip() not in ("inactive", "failed"):
            raise RuntimeError("scope cleanup failed")
    proc.wait(timeout=10)


def run(argv):
    row = sample()
    why = pressure(row, starting=True)
    emit(**row, hold=why)
    if why:
        return 75
    unit = "sampo-release-" + uuid.uuid4().hex + ".scope"
    proc = subprocess.Popen(command(unit, argv), stdin=subprocess.DEVNULL)
    try:
        previous = False
        while True:
            try:
                return proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                pass
            row = sample()
            why = pressure(row, previous=previous)
            previous = why == "watch"
            if proc.poll() is not None:
                return proc.returncode
            try:
                path = Path(f"/proc/{proc.pid}/cgroup").read_text().strip()
                folder = Path("/sys/fs/cgroup") / path.removeprefix("0::").lstrip("/")
                require_limits(folder, unit)
                stats = usage(folder)
            except FileNotFoundError:
                return proc.wait(timeout=2)
            emit(**row, **stats, unit=unit, hold=why)
            if why and not previous:
                return 75
    finally:
        stop(unit, proc)


def main(argv):
    try:
        if len(argv) >= 3 and argv[0] == "--inside":
            require_limits(Path(cpu.own_scope()), argv[1])
            if pressure(sample(), starting=True):
                return 75
            protect_desktop()
            allowed = os.sched_getaffinity(0)
            if (chosen := release_cpus(allowed)) != allowed:
                os.sched_setaffinity(0, chosen)
            os.execvp("nice", ["nice", "-n", "19", "ionice", "-c3", "--", *argv[2:]])
        if len(argv) < 2 or argv[0] != "--":
            raise SystemExit(__doc__)
        with core._verify_signals():
            return run(argv[1:])
    except (OSError, ValueError, TypeError, KeyError, StopIteration, RuntimeError,
            core.PolicyError, core.VerifyInterrupted, subprocess.SubprocessError, KeyboardInterrupt) as exc:
        emit(hold=type(exc).__name__)
        return 75


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
