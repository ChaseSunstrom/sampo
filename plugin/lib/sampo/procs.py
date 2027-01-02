"""T-10429: `sampo procs`: what each long-lived loop (runner, land, verify, pilot) was started with, and which run old code.

A loop calls record(name) once at its start: one JSON file under state/loops/ with {name, pid, ticks, code_id, commit, modules}.
ticks is the pid's start time (core.proc_ticks), so a reused pid never matches; code_id is reach.code_id at the commit the loop
started on; modules are the plugin/lib files it had imported. live() lists the records whose process is gone, not removing them; record() removes them. `sampo procs --stale`
exits 1 when a live loop's code_id is not trunk's, so one command checks a restart. record() never raises: a loop starts without it."""
import json
import os
import sys

from sampo import core as c
from sampo import reach


def loops_dir():
    """state/loops/: one record file per loop process."""
    return os.path.join(c.state_dir(), "loops")


def _root():
    """The checkout whose plugin this process runs (the parent of plugin/)."""
    return os.path.dirname(c.PLUGIN_ROOT)


def _modules(root):
    """The plugin/lib modules this process has imported so far, as paths in the checkout."""
    lib = os.path.join(c.PLUGIN_ROOT, "lib") + os.sep
    files = {os.path.abspath(getattr(m, "__file__", None) or "") for m in list(sys.modules.values())}
    return sorted(os.path.relpath(f, root) for f in files if f.startswith(lib) and f.endswith(".py"))


def record(name, root=None, pid=None, modules=None):
    """Write this loop's record and return it ({} when it can't be written). root is the checkout it runs from, pid the loop's
    (default: this process), modules what it imported (default: everything so far)."""
    try:
        _clear_ended()  # takes away the records of the loops that ended: only a loop's own start does, a read never does
        root = root or _root()
        pid = pid or os.getpid()
        rec = {"name": name, "pid": pid, "ticks": c.proc_ticks(pid), "code_id": reach.code_id(root),
               "commit": c.git_head(root) or "", "modules": _modules(root) if modules is None else sorted(modules)}
        os.makedirs(loops_dir(), exist_ok=True)
        c.write_atomic(os.path.join(c.state_dir(), "loops", f"loop-{name}-{pid}.json"), json.dumps(rec, sort_keys=True))
        return rec
    except Exception:  # no git, a full or read-only state folder: the loop runs on, unrecorded
        return {}


def _read(path):
    """A record file's dict while the process that wrote it lives (the same pid with the same start ticks), else None."""
    try:
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
    except (OSError, ValueError):
        return None
    pid, ticks = (rec.get("pid"), rec.get("ticks")) if isinstance(rec, dict) else (None, None)
    return rec if isinstance(pid, int) and pid > 0 and isinstance(ticks, int) and ticks > 0 and c.proc_ticks(pid) == ticks else None


def _paths():
    """The record files under state/loops/ (none when the folder is missing)."""
    try:
        return [os.path.join(loops_dir(), n) for n in os.listdir(loops_dir()) if n.endswith(".json")]
    except OSError:
        return []


def live():
    """Every record whose loop still runs, by name then pid. A read only lists: a record it cannot see stays (a loop in another
    pid namespace is still running), and record() clears the ended ones."""
    out = [rec for rec in (_read(path) for path in _paths()) if rec]
    return sorted(out, key=lambda r: (str(r.get("name")), r["pid"]))


def _clear_ended():
    """Remove the record files of the loops that no longer run or cannot be read."""
    for path in _paths():
        if _read(path) is None:
            try:
                os.remove(path)
            except OSError:
                pass


def stale(root=None, rows=None):
    """The live records whose code differs from the code at the HEAD of root (default: the checkout this process runs from)."""
    now = reach.code_id(root or _root())
    return [r for r in (live() if rows is None else rows) if r.get("code_id") and r["code_id"] != now]


def cmd_procs(args):
    """sampo procs [--stale] [--json]. Trunk is the main checkout's HEAD: a lane's own HEAD is not."""
    here, rows = _root(), live()
    trunk = c.main_worktree(here) or here
    try:
        old, restart = stale(trunk, rows), reach.restart_loops(trunk, rows)
    except ValueError as e:  # no git, or a checkout it can't read: say so, never "current"
        raise c.PolicyError(f"can't compare the loops with trunk's code: {e}", then="sampo doctor") from None
    if args.json:
        print(json.dumps({"loops": rows, "stale": old, "restart": restart}, indent=2, sort_keys=True))
    else:
        for r in rows:
            mods = restart.get(f"{r['name']} {r['pid']}", []) if r in old else []
            why = f"old code ({r['code_id']}), restart it" if r in old else "trunk's code"
            print(f"{r['name']} pid {r['pid']}: {why}" + (f"; changed since: {', '.join(mods[:5])}"
                                                          + (f" and {len(mods) - 5} more" if len(mods) > 5 else "") if mods else ""))
        if not rows:
            print("no long-lived loop has recorded its start here")
    return 1 if args.stale and old else 0
