"""T-10710: a builder whose same test goes red a second time is told the debugging core, once, in its own session.

Free until a repeat red: a red is a test-looking Bash command whose output names a failure, and only a builder's session
is looked at. Each red is one count per failing test (or per command, when the output names none) in a small file per
session under the state dir, written only on a red. The core is the four things a repeat red needs and a first fix often
skips: the ranked causes with the cheapest probe first, the other places the cause sits, what else the fix changes, and
the callers' tests."""
import hashlib
import json
import os
import re
import time

from sampo import core as c

CORE = ("Debugging core: this test has gone red twice. Before the next edit: (1) rank the likely causes and take the "
        "cheapest probe first (a print, a grep, one test run), not the fix you already tried; (2) find where else the "
        "cause sits: grep the pattern repo-wide and read each hit; (3) list what else your fix changes: its callers, its "
        "data, its output; (4) run those callers' tests, not only this one.")

TEST_CMD = re.compile(r"\b(?:pytest|unittest|run\.py|npm (?:run )?test|cargo test|go test|jest|vitest|rspec|make test)\b")
RED = re.compile(r"^FAIL\b|^FAILED\b|^ERROR: |\bFAILED\b|\bAssertionError\b|\bTraceback \(most recent call last\)"
                 r"|\b[1-9]\d* failed\b|\bfailures?=[1-9]", re.M)
NAMES = re.compile(r"^(?:FAIL|ERROR): (\S+)|^FAILED (\S+)|^\s*(?:✗|✘) (\S+)", re.M)


def failing(text):
    """The failing tests the output names, sorted and unique (unittest's FAIL:/ERROR: lines, pytest's FAILED lines)."""
    got = set()
    for m in NAMES.finditer(str(text or "")[:200000]):
        got.add(next(g for g in m.groups() if g))
    return sorted(got)


def signature(command, text):
    """What makes two reds the same one: the failing tests' names, or the command when the output names none."""
    names = failing(text)
    if names:
        return "|".join(names)[:500]
    return "cmd:" + hashlib.sha1(" ".join(str(command or "").split())[:500].encode()).hexdigest()[:16]


def _path(session):
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", str(session))[:120]
    return os.path.join(c.state_dir(), "debugcore", safe + ".json")


def _load(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return {"reds": dict(data.get("reds") or {}), "told": list(data.get("told") or [])}
    except (OSError, ValueError):
        pass
    return {"reds": {}, "told": []}


def note(session, command, text, failed=False):
    """The debugging core when this red is a builder's second red of the same test in this session, and it has not been
    given yet; else None. failed: the call itself failed (its exit said so). Never raises for a session with no id."""
    if not session or not TEST_CMD.search(str(command or "")):
        return None
    if not (failed or RED.search(str(text or "")[:200000])):
        return None
    sig = signature(command, text)
    path = _path(session)
    st = _load(path)
    st["reds"][sig] = st["reds"].get(sig, 0) + 1
    first_repeat = st["reds"][sig] >= 2 and sig not in st["told"]
    if first_repeat:
        st["told"].append(sig)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.write_atomic(path, json.dumps(st, sort_keys=True) + "\n")
    return CORE if first_repeat else None


def effect(days):
    """{told, again}: the repeat reds the core was given for in the builder sessions whose last red is within `days`, and
    how many of those went red once more after it. Every repeat red gets the core, so there is no untreated group to set
    beside it: a share that stays high says the core does not help."""
    told, again, since = 0, 0, time.time() - days * 86400
    try:
        files = [e.path for e in os.scandir(os.path.dirname(_path("x"))) if e.name.endswith(".json")
                 and e.stat(follow_symlinks=False).st_mtime >= since]
    except OSError:
        return {"told": 0, "again": 0}
    for path in files:
        st = _load(path)
        told += len(st["told"])
        again += sum(1 for sig in st["told"] if isinstance(st["reds"].get(sig), int) and st["reds"][sig] > 2)
    return {"told": told, "again": again}
