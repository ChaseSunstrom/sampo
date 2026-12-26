"""T-5262: fm night runs in the first quiet stretch of a day, not at 02:30. maybe_night(p) is called from night.tick,
so the hourly timer and the Stop sweep both see it. It reads this project's live signals, asks night.evaluate_idle
whether this moment is a due stretch, and starts `fm night` detached at nice 19. A start is one Popen and returns at
once; it never waits. The start is recorded in night_runs.json under a lock first, so two triggers in one stretch
start the night once. cmd_night writes the same file when it runs, so a run another trigger started counts as the run."""
import fcntl
import json
import os
import sys
import time

from sampo import core as c
from sampo.core import subprocess  # lazy (T-2023): the prompt hook imports this module

RUNS = "night_runs.json"  # {start, end, ok, by}: the newest night's record, written by every trigger and by cmd_night
PROMPT = "prompt.json"  # {at}: the newest prompt this project's hooks saw (written at most once a minute)
PROMPT_EVERY_S = 60
NIGHT_USD = 2.0  # the same default as the 02:30 clock had: fm night --max-usd


def every_h():
    """The interval between nights in hours: night.NIGHT_EVERY_H, or FOREMAN_NIGHT_EVERY_H (a number above zero)."""
    from sampo import night
    try:
        value = float(os.environ.get("FOREMAN_NIGHT_EVERY_H") or night.NIGHT_EVERY_H)
    except ValueError:
        return night.NIGHT_EVERY_H
    return value if value > 0 else night.NIGHT_EVERY_H


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _write(path, data):
    c.write_atomic(path, json.dumps(data, sort_keys=True) + "\n")


def touch_prompt(p, when=None):
    """Called by the prompt hook: this project's last prompt. Writes at most once a minute, and never raises."""
    when = time.time() if when is None else when
    path = os.path.join(p.dir, PROMPT)
    try:
        if when - float(_read(path).get("at") or 0) >= PROMPT_EVERY_S:
            _write(path, {"at": when})
    except (OSError, TypeError, ValueError):
        pass


def record(p, start, end=None, ok=None, by="cmd"):
    """Writes this project's newest night run (cmd_night calls it at the end of every run)."""
    path = os.path.join(p.dir, RUNS)
    _write(path, {"start": start, "end": end, "ok": ok, "by": by})


def _nice19():
    """preexec_fn for the detached night: idle priority, so a night never slows the session beside it."""
    try:
        os.nice(19)
    except OSError:
        pass


def _boot():
    try:
        with open("/proc/uptime", encoding="utf-8") as f:
            return time.time() - float(f.read().split()[0])
    except (OSError, ValueError, IndexError):
        return None  # unknown: evaluate_idle reads an unknown boot as no night


def _night_running(p):
    """True while a fm night holds its lock (cmd_night takes night.lock for the whole run)."""
    try:
        fd = open(os.path.join(p.dir, "night.lock"), "w", opener=c.lock_opener)  # noqa: SIM115 - held only for the probe
    except OSError:
        return False
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(fd, fcntl.LOCK_UN)
        return False
    except BlockingIOError:
        return True
    finally:
        fd.close()


def _installed(p, meta):
    """T-6790: require the recorded installation and both tick files for this project and Sampo home."""
    from sampo import serve
    stamp = meta.get("night_units")
    if not isinstance(stamp, dict) or stamp.get("home") != c.foreman_home():
        return False
    names = stamp.get("units")
    if names == [] and stamp.get("cron") is True:  # night install on a host without systemd: the user's crontab line ticks
        return True
    required = [f"foreman-tick-{p.slug}.{ext}" for ext in ("timer", "service")]
    return isinstance(names, list) and all(name in names and os.path.isfile(os.path.join(serve.unit_dir(), name))
                                           for name in required)


def live(p, now):
    """The snapshot night.evaluate_idle reads, for this moment. A signal that cannot be read is None (unknown)."""
    from sampo import budget
    from sampo import train
    meta = c.read_meta(p)
    if not _installed(p, meta):
        return {"authorized": False}
    try:
        load = os.getloadavg()[0] / (os.cpu_count() or 1)
    except (OSError, AttributeError):
        load = None
    prompt = _read(os.path.join(p.dir, PROMPT)).get("at")
    start = _read(os.path.join(p.dir, RUNS)).get("start")
    paused = bool(c.project_hold(p) or c.panicked())
    return {"at": now, "boot": _boot(), "last_prompt": prompt, "last_start": start, "load_per_core": load,
            "authorized": True,
            "paused": paused, "sensitive": bool(meta.get("sensitive")),
            "budget_ok": budget.usage_high(p) is None, "running": _night_running(p),
            "landing": bool(train.landing(p)), "typing": c.typed_refuse() is not None}


def in_use(p, since, now=None):
    """Why a background job on this machine should stop now, or "": a pause; a prompt in any project since the job started or in
    the last night.IDLE_MIN minutes; an app the user named (sampo cpu when) running; the machine loaded or short of memory. A
    long job asks this between its steps: the night only looked once, before it started the job."""
    from sampo import cpu, doctor, night
    now = time.time() if now is None else now
    if why := night._hold_reason(p):
        return why
    projects = os.path.dirname(p.dir)
    for slug in os.listdir(projects):
        at = _read(os.path.join(projects, slug, PROMPT)).get("at")
        if type(at) in (int, float) and at <= now and (at >= since or now - at < night.IDLE_MIN * 60):
            return "a session of yours is in use"
    rules = cpu._app_state()[2].get("rules")
    rules = [r for r in rules if isinstance(r, dict) and all(r.get(n) for n in ("name", "match", "pct"))] if isinstance(rules, list) else []
    try:
        names = cpu.app_scan(rules)[2] if rules else []
    except OSError:
        names = []  # /proc can't be read: the load below still speaks
    if names:
        return f"{c.fit(c.plain(str(names[0])), 60)} is running"
    return doctor.busy() or c.host_strain(memory=True) or ""


def maybe_night(p, now=None, row=None, popen=None):
    """Start a due night detached, once per stretch. Returns 'started', or why it did not start (the evaluate_idle
    reason, or 'another trigger')."""
    from sampo import night
    now = time.time() if now is None else now
    from_live = row is None
    if from_live:
        row = live(p, now)
    if row.get("authorized") is not True:
        return "authorized"
    lock = open(os.path.join(p.dir, "idle.lock"), "w", opener=c.lock_opener)  # two triggers at once: the second one finds it taken
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.close()
        return "another trigger"
    try:
        row = dict(row, last_start=_read(os.path.join(p.dir, RUNS)).get("start", row.get("last_start")))
        verdict = next(iter(night.evaluate_idle([row], every_h=every_h())))
        if not verdict["eligible"]:
            return verdict["reason"]
        # A tool call refreshes its session marker at most once a minute (hooks._touch_seen).
        # Look only on a due night, including the extra minute, before spending the interval.
        if from_live and c.other_live_session("", night.IDLE_MIN + 1, slug=p.slug):
            return "recent tool activity"
        record(p, now, None, None, by="idle")  # the stretch is taken before the child starts: no second start
        cmd = [sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "night", "--max-usd", f"{NIGHT_USD:g}"]
        try:
            (popen or subprocess.Popen)(
                cmd, cwd=p.root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True, preexec_fn=_nice19)
        except OSError as e:
            record(p, now, now, False, by="idle")
            return f"start failed: {e}"
        return "started"
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()
