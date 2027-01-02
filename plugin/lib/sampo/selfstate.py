"""T-13151: the always-loaded self-state digest. A tick (the run's watchdog pass) gathers the live facts from the land
log, the run, worker health and the machine, computes one item per fact (red or ok, with the sampo verb that fixes
it), and writes selfstate.json beside the project. The prompt hook and every headless run turn only read that file:
no subprocess on the hook path. A missing or stale file says so in one line.

compute() is pure: a facts dict in, items out (a fact that is None is unknown and gets no item, never a false red)."""
import json
import os
import re
import sys
import time

from sampo import core as c
from sampo.core import shutil, subprocess

STATE = "selfstate.json"
_MORE = re.compile(r"\(\+(\d+) more; sampo doctor\)")  # render's omission line, read back by fit()
CAP_BYTES = 1400  # the block a prompt or a run turn carries (the brief's <=1.5 KB, with the heading kept under it)
STALE_S = 15 * 60  # a file older than this is said stale, and its items are not shown

MERGE_RED_H = 3.0  # hours with no trunk merge
TRAIN_RED_N = 3  # trains cut in a row
HELD_RED_N = 5  # lanes held for one reason (changes asked with no round left, not reviewed ...)
URGENT_RED_H = 2.0  # an urgent lane active with no commit this long
ORPHAN_RED_N = 3  # orphaned wait loops
DISK_RED_GB = 9.0  # under this, free space before a train (memory: under ~9 GB)
CUT_WINDOW_S = 12 * 3600  # T-14057: the land log's trains of this window are the run that counts as cut
OOM_LINE = re.compile(r"\bKilled process \d+ \(")  # the kernel's line for each process it killed for memory
TMP_RED = 0.75  # the share of the /tmp space or files this user may hold at which the digest says red (T-13534)


def _item(key, value, red, fix):
    return {"key": key, "value": str(value), "red": bool(red), "fix": fix if red else ""}


def compute(f, now):
    """The items for facts `f` at time `now`, red first. A None fact is unknown: no item for it."""
    items = []
    if f.get("last_merge") is not None:
        h = max(0.0, (now - f["last_merge"]) / 3600)
        items.append(_item("merge", f"{h:.1f} h since the last trunk merge", h >= MERGE_RED_H, "sampo lane train"))
    if f.get("trains_cut") is not None:
        cuts = f["trains_cut"]
        why = cuts[-1] if cuts else ""
        items.append(_item("trains", f"{len(cuts)} trains cut in a row" + (f" ({why})" if cuts else ""),
                           len(cuts) >= TRAIN_RED_N, "sampo lane verify"))
    if f.get("held") is not None:
        held = f["held"]
        worst = max(held.items(), key=lambda kv: kv[1]) if held else ("", 0)
        total = sum(held.values())
        items.append(_item("held", f"{total} held lanes" + (f"; {worst[1]} {worst[0]}" if worst[1] else ""),
                           worst[1] >= HELD_RED_N, "sampo lane fixes ID (one per lane)"))
    if late := f.get("fix_waits"):  # T-7895: hand-backs whose fix round nothing took up for a day, longest first
        items.append(_item("fix rounds", f"{len(late)} waiting over a day; {late[0][0]} {late[0][1]:.0f} h"
                           + (", " + ", ".join(t for t, _ in late[1:4]) if late[1:] else ""), True,
                           f"sampo lane recover {late[0][0]}"))
    if f.get("urgent_stalled") is not None:
        stalled = f["urgent_stalled"]
        worst = max(stalled, key=lambda t: t[1]) if stalled else None
        items.append(_item("urgent", f"{len(stalled)} urgent lanes idle" + (f"; {worst[0]} {worst[1]:.0f} h" if worst else ""),
                           worst is not None and worst[1] >= URGENT_RED_H,
                           f"sampo lane resume {worst[0]}" if worst else ""))
    if f.get("orphans") is not None:
        n = f["orphans"]
        items.append(_item("orphans", f"{n} orphaned wait loops", n >= ORPHAN_RED_N, "sampo doctor"))
    if f.get("orphan_lanes"):  # T-14057: said only when there is one
        n = f["orphan_lanes"]
        items.append(_item("orphan-lanes", f"{n} lanes whose builder is gone", n >= ORPHAN_RED_N, "sampo lane recover --all"))
    if f.get("nodes") is not None:
        nodes = f["nodes"]
        bad = [k for k, v in sorted(nodes.items()) if not v.get("ok")]
        idle = [k for k, v in sorted(nodes.items()) if v.get("ok") and v.get("classes") == 0]
        value = f"{len(nodes) - len(bad)}/{len(nodes)} nodes up" + (f"; down {', '.join(bad)}" if bad else "") \
            + (f"; idle {', '.join(idle)}" if idle else "")
        recent = sum(bool(v.get("recent_failure")) for v in nodes.values())
        if recent:
            value += f", {recent} with recent test failures (sampo workers)"
        items.append(_item("nodes", value, bool(bad or idle), "sampo workers"))
    if f.get("run_alive") is not None:
        par = f.get("parallel")
        items.append(_item("run", ("running" if f["run_alive"] else "not running")
                           + (f", {par} in parallel" if par is not None and f["run_alive"] else ""),
                           not f["run_alive"], "sampo run"))
    if f.get("load") is not None and f.get("ncpu"):
        items.append(_item("load", f"load {f['load']:.1f} on {f['ncpu']} cpus", f["load"] > f["ncpu"], "sampo doctor"))
    if f.get("disk_free_gb") is not None:
        g = f["disk_free_gb"]
        items.append(_item("disk", f"{g:.0f} GB free", g < DISK_RED_GB, "df -h, then free space before a train"))
    if f.get("mem_free_mb") is not None:  # T-14539: the one number of the lead's tick check the digest lacked
        items.append(_item("memory", f"{f['mem_free_mb'] / 1024:.0f} GB available", f["mem_free_mb"] < c._mem_floor_default(),
                           "wait for running work to end: lane and run starts wait for memory too"))
    if f.get("inbox") is not None:  # T-13175: the inbox's in/out flow; an alarm (3 days of net growth, a 3-day-old user ask) is red
        ib = f["inbox"]
        al = ib.get("alarm") or []
        items.append(_item("inbox", str(ib.get("line") or "") + ("; ALARM: " + "; ".join(al) if al else ""), bool(al), "sampo backlog"))
    if f.get("oom_kills") is not None:
        k = f["oom_kills"]
        items.append(_item("oom", f"{k} OOM kills in the last hour", k > 0, "sampo doctor -v"))
    if f.get("tmp_share") is not None:  # T-13534: what this user holds against the per-user /tmp quota
        s = f["tmp_share"]
        items.append(_item("tmp", f"{s:.0%} of the /tmp quota", s >= TMP_RED,
                           "remove old scratch files under /tmp, or move big ones out of it"))
    return sorted(items, key=lambda i: not i["red"])  # stable: red first, each group in its order


def render(items, now=None):
    """The block: red lines first, each with its fix; ok items in one line; cut to CAP_BYTES, never mid-line."""
    lines = ["Self-state (live; red first):"]
    oks = []
    for i in items:
        if i["red"]:
            lines.append(f"RED {i['key']}: {i['value']} -> {i['fix']}")
        else:
            oks.append(f"{i['key']} {i['value']}")
    if oks:
        lines.append("ok: " + "; ".join(oks))
    # A long list of down nodes can exceed the whole file budget. Keep the first remedy before storage.
    return prompt("\n".join(lines), CAP_BYTES)


def _git(root, *args):
    try:
        r = subprocess.run(c.git_argv(root, *args), capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def _last_merge(p):
    root = c.main_worktree(p.root) or p.root
    out = _git(root, "log", "-1", "--merges", "--format=%ct", "HEAD")
    return float(out) if out and out.isdigit() else None


def _run_alive():
    try:
        r = subprocess.run(["pgrep", "-af", "sampo run"], capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    me = str(os.getpid())
    rows = [ln for ln in r.stdout.splitlines() if "pgrep" not in ln and not ln.startswith(me + " ")]
    return bool(rows)


def _nodes(now=None):
    try:
        from sampo import workers
        rows = workers.health()
    except Exception:  # an unreadable health file is unknown, not down
        return None
    # Keep only the count in the digest. A worker can fail a class and still be available.
    return {k: {"ok": bool(v.get("ok")), "classes": workers.ran_classes(k, now, v),  # T-13151: the classes it ran in the last hour
                "recent_failure": bool(workers.red_reason(saved=v.get("last_red"), now=now))}
            for k, v in rows.items() if isinstance(v, dict)} or None


def _inbox(p, now):
    """The backlog's flow line and alarms (T-13175), None when the briefs can't be read."""
    try:
        from sampo import backlog
        r = backlog.report(p, now)
        return {"line": backlog.flow_line(r), "alarm": list(r.get("alarm") or [])}
    except Exception:
        return None


def _try(fn, *args):
    """T-14057: a source that can't be read is unknown (None), never zero: the digest says nothing about it."""
    try:
        return fn(*args)
    except Exception:  # noqa: BLE001 — one unreadable source never costs the tick its other facts
        return None


def _train_cuts(p, now):
    """T-14057: the trains that landed nothing in a row, newest last, read from the land log's train records (a train
    with no lane merged is cut); a train that landed a lane ends the run. Each says what it left out."""
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - CUT_WINDOW_S))
    run = []
    for e in reversed(c.ledger_events(p, ("land_train",), since=since)):  # newest first
        d = e.get("data") or {}
        if "lanes" not in d or d["lanes"]:
            break
        left = len(d.get("left_out") or [])
        run.append(f"{left} lanes left out" if left else "nothing landed")
    return run[::-1]


def _held(briefs):
    """T-14057: the open lanes parked on a stop that needs a fix (a conflict or a refused merge), counted by stop."""
    from sampo import board, lanes
    out = {}
    for b in briefs:
        kind = lanes._stop(b)[0]
        if b.meta.get("lane") and b.status not in c.CLOSED and kind in board.PARKED:
            out[kind] = out.get(kind, 0) + 1
    return out


def _fix_waits(p, now):
    """T-7895: the lanes the hourly note says wait longer than a day for their fix round, as (task, hours)."""
    from sampo import night
    return night.late_fix_waits(p, now)


def _urgent_stalled(p, briefs):
    """T-14057: the urgent lanes with no file change, commit or ledger event for a while, as (task, hours)."""
    from sampo import lanes
    urgent = {b.id for b in briefs if b.meta.get("lane") and b.priority == "urgent" and b.status == "active"}
    return [(t, m / 60) for t, m in sorted(lanes.stalled(p, briefs).items()) if t in urgent]


def _building(briefs, now):
    """T-14057: (orphaned, building) lane counts: an open lane whose builder left it (lanes.orphaned) is orphaned, and
    an active lane whose builder is still there is building (the run's width in parallel)."""
    from sampo import lanes
    busy = lanes._cwds()
    open_ = [b for b in briefs if b.meta.get("lane") and b.status in ("active", "planned")
             and not b.meta.get("builder_returned")]
    gone = {b.id for b in open_ if lanes.orphaned(b, busy, now)}
    return len(gone), sum(1 for b in open_ if b.status == "active" and b.id not in gone)


def _orphan_waits(now):
    """T-14057: the wait loops on this machine that no session is left to read (ideas._reapable_waiter, the sweep's own
    test: hours old, reparented, their session gone). No process table (macOS): None by _try, never zero."""
    from sampo import ideas
    return sum(ideas._reapable_waiter(int(pid), now) for pid in os.listdir(ideas.PROC) if pid.isdigit())


def _oom_kills():
    """T-14057: the kernel's OOM kills in the last hour, from the kernel journal; None when it can't be read."""
    r = subprocess.run(["journalctl", "-k", "--since", "1 hour ago", "--no-pager", "-o", "cat"],
                       capture_output=True, text=True, timeout=10, check=False)
    return sum(bool(OOM_LINE.search(ln)) for ln in r.stdout.splitlines()) if r.returncode == 0 else None


def _tmp_is_tmpfs(path):
    """T-13534: whether `path` is on a tmpfs mount, the kind the measured per-user quota limits (Linux /proc/mounts; no
    other host is read). A /tmp on disk has no such quota, so its share is no reading."""
    try:
        with open("/proc/mounts", encoding="utf-8") as f:
            mounts = [line.split() for line in f]
    except OSError:
        return False
    real = os.path.realpath(path)
    hits = [m for m in mounts if len(m) >= 3 and (real == m[1] or real.startswith(m[1].rstrip("/") + "/"))]
    return bool(hits) and max(hits, key=lambda m: len(m[1]))[2] == "tmpfs"


def _tmp_quota(path):
    """This user's (bytes held, bytes allowed, files held, files allowed) on the tmpfs at `path`, as the kernel counts them
    (Linux 6.6 and newer; 0 allowed: no limit); None where it can't say."""
    import ctypes
    if not sys.platform.startswith("linux"):
        return None
    got = (ctypes.c_uint64 * 9)()  # struct if_dqblk: limits in KiB, then what is held in bytes; its last word is a set of flags
    fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC)
    try:
        if ctypes.CDLL(None, use_errno=True).syscall(443, fd, 0x800007 << 8, os.getuid(), ctypes.byref(got)):  # quotactl_fd, Q_GETQUOTA
            return None
    finally:
        os.close(fd)
    return got[2], got[0] * 1024, got[5], got[3]


def _tmp_share(path):
    """T-13534: the share of a /tmp in memory that is used up, of its space or its files, whichever is nearer its end: this user's
    share of a per-user limit, or everybody's of the whole. None for a /tmp on disk. It was a walk over one folder against a
    limit of 3.6 GB measured once: red at 5 GB on 2026-12-28, where the kernel allows this user 26."""
    if not _tmp_is_tmpfs(path):
        return None
    whole, mine = os.statvfs(path), _tmp_quota(path)
    shares = [1 - whole.f_bavail / whole.f_blocks if whole.f_blocks else 0.0, 1 - whole.f_favail / whole.f_files if whole.f_files else 0.0]
    if mine:
        shares += [held / most for held, most in (mine[:2], mine[2:]) if most]
    return max(shares)


def gather(p, now):
    """The live facts, each None when its source can't be read (the digest never raises on a tick)."""
    try:
        load = os.getloadavg()[0]
    except OSError:
        load = None
    try:
        free = shutil.disk_usage(p.dir).free / 1e9
    except OSError:
        free = None
    briefs = _try(c.load_briefs, p)
    building = _try(_building, briefs, now)  # (orphaned, building) or None
    return {"last_merge": _last_merge(p), "trains_cut": _try(_train_cuts, p, now), "held": _try(_held, briefs), "fix_waits": _try(_fix_waits, p, now),
            "urgent_stalled": _try(_urgent_stalled, p, briefs), "orphans": _try(_orphan_waits, now),
            "orphan_lanes": building and building[0],
            "nodes": _nodes(now), "run_alive": _run_alive(), "parallel": building and building[1], "load": load,
            "ncpu": os.cpu_count(), "disk_free_gb": free, "mem_free_mb": _try(c._mem_available_mb), "oom_kills": _try(_oom_kills), "inbox": _inbox(p, now),
            "tmp_share": _try(_tmp_share, c.gettempdir())}


def _path(p):
    return os.path.join(p.dir, STATE)


def tick(p, now=None):
    """The watchdog pass: gather, compute, write selfstate.json (atomically). Returns {at, items, text}."""
    now = time.time() if now is None else now
    items = compute(gather(p, now), now)
    text = render(items, now)
    got = {"at": now, "items": items, "text": text}
    c.write_atomic(_path(p), json.dumps(got))
    return got


def note(root):
    """The block for a run or a sampo code turn working in `root` (a lane or the main checkout): the same text the
    prompt hook reads, found by the project's root. "" when the root isn't a project."""
    try:
        p = c.find_project(root, create=False)
    except Exception:  # an unreadable root is no digest, never a failed turn
        return ""
    return read(p) if p is not None else ""


def fit(text, cap=CAP_BYTES):
    """T-14596: the block cut to `cap` bytes in whole lines, the last one "(+N more; sampo doctor)" as render does. A
    block render already cut keeps its count: its own tail line is read as the lines it omitted, not as one more line.
    The prompt hook passes the room the note leaves under PROMPT_BUDGET. "" when no whole line fits beside the tail: a
    tail alone says nothing."""
    if len(text.encode("utf-8")) <= cap:
        return text
    lines = text.split("\n")
    omitted = 0
    m = _MORE.fullmatch(lines[-1])
    if m:
        omitted = int(m.group(1))
        lines = lines[:-1]
    total = len(lines) + omitted
    used = 0
    best = ""
    for k in range(1, len(lines) + 1):  # keep the first k lines and say how many are left out
        used += len(lines[k - 1].encode("utf-8")) + 1
        tail = f"(+{total - k} more; sampo doctor)"  # the tail is ASCII
        if used + len(tail) > cap:
            break
        best = "\n".join([*lines[:k], tail])
    return best


def prompt(text, cap):
    """Prefer whole rows. If even the first fact won't fit, keep its fault and remedy without the detail.
    Leave the remaining rows in place for fit() to count, including an earlier omission line."""
    block = fit(text, cap)
    if block == text or "\nRED " in block or "\nok: " in block:
        return block
    lines = text.split("\n")
    if len(lines) < 2 or lines[0] != "Self-state (live; red first):":
        return block
    if lines[1].startswith("RED "):
        fault, _, detail = lines[1].partition(": ")
        _, sep, fix = detail.rpartition(" -> ")
        compact = "Self-state: " + fault + sep + fix
        short = fit("\n".join([compact, *lines[2:]]), cap)
        if short:
            return short
        compact = f"Self-state: {fault} (sampo doctor)"
    elif lines[1].startswith("ok: "):
        compact = "Self-state: ok (sampo doctor)"
    else:
        return block
    return fit("\n".join([compact, *lines[2:]]), cap) or block


def read(p, now=None):
    """The one block the hook and a run turn carry: the stored text, or one line when the file is unreadable or stale.
    T-13806: nothing when no tick ever wrote it (a project no run works): a "not computed yet" line on every prompt
    there told the session nothing, and put two prompt-size budgets on trunk over their caps."""
    now = time.time() if now is None else now
    try:
        with open(_path(p), encoding="utf-8") as f:
            st = json.load(f)
        at = float(st["at"])
    except FileNotFoundError:
        return ""
    except (OSError, ValueError, KeyError, TypeError):
        return "Self-state: unreadable (the run's tick rewrites it; sampo doctor)."
    if now - at > STALE_S:
        return f"Self-state stale: last tick {int((now - at) // 60)} min ago (sampo doctor)."
    return str(st.get("text") or "")
