"""Read the runner's bounded history without treating a past flake as a pass (T-4275)."""
import json
import os
import re
import stat
import time

FLAKY_DAYS = 7
_MAX_BYTES = 1024 * 1024  # note_event retains at most 500 entries. Bound damage from a corrupt cache.


def _lines(path):
    try:
        if not stat.S_ISREG(os.lstat(path).st_mode):
            return []
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        with os.fdopen(os.open(path, flags), "rb") as f:
            st = os.fstat(f.fileno())
            if not stat.S_ISREG(st.st_mode):
                return []
            if st.st_size > _MAX_BYTES:
                f.seek(-_MAX_BYTES, os.SEEK_END)
                f.readline(_MAX_BYTES)  # discard any partial line
            return f.read(_MAX_BYTES).splitlines()
    except OSError:
        return []


def flaky_queue(path, days=FLAKY_DAYS, now=None):
    """(class, count, load at latest flake) sorted by frequency and name. Ignore torn or untrusted rows."""
    now = time.time() if now is None else now
    seen = {}
    for line in _lines(path):
        try:
            row = json.loads(line.decode("utf-8"))
        except (ValueError, RecursionError):
            continue
        if not isinstance(row, dict) or row.get("kind") != "flake":
            continue
        cid, at, load = row.get("class"), row.get("at"), row.get("load")
        if not isinstance(cid, str) or len(cid) > 300 or not re.fullmatch(r"\w+(?:\.\w+)+", cid):
            continue
        if type(at) not in (int, float) or not now - 86400 * days <= at <= now:
            continue
        if type(load) not in (int, float) or not 0 <= load < 1e9:
            load = None
        count, latest, last_load = seen.get(cid, (0, at, load))
        seen[cid] = count + 1, max(at, latest), load if at >= latest else last_load
    return sorted(((cid, n, load) for cid, (n, _, load) in seen.items()), key=lambda x: (-x[1], x[0]))


def flaky_note(path, days=FLAKY_DAYS, now=None, top=3):
    """One summary line for the end of a cached test run."""
    queue = flaky_queue(path, days, now)
    if not queue:
        return ""
    items = []
    for cid, count, load in queue[:top]:
        shown = "?" if load is None else f"{load:.1f}"
        items.append(f"{cid} ({count} flake{'s' if count != 1 else ''}, load {shown})")
    more = f" and {len(queue) - top} more" if len(queue) > top else ""
    return f"run.py: flaky in the last {days} days: {', '.join(items)}{more}\n"
