"""Inspect this machine's Sampo maintenance pause. Default is read-only."""
import argparse
import collections
import json
import os
from pathlib import Path
import re
import signal
import subprocess

STATE = Path(__file__).resolve().parents[1] / "state/projects/foreman-4a056f"


def services():
    """Read only the two project timers and the local decision server. No state transition."""
    result = {}
    for name in (f"foreman-tick-{STATE.name}.timer", f"foreman-night-{STATE.name}.timer", "sampo-jeff.service"):
        fields = ["LoadState", "ActiveState", "SubState", "UnitFileState"]
        if name.endswith(".timer"):
            fields += ["LastTriggerUSec", "NextElapseUSecRealtime"]
        try:
            out = subprocess.check_output(["systemctl", "--user", "--timestamp=unix", "show", name,
                                           "--property=" + ",".join(fields)], stderr=subprocess.DEVNULL,
                                          text=True, timeout=3)
            result[name] = {key: value for key, _, value in (line.partition("=") for line in out.splitlines())
                            if key in fields}
        except (OSError, subprocess.SubprocessError):
            result[name] = {"ActiveState": "unknown"}
    return result


def _in_checkout(root, path):
    return (path == root or (path.parent == root.with_name(root.name + ".lanes")
                             and re.fullmatch(r"T-[0-9]+", path.name)))


def _processes(root):
    import psutil
    for p in psutil.process_iter():
        try:
            cwd = Path(p.cwd())
            if _in_checkout(root, cwd):
                yield p.pid, p.status(), cwd, p.cmdline()
        except psutil.Error:
            continue


def launchers(root, rows=None):
    """Find active, independently launched work too. Never return prompts, command lines or paths."""
    active = {}
    for pid, status, cwd, args in (_processes(root) if rows is None else rows):
        if status in ("stopped", "tracing-stop", "zombie") or not args or not _in_checkout(root, cwd):
            continue
        command = Path(args[0]).name
        if command == "timeout" and len(args) >= 3:
            args = args[2:]
            command = Path(args[0]).name
        if command in ("bash", "sh", "python3", "python") and len(args) >= 2:
            args = args[1:]
            command = Path(args[0]).name
        if command == "sampo" and args[1:2] == ["lane"] and args[2:3] in (["pilot"], ["accept"]):
            active[pid] = "lane " + args[2]
        elif command == "sampo" and args[1:2] == ["run"]:
            active[pid] = "run"
        elif command == "claude":
            active[pid] = "claude"
        elif command == "pilot-when-free.sh":
            active[pid] = "pilot helper"
        elif re.fullmatch(r"run_keeper[0-9_\w]*\.sh", command):
            active[pid] = "run keeper"
    return active


def _prior_windows(path, boot, remaining, now):
    """An interrupted resume can leave part of the manifest running. Preserve those workers' own clocks."""
    try:
        previous = json.loads(path.read_text())
    except (FileNotFoundError, ValueError):
        return {}
    if not isinstance(previous, dict) or previous.get("boot") != boot:
        return {}
    jobs, at, earlier = previous.get("jobs"), previous.get("at"), previous.get("earlier", {})
    if (not isinstance(jobs, list) or not isinstance(earlier, dict)
            or type(at) not in (int, float) or not 0 < at <= now):
        return {}
    windows = {}
    for job in jobs:
        if not isinstance(job, list) or len(job) != 2:
            continue
        pid, ticks = job
        if type(pid) is int and pid in remaining and type(ticks) is int and ticks > 0:
            started = earlier.get(f"{pid}:{ticks}", at)
            if type(started) in (int, float) and 0 < started <= at:
                windows[pid, ticks] = started
    return windows


def _watch_resume(state, records, boot):
    """Publish the new watchdog baseline before any worker can restart its tick loop."""
    import psutil
    import tempfile
    import time
    jobs = []
    confirmed = {}
    for pid, started in records:
        if type(pid) is not int or pid <= 1:
            continue
        try:
            fields = Path(f"/proc/{pid}/stat").read_bytes().rsplit(b")", 1)[1].split()
            ticks = int(fields[19])
            if fields[0] == b"T" and ticks > 0 and psutil.Process(pid).create_time() == started:
                jobs.append([pid, ticks])
                confirmed[pid] = started
        except (OSError, IndexError, ValueError, psutil.NoSuchProcess):
            continue
    if jobs:
        path = state / "watch-resume.json"
        now = time.time()
        record = {"boot": boot, "at": now, "jobs": jobs}
        remaining = {pid for pid, _ in records if type(pid) is int and pid > 1} - confirmed.keys()
        if remaining and (prior := _prior_windows(path, boot, remaining, now)):
            jobs.extend(prior)
            record["earlier"] = {f"{pid}:{ticks}": at for (pid, ticks), at in prior.items()}
        tmp = tempfile.NamedTemporaryFile(mode="w", dir=state, delete=False)
        try:
            with tmp:
                json.dump(record, tmp)
                tmp.flush()
                os.fsync(tmp.fileno())
            os.replace(tmp.name, path)
        except BaseException:
            Path(tmp.name).unlink(missing_ok=True)
            raise
    return confirmed


def inspect_pause(state=STATE, resume=False, memory=False):
    import psutil

    if memory and resume:
        raise ValueError("Memory inspection is read-only")
    private = 0

    boot = (state / "repair-paused.boot").read_text().strip()
    if not boot or boot != Path("/proc/sys/kernel/random/boot_id").read_text().strip():
        raise RuntimeError("The machine rebooted. This process list has expired.")
    records = json.loads((state / "repair-paused.json").read_text())
    confirmed = _watch_resume(state, records, boot) if resume else {}
    counts = collections.Counter()
    for pid, started in reversed(records):
        try:
            fd = os.pidfd_open(pid)
            try:
                proc = psutil.Process(pid)
                if proc.create_time() != started:
                    counts["reused"] += 1
                elif (status := proc.status()) == psutil.STATUS_ZOMBIE:
                    counts["exited"] += 1
                elif status != psutil.STATUS_STOPPED:
                    counts["not_stopped"] += 1
                elif resume and confirmed.get(pid) != started:
                    counts["unconfirmed"] += 1
                elif resume:
                    signal.pidfd_send_signal(fd, signal.SIGCONT)
                    counts["continued"] += 1
                else:
                    counts["paused"] += 1
                    if memory:
                        try:
                            private += proc.memory_full_info().uss
                        except (psutil.Error, OSError, AttributeError):
                            counts["memory_unavailable"] += 1
                        else:
                            counts["measured"] += 1
            finally:
                os.close(fd)
        except (ProcessLookupError, psutil.NoSuchProcess):
            counts["gone"] += 1
    if memory:
        return dict(counts, private_mib=round(private / 1024**2, 1),
                    host_available_mib=round(psutil.virtual_memory().available / 1024**2, 1))
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--memory", action="store_true", help="Sum private memory of identified stopped processes only")
    mode.add_argument("--resume", action="store_true", help="Explicitly continue previously paused processes")
    mode.add_argument("--services", action="store_true", help="Inspect Sampo timers and the Jeff service only")
    args = parser.parse_args()
    if args.services:
        print(json.dumps(services()))
        raise SystemExit(0)
    active = launchers(STATE.parents[2])
    if active:
        print(json.dumps({"active_launchers": active, **inspect_pause(memory=args.memory)}))
        raise SystemExit(1)
    report = inspect_pause(resume=args.resume, memory=args.memory)
    print(json.dumps(report))
    if report.get("unconfirmed"):
        raise SystemExit(1)
