"""Aggregate process starts by executable family without keeping arguments or environment."""
import atexit
import json
import os
import sys

KINDS = ("git", "python", "fm", "hook", "bwrap", "other")
counts = dict.fromkeys(KINDS, 0)


def kind(executable, argv):
    name = os.path.basename(os.fsdecode(executable))
    if name.startswith("python"):
        if isinstance(argv, (tuple, list)) and len(argv) > 1:
            return script_kind(os.fsdecode(argv[1])) or "python"
        return "python"
    return script_kind(os.fsdecode(executable)) or (name if name in ("git", "bwrap") else "other")


def script_kind(path):
    if os.path.basename(path) in ("fm", "sampo", "fm_trusting.py"):
        return "fm"
    if "/hooks/" in path or os.path.basename(path) in ("hook.py", "hook_trusting.py"):
        return "hook"


def audit(event, args):
    if event not in ("subprocess.Popen", "os.posix_spawn", "os.fork", "os.exec", "os.system"):
        return
    try:
        if event != "subprocess.Popen" and sys._getframe(1).f_globals.get("__name__") == "subprocess":
            return  # Popen already counted its underlying posix_spawn
        key = "other" if event in ("os.fork", "os.system") else kind(*args[:2])
        counts[key] += 1
    except Exception:
        pass  # no audit event should ever change the operation being measured


def start(path):
    pid = os.getpid()

    def save():
        if os.getpid() != pid:
            return
        try:
            with open(path, "x") as f:
                json.dump(counts, f)
        except (OSError, ValueError):
            pass

    atexit.register(save)
    sys.addaudithook(audit)


def collect(script, path):
    """Bring the shared fork server's work back to just the requesting class."""
    counts[script_kind(script) or "python"] += 1
    try:
        with open(path) as f:
            child = json.load(f)
        for key in KINDS:
            counts[key] += int(child[key])
    except (OSError, KeyError, TypeError, ValueError):
        pass
