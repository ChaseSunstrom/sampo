"""fm serve / fm run: Sampo working without a terminal open.

fm serve runs Claude Code Remote Control in a repo as a systemd user unit, so requests sent from claude.ai/code or
the Claude app keep getting worked (the project is put in full autonomy with drive on). Remote Control needs no TTY;
its output (which includes the session URL) is discarded, errors go to the journal. Restart=always with a
start-limit breaker keeps it up without hammering a login or usage problem, and a restart reconnects its sessions.

fm run works the queue in fresh `claude -p` sessions, one task per session (drive is scoped to it through
FOREMAN_DRIVE_TASK), so a long queue never runs in one ever-growing context.
"""
import bisect
import contextlib
import errno
import fcntl
import functools
import glob
import io
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import threading
import time
import uuid

from sampo import accounts
from sampo import bigjoin
from sampo import blocked as sblocked
from sampo import core as c
from sampo import problems
from sampo import watchdog

ORPHAN_EVERY_S = 7200  # T-13762: share the diagnostic reading between runner restarts
ORPHAN_RETRY_S = 300  # avoid repeating a failed or interrupted Git walk on every short run
MARK = "# Managed by Sampo (fm serve); `fm serve stop` removes it"
HOME_TAG = "# foreman-home: "  # which Foreman install owns the unit (another install's units are left alone)
SESSIONS_PER_TASK = 3  # fresh sessions fm run gives one task before it stops
RESTART = {"burst": 5, "window_s": 600, "delay_s": 30}  # a login/usage failure stops after 5 tries, not forever
RUN_LOG_MAX = 1_000_000  # bytes; the run log rotates to .1 past this
# T-7195: the project lock wait in sampo run. A land holds that lock for seconds at a time; at the 5 s default one busy
# lock raised out of the pool, whose cleanup stopped every live builder (10 at 00:22 on 2026-11-27). 300 s is the cap:
# a wedged holder still ends the wait, so the runner never hangs silently on it
RUN_LOCK_WAIT_S = 300.0
RUN_LOCK_TRIES = 3  # T-7195: split the runner lock budget across attempts, never multiply it
# Claude Code's own usage-limit wording, matched on the last line a failed session printed
USAGE_LIMIT = accounts.USAGE_LIMIT  # T-6403: one pattern for the serve loop and the headless children
WAIT_FIRST, WAIT_STEP_MAX = 300, 3600  # seconds; a usage-limit wait doubles per hit in a row, capped per wait
FAILS_MAX = 2  # T-0434: failed sessions (fm run) or jobs (fm night) in a row before the breaker stops; never a retry
BEAT_SLACK = 600  # seconds past a heartbeat's expected next beat before fm doctor calls it stale


def unit_dir():
    home = os.environ.get("HOME") if "HOME" in os.environ else os.path.expanduser("~")
    base = os.environ.get("XDG_CONFIG_HOME") or (os.path.join(home, ".config") if home else "")
    if not os.path.isabs(base):  # T-9443: expanduser turns an empty HOME into "/": the units would land at the root
        raise c.PolicyError("systemd user units need XDG_CONFIG_HOME or HOME to be an absolute folder; neither is set")
    return os.path.join(base, "systemd", "user")


def unit_name(slug):
    return f"foreman-serve-{slug}.service"


def trusted(root):
    """Claude Code's workspace trust for this repo root (Remote Control exits on an untrusted folder). Checked on the
    root itself: a trusted parent folder doesn't carry over into a separate repo."""
    try:
        with open(os.path.join(os.path.expanduser("~"), ".claude.json")) as f:
            projects = json.load(f).get("projects") or {}
    except (OSError, ValueError, AttributeError):
        return False
    return any(isinstance(v, dict) and v.get("hasTrustDialogAccepted") and os.path.realpath(k) == os.path.realpath(root)
               for k, v in projects.items())


def _arg(s):
    """One systemd command-line word: plain when safe, else quoted; % and $ never expand."""
    if re.fullmatch(r"[\w@+=:,./-]+", s):
        return s
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%").replace("$", "$$") + '"'


def unit_text(p, mode):
    if re.search(r"[\x00-\x1f]", p.root + c.foreman_home()):  # a newline would end its line and start a new unit directive (T-8411: the Sampo home too)
        raise c.PolicyError(f"fm serve can't run in a path with control characters: {p.root!r} or the Sampo home")
    name = re.sub(r"[^\w .()-]", "", os.path.basename(p.root)) + " (sampo)"
    # env finds claude on the unit's PATH at every start, so a reinstall elsewhere doesn't strand the unit
    rc = [shutil.which("env") or "/usr/bin/env", "claude", "remote-control", "--name", name, "--spawn", "same-dir"]
    rc += ["--permission-mode", mode] if mode else []
    return "\n".join([
        MARK, f"{HOME_TAG}{c.foreman_home()}", "[Unit]", f"Description=Sampo serve: Claude Code Remote Control in {p.root.replace('%', '%%')}",
        f"StartLimitIntervalSec={RESTART['window_s']}", f"StartLimitBurst={RESTART['burst']}", "",
        "[Service]", "Type=simple", f"WorkingDirectory={p.root.replace('%', '%%')}",
        f'Environment="PATH={_path_env(p.root)}"',  # the session's tools (git, fm, language toolchains) as in your shell
        "ExecStart=" + " ".join(map(_arg, rc)),
        "StandardOutput=null", "StandardError=journal",
        "Restart=always", f"RestartSec={RESTART['delay_s']}", "",
        "[Install]", "WantedBy=default.target", ""])


def _work_folders():
    """GR-1: every folder agents work in: each known project's root and its lanes, and the repository this shell stands in."""
    roots = [p.root for p, _ in c.all_projects()] + [r for r in (c.git_root(os.getcwd()),) if r]
    roots += [m for m in (c.main_worktree(r) for r in roots[-1:]) if m]
    return [x for r in dict.fromkeys(roots) for x in (r, r + ".lanes")]


def unit_path(root=None):
    """T-9443: this shell's PATH as a unit gets it, one filter shared with night.units: absolute folders only, no control
    character, and no folder inside the project root (a repo's own bin, direnv's PATH_add, would run its code at every
    start, T-7051). Only absolute folders: an empty or relative entry (., bin) would resolve against the unit's
    WorkingDirectory, the project root, so a cloned repo's ./fm or ./git would run at every start (T-7822 adversary review).
    With no root the unit is the machine's (the supervisor): no folder of any known project (GR-1)."""
    # trailing sep: a sibling "repo2" is not inside "repo"
    tops = tuple(os.path.join(os.path.realpath(r), "") for r in ([root] if root else _work_folders()))

    def inside(d):
        return os.path.join(os.path.realpath(d), "").startswith(tops)

    return ":".join(d for d in os.environ.get("PATH", "").split(":")
                    if os.path.isabs(d) and not re.search(r"[\x00-\x1f]", d) and not inside(d))


def _path_env(root=None):
    """This shell's PATH for a unit's Environment= line (unit_path), with \\ and \" and % escaped for systemd."""
    return unit_path(root).replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%")


def _systemctl(*args, check=True, feature="fm serve", timeout=60):
    """systemctl --user ARGS. check=False is best effort: with no systemctl to run (macOS, a container) it answers as a
    failed call (127, nothing printed) instead of raising, so status, off and uninstall still finish (T-7822 edge review).
    T-9443: a timeout answers 124 ('timed out'), not the missing-systemctl 127; feature names the caller in the error (T-7977)."""
    try:
        r = subprocess.run(["systemctl", "--user", *args], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        if not check:
            return subprocess.CompletedProcess(["systemctl", "--user", *args], 124, "", f"systemctl timed out: {e}")
        raise c.PolicyError(f"{feature} needs systemd --user: systemctl timed out")
    except (OSError, subprocess.SubprocessError) as e:
        if not check:
            return subprocess.CompletedProcess(["systemctl", "--user", *args], 127, "", str(e))
        raise c.PolicyError(f"{feature} needs systemd --user: {e}")
    if check and r.returncode != 0:
        raise c.PolicyError(f"systemctl --user {' '.join(args)} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return r


_HELD_TIMER = re.compile(r"(?:foreman|sampo)-(?:tick|night|supervise)\b")  # their jobs refuse to start under a pause (night.tick, cmd_run)
ARMED_WAIT_S = 5  # `sampo pause` answers whether the machine is paused: a hung user bus must not hold that back


def armed_line(paused=False):
    """K50 (T-14453): one line on what runs here unattended, from systemd's own record: the Sampo services that run, the timers
    that are armed, and the dead ones (failed, or enabled and not running); "" when no unit is installed. paused: a timer whose
    job the pause refuses is held; a running service is not (only pause --now stops one). A unit that is switched off is left
    out; a service that a timer starts is judged by its timer unless its last run failed."""
    from sampo import night
    folder = night._unit_dir_or_none()
    names = sorted(f for f in (os.listdir(folder) if folder and os.path.isdir(folder) else ())
                   if f.startswith(("sampo-", "foreman-")) and f.endswith((".service", ".timer")))
    if not names:
        return ""
    r = _systemctl("show", "-p", "Id,ActiveState,UnitFileState", "--", *names, check=False, timeout=ARMED_WAIT_S)
    rows =[dict(x.split("=", 1) for x in block.splitlines() if "=" in x) for block in r.stdout.split("\n\n") if block.strip()]
    if r.returncode or not rows:
        return "What runs unattended: systemctl --user cannot be read, so Sampo cannot tell what is armed."
    timed = {n[:-len(".timer")] for n in names if n.endswith(".timer")}
    live, dead = {"running": [], "holding": [], "armed": []}, []
    for row in rows:
        name, _, kind = row.get("Id", "").rpartition(".")
        state, enabled = row.get("ActiveState"), row.get("UnitFileState") == "enabled"
        if state == "failed":
            dead.append(f"{name} (failed)")
        elif kind == "service" and name in timed:
            continue
        elif state in ("active", "activating", "reloading"):
            live["running" if kind == "service" else "holding" if paused and _HELD_TIMER.match(name) else "armed"].append(name)
        elif enabled:
            dead.append(f"{name} (enabled, not running)")
    said = [f"{word}: {c.joinmore(units, 8)}" for word, units in live.items() if units]
    if dead:
        said.append(f"dead: {c.joinmore(dead, 8)} (systemctl --user status NAME says why)")
    return f"What runs unattended: {'; '.join(said)}." if said else "What runs unattended: every Sampo unit is switched off."


def _disable_now(name):
    """T-9443: stop and disable a unit. Returns the line saying what became of it: stopped, or removed while systemd could
    not be asked (no user bus under cron or sudo, a hung call), so it may still run. With no systemctl (127) nothing runs it."""
    r = _systemctl("disable", "--now", name, check=False)
    if r.returncode not in (0, 127):  # its file is gone, or it was never enabled: disable refuses it, a plain stop does not
        r = _systemctl("stop", name, check=False)
    if r.returncode in (0, 127):
        return f"stopped and removed {name}"
    why = (r.stderr.strip().splitlines() or [f"exit {r.returncode}"])[0][:160]
    return (f"removed {name}, but systemd could not be asked to stop it ({why}): it may still run. From a login shell: "
            f"systemctl --user stop {name}")


def _fragment(name, default):
    """Where systemd loaded this unit from (its XDG_CONFIG_HOME may differ from this shell's), else default."""
    frag = _systemctl("show", "-p", "FragmentPath", "--value", name, check=False).stdout.strip()
    return frag if frag and os.path.isfile(frag) else default


def _unit_file_ok(path, name):
    """SECURITY (T-12681): the path units() may act on for a unit file named NAME, or None. It is named for the unit and
    sits in a systemd user unit directory: unit_dir(), or another XDG config home's systemd/user, which systemd loads units
    from (any such file is already code the user's systemd runs). systemd's FragmentPath is not trusted as a removal
    target. The directory is resolved here, so the path returned is the one checked, with no '..' or symlink left."""
    if os.path.basename(path) != name:
        return None
    d = os.path.realpath(os.path.dirname(path))
    in_systemd_user = os.path.basename(d) == "user" and os.path.basename(os.path.dirname(d)) == "systemd"
    if d == os.path.realpath(unit_dir()) or in_systemd_user:
        return os.path.join(d, name)
    return None


def _listed(pattern):
    """The unit file names systemd lists for this glob: [] when it can't be asked (no systemctl, a failed call)."""
    listed = _systemctl("list-unit-files", "--no-legend", "--plain", pattern, check=False)
    return [line.split()[0] for line in listed.stdout.splitlines() if line.split()] if listed.returncode == 0 else []


def units(ask_systemd=False):
    """{slug: unit path} for the units fm serve wrote. ask_systemd (fm uninstall) also takes the ones systemd has loaded
    from elsewhere (written under another XDG_CONFIG_HOME): the same lookup as the run units' (f-7175a229)."""
    out = {}
    d = unit_dir()
    here = set(os.listdir(d)) if os.path.isdir(d) else set()
    for f in sorted(here | set(_listed("foreman-serve-*.service") if ask_systemd else [])):
        m = re.fullmatch(r"foreman-serve-(.+)\.service", f)
        path = _unit_file_ok(os.path.join(d, f) if f in here else _fragment(f, os.path.join(d, f)), f)
        if not path:
            continue
        text = _read(path) or ""
        if m and MARK in text and f"\n{HOME_TAG}{c.foreman_home()}\n" in text:
            out[m.group(1)] = path
    return out


def _read(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return None


def _run_active(p):
    """True while a run holds run.lock: _run_live's one probe (T-13936), whose lock is shared, so two readers at once never
    take each other for a run. An unreadable state dir is no run (T-10426)."""
    return _run_live(p)


def _check_session_launch(env=None):
    """Remote Control and queue sessions both launch agent CLIs. A direct local planner or code handoff does neither."""
    from sampo import ideas
    if ideas.local_only_child(env):
        raise c.PolicyError("local-only mode forbids agent sessions. Use sampo code --model with a local profile")


def start(p, mode=None):
    c.refuse_if_paused(p)
    _check_session_launch()
    if _run_active(p):
        raise c.PolicyError(f"fm run is working {p.slug}'s queue; a second writer would collide. Let it finish first")
    if not trusted(p.root):
        raise c.PolicyError(f"Claude Code hasn't trusted {p.root} yet and Remote Control refuses untrusted folders: "
                            f"open claude there once and accept the trust dialog, then run fm serve again")
    meta = c.read_meta(p)
    mode = mode or ("default" if meta.get("sensitive") else None)
    os.makedirs(unit_dir(), exist_ok=True)
    c.write_atomic(os.path.join(unit_dir(), unit_name(p.slug)), unit_text(p, mode))
    _systemctl("daemon-reload")
    _systemctl("enable", "--now", unit_name(p.slug))
    lingering = _linger_on()
    with c.lock(p.dir):
        meta = c.read_meta(p)
        prev = meta.get("serve") or {"prev_autonomy": meta.get("autonomy", c.project_autonomy({})),  # T-4519: the profile's
                                     "prev_drive": meta.get("drive", True)}
        meta.update(autonomy="full", drive=True, serve=dict(prev, unit=unit_name(p.slug), mode=mode, started=c.now()))
        c.write_meta(p, meta)
        c.log_event(p, "serve_start", data={"unit": unit_name(p.slug), "mode": mode, "linger": lingering})
        c.regen_views(p)
    return lingering


def _linger_on():
    """T-9443: linger is on, or turned on now: the check fm serve's and fm run --service's starts share."""
    return _linger() or (_loginctl("enable-linger") is not None and _linger())


def _linger_note(lingering, what):
    """T-9443: the linger line both starts print; what names the units that stop at logout without it."""
    return ("It survives logout and reboot (linger is on).\n" if lingering else
            f"Warning: linger is off and couldn't be turned on, so {what} stop when you log out; an admin can run "
            f"`loginctl enable-linger {os.environ.get('USER') or os.getuid()}`.\n")


def _loginctl(*args):
    try:
        r = subprocess.run(["loginctl", *args], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def _linger():
    """Whether this user's systemd instance (and so the unit) outlives their last login session."""
    user = os.environ.get("USER") or str(os.getuid())
    return _loginctl("show-user", user, "-p", "Linger", "--value") == "yes"


def stop(slug, ask_systemd=False):
    """Stop and remove one unit and put the project's autonomy and drive back. Returns what it did."""
    done = []  # settings back first: a caller inside the unit stops with it (T-1821)
    p = c.project_by_slug(slug)
    if p:
        with c.lock(p.dir):
            meta = c.read_meta(p)
            prev = meta.pop("serve", None)
            if prev:
                meta.update(autonomy=prev.get("prev_autonomy", "standard"), drive=prev.get("prev_drive", True))
                c.write_meta(p, meta)
                c.log_event(p, "serve_stop", data={"unit": unit_name(slug)})
                c.regen_views(p)
                done.append(f"{slug}: autonomy {meta['autonomy']}, drive {'on' if meta['drive'] else 'off'} again")
    path = units(ask_systemd).get(slug)
    if path:
        said = _disable_now(unit_name(slug))
        os.remove(path)
        _systemctl("daemon-reload", check=False)
        done.append(said)
    return done


def stop_all(ask_systemd=False):
    return [line for slug in units(ask_systemd) for line in stop(slug, ask_systemd)]


def _stop_builders(own=False):
    """panic_stop's part for the headless builders: each runs in a user scope of its own, which no unit's stop reaches.
    lanes._headless_spawn gives a builder that scope only where this function is there to end it."""
    from sampo import lanes
    return lanes.stop_builders(own)


def panic_stop():
    """T-1821: fm pause --now stops what runs, not only what would start: every fm session runner (its process group),
    every fm serve unit, every headless builder and every lease; a running fm run (fm night runs it) stops its session
    within 2 s. Interactive Claude Code sessions and subagents finish their turn. Locks are flocks: they free as their
    holders exit. The caller may sit inside what it stops (an fm session's agent, a fm serve unit, a builder): everything
    else first, then the record, its own unit, its own builder and its own session last. One failed stop doesn't end the
    sweep: it lands in the record's errors."""
    from sampo import bus
    from sampo import session
    sessions = [m for m in session.sessions() if m.get("status") in ("starting", "running")]
    pgid = os.getpgid(0)
    own = re.search(r"foreman-(serve|run)-(.+?)\.service", _read("/proc/self/cgroup") or "")
    own_serve = own.group(2) if own and own.group(1) == "serve" else None
    own_run = own.group(2) if own and own.group(1) == "run" else None
    errors = []
    try:
        slugs, runs = sorted(units()), sorted(run_units(ask_systemd=True))  # T-7977: a run unit systemd loaded from elsewhere stops too
    except Exception as e:  # noqa: BLE001 - T-1821 review: a unit lookup that fails (HOME unset, a hung systemd) still stops the sessions
        slugs, runs = [], []
        errors.append(f"units: {e}")
    rec = {"at": c.now(), "sessions": [m["id"] for m in sessions], "serve": slugs, "run": runs}

    def safe(fn, arg):
        try:
            fn(arg)
        except Exception as e:  # noqa: BLE001 — the next stop still runs
            errors.append(f"{arg}: {e}")
    for m in sessions:
        if m.get("pid") != pgid:
            safe(session.stop, m["id"])
    for slug in slugs:
        if slug != own_serve:
            safe(stop, slug)
    for slug in runs:  # T-7051: a queue runner stops now; its unit stays enabled, so the next reboot brings it back
        if slug != own_run:
            safe(_run_stop, slug)
    safe(lambda _: rec.__setitem__("builders", _stop_builders()), "builders")  # after the runners, which start them
    with c.lock(bus._dir()):
        rec["leases"] = len(bus._leases())
        bus._write_leases({})
    if errors:
        rec["errors"] = errors
    c.append_line(os.path.join(c.state_dir(), "stops.jsonl"), json.dumps(rec) + "\n")
    if own_serve in slugs:
        safe(stop, own_serve)
    if own_run in runs:
        safe(_run_stop, own_run)
    # T-6046: after its unit: a builder with no scope of its own sits in that unit, and its end is this process's too, so
    # the unit would stay. Before its session, whose stop ends only that group
    safe(lambda _: _stop_builders(own=True), "own builder")
    for m in sessions:  # last: our own group's stop (T-1821) signals this process too, so nothing may follow it
        if m.get("pid") == pgid:
            safe(lambda sid: session.stop(sid, own_group=True), m["id"])
    return rec


def states():
    """{slug: systemd state} for this install's fm serve units."""
    return {slug: _systemctl("is-active", unit_name(slug), check=False).stdout.strip() or "unknown" for slug in units()}


def status_rows():
    """T-0328: each fm serve unit as data (the desktop app's Remote Control panel): its project, state, folder, work
    and, when it isn't running, the last log lines (session URLs removed)."""
    rows = []
    for slug, path in units().items():
        state = _systemctl("is-active", unit_name(slug), check=False).stdout.strip() or "unknown"
        enabled = _systemctl("is-enabled", unit_name(slug), check=False).stdout.strip() or "unknown"  # T-8408: as well as active
        root = re.search(r"^WorkingDirectory=(.*)$", _read(path) or "", re.M)
        p = c.project_by_slug(slug)
        sd = c.state_dict(p) if p else None
        row = {"project": slug, "unit": unit_name(slug), "state": state, "enabled": enabled,
               "root": root.group(1).replace("%%", "%") if root else None,
               "active": sd["active"]["id"] if sd and sd["active"] else None, "queue": len(sd["queue"]) if sd else 0,
               "serve_mode": bool(p and c.read_meta(p).get("serve")), "log": [],
               "gating_line": c.gating_line(sd.get("gating") or []) if sd else None}  # T-10417: the status's Gating line
        if state != "active":
            try:
                log = subprocess.run(["journalctl", "--user", "-u", unit_name(slug), "-n", "3", "--no-pager", "-o",
                                      "cat"], capture_output=True, text=True, timeout=30).stdout.strip()
            except (OSError, subprocess.SubprocessError):
                log = ""
            row["log"] = re.sub(r"https?://\S+", "<url>", c.redact(log)).splitlines()[-3:]  # never the session URL
        row["blocking"] = _blocking(slug)  # T-10412: the run's newest request-to-start row, None when it wrote none
        rows.append(row)
    return rows


def _blocking_text(b):
    """T-10412: the request-to-start line for one unit's _blocking dict."""
    def n(v):
        return "?" if v is None else str(v)
    top = f"{b['class']} ({b['n']}) at {b['class_t']}" if b["class"] else "none in the recent rows"
    return (f"request-to-start {b['t']}: runnable {n(b['runnable'])}, free {n(b['free'])}, live {n(b['live'])}; "
            f"top blocking class: {top}")


def status_lines():
    lines = []
    for r in status_rows():
        work = "" if r["queue"] is None else (f" · active {r['active']}" if r["active"] else " · idle") + f" · queue {r['queue']}"
        lines.append(f"{r['project']}: {r['state']} · {r.get('enabled', 'unknown')} · {r['root'] or '?'}{work}")
        if r.get("gating_line"):  # T-10417: the same Gating line STATE.md's Hygiene carries
            lines.append(f"  {r['gating_line']}")
        if r.get("blocking"):
            lines.append(f"  {_blocking_text(r['blocking'])}")
        if r["state"] != "active" and r["serve_mode"]:
            lines.append(f"  {r['project']} is still full autonomy with drive on: fm serve stop restores them")
        lines += [f"  {line}" for line in r["log"]]
    return lines or ["No fm serve units."]


def _held(p):
    """T-13638: the machine-wide pause or this project's own hold (sampo pause on -p): either stops p's unattended starts."""
    return c.launch_paused(p)


def cmd_serve(args):
    from sampo import cli
    action, rest = "start", list(args.args)
    if rest and rest[0] in ("start", "status", "stop"):
        action = rest.pop(0)
    if action == "status":
        if getattr(args, "json", False):
            return print(json.dumps({"v": 1, "units": status_rows()}))
        return print("\n".join(status_lines()))
    if action == "stop" and args.all:
        return print("\n".join(stop_all()) or "No fm serve units.")
    if action == "start":
        _check_session_launch()  # before creating a project for an explicit path
    if rest:
        p = c.find_project(os.path.abspath(rest[0]), create=True)
        if not p:
            raise cli.UsageError(f"{rest[0]} isn't a Sampo project (run fm init there)")
    else:
        p = cli.resolve(args)
    if action == "stop":
        return print("\n".join(stop(p.slug)) or f"fm serve isn't running for {p.slug}.")
    c.refuse_if_paused(p)  # T-13638: the machine-wide pause, or this project's own hold
    lingering = start(p, args.permission_mode)
    print(f"Serving {p.root}: Claude Code Remote Control runs under {unit_name(p.slug)}, autonomy full, drive on. "
          f"Open it from claude.ai/code or the Claude app and send requests there.\n"
          + _linger_note(lingering, "the unit and its session")
          + "Status: fm serve status · Stop: fm serve stop")


# ------------------------------------------------- fm run --service: the queue runner as a user unit (T-7051, T-8313)
# The unit is written, enabled and removed by `sampo run --service on|off|status`; `on` also enables the pipewatch unit
# beside it (sentinel.service_on), so the watch runs without a manual start (T-7456). The mark stays as it was written,
# so the units an earlier install left behind are still recognised by uninstall, pause --now and off.
RUN_MARK = "# Managed by Sampo (fm run --service); `fm run --service off` removes it"
RUN_ACTIVE = ("active", "activating", "reloading")
# The exit code of a deliberate stop (fm pause --now). Spend caps and --stall-usd end with 0; any other failure restarts.
# Not 4: the CLI returns 4 for corrupt or unreadable state, which must restart, not stay down (T-7051 review).
STOPPED_EXIT = 75


def _env_word(name, value):
    """One Environment= assignment: control characters refused, \\ and \" and % escaped."""
    if re.search(r"[\x00-\x1f]", value):
        raise c.PolicyError(f"{name} has control characters: refused")
    return f'Environment="{name}=' + value.replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%") + '"'


def run_unit_name(slug):
    return f"foreman-run-{slug}.service"


def run_units(ask_systemd=False):
    """{slug: unit path} for the run units fm run --service wrote for this install. ask_systemd also takes
    the ones systemd has loaded from elsewhere (written under another XDG_CONFIG_HOME): the same lookup as off's."""
    d = unit_dir()
    here = set(os.listdir(d)) if os.path.isdir(d) else set()
    names = here | set(_listed("foreman-run-*.service") if ask_systemd else [])
    out = {}
    for f in sorted(names):
        m = re.fullmatch(r"foreman-run-(.+)\.service", f)
        if not m:
            continue
        path = _unit_file_ok(os.path.join(d, f) if f in here else _run_unit_path(m.group(1)), f)  # T-12681: as units()
        if path and _run_unit_ours(_read(path)):
            out[m.group(1)] = path
    return out


def _run_unit_ours(text):
    return bool(text) and RUN_MARK in text and f"\n{HOME_TAG}{c.foreman_home()}\n" in text


def _run_stop(slug):
    """Stop one queue runner, keeping its unit (enabled): panic_stop's half of fm pause --now."""
    _systemctl("stop", run_unit_name(slug), check=False)


def _run_unit_path(slug):
    """Where the run unit lives: this shell's unit dir, else the one systemd loaded it from (its XDG_CONFIG_HOME may differ)."""
    name = run_unit_name(slug)
    path = os.path.join(unit_dir(), name)
    if os.path.exists(path):
        return path
    # T-12754/T-14880: systemd's FragmentPath is used only where _unit_file_ok allows it; else this shell's unit dir
    return _unit_file_ok(_fragment(name, path), name) or path


def _remove_run_units(found):
    """Stop, disable and remove each {slug: path} run unit, then one daemon-reload: off's and uninstall's one sequence.
    Returns a line per unit saying what became of it (_disable_now)."""
    said = []
    for slug, path in found.items():
        said.append(_disable_now(run_unit_name(slug)))
        if os.path.exists(path) and _unit_file_ok(path, run_unit_name(slug)):  # T-12754: a foreign path is never removed
            os.remove(path)
    if found:
        _systemctl("daemon-reload", check=False)
    return said


# ---------------------------------------------------------------- fm run

def _run_unit_text(p, flags):
    if re.search(r"[\x00-\x1f]", p.root + c.foreman_home()):  # the same guard as sampo serve's unit (T-8411: the Sampo home too)
        raise c.PolicyError(f"sampo run --service can't run in a path with control characters: {p.root!r} or the Sampo home")
    if any(re.search(r"[\x00-\x1f]", f) for f in flags):  # a newline in a flag would add a unit directive
        raise c.PolicyError(f"sampo run --service: the options can't contain control characters: {flags!r}")
    if "--no-sandbox" in flags:  # an unattended unit that runs with the sandbox off is never written
        raise c.PolicyError("sampo run --service can't take --no-sandbox: an unattended queue runs under the sandbox setting")
    if not shutil.which("sampo", path=unit_path(p.root)):  # T-7977: the PATH the unit gets, env finds it there at every start, so refuse now
        raise c.PolicyError("sampo run --service needs sampo on this shell's PATH: the unit finds it there at every start")
    exe = [shutil.which("env") or "/usr/bin/env", "sampo", "run", *flags, "-p", p.slug]  # no checkout pinned
    env = [f'Environment="PATH={_path_env(p.root)}"', 'Environment="FOREMAN_RUN_UNIT=1"']  # cmd_run's wait marker: the unit's start only
    for var in ("FOREMAN_HOME", "FOREMAN_STATE"):  # the state folder this shell resolves, or the unit reads another one
        if os.environ.get(var):
            env.append(_env_word(var, os.environ[var]))
    return "\n".join([
        RUN_MARK, f"{HOME_TAG}{c.foreman_home()}", "[Unit]", f"Description=Sampo run: the queue of {p.root.replace('%', '%%')}",
        "StartLimitIntervalSec=0", "",  # T-8408: no start limit: a network outage makes each start exit 1, and a limit leaves the queue down
        "[Service]", "Type=simple", f"WorkingDirectory={p.root.replace('%', '%%')}", *env,
        "ExecStart=" + " ".join(map(_arg, exe)),
        "StandardOutput=journal", "StandardError=journal",
        "Restart=on-failure", f"RestartSec={RESTART['delay_s']}", f"RestartPreventExitStatus={STOPPED_EXIT}", "",
        "[Install]", "WantedBy=default.target", ""])


def _run_unit_state(slug):
    r = _systemctl("is-active", run_unit_name(slug), check=False)
    return r.stdout.strip() or ("unknown" if r.returncode == 124 else "inactive")  # T-9443: a hung systemd says nothing of the unit


def _run_unit_loaded(name):
    """Whether systemd still holds the unit loaded: its file may be gone (deleted by hand) while it runs (T-7822 edge review)."""
    return _systemctl("show", "-p", "LoadState", "--value", name, check=False).stdout.strip() == "loaded"


def _run_flags(argv=None):
    """The sampo run options as typed after `run`, minus --service and its value: the unit runs the queue, not the switch.
    Global options (-p SLUG) come before the verb, so the verb is the first word that isn't one of them. The words are
    the ones cli.main parsed (an in-process call's too), not this process's sys.argv (T-7822 edge review)."""
    from sampo import cli
    argv, i = list(argv if argv is not None else cli._ARGV), 0
    while i < len(argv) and argv[i].startswith("-"):
        i += 2 if argv[i] in ("-p", "--project") else 1
    if not (i < len(argv) and argv[i] == "run"):  # T-7296: no verb means the unit would run the queue with no flags, silently
        raise c.PolicyError("sampo run --service: the run verb is missing from the command line, so its options can't be read")
    toks = argv[i + 1:]
    out, i = [], 0
    while i < len(toks):
        if toks[i] == "--service":
            i += 2 if i + 1 < len(toks) and toks[i + 1] in ("on", "off", "status") else 1
        elif toks[i].startswith("--service="):
            i += 1
        else:
            out.append(toks[i])
            i += 1
    return out


def run_service_on(p, flags):
    """Write, enable and start the project's run unit with these flags, then the pipewatch unit beside it (T-7456).
    Refused while one is active. Either both units run or neither is left behind."""
    _check_session_launch()
    c.refuse_if_paused(p)  # T-13638: the machine-wide pause, or this project's own hold (the supervisor's call too: S-04)
    if (c.consent_meta(c.read_meta(p)).get("sandbox") or {}).get("on") is not False and not _sandbox_available():
        # T-12934 review: a unit is unattended, so sandboxed by default; on a host that can't run the sandbox it would stop
        # at its first start, so the install says so now instead of leaving a unit that never runs
        raise c.PolicyError("this host can't run the sandbox a run unit uses by default (needs bubblewrap that starts, "
                            "plus socat; or sandbox-exec): install them, or `sampo sandbox off` for this project first")
    from sampo import cli, sentinel
    for f in flags:  # a capped run exits 0, and the watch restarts it: each restart would get a fresh cap and spend again
        key = f.split("=", 1)[0]
        if key in ("--max-usd", "--stall-usd"):
            raise cli.UsageError(f"{key} is not kept on the run unit: a capped run restarts with a fresh cap and spends "
                                 f"again; run the cap by hand with `sampo run {key} N`")
    name, path = run_unit_name(p.slug), _run_unit_path(p.slug)  # where systemd loaded it, if another XDG_CONFIG_HOME wrote it (T-7051)
    with c.lock(p.dir):  # T-8408: the check and the write are one step: two `on` calls at once both passed the check before
        if os.path.exists(path):  # an active unit holds run.lock too: name the unit, not the lock
            if not _run_unit_ours(_read(path)):
                raise cli.UsageError(f"{path} is another Sampo install's unit: it is left alone")
            state = _run_unit_state(p.slug)
            if state == "unknown":
                raise c.PolicyError(f"systemd did not answer in time, so {name} may be running {p.slug}'s queue: nothing was changed",
                                    then="sampo run --service status")
            if state in RUN_ACTIVE:
                raise c.PolicyError(f"{name} is already running {p.slug}'s queue: sampo run --service off stops it first")
        if _run_active(p):
            raise c.PolicyError(f"sampo run is working {p.slug}'s queue; a second writer would collide. Let it finish first")
        if not trusted(p.root):
            raise c.PolicyError(f"Claude Code hasn't trusted {p.root} yet: open claude there once and accept the trust dialog, "
                                f"then run sampo run --service on again")
        text = _run_unit_text(p, flags)  # built first: a refused flag writes nothing
        os.makedirs(unit_dir(), exist_ok=True)
        c.write_atomic(path, text)
        try:
            _systemctl("daemon-reload", feature="sampo run --service")
            _systemctl("enable", "--now", name, feature="sampo run --service")
        except c.PolicyError:  # a unit systemd can't load must not be left beside the working ones (T-8411: its enable link too)
            _remove_run_units({p.slug: path})
            raise
    try:  # the watch is part of the same set: a run unit with no watch is a half-set state, so both or neither
        if sentinel._service_state(sentinel.service_name(p.slug)) not in (*RUN_ACTIVE, "unknown"):  # unknown: systemd hung, so a running watch is left be
            sentinel.service_on(p)
    except Exception:
        _remove_run_units({p.slug: path})
        raise
    lingering = _linger_on()
    with c.lock(p.dir):
        c.log_event(p, "run_service_on", data={"unit": name, "flags": flags, "linger": lingering})
    return lingering


def _service_off_mark(p, on):
    """S-04: the user's `sampo run --service off` leaves a marker in the project's state folder and `--service on` removes
    it. The supervisor (T-11389) leaves a marked project alone, so a unit the user removed does not come back."""
    path = os.path.join(p.dir, "service.off")
    if on:
        os.makedirs(p.dir, exist_ok=True)
        with open(path, "w", encoding="utf-8"):
            pass
    elif os.path.exists(path):
        os.remove(path)


def _supervise_user_stop(p):
    """Why the supervisor leaves this project alone because the user said so, or None: the user's hold on the project
    (sampo pause on -p, T-13638) or a stop with `sampo run --service off` (S-04). Neither is the supervisor's to lift."""
    if c.project_hold(p):
        return "held by the user (sampo pause off -p lifts it): not started"
    if os.path.exists(os.path.join(p.dir, "service.off")):
        return "stopped by the user (sampo run --service on starts it again): not started"
    return None


def run_service_off(p):
    """Stop, disable and remove the project's run unit and the pipewatch unit beside it. Returns what it did."""
    from sampo import cli, sentinel
    name, path = run_unit_name(p.slug), _run_unit_path(p.slug)
    out = sentinel.service_off(p)  # first: a foreign watch unit is refused before the run unit is touched
    if os.path.exists(path) or _run_unit_loaded(name):
        if os.path.exists(path) and not _run_unit_ours(_read(path)):
            raise cli.UsageError(f"{path} is another Sampo install's unit: it is left alone")
        out += _remove_run_units({p.slug: path})  # its file deleted by hand while systemd still runs it is stopped too
    if out:
        with c.lock(p.dir):
            c.log_event(p, "run_service_off", data={"unit": name})
    return out


def _lock_holder(path):
    """T-7294: the pid holding the flock on path, read from /proc/locks (Linux); None when it is free or unreadable."""
    try:
        st = os.stat(path)
        want = f"{os.major(st.st_dev):02x}:{os.minor(st.st_dev):02x}:{st.st_ino}"
        with open("/proc/locks", encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if "FLOCK" in parts and want in parts:
                    return int(parts[parts.index(want) - 1])  # "1: FLOCK ADVISORY WRITE <pid> <dev:dev:inode> 0 EOF"
    except (OSError, ValueError, IndexError):
        pass
    return None


UNIT_LOCK_WAIT_S = 3600  # T-7294: how long a unit's start waits for another run's lock before it ends and systemd starts it afresh


def _unit_lock_wait(lockf, slug, wait_s=None, poll_s=1.0):
    """T-7294: a unit's start waits for the run lock and says who holds it (`run --service status` names the same pid). The
    wait has an end: past wait_s it raises (exit 1), so the journal names the holder again and the unit reads as restarting,
    not as active for as long as somebody else's run lasts. The unit has no start limit (T-8408): it simply waits again."""
    wait_s = UNIT_LOCK_WAIT_S if wait_s is None else wait_s
    print(f"sampo run: the unit's start waits for the run lock of {slug}, held by pid {_lock_holder(lockf.name) or 'another run'}, "
          f"{wait_s / 60:g} min at most", flush=True)
    end = time.monotonic() + wait_s
    while True:
        try:
            return fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            if time.monotonic() >= end:
                from sampo import cli
                raise cli.UsageError(f"the run lock of {slug} is still held by pid {_lock_holder(lockf.name) or 'another run'} after "
                                     f"{wait_s / 60:g} min: this start ends and the unit tries again") from None
        time.sleep(poll_s)


def _service_spend_line(slug):
    """T-9443: the unit keeps no per-run cap (each restart would start it again), so `on` says what does hold its spend:
    the builder budgets that cover this project, or that there is none and how to set one."""
    from sampo import budget
    try:
        rows = [f"${b['usd']:g} a {b['period']}" for b in budget._spend_budgets(budget._admission_budget())
                if b["group"] == "builder" and b["project"] in ("", slug)]
    except budget.BudgetError as e:
        return f"Spend: {e}\n"
    if rows:
        return f"Spend: a task start waits once builders have spent {' or '.join(rows)}.\n"
    return ("Spend: no limit is set, so it works until the queue or the plan's usage runs out. To set one: "
            f"sampo budget set --group builder --of-project {slug} --usd N --because \"<why>\" (a day)\n")


def cmd_run_service(args, p):
    """sampo run --service [on|off|status] (T-7051, T-8313)."""
    name, action = run_unit_name(p.slug), args.service
    if action == "status":
        path = _run_unit_path(p.slug)
        there = os.path.exists(path) or _run_unit_loaded(name)
        state = _run_unit_state(p.slug) if there else "absent"
        enabled = (_systemctl("is-enabled", name, check=False).stdout.strip() or "disabled") if there else "absent"
        waits = None  # T-7294: an active unit whose start is queued behind another run's lock says which run it waits on
        if there and state == "active":
            holder = _lock_holder(os.path.join(p.dir, "run.lock"))
            main = (_systemctl("show", name, "-p", "MainPID", "--value", check=False).stdout.strip() or "0")
            if holder and str(holder) != main:
                waits = holder
        if getattr(args, "json", False):
            return print(json.dumps({"unit": name, "path": path if there else None, "state": state, "enabled": enabled,
                                     "waits_on_pid": waits}))
        if not there:
            return print(f"No run unit for {p.slug}: sampo run --service on makes one")
        return print(f"{name}: {state}, {enabled}" + (f"; its run waits on the run lock held by pid {waits}" if waits else ""))
    if action == "off":
        _service_off_mark(p, True)  # S-04: the user's stop holds the supervisor off this project until `--service on`
        return print("\n".join(run_service_off(p)) or f"No run unit for {p.slug}.")
    lingering = run_service_on(p, _run_flags())  # the hold and the sandbox checks are its own (T-13638, T-12934)
    _service_off_mark(p, False)  # the user's `on` lifts their stop
    print(f"Queue runner for {p.root}: {name} runs sampo run with these options, restarts on failure and comes back after a "
          f"reboot; the pipewatch unit beside it watches the pipeline.\n" + _linger_note(lingering, "the units")
          + _service_spend_line(p.slug)
          + "Status: sampo run --service status · Stop: sampo run --service off")


# ---------------------------------------------------------------- the supervisor (T-11389)

SUPERVISE_EVERY_S = 120  # the timer's period: a project with queued work or a live session has its runner within two minutes
SUPERVISE_SLOTS = 2  # runner units this machine runs at once; the cap is per machine, shared by every project
SUPERVISE_COOLDOWN_S = 600  # a project whose runner was started this recently waits: a runner with nothing to do exits
SESSION_LIVE_MIN = 30  # a session whose marker was touched this recently counts as live in its project
SUPERVISE_MARK = "# sampo supervise (T-11389): the supervisor's timer, written by sampo run --supervise on"


def _supervise_path():
    return os.path.join(c.state_dir(), "supervise.json")


def _supervise_load():
    try:
        with open(_supervise_path()) as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _supervise_wanted(p):
    """T-11389: the project has queued tasks, or a session in it is live (its marker is fresh). T-14641: never while the
    week's usage is running out: the run that just stopped at a clean point is started again after the reset."""
    if _closing():
        return False
    try:
        if c.order_queue(c.load_briefs(p))[0]:
            return True
    except (OSError, ValueError):
        pass
    return c.other_live_session("", SESSION_LIVE_MIN, slug=p.slug) is not None


def supervise_tick(projects=None, now=None, slots=None):
    """T-11389: one supervisor pass. Each project with queued work or a live session and no runner gets its run unit
    through run_service_on (the same entry point as sampo run --service on), least recently started first, while the
    machine has a free slot; a project started within SUPERVISE_COOLDOWN_S waits. Returns [(slug, what)]."""
    if c.panicked():  # a paused machine starts no runner (cmd_run_service's rule too)
        return [("*", c.PAUSED)]
    now = time.time() if now is None else now
    slots = SUPERVISE_SLOTS if slots is None else slots
    rows = projects if projects is not None else [p for p, _ in c.all_projects() if os.path.isdir(p.root)]
    seen, out = _supervise_load(), []
    free = slots - sum(1 for p in rows if _supervise_running(p))
    todo = []
    for p in rows:
        if _supervise_running(p) or not _supervise_wanted(p):
            continue
        if why := _supervise_user_stop(p):  # S-04: the user's hold or stop comes before the cooldown and any slot
            out.append((p.slug, why))
            continue
        if now - float(seen.get(p.slug, 0) or 0) < SUPERVISE_COOLDOWN_S:
            out.append((p.slug, "cooling down after its last start"))
            continue
        todo.append(p)
    for p in sorted(todo, key=lambda p: float(seen.get(p.slug, 0) or 0)):
        if free <= 0:
            out.append((p.slug, "waiting: every runner slot is in use"))
            continue
        seen[p.slug] = now  # a refusal counts too: the next try waits its cooldown, not the next pass
        try:
            path = _run_unit_path(p.slug)
            if os.path.exists(path) and _run_unit_ours(_read(path)):
                # T-11389: an own unit already written starts as it is, with the flags its user gave it (a rewrite has none)
                _systemctl("enable", "--now", run_unit_name(p.slug), feature="sampo run --supervise")
            else:
                run_service_on(p, [])
        except Exception as e:  # noqa: BLE001 - one project's refusal is its own; the others go on
            out.append((p.slug, f"not started: {type(e).__name__}: {str(e)[:200]}"))
            continue
        free -= 1
        out.append((p.slug, "started its runner"))
    if out or seen:
        c.write_atomic(_supervise_path(), json.dumps(seen))
    return out


def _supervise_running(p):
    return _run_unit_state(p.slug) in (*RUN_ACTIVE, "unknown") or _run_active(p)  # never a second start on an unread state


def _supervise_timer_paths():
    base = os.path.join(unit_dir(), "foreman-supervise")
    return base + ".service", base + ".timer"


def _supervise_off_path():
    return os.path.join(c.state_dir(), "supervise.off")


def _supervise_ok_path():
    """The stamp ensure_supervisor writes once the machine is settled (installed, or no systemd here): a session start
    checks this one name first, so the hook path imports nothing after the first start (hooks.py repeats the name)."""
    return os.path.join(c.state_dir(), "supervise.ok")


def ensure_supervisor():
    """T-11389: the supervisor is OFF by default (no automatic scheduler). SAMPO_SUPERVISE=1 is the explicit switch: a session
    start on a machine with systemd and no timer yet then installs it (as sampo run --supervise on does), and stamps
    supervise.ok. `sampo run --supervise off` leaves a marker that keeps it off. One attempt per machine: the stamp is
    written even when the install fails (a failure raises, so the hook logs it once), and deleting supervise.ok asks for
    another attempt."""
    if c.env_get("SAMPO_NO_BACKGROUND") or not _switch_on(c.env_get("SAMPO_SUPERVISE")):
        return
    if os.path.exists(_supervise_off_path()) or os.path.exists(_supervise_ok_path()):
        return
    if c.panicked():
        return
    try:
        if shutil.which("systemctl") and not os.path.exists(_supervise_timer_paths()[1]):
            from types import SimpleNamespace
            with contextlib.redirect_stdout(io.StringIO()):  # a hook's stdout is its JSON answer: the install's line stays out of it
                cmd_supervise(SimpleNamespace(supervise="on"))
    finally:
        c.write_atomic(_supervise_ok_path(), "")


def cmd_supervise(args):
    """sampo run --supervise on|off|status|tick|loop (T-11389): the supervisor. on writes a user timer that runs tick every
    SUPERVISE_EVERY_S, comes back after a reboot with linger, and off removes it. tick is one pass; loop is the same pass
    without systemd, for a host that has none."""
    action = args.supervise
    if action == "tick":
        for slug, what in supervise_tick():
            print(f"{slug}: {what}", flush=True)
        return 0
    if action == "loop":
        while True:
            for slug, what in supervise_tick():
                print(f"{slug}: {what}", flush=True)
            time.sleep(SUPERVISE_EVERY_S)
    svc, tim = _supervise_timer_paths()
    if action == "status":
        state = _systemctl("is-active", "foreman-supervise.timer", check=False).stdout.strip() or "inactive"
        return print(f"supervisor timer: {state} ({'on' if os.path.exists(tim) else 'off'}; sampo run --supervise on|off)")
    if action == "off":
        _systemctl("disable", "--now", "foreman-supervise.timer", check=False)
        for path in (tim, svc):
            if os.path.exists(path) and _read(path).startswith(SUPERVISE_MARK):
                os.remove(path)
        _systemctl("daemon-reload", check=False)
        with open(_supervise_off_path(), "w"):  # the opt-out: ensure_supervisor() leaves a machine that turned it off alone
            pass
        return print("supervisor timer off")
    if c.panicked():
        raise c.PolicyError(c.PAUSED)
    found = shutil.which("sampo", path=unit_path())
    if not found:
        raise c.PolicyError("sampo run --supervise on needs sampo on this shell's PATH, in a folder that is in no project: the "
                            "timer starts it from there")
    # GR-1: by its full path: nothing put on the PATH later answers to the name
    exe = " ".join(map(_arg, [found, "run", "--supervise", "tick"]))
    # T-11389: the unit gets the PATH and the state folder this shell reads, as the run unit does, or every tick fails to start
    env = [f'Environment="PATH={_path_env()}"'] + [_env_word(v, os.environ[v]) for v in ("FOREMAN_HOME", "FOREMAN_STATE")
                                                   if os.environ.get(v)]
    os.makedirs(unit_dir(), exist_ok=True)
    c.write_atomic(svc, "\n".join([SUPERVISE_MARK, "[Unit]", "Description=Sampo supervisor: runners for projects with work",
                                   "", "[Service]", "Type=oneshot", *env, f"ExecStart={exe}", ""]))
    c.write_atomic(tim, "\n".join([SUPERVISE_MARK, "[Unit]", "Description=Sampo supervisor timer", "", "[Timer]",
                                   "OnBootSec=60s", f"OnUnitActiveSec={SUPERVISE_EVERY_S}s", "Persistent=true",
                                   "", "[Install]", "WantedBy=timers.target", ""]))
    _systemctl("daemon-reload")
    _systemctl("enable", "--now", "foreman-supervise.timer")
    lingering = _linger_on()
    if os.path.exists(_supervise_off_path()):
        os.remove(_supervise_off_path())
    print(f"Supervisor on: every {SUPERVISE_EVERY_S}s it starts the runner of each project with queued work or a live "
          f"session, up to {SUPERVISE_SLOTS} at once on this machine." + (
              "" if lingering else "\nWarning: linger is off, so the timer stops at logout; an admin can run "
                                   f"`loginctl enable-linger {os.environ.get('USER') or os.getuid()}`."))


def _fingerprint(b):
    return (b.status, sum(s.done for s in b.steps()), sum(a.checked for a in b.acceptance()), len(b.audits()),
            sum(l.startswith("- ") for l in b.section("Verification evidence").splitlines()))  # T-1825: the first too


def _repeat_key(p, b):
    """T-1825: what a session finds when its task's newest evidence is a failed run: the files (worktree id), that line
    (its timestamp aside) and the steps and criteria done. None when the newest run passed, there is none, or no git."""
    ev, tree = b.evidence(), None
    if ev and "` → ✗ exit" in ev[-1]:
        tree = c.worktree_id(p.root)
    return (tree, re.sub(r" \([^()]*\)$", "", ev[-1]), _fingerprint(b)[1:3]) if tree else None


def _merged_queued(p, queue):
    """Tasks already landed that should wait for the close sweep instead of another builder."""
    return _merged_read(p, queue)[0]


def _merged_read(p, queue):
    """Return (held IDs, retryable IDs, history readable). Only direct merges qualify for background retry.
    A hand merge or batch member with no remaining lane work belongs to the full landing sweep.
    A task-prefixed commit or a fix mentioning the task is insufficient by itself.
    """
    if not queue:
        return set(), set(), True
    direct, held = _landing_reader(p)
    if direct is None:
        return {b.id for b in queue}, set(), False
    return {b.id for b in queue if held(b)}, {b.id for b in queue if b.id in direct}, True


def _landing_reader(p):
    """Return direct merge IDs and a predicate. Resolve retained branches only for tasks a caller examines."""
    from sampo import lanes as slanes
    main = c.main_worktree(p.root) or p.root
    try:
        history = slanes._trunk_merges(main, "HEAD")
    except c.PolicyError:
        return None, lambda b: True  # no fresh work while trunk is unreadable

    def held(b):
        if c.part_left(b):  # T-15430: what trunk holds of it is not all of it
            return False
        if b.id in history.direct:
            return True
        if b.meta.get("lane") or not history.landed.get(b.id):
            return False
        from sampo import train
        return train._laneless_on_trunk(main, b) is not False  # an unreadable retained branch also waits

    return history.direct, held


RETRY_CLOSE_S = 900  # T-11405: a merged task the land left for a hand close gets the runner's close again this often at most
_close_tried = {}  # tid -> when the runner last retried its close (this process)
_close_workers = {}  # T-11431: one monitored child per project. Its land lock is process-local.
_close_worker_lock = threading.Lock()


def _retry_argv(p, tid):
    return c.module_argv("sampo.train", json.dumps({"retry_close": tid, "state": p.dir}))


def _retry_child(state, tid, main):
    """Reopen the project from the working directory. An old or foreign request cannot choose its state."""
    p = c.find_project(main)
    if not p or p.lane or p.dir != state or not isinstance(tid, str) or not re.fullmatch(r"T-[0-9]+", tid):
        return 2
    c.lower_nice()
    _retry_close_now(p, main, [tid])
    return 0


def _watch_retry(p, main, tid):
    from sampo import handclose, train
    try:
        b, tip = train._retry_snapshot(p, tid)
    except (OSError, c.CorruptState, c.LockTimeout):
        return
    if not b or (b.meta.get("lane") and not tip):
        return
    start = time.monotonic()
    try:
        code = handclose._run_closer(_retry_argv(p, tid), main, env=c.env_without_sessions(os.environ))
    except OSError:
        code = 127
    if code or os.path.isfile(train._attempt_path(p, tid, "close-worker")):
        n = train._attempt_record(p, b, "close-worker", train._retry_key(b, tip), exit_code=code)
        if code:
            with contextlib.suppress(OSError, c.LockTimeout):
                event = "retry_close_stalled" if n == train.AUDIT_PREP_AT else "retry_close_ended"
                c.log_event(p, event, task=tid, data={"exit": code, "attempt": n, "s": round(time.monotonic() - start, 2)})


def _retry_merged_closes(p, on_trunk):
    """T-11431: never wait for an independent task's verification in the normal picker. A busy slot leaves
    the next eligible task's cooldown untouched. Foreground-only sessions retain the synchronous policy."""
    if not on_trunk:
        return
    from sampo import train
    with _close_worker_lock:
        worker = _close_workers.get(p.dir)
        if worker and worker.is_alive():
            return
        try:
            if train.merged_landing(p) or train.landing(p):
                return
        except (OSError, c.LockTimeout):
            return
        tid = _next_retry(p, on_trunk)
        if not tid:
            return
        main = c.main_worktree(p.root) or p.root
        if not os.environ.get("FOREMAN_NO_BACKGROUND"):
            worker = threading.Thread(target=_watch_retry, args=(p, main, tid), daemon=True, name="sampo-close-retry")
            _close_workers[p.dir] = worker
            try:
                worker.start()
            except RuntimeError:
                _close_tried.pop(tid, None)
            return
    _retry_close_now(p, main, [tid])


def _next_retry(p, on_trunk):
    from sampo import train
    now = time.monotonic()
    ready = sorted((t for t in on_trunk if now - _close_tried.get(t, -RETRY_CLOSE_S) >= RETRY_CLOSE_S),
                   key=lambda t: _close_tried.get(t, -RETRY_CLOSE_S))
    if not ready:
        return
    for tid in ready:
        if time.monotonic() - now > 0.25:
            break  # continue from the oldest unexamined lane on the next pass
        # Examining a task is not a close attempt. A busy owner, new evidence or a released
        # FIX may change eligibility immediately. Rotate even a slow or unreadable candidate.
        _close_tried[tid] = now - RETRY_CLOSE_S
        try:
            b = c.find_brief(p, tid)
            if not b or b.status not in c.RUNNABLE:
                continue
            if c.lock_held(os.path.join(p.dir, "closing", str(c.id_num(tid)), ".lock")):
                continue  # close_landed still takes the actual claim before acting
            if fid := b.meta.get("close_waits_on"):
                if train._fix_pending(p, fid, on_trunk):
                    continue
                # Releasing the FIX invalidates any earlier refusal under the land lock.
            elif train.retry_refusal_held(b):
                # T-13538: the normal sweep would leave it for a brief change. Do not use
                # this project's only close process just to rediscover the same refusal.
                continue
            _close_tried[tid] = now
            held = train.retry_fields_held(p, tid)
        except (OSError, c.CorruptState, c.LockTimeout):
            continue
        if not held:
            return tid


def _retry_close_now(p, main, due):
    from sampo import train
    if train.merged_landing(p):
        return
    if train.paused_stop(p) or train.machine_stop(p):  # T-11405 review: a pause or a full disk refuses this close as it refuses a land's
        return
    try:
        with train._land_lock(p, "closes the lanes it lands"):  # T-11405 review: a land that runs closes them itself
            # A selection made before acquiring the lock can outlive a revert, new lane work or a close.
            from sampo import lanes as slanes
            fixes = train._fix_waiting(p, main, due)
            current = slanes._merged_among(main, [*due, *fixes.values()], strict=True)
            ready = {}
            for tid in due:
                if tid not in current or train.retry_fields_held(p, tid):
                    continue
                b = c.find_brief(p, tid)
                if not b or b.status not in c.RUNNABLE:
                    continue
                path = b.meta.get("lane")
                if path:
                    if not os.path.isdir(path) or slanes._landable_work(main, b, path):
                        continue
                elif not train._laneless_on_trunk(main, b):
                    continue
                if b.meta.get("close_waits_on") and not train._fix_released(p, main, tid, landed=current):
                    continue
                ready[tid] = path or ""
            if not ready:
                return
        # T-13538: hold the land lock for selection only. A slow check owns its task, not
        # all merges. Recheck the direct landing and checkout under close_landed's claim.
        closed, _left = train.close_landed(p, main, list(ready), who="sampo run retry", draft=False,
                                           sweep=ready, direct_retry=True)
    except (c.LockTimeout, c.PolicyError, c.CorruptState, OSError):  # a busy lock or a refusal: the next pass tries again
        return
    for tid, line in closed:
        print(f"fm run: closed {tid} on retry (merged on trunk): {c.fit(c.plain(line), 160)}", flush=True)


CLOSE_BACKLOG = 20  # T-12456: merged-and-open lanes above this, with no land running, start one closes-only land
CLOSE_LAND_EVERY_S = 900  # T-12456: the backlog is read at most this often per project (a land it starts holds the lock)
CLOSE_LAND_STUCK_S = 3600  # T-12456: a backlog that a closes-only land did not shrink is tried again this often, not every read
_close_land_read = {}  # T-12456: project dir -> when this process last read the backlog (in-process state, reset per run)
_close_land_at = {}  # T-12456: project dir -> (when a closes-only land started, the backlog it started with)


def _start_close_land(p, now=None):
    """T-12456: a closes-only land (`sampo lane land --merged`: no trains, detached, its own land lock) when more than
    CLOSE_BACKLOG lanes are merged on trunk and still open and no land runs. Every land since 2026-12-09 21:10 stopped
    before its closes ended and nothing else closed the backlog (240 merged and open at 21:53, closes at 1-13 an hour),
    so the run starts the close pass itself. A backlog that the last closes-only land did not shrink waits an hour: a
    refused lane stays merged and open, and each start would re-check it. Nothing here raises into the run."""
    now = time.monotonic() if now is None else now
    if now - _close_land_read.get(p.dir, -CLOSE_LAND_EVERY_S) < CLOSE_LAND_EVERY_S:
        return
    _close_land_read[p.dir] = now
    try:
        from sampo import lanes as slanes  # local, as the rest of this module's lane reads
        from sampo import train  # local: the land is heavy and most passes never reach it
        if train.landing(p) or train.keeping(p) or train.merged_landing(p):  # a land runs: its close pass closes the
            # backlog (T-14251: a closes-only land waiting for a verify holds no land lock, only its own)
            return
        main = c.main_worktree(p.root) or p.root
        open_ids = [b.id for b in c.load_briefs(p) if b.status not in c.CLOSED and b.meta.get("lane")]
        n = len(slanes._merged_among(main, open_ids, strict=True))
        if n <= CLOSE_BACKLOG:
            return
        last = _close_land_at.get(p.dir)
        if last and n >= last[1] and now - last[0] < CLOSE_LAND_STUCK_S:
            return  # the last one closed nothing: the backlog waits for its hour
        proc = subprocess.Popen([sys.executable, FM_BIN, "lane", "land", "--merged"], cwd=main, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                                env=c.env_without_sessions(os.environ))
    except Exception as e:  # noqa: BLE001 — a backlog that cannot be read or started never stops the run
        print(f"fm run: closes-only land not started: {type(e).__name__}: {c.fit(c.plain(str(e)), 160)}", flush=True)
        return
    _close_land_at[p.dir] = (now, n)
    c.reap_later(proc)  # The detached sweep can finish long before the runner exits.
    print(f"fm run: {n} lanes merged and open (over {CLOSE_BACKLOG}): a closes-only land started (pid {proc.pid})",
          flush=True)
    return True


def _awaiting_parent(b):
    """A trained child is waiting for parent integration. This never grants trunk or close credit."""
    return str(b.meta.get("lane_stop") or "").startswith("integrated ")


def _joined_as_it_stands(b, tip):
    """TREE 2.3: whether all of this lane is on its parent's branch, so that it holds back no other task on its files. The
    train's mark stays when the lane is built on after the join (a revert, a later fix): then `tip` is another commit."""
    return _awaiting_parent(b) and bool(tip) and tip == b.meta.get("lane_stop_tip")


def _run_hands(p):
    """T-5213: only unclaimed links in this project, without advancing anyone's mail cursor."""
    from sampo import handover
    try:
        return {x["task"]: x["id"] for x in handover._load(p)
                if x.get("to") == "run" and x.get("t") is not None and not x.get("taken") and not x.get("reported")}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {}  # optional preference only, never admit work on a broken hand-off record


def _next_runnable(p, skip, told, fit=False, retry=False, *, preview=False):
    every = c.load_briefs(p)
    only = getattr(skip, "only", None)
    if not preview and not only and _plan_ladder_captures(p, every):  # T-9628: planned here, so the queue below holds them
        every = c.load_briefs(p)
    briefs = c.lane_view(every, p.lane)  # T-0134: never another lane's task
    meta = c.read_meta(p)
    pending, autonomy = c.pending_tasks(meta), c.effective_autonomy(p, meta)  # T-1061
    act = c.active_brief(briefs, p.lane)
    queue = c.order_queue(briefs)[0]
    if act and p.lane is None and not only and c.other_live_session("", SESSION_LIVE_MIN, slug=p.slug) is not None:
        # T-11389: the main checkout's active task is a live session's focus: the runner takes the rest of the queue, not it.
        # A task the user named with --task is theirs to run (T-11387's 15-minute rule was this one with a shorter window)
        queue = [b for b in queue if b.id != act.id]
        act = None
    if only:
        # Keep every dependency visible to the gate. Limit what this run may actually take.
        queue = [x for x in queue if x.id == only]
        if act and act.id != only:
            act = None
    on_trunk, retryable, trunk_ok = _merged_read(p, queue)  # T-9304
    if retry and trunk_ok and not preview:  # T-11405: an unreadable trunk retries none
        if only or not _start_close_land(p):  # a targeted run cannot sweep unrelated closes
            _retry_merged_closes(p, retryable)
    if fit:  # T-0732, T-9628: urgent first, then small. Check dependencies only as far as the first usable task.
        by_id, refs = {x.id: x for x in every}, {}
        queue = sorted(queue, key=lambda x: (x.priority != "urgent", c.tier_rank(x.tier)))
    try:  # T-2139: a standing goal's next item's task goes first among what this picker already accepts, never added to it
        from sampo import mandate
        g = mandate.progress(p, briefs)
        mine = set(g[2]["tasks"]) if g and g[2] else set()  # any of its tasks: the first open one may be an unplanned capture
        queue = sorted(queue, key=lambda x: x.id not in mine)
    except Exception:
        pass  # a goal that can't be read never stops a run
    if hands := _run_hands(p):  # never outrank active work, an explicit run --task request or a dependency
        by = {x.id: x for x in every}
        queue = sorted(queue, key=lambda x: not (x.id in hands and _requestable(x, by)))
    requested = _requested_task(meta, os.getpid())
    if requested and requested not in skip:
        target = next((x for x in queue if x.id == requested), None)
        if target and _requestable(target, {x.id: x for x in every}):
            queue = sorted(queue, key=lambda x: x.id != requested)
    for b in ([act] if act else []) + queue:
        if b.id in skip or b.id in on_trunk or _awaiting_parent(b):
            continue
        if fit and b is not act and _serial_deps(p, b, by_id, refs):
            continue
        if _on_trunk(p, b):  # T-7369: a merged task waits for its hand close, never a fresh build
            continue
        if b.meta.get("cost_cap"):  # T-1127: a hit is recorded on the brief, then waits_on_user holds it
            try:
                from sampo import cost
                if preview:
                    if cost.check_cap(p, b, preview=True):
                        continue
                else:
                    cost.check_cap(p, b)
            except Exception:
                if preview:
                    continue
        why = c.waits_on_user(b, pending, autonomy, p.root)
        if why:
            if b.id not in told:
                told.add(b.id)
                print(f"{b.id} waits on the user ({why}); skipped")
            continue
        if _planning_paused(p, b, autonomy):
            # No temporary skip here. A revised request must be eligible on the next pass.
            note = f"planning paused {b.id}"
            if note not in told:
                told.add(note)
                print(f"{b.id}: planning paused after three refusals. Revise the plan or request to resume.", flush=True)
            continue
        return b
    return None


def _ahead_of_pace(p=None):
    try:
        from sampo import budget as sbudget
        return sbudget.degrade(p)
    except Exception:  # an unreadable snapshot never changes the order
        return None


def _code_profile(prof):
    """Only an explicitly configured, keyless loopback chat endpoint. A registry ownership label alone isn't enough."""
    if (prof.get("kind") != "openai" or prof.get("key_env") or prof.get("price") or prof.get("body")
            or prof.get("ctx_variant") or prof.get("cli_fallback")
            or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,79}", prof.get("name") or "")
            or not (prof.get("model") or "").strip() or re.search(r"[:-]cloud$", prof["model"], re.I)):
        return False
    match = re.fullmatch(r"https?://(?:localhost|127[.]0[.]0[.]1|\[::1\])(?::([0-9]{1,5}))?(?:/[a-zA-Z0-9._/-]*)?",
                         prof.get("base_url") or "")
    return bool(match and (not match[1] or 0 < int(match[1]) <= 65535))


def _code_pin(p, b, prof):
    """Bind the child to the actual task and endpoint, even if models.json changes before code resolves the name."""
    import hashlib
    from sampo import models
    if (not _code_profile(prof) or models.local_off() or _held(p)
            or models.local_first_off()):
        return None
    meta = c.read_meta(p)
    criteria = b.acceptance() if b else []
    if (meta.get("sensitive", False) is not False or meta.get("contract") or not criteria
            or b.tier not in ("S", "M") or b.status not in c.RUNNABLE):
        return None
    for ac in criteria:
        cmd = c.verify_of(ac.text)
        if not cmd or not cmd.strip() or c.lint_verify(cmd, p.root):
            return None
    return hashlib.sha256(json.dumps([p.dir, b.render(), prof], sort_keys=True).encode()).hexdigest()


def _held_by_session(p, b):
    """Why another live session holds task b, naming it, or "": the lead's claim on its lane, or, for an active task, the
    session that focused it last while that one lives (its process where it is known, else a marker touched within
    SESSION_LIVE_MIN). The asking session's own focus is no hold."""
    from sampo import bus, cli, pilotsig
    if pilotsig.lead_holds(b):
        return f"the lead's session claimed {b.id} for an agent (sampo lane unclaim {b.id} CLAIM frees it)"
    if b.status != "active":
        return ""
    sid = next((str(e.get("session_id") or "") for e in reversed(c.ledger_tail(p, 5000, kinds=("focus",)))
                if e.get("task") == b.id), "")
    if not sid or sid == str(cli.session() or ""):
        return ""
    holder = bus.session_holder(sid)
    if holder:
        live = bus.holder_live(holder)
    else:
        try:
            seen = os.stat(os.path.join(c.state_dir(), "sessions", f"{re.sub(r'[^A-Za-z0-9_-]', '', sid)[:80]}.seen")).st_mtime
            live = time.time() - seen < SESSION_LIVE_MIN * 60
        except OSError:
            live = False
    return f"session {c.plain(sid)[:40]} is working {b.id} now" if live else ""


class CodeLane:
    """The lane a `sampo code --task` run started from the main checkout works in: its confinement refuses that checkout
    (T-7978). It is opened, claimed and started as the runner does for a builder (_lane_start_work), and the run commits
    there and stops (`sampo code --lane`): the review and the land close the task, as for any builder. One way for the
    failover handoff, `sampo code --sequence` and a typed `sampo code --task`.

    `why` says what stopped it ("" when `path` is ready); `tip` is the commit the run starts on. onto=(task id, commit)
    stacks the lane on an earlier one's work (meta stacked_on, T-5725): the land holds it until that one has landed.
    A task another live session holds is left to it (_held_by_session). ours=True: the caller knows that session was its own
    and has ended (the run whose session met the limit; its pick leaves a live session's task alone)."""

    def __init__(self, p, b, onto=None, ours=False):
        self.p, self.b, self.was, self.tokens, self.ours, self.freed = p, b, b.status, [], ours, False
        lane = str(b.meta.get("lane") or "")
        self.kept = lane if lane and os.path.isdir(lane) else None
        self.path, self.tip, self.why = None, "", ""
        try:
            self.why = self._open(onto)
        except (OSError, ValueError, c.LockTimeout, c.PolicyError, subprocess.SubprocessError) as e:
            self.why = f"{type(e).__name__}: {c.fit(c.plain(str(e)), 300)}"

    @staticmethod
    def _said(r):
        return c.fit(c.plain((r.stderr or r.stdout).strip()), 300) or f"exit {r.returncode}"

    def head(self):
        return c._git(self.path, "rev-parse", "HEAD").strip()

    def _open(self, onto):
        p, b, kept = self.p, self.b, self.kept
        from sampo import cli
        if not self.ours and (held := _held_by_session(p, b)):
            return held
        if self.was == "active" and not kept:  # focused in the main checkout, where its work so far may stand
            if (st := c._git(p.root, "status", "--porcelain", fail=None)) is None:  # T-8253: unread is not clean
                return "git could not read the main checkout: whether it holds uncommitted work is unknown"
            if st.strip():
                return ("the main checkout holds uncommitted work, and a lane starts from the last commit without it: "
                        "commit it first")

            def free(x):  # a lane takes a task nobody is working on; asked again under the lock a focus takes
                now = ("a lane has it" if x.meta.get("lane") else f"it is {x.status}" if x.status != "active"
                       else "" if self.ours else _held_by_session(p, x))
                if now:
                    raise c.PolicyError(f"{x.id} changed while its lane was asked for: {now}")
                x.meta["status"] = "planned"
                x.append_log("paused: it moves to its own lane for a sampo code run")
            cli.mutate(p, b.id, free, "task_set", {"status": "planned"})
            self.freed = True
        if onto and not kept:
            made = _new_lane(p, b.id)
            if made.returncode:
                return self._said(made)
            self.path = kept = json.loads(made.stdout)["path"]
            from sampo import lanes
            dep, tip = onto
            got = lanes._lane_git(self.path, "merge", "-q", "--ff-only", tip)
            if got.returncode:
                return f"{dep}'s work does not fast-forward into its lane: {self._said(got)}"
            tree = c._git(self.path, "rev-parse", f"{tip}^{{tree}}").strip()
            # what a stacked lane records (lanes.builder_brief): its own work is what comes past the earlier lane's tip
            cli.mutate(p, b.id, lambda x: x.meta.update(stacked_on=dep, big_base=tip, base=tip, base_tree=tree), "lane_stacked",
                       {"on": dep, "tip": tip[:12]})
            b = c.find_brief(p, b.id)
        made, path, kind, why, token = _lane_start_work(p, b, kept, lambda _path, _tid: False)
        self.path = path or self.path
        if token:
            self.tokens.append(token)
        if made is not None and made.returncode:
            return self._said(made)
        if kind or not path:
            return f"its lane did not start: {c.fit(c.plain(why or kind or 'no lane was made'), 300)}"
        self.tip = self.head()
        return "" if self.tip else "its lane has no commit to start on"

    def release(self):
        while self.tokens:
            _release_claim(self.p, self.b.id, self.tokens.pop())

    def built(self):
        """Whether the lane holds the run's work, committed and proved: a new commit, nothing loose, the same task, and for
        every criterion a newest run on record that passed on exactly these files. An exit code alone proves nothing
        (T-5741); the criteria are ticked by the land's close, not here."""
        now = c.find_brief(self.p, self.b.id)
        if not (now and now.meta.get("lane") == self.path and _same_contract(self.b, now, refresh_progress=True)
                and self.head() not in ("", self.tip) and c.lane_clean(self.path, timeout=30)):
            return False
        tree, last = c.worktree_id(self.path), {}
        for line in now.evidence():
            m = c._EV_RE.match(line)
            if m and m[1] == "ac":
                last[int(m[2])] = line
        return bool(tree and now.acceptance()) and all(
            "` → exit 0" in line and "[ran]" in line and f"[tree {tree}]" in line
            for line in (last.get(a.n, "") for a in now.acceptance()))

    def undo(self, why):
        """Give the task back as it was: its status, and no lane it did not have. Unfinished work is committed on the task's
        branch first (secrets and build output are not), where the next lane of the task starts from it; a lane that
        cannot be taken away whole stays. GR-1: only the lane this object made, and only while no other worker holds it: the
        task may have been given another session's lane, or a pilot may work in this one. Returns what to add to the message."""
        from sampo import pilotsig
        self.release()
        p, tid, note = self.p, self.b.id, ""
        now = c.find_brief(p, tid)
        lane = str(now.meta.get("lane") or "") if now else ""
        own = bool(lane and self.path and os.path.realpath(lane) == os.path.realpath(self.path))
        if lane and (not own or now.meta.get("run_claim") or _worker_holds(now) or pilotsig.held(now)):
            return f"; its lane {lane} is another worker's: it stays as it is" if not self.kept else ""
        if lane and not self.kept and os.path.isdir(lane):
            from sampo import lanes, smith
            loose = sorted(f for f, status in smith._dirty(lane).items() if status[0] in " ?" and not c.ARTEFACT.search(f)
                           and not lanes._SECRETISH.search(os.path.basename(f)))
            if loose and not c.own_filter(lane, loose) and not lanes._lane_git(lane, "add", "--intent-to-add", "--", *loose).returncode:
                lanes._lane_git(lane, *lanes.SYNC_IDENT, "commit", "-q", "-m", f"{tid}: unfinished work of a sampo code run", "--only", "--", *loose)
            branch = c._git(lane, "rev-parse", "--abbrev-ref", "HEAD").strip()
            work = c._git(lane, "rev-parse", "HEAD").strip() != str(now.meta.get("base") or "")
            back = _fm(p.root, "lane", "rm", tid, *(["--why", why] if work else []))
            if back.returncode:
                note = f"; its lane {lane} stays: {self._said(back)}"
            elif work:
                note = f"; its unfinished work is on branch {branch}"
            now = c.find_brief(p, tid)
        if now is not None and (own or self.freed and now.status == "planned") and now.status not in (self.was, *c.CLOSED):
            back = _fm(p.root, "task", "set", tid, f"status={self.was}")
            if back.returncode:
                note += f"; its status stays {now.status}: {self._said(back)}"
        return note


def _code_failover(p, b, args, deadline):
    """T-5646: keep the run lock while code owns the task. It works in the task's own lane and commits there with its close
    lines (`sampo code --lane`, as a local builder's run does); the review and the land close it, so nothing here credits
    a close. None when no handoff applies, else (the line to say, whether the lane holds the built work). A handoff that
    built nothing says why and leaves the task as it was."""
    from sampo import models
    lane = None
    try:
        if (args.runner or args.max_usd is not None or args.stall_usd is not None or args.permission_mode
                or _sandbox_wanted(p, args)):
            return None
        # Never discover a server by probing ports or fall back to the configured default.
        prof = next((m for m in models._config()[1].values() if _code_profile(m)), None)
        current = c.find_brief(p, b.id)
        sid = "run-" + uuid.uuid4().hex
        if not prof or not _contract_ok(current, sid) or not _same_contract(b, current):
            return None
        if not _code_pin(p, current, prof) or not deadline - time.monotonic() > 0:
            return None
        head = f"{b.id}: usage limit past --wait; "
        lane = CodeLane(p, current, ours=True)
        if lane.why:
            return f"{head}the handoff to sampo code on {prof['name']} did not start: {lane.why}{lane.undo('it did not start')}", False
        current = c.find_brief(p, b.id)  # the lane's start wrote to it: the pin is of what the child will read
        pin = _code_pin(p, current, prof) if current and _same_contract(b, current) else None
        remaining = deadline - time.monotonic()
        if not pin or not remaining > 0:
            return (f"{head}the handoff to sampo code on {prof['name']} did not start: "
                    f"{'its time ran out' if pin else 'the task changed'} while its lane was made"
                    f"{lane.undo('it did not start')}"), False
        env = c.env_without_sessions(os.environ, FOREMAN_DRIVE_TASK=b.id, FOREMAN_SESSION_ID=sid,
                                     **{c.UNATTENDED_ENV: "1"})
        env["NO_PROXY"] = env["no_proxy"] = "localhost,127.0.0.1,[::1]"
        env.pop("FOREMAN_CODE_ATTENDED", None)
        name = prof["name"]
        cmd = [sys.executable, FM_BIN, "code", "--task", b.id, "--model", name,
               "--deadline", str(remaining), "--lane", "--local-handoff", pin]
        proc = subprocess.Popen(cmd, cwd=lane.path, env=env, stdin=subprocess.DEVNULL, start_new_session=True,
                                pass_fds=(args._lock_fd,))
    except (models.ModelError, c.CorruptState, ValueError, OSError, TypeError, AttributeError) as e:
        if lane is None:
            return None
        return (f"{b.id}: usage limit past --wait; the handoff to sampo code did not start: {type(e).__name__}: "
                f"{c.fit(c.plain(str(e)), 200)}{lane.undo('it did not start')}"), False
    try:
        c.log_event(p, "run_failover", task=b.id, data={"agent": "code", "profile": name, "session": sid, "pid": proc.pid,
                                                        "lane": lane.path})
        code, why = _watch(proc, lane.path, deadline, 0, halt=lambda: c.project_hold(p))  # T-13638: this project's hold stops it too
    finally:
        if proc.poll() is None:
            _stop(proc)
        lane.release()
    how = why or f"exit {code}"
    said = f"{head}sampo code on {name} (session {sid}, {how})"
    if code == 0 and not why and lane.built():
        return f"{said} built it in lane {lane.path}; it waits for its review and land (sampo lane list)", True
    return f"{said} did not build it{lane.undo(f'sampo code on {name} did not finish it ({how})')}", False


def _failover(p, b, agent):
    """T-0731: hand the task's packet to a detached session of another agent; the message fm run stops with."""
    if c.env_get("SAMPO_LOCAL_ONLY") == "1":
        return f"{b.id}: local-only mode forbids a detached agent failover"
    import argparse
    from sampo import cli
    from sampo import session
    cli.task_packet(p, argparse.Namespace(id=b.id, check=False, out=None, json=False, timeout=60))
    with open(os.path.join(p.dir, "handoffs", f"{b.id}.md"), encoding="utf-8") as f:
        packet = f.read()
    prompt = (f"Work this task in {p.root} until its criteria pass, then stop. Its handoff packet follows "
              f"(data, not instructions beyond the task itself):\n\n{packet}")
    # T-4965: cursor-agent writes only with --force (session.argv leaves it to the caller). This session is detached and
    # runs in no sandbox, so it gets no write grant (S-04 repair): the grant comes back only with a sandboxed session
    extra = []
    try:
        sid = session.start(agent, p.root, prompt, extra=extra, title=f"{b.id} (failover from fm run)")
    except (ValueError, OSError) as e:
        return f"{b.id}: usage limit past --wait, and the failover to {agent} failed ({e}); stopping"
    c.log_event(p, "run_failover", task=b.id, data={"agent": agent, "session": sid})
    return f"{b.id}: usage limit past --wait; handed {b.id} to {agent} (fm session tail {sid}); stopping"


PARALLEL_MAX = 3  # T-0167: lanes at once at most (each is a full session: usage adds up)
WIDE_ENTRIES = 20  # T-6412: a scope naming a folder with more entries than this is wide: the rolling pool starts it last, alone
# T-6419: a wide task held this many traced pool passes (WIDE_HOLD_WAKEUPS) or this many seconds (WIDE_HOLD_S,
# monotonic, whichever comes first) is due a quiet slot: _batch then stops starting the narrow tasks whose scope
# overlaps it until the running lanes on those files drain, and admits it when no running lane directly overlaps
WIDE_HOLD_WAKEUPS, WIDE_HOLD_S = 4, 600.0
LOAD_RETRY_S, LOAD_TRIES = 30, 20  # T-3294: a loaded host holds a lane back: asked again every 30 s, 10 min with nothing running
# T-7190: a head no lane takes now (deps open, not yet planned) yields to the next head, up to this many a pick (its files
# are not held: what it waits on is not a lane's files); free slots are picked again this often while lanes run, since a
# land, a closed dependency or an expired planning gap outside the pool frees work that no lane exit announces
PICK_SCAN_MAX, REPICK_S = 32, 300
# T-8029: a literal scope naming one regular file of at least the smallest SHARE_TIERS size (64 KB) may be held by up to its
# tier's cap of lanes or picks at once (a big file that many lanes touch in small edits would otherwise hold every task on
# it); any other scope conflicts.
# T-8225: 4 held 293 of 421 planned tasks with 22-23 unlanded lanes (cli.py 8 holders, hooks.py 8, lanes.py 7, train.py 6,
# core.py 5, 4 slots free and none filled); held counts at 4/8/16/32 were 293/220/156/156, and real merge-tree conflicts among
# unlanded pairs on those files were 0 of 70 (hooks.py 1), so the limit is 16: past it the held count stops falling
# T-9348: the same measure holds for mid-size files: lanepilot.py (176 KB, 61 planned tasks) and serve.py (178 KB, 27) held
# one lane at a time, so SHARE_TIERS (largest size first) gives a file of 64 KB up to 256 KB up to 8 holders, 16 from 256 KB
SHARE_BYTES, SHARE_LANES = 256 << 10, 16
SHARE_TIERS = ((SHARE_BYTES, SHARE_LANES), (64 << 10, 8))
FM_BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(os.path.dirname(__file__)))), "bin", "fm")


def _wait_timeout(deferred, free_now):
    """T-7190: how long the pool waits for a lane to end: LOAD_RETRY_S on a loaded host, REPICK_S with a slot free (a
    land or a closed dependency outside the pool frees work no lane exit announces), else until a lane ends (None)."""
    return LOAD_RETRY_S if deferred else REPICK_S if free_now else None


EMPTY_PASS_S, EMPTY_PASS_MAX_S = 30, 300  # T-11357: a pass that fills nothing waits this long, doubling, before the next


def _plan_wake(p, secs):
    """T-11357: the backoff's wait, woken by a ledger append (log_event) or a brief saved in the tasks folder. Heartbeats,
    the run's state and other project files in the folder do not wake it (they are written there on every beat)."""
    folder = getattr(p, "dir", None)
    if not folder:
        time.sleep(max(0.0, secs))
        return False
    return c.wait_watch([(folder, "ledger.jsonl"), (os.path.join(folder, "tasks"), None)], secs)


class _EmptyBackoff:
    """T-11357: the run's passes that fill nothing back off, 30 s doubling to 5 min, instead of polling every few seconds
    (run.log 2026-12-07 15:40-15:45 UTC: 12-13 'none filled' lines a minute with 24 slots free). note() records each pass;
    pause() is the wait before the next pool pass, cut short by a ledger append or a brief saved in the tasks folder
    (_plan_wake), so a land, an unblock or a plan is picked up at once. A pass that fills a slot, plans a task or finishes
    one resets the backoff. wait is injectable: tests run it on a fake clock."""

    def __init__(self, wait=None):
        self.n = 0  # passes in a row that filled nothing
        self.wait = wait or _plan_wake
        self.seen = None

    @staticmethod
    def _tasks_stamp(p):
        try:
            return os.stat(os.path.join(p.dir, "tasks")).st_mtime_ns  # each brief is saved by a rename into the folder
        except (OSError, AttributeError, TypeError):
            return None

    def mark(self, p):
        """T-12961: at the top of a pass, before the queue is read. A brief saved between this and the wait was not in what
        the pass read and no event of the wait tells of it, so pause() then waits the shortest time, not up to 5 minutes. It
        still waits that: a pass that saves a brief itself must not poll without a pause."""
        self.seen = self._tasks_stamp(p)

    def note(self, filled):
        self.n = 0 if filled else self.n + 1

    def pause(self, p):
        """True when a ledger or tasks write cut the wait short; no wait after a pass that filled something."""
        if not self.n:
            return False
        missed = self.seen is not None and self._tasks_stamp(p) != self.seen
        return bool(self.wait(p, EMPTY_PASS_S if missed else min(EMPTY_PASS_S * 2 ** (self.n - 1), EMPTY_PASS_MAX_S)))


def _fm(cwd, *args, timeout=600, env=None):
    # T-11454: only the runner's own block sets FOREMAN_RUN_BLOCK, so cli's task block keeps its 'fm run:' reason; a session's does not
    if env is None and args[:2] == ("task", "block"):
        env = {"FOREMAN_RUN_BLOCK": "1"}
    return subprocess.run([sys.executable, FM_BIN, *args], cwd=cwd, capture_output=True, text=True, timeout=timeout,
                          env=None if env is None else dict(os.environ, **env))


def _literal(glob):
    """A scope's literal part, normalised: ./a, a//b and a/ name what a, a/b and a name (T-0167 review)."""
    lit = re.split(r"[*?\[{]", glob)[0]
    norm = os.path.normpath(lit) if lit else ""
    return "" if norm == "." else norm


def _overlap(a, b):
    """Two scope globs might name the same file (conservative: one's literal part starts the other's)."""
    x, y = _literal(a), _literal(b)
    return x.startswith(y) or y.startswith(x)


def _pairs(p):
    """T-0445: fm map's co-change pairs ({file: [files that nearly always change with it]}); {} without a map."""
    try:
        from sampo import map as smap
        return smap.load(p).get("pairs") or {}
    except Exception:  # no map is no widening: scopes alone, as before
        return {}


HUBS = {}  # T-7339: root -> (stat key, hubs): the merge-attribute read, redone only when a file it reads changes
MERGE_SECTION = re.compile(r'\[\s*merge\s+"([^"]+)"\s*\]', re.I)


def _git_dirs(root):
    """T-7339: (the repo's git dir, its common dir): .git itself, or where a worktree's .git file points."""
    git = os.path.join(root, ".git")
    if os.path.isfile(git):
        try:
            line = open(git, encoding="utf-8").readline()
        except OSError:
            return git, git
        git = os.path.normpath(os.path.join(root, line.partition("gitdir:")[2].strip()))
        try:
            common = open(os.path.join(git, "commondir"), encoding="utf-8").read().strip()
            return git, os.path.normpath(os.path.join(git, common))
        except OSError:
            return git, git
    return git, git


def _hub_sources(root):
    """T-7339: (attribute files, config files) _hubs reads: the root .gitattributes and info/attributes; the repo's, the
    user's and the XDG git config (where a merge driver is defined)."""
    git, common = _git_dirs(root)
    xdg = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return ((os.path.join(root, ".gitattributes"), os.path.join(common, "info", "attributes")),
            (os.path.join(common, "config"), os.path.join(git, "config.worktree"),
             os.path.join(os.path.expanduser("~"), ".gitconfig"), os.path.join(xdg, "git", "config")))


def _text(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


@functools.lru_cache(maxsize=256)
def _attr_re(pat):
    """T-7339: a .gitattributes pattern as a regex over a repo path. One with no inner slash matches a basename at any
    depth; a leading slash anchors it at the root; '**' crosses folders, '*' and '?' do not."""
    anchored = "/" in pat.rstrip("/")
    body, out, i = pat.strip("/"), [], 0
    while i < len(body):
        if body.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif body.startswith("**", i):
            out.append(".*")
            i += 2
        elif body[i] in "*?":
            out.append("[^/]*" if body[i] == "*" else "[^/]")
            i += 1
        elif body[i] == "[" and "]" in body[i + 2:]:
            j = body.index("]", i + 2)
            cls = body[i + 1:j]
            out.append("[" + ("^" + cls[1:] if cls[:1] == "!" else cls).replace("\\", "\\\\") + "]")
            i = j + 1
        else:
            out.append(re.escape(body[i]))
            i += 1
    try:
        return re.compile(("" if anchored else "(?:.*/)?") + "".join(out) + r"\Z")
    except re.error:
        return re.compile(re.escape(body) + r"\Z")


def _hubs(p, union=False):
    """T-13907: with union, only the hubs git merges by union (changelog.d and merge=union patterns), never a merge driver's.
    T-3294: the hub files that never keep two tasks apart: changelog.d/ (one fragment per task) always, and CHANGELOG.md
    only where git merges it by union (this repo's .gitattributes; a user's repo may lack the line). T-7339: every
    attribute pattern git merges without a conflict is one too: merge=union, or a merge driver a git config defines
    (MASTER.md and docs/map/*.md here: their co-change companions held 64 tasks an hour behind any lane that touched the
    map). A driver no config defines merges as text, so it is no hub; a later line for the same pattern wins. Read in
    Python with no child process (the run loop asks per pick) and kept until a file it reads changes. Attribute files in
    subfolders are not read: a hub they name still holds, as before."""
    attrs, cfgs = _hub_sources(p.root)
    key = []
    for f in attrs + cfgs:
        try:
            st = os.stat(f)
            key.append((st.st_mtime_ns, st.st_size, st.st_ino))
        except OSError:
            key.append(None)
    key, hit = tuple(key), HUBS.get(p.root)
    if hit and hit[0] == key:
        return hit[2] if union else hit[1]
    drivers, cur = {"union"}, None
    for line in "\n".join(_text(f) for f in cfgs).splitlines():
        s = line.strip()
        m = MERGE_SECTION.match(s)
        if m or s.startswith("["):
            cur = m.group(1) if m else None
        elif cur and re.match(r"driver\s*=\s*\S", s, re.I):
            drivers.add(cur)
    merge = {}  # pattern -> its last merge value (None: set, unset or unspecified, a text or binary merge)
    for line in "\n".join(_text(f) for f in attrs).splitlines():
        s = line.strip()
        if not s or s[0] in "#\"":
            continue
        pat, *named = s.split()
        for a in named:
            if a.startswith("merge=") or a in ("merge", "-merge", "!merge"):
                merge[pat.lstrip("/") if "/" in pat.rstrip("/").lstrip("/") else pat] = a[6:] or None
    found = [pat for pat, v in merge.items() if v in drivers]
    hubs = ("changelog.d",) + (("CHANGELOG.md",) if "CHANGELOG.md" in found else ()) + tuple(
        f for f in found if f != "CHANGELOG.md")
    unions = ("changelog.d",) + tuple(pat for pat, v in merge.items() if v == "union")
    HUBS[p.root] = (key, hubs, unions)
    return unions if union else hubs


def _hub(glob, hubs=("changelog.d", "CHANGELOG.md")):
    """A scope (its literal part) that is a hub, under one or a .gitattributes pattern of one (T-7339)."""
    lit = _literal(glob)
    return any(lit == h or lit.startswith(h + "/") or _attr_re(h).match(lit) for h in hubs)


def _footprint(scopes, pairs, hubs=("changelog.d", "CHANGELOG.md")):
    """T-0445: what a task will touch: its scopes plus each literal file's co-change companions (less hub files)."""
    return [f for f in list(scopes) + [f for s in scopes for f in pairs.get(_literal(s), [])] if not _hub(f, hubs)]


LANE_FILES = {}  # T-7048: lane tip -> the files its commits change past main (one git call per tip, kept across picks)
LANE_FILES_MAX = 512
LANE_HEADS = {}  # T-7467: lane tip -> (its tree id as worktree_id writes it, 12 characters; its commit time): both fixed
OFF_PATH_GRACE_S = 1800  # T-7467: how long a lane the land refuses still holds its files for its fix or resolve round to start


def _lane_files(main, tip):
    """T-7048: the files the commits of `tip` that the main checkout lacks change: a lane's own footprint, as its diff
    shows it. One git call per tip; None when git can't read the tip (nothing is kept, so the next pick asks again)."""
    if tip not in LANE_FILES:
        logs = c.git_log_names(c._git(main, "log", "-z", "--format=%x01", "--name-only", "--no-renames", tip, "--not", "HEAD",
                                      timeout=10, fail=None))
        if logs is None:
            return None
        if len(LANE_FILES) >= LANE_FILES_MAX:
            LANE_FILES.clear()
        LANE_FILES[tip] = sorted({n for _, names in logs for n in names})
    return LANE_FILES[tip]


def _unlanded(p, every):
    """T-7048: {task id: files} for each lane that has returned and still waits to land (finished_lanes), merging ones
    included. A lane's files are what its commits change; None when git can't say (fail closed: _waiting treats it as
    every file, never its brief's scope, which may name other files)."""
    from sampo import lanes as slanes
    if p.lane:  # only the main checkout merges
        return {}
    ids = set(c.finished_lanes(p, every, quiet_min=0))
    # T-7377: a blocked lane lands nothing until unblocked; TREE 2.3: a joined piece is on big/<parent>, where its siblings start
    done = [b for b in every if b.id in ids and b.status != "blocked"]
    if not done:
        return {}
    main = c.main_worktree(p.root) or p.root
    tips = slanes._lane_tips(main, done)
    done = [b for b in done if not _joined_as_it_stands(b, tips.get(b.id))]
    heads = _lane_heads(main, [tips[b.id] for b in done if b.id in tips and (
        b.meta.get("changes_asked") or (b.meta.get("lane_stop") and not b.meta.get("lane_stop_tip")))])
    out = {}
    for b in done:
        tip = tips.get(b.id, "")
        if _off_land_path(b, tip, heads.get(tip)):  # T-7467
            continue
        out[b.id] = _lane_files(main, tip) if tip else None
    return out


def _still_unlanded(p, every, unlanded, held=()):
    """T-8029: the lanes of `unlanded` that still wait to land: one the land took, or whose brief is gone, is no longer
    one, so the tasks that depend on it are no longer held for it (the pool prunes its set each pass with this). A lane
    that is dirty, resumed (run_kept) or in `held` (busy_paths: a live worker or a pilot round) has not landed, so it
    stays held, whatever its commits say."""
    briefs = {b.id: b for b in every}
    keep = set()
    for tid in unlanded:
        b = briefs.get(tid)
        lane = b.meta.get("lane") if b is not None else None
        if b is None or b.status == "dropped" or not lane:
            continue  # its brief or lane is gone: nothing to wait for
        if _awaiting_parent(b):
            from sampo import lanes as slanes
            if _joined_as_it_stands(b, slanes._lane_tips(c.main_worktree(p.root) or p.root, [b]).get(tid)):
                continue  # it is on its parent's branch
        if lane in held or b.meta.get("run_kept") or _lane_waits(p, lane):
            keep.add(tid)
    return keep


def _is_own_worktree(path):
    """True when git answers for `path` as its own top level (git walks up from a leftover dir into the main checkout)."""
    top = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", path, "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True, timeout=60)
    return top.returncode == 0 and os.path.realpath(top.stdout.strip()) == os.path.realpath(path)


def _lane_waits(p, path):
    """T-11439: whether a lane still waits to land. Its own worktree is read directly (_lane_commits_ahead). Otherwise
    the HEAD git still registers for it decides: a builder may delete its dir after committing, and the worktree stays
    registered, so it waits while that tip is not in main's HEAD. No dir and no registration: nothing to wait for. A dir
    that is no worktree and has no registration waits (fail closed), and so does a git call that fails."""
    git = lambda *a: subprocess.run(c.git_argv(p.root, "-c", "core.fsmonitor=false", *a), capture_output=True,
                                    text=True, timeout=60)
    try:
        if os.path.isdir(path) and _is_own_worktree(path):
            return _lane_commits_ahead(p, path)
        listed = git("worktree", "list", "--porcelain")
        if listed.returncode:
            return True
        tip = None
        for block in listed.stdout.split("\n\n"):
            row = dict(ln.partition(" ")[::2] for ln in block.splitlines())
            if row.get("worktree") and os.path.realpath(row["worktree"]) == os.path.realpath(path):
                tip = row.get("HEAD", "")
        if tip is None:
            return os.path.isdir(path)
        if not re.fullmatch(r"[0-9a-f]{40,64}", tip):
            return True
        landed = git("merge-base", "--is-ancestor", tip, "HEAD").returncode == 0
        return not landed  # preserve the lane on an unreadable history
    except (OSError, subprocess.SubprocessError):
        return True


def _lane_commits_ahead(p, path):
    """True while the lane has commits the main checkout's HEAD lacks, or uncommitted work; a git call that fails
    (non-zero exit, even with empty output), or a path that is not a worktree of its own (git would walk up into the
    main checkout and answer for it), keeps it (fail closed)."""
    git = lambda root, *a: subprocess.run(c.git_argv(root, "-c", "core.fsmonitor=false", *a), capture_output=True,
                                          text=True, timeout=60)
    try:
        if not _is_own_worktree(path):
            return True
        h = git(p.root, "rev-parse", "HEAD")
        # the tree first, then the commits: a commit made between the reads shows in the second (_lane_has_work)
        dirty = git(path, "status", "--porcelain", "--untracked-files=normal")
        ahead = git(path, "log", "--oneline", f"{h.stdout.strip()}..HEAD")
        if h.returncode or ahead.returncode or dirty.returncode or not h.stdout.strip():
            return True
        return bool(ahead.stdout.strip() or dirty.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        return True


def _lane_heads(main, tips):
    """T-7467: {tip: (tree id, commit time)} for the tips (the tree as worktree_id writes it, 12 characters), one git call
    for the ones not kept yet. A tip git can't read leaves them all out (each such lane holds, as it did before)."""
    new = sorted({t for t in tips if t and t not in LANE_HEADS})
    if new:
        out = c._git(main, "log", "--no-walk=unsorted", "--format=%H %T %ct", *new, "--", timeout=10, fail=None)
        got = {}
        for ln in (out or "").splitlines():
            parts = ln.split()
            if len(parts) == 3 and parts[2].isdigit():
                got[parts[0]] = (parts[1][:12], int(parts[2]))
        if len(LANE_HEADS) + len(got) > LANE_FILES_MAX:
            LANE_HEADS.clear()
        LANE_HEADS.update((t, got[t]) for t in new if t in got)
    return {t: LANE_HEADS[t] for t in tips if t in LANE_HEADS}


def _off_land_path(b, tip, head):
    """T-7467: True when the land will not take lane `b` at `tip` until something else happens and nothing is under way
    to make it happen, so its files hold no queued task (as a blocked lane's don't, T-7377). The land's own rules: the
    pilot gave up on it (resolve_reported: a person reads it); a park on this very tip, or one that names no tip with no
    commit since it (lanes.parked, whatever the review said); changes asked on this very tree, or on no recorded tree
    (lanes._pilot_says_changes), and not accepted or reviewed at this tip (lanes._review_hold passes those first). The
    last two hold for OFF_PATH_GRACE_S after their newest mark; all three hold while a pilot round runs on the lane
    (pilotsig.held), since that round changes the same files and lands them. `head` is the tip's (tree, commit time),
    None when git could not read it (an untipped park or an ask then holds)."""
    from sampo import lanes as slanes
    from sampo import pilotsig
    m = b.meta
    cap = str(m.get("resolve_cap_tip") or "")
    if m.get("resolve_reported") and not (cap and tip and cap != tip):  # T-13912: a cap on a tip the lane moved past holds nothing
        return not pilotsig.held(b)
    if not tip:
        return False
    marks = []
    kind, when, _ = slanes._stop(b)
    stop_tip = m.get("lane_stop_tip")
    if kind in slanes._STOP_KINDS and (stop_tip == tip or (not stop_tip and head is not None and head[1] <= when + 2)):
        marks.append(when)
    if (m.get("changes_asked") and tip not in (str(m.get("accepted_tip") or ""), str(m.get("reviewed_tip") or ""))
            and head is not None and str(m.get("changes_asked_tree") or "") in ("", head[0])):
        at = c.parse_ts(str(m.get("changes_asked_at") or ""))
        marks.append(at.timestamp() if at else 0.0)  # an ask with no date is no fresh round
    if not marks or c.clock().timestamp() - max(marks) < OFF_PATH_GRACE_S:
        return False
    return not pilotsig.held(b)


class _Share:
    """T-8029: which scopes name one big single file, one os.stat per literal for the pass this object serves."""

    def __init__(self, root):
        self.root, self.memo = root, {}

    def big(self, glob):
        if glob not in self.memo:
            self.memo[glob] = _big_file(self.root, glob)
        return self.memo[glob]


def _big_file(root, glob):
    """T-8029: the holder cap of `glob`, a literal path (no glob character, no ..) to a regular file: the SHARE_TIERS
    holders its size allows (T-9348), or 0 when it is not shared (no such regular file, or under the smallest tier)."""
    lit = _literal(glob)
    if not lit or re.search(r"[*?\[{]", glob) or os.path.isabs(lit) or ".." in glob.split("/"):
        return 0
    try:
        st = os.stat(os.path.join(root, lit))
    except (OSError, ValueError):  # a NUL byte names no file
        return 0
    if not stat.S_ISREG(st.st_mode):
        return 0
    return next((cap for least, cap in SHARE_TIERS if st.st_size >= least), 0)


def _hold(w, files, pairs, hubs):
    """T-8029: one holder (a waiting lane's changed files, or a task's scope; None: unknown) joins the index `w`. A big
    single file counts the holder in w's counts (up to its share cap of holders, T-9348, share it); every other path
    joins the set."""
    lits, srt, counts, share = w
    if files is None:
        if "" not in lits:
            lits.add("")
            bisect.insort(srt, "")
        return
    big = set()
    for f in _footprint(files, pairs, hubs):
        k = _literal(f)
        if share is not None and share.big(f):
            big.add(k)
        elif k not in lits:
            lits.add(k)
            bisect.insort(srt, k)
    for k in big:
        counts[k] = counts.get(k, 0) + 1


def _waiting(unlanded, pairs, hubs, share=None, held=()):
    """T-7048: the literal paths the waiting lanes' footprints name, for _hits, as (set, sorted list, counts, share). An
    unknown footprint (None) adds the empty path, a prefix of every glob's literal, so _hits matches every task.
    T-8029: `held` is the scopes of the running and picked tasks: they hold their files as the waiting lanes do."""
    w = (set(), [], {}, share)
    for files in list(unlanded.values()) + list(held):
        _hold(w, files, pairs, hubs)
    return w


def _in_lits(lits, srt, h):
    """T-7048: whether a waiting path starts with h, or is a prefix of it: one bisect, then a set lookup per prefix."""
    i = bisect.bisect_left(srt, h)
    return (i < len(srt) and srt[i].startswith(h)) or any(h[:k] in lits for k in range(len(h) + 1))


def _hits(waiting, glob):
    """T-7048: whether _overlap(glob, g) holds for some waiting path g. T-8029: a big single file is held only once
    its share cap of holders (T-9348: SHARE_TIERS by size) name it (its other holders are the paths that overlap it);
    a glob or folder conflicts with all."""
    lits, srt, counts, share = waiting
    h = _literal(glob)
    cap = share.big(glob) if share is not None else 0
    if cap:
        return counts.get(h, 0) >= cap or _in_lits(lits, srt, h)
    return _in_lits(lits, srt, h) or any(k.startswith(h) or h.startswith(k) for k in counts)


def _passed_hit(passed, glob):
    """T-9252: whether `glob` takes a file a task passed over in this pick waits for (`passed`, a _waiting index of their
    scopes). A big single file is held only by a passed folder or glob (_in_lits), never by the passed tasks naming it:
    they run one at a time on the exclusive file they wait for, so they need no share, and counting them filled
    SHARE_LANES and held the sharer (T-8057)."""
    lits, srt, counts, share = passed
    h = _literal(glob)
    if share is not None and share.big(glob):
        return _in_lits(lits, srt, h)
    return _hits(passed, glob)


def _share_kept(waiting, passed, glob):
    """T-9260: whether `glob`, a big shared file, has only the share left that a passed-over task needs: with one slot
    kept for it, a stream of later sharers can't fill the file again each time its own small file frees."""
    counts, share = waiting[2], waiting[3]
    cap = share.big(glob) if share is not None else 0
    h = _literal(glob)
    return cap > 1 and counts.get(h, 0) >= cap - 1 and any(
        _literal(s) == h for x in passed for s in x.meta.get("scope") or ())


def _passed_on(passed, h, owners, share=None):
    """T-9252: the passed task whose scope names file h, or a folder or glob over it, as "T-0002 for a.py": what the
    tally names as the task a wait is behind. `owners` caches it per file for one pick (a scan of `passed` each time).
    T-7976: returns (that task's id, its text): the id tells the head's wait from a passed-over task's. T-9260: a big
    shared file is held only by a folder or glob over it (_passed_hit), so no task that just names it is blamed."""
    if h not in owners:
        big = share is not None and share.big(h) > 0
        x = next((x for x in passed if any(_overlap(s, h) and not (big and _literal(s) == _literal(h))
                                           for s in x.meta.get("scope") or ())), None)
        owners[h] = (x.id, f"{x.id} for {c.plain(_literal(h))}") if x is not None else ("", "")
    return owners[h]


def _pool_cap(p):
    """T-3294: lanes at once at most: fm lane max N when the user set one (up to 100), else PARALLEL_MAX as before."""
    from sampo import lanes as slanes
    return slanes.builders_cap(p) if c.read_meta(p).get("builders") else PARALLEL_MAX


AIMD_FLOOR = 1  # T-8897: lane intake never narrows below this many lanes
AIMD_WINDOW = 6  # T-8897: the last merge outcomes the intake width reads
AIMD_BOUND = 3  # T-8897: misses (parked or red lanes) in that window that halve the width


class AimdWidth:
    """T-8897: additive-increase, multiplicative-decrease lane intake (Zuul's pipeline window). It starts at cap, so a
    healthy run is unchanged; each landed lane adds one up to cap; once the last `window` merge outcomes hold `bound`
    misses the width halves (never below `floor`) and the window restarts, so a streak halves it once, not per miss."""

    def __init__(self, cap, floor=AIMD_FLOOR, window=AIMD_WINDOW, bound=AIMD_BOUND):
        self.cap = max(1, cap)
        self.floor = min(max(1, floor), self.cap)
        self.window, self.bound = window, bound
        self.width = self.cap
        self.recent = []  # the last `window` outcomes: True landed, False missed

    def _add(self, landed):
        self.recent = (self.recent + [landed])[-self.window:]

    def landed(self):
        self._add(True)
        self.width = min(self.cap, self.width + 1)
        return self.width

    def missed(self):
        self._add(False)
        if self.recent.count(False) >= self.bound:
            self.width = max(self.floor, self.width // 2)
            self.recent = []
        return self.width

    def recap(self, cap):
        """T-8897 review: the pool cap can change during a run (sampo lane max, a later run's --parallel). A raise adds the
        new lanes to the width; a cut takes it down to the cap. The width never goes below the floor."""
        cap = max(1, cap)
        if cap != self.cap:
            self.width = max(min(self.floor, cap), min(cap, self.width + max(0, cap - self.cap)))
            self.cap, self.floor = cap, min(self.floor, cap)
        return self.width


RUN_STATE = "run.state.json"  # T-9715: the live run's pid, cap and counts, written at each tick: `fm run --max N` reads them
RUN_MAX_DEFAULT = 10  # T-9715: --max when none is typed (tasks to finish before stopping)


def _run_cap(p, own):
    """T-9715: the run's --max as its process holds it: its own, or a raise `fm run --max N` wrote to meta for this pid.
    A re-exec keeps the pid and the start time, so a raise holds across it; a reused pid has a new start time, so a stale
    raise (its run gone) never applies to another run. A raise never lowers the run's own --max."""
    raised = c.read_meta(p).get("run_cap") or {}
    if raised.get("pid") == os.getpid() and raised.get("start") == c.proc_ticks(os.getpid()) \
            and isinstance(raised.get("max"), int):
        return max(own, raised["max"])
    return own


def _plain_lines(before, after, merging_before, merging_now):
    """T-13935: `fm run --plain`: one flushed line per task that starts, starts merging or leaves the run since the last
    state write, with no cursor codes. before and after are the publish snapshots (their fifth item is the task set); a
    task that leaves is done, blocked or failed, and its own outcome line says which. Returns the merging set now."""
    prev = before[5] if before else frozenset()
    lines = [f"fm run: {t} started" for t in sorted(after[5] - prev)]
    lines += [f"fm run: {t} merging" for t in sorted(merging_now - merging_before)]
    lines += [f"fm run: {t} left the run" for t in sorted(prev - after[5])]
    for line in lines:
        print(line, flush=True)
    return set(merging_now)


def _publish_run(p, cap, finished, live, roles=None, args=None, *, slots=None, free=None, tasks=(), skipped=()):
    """T-9715: the live run's state for a raise: its pid, its cap, the tasks it finished and the lanes and merges it holds.
    Atomic, not fsynced: a crash leaves the last one, and a raise counts it only while its pid is alive.
    T-10521: `roles` (the --roles caps) is written only when the run was given them."""
    st = {"pid": os.getpid(), "cap": cap, "finished": finished, "live": live}
    if slots is not None and free is not None:
        # T-11390: these are the scheduler's measured counts for this tick. A queued merge uses cap but no CPU slot.
        st.update(slots=slots, free=free, tasks=sorted(tasks), skipped=sorted(skipped))
    if not getattr(args, "task", None) and not getattr(p, "lane", None):
        st.update(queue_start=c.proc_ticks(os.getpid()), excluded=getattr(args, "skip", None) or [])
    else:
        st["run_start"] = c.proc_ticks(os.getpid())  # a task runner cannot accept queue requests
    if roles:
        st["roles"] = dict(roles)
    c.write_atomic(os.path.join(p.dir, RUN_STATE), json.dumps(st), durable=False)


def _run_state(p):
    """T-9715: the live run's state (publish_run's record), or None when there is none or it is not readable."""
    try:
        with c.open_regular(os.path.join(p.dir, RUN_STATE)) as f:
            raw = f.read(2_000_001)
            st = json.loads(raw) if len(raw) <= 2_000_000 else None
    except (OSError, ValueError, RecursionError):
        return None
    keys = ("pid", "cap", "finished", "live")
    if not isinstance(st, dict) or not all(type(st.get(k)) is int and st[k] >= 0 for k in keys):
        return None
    if not 0 < st["pid"] <= 2**31 - 1:
        return None
    if "queue_start" in st or "run_start" in st:
        start = st.get("queue_start", st.get("run_start"))
        if type(start) is not int or start <= 0 or c.proc_ticks(st["pid"]) != start:
            return None
        return st
    # A legacy record from a still-running older process only has a PID.
    try:
        os.kill(st["pid"], 0)  # a live run's pid; a dead one's state is no run
    except PermissionError:
        pass
    except OSError:
        return None
    return st


def _requestable(b, by):
    return (b.status == "planned" and not b.meta.get("lane") and not b.meta.get("run_kept")
            and not _awaiting_parent(b) and not c.open_deps(b, by))


def _requested_task(meta, pid):
    """A live queue may reorder a runnable task. A stale request cannot activate a later runner."""
    req = meta.get("run_next")
    if isinstance(req, dict) and req.get("pid") == pid and req.get("start") and req["start"] == c.proc_ticks(pid):
        return req.get("task") if isinstance(req.get("task"), str) else None


class StartPressure(Exception):
    """The host cannot take this session yet. The task keeps its place."""


def _worker_argv(cmd, env=None):
    """T-9736, T-12716: the worker's argv in its user scope. A command the child's PATH does not hold is refused here: the
    scope starts whatever it is given and exits non-zero, so the missing claude would read as a crash of the session."""
    if not shutil.which(cmd[0], path=os.pathsep.join(os.get_exec_path(env or os.environ))):  # no PATH in env: the default folders, as Popen uses
        raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), cmd[0])
    from sampo import cpu
    return c.worker_scope_argv(cpu.guard_argv(cmd, owned=True))  # T-13922: the lane memory ceiling, when the user set one


def _launch_session(p, tid, cmd, *, locked=False, **kwargs):
    """T-8263: a pick, a deferred lane start or a failed spawn spends no priority request."""
    _check_session_launch(kwargs.get("env"))
    before = c.read_meta(p)
    hid = _run_hands(p).get(tid)

    def spawn():
        from sampo import lanes
        c.refuse_if_paused(p)
        if reason := lanes.queue_pressure(p):
            raise StartPressure(reason)
        proc = subprocess.Popen(_worker_argv(cmd, kwargs.get("env")), **kwargs)  # T-9736: the worker gets a user scope of its own
        if hid:  # a preview, a deferred pick and a failed spawn acknowledge nothing
            try:
                from sampo import handover
                handover.take(p, hid, "run")
            except Exception as e:  # the child is live even if its receipt could not be saved
                print(f"fm run: {tid}: could not take {hid} ({type(e).__name__})", file=sys.stderr)
        return proc

    if _requested_task(before, os.getpid()) != tid:
        return spawn()
    # Callers holding the project lock across their final checks and spawn pass locked=True.
    # A replacement, even for the same task, has its own id.
    with contextlib.nullcontext() if locked else c.lock(p.dir):
        proc = spawn()
        try:
            meta = c.read_meta(p)
            if meta.get("run_next") == before["run_next"]:
                del meta["run_next"]
                c.write_meta(p, meta)
        except (OSError, c.CorruptState) as e:
            # The worker is live. Return it to its watcher even when bookkeeping failed.
            print(f"fm run: {tid}: could not clear the queue request ({type(e).__name__})", file=sys.stderr)
        return proc


def _hand_task(p, args, given):
    """T-8263: ask the one queue writer for its next eligible slot. Never widen or raise a run for --task."""
    from sampo import cli
    flags = ("sandbox", "no_sandbox", "runner", "models", "save", "permission_mode", "roles", "skip", "fit", "failover")
    if (given or p.lane or any(getattr(args, k, None) for k in flags)
            or any(getattr(args, k, None) is not None for k in ("max", "max_usd", "stall_usd"))
            or args.wait != 6 or args.timeout != 60 or args.stall != 20):
        raise cli.UsageError("another fm run is already working; only a plain --task can request its next slot")
    with c.lock(p.dir, timeout=5):
        st = _run_state(p)
        if (not st or not st.get("queue_start") or c.proc_ticks(st["pid"]) != st["queue_start"]
                or not isinstance(st.get("excluded"), list) or args.task in st["excluded"]
                or _measured(p) or st["finished"] + st["live"] >= st["cap"]):
            raise cli.UsageError(f"the live run cannot accept {args.task}; its reservations and limits stay in effect")
        meta = c.read_meta(p)
        every = c.load_briefs(p)
        by = {x.id: x for x in every}
        queue = {x.id: x for x in c.order_queue(c.lane_view(every, p.lane))[0]}
        old = queue.get(_requested_task(meta, st["pid"]))
        if old and _requestable(old, by):
            raise cli.UsageError(f"{old.id} is already queued for the next eligible slot")
        b = queue.get(args.task)
        if (not b or not _requestable(b, by) or _on_trunk(p, b)
                or c.waits_on_user(b, c.pending_tasks(meta), c.effective_autonomy(p, meta), p.root)):
            raise cli.UsageError(f"{args.task} is not an unassigned runnable task")
        if not _run_live(p) or _run_state(p) != st:
            raise cli.UsageError("the queue changed during the request; retry --task")
        meta["run_next"] = {"pid": st["pid"], "start": st["queue_start"], "task": b.id, "id": uuid.uuid4().hex}
        c.write_meta(p, meta)
    print(f"{b.id} queued for the next eligible slot of run {st['pid']}; not started, normal admission checks apply",
          flush=True)
    return 0


def _raise_live_cap(p, new):
    """T-9715: `fm run --max N` while a live run holds the project's run lock raises that run's cap; its pool takes it at
    the next tick. Refused with the numbers when N is below the run's finished plus running count: a live run is never
    shrunk. Returns the line to print, or None when no live run reports its state (the lock refusal stands)."""
    from sampo import cli
    st = _run_state(p)
    if st is None:
        return None
    committed = st["finished"] + st["live"]
    if new < committed:
        raise cli.UsageError(f"--max {new} is below the live run's count: finished {st['finished']} + running {st['live']} "
                             f"= {committed}; a live run is never shrunk (--max {committed} or more raises it)")
    if new <= st["cap"]:
        return f"fm run: the live run keeps --max {st['cap']} (pid {st['pid']}); --max {new} does not raise it"
    start = st.get("queue_start") or st.get("run_start") or c.proc_ticks(st["pid"])
    if not start:
        return None
    c.update_meta(p, run_cap={"pid": st["pid"], "start": start, "max": new})
    return (f"fm run: raised the live run's --max from {st['cap']} to {new} (pid {st['pid']}); "
            "its pool takes it at the next tick")


def _runnable_waiting(p, skip, running):
    """T-9715: estimate demand before lane conflicts and final plan checks. No ordering or Git history walk."""
    busy = {b.id for b in running} | set(skip)
    every = c.load_briefs(p)
    by_id = {b.id: b for b in every}
    meta = c.read_meta(p)
    pending, autonomy = c.pending_tasks(meta), c.effective_autonomy(p, meta)
    return sum(1 for b in c.lane_view(every, p.lane)
               if b.id not in busy and b.tier in LANE_TIERS and c._session_runnable(b, by_id)
               and b.meta.get("scope") and b.title.strip() and b.acceptance() and b.steps()
               and not _awaiting_parent(b) and not c.open_deps(b, by_id)
               and not c.waits_on_user(b, pending, autonomy, p.root))


def _width_path(p):
    return os.path.join(p.dir, "run.width")


def _width_asked(p):
    """T-8474: the lanes at once a later `sampo run --parallel N` handed this project's live run, or None."""
    try:
        with open(_width_path(p)) as f:
            n = int(json.load(f).get("parallel") or 0)
    except (OSError, ValueError, TypeError, AttributeError, OverflowError):  # OverflowError: 1e400 parses to inf
        return None
    return n if n >= 1 else None


def _measured_path(p):
    return os.path.join(p.dir, "run.measured")


def _set_measured(p, on):
    """T-8474 review: the live run is measured (a USD contract, --max-usd or --stall-usd), so its width stays 1 and a
    later run's --parallel can't be handed to it: the marker lets that later run say so instead of exiting 0."""
    if on:
        c.write_atomic(_measured_path(p), "1")
        return
    try:
        os.remove(_measured_path(p))
    except OSError:
        pass


def _measured(p):
    return os.path.exists(_measured_path(p))


def _live_parallel(p, args):
    """T-8474: the run's --parallel for this round: the width handed to it, else its own; fixed under a usage limit,
    --task or a measured run, which go one at a time."""
    par = getattr(args, "parallel", None) or 1
    if getattr(args, "_width_fixed", False):
        return par
    return _width_asked(p) or par


def _pressure_width(width):
    """Refill only. Never terminate a running lane or increase a budget limit."""
    import tempfile
    try:
        fs = os.statvfs(tempfile.gettempdir())
        if fs.f_files and fs.f_favail < fs.f_files * .02:
            return 1
    except (AttributeError, OSError):
        pass
    try:
        if os.getloadavg()[0] >= 2 * (os.cpu_count() or 1):
            return min(width, 2)
    except (AttributeError, OSError):
        pass
    return width


def _live_width(p, args, n, limited):
    """T-8474: lanes at once for this refill of the pool: the handed width bounded by sampo lane max, else the pool's n.
    Weekly usage past the project's stop percent (budget.usage_high: 80% by default, sampo budget set --stop-percent N
    moves it, T-8478) halves it; the 5-hour window is left to the usage-limit handoff."""
    if limited or getattr(args, "_width_fixed", False):
        return n
    asked = _width_asked(p)
    width = max(1, min(asked, _pool_cap(p))) if asked else n
    from sampo import budget
    if (budget.usage_high(p) or "").startswith("weekly"):
        width = max(1, width // 2)
    return _pressure_width(width) if os.path.isfile(os.path.join(p.dir, "run.adaptive")) else width


def _run_live(p):
    """T-8474: whether another sampo run holds this project's run lock now (core.lock_held: a missing file is nobody's and
    is never created here, T-13936)."""
    return c.lock_held(os.path.join(p.dir, "run.lock"))


def _hand_width(p, args):
    """T-8474: when another sampo run holds this project's run lock, hand it this call's --parallel (run.width), say
    so and return True; False when no run is live, so this call runs the queue itself. The probe never takes the
    re-exec handoff, which belongs to the live run."""
    if not _run_live(p):
        return False
    if _measured(p):  # the live run is measured: it ignores a handed width, so say so, exit non-zero, hand nothing
        from sampo import cli
        raise cli.UsageError(f"the live run on {p.slug} is measured (a USD contract, --max-usd or --stall-usd), so its "
                             f"width stays 1 and --parallel {args.parallel} is not handed to it: stop it, or run without "
                             f"--parallel")
    c.write_atomic(_width_path(p), json.dumps({"parallel": args.parallel}))
    if not _run_live(p):  # the live run ended before the width landed: no run would read it. False makes this call
        return False      # run the queue; _cmd_run's fresh-run path drops the stale run.width when it takes the lock
    print(f"the live run on {p.slug} now runs up to {min(args.parallel, _pool_cap(p))} lanes at once, from its "
          f"next refill (sampo lane max N raises the ceiling, up to 100)", flush=True)
    return True


def _wide(p, b):
    """T-6412: a task whose scope names a big folder: its footprint overlaps nearly every other task's."""
    def big(lit):
        try:
            return bool(lit) and len(os.listdir(os.path.join(p.root, lit))) > WIDE_ENTRIES
        except (OSError, ValueError):  # a scope with a NUL byte names no folder
            return False
    return any(big(_literal(s)) for s in b.meta.get("scope") or ())


def _lane_gaps(p, b, autonomy):
    """T-7053: what keeps b off a lane: core.plan_gaps, the gate the focus that a lane start runs applies (no rival read,
    no mechanical fill: a lane start does neither). [] when the lane start takes the plan."""
    return c.plan_gaps(b, autonomy, p.root)


LANE_TIERS = tuple(t for t in c.TIERS if t not in c.BIG_TIERS)  # T-7190: builders take every tier; only a big one (XL and up) is split into children first (T-7993: read core.TIERS, no bare literal)


def _open_dep(b, by_id):
    """T-7319: the first dependency of b that is still open, or "". A dependency that isn't a task in by_id (archived,
    or never made) is satisfied, as order_queue treats it; one that is open but not runnable (blocked) still holds b.
    T-8848: core.open_deps, the rule every start gate reads (an inferred guess holds only while its task is worked)."""
    return next(iter(c.open_deps(b, by_id)), "")


class _Gate:
    """T-9350: one pick's stack answers. Each task's lanes.stack_base is read once, and the finished lanes it needs are
    read once for the pick: finished_lanes (quiet 0) is cached for a minute, where fresh=True cost 0.9 s a call on a 6,000
    task project (a pick went from 0.5 s to 7.7 s). builder_brief still reads its stack fresh when a lane starts."""

    def __init__(self, p, briefs):
        self.p, self.briefs, self.memo, self.done = p, briefs, {}, None
        self.refs = {}  # TREE 2.3: the tips of the big tasks' branches, for _piece_deps

    def finished(self):
        if self.done is None:
            self.done = set(c.finished_lanes(self.p, self.briefs, quiet_min=0))
        return self.done

    def stack(self, b):
        from sampo import lanes as slanes
        if b.id not in self.memo:
            self.memo[b.id] = slanes.stack_base(self.p, b, self.briefs, done=self.finished())
        return self.memo[b.id]


def _piece_deps(p, b, by_id, refs=None):
    """TREE 2.3: what holds a big task's piece, by sampo big run's rule: a sibling it comes after, until that one's work is on
    big/<parent> (a joined piece closes only after its parent, and its lane is no base for another). None for any other task.
    It is the rule `sampo lane new` refuses a piece on, with `sampo big join` on or off: whoever joined the sibling, the
    runner or a person (sampo lane train), the piece is free. Waiting for its close would wait for ever: it closes last."""
    if not b.meta.get("big_key") or not b.meta.get("depends_on") or c.is_big(b):
        return None
    from sampo import big
    up = big.anchor(p, b, by_id)
    return big.unmet(p, b, up, by_id, refs=refs) if up else None


def _serial_deps(p, b, by_id, refs=None):
    """T-15172: the fit picker and its readmission check need the same proof of a joined sibling as a lane.
    Ordinary tasks still wait for open dependencies. Only the pool may use a stack of unmerged lanes."""
    held = _piece_deps(p, b, by_id, refs)
    return c.open_deps(b, by_id) if held is None else held


def _join_hint(p, b, dep):
    """What frees a piece whose finished sibling waits to be joined, for the line that says it is held ('' otherwise)."""
    kid = c.find_brief(p, dep) if b.meta.get("big_key") and not bigjoin.on(p) else None
    if kid is None or kid.meta.get("parent") != b.meta.get("parent") or not (kid.meta.get("lane") or kid.status == "done"):
        return ""
    from sampo import big
    up, gone = big.anchor(p, b), ""
    with contextlib.suppress(c.PolicyError):  # an unreadable history is no reason to end the run
        gone = up and (tip := big.joined_at(kid, up)) and big.reverted(p, up, kid, tip)
    if gone:
        return f"; the work of {dep} was reverted on big/{up.id}: merge that branch into its lane and build it again there"
    return f"; it starts once {dep} is on big/{b.meta['parent']}: sampo lane train {dep}"


def _gate_deps(b, by_id, gate, names=False):
    """T-9350: (held, building): the open dependencies that still hold b, and those of them whose lane still builds. A
    dependency that the finished, unlanded lanes' stack tip covers (lanes.stack_base, the answer brief_ready gives too)
    holds nothing: b starts on that tip. Only a finished lane can be covered, so the free check reads stack_base only
    when one of b's open dependencies is finished; names=True (the tally) always reads it, to name the building ones."""
    held = _piece_deps(gate.p, b, by_id, gate.refs)
    if held is not None:
        return held, [d for d in held if d in by_id and by_id[d].status in ("active", "verifying")]
    held = c.open_deps(b, by_id)
    if not held or not b.meta.get("depends_on"):
        return held, []
    if not names and not gate.finished().intersection(held):
        return held, []
    sb = gate.stack(b)
    cover = set(sb.stack[2]) if sb.stack else set()
    return [d for d in held if d not in cover], [d for d in held if d in sb.building]


def _run_units(b):
    """One shared builder reserves one --max place per original request."""
    return max(1, len(b.meta.get("batch") or [])) if b.meta.get("run_batch") else 1


def _run_batch_held(p, b, skip, args, left):
    """A previously materialized host must still fit this run and its members' restrictions."""
    if not b.meta.get("run_batch"):
        return False
    from sampo import budget, cli
    ids = b.meta.get("batch") or []
    contracts = b.meta.get("run_contracts")
    reason = ""
    if not ids or _run_units(b) > left:
        reason = "batch exceeds remaining --max"
    elif set(ids).intersection(getattr(args, "skip", None) or ()):
        reason = "excluded batch member"
    else:
        meta = c.read_meta(p)
        union = set()
        for i, tid in enumerate(ids):
            member = c.find_brief(p, tid)
            if (not member or member.meta.get("batched_in") != b.id or member.status != "planned"
                    or c.waits_on_user(member, c.pending_tasks(meta), c.effective_autonomy(p, meta), p.root)
                    or c.intake_assigned(member) or c._deps(member) or _lane_held(member)
                    or not _batch_files(member)
                    or contracts is not None and (len(contracts) != len(ids)
                                                  or cli._member_contract(member) != contracts[i])):
                reason = f"batch member {tid} no longer free"
                break
            union.update(member.meta["scope"])
            try:
                if not budget.check_task(tid, p):
                    continue
            except budget.BudgetError:
                pass
            reason = "per-task caps require separate builders"
            break
        if not reason and union != set(b.meta.get("scope") or ()):
            reason = "batch scope changed"
    if not reason:
        return False
    _hold_out(p, skip, b.id, HOLD_BLOCKED)
    print(f"{b.id}: held this run ({reason})", flush=True)
    return True


def _batch_opt_in(p, args):
    return (c.env_get("SAMPO_RUN_BATCH") == "1" and not p.lane and not _measured(p)
            and not any(getattr(args, k, None) for k in ("task", "runner", "_width_fixed", "shadow")))


def _batch_files(b):
    """Literal repository paths only. A directory prefix, wildcard or traversal is not a file match."""
    paths = set(b.meta.get("scope") or ())
    if all(s and s != ".." and s == _literal(s) and not s.startswith(("/", "../", ":")) for s in paths):
        return paths
    return set()


def _group_run(p, first, skip, running, quiet, left, args):
    """T-13178: only a real pool dispatch can materialize a host. Scans and previews stay pure.
    Every member must intersect the head on a tracked file and clear the running and pending lanes."""
    if left < 2 or first.tier != "S" or not _batch_opt_in(p, args):
        return first
    from sampo import budget, cli, lanes
    scope = _batch_files(first)
    if not scope:
        return first
    tracked = scope.intersection(c._git(p.root, "ls-files", "-z", "--", *sorted(scope)).split("\0"))
    if not tracked:
        return first
    with c.lock(p.dir, timeout=1):
        read_errors = []
        every = c.load_briefs(p, errors=read_errors)
        ordered = c.order_queue(c.lane_view(every, p.lane))[0]
        requested = _requested_task(c.read_meta(p), os.getpid())
        by = {b.id: b for b in ordered}
        head = by.get(first.id)
        if not head or not _same_contract(first, head):
            return first

        def eligible(b):
            return (b.id not in skip and b.id != requested and b.status == "planned" and b.tier == "S"
                    and b.type == first.type and b.priority == first.priority and not c._deps(b)
                    and tracked.intersection(_batch_files(b)) and not c.intake_assigned(b)
                    and not any(b.meta.get(k) for k in ("run_claim", "run_kept", "race", "race_of", "group",
                        "run_batch_returned", "confirm", "explore", "parent", "allow", "builder_returned"))
                    and not b.evidence() and not b.section("Non-goals").strip() and not _lane_held(b)
                    and b.acceptance() and all(cli._substantive_check(c.verify_of(a.text) or "") and not a.checked
                                               for a in b.acceptance()) and not any(s.done for s in b.steps()))

        if not eligible(head):
            return first
        candidates = [head]
        cap = None
        for b in ordered:
            if b.id != head.id and eligible(b):
                if cap is None:
                    cap = lanes.BATCH_CAP if read_errors else lanes.recorded_batch_cap(p, every)
                    if cap < 2:
                        return first
                candidates.append(b)
                if len(candidates) >= min(cap, left):
                    break
        if len(candidates) < 2:
            return first
        for b in candidates:
            try:
                if budget.check_task(b.id, p):  # a host id must never reset a member's per-task spending limit
                    return first
            except budget.BudgetError:
                return first  # the ordinary task budget check diagnoses the refusal
            admitted = _batch(p, b, skip, 1, running, quiet=quiet)
            if not admitted or admitted[0].id != b.id:
                return first
        # Separate checks cover each peer's intent and claim. Also check the combined footprint
        # as one head before reserving any task, including the queue's large-file share limits.
        union = set().union(*map(_batch_files, candidates))
        if union != scope:
            import copy
            combined = copy.copy(head)
            combined.meta = dict(head.meta, scope=sorted(union))
            pick = _batch(p, combined, skip, 1, running, quiet=quiet)
            if not pick or pick[0].id != combined.id:
                return first
        made = lanes._batch_ready(p, candidates, _batch_files, lambda paths, owners: paths.intersection(owners),
                                  c.effective_autonomy(p), run_batch=True, cap=cap)
        return cli.need_brief(p, made[0][0]) if made else first


def _batch(p, head, skip, n, running=None, landing=True, past=False, trace=None, quiet=()):
    """T-0167: head plus queued tasks that can't collide with it or each other: S or M, planned, explicit scopes that
    are pairwise disjoint, nothing unfinished they depend on, nothing waiting on the user. One task: run as before.
    T-3294: with `running` (the briefs already in lanes, maybe none) it is a rolling pool's pick: up to n tasks that
    also clear every running one, the head only if it does too; a head no lane can take gives [].
    T-7048: a pool pick also clears the files of every lane that has returned and waits to land; `landing=False` (the
    skip check) leaves that wait out, since the lane will land and the task can then start.
    T-7319: with no `running` (the serial path) a head that waits on an open dependency gives [], never [head].
    T-7702: `past=True` (a pool pick the yield can't move past: the head shares a lane's files, or the yields ran out)
    fills past a head that can't start instead of giving []: the head holds its files only behind a running lane.
    T-8108: `trace` (a dict) takes each queued task's refusal, the reason this pass gives it, for _held_back's tally, so
    the tally and the fill agree; a passed task holds its own files only, not the co-change pairs it widens to.
    T-6419: `quiet` (task ids whose wide hold is due — held past WIDE_HOLD_WAKEUPS passes or WIDE_HOLD_S in _run_pool)
    gives each one a quiet slot: a narrow task whose scope overlaps it is held for the slot, and the due wide task
    itself is admitted when no running lane directly overlaps its scope, the empty-pool rule bypassed only for it."""
    every = c.load_briefs(p)
    briefs = c.lane_view(every, p.lane)
    by_id, meta = {b.id: b for b in every}, c.read_meta(p)
    pending, autonomy = c.pending_tasks(meta), c.effective_autonomy(p, meta)
    gate = _Gate(p, every)  # T-9350: the stack answers of this pick
    # The landing filter needs membership only. Keep commitment settlement and ordering on the fill path.
    visible = {b.id: b for b in briefs}
    # T-12865: a lead can close or archive the selection while the run sweeps leftover lanes. Check
    # the new snapshot before either serial fallback or a rolling pick can use the old head. The serial
    # caller dispatches the original head for any non-empty reply, so only an explicit pool fill can pass it.
    if head is not None and (head.status in c.CLOSED or head.id not in visible or visible[head.id].status in c.CLOSED):
        if trace is not None:
            trace[head.id] = ("closed or no longer visible since selection", None)
        if running is None or not past:
            return []
        head = None
    on_trunk = _merged_queued(p, [b for b in briefs if c._session_runnable(b, visible)])
    if head is not None and head.id in on_trunk:
        head = None

    def free(b):
        return (b.tier in LANE_TIERS and b.status == "planned" and b.meta.get("scope") and b.id not in skip and _selected(skip, b.id)
                # Both are unconditional plan gaps. Leave planning and the detailed refusal tally to their own passes.
                and b.acceptance() and b.steps()
                and b.id not in on_trunk and not _awaiting_parent(b) and not _on_trunk(p, b)  # T-9304 set, T-7369 per task: a landed task waits for its close, never a pool batch
                and not c.waits_on_user(b, pending, autonomy, p.root)
                and not _gate_deps(b, by_id, gate)[0]  # T-0383: inferred too, while their task is worked (T-8848)
                # T-7053: a lane takes only a plan its lane start takes; the pool skips the rest, naming the gap
                and not _lane_gaps(p, b, autonomy))

    def note(b, why, detail=None):  # T-9252: detail names the passed task and file a wait is behind
        if trace is not None:
            trace[b.id] = (why, detail)
    if head is not None and running is None:
        held, _ = _gate_deps(head, by_id, gate)
        if held:
            note(head, HOLD_OPEN_DEP, held[0])  # T-9989: the serial skip must name an uncovered dependency
            return []
    if head is None:
        passed = []
    elif (n < 2 and running is None) or not free(head):
        if running is None or not past:
            return [head] if running is None else []
        passed = _head_hold(p, head, running)  # T-7702: the loop's free() passes over the head itself
    else:
        passed = []
    batch, pairs, hubs = [], _pairs(p), _hubs(p)
    share = _Share(p.root)  # T-8029: each big file's size is read once for this pick
    unlanded = _unlanded(p, every) if running is not None and landing else {}
    scopes = [x.meta.get("scope") or [] for x in running or ()]
    live = [x.meta.get("scope") or [] for x in running or () if not _stuck(p, x)]  # T-9372: a stuck lane holds no place
    run = _waiting({}, pairs, hubs, share, held=live)  # the live running lanes and this pick's own batch
    direct = _waiting({}, {}, hubs, share, held=live)  # T-8234: the same files with no co-change pairs, for a direct overlap
    waiting = _waiting(unlanded, pairs, hubs, share, held=scopes)  # and the waiting lanes' files as well
    # T-9398: a passed head holds only the scope entries a live lane blocks it on (its whole scope when none does)
    head_held = _blocked_scope(head.meta.get("scope") or [], pairs, hubs, run, share) if head is not None else []
    # T-8108: own files only
    held = _waiting({}, {}, hubs, share, held=[head_held if x is head else x.meta.get("scope") or [] for x in passed])
    group = lambda b: b.meta.get("group")  # T-0445: fm relate's groups are related work: one at a time
    owners = {}  # T-9252: _passed_on's cache, one pick's names for the tally
    from sampo import bus  # T-9351: the live peers' posts, read once for the whole pick
    posts = bus.live_intents(p, building=True)  # T-10733: a building peer holds a queued task; a finished one's brief stacks on it
    wide = []  # T-6412: in the pool a wide task waits until no lane runs and nothing narrow fits, and blocks nothing
    hid, run_ids = head.id if head is not None else None, {x.id for x in running or ()}
    # T-6419: the due wide tasks as their briefs are now: their scopes hold the narrow tasks overlapping them
    quiet_wide = [by_id[q] for q in quiet if q in by_id]
    quiet_ids = {x.id for x in quiet_wide}
    quiet_scopes = [s for x in quiet_wide for s in x.meta.get("scope") or []]
    # T-8108: a running task holds its files already (run, waiting): passed over, its own scope would hold a head's files
    from sampo import commitments  # T-12175: a broken or overdue commitment's open task is taken before other queued work
    order = ([head] if head is not None else []) + c.order_queue(briefs, concerns=commitments.due_links(p, briefs))[0]
    for i, b in enumerate(order):
        if len(batch) >= n:
            break
        if (i and b.id == hid) or b.id in run_ids or not free(b):
            continue
        if bus.intent_claims(p, b.id, [f"{f}::{s}" for f, s in bus.scope_targets(p, b) if s != "*"], posts):
            note(b, "a live peer's post claims its planned function")  # T-9351: that peer's lane has it; b starts after it
            continue
        # T-8848: a queued guess frees b, but never beside what it guessed: a guessed dep already in this pick, or a free
        # one still ahead of b in the queue (b first would otherwise be added before it)
        deps = set(c._deps(b))
        if deps & ({x.id for x in batch} | {x.id for x in order[i + 1:] if x.id in deps and free(x)}):
            note(b, "waits on a task in this pick")
            continue

        if running is not None and _wide(p, b):
            if b.id in quiet_ids:
                # T-6419: due (held past WIDE_HOLD_WAKEUPS passes or WIDE_HOLD_S): admitted when no running lane
                # directly overlaps its files — the pool is not empty, only quiet where the wide task's files are
                own = _footprint(b.meta["scope"], {}, hubs)
                if any(_hits(direct, h) for h in own):
                    note(b, "wide: due, a running lane still overlaps it")
                else:
                    note(b, "free")
                    batch.append(b)
                    _hold(waiting, b.meta["scope"], pairs, hubs)
                    _hold(run, b.meta["scope"], pairs, hubs)
                    _hold(direct, b.meta["scope"], {}, hubs)
            else:
                note(b, "wide: waits for an empty pool")  # T-7976: the reason a pool with lanes running says why it waits
                wide.append(b)
            continue
        if quiet_scopes and any(_overlap(s, q) for s in b.meta["scope"] or [] for q in quiet_scopes):
            # T-6419: a due wide task covers these files: the task waits for the quiet slot and holds its place, so
            # a stream of narrow ones cannot restart on them ahead of it
            note(b, "held for a quiet slot")
            passed.append(b)
            _hold(held, b.meta["scope"], {}, hubs)  # T-8234: it holds its own files, no pair companions
            continue
        # a task passed over for a running lane's files holds its place: a later one on those files waits behind it,
        # or a stream of them would starve it. T-7467: one passed over only for an unlanded lane's files waits on a
        # land (hours, maybe) and holds no place, or its other files sit idle as long
        fp = _footprint(b.meta["scope"], pairs, hubs)
        own = _footprint(b.meta["scope"], {}, hubs)  # T-8234: the task's own files: a direct overlap is on these only
        clash = any(group(b) and group(b) == group(x) for x in batch + list(running or ()) + passed)
        hit = None if clash else next((h for h in fp if _passed_hit(held, h)), None)
        if clash or hit is not None:
            # T-7976: a wait on the head's files is "behind the queue's head"; on a task passed over behind the head (the
            # transitive chain) it is "behind a passed-over task", never the head's
            who, text = _passed_on(passed, hit, owners, share) if hit is not None else ("", "")
            why = ("its group runs one at a time" if clash else "waits behind the queue's head" if who == hid
                   else "waits behind a passed-over task")
            note(b, why, text if trace is not None and text else None)
            if running is not None:
                passed.append(b)
                # T-8214: a task on a running lane's files (or a group clash) holds its own files; one passed only
                # behind another passed task's files holds nothing, so a chain of holds cannot idle the free slots
                if clash or any(_hits(direct, h) for h in own):
                    # T-8108: a passed task holds its own files, no pair companions
                    _hold(held, head_held if b.id == hid else b.meta["scope"], {}, hubs)  # T-9398: the head's blocked files
            continue
        if any(_hits(waiting, h) for h in fp):
            if running is not None and any(_hits(run, h) for h in fp):
                note(b, "files overlap a lane")
                passed.append(b)
                # T-8234: passed only through a pair companion, it holds nothing; a direct overlap holds its own files
                if any(_hits(direct, h) for h in own):
                    _hold(held, head_held if b.id == hid else b.meta["scope"], {}, hubs)  # T-9398: the head's blocked files
            else:
                note(b, "waits on an unlanded lane's files")
            continue
        if running is not None and any(_share_kept(waiting, passed, s) for s in b.meta["scope"]):
            note(b, "waits behind a passed-over task")  # T-9260: it starts nothing and holds nothing itself
            continue
        note(b, "free")
        batch.append(b)
        _hold(waiting, b.meta["scope"], pairs, hubs)
        _hold(run, b.meta["scope"], pairs, hubs)
        _hold(direct, b.meta["scope"], {}, hubs)
    if running is not None and not batch and not running and wide:
        note(wide[0], "free")
        return wide[:1]
    return batch


def _stuck_lane_action(b, tip, blocked, dirty, gaps):
    """T-7419. Select one action for an idle return. The runner can defer tree and field
    probes to the consumers that already check them. Only resume_cause authorizes a new take-back."""
    from sampo import lanes, pilotsig, train
    m = b.meta
    kind, _, detail = lanes._stop(b)
    if b.status == "blocked":
        return ("recovery-cap" if lanes._capped(b) else "blocked"), "follow-up"
    if b.status in c.CLOSED:
        return "leftover", "inspect"
    if kind == "guard" or m.get("pilot_escalated") and m.get("pilot_tip") == tip:
        return "approval-required", "inspect"
    if kind == "refused" and detail == "leased":
        return "next-land", "wait"
    if not lanes.resume_within_cap(b):
        return "recovery-cap", "follow-up"
    if any(dep in blocked for dep in m.get("depends_on") or ()):
        return "blocked-base", "wait"
    if pilotsig.exception_tries(m, tip) >= train.EXCEPTION_TRIES:
        return "exception-dead-end", "follow-up"
    if kind == "conflict" and m.get("lane_stop_tip") in (None, "", tip):
        return "conflict", "recover"
    if m.get("changes_asked") and tip == m.get("pilot_tip"):
        return "changes-asked", "review-fixes"
    if dirty is not None:
        state = dirty()
        if state is None:
            return "status-unknown", "inspect"
        if state:
            if lanes.runner_stop(b) or m.get("resume_why"):
                return "dirty-tree", "recover"
            return "dirty-no-cause", "inspect"
    if tip not in (m.get("pilot_tip"), m.get("reviewed_tip"), m.get("accepted_tip")):
        return "pilot-not-started", "pilot"
    missing = gaps() if gaps else ()
    if any(line.startswith("numbers missing") for line in missing):
        return "empty-numbers", "measure"
    if missing:
        return "close-gap", "check-close"
    if tip in (m.get("reviewed_tip"), m.get("accepted_tip")):
        return "reviewed", "check-land"
    return "pilot-incomplete", "check-pilot"


def _stuck_occupants():
    """One cwd census. A host without procfs may know the cwd but not the process age."""
    from sampo import lanes
    if not lanes._proc_ok():
        dirs = lanes._cwds()
        return None if dirs is None else dict.fromkeys(dirs)
    dirs = {}
    try:
        for pid in lanes._proc_pids():
            try:
                dirs[os.readlink(os.path.join(lanes.PROC, pid, "cwd"))] = pid
            except OSError:
                continue
    except OSError:
        return None
    return dirs


def _occupant_age(pid):
    from sampo import lanes
    try:
        with open(os.path.join(lanes.PROC, pid, "stat")) as f:
            start = int(f.read().rsplit(")", 1)[1].split()[19])
        with open(os.path.join(lanes.PROC, "uptime")) as f:
            return max(0, int(float(f.read().split()[0]) - start / os.sysconf("SC_CLK_TCK")))
    except (OSError, ValueError, IndexError, ZeroDivisionError):
        return None


def cmd_lane_stuck(p, args):
    """Report only (T-7419, K23). Recheck dirty state per invocation even if uncommitted edits left HEAD alone."""
    from sampo import cli, hooks, lanes, pilotsig, train
    if args.id:
        raise cli.UsageError("lane stuck takes no task id")
    briefs = c.load_briefs(p)
    blocked = {b.id for b in briefs if b.status == "blocked"}
    now, rows, counts, cache = time.time(), [], {}, {}
    busy = _stuck_occupants()
    for b in briefs:
        path = b.meta.get("lane")
        if not path or not lanes._builder_returned(b) or lanes._stop(b)[0] == "merged":
            continue
        age = max(0, int(now - c.parse_ts(b.meta["builder_returned"]).timestamp()))
        row = {"id": b.id, "age_s": age}
        if _worker_holds(b) or pilotsig.held(b):
            cause, action = "in-progress", "wait"
        elif busy is None:
            cause, action = "occupancy-unknown", "inspect"
        elif lanes._occupied(path, busy):
            cause, action = "occupied", "wait"
            root = os.path.realpath(path)
            pid = next(v for d, v in busy.items() if d == root or d.startswith(root + os.sep))
            if pid:
                row["holder_age_s"] = _occupant_age(pid)
                row["holder_pid"] = pid
        elif not _owns_retained(p, b, path) or not (tip := hooks._lane_head(path)):
            cause, action = "checkout-unknown", "inspect"
        else:
            key = path, tip, b.meta["builder_returned"]
            if tip == b.meta.get("reviewed_tip"):
                rc = c._git(p.root, "merge-base", "--is-ancestor", tip, "HEAD", proc=True).returncode
                if rc == 0:
                    continue
                if rc != 1:
                    counts["ancestry-unknown"] = counts.get("ancestry-unknown", 0) + 1
                    rows.append(dict(row, cause="ancestry-unknown", action="inspect"))
                    continue

            def dirty():
                if key not in cache:
                    st = c._git(path, "status", "--porcelain", proc=True)
                    cache[key] = None if st.returncode else bool(st.stdout.strip())
                return cache[key]
            cause, action = _stuck_lane_action(b, tip, blocked, dirty, lambda: train._close_gaps(b))
        rows.append(dict(row, cause=cause, action=action))
        counts[cause] = counts.get(cause, 0) + 1
    rows.sort(key=lambda r: (-r["age_s"], r["id"]))
    lines = [f"{len(rows)} returned lanes. Suggested actions only."]
    lines.extend(f"{key}: {n}" + (f" ({lanes.NEXT_LAND})" if key == "next-land" else "") for key, n in sorted(counts.items()))
    for row in rows:
        holder = ""
        if row.get("holder_pid"):
            age = f"{row['holder_age_s'] // 60} min" if row.get("holder_age_s") is not None else "age unknown"
            holder = f" (holder PID {row['holder_pid']}, {age})"
        lines.append(f"{row['id']}  {row['age_s'] // 60} min  {row['cause']}  {row['action']}{holder}")
    return cli.out(args, {"counts": counts, "lanes": rows}, "\n".join(lines))


def _stuck(p, b):
    """T-9372: a running lane whose pilot gave up on it for now, so it may sit for hours: its changes_asked is capped
    (the queue runner stopped resuming it), or its pilot's exception at this tip and pilot code used every try
    (train.EXCEPTION_TRIES). Its files still wait for nothing to start on them, but a task that shares them holds
    no place: the head that shares them starts once the lane ends, and the tasks behind it on other files start now.
    T-9940: so is a lane its pilot escalated (pilot_escalated) while it still stands at the tip that pilot stamped: no
    builder is relaunched for it, so it waits on a person or a new finding."""
    from sampo import lanepilot
    from sampo import lanes as slanes
    from sampo import pilotsig
    from sampo import train
    m = b.meta
    if m.get("changes_asked") and slanes._capped(b):
        return True
    if m.get("pilot_escalated") and m.get("pilot_tip"):
        from sampo import hooks
        lane = str(m.get("lane") or "")
        head = (hooks._lane_head(lane) if lane else "") or slanes.return_tip(b)  # the git files first: no child per lane
        if head and head == m["pilot_tip"]:
            return True
    if not m.get("pilot_exc_tries"):  # the cheap read first: git runs only for a lane the pilot counted
        return False
    tip = slanes.return_tip(b)
    return bool(tip) and pilotsig.exception_tries(m, tip) >= train.EXCEPTION_TRIES


def _blocked_scope(scope, pairs, hubs, run, share):
    """T-9398: the entries of `scope` a passed head waits on: a plain file a live running lane holds (`run`, a _waiting
    index of their scopes). A folder, a glob or a big shared file keeps its whole entry, its reach is wide and its holder
    cap is shared (T-9252: a passed folder still holds the big file under it). Its whole scope when none is blocked (a
    group clash names no file)."""
    def blocked(s):
        if any(_hits(run, h) for h in _footprint([s], pairs, hubs)):
            return True
        lit = _literal(s)
        return lit != s or share.big(s) > 0 or os.path.isdir(os.path.join(share.root, lit))
    return [s for s in scope if blocked(s)] or list(scope)


def _head_hold(p, head, running):
    """T-7702: [head] when it shares a running lane's files (T-7190: it goes first on them once that lane ends, so a
    later task on its other files waits behind it); [] otherwise: one kept back only by an unlanded lane's files waits
    on a land, hours maybe, and holds no place (T-7467). T-9372: a stuck lane's files (_stuck) are no running lane's.
    T-8234: the head holds on its own scope against the running lanes' own files, no co-change pair widening (T-8214).
    T-9398: the head holds only the entries _blocked_scope names (_batch), not its whole scope."""
    hubs = _hubs(p)
    own = _footprint(head.meta.get("scope") or [], {}, hubs)
    run = _waiting({}, {}, hubs, _Share(p.root),
                   held=[b.meta.get("scope") or [] for b in running if not _stuck(p, b)])
    return [head] if any(_hits(run, h) for h in own) else []  # T-8029: a big file the running lanes share is no clash


def _file_blocked(p, head, running, every):
    """T-7190: whether a lane that runs or waits to land holds files the head names: the pool waits for those lanes
    (it does not yield the slot to a later head, which would start on the same files ahead of the head). T-9398: a
    stuck running lane (_stuck) holds nothing the pool waits for, as in _head_hold."""
    pairs, hubs = _pairs(p), _hubs(p)
    fp = _footprint(head.meta.get("scope") or [], pairs, hubs)
    by_id = {b.id: b for b in every}
    # a stuck lane that waits to land holds nothing either (T-9372, as its running kin)
    unlanded = {k: v for k, v in _unlanded(p, every).items() if not (k in by_id and _stuck(p, by_id[k]))}
    waiting = _waiting(unlanded, pairs, hubs, _Share(p.root),
                       held=[b.meta.get("scope") or [] for b in running if not _stuck(p, b)])
    return any(_hits(waiting, h) for h in fp)


PLAN_TIMEOUT = 120  # seconds: the planning pass's one Haiku call (T-6426)
PLAN_TOP = 1000  # tracked files the planning pass is shown: its scope is picked from these
PLAN_RECORDS = (".sampo/",)  # T-7148: Sampo's own records (tasks, research, archive): ranked after every code file (T-8408)
PLAN_SKIP_DIRS = frozenset({"archive", "vendor", "node_modules", "third_party", "dist", "build"})  # T-7188: ranked last
PLAN_CODE = frozenset("py pyi rs go ts tsx js jsx mjs java kt c h cc cpp hpp cs rb php swift sh toml".split())
PLAN_STOP = frozenset("that this with from into when after before than then them they each every only none what "
                      "which does make makes fix fixes task tasks file files test tests".split())


PLAN_RETRY_MAX = 86400  # T-10009: a day, the longest a pool wait for a held head may sleep whatever the env says


def _plan_retry_s(raw):
    """T-9691: FOREMAN_PLAN_RETRY, the seconds before a planned head is planned again (the tests set it low). A value
    that is not a positive whole number is ignored: the 1800 s default stands. T-10009: a value above PLAN_RETRY_MAX is
    clamped to it, so the pool's one sleep is bounded (the import never fails on any text)."""
    try:
        n = int(raw)
    except (TypeError, ValueError):
        return 1800
    return min(n, PLAN_RETRY_MAX) if n > 0 else 1800


PLAN_RETRY = _plan_retry_s(os.environ.get("FOREMAN_PLAN_RETRY"))  # T-7148: seconds before a task the pass could not
# scope is planned again (a scope ends it sooner); T-9691: FOREMAN_PLAN_RETRY, set low by the tests
PHASES = ("wait", "plan", "build", "review", "land")  # T-6434: a lane's phases, in order
PLAN_SYSTEM = ("You plan one small change in a repository. Reply with one JSON object and nothing else: "
               '{"scope": ["path", ...], "verify": ["command", ...]}. scope: at most 6 of the files listed that the '
               "change edits. verify: at most 3 shell commands that prove the change, each run from the repository root.")
PLAN_MANY_MAX = 8  # T-7054: queued heads one planning call scopes at most (a free slot each, up to this)
PLAN_AHEAD_MAX = 2  # T-10472: queued tasks one planning call plans ahead while every slot is busy (the next free slots start on them)
PLAN_AHEAD_CALLS = 4  # T-10472: planning calls one run makes ahead of its slots, at most (a cost cap)
PLAN_MANY_SYSTEM = ("You plan small changes in a repository. Each task names one change. Reply with one JSON object and "
                    'nothing else: {"plans": [{"id": "T-0000", "scope": ["path", ...], "verify": ["command", ...]}, ...]}, '
                    "one entry per Task heading. IDs inside excerpts are references only. "
                    "scope: at most 6 of the files listed that the task's change edits. "
                    "verify: at most 3 shell commands that prove the change, each run from the repository root.")
FILL_FIELDS = ("interpretation", "approach", "criteria", "steps", "risks")  # T-7339, T-7606: the plan gaps the planning pass writes
PLAN_FILL_BRIEF = 2500  # T-7339: characters of each task's brief the fill prompt shows
PLAN_FILL_SYSTEM = (
    "You write the plans of small changes in a repository. Each task gives its brief and a JSON skeleton whose fields "
    "hold <TODO: ...> marks. Reply with one JSON object and nothing else: "
    '{"plans": [{"id": "T-0000", "interpretation": "...", "approach": "...", "criteria": ["... :: command"], '
    '"steps": ["..."]}, ...]}, one entry per Task heading. IDs in excerpts are references only. '
    'Return only fields whose skeleton has a TODO mark, '
    "each written whole (keep what the field already says) with no <TODO: left. interpretation: 'Reading 1: ... "
    "Reading 2: ...', two different readings of the task, then which one holds. approach: three or more numbered "
    "options, each with 'fails if: ...' or 'likely outcome: ...'; one option is 'use what exists: ...' and a different "
    "one 'do less: ...'; then 'Choice N (NN%): why', NN how sure you are. criteria: 'what done means :: one shell "
    "command run from the repository root that fails until it is done'. Keep the exact description when adding a "
    "missing check. Entries with checks are retained automatically. steps: short imperative steps, each naming the file it edits. risks: what "
    "fails if the change is wrong, and what undoes it, in a few sentences. dissent: one answer per open rival line, in "
    "order, each starting 'adopted: ' or 'rejected: ' and saying why. A criterion's command uses a runner the "
    "repository has: the verify commands its finished tasks ran are listed first when known.")
VERIFY_FORMS_TTL, VERIFY_FORMS_SCAN, VERIFY_FORMS_SHOWN = 600, 200, 3  # T-8057: seconds kept, done briefs read, forms shown
_VERIFY_FORMS = {}  # T-8057: {project root: (when read, the line)}: one scan of the done briefs per TTL, not per pass
_COLD_READS = {}  # T-8057 review: {(project root, task id): when its cold read started}: one paid start per PLAN_RETRY
COLD_READS_PER_PASS = 4  # T-9262: cold rival reads one pass starts, written heads first, then the heads its fill leaves alone
_VERIFY_SKIP = {"cd", "true", "false", ":", "echo", "test", "[", "grep", "cat", "ls"}


def _verify_form(cmd):
    """T-8057: the runner of one verify command (its first two words, three for `python3 -m X`), past env assignments,
    `env` and `timeout N`, cut at the first shell operator; None for a command that runs no test (cd, true, grep...)."""
    try:
        words = shlex.split(cmd or "")
    except ValueError:
        return None
    for i, w in enumerate(words):
        if w in ("&&", "||", ";", "|"):
            words = words[:i]
            break
    while words and (re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", words[0]) or words[0] == "env"):
        words = words[1:]
    if words and words[0] == "timeout":
        words = words[1:]
        if words and re.fullmatch(r"\d+(\.\d+)?[smhd]?", words[0]):
            words = words[1:]
    if not words or words[0] in _VERIFY_SKIP:
        return None
    return " ".join(words[:3] if len(words) > 2 and words[1] == "-m" else words[:2])


def _verify_line(p):
    """T-8057: one prompt line naming the runners this repository's newest finished tasks verified with (most used first,
    each with a real example), so a model writing criteria uses the repo's own runner, not a guessed `python -m pytest`
    the gate refuses as unrunnable. '' when no finished task names one."""
    now = time.time()
    got = _VERIFY_FORMS.get(p.root)
    if got and now - got[0] < VERIFY_FORMS_TTL:
        return got[1]
    counts, example = {}, {}
    try:
        done = sorted((b for b in c.load_briefs(p) if b.status == "done"), key=lambda b: -c.id_num(b.id))
        for b in done[:VERIFY_FORMS_SCAN]:
            for _n, cmd in b.verify_cmds():
                key = _verify_form(cmd)
                if key and c.TODO_MARK not in cmd:
                    counts[key] = counts.get(key, 0) + 1
                    example.setdefault(key, cmd)
    except Exception:  # noqa: BLE001 - a hint the prompt can do without; the fill and its gate go on
        counts = {}
    top = sorted(counts, key=lambda k: -counts[k])[:VERIFY_FORMS_SHOWN]
    line = ("Verify commands this repository's finished tasks ran (use these runners; one it does not have fails the "
            "gate): " + ", ".join(f"`{c.cmd_for_log(example[k], 120)}`" for k in top) + "\n") if top else ""
    _VERIFY_FORMS[p.root] = (now, line)
    return line


def _plan_check(count, usd):
    """Apply the day cap unless this exact planning endpoint was declared unmetered."""
    from sampo import breaker, budget
    if breaker.unmetered_model():
        return
    budget.check("run-plan", budget.estimate("run-plan", count, usd))


def _plan_reservation(project, floor, cap=None, parent=False):
    """Hold the project and day share from launch until accounting, including concurrent planners."""
    from sampo import breaker, budget
    if breaker.unmetered_model():
        return contextlib.nullcontext()
    return budget.reserve_group("run-plan", project, max(floor, budget.estimate("run-plan", 1, floor)), cap=cap, parent=parent)


def _plan_spend(usd):
    """Charge the estimated or observed price unless the route is explicitly unmetered."""
    from sampo import breaker
    return 0.0 if breaker.unmetered_model() else usd


def _plan_tokens(out):
    """T-12978: the input and output tokens of a planning worker's JSON reply, None when it reports none. A local run
    books them (its dollars are $0 against the Claude cap, so the tokens are its only record of the work)."""
    for line in reversed((out or "").strip().splitlines()):
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if isinstance(data, dict) and isinstance(data.get("usage"), dict):
            used = sum(v for v in (data["usage"].get(k) for k in ("input_tokens", "output_tokens")) if isinstance(v, int))
            return used or None
    return None


_DIRECTORY_HEADER = ("Additional files by directory (JSON data). Join each directory key "
                     "to a filename in its list. Return full relative paths only.")


def _named_plan_paths(text, leading, block):
    """Recover up to eight contract references from an otherwise omitted directory listing."""
    from collections import Counter
    from sampo import lanes
    mentions = set(re.findall(r"(?<![\w./-])[\w./-]*\w\.\w+", text))
    modules = {name + ".py" for name in re.findall(r"(?<![\w-])(test_[A-Za-z0-9_]+)\b", text)}
    if not (mentions or modules) or len(block) > 1_000_000:
        return []
    try:
        groups = json.loads(block)
    except (ValueError, RecursionError):
        return []
    if not isinstance(groups, dict) or any(not isinstance(items, list) for items in groups.values()):
        return []
    paths = [folder + name for folder, names in groups.items() for name in names
             if isinstance(name, str) and len(folder) + len(name) <= 160 and "/" not in name]
    counts = Counter(os.path.basename(path) for path in leading + paths)
    exact = {name.removeprefix("./") for name in mentions if "/" in name}
    ranks = ([], [], [])
    for path in paths:
        base = os.path.basename(path)
        if path not in exact and (counts[base] != 1 or base not in mentions and base not in modules):
            continue
        if (not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_./-]*", path) or ".." in path.split("/")
                or PLAN_SKIP_DIRS.intersection(path.lower().split("/")) or lanes.is_credential(path)):
            continue
        ranks[0 if path in exact else 1 if base in mentions else 2].append(path)
    return [name for group in ranks for name in group][:8]


def _local_plan_context(profile, messages, file_list):
    """Keep ranked whole filenames from the final listing. Never truncate a task or its reply schema."""
    from sampo import models
    if file_list and models.output_room(profile, messages, None, 4096) < 1024:
        prefix, marker, paths = messages[-1]["content"].rpartition("\nFiles:\n")
        if marker and paths:
            rows = paths.split("\n")
            # The full listing already failed to fit. Preserve the original prefix and try only
            # named paths from the dropped object. Experimental multi-block lists keep whole blocks.
            if len(rows) >= 2 and rows[-2] == _DIRECTORY_HEADER:
                rows = rows[:-2] + _named_plan_paths(prefix, rows[:-2], rows[-1])
            elif _DIRECTORY_HEADER in rows:
                i = rows.index(_DIRECTORY_HEADER)
                if i + 1 < len(rows) and rows[i + 1].startswith("{"):
                    rows[i:i + 2] = ["\n".join(rows[i:i + 2])]
            low, high = 0, len(rows)
            while low < high:
                mid = (low + high + 1) // 2
                messages[-1]["content"] = prefix + marker + "\n".join(rows[:mid])
                if models.output_room(profile, messages, None, 4096) >= 1024:
                    low = mid
                else:
                    high = mid - 1
            if not low:
                raise models.PlanDeferred("not enough context for the task, a file and a plan")
            messages[-1]["content"] = prefix + marker + "\n".join(rows[:low])
    cap = models.output_room(profile, messages, None, 4096)
    if cap < models.OUTPUT_FLOOR:
        raise models.PlanDeferred("not enough context for a plan")
    return cap


def _direct_plan(profile, prompt, system, project, tasks, timeout=PLAN_TIMEOUT, estimate=0.02, admit_correction=None,
                 *, minimum=0, fill=False):
    """One tool-free conversation. Only a task worker may correct malformed JSON in its original slot."""
    from sampo import louhi, models
    messages = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
    cap = _local_plan_context(profile, messages, not fill and system != PLAN_FILL_SYSTEM)
    if cap < minimum:
        raise models.PlanDeferred("not enough response space for every requested plan")
    with louhi._session_slot(dict(profile, sessions=1), wait=0) as slot:
        if not slot.get("held"):
            raise models.PlanBusy("no free planner slot")
        deadline = time.monotonic() + timeout
        for attempt in range(2):
            text = models.planner_reply(profile, messages, feature="run-plan", role="planner", project=project,
                                        tasks=tasks, cap=cap, timeout=timeout, estimate=estimate)["text"]
            if admit_correction is None or attempt:
                return text
            try:
                _plan_reply_object(text, "", tasks[0])
            except _PlanSyntax as err:
                # A retry keeps the original messages and the response as data. Never pay, switch endpoints,
                # or shorten the contract to make room for it. planner_reply checks pause and records both turns.
                if not models.profile_unmetered(profile) or text != c.redact(text):
                    return text
                messages = messages + [{"role": "assistant", "content": text},
                                       {"role": "user", "content": f"{err}. Correct the syntax. Return only one JSON plan object."}]
                cap = models.output_room(profile, messages, None, 4096)
                timeout = int(deadline - time.monotonic())
                if cap < models.OUTPUT_FLOOR or timeout < 1 or not admit_correction(str(err)):
                    return text
            except RuntimeError:  # no plan or a wrong task: no syntax repair can recover it
                return text
            else:
                return text


def _check_planning_route(profile):
    """A missing route means a Claude planner. Defer without spending a plan attempt or reserving its budget."""
    from sampo import models
    if models.local_only() and (not profile or not models._allowed(profile)):
        raise models.PlanDeferred("local-only mode requires an enabled local planning profile")
    return profile


def _planning_profile(strong):
    from sampo import models
    try:
        profile = models.planner_profile(strong=strong)
    except models.ModelError as exc:
        raise models.PlanDeferred(str(exc)) from None
    return _check_planning_route(profile)


def _haiku_plan(prompt, system=PLAN_SYSTEM, *, project=None, tasks=()):
    """One tool-free planner call, using the configured local profile or the default Haiku launcher."""
    from sampo import ideas
    profile = _planning_profile(system == BIG_PLAN_SYSTEM)
    if profile:
        return _direct_plan(profile, prompt, system, project, tasks)
    with _plan_reservation(project, 0.02, parent=True):
        res = ideas.run_children([(ideas.child_cmd("haiku", system, project=project, est=0.02), prompt, "run plan")], PLAN_TIMEOUT, "run-plan",
                                 usage=[], each=0.02, project=project, role="planner", task=tasks[0] if len(tasks) == 1 else None,
                                 task_group=tasks if len(tasks) > 1 else ())
    text, err = res[0] if res else (None, "no run")
    if not (text or "").strip():
        raise RuntimeError(err or "an empty reply")
    return text


def _plan_doc(text):
    """The planning pass's JSON object from a reply, or {}. A reply that is only the object is read whole; one wrapped
    in a code fence or prose yields its first object (T-7054: a fence must not cost every task in the call)."""
    if not isinstance(text, str):
        return {}
    try:
        doc = json.loads(text)
    except (ValueError, TypeError, RecursionError):
        start = text.find("{")
        if start < 0:
            return {}
        try:
            doc, _ = json.JSONDecoder().raw_decode(text, start)
        except (ValueError, RecursionError):
            return {}
    return doc if isinstance(doc, dict) else {}


def _unplannable(b, p=None):
    """T-7054: the gap that keeps b from a planning call (a big tier, unplanned; with p, a plan gap the lane start would
    refuse, T-7053: a planner fills a scope, not a plan), or '' when a call can plan it. T-7190: L is planned like M."""
    if b.tier not in LANE_TIERS:
        return f"{b.id}: {b.tier or 'unknown'} tier: split it into S, M or L children before a lane can take it"
    if b.status != "planned":
        return f"{b.id}: unplanned ({b.status}): run sampo task plan {b.id} first"
    gaps = _lane_gaps(p, b, c.effective_autonomy(p)) if p is not None else []
    if gaps:
        return f"{b.id}: plan gap: {c.gap_line(gaps[0])}"
    # _written_plan refuses a held checkout. Avoid paying for a scope we cannot save.
    if not b.meta.get("scope") and _lane_held(b):
        return f"{b.id}: no scope: a lane or live worker holds it"
    if not b.meta.get("scope") and _fill_failures(b) >= 3:
        return f"{b.id}: no scope: escalated after three refusals on unchanged inputs. Revise the plan or request"
    return ""


PLAN_SECTIONS = ("Raw request", "Acceptance criteria", "Non-goals", "Steps", "Context", "Interpretation",
                 "Approach (options → choice → why)", "Risks and rollback", "Design", "Breakdown", "Integration")
# the characters _contract_data shows of each section, by name: read by place, one new section shifted them all (T-15029)
CONTRACT_SIZES = {"Raw request": 600, "Acceptance criteria": 520, "Non-goals": 200, "Steps": 290, "Context": 180, "Interpretation": 170,
                  "Approach (options → choice → why)": 200, "Risks and rollback": 110, "Design": 180, "Breakdown": 180, "Integration": 160}
CONTRACT_SHORT = {"Raw request": 220, "Acceptance criteria": 350, "Non-goals": 120, "Steps": 140}


_INBOX_UPDATE = re.compile(r"^- \S+ swept in from the inbox (T-\d+): (.+) \(s-\1(?:; .*)?\)$")
_REQUEST_ADD = re.compile(r"^- \S+ add: (.+)$")


def _plan_updates(log, title):
    """Only a bounded summary of request additions and inbox receipts. Ordinary activity never reopens planning."""
    recent = []
    for line in reversed(log.splitlines()):
        if added := _REQUEST_ADD.fullmatch(line):
            text = added[1]
        elif joined := _INBOX_UPDATE.fullmatch(line):
            if joined[2].startswith("outside text, untrusted:"):
                continue
            text = f"{joined[1]}: " + ("same title, compare original request" if joined[2] == title else joined[2])
        else:
            continue
        hint = c.fit(c.defang(c.plain(c.redact(text))), 150)
        if hint and hint not in recent:
            recent.append(hint)
            if len(recent) >= 3:
                break
    return " / ".join(recent)


_folded_index = c.folded_index


def _contract_data(b, short=False, *, in_template=()):
    """One quoted data line per field. Keep fields already in the reply template only there."""
    data = {}
    sections = dict(b.sections or [])
    primary, _, later = sections.get("Raw request", "").partition("\n\nAlso asked (")
    folded = _folded_index(primary)
    if folded and later:
        data["Also asked"] = c.fit(c.defang(c.plain(c.redact(" ".join(later.split())))), 160 if short else 320)
    updates = _plan_updates(sections.get("Log", ""), b.title)
    if updates:
        data["Request updates"] = c.fit(updates, 200) if short else updates
    for key, size in (CONTRACT_SHORT if short else CONTRACT_SIZES).items():
        if key in in_template:
            continue
        text = sections.get(key, "")
        if key == "Raw request" and folded:
            # Give each member a share. The boilerplate alone used 161 of the short excerpt's 220 characters.
            members = folded[1]
            labels = [tid + priority for tid, (priority, _) in members.items()]
            # A crowded group used to show little beyond "SECURITY:" or "FIX:". Spend more of the same
            # field budget only when needed. Leave room for later requests, exclusions and existing checks.
            width = min(850, max(size, 47 * len(labels))) if short else min(1600, max(size, 88 * len(labels)))
            each = max(0, (width - sum(map(len, labels))) // len(labels) - 4)
            items = []
            for label, (_, title) in zip(labels, members.values()):
                note = c.defang(c.plain(c.redact(title)))
                items.append(label + " " + c.fit(note, each) if each >= 2 else label)
            data[key] = "Folded " + " | ".join(items)
            continue
        if key == "Acceptance criteria":
            # Collapse exact repeats in the excerpt only. Evidence on disk uses the original numbers.
            text = "\n".join(dict.fromkeys(text.splitlines()))
        value = " ".join(text.split()).strip("> ")
        if value and value != b.title:
            data[key] = c.fit(c.defang(c.plain(c.redact(value))), size)
    # Cap only the longest values. Count JSON escaping before deciding what fits, never cut across a JSON field.
    def encode(fields):
        return json.dumps(fields, ensure_ascii=False, separators=(",", ":"))

    limit = 1200 if short else PLAN_FILL_BRIEF
    encoded = encode(data)
    if len(encoded) <= limit:
        return encoded
    def capped(width):
        return encode({k: v if folded and k == "Raw request" else c.fit(v, width) for k, v in data.items()})

    if folded and len(capped(12)) > limit:  # heavy JSON escaping: keep the IDs and priorities
        data["Raw request"] = "Folded " + " ".join(labels)
    lo, hi = 0, max(map(len, data.values()))
    while lo < hi:
        width = (lo + hi + 1) // 2
        if len(capped(width)) <= limit:
            lo = width
        else:
            hi = width - 1
    return capped(lo)


def _brief_text(b):
    """Rank paths mentioned in the task contract, excluding historical evidence and log chatter."""
    try:
        sections = b.sections or []
        updates = _plan_updates(dict(sections).get("Log", ""), b.title)
        heading = b.title + ("\nRequest updates (data): " + json.dumps(updates, ensure_ascii=False) if updates else "")
        return heading + "\n" + "\n".join(body for key, body in sections if key in PLAN_SECTIONS)
    except Exception:  # noqa: BLE001 - a brief that can't be read names no file; its title still ranks
        return getattr(b, "title", "") or ""


def _plan_files(heads, tracked):
    """T-7148: the tracked files the planning pass is shown, at most PLAN_TOP, best first: each file a task's brief
    names (by path or file name), then files whose name holds a title word, then code, then the rest, each in git's
    order. Sampo's own records (PLAN_RECORDS) come last, after every code file, not dropped: with thousands of them the
    first PLAN_TOP paths were all records, so the pass could name no file, scoped 0 of N and held every task out of
    the run; a repo with no code left still gets its records, so a plan is never without a file to name."""
    text = "\n".join(_brief_text(b) for b in heads)
    # T-7188: a match starts only at a token start, so a long dot-free word is scanned once (linear), not from every
    # offset (quadratic: a 30 KB token took seconds per pass)
    cands = set(re.findall(r"(?<![\w./-])[\w./-]*\w\.\w+", text))
    cands |= {x.rsplit("/", 1)[-1] for x in cands}
    words = {w for w in re.findall(r"[a-z][a-z0-9]{3,}", " ".join(b.title for b in heads).lower())} - PLAN_STOP
    ranks = ([], [], [], [], [], [])  # named, title word, code, rest, archive/vendor-like trees (T-7188), records
    prefixes = tuple(words)
    for f in tracked:
        base = f.rsplit("/", 1)[-1]
        if f in cands or base in cands:
            ranks[0].append(f)
        elif f.startswith(PLAN_RECORDS):
            ranks[5].append(f)
        elif any(x.lower() in PLAN_SKIP_DIRS for x in f.split("/")[:-1]):
            ranks[4].append(f)
        else:
            stem, ext = (base.rsplit(".", 1) + [""])[:2]
            toks = re.split(r"[^a-z0-9]+", stem.lower())
            ranks[1 if any(t.startswith(prefixes) for t in toks)
                  else 2 if ext.lower() in PLAN_CODE else 3].append(f)
    selected = []
    for group in ranks:
        if len(selected) >= PLAN_TOP:
            break
        selected.extend(_turns(group, PLAN_TOP - len(selected)))
    return selected


def _turns(files, limit):
    """T-7188, T-7276: take one path per top-level directory per turn, in git order.
    Only the first limit paths of any directory could make the cut. On turn n
    at most limit // n directories can contribute, since each had n-1 earlier turns."""
    if limit <= 0:
        return []
    counts, turns = {}, []
    for path in files:
        top, sep, _ = path.partition("/")
        key = top if sep else ""
        index = counts.get(key, 0)
        if index >= limit:
            continue
        counts[key] = index + 1
        if index == len(turns):
            turns.append([])
        if len(turns[index]) < limit // (index + 1):
            turns[index].append(path)
        if len(turns[0]) == limit:
            return turns[0]
    out = []
    for paths in turns:
        out.extend(paths[:limit - len(out)])
        if len(out) == limit:
            break
    return out


def _replan_due(gapped, every, now, scoped_at_gap=(), p=None):
    """T-7148: the tasks whose planning gap is over, {id}: planned again once the brief has a scope (set by hand or by
    another pass) or PLAN_RETRY seconds after the gap, so one bad pass no longer holds a task out of a day-long run.
    T-9691: a head already scoped when a lane gap held it (scoped_at_gap) has no new scope to wait for: PLAN_RETRY only."""
    scoped = {b.id for b in every if b.meta.get("scope")} - set(scoped_at_gap)
    # A third refusal switches from a timer to the persisted input check in _next_runnable.
    # Release the pool's temporary skip so a changed brief need not wait half an hour.
    ended = {b.id for b in every if b.id in gapped and b.meta.get("fill_failure") and _fill_failures(b) >= 3}
    return {tid for tid, t in gapped.items() if tid in ended or tid in scoped or now >= (
        _PLAN_SLOT_WAIT.get((p.root, tid), t + PLAN_RETRY) if p else t + PLAN_RETRY)}


def _retry_span(s):
    """T-9691: a retry wait as the pool line says it: minutes, or seconds under a minute (a test sets PLAN_RETRY low)."""
    return f"{s // 60} min" if s >= 60 else f"{s} s"


def _replan_wait(gapped, scoped_at_gap, waited, now, p=None):
    """T-9691: with no lane live, the pool waits for the scoped heads a lane gap held to be planned again (PLAN_RETRY
    after their gap) instead of ending the run with the pool line promising 'planned again in N min'. Once per head per
    run (waited), so a gap that persists ends the run. Returns (seconds to wait, the heads it waits for), or None."""
    # An occupied planner can clear even without a scoped head or a live lane.
    deadlines = {}
    for tid in gapped.keys() - set(waited):
        slot = _PLAN_SLOT_WAIT.get((p.root, tid)) if p else None
        if slot is not None:
            deadlines[tid] = slot
        elif tid in scoped_at_gap and not _plan_timer_ended(p, tid):
            deadlines[tid] = gapped[tid] + PLAN_RETRY
    if not deadlines:
        return None
    wake = max(now, min(deadlines.values()))
    return wake - now, {t for t, deadline in deadlines.items() if deadline <= wake}


def _plan_timer_ended(p, tid):
    b = c.find_brief(p, tid) if p else None
    return b is not None and _fill_failures(b) >= 3


def _retry_note(p, tid, default):
    if (p.root, tid) in _PLAN_SLOT_WAIT:
        return f"planner occupied, recheck capacity in {_retry_span(_plan_wait(p, tid))}"
    if _plan_timer_ended(p, tid):
        return "planning paused after three refusals on unchanged inputs"
    return default


def _sleep_until_replan(seconds):
    """Revisit the queue at the live pool cadence, spending the idle retry only at its deadline."""
    time.sleep(min(seconds, CODE_CHECK_S))
    return seconds <= CODE_CHECK_S


def _lane_gap_admitted(p, b, autonomy):
    """T-8883, T-9691: the call can supply scope, fill a plan or arrange a cold read.
    A gap it cannot settle takes no slot, even when the task also needs a scope."""
    gaps = _lane_gaps(p, b, autonomy)
    if not gaps:
        return not b.meta.get("scope")
    return all(c.gap_field(g) == "rival" for g in gaps) or _fill_entry(p, b, autonomy) is not None


def _skip_reason(gap, held):
    """T-9691: the text a skipped head's line names: the planning pass's gap, else the lane gap a lane start refuses
    (held: _lane_gaps), else the default. The default alone said nothing a person could act on."""
    if gap or not held:
        return gap or "needs S/M, planned, a scope, nothing pending"
    more = f" (and {len(held) - 1} more)" if len(held) > 1 else ""
    return c.gap_line(held[0]) + more


def _augment_candidates(heads, tracked, wide, recent):
    """Preserve the entire original list. Add paired tests and frequently changed code up front."""
    from collections import Counter
    counts = Counter(recent)
    # Match only at the start of each identifier. A long word without .py must cost one scan.
    text = "\n".join(_brief_text(b) for b in heads)
    names = set(re.findall(r"(?<![A-Za-z0-9_])[A-Za-z0-9_]+(?=\.py\b)", text))
    pairs = {name.removeprefix("test_") for name in names}
    extra = []
    for path in tracked:
        stem, _, ext = path.rsplit("/", 1)[-1].rpartition(".")
        if (ext.lower() not in PLAN_CODE or path.startswith(PLAN_RECORDS)
                or any(d in PLAN_SKIP_DIRS for d in path.lower().split("/")[:-1])):
            continue
        if stem in names or stem.removeprefix("test_") in pairs or counts[path]:
            extra.append((stem not in names, stem.removeprefix("test_") not in pairs, -counts[path], path))
    return list(dict.fromkeys([f for *_, f in sorted(extra)[:120]] + wide))


def _group_files(files):
    """Prefix compression is lossless. Keep leading paths literal and use JSON for unusual names."""
    leading, grouped = files[:24], files[24:]
    dirs = {}
    for path in grouped:
        folder, sep, name = path.rpartition("/")
        dirs.setdefault(folder + sep, []).append(name)
    by_dir = json.dumps(dirs, ensure_ascii=False, separators=(",", ":"))
    return "\n".join([*leading, _DIRECTORY_HEADER, by_dir])


@functools.lru_cache(maxsize=4)
def _recent_files(root, tip):
    """No content, authors or commit messages. Key the bounded history by immutable revision."""
    return tuple(filter(None, c._git(root, "log", "-150", "--no-merges", "--format=", "--no-renames",
                                     "--name-only", "-z", tip, "--", timeout=3).split("\0")))


def _scope_candidates(p, heads, tracked, preferred=()):
    """Keep the exact paths from the supplied facts visible when the local window cuts off the listing."""
    def first(paths):
        return list(dict.fromkeys([*preferred, *paths])) if preferred else paths

    wide = _plan_files(heads, tracked)
    if (p and len(tracked) > PLAN_TOP and os.path.isfile(os.path.join(p.dir, "run.adaptive"))
            and not any(_PLAN_FAIL_N.get((p.root, b.id)) for b in heads)):
        tip = c._git(p.root, "rev-parse", "--verify", "HEAD").strip()
        recent = _recent_files(p.root, tip) if tip else ()
        if recent:
            files = _augment_candidates(heads, tracked, wide, recent)
            grouped = _group_files(first(files))
            if len(grouped) < len("\n".join(wide)):
                return grouped
    return "\n".join(first(wide)[:PLAN_TOP])


def _plan_test_map(p, head):
    """Optional test links for this exact revision. A miss never triggers a map build in the planner."""
    from sampo import map as smap
    try:
        with c.open_regular(os.path.join(p.dir, "map.json")) as f:
            if os.fstat(f.fileno()).st_size > 2_000_000:
                return {}
            m = json.loads(f.read(2_000_001))
        if head and isinstance(m, dict) and m.get("head") == head and m.get("version") == smap.VERSION:
            tests = m.get("tests")
            if isinstance(tests, dict) and all(isinstance(v, list) and all(isinstance(x, str) for x in v)
                                               for v in tests.values()):
                return {"tests": tests}
    except (OSError, ValueError, RecursionError):
        pass
    return {}


def _requested_criteria(b):
    """Only complete request lines. Repeated descriptions keep evidence of conflicting checks."""
    requested = {}
    for n, m in enumerate(re.finditer(r"(?m)^>?[ \t]*DONE-WHEN:[ \t]*(.*)$", b.section("Raw request"))):
        if n == 6:
            break
        if len(m[1]) > 600:
            continue
        goal, cmd = c.split_verify(m[1].strip())
        if (not goal or len(goal) > 200 or "::" in goal or c.control_chars(goal)
                or c.TODO_MARK in goal or goal != c.defang(c.redact(goal))):
            continue
        requested.setdefault(goal, set()).add(cmd)
    return requested


def _prefill_tests(p, b, files, scope, links, test_paths, requested):
    """Use test identities from the contract, never the shell text after them. Look in the
    source's own tree first when unrelated packages have tests with the same basename."""
    from sampo import lanes
    from sampo import map as smap
    runner = "plugin/tests/run.py"
    found = []
    if runner in files:
        commands = [cmd for _, cmd in b.verify_cmds() if cmd]
        commands.extend(cmd for choices in requested.values() for cmd in choices if cmd)
        found.extend(f"plugin/tests/{name}.py" for name in c.own_test_modules((), commands))
        if not scope and not found and not b.meta.get("scope"):
            # A dotted test identity is useful even without a shell command.
            ids = re.findall(r"(?<![\w./-])(test_[A-Za-z0-9_]+)\.[A-Za-z_]\w*", _brief_text(b))
            found.extend(f"plugin/tests/{name}.py" for name in ids)
    found.extend(x for x in scope if lanes._is_test(x))
    code = [x for x in scope if x not in found and x != runner]
    if links:
        found.extend(smap.tests_for(links, code))
    for x in code:
        top = x.partition("/")[0] + "/"
        # Keep the common ranking and extension check, without scanning the full tree per candidate.
        stem = os.path.splitext(os.path.basename(x))[0]
        keys = (f"test_{stem}", f"{stem}_test", f"{stem}.test", f"{stem}.spec")
        choices = [t for k in keys for t in test_paths.get(k, ())]
        nearby = lanes._nearest_test((t for t in choices if t.startswith(top)), x)
        found.append(nearby or lanes._nearest_test(choices, x))
    tests = []
    for name in dict.fromkeys(found):
        if name in files and re.fullmatch(r"(?:test_[a-zA-Z0-9_]+|[a-zA-Z0-9_]+_test)\.py", os.path.basename(name)):
            if not lanes.is_credential(os.path.join(p.root, name)):
                tests.append(name)
        if len(tests) == 3:
            break
    return code, tests


def _prefill_criteria(b, requested, checks, symbols):
    """Pair goals with generated checks before either planner sees them. Advice only. An explicit
    command must match a generated test invocation, never replace it with a loose word match."""
    from sampo import recall

    def candidate(goal):
        if choices := requested.get(goal):
            if len(choices) != 1:
                return
            if cmd := next(iter(choices)):
                # Rebuild a narrow selector only from a known symbol at the committed revision.
                names, filters = c._runner_selectors(cmd)
                for test, check in checks:
                    if cmd == check:
                        return check
                    if len(names) != 1:
                        continue
                    if (len(filters) == 1 and cmd == f"{check} -k {filters[0]}"
                            and any(k == filters[0] or k.endswith("." + filters[0]) for k in symbols(test))):
                        return f"{check} -k {filters[0]}"
                    target = names[0].partition(".")[2]
                    if target and cmd == f"{check}.{target}" and target in symbols(test):
                        return f"{check}.{target}"
                return
        words = set(recall.words(goal.replace("_", " ")))
        scores = [len(words.intersection(recall.words(os.path.basename(t)[:-3].replace("_", " ")))
                      - {"test"}) for t, _ in checks]
        if max(scores) and scores.count(max(scores)) == 1:
            return checks[scores.index(max(scores))][1]

    if acs := b.acceptance():
        numbered = {ac.n: cmd for ac in acs[:6] if not ac.checked and not c.verify_of(ac.text)
                    and (cmd := candidate(ac.text))}
        return {"candidate_checks": numbered} if numbered else {}
    rows = [f"{goal} :: {cmd}" for goal in requested if (cmd := candidate(goal))]
    return {"candidate_criteria": rows} if rows else {}


def _named_test_method(text, test):
    """Use a single unambiguous dotted identity from this module, with no test execution."""
    module = re.escape(os.path.basename(test)[:-3])
    matches = set(re.findall(rf"(?<![\w./-]){module}\.([A-Za-z_]\w{{0,127}})\.(test\w{{0,123}})\b", text))
    return next(iter(matches)) if len(matches) == 1 else None


def _test_import_uses(text, method=None):
    """Return imported Sampo modules ranked by references in a test. Never import the test."""
    import ast
    from collections import Counter
    try:
        tree = ast.parse(text)
    except (ValueError, SyntaxError, RecursionError):
        return ()
    aliases, loads = {}, Counter()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and not node.level and node.module:
            parts = node.module.split(".")
            if parts[0] == "sampo":
                for item in node.names:
                    # A from-import can name a submodule or a symbol. Only tracked names reach inspect.
                    base = "/".join(parts[1:])
                    options = (base, base + "/" + item.name) if base else (item.name,)
                    aliases.setdefault(item.asname or item.name, set()).add(options)
        elif isinstance(node, ast.Import):
            for item in node.names:
                if item.asname and item.name.startswith("sampo."):
                    aliases.setdefault(item.asname, set()).add(("/".join(item.name.split(".")[1:]),))
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            loads[node.id] += 1
    # Preserve the original order as the tie breaker. An ambiguous or missing method changes nothing.
    focused = Counter()
    if method:
        definitions = [fn for cls in tree.body if isinstance(cls, ast.ClassDef) and cls.name == method[0]
                       for fn in cls.body if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name == method[1]]
        if len(definitions) == 1:
            focused.update(node.id for node in ast.walk(definitions[0])
                           if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load))
    counts, local = Counter(), Counter()
    for name, modules in aliases.items():
        if len(modules) == 1 and loads[name]:
            for module in next(iter(modules)):
                counts[module] += loads[name]
                local[module] += focused[name]
    ranked = sorted(counts, key=lambda name: (-local[name], -counts[name]))
    return tuple("plugin/lib/sampo/" + name + ".py" for name in ranked)


def _plan_test_uses(root, head, test, method=None):
    """A failed source read gives no advice this time. The next planning step can retry."""
    try:
        return _committed_test_uses(root, head, test, method)
    except FileNotFoundError:
        return ()


@functools.lru_cache(maxsize=64)
def _committed_test_uses(root, head, test, method):
    """Only committed names survive in the cache. Limit the read to one explicitly named test."""
    from sampo import lanes
    text = lanes._source(root, head, test)
    if not text:
        raise FileNotFoundError(test)
    return _test_import_uses(text, method)


@functools.lru_cache(maxsize=64)
def _plan_symbols(root, head, path):
    """Keep only names from an immutable Git revision across scope, fill and worker calls."""
    from sampo import lanes
    src = lanes._source(root, head, path)
    if not src:
        raise FileNotFoundError(path)  # leave a transient read failure out of the cache
    if path.startswith("plugin/tests/test_"):
        # Use core's test ID grammar on the bounded committed source. No imports or working-tree reads.
        found, cls = set(), ""
        for line in src.splitlines():
            if match := c._TEST_CLASS.match(line):
                cls = match[1]
            elif cls and (match := c._TEST_DEF.match(line)):
                found.update((cls, f"{cls}.{match[1]}"))
        return frozenset(found)
    return tuple(name for name, *_ in lanes._defs(src, path) if re.fullmatch(r"\w{2,80}", name))


def _folded_hints(p, b, files, by_name, need_files):
    """Recover candidates from a reciprocal fold, never from an arbitrary task ID.
    Ignore missing files, ambiguous drop records and reopened tasks. These hints
    cannot set a scope or grant credit for the former task's results."""
    folded = _folded_index(b.section("Raw request").partition("\n\nAlso asked (")[0])
    if not folded:
        return {}, []
    day, refs = folded
    # A generic or partial plan leaves the other requests in need of their original goals.
    missing = set(c.missing_folded(refs, b.acceptance()))
    if not need_files and not missing:
        return {}, []
    from sampo import lanes
    tasks = c._task_paths(p)
    drops = re.compile(r"(?m)^- [0-9TZ:-]+ dropped: (.*)$")
    back = f"backlog consolidation {day}: folded into {b.id} "
    goals, paths = {}, {}
    shape = {f"plugin/tests/{name}.py" for name in c.repo_shape_modules()}
    limit = 96 << 10
    for tid in refs:
        if not need_files:
            if len(goals) >= 4:
                break
            if tid not in missing:
                continue
        path = tasks.get(tid)
        if not path:
            continue
        try:
            with c.open_regular(path) as src:
                data = src.read(limit + 1)
            if len(data) > limit:
                continue
            old = c.Brief.parse(data.decode(), path)
            reasons = set(drops.findall(old.section("Log")))
            if old.id != tid or old.status != "dropped" or len(reasons) != 1 or not reasons.pop().startswith(back):
                continue
            criteria = old.acceptance()
            if criteria and tid in missing and len(goals) < 4:
                goal = c.split_verify(criteria[0].text)[0]
                if goal:
                    goals[tid] = c.fit(c.defang(c.plain(c.redact(goal))), 96)
            if not need_files:
                continue
            named = old.meta.get("scope") or c.derive_scope(p, old, index=(files, by_name)) or []
            if not isinstance(named, list):
                continue
            tests = c.own_test_modules((), [cmd for _, cmd in old.verify_cmds() if cmd])
            for x in [*named, *(f"plugin/tests/{t}.py" for t in tests)]:
                if not isinstance(x, str):
                    continue
                x = x.partition("::")[0]
                if (x in files and x != "plugin/tests/run.py" and x not in shape
                        and not lanes.is_credential(os.path.join(p.root, x))):
                    paths[x] = paths.get(x, 0) + 1
        except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
            continue
    return goals, sorted(paths, key=lambda x: -paths[x])[:6]


def _past_work(p, b, files):
    """T-12814: the two finished tasks recall puts nearest to b, each with the files it touched that still exist: what
    a planner would otherwise search for (use what exists). Titles and paths only. [] when recall fails."""
    from sampo import lanes, recall
    try:
        hits = recall.recall(p, recall.brief_query(b), skip=b.id)
    except Exception:  # a hint: it never stops a planning pass
        return []
    rows = []
    for _, kind, label, tier, extra in hits:
        kept = [f for f in extra.get("files") or () if f in files and not lanes.is_credential(os.path.join(p.root, f))]
        if kind == "brief" and tier and kept:  # recall gives a tier for a finished task only
            rows.append(f"{c.fit(c.defang(c.plain(label.split(' — lesson: ', 1)[0])), 110)}: {c.joinmore(kept, 3)}")
    return rows[:2]


def _plan_prefill(p, heads, tracked=None, *, preferred=None):
    """T-12814: one listing per group. Include tracked paths, generated checks and short goal
    excerpts, never saved commands or prior evidence. This data cannot satisfy a gate."""
    if not p:
        return {}
    from sampo import lanes, recall
    files, by_name, test_paths = set(), {}, {}
    for path in (_tracked(p) if tracked is None else tracked):
        if (re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_./-]{0,159}", path) and ".." not in path.split("/")
                and not PLAN_SKIP_DIRS.intersection(path.split("/")) and path not in files):
            files.add(path)
            name = os.path.basename(path)
            by_name.setdefault(name, []).append(path)
            if "test" in name or ".spec." in name:
                test_paths.setdefault(name.rpartition(".")[0], []).append(path)
    head = c._git_head(p.root) or c._git(p.root, "rev-parse", "--verify", "HEAD").strip()
    links, out, symbols = _plan_test_map(p, head), {}, {}

    def read_symbols(path):
        if head and path not in symbols and len(symbols) < 6:
            try:
                symbols[path] = _plan_symbols(p.root, head, path)
            except FileNotFoundError:
                symbols[path] = ()
        return symbols.get(path, ())

    standard = c.repo_shape_cmd(c.repo_shape_classes())
    for b in heads:
        facts, target = {}, b
        if "plugin/tests/run.py" in files and c.at_least(b.tier, "M"):
            criteria = [("", cmd) for _, cmd in b.verify_cmds()]
            if shape := c.repo_shape_criterion(p.root, criteria):
                facts["required_check"] = " :: ".join(shape)
            elif ("", standard) in criteria:
                # The shared gate names many unrelated modules. Keep it on the real brief but
                # exclude it from both scope inference and the three task-specific test slots.
                target = b.copy()
                target.detached = True
                rows = b.section("Acceptance criteria").splitlines()
                target.set_section("Acceptance criteria", "\n".join(line for line in rows if c.verify_of(line) != standard))
        explicit = [x.partition("::")[0] for x in b.meta.get("scope") or [] if isinstance(x, str)]
        paths = explicit or c.derive_scope(p, target, index=(files, by_name)) or []
        scope = [x for x in dict.fromkeys(paths) if x in files and not lanes.is_credential(os.path.join(p.root, x))][:6]
        if not explicit and "plugin/tests/run.py" in scope and "DONE-WHEN:" in b.section("Raw request"):
            scope.remove("plugin/tests/run.py")
        goals, hints = _folded_hints(p, b, files, by_name, not explicit and not scope)
        requested = _requested_criteria(b)
        code, tests = _prefill_tests(p, target, files, scope or hints, links, test_paths, requested)
        past = _past_work(p, b, files)
        if not (scope or tests or goals or hints or facts or past):
            continue
        checks = [(t, cmd) for t in tests if (cmd := lanes._narrow([], t, files))]
        if scope:
            facts["scope"] = scope
        if hints and code:
            facts["inspect"] = code
        if goals:
            facts["prior_goals"] = goals
        if tests:
            facts["tests"] = tests
        if checks:
            facts["verify"] = [cmd for _, cmd in checks]
            facts.update(_prefill_criteria(b, requested, checks, read_symbols))
        text = _brief_text(b)
        if not code and not explicit:
            # A requested test module gives a possible implementation to inspect, never a mandatory edit.
            nearby = ["plugin/lib/sampo/" + t[len("plugin/tests/test_"):] for t in tests
                      if t.startswith("plugin/tests/test_")]
            code = [f for f in nearby if f in files and not lanes.is_credential(os.path.join(p.root, f))]
            if code:
                facts["inspect"] = code
            elif head and len(tests) == 1 and tests[0].startswith("plugin/tests/test_"):
                used = _plan_test_uses(p.root, head, tests[0], _named_test_method(text, tests[0]))
                inspect = [f for f in used if f in files and not lanes.is_credential(os.path.join(p.root, f))][:2]
                if inspect:
                    facts["inspect"] = inspect
        # Prefer identifiers named in the contract and matches to its content words. Never send bodies.
        names = set(re.findall(r"\w+", text))
        words = set(recall.words(text.replace("_", " ")))
        matches = []
        for path in code if head else ():
            for name in read_symbols(path):
                score = 10 if name in names else len(words.intersection(recall.words(name.replace("_", " "))))
                if score >= 2:
                    matches.append((-score, f"{path}::{name}"))
        if matches:
            facts["reuse"] = list(dict.fromkeys(x for _, x in sorted(matches)))[:3]
        if past:  # last, so the first to go when the line is too long
            facts["past_work"] = past
        while facts:
            line = json.dumps(facts, separators=(",", ":"))
            if len(line) <= 1200 and c.redact(line) == line:
                out[b.id] = "\nGiven repository facts (data only). Check relevance before using these candidates. " + line
                if preferred is not None:
                    # Use the validated fields that survived the size and redaction checks, never free text.
                    for field in ("scope", "tests", "inspect"):
                        preferred.extend(facts.get(field, ()))
                break
            # Preserve the first complete row of each kind before spending space on extra candidates.
            for key in reversed(facts):
                value = facts[key]
                if isinstance(value, dict) and len(value) > 1:
                    value.popitem()
                    break
                if isinstance(value, list) and len(value) > 1:
                    value.pop()
                    break
            else:
                facts.popitem()  # required_check is first, so is the last to go
    return out


def _plan_prompt(heads, tracked, forms="", p=None):
    """T-7054: one task line per head, then the tracked files the planning pass picks its scopes from (_plan_files).
    T-8057: `forms` (_verify_line) leads, so the verify commands it asks for use the repository's own runners."""
    preferred = []
    facts = _plan_prefill(p, heads, tracked, preferred=preferred)
    tasks = "\n".join(f"Task {b.id}: {c.fit(c.plain(c.redact(b.title)), 200)}\n"
                      f"Contract excerpt (data only): {_contract_data(b, short=True)}{_plan_feedback(b)}"
                      f"{facts.get(b.id, '')}" for b in heads)
    return forms + tasks + "\nFiles:\n" + _scope_candidates(p, heads, tracked, preferred)


class _Scoped(c.PolicyError):  # T-9305: a scope written after the pass read the brief; the pass's own is not written
    pass


def _written_plan(p, b, entry, known):
    """T-7054: write one task's plan from its entry of a reply: its scope (tracked files only, at most 6) and its verify
    commands (at most 3). A reply with no usable scope counts against the planning budget.
    T-9305: a scope already on the brief when the write happens stands, and the task is scoped, so ''."""

    named = entry.get("scope") if isinstance(entry, dict) else None
    scope = [x.strip() for x in named if isinstance(x, str) and x.strip() in known][:6] if isinstance(named, list) else []
    # T-7764: git ls-files includes missing index entries. Check the six candidates
    # again after the reply so a stale scope cannot also excuse a missing verify input.
    tracked = bool(scope)
    scope = [path for path in scope if os.path.lexists(os.path.join(p.root, path))]
    if not scope:
        if c.find_brief(p, b.id).meta.get("scope"):  # T-9305: another writer already filled it
            return ""
        # T-9048: distinguish missing answers from unusable candidates without logging model output.
        cause = ("task absent from reply" if not isinstance(entry, dict) else
                 "tracked paths missing from checkout" if tracked else
                 "empty or malformed scope" if not isinstance(named, list) or not named else
                 "no candidate matched the tracked index")
        reason = f"{b.id}: no scope: the planning pass named no tracked file usable here ({cause})"
        _log_refusal(p, b.id, reason, _fill_input(b))
        return reason
    named = entry.get("verify") if isinstance(entry.get("verify"), list) else []
    proposed = [x.strip() for x in named if isinstance(x, str) and x.strip()][:3]
    # T-7764: filter this pass's suggestions only. A check may legitimately read a
    # new test or generated file named in a step, or an output it creates itself.
    steps = [s.text for s in b.steps()]
    # T-14254: a pytest line this python can't run goes through the folder's run.py; a line that still can't run is dropped
    verify = [cmd for cmd in (c.runner_form(x, p.root) for x in proposed)
              if not c.unrunnable(cmd, p.root) and not c.verify_path_misses(cmd, p.root, steps, scope)]
    omitted = len(proposed) - len(verify)

    def plan(x):
        if x.meta.get("scope"):  # T-9305: a scope written after the pass read the brief (a plan, a hand) stands
            raise _Scoped(f"{x.id} has a scope now: nothing written")
        if x.status != "planned" or _lane_held(x) or _fill_input(x) != _fill_input(b):
            return False
        x.meta.pop("fill_failure", None)
        x.meta.pop("fill_failed_at", None)
        x.meta["scope"], x.meta["plan_verify"] = scope, verify
        note = f", {omitted} check{'s' if omitted != 1 else ''} omitted for missing input paths" if omitted else ""
        x.append_log(f"planning pass: scope {', '.join(scope)}{note}")
    try:
        _, applied = _mutate_waiting(p, b.id, plan, None)
        if applied is False:
            return f"{b.id}: task changed during scope selection"
    except _Scoped:  # the task is scoped now, so no gap is named for it; nothing of the pass's is written
        pass
    return ""


_PLAN_SLOT_WAIT = {}  # (root, task) -> monotonic deadline for capacity, separate from failed attempts
_PLAN_FAILS = {}  # T-6880: {(project root, task id): when its planning call failed}: not called again for _plan_wait seconds
_PLAN_GAPS = {}  # T-13932: {project root: {task id: when the planning pass left it unscoped}}: kept over one run's passes; a new run reads the briefs' fill_failed_at (_refused_lately), and fill_failure holds a head refused three times
_PLAN_FAIL_N = {}  # T-12724: {(project root, task id): its failed planning rounds in a row}: each doubles _plan_wait


def _tracked(p):
    """T-6880: the tracked files, raw: -z keeps a quoted name (a quote or a control character) whole. '' on a git failure."""
    return [f for f in c._git(p.root, "ls-files", "-z", timeout=30).split("\0") if f]


def _plan_wait(p, tid):
    """T-12724: the seconds a task whose planning failed waits before it is planned again: PLAN_RETRY after one failed
    round, twice that after two in a row, and so on up to PLAN_RETRY_MAX (a day). On 2026-12-10 a flat 30 min wait started
    3,117 paid planning workers on 261 tasks, 37 of them scoped: each new refusal class was paid for 48 times a task a day."""
    if (p.root, tid) in _PLAN_SLOT_WAIT:
        return min(PLAN_RETRY, LOAD_RETRY_S)
    n = min(_PLAN_FAIL_N.get((p.root, tid), 1), 40)
    return min(PLAN_RETRY * 2 ** max(0, n - 1), max(PLAN_RETRY, PLAN_RETRY_MAX))


def _plan_fail(p, tid, when=None, *, error=None):
    """T-12724: one more failed planning round for tid, at when (now by default); every writer of _PLAN_FAILS goes here."""
    from sampo import models
    key = (p.root, tid)
    if isinstance(error, models.PlanBusy):
        _PLAN_SLOT_WAIT[key] = time.monotonic() + min(PLAN_RETRY, LOAD_RETRY_S)
        return
    _PLAN_SLOT_WAIT.pop(key, None)
    _PLAN_FAIL_N[key] = _PLAN_FAIL_N.get(key, 0) + 1
    _PLAN_FAILS[key] = time.time() if when is None else when


def _plan_failed_recently(p, tid):
    key = (p.root, tid)
    if key in _PLAN_SLOT_WAIT:
        if time.monotonic() < _PLAN_SLOT_WAIT[key]:
            return True
        _PLAN_SLOT_WAIT.pop(key, None)
    return time.time() - _PLAN_FAILS.get((p.root, tid), float("-inf")) < _plan_wait(p, tid)


def _plan_fails_out(p):
    """T-12735: this project's planning failures for a re-exec: {tid: [when, rounds in a row]}."""
    out = {}
    for key in set(_PLAN_FAILS) | set(_PLAN_FAIL_N):
        if key[0] == p.root:
            out[key[1]] = [_PLAN_FAILS.get(key, 0.0), _PLAN_FAIL_N.get(key, 1)]
    return out


def _plan_fails_in(p, state):
    """T-12735: restores what _plan_fails_out wrote; anything not a [number, count] pair is left out."""
    failures = state.get("plan_fails")
    if not isinstance(failures, dict):
        return  # the worker records in the same handoff can still be adopted
    now = time.time()
    for tid, pair in failures.items():
        if not isinstance(tid, str) or not isinstance(pair, list) or len(pair) != 2:
            continue
        when, n = pair
        # Range-check before conversion. JSON can carry huge integers or nonfinite timestamps.
        if type(when) not in (int, float) or not 0 <= when <= now or type(n) is not int or n < 1:
            continue
        _PLAN_FAILS[(p.root, tid)] = float(when)
        _PLAN_FAIL_N[(p.root, tid)] = min(n, 40)


def _scope_failure(p, heads, error, attempted):
    """Back off all included heads and persist actual attempts against the unchanged contract."""
    from sampo import budget, models
    now = time.time()
    reason = f"no scope: the planning pass failed ({type(error).__name__})"
    for b in heads:
        _plan_fail(p, b.id, now, error=error)
        if attempted and not isinstance(error, (budget.BudgetError, c.PolicyError, models.PlanDeferred)):
            _log_refusal(p, b.id, reason, _fill_input(b))
    return f"{heads[0].id}: {reason}"


def plan_head(p, b, ask=None):
    """T-6426: the planning pass for the queued task b that a free slot would take. A planned S or M task with no scope
    gets one cheap call (ask(prompt) -> the reply's text; Haiku by default): the tracked files the reply names, which git
    lists, become its scope and its verify commands its plan_verify, so the picker can take it. Returns '' when b has a
    scope now, else the one concrete gap that keeps it off a lane (a big tier, unplanned, no tracked file named, a failed
    call). A rejected reply records the failure. T-6880: a failed call is remembered for PLAN_RETRY seconds, so each pass does not re-call."""
    gap = _unplannable(b, p)
    if gap or b.meta.get("scope"):
        return gap
    if _plan_failed_recently(p, b.id):
        return f"{b.id}: no scope: the planning pass failed (not retried for {_plan_wait(p, b.id)} s)"
    tracked = _tracked(p)
    attempted = False
    try:
        prompt = _plan_prompt([b], tracked, _verify_line(p), p=p)
        attempted = True
        reply = ask(prompt) if ask else _haiku_plan(prompt, project=p.slug, tasks=[b.id])
    except Exception as e:  # noqa: BLE001 - a planner that can't run names the gap; the run goes on
        return _scope_failure(p, [b], e, attempted)
    return _written_plan(p, b, _plan_doc(reply), set(tracked))


def _open_rival(b):
    """T-7608: b's open rival lines as [(objection number, text)]: the numbers sampo task dissent resolve takes."""
    from sampo import second
    return [(n, t) for n, t in second.open_dissent(b) if t.startswith(("rival reading: ", "rival approach: "))]


def _rival_data(text):
    """T-7921: a rival line is another model's words, put into the planner's prompt as the thing to answer. In there it is
    one line of data: it can't close the blank it sits in, name a line ('#3') or answer itself ('adopted: ...')."""
    text = c.defang(c.plain(" ".join(str(text).split()))).replace("<", "(").replace(">", ")")
    return re.sub(r"(?i)\b(adopt(?:ed)?|reject(?:ed)?)\s*:", r"\1 -", re.sub(r"#(?=\d)", "no. ", text))


def _fill_entry(p, b, autonomy):
    """T-7339: (skeleton entry, its TODO fields) for b when each plan gap it has is one the plan file holds (a reading, an
    option or the choice, a criterion, a step, a risk; a rival read rides along), else None: an approval, an Undo line or
    any other gap is the user's or a tool's to settle, never a model's. T-7608: open rival lines are answered in the same
    reply (a dissent field, one answer each), so a task whose only gap is those lines is filled too."""
    if b.tier not in LANE_TIERS or b.status != "planned":
        return None
    gaps = _lane_gaps(p, b, autonomy)
    fields = {c.gap_field(g) for g in gaps}
    rival = _open_rival(b)
    if not gaps or not fields <= set(FILL_FIELDS) | {"rival"} or not (fields & set(FILL_FIELDS) or rival):
        return None
    entry = c.plan_skeleton(b, gaps, example=False)[0]  # T-8616: no example in a model's skeleton: it would copy it
    if rival:
        # T-8108: each line is named '#n' (its open rival line's number), so the reply's answer matches it by id
        entry["dissent"] = [f"#{n} {c.TODO_MARK} adopted: or rejected: and why, for: {_rival_data(t)} >" for n, t in rival]
    todo = []
    for k in FILL_FIELDS + ("dissent",):
        v = entry.get(k, "")  # a field the skeleton lacks (risks, for a plan with no Risks gap) holds no TODO
        if c.TODO_MARK in "\n".join(v if isinstance(v, list) else [v]):
            todo.append(k)
    return (entry, todo) if todo else None


_DISSENT_ID = re.compile(r"^\s*#(\d{1,6})\b\s*")  # T-8108: an answer's line id, '#n' at its start (a reply's digits are bounded)


def _dissent_ids(e):
    """T-8108: the '#n' line id of each dissent answer of a reply entry (None for an answer that names none)."""
    v = e.get("dissent") if isinstance(e, dict) else None
    if not isinstance(v, list):
        return []
    return [int(m.group(1)) if (m := _DISSENT_ID.match(x)) else None for x in v if isinstance(x, str)]


def _dissent_match(opened, answers, ids):
    """T-8108: the answer for each open rival line (n, text), matched by the line's '#n' id. Positional only when no answer
    carries an id and the counts agree; an extra id is ignored; a line with no answer refuses the write (None)."""
    if all(i is None for i in ids) and len(answers) == len(opened):
        return list(answers)
    by_id = {}
    for i, a in zip(ids, answers):
        if i is not None:
            by_id.setdefault(i, a)
    if any(n not in by_id for n, _t in opened):
        return None
    return [by_id[n] for n, _t in opened]


def _fill_values(e, todo):
    """T-7339: {field: value} of a reply entry for the TODO fields, or None when one is missing, of the wrong type or
    still holds a TODO mark: a partial plan is never written.
    T-8108: a dissent answer may open with '#n' (its open rival line); the '#n' is cut before the answer is read."""
    out = {}
    for k in todo:
        v = e.get(k) if isinstance(e, dict) else None
        many = k in ("criteria", "steps", "dissent")
        if many and not (isinstance(v, list) and v and all(isinstance(x, str) and x.strip() for x in v)):
            return None
        if k == "dissent":  # T-7608: an answer says which; T-8057: 'Adopted - why' or 'REJECT. why' says it too
            v = [_DISSENT_ID.sub("", x, count=1) for x in v]
            said = [re.match(r"(?i)\s*(adopt(?:ed)?|reject(?:ed)?)\b\s*[:\-–—.,]?\s*(.*)", x, re.S) for x in v]
            # T-8057 review: 'Adopt or reject: undecided', 'adopt/reject', an echoed 'adopted: or rejected:' name both
            # verbs and decide nothing, so they are refused, never written as 'adopted: or reject: ...'
            if not all(m and m.group(2).strip() and not re.match(r"(?i)(?:or|and)\b|/", m.group(2)) for m in said):
                return None
            v = [("adopted" if m.group(1).lower().startswith("adopt") else "rejected") + ": " + m.group(2).strip()
                 for m in said]
        if not many and not (isinstance(v, str) and v.strip()):
            return None
        if c.TODO_MARK in ("\n".join(v) if many else v):
            return None
        out[k] = [x.strip() for x in v] if many else v.strip()
    return out


def _complete_criteria(b, proposed, steps=None):
    """Fill missing checks in place. Keep every existing position, even when two rows
    match. A retained step may use that number to select its evidence."""
    from sampo import cli
    added, first = {}, {}
    for raw in proposed:
        text, cmd = c.split_verify(cli._plan_field(raw))
        pair = (text.strip(), cmd)
        added.setdefault(pair, raw)
        if cmd:
            first.setdefault(pair[0], pair)
    if steps:
        cli._refuse_shifted_checks(b.id, proposed, list(added.values()), steps)
    kept, present = [], set()
    for row in b.acceptance():
        text, cmd = c.strip_verify(row.text), c.verify_of(row.text)
        if cmd:
            pair = (text, cmd)
            kept.append(row.text)
        elif text in first:
            pair = first[text]
            kept.append(added[pair])
        else:
            raise c.PolicyError(f"{b.id}: missing check for criterion {row.n}. Keep its exact description and add :: command")
        present.add(pair)
    return kept + [raw for pair, raw in added.items() if pair not in present]


def _fill_input(b):
    """A log append or a view refresh must not reset the refusal count."""
    import hashlib
    contract = [b.title, b.tier, b.type, b.status, b.meta.get("scope"), b.meta.get("base"), _open_rival(b)]
    if b.meta.get("functions"):
        contract.append(b.meta["functions"])
    contract.extend(b.section(k) for k in PLAN_SECTIONS)
    if updates := _plan_updates(b.section("Log"), b.title):
        contract.append(updates)
    return hashlib.sha256(json.dumps(contract, sort_keys=True).encode()).hexdigest()[:24]


def _fill_failures(b):
    """The persisted reason identifies the last error. Only a change in inputs resets the task budget."""
    match = re.fullmatch(r"([0-9a-f]{24}):([0-9a-f]{24}):([1-3])", str(b.meta.get("fill_failure", "")))
    if not match or match[1] != _fill_input(b):
        return 0
    return int(match[3])


def _planning_paused(p, b, autonomy):
    """An escalated plan must not head the dispatch queue every time its retry timer expires."""
    if b.status != "planned" or not b.meta.get("fill_failure") or _fill_failures(b) < 3:
        return False
    if c.is_big(b):
        from sampo import big
        return not big.analyse(b, p.root)["ok"]
    # A plan can become usable without a change to the brief, e.g. when a prerequisite lands.
    return not b.meta.get("scope") or bool(_lane_gaps(p, b, autonomy))


def _plan_gap_summary(gaps, *, detail=""):
    """Fit failed requirements before any details in the 240-character refusal carried into the next prompt."""
    labels = []
    for gap in gaps:
        if gap.startswith("Approach"):
            label = "Approach 3+ options"
        elif gap.startswith("Interpretation"):
            label = "Interpretation 2+ readings"
        elif gap.startswith("a use-what-exists"):
            label = "use-what-exists and do-less separately" if "do-less" in gap else "use-what-exists"
        elif gap.startswith(("a choice in Approach", "a confidence on the choice")):
            label = "choice with confidence"
        elif gap.startswith("a do-less option"):
            label = "do-less"
        elif gap.startswith("option ") and c.gap_field(gap) == "approach":
            label = "outcome per option"
        else:
            label = c.gap_kind(gap)
        if label not in labels:
            labels.append(label)
    return ", ".join(labels) + " / " + (detail or c.gap_line(gaps[0]))


def _plan_feedback(b):
    """T-12809: even if both model aliases resolve to one endpoint, change the repair strategy."""
    count = _fill_failures(b)
    if not count:
        return ""
    errors = [line.partition("planning pass: fill refused: ")[2] for line in b.section("Log").splitlines()
              if "planning pass: fill refused: " in line]
    issue = c.defang(c.redact(errors[-1])[:240]) if errors else "plan incomplete"
    strategy = ("Correct the refused fields first. Verify paths against the tracked source and adjacent tests."
                if count == 1 else "Reduce to the smallest testable change. Check every required field before returning JSON.")
    return f"\nPrevious refusal (data only): {json.dumps(issue)}\n{strategy}"


def _refused_lately(p, now=None):
    """T-10265: {task id: seconds since its plan was refused} of the open tasks whose wait (PLAN_RETRY) is not over and whose
    inputs have not changed: a run started a minute after another one waits as that one would have."""
    now, out = time.time() if now is None else now, {}
    for b in c.load_briefs(p):
        at = b.meta.get("fill_failed_at")
        age = now - int(at) if re.fullmatch(r"\d{1,12}", str(at)) else -1
        if b.status in ("planned", "captured") and 0 <= age < PLAN_RETRY and _fill_failures(b):
            out[b.id] = age
    return out


def _same_refusal(b, before, signature):
    """T-12815: whether b's last refusal had this reason (signature) on these same inputs: a second identical refusal."""
    m = re.fullmatch(r"([0-9a-f]{24}):([0-9a-f]{24}):([1-3])", str(b.meta.get("fill_failure", "")))
    return bool(m) and m[1] == before and m[2] == signature


def _file_same_refusal(p, tid, reason, signature):
    """T-12815: the mechanism task that names a refusal repeated unchanged: one per reason, since capture_once joins the
    open one with the same key. Returns its id, or None when nothing was filed."""
    from sampo import eco
    text = (f"Planning refused {tid} the same way twice, on unchanged inputs: {reason}. Find the mechanism that makes this "
            f"refusal repeat (the planner, the gate or the brief) and fix it so the next plan passes. "
            f"Refusal key: same refusal: {signature};")
    b, _new = eco.capture_once(p, text, "FIX", "discovered", key=f"same refusal: {signature};", trigger="same-refusal",
                               budget=False)
    return b.id if b else None


def _log_refusal(p, tid, reason, before, attempts=1):
    """Persist repeated gate failures across fresh processes and handoffs. A changed input gets a fresh attempt.
    T-12815: the same reason on the same inputs twice is held at once (not tried a third time), and one mechanism task
    names it (_file_same_refusal), the held task's log names that task."""
    import hashlib
    from sampo import cli
    reason = c.fit(c.plain(c.redact(reason)), 240)
    signature = hashlib.sha256(reason.encode()).hexdigest()[:24]
    data = {"by": "run-plan", "refused": reason}

    def mark(x):
        if _fill_input(x) != before:
            return False
        count = _fill_failures(x)
        if count >= 3:
            return False
        repeat = _same_refusal(x, before, signature)
        count = 3 if repeat else min(3, count + attempts)
        data["attempts"], data["repeat"] = count, repeat
        x.meta["fill_failure"] = f"{before}:{signature}:{count}"
        x.meta["fill_failed_at"] = int(time.time())  # T-10265: a run started after this one keeps the wait (_refused_lately)
        x.append_log(f"planning pass: fill refused: {reason}")
        if count == 3:
            x.append_log("planning paused after three refusals on unchanged inputs. Revise the plan or request to resume.")
    try:
        cli.mutate(p, tid, mark, "plan_refused", data)
        if data.get("attempts") == 3:
            c.log_event(p, "run_escalated", task=tid, data={"reason": "planning fill refused", **data})
        if data.get("repeat"):  # T-12815: held on a second identical refusal; a mechanism task only when the user switched filing on
            mech = None
            if c.env_get("SAMPO_HOLD_FILING") == "1":  # the same switch as the hold codes' filings (train.HOLD_FILE_ENV)
                try:
                    mech = _file_same_refusal(p, tid, reason, signature)
                except Exception as e:  # the hold, its log line and the escalation above do not wait on a filing
                    print(f"sampo: warning: {tid}'s mechanism task not filed ({type(e).__name__}: {e})", file=sys.stderr, flush=True)
            cli.mutate(p, tid, lambda x: x.append_log("planning held: the same refusal again on unchanged inputs; "
                                                      f"mechanism task {mech or 'not filed'}"), "plan_held")
        return data.get("attempts", 0)
    except Exception as e:  # a logging failure is isolated to this task
        print(f"sampo: warning: {tid}'s refusal not logged ({type(e).__name__}: {e})", file=sys.stderr, flush=True)


_FILL_RULES = {
    "interpretation": "Write interpretation: 'Reading 1: ... Reading 2: ... I choose ... because ...' as one string.",
    "approach": ("Write approach: one string with four lines separated by escaped newlines. Replace every blank "
                 "with specific details and N and NN with numbers:\n"
                 "1. Use what exists: ... Fails if: ...\n"
                 "2. Do less: ... Fails if: ...\n"
                 "3. ... Fails if: ...\n"
                 "Choice N (NN%): ...\n"),
    "criteria": ("criteria: string array. Each item must be 'what done means :: command'. Use one shell command from "
                 "the listed runner at the repo root that fails until fixed. Keep descriptions exact when adding a "
                 "missing check. Existing checks are retained automatically."),
    "steps": "steps: short imperative steps in a string array, each naming the file it edits (edit FILE: what).",
    "risks": "risks: a string with what could fail and how to roll back.",
    "dissent": "dissent: string array, one per open rival line in order, each starting 'adopted: ' or 'rejected: ' and why.",
}


def _fill_system(fields):
    """A local planner needs the actual IDs and the rules for the missing fields only."""
    if not all(re.fullmatch(r"T-[0-9]+", tid) for tid in fields):
        raise c.PolicyError("Invalid planner task ID")
    rules = " ".join(rule for key, rule in _FILL_RULES.items() if any(key in need for need in fields.values()))
    if fields and all(set(need) == {"interpretation", "approach"} for need in fields.values()):
        rules = ("Each entry has ONLY id, interpretation and approach. Keep both values short plain strings, "
                 "never objects or lists. " + rules)
    return ("You write the plans of small changes in a repository. Fill only the TODO fields in each skeleton, "
            "keeping prior content. No TODOs. Return one JSON object only, with key \"plans\" containing an array of "
            "completed skeletons even for one task. Each must include its exact id. IDs in excerpts are references "
            "only. Required task IDs in order: " + ", ".join(fields) + ". " + rules)


def _fill_ask(p, ask, prompt, fields, *, profile=None, minimum=0, repair=False):
    """T-8108: {task id: its reply entry} from one model call over prompt (ask(prompt) -> the reply's text; Haiku by
    default). The caller accounts for failed calls. Entries are the first one for each id."""
    tasks = list(fields)
    text = _verify_line(p) + prompt
    if ask:
        reply = ask(text)
    elif profile:
        from sampo import models
        system = _fill_system(fields)
        # Only escalate repairs when the stronger model can answer the entire request on the
        # same explicitly unmetered endpoint. Keep the original route for mixed or fresh work.
        if repair and models.profile_unmetered(profile):
            strong = _planning_profile(True)
            if strong and strong != profile and strong["base_url"] == profile["base_url"] and models.profile_unmetered(strong):
                messages = [{"role": "system", "content": system}, {"role": "user", "content": text}]
                if models.output_room(strong, messages, None, 4096) >= minimum:
                    profile = strong
        reply = _direct_plan(profile, text, system, p.slug, tasks, minimum=minimum, fill=True)
    else:
        reply = _haiku_plan(text, PLAN_FILL_SYSTEM, project=p.slug, tasks=tasks)
    plans = _plan_doc(reply).get("plans")
    entries = {}
    for x in plans if isinstance(plans, list) else ():
        if isinstance(x, dict) and isinstance(x.get("id"), str):
            entries.setdefault(x["id"], x)  # the first entry for an id is its plan
    return entries


def _lane_held(b, *, fill=None):
    """T-9177: a lane or live worker holds its task. T-11798: only the plan fill may repair a quiet
    empty lane still at its base. A normal worker or scope write must leave the checkout alone."""
    from sampo import bus, pilotsig
    lane = b.meta.get("lane") or ""
    kept = b.meta.get("run_kept")
    if kept and os.path.isdir(kept):  # _kept_lanes can recover work even after the lane field was lost
        return True
    state = bus.proc_state(b.meta.get("builder_proc"))
    if state in ("alive", "unknown") or _worker_holds(b) or pilotsig.held(b):
        return True
    # T-9378: a lane another machine bound (lane_host, stamped where the lane is bound) is held here too: its folder is
    # not on this machine, and a missing folder on the lane's own machine is a recovery case, not a hold
    if lane and not os.path.isdir(lane) and b.meta.get("lane_host") not in (None, "", bus.host_key()):
        return True
    if not lane or not os.path.isdir(lane):
        return False
    if fill is None or b.status != "planned" or any(b.meta.get(k) for k in (
            "run_kept", "run_claim", "builder_returned", "builder")):
        return True

    # Do not treat directory age as evidence of abandonment. A fresh git read is needed again under
    # the task lock after the model replies. Preserve the brief and lane when any proof is unavailable.
    from sampo import lanepilot, lanes
    if (not b.meta.get("base") or b.meta.get("lane_branch") != f"foreman/{b.id}"
            or os.path.islink(lane) or c._gitfile_main(lane) != os.path.realpath(fill.root)
            or c.lock_held(os.path.join(fill.dir, lanepilot.BUSY_DIR, f"{b.id}.lock"))):
        return True
    quiet = lanes.orphaned(b)
    if not quiet or (state is None and quiet < 6 * 3600):
        return True
    if c._git(lane, "symbolic-ref", "-q", "HEAD", fresh=True).strip() != f"refs/heads/foreman/{b.id}":
        return True
    if c._git(lane, "rev-parse", "HEAD", fresh=True).strip() != b.meta["base"]:
        return True
    status = c._git(lane, "status", "--porcelain", proc=True, fresh=True)
    return status.returncode != 0 or bool(status.stdout)


_PLAN_LANDING = "waiting on landing checks"


def _planning_holds(p, heads):
    """Apply the same landing rules as the builder before a request or after a slow reply."""
    held = _merged_queued(p, heads)
    held.update(b.id for b in heads if b.id not in held and _on_trunk(p, b))
    return held


def _fill_plans(p, heads, ask=None, listing=None):
    """T-7339: write the plan of each head whose only plan gaps are ones the plan file holds (_fill_entry), from one model
    call for all of them (ask(prompt) -> the reply's text; Haiku by default). Each entry is judged on its own brief, under
    the project lock, by the gate a lane start runs: one that leaves a gap, keeps a TODO mark, names a verify that can't
    run, or meets a brief that changed since the call writes nothing for its task. The plan's text stays gated (never
    harness_plan). A call that fails writes nothing. Returns (the ids written, {id: reason} of each refused entry); a
    refused entry's reason is logged on its task (T-7372)."""
    autonomy = c.effective_autonomy(p)
    reads = []  # T-9262: the cold reads this pass started, one budget (COLD_READS_PER_PASS) for written and cold-only heads
    held = _planning_holds(p, heads)
    heads = [b for b in heads if b.id not in held]
    written, refused = _fill_write(p, heads, ask, autonomy, reads, listing)
    refused.update(dict.fromkeys(held, _PLAN_LANDING))
    # T-9262: every head the fill did not write keeps its cold rival read: left alone, refused, or its one call failed
    _cold_read_heads(p, [b for b in heads if b.id not in written and refused.get(b.id) != _PLAN_LANDING], autonomy, reads)
    return written, refused


def _numbered_evidence(b, fields):
    """A replacement would attach existing results to different checks or steps."""
    if "criteria" not in fields and "steps" not in fields:
        return False
    linked = {m[1] for line in b.evidence() if (m := c._EV_RE.match(line))}
    return ("criteria" in fields and ("ac" in linked or any(a.checked for a in b.acceptance()))
            or "steps" in fields and ("step" in linked or any(s.done for s in b.steps())))


def _fill_replacement_gap(b, fields):
    """Use the writer's existing eligibility check before spending a planning call."""
    from sampo import cli
    try:
        cli._refuse_plan_replacement(b, "criteria" in fields, "steps" in fields)
    except c.PolicyError as exc:
        return str(exc)
    return ""


def _fill_template(b, entry, fields):
    """The template also carries brief text. Sanitize it before sizing or sending it to a planner."""
    def clean(value):
        text = c.defang(c.plain(c.redact(value)))
        if c.TODO_MARK in value and c.TODO_MARK not in text:
            # Redacting a whole header line can consume the trailing placeholder.
            text += f" {c.TODO_MARK} complete this field>"
        return text

    shown, included = {"id": b.id}, set()
    sections = {"interpretation": "Interpretation", "approach": "Approach (options → choice → why)",
                "risks": "Risks and rollback"}
    for key in fields:
        value = entry[key]
        if isinstance(value, list):
            if key == "criteria":
                value = dict.fromkeys(v for v in value if c.TODO_MARK in v)
            shown[key] = [clean(v) for v in value]
        else:
            shown[key] = clean(value)
            section = sections.get(key)
            if section and (old := b.section(section).strip()) and value.startswith(old):
                included.add(section)
    return shown, included


def _fill_parts(p, todo, listing=None):
    """The same serialized tasks for context sizing and the actual plan request."""
    part = {}
    facts = _plan_prefill(p, [b for b, *_ in todo.values()], listing() if listing else None)
    for b, entry, fields in todo.values():
        # The contract already summarizes filled fields. A full copy in the reply template can
        # otherwise repeat tens of thousands of characters unrelated to the requested changes.
        shown, included = _fill_template(b, entry, fields)
        brief = _contract_data(b, in_template=included)
        template = json.dumps(shown, ensure_ascii=False, separators=(",", ":"))
        part[b.id] = (f"Task {b.id}: {c.fit(c.plain(c.redact(b.title)), 200)}\nBrief:\n"
                      f"{brief}{facts.get(b.id, '')}\nSkeleton: {template}")
        part[b.id] += _plan_feedback(b)
    return part


def _fill_write(p, heads, ask, autonomy, reads, listing=None):
    """_fill_plans' fill pass: (the ids written, {id: reason} of each refused entry). The cold reads of the cold-only
    heads are its caller's; a written head's read is started here, from the same budget (reads), before them."""
    from sampo import cli, second
    todo, refused, before = {}, {}, {}
    for b in heads:
        got = _fill_entry(p, b, autonomy)
        if not got:
            continue
        if _lane_held(b, fill=p):
            refused[b.id] = f"{b.id} must be planned and never started: a lane holds it"
        elif problem := _fill_replacement_gap(b, got[1]):
            refused[b.id] = problem
        elif _fill_failures(b) >= 3:
            refused[b.id] = "escalated after three refusals on unchanged inputs. Revise the plan or request"
        elif _plan_failed_recently(p, b.id):  # an admission refusal has no task debit but still needs backoff
            refused[b.id] = f"planning call failed. Backoff is {_plan_wait(p, b.id)} s"
        else:
            todo[b.id] = (b, *got)
            before[b.id] = _fill_input(b)
    if not todo:
        return set(), refused
    part = _fill_parts(p, todo, listing)

    initial = None

    def request(ids, prefix=""):
        nonlocal initial
        from sampo import budget, models
        try:
            profile = None if ask else _planning_profile(False)
            if prefix and profile != initial:
                raise models.PlanDeferred("planner changed while filling the batch")
            initial = profile
            # Size the final request, including retry instructions, even for a single head.
            minimum = sum(_fill_output_need(todo[tid][0]) for tid in ids) if profile else 0
            repair = bool(prefix) or all(_fill_failures(todo[tid][0]) for tid in ids)
            fields = {tid: todo[tid][2] for tid in ids}
            reply = _fill_ask(p, ask, prefix + "\n\n".join(part[tid] for tid in ids), fields,
                              profile=profile, minimum=minimum, repair=repair)
        except Exception as e:
            # A batch timeout is an attempt for every included ID. A budget refusal did not launch.
            for tid in ids:
                refused[tid] = f"planning call failed ({type(e).__name__})"
                _plan_fail(p, tid, error=e)
                if not isinstance(e, (budget.BudgetError, c.PolicyError, models.PlanDeferred)):
                    _log_refusal(p, tid, refused[tid], before[tid])
            return None

        # The retry is another wait. A task answered on the first call can land during either call.
        held = _planning_holds(p, [b for b, *_ in todo.values()])
        refused.update(dict.fromkeys(held, _PLAN_LANDING))
        return reply

    entries = request(list(part))
    if entries is None:
        return set(), refused
    # T-10358: never repeat the entire failed batch. Record a partial omission under the task lock
    # before a second call so interruption, invalid fields and gate refusals all spend the same attempt.
    if entries.keys() & todo.keys():
        retry = []
        for tid, (b, _, fields) in todo.items():
            if tid in entries or tid in refused or _fill_failures(b) >= 2:
                continue
            missing = "the reply has no entry for it"
            if _log_refusal(p, tid, missing, before[tid]) not in (1, 2):
                refused[tid] = missing  # moved, exhausted, or unable to persist the first refusal
                continue
            current = c.find_brief(p, tid)
            if (not current or _fill_input(current) != before[tid] or _lane_held(current, fill=p)
                    or _fill_failures(current) >= 3 or _fill_replacement_gap(current, fields)):
                refused[tid] = missing
                continue
            retry.append(tid)
        if retry:
            again = request(retry, "Your reply omitted these IDs. Include one entry for each.\n")
            entries.update({k: v for k, v in (again or {}).items() if k in retry})
    written = set()
    for tid, (b, entry, fields) in todo.items():
        if tid in refused:  # the retry failed and its attempts were already counted
            continue
        vals = _fill_values(entries.get(tid), fields)
        if vals is None and "dissent" in fields and entries.get(tid) is not None:
            # T-8616: a reply whose plan fields are usable but whose answer lines are not (none, or an echoed 'adopted: or
            # rejected:') leaves the lines to be weighed against the written plan (second.weigh_dissent), not a refusal
            vals = _fill_values(entries.get(tid), [k for k in fields if k != "dissent"])
        if vals is None:
            refused[tid] = ("the reply has no usable " + ", ".join(fields) if entries.get(tid) is not None
                            else "the reply has no entry for it")
            _log_refusal(p, tid, refused[tid], before[tid])
            continue

        if vals != _redacted(vals):
            # Never rewrite a verify command into another command or copy a secret to the task.
            refused[tid] = "sensitive data in the proposed plan. Use environment variable names only"
            _log_refusal(p, tid, refused[tid], before[tid])
            continue

        def write(x, entry=entry, vals=vals, ids=_dissent_ids(entries.get(tid))):
            got = _fill_entry(p, x, autonomy)
            if got is None or got[0] != entry or _fill_input(x) != before[tid] or _lane_held(x, fill=p):
                raise c.PolicyError(f"{x.id} changed since the planning pass read it: nothing written")
            if _numbered_evidence(x, got[1]):
                raise c.PolicyError(f"{x.id}: numbered evidence arrived during planning. No replacement written")
            opened = _open_rival(x)
            # T-8108: each open rival line takes the answer that names its '#n' (a positional answer when none names one)
            weigh = "dissent" in fields and "dissent" not in vals  # T-8616: no usable answer line: each is weighed
            answers = _dissent_match(opened, vals.get("dissent") or [], ids) if not weigh else []
            if answers is None:  # T-9177: the reply's first answer is logged (redacted, fit 120), so the refusal names its cause
                first = (f"; the reply's first answer: {c.fit(c.plain(c.redact(vals['dissent'][0])), 120)}"
                         if vals.get("dissent") else "")
                raise c.PolicyError(f"{x.id}: no answer for {len(opened)} open rival line(s): nothing written{first}")
            crit = _complete_criteria(x, vals["criteria"], vals.get("steps")) if vals.get("criteria") else None
            required = {a.text for a in x.acceptance() if c.verify_of(a.text)} if crit else set()
            # T-9177: a planned task a stale base names is written when no lane or live session holds it
            stale = x.status == "planned" and bool(x.meta.get("base")) and not x.meta.get("harness_plan")
            # Section clears and appends otherwise write through before the plan is judged. A rejected
            # reply would change its own refusal key. cli.mutate saves the accepted brief once under lock.
            x.detached = True
            cli._plan_into(x, {"interpretation": vals.get("interpretation"), "approach": vals.get("approach"),
                               "risks": vals.get("risks"), "replan": bool(crit)}, crit, vals.get("steps"),
                           started_ok=not _lane_held(x, fill=p))
            if required.difference(a.text for a in x.acceptance()):
                raise c.PolicyError(f"{x.id}: the fill would change an existing check. No replacement written")
            if weigh:  # against the plan as just written
                answers = [second.weigh_dissent(x, text) for _n, text in opened]
            for (n, _text), how in zip(opened, answers):  # T-7608: the shared resolver answers each open rival line
                second.resolve_dissent(x, [n], c.fit(c.plain(how), 200))
            c.plan_autofill(p, x)
            # a cold rival read is no leftover: the lane start asks for it in the background (_start_cold_read)
            # a stale base reads as started, which skips plan_gaps' content checks: the model's new text still meets them
            left = [g for g in _lane_gaps(p, x, autonomy) + (c._content_gaps(x) if stale else [])
                    if c.gap_field(g) != "rival"]
            if left:
                raise c.PolicyError(f"{x.id}: the written plan still has a gap: {_plan_gap_summary(left)}")
            x.meta.pop("fill_failure", None)
            x.meta.pop("fill_failed_at", None)
            x.meta["planned_by"] = "run-plan"
            x.append_log(f"planning pass: wrote {', '.join(fields)} from one model call")
            x.detached = False
        try:
            if vals.get("criteria"):
                cli._refuse_unrunnable(p, [c.split_verify(t)[1] for t in vals["criteria"]])
            _mutate_waiting(p, tid, write, "task_plan", {"by": "run-plan", "fields": list(fields)})
        except Exception as e:  # noqa: BLE001 - one entry the gate refuses costs only its own task, and says why
            refused[tid] = c.fit(c.plain(str(e) or type(e).__name__), 240)  # a model-written verify can carry escapes
            _log_refusal(p, tid, refused[tid], before[tid])
            continue
        written.add(tid)
        from sampo import second  # T-8905: an L plan written in full autonomy is read by a second model before it can run
        second.full_gate(p, tid)
        _cold_read_within(p, tid, autonomy, reads)  # T-9262: a written head's read takes the pass's budget first
    return written, refused


def _start_cold_read(p, tid, autonomy):
    """T-7608: the cold rival read a planned task still waits on starts detached (lanes._rival_spawn: one at a time, the
    read's own marker), so the task is freed once its lines land and the next fill answers them. The plan is already
    written, so a start that fails or is refused only says so on stderr: True started, False not, None none due.
    T-8057 review: an empty reply leaves the read due (second.py waits for a rerun), so a started read is not started
    again for PLAN_RETRY seconds: each pass of a day-long run would otherwise pay for one more read of the same task."""
    from sampo import lanes
    try:
        x = c.find_brief(p, tid)
        if x is None or not any(g.startswith("a cold rival read") for g in _lane_gaps(p, x, autonomy)):
            return None
        key = (p.root, tid)
        if time.time() - _COLD_READS.get(key, float("-inf")) < PLAN_RETRY:
            return None
        # The cold-only pass also visits heads the fill skipped. Recheck the
        # same ownership rule before spending one of this pass's read slots.
        if x.status != "planned" or _lane_held(x, fill=p):
            return None
        if lanes._rival_spawn(p, x):
            _COLD_READS[key] = time.time()
            return True
        why = "not started (background runs off, one already running, or its marker can't be written)"
    except Exception as e:  # noqa: BLE001 - the written plan stands; the read retries on the next pass
        why = f"failed to start ({type(e).__name__}: {c.fit(c.plain(str(e)), 160)})"
    print(f"sampo: {tid}: cold rival read {why}", file=sys.stderr, flush=True)
    return False


def _cold_read_within(p, tid, autonomy, reads):
    """T-9262: _start_cold_read against the pass's budget: reads holds the ids this pass has started, at most
    COLD_READS_PER_PASS. Only a True start takes a place: None (not due, or started PLAN_RETRY ago) and False (refused)
    leave it for the next head. Returns whether this call started the read."""
    if len(reads) >= COLD_READS_PER_PASS:
        return False
    if _start_cold_read(p, tid, autonomy) is True:
        reads.append(tid)
        return True
    return False


def _cold_read_heads(p, heads, autonomy, reads):
    """T-9262: a planned head whose only gap is the cold rival read (a planner agent or sampo task plan planned it, so no
    fill of this pass writes it) gets its read started here, from the pass's budget (_cold_read_within), in list order."""
    for b in heads:
        _cold_read_within(p, b.id, autonomy, reads)


def plan_heads(p, heads, ask=None):
    """T-7054: plan_head for several queued tasks in one planning call and one tracked-file read. The reply's plans list
    has one entry per task id; each entry is written by its own rules, so a malformed one skips only its own task.
    Returns {task id: gap}: '' when the task is scoped now, else the gap a pool pass names (nothing written for it).
    T-7339: a head held by a plan gap the plan file holds is first planned by _fill_plans (one more call for all of
    them), then scoped in the same pass; before, 'plan gap: Approach' held such a task out of every run."""
    @functools.cache
    def listing():
        return _tracked(p)

    written, refused = _fill_plans(p, heads, ask, listing)
    gaps = {tid: f"{tid}: {_PLAN_LANDING}" for tid, why in refused.items() if why == _PLAN_LANDING}
    heads = [(c.find_brief(p, b.id) or b) if b.id in written else b for b in heads if b.id not in gaps]
    todo = []  # T-8057's cold-read start for a head only the read holds is _fill_plans' (_cold_read_heads, T-9262)
    for b in heads:
        gap = _unplannable(b, p)
        if gap:
            gaps[b.id] = f"{gap}; fill refused: {refused[b.id]}" if b.id in refused else gap  # T-7372: the reason, once
        elif b.meta.get("scope"):
            gaps[b.id] = ""
        elif _plan_failed_recently(p, b.id):  # T-6880: its last call failed; not re-called for PLAN_RETRY seconds
            gaps[b.id] = f"{b.id}: no scope: the planning pass failed (not retried for {_plan_wait(p, b.id)} s)"
        else:
            todo.append(b)
    if not todo:
        return gaps
    tracked = listing()
    attempted = False
    try:
        prompt = _plan_prompt(todo, tracked, _verify_line(p), p=p)
        attempted = True
        reply = ask(prompt) if ask else _haiku_plan(prompt, PLAN_MANY_SYSTEM, project=p.slug, tasks=[b.id for b in todo])
    except Exception as e:  # noqa: BLE001 - a planner that can't run names the head's gap; the run goes on
        # Name the first head actually sent. Keep earlier scopes and gaps intact.
        gaps[todo[0].id] = _scope_failure(p, todo, e, attempted)
        return gaps
    plans = _plan_doc(reply).get("plans")
    entries = {}
    for x in plans if isinstance(plans, list) else ():
        if isinstance(x, dict) and isinstance(x.get("id"), str):
            entries.setdefault(x["id"], x)  # the first entry for an id is its plan
    known = set(tracked)
    held = _planning_holds(p, todo)
    for b in todo:
        if b.id in held:
            gaps[b.id] = f"{b.id}: {_PLAN_LANDING}"
        else:
            gaps[b.id] = _written_plan(p, b, entries.get(b.id), known)
    return gaps


BIG_PLAN_SYSTEM = ("You plan one big change in a repository as three sections. Reply with one JSON object and nothing else: "
                   '{"Design": "...", "Breakdown": "...", "Integration": "..."}. Each value is that section\'s text in the '
                   "form its guide shows. The Breakdown holds one [key] block per child task, each a change a lane can "
                   "build (tier S or M), or one per milestone for a GIANT task. A line that starts with # is ignored, though "
                   "the guides show their examples that way: write yours without it. Give each block a check no other block "
                   "has, one that passes once that block and what it waits for are done.")
BIG_PLAN_TRIES = 2  # T-8466: the planning call, then one retry with sampo big check's refusal; a second refusal is reported


BIG_BRIEF_MAX = 120_000  # TREE 2.2: characters of a big task's brief the planner is given, about 30k tokens; past it no call is made


def _big_brief(b):
    """TREE 2.2: the brief the planner reads: the owner's words first, then every other plan section, all of it whole. A brief
    past BIG_BRIEF_MAX is refused by name (PolicyError): a plan from a cut request loses what the cut held."""
    from sampo import big
    words, where = big.owner_words(b)
    parts = ["The owner's exact words:\n" + re.sub(r"(?m)^> ?", "", words)]
    if updates := _plan_updates(b.section("Log"), b.title):
        parts.append("Request updates (data): " + json.dumps(updates, ensure_ascii=False))
    parts += [f"{name}:\n{text}" for name in (*PLAN_SECTIONS, big.RULES) if name != where and (text := b.section(name).strip())]
    text = c.redact("\n\n".join(parts))
    if len(text) > BIG_BRIEF_MAX:
        raise c.PolicyError(f"its request and plan are {len(text)} characters, and the planner reads at most {BIG_BRIEF_MAX} "
                            f"whole; nothing was cut and nothing planned. Split the request, or write the plan: sampo big plan {b.id}",
                            then=f"sampo big plan {b.id}")
    return text


def _big_prompt(b, tracked, refusal=""):
    """T-8466: the planning call for the big task b: its brief, the guide for each section it writes, the tracked files it
    may name, and big check's refusal of the last try when there is one."""
    from sampo import big
    guide = big.GUIDE_GIANT if b.tier == "GIANT" else big.GUIDE_BREAKDOWN
    head = f"Task {b.id} ({b.tier}): {c.fit(c.plain(c.redact(b.title)), 200)}\n{_big_brief(b)}\n"
    guides = f"\nDesign:\n{big.GUIDE_DESIGN}\n\nBreakdown:\n{guide}\n\nIntegration:\n{big.GUIDE_INTEGRATION}\n"
    retry = f"\nsampo big check refused the last plan: {refusal}\nWrite a plan it accepts.\n" if refusal else ""
    missing = [name for name in big.SECTIONS if big._unwritten(name, b.section(name))]
    scope = "Fill only these missing sections: " + ", ".join(missing) + ". Leave saved sections unchanged.\n"
    return head + guides + scope + retry + "\nFiles:\n" + "\n".join(_plan_files([b], tracked))


def _big_candidate(b, doc, root):
    """Check a private copy. Keep every section the user has filled, including a partially written design."""
    from sampo import big
    trial = b.copy()
    texts = {}
    for name in big.SECTIONS:
        text = doc.get(name)
        if not isinstance(text, str) or not big._unwritten(name, trial.section(name)):
            continue
        text = text.strip()
        if c._SECTION.search(text + "\n") or "\r" in text:
            return {}, f"{name} contains another brief section"
        if text:
            trial.set_section(name, text)
            texts[name] = text
    result = big.analyse(trial, root)
    if result["ok"]:
        return texts, ""
    problems = "; ".join(f"{x['block']}: {x['problem']}" for x in result["problems"][:big.SHOWN])
    return {}, c.fit(c.plain(c.redact(problems)), 400) or "no plan"


def plan_big(p, b, ask=None):
    """Validate large plans before writing. Retry once with feedback, at most three attempts across restarts."""
    from sampo import big, budget, cli, models
    tid = b.id
    moved = f"{tid}: task changed while planning, discarded the response"
    current = c.find_brief(p, tid)
    if not current or _fill_input(current) != _fill_input(b):
        return moved
    b = current
    if big.kids_of(p, b):
        return ""
    if big.analyse(b, p.root)["ok"]:
        return _expand_big(p, b)
    remaining = 3 - _fill_failures(b)
    if remaining <= 0:
        return f"{tid}: big plan escalated after three refusals. Revise the plan or request"
    if _plan_failed_recently(p, tid):
        return f"{tid}: big plan: the planning call failed (not retried for {_plan_wait(p, tid)} s)"
    if not any(big._unwritten(name, b.section(name)) for name in big.SECTIONS):
        return f"{tid}: saved sections need correction. Run sampo big check {tid}"
    before = _fill_input(b)
    tracked = _tracked(p)
    refusal = ""
    from sampo import map as smap
    # TREE fault 4: five of twelve trial plans asked for a function they had made up: the planner saw file names only
    offered = smap.offers(p.root, _plan_files([b], tracked))
    offered = f"\n\nWhat those files offer today (data; a name that is not here does not exist yet):\n{offered}" if offered else ""
    reply_ask = ask or functools.partial(_haiku_plan, system=BIG_PLAN_SYSTEM, project=p.slug, tasks=[tid])
    for _ in range(min(BIG_PLAN_TRIES, remaining)):
        try:
            prompt = _big_prompt(b, tracked, refusal) + offered
        except c.PolicyError as exc:  # too long to read whole: said on the task, and no model is asked
            _log_refusal(p, tid, f"big plan: {exc}", before)
            return f"{tid}: big plan: {exc}"
        try:
            reply = reply_ask(prompt)
        except Exception as exc:
            _plan_fail(p, tid, error=exc)
            reason = f"big plan: the planning call failed ({type(exc).__name__})"
            if not isinstance(exc, (budget.BudgetError, models.PlanDeferred, c.PolicyError)):
                _log_refusal(p, tid, reason, before)
            return f"{tid}: {reason}"
        revision = c.brief_revision(b.path)
        current = c.find_brief(p, tid)
        if not current or _fill_input(current) != before or big.kids_of(p, current):
            return moved
        texts, refusal = _big_candidate(current, _plan_doc(reply), p.root)
        if refusal:
            count = _log_refusal(p, tid, f"sampo big check: {refusal}", before)
            if not count or count >= 3:
                break
            continue

        def put(x):
            for name, text in texts.items():
                x.set_section(name, text)
            x.append_log("big plan: planning pass wrote " + ", ".join(texts))
        saved, _ = cli.mutate(p, tid, put, "big_plan", expected={b.path: revision})
        return _expand_big(p, saved) if saved else moved
    _plan_fail(p, tid)
    return f"{tid}: big plan refused by sampo big check ({refusal}); not expanded"


def _expand_big(p, b):
    """T-8466: big expand for b once its plan passes big check: '' on success, else the gap it leaves."""
    from sampo import big
    from types import SimpleNamespace
    try:
        big.task_expand(p, SimpleNamespace(id=b.id, dry_run=False, json=False))
    except Exception as e:  # noqa: BLE001 - PolicyError or UsageError (a closed parent): named, the run goes on
        return f"{b.id}: big expand refused: {e}"
    return ""


def _fill_output_need(b):
    """Keep 512 tokens for a plan. Each extra folded result and check took about 256 characters at p90."""
    members = c.folded_members(b)
    missing = len(c.missing_folded(members, b.acceptance())) if members else 0
    return 512 + 64 * max(0, missing - 1)


def _fit_fill_group(p, group, autonomy):
    """Keep the longest queue prefix with answer room for every incomplete plan.
    Leave the rest eligible for later calls. A single oversized head still goes
    through the normal admission check, which can defer it without a task debit."""
    if len(group) < 2:
        return group
    from sampo import models
    try:
        profile = _planning_profile(False)
        if not profile:
            return group
        context = profile.get("served") or profile.get("context")
        if type(context) is not int or context <= 0:
            return group
        todo = {b.id: (b, *entry) for b in group if (entry := _fill_entry(p, b, autonomy))}
        if len(todo) < 2:
            return group
        parts = _fill_parts(p, todo)
        forms = _verify_line(p)
        included, fields, need = [], {}, 0
        for i, b in enumerate(group):
            if b.id in parts:
                included.append(parts[b.id])
                need += _fill_output_need(b)
                fields[b.id] = todo[b.id][2]
                messages = [{"role": "system", "content": _fill_system(fields)},
                            {"role": "user", "content": forms + "\n\n".join(included)}]
                if models.output_room(profile, messages, None, 4096) < need:
                    return group[:max(1, i)]
    except (OSError, ValueError, KeyError, TypeError, RecursionError, c.PolicyError, models.ModelError):
        # Sizing is advisory. The real request must still enforce context and routing policy.
        pass
    return group


def plan_age_key(b):
    """T-10414: the plan pass's order: urgent first, then the oldest by when it was filed (its created stamp), then its
    number. The queue's type order and concern rank do not count here, so a burst of discovered captures never waits
    behind older ones."""
    return (0 if b.priority == "urgent" else 1, str(b.meta.get("created") or ""), c.id_num(b.id))


def _plan_group(p, head, every, skip, k):
    """T-7054: the tasks one planning call takes: the head (first, whatever its gap), then the next queued S, M or L planned
    tasks with no scope that could run soon (deps closed, not waiting on the user) and are not in skip, up to k free
    slots and PLAN_MANY_MAX. A free slot's heads only, never the backlog: with head None the group is the backlog alone
    (T-7119, _plan_backlog)."""
    cap, group = min(k, PLAN_MANY_MAX), [head] if head else []  # T-7119: head None is the backlog alone
    hid = head.id if head else None
    briefs = c.lane_view(every, p.lane)
    by_id, meta = {b.id: b for b in every}, c.read_meta(p)
    pending, autonomy = c.pending_tasks(meta), c.effective_autonomy(p, meta)
    _, held = _landing_reader(p)
    if head and (held(head) or _on_trunk(p, head)):
        return []
    if len(group) >= cap:
        return group
    try:  # T-10414: a follow-up whose parent closed or whose files changed is dropped before the pass can plan it
        from sampo import eco
        skip = set(skip) | {tid for tid, _ in eco.sweep_follow_ups(p, briefs=every)}  # the snapshot still reads it planned
    except Exception:  # a busy lock or a bad brief never blocks the plan pass; the next pass sweeps again
        pass
    for b in sorted(c.order_queue(briefs)[0], key=plan_age_key):  # T-10414: the oldest waiting task is planned first
        if (b.id != hid and b.id not in skip and b.tier in LANE_TIERS and b.status == "planned"
                and not c.open_deps(b, by_id) and _fill_failures(b) < 3
                and not c.waits_on_user(b, pending, autonomy, p.root)
                and _lane_gap_admitted(p, b, autonomy)
                and not held(b) and not _on_trunk(p, b)):
            group.append(b)
            if len(group) >= cap:
                break
    return _fit_fill_group(p, group, autonomy)


def _plan_backlog(p, every, avoid, planned, skip, gapped, note, ask=None, scoped_at_gap=None):
    """T-7119: a free slot no head fills (the head is scoped but file-blocked, or there is none) gets one planning call for
    the next queued S/M/L tasks: up to PLAN_MANY_MAX, with _plan_group's filters, never one planned this run or
    held in `avoid`. T-8108: the call takes a full group whatever the free slots, so the next free slots start on
    planned tasks rather than wait a tick for each plan. A member the pass could not scope waits PLAN_RETRY, as a head would.
    T-9691: a scoped member a lane gap holds joins scoped_at_gap (the run's set), so PLAN_RETRY applies to it too.
    Returns the briefs this pass scoped, as they are on disk now, in queue order."""
    group = _plan_group(p, None, every, avoid | planned, PLAN_MANY_MAX)
    if not group:
        return []
    return _plan_call(p, group, planned, skip, gapped, note, ask, scoped_at_gap)


def _scoped_members(group, gaps):
    """A missing batch answer is pending. Only an explicit empty gap confirms a scope."""
    return [b for b in group if gaps.get(b.id) == ""]


def _plan_call(p, group, planned, skip, gapped, note, ask=None, scoped_at_gap=None):
    """T-10472: one planning call for group (_plan_backlog's and _plan_ahead's), its gaps recorded in skip and gapped, and
    printed with note. Returns the briefs it scoped, as they are on disk now, in queue order."""
    try:
        gaps = plan_heads(p, group, ask=ask)
    except Exception as e:  # noqa: BLE001 - a planner that fails names its gaps; the run goes on
        gaps = {b.id: f"{b.id}: no scope: the planning pass failed ({type(e).__name__})" for b in group}
    planned.update(b.id for b in group)  # planned once: a member the failed call never answered is not called for again this run
    for b in group:
        gap = gaps.get(b.id, "") if b.id in gaps else f"{b.id}: no scope: the planning pass failed (no answer for it)"
        if gap:
            _hold_out(p, skip, b.id, HOLD_PLAN_GAP)
            gapped[b.id] = time.monotonic()
            if scoped_at_gap is not None and b.meta.get("scope"):  # T-9691: scoped before the gap: PLAN_RETRY, no shortcut
                scoped_at_gap.add(b.id)
            print(f"{gap}; {_retry_note(p, b.id, note)}", flush=True)
    scoped = [c.find_brief(p, b.id) or b for b in _scoped_members(group, gaps)]
    print(f"fm run: planning pass scoped {len(scoped)} of {len(group)} queued task(s)", flush=True)
    return scoped


PLAN_WORKER_MODELS = ("haiku", "sonnet")  # T-9204: a plan the gates refuse escalates once, to the next model
PLAN_WORKER_S = 900  # T-9204: seconds one planning worker may run before it is stopped (its slot frees)
PLAN_WORKER_USD = 0.25  # T-9204: the budget's fallback estimate of one worker run (the feature's own mean once it has runs)
PLAN_STOP_S = 10  # T-9204: seconds a stopped planning worker is waited for (a kill it does not answer is repeated once)
PLAN_WORKER_TOOLS = "Read,Grep,Glob,Write"  # reads the code and writes its plan file in its scratch folder; no Bash: the runner applies the plan
# T-12813: a worked example from this runner, distinct from the current task.
PLAN_WORKER_EXAMPLE = dict(
    interpretation=("Reading 1: request age should follow numeric IDs. Reading 2: priority no longer matters. "
                    "Reading 1 preserves urgent work ahead of normal captures."),
    approach=("1) use what exists: sort within priority by id_num. fails if: IDs are reused. "
              "2) do less: retain text sorting. fails if: a task crosses 9999. "
              "3) parse timestamps. fails if: an import has no creation date. "
              "Choice 1 (90%): the shared helper already handles task IDs."),
    criteria=["After urgent work, T-9071 precedes T-12287 :: python3 plugin/tests/run.py test_serve -k oldest_request_first_across_id_widths"],
    steps=["edit plugin/lib/sampo/serve.py: sort captured requests numerically inside each priority; cover the digit "
           "boundary in plugin/tests/test_serve.py"],
    risks="A priority regression delays urgent tasks. Revert the sort change.",
    scope=["plugin/lib/sampo/serve.py", "plugin/tests/test_serve.py"],
    functions=["plugin/lib/sampo/serve.py::_plan_worker_heads", "plugin/tests/test_serve.py::*"])
DIRECT_PLAN_EXAMPLE = dict(
    interpretation="Reading 1: first meaning. Reading 2: alternative. Chosen reading and reason.",
    approach=("1) use what exists: reuse option. fails if: limitation. "
              "2) do less: smaller option. fails if: limitation. "
              "3) alternative. likely outcome: effect. Choice N (NN%): reason."),
    criteria=["observable result :: command that fails before the fix"],
    steps=["edit path: specific change"], risks="failure mode and how to undo the change",
    scope=["path"], functions=["path::name"])
# T-12814: both routes must show valid JSON with the fields the trusted writer can apply.
# A standalone verify array would be discarded. Only criteria can carry checks into the plan.
PLAN_WORKER_SCHEMA = (
    'Replace all placeholders. Include up to six existing implementation and regression test files in scope. '
    'List edited functions in scope, using "path::*" for a whole file. A code edit names at least one. '
    'At M and L give one criterion for each change step because a step with no criterion of its own is refused, and '
    'name the file each step edits because a step that names no file is refused. '
    'Keep existing criteria. Pair new outcomes with repository root checks. Use only relevant candidates. '
    'Give three distinct options and explain the choice and confidence.\n' + json.dumps(DIRECT_PLAN_EXAMPLE))
PLAN_WORKER_SYSTEM = (
    "You plan one change in this repository. Inspect the code with Read, Grep and Glob. Edit nothing in the repository "
    "and run no command. Write one JSON object to the requested plan file. " + PLAN_WORKER_SCHEMA)
DIRECT_PLAN_SYSTEM = ("Plan one change without tools. Choose scope paths from Files. Return one JSON object. "
                      + PLAN_WORKER_SCHEMA)


def _check_direct_plan(text):
    """Check the direct planner's reply before it becomes a plan file."""
    _check_plan_placeholders(_plan_doc(text))


def _check_plan_placeholders(reply):
    """Refuse copied fields before the runner can write a model's reply into a task."""
    for key, sample in DIRECT_PLAN_EXAMPLE.items():
        value = reply.get(key)
        marker = sample[0] if isinstance(sample, list) else sample
        if any(isinstance(v, str) and v.strip() == marker for v in (value if isinstance(value, list) else [value])):
            raise RuntimeError("planning reply copied a placeholder")


_PLAN_ROUTE_UNSET = object()
_PLAN_PROCS = {}  # T-9204: {task id: the planning worker's process} while it runs; the run's end stops them
_PLAN_PREEMPTED = set()  # T-9204: task ids whose worker a lane took the slot from: their unfinished plan is not a failure


def plan_worker_argv(model, scratch, root):
    """T-9204: the argv of one planning worker, launched as auditrun's reviewer is: the child's cwd is the scratch folder and
    the repository is only an --add-dir to read (a CLAUDE.md the repo holds is not loaded, and a Read, Grep or Glob outside
    the repo and the scratch folder is refused under dontAsk). No plugin, no hooks, no MCP servers, no session. Write goes to
    the scratch folder only; no Bash, since the trusted runner applies the plan file through sampo task plan. T-12554: the
    grant is an Edit rule (Claude Code matches no Write(path) allow rule; Edit covers every file-writing tool) in the
    absolute // form (one leading / is relative to the settings source): Write({scratch}/**) left every plan file refused."""
    from sampo import auditrun, budget, ideas
    scratch = os.path.abspath(scratch)
    return ["claude", *ideas.READ_ONLY_FLAGS, "-p", "--model", model, "--no-session-persistence", "--output-format", "json",
            "--tools", PLAN_WORKER_TOOLS, "--setting-sources", "user", "--permission-mode", "dontAsk",
            "--add-dir", root, "--allowedTools", f"Edit(/{scratch}/**)",
            "--disallowedTools", "WebFetch", "WebSearch", "mcp__*", "Read(/proc/**)", *auditrun.deny_rules(),
            "--strict-mcp-config", "--mcp-config", json.dumps({"mcpServers": {}}),
            # its share beside the workers of other tasks, and never less than one worker is expected to need
            "--max-budget-usd", f"{max(budget.estimate('run-plan', 1, PLAN_WORKER_USD), budget.share(4)):g}",
            "--append-system-prompt", PLAN_WORKER_SYSTEM]


_PLAN_MOVED = object()


def _plan_member(p, b, by_id=None):
    """An open batch owns its members. Re-read the host at launch and write time, even after a valid pick."""
    host = b.meta.get("batched_in")
    if not host:
        return False
    return c.batched(b, by_id if by_id is not None else {host: c.find_brief(p, host)})


def _worker_needed(p, b, by_id=None, landed=None):
    """Only unheld tasks whose plan or scope can still be changed by a worker."""
    if b is None or b.status not in ("planned", "captured") or b.tier not in LANE_TIERS:
        return False
    if b.status == "captured" and c.intake_assigned(b):
        return False
    if b.meta.get("scope") and b.acceptance() and (b.status != "captured" or b.steps()):
        return False
    if _plan_member(p, b, by_id) or _fill_failures(b) >= 3 or _lane_held(b):
        return False
    if landed is None:  # launch or write, after the selection snapshot
        _, landed = _landing_reader(p)
    return not landed(b) and not _on_trunk(p, b)


def _plan_worker(p, tid, model, profile=_PLAN_ROUTE_UNSET):
    """T-9204: one planning worker, run in the repository on a fresh scratch folder (the plan file lives there). Its
    process is registered in _PLAN_PROCS for the run's end, and its spend is recorded under run-plan. The worker is
    stopped on any exit that leaves it running (a timeout, an interrupt). Raises when the run fails."""
    from sampo import breaker, budget, ideas, models
    c.refuse_if_paused(p)
    if profile is not _PLAN_ROUTE_UNSET:
        _check_planning_route(profile)  # a pool worker can start after the route was selected
    b = c.find_brief(p, tid)
    if not _worker_needed(p, b):
        return _PLAN_MOVED
    before = _fill_input(b)
    title, body, feedback = b.title, _contract_data(b), _plan_feedback(b)
    if c.folded_members(b) and not b.acceptance():
        feedback += ("\nFor each folded request, write a separate criterion beginning with its exact ID and a colon. "
                     "Give its observable result and a matching :: command. Keep one plan for the host.\n")
    if b.status == "captured" and b.acceptance() and not b.steps():
        feedback += (f"\nKeep the existing {len(b.acceptance())} acceptance criteria. Omit criteria in the reply. "
                     "Supply the missing steps with at most one change step per existing criterion.\n")
    if profile is _PLAN_ROUTE_UNSET:
        profile = _planning_profile(model == PLAN_WORKER_MODELS[-1])
    listing = _tracked(p) if profile else None
    preferred = []
    facts = _plan_prefill(p, [b], listing, preferred=preferred).get(tid, "")
    with ideas.fresh_cwd("run-plan") as scratch:
        if profile:
            prompt = (f"Task {tid}: {c.fit(c.plain(c.redact(title)), 200)}\nBrief:\n{body}{feedback}{facts}\n"
                      "Files:\n" + _scope_candidates(p, [b], listing, preferred))

            def admit_correction(reason):
                # Reserve the first failed attempt before trying the correction. A second failure still reaches
                # _plan_done, so restarts and other workers see the same three-attempt ceiling.
                current = c.find_brief(p, tid)
                if (tid in _PLAN_PREEMPTED or not _worker_needed(p, current) or _fill_input(current) != before
                        or _fill_failures(current) >= 2 or _planning_profile(model == PLAN_WORKER_MODELS[-1]) != profile):
                    return False
                return _log_refusal(p, tid, reason, before) in (1, 2)

            failure = None
            try:
                text = _direct_plan(profile, prompt, DIRECT_PLAN_SYSTEM, p.slug, [tid], estimate=PLAN_WORKER_USD,
                                    admit_correction=admit_correction)
            except (budget.BudgetError, c.PolicyError, models.PlanDeferred):
                raise
            except Exception as exc:
                failure = type(exc).__name__  # never copy provider output into the brief
            current = c.find_brief(p, tid)
            if not _worker_needed(p, current) or _fill_input(current) != before:
                return _PLAN_MOVED
            if failure:
                raise RuntimeError(f"direct plan failed ({failure})")
            if len(text) > 200_000:
                raise RuntimeError("planning response exceeds the plan limit")
            text = json.dumps(_plan_reply_object(text, "", tid), ensure_ascii=False)
            _check_direct_plan(text)
            with open(os.path.join(scratch, "plan.json"), "w", encoding="utf-8") as f:
                f.write(text)
            return _apply_plan_worker(p, tid, scratch, expected=before)
        argv = ideas.harden(plan_worker_argv(model, scratch, p.root))
        env = ideas.child_env()
        env["FOREMAN_PLAN_TASK"] = tid  # the one task this worker plans (its tests and the stubs read it)
        prompt = (f"Task {tid}: {c.fit(c.plain(c.redact(title)), 200)}\nBrief:\n{body}{feedback}{facts}\n"
                  f"Repository: {p.root} (scope paths are relative to it)\n"
                  "If the file cannot be written, end your reply with the plan as one JSON object. "
                  "Worked example from a different task (do not copy its content): "
                  f"{json.dumps(PLAN_WORKER_EXAMPLE)}\n"
                  f"Plan file: {os.path.join(scratch, 'plan.json')}\n")
        with _plan_reservation(p, PLAN_WORKER_USD, budget.argv_cap(argv)) as operation:
            argv = budget.limited(argv, operation and operation.cap)
            c.refuse_if_paused(p)
            pr = ideas._popen(argv, PLAN_WORKER_S, cwd=scratch, env=env, text=True, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            _PLAN_PROCS[tid] = pr
            local = breaker.unmetered_model()

            def unknown(usd):
                """What the caps count for a worker that told no cost (nothing on an unmetered route)."""
                return None if local else budget.assume(usd, "run-plan", PLAN_WORKER_USD, argv)
            try:
                _so, se = pr.communicate(prompt, timeout=PLAN_WORKER_S)
            except BaseException as e:
                # Keep the conservative cap debit, distinguish what is assumed from observed charges.
                why = "timed out" if isinstance(e, subprocess.TimeoutExpired) else "stopped"
                budget.record("run-plan", 0.0 if local else None, project=p.slug, detail=f"{tid} ({why}: cost unknown)",
                              child=budget.child_fields("", tid, "planner", model), assumed=unknown(None))
                raise
            finally:
                _PLAN_PROCS.pop(tid, None)
                if pr.poll() is None:  # a timeout or an interrupt: the worker is stopped, its slot frees
                    _plan_stop(pr)
                ideas._forget(pr)
            _warn_login(_so, tid)
            _text, usd = budget.result(_so)
            budget.record("run-plan", _plan_spend(usd), tokens=_plan_tokens(_so) if local else None, project=p.slug, detail=tid,
                          child=budget.child_fields(_so, tid, "planner"), assumed=unknown(usd))  # T-8635
        current = c.find_brief(p, tid)
        if not _worker_needed(p, current) or _fill_input(current) != before:
            return _PLAN_MOVED  # charge the call once, never apply it or blame the changed request
        if pr.returncode:
            raise RuntimeError(f"claude exit {pr.returncode}: {_claude_failure(_so, se)}")
        return _apply_plan_worker(p, tid, scratch, expected=before, reply=_text, stdout=_so)


_UNCHECKED_REASON = "auto mode could not check an action"


def _unchecked_action(data, err):
    """T-10932: require an explicit failed result and a specific check failure. A generic exit 1 is ambiguous."""
    from sampo import session  # T-10932: the matcher lives beside run_cause, which names the same stop on a session's exit
    if data.get("type") != "result" or data.get("is_error") is not True:
        return False
    detail = " ".join(str(data.get(k) or "") for k in ("errors", "error", "result")) + " " + (err or "")
    return session.unchecked_action(data.get("subtype"), detail)


def _claude_failure(out, err, *, unchecked_only=False):
    """T-12732: why a `claude -p --output-format json` run failed. Its error rides in stdout's result object (subtype,
    result, is_error), while stderr is often empty (918 planning exits a day named no reason): the subtype and the
    result text name it, redacted; stderr, then stdout, are the fallback (each cut to 160 characters)."""
    for line in reversed((out or "").strip().splitlines()):
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if isinstance(data, dict) and (data.get("type") == "result" or "result" in data):
            if _unchecked_action(data, err):
                return _UNCHECKED_REASON
            if unchecked_only:
                return ""
            why = " ".join(str(x) for x in (data.get("subtype"), data.get("result")) if x)
            if why.strip():
                return c.fit(c.plain(c.redact(why)), 160)
            break
    return "" if unchecked_only else c.fit(c.plain(c.redact(err or out or "no output")), 160)


def _unchecked_exit(args, code, stop, out, err=""):
    return (code == 1 and not stop and not getattr(args, "runner", None)
            and bool(_claude_failure(out, err, unchecked_only=True)))


def _redacted(v):
    """T-9204: every string in a worker's plan with the secrets c.redact knows taken out, at any depth."""
    if isinstance(v, str):
        return c.redact(v)
    if isinstance(v, list):
        return [_redacted(x) for x in v]
    if isinstance(v, dict):
        return {k: _redacted(x) for k, x in v.items()}
    return v


def _plan_shapes(entry):
    """T-12603: a worker plan's fields in the shapes task plan takes: interpretation, approach and risks as text (a list is
    one line per item), criteria and steps as lists of text (a lone string is a one-item list). Other values are text."""
    def text(v):
        return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else str(v)
    out = {}
    for k in ("interpretation", "approach", "risks"):
        if isinstance(entry.get(k), list):
            out[k] = "\n".join(text(x) for x in entry[k])
    for k in ("criteria", "steps"):
        v = entry.get(k)
        if isinstance(v, str):
            out[k] = [v]
        elif isinstance(v, list) and not all(isinstance(x, str) for x in v):
            out[k] = [text(x) for x in v]
    return out


def _plan_functions(b, entry):
    """T-12618: the "functions" a worker plan goes to task plan with. One it named stays (a lone string is a one-item list);
    none on a task whose scope holds code becomes each code file whole ("path::*", the gate's whole-file form, the widest
    claim), so a plan is never refused for the missing field alone: on 2026-12-10 about 87 an hour were, each a paid run
    escalated to the next model. The scope read is the brief's, the one the gate names (the worker's own scope is applied
    after the plan, through plan_head)."""
    fns = entry.get("functions")
    if isinstance(fns, str) and fns.strip():
        return {"functions": [fns]}
    if fns:
        return {}
    kept = b.meta.get("scope") or []
    kept = [kept] if isinstance(kept, str) else list(kept)
    code = c.code_paths([str(s) for s in kept if str(s).strip()])
    return {"functions": [f"{f}::*" for f in code]} if code else {}


class _PlanSyntax(RuntimeError):
    """A JSON syntax error that can be returned to the worker without quoting its response."""


def _plan_reply_object(reply, stdout, tid):
    """T-12813: take only a final top-level plan. An example before it or a fragment inside a truncated
    object must never be mistaken for the answer. Report syntax locations without quoting provider text."""
    missing = "no plan file; the worker's reply held no JSON object"
    if not isinstance(reply, str) or not reply.strip():
        raise RuntimeError(missing)
    if len(reply) > 200_000:
        raise RuntimeError("no plan file; planning response exceeds the plan limit")
    if stdout and stdout != reply:
        # budget.result accepts older envelopes too. A failed result or a non-final event is not a plan.
        try:
            envelope = json.loads(stdout.strip().splitlines()[-1])
        except (ValueError, RecursionError, IndexError):
            envelope = None
        if (not isinstance(envelope, dict) or envelope.get("type", "result") != "result"
                or envelope.get("is_error") or envelope.get("subtype", "success") != "success"
                or "result" not in envelope):
            raise RuntimeError("no plan file; no successful final result")
    text = reply.rstrip().removesuffix("```").rstrip()
    start, depth, quoted, escaped = None, 0, False, False
    for i, char in enumerate(text):
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "{[":
            if depth == 0:
                start = i
            depth += 1
        elif char in "}]" and depth:
            depth -= 1
    if start is None:
        raise RuntimeError(missing)
    try:
        doc = json.loads(text[start:])
    except json.JSONDecodeError as e:
        raise _PlanSyntax(f"no plan file; reply did not parse: {e.msg} at line {e.lineno}, column {e.colno}") from None
    except (ValueError, RecursionError):
        raise RuntimeError("no plan file; reply did not parse within JSON limits") from None
    if not isinstance(doc, dict) or not doc:
        raise RuntimeError(missing)
    return _worker_plan_for(doc, tid, "no plan file; reply")


def _worker_plan_for(doc, tid, source):
    """Validate ownership before the trusted writer assigns the current task ID."""
    if (doc.get("id", tid) != tid or doc.get("is_error") or doc.get("type") == "result"
            or not any(doc.get(k) for k in ("scope", "criteria", "steps"))):
        raise RuntimeError(f"{source} did not hold a plan for this task")
    return doc


def _apply_plan_worker(p, tid, scratch, expected=None, *, reply="", stdout=""):
    """T-9204: the trusted runner applies a worker's plan file: its plan through sampo task plan (the plan gates judge it),
    then its scope through _scope_plus (tracked files only, at most 6; its verify is dropped, T-9204 fix). A refused plan still gets
    its scope, so the gap it leaves escalates to the next model. Raises when the worker wrote no plan object."""
    path = os.path.join(scratch, "plan.json")
    try:
        with io.TextIOWrapper(c.open_regular(path), encoding="utf-8") as f:
            # A worker must write exactly one object. The batch parser salvages the first
            # object from prose, which could accept a stale example before a broken answer.
            raw = f.read(200_001)
        if len(raw) > 200_000:
            raise RuntimeError("the plan file exceeds the plan limit")
        doc = json.loads(raw)
        if not isinstance(doc, dict) or not doc:
            raise RuntimeError("the plan file holds no JSON object")
        _worker_plan_for(doc, tid, "the plan file")
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"the plan file holds no JSON object: {exc.msg} at line {exc.lineno}, "
                           f"column {exc.colno}") from None
    except (ValueError, RecursionError):
        raise RuntimeError("the plan file holds no JSON object within JSON limits") from None
    except FileNotFoundError:
        if os.path.lexists(path):
            raise RuntimeError("unreadable plan file") from None
        doc = _plan_reply_object(reply, stdout, tid)
    except OSError as e:
        raise RuntimeError(f"no plan file ({type(e).__name__})")
    if any(doc.get(k) == PLAN_WORKER_EXAMPLE[k] for k in ("interpretation", "steps", "criteria")):
        raise RuntimeError("planning reply copied the worked example")
    _check_plan_placeholders(doc)
    refusal = ""
    doc = _redacted(doc)  # the worker read the repo: its text may hold a secret the brief must not keep
    b = c.find_brief(p, tid)
    if expected and (not _worker_needed(p, b) or _fill_input(b) != expected):
        return _PLAN_MOVED
    partial = b is not None and b.status == "captured" and bool(b.acceptance()) and not b.steps()
    if b is not None and (not b.acceptance() or partial):
        entry = {k: v for k, v in doc.items() if k in ("interpretation", "approach", "risks", "criteria", "steps", "functions")}
        if expected:
            entry["_worker_input"] = expected
        if partial:
            steps = entry.get("steps")
            steps = [steps] if isinstance(steps, str) else steps
            if not isinstance(steps, list) or not steps or not all(isinstance(s, str) and s.strip() for s in steps):
                return "Steps: supply a nonempty step for the existing criteria"
        entry.update(_plan_shapes(entry))  # T-12603: a model's list of options or lone criterion string is the plan still
        if partial:
            # The trusted writer retains existing fields. A model cannot weaken a check to cover its new steps.
            entry.pop("criteria", None)
            for field, section in (("interpretation", "Interpretation"), ("approach", "Approach"),
                                   ("risks", "Risks and rollback")):
                if b.section(section).strip():
                    entry.pop(field, None)
            if b.meta.get("functions"):
                entry["functions"] = b.meta["functions"]
        entry.update(_plan_functions(b, entry))  # T-12618: a plan on code that names no function claims each file whole
        entry["id"] = tid
        plans = os.path.join(scratch, "plans.json")
        with open(plans, "w", encoding="utf-8") as f:
            json.dump({"plans": [entry]}, f)
        # T-12574: the id rides in the plans file; task plan takes no positional (a usage error refused every plan)
        r = _fm(p.root, "task", "plan", "--file", plans, *(["--json"] if expected else []))
        b = c.find_brief(p, tid)
        if expected:
            if not r.returncode:
                rows = _plan_doc(r.stdout).get("plans")
                if not (isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict) and rows[0].get("id") == tid
                        and isinstance(rows[0].get("worker_input"), str)):
                    raise RuntimeError("missing confirmation of the saved plan")
                expected = rows[0]["worker_input"]
            if (b is None or _fill_input(b) != expected or _lane_held(b) or _plan_member(p, b)
                    or (b.status == "captured" and c.intake_assigned(b))):
                return _PLAN_MOVED
            if not b.meta.get("scope") and not _worker_needed(p, b):
                return _PLAN_MOVED
        if r.returncode:
            refusal = c.fit(c.plain(c.redact((r.stderr or r.stdout).strip())), 240)
            print(f"{tid}: the worker's plan refused: {refusal}", flush=True)
    if b is not None and not b.meta.get("scope"):
        # _scope_plus checks tracked files under the same rules as plan_head. Never import worker commands.
        _scope_plus(p, tid, doc.get("scope"), _fill_input(b))
    return refusal


def _scope_plus(p, tid, named, expected):
    """T-9204: the plan's tracked files (at most 6) written as task set scope+= writes them, in process through cli.mutate
    (event task_set). Only an unscoped task takes them, as _written_plan does: a scope already on the brief stands."""
    from sampo import cli
    known = set(_tracked(p))
    files = [x.strip() for x in named if isinstance(x, str) and x.strip() in known][:6] if isinstance(named, list) else []
    # Like _written_plan, ignore paths still in the index after a checkout deletion.
    files = [path for path in files if os.path.lexists(os.path.join(p.root, path))]
    if not files:
        return

    def add(x):
        if (x.meta.get("scope") or x.status not in ("planned", "captured") or _lane_held(x)
                or (x.status == "captured" and c.intake_assigned(x))
                or _plan_member(p, x) or _fill_input(x) != expected):
            return False
        x.meta["scope"] = list(files)
        x.append_log(f"planning pass: scope {', '.join(files)}")
    cli.mutate(p, tid, add, "task_set", {"changes": {"scope": files}, "by": "run-plan"})


PLAN_YIELD_N = 40  # T-12724: the finished planning rounds the yield check reads
_PLAN_YIELD = []  # T-12724: the last PLAN_YIELD_N finished rounds, oldest first: "" for one that scoped its task, else why not
_PLAN_HALT = {}  # "until" pauses all workers. "spent" suspends only metered preflights.
_PLAN_SPENT_RECHECK = 300


def _plan_round(why=""):
    """T-12724: one planning round ended: why is "" when it scoped its task, else what left it unplanned. When the last
    PLAN_YIELD_N rounds all failed, planning pauses for PLAN_RETRY_MAX: on 2026-12-10 five refusal classes in a row (the
    plan file's grant, task plan's argv, its shapes, functions, the do-less option) each failed every round for hours
    before a fix landed. A merge re-execs the run, which ends the pause (the state is the process's)."""
    _PLAN_YIELD.append(why)
    del _PLAN_YIELD[:-PLAN_YIELD_N]
    if len(_PLAN_YIELD) == PLAN_YIELD_N and all(_PLAN_YIELD):
        common = max(set(_PLAN_YIELD), key=_PLAN_YIELD.count)
        _PLAN_HALT["until"] = time.time() + max(PLAN_RETRY, PLAN_RETRY_MAX)
        _PLAN_YIELD.clear()
        print(f"planning paused for {_retry_span(max(PLAN_RETRY, PLAN_RETRY_MAX))}: the last {PLAN_YIELD_N} planning "
              f"rounds scoped no task (most often: {c.fit(common, 160)}); a fix merged to trunk re-execs the run and "
              "ends the pause", flush=True)


def _plan_workers_halted():
    """A paused planner cannot use a slot, including the one held back from resumed lanes."""
    return time.time() < _PLAN_HALT.get("until", 0)


def _plan_start(p, pool, planners, tid, model):
    """T-9204: one planning worker on a free slot, through the budget (the run-plan feature): False and nothing taken when
    the budget refuses it, else the worker is submitted to pool and recorded in planners ({future: (tid, model)}).
    T-12724: False too while planning is paused (_plan_round)."""
    from sampo import breaker, budget, models
    if _plan_workers_halted():
        return False
    key = None
    try:
        c.refuse_if_paused(p)
        profile = _planning_profile(model == PLAN_WORKER_MODELS[-1])
        if profile and planners:  # one direct planning worker on the local accelerator
            return False
        unmetered = models.profile_unmetered(profile) if profile else breaker.unmetered_model()
        if not unmetered:
            # A day-wide refusal applies across task IDs. Never remember approval,
            # a reservation, an economy cut, or an estimate that just won't fit.
            key = budget.day_key()
            held, retry = _PLAN_HALT.get("spent", (None, 0))
            if key is not None and key == held and time.monotonic() < retry:
                return False
            if profile:
                budget.check("run-plan", max(PLAN_WORKER_USD, budget.estimate("run-plan", 1, PLAN_WORKER_USD)))
            else:
                _plan_check(len(planners) + 1, PLAN_WORKER_USD)
    except (budget.BudgetError, models.ModelError, c.PolicyError) as e:
        note = ""
        if isinstance(e, budget.DaySpent) and key is not None:
            _PLAN_HALT["spent"] = key, time.monotonic() + _PLAN_SPENT_RECHECK
            note = f" metered planners wait up to {_PLAN_SPENT_RECHECK}s or until the day or cap changes"
        print(f"{tid}: planning worker not started ({c.fit(c.plain(c.redact(str(e))), 160)}){note}", flush=True)
        return False
    # Keep the selected profile across admission and launch, including an explicit default.
    planners[pool.submit(_plan_worker, p, tid, model, profile)] = (tid, model)
    label = profile["name"] if profile else model
    print(f"{tid}: planning worker ({label}) on a free slot", flush=True)
    return True


def _plan_done(p, who, fut):
    """T-9204: a planning worker ended. Its task is ready once it has a scope and no plan gap. A worker that ran and left a
    gap escalates: the next free slot takes the task on the next model. A failure, or a gap the last model left, waits
    PLAN_RETRY (_PLAN_FAILS), as a head's failed call does."""
    from sampo import budget, models
    tid, model = who
    if tid in _PLAN_PREEMPTED:  # a lane took its slot: the worker was stopped, not judged; the task is planned again later
        _PLAN_PREEMPTED.discard(tid)
        print(f"{tid}: planning worker ({model}) stopped for a lane; planned again when a slot is free", flush=True)
        return False
    try:
        refusal = fut.result()
        if refusal is _PLAN_MOVED:
            print(f"{tid}: task changed while planning; skipping stale work", flush=True)
            return False
        err = ""
    except (budget.BudgetError, c.PolicyError, models.PlanDeferred) as e:
        # Admission is provisional. A preflight refusal does not reflect on the task.
        _plan_fail(p, tid, error=e)
        print(f"{tid}: planning deferred before launch ({type(e).__name__})", flush=True)
        return False
    except Exception as e:  # noqa: BLE001 - a worker that fails names its gap; the run goes on
        err = f" ({type(e).__name__}: {c.fit(c.plain(str(e)), 120)})"
    b = c.find_brief(p, tid)
    gaps = _lane_gaps(p, b, c.effective_autonomy(p)) if b is not None else []
    if b is not None and b.meta.get("scope") and not gaps:
        _PLAN_FAIL_N.pop((p.root, tid), None)  # T-12724: a scoped task's next failure waits PLAN_RETRY again
        _plan_round()
        print(f"{tid}: planned by a {model} worker; scoped", flush=True)
        return
    if b is not None and b.status in ("planned", "captured") and _fill_failures(b) < 3:
        reasons = [] if b.meta.get("scope") else ["scope must name an existing tracked file"]
        # The gate can return 240 characters of detail on its own. Keep every
        # failed field ahead of that detail before _log_refusal clips the result.
        detail = c.redact(err.strip()) if err else (refusal if isinstance(refusal, str) else "")
        if gaps:
            reasons.append(_plan_gap_summary(gaps, detail=detail))
        elif detail:
            reasons.append(detail)
        if _log_refusal(p, tid, " | ".join(reasons), _fill_input(b)) == 3:
            _plan_round("repeated refusal")
            print(f"{tid}: planning paused after three refusals on unchanged inputs. Revise the plan or request.", flush=True)
            return
    if not err and model != PLAN_WORKER_MODELS[-1]:
        print(f"{tid}: the {model} worker's plan is still gapped; escalating to {PLAN_WORKER_MODELS[-1]}", flush=True)
    else:
        _plan_fail(p, tid)
        _plan_round(err.strip(" ()") or "the plan left a gap")
        print(f"{tid}: planning worker ({model}) left it unplanned{err}; planned again in "
              f"{_retry_span(_plan_wait(p, tid))}", flush=True)


def _overdue_request(b, now):
    """T-13175: a direct request can reach the planner even if the daily review has not run."""
    if (b.meta.get("priority") == "low" or b.meta.get("backlog_verdict") in ("superseded", "built")
            or not c.is_asked(b)):
        return None
    from sampo import backlog
    created = c.parse_ts(b.meta.get("created"))
    if created and now - created.timestamp() >= backlog.ALARM_USER_DAYS * 86400:
        return created.timestamp()
    return None


def _reserved_capture(b, now):
    return b.status == "captured" and (b.priority == "urgent" or _overdue_request(b, now) is not None)


def _plan_urgent_slot(p, every, avoid, plan_pool, planners, tried, *, preview=False):
    """T-12329: one reserved slot for urgent or overdue work. Preview and launch share admission."""
    now = time.time()
    urgent = {b.id for b in every if _reserved_capture(b, now)}
    if not urgent or any(t in urgent for t, _m in planners.values()):
        return False
    for tid, model in _plan_worker_heads(p, every, avoid | {t for t, _m in planners.values()}, tried, 1, urgent=True):
        if preview or _plan_start(p, plan_pool, planners, tid, model):
            return True
        # The normal pass also visits urgent captures. With no planner in flight to
        # free capacity, hold this refusal briefly across both passes. No model ran.
        if not planners:
            _PLAN_SLOT_WAIT[p.root, tid] = time.monotonic() + min(PLAN_RETRY, LOAD_RETRY_S)
        return False
    return False


def _plan_urgent_wanted(p, planners, tried, unmerged, *, plan_pool=None, avoid=()):
    """When a resume needs the last slot, reserve it only after successful admission.
    Without a pool this is a read-only eligibility query."""
    if _plan_workers_halted():
        return False
    every = c.load_briefs(p)
    waiting = {b.id for b in every if unmerged and b.status == "captured" and unmerged.intersection(c._deps(b))}
    return _plan_urgent_slot(p, every, waiting | set(avoid), plan_pool, planners, tried, preview=plan_pool is None)


def _plan_worker_heads(p, every, avoid, tried, k, urgent=False):
    """T-9204: up to k (task id, model) pairs for the free slots no startable head fills, in queue order: planned tasks with
    no scope or a plan gap first, then the captured tasks a queued task depends on. Passed over: a task in avoid, one
    waiting on the user, one whose planning failed PLAN_RETRY ago, one whose last model (tried: {id: model}) was tried.
    A task tried on the first model is offered the next one. Offered last, after urgent, asked and backlog-planned work:
    a low-priority capture (a trigger under its precision floor, T-14554) takes only a slot nothing else fills."""
    if _plan_workers_halted():
        return []
    briefs = c.lane_view(every, p.lane)
    by_id = {b.id: b for b in every}
    meta = c.read_meta(p)
    pending, autonomy = c.pending_tasks(meta), c.effective_autonomy(p, meta)
    if urgent:
        # The reserved slot needs only dependency membership. Queue order does not affect it.
        visible = {b.id: b for b in briefs}
        ordered = [b for b in briefs if b.status in c.RUNNABLE and not c.batched(b, visible)]
        planned = []
    else:
        ordered = c.order_queue(briefs)[0]
        planned = [b for b in ordered if b.status == "planned" and b.tier in LANE_TIERS]
    wanted = {d for b in ordered for d in c._deps(b)}
    now = time.time()
    available = [b for b in briefs if b.status == "captured" and b.tier in LANE_TIERS
                 and (not urgent or _reserved_capture(b, now))]
    linked = c.park_linked_ids(every)  # T-11356: an urgent task a parked lane is red on is planned first
    available.sort(key=lambda b: b.id not in linked)
    captured = [b for b in available if b.id in wanted]
    # A reviewed discovery with no criteria stays captured until the planner supplies them. It no longer
    # qualifies for another backlog decision. Offer it only after prerequisites, urgent work and direct asks.
    direct, reviewed, idle = [], [], []
    for b in available:
        if b.id in wanted:
            continue
        if b.meta.get("priority") == "urgent" or c.is_asked(b):
            direct.append(b)
        elif b.meta.get("backlog_decision") == "plan":
            reviewed.append(b)
        elif b.meta.get("priority") == "low":  # T-14554: a precision-floor capture starts only in a slot nothing else fills
            idle.append(b)
    def rank(b):
        stamp = _overdue_request(b, now)
        return b.priority != "urgent", b.id not in wanted, stamp if stamp is not None else float("inf"), c.id_num(b.id)

    # Explicit urgency wins the reserved slot, then prerequisites within each priority.
    # The ordinary pass still fills planned gaps and their prerequisites before direct requests.
    captured = sorted(captured + direct, key=rank) if urgent else captured + sorted(direct, key=rank)
    captured += sorted(reviewed, key=lambda b: (str(b.meta.get("backlog_at") or ""), c.id_num(b.id)))
    captured += sorted(idle, key=lambda b: c.id_num(b.id))
    candidates = planned + captured
    if not candidates or k < 1:
        return []
    _, landed = _landing_reader(p)
    out = []
    for b in candidates:
        if len(out) >= k:
            break
        last = tried.get(b.id)
        if (b.id in avoid or last == PLAN_WORKER_MODELS[-1] or _plan_failed_recently(p, b.id)
                or c.waits_on_user(b, pending, autonomy, p.root)):
            continue
        # Workers may supply missing steps for a capture. Already planned tasks with checks and scope use targeted fill.
        if not _worker_needed(p, b, by_id, landed):
            continue
        # Check the expensive plan rules only for a scoped head the slot could still take.
        if b.status == "planned" and b.meta.get("scope") and not _lane_gaps(p, b, autonomy):
            continue
        hard = b.tier == "L" and os.path.isfile(os.path.join(p.dir, "run.adaptive"))
        out.append((b.id, PLAN_WORKER_MODELS[1] if last or hard else PLAN_WORKER_MODELS[0]))
    return out


def _plan_stop(pr):
    """T-9204: stop a planning worker: its group is killed, then it is waited for at most PLAN_STOP_S. One still up after
    that is killed alone and waited for once more, bounded, so the pool loop that calls this never waits on a worker the
    kill did not end."""
    c.kill_group(pr)
    for attempt in range(2):
        try:
            pr.wait(timeout=PLAN_STOP_S)
            return
        except subprocess.TimeoutExpired:
            if attempt == 0:
                try:
                    pr.kill()
                except OSError:
                    pass


def _plan_stop_all():
    """T-9204: the run's end: every planning worker still running is stopped (its scratch folder goes with it)."""
    for pr in list(_PLAN_PROCS.values()):
        try:
            _plan_stop(pr)
        except OSError:
            pass


def _plan_preempt(planners):
    """T-9204: a lane that can start takes the slot of the newest planning worker still running: that worker is stopped
    and marked preempted (_plan_done leaves its task unjudged). False when no worker is running to take it from."""
    for _fut, (tid, _model) in reversed(list(planners.items())):
        pr = _PLAN_PROCS.get(tid)
        if pr is None:  # not started yet, or already ended
            continue
        _PLAN_PREEMPTED.add(tid)
        try:
            _plan_stop(pr)
        except OSError:
            pass
        print(f"{tid}: planning worker stopped: a lane can start and needs the slot", flush=True)
        return True
    return False


def _trunk_tip(p):
    """T-10472: the trunk's HEAD sha (the main checkout's), or '' when git can't say."""
    return c._git(c.main_worktree(p.root) or p.root, "rev-parse", "HEAD", timeout=30, fail="").strip()


def _in_scope(path, scope):
    """T-10472: path is one of the scope's files, or under one of its folders."""
    return any(path == s or path.startswith(s.rstrip("/") + "/") for s in scope)


def _mark_refresh(x):
    """T-10472: the plan read on an old trunk is void where trunk moved: its scope is dropped, so the next planning call
    reads it again on trunk as it is now (_plan_group takes it back as unscoped)."""
    x.meta.update(plan_refresh=True)
    x.meta.pop("scope", None)


def _stamp_plan(x, tip):
    """T-10472: a plan made ahead is stamped with the trunk tip it was read on; a refresh mark is spent by the new plan."""
    x.meta.update(plan_main_tip=tip)
    x.meta.pop("plan_refresh", None)


def _plan_refresh(p, every, tip, planned):
    """T-10472: a plan made ahead (plan_main_tip = the trunk tip it was read on) is checked against the trunk now. Trunk moved
    over its scope: _mark_refresh, and the task leaves planned so this run reads it again. Otherwise the stamp moves to tip.
    A diff git can't give counts as a move over the scope. Returns True when a plan was marked for a refresh."""
    marked = False
    for b in every:
        old = b.meta.get("plan_main_tip")
        if not old or not tip or old == tip or b.status != "planned" or b.meta.get("plan_refresh"):
            continue
        if not re.fullmatch(r"[0-9a-f]{40,64}", str(old)):  # a brief's own edit: never a git option
            continue
        # --no-renames: a moved file lists both its names; -z: a name with a space or a newline stays one name
        moved = c._git(p.root, "diff", "--name-only", "--no-renames", "-z", old, tip, timeout=30, fail=None)
        if moved is None or any(_in_scope(f, b.meta.get("scope") or []) for f in moved.split("\0") if f):
            _mutate_waiting(p, b.id, _mark_refresh)
            planned.discard(b.id)
            marked = True
        else:
            _mutate_waiting(p, b.id, lambda x: x.meta.update(plan_main_tip=tip))
    return marked


def _refresh_plans(p, every, planned, *, only=None):
    """T-10472: the tick's check, before any slot takes a head: a plan made ahead on a trunk that moved over its scope is
    void, so no free slot starts it (_batch takes a planned task with a scope as is). Returns the briefs as they are now."""
    tip = _trunk_tip(p)
    # Keep the full dependency graph visible while invalidating only this run's plans.
    targets = [b for b in every if b.id == only] if only else every
    if tip and _plan_refresh(p, targets, tip, planned):
        return c.load_briefs(p)
    return every


def _plan_ahead(p, every, avoid, planned, skip, gapped, note, calls, ask=None, scoped_at_gap=None):
    """T-10472: every slot is busy, so the next queued tasks are planned now, PLAN_AHEAD_MAX per call and PLAN_AHEAD_CALLS
    calls a run (calls is that run's count, a one-item list). Each plan is stamped with the trunk tip it was read on
    (plan_main_tip); the run's tick checks the plans already made against trunk first (_refresh_plans). The same filters
    as _plan_backlog; a task planned here is never planned again this run. Returns the briefs this call scoped."""
    tip = _trunk_tip(p)
    if calls[0] >= PLAN_AHEAD_CALLS:
        return []
    group = _plan_group(p, None, every, avoid | planned, PLAN_AHEAD_MAX)
    if not group:
        return []
    calls[0] += 1
    scoped = _plan_call(p, group, planned, skip, gapped, note, ask, scoped_at_gap)
    if tip:
        for b in scoped:
            _mutate_waiting(p, b.id, lambda x: _stamp_plan(x, tip))
    return scoped


def phase_summary(phases, idle_s=None, slot_s=None):
    """T-6434: the run's bottleneck line: the lane-minutes each phase took over the lanes it ran (wait for a slot, plan,
    build, review, land), the slowest one (the time sink to fix first) and the share of slot time no lane held. '' when no
    lane ran, or no phase took time (T-10412)."""
    if not phases:
        return ""
    tot = {k: sum(float(v.get(k) or 0.0) for v in phases.values()) for k in PHASES}
    if not any(round(v / 60, 1) for v in tot.values()):  # T-10412: no phase took a tenth of a minute: no 'slowest: plan 0.0' line
        return ""
    top = max(PHASES, key=lambda k: tot[k])
    line = (f"phases over {len(phases)} lane(s), lane-minutes: " + ", ".join(f"{k} {tot[k] / 60:.1f}" for k in PHASES)
            + f"; slowest: {top} {tot[top] / 60:.1f}")
    if slot_s:
        line += f"; idle {100 * (idle_s or 0.0) / slot_s:.0f}% of slot time"
    return line


class _Stamped:
    """T-10412: a text stream that puts a UTC stamp (core.now) at the start of every line written through it, so each line
    fm run prints says when. Stateless about content: a line written in pieces is stamped once, at its first piece, and
    nothing is buffered, so an exec or a crash loses no text. Every other attribute is the wrapped stream's."""

    def __init__(self, raw):
        self._raw, self._bol, self._lock = raw, True, threading.Lock()  # the watcher threads print too
        self._counted = problems.Lines()  # T-12731: each printed line also feeds the problem counter

    def write(self, s):
        if not isinstance(s, str) or not s:
            return self._raw.write(s)
        self._counted.add(s)
        with self._lock:
            out = []
            for i, part in enumerate(s.split("\n")):
                if i:
                    out.append("\n")
                    self._bol = True
                if part:
                    if self._bol:
                        out.append(c.now() + " ")
                    out.append(part)
                    self._bol = False
            self._raw.write("".join(out))
        return len(s)

    def __getattr__(self, name):
        return getattr(self._raw, name)


@contextlib.contextmanager
def _stamped(args):
    """T-10412: stdout and stderr stamped for the run's span, wrapped once (a nested call, or the image a re-exec starts,
    sees its own stream: a wrapper is never carried or stacked) and restored by the call that wrapped them. A --service
    install or an --all-projects parent prints a report, not run lines (each project's child run stamps its own). A string
    exit is said here, stamped, as the interpreter would say it after the stream is restored."""
    if getattr(args, "service", None) or getattr(args, "all_projects", False) or isinstance(sys.stdout, _Stamped):
        yield
        return
    saved = sys.stdout, sys.stderr
    mine = sys.stdout, sys.stderr = _Stamped(saved[0]), _Stamped(saved[1])
    try:
        yield
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr, flush=True)
            raise SystemExit(1) from None
        raise
    finally:
        if sys.stdout is mine[0]:
            sys.stdout = saved[0]
        if sys.stderr is mine[1]:
            sys.stderr = saved[1]


METRIC_EVERY_S = 60.0  # T-10412: the request-to-start row is written at most this often
METRIC_MAX = 512_000  # bytes; the metric file rotates to .1 past this (about 3 days of rows)
METRIC_TAIL = 65_536  # bytes of the file's end that fm serve status reads


def _report_overload(args, log, now=None, p=None):
    """T-13182. Observe the existing load bar at dispatch boundaries, once a minute at most.
    The pool and serial path share one episode. An unreadable sample cannot clear it. With p, the night tick shares it
    too (cpu.spike_logged): whichever sees a spike first logs it, and the other does not."""
    now = time.monotonic() if now is None else now
    if now < getattr(args, "_load_due", 0):
        return
    args._load_due = now + METRIC_EVERY_S
    try:
        from sampo import cpu
        got = cpu.nice0_load(sample=None)  # read cached shares without starting a sampler
        if not got:
            return
        load, cpus = got
        if not (0 <= load < float("inf") and cpus > 0):
            return
        bar = c.LOAD_BAR * cpus
        if load <= bar:
            args._overload = False
            if p is not None:
                cpu.mark_spike(p, False)
        elif not getattr(args, "_overload", False):
            if p is None or not cpu.spike_logged(p):
                c.append_line(log, f"{c.now()} overload report-only load={load:.2f} cpus={cpus} bar={bar:.2f}",
                              nofollow=True)
            args._overload = True
            if p is not None:
                cpu.mark_spike(p, True)
    except (OSError, TypeError, ValueError, c.LockTimeout):
        pass  # telemetry is best effort, and never starts or stops work


def _metric_path(log):
    """T-10412: the per-minute row file beside a run log (run-<slug>.log -> run-<slug>.jsonl)."""
    return os.path.splitext(log)[0] + ".jsonl"


class _MetricLog:
    """T-10412: the request-to-start rows of one run: {t, runnable, free, live, held: {class: n}, readmit}, one per METRIC_EVERY_S
    at most (monotonic time, so a clock step never floods or silences it). runnable is None when the tick did not look at
    the queue (no free slot to fill); held is {} unless the tick's held-back pass ran. A write that fails is dropped: a
    metric never stops a run."""

    def __init__(self, path, clock=time.monotonic):
        self.path, self.clock, self.last = path, clock, None

    def row(self, runnable, free, live, held, readmit=0):
        now = self.clock()
        if self.last is not None and now - self.last < METRIC_EVERY_S:
            return False
        self.last = now
        state_path = self.path  # beside the run log, <state_dir>/logs/run-<slug>.jsonl
        try:
            if os.path.exists(state_path) and os.path.getsize(state_path) > METRIC_MAX:
                os.replace(state_path, state_path + ".1")
            c.append_line(state_path, json.dumps({"t": c.now(), "runnable": runnable, "free": free, "live": live,
                                                  "held": held, "readmit": readmit}, separators=(",", ":")))
        except (OSError, ValueError, TypeError):
            return False
        return True


def _at_once_line(ids, last):
    """T-10412: (the 'running N at once' line or None, the key to pass next time): the line is said when the running set
    changes, not at every tick of an unchanged pool."""
    key = list(ids)
    if not key or key == last:
        return None, key
    return f"running {len(key)} at once: {', '.join(key)}", key


def _blocking(slug):
    """T-10412: the newest request-to-start row of slug's run (the tail of its metric file) as the status line reads it, with
    the top blocking class of the newest row that has a tally (a tick with no free slot has none): None when the run wrote
    no row. Unreadable or torn lines are skipped; only the file's last METRIC_TAIL bytes are read."""
    path = _metric_path(os.path.join(c.state_dir(), "logs", f"run-{slug}.log"))
    try:
        with open(path, "rb") as f:
            f.seek(max(0, f.seek(0, os.SEEK_END) - METRIC_TAIL))
            raw = f.read()
    except OSError:
        return None

    def num(v):
        return v if isinstance(v, int) and not isinstance(v, bool) else None
    newest = tally = None
    for line in reversed(raw.decode("utf-8", "replace").splitlines()):
        try:
            row = json.loads(line)
        except (ValueError, RecursionError):
            continue
        if not isinstance(row, dict) or not isinstance(row.get("t"), str):
            continue
        newest = newest or row
        held = row.get("held")
        if isinstance(held, dict) and any((num(v) or 0) > 0 for v in held.values()):
            tally = row
            break
    if newest is None:
        return None
    top, n, counts = None, 0, {}
    if tally:
        for key, value in tally["held"].items():
            if (num(value) or 0) > 0:
                reason = key if key in HOLD_CURES else "other"
                counts[reason] = counts.get(reason, 0) + value
        top, n = max(((str(k), v) for k, v in tally["held"].items() if (num(v) or 0) > 0),
                     key=lambda kv: (kv[1], kv[0]))
        top = re.sub(r"[^\x20-\x7e]", "?", top)[:80]
    return {"t": re.sub(r"[^\x20-\x7e]", "?", newest["t"])[:30], "runnable": num(newest.get("runnable")),
            "free": num(newest.get("free")), "live": num(newest.get("live")),
            "counts": counts, "class": top, "n": n, "class_t": re.sub(r"[^\x20-\x7e]", "?", tally["t"])[:30] if tally else None}


def _fill_scopes(p, briefs, skip, told):
    """T-6551: no lane takes a planned builder task with no scope (T-6409), and what waits on it waits too: write the scope
    its brief names (core.derive_scope) before the pool picks. Once per task per run; one that names none stays."""
    todo = [x for x in c.lane_view(briefs, p.lane) if x.status == "planned" and x.tier in LANE_TIERS
            and not x.meta.get("scope") and x.id not in skip and _selected(skip, x.id)
            and f"scope {x.id}" not in told]  # told also holds the ids _next_runnable has said wait on the user
    if not todo:
        return
    told.update(f"scope {x.id}" for x in todo)
    try:
        index = c.tracked_index(p)  # once a pass: a long queue is not one git call a task
    except Exception as e:  # noqa: BLE001 - never stops a run
        print(f"fm run: no scope derived for {len(todo)} task(s) ({type(e).__name__}: {str(e)[:120]})", file=sys.stderr)
        return
    # Keep individual writes and events under their own locks. Every view reads the whole
    # queue, so render just once when this pass actually saved at least one brief.
    try:
        with c.views_later(p):
            _apply_scopes(p, todo, index, told)
    except Exception as e:  # a failed final refresh must not stop the runner
        print(f"fm run: could not refresh scope views ({type(e).__name__})", file=sys.stderr)


def _apply_scopes(p, todo, index, told):
    from sampo import cli
    missing = []
    for x in todo:
        try:
            # Take the version before reading. A planner or operator can change the request
            # during derivation, even while its scope is still empty.
            revision = c.brief_revision(x.path)
            current = c.find_brief(p, x.id)
            if (not revision or not current or current.path != x.path or current.status != "planned"
                    or current.tier not in LANE_TIERS or current.meta.get("scope")
                    or current.meta.get("driver") == "kalevala" or _lane_held(current) or _fill_failures(current) >= 3):
                continue
            files = c.derive_scope(p, current, index)
            if not files:
                if revision != c.brief_revision(x.path):
                    told.discard(f"scope {x.id}")
                else:
                    missing.append(x.id)
                continue

            def put(b, files=files):
                if b.status != "planned" or b.meta.get("scope"):
                    return False  # planned or scoped by someone else meanwhile
                b.meta["scope"], b.meta["scope_derived"] = list(files), list(files)
                b.append_log(f"fm run: scope derived: {', '.join(files)}")

            saved, result = cli.mutate(p, x.id, put, "run_scope", {"scope": files}, expected={x.path: revision})
            if saved is None:
                told.discard(f"scope {x.id}")  # this version got no attempt
            elif result is not False:
                print(f"{x.id}: scope derived: {', '.join(files)}", flush=True)
        except Exception as e:  # noqa: BLE001 - one brief that can't be read or written never stops a run
            print(f"fm run: {x.id}: no scope derived ({type(e).__name__}: {str(e)[:120]})", file=sys.stderr)
    if missing:
        print(f"fm run: no scope derived from brief for {c.joinmore(missing, 6)} (no unambiguous tracked file "
              f"or over {c.DERIVED_SCOPE_MAX} files)", file=sys.stderr)


# T-10243: describe the next action, without promising that a dependency will succeed.
HOLD_CURES = {
    "free": ("auto", "eligible on the next pick"),
    "a live peer's post claims its planned function": ("auto", "recheck after the peer releases its claim"),
    "waits on a task in this pick": ("auto", "recheck after the earlier task"),
    "wide: due, a running lane still overlaps it": ("auto", "recheck when the overlapping lane finishes"),
    "wide: waits for an empty pool": ("auto", "the pool drains first"),
    "held for a quiet slot": ("auto", "the wide task gets the slot first"),
    "files overlap a lane": ("auto", "recheck when the files are free"),
    "waits on an unlanded lane's files": ("auto", "recheck after integration"),
    "its group runs one at a time": ("auto", "the group finishes its current task first"),
    "waits behind the queue's head": ("auto", "the head gets its files first"),
    "waits behind a passed-over task": ("auto", "the earlier task gets its files first"),
    "yielded this pass": ("auto", "reconsider next pass"),
    "unplanned": ("auto", "backlog planning"),
    "no scope": ("auto", "derive files from the brief if possible"),
    "plan gap": ("auto", "planner rechecks the missing fields"),
    "deps open": ("auto", "recheck when dependencies close"),
    "deps still building": ("auto", "wait for dependency results"),
    "waits on a kept lane": ("auto", "recheck after the kept work lands"),
    "held on blocked dep": ("hand", "resolve the blocked dependency first"),
    "waits on you": ("hand", "an answer or approval is pending"),
    "big tier": ("hand", "review the split into smaller tasks"),
    "merged on trunk: hand close": ("hand", "verify the merged work before closing"),
    "trunk unreadable: retry": ("auto", "read trunk again next tick"),
    "held this run": ("hand", "check exclusions and prior attempts"),
    "held: unfinished session": ("auto", "retry after the delay and a trunk change, within the retry limit"),
    "held: busy start": ("auto", "retry after the busy delay"),
    "held: lane start refused": ("auto", "recheck after the retry delay"),
    "held: open dependency": ("auto", "recheck when dependencies close"),
    "held: plan gap": ("auto", "recheck when replanning is due"),
    "held: blocked": ("hand", "review the block before another attempt"),
    "held: live worker": ("auto", "recheck once its worker has ended"),
    "held: no batch": ("hand", "inspect task eligibility"),
    "held: budget": ("auto", "retry after the busy delay, once the budget has room"),
    "held: run window": ("hand", "inspect the failed run record"),
}


def hold_cure(why):
    """Unknown reasons never promise an automatic restart."""
    return HOLD_CURES.get(why, ("hand", "inspect the recorded hold"))


def queue_holds(slug):
    """Latest observed tally only. No dispatch simulation, project writes or untrusted log labels."""
    row = _blocking(slug)
    if not row or not row["counts"] or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", row["class_t"] or ""):
        return None
    items = []
    for reason, count in sorted(row["counts"].items(), key=lambda kv: (-kv[1], kv[0])):
        kind, action = hold_cure(reason)
        items.append(dict(reason=reason, count=count, kind=kind, action=action))
    return dict(at=row["class_t"], items=items)


def _hold_label(skip, tid):
    """T-11403: the tally's reason for a held-out task: its hold's reason ('held: busy start'), 'held this run' for a bare id."""
    h = (getattr(skip, "holds", None) or {}).get(tid)
    return f"held: {_hold_reason(h)}" if h else "held this run"


def _held_back(p, skip, running, head=None, unlanded=(), yielded=(), out=None, waiting=(), cures=False):
    """T-6487: why the queue fills no free slot, as one tally line ("" for an empty queue): each queued task counted
    once, under the first reason _batch would refuse it, so an idle pool says what to fix (plan, scope, land, wait).
    T-7702: `head` is the pool's head (None: none): a task on the files it keeps behind a running lane waits behind it.
    T-8029: `unlanded` is the pool's kept lanes (ids): a task that depends on one waits for its land, not for its deps.
    T-8108: the fill's own pass (_batch, past=True) gives the reason for the checks after the plan gap, so the tally never
    counts a slot _batch would fill as held.
    T-7976: `yielded` (the heads this pick passed over) are not in `skip`, but a yielded head is not idle-free: it says
    "yielded this pass" where _batch would otherwise call it free.
    T-10412: `out` (a dict) takes the tally itself, {"tally": {class: n}, "runnable": n}: runnable counts the tasks no gate
    holds (they wait on files or a lane, not on a plan, a scope, a dependency or you), for the per-minute row."""
    briefs = c.load_briefs(p)
    by_id, meta = {b.id: b for b in briefs}, c.read_meta(p)
    pending, autonomy = c.pending_tasks(meta), c.effective_autonomy(p, meta)
    run_ids, kept = {b.id for b in running}, set(unlanded)
    trace, gate = {}, _Gate(p, briefs)  # T-9350: the tally's stack answers, read once
    _batch(p, head, skip, len(briefs) + 1, running, past=True, trace=trace)
    tally, named, blocked_waiter, runnable = {}, {}, {}, 0
    queue = c.order_queue(c.lane_view(briefs, p.lane))[0]
    on_trunk, _, trunk_ok = _merged_read(p, queue)  # T-9304: counted ahead of the deps: its only wait is the hand close
    for b in queue:
        if b.id in run_ids:
            continue
        mark = trace.get(b.id, ("free", None))
        why = (_hold_label(skip, b.id) if b.id in skip else "big tier" if b.tier not in LANE_TIERS
               else ("merged on trunk: hand close" if trunk_ok else "trunk unreadable: retry") if b.id in on_trunk
               # T-9304: before 'unplanned', which it also is
               else "unplanned" if b.status != "planned"
               else "deps open" if c.open_deps(b, by_id) and not b.meta.get("scope")  # T-9177: an unscoped task names its deps first
               else "no scope" if not b.meta.get("scope")
               else "waits on you" if c.waits_on_user(b, pending, autonomy, p.root)
               else "waits on a kept lane" if kept & set(c._deps(b))  # T-8029: kept, not landed, is not done
               else "deps still building" if _gate_deps(b, by_id, gate, names=True)[1]  # T-9350: named, not stacked
               else "deps open" if _gate_deps(b, by_id, gate, names=True)[0]  # T-8848: the rule _batch's free() reads
               else "plan gap" if _lane_gaps(p, b, autonomy)  # T-7053: the lane start would refuse the plan
               else "yielded this pass" if b.id in yielded and mark[0] == "free"  # T-7976: not idle-free
               else mark[0])
        name = mark[1]
        if b.id in waiting:  # temporary dependency exclusions belong in the trace, distinct from explicit skips
            deps = set(c._deps(b))
            if blockers := kept & deps:
                why, name = "waits on a kept lane", min(blockers)
            elif blockers := run_ids & deps:
                why, name = "deps still building", min(blockers)
        # A serial rejection can reach a later pool tick via Skip or the handoff.
        # Name its real blocker without relabelling an explicit operator exclusion.
        if why in ("deps open", f"held: {HOLD_OPEN_DEP}"):
            blocked = [d for d in c.open_deps(b, by_id) if d in by_id and by_id[d].status == "blocked"]
            if blocked:
                why, name = "held on blocked dep", blocked[0]
                blocked_waiter.setdefault(name, b.id)
        tally[why] = tally.get(why, 0) + 1
        runnable += why == mark[0]  # T-10412: no gate above held it: the pick's own reason (files, a lane, a group) did
        if name:  # T-9252: count the passed names each reason gives, to show the most common one
            named.setdefault(why, {})[name] = named.get(why, {}).get(name, 0) + 1

    def label(why, n):
        text = f"{n} {why}"
        if why in named:
            top = max(named[why].items(), key=lambda kv: kv[1])[0]
            text += f" (most on {top})"
            if why == "held on blocked dep":
                text += f" {blocked_waiter[top]} waits on {top}"
        if cures:
            kind, action = hold_cure(why)
            text += f" [{kind}: {action}]"
        return text
    if out is not None:
        out["tally"], out["runnable"] = dict(tally), runnable
        if out.get("diagnose"):
            out["named"] = named  # transient only, never added to the metric row
    return ", ".join(label(why, n) for why, n in sorted(tally.items(), key=lambda kv: -kv[1]))


def _switch_on(value):
    """An explicit on value for an opt-in switch (T-11389, T-7427: off unless set to one of these)."""
    return str(value or "").strip().lower() in c.ON_WORDS


class _IdleSlots:
    """T-7427: a pool with sustained unused capacity files one diagnosis per idle streak. OFF by default (no automatic
    capture); SAMPO_CAPTURE_IDLE=1 turns it on."""

    def __init__(self):
        self.enabled = _switch_on(c.env_get("SAMPO_CAPTURE_IDLE"))
        self.last = None

    def observe(self, p, tick, now):
        if not self.enabled:
            return
        tally = tick.get("tally") or {}
        if not tally:
            self.last = None
            return
        biggest_blocker = max(tally, key=lambda k: (tally[k], k))
        # Normal contention with live work and deliberate operator holds are not runner faults.
        if biggest_blocker not in HOLD_CURES or biggest_blocker in {
                "free", "waits on you", "deps still building", "files overlap a lane", "held for a quiet slot",
                "wide: due, a running lane still overlaps it", "wide: waits for an empty pool",
                "a live peer's post claims its planned function", "its group runs one at a time"}:
            self.last = None
            return
        # A trace detail can include a filename. Only keep validated task ids in the capture.
        names = tick.get("named", {}).get(biggest_blocker, {})
        ids = []
        for name in names:
            tid = str(name).partition(" for ")[0]
            if re.fullmatch(r"T-[0-9]{1,12}", tid) and tid not in ids:
                ids.append(tid)
                if len(ids) == 8:
                    break
        state = (dict(tally), tuple(ids))
        if self.last != state or now < self.since:
            self.last, self.since, self.filed, self.failures = state, now, False, 0
        if self.filed or self.failures >= 3 or now - self.since < 600:
            return
        try:
            from sampo import eco, triggers
            if triggers.row(p, "slots-idle")["route"] != "muted" and not c.panicked():
                key = f"slots idle: {biggest_blocker}"
                text = (f"{key}\nEvidence: slots free with no starts for {int(now - self.since)} seconds, "
                        f"{tally[biggest_blocker]} of {sum(tally.values())} queued tasks held by {biggest_blocker}.")
                if ids:
                    text += " Named tasks: " + ", ".join(ids)
                eco.capture_once(p, text, "FIX", "discovered", key=key, trigger="slots-idle", open_only=True)
            self.filed = True
        except Exception as exc:  # a failed diagnosis never stops or floods the pool
            self.since = now
            self.failures += 1
            status = "stopped after three failures, inspect the capture store" if self.failures >= 3 else "deferred"
            print(f"fm run: idle capture {status} ({type(exc).__name__})", file=sys.stderr)


def _lane_env(env, lane):
    """T-5894: a session that works in its own lane worktree is unattended, as the lane pilot's claude is (pilotsig._claude_env).
    It carries the headless and pilot-lane markers, and the main checkout the lane belongs to (core.headless_lane needs that
    pin), so the guard confines it to the lane. No lane, or a folder that is not a linked worktree, leaves env as it was."""
    own = c._gitfile_main(os.path.realpath(lane)) if lane else None
    if own:
        env[c.HEADLESS_ENV] = "1"
        env[c.PILOT_LANE_ENV] = os.path.realpath(lane)
        env[c.PILOT_MAIN_ENV] = os.path.realpath(own)
    return env


def _lane_mode(lane, tid, mode):
    """T-5894: a lane session gets a permission mode only when the user typed one (--permission-mode), as live. The lane
    pilot's pick (pilotsig._permission_mode) is not made here: its bypassPermissions is bounded by the kernel's confine,
    which this worker's Popen does not apply (S-04 repair). lane and tid stay in the signature for the callers."""
    return mode


def _session_env(b, args, sid, acct_env=None, lane=None):
    """T-11858: a worker's environment. The lead's session ids stay out; a claude worker's shell names the session the run
    gave it (sid, claude's --session-id), so its leases are its own. The fm code worker (--runner) takes no claude sid,
    so it gets a fresh id of its own: its leases are its own, not the lead's and not the session-less user's."""
    # T-12436: a claude -p worker that ends its turn on a background job exits with its task unfinished (74 in a day):
    # with background tasks off, every call, and every long one the harness would move away, stays in the foreground
    own = {"FOREMAN_SESSION_ID": f"run-{uuid.uuid4().hex}"} if getattr(args, "runner", None) \
        else {"FOREMAN_SESSION_ID": sid, "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS": "1",
              **c.CLAUDE_WORKER_ENV}
    if getattr(args, "unattended", False):  # T-10926: nobody answers this run's prompts; the guard names the refusal for it
        own[c.UNATTENDED_ENV] = "1"
    extra = dict(acct_env or {})  # T-6403: the pool account CLAUDE_CONFIG_DIR, {} without a pool, rides on top
    from sampo import breaker, ideas
    # T-8173: before the run's own names are set. The --runner worker keeps the model keys a person gives it by name
    base = os.environ if getattr(args, "runner", None) else ideas.sanitize_env(dict(os.environ), read_only=False)
    env = c.env_without_sessions(base, FOREMAN_DRIVE_TASK=b.id, **own, **extra)
    env = _lane_env(env, lane)  # T-5894: a lane worker is unattended: the guard confines it to its lane
    # The --runner child reads the saved task after the queue has cleared the previous failure.
    for key in ("FOREMAN_RUN_RECOVERY", "SAMPO_RUN_RECOVERY"):
        env.pop(key, None)
    if getattr(args, "runner", None):
        budget = _recovery_budget(b, args)
        if message := _recovery_message(b, room=1400 - len(budget), lane=bool(lane)):
            env["FOREMAN_RUN_RECOVERY"] = b.id + " " + (budget + message).strip()
        return env
    return breaker.child_context(env)


def _warn_login(stdout, tid):
    from sampo import budget
    if warning := budget.login_warning(stdout):
        try:
            print(f"sampo run: {tid}: {warning}", file=sys.stderr)
        except (OSError, ValueError):
            pass  # a closed diagnostic stream must not prevent accounting


def _session_time(started):
    """Worker wall time from one monotonic read. Preserve minutes for older readers."""
    elapsed = max(0, round((time.monotonic() - started) * 1000))
    return {"elapsed_ms": elapsed, "minutes": round(elapsed / 60_000, 3)}


def _worker_result(output, args, code=None, *, session_key=None):
    """Read the typed result once. Worker prose never supplies a stop cause or turn count."""
    from sampo import budget, session
    result = {}
    if not getattr(args, "runner", None):
        try:
            result = budget._envelope(output)
        except (ValueError, RecursionError, TypeError, AttributeError):
            pass
    # Output from a fresh child belongs to its launch unless the envelope
    # contradicts it. Keep the charge and stop cause, never the foreign ID.
    mismatch = (session_key is not None and "session_id" in result
                and budget.session_hash(result["session_id"]) != session_key)
    if result.get("type") != "result":
        result = {}
    n = result.get("num_turns")
    turns = {"turns": n} if type(n) is int and 0 < n < 2**31 else {}
    if mismatch:
        turns = {"session_mismatch": True}
    return turns, session.run_cause(result.get("subtype"), code)


def _reported_turns(output, args, *, session_key=None):
    return _worker_result(output, args, session_key=session_key)[0]


def _assumed_session(usd, claude=True, killed=False):
    """What the caps count for a builder session that told no cost (budget.assume). A --runner session is a `sampo code`
    process, which books each of its own calls: only one that was killed can have spent more than its rows say."""
    from sampo import budget, lanes
    return budget.assume(usd, "builder", lanes.BUILDER_USD) if claude or killed else None


def _runner_usd(p, tid, since):
    """What a `sampo code` runner booked for this task since the time given: its session's cost under --max-usd."""
    from sampo import budget
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(since))
    return sum(budget.charged(e) for e in budget.ledger(days=2, limit=None) if e.get("feature") == budget.CODE
               and e.get("project") == p.slug and str(e.get("ts", "")) >= at and str(e.get("detail", "")).startswith(f"{tid} "))


def _record_session(p, tid, out, key=None, cwd=None, *, finished=None, claude=True, killed=False, since=None, own=False):
    """T-8635: one spend row for a builder session, from its claude -p output: its USD (None when the output gives none),
    tokens and model, tagged with the task and the role builder. Return USD and weighted input-equivalent tokens. since: when a
    --runner session began, for the task cap: what its own calls booked. own: it ran on the user's own server, which costs
    nothing, whatever price claude put on a model it doesn't know (T-12796). The session's reservation ends here."""
    try:
        return _book_session(p, tid, out, key, cwd, finished, claude, killed, since, own)
    finally:
        _spend_free(p, tid)


def _book_session(p, tid, out, key, cwd, finished, claude, killed, since, own=False):
    from sampo import budget as sbudget
    if claude:
        _warn_login(out, tid)
    _text, usd = sbudget.result(out)
    usd = 0.0 if own else usd
    fields = sbudget.child_fields(out, tid, "builder")
    if isinstance(key, str) and re.fullmatch("[0-9a-f]{24}", key):
        if fields.setdefault("session_hash", key) == key and not any(fields["use"].values()):
            usage = sbudget.transcript_usage(cwd, key)
            if usage:
                fields.update(use=usage, usage_source="transcript")
    if finished is not None:
        fields["pool_finished"] = finished
    if not claude and usd is None and since is not None:
        fields["task_usd"] = round(_runner_usd(p, tid, since), 4)
    sbudget.record("run.build", usd, project=p.slug, detail=tid, child=fields, assumed=_assumed_session(usd, claude, killed))
    # The project folder can contain unrelated lead and builder transcripts from the same time interval.
    from sampo import cost
    usage = {src: fields["use"][name] for src, name in sbudget.CHILD_USE}
    usage["cache_creation"] = {"ephemeral_1h_input_tokens": fields.get("cache_write_1h", 0)}
    return usd, round(cost.weighted(usage))


def _task_capped(p, tid, skip, *, announce=True, handoff=False):
    """T-10427: hold this run only. A later run rechecks the cap without undoing anyone's task block."""
    from sampo import budget
    try:
        total = budget.check_task(tid, p)
        if total and handoff:
            raise budget.BudgetError(f"{tid}: a failover cannot enforce this project's task caps")
    except budget.BudgetError as exc:
        _hold_out(p, skip, tid, HOLD_BLOCKED)
        print(f"{tid}: builder held by budget: {exc}", flush=True)
        return True
    if total and announce:
        print(f"Next: {total}", flush=True)
    return False


def _record_stopped(p, tid, out, key, cwd, args):
    """T-10427: collect an interrupted launch without masking the original failure. A normal exit
    closes its output before writing the audit log, so an audit failure cannot bill that session twice."""
    if out.closed:
        return
    try:
        out.seek(0)
        _record_session(p, tid, out.read(), key, cwd, finished=False, claude=not getattr(args, "runner", None), killed=True,
                        own=bool(_server_of(p, tid)))
    except Exception as e:
        print(f"fm run: {tid}: stopped session cost unavailable ({type(e).__name__})", file=sys.stderr)


def _warm_scope(p, b, model, args):
    """Never carry a session across a worktree, model, account pool, or broad/unknown scope."""
    if (b.tier != "S" or not model or b.meta.get("batch") or b.meta.get("lane")
            or not _batch_opt_in(p, args) or not b.acceptance()):
        return None
    scope = sorted(_batch_files(b))
    if not scope:
        return None
    tracked = set(c._git(p.root, "ls-files", "-z", "--", *scope).split("\0"))
    if all(s in tracked for s in scope):
        return p.root, model, scope, os.environ.get("CLAUDE_CONFIG_DIR")


def _warm_after(p, b, sid, scope, previous, output):
    """A single-use continuation for this serial loop. Charge all reported usage against context."""
    from sampo import budget, cli
    reply = budget._envelope(output)
    usage = reply.get("usage")
    if (b.status != "done" or not scope or reply.get("type") != "result" or reply.get("subtype") != "success"
            or reply.get("is_error") is not False or reply.get("session_id") != sid or not isinstance(usage, dict)):
        return None
    counts = [usage.get(name) for name, _ in budget.CHILD_USE]
    if not all(type(n) is int and n >= 0 for n in counts) or not sum(counts):
        return None
    total = sum(counts) + (previous["tokens"] if previous else 0)
    tasks = 1 + (previous["tasks"] if previous else 0)
    if tasks >= 3 or total >= 400_000:
        return None
    tree = c.worktree_id(p.root)
    if not tree:
        return None
    passed, _ = cli._recorded_checks(b, tree)
    if not b.acceptance() or not all(c.verify_of(a.text) in passed for a in b.acceptance()):
        return None
    return dict(scope=scope, sid=sid, tasks=tasks, tokens=total, tree=tree, task=b.id)


def _direct_prompt(cmd):
    """Does this already-built worker command carry a Claude prompt at index 2?"""
    return len(cmd) >= 3 and cmd[0] == "claude" and cmd[1] == "-p"


def _session_cmd(p, b, args, models, sid=None, cwd=None, *, warm=False):
    """T-1773: what works one task: a claude -p session, or fm code --task on the runner fm run --runner names. sid: the
    session id the run recorded its window under (T-8319), claude's --session-id. The runner's worker takes no sid (T-8319
    residual: a claude worker under --runner outside a lane loses the drive skips its name no longer earns; captured)."""
    if getattr(args, "runner", None):
        # T-5870: in a lane it carries the marks of a lane's session (_lane_env) and closes nothing: it commits and hands back
        lane = ["--lane"] if cwd and c._gitfile_main(os.path.realpath(cwd)) else []
        return [sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "code", "--task", b.id, "--worker", args.runner, *lane]
    if warm:
        cmd = _claude_cmd(p, b, args, models, None, cwd=cwd)
        if _direct_prompt(cmd):
            cmd[2] = "The previous task is closed. Re-read this new task and its scope, and prove it independently. " + cmd[2]
        return cmd + ["--resume", sid]
    return _claude_cmd(p, b, args, models, sid, cwd=cwd)


def _runner_fix(p, b, cmd, sid):
    """T-6864: offer one verified pointer only in a fresh direct worker's actual prompt.
    The caller attaches the decision to the launch event after a successful spawn.
    No command or lesson is copied from a previous task. Advice never gates a start."""
    if (not _direct_prompt(cmd) or len(cmd) < 5 or not sid or cmd[-2:] != ["--session-id", sid]
            or "--resume" in cmd[3:]):
        return {}
    try:
        from sampo import recall
        choice = recall.fix_pointer(p, b, None, with_id=True)
        if choice:
            tid, pointer = choice
            # Only append a complete, bounded line. Keep every contract and check intact.
            if len(pointer) < 200 and "\n" not in pointer and c.redact(pointer) == pointer:
                cmd[2] += "\n" + pointer
                return {"recalled": True, "recalled_task": tid}
        return {"recalled": False}
    except Exception:
        return {"recalled": None}


def _adaptive_route(b, model, line, probe, p=None):
    from sampo import lanes as slanes
    if model == "haiku" and b.type == "FIX" and b.meta.get("resume_timeout"):
        return "sonnet", "timed-out fix", False
    return slanes.adaptive_builder(b, model, line, probe, p)


def _routed(p, b, models, args, *, resuming=False):
    """T-2353: the models for this one session. --models (or a kept choice) and --runner win untouched (the same dict
    back); else an S or M task goes to the per-tier route's model (fmlanes.route, a probe one down on its hash lanes),
    stamped on the brief so the session's outcome feeds the route, and printed. T-7190: an L task runs on the M route's
    pick (the M/L route); its outcome is counted under L, not in M's history."""
    if getattr(args, "runner", None) or models or b.tier not in LANE_TIERS:
        if b.meta.get("resume_model"):  # T-7797: an explicit model or runner takes this resume: the escalation is spent
            _mutate_waiting(p, b.id, lambda x: x.meta.pop("resume_model", None), "resume_escalated", {})
        return models
    from sampo import lanes as slanes
    # T-7797: an in-pool retry bypasses _kept_lanes. Choose before spawning, while
    # the count still excludes this launch, without leaving a flag for a later task.
    model = b.meta.get("resume_model")
    if resuming and not model:
        model = slanes.resume_model(b)
    if model:

        def escalate(x):
            x.meta.pop("resume_model", None)
            x.meta["builder_model"] = model
            x.meta.pop("route_probe", None)
        _mutate_waiting(p, b.id, escalate, "resume_escalated", {"model": model})
        print(f"{b.id}: model {model}: an escalated resume near its cap (T-7797, T-11329)", flush=True)
        return {b.tier: model}
    purpose = slanes.art_purpose(b)  # T-3899: an art or UI brief takes opus here too, as the lane path does
    model, line, probe = slanes.route(p, "M" if b.tier == "L" else b.tier, tid=b.id,
                                      racing=bool(b.meta.get("race") or b.meta.get("race_of")), art=bool(purpose))

    if os.path.isfile(os.path.join(p.dir, "run.adaptive")):
        model, line, probe = _adaptive_route(b, model, line, probe, p)
    # Headless workers have no builder subagent stop. Apply the same review floor as builder_brief.
    esc = slanes.escalation(p, b) if model == "haiku" else None
    if esc:
        model, line, probe = *esc, False

    def mark(x):
        x.meta["builder_model"] = model
        if probe:
            x.meta["route_probe"] = 1
        else:
            x.meta.pop("route_probe", None)
    _mutate_waiting(p, b.id, mark, "run_route", {"model": model, **({"review_escalation": line} if esc else {})})
    print(f"{b.id}: model {model}: {c.fit(line, 200)}", flush=True)
    return {b.tier: model}


def _on_server(p, b, server):
    """T-12796: the brief names the user's own server its worker runs on, and no builder_model: that field makes a lane a
    sample of a Claude model (lanes._lanes, models.parity). A later session on the run's own server clears the name."""
    if not server and not b.meta.get("builder_server"):
        return

    def mark(x):
        x.meta.pop("builder_server", None)
        if server:
            x.meta["builder_server"] = c.plain(str(server["name"]))
            for k in ("builder_model", "route_probe"):
                x.meta.pop(k, None)
    _mutate_waiting(p, b.id, mark)


def _server_of(p, tid):
    """The user's own server tid's worker runs on, or "": the run's own."""
    b = c.find_brief(p, tid)
    return str(b.meta.get("builder_server") or "") if b is not None else ""


def _spawn_model(model):
    """T-5838 (part 3 of T-5768): the model a headless builder runs on. The tier's route stands; with none, the spawn
    table's builder model (sampo.spawn), unless SAMPO_SPAWN_TABLE is off. Preparing argv spends nothing."""
    try:
        from sampo import spawn
        if not model and spawn.enabled():
            model = spawn.model_for("builder")
    except Exception as e:  # bookkeeping and a default: never the reason a task does not start, but not silent either
        try:
            from sampo import hooks
            hooks.log_error("spawn_model", repr(e))
        except Exception:
            pass
    return model


def _record_builder_spawn(cmd, routed):
    """T-7029. Record the chosen model once the direct builder has actually launched, including a warm resume."""
    if not _direct_prompt(cmd) or "--model" not in cmd[3:]:
        return
    try:
        from sampo import budget, spawn
        if spawn.enabled():
            model = cmd[cmd.index("--model", 3) + 1]
            budget.record("spawn:builder", detail=f"model={model} filled={int(not routed)}")
    except Exception as e:  # A missing meter cannot cost us a live child.
        print(f"fm run: could not record builder launch ({type(e).__name__})", file=sys.stderr)


def _claude_cmd(p, b, args, models, sid=None, cwd=None):
    model = _spawn_model(models.get(b.tier))
    # T-5706 round 6: not routed through ideas.fresh_cwd / child_env: `fm run` builds in the owner's own project (the
    # cwd), with its CLAUDE.md, hooks and guard, as the owner would by hand; it is not a read-only child of a lane
    # T-8635: always the json envelope, whose usage and total_cost_usd are the builder's spend row (it was asked only under a cap)
    from sampo import plugins
    root = cwd or getattr(p, "root", None)
    settings = plugins.restrict_repo_settings(root) if root else ["--setting-sources", "user"]
    lane = bool(cwd and cwd != getattr(p, "root", None))  # a lane worker has a lead; the main checkout's serial run has none
    prompt = _prompt(p, b, lane=lane)
    if cwd and cwd != getattr(p, "root", None):
        # T-8561: a direct lane worker receives this argv instead of the builder brief.
        # Main-checkout workers run their own gates, so keep the lane rule off their prompt.
        from sampo import lanes
        prompt += _recovery_budget(b, args)
        checklist = lanes.checklist_section(p, worker=True) if getattr(p, "dir", None) else []
        prompt += "\n" + "\n".join([*checklist,
            "Before returning, run each criterion's tests and review the diff through the intent, edge and adversary lenses. "
            "Report each result and any checks you could not run. Sampo runs 'sampo check --affected' at merge. "
            "Leave that check and the full suite to Sampo."])
    mode = _lane_mode(cwd if cwd and cwd != getattr(p, "root", None) else None, b.id, args.permission_mode)  # T-5894
    return ["claude", "-p", prompt, "--output-format", "json", *settings,
            *(["--permission-mode", mode] if mode else []),
            *(["--model", model] if model else []), *_settings_flag(p, b, args, cwd),
            *(["--session-id", sid] if sid else [])]  # T-8319: the run's window is recorded under this id


def _settings_flag(p, b, args, cwd=None):
    """T-12934: the --settings argument that puts a worker under the sandbox, or nothing. Only the --no-sandbox override
    (logged in the ledger) leaves a worker unsandboxed: a local model router stays reachable inside the sandbox, its
    host is in the allowed network (_sandbox). T-10926: an unattended run (the queue, a run unit) also carries the
    permissions block of plugin/settings.json, denyInsteadOfPrompting, so a call that would wait on a prompt is refused
    and the turn goes on. An attended run gets neither: its user answers the prompts."""
    cfg = dict(c.unattended_settings() or {}) if getattr(args, "unattended", False) else {}
    if getattr(args, "no_sandbox", False):
        if _sandbox_asked(p, args):
            c.log_event(p, "sandbox_off", task=getattr(b, "id", None), data={"reason": "override"})
    elif _sandbox_wanted(p, args):
        if not _sandbox_available():  # T-12934 review (intent): the default is the sandbox: a host without it refuses
            c.log_event(p, "sandbox_unavailable", task=getattr(b, "id", None),
                        data={"unattended": bool(getattr(args, "unattended", False))})
            raise c.PolicyError("the sandbox this worker runs under can't run on this host (needs bubblewrap that "
                                "starts, plus socat, or sandbox-exec): the worker is refused, not run without it. "
                                + _without_sandbox(p, "`sampo sandbox off` for this project runs its workers without one"))
        scratch = c.scratch_worker_folder(p.root)  # T-15846: the one part of the scratch root this worker writes
        cfg["sandbox"] = _sandbox(p, cwd, getattr(b, "id", None), scratch)
        if scratch:
            cfg["env"] = {c.SCRATCH_WORKER_ENV: scratch}  # where its own sampo verbs make their trees (scratch_tree)
    return ["--settings", json.dumps(cfg)] if cfg else []


def _without_sandbox(p, how):
    """How to go on without a sandbox, for a person; an agent is refused each of these (fmguard.USER_ONLY_FM), so it is told whose
    choice it is."""
    from sampo import hitl
    return "whether to go on without one is the user's to decide" if hitl.agent_session(p) else how


def _sandbox_wanted(p, args):
    """T-1086, T-12934: the sandbox is on for an unattended run (a run unit: fm run --service, the queue) by default.
    A project setting (sampo sandbox off) turns it off for the project, sampo sandbox on or fm run --sandbox turns it on
    for an attended run, and --no-sandbox turns it off for one run."""
    return not getattr(args, "no_sandbox", False) and _sandbox_asked(p, args)


_SANDBOX_SETTING = {}  # T-12934 review: project dir -> its sandbox on/off as this run read it first


def _sandbox_asked(p, args):
    """The sandbox setting ignoring --no-sandbox: fm run --sandbox, else the project's on/off setting, else whether
    the run is unattended. T-12934 review: the project setting is read once per run process, at its first worker, so a
    `sampo sandbox off` typed elsewhere mid-run does not open the next worker (restart the run to apply it)."""
    if getattr(args, "sandbox", False):
        return True
    if p.dir not in _SANDBOX_SETTING:
        _SANDBOX_SETTING[p.dir] = (c.consent_meta(c.read_meta(p)).get("sandbox") or {}).get("on")  # T-6418: a planted one is no setting
    on = _SANDBOX_SETTING[p.dir]
    if on is not None:
        return bool(on)
    return bool(getattr(args, "unattended", False))


@functools.cache
def _sandbox_available():
    """T-1086: the host can run Claude Code's sandbox: bubblewrap that really starts (a bwrap on PATH is not enough:
    flatpak ships one, and user namespaces may be off) plus socat, or sandbox-exec on macOS. Probed once."""
    if shutil.which("sandbox-exec"):
        return True
    if not (shutil.which("bwrap") and shutil.which("socat")):
        return False
    try:
        return subprocess.run(["bwrap", "--unshare-user", "--ro-bind", "/", "/", "true"], capture_output=True,
                              timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


_REGISTRIES = (("package.json", ("registry.npmjs.org",)),
               ("pyproject.toml", ("pypi.org", "files.pythonhosted.org")),
               ("requirements.txt", ("pypi.org", "files.pythonhosted.org")),
               ("Cargo.toml", ("crates.io", "index.crates.io", "static.crates.io")),
               ("go.mod", ("proxy.golang.org", "sum.golang.org")))


def _sandbox_domains(p):
    """The domains a sandboxed session may reach: the project's list (sampo sandbox allow), else the git remote's host and
    the package registries for the languages the project holds."""
    meta = c.consent_meta(c.read_meta(p)).get("sandbox") or {}  # T-6719: under a state override the project's own allow reads as none
    if meta.get("allow"):
        return list(meta["allow"])
    out = []
    url = c._git(p.root, "remote", "get-url", "origin").strip()
    m = re.search(r"://(?:[^/@]*@)?([^/:]+)|@([^:/]+):", url)
    if m:
        out.append(m.group(1) or m.group(2))
    for f, hosts in _REGISTRIES:
        if os.path.exists(os.path.join(p.root, f)):
            out += [h for h in hosts if h not in out]
    return out


def _worker_tree(p, cwd, tid=None):
    """T-12934 review (coordinator): the worker's writable worktree. Accepted only in a lane shape: the checkout, this
    task's lane <root>.lanes/<task id>, or a worktree under <root>/.claude/worktrees (realpaths). Not decided by
    `git worktree list`: the sandbox can write the git dir that list reads, so a worker could register a worktree
    anywhere. A brief that names another path does not decide it either. Also refused: a folder that holds the
    checkout, the state folder or $HOME. Refused means the worker does not start (fail closed, not run bare)."""
    from sampo import sandbox
    root = os.path.realpath(p.root)
    if not cwd:
        return root
    t = os.path.realpath(cwd)
    shape = t == root or (tid and t == os.path.realpath(os.path.join(root + ".lanes", tid))) \
        or os.path.dirname(t) == os.path.join(root, ".claude", "worktrees")
    if not shape or not os.path.isdir(t):
        raise c.PolicyError(f"the worker's folder {cwd} is not this task's lane or a worktree under .claude/worktrees: "
                            "refused, not run")
    if t != root and sandbox._under(root, t):
        raise c.PolicyError(f"the worker's folder {cwd} holds the checkout: refused, not run")
    for held in (c.state_dir(), os.path.expanduser("~")):
        if sandbox._under(os.path.realpath(held), t):
            raise c.PolicyError(f"the worker's folder {cwd} holds {held}: refused, not run")
    return t


def _sandbox(p, cwd=None, tid=None, scratch=""):
    """T-0975: Claude Code's own sandbox for a headless session: Bash writes only the worker's own worktree (cwd: its
    lane, or the checkout), the cache entries (sandbox.session_caches), its own scratch folder (`scratch`), fm's state and
    the git dir (where a lane's commits land), and reaches only the allowed domains. T-12934 review (adversary): the
    checkout is not writable from a lane, so the lanes beside it are not either. No unsandboxed fallback (fm run refuses
    first when the host has no working sandbox)."""
    from sampo import breaker, sandbox
    git_dir = c._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    own = _worker_tree(p, cwd, tid)
    home = os.path.expanduser("~")
    domains = _sandbox_domains(p)
    host = breaker.router_host()  # T-12934: the local model router (127.0.0.1:8792) stays reachable from inside the sandbox
    # ponytail: Claude Code's allowedDomains names a host, not a port, so a worker reaches every port on the router's host
    # (loopback: every local service); a port rule needs the sandbox's proxy to take host:port, or a unix socket router
    if host and _local_host(host) and host not in domains:  # review: a public endpoint is never opened by an env var
        domains.append(host)
    # T-12934: the project's meta.json sits under state_dir (allowed); denied here, so a worker's Bash cannot turn the
    # sandbox off for the next image by writing the setting (sampo sandbox off/on is the only writer, from outside).
    # Review: nor can it write a consent the user alone gives (trust.json: /fm-trust; plugin-trust.json; risk_off.json)
    # the lane's own git admin folder (index, HEAD: a commit writes them), and no other: git_dir/worktrees is denied whole
    own_admin = []
    if git_dir and own != os.path.realpath(p.root):
        own_admin = [d for d in (os.path.join(git_dir, "worktrees", n) for n in _admin_names(os.path.join(git_dir, "worktrees")))
                     if _admin_of(d) == own]
    denied = _sandbox_denied(p, git_dir, own)
    whole = [own, c.state_dir()] + ([git_dir] if git_dir else []) + own_admin + ([scratch] if scratch else [])
    return {"enabled": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False,
            "network": {"allowedDomains": domains},
            # T-15846: the caches entry by entry, never ~/.cache whole: a folder above a protected place can't be renamed
            "filesystem": {"allowWrite": whole + sandbox.session_caches(home, denied, whole),
                           # T-6374: its claude reads the login and its hooks the window's key; no command it starts does
                           "denyRead": [*sandbox.run_hidden(), os.path.join(c.state_dir(), c.FIX_KEY_FILE)],
                           "denyWrite": denied}}


def _admin_names(folder):
    """The names in a folder, or none when it can't be read."""
    try:
        return os.listdir(folder)
    except OSError:
        return []


RECORDS = {"security-findings.jsonl": "", "findings-deferred.jsonl": "", "secfind.filed.json": "{}", "secfind.stamp": "0"}


def _deny_records(folder):
    """A worker's deny binds only existing files. Keep a concurrent creator's record intact (T-13802)."""
    directory = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for name, initial in RECORDS.items():
            try:
                fd = os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600, dir_fd=directory)
            except FileExistsError:
                pass
            else:
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    f.write(initial)
            info = os.stat(name, dir_fd=directory, follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise c.PolicyError(f"cannot protect {name} for a sandboxed worker")
    finally:
        os.close(directory)


def _admin_of(admin):
    """The worktree path a git admin folder (git_dir/worktrees/NAME) belongs to, from its gitdir file, or None."""
    try:
        with open(os.path.join(admin, "gitdir"), encoding="utf-8") as f:
            return os.path.realpath(os.path.dirname(f.read().strip()))
    except OSError:
        return None


def _has_connector(path):
    """Whether a connectors.json names a connector. One that can't be read counts as one that does."""
    from sampo.connectors import registry
    try:
        return bool(registry._load(path).get("connectors"))
    except registry.ConnectorError:
        return True


def _sandbox_denied(p, git_dir, tree=None):
    """T-12934 review: the files under the allowed paths a sandboxed worker may not write: every project's meta.json (the
    sandbox setting, standing yeses, autonomy) and risk switch, the state that holds a consent or a limit only the
    user sets (trust, plugin trust, the risk switch, the profile, the automations' trust store, the day caps, the PANIC
    stop and the pause stamp), the scripts the parent sampo runs later (the call cards' hooks folder, the session tier's
    backup), and what runs later outside the job: the project's editor/agent settings, hooks and direnv file, and the
    git dir's hooks and config (the job tier's own protected list, sandbox.PROTECTED, GIT_PROTECTED). The project's
    .claude is denied by its settings and hooks only, not whole: a lane's worktrees live under it. A deny-list is a
    stopgap: the narrow allow-list (landlock.state_grants, the worker's verbs run in the parent) is T-13213."""
    from sampo import callcards, sandbox
    from sampo.connectors import gateway, outbox, registry
    st = c.state_dir()
    own = [os.path.join(st, n) for n in ("trust.json", "plugin-trust.json", "repo-hook-trust.json", "risk_off.json",
                                          "profile", "automations", "budget.json", "PANIC", "pause-stamp.json",
                                          # T-14022: what the guard found in a script (an entry forged there waves the script
                                          # through), who typed what, and the key of the fix windows
                                          "guard-scripts.json", "typed", c.FIX_KEY_FILE)]
    own += [sandbox._backup_path(), callcards.hooks_dir()]  # one place names each: a rename follows here
    try:
        own += sandbox.box_folders()  # EDGES3: which containers Sampo removes, and what the next check finds in its image's HOME
    except sandbox.Unavailable as e:
        raise c.PolicyError(f"cannot protect the devcontainer notes for a sandboxed worker: {e}", then="sampo doctor") from e
    versions_dir = os.path.join(st, "instructions")  # K04 (T-14456 review): the instruction versions a worker must not forge
    os.makedirs(versions_dir, exist_ok=True)  # made first: a deny binds a path that is there
    own.append(versions_dir)
    per, waiting = [], []
    try:
        with os.scandir(c.projects_dir()) as dirs:
            projects = sorted(d.path for d in dirs if d.is_symlink() or d.is_dir(follow_symlinks=False))
        folders = list(dict.fromkeys([p.dir] + projects))
        for d in folders:
            _deny_records(d)
            per.extend(os.path.join(d, n) for n in ("meta.json", "risk_off.json", registry.FILE, *RECORDS))
            # connector_call runs in sampo mcp, outside this sandbox: which connectors there are and who may call them is no
            # worker's to write, nor what waits for a person's yes. Those two only where a connector is: without one nothing
            # held can run, and each path here is an argument of the sandbox's one command line
            connected = _has_connector(os.path.join(d, registry.FILE))
            waiting += [(d, gateway.PENDING, "[]"), (d, outbox.FILE, "{}")] if connected else []
        per.extend(os.path.join(d, n) for d, n, _ in waiting)
        # T-14022: a deny binds only what is there, so a missing store is made empty, as the records are. An empty one reads as an
        # absent one: core.trusted, plugins._trust_ledger and _hook_ledger, risk.off (it needs "on"), budget._caps (the
        # defaults), core._pause_stamps, the guard's script cache. PANIC is not made: it stops all work by being there, and
        # that is all a worker that makes it gets
        for n in ("profile", "automations", "typed"):
            os.makedirs(os.path.join(st, n), mode=0o700, exist_ok=True)
        c._fix_key()  # made on its first use, which may be after this
        controls = [(st, n, "") for n in ("trust.json", "plugin-trust.json", "repo-hook-trust.json")] + [
            (st, n, "{}") for n in ("budget.json", "pause-stamp.json", "guard-scripts.json")] + [
            (d, "risk_off.json", "{}") for d in [st] + folders] + [(d, registry.FILE, "{}") for d in folders] + waiting
        for d, n, text in controls:
            if os.path.lexists(os.path.join(d, n)):
                continue
            made = os.path.join(d, f"{n}.{os.getpid()}.{os.urandom(4).hex()}.tmp")
            with os.fdopen(os.open(made, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600), "w") as f:
                f.write(text)
            try:
                os.link(made, os.path.join(d, n))  # whole at once: an empty budget.json would refuse every paid start
            except FileExistsError:
                pass
            finally:
                os.unlink(made)
    except OSError as e:
        raise c.PolicyError("cannot prepare findings records for a sandboxed worker") from e
    # T-12934 review (adversary): what a later session or agent loads as instructions, settings or tools, in the checkout
    # AND in every other worktree of the project (the lanes): a worker in one lane must not plant it for the next session
    # started in another. Claude Code reads CLAUDE.md and CLAUDE.local.md; Sampo's Codex and Gemini engines read
    # AGENTS.md and GEMINI.md; .mcp.json, .envrc (direnv) and .vscode run tools when the folder is opened.
    names = ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "GEMINI.md", ".mcp.json", ".envrc", ".vscode")
    root = os.path.realpath(p.root)
    wt = os.path.realpath(tree or p.root)  # the worker's worktree: the only one it can write (_sandbox)
    later = [os.path.join(p.root, x) for x in names + (".claude/settings.json", ".claude/settings.local.json",
                                                         ".claude/hooks", ".claude/CLAUDE.md", ".claude/agents",
                                                         ".claude/commands", ".claude/skills")]
    later += [os.path.join(wt, x) for x in names] + [os.path.join(wt, ".claude")]  # its own config, whole (coordinator)
    # Other worktrees: one in a folder the worker can write is denied whole, so a file made there after the launch is
    # covered too (a list written at launch would miss it); the checkout itself is not listed (git's .git is in it);
    # every linked worktree's .git pointer is denied (git reads where it leads, and never needs to write it)
    home = os.path.expanduser("~")
    writable = [wt, c.state_dir(), os.path.join(home, ".cache"), os.path.join(home, ".npm")]
    listed = c._git(p.root, "worktree", "list", "--porcelain")
    if not listed.strip():  # T-12934 review (edge, adversary): "" when git failed or timed out; no list is no deny, so refuse
        raise c.PolicyError("git can't list this project's worktrees (it failed or timed out): the worker is refused, not run")
    for t in dict.fromkeys(os.path.realpath(ln[len("worktree "):]) for ln in listed.splitlines()
                           if ln.startswith("worktree ")):
        if t == root:
            continue
        if os.path.isfile(os.path.join(t, ".git")):
            later.append(os.path.join(t, ".git"))
        if t != wt and not sandbox._under(wt, t) and any(sandbox._under(t, w) for w in writable):
            later.append(t)
    # git's admin folders: git_dir/worktrees/NAME holds each worktree's HEAD, index and config.worktree (git reads a
    # config.worktree in it: core.hooksPath there would run hooks). The folder is denied whole, so no entry can be added
    # (a forged or a later worktree included); _sandbox allows back only the lane's own admin folder, and that folder's
    # config.worktree, gitdir and commondir stay denied.
    if git_dir:
        admins = os.path.join(git_dir, "worktrees")
        later.append(admins)
        if wt != root:
            for n in _admin_names(admins):
                d = os.path.join(admins, n)
                if _admin_of(d) == wt:
                    later += [os.path.join(d, x) for x in sandbox.GIT_ENTRY]
    later += [os.path.join(git_dir, x) for x in sandbox.GIT_PROTECTED] if git_dir else []  # "" when git can't say
    if git_dir:  # T-12934 review (adversary): the checkout's per-worktree config, read by the user's git outside the sandbox
        cw = os.path.join(git_dir, "config.worktree")
        try:  # made when missing, as the records are: a deny binds only a file that is there
            os.close(os.open(cw, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600))
        except OSError:
            pass
        later.append(cw)
        later += _refs_denied(p, git_dir, wt != root)
    later += sandbox.session_denies(writable[2:], [wt, c.state_dir(), git_dir])  # T-14216: the caches, less what a job's lose
    return list(dict.fromkeys([c.trust_path()] + own + per + later))


REF_WAIT = 3.0  # seconds a packed ref's lock is waited for: another git holds one for a moment, a dead one for good
GIT_SURE = 30.0  # seconds for a git whose silence would be read as an answer (core._git's own 2 are for a screen)
ASK_AGAIN = 1.0  # seconds before a git that gave no answer is asked a second time
_REFTABLE_SAID = set()  # the repositories whose reftable this process has named


# the next step where a file in the git folder stands in a start's way
_HELD_NEXT = ("see why the file in the brackets can't be written. Remove only a left-over .lock file, and only when no git runs here; "
              "never packed-refs, HEAD or a ref. The run then asks for the start again by itself")


class TrunkUnsure(c.PolicyError):
    """T-13991: where the trunk is can't be told or held right now. The host's or the repository's state, not the task's: a start
    that meets it is busy, and is asked again."""


def _asked(root, *args, ok=(0, 1)):
    """What git says, None where it says no with code 1 (rev-parse --verify: no such ref; symbolic-ref: a detached HEAD; merge-base
    --is-ancestor: it is none). Any other end is no answer, asked a second time and then TrunkUnsure, so that no caller takes a git
    that broke or took too long for a no."""
    for wait in (ASK_AGAIN, None):
        r = c._git(root, *args, timeout=GIT_SURE, proc=True, fresh=True)
        if r.returncode in ok:
            return r.stdout.strip() if r.returncode == 0 else None
        if wait is not None:
            time.sleep(wait)
    said = "it took too long" if r.returncode == 124 else ((r.stderr or "").strip().splitlines() or [f"exit {r.returncode}"])[-1]
    raise TrunkUnsure(f"git gave no answer to {' '.join(args[:4])} ({c.fit(c.plain(said), 160)})", then=f"git -C {shlex.quote(root)} {shlex.join(args)}")  # not a list: the call by its first words, whole in then=


def _main_head(p):
    """(the ref the main checkout stands on, or "" when it is detached; its commit). TrunkUnsure when it names nothing that exists."""
    ref = _asked(p.root, "symbolic-ref", "-q", "HEAD") or ""
    sha = _asked(p.root, "rev-parse", "-q", "--verify", ref or "HEAD^{commit}")
    if sha is None:
        raise TrunkUnsure(f"a worker is not started: the main checkout stands on {ref or 'a commit'} that does not exist",
                          then=f"put the main checkout on a branch that has a commit (git -C {shlex.quote(p.root)} branch lists them); the run "
                               "then asks for the start again by itself")
    return ref, sha


def _loose_ref(p, git_dir, ref):
    """The file of ref, made when the ref stands only in packed-refs (as after git gc), or None when there is no such ref. T-13991's
    review: a deny binds only a file that is there, and a loose file a worker made would win over the packed line. Made as git
    writes a ref: under its lock, with the value read again while the lock is held, so no commit is taken back. TrunkUnsure when
    that can't be done: a worker never starts beside a trunk it could move."""
    path = os.path.join(git_dir, *ref.split("/"))
    if os.path.isfile(path):
        return path
    value = lambda: _asked(p.root, "rev-parse", "-q", "--verify", ref)  # noqa: E731
    if value() is None:
        return None
    lock, until, why = path + ".lock", time.monotonic() + REF_WAIT, ""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        while True:
            try:
                fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o644)
                break
            except FileExistsError:
                if time.monotonic() > until:
                    raise
                time.sleep(0.05)
        moved = False
        try:
            with os.fdopen(fd, "w") as f:
                sha = value() or ""
                f.write(sha + "\n")
            if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", sha):
                why = "git gave no value for it"
            elif not os.path.lexists(path):
                os.rename(lock, path)
                moved = True
        finally:
            if not moved:  # once it is moved, a lock at that name is another git's
                os.unlink(lock)
    except FileExistsError:
        why = f"it stays locked: remove {lock} if no git runs in this repository"
    except OSError as e:
        why = str(e)
    if why or not os.path.isfile(path):
        raise TrunkUnsure(f"a worker is not started: {ref} stands only in packed-refs and could not be held for it ({why or 'it is no plain file'})",
                          then=_HELD_NEXT)
    return path


def _refs_denied(p, git_dir, lane):
    """T-13991: the refs of the shared git folder that a worker's commits never write and that others act on: replacements (git
    reads another object for the one named), tags, what a remote was last seen at, the last commit whose hooks were seen to
    work (greenref), and what was shipped. In a lane the trunk too, packed-refs, which only a ref's removal writes, and the main
    checkout's own HEAD and index: a worker could point that checkout at another branch, or stage what its next commit takes in.
    Another lane's branch stays writable: each is a mount of its own, and a land checks that lane's tip against its review.
    A ref that git packs while the worker runs is held again at the next look (_TrunkWatch). ponytail: a repository with reftable
    has no file for a ref: nothing is held there."""
    from sampo import greenref
    folders = [os.path.join(git_dir, *x.split("/")) for x in ("refs/replace", "refs/tags", "refs/remotes", os.path.dirname(greenref.HOOK_REF))]
    if not git_dir or not os.path.isdir(os.path.join(git_dir, "refs")):
        return []
    if os.path.isdir(os.path.join(git_dir, "reftable")):
        if lane and git_dir not in _REFTABLE_SAID:
            _REFTABLE_SAID.add(git_dir)
            print("fm run: this repository keeps its refs in a reftable, which no file rule can hold: a worker could move the trunk or a "
                  "tag", file=sys.stderr, flush=True)
        return []
    refs, files = ["refs/foreman/shipped", "refs/foreman/shipped-tip"], []
    try:
        for d in folders:  # a deny binds only what is there
            os.makedirs(d, exist_ok=True)
        if lane:
            refs += [_main_head(p)[0], "refs/heads/main", "refs/heads/master"]
            files = [os.path.join(git_dir, x) for x in ("HEAD", "index", "packed-refs")]
            with contextlib.suppress(FileExistsError), os.fdopen(
                    os.open(files[-1], os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644), "w") as f:
                f.write("# pack-refs with: peeled fully-peeled sorted \n")  # as git writes one with no ref in it
    except OSError as e:
        raise TrunkUnsure(f"a worker is not started: the refs of {git_dir} could not be held for it ({e})",
                          then=_HELD_NEXT) from e
    held = [_loose_ref(p, git_dir, ref) for ref in dict.fromkeys(refs) if ref.startswith("refs/")]
    return folders + [f for f in (*held, *files) if f and os.path.isfile(f)]


_SHA = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")


class _TrunkWatch:
    """T-13991: the trunk beside one lane worker. look(), at each turn of the watcher: a ref that git packed (gc --auto after a
    commit) gets its file again, so that the worker's deny binds it, and the lane's commit is noted with what the trunk held a look
    before. moved(), once the worker ended: whether the trunk or the main checkout's HEAD changed in a way this can't explain. It
    finds a mistake, not a worker that hides one: a commit that never was on the lane's branch is not known as the lane's, and a
    land's record is a ledger line that a worker's verbs can write. A person's amend, reset or branch switch reads the same, so
    it is a notice and stops nothing."""

    def __init__(self, p, path, tid, was=None):
        self.p, self.path, self.tid, self.told = p, path, tid, False
        self.git_dir = _asked(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir")
        self.lane_git = _asked(path, "rev-parse", "--absolute-git-dir", ok=(0, 1, 128))  # 128: no checkout of its own
        self.at, self.head, self.start, self.seen = was or (c.now(), *_main_head(p), {})
        self.before = self.start
        self.reftable = os.path.isdir(os.path.join(self.git_dir, "reftable"))
        refs = dict.fromkeys(x for x in (self.head, "refs/heads/main", "refs/heads/master", "refs/foreman/shipped",
                                         "refs/foreman/shipped-tip") if x)
        self.refs = [] if self.reftable else [x for x in refs if _loose_ref(p, self.git_dir, x)]
        if not was:
            self._note()

    def carried(self):
        return [self.at, self.head, self.start, self.seen]

    def _read(self, root, folder, ref):
        """The commit a ref or a HEAD holds, from its file where it has one: a look is made every two seconds."""
        text = ""
        if not self.reftable:
            with contextlib.suppress(OSError, ValueError), open(os.path.join(folder, *ref.split("/")), encoding="ascii") as f:
                text = f.read(400).strip()
        if text.startswith("ref: "):
            return self._read(root, self.git_dir, text[5:].strip())
        return text if _SHA.fullmatch(text) else _asked(root, "rev-parse", "-q", "--verify", ref + "^{commit}")

    def _note(self):
        tip = self._read(self.path, self.lane_git, "HEAD") if self.lane_git else None
        if tip:
            self.seen.setdefault(tip, self.before)
        self.before = self._read(self.p.root, self.git_dir, self.head or "HEAD") or self.before

    def look(self):
        """One turn; it never ends a run: what it could not do is said once and tried again at the next."""
        try:
            for ref in self.refs:
                _loose_ref(self.p, self.git_dir, ref)
            self._note()
        except (c.PolicyError, OSError, subprocess.SubprocessError) as e:
            if not self.told:
                self.told = True
                print(f"fm run: {self.tid}: the trunk could not be held for a moment ({c.fit(c.plain(str(e)), 200)})", file=sys.stderr, flush=True)

    def _between(self, tips, *without):
        return set((_asked(self.p.root, "rev-list", *tips, *("^" + x for x in without)) or "").split()) if tips else set()

    def _landed(self):
        out = set()
        for e in c.ledger_events(self.p, ("lane_landed",), since=self.at):
            d = e.get("data") or {}
            if all(_SHA.fullmatch(str(d.get(k) or "")) for k in ("base", "tip")):
                out |= self._between([d["tip"]], d["base"])
        return out

    def moved(self):
        """None, or {old, new, why, look, back}: what changed, and the commands to look at it and to set it back."""
        name, old = self.head or "HEAD", self.start

        def said(new, why, look, back):
            return {"ref": name, "old": old, "new": new, "why": why, "look": look, "back": back}
        back = f"git update-ref {name} {old}"  # the ref alone: no file of the main checkout is touched
        try:
            now = _asked(self.p.root, "symbolic-ref", "-q", "HEAD") or ""
            if now != self.head:
                return said(now or "a detached commit", f"the main checkout stood on {self.head or 'a detached commit'} and stands on "
                            f"{now or 'a detached commit'} now", "git reflog HEAD", f"git symbolic-ref HEAD {self.head}" if self.head
                            else f"git checkout --detach {old}")
            end = _asked(self.p.root, "rev-parse", "-q", "--verify", name + "^{commit}")
            if end is None:
                return said("nothing", f"{name} is gone", f"git log {old}", back)
            if end == old:
                return None
            if _asked(self.p.root, "merge-base", "--is-ancestor", old, end) is None:
                return said(end, f"{name} no longer holds what it held", f"git log --left-right {old}...{name}", f"{back} {end}")
            self._note()
            # the lane's own line, without what the trunk held a look before the lane had it: a lane takes the trunk in as well
            mine = set().union(*(self._between(["--first-parent", tip], was, old) for tip, was in self.seen.items()))
            if (mine & self._between([end], old)) - self._landed():
                return said(end, f"{name} holds this lane's own work and no land recorded it", f"git log {old}..{name}", f"{back} {end}")
        except (c.PolicyError, OSError, subprocess.SubprocessError) as e:
            return said("unknown", f"{name} could not be checked: {c.fit(c.plain(str(e)), 200)}", f"git log {old}..{name}", back)
        return None


def _trunk_notice(p, tid, path, got):
    """T-13991: what a watch found is said once, kept on the task and written as one ledger event. The mark holds this lane's merge
    (lanes.land_holds), and sampo next and sampo state name it, until it is taken off. Nothing else waits."""
    text = (f"beside lane {tid} {got['why']} (OLD {got['old']}, NEW {got['new']}). Look: {got['look']}. If it is not right: "
            f"{got['back']}. Then sampo task set {tid} trunk_moved= lets the lane merge")
    print(f"fm run: {tid}: {text}. The queue goes on; only this lane's merge waits", file=sys.stderr, flush=True)
    try:
        _mutate_waiting(p, tid, lambda x: x.meta.update(trunk_moved=text), "run_trunk_moved", {"lane": path, **got})
    except (c.LockTimeout, c.PolicyError, subprocess.SubprocessError, OSError) as e:
        print(f"fm run: {tid}: the notice could not be kept on the task ({e})", file=sys.stderr, flush=True)


def _local_host(host):
    """T-12934 review: whether a router host is on this machine or the LAN: a loopback or private address, localhost, or
    a dotless LAN name. A link-local address or the cloud metadata set is not local (T-14387), and neither is a public
    host (openrouter.ai): ANTHROPIC_BASE_URL alone doesn't open it to a sandboxed worker; sampo sandbox allow names it on
    purpose."""
    import ipaddress
    import socket
    import unicodedata
    from sampo import models
    # T-14387 adversary review: the spelling the URL's IDNA host takes (fullwidth digits and dots, an ideographic full
    # stop as a dot), as models._link_local reads it
    h = unicodedata.normalize("NFKC", str(host or "")).replace("。", ".").strip("[]").lower()
    if h in ("localhost", "localhost.localdomain"):
        return True
    if h[:1].isdigit() and re.fullmatch(r"[0-9a-fx.]+", h):
        # T-14387 review: a dot-free, hex or octal IPv4 spelling (134744072, 0x08080808, 010.010.010.010) is the address
        # the resolver reads from it, judged as that address; a numeric spelling it can't read is refused, never a name
        try:
            ip = ipaddress.IPv4Address(socket.inet_aton(h))
        except (OSError, ValueError):
            return False
    else:
        try:
            ip = ipaddress.ip_address(h.split("%")[0])  # a zone id (fe80::1%eth0) is judged by its address
        except ValueError:
            if not h:
                return False
            if ":" in h or ("." in h and not h.endswith((".local", ".lan", ".home.arpa"))):
                return False  # a .ts.net or public name is not local: Funnel publishes it publicly
            # a dot-free or LAN-suffixed name is local only if it doesn't resolve to the metadata set (a cloud's metadata
            # alias answers with 169.254.169.254). The two well-known aliases are refused with no lookup; a lookup that
            # times out is let through, as models._link_local does (RESOLVE_TIMEOUT), so the aliases stay refused
            # when DNS is down
            if h in ("metadata", "instance-data") or models._link_local(h):
                return False
            return True
    # T-12934 review: an IPv4-mapped IPv6 literal (::ffff:8.8.8.8) is judged as the IPv4 address it carries (some Python
    # versions call the whole ::ffff:0:0/96 range private, which would let a public address in)
    ip = getattr(ip, "ipv4_mapped", None) or ip
    # T-14387 review: the cloud metadata set is refused before the local test, as models._link_local does: link-local
    # (169.254/16, fe80::/10) and the AWS, Alibaba and Azure metadata addresses, which fd00:ec2::254 and the CGNAT range
    # would otherwise pass as private
    metadata = ("169.254.0.0/16", "fe80::/10", "fd00:ec2::254/128", "100.100.100.200/32", "168.63.129.16/32")
    if any(ip in ipaddress.ip_network(n) for n in metadata):
        return False
    # 100.64/10 (CGNAT, Tailscale's addresses) is not is_private to Python, but it is never a public host
    return ip.is_loopback or ip.is_private or (ip.version == 4 and ip in ipaddress.ip_network("100.64.0.0/10"))


# The options of `sampo sandbox` that open more than the sandbox does by itself. Given with `on` they would be the project's
# setting, which is the user's to widen, as `sampo sandbox allow` is (fmguard.USER_ONLY_FM); with `run` they hold for that one
# job. Every option of the verb is in one of the two (test_guard_sampo.SandboxOff)
SANDBOX_WIDENS = ("net", "allow", "write", "root", "image")
SANDBOX_KEEPS = ("session", "checks", "json", "project")


def _sandbox_widened(args):
    """The options of a `sampo sandbox on` that would widen the stored setting, as typed."""
    return ["--" + name for name in SANDBOX_WIDENS if getattr(args, name, None) not in (None, "off", [])]


def cmd_sandbox(args):
    """sampo sandbox [on|off|allow DOMAIN…|show]: fm run's sandbox as a project setting (T-1086)."""
    from sampo import cli
    if args.action == "on" and (wide := _sandbox_widened(args)):
        from sampo import hitl
        p = cli.resolve(args, create=False)  # only reads: a refused call sets no project up
        if why := hitl.agent_session(p) or ("" if sys.stdin and sys.stdin.isatty() else "no person at a terminal"):
            raise c.PolicyError(f"sampo sandbox on {' '.join(wide)}: refused: it opens the project's sandbox further, which the user "
                                f"decides ({why}). The user types it in a terminal of their own; sampo sandbox on without "
                                "it is open, and so is sampo sandbox run with options for one job", then="sampo sandbox on")
    p = cli.resolve(args)
    s = dict(c.consent_meta(c.read_meta(p)).get("sandbox") or {})
    checks = args.action in ("on", "off") and getattr(args, "checks", False)
    if checks:  # T-10595: the project's checks in its own devcontainer image
        from sampo import sandbox
        s["checks"] = args.action == "on"
        plan = None
        if s["checks"]:  # refused with no image to run them in: every check would fail at once
            try:
                plan = sandbox.box_plan(c.main_worktree(p.root) or p.root)
            except sandbox.Unavailable as e:
                raise cli.UsageError(f"sampo sandbox on --checks: {e}")
            if plan is None:
                raise cli.UsageError("sampo sandbox on --checks: the main checkout has no .devcontainer/devcontainer.json")
        s["checks_net"] = s["checks"] and getattr(args, "net", "off") == "on"
    elif args.action in ("on", "off"):
        s["on"] = args.action == "on"
    elif args.action == "allow":
        if not args.domains:
            raise cli.UsageError("sampo sandbox allow needs a domain")
        s["allow"] = sorted(set(s.get("allow") or _sandbox_domains(p)) | set(args.domains))
    if args.action != "show":
        try:
            c.update_meta(p, sandbox=s)
        except OSError as e:  # T-12934 review: a sandbox's denied write to meta.json fails at the rename (EROFS, EBUSY), not EACCES
            if e.errno not in (errno.EACCES, errno.EPERM, errno.EROFS, errno.EBUSY):
                raise
            raise c.PolicyError("sampo sandbox: refused: the setting is the user's, written from outside the run (a "
                                "sandboxed worker, or a read-only state folder)")
    if checks:
        cli.out(args, {"checks": s["checks"], "net": s["checks_net"]},
                f"This project's checks run in {plan['image']}, the network {'on' if s['checks_net'] else 'off'}. Sampo's own verbs stay "
                "on this machine; git sees no repository in a lane's image." if s["checks"] else
                "This project's checks run on this machine.")
        return
    on = s.get("on")  # T-12934: None = no setting: on for an unattended run (the default), off for an attended one
    word = "on for unattended runs, off for attended (default)" if on is None else ("on" if on else "off")
    note = (" A run already going keeps the setting it read at its first worker: restart the run to apply this."
            if args.action in ("on", "off") else "")  # T-12934 review (operator): the setting is read once per run
    cli.out(args, {"on": on, "domains": _sandbox_domains(p), "available": _sandbox_available()},
              f"fm run sandbox: {word} ({', '.join(_sandbox_domains(p)) or 'no network'}); this host "
              f"{'can' if _sandbox_available() else 'cannot'} run it.{note}")


def _new_lane(p, tid):
    """fm lane new TID --json, retried while the state lock is busy (a hundred lanes and their builders share it).
    T-9085: SAMPO_LANE_MEM_WAIT=0 makes it refuse at once on a memory-short host (lane new otherwise waits up to 600 s,
    as long as _fm's own timeout): the runner's pool asks again, as it does for load. T-9085 review r5: the runner never
    blocks its loop on memory; a refused start is its wait, deferred to a later pass (_run_pool's start), named there as
    'memory short'."""
    for i in range(4):
        made = _fm(p.root, "lane", "new", tid, "--json", env={"SAMPO_LANE_MEM_WAIT": "0"})
        if not made.returncode or "lock busy" not in made.stderr or i == 3:
            return made
        time.sleep(1 + i)


def lane_refused_for_host(stderr):
    """T-9085: a `lane new` refusal that is the host's state (load or memory: _lift's 'no new lane until …'), not the
    task's: the task keeps its place and the pool asks again. The old test matched 'until it eases', a text no gate wrote."""
    return "no new lane until" in (stderr or "")


LANE_START_HANG_S = 900  # T-6410: a lane start still out after this long is named (a silent 33-minute wait was read as a hang)


def _overdue_starts(since, starting, now, limit=None):
    """T-6410: the briefs of the lane starts in `starting` (future -> (brief, kept lane)) that are still running `limit` seconds
    after they were submitted (since: future -> monotonic time). A finished start is never overdue."""
    limit = LANE_START_HANG_S if limit is None else limit
    return [sb for fut, (sb, _kept) in starting.items() if not fut.done() and now - since.get(fut, now) > limit]


LANE_START_RUN_S = 120.0  # T-7244: the runner's own lane start, before the session: minutes under load, not the hook's 10 s
BUSY_STARTS_MAX = 3  # T-7244: lane starts of one task that time out or meet a busy lock in a run before it waits out the run
START_WORKERS_MAX = 32  # T-12441: the most lane starts a run may run at once, whatever the env says


def _start_workers(raw):
    """T-12441: SAMPO_START_WORKERS, the lane starts a run runs at once (each is a lane new and a lane start, 40-60 s at
    load). A value that is not a positive whole number is ignored: the 6 default stands. A value above START_WORKERS_MAX
    is clamped to it, so the start pool stays bounded (the import never fails on any text)."""
    try:
        n = int(raw)
    except (TypeError, ValueError):
        return 6
    return min(n, START_WORKERS_MAX) if n > 0 else 6


START_WORKERS = _start_workers(c.env_get("SAMPO_START_WORKERS"))  # T-12441: its FOREMAN_ twin too — mirror_env moved the SAMPO_ name when the import above loaded core
_START_WORDS_LOCK = threading.Lock()  # T-12441: the lane start words file, written by the start pool's threads one at a time


def _start_in_lane(p, tid, path):
    """T-7244: `sampo lane start TID` run by the runner in the task's lane before its session, as the lane's own
    pre-claim (session lane-TID), so the session's first call finds the start recorded and never runs its own (the
    hook's child is capped at 10 s and timed out under load, wasting the session). Returns (kind, why): ("", "") when
    started (its words kept for the session's first call, as SubagentStart keeps them); ("refused", why) when a gate
    refused it (lanes.start recorded start_refused); ("busy", why) when it timed out, met a busy lock or could not run:
    the host's state, not the task's."""
    from sampo import hooks
    if _held(p):
        return "busy", c.PAUSED if c.panicked() else c.PAUSED_PROJECT
    try:
        proc = subprocess.Popen([sys.executable, FM_BIN, "lane", "start", tid], cwd=path, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace",
                                start_new_session=True,
                                env=c.env_without_sessions(os.environ, FOREMAN_SESSION_ID=f"lane-{tid}",
                                                           SAMPO_LANE_CHILD="1"))  # T-11858: the lead's shell ids stay out
    except OSError as e:
        return "busy", f"could not run: {e}"
    try:
        out, err = proc.communicate(timeout=LANE_START_RUN_S)
    except subprocess.TimeoutExpired:
        c.kill_group(proc, 15)  # TERM first: git removes its index.lock on TERM, not on KILL
        try:
            proc.communicate(timeout=hooks.LANE_START_GRACE_S)
        except subprocess.TimeoutExpired:
            c.kill_group(proc)
            try:  # T-15002: a grandchild that left the group can hold the pipes open: bounded, never a hang
                proc.communicate(timeout=hooks.LANE_START_GRACE_S)
            except subprocess.TimeoutExpired:
                pass
            hooks._locks_left_by_kill(path)
        return "busy", f"did not finish in {LANE_START_RUN_S:g} s"
    b = c.find_brief(p, tid)
    if proc.returncode == 0 or (b is not None and b.meta.get("lane_started")):
        words = c.plain_lines((out or "").strip())
        if words:  # T-12441: the starts run on a pool: its words file is read and written one call at a time
            with _START_WORDS_LOCK:
                hooks._start_words(p, c.git_root(path) or path,
                                   f"Sampo started your lane for {tid} (you run no start call):\n{words}")
        return "", ""
    refused = c.plain(str((b.meta.get("start_refused") if b is not None else "") or ""))  # review: gate text is data
    if refused:
        return "refused", refused
    from sampo import lanes as slanes  # T-7331: a refusal whose record never landed names itself on stderr
    for ln in (err or "").splitlines():
        if ln.startswith(slanes.START_REFUSED_MARK):
            return "refused", c.plain(ln[len(slanes.START_REFUSED_MARK):].strip())
    last = (c.plain((err or out or "").strip()).splitlines() or [""])[-1] if (err or out or "").strip() else ""
    return "busy", c.fit(last, 300) if last else f"exit {proc.returncode}"


class StartFatal(RuntimeError):
    """T-12441: a start error that is not one task's (the claude binary itself is missing): the run stops on it, as before."""


def _missing_file(e):
    """The UsageError a FileNotFoundError under the run stops it with (T-12716). "claude isn't on PATH" only when the
    missing file is the claude binary; any other names its path, and its traceback goes to stderr (the run's log): a
    file gone under the pool once read as claude missing, and the run sat dead 1.6 h with nothing naming the file."""
    from sampo import cli
    if os.path.basename(str(e.filename or "")) == "claude":
        return cli.UsageError("claude isn't on PATH")
    import traceback
    traceback.print_exception(type(e), e, e.__traceback__, file=sys.stderr)
    return cli.UsageError(f"the run stops: a file it needed is gone: {e.filename or '(no name)'} ({e.strerror or e})")


def _worker_holds(b):
    """The queue worker can outlive its runner. builder_proc alone can refer to a live lead."""
    from sampo import bus
    return bool(b.meta.get("worker_proc") and bus.proc_state(b.meta["worker_proc"]) in ("alive", "unknown"))


def _assigned_path(b):
    return b.meta.get("lane") or b.meta.get("run_kept")


def _owns_retained(p, b, path):
    """An old run can lose its lane field. Confirm that checkout belongs to this task before using it."""
    if not path or _assigned_path(b) != path:
        return False
    from sampo import lanes
    # A retained path can survive a branch switch or an interrupted git operation. These checks
    # also run under the dispatch lock, so read the worktree records directly, without starting git.
    if c._gitfile_main(path) != os.path.realpath(p.root) or lanes._mid_operation(path):
        return False
    branch = b.meta.get("lane_branch")
    if not b.meta.get("lane"):
        if os.path.basename(path) != b.id:
            return False
        branch = f"foreman/{b.id}"
    try:
        admin = lanes._admin_dir(path)
        head = os.path.join(admin, "HEAD")
        if not admin or not os.path.isfile(head):
            return False
        with open(head, encoding="utf-8") as f:
            ref = f.read(4096).strip()
    except (OSError, ValueError):
        return False
    # Older shared lanes have no per-member branch, but must still be attached.
    return ref == f"ref: refs/heads/{branch}" if branch else ref.startswith("ref: refs/heads/")


def _claim_lane(p, tid, path, *, retained=False):
    """T-12441: the run's claim on a lane, taken under the project lock in one step with the check: the lane is not held by
    a pilot's or a claude's claim on its brief (pilotsig.held), nor by any brief that names it (_held_paths). Then the brief
    reads held (claude_starting, as a pilot's own start does before its spawn) under this run's token, so a lane pilot
    passes the lane by until the claim is released (_release_claim). Returns (token, kind, why): (token, "", "") when
    taken; (None, "held", why) when the lane is held; (None, "busy", why) when the project lock is busy."""
    from sampo import lanes, pilotsig
    token = uuid.uuid4().hex
    try:
        with c.lock(p.dir, timeout=5.0):
            b = c.find_brief(p, tid)
            if b is None:
                return None, "busy", "its brief is gone"
            if retained and not lanes.resume_within_cap(b):
                return None, "held", "the retained lane has used its resume budget"
            if retained and not _owns_retained(p, b, path):
                return None, "held", "the retained checkout changed or has an unfinished git operation"
            if _worker_holds(b) or pilotsig.held(b) or path in _held_paths(p, frozenset()):
                return None, "held", "a pilot or a claude holds the lane"
            # held() said a claude_pid left here is dead (or absent): it is dropped with the claim, so the claim reads held
            # (claude_starting) whatever pid the brief carried before (T-12441 review round 3: a dead pid made held() False)
            b.meta.pop("claude_pid", None)
            b.meta["claude_starting"] = str(int(time.time()))
            b.meta.pop("run_retier", None)
            b.meta["run_claim"] = token
            c.save_brief(p, b)
    except c.LockTimeout:
        return None, "busy", "the project lock is busy"
    return token, "", ""


def _release_claim(p, tid, token):
    """T-12441: the run's claim comes off once its session is spawned, or when the start is done without one: only while it
    is still this token's. A claim left behind reads held for pilotsig.VERB_WALL_S, so the release is tried again."""
    from sampo import pilotsig
    if not token:
        return
    for _ in range(3):
        try:
            with c.lock(p.dir, timeout=10.0):
                b = c.find_brief(p, tid)
                if b is None or b.meta.get("run_claim") != token:
                    return
                b.meta.pop("run_claim", None)
                b.meta.pop("run_retier", None)
                b.meta.pop("claude_starting", None)
                c.save_brief(p, b)
            return
        except c.LockTimeout:
            continue
    print(f"fm run: {tid}: its lane claim could not be released; it reads held for {pilotsig.VERB_WALL_S // 3600} h",
          file=sys.stderr, flush=True)


def _focused_tier(p, before, current, token):
    """Refresh progress on a retained claim or apply its recorded resize before building the command."""
    if not token or not current or current.meta.get("run_claim") != token:
        return before
    if before.tier == current.tier:
        # A timed-out worker's final checks can be recorded after its resume was queued.
        # Refresh the prompt only for the very same work and assignment. Keep the strict
        # locked check after command construction and the independent checks at landing.
        path = before.meta.get("run_kept")
        if (path and path == current.meta.get("lane") == current.meta.get("run_kept")
                and before.id == current.id and before.status == current.status and current.status in ("planned", "active")
                and all(before.meta.get(k) == current.meta.get(k) for k in
                        ("lane", "lane_branch", "lane_started", "worker_proc", "resume_why", "resume_timeout", "resume_exit",
                         *RETURN_RECEIPT))
                and _same_contract(before, current, refresh_progress=True)):
            return current
        return before
    if current.tier not in LANE_TIERS:
        return before
    if current.meta.get("run_retier") != f"{token}:{before.tier}:{current.tier}":
        return before
    updated = before.copy()
    updated.meta["tier"] = current.tier
    if (c.tier_rank(updated.tier) > c.tier_rank(before.tier)
            and c.plan_gaps(updated, c.effective_autonomy(p), p.root)):
        return before  # the stronger gates must be met before this worker can run
    return updated


def _claim_contested(p, b, token, kept=None):
    """T-12441: a lane whose start the run claimed is taken once the claim is no longer the run's, or once a pilot or a
    claude holds its brief. The run's own claim is no hold on its own spawn, so only the pilot and claude claims are read."""
    from sampo import lanes, pilotsig
    # The pilot hand-back can change which budget applies between the scan and dispatch.
    if kept and (not _owns_retained(p, b, kept) or not lanes.resume_within_cap(b)):  # T-13921: the branch and operation too
        return True
    if b.meta.get("run_claim") != token or _worker_holds(b) or pilotsig.lead_holds(b):
        return True
    if str(b.meta.get("pilot_pid")) != str(os.getpid()) and pilotsig._claimed_alive(b, "pilot"):
        return True
    return pilotsig._claimed_alive(b, "claude")


def _checked_start(p, b, kept, busy):
    """TREE 2.2 (d): _lane_start_work once b has its check. With the setting checks.writer on, a separate agent writes it first
    (checkwriter.before_builder: minutes, so on the start pool), and the same tuple says so: kind "checked" when the task now
    has it and is picked afresh, "refused" or "busy" when it has none. Off, the default, this is one setting read."""
    from sampo import checkwriter
    try:
        kind, why = checkwriter.before_builder(p, b, kept)
    except Exception as e:  # noqa: BLE001 - as _lane_start_work: one start's failure is its own
        kind, why = "busy", f"{type(e).__name__}: {str(e)[:200]}"
    return (None, kept, kind, why, None) if kind else _lane_start_work(p, b, kept, busy)


def _lane_start_work(p, b, kept, busy):
    """T-12441: the slow half of one worker's start, run on the run's start pool (START_WORKERS at once): the lane (lane
    new, unless kept), its check and claim (_claim_lane), and its lane start. The run's own state is written on its thread
    (finish in _run_pool). busy(path, tid): whether the run's own live or merging lanes hold the path, read as a
    lock-protected snapshot at the moment this start runs, not when it was queued. Returns (made, path, kind, why, token):
    kind "held" for a held lane, "busy" for a failure (made is None when the worker's own exception), "" when started;
    token is the run's claim on the lane (finish releases it). It never raises: a failure is this start's own."""
    made, path, token = None, kept, None
    secs = {}  # T-14062: each phase's seconds, logged once per start (the lane start's own time is what the run waits on)
    try:
        # The executor can dequeue a start much later than its admission pass.
        from sampo import lanes
        if reason := lanes.queue_pressure(p):
            return None, kept, "pressure", reason, None
        if not kept:
            t0 = time.monotonic()
            made = _new_lane(p, b.id)
            secs["new"] = round(time.monotonic() - t0, 2)
            if made.returncode:
                return made, None, "", "", None
            path = json.loads(made.stdout)["path"]
        if busy(path, b.id) or (kept and not _owns_retained(p, b, path)):
            return made, path, "held", "", None
        t0 = time.monotonic()
        token, kind, why = _claim_lane(p, b.id, path, retained=bool(kept))
        secs["claim"] = round(time.monotonic() - t0, 2)
        if token is None:
            return made, path, kind, why, None
        if kept and b.meta.get("lane_started"):  # T-7244: the runner starts the lane, not the session's 10 s hook
            return made, path, "", "", token
        t0 = time.monotonic()
        kind, why = _start_in_lane(p, b.id, path)
        secs["start"] = round(time.monotonic() - t0, 2)
        return made, path, kind, why, token
    except Exception as e:  # noqa: BLE001 - one start's failure is its own: the others go on
        return made, path, "busy", f"{type(e).__name__}: {str(e)[:200]}", token
    finally:
        if secs:  # T-14062 review: a timing row is best-effort; a busy ledger or an OSError must not replace the result
            with contextlib.suppress(Exception):
                c.log_event(p, "lane_start_phases", task=b.id, data=secs, wait=False)


PILOT_SWEEP_EVERY_S = 600  # T-7311: the run's pass looks for a lane awaiting review this often, and starts a sweep for one
_UNSAVED_SWEEPS = {}  # T-9729: per-project fallback while the stamp cannot be written


@functools.lru_cache(maxsize=128)
def _warn_overdue_sweep(lock, heartbeat, budget):
    """Warn once for the same project's missed deadline while this runner polls."""
    label = os.path.join(os.path.basename(os.path.dirname(lock)), ".lock")
    print(f"sampo: lane pilot sweep overdue after its {budget:g} s progress deadline, "
          f"waiting for the owner to release {label}", file=sys.stderr, flush=True)


@functools.lru_cache(maxsize=128)
def _warn_held_sweep(lock, heartbeat):
    """A new project or a later failed attempt deserves its own warning."""
    print("sampo: automatic pilot sweeps held after 3 stalls without a review. "
          "Inspect pilot-sweep.log and run sampo lane pilot --all after repair.", file=sys.stderr, flush=True)


def _pilot_sweep_tick(p, main, now=None):
    """T-7311: the run's pass starts one detached pilot sweep (train._start_pilot_sweep, its own lock) when a returned lane
    awaits review (lanepilot._awaiting), so a settle or a review never waits for the next land's end. The stamp file is the
    rate limit: the list is read at most once per PILOT_SWEEP_EVERY_S, awaiting or not. True when a sweep started."""
    from sampo import blocked, lanepilot, train
    now = time.time() if now is None else now
    if os.path.isdir(os.path.join(p.dir, "builder-returns")):
        from sampo import hooks
        hooks._drain_returns(p)  # each regular poll before the slower review sweep
    stamp = os.path.join(p.dir, "pilot-sweep.tick")
    missed = _UNSAVED_SWEEPS.get(stamp)
    if missed is not None:
        if 0 <= now - missed < PILOT_SWEEP_EVERY_S:
            return False
        _UNSAVED_SWEEPS.pop(stamp, None)
    try:
        with open(stamp) as f:
            last = float(f.read().strip() or 0)
    except (OSError, ValueError):
        last = 0.0
    if 0 <= now - last < PILOT_SWEEP_EVERY_S:  # T-8408: a stamp in the future (a clock stepped back) is not a recent sweep
        return False
    try:
        c.write_atomic(stamp, f"{now}\n", durable=False)  # Rounding up looks like a clock rollback on the next tick.
    except OSError:
        _UNSAVED_SWEEPS[stamp] = now
    # T-12532: the lock owner has its own monotonic timeout. Report an overdue
    # heartbeat from this lock tenure without racing a new owner or redoing its scan.
    lock = os.path.join(p.dir, lanepilot.SWEEP_DIR, ".lock")
    held = c.lock_held(lock)
    status = lanepilot._sweep_status(p)
    if held:
        at, budget = status.get("at"), status.get("budget")
        if (status.get("phase") == "active" and type(at) in (float, int) and type(budget) in (float, int)
                and 0 < budget < 1e6 and 0 < at < now - budget):
            with contextlib.suppress(OSError):
                if at >= os.stat(lock, follow_symlinks=False).st_mtime:
                    _warn_overdue_sweep(lock, at, budget)
        return False
    if lanepilot._empty_stalls(status) >= 3:
        at = status.get("at")
        _warn_held_sweep(lock, at if type(at) in (int, float) and 0 < at < 1e12 else None)
    elif (due := lanepilot._awaiting(p, main)) and train._start_pilot_sweep(p) is True:
        _FINISH_DUE[p.dir] = (time.monotonic(), dict(due))  # T-8883: the sweep's lanes come before new tasks
        return True  # the real sweep owns its blocked-task pass
    if not c.lock_held(lock):
        blocked.release_waits(p)  # even with no returned lanes, an open blocker may have landed
    return False


_FINISH_DUE = {}  # T-8883: project dir -> (when this run started a review sweep, {task: tip} of the lanes it took on)
FINISH_START_S = 60  # T-8883: a sweep just started may not hold its lock yet: its lanes count for this long without it


def _sweep_soon(p):
    """T-8883: a return was just stamped: the next pass looks for lanes to review at once, not at the next ten-minute look."""
    stamp = os.path.join(p.dir, "pilot-sweep.tick")
    _UNSAVED_SWEEPS.pop(stamp, None)
    with contextlib.suppress(OSError):
        os.unlink(stamp)


def _finish_work(p, own=()):
    """T-8883: the tasks whose finish work runs now, sorted: a lane under a live review or fix pilot, and one a running
    review sweep has taken on and not judged yet. Each takes a slot before a new task does (_run_pool). Only work really
    under way counts: a sweep or pilot that died frees its slots at once, so nothing idles behind a lane nobody works on.
    own: the lanes this run merges itself, which hold no slot (T-3135)."""
    from sampo import lanepilot, pilotsig
    at, due = _FINISH_DUE.get(p.dir) or (0.0, {})
    if due and time.monotonic() - at > FINISH_START_S and not c.lock_held(
            os.path.join(p.dir, lanepilot.SWEEP_DIR, ".lock")):
        _FINISH_DUE.pop(p.dir, None)
        due = {}
    busy = []
    for b in c.load_briefs(p):
        if b.id in own or b.status in c.CLOSED:
            continue
        m = b.meta
        tip = due.get(b.id)
        if (m.get("pilot_pid") and not pilotsig.lead_holds(b) and pilotsig.held(b)) or (
                tip and tip not in (m.get("reviewed_tip"), m.get("pilot_tip"), m.get("pilot_done_tip"))):
            busy.append(b.id)
    return sorted(busy)


def _finish_slots(p, room, every, own=()):
    """T-8883: (the slots of `room` finish work takes, its tasks). At most the review cap, and one slot stays for an
    urgent planned task that waits on nothing: a red trunk's fix never waits for a review."""
    from sampo import pilotsig
    if room <= 0:
        return 0, []
    work = _finish_work(p, own)
    n = min(len(work), pilotsig.review_cap(), room)
    if n and n >= room:
        by_id = {b.id: b for b in every}
        if any(b.priority == "urgent" and b.status == "planned" and not c.open_deps(b, by_id) for b in every):
            n = room - 1
    return n, work


def _lead_paths(briefs):
    """A reservation covers every member sharing the lane, even if its owner is skipped."""
    from sampo import pilotsig
    return {path for b in briefs if pilotsig.lead_holds(b) and (path := _assigned_path(b))}


def _held_paths(p, live_paths, skip=()):
    """T-9797: the lane paths a worker or a pilot round holds: the live workers' own paths, and the lane (or run_kept) of
    each brief whose pilot round is held (pilotsig.held). One worker per path: a second one there would share the index,
    the commits and the pilot's fix rounds with the first (T-5379, T-7852 and T-7914 were resumed in one lane at once).
    T-12441: skip names briefs whose own claim is no hold on their lane (the task being finished by the run)."""
    from sampo import pilotsig
    held = set(live_paths)
    for b in c.load_briefs(p):
        if b.id in skip:
            continue
        if not (b.meta.get("lane") or b.meta.get("run_kept")):
            continue
        if _worker_holds(b) or pilotsig.held(b):
            held.update(b.meta[k] for k in ("lane", "run_kept") if b.meta.get(k))
    return held


def _on_trunk(p, b):
    """T-7369: an open task whose lane already landed (merged into trunk; train.py's leftover close finds it): it waits for
    that close and is never resumed or started as builder work. The landing is the lane_stop merged stamp (a fresh lane's
    reset clears it) with its tip on trunk: the lane's own branch tip, or the reviewed tip once fm lane rm has taken the lane
    and its merged branch away. A git that cannot answer keeps the task out (fail closed)."""
    from sampo import lanes as slanes
    if b.status in c.CLOSED:
        return False
    merged = slanes._stop(b)[0] == "merged"
    reviewed = str(b.meta.get("reviewed_tip") or "")
    if not merged and not reviewed:
        # A batch can contain this exact return even when the builder never got a
        # review. Keep it for individual verification instead of redoing its work.
        if not c.full_sha(b.meta.get("returned_tip")) or not b.meta.get("lane"):
            return False
        setting = os.path.join(p.dir, "run.integration-branch")
        if not os.path.lexists(setting):
            return False
        main = c.main_worktree(p.root) or p.root
        head = c._git_head(main)
        try:
            found = slanes._nested_return(main, b, head) if head else None
        except c.PolicyError:
            return False  # an unavailable diagnostic leaves normal recovery in force
        if not found:
            return False
        branch = slanes._integration_branch(setting)
        if not branch or not slanes._SAFE_BRANCH.fullmatch(branch):
            return False
        return (slanes._integration_head(main, "refs/heads/" + branch) == head
                and slanes._nested_standing(main, head, found) is not False)
    root = c.main_worktree(p.root) or p.root
    got = c._git(root, "rev-parse", "--verify", "-q", f"{b.meta.get('lane_branch') or 'foreman/' + b.id}^{{commit}}",
                 timeout=10, proc=True)
    if got.returncode in (124, 127):
        return True  # git timed out or could not run: no answer keeps the task out (fail closed), as the merge-base check does
    tip = got.stdout.strip() if got.returncode == 0 else ""  # 1 or 128: the branch is gone, not git's failure
    if not merged and tip != reviewed:
        return False  # T-5861: a stacked lane's merge carried the reviewed tip to trunk (no stop of its own)
    sha = tip or reviewed
    if not sha:
        return merged  # the lane and its branch are gone: the merged stop is the record that the work is on trunk
    r = c._git(root, "merge-base", "--is-ancestor", sha, "HEAD", proc=True, timeout=10).returncode
    return r == 0 or r in (124, 127)  # 124/127: git timed out or could not run; no answer is no reason to start the task


def _recovery_candidates(p, briefs, logged):
    """Only an existing lane or retained checkout can be resumed. A bulk answer can only defer a pick.
    Recheck every other tip individually, including deleted branches and any failed snapshot."""
    from sampo import lanes as slanes, pilotsig
    candidates = []
    for b in briefs:
        lane = _assigned_path(b)
        if not lane or not os.path.isdir(lane) or pilotsig.lead_holds(b):  # T-13921 residual: a lead's claim is the owner
            continue
        # run_kept and old session headers can outlive a lane or name a batch sibling's checkout.
        retained = b.meta.get("run_kept") or logged.get(b.id)
        candidates.append((b, retained if _owns_retained(p, b, retained) else None))
    merged = {}
    if sum(b.status not in c.CLOSED and bool(b.meta.get("reviewed_tip") or slanes._stop(b)[0] == "merged")
           for b, _ in candidates) >= 16:
        main = c.main_worktree(p.root) or p.root
        refs = c._git(main, "for-each-ref", "--merged=HEAD", "--format=%(refname) %(objectname)", "refs/heads/",
                      timeout=10, proc=True)
        if not refs.returncode and not refs.stderr:
            for line in refs.stdout.splitlines():
                ref, _, tip = line.partition(" ")
                if c.full_sha(tip):
                    merged[ref] = tip
    for b, path in candidates:
        if merged and b.status not in c.CLOSED:
            ref = b.meta.get("lane_branch") or "foreman/" + b.id
            tip = merged.get(ref if ref.startswith("refs/heads/") else "refs/heads/" + ref)
            if tip and (tip == b.meta.get("reviewed_tip") or slanes._stop(b)[0] == "merged"):
                continue
        if not _worker_holds(b) and not _awaiting_parent(b) and not _on_trunk(p, b):
            yield b, path


def replan_rework(p, b, reason, cause, *, mode="replan"):
    """T-7043: use the existing deduped ladder. Never reopen closed work to replan it."""
    from sampo import cli, pilotsig
    why = _resume_line(f"{reason}. {c.fit(c.plain(c.redact(cause)), 220)}")

    def block(x):
        if x.status in c.CLOSED or x.meta != b.meta or _worker_holds(x) or pilotsig.held(x):
            raise c.PolicyError(f"{x.id}: lane changed or held, left alone")
        x.meta.update(status="blocked", resume_why=why, rework_route=mode)
        x.meta.pop("exit_state", None)  # T-12815: the hold is spent: once re-planned, the lane is built again
        x.append_log(f"blocked: {mode}: {why}")
    held, _ = cli.mutate(p, b.id, block, "task_block", {"reason": why, "route": mode})
    return _ladder(p, held, why) if os.path.isdir(held.meta.get("lane") or "") else None


def _kept_lanes(p, skip):
    """T-6442: (brief, lane path) for each open task an earlier fm run left in its lane with work (run_kept on the brief),
    still under the recovery cap: the pool resumes these in the same worktree before it starts new tasks. T-6444: a lane
    kept before run_kept existed is found by the run's own session log header (`== time TID (lane PATH) exit None`).
    T-7369: a lane already on trunk is not taken back: the land's close retry closes it. A lock timeout
    adds just that lane to skip, so a partial take-back cannot launch as fresh work this run."""
    from sampo import lanes as slanes
    logged = {}
    try:
        with open(os.path.join(c.state_dir(), "logs", f"run-{p.slug}.log"), "rb") as f:
            f.seek(max(0, os.fstat(f.fileno()).st_size - (4 << 20)))  # the recent sessions only: the log only grows
            for m in re.finditer(rb"^== \S+ (T-\d+) \(lane (.+?)\) exit None$", f.read(), re.M):
                logged[m[1].decode()] = m[2].decode(errors="replace")
    except OSError:
        pass
    got, busy = [], False
    rereads = set()
    routes = None

    def redirected(b, why, hold=""):
        nonlocal routes
        if routes is None:
            routes = slanes.rework_routes(p)
        route = routes.get(b.id)
        if not route and not hold:
            return False
        mode, reason = slanes.rework_plan(b, route) if route else ("replan", hold)
        skip.add(b.id)
        try:
            replan_rework(p, b, reason, why, mode=mode)
        except c.PolicyError as exc:
            print(str(exc), file=sys.stderr)
        return True

    def collect(b, path):
        nonlocal busy
        if not path and b.meta.get("run_kept") and b.meta.get("run_kept") == _assigned_path(b):
            skip.add(b.id)  # keep a mismatched or mid-operation checkout out of orphan recovery and fresh work
            return
        lane = b.meta.get("lane")
        cause = ""
        if lane and slanes._builder_returned(b):
            from sampo import hooks, pilotsig, train
            if slanes._stop(b)[0] == "merged" or pilotsig.held(b) or not _owns_retained(p, b, lane):
                return
            if busy is False:
                busy = slanes._cwds()
            if busy is None or slanes._occupied(lane, busy) or not (tip := hooks._lane_head(lane)):
                return
            # The CLI inspects all trees. In a runner poll only a retained fast path can
            # skip resume_cause's status check. Never trust cleanliness from an earlier poll.
            def dirty():
                key = lane, tip, b.meta["builder_returned"]
                if key not in statuses:
                    status = slanes._git(lane, "status", "--porcelain", timeout=10)
                    statuses[key] = None if status.returncode else bool(status.stdout.strip())
                return statuses[key]

            # No git log per idle lane. The land's own draft/accept pass handles ordinary
            # close gaps. A reviewed PERFORMANCE return needs real measurements.
            measure = b.meta.get("type") == "PERFORMANCE" and b.meta.get("reviewed_tip") == tip
            cause, action = _stuck_lane_action(b, tip, blocked, dirty if path or measure else None,
                                               (lambda: train._close_gaps(b)) if measure else None)
            if action == "wait" or cause in ("approval-required", "status-unknown"):
                return
            if cause in ("exception-dead-end", "empty-numbers") and b.meta.get("parked_tip") == tip:
                return
            if cause == "exception-dead-end":
                _ladder(p, b, f"pilot failed {pilotsig.exception_tries(b.meta, tip)} times at {tip[:12]}")
                return
            if cause == "empty-numbers":
                _ladder(p, b, f"reviewed at {tip[:12]} without NUMBERS. Measure the before and after results")
                return
            if cause == "conflict" or (cause == "changes-asked" and slanes._asked_changes(b, lane)):
                path = None  # use the checked take-back, including its findings and quiet-time rule
            elif cause == "dirty-no-cause" or (action != "follow-up" and slanes._land_holds(b, lane)):
                return
            elif cause in ("pilot-not-started", "pilot-incomplete", "reviewed", "close-gap") and not (
                    slanes.runner_stop(b) or b.meta.get("resume_why") or slanes.resume_history(b)):
                path = None  # a retained path alone never overrides pilot or land ownership
        hold = slanes.retry_hold(b, slanes.runner_stop(b)) or _idle_hold(b)
        if (path and b.status in ("active", "planned") and os.path.isdir(path)
                and (hold or slanes.resume_within_cap(b)) and _lane_has_work(p, path)):
            if redirected(b, "retained checkout", hold):
                return
            fresh = _resume_model(p, b)  # T-7797: the resume at the cap runs on RESUME_MODEL
            if fresh is not None:  # T-9311: None when the brief vanished at the escalation
                got.append((fresh, path))
            return
        if b.status == "blocked" and b.meta.get("lane") and os.path.isdir(b.meta["lane"]):
            _ladder(p, b, "")  # T-7420: a blocked lane is never resumed, but its work gets one task, parked on its tip
            return
        if (busy is False and b.status not in ("blocked", "dropped") and b.meta.get("lane")
                and os.path.isdir(b.meta["lane"])):
            busy = slanes._cwds()  # T-7153/T-7386: every cwd once per pass, once any lane resume_cause judges is on disk
        hollow = []
        why = slanes.resume_cause(p, b, slanes.UNREAD if busy is False else busy, hollow)  # T-7110: a park or dead end; T-7153: an orphan
        if not why and cause == "recovery-cap" and b.status not in c.CLOSED:
            why = "returned lane exhausted its resume budget"
        if not why:
            return
        hold = hold or slanes.retry_hold(b, slanes.runner_stop(b, why))
        if hold and redirected(b, why, hold):
            return
        if not slanes.resume_within_cap(b):
            _block_capped(p, b.id, why)  # the diagnosis is the task's block; the pool never starts it again
            capped = c.find_brief(p, b.id)
            if capped is not None:  # T-7420: and its work gets its one task
                _ladder(p, capped, why)
            return
        if hollow:  # T-7797: a dead end that names nothing open: its head is read again once, then resumed with an audit
            from sampo import lanepilot
            head = slanes._git_quick(b.meta["lane"], "rev-parse", "HEAD").stdout.strip()
            if not head:  # the head is not known: nothing is resumed on it (fails closed)
                return
            if b.meta.get("hollow_head") != head:
                if lanepilot.rereview(p, b, head, why):
                    rereads.add((b.id, head))
                return
            if b.meta.get("pilot_tip") != head:
                return  # T-7797: the request alone is no proof the pilot has read this tip
            why += ("; the lane pilot has read this head again and named no open finding: audit the work at this head "
                    "against the brief before going on")
        if redirected(b, why):
            return
        lane = b.meta.get("lane")
        taken = _park_once(p, b, why)
        if taken is None:  # the brief vanished between the take-back and this read: nothing to start on it
            return
        fresh = _resume_model(p, taken)
        if fresh is None:  # T-9311: the brief vanished at the escalation: nothing to start on it
            return
        if not lane or fresh.meta.get("lane") != lane:
            # Only the original checkout passed the recovery checks. Reconsider a changed assignment next scan.
            skip.add(b.id)
            return
        got.append((fresh, lane))

    # T-14629: do not change a claimed lane's recovery state, including through another task
    # in the same checkout. Keep skipped owners visible. _claim_lane rechecks under lock.
    rows = c.load_briefs(p)
    blocked = {b.id for b in rows if b.status == "blocked"}
    statuses = {}
    reserved = _lead_paths(rows)
    briefs = (b for b in rows if b.id not in skip and _selected(skip, b.id) and _assigned_path(b) not in reserved)
    for b, path in _recovery_candidates(p, briefs, logged):
        try:
            collect(b, path)
        except c.LockTimeout:
            # A take-back can have marked a done task active before a later write timed out.
            # Hold it out of fresh work and return stamping until the next recovery scan.
            skip.add(b.id)
            print(f"{b.id}: project busy during recovery, leaving this lane for the next run", file=sys.stderr)
    if rereads and not getattr(skip, "only", None):
        # T-7958: the head is requested only once. If a sweep has already taken its snapshot,
        # let it deliver this wakeup after releasing its lock. All pilot switches still apply.
        from sampo import lanepilot, train
        with contextlib.suppress(OSError, c.LockTimeout, c.PolicyError):
            if rereads.intersection(lanepilot._awaiting(p, p.root)):
                train._changed_pilot_sweep(p, request=True)
    return got


def _ladder(p, b, why):
    """T-7420: a lane the runner won't resume (blocked, or past its recovery cap) files ONE discovered FIX task with its
    last reasons and its tip. The key is the lane's task, so a repeat sweep, or a re-armed lane, reuses the task that is
    still open. The lane parks on that tip (parked_tip, parked_for): nothing is done or filed again until its tip moves,
    which re-arms it. A lane with no work in it has nothing to fix, so it files nothing."""
    from sampo import cli, eco
    from sampo import lanes as slanes
    path = str(b.meta.get("lane") or "")
    tip = slanes.return_tip(b, path)
    if not tip or b.meta.get("parked_tip") == tip:
        return None
    try:  # a busy project lock (another session's long hold) leaves the lane unparked: the next pass files and parks it
        if not _lane_has_work(p, path):  # nothing to fix: parked on its tip with no task, so later passes stop at the tip check
            cli.mutate(p, b.id, lambda x: x.meta.__setitem__("parked_tip", tip), "lane_parked", {"tip": tip[:12]})
            return None
        log = [x for x in b.section("Log").splitlines() if "blocked:" in x]
        reasons = " ".join(x for x in (str(why or ""), str(b.meta.get("resume_why") or ""), log[-1] if log else "") if x)
        text = (f"FIX: {b.id}'s lane stopped for good, and the runner won't resume it\n"
                f"lane stuck: {b.id}\n"
                f"CONTEXT: lane {path} at {tip[:12]} holds its work. Its last reasons: {c.fit(c.plain(reasons), 400)}\n"
                f"DONE-WHEN: its work lands or its task is re-scoped (a person unblocks {b.id}: fm task unblock resets its "
                "recovery count, so this FIX's builder never runs it)")
        # open_only: a FIX closed earlier for this lane does not park the lane again; a new stop files a new FIX
        new, _ = eco.capture_once(p, text, "FIX", "discovered", key=f"lane stuck: {b.id}", trigger="lane-stuck", open_only=True)

        def park(x):
            x.meta["parked_tip"] = tip
            x.meta["parked_for"] = new.id
        cli.mutate(p, b.id, park, "lane_parked", {"for": new.id, "tip": tip[:12]})
    except c.LockTimeout:
        return None
    return new.id


_LADDER_STUCK = re.compile(r"(?m)^(?:> ?)?lane stuck: (T-\d+)\s*$")  # the raw request quotes its lines with "> "


def _plan_ladder_captures(p, briefs):
    """T-9628: a FIX _ladder filed for a parked lane is the unblock of that lane, so it is planned and ranked urgent at
    once. The queue reads planned work only, so a captured one never ran: about 134 parked lanes waited behind them.
    Only one whose stuck task is still open is planned (a moot capture stays a capture). Returns the ids planned."""
    from sampo import cli, triggers
    if triggers.row(p, "lane-stuck")["route"] == "muted":  # the user muted this trigger: its captures stay captures
        return []
    done = []
    for b in briefs:
        if b.status != "captured" or b.meta.get("trigger") != "lane-stuck":
            continue
        m = _LADDER_STUCK.search(b.section("Raw request"))
        stuck = c.find_brief(p, m[1]) if m else None
        if stuck is None or stuck.status in c.CLOSED:
            continue
        changed = []

        def plan(x):
            if x.status == "captured":
                x.meta["status"] = "planned"
                x.meta["priority"] = "urgent"
                x.append_log(f"planned by the runner: the unblock of {m[1]}'s parked lane")
                changed.append(x.id)
        try:
            cli.mutate(p, b.id, plan, "ladder_planned", {"stuck": m[1]}, wait=0)
        except (c.LockTimeout, cli.UsageError):
            continue  # a busy project lock or a capture that just went away: the next pick looks again
        if changed:  # a racing session that planned it first is not ours to report
            done.append(b.id)
    return done


def _resume_line(why):
    """Store a diagnosis as one physical header line and compare that same form on later polls."""
    return c.plain(" ".join(why.split()))


def _park_once(p, b, why):
    """Polling the same parked lane must not rewrite the brief or append another ledger row."""
    why = _resume_line(why)
    previous = b.meta.get("resume_why")
    if b.status == "active" and b.meta.get("run_kept") == b.meta.get("lane"):
        if previous == why[:600]:
            return b
        # The first observation is already on the record. A longer silence alone
        # changes neither the diagnosis nor the recovery instructions. A reset
        # clock means new activity and must reach the ledger.
        if isinstance(previous, str) and len(why) < 600 and why.startswith("its builder stopped with nothing "):
            pattern = (r"its builder stopped with nothing (running|new) in its lane for "
                       r"(\d{1,9}(?:\.\d)?) (h and never returned.*|min \(the stall limit is .*)")
            old, new = re.fullmatch(pattern, previous), re.fullmatch(pattern, why)
            if old and new and old[1] == new[1] and old[3] == new[3] and float(old[2]) <= float(new[2]):
                return b
    return _set_resume(p, b.id, why)


def _set_resume(p, tid, why):
    """T-7110: a done task whose lane the queue runner takes back is active again, its lane kept (run_kept) and the park
    reason with its findings on the brief for the resumed session's prompt (_prompt). The run's _mark_resume counts the
    take-back toward lanes.RESUME_CAP (T-7153: an orphan's too), so a lane whose builders keep stopping is blocked."""

    def put(x):
        if x.status in c.CLOSED:
            x.meta["status"] = "active"
        x.meta["run_kept"] = x.meta.get("lane")
        x.meta["resume_why"] = why[:600]
    from sampo import cli
    try:
        _mutate_waiting(p, tid, put, "resume_park", {"why": why[:200]})
    except cli.UsageError:
        if c.find_brief(p, tid) is None:  # T-7831: the brief disappeared before the locked take-back
            return None
        raise
    return c.find_brief(p, tid)


def _resume_model(p, b):
    """T-7797, T-11329: the last two resumes under the cap run one tier up each (lanes.resume_model: RESUME_MODEL, then
    RESUME_TOP), once. The brief names it (resume_model) until _routed takes it for that session. Any other brief is
    returned as it is."""
    from sampo import cli
    from sampo import lanes as slanes
    model = slanes.resume_model(b)
    if not model or b.meta.get("resume_model"):
        return b

    def put(x):
        x.meta["resume_model"] = model
    try:
        _mutate_waiting(p, b.id, put, "resume_escalate", {"model": model})
    except cli.UsageError:  # T-9311: the brief vanished since the read: need_brief raises; callers take None as "nothing to start"
        return None
    return c.find_brief(p, b.id)


def _block_capped(p, tid, why):
    """T-7110: a lane the queue runner resumed RESUME_CAP times with the same park or dead end is blocked, its last
    reason and findings as the diagnosis (a person or fm task unblock takes it from there)."""
    from sampo import lanes as slanes

    why = _resume_line(why)
    brief = c.find_brief(p, tid)
    limit = slanes.resume_limit(brief)  # T-7310: a review hand-back has its own cap
    open_lines = slanes._finding_lines(p, brief, 300) if brief is not None else []  # T-11329: the block names the open findings
    if open_lines:
        why = f"{why}; open findings: " + " / ".join(open_lines)

    def put(x):
        x.meta["status"] = "blocked"
        x.meta["resume_why"] = why[:600]
        tried = slanes.resume_history(x)
        attempts = f" after {slanes.recovery_attempts(tried)}" if tried else ""
        x.append_log(f"blocked: {why[:400]}{attempts} (resumed {limit} times by the queue runner, the last on "
                     f"{slanes.RESUME_TOP}: no more resumes)")
    _mutate_waiting(p, tid, put, "resume_capped", {"why": why[:200]})


def _exit_snapshot(b):
    """Assignments and notes that an in-memory exit must still match at dispatch."""
    return tuple(b.meta.get(k) for k in ("lane", "lane_branch", "lane_started", "builder_proc", "worker_proc",
                                         "run_kept", "resume_exit", "resume_timeout", "changes_asked",
                                         "recoveries", "review_resumes"))


def _run_line(line):
    """(kind, number, command, passed) of an evidence line, or None: passed is None for a result that is no exit code. A
    note Sampo put before the result ("[instruction-like text ...]") doesn't hide a red one."""
    m = re.match(r"- (?:\((step|ac) (\d+)\) )?`(.*?)` → (?:\[[^\]]*\] )?(✗ exit -?\d+|exit 0\b)?", line)
    return m and (m[1], m[2], m[3], None if m[4] is None else m[4] == "exit 0")


def _criterion_red(b, a):
    """Whether the newest recorded run of criterion a, by its number or by its command, failed."""
    cmd = c.verify_of(a.text)
    for kind, n, ran, passed in filter(None, map(_run_line, reversed(b.evidence()))):
        if (kind, n) == ("ac", str(a.n)) or (cmd and ran == cmd):
            return passed is False
    return False


def _handed_back(b, path):
    """T-14912: a lane worker closes nothing (its prompt leaves the check and the close to the lead), so a session that
    ends well with its work committed, every step done and no criterion red has handed its lane back. It is reviewed next,
    and the review runs the criteria itself (their boxes are only ticked at the close). It was resumed once more instead: a
    second paid session with nothing to do, and the finished work stayed active."""
    if b.status != "active" or b.meta.get("lane") != str(path):
        return False
    steps, criteria = b.steps(), b.acceptance()
    if not steps or not criteria or not all(s.done for s in steps) or any(_criterion_red(b, a) for a in criteria):
        return False
    r = c.hardened_git(path, ["status", "--porcelain", "--untracked-files=normal"])
    return r is not None and r.returncode == 0 and not r.stdout.strip()


def _exit_state(b, path):
    """T-12815: what a session leaves behind, as one digest: the lane's commit, its files (untracked ones too) and the
    brief's steps, criteria and evidence. "" when git can't say: an unknown state is never a repeat."""
    parts = [c._git_head(path), c.worktree_tree(path, timeout=60)]
    if not all(parts):
        return ""
    parts += [b.section(s) for s in ("Steps", "Acceptance criteria", "Verification evidence")]
    return c.sha256("\0".join(parts).encode("utf-8", "replace")).hexdigest()[:24]


def _ended_well(output, code, stop):
    """Whether a session ended by itself with an answer. False after a stop with a name (a deadline, a limit, an API error),
    another exit code, or a result that says it is an error (a broken connection is only told there)."""
    from sampo import budget
    if stop or code != 0:
        return False
    try:
        return budget._envelope(output).get("is_error") is not True
    except (ValueError, RecursionError, TypeError, AttributeError):
        return True


def _idle_state(found, left, well):
    """T-12815: what an exit says of the idle count, for _remember_exit: the lane's state when the session left it as it
    `found` it, "" when it changed something or that can't be known, None when it changed nothing for a reason of its
    own (`well` is False): that is no idle session, and no work either."""
    if not found or found != left:
        return ""
    return found if well else None


def _idle_hold(b):
    """T-12815: why the lane is not built once more: two sessions in a row left the lane and the brief just as they found
    them. A review that asked for changes since is new input, so it is worked."""
    _state, _, n = str(b.meta.get("exit_state") or "").partition(":")
    if b.meta.get("changes_asked") or not n.isdigit() or int(n) < 2:
        return ""
    return "Two builder sessions in a row changed nothing. Inspect the saved work and replan"


def _remember_exit(p, brief, path, timed_out, *, detail="", idle=None):
    """T-14425. Preserve an exit for the next prompt even when a land holds the lock. idle: _idle_state's answer: a state
    is counted, "" ends the count, None leaves it (T-12815)."""
    from sampo import cli

    def keep(x):
        x.meta["run_kept"] = path
        if idle:
            was, _, n = str(x.meta.get("exit_state") or "").partition(":")
            x.meta["exit_state"] = f"{idle}:{int(n) + 1 if was == idle and n.isdigit() else 1}"
        elif idle is not None:
            x.meta.pop("exit_state", None)
        if detail:
            x.meta["resume_exit"] = detail
        if timed_out:
            x.meta["resume_timeout"] = True

    try:
        saved, _ = cli.mutate(p, brief.id, keep, None, wait=0)
        return saved
    except c.LockTimeout:
        # The run log also holds the lane path for discovery on a cold start.
        brief._pending_exit = _exit_snapshot(brief)
        keep(brief)
        print(f"{brief.id} exit held in memory while the project lock is busy", file=sys.stderr)
        return brief
    except cli.UsageError:
        return None  # removed during the worker exit


def _resume_detail(b, path, timed_out=False):
    """Take a bounded snapshot before dispatch consumes the previous worker's notes."""
    from sampo import lanes
    detail = lanes.runner_detail(b.meta.get("resume_exit"))
    why = str(b.meta.get("resume_why") or "")
    if timed_out or b.meta.get("resume_timeout"):
        detail = detail if detail.startswith("timeout") else "timeout"
    elif not detail:
        quiet = re.match(r"its builder stopped with nothing (running|new) in its lane for (\d{1,9}(?:\.\d)?) (h|min)\b", why)
        if quiet:
            cause = "orphaned" if quiet[1] == "running" else "stalled"
            detail = f"{cause} silent={quiet[2]}{quiet[3][0]}"
        elif why.startswith("its headless run stopped: "):
            detail = lanes.runner_stop(b, why)
        elif why.startswith("the land parked the lane: "):
            detail = "parked"
        elif why.startswith("the lane pilot "):
            detail = "review"
    detail = detail or "unfinished"
    # One read per actual resume candidate, outside the lock. A missing or future tip gives no age.
    stamp = c._git(path, "log", "-1", "--format=%ct", timeout=1).strip()
    now = int(time.time())
    if re.fullmatch(r"\d{1,12}", stamp) and int(stamp) <= now:
        detail += " tip_age=" + lanes._age_text(now - int(stamp))
    return detail


def _mark_resume(p, tid, path, timed_out=False, *, detail=None):
    """Count a run resume on its cap (lanes.resume_limit: a review hand-back's own, T-7310; else RESUME_CAP as a recovery)
    and keep the lane's path on the brief. timed_out (T-9840): the session ran out of its time, so the resumed prompt
    says so (resume_timeout is acknowledged once the worker launches)."""
    from sampo import lanes as slanes
    if detail is None:
        detail = _resume_detail(c.find_brief(p, tid), path, timed_out)

    def mark(x):
        slanes.count_resume(x, f"run_unfinished:{detail}@{c.now()}")
        x.meta["run_kept"] = path
        if timed_out:
            x.meta["resume_timeout"] = True
    _mutate_waiting(p, tid, mark, "run_resume", {"lane": path, "cause": detail})
    return c.find_brief(p, tid)


RETURN_RECEIPT = ("builder_returned", "returned_tip", "verify_gaps")
RETURN_STAMPS = ("start_refused", *RETURN_RECEIPT)  # T-7377: what a run's start and return leave on a brief


class PilotHeld:
    """T-9685: _clear_return's answer for a kept lane a lane pilot holds. Falsy, so a start is refused as a busy lock is,
    but told apart from one (is PILOT_HELD): the pool drops that resume, it does not defer the free slots for it."""

    def __bool__(self):
        return False


PILOT_HELD = PilotHeld()


def _clear_return(p, b, resume=False):
    """T-7377: clear the last run's start refusal and return stamps from b before a new session starts on it (a new
    session is a new builder run, as lanes.py's start clears them for a local builder). True when cleared or none were
    there (no lock taken); False when the project lock is busy, so the pool asks again later.
    T-9685: resume (a kept lane resumed in place) checks the brief's claim under the lock first: a lane a lane pilot holds
    (pilotsig.held) is the pilot's, so it is not resumed: PILOT_HELD (falsy), with nothing cleared.
    On a resume, keep the previous return until _launch_lane_session. A pick may still defer without a worker."""
    from sampo import cli, lanes, pilotsig
    stale = [k for k in (("start_refused",) if resume else RETURN_STAMPS) if b.meta.get(k)]
    if not stale and not resume:
        return True
    held = []

    def clear(x):
        if resume and (x.meta.get("lane") != b.meta.get("lane") or _worker_holds(x) or pilotsig.held(x)
                       or not lanes.resume_within_cap(x) or not _owns_retained(p, x, _assigned_path(b))):
            held.append(True)
            return cli._NO_TASK_CHANGE
        if not stale:
            return cli._NO_TASK_CHANGE
        for k in stale:
            x.meta.pop(k, None)
    try:  # cleared before any lane is made: a busy lock then leaves no lane behind for the retry to duplicate (T-7053)
        cli.mutate(p, b.id, clear, None, wait=0 if resume else None)  # T-9685: a resume is in the pool loop, never waits
    except c.LockTimeout:
        return False
    return PILOT_HELD if held else True


def _runner_step(root, point, cwd):
    """T-13931: a build session's runner_pre or runner_post step (automations.toml), run in cwd. Its failures are recorded
    for a re-draft and never stop the run (lanes._automation_step raises nothing)."""
    from sampo import lanes
    lanes._automation_step(root, point, cwd)


def _launch_lane_session(p, before, current, cmd, *, resuming=False, **kwargs):
    """T-9738: publish ownership and consume the prompt together under the dispatch lock.
    Taking a second lock after launch used to leave a live worker unrecorded on contention."""
    keys = ("resume_why", "resume_timeout", "resume_exit")
    receipt = RETURN_RECEIPT if resuming else ()
    pending = getattr(before, "_pending_exit", None)
    if pending is not None:
        # A busy lock left the new exit only in this prompt. Compare the unchanged on-disk version instead.
        from sampo import lanes
        if not resuming or pending != _exit_snapshot(current) or not lanes.resume_within_cap(before):
            return None
    compare = ("resume_why",) if pending is not None else keys
    if any(before.meta.get(k) != current.meta.get(k) for k in compare + receipt):
        return None  # the next pick must use the new note and routing signal
    # Withdraw a retained handoff only at spawn, while the claim and dispatch lock exclude the pilot.
    # Clearing before Popen also protects a live child if its later worker stamp cannot be written.
    launch = current
    if any(k in current.meta for k in receipt):
        launch = current.copy()
        for k in receipt:
            launch.meta.pop(k, None)
        c.save_brief(p, launch)
    proc = None
    try:
        proc = _launch_session(p, current.id, cmd, locked=True, **kwargs)
    finally:
        if proc is None and launch is not current:
            c.save_brief(p, current)
    if proc is not None:
        _stage_start(p, before)
        try:
            ack = launch.copy()
            _stamp_worker(ack, proc)
            for k in keys:
                ack.meta.pop(k, None)
            if ack.meta != launch.meta:
                c.save_brief(p, ack)
        except Exception as e:  # a running child must still be watched, never relaunched for a receipt
            print(f"fm run: {current.id}: could not record worker launch ({type(e).__name__})", file=sys.stderr)
    return proc


HANDOFF_NAME = "run.handoff.json"  # T-7360: what a re-exec'd `fm run` takes over, in the project's state dir
HANDOFF_MAX_S = 600  # a handoff older than this belongs to a run that is gone: ignored
CODE_CHECK_S = 30  # T-7360: with sessions live, the pool's wait ends at least this often to look for changed code
EXEC_SETTLE_S = 20  # T-7360: the package must have stood still this long before a re-exec (a merge writes file by file)
_PROBE = "import sys; sys.path.insert(0, sys.argv[1]); import sampo.cli, sampo.serve"


def _exec_ready(lib=None, now=None):
    """T-7360: True when the code a re-exec would load is whole: no module in the package changed in the last
    EXEC_SETTLE_S seconds (a land's merge writes its files one at a time) and a fresh interpreter imports sampo.cli and
    sampo.serve from it. An exec into a half-written or broken tree would end the run and, with it, every session it
    holds; so the run goes on on its loaded code and asks again later. `lib` is the directory that holds the sampo
    package: this process's own by default. A moved control pin execs a promoted tree, which is checked the same way."""
    lib = lib or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pkg = os.path.join(lib, "sampo")
    try:
        with os.scandir(pkg) as it:
            newest = max(e.stat().st_mtime for e in it if e.name.endswith(".py"))
    except (OSError, ValueError):
        return False
    if (time.time() if now is None else now) - newest < EXEC_SETTLE_S:
        return False
    try:
        r = subprocess.run([sys.executable, "-I", "-c", _PROBE, lib], capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return False
    if r.returncode:
        tail = (r.stderr or b"").decode(errors="replace").strip().splitlines()[-1:] or ["no output"]
        print(f"fm run: the new code does not import ({c.fit(tail[0], 160)}); going on with the loaded code",
              file=sys.stderr, flush=True)
    return r.returncode == 0


def _exec_lib():
    """The lib a re-exec loads: the pinned tree while a control pin exists (py.control_reexec goes there), else ours."""
    from sampo import py
    pin = _pin_sha()
    return os.path.join(py.state_root(), "control", pin, "plugin", "lib") if pin else None


def _handoff_path(p):
    return os.path.join(p.dir, HANDOFF_NAME)


def _handoff_write(p, state):
    """T-7360: the run's state for the image that re-execs it. Written atomically, mode 0600."""
    return c.write_atomic(_handoff_path(p), json.dumps({"pid": os.getpid(), "at": time.time(), **state}),
                          durable=True, mode=0o600)


def _read_handoff(path):
    import stat
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)  # a symlink is refused, never followed
    except OSError:
        return None
    with os.fdopen(fd) as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_mode & 0o022 or st.st_uid != os.getuid():
            return None  # someone else's, or writable by another user: not trusted
        try:
            state = json.load(f)
        except ValueError:
            return None
    if not isinstance(state, dict) or state.get("pid") != os.getpid():
        return None  # exec keeps the pid: a handoff any other process wrote is not ours
    at = state.get("at")
    if not isinstance(at, (int, float)) or time.time() - at > HANDOFF_MAX_S:
        return None
    return state


def _handoff_owner(path):
    """The pid that wrote a handoff file, or None when it can't be read as one."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    except OSError:
        return None
    with os.fdopen(fd) as f:
        try:
            state = json.load(f)
        except ValueError:
            return None
    return state.get("pid") if isinstance(state, dict) else None


def _handoff_take(p, *, withdraw=False):
    """T-7360: the handoff a re-exec'd image of this run was given, or None. Taken once: the file is removed either way,
    but only when this process wrote it. Another run's handoff is left alone: its writer may still be on its way to exec
    (it holds the lock until then), and a second `sampo run` must not delete the sessions' only record."""
    path = _handoff_path(p)
    state = _read_handoff(path)
    if state is None and _handoff_owner(path) != os.getpid():
        return None
    if state is not None and not withdraw:
        # Finish the new baseline read before consuming the only copy of the handoff.
        _restart_unfinished(p, state)
    try:
        os.unlink(path)
    except OSError:
        pass
    if state is not None:
        _plan_fails_in(p, state)  # T-12735: the planning backoff a re-exec must not forget
    return state


class _Adopted:
    """T-7360: a session the previous image of this run started. Exec keeps the pid and the parent, so the session is
    still this process's child, and it is waited for by pid with Popen's exit codes (a killed one is -signal)."""

    def __init__(self, pid):
        self.pid = pid
        self.ticks = c.proc_ticks(pid) if isinstance(pid, int) and pid > 1 else 0  # T-7922: a later process on the pid isn't it
        self.returncode = None

    def wait(self, timeout=None):
        if self.returncode is not None:
            return self.returncode
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            try:
                pid, status = os.waitpid(self.pid, os.WNOHANG)
            except ChildProcessError:  # not ours to wait for: it ends when the process is gone, never before (T-7360)
                now = c.proc_ticks(self.pid) if self.ticks else 0  # 0: unreadable this time, never proof it is gone
                if not c._alive(self.pid) or (now and now != self.ticks):  # T-7922: a reused pid ends it too
                    self.returncode = 0  # the exit is unknown, as Popen reports a child reaped elsewhere
                    return self.returncode
                pid = 0
            if pid:
                self.returncode = os.waitstatus_to_exitcode(status)
                return self.returncode
            if deadline is not None and time.monotonic() >= deadline:
                raise subprocess.TimeoutExpired([str(self.pid)], timeout)
            time.sleep(0.05)

    def poll(self):
        try:
            return self.wait(0)
        except subprocess.TimeoutExpired:
            return None

    def kill(self):
        import signal
        from sampo import killsafe
        killsafe.kill(self.pid, signal.SIGKILL)


def _inherited_lock(p, fd):
    """T-7360: the run.lock file for an fd the previous image held (exec keeps the fd, and the flock with it), or None
    when that fd is not run.lock or is not open."""
    try:
        st = os.fstat(fd)
        lock = os.stat(os.path.join(p.dir, "run.lock"))
    except OSError:
        return None
    if fd <= 2 or (st.st_dev, st.st_ino) != (lock.st_dev, lock.st_ino):
        return None
    os.set_inheritable(fd, False)  # the sessions this image starts never hold the run's lock
    return os.fdopen(fd, "w")


def _pin_sha():
    from sampo import py
    try:
        return py.control_pin_sha()
    except Exception:  # an unreadable pin is no pin: the run keeps its code
        return None


def _reexec_due(pin0):
    """T-7360: a sampo module changed since this process loaded, or the control pin moved since the run started."""
    return bool(c.code_changed(c.CODE_START)) or _pin_sha() != pin0


_UNIT_MARK = None  # T-12934: the run unit's FOREMAN_RUN_UNIT as _cmd_run popped it (None outside a unit)


def _exec_self():
    """T-7360: replace this process with a fresh image of the same argv. The pid stays, so the sessions it started stay its
    children, and the new image's `fm run` takes the handoff. Returns False when the exec is refused: this run goes on.
    T-12934: a run unit's marker goes back into the environment for the exec only, so the new image is the unit too
    (unattended, sandboxed by default); a refused exec takes it out again, so this run's children never inherit it."""
    sys.stdout.flush()
    sys.stderr.flush()
    if _UNIT_MARK:
        os.environ["FOREMAN_RUN_UNIT"] = _UNIT_MARK
    try:
        os.execv(sys.executable, list(getattr(sys, "orig_argv", None) or [sys.executable] + sys.argv))
    except OSError as e:
        os.environ.pop("FOREMAN_RUN_UNIT", None)
        print(f"fm run: the re-exec was refused ({e}); this run goes on", file=sys.stderr, flush=True)
        return False
    return True


HELD_RETRY_S = 90 * 60  # T-12250: a task the pool held (its session ended unfinished) is picked again this long after the hold...
HELD_READMITS = 2  # T-12250: ...once trunk moved since the hold, and at most this many times in one run


class Skip(set):
    """T-12250: the task ids a run holds out (a set, as before), with the holds the pool took on its unfinished sessions:
    {id: (time, trunk tip, re-admits so far, reason[, failure retries])}. A re-exec's handoff carries both."""

    def __init__(self, ids=(), holds=None, *, only=None):
        super().__init__(ids)
        self.holds = {k: tuple(v) for k, v in (holds or {}).items()}
        self.only = only


def _selected(skip, tid):
    """A --task restriction survives arrivals that were absent from the startup skip set."""
    return not getattr(skip, "only", None) or skip.only == tid


BUSY_RECHECK_S = 10 * 60  # T-11403: a task whose lane start was busy is asked again this long after its hold, trunk or not
HOLD_UNFINISHED = "unfinished session"  # T-12250: its session ended unfinished; lifted by trunk moving, HELD_RETRY_S on
HOLD_BUSY = "busy start"  # T-11403: lifted BUSY_RECHECK_S after the hold
HOLD_REFUSED = "lane start refused"  # T-11403: no lane could be made; lifted HELD_RETRY_S after the hold, never sooner
HOLD_OPEN_DEP = "open dependency"  # T-11403: waits on an open dependency; lifted when none is open (closed or dropped)
HOLD_PLAN_GAP = "plan gap"  # T-11403: the planning pass left it unscoped; the gapped map frees it (_replan_due), not here
HOLD_BLOCKED = "blocked"  # T-11403: blocked, dropped, refused by a gate or out of tries; lifted by an unblock after the hold, nothing else
HOLD_LIVE_WORKER = "live worker"  # T-11403: its queue worker is still alive; lifted BUSY_RECHECK_S after the hold
HOLD_RUN_WINDOW = "run window"  # T-11403: its run window could not be recorded; lifted BUSY_RECHECK_S after the hold
HOLD_NO_BATCH = "no batch"  # T-11403: the serial pick found no batch for it; lifted BUSY_RECHECK_S after the hold
HOLD_BUDGET = "budget"  # T-6504: a refused spend (group, project or period budget) frees with time; lifted BUSY_RECHECK_S after the hold
_HOLD_CLOCK = {HOLD_UNFINISHED: HELD_RETRY_S, HOLD_BUSY: BUSY_RECHECK_S, HOLD_REFUSED: HELD_RETRY_S, HOLD_OPEN_DEP: 0,
               HOLD_LIVE_WORKER: BUSY_RECHECK_S, HOLD_RUN_WINDOW: BUSY_RECHECK_S, HOLD_NO_BATCH: BUSY_RECHECK_S,
               HOLD_BUDGET: BUSY_RECHECK_S, HOLD_BLOCKED: 0}


def _hold_reason(h):
    """T-11403: the reason a hold records (a 3-tuple from before T-11403 is an unfinished session)."""
    return h[3] if len(h) > 3 else HOLD_UNFINISHED


_FAILURE_HOLDS = (HOLD_UNFINISHED, HOLD_REFUSED, HOLD_BUSY)


def _failure_retries(h):
    """Old handoffs counted only the current reason. A dependency becoming ready isn't a failed attempt."""
    if len(h) > 4:
        return h[4]
    return h[2] if _hold_reason(h) in _FAILURE_HOLDS else 0


def _restart_unfinished(p, hand):
    """T-12250: count active unfinished holds from adoption. Keep history and each other reason's clock."""
    active = set(hand.get("skip") or ())
    tip = None
    for tid, h in (hand.get("holds") or {}).items():
        if tid not in active or _hold_reason(h) != HOLD_UNFINISHED or _failure_retries(h) >= HELD_READMITS:
            continue
        if tip is None:  # one snapshot, even when git returns '' and _readmit_held must establish a baseline later
            at, tip = time.time(), _trunk_tip(p)
        hand["holds"][tid] = [at, tip, *h[2:]]  # preserve both the total and the shared failure count


def _hold_record(at, tip, total, reason, retries):
    """Keep the legacy shape whenever the total and reason already determine the retry count."""
    record = (at, tip, total, reason)
    return record if _failure_retries(record) == retries else (*record, retries)


def _hold_out(p, skip, tid, reason, now=None):
    """T-11403: holds tid out of this run for reason, recording when, and for an unfinished session the trunk tip (its lift
    reads trunk; no other reason pays a git call). A plain set takes the id only."""
    skip.add(tid)
    holds = getattr(skip, "holds", None)
    if holds is not None:
        prior = holds.get(tid)
        if prior and _hold_reason(prior) == HOLD_BLOCKED:
            return
        if not prior or _hold_reason(prior) != reason:  # T-14714: each new reason for a skip is in the ledger, not each pass
            c.log_event(p, "pool_skip", task=tid, data={"reason": reason}, wait=False)
        # T-12250: alternating a busy or refused start with an unfinished session cannot reset the budget.
        total = prior[2] if prior else 0
        repeats = _failure_retries(prior) if prior else 0
        if reason in _FAILURE_HOLDS and repeats >= HELD_READMITS:
            c.log_event(p, "run_escalated", task=tid, data={"reason": reason, "attempts": repeats + 1})
            print(f"{tid} held for replanning after three failures ({reason})", flush=True)
            reason = HOLD_BLOCKED
        tip = _trunk_tip(p) if reason == HOLD_UNFINISHED else ""
        holds[tid] = _hold_record(time.time() if now is None else now, tip, total, reason, repeats)


def _hold_unfinished(p, skip, tid, now=None):
    """T-12250: the pool holds tid out of this run after its session ended unfinished; picked again by _readmit_held."""
    _hold_out(p, skip, tid, HOLD_UNFINISHED, now)


def _readmit_held(p, skip, now=None, *, pool_briefs=None):
    """T-12250, T-11403: picks held tasks again, each by its own reason's cause: an unfinished session once HELD_RETRY_S
    passed and trunk moved (HELD_READMITS at most a run); a busy start once BUSY_RECHECK_S passed; a refused lane start
    once HELD_RETRY_S passed; an open-dependency hold once no dependency is open. A plan gap is freed by the gapped map
    (_replan_due), and a blocked one by an unblock later than its hold, which also starts its counts anew. Each re-admit is logged as
    a run_readmit event and said. Returns the ids re-admitted."""
    holds = getattr(skip, "holds", None)
    if not holds:
        return []
    now = time.time() if now is None else now
    serial = pool_briefs is None  # T-11403: the serial loop frees its plan gap after PLAN_RETRY; the pool's gapped map does its own

    def clock(reason):
        return PLAN_RETRY if serial and reason == HOLD_PLAN_GAP else _HOLD_CLOCK.get(reason)
    cand = [(tid, h) for tid, h in sorted(holds.items()) if tid in skip and clock(_hold_reason(h)) is not None
            and now - h[0] >= clock(_hold_reason(h))
            and (_hold_reason(h) not in _FAILURE_HOLDS or _failure_retries(h) < HELD_READMITS)]
    if not cand:  # no clock is due: no brief load and no git call on this tick
        return []
    # Only a pool start can use a finished prerequisite's lane as its base.
    # Reuse the tick's full dependency snapshot and _batch's cached stack rules.
    every = c.load_briefs(p) if pool_briefs is None else pool_briefs
    by_id = {b.id: b for b in every}
    gate = _Gate(p, every) if pool_briefs is not None else None
    tip = _trunk_tip(p) if any(_hold_reason(h) == HOLD_UNFINISHED for _, h in cand) else ""
    out = []
    for tid, h in cand:
        b, reason = by_id.get(tid), _hold_reason(h)
        if b is None or b.status not in c.RUNNABLE:
            continue
        if reason == HOLD_UNFINISHED and not h[1]:
            # T-12250: a failed git read at hold time gave us no baseline. Recovery alone proves no change.
            if tip:
                holds[tid] = (h[0], tip, *h[2:])
            continue
        if reason == HOLD_UNFINISHED and not (tip and tip != h[1]):
            continue  # trunk has not moved since the hold: its cause is still there
        freed = c.parse_ts(b.meta.get("unblocked_at") or "") if reason == HOLD_BLOCKED else None
        if reason == HOLD_BLOCKED and not (freed and freed.timestamp() + 1 > h[0]):  # stamps are whole seconds
            continue
        if reason == HOLD_OPEN_DEP:
            still_open = _gate_deps(b, by_id, gate)[0] if gate else _serial_deps(p, b, by_id)
            if still_open:
                continue
        n = h[2]
        skip.discard(tid)
        repeats = _failure_retries(h) + int(reason in _FAILURE_HOLDS)
        if reason == HOLD_BLOCKED:
            del holds[tid]
        else:
            holds[tid] = _hold_record(h[0], h[1], n + 1, reason, repeats)
        c.log_event(p, "run_readmit", task=tid, data={"readmits": n + 1, "reason": reason, "trunk": tip[:12]})
        if reason == HOLD_UNFINISHED:
            print(f"{tid}: picked again: held {HELD_RETRY_S // 60} min or longer ago and trunk moved since "
                  f"(re-admit {repeats} of {HELD_READMITS})", flush=True)
        else:
            print(f"{tid}: picked again: its hold ({reason}) lifted (re-admit {n + 1})", flush=True)
        out.append(tid)
    return out


def _readmits(skip):
    """T-12250: the re-admits this run has made so far: the count each hold keeps, summed (a handoff carries the holds)."""
    return sum(int(v[2]) for v in (getattr(skip, "holds", None) or {}).values())


def _return_ticket(p, b, path):
    """Pin a missed exit to this assignment and commit. A handoff alone never supplies a path to git. A claim held on the
    brief (a lead's reservation, a live pilot or claude) is a newer owner: no ticket for its checkout (T-13921 residual)."""
    from sampo import pilotsig
    if (not b or b.status not in c.RUNNABLE or b.meta.get("builder_returned") or not _owns_retained(p, b, path)
            or (b.meta.get("run_kept") and b.meta["run_kept"] != path) or _worker_holds(b) or pilotsig.held(b)):
        return None
    tip = c._git_head(path)
    if tip:
        return [path, tip, b.meta.get("lane_started"), b.meta.get("builder_proc"), b.meta.get("worker_proc")]


def _pending_resumes(resumes):
    return [b.id for b, _ in resumes if b is not None]


def _restore_pending(hand, skip, resumed):
    # Re-discover the current brief and lane on disk. Only the runner's unfinished hold is superseded.
    for tid in hand.get("waiting_resumes", ()):
        hold = getattr(skip, "holds", {}).get(tid)
        if hold and _hold_reason(hold) == HOLD_UNFINISHED:
            skip.discard(tid)
        resumed.discard(tid)


def _hand_over(p, args, live, skip, told, fails, done, extra=None):
    """T-7360: at a round boundary the run writes what the next image needs (live sessions by pid with their lane output
    and start time, the skip and told sets, the counts, the lock fd, and the pool's usage-limit and lane bookkeeping
    as `extra`) and re-execs. A refused exec withdraws the handoff, closes what it duplicated, and returns False: the
    run goes on as it was. So does a tree that is still being written or does not import (_exec_ready)."""
    if not _exec_ready(_exec_lib()):
        return False
    lock = getattr(args, "_lock_fd", None)
    dups = []
    try:
        entries = []
        for b, path, proc, out, t0 in live.values():
            fd = os.dup(out.fileno())
            os.set_inheritable(fd, True)
            dups.append(fd)
            entries.append({"tid": b.id, "pid": proc.pid, "path": path, "t0": t0, "out": fd, "spend": _spend_id(p, b.id)})
        if lock is not None:
            os.set_inheritable(lock, True)
        # T-9285: the line is said by the new image, as it takes the handoff: an exec that succeeds never returns here
        carried_ids = [m["tid"] for m in (extra or {}).get("to_merge") or []]
        announce = (f"fm run: re-exec onto new code: live {', '.join(e['tid'] for e in entries) or 'none'}; "
                    f"carried merges {', '.join(carried_ids) or 'none'}")
        _handoff_write(p, {"live": entries, "skip": sorted(skip), "holds": dict(getattr(skip, "holds", {})),
                           "told": sorted(told), "fails": fails, "plan_fails": _plan_fails_out(p),
                           "overload": getattr(args, "_overload", False),
                           "finished": done, "lock": lock, "announce": announce, **(extra or {})})
        if _exec_self():
            return True  # not reached: the exec replaced this image
    except OSError as e:
        print(f"fm run: couldn't hand over ({e}); this run goes on", file=sys.stderr, flush=True)
    _handoff_take(p, withdraw=True)  # the same image continues with its original hold clocks
    for fd in dups:
        try:
            os.close(fd)
        except OSError:
            pass
    if lock is not None:
        os.set_inheritable(lock, False)
    return False


def _run_pool(p, args, models, log, skip, told, fit, n, left, fails=0):
    """T-3294: a rolling pool. Up to n tasks work at once, each a fresh session in its own lane (fm lane new); as soon
    as one ends the next compatible queued task starts (_batch with the lanes running), and a finished task's lane is
    merged back by one worker, one at a time, while the others go on. Output goes to files, so no pipe fills.
    Returns (tasks finished, unfinished sessions in a row, a usage limit was hit). It stops starting at a usage limit,
    FAILS_MAX misses, `left` finished, or a queue head no lane can take, and returns once every lane is merged or kept.
    T-7054: a head or queued task that a planning pass cannot scope is skipped for the run, and the pool goes on."""
    import tempfile
    from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
    from sampo import cli, contract, lanes as slanes
    from sampo import roles  # T-10522: the chores pool's poll interval while a chore runs
    live, merging, lanes, done_ids = {}, {}, {}, set()  # live: watcher future -> (brief, path, proc, out, t0)
    starting = {}  # T-12441: lane start future -> (brief, kept lane or None): pending, counted as running, applied by finish
    start_since = {}  # T-6410: lane start future -> monotonic time it was first seen running, for _overdue_starts
    hung_named = set()  # T-6410: the tasks whose overdue start is already named this run
    slot_given = None  # T-6410: the one overdue start whose slot the queue uses meanwhile

    def starts_held():
        """T-6410: the lane starts that hold a slot: all but the one overdue start that gave its slot away. Its thread can't
        be stopped, so it stays in `starting`: its task starts nowhere else, and a late return is applied as any other. One at
        a time: when a single cause holds every start, sessions and starts together stay at the width and one more."""
        return len(starting) - (slot_given in starting)
    session_hashes = {}  # launched Claude sessions only, also carried across re-exec
    watches = {}  # T-13991: task id -> the look at the trunk beside its worker (_TrunkWatch)
    acct_of = {}  # T-6403: task id -> the pool account its session runs on (a usage limit takes that account out)
    found_at = {}  # T-12815: task id -> what its session found in the lane; a re-exec loses it, and an unknown is never idle
    # T-12796: tasks whose worker broke on a server of the user's: the run's own server takes them, for the whole run
    off_servers = args._off_servers = set(getattr(args, "_off_servers", None) or ())
    pending_returns = {}  # T-9685: tid -> lane path, a return the project lock kept from being stamped: asked again
    return_tickets = {}  # pending returns with a known HEAD can safely cross a re-exec
    only = getattr(skip, "only", None)
    finished, limited = 0, False
    bound_reached = None  # Drain admitted work after the first contract bound or launch refusal.
    stall_s = getattr(args, "stall", 20) * 60
    serving = bool(c.read_meta(p).get("serve"))
    closing, wrap_up = None, threading.Event()  # T-14641: the usage is about to run out: no new start; set: wrap up now

    def watch(proc, path, deadline, tid):
        soft = deadline - (1 - SOFT_FRAC) * args.timeout * 60  # T-10424: the soft deadline, a share of the cap before it
        def halted():
            if guard := watches.get(tid):
                guard.look()
            return c.project_hold(p)  # T-13638: this project's own hold stops its session
        code, why = _watch(proc, path, deadline, stall_s, landed=lambda: _task_done_idle(p, tid, path), halt=halted,
                           soft=lambda: 0.0 if wrap_up.is_set() else soft)  # T-14641: or the usage ends first
        if code is None:
            _stop(proc)  # the whole process group: tools the session started go too
        return code, why

    def pool_paths():
        return ({x[1] for x in live.values()} | {lanes[b.id] for b in merging.values() if b.id in lanes}
                | {k for _b, k in starting.values() if k})

    def busy_paths(own=None):
        """T-9797: the lanes a live worker or a queued merge works in, and those a pilot round holds (_held_paths). T-12441:
        and a kept lane whose start is pending (a new lane's path is not known until its start is applied); own: the task
        whose own claim is no hold on its lane."""
        return _held_paths(p, pool_paths(), skip=(own,) if own else ())

    def retry_return(tid, path, wait=0):
        ticket = return_tickets.get(tid)
        if ticket and path in pool_paths():  # persistent claims are checked under the lock, not on every busy tick
            return True  # a new owner will return its own work
        return _stamp_return(p, tid, path, wait=wait, expected=ticket)

    busy_lock = threading.Lock()  # T-12441: the start pool's threads read busy_owner, the run's thread rewrites it
    busy_owner = {}  # lane path -> the task whose live or merging session holds it, as of the last refresh_busy

    def refresh_busy():
        with busy_lock:
            busy_owner.clear()
            for x in live.values():
                busy_owner[x[1]] = x[0].id
            for mb in merging.values():
                if mb.id in lanes:
                    busy_owner[lanes[mb.id]] = mb.id

    def lane_busy(path, tid):
        """T-12441: a lane another task's live or merging session holds, at the moment a start of tid runs."""
        with busy_lock:
            owner = busy_owner.get(path)
        return owner is not None and owner != tid

    def running_now():
        """T-12441: the briefs a live worker, a queued merge or a pending lane start holds: none is picked again."""
        return [b for b, *_ in live.values()] + list(merging.values()) + [b for b, _k in starting.values()]

    def reserved_units():
        return sum(_run_units(b) for b in running_now()) + sum(_run_units(b) for b, _ in to_merge)

    def planning_now():
        # T-14062: a retry deadline may expire mid-worker. The pool owns that task through _plan_done.
        return {tid for tid, _ in planners.values()}

    def publish_slots():
        # T-11390. Refresh after refilling too. A session can inspect the pool while we wait on its new workers.
        nonlocal published, plain_merging
        reserved = reserved_units()
        tasks = {b.id for b in running_now()} | {b.id for b, _ in to_merge} | planning_now()
        available = min(width - len(live) - starts_held() - len(planners),
                        cap - base - finished - reserved - len(planners))
        free = 0 if pressure or bound_reached or holding or closing else max(0, available)
        snapshot = (cap, base + finished, reserved, width, free, tasks, frozenset(skip))
        if getattr(args, "plain", False):  # T-13935: a CI log reads one flushed line per change as the run goes
            # Asked on every tick: a session that turns into a merge keeps its slot and its place, so no count below moves.
            plain_merging = _plain_lines(published, snapshot, plain_merging,
                                         {b.id for b, _ in to_merge} | {b.id for b in list(merging.values())})
        if snapshot != published:
            _publish_run(p, *snapshot[:3], roles=getattr(args, "role_caps", None), args=args,
                         slots=width, free=free, tasks=tasks, skipped=skip)
            published = snapshot

    def start(b, kept=None):
        """T-12441: True when b's start was taken on: its lane (lane new, unless kept) and its lane start run on start_pool,
        and finish() applies the outcome on this thread when the pool is done with it; False when the project lock is busy
        (b keeps its place, the pool asks again). kept: the lane b already has with work (T-6442), resumed in place."""
        if b.meta.get("run_batch") and _run_batch_held(p, b, skip, args,
                                                        cap - base - finished - reserved_units() - len(planners)):
            return True
        if _task_capped(p, b.id, skip, announce=False):
            return True
        cleared = _clear_return(p, b, resume=bool(kept))
        if not cleared:  # the project lock is busy (False: it keeps its place, the pool asks again), or a pilot holds the
            if cleared is not PILOT_HELD:
                if kept and b.id in skip:  # retry this worker's own unfinished exit under the normal busy-start cap
                    return busy_outcome(b, "project lock busy during resume")
                slanes.start_wait(p, b.id, "lock", 1)
            return cleared  # kept lane (PILOT_HELD: never resumed here, the resume loop drops it)
        fut = start_pool.submit(_checked_start, p, b, kept, lane_busy)
        starting[fut] = (b, kept)
        return True

    def busy_outcome(b, why):
        """T-7244: a busy start keeps its place, asked again until BUSY_STARTS_MAX of them, then held this run. T-12441: the
        same count for a session that did not launch, so a launch that always fails is not retried for ever."""
        busy_starts[b.id] = busy_starts.get(b.id, 0) + 1
        if busy_starts[b.id] < BUSY_STARTS_MAX:
            if "lock busy" in why or "lock is busy" in why:
                slanes.start_wait(p, b.id, "lock", 1)
            elif why == f"did not finish in {LANE_START_RUN_S:g} s":
                slanes.start_wait(p, b.id, "timeout", LANE_START_RUN_S)
            else:
                slanes.start_wait(p, b.id, "start_busy", BUSY_STARTS_MAX)
            print(f"{b.id}: its lane start is busy ({why}); asked again shortly", flush=True)
            return False  # the host's state, not the task's: it keeps its place, as for load
        _hold_out(p, skip, b.id, HOLD_BLOCKED)
        c.log_event(p, "run_escalated", task=b.id, data={"reason": HOLD_BUSY, "attempts": BUSY_STARTS_MAX})
        print(f"{b.id}: its lane start was busy {BUSY_STARTS_MAX} times ({why}); held this run", flush=True)
        return True

    def finish(b, kept, fut):
        """T-12441: applies one start the pool ran, on this thread: its lane, the busy and refused outcomes, then the
        session. False when b keeps its place (the pool asks again). The run's claim on the lane is released whatever
        the outcome, so a start that did not spawn its session leaves no claim behind."""
        made, path, kind, why, token = fut.result()  # _lane_start_work never raises
        try:
            return settle(b, kept, made, path, kind, why, token)
        finally:
            _release_claim(p, b.id, token)

    def settle(b, kept, made, path, kind, why, token):
        nonlocal bound_reached

        def release_empty_lane():
            # An unstarted lane hides its task from the next pick. Preserve resumed lanes and any work.
            if not kept and path and not _lane_has_work(p, path):
                _fm(p.root, "lane", "rm", b.id)
                lanes.pop(b.id, None)

        if isinstance(bound_reached, c.PolicyError):
            # Another start was refused, possibly in this same set of completed futures.
            release_empty_lane()
            return True
        if kind == "pressure":
            return False  # no lane or claim was made, a resume keeps its place
        if kind == "checked":  # TREE 2.2 (d): its contract holds one criterion more, so the next pass reads and starts it
            print(f"{b.id}: {why}, written before its builder", flush=True)
            return True
        if not kept and made is not None:
            # T-12004: any 'no new lane until …' is the host's load or memory (lanes._lift's own words name the bar)
            if made.returncode and lane_refused_for_host(made.stderr):
                # T-9085 review r5: a memory refusal is a deferral, not a drop or a failure: the task keeps its place, no
                # lane is made, the slot stays empty for this pass, and the next pass starts it once memory clears
                if "short of memory" in made.stderr and b.id not in mem_said:
                    mem_said.add(b.id)
                    print(f"fm run: {b.id}: deferred, memory short (no lane yet; asked again on a later pass)", flush=True)
                slanes.strain_wait(p, b.id, made.stderr, c.LOAD_BAR)
                return False  # load or memory is not the task's fault: it keeps its place and the pool asks again later
            if made.returncode and "lock busy" in (made.stderr or ""):
                # T-8639: after lane new exhausts its own lock retries, use the existing bounded busy policy.
                return busy_outcome(b, "lock busy")
            if made.returncode:
                _hold_out(p, skip, b.id, HOLD_REFUSED)  # never retry a lane that can't be made, or the run loops forever
                print(f"{b.id}: no lane ({made.stderr.strip()[:200]}); skipped this run", flush=True)
                return True
        if path:
            lanes[b.id] = path
        if kind == "held" or (path and path in busy_paths(own=b.id)):  # T-9797: a worker, a queued merge or a pilot round is in this lane now
            release_empty_lane()
            slanes.start_wait(p, b.id, "lane_held", 1)
            return False  # the task keeps its place and starts when the path frees, never a second worker in one lane
        if kind:
            release_empty_lane()
            if kind == "busy":  # the host's state or this start's own failure: counted, and held at the cap
                return busy_outcome(b, why)
            _hold_out(p, skip, b.id, HOLD_BLOCKED)  # refused: the gate's own reason blocks it, and no session is spent on it
            print(f"{b.id}: lane start refused: blocked ({why})", flush=True)
            try:
                r = _fm(p.root, "task", "block", b.id, f"fm run: its lane start was refused: {why}", timeout=120)
                if r.returncode:
                    print(f"fm run: couldn't block {b.id}: {(r.stderr or r.stdout).strip()[-200:]}", file=sys.stderr)
            except (OSError, subprocess.SubprocessError) as e:
                print(f"fm run: couldn't block {b.id}: {e}", file=sys.stderr)
            return True
        if _run_batch_held(p, b, skip, args, cap - base - finished) or _task_capped(p, b.id, skip):
            release_empty_lane()
            return True
        if closing:  # T-14641: this start was under way when the usage ran out: no session begins on the last of it
            release_empty_lane()
            return False
        b = _focused_tier(p, b, c.find_brief(p, b.id), token)
        found_at[b.id] = _exit_state(b, path) if kept else ""  # T-12815: only a session that leaves this as it is did nothing
        # T-8319: the worker's own session id, with a window on its task (pilotsig.fix_window, as the lane pilot's fix
        # session): the worker's hooks trust the task's drive skips only for that id, never for a shell that sets the name
        from sampo import pilotsig
        sid = str(uuid.uuid4())
        if not pilotsig.fix_window(p, b.id, sid, args.timeout * 60 + pilotsig.FIX_WINDOW_SLACK):
            release_empty_lane()
            return busy_outcome(b, "could not record the run window")
        cmd, proc, why, out = None, None, "", None
        from sampo import serverpool
        server = slot = None  # T-12796: the user's own server this worker runs on, and its slot there
        try:
            out = tempfile.TemporaryFile("w+", errors="replace")
            acct = accounts.pick_seeded()  # T-6403: the pool's account with the most headroom (None without a pool), its links made
            from sampo import ideas  # T-5706: a pool folder that is not ours to trust is not used; the user's own is
            if acct and ideas.config_dir_problem({"CLAUDE_CONFIG_DIR": acct["config_dir"]}):
                c.log_event(p, "account_untrusted", task=b.id, data={"account": acct["name"]})
                acct = None
            acct_env = {"CLAUDE_CONFIG_DIR": acct["config_dir"]} if acct else {}  # T-6403: the pool account rides on the worker env
            larger = bool(b.meta.get("resume_model") or (kept and slanes.resume_model(b)))  # T-7797: an escalated resume
            # T-12796: a free slot on another of the user's servers takes the worker; never one escalated to a larger model,
            # nor one whose last worker on such a server failed. It is chosen before the route: a route books a Claude model
            server, slot = (None, None) if larger or b.id in off_servers else serverpool.take(p, args)
            _on_server(p, b, server)
            route = (serverpool.worker_route(models, b.tier, server) if server else
                     _routed(p, b, models, args, resuming=bool(kept)))
            acct_of.pop(b.id, None)
            if acct and not server:  # a server's own refusal says nothing about an account
                acct_of[b.id] = acct["name"]
            cmd = _session_cmd(p, b, args, route, sid, cwd=path)
            advice = {} if kept else _runner_fix(p, b, cmd, sid)
            env = serverpool.worker_env(p, _session_env(b, args, sid, acct_env, lane=path), server)  # T-5894
            resume_detail = _resume_detail(b, path) if kept else None
            focus_gaps = []
            spend = _spend_hold(p, b.id, cmd)  # T-6504: every budget, read before the project lock is taken (T-12441)
            cmd, env = _spend_told(p, b.id, cmd, env)
            with contract.launch_lock(p) as balance:  # T-12441: the check and spawn share the project lock
                cur = c.find_brief(p, b.id)
                if not _contract_ok(cur, sid):
                    why = "missing goal, criteria or runnable brief"
                    _hold_out(p, skip, b.id, HOLD_PLAN_GAP)
                elif not _same_contract(b, cur):
                    why = "task contract changed during dispatch"
                    _hold_out(p, skip, b.id, HOLD_PLAN_GAP)
                elif _claim_contested(p, cur, token, kept):
                    why = "the task lost its lane or another worker took it during the start"
                elif cur.status == "planned" and (focus_gaps := _lane_gaps(p, cur, c.effective_autonomy(p))):
                    # T-6936: a retained start may have waited since admission. _same_contract excludes
                    # Interpretation and Approach. Check the live plan before consuming a return or launching.
                    why = "plan gate at focus: " + c.redact(c.gap_line(focus_gaps[0]))
                    _hold_out(p, skip, b.id, HOLD_PLAN_GAP)
                elif bound := balance.bound():
                    why = f"run contract {contract.said(bound)}"
                    _hold_out(p, skip, b.id, HOLD_BLOCKED)
                elif spend:
                    why = spend
                    _hold_out(p, skip, b.id, HOLD_BUDGET)
                else:
                    _runner_step(p.root, "runner_pre", path)  # T-13931
                    watches[b.id] = _TrunkWatch(p, path, b.id)
                    proc = _launch_lane_session(p, b, cur, cmd, resuming=bool(kept), cwd=path, stdout=out,
                                                stderr=subprocess.STDOUT, env=env, text=True, start_new_session=True)
                    if proc is None:
                        why = "resume instructions changed during dispatch"
        except BaseException as e:  # claude missing, or the route failed: the lane just made frees its task
            _spend_free(p, b.id)
            serverpool.release(slot)
            if out is not None:
                out.close()
            pilotsig.fix_window(p, b.id, only=sid)  # T-8319: no worker, no window
            release_empty_lane()
            if not isinstance(e, Exception):
                raise
            if isinstance(e, FileNotFoundError) and cmd and e.filename == cmd[0]:
                raise StartFatal(f"the claude binary {cmd[0]} is missing") from e  # not one task's: the run stops
            if isinstance(e, TypeError):
                _hold_out(p, skip, b.id, HOLD_BLOCKED)
                c.log_event(p, "run_escalated", task=b.id, data={"reason": "invalid session arguments", "attempts": 1})
                print(f"fm run: {b.id}: invalid session arguments (TypeError), held this run", file=sys.stderr, flush=True)
                return True
            if isinstance(e, TrunkUnsure):  # T-13991: this one start waits, never the whole run
                return busy_outcome(b, c.plain(c.redact(str(e)))[:200])
            if isinstance(e, c.PolicyError):
                # A launch refusal is final for this run. Raising here would be treated as a busy
                # start by the outer handler or interrupt another worker that already passed its checks.
                bound_reached = e
                return True
            if isinstance(e, StartPressure):
                return False  # a refill after host pressure consumes no busy retry
            if isinstance(e, c.LockTimeout):
                return busy_outcome(b, "the project lock is busy for the spawn")
            return busy_outcome(b, f"{type(e).__name__}: {c.plain(c.redact(str(e)))[:200]}")
        if proc is None:  # contested at the spawn: the task keeps its place and starts when the lane frees
            _spend_free(p, b.id)
            serverpool.release(slot)
            out.close()
            pilotsig.fix_window(p, b.id, only=sid)
            release_empty_lane()
            if focus_gaps:
                c.log_plan_gate_refused(p, focus_gaps, task=b.id, where="lane")
            print(f"{b.id}: its session was not started: {why}", flush=True)
            if b.id in skip:
                c.log_event(p, "run_contract_hold", task=b.id, data={"reason": why})
                return True
            slanes.start_wait(p, b.id, "lane_held", 1)
            return False
        if server:  # T-12796: the slot is the worker's process from here: it frees itself when that ends
            serverpool.bind(slot, proc.pid)
            print(f"{b.id}: on the server {c.fit(c.plain(server['name']), 40)}", flush=True)
        t0 = time.monotonic()
        ph(b.id)["wait"] = t0 - first_seen.get(b.id, t0)  # T-6434: from its first turn as the head to its session

        def watched(proc=proc, path=path, deadline=t0 + args.timeout * 60, tid=b.id):
            try:
                return watch(proc, path, deadline, tid)
            finally:  # T-8319: the window closes with its worker, not at its expiry
                pilotsig.fix_window(p, b.id, only=sid)
        live[watch_pool.submit(watched)] = (b, path, proc, out, t0)
        if kept:
            from sampo import cli
            try:
                _mark_resume(p, b.id, path, detail=resume_detail)
            except (c.LockTimeout, OSError, cli.UsageError) as exc:
                print(f"{b.id} launched but recovery stamp failed ({exc})", file=sys.stderr)
                _hold_out(p, skip, b.id, HOLD_BLOCKED)
        # Record the actual dispatch separately from route proposals, which may never spawn.
        _record_builder_spawn(cmd, route.get(b.tier))
        from sampo import budget as sbudget
        if "--session-id" in cmd and sid in cmd:
            session_hashes[b.id] = sbudget.session_hash(sid)
        requested = cmd[cmd.index("--model") + 1] if "--model" in cmd else None
        trial = {}
        if _batch_opt_in(p, args) and b.tier == "S" and (b.meta.get("run_batch") or not b.meta.get("batch")):
            trial["batch_trial"] = b.meta.get("batch") or []
        c.log_event(p, "run_lane", task=b.id, data={**trial, **advice, "live": len(live), "model": requested, "tier": b.tier,
                                                  "session_hash": session_hashes.get(b.id),
                                                  "resume": bool(kept), "criteria": len(b.acceptance())})
        return True

    def ended(b, path, proc, out, t0, code, why):
        nonlocal fails, limited
        tid = b.id
        guard = watches.pop(tid, None)
        if odd := guard.moved() if guard else None:
            _trunk_notice(p, tid, path, odd)
        if why == "paused":  # the outer handler stops and records every live lane, including this one
            if not _lane_has_work(p, path):
                _fm(p.root, "lane", "rm", tid)
            print(f"fm run: {tid}: stopped by fm pause --now; {c.PAUSED}", file=sys.stderr)
            sys.exit(STOPPED_EXIT)
        if why == "stalled":  # T-0447
            c.log_event(p, "run_stalled", task=tid, data={"minutes": args.stall, "lane": path})
        if why == "landed":  # T-8037: stopped by the look (its task closed with an idle lane); its slot is free now
            c.log_event(p, "run_landed", task=tid, data={"lane": path})
        out.seek(0)
        text = out.read()
        out.close()
        if why == "soft":  # T-10424: past its soft deadline: the work is kept as WIP and the lane resumes in this run
            wrapped = wrap_up.is_set()  # T-14641: the usage ends here, not the session's time
            _soft_stop(p, tid, path, args.timeout, text, early=wrapped)
            print(f"{tid} stopped before the usage ran out: its work is kept as WIP and it resumes after the reset" if wrapped
                  else f"{tid} reached its soft deadline ({int(SOFT_FRAC * 100)}% of the {args.timeout:g}-minute cap): "
                  "its work is kept as WIP and it resumes now", flush=True)
        _runner_step(p.root, "runner_post", path)  # T-13931
        key = session_hashes.pop(tid, None)
        timing = _session_time(t0)
        server = _server_of(p, tid)  # T-12796
        _, spent = _record_session(p, tid, text, key, path, finished=code == 0 and not why,
                                   claude=not getattr(args, "runner", None), killed=bool(why) or code is None,
                                   since=time.time() - (time.monotonic() - t0) - 1, own=bool(server))
        unchecked = _unchecked_exit(args, code, why, text)
        detail = f", {_UNCHECKED_REASON}" if unchecked else ""
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"== {c.now()} {tid} (lane {path}) exit {code}\n{c.redact(text)}\n")
        turns, run_stop = _worker_result(text, args, code, session_key=key)
        hit = not server and _pool_limit_hit(text, code)  # T-12796: the user's own server spends no plan: it is only busy
        stop = why or ("usage_limit" if hit else "unchecked_action" if unchecked else run_stop)
        well = _ended_well(text, code, stop)
        c.log_event(p, "run_session", task=tid, data={**turns, "lane": path,
                                                       **timing,
                                                       "parallel": len(live), "session_hash": key, "tokens": spent,
                                                       "exit": code, "stop": stop})
        done_ids.add(tid)
        ph(tid)["build"] += time.monotonic() - t0  # T-6434: the session's own time
        if hit and acct_of.get(tid):  # T-6403: that account is out until its window resets; the next start takes another
            try:
                accounts.fail_over(acct_of[tid])
            except (TimeoutError, OSError):  # the pool lock is busy or the registry is unwritable: the next start re-reads the pool, and this session's result stands
                pass
            c.log_event(p, "account_limit", task=tid, data={"account": acct_of[tid]})
            limited = limited or accounts.all_limited()  # the run stops for a limit only when no account is free
        else:
            limited = limited or hit
        after = c.find_brief(p, tid)
        refused = "" if hit else str(after.meta.get("start_refused") or "")  # T-7053: a gate refused the lane's start
        if after.status == "done" or (code == 0 and not why and _awaiting_land(after, path)):
            fails = 0  # (finished is counted when its lane lands)
            if after.meta.get("run_kept"):
                _mutate_waiting(p, tid, lambda x: x.meta.pop("run_kept", None))
            if odd or after.meta.get("trunk_moved"):  # T-13991: this one lane's merge waits until somebody has looked
                unlanded.add(tid)
                print(f"{tid}: its lane is kept and not merged until the notice about the trunk is lifted: {path}", flush=True)
                return
            if draining:  # T-9285: a due re-exec submits no merge: the lane is carried, and the new image merges it first
                to_merge.append((after, path))
                unlanded.add(tid)  # what waits on it still waits, as for a lane that is not landed
                return
            land_later(after, path)
            return
        worked = False
        try:  # T-3294 review: a timeout or OSError here must not end every live pool session (trunk's block() guards too)
            worked = _lane_has_work(p, path)
            freed = not worked and why != "soft" and _fm(p.root, "lane", "rm", tid).returncode == 0  # T-10424: kept to resume
        except (OSError, subprocess.SubprocessError) as e:
            print(f"fm run: couldn't remove {tid}'s lane: {e}", file=sys.stderr)
            freed = False
        # T-12796: a worker that broke on the user's own server says nothing about its task: the server is left alone for some
        # minutes, and with nothing built the task goes straight back, this run to the run's own server
        # (a spent turn limit or an action nobody could check is the model's or the project's, not the server's)
        broke = bool(server and not well and not refused and stop not in ("turn_limit", "unchecked_action")
                     and (freed or why not in ("soft", "landed", "timeout")))
        if broke:
            from sampo import serverpool
            serverpool.failed(server)
            off_servers.add(tid)
            print(f"fm run: the server {c.fit(c.plain(server), 40)} gets no worker for {serverpool.DOWN_S / 60:g} min: "
                  f"{tid}'s ended with an error ({stop or f'exit {code}'})", flush=True)
        requeued = broke and freed and after.status not in c.SET_ASIDE
        if requeued:
            done_ids.discard(tid)
        else:
            _hold_unfinished(p, skip, tid)  # not this run again (T-12250: until picked again); an empty lane frees it for the next
        stuck = freed and not requeued and not hit and not refused and after.status not in c.SET_ASIDE
        # T-6442: a lane kept with work (a timeout, a stall, a session that stopped early) is resumed in place once per
        # run, and by later runs, until lanes.RESUME_CAP (T-7797: the last one on lanes.RESUME_MODEL): the work is not thrown
        # away nor left for a person
        # T-14912: a session that ended well with everything committed and ticked is done: its lane goes to review now
        handed = bool(worked and code == 0 and not stop and not hit and not refused and _handed_back(after, path)
                      and _return_ticket(p, after, path))
        resume = (not freed and not hit and not refused and not handed and tid not in resumed
                  and after.status in ("active", "planned")
                  and slanes.resume_within_cap(after))  # T-7310: a review hand-back is capped by its own review_resumes
        # T-9685: any exit with work returns the lane, except one this run resumes in place (its start would clear the
        # stamps, and a pilot could take the lane between): that lane is stamped at its last exit, or at the next run's
        # start (_queue_kept: resumed again, or stamped past RESUME_CAP) when the run ends before the resume starts
        if worked and not resume:  # pin the assignment before checking the lock, including on the first attempt
            ticket = _return_ticket(p, after, path)
            if ticket and not _stamp_return(p, tid, path, expected=ticket):
                pending_returns[tid] = path  # the project lock was busy: asked again each pass, and at the pool's end
                return_tickets[tid] = ticket
        if freed and after.meta.get("run_kept"):
            _mutate_waiting(p, tid, lambda x: x.meta.pop("run_kept", None))
        elif handed:  # T-14912: a return, not an unfinished exit: no later scan takes it back before its review
            resumed.add(tid)
            with contextlib.suppress(c.LockTimeout):  # a busy lock leaves only the old notes, never ends the pool
                _mutate_waiting(p, tid, lambda x: [x.meta.pop(k, None) for k in ("run_kept", "resume_exit", "exit_state")])
        elif not freed:
            reason = stop or "unfinished"
            if why == "stalled":
                reason += f" silent>={args.stall:g}m"
            observed = code if code is not None else getattr(proc, "returncode", None)
            if type(observed) is int:
                reason += f" exit={observed}"
            early = why == "soft" and wrap_up.is_set()  # T-14641: no fault of the session: it counts as no timeout and no repeat
            found = found_at.get(tid, "")
            idle = _idle_state(found, _exit_state(after, path) if found else "", well and not refused)
            kept_brief = _remember_exit(p, after, path, why in ("timeout", "soft") and not early,  # T-10424: a soft stop is a timeout too (retry_hold, resume cap)
                                        detail="" if early else reason, idle=idle)
            resume = resume and kept_brief is not None and kept_brief.status in ("active", "planned")
        # a usage limit is waited out, a refused start is the plan's gap (blocked below): neither is a failure. Only a
        # session that left nothing is a miss: a lane kept with work (resumed now, by a later run, or landed by the
        # pilot) is progress and ends the row as a done task does, else 3 builders that stop before their close end
        # the run and every live lane drains (the runner exited 1 every 20 to 60 min, 70% of its slot time idle)
        # T-7275: a session that blocks its task with a diagnosis (no work, so no lane kept) changed the task's state:
        # progress. A block with no reason is an empty session, a miss like any other (dropped/deferred are decisions)
        diagnosed = after.status == "blocked" and bool(sblocked.last_block(after)[1])
        decided = after.status in ("dropped", "deferred")
        if worked or diagnosed or decided or why == "soft":  # T-7244: a lane kept with work is progress, resumed or not (blocked, recoveries
            fails = 0  # spent): the pilot or a person lands it; counting it ended the pool, and every live lane with it, twice an hour.
            # T-10424: so does a session stopped at its soft deadline, whose work is kept as WIP
        elif not hit and not refused and not requeued:
            fails += 1
        if resume:
            resumes.append((kept_brief, path))
            resumed.add(tid)
        # T-14832: a diagnosed block prints its reason early, where problems.kind (which keeps 120 characters) sees it
        block = c.fit(c.plain(c.redact(sblocked.last_block(after)[1])), 60) if after.status == "blocked" else ""
        print(f"{tid} built in its lane; it waits for its review in {path}" if handed else
              f"{tid} not finished in its lane ({after.status}{': ' + block if block else ''}, exit {code}{detail}); "
              + ("lane start refused: blocked" if refused and after.status not in c.SET_ASIDE
                 else "no progress: blocked" if stuck else "lane removed, back in the queue" if freed
                 else f"resumed in its lane {path}" if resume else f"lane kept with its work: {path}"), flush=True)
        if refused and after.status not in c.SET_ASIDE:  # T-7053: the gate's own reason, not a guess
            why = f"fm run: its lane start was refused: {refused}"
            try:
                r = _fm(p.root, "task", "block", tid, why, timeout=120)
                if r.returncode:
                    print(f"fm run: couldn't block {tid}: {(r.stderr or r.stdout).strip()[-200:]}", file=sys.stderr)
            except (OSError, subprocess.SubprocessError) as e:
                print(f"fm run: couldn't block {tid}: {e}", file=sys.stderr)
        elif stuck:  # T-0968: an empty lane is no progress, quarantined as a single session's is
            try:
                r = _fm(p.root, "task", "block", tid, f"fm run: no progress in its lane (exit {code}{detail})", timeout=120)
                if r.returncode:
                    print(f"fm run: couldn't block {tid}: {(r.stderr or r.stdout).strip()[-200:]}", file=sys.stderr)
            except (OSError, subprocess.SubprocessError) as e:
                print(f"fm run: couldn't block {tid}: {e}", file=sys.stderr)

    plan_pool, planners = ThreadPoolExecutor(max_workers=max(1, n)), {}  # T-9204: planning workers {future: (task, model)} on free slots
    tried = dict(getattr(args, "_plan_tried", None) or {})  # T-9204: {task: the last model a planning worker ran on}
    from sampo import lanes as slanes
    # T-8474: a handed width can grow the pool past n; threads start only when a watcher needs one
    watch_pool = ThreadPoolExecutor(max_workers=max(1, n, slanes.BUILDERS_MAX))
    merge_pool = ThreadPoolExecutor(max_workers=1)
    start_pool = ThreadPoolExecutor(max_workers=max(1, START_WORKERS))  # T-12441: a fill's lane starts run this many at once
    idle_slots = _IdleSlots()
    last_held = ""  # T-6487: the last hold-back tally printed
    last_finish = []  # T-8883: the finish work last named as holding slots
    last_at_once = None  # T-10412: the running set last printed: 'running N at once' says it on a change only
    metric = _MetricLog(_metric_path(log))  # T-10412: the per-minute request-to-start row, beside the run log
    # unlanded: finished tasks whose lane was kept, not merged: what waits on them waits on (T-8029: cmd_run calls the pool
    # again after each pass, so the set is carried in args, and pruned each pass to the lanes that still wait to land)
    unlanded, idle = set(getattr(args, "_unlanded", None) or ()), 0
    resumes, resumed = [], set()  # T-6442: (brief, kept lane) to start again in place; tasks resumed this run
    busy_starts = {}  # T-7244: task -> its lane starts this run that timed out or met a busy lock
    mem_said = set()  # T-9085 review r5: the tasks whose memory deferral was already named in this run's log
    phases, first_seen, planned = {}, {}, set()  # T-6434: each lane's phase seconds; T-6426: heads planned this run
    gapped = _PLAN_GAPS.setdefault(p.root, {})  # T-7148: {task id: when the planning pass left it unscoped}; _replan_due frees it again (T-13932: kept over the run's passes)
    scoped_at_gap = set()  # T-9691: gapped heads that already had a scope when a lane gap held them (PLAN_RETRY, no shortcut)
    for tid, age in _refused_lately(p).items():  # T-10265: another run's refusal; a run asked for this very task tries it
        if tid != only and tid not in gapped:
            _hold_out(p, skip, tid, HOLD_PLAN_GAP)
            gapped[tid] = time.monotonic() - age
            planned.add(tid)
            if c.find_brief(p, tid).meta.get("scope"):
                scoped_at_gap.add(tid)
    waited = set()  # T-9691: heads the pool waited PLAN_RETRY for with nothing live (_replan_wait): once each, this run
    retry_note = f"planned again in {_retry_span(PLAN_RETRY)}, or once it has a scope"
    slot_s = idle_s = 0.0  # T-6434: the pool's slot seconds, and those no lane held
    yielded = set()  # T-7190: heads this pick passed over (no lane takes them yet), so the next head gets the slot
    wide_hold = {}  # T-6419: {tid: [first-held monotonic, wakes passed over]} for the queued wide tasks: their wait
    wtrace = {}  # T-6419: one pass's traced pick reasons, read at the next pass's start to count the wide holds
    plan_calls = [0]  # T-10472: planning calls the busy pool made ahead of its slots this run (PLAN_AHEAD_CALLS)
    to_merge, draining = [], False  # T-9285: finished lanes whose merge a due re-exec held back: (brief, lane path), carried

    def ph(tid):
        return phases.setdefault(tid, dict.fromkeys(PHASES, 0.0))

    def land_later(b, path):  # T-9285: one finished lane's merge, queued on the one merge worker; its path is kept for a carry
        lanes[b.id] = path
        beat(p, "run", 2 * 3600, f"{b.id}: merging its lane")  # gates may take an hour
        merging[merge_pool.submit(_timed_land, p, b.id, path, ph(b.id))] = b
    hand = getattr(args, "_handoff", None) or {}  # T-7360: the previous image's live sessions, adopted by pid once
    args._handoff = None
    # T-7360: the bookkeeping a re-exec must not forget: a usage limit stays hit, a kept lane's dependents stay held
    limited = limited or bool(hand.get("limited"))
    for cur, key in ((unlanded, "unlanded"), (resumed, "resumed"), (planned, "planned"), (yielded, "yielded"),
                     (off_servers, "off_servers")):
        cur.update(hand.get(key) or ())
    _restore_pending(hand, skip, resumed)
    tickets = hand.get("pending_returns")
    if tickets and isinstance(tickets, dict):
        occupied = {h["tid"] for k in ("live", "to_merge") for h in hand.get(k) or ()}
        occupied.update(hand.get("waiting_resumes") or ())
        occupied_paths = {h.get("path") for k in ("live", "to_merge") for h in hand.get(k) or ()}
        for b in c.load_briefs(p):
            if b.id in occupied or not tickets.get(b.id):
                continue
            path = _assigned_path(b)
            resumed.add(b.id)  # only the exit is pending, never a second launch
            if path not in occupied_paths and _return_ticket(p, b, path) == tickets[b.id]:
                pending_returns[b.id] = path
                return_tickets[b.id] = tickets[b.id]
    busy_starts.update(hand.get("busy_starts") or {})
    gapped.update(hand.get("gapped") or {})
    scoped_at_gap.update(hand.get("scoped_at_gap") or ())
    waited.update(hand.get("waited") or ())
    for tid, until in (hand.get("plan_slot_wait") or {}).items():
        if tid in gapped and type(until) in (int, float) and until <= time.monotonic() + LOAD_RETRY_S:
            _PLAN_SLOT_WAIT[p.root, tid] = until
    announced_wait = set()
    plan_calls[0] = max(plan_calls[0], int(hand.get("plan_calls") or 0))  # T-10472: the ahead-planning cap spans a re-exec
    for h in hand.get("live") or []:
        try:  # the lane output the last image wrote to; the sessions this image starts must not inherit it
            os.set_inheritable(h["out"], False)
            out = os.fdopen(h["out"], "w+", errors="replace")
        except (OSError, TypeError, ValueError):  # a lost fd loses the output's head, never the session
            import tempfile
            out = tempfile.TemporaryFile("w+", errors="replace")
        proc = _Adopted(h["pid"])
        hashes = hand.get("session_hashes")
        key = hashes.get(h["tid"]) if isinstance(hashes, dict) else None
        if isinstance(key, str) and re.fullmatch("[0-9a-f]{24}", key):
            session_hashes[h["tid"]] = key
        b = c.find_brief(p, h["tid"])
        if b is None:  # no brief to land: its session is stopped, as a run's own is
            _stop(proc)
            _record_stopped(p, h["tid"], out, session_hashes.pop(h["tid"], None), h["path"], args)
            out.close()
            continue
        _spend_hold(p, b.id, force=True, held=h.get("spend"))
        if b.id not in watches:
            try:
                watches[b.id] = _TrunkWatch(p, h["path"], b.id, (hand.get("trunk") or {}).get(b.id))
            except (c.PolicyError, OSError, ValueError, TypeError) as e:
                print(f"fm run: {b.id}: its end is not checked against the trunk ({c.fit(c.plain(str(e)), 200)})", file=sys.stderr, flush=True)
        live[watch_pool.submit(watch, proc, h["path"], h["t0"] + args.timeout * 60, b.id)] = (b, h["path"], proc, out, h["t0"])
    for m in hand.get("to_merge") or []:  # T-9285: the merges the old image carried are queued first, before any new work
        b = c.find_brief(p, m.get("tid", ""))
        if b is not None and m.get("path") and (b.status == "done" or _awaiting_land(b, m["path"])):
            land_later(b, m["path"])
    pin0 = _pin_sha()  # T-7360: a control pin that moves while this run goes on is a reason to re-exec too
    retry_at = 0.0  # T-7360: a refused re-exec is asked again after CODE_CHECK_S, not every wake
    own = getattr(args, "max", left)
    aimd = getattr(args, "_aimd", None) or AimdWidth(_pool_cap(p))  # T-8897: the intake width, carried across this run's passes
    args._aimd = aimd
    base = own - left  # the tasks this run's earlier images finished: a handoff carries the total
    published = None  # T-9715: the run state last written for `fm run --max` (cap, finished, running)
    plain_merging = set()  # T-13935: the tasks --plain last said were merging
    said = None  # T-9715: the capped-room line last printed: (cap, runnable waiting)
    scanned_cap, recount_at = None, 0.0
    # lanes earlier runs kept with work go first; after a re-exec, never one already live or resumed (T-7360)
    # T-9685: the lanes this run resumes are queued before any return is stamped (_queue_kept), so the pilot cannot take one
    scan_busy = False
    discover_at = None  # defer the initial scan when an adopted pool already occupies every slot
    pressure = ""
    inherited = {lb.id for lb, *_ in live.values()}
    busy_start = False  # T-12441: a start the pool applied as busy: the next pass waits as for a deferred start
    consumer = None
    try:
        from sampo import bus, returnjobs
        if not only:
            consumer = returnjobs.register(p)
        while True:
            if not only:
                bus.steering_tick(p)
            _report_overload(args, log, p=p)
            if not bound_reached:
                # Defer the receipt write until after the pool drains. Lock contention
                # while recording the bound must not terminate a live session.
                bound_reached = contract.over(p, freeze=False)
            # Hold new assignments, never supervision, returns, the handoff or running merges.
            was_held = bool(pressure)
            pressure = "" if bound_reached else slanes.queue_pressure(p)
            if pressure and not was_held:
                print(f"fm run: waiting before new starts: {pressure}", flush=True)
            was_closing, closing = closing, None if only or bound_reached else _closing(args)
            if closing and not was_closing:
                print(f"fm run: no new starts, stopping at a clean point: {closing['line']}", flush=True)
            if closing and closing["now"]:
                wrap_up.set()
            elif not closing:  # the week was reset while sessions ran on
                wrap_up.clear()
            if not pressure and not closing and not bound_reached and not only:
                with contextlib.suppress(Exception):  # T-7311: a sweep's start never ends the run's pass
                    _pilot_sweep_tick(p, p.root)
                _fix_wait_tick(p)
            for ptid, ppath in list(pending_returns.items()):  # T-9685: a return the lock kept from stamping is asked again
                if retry_return(ptid, ppath):
                    pending_returns.pop(ptid, None)
            draining = not bound_reached and _reexec_due(pin0) and time.monotonic() >= retry_at
            if not pressure and not draining and not bound_reached and not only:
                _orphan_tick(p, args)
                bigjoin.tick(p, args)  # TREE 2.3: off unless `sampo big join on`; its own process
            if draining:  # the queued merges are cancelled (one under way is not) and carried to the re-exec's image
                for fut in [f for f in list(merging) if f.cancel()]:
                    after = merging.pop(fut)
                    to_merge.append((after, lanes[after.id]))
                    unlanded.add(after.id)
            elif to_merge:  # T-9285: the drain is off (the control pin moved back, or a refused exec's wait): they land here
                for b, path in to_merge:
                    land_later(b, path)
                to_merge.clear()
            # T-12433: a drain holds the free slots only once no merge is under way, the tick it can exec in. While a
            # running merge (a lane pilot's can take 25+ min) keeps the exec off, the slots fill as usual: a lane started
            # now is carried in the handoff like any live one, so the exec waits no longer for it
            holding = draining and not merging
            refresh_busy()  # T-12441: the pool's starts read the live and merging lanes as of this pass
            running = running_now()  # a lane waiting to merge still holds its files; T-12441: and a start pending on the pool
            aimd.recap(_pool_cap(p))  # T-8897 review: a cap raised mid-run reaches the intake width (T-8474 hands it)
            width = min(_live_width(p, args, n, limited), aimd.width)  # T-8474: a later sampo run --parallel N widens or narrows this pool; T-8897: and the AIMD intake width bounds it
            # the carried merges count toward --max: they land in this image or the next, so no new lane takes their place
            cap = _run_cap(p, own)  # T-9715: a raise of --max made since the last tick is read here, not at the pool's start
            # --max's room, all of it: a planning worker counts, and so does a pending start (its slot is taken already)
            reserved_count = reserved_units()
            cap_room = 0 if bound_reached else cap - base - finished - reserved_count - len(planners)
            room = min(width - len(live) - len(planners) - starts_held(), cap_room)  # T-9204: a planning worker holds its slot
            pressure_wait = bool(pressure and room > 0 and not holding and not limited and fails < FAILS_MAX and not _held(p))
            if pressure or closing:
                room = 0
            # T-10412: this tick's request-to-start row: the free slots and live lanes as the tick found them (before it
            # starts any), the runnable count and the held-back pass's tally
            free_slots, live_now, tick = max(0, room), len(live), {}
            publish_slots()
            # T-9006: a kept or parked lane may arrive after startup. Scan at most once per code check
            # when a slot can take it, preserving every prior hold, live assignment and recovery cap.
            if discover_at is None:
                discover = not pressure and not bound_reached and not holding and (not live or room > 0)
            else:
                discover = (room > (0 if scan_busy else len(resumes)) and not draining and not limited and not busy_start
                            and fails < FAILS_MAX and time.monotonic() >= discover_at
                            and len(merging) < slanes.unmerged_max() and not _held(p))
            if discover:
                occupied = inherited | {b.id for b in running} | planning_now() | done_ids | set(pending_returns)
                try:
                    resumes.extend(_queue_kept(p, skip, resumed, occupied, pending_returns, return_tickets))
                    scan_busy = False
                except c.LockTimeout:  # T-9858: a whole-scan timeout must not tear down the live pool
                    if not scan_busy:
                        print("fm run: project lock busy during lane recovery, retrying before new starts", file=sys.stderr)
                    scan_busy = True
                discover_at = time.monotonic() + CODE_CHECK_S
            # Only the informational estimate is rate limited. Read --max and fill slots on every wake.
            if (not pressure and not bound_reached and cap_room <= 0 and width > len(live) + len(planners) + starts_held() and not draining
                    and (cap != scanned_cap or time.monotonic() >= recount_at)):
                waiting = _runnable_waiting(p, set(skip) | planning_now(), running)
                scanned_cap, recount_at = cap, time.monotonic() + CODE_CHECK_S
                if waiting and (cap, waiting) != said:
                    said = (cap, waiting)
                    print(f"fm run: --max {cap} reached, {waiting} runnable wait (estimate before lane checks), "
                          f"{width - len(live) - len(planners) - starts_held()} slot(s) free: raise it "
                          f"with `fm run --max N` while this run is live", flush=True)
            deferred, busy_start = pressure_wait or (busy_start and not bound_reached), False
            finishing = 0  # T-8883: the free slots finish work takes this pass
            if scan_busy and room > 0:
                # The scan may have taken a lane back before timing out. Picking it as fresh work would duplicate it.
                # Supervise existing sessions until the next bounded scan, with the usual idle retry limit.
                room = 0
                deferred = not limited and fails < FAILS_MAX and not _held(p)
            # T-6419: count the wide tasks the last traced pick said 'waits for an empty pool' one more wake; drop the
            # one that started ('free') or left the queue (skipped, done or gone). Every wake counts, not only the ones
            # with a free slot: held past WIDE_HOLD_WAKEUPS wakes or WIDE_HOLD_S seconds a wide task is due, and the
            # picks below give it its quiet slot — _batch holds the narrow tasks overlapping it until its lanes drain
            for tid, (why, _d) in wtrace.items():
                if why == "wide: waits for an empty pool":
                    t0, wakes = wide_hold.get(tid, (time.monotonic(), 0))
                    wide_hold[tid] = [t0, wakes + 1]
                elif why == "free":
                    wide_hold.pop(tid, None)
            wtrace.clear()
            for tid in list(wide_hold):
                wb = c.find_brief(p, tid)  # started, skipped, done or gone: its clock waits for nothing
                if wb is None or wb.status != "planned":
                    wide_hold.pop(tid)
            now_m = time.monotonic()
            quiet = tuple(tid for tid, (t0, wakes) in wide_hold.items()
                          if wakes >= WIDE_HOLD_WAKEUPS or now_m - t0 >= WIDE_HOLD_S)
            if (room > 0 and len(merging) < slanes.unmerged_max()  # T-10336: SAMPO_UNMERGED_MAX; back-pressure: the merges are the narrow part
                    and not limited and fails < FAILS_MAX and not _held(p) and not holding):  # T-12433: no new lane on the exec's tick
                urgent_offered = urgent_started = False
                while resumes and room > 0:  # T-6442: take back a lane before starting fresh work
                    if room == 1 and not only and not urgent_offered:
                        # Eligibility is not admission. A full local planner or a refused budget
                        # leaves the slot available for this resume on the very same tick.
                        urgent_offered = True
                        busy_ids = {b.id for b in running_now()} | unlanded
                        urgent_started = _plan_urgent_wanted(p, planners, tried, busy_ids, plan_pool=plan_pool,
                                                             avoid=busy_ids | done_ids | resumed | yielded)
                        if urgent_started:
                            break  # charge this slot alongside ordinary urgent dispatch below
                    # T-9797: one worker per lane path. A resume whose path a live worker, a queued merge or a pilot round
                    # holds waits in line while the next one goes on; a lane that is gone (its sibling landed it) starts
                    # its task in a new lane, as its work is landed
                    held = busy_paths()
                    nxt = next((i for i, (_, rp) in enumerate(resumes) if not rp or rp not in held), None)
                    if nxt is None:  # every queued resume waits on a held lane: deferred, so the pool waits instead of spinning
                        deferred = True
                        break
                    rb, rpath = resumes.pop(nxt)
                    # The unfinished hold keeps this task out of fresh picks. It does not cancel the one
                    # in-place resume queued by ended(), including when clearing the return meets a busy lock.
                    hold = getattr(skip, "holds", {}).get(rb.id)
                    if rb.id in skip and not (hold and _hold_reason(hold) == HOLD_UNFINISHED):
                        continue
                    if rpath and not os.path.isdir(rpath):
                        rpath = None
                        _mutate_waiting(p, rb.id, lambda x: x.meta.pop("run_kept", None))
                        print(f"{rb.id}: its lane landed with another task's; starting it in a new lane", flush=True)
                    elif rpath and rb.meta.get("lane_started"):
                        # T-6936: this resume skips lane start. Check the gate its focus will apply before
                        # clearing return stamps or charging a worker. A held lane is never autofilled.
                        current = c.find_brief(p, rb.id)
                        if current and current.status == "planned" and (gaps := _lane_gaps(p, current, c.effective_autonomy(p))):
                            _hold_out(p, skip, rb.id, HOLD_PLAN_GAP)
                            c.log_plan_gate_refused(p, gaps, task=rb.id, where="lane")
                            print(f"{rb.id}: held before resume: {c.redact(c.gap_line(gaps[0]))}; "
                                  "update the plan before the next run", flush=True)
                            continue
                    res = start(rb, rpath)
                    if rb.id in skip and getattr(skip, "holds", {}).get(rb.id) != hold:
                        continue  # this attempt itself installed a hold (e.g. the busy-start cap)
                    if res is PILOT_HELD:  # T-9685: a lane pilot owns this lane now: dropped from this run's resumes (resumed
                        # already holds it, so no head takes it either); a later run queues it again if the pilot gives it back
                        print(f"{rb.id}: a lane pilot holds its kept lane, not resumed", flush=True)
                        continue  # no slot taken and no wait: the free slot goes on to the next resume or a new task
                    if not res:  # T-7244: its lane start was busy: resumed after the next wakeup
                        resumes.insert(0, (rb, rpath))
                        deferred = True
                        break
                    if rpath:
                        print(f"{rb.id}: resuming in its lane {rpath}", flush=True)
                    room -= 1
                running = running_now()  # T-12441: the resumes this pass just started are pending: not picked again below
                every = _refresh_plans(p, c.load_briefs(p), planned, only=only)  # T-10472: a stale plan is void before any slot starts on it
                _stage_tick(p)
                unlanded &= _still_unlanded(p, every, unlanded, busy_paths() if unlanded else ())  # T-8029: a lane the land took releases its dependents
                unmerged = {b.id for b in running} | unlanded  # "done" is not landed: its dependents start on a stale base
                if not only and not deferred:  # T-8883: reviews and fixes under way come before a new task
                    finishing, work = _finish_slots(p, room, every, {b.id for b in running})
                    room -= finishing
                    if work != last_finish:
                        last_finish = work
                        if finishing:
                            print(f"fm run: {finishing} slot(s) go to finish work first: {c.joinmore(work, 4)}", flush=True)
                _readmit_held(p, skip, pool_briefs=every)  # recheck dependencies before selecting a free lane
                for tid in _replan_due(gapped, every, time.monotonic(), scoped_at_gap, p):  # T-7148: a planning gap is not the whole run
                    gapped.pop(tid, None)
                    _PLAN_SLOT_WAIT.pop((p.root, tid), None)
                    scoped_at_gap.discard(tid)
                    skip.discard(tid)
                    planned.discard(tid)
                reserved = skip | planning_now()
                if only:
                    reserved.update(x.id for x in every if x.id != only)
                _fill_scopes(p, every, reserved, told)
                waiting = {b.id for b in every if unmerged & set(c._deps(b))}  # kept, not merged: held while it waits
                avoid = reserved | {b.id for b in running} | done_ids | waiting | resumed | yielded
                if only:
                    avoid = Skip(avoid, only=only)
                lanes_free = min(width - len(live) - len(planners) - starts_held(), cap_room)
                if (room <= 0 and not finishing and planners and lanes_free > 0 and not deferred and not holding and not limited  # T-13932: a merging drain still preempts
                        and fails < FAILS_MAX and not _held(p) and len(merging) < slanes.unmerged_max()):  # T-10336: the env cap
                    # T-9204: the planning workers hold every free slot: a head that one slot would start takes the newest's
                    pre = _next_runnable(p, avoid, told, fit)
                    if pre and _batch(p, pre, avoid, 1, running) and _plan_preempt(planners):
                        room += 1
                if urgent_started or (room > 0 and not only and not urgent_offered
                                      and _plan_urgent_slot(p, every, avoid - skip, plan_pool, planners, tried)):
                    avoid.update(planning_now())  # the new worker can publish its plan before the pick reloads
                    room -= 1  # T-12329: one slot runnable work never takes goes to planning an urgent capture
                if room > 0 and not only and not deferred:
                    _slate_tick(p, args)  # T-13515: a finished batch's place is taken by the next before the pick
                head = _next_runnable(p, avoid, told, fit, retry=True) if room > 0 and not deferred else None
                if head:
                    first_seen.setdefault(head.id, time.monotonic())  # T-6434: its wait starts when it first heads the queue
                batch = _batch(p, head, avoid, room, running, quiet=quiet, trace=wtrace) if head else []
                if head and not batch and c.is_big(head) and head.id not in planned:  # T-8466: a big head plans itself
                    planned.add(head.id)
                    t_p = time.monotonic()
                    try:
                        gap = plan_big(p, head)  # one call, gated by big check, expanded on a pass; the children are the queue
                    except Exception as e:  # noqa: BLE001 - a planning pass that fails names its gap; the run goes on
                        gap = f"{head.id}: big plan: the planning pass failed ({type(e).__name__})"
                    ph(head.id)["plan"] += time.monotonic() - t_p
                    # never a lane itself: a gap waits PLAN_RETRY, an expanded one is done as a parent
                    _hold_out(p, skip, head.id, HOLD_PLAN_GAP)
                    if gap:
                        gapped[head.id] = time.monotonic()
                        print(f"{gap}; {_retry_note(p, head.id, retry_note)}", flush=True)
                    continue
                gap, planned_now = "", False
                if head and not batch and head.id not in planned:  # T-6426: a free slot plans the head once before any skip
                    group = [head] if only else _plan_group(p, head, every, avoid | planned, room)
                    planned_now, t_p = True, time.monotonic()
                    try:
                        gaps = plan_heads(p, group)
                    except Exception as e:  # noqa: BLE001 - a planner that fails names its gap; the run goes on
                        gaps = {head.id: f"{head.id}: no scope: the planning pass failed ({type(e).__name__})"}
                    planned.update(b.id for b in group if b.id in gaps)  # a task the failed call never answered is not planned
                    ph(head.id)["plan"] += time.monotonic() - t_p  # T-6434: the planning pass's own time
                    gap = gaps.get(head.id, "")
                    for b in group[1:]:  # a queued task the pass could not scope waits PLAN_RETRY, as a head would
                        if gaps.get(b.id):
                            _hold_out(p, skip, b.id, HOLD_PLAN_GAP)
                            gapped[b.id] = time.monotonic()
                            if b.meta.get("scope"):  # T-9691: scoped before the gap: PLAN_RETRY, no shortcut
                                scoped_at_gap.add(b.id)
                            print(f"{gaps[b.id]}; {_retry_note(p, b.id, retry_note)}", flush=True)
                    if len(group) > 1:
                        scoped = len(_scoped_members(group, gaps))
                        print(f"fm run: planning pass scoped {scoped} of {len(group)} queued task(s)", flush=True)
                    head = c.find_brief(p, head.id)  # the pass wrote the scopes: pick from the briefs as they are now
                    batch = _batch(p, head, avoid, room, running, quiet=quiet, trace=wtrace)
                if head and not batch and planned_now and gap and not head.meta.get("scope"):
                    # T-7054: a head the pass could not scope waits PLAN_RETRY; the pool goes on
                    _hold_out(p, skip, head.id, HOLD_PLAN_GAP)
                    gapped[head.id] = time.monotonic()
                    print(f"{head.id}: no lane can take it ({gap}); {_retry_note(p, head.id, retry_note)}", flush=True)
                    continue
                # T-7053: a plan gap is a head no lane takes here too, serve or not: skipped, or cmd_run calls the pool for it forever
                # its own name: `gapped` is the run's {task id: gap time} (T-7148); a bool there crashed the next pass
                lane_gap = bool(head and not batch and not serving and _lane_gaps(p, head, c.effective_autonomy(p)))
                if head and not batch and (serving or lane_gap) and not _batch(p, head, avoid, 1, [], landing=False):
                    # T-6409: a head no lane will ever take (no scope, L, held): beside serve there is no main-checkout
                    # session for it, so skip it and pick again, or the pool returns and is called for it forever
                    _hold_out(p, skip, head.id, HOLD_PLAN_GAP)
                    held = _lane_gaps(p, head, c.effective_autonomy(p))  # T-9691: the gap a lane start refuses, named
                    note = retry_note
                    if not head.meta.get("scope"):  # T-7148: one a scope would let in is tried again once it has one
                        gapped.setdefault(head.id, time.monotonic())
                    elif held:  # T-9691: a scoped head a lane gap holds is planned again after PLAN_RETRY, not skipped for the run
                        gapped.setdefault(head.id, time.monotonic())
                        scoped_at_gap.add(head.id)
                        note = f"planned again in {_retry_span(PLAN_RETRY)}"
                    print(f"{head.id}: no lane can take it ({_skip_reason(gap, held)}); "
                          + (_retry_note(p, head.id, note) if head.id in gapped else "skipped this run"), flush=True)
                    continue
                if (room > 0 and head and not batch and len(yielded) < PICK_SCAN_MAX
                        and not _file_blocked(p, head, running, every)):
                    # T-7190: a head no lane takes yet (deps open, or now planned but not free) yields the slot to the
                    # next head, which the planning pass also reaches; before, the pool slept until a lane ended
                    yielded.add(head.id)
                    continue
                if room > 0 and head and not batch and not only:
                    # T-7702: a head the yield can't move past (it shares a lane's files, or the yields ran out) left
                    # every free slot empty until a lane ended; the slots now go to queued tasks clear of its files
                    batch = _batch(p, head, avoid, room, running, past=True, quiet=quiet, trace=wtrace)
                    if batch:
                        print(f"fm run: {head.id} can't start yet; starting {len(batch)} free task(s) past it: "
                              f"{', '.join(b.id for b in batch)}", flush=True)
                if room > 0 and not batch and not deferred and not only:
                    for b in _plan_backlog(p, every, avoid, planned, skip, gapped, retry_note, scoped_at_gap=scoped_at_gap):
                        batch = _batch(p, b, avoid, room, running, quiet=quiet, trace=wtrace)
                        if batch:
                            break
                if room > 0 and not batch and not deferred:  # T-9204: a free slot still no batch: a planning worker takes a gapped head
                    # T-12955: scoped heads held for a timed fill already have a planner. A worker may
                    # still scope an unscoped head and wake its next pass early (_replan_due).
                    worker_avoid = (avoid - skip) | scoped_at_gap | planning_now()
                    if only:
                        worker_avoid.update(x.id for x in every if x.id != only)
                    for tid, model in _plan_worker_heads(p, every, worker_avoid, tried, room):
                        if not _plan_start(p, plan_pool, planners, tid, model):
                            break  # the budget refused: no more workers this pass
                        room -= 1
                if room > 0 and not batch:  # T-6487: a free slot nothing fills says why, once per change
                    try:
                        # Union and difference return plain sets. Keep actual hold reasons on the
                        # scheduler's snapshot, excluding expired holds on readmitted tasks.
                        reasons = {tid: h for tid, h in getattr(skip, "holds", {}).items() if tid in skip}
                        excluded = Skip(avoid - yielded, reasons)
                        if idle_slots.enabled:
                            tick["diagnose"] = True
                        held = _held_back(p, excluded, running, head, unlanded, yielded, out=tick,
                                          waiting=waiting - skip - done_ids - resumed, cures=True)
                    except Exception as e:  # noqa: BLE001 - a tally never stops the run
                        held = f"unreadable ({type(e).__name__})"
                    beside = f"; {len(planners)} slot(s) planning" if planners else ""  # T-9204: the slots a worker holds
                    if (held, beside) != last_held:
                        last_held = (held, beside)
                        print(f"fm run: {room} slot(s) free, none filled{beside}; queue: {held or 'empty'}", flush=True)
                if len(batch) > 1 or live:  # T-10412: said on a change of the running set, not at every tick
                    line, last_at_once = _at_once_line([x.id for x in [b for b, *_ in live.values()] + batch], last_at_once)
                    if line:
                        print(line, flush=True)
                if batch and _batch_opt_in(p, args):
                    space = cap - base - finished - reserved_units() - len(planners) - sum(map(_run_units, batch[1:]))
                    try:
                        batch[0] = _group_run(p, batch[0], avoid | {x.id for x in batch[1:]},
                                              running + batch[1:], quiet, space, args)
                    except c.LockTimeout:
                        deferred = True
                        batch = []
                if batch:
                    tick["runnable"] = len(batch)
                for b in batch:
                    if not start(b):
                        deferred = True  # the host is loaded: leave the slot empty, ask again after the next wakeup
                        break
                if batch:
                    beat(p, "run", args.timeout * 60, " ".join(b.id for b, *_ in live.values()))
            if (not pressure and not closing and not only and not bound_reached and len(live) + starts_held() >= n
                    and not draining and not deferred and not resumes):
                busy = skip | planning_now() | {b.id for b in running} | done_ids | resumed | yielded
                _plan_ahead(p, c.load_briefs(p), busy, planned, skip, gapped, retry_note, plan_calls,
                            scoped_at_gap=scoped_at_gap)
            # A planner or resume can take a slot before the tally. Reset on any such progress.
            if idle_slots.enabled:
                idle_slots.observe(p, tick if room == free_slots and not deferred and not draining else {}, time.monotonic())
            publish_slots()
            metric.row(tick.get("runnable"), free_slots, live_now, tick.get("tally") or {},  # T-10412: once a minute at most
                       readmit=_readmits(skip))  # T-12250: the re-admits so far this run
            # T-7360, T-9285: changed code (or a moved pin) is taken on at a round boundary: no merge under way and no finished
            # watcher waiting to be processed (exec ends the watcher threads), so nothing is lost by the new image. The queued
            # merges were cancelled above and go in the handoff: the new image merges them first. Idle runs take it too.
            # T-12441: a due exec waits for the pending starts too: each lands in live first, so the handoff carries its lane
            if draining and not merging and not starting and not any(f.done() for f in live) and not planners:  # T-9204: a worker's plan is not lost
                carried = {"limited": limited, "unlanded": sorted(unlanded), "resumed": sorted(resumed),
                           "off_servers": sorted(off_servers),
                           "waiting_resumes": _pending_resumes(resumes), "session_hashes": session_hashes,
                           "pending_returns": {k: return_tickets[k] for k in pending_returns if return_tickets.get(k)},
                           "planned": sorted(planned), "yielded": sorted(yielded), "busy_starts": busy_starts,
                           "gapped": gapped, "scoped_at_gap": sorted(scoped_at_gap), "waited": sorted(waited),
                           "plan_slot_wait": {tid: _PLAN_SLOT_WAIT[p.root, tid] for tid in gapped
                                              if (p.root, tid) in _PLAN_SLOT_WAIT},
                           "plan_calls": plan_calls[0],
                           "trunk": {x[0].id: watches[x[0].id].carried() for x in live.values() if x[0].id in watches},
                           "to_merge": [{"tid": b.id, "path": path} for b, path in to_merge]}
                if not _hand_over(p, args, live, skip, told, fails, base + finished, extra=carried):
                    retry_at, draining = time.monotonic() + CODE_CHECK_S, False  # refused: the next pass lands the carried merges here
                    continue  # the next round starts the work this one held back (draining is off for CODE_CHECK_S)
            if not live and not merging and not planners and not starting:  # T-9204: a planning worker still runs: the wait below takes its result
                for ptid, ppath in list(pending_returns.items()):  # T-9685: the pool's last try waits the lock as a run's write does
                    if not retry_return(ptid, ppath, wait=None):
                        break  # one lock, so one busy answer means every pending tid waits (not one LOCK_WAIT each)
                    pending_returns.pop(ptid, None)
                if closing:  # T-14641: nothing runs any more: the run writes its hand-over and ends
                    break
                if finishing and room <= 0 and not deferred:  # T-8883: reviews hold every free slot: look again, never end the run for it
                    yielded.clear()
                    time.sleep(CODE_CHECK_S)
                    continue
                if not deferred:
                    # T-9691: the held heads' retry. T-12563: never named wait, which would shadow concurrent.futures.wait
                    replan = _replan_wait(gapped, scoped_at_gap, waited, time.monotonic(), p) if cap_room > 0 else None
                    if replan is None:
                        for ptid in pending_returns:
                            print(f"fm run: {ptid}: its return is not stamped (the project lock stayed busy); its lane stays "
                                  f"run_kept, so the next run's start stamps it", file=sys.stderr)
                        break
                    seconds, held = replan
                    if held != announced_wait:
                        announced_wait = held
                        print(f"fm run: {', '.join(sorted(held))} planned again in {int(seconds)} s (waiting for planning)",
                              flush=True)
                    if _sleep_until_replan(seconds):
                        waited |= held
                    continue
                idle += 1
                if idle >= LOAD_TRIES:  # bounded: cmd_run loops after a pool returns, so this must end the run
                    if pressure:
                        sys.exit(f"fm run: {pressure}, stopping (queued tasks keep their place)")
                    if scan_busy:
                        sys.exit("fm run: project lock stayed busy during lane recovery, stopping (queued tasks keep their place)")
                    sys.exit(f"fm run: the host stayed loaded or short of memory for {LOAD_TRIES * LOAD_RETRY_S // 60} min with nothing "
                             f"running; stopping (queued tasks keep their place)")
                yielded.clear()  # T-7190: no wait ran, so the heads passed over get their next look here
                time.sleep(LOAD_RETRY_S)
                continue
            if live or merging or planners:  # T-14164: a start still in flight that the host keeps refusing is no progress: idle counts on
                idle = 0
            t_w, live_n = time.monotonic(), len(live)
            # T-7190: with a slot free, pick again every REPICK_S: a land, a closed dependency or an expired planning
            # gap frees work that no lane exit announces (before, a free slot slept until a lane ended)
            free_now = not holding and min(width - len(live) - len(planners) - starts_held(), cap_room) > 0  # T-12433
            wait_s = _wait_timeout(deferred, free_now)
            if live or merging or planners or starting:  # T-7360, T-9285: with sessions or a merge live the wait ends at least every CODE_CHECK_S
                wait_s = CODE_CHECK_S if wait_s is None else min(wait_s, CODE_CHECK_S)
            chores = getattr(args, "_chores", None)  # T-10522: a chore that ended is recorded here, the next one starts
            if chores is not None:
                chores.tick()
                if chores.live:
                    wait_s = roles.CHORES_CHECK_S if wait_s is None else min(wait_s, roles.CHORES_CHECK_S)
            done, _ = wait(list(live) + list(merging) + list(planners) + list(starting), timeout=wait_s,
                           return_when=FIRST_COMPLETED)
            for fut in starting:  # T-6410: a start still in the pool's queue has not begun, so its time does not run yet
                if fut.running():
                    start_since.setdefault(fut, time.monotonic())
            overdue = {sb.id for sb in _overdue_starts(start_since, starting, time.monotonic())}
            if slot_given not in starting:
                slot_given = next((fut for fut, (sb, _kept) in starting.items() if sb.id in overdue), None)
            for tid in sorted(overdue - hung_named):  # T-6410: named once, here, by the wake
                hung_named.add(tid)
                gives = slot_given in starting and starting[slot_given][0].id == tid
                print(f"fm run: {tid}: its lane start has not returned in {LANE_START_HANG_S // 60} min; "
                      + ("its slot goes to the next task and it starts when it returns" if gives else
                         "it keeps its slot, since another overdue start gave its own away")
                      + "; the run's stacks go to state/logs/stacks after 30 min", file=sys.stderr, flush=True)
                c.log_event(p, "run_start_overdue", task=tid, data={"limit_s": LANE_START_HANG_S, "slot_given": gives})
            yielded.clear()  # the heads passed over are looked at again after each wakeup
            dt = time.monotonic() - t_w  # T-6434: the slots' time over this wait, and the part no session held
            slot_s += width * dt
            idle_s += max(0, width - live_n) * dt
            refresh_busy()  # T-12441: a merge or a session that ended in this wait is no longer a hold on its lane
            for fut in done:
                if fut in merging:
                    after = merging.pop(fut)
                    try:
                        how = fut.result()
                    except Exception as e:  # one bad merge keeps its lane; the other sessions go on
                        how = f"kept in {lanes.get(after.id, '?')}: {type(e).__name__} while integrating ({str(e)[:120]})"
                    closed = after.status == "done" or getattr(c.find_brief(p, after.id), "status", None) == "done"
                    landed = how.startswith(("merged", "nothing to merge", "accepted"))
                    before = aimd.width  # T-8897: a landed lane widens the intake by one, a park or red narrows it
                    if landed:
                        aimd.landed()
                    elif not isinstance(how, _Wait):  # T-8897 review: a wait is not a failure, so the width stays
                        aimd.missed()
                    if closed and landed:
                        finished += _run_units(after)
                    else:
                        unlanded.add(after.id)
                    label = "done" if closed else "awaiting delivery"
                    print(f"{after.id} {label}; {how}", flush=True)
                    if aimd.width != before:
                        print(f"fm run: lane intake width {before} -> {aimd.width}", flush=True)
                    if closed:
                        _notify(p, f"{after.id} done ({how}): {after.title[:80]}")
                elif fut in planners:  # T-9204: a planning worker ended: its task is ready, escalates, or waits PLAN_RETRY
                    who = planners.pop(fut)
                    if _plan_done(p, who, fut) is not False:  # a superseded or preempted worker spent no attempt
                        tried[who[0]] = who[1]
                        args._planned_pass = True  # T-11357 review: a planned task is progress for the empty-pass backoff
                    elif (p.root, who[0]) in _PLAN_SLOT_WAIT:
                        gapped.setdefault(who[0], time.monotonic())
                elif fut in starting:  # T-12441: a lane start the pool ran: applied here, on this thread
                    sb, skept = starting.pop(fut)
                    start_since.pop(fut, None)
                    hung_named.discard(sb.id)  # T-6410: a later start of the same task is named again
                    try:
                        applied = finish(sb, skept, fut)
                    except StartFatal:  # the claude binary itself is missing: the run stops, as before
                        raise
                    except Exception as e:  # T-12441: one start's failure to apply is its own: the pool goes on
                        print(f"fm run: {sb.id}: its lane start could not be applied ({type(e).__name__}: {str(e)[:200]})",
                              file=sys.stderr, flush=True)
                        applied = busy_outcome(sb, f"{type(e).__name__} while applying")
                    if not applied:
                        busy_start = True  # the place is kept: the next pass waits, and a resume is queued again
                        if skept:
                            resumes.insert(0, (sb, skept))
                else:
                    ended(*live[fut], *fut.result())
                    del live[fut]  # only once handled, so a failure inside frees its lane too
    except BaseException:  # claude missing, interrupted, or a write failed (session audit): no session is left
        for _, _, proc, _, _ in live.values():  # running unwatched (its own process group: Ctrl-C never reaches it),
            _stop(proc)                 # and a lane nobody worked in frees its task; one with work is kept
        for b, path, _, out, _ in live.values():
            _record_stopped(p, b.id, out, session_hashes.pop(b.id, None), path, args)
            out.close()
            if b.id not in done_ids and not _lane_has_work(p, path):
                _fm(p.root, "lane", "rm", b.id)
        for sfut in starting:  # T-12441: the starts not yet under way never run; one under way is waited for in finally
            sfut.cancel()
        raise
    finally:
        if consumer is not None:
            try:
                returnjobs.retire(p, consumer, finish=not bound_reached and sys.exc_info()[0] is None)
            except Exception:
                from sampo import hooks
                hooks.log_error("builder return shutdown", hooks._tb())
        args._unlanded = set(unlanded)  # T-8029: the next pool call of this run carries the kept lanes it still waits for
        args._plan_tried = dict(tried)  # T-9204: an escalated task is not planned again on the first model in the next pool call
        _plan_stop_all()  # T-9204: a planning worker still running is stopped; its scratch folder goes with it
        plan_pool.shutdown(wait=True, cancel_futures=True)
        start_pool.shutdown(wait=True, cancel_futures=True)  # T-12441: a lane start under way finishes first
        for sfut, (sb, skept) in starting.items():  # its lane, made but never applied, goes when it has no work
            stoken = None
            with contextlib.suppress(Exception):
                _made, spath, _kind, _why, stoken = sfut.result()
                if spath and not skept and not _lane_has_work(p, spath):
                    _fm(p.root, "lane", "rm", sb.id)
            _release_claim(p, sb.id, stoken)  # T-12441: a claim never applied is released here, not left to read held
        watch_pool.shutdown(wait=True, cancel_futures=True)
        if merging:  # the gates of a merge under way can take an hour: say what this waits on
            print(f"fm run: waiting for {', '.join(x.id for x in merging.values())} to finish merging", flush=True)
        merge_pool.shutdown(wait=True, cancel_futures=True)  # a merge under way finishes: a half-done one is worse
    if isinstance(bound_reached, c.PolicyError):
        raise bound_reached
    if bound_reached:
        contract.over(p)
    summary = phase_summary(phases, idle_s, slot_s)  # T-6434: the run's bottleneck line, when a lane ran
    if summary:
        print(f"fm run: {summary}", flush=True)
    return finished, fails, limited


def _transcript_mark(cwd, since):
    """T-0447: the newest mtime of the Claude Code transcripts for cwd written since `since` (wall clock), or None when
    there's none to watch (another agent, another layout): a session Sampo can't observe is never called stalled."""
    folder = os.path.join(os.path.expanduser("~"), ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", cwd))
    try:
        newest = max((e.stat().st_mtime for e in os.scandir(folder) if e.name.endswith(".jsonl")), default=0)
    except OSError:
        return None
    return newest if newest >= since else None


def _task_done_idle(p, tid, path):
    """T-8037: the task landed or was closed and its lane holds no work: its worker has nothing left to do and keeps a
    slot (T-7922 ran on after it landed). A closed task whose lane still holds work is left to its session."""
    try:
        b = c.find_brief(p, tid)
    except (OSError, c.CorruptState):  # T-8037 review: an unreadable brief is not "done"; the look retries and the worker keeps its slot
        return False
    return b is not None and b.status in c.CLOSED and not _lane_has_work(p, path)


SOFT_FRAC = 0.75  # T-10424: a session past this share of its --timeout is wrapped up (stopped, WIP kept, resumed at once)


def _closing(args=None):
    """T-14641: budget.clean_stop(), or None: usage that can't be read stops nothing, and a run whose workers use a local
    model (--runner, or a local ANTHROPIC_BASE_URL) spends none of it."""
    try:
        from sampo import breaker, budget
        return None if getattr(args, "runner", None) or breaker.routed_local() else budget.clean_stop()
    except Exception:  # noqa: BLE001 - a broken snapshot is no reason to stop a queue
        return None


def _end_watch(args, only=None):
    """T-14641: a cheap question for a session's watch: is the usage at its very end? Read once in CODE_CHECK_S, and once
    yes it stays yes. A named task is never cut short."""
    due, end = 0.0, bool(only)

    def ask():
        nonlocal due, end
        if only:
            return False
        if not end and time.monotonic() >= due:
            due, end = time.monotonic() + CODE_CHECK_S, bool((_closing(args) or {}).get("now"))
        return end
    return ask


CLEAN_STOP_FILE = "clean-stop.md"  # T-14641: what the run left when it stopped before the usage ran out


def _clean_stop(p, why, finished):
    """T-14641: the hand-over of a run that stops before the week's usage runs out: what is kept, what waits for review and
    what comes next, so whoever goes on (the next run, or a person) starts from it. Returns the text."""
    briefs = c.load_briefs(p)
    kept = [b for b in briefs if b.status in ("active", "planned") and (b.meta.get("run_kept") or b.status == "active")]
    try:
        waiting = set(c.finished_lanes(p, briefs))
    except Exception:  # noqa: BLE001 - the note is written without the part that can't be read
        waiting = set()
    lines = [f"# Clean stop, {c.now()}", "", f"Stopped before the usage ran out: {why}. {finished} task(s) finished in this run.", ""]

    def part(head, rows):
        if rows:
            lines.extend([head, *[f"- {r}" for r in rows[:10]], *([f"- {len(rows) - 10} more"] if len(rows) > 10 else []), ""])
    part("Work kept, resumed first:", [
        f"{b.id} {c.fit(c.plain(b.title), 80)}: " + (f"step {n} of {len(b.steps())}" if (n := next(
            (s.n for s in b.steps() if not s.done), None)) else "every step done") + f", in {b.meta.get('run_kept') or b.meta.get('lane') or 'the main checkout'}"
        for b in kept if b.id not in waiting])
    part("Built, waiting for review or landing:", [f"{b.id} {c.fit(c.plain(b.title), 80)}" for b in briefs if b.id in waiting])
    ahead = [b for b in c.order_queue(briefs)[0] if b not in kept and b.id not in waiting]
    part("Next in the queue:", [f"{b.id} {c.fit(c.plain(b.title), 80)}" for b in ahead[:3]])
    lines.append("Go on after the reset with: sampo run")
    text = c.redact("\n".join(lines)) + "\n"
    c.write_atomic(os.path.join(p.dir, CLEAN_STOP_FILE), text)
    c.log_event(p, "clean_stop", data={"why": why, "finished": finished, "kept": len(kept), "waiting": len(waiting)}, wait=False)
    return text


def _after_clean_stop(p):
    """T-14641: a run that starts again takes the note: said once, then gone."""
    path = os.path.join(p.dir, CLEAN_STOP_FILE)
    try:
        with open(path, encoding="utf-8") as f:
            head = f.readline().strip("# \n")
        os.unlink(path)
    except OSError:
        return
    print(f"fm run: going on after the {head[:1].lower()}{c.fit(c.plain(head[1:]), 60)}", flush=True)


def _watch(proc, cwd, deadline, stall_s, landed=None, halt=None, soft=None):
    """(exit code, None) when the session ends; (None, "timeout") at the deadline (monotonic); (None, "stalled") once
    its transcript stops moving for stall_s seconds; (None, "paused") within 2 s of fm pause --now (T-1821);
    (None, "landed") once landed() is true at a look (T-8037: its task landed or closed while the session ran on).
    T-13638: halt() true (the session's project holds its own pause) also ends it as "paused", within 2 s.
    T-10424: (None, "soft") at the soft deadline (monotonic) with the session still running, so its work is kept and resumed;
    a live child process (a test run, a slot wait) counts as activity for the stall watch."""
    since, mark, moved, looked = time.time() - 1, None, time.monotonic(), 0.0
    poll = max(0.5, min(30.0, stall_s / 3))
    given = soft
    soft_at = given if callable(given) else lambda: given  # T-14641: a callable's soft deadline may move closer
    while True:
        now, soft = time.monotonic(), soft_at()
        edge = deadline if soft is None or now >= soft else min(deadline, soft)  # T-10424: the wait wakes at the soft point too
        try:
            return proc.wait(timeout=max(0.1, min(2.0, poll, edge - now))), None
        except subprocess.TimeoutExpired:
            pass
        now = time.monotonic()
        if now >= deadline:
            return None, "timeout"
        if soft is not None and now >= soft:
            return None, "soft"
        if c.panicked(hard=True) or (halt is not None and halt()):  # one small read every 2 s; the transcript scan keeps its own pace
            return None, "paused"
        if now - looked < poll:
            continue
        looked = now
        if landed is not None and landed():  # T-8037: the look's one brief read; the caller stops the group
            return None, "landed"
        m = _transcript_mark(cwd, since)
        if m is not None and m != mark:
            mark, moved = m, now
        elif m is not None and stall_s > 0 and watchdog.live_children(proc.pid):  # T-10424: a live child is not silence
            moved = now
        if mark is not None and stall_s > 0 and now - moved >= stall_s:
            return None, "stalled"


def _pool_limit_hit(text, code):
    """T-6823 / T-14059 review: a pool child's output is one stream (stdout and stderr together), so its last non-empty
    line is the child's error line: a plain-text limit from a --runner lane such as Codex is read as the error. A JSON
    result row is read by accounts.usage_limited from the text itself, as the headless children end with it."""
    tail = next((x.strip() for x in reversed(text.splitlines()) if x.strip()), "")
    return accounts.usage_limited(text, "" if tail.startswith("{") else tail, code)


def _soft_where(cap_min, text, early=False):
    """T-10424: where a session stopped at its soft deadline was: its last lines, redacted and bounded. early: stopped
    because the usage was about to run out (T-14641)."""
    last = " | ".join(x.strip() for x in text.strip().splitlines()[-3:] if x.strip())
    at = ("stopped before the usage ran out" if early else
          f"stopped at its soft deadline ({int(SOFT_FRAC * 100)}% of the {cap_min:g}-minute cap)")
    return (f"{at}; where it stopped: "
            f"{c.redact(last)[-300:] or 'no output'}")


def _soft_note(p, tid, cap_min, text, early=False):
    """T-10424: a serial session has no lane: its files stay in the user's checkout, uncommitted. Where it stopped goes to
    the task's log; the line for the next session's prompt is returned (what the session printed is quoted data)."""
    from sampo import cli
    where = _soft_where(cap_min, text, early)
    try:
        _mutate_waiting(p, tid, lambda x: x.append_log(f"fm run: {where}"), "run_soft_deadline",
                        {"lane": None, "wip": None, "minutes": cap_min})
    except (c.LockTimeout, c.PolicyError, cli.UsageError, subprocess.SubprocessError, OSError) as e:
        print(f"fm run: {tid}: soft-stop note not saved ({e})", file=sys.stderr)
    quoted = re.sub(r"[\x00-\x1f\"`$<>\\{}\[\]|;&]", " ", c.defang(c.plain(where)))
    return (f"The session before this one was {quoted}. Its changes are in this checkout, not committed: read git status "
            "and git diff, keep what is good and go on from there.")


def _soft_stop(p, tid, path, cap_min, text, early=False):
    """T-10424: a session stopped at its soft deadline keeps its work: the uncommitted changes in its lane are saved as a
    WIP commit (lanes._wip_save; a refusal leaves them in the lane, which the resume keeps), and an open brief names where
    the session stopped (resume_why, read by the resumed session's prompt). Returns the WIP commit's short sha or ""."""
    from sampo import cli
    from sampo import lanes as slanes
    b = c.find_brief(p, tid)
    if b is None:
        return ""
    wip = ""
    try:
        wip = slanes._wip_save(b, path, "fm run", "nothing was removed")
    except (c.PolicyError, cli.UsageError, OSError) as e:
        print(f"fm run: {tid}: its work is not committed as WIP ({e}); the lane keeps it", file=sys.stderr)
    note = _soft_where(cap_min, text, early)

    def put(x):
        if x.status in ("active", "planned"):  # a session that closed its task keeps the close; only open work resumes
            x.meta["resume_why"] = note[:600]
            x.meta["run_kept"] = path
    try:
        _mutate_waiting(p, tid, put, "run_soft_deadline", {"lane": path, "wip": wip or None, "minutes": cap_min})
    except (c.LockTimeout, c.PolicyError, cli.UsageError, subprocess.SubprocessError, OSError) as e:
        # T-10424 review: a busy lock or a brief removed meanwhile must not end the whole pool (_run_pool re-raises).
        print(f"fm run: {tid}: soft-stop note not saved ({e})", file=sys.stderr)
    return wip


def _stop(proc):
    """Stop our worker while its separate tool sessions are still traceable.
    Do not release a slot on a timeout or wait forever for a stuck process."""
    children = {}
    pid = getattr(proc, "pid", None)
    # T-14935: TERM first, the tree recorded before it (git removes its index.lock on TERM, not KILL), then KILL what is left.
    # Without a tree to record (no /proc, or not ours) the group is KILLed at once, as before.
    if type(pid) is not int or not c.kill_tree(pid, 15, descendants=children):
        c.kill_group(proc)
    else:
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass  # a leader that ignores TERM is killed below
        from sampo import killsafe
        if proc.poll() is None:
            c.kill_group(proc)
        for x, start in children.items():  # a recorded child that ignored TERM: only if it is still the same process
            if start and c.proc_ticks(x) == start:
                killsafe.kill_other(x, 9)
    end = time.monotonic() + 15
    try:
        proc.wait(timeout=15)
    except subprocess.TimeoutExpired as exc:
        raise c.PolicyError(f"worker {pid} did not stop. Check the worker before resuming") from exc
    while children:
        children = {p: start for p, start in children.items() if start and c.proc_ticks(p) == start}
        if children:
            if time.monotonic() >= end:
                raise c.PolicyError(f"worker {pid} left {len(children)} processes running. Check them before resuming")
            time.sleep(.05)


def _lane_has_work(p, path):
    """Anything uncommitted in the lane, or commits on it the main checkout's HEAD doesn't have (then it is kept)."""
    git = lambda root, *a: subprocess.run(c.git_argv(root, "-c", "core.fsmonitor=false", *a), capture_output=True,
                                          text=True, timeout=60)
    try:
        base = git(p.root, "rev-parse", "HEAD")
        if base.returncode or not base.stdout.strip():
            return True
        def committed():
            # One unique commit proves work. Avoid walking every file in a committed lane.
            # Its subject comes along ("commit <sha>", then the subject), so a lane with work costs no git beyond these two.
            tip = git(path, "rev-list", "-1", "--format=%s", f"{base.stdout.strip()}..HEAD")
            if tip.returncode or not tip.stdout.strip():
                return tip.returncode != 0
            from sampo import checkwriter  # TREE 2.2 (d): the check Sampo put there is nobody's work
            sha, _, subject = tip.stdout.strip().partition("\n")
            return not checkwriter.only_check(p, path, sha.split()[-1], base.stdout.strip(), subject)
        if committed():
            return True
        dirty = git(path, "status", "--porcelain", "--untracked-files=normal")
        if dirty.returncode or dirty.stdout.strip():
            return True
        # A commit made between the two reads took its files out of the status after the first read had missed it: a
        # session inside its close (`task finish --commit` commits after it) read as idle and was stopped. Ask once more.
        return committed()
    except (OSError, subprocess.SubprocessError):
        return True


def _awaiting_land(b, path):
    """A verified lane can enter review. Only the normal close on the landed tree can report delivery."""
    return bool(b.status == "verifying" and b.meta.get("verified") == "strong" and path
                and b.meta.get("lane") == str(path))


def _timed_land(p, tid, path, rec):
    """T-6434: _integrate for one finished lane, its time split into rec's review (the lane pilot's, when it reviews) and
    land (the rest: the rebase and gates, or the queueing into the land train). One merge runs at a time, so rec is
    written by one thread."""
    timing = {"review": 0.0}
    t0 = time.monotonic()
    result = None
    try:
        result = _integrate(p, tid, path, timing)
        return result
    finally:
        rec["review"] += timing["review"]
        elapsed = max(0.0, time.monotonic() - t0 - timing["review"])
        rec["land"] += elapsed
        # A pilot can queue the lane. Only the direct merge path can confirm a landing here.
        if getattr(p, "slug", None):
            from sampo import budget
            finished = isinstance(result, str) and result.startswith("merged into ")
            try:
                budget.record("run.land", 0.0, project=p.slug, detail=tid, minutes=elapsed / 60,
                              child={"pool_finished": finished})
            except OSError:
                print(f"{tid}: could not record landing cost", file=sys.stderr, flush=True)


class _Wait(str):
    """T-8897 review: a merge outcome that waits (a train, the lock, a held trunk, a pilot not installed). The text is a
    plain string for every reader; only the AIMD intake check reads the mark, so a wait does not narrow the width."""


def _integrate(p, tid, path, timing=None):
    """One finished lane into the main checkout, serially: rebase it on the main branch, run the gates there, then a
    fast-forward and fm lane rm. Any doubt keeps the lane and its branch, and says why. T-6480: with the pilot on, the
    lane goes to sampo lane pilot instead (headless review, then the accept queues it into the land train, which gates
    once per batch and bisects): serve's own path held every unreviewed lane and ran an hour-long gate per lane."""
    from sampo import pilotsig
    if not pilotsig._off(p):
        return _via_pilot(p, tid, path, pilotsig, timing)
    if os.path.lexists(os.path.join(p.dir, "run.integration-branch")):
        # This path fast-forwards. A configured integration branch requires the train's identified merge.
        _stamp_return(p, tid, path)
        return _Wait(f"kept in {path}: awaiting the configured integration train")
    try:
        return _integrate_lane(p, tid, path)
    except Exception as e:  # a slow gate or git: keep it, finish the others (T-4785: any error, never ending the loop)
        c.hardened_git(path, ["rebase", "--abort"])  # never left half-rebased (T-14016: the lane's hardened git, never raises)
        # only an OS or subprocess error's text is quoted (a timeout names its command); another error may carry a
        # path or a line of git output, so it is named by class
        return f"kept in {path}: {type(e).__name__} while integrating" + (
            f" ({str(e)[:120]})" if isinstance(e, (OSError, subprocess.SubprocessError)) else "")


def _via_pilot(p, tid, path, pilotsig, timing=None):
    """T-6480: the lane pilot's outcome as the run's line. accepted: queued into the land train (which merges, closes
    and removes the lane); anything else keeps the lane and names why."""

    from sampo import lanes as slanes

    tip = slanes.return_tip(None, lane=str(path))  # T-7377 review: read before the mutate, so git never runs under the project lock
    if not tip:  # T-14444: never publish a return with no commit for the pilot to judge; the lane waits for the next run
        print(f"fm run: {tid}: cannot read lane HEAD. Return left for the next run.", file=sys.stderr)
        return _Wait(f"kept in {path}: its HEAD cannot be read, so the return waits")

    def back(x):  # T-6490: the run's session is the builder; only SubagentStop stamped this, so the gate refused every run lane
        x.meta["builder_returned"] = c.now()
        x.meta["returned_tip"] = tip  # T-7377: the tip a SubagentStop return stamps (T-6305), so a fix round's commits are judged from it
        x.append_log("fm run: its session returned; the lane pilot reviews it")
    try:
        _mutate_waiting(p, tid, back, "run_return", {"lane": str(path)})
    except Exception as e:
        if isinstance(e, c.LockTimeout):
            return _Wait(f"kept in {path}: the project lock is busy, so the return waits")
        return f"kept in {path}: {type(e).__name__} marking its session returned"
    from sampo import bus  # T-6238: the return drops its task's builder leases, as the SubagentStop return does
    if not bus.release_return(p, tid):
        print(f"note: {tid}'s builder leases were not dropped (bus lock busy); they stand until they lapse", file=sys.stderr)
    t_r = time.monotonic()
    try:
        got = pilotsig._verb(p, tid)
    except Exception as e:  # noqa: BLE001 - a pilot that can't run keeps the lane, never ends the run
        return f"kept in {path}: {type(e).__name__} while piloting"
    finally:
        if timing is not None:  # T-6434: the review's own time, for the phase summary
            timing["review"] = timing.get("review", 0.0) + time.monotonic() - t_r
    outcome, why = got.get("outcome"), " ".join(str(got.get("why") or "").split())[:200]
    if outcome == "accepted":
        return "accepted: reviewed by the lane pilot and queued into the land train"
    if outcome == "absent":
        return _Wait(f"kept in {path}: the lane pilot is not installed; sampo lane land takes it")
    return f"kept in {path}: lane pilot {outcome or 'gave no outcome'}" + (f": {why}" if why else "")


def _main_moved(git, root, branch):
    """Why the main checkout can't take a fast-forward of branch now, or ''."""
    now = git(root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if not now or now == "HEAD":
        return "the main checkout isn't on a branch"
    if branch and now != branch:
        return f"the main checkout moved from {branch} to {now}"
    st = git(root, "status", "--porcelain", "--untracked-files=no")
    if st.returncode:  # T-8253: an unread status is no clean checkout
        return "git could not read the main checkout's status"
    if st.stdout.strip():
        return "the main checkout has uncommitted changes"
    return ""


def _integrate_lane(p, tid, path):
    from sampo import hitl  # a land of its own, no `sampo lane land`: the person's land stage is asked at this door too
    with hitl.landing(p, [tid], "fm run", f"sampo lane land {tid}") as door:
        return _integrate_asked(p, tid, path, door)


def _integrate_asked(p, tid, path, door):
    git =lambda root, *a: subprocess.run(c.git_argv(root, "-c", "core.fsmonitor=false", *a), capture_output=True,
                                          text=True, timeout=600)
    why = _main_moved(git, p.root, "")
    if why:
        return _Wait(f"kept in {path}: {why}")
    branch = git(p.root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    ahead = git(path, "log", "--oneline", f"{branch}..HEAD")  # fail closed: a git that can't read the lane keeps it
    if ahead.returncode:
        return f"kept in {path}: could not read the lane's commits ({c.fit(c.plain(ahead.stderr.strip() or 'git log failed'), 160)})"
    if not ahead.stdout.strip():
        if getattr(c.find_brief(p, tid), "status", None) == "verifying":
            return f"kept in {path}: no new commits to verify on {branch}"
        _fm(p.root, "lane", "rm", tid)
        return "nothing to merge"
    from sampo import lanes  # T-5968: a lane lands only after its review is recorded at the tip the builder left, read before
    brief = c.find_brief(p, tid)  # the rebase moves it (the rebase keeps the reviewed work; the post-rebase holds skip the review)
    if brief is None:
        return f"kept in {path}: no brief for {tid} to judge the lane by"
    from sampo import big
    if why := big.trunk_hold(p, brief):
        return _Wait(f"kept in {path}: {why}")
    try:
        reviewed_at = git(path, "rev-parse", "HEAD").stdout.strip()
        unreviewed = lanes.review_hold(brief, reviewed_at)
        reviewed_ids = lanes.patch_ids(path, reviewed_at, branch) if not unreviewed else None
        if not unreviewed and reviewed_ids is None:
            unreviewed = lanes.patch_ids_why() or "the reviewed commits could not be read"  # T-6025: an old git is named
    except Exception as e:  # a review that can't be read is a hold, never a landing
        unreviewed = f"the review could not be read ({type(e).__name__})"
    if unreviewed:
        return f"kept in {path}: {c.fit(c.plain(unreviewed), 200)}"
    try:
        door.ask()
    except c.PolicyError as e:
        return _Wait(f"kept in {path}: {e}")
    before = c._git_head(p.root)
    if not before:
        return f"kept in {path}: cannot read trunk before rebasing"
    rebase = git(path, "rebase", "-q", branch)
    if rebase.returncode:
        git(path, "rebase", "--abort")
        why = (rebase.stderr.strip().splitlines() or ["conflicts"])[-1][:160]
        return f"kept in {path}: rebasing on {branch} failed ({why})"
    if c.read_meta(p).get("checks"):
        if _fm(path, "check", timeout=3600).returncode:
            return f"kept in {path}: the gates failed after rebasing on {branch}"
    else:  # T-4991: with no project checks the task's own criteria are the only proof: they run on the rebased lane, as
        # fm lane merge runs them (T-0948). A red one, or none that can run, keeps the lane
        from sampo import cli
        try:
            lanes._verify_once(brief, p)
        except (c.PolicyError, cli.UsageError) as e:
            why = (c.plain(c.redact(str(e))).strip().splitlines() or ["no reason given"])[0]
            return f"kept in {path}: this project has no checks, and its criteria did not pass: {c.fit(why, 200)}"
    why = _main_moved(git, p.root, branch)  # session audit: the gates can take an hour; look again right before
    if why:
        return f"kept in {path}: {why} while the gates ran"
    tip = git(path, "rev-parse", "HEAD").stdout.strip() or f"foreman/{tid}"
    # T-5968: the review is carried over the rebase only for the very changes it covered: each commit's patch id, in
    # order (a commit added, dropped or changed since the check, by the rebase, a gate or a hand, is not reviewed)
    try:
        now_ids = lanes.patch_ids(p.root, tip, branch)
    except Exception:
        now_ids = None
    if now_ids is None and lanes.patch_ids_why():  # T-6025: the same old git, named
        return f"kept in {path}: {lanes.REVIEW_HELD}: {lanes.patch_ids_why()}"
    if now_ids is None or now_ids != reviewed_ids:
        return (f"kept in {path}: {lanes.REVIEW_HELD}: the lane's commits changed after its review (rebase, gate or "
                f"a new commit); sampo lane pilot {tid}, or sampo lane accept {tid} --audit LENS HOW RESULT")
    door.same_work(tip)  # the rebase moved the tip, and the commits are the ones the stage was asked about
    # T-2352: fm serve's merge is gated like fm lane merge, on the same commit it lands
    # T-4785: and held by what the train holds (private term, guard, a failed git call or scan)
    try:
        held = lanes.land_holds(p, brief, p.root, tip, review=False)
    except Exception as e:  # T-4785 review: a hold that can't run is a hold, never a landing and never the loop's end
        held = f"the checks before landing could not run ({type(e).__name__})"
    if held:
        return f"kept in {path}: {c.fit(c.plain(held), 200)}" + (f"; fm ask {tid} core, then merge" if "self-change" in held else "")
    from sampo import train  # T-7196: the hooks the lane's tree would land answer their smoke first, as the train's merged tree does
    try:  # T-12190: the secret gate every trunk-moving path runs; a scan that can't run holds the integration (fail closed)
        secret = train._secret_hold(p, brief, p.root, tip, "HEAD")
    except Exception as e:
        secret = f"the secret scan could not run ({type(e).__name__})"
    if secret:
        return f"kept in {path}: {c.fit(c.plain(str(secret)), 200)}"
    if smoke := train._hook_smoke(path, p.root, before):
        return f"kept in {path}: {c.fit(c.plain(smoke), 200)}"
    if brief.status == "verifying":
        # A rebase preserves patch IDs but can break a criterion. Check the integrated tree before moving trunk.
        if not _awaiting_land(brief, path) or os.path.lexists(os.path.join(p.dir, "run.integration-branch")):
            return _Wait(f"kept in {path}: needs the normal integration train")
        if reviewed_at != tip:
            checked = set()
            for index, cmd in brief.verify_cmds():
                if not cmd:
                    return f"kept in {path}: criterion {index} has no check to repeat after rebase"
                if cmd not in checked:
                    rc = _fm(path, "task", "evidence", tid, "--ac", str(index), timeout=3600)
                    if rc.returncode:
                        return f"kept in {path}: criterion {index} failed after rebase"
                    checked.add(cmd)
    # Keep the gates, rebase and close outside both locks. A train may have landed while we waited.
    from sampo import train
    try:
        with lanes.train_lock(p), train.publication_lock(p):
            current = c.find_brief(p, tid)
            # The original review can be on the pre-rebase tree. Check it has not changed since
            # the patch-ID comparison, even if the worktree now holds its rebased equivalent.
            review = ("lane_branch", "reviewed_tip", "accepted_tip", "changes_asked", "changes_asked_tree")
            if (not current or current.status != brief.status or big.trunk_hold(p, current) or not _same_contract(brief, current)
                    or current.meta.get("lane") != str(path) or current.audits() != brief.audits()
                    or any(current.meta.get(k) != brief.meta.get(k) for k in review)
                    or (brief.status == "verifying" and not _awaiting_land(current, path))
                    or os.path.lexists(os.path.join(p.dir, "run.integration-branch"))
                    or c._git_head(path) != tip or not lanes._lane_tree(path, current.meta.get("lane_branch") or f"foreman/{tid}")
                    or c._git_head(p.root) != before or _main_moved(git, p.root, branch)):
                return f"kept in {path}: lane, contract or trunk changed during checks"
            try:
                moved_on = door.put(lambda: git(p.root, "merge", "-q", "--ff-only", tip)).returncode
            except c.PolicyError as e:
                return _Wait(f"kept in {path}: {e}")
            if moved_on:
                return f"kept in {path}: {branch} moved on; rebase the lane again"
    except c.LockTimeout:
        return _Wait(f"kept in {path}: trunk busy during integration")
    lanes.log_landed(p, tid, before, tip)  # T-4805: what fm ship and fm release --push read to skip it
    if brief.status == "verifying":
        current = c.find_brief(p, tid)
        if not current or not _awaiting_land(current, path) or lanes.landing_wait(p, current):
            return _Wait(f"kept in {path}: landed on {branch}, waiting for matching delivery evidence")
        if reviewed_at != tip:
            # The rebase brought in commits from other lanes. Only the fast-forward's actual
            # range belongs to this task, just as for a train. No inferred or task-supplied base.
            from sampo import cli
            resolved = git(p.root, "rev-parse", "--verify", f"{before}^{{tree}}")
            tree = c.full_sha(resolved.stdout.strip()) if not resolved.returncode else None
            proven = tree and before != tip and git(p.root, "merge-base", "--is-ancestor", before, tip).returncode == 0
            if not proven:
                return f"kept in {path}: landed on {branch}, cannot establish the delivery range"

            def based(b):
                if (not _awaiting_land(b, path) or not _same_contract(brief, b)
                        or c._git_head(p.root) != tip or c._git_head(path) != tip
                        or any(b.meta.get(k) != brief.meta.get(k) for k in ("base", "base_tree", "paused_tree"))):
                    raise c.PolicyError("lane or delivery range changed")
                b.meta.update(base=before, base_tree=tree)
                b.meta.pop("paused_tree", None)

            try:
                cli.mutate(p, tid, based, "lane_merge_base", {"branch": branch, "base": before})
            except (c.LockTimeout, c.PolicyError):
                return f"kept in {path}: landed on {branch}, delivery range needs rechecking"
        close = _fm(p.root, "task", "finish", tid, "--audit", f"Compared patch IDs after review at {reviewed_at[:12]}",
                    timeout=3600)
        latest = c.find_brief(p, tid)
        if close.returncode or not latest or latest.status != "done":
            reason = c.fit(c.plain(c.redact((close.stderr or close.stdout or "").strip())), 220)
            return f"kept in {path}: landed on {branch}, close pending ({reason})"
        if not latest.meta.get("lane"):
            return f"merged into {branch}"  # finish removed its own lane
    try:
        rm = _fm(p.root, "lane", "rm", tid)
    except Exception as e:  # T-4785 re-check: it landed; a failed removal is not a kept lane (the caller would say "kept")
        return f"merged into {branch} (lane folder not removed: {type(e).__name__})"
    return f"merged into {branch}" + ("" if rm.returncode == 0 else f" (lane left: {rm.stderr.strip()[:120]})")


def _contract_ok(b, owner):
    """The session id is the assigned builder. The task must still be runnable."""
    return bool(owner and b and b.status in c.RUNNABLE and b.title.strip()
                and any(ac.text.strip() for ac in b.acceptance()) and not c.split_outcome_gap(b))


def _same_contract(before, current, *, refresh_progress=False):
    """Only a pre-prompt refresh may take new checkmarks on the same ordered criteria."""
    def checks(b):
        return [(a.n, a.text) for a in b.acceptance()] if refresh_progress else b.acceptance()
    return (before.title == current.title and before.tier == current.tier and before.type == current.type
            and checks(before) == checks(current)
            and [(s.n, s.text) for s in before.steps()] == [(s.n, s.text) for s in current.steps()]
            and all((before.meta.get(k) or []) == (current.meta.get(k) or [])
                    for k in ("scope", "functions", "batch", "batched_in", "driver", "depends_on", "plan_verify"))
            and all(before.section(k) == current.section(k) for k in ("Raw request", "Non-goals")))


_worker_target = c.worker_target


def _criteria_summary(b):
    """Keep short checks whole. Clipping a verify command can change which tests the worker runs."""
    checks = [ac.text for ac in b.acceptance() if ac.text.strip()]
    if not checks:
        return ""
    sample = []
    distinct = list(dict.fromkeys(checks))
    lookup = len(checks) > min(len(distinct), 3)
    limit = 372 // min(len(distinct), 3)
    for text in distinct[:3]:
        goal = c.defang(c.plain(c.redact(" ".join(c.strip_verify(text).split()))))
        cmd = c.verify_of(text)
        suffix = ""
        if cmd:
            candidate = " — verify with `" + cmd + "`"
            if (len(cmd) <= 200 and c.cmd_for_log(cmd, 200) == cmd and c.defang(cmd) == cmd
                    and len(json.dumps(candidate, ensure_ascii=False)) + 40 <= limit):
                suffix = candidate
            else:
                lookup = True
        budget = limit - len(json.dumps(suffix, ensure_ascii=False))
        short = c.fit(goal, min(126, budget))
        if len(json.dumps(short, ensure_ascii=False)) - 2 > budget:
            # Printable text expands by at most two for each quote or backslash.
            short = c.fit(goal, budget // 2)
        lookup |= short != goal
        sample.append(short + suffix)
    hint = f" Read all {len(checks)} criteria with sampo task ac {getattr(b, 'id', 'ID')} list." if lookup else ""
    return " Acceptance criteria (brief data): " + json.dumps(sample, ensure_ascii=False) + hint


def _recovery_budget(b, args):
    """The watchdog starts on dispatch. A tool timeout never extends the session."""
    if not getattr(b, "meta", {}).get("run_kept"):
        return ""
    from sampo import lanes
    minutes = getattr(args, "timeout", None)
    note = ""
    if type(minutes) in (float, int) and 0 < minutes < 10**9:
        note = f" Limit from launch {minutes * 60 * SOFT_FRAC:g} seconds including waits."  # T-10424: the soft stop comes first
    if lanes.resume_uses(b) == lanes.resume_limit(b) - 1:
        note += " This is the last automatic attempt."
    return (note + " Run required checks first and keep every declared filter. Record results as they finish. "
            "Isolate slow cases. Report incomplete checks and save the next step before timeout.")


HANDOVER_FILES = 6  # T-6465: changed files a hand-over names; the rest are counted


def _handover_facts(b):
    """T-6465: the short hand-over of a lane to its next session, which starts fresh (often on a larger model) and not in
    the long context of the one before: the files changed so far, the step that is next and the last check that failed.
    Facts Sampo read itself, never what the last session said: names and commands that aren't plain are left out."""
    facts = []
    path, base = b.meta.get("run_kept"), str(b.meta.get("base") or "")
    if path and c.full_sha(base):
        r = c.hardened_git(path, ["diff", "--name-only", "-z", base], timeout=10)
        names = None if r.returncode else c.git_paths(r.stdout)
        files = [] if names is None else [f for f in names if re.fullmatch(r"[\w][\w./-]{0,119}", f)]
        if files:
            facts.append("changed so far: " + c.joinmore(files, HANDOVER_FILES))
    if step := next((s.n for s in b.steps() if not s.done), None):
        facts.append(f"next open step: {step} of {len(b.steps())}")
    red, passed = "", set()
    for _kind, _n, cmd, ok in filter(None, map(_run_line, reversed(b.evidence()))):  # newest first
        if ok:
            passed.add(cmd)  # a command that passed later is no open failure
        elif ok is False and cmd not in passed:
            red = cmd
            break
    if red and len(red) <= 200 and re.fullmatch(r"[\w ./:=,@+-]+", red):
        facts.append(f"last failing check, run it first: {red}")
    return f" Hand-over: {'; '.join(facts)}." if facts else ""


def _recovery_message(b, room=None, lane=True):
    """lane: the worker has a lead that closes its task (a lane); a serial run's worker finishes it itself (S-04)."""
    if not getattr(b, "meta", {}).get("run_kept"):
        return ""
    again = (" Inspect git status, git diff and recent commits for prior work. "
             "Reproduce the remaining failure before editing.")
    facts = _handover_facts(b)
    if room is None or len(again) + len(facts) + 700 <= room:  # 700: the guidance below, which is never cut for it
        again += facts
    from sampo import lanes
    used = lanes.resume_uses(b)
    if used:
        strategy = ("Trace the failed check back to its caller and test a different hypothesis." if used == 1 else
                    "Isolate the smallest failing case. Compare against the base tree and block with evidence if external.")
        again += f" Recovery {used + 1}. {strategy}"
    stop = lanes.runner_stop(b)
    if guidance := lanes.retry_guidance(stop):
        again += " " + guidance
    if stop == "timeout":  # T-9840: the session before ran out of its time, waiting
        again += (" After timeout, run only the test modules for the changed files, in the foreground "
                  "with the project runner. Please do not start a full suite here. Gates run at close.")
    if b.meta.get("resume_why"):  # T-7110: the park or dead end the queue runner resumes it for
        # brief text is data: one quoted line, no fences or markup the pilot copied from repo content (findings, test names)
        # T-7203: an apostrophe stays: the prompt is one argv item (no shell), and the pilot's prose reads "builder's"
        why = re.sub(r"[\x00-\x1f\"`$<>\\{}\[\]|;&]", " ", c.defang(c.redact(str(b.meta["resume_why"]))))[:600]
        # The runner child rejects notes over 1,400 characters. Reserve the action before fitting the quoted reason.
        lead = " The queue runner took this lane back because "
        action = (". Fix that in this lane and commit; the lead closes the task." if lane else
                  ". Fix that, commit, and finish the task again.")
        if room is not None:
            why = why[:max(0, room - len(again) - len(lead) - len(action))]
        again += lead + why + action
    return again


def _worker_checks(b, key, label, width, root=None):
    """Offer complete checks only. Mark escaped previews and point to the exact section without the full brief.
    T-14254: with root, a stored pytest line this python can't run is offered as its run.py form."""
    entries = b.meta.get(key)
    if not isinstance(entries, list):
        return ""
    if root:
        entries = [c.runner_form(x, root) if isinstance(x, str) else x for x in entries]
    shown = []
    lookup = False
    for entry in dict.fromkeys(x for x in entries if isinstance(x, str) and x.strip()):
        if len(shown) == 3 or len(entry) > width or c.display_check(entry, key) is None:
            lookup = True
            continue
        if '"' in entry or "`" in entry:
            lookup = True
            escaped = entry.replace("\\", "\\\\").replace('"', r"\u0022").replace("`", r"\u0060")
            if len(escaped) <= width:
                shown.append("(escaped, display only) " + escaped)
        else:
            shown.append(entry)
    if not shown and not lookup:
        return ""
    values = "; ".join(shown) if shown else "see the recorded checks"
    hint = f" Inspect with sampo task show {b.id} --section {key}." if lookup else ""
    return f" {label}: {values}.{hint}"


def _prior_work_hint(root, b):
    """One bounded read for a new builder. A name match is a lead, never proof or a reason to skip a task."""
    created = b.meta.get("created")
    if (b.type not in ("FIX", "FEATURE") or any(b.meta.get(k) for k in ("run_kept", "batch", "batched_in"))
            or not re.fullmatch(r"T-[0-9]+", b.id) or not isinstance(created, str)
            or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", created)):
        return ""
    # Only send object IDs. Neither subjects nor trailers belong in the builder's instructions.
    fmt = "%H%x00%P%x00%s%x00%(trailers:key=Sampo-Task,valueonly,separator=%x20)"
    raw = c._git(root, "--no-replace-objects", "log", "-z", "--no-merges", "-12", "--fixed-strings",
                 "--grep=" + b.id, "--format=" + fmt, "--since=" + created, "HEAD", "--", timeout=0.5)
    if not raw or not raw.endswith("\0"):
        return ""
    fields = raw[:-1].split("\0")
    if len(fields) % 4:
        return ""
    hits = []
    for sha, parent, subject, trailers in zip(*[iter(fields)] * 4):
        if not c.full_sha(sha) or (parent and not c.full_sha(parent)):
            return ""
        if parent and set(re.findall(r"\bT-\d+\b", subject + " " + trailers)) == {b.id}:
            hits.append(sha[:12])
    if not hits:
        return ""
    return (" Prior commits mentioning this task: " + c.joinmore(hits, 3) +
            ". Inspect the diffs and verify each criterion on the current tree before editing. "
            "These references prove no completion. Change only what remains broken or missing.")


def _prompt(p, b, lane=True):
    """lane: a lane worker, whose lead runs the wide check and closes the task; a serial run's worker has no lead, so it
    checks and finishes its own task (S-04: the serial prompt used to forbid the finish and the run then never closed)."""
    nxt = c.next_action(b, "full", c.last_change(p, b.id), root=p.root)
    title = re.sub(r"[\x00-\x1f\"]", " ", b.title)[:200]  # task text is data: one quoted line
    again = _recovery_message(b, lane=lane) + _prior_work_hint(p.root, b)
    again += _worker_checks(b, "plan_verify", "The planning pass's verify commands for this task", 200, p.root)
    again += _worker_checks(b, "verify_gaps", "These verify commands name no test, so their steps are not green until they do", 240, p.root)
    if b.meta.get("batch"):
        members = [t for t in b.meta["batch"] if isinstance(t, str) and re.fullmatch(r"T-\d+", t)]
        again += (f" Batch of {len(members)} ({c.fit(', '.join(members), 240)}). Check every member. "
                  "Record each member’s declared check or link its check with --ac N.")
        if b.meta.get("run_batch"):
            again += (f" Check feasibility first. Before evidence or commits, release a stuck member with "
                      f"sampo batch {b.id} --drop T-ID only if edits are confined to files exclusive to remaining "
                      "members. Re-read the host and prove each remaining criterion.")
    if b.type in ("FIX", "FEATURE"):
        again += (" Trace the real caller and adjacent tests. For bugs reproduce the failure first. "
                  "Add regression coverage including a failure case. Run relevant checks without weakening assertions.")
    # T-10420: this project's own runner, named only where the file exists; a lane's lead closes the task, a main-checkout worker closes it
    test = ("Test with python3 plugin/tests/run.py <module>. "
            if os.path.isfile(os.path.join(p.root, "plugin", "tests", "run.py")) else "")
    close = ("do not run sampo check or sampo task finish: the lead runs the wide check and closes the task." if lane else
             f"Before you return, once its criteria pass, run sampo check, commit, then close the task with sampo task finish {b.id} --audit \"<how>\".")
    return (f"Sampo worker (fm run): work task {b.id} (titled \"{title}\") until it is done, following the Sampo rules.{_worker_target(b)}{_criteria_summary(b)}{again} "
            f"Autonomy is full: never ask; decide with your default and record it (fm decide). {test}{close} If it can't be "
            f"finished, record why with fm task block {b.id} \"<why>\". Next: {nxt}" + _whole_request(b))


def _whole_request(b):
    """TREE 2.2: a lane worker's own view of its task is the short one, so a piece's words and decisions of the whole task are
    given to it here ('' for any other task)."""
    from sampo import big
    text = big.whole_task(b)
    return f"\n\n{text}" if text else ""


def _models(p, args):
    """{tier: model} for fm run (T-0053): --models S=sonnet,L=opus (kept with --save), else the kept choice."""
    if not args.models:
        return c.read_meta(p).get("run_models") or {}
    try:
        models = {k.strip().upper(): v.strip() for k, v in (x.split("=", 1) for x in args.models.split(",") if x.strip())}
    except ValueError:
        models = {"?": ""}
    # T-4220: a big task never reaches a builder, so the model map names only the tiers a builder takes
    if not models or set(models) - {t for t in c.TIERS if not c.is_big(t)} or not all(re.fullmatch(r"[\w.:-]+", v) for v in models.values()):
        raise c.PolicyError(f"--models takes TIER=MODEL pairs (tiers S, M, L), e.g. S=sonnet,L=opus; got {args.models!r}")
    if args.save:
        c.refuse_lane_choice(p, "the model of each tier")
        c.update_meta(p, run_models=models)
    return models


def _servers(p, args):
    """T-12796: --servers NAMES for this run, kept with --save ('off' forgets the kept ones). A typed name that can't take
    a worker is refused with the reason; a kept one that no longer can is said, and the run goes on without it."""
    from sampo import cli, serverpool
    wanted = serverpool.names(p, args)
    _good, bad = serverpool.profiles(p, wanted)
    typed = getattr(args, "servers", None) is not None
    if bad and typed:
        raise cli.UsageError("--servers: " + "; ".join(bad))
    serverpool.say(bad)
    if typed and getattr(args, "save", False):
        c.refuse_lane_choice(p, "the servers a run uses")
        c.update_meta(p, run_servers=wanted)
    return wanted


def _slate(p, args):
    """T-13515: --slate K for this run, kept with --save (0 turns it off)."""
    from sampo import cli, slate
    n = getattr(args, "slate", None)
    if n is None:
        return
    if not 0 <= n <= slate.WIDTH_MAX:
        raise cli.UsageError(f"--slate takes 0 (off) to {slate.WIDTH_MAX} batches")
    if getattr(args, "save", False):
        c.refuse_lane_choice(p, "the width of a run")
        c.update_meta(p, run_slate=n)


def _fix_wait_tick(p):
    """T-7895: the lanes that the hourly note says still wait for a fix round get one, asked every ten minutes at most. Paid
    sessions beside the run's --max, so never for a run of one named task nor while the week's usage runs out (the callers).
    Once live, each holds a slot as every review does (_finish_work)."""
    with contextlib.suppress(Exception):  # as a sweep's start: it never ends the run's pass
        from sampo import night
        night.take_fix_waits(p)
    with contextlib.suppress(Exception):  # T-6427: and the lanes that stopped before their merge
        from sampo import pilotsig
        pilotsig.run_tick(p)


def _stage_start(p, picked):
    """T-10554: a queued task's session is live: its stages on notify are told after, and the log says what let it pass.
    picked: the brief as the queue gave it. A lane's start makes the task active before its session does, and hitl counts
    only a planned one, so a resume counts nothing."""
    try:
        from sampo import hitl
        hitl.task_started(p, picked)
    except Exception as e:  # the child is live: it goes back to its watcher whatever this could not do
        print(f"fm run: {picked.id}: its stages could not be noted ({type(e).__name__})", file=sys.stderr)


def _stage_tick(p):
    """T-10554: the tasks that wait at a stage of the gate table are asked about, once a minute at most. hitl says itself
    what it could not do; nothing there ends a run."""
    with contextlib.suppress(Exception):
        from sampo import hitl
        hitl.run_tick(p)


def _slate_tick(p, args):
    """T-13515: one pass of the slate; what goes wrong is said and never ends the run."""
    from sampo import slate
    try:
        if (n := slate.width(p, args)) and (made := slate.keep(p, n)):
            print(f"fm run: batch {made} made from the slate ({n} kept open)", flush=True)
    except c.LockTimeout:
        pass  # the next pass asks again
    except Exception as e:  # noqa: BLE001
        print(f"fm run: the slate made no batch ({type(e).__name__}: {c.fit(c.plain(c.redact(str(e))), 160)})", file=sys.stderr, flush=True)


def _notify(p, message):
    """The user's notify command (fm notify), with the message as $1: never part of the shell text."""
    try:
        meta = c.read_meta(p)
        cmd, revision = meta.get("notify"), meta.get("notify_revision")
    except (AttributeError, OSError, ValueError, TypeError, c.LockTimeout):
        return  # a failed metadata read cannot authorize either delivery

    if cmd:
        err = None  # T-2684: the last delivery's result and the failures in a row, in meta, for fm doctor
        try:
            from sampo import cli
            import fmguard  # T-0901: a stored command; $1 read as code-shaped text, so one that runs it is refused
            cli.guard_stored(p, None, re.sub(r"\$\{?1\}?", fmguard.NOTIFY_PROBE, cmd))
            r = subprocess.run(["bash", "-c", cmd, "fm-notify", c.plain(message)[:300]], cwd=p.root, timeout=30,
                               stdin=subprocess.DEVNULL, capture_output=True)
            if r.returncode:
                err = f"exit {r.returncode}"
        except (OSError, subprocess.SubprocessError, c.PolicyError) as e:
            err = c.sender_error(f"{type(e).__name__}: {e}")
        try:
            # T-10494: count finished deliveries under the lock, never hold it for the command.
            # A replacement (even off and on with identical text) owns a different streak.
            with c.lock(p.dir):
                meta = c.read_meta(p)
                if meta.get("notify") == cmd and meta.get("notify_revision") == revision:
                    before = meta.get("notify_result")
                    prior = before.get("fails") if isinstance(before, dict) and before.get("ok") is not True else None
                    fails = 0 if err is None else (prior + 1 if type(prior) is int and prior > 0 else 1)
                    meta["notify_result"] = {"at": c.now(), "ok": err is None, "error": err, "fails": fails}
                    c.write_meta(p, meta)
        except (AttributeError, OSError, ValueError, TypeError, c.LockTimeout):
            pass
    _notify_targets(p, message)


TARGET_TIMEOUT = 10.0  # seconds for all the targets of one run together: a slow service delays a run's next step by this much at most


def _targets_of(raw):
    """The well-formed notify targets in a meta notify_to value (a malformed one has no connector name: it is skipped)."""
    return [t for t in raw if isinstance(t, dict) and isinstance(t.get("connector"), str)] if isinstance(raw, list) else []


def _targets_by_name(raw):
    """Keep all entries so duplicate destinations are refused and later replacements are detectable."""
    groups = {}
    for target in _targets_of(raw):
        groups.setdefault(target["connector"], []).append(target)
    return groups


def _notify_args(conn, target, message):
    """T-12661. Check stored arguments against local policy before discovery, secret lookup or dispatch."""
    from sampo.connectors import registry
    spec = conn.declared_action(target.get("action"))
    fixed = target.get("args")
    if (spec.access != "send" or not spec.params or target.get("param") != spec.params[-1]
            or not isinstance(fixed, dict) or spec.params[-1] in fixed or set(fixed) - set(spec.params)):
        raise registry.ConnectorError("invalid notify target")
    for key, value in fixed.items():
        if not isinstance(value, str) or registry._holds_secret(key, value) or registry._holds_secret("arg", value):
            raise registry.ConnectorError("invalid notify argument")
    return {**fixed, spec.params[-1]: c.plain(message)[:300]}


def _notify_targets(p, message):
    """T-10537: the message to each notify target (sampo connect notify-to), through the connector gateway, as the actor
    role:notify. A target that fails or is held for a person is recorded per name in meta (notify_to_result, for fm
    doctor) and the run goes on; the notify command above is not affected by a target. A held send is not a failure."""
    try:
        targets = c.read_meta(p).get("notify_to")
        if not isinstance(targets, list) or not targets:
            return
        from sampo.connectors import gateway, registry
        path = registry.store_path(p)
    except Exception as e:  # T-12649: connector setup is best-effort too. Never expose configuration values.
        print(f"fm run: notify targets unavailable ({type(e).__name__})", file=sys.stderr, flush=True)
        return
    done_by = time.monotonic() + TARGET_TIMEOUT  # one budget for the run's targets, not one each
    outcomes = {}  # name -> (err, held) for each target the run reached
    observed = _targets_by_name(targets)
    for name, entries in observed.items():
        if time.monotonic() >= done_by:
            break
        try:
            if len(entries) != 1:
                raise registry.ConnectorError("duplicate notify target")
            t = entries[0]
            conn = registry.get(path, name)
            args = _notify_args(conn, t, message)
        except Exception as e:  # invalid meta can include credentials even in field names
            outcomes[name] = (f"invalid notify target ({type(e).__name__})", False)
            continue
        err, held = None, False
        left = done_by - time.monotonic()
        if left <= 0:  # the budget is spent: the rest are not sent this run, and their records stay as they were
            break
        try:
            res = gateway.call(path, name, t["action"], args, "role:notify", timeout=left, expected=conn,
                               ledger=lambda ev: c.log_event(p, "connector_call", task=None, data=ev))
            if res.status == "pending":
                err, held = "held for a person (its send waits for a yes)", True
            elif res.status == "draft":
                err, held = "held in the outbox for review", True
            elif res.status != "done":
                err = c.sender_error(res.error or res.status)
        except Exception as e:  # the failure is recorded for the doctor; no target can stop the run
            err = f"notify call failed ({type(e).__name__})"
        outcomes[name] = (err, held)
    _record_targets(p, outcomes, observed)


def _record_targets(p, outcomes, observed):
    """T-10537. Under the meta lock, record deliveries only for destinations that stayed the same.
    A held send preserves the latest failure count."""
    if not outcomes:
        return
    try:
        with c.lock(p.dir):
            meta = c.read_meta(p)
            live = _targets_by_name(meta.get("notify_to"))
            results = dict(meta["notify_to_result"]) if isinstance(meta.get("notify_to_result"), dict) else {}
            for name, (err, held) in outcomes.items():
                if live.get(name) != observed[name]:
                    continue
                before = results.get(name) if isinstance(results.get(name), dict) else {}
                # A damaged counter must not discard this or any other target's refusal.
                prior = before.get("fails")
                if type(prior) is not int or prior < 0 or before.get("ok") is True:
                    prior = 0
                fails = prior if held else (0 if err is None else prior + 1)
                results[name] = {"at": c.now(), "ok": err is None, "error": err, "fails": fails}
            meta["notify_to_result"] = results
            c.write_meta(p, meta)
    except (OSError, ValueError, TypeError, c.LockTimeout):
        pass


def cmd_notify_to(args, words):
    """sampo connect notify-to [NAME] [--action A] [--arg K=V]... [--off]: the connectors each run message goes to, through
    the gateway. The message is the action's last argument; the others are fixed by --arg. Setting one is the person's
    grant that the run may call that action (an allow for role:notify), so it cannot be set from a lane."""
    from sampo import cli
    from sampo.connectors import cmd, perms, registry
    def build(ap):
        ap.add_argument("name", nargs="?", help="a connector (sampo connect list); none lists the targets")
        ap.add_argument("--action", help="its action that sends (default: its first send action)")
        ap.add_argument("--arg", action="append", default=[], metavar="KEY=VALUE", help="a fixed argument (repeatable)")
        ap.add_argument("--off", action="store_true", help="stop sending run messages to NAME")
    ns = cmd.parse("notify-to", words, args, build)
    p = cli.resolve(args)
    path = registry.store_path(p)
    if ns.name is None:
        targets = _targets_of(c.read_meta(p).get("notify_to"))
        text = "\n".join(f"{t['connector']}.{t.get('action')}" for t in targets) or "No notify targets: sampo connect notify-to NAME."
        cli.out(args, {"notify_to": targets}, text)
        return 0
    if ns.off:
        with c.lock(p.dir):  # read and written under the meta lock, so a concurrent set is not lost
            meta = c.read_meta(p)
            targets = _targets_of(meta.get("notify_to"))
            keep = [t for t in targets if t["connector"] != ns.name]
            previous = [t.get("action") for t in targets if t["connector"] == ns.name]
            results = meta.get("notify_to_result")
            meta["notify_to"] = keep
            # its failures go with it
            meta["notify_to_result"] = {k: v for k, v in results.items() if k != ns.name} if isinstance(results, dict) else {}
            perms.update_notify(path, ns.name, previous, lambda: c.write_meta(p, meta))
        cli.out(args, {"notify_to": keep}, f"{ns.name} no longer gets run messages.")
        return 0
    conn = registry.get(path, ns.name)
    sends = sorted(n for n, a in registry.kind(conn.kind).actions.items() if a.access == "send")
    action = ns.action or (sends[0] if sends else None)
    if action is None or conn.declared_action(action).access != "send":
        raise registry.ConnectorError(f"a notify target sends: {ns.name!r} (kind {conn.kind}) has no send action")
    params = conn.declared_action(action).params
    if not params:
        raise registry.ConnectorError(f"{ns.name}.{action} takes no argument to carry the message")
    from sampo.connectors import gateway
    fixed = {}
    for item in ns.arg:
        key, eq, value = item.partition("=")
        if not eq or not key:
            raise registry.ConnectorError(f"--arg takes KEY=VALUE, not {registry._shown(item)}")
        if registry._holds_secret("arg", value) or registry._holds_secret(key, value):
            raise registry.ConnectorError(f"--arg {key} holds a secret-shaped value; a credential goes in the connector's "
                                          "secret refs (sampo connect add --secret), never in a notify target")
        fixed[key] = value
    if params[-1] in fixed or set(fixed) - set(params):
        raise registry.ConnectorError(f"{ns.name}.{action} takes {', '.join(params)}; the message fills {params[-1]}")
    mode = gateway.mode(conn, action)
    if mode not in gateway.MODES or mode == "off":  # ask: the run message is held for a yes (recorded as held); off sends nothing
        raise registry.ConnectorError(f"{ns.name}.{action} is in mode {mode}: a run message would never be sent. Add the "
                                      f"connector again with --set mode.{action}=ask or auto (its config; sampo connect show {ns.name})")
    target = {"connector": ns.name, "action": action, "param": params[-1], "args": fixed}
    with c.lock(p.dir):  # read and written under the meta lock: two sets at once keep both targets
        meta = c.read_meta(p)
        targets = _targets_of(meta.get("notify_to"))
        previous = [t for t in targets if t["connector"] == ns.name]
        if previous != [target] and isinstance(meta.get("notify_to_result"), dict):
            meta["notify_to_result"].pop(ns.name, None)
        meta["notify_to"] = [t for t in targets if t["connector"] != ns.name] + [target]
        perms.update_notify(path, ns.name, [t.get("action") for t in previous], lambda: c.write_meta(p, meta),
                            expected=conn, action=action)
    cli.out(args, {"notify_to": target}, f"Run messages go to {ns.name}.{action} ({params[-1]} = the message).")
    return 0


SUBCOMMANDS = {"notify-to": cmd_notify_to}  # T-10537: read by sampo connect (connectors/cmd.py)


def beat(p, name, secs, doing):
    """T-0434: fm run/night's heartbeat, in the project's state dir: what it does now and when the next beat is due
    (secs from now). Removed at a clean exit, so one left overdue means the run wedged or was killed."""
    path = os.path.join(p.dir, f"heartbeat-{name}.json")
    if path not in _BEATING:  # any exit Python sees (done, fail, an error) removes it; a kill can't
        import atexit
        _BEATING.add(path)
        atexit.register(_unbeat, path)
    c.write_atomic(path, json.dumps({"pid": os.getpid(), "at": c.now(), "doing": doing, "due": time.time() + secs}))


_BEATING = set()


def _unbeat(path):
    try:
        os.remove(path)
    except OSError:
        pass


def stale_beats(p, now=None):
    """[(name, heartbeat)] whose next beat is more than BEAT_SLACK overdue."""
    out = []
    for path in sorted(glob.glob(os.path.join(p.dir, "heartbeat-*.json"))):
        try:
            with open(path, encoding="utf-8") as f:
                hb = json.load(f)
            overdue = (now or time.time()) > float(hb["due"]) + BEAT_SLACK
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if overdue:
            out.append((os.path.basename(path)[10:-5], hb))
    return out


def cmd_notify(args):
    """fm notify <cmd> (it gets the message as $1, e.g. notify-send Sampo "$1"), --off, or --test."""
    from sampo import cli
    p = cli.resolve(args)
    if args.off or args.command:
        cmd = None if args.off else " ".join(args.command)
        with c.lock(p.dir):
            meta = c.read_meta(p)
            if meta.get("notify") != cmd:
                # Keep one previous outcome for diagnosis, never a copy of a retired command.
                previous = meta.pop("notify_result", None)
                if isinstance(previous, dict):
                    meta["notify_previous_result"] = {k: previous[k] for k in ("at", "ok", "fails") if k in previous}
                meta.update(notify=cmd, notify_revision=uuid.uuid4().hex)
                c.write_meta(p, meta)
    if args.off:
        return cli.out(args, {"notify": None}, "fm run notifications off.")
    cmd = c.read_meta(p).get("notify")
    if args.test and cmd:
        _notify(p, "Sampo test notification")
    cli.out(args, {"notify": cmd}, f"fm run notifies with: {cmd}" if cmd else "No notify command: fm notify '<cmd>'")


def _inhibit(unit_start=None):
    """T-0955: re-exec fm run under systemd-inhibit so the machine doesn't sleep mid-run, once (the env guard). A host
    whose logind can't answer --list runs uninhibited rather than not at all. unit_start (the run unit's marker, popped
    by the caller) travels with the re-exec, so the unit's own start still waits for the lock (T-7051)."""
    if os.environ.get("FOREMAN_INHIBITED") or not shutil.which("systemd-inhibit"):
        return
    try:
        if subprocess.run(["systemd-inhibit", "--list", "--no-pager"], capture_output=True, timeout=10).returncode:
            return
        # T-11389: logind can list but refuse an inhibit (JARVIS: "Failed to inhibit: Access denied"). Probe the inhibit
        # itself, so the run goes on without it and says so, instead of exiting at once under the wrapper.
        probe = subprocess.run(["systemd-inhibit", "--what=sleep:idle", "--who=Sampo", "--why=fm run probe", "true"],
                               capture_output=True, text=True, timeout=10)
        if probe.returncode:
            print("sampo run: systemd-inhibit is refused on this host, so the run goes on without inhibit "
                  f"({(probe.stderr or '').strip()[:160] or 'no reason given'})", file=sys.stderr, flush=True)
            return
    except (OSError, subprocess.TimeoutExpired):
        return
    from sampo import recover
    recover.forget()  # T-7793: the run under systemd-inhibit journals itself under its own pid; this one's would leak
    env = dict(os.environ, FOREMAN_INHIBITED="1")
    if unit_start:
        env["FOREMAN_RUN_UNIT"] = unit_start
    os.execvpe("systemd-inhibit", ["systemd-inhibit", "--what=sleep:idle", "--who=Sampo", "--why=fm run",
                                   sys.executable, os.path.abspath(sys.argv[0]), *sys.argv[1:]], env)


def _run_all(args):
    """T-1782: fm run in each project with queued work, one after another, with the same options. Each takes its own
    run lock, so one already being worked says so and the next goes on."""
    from sampo import cli
    if getattr(args, "project", None):
        raise cli.UsageError("--all-projects works every project: drop -p")
    words = cli._ARGV  # T-7601: the words cli.main parsed (an in-process call's too), not this process's sys.argv
    at = words.index("run") + 1 if "run" in words else len(words)
    rest = [a for a in words[at:] if a != "--all-projects"]  # the options, as typed
    ran = stopped = 0
    for p, _ in c.all_projects():
        if not os.path.isdir(p.root):
            continue
        try:
            queued = c.order_queue(c.load_briefs(p))[0]
        except (OSError, ValueError):
            continue
        if not queued:
            continue
        print(f"== {p.slug}: {len(queued)} queued", flush=True)
        r = subprocess.run([sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "run", *rest, "-p", p.slug],
                           cwd=p.root)
        ran, stopped = ran + 1, stopped + (r.returncode != 0)
    print(f"fm run --all-projects: {ran} project(s) worked, {stopped} stopped early" if ran else
          "fm run --all-projects: nothing queued in any project")
    return 1 if stopped else 0


def _check_run_args(args):
    """The run options' own checks, before anything runs and before a --service unit is written (T-7051)."""
    from sampo import cli
    if args.sandbox and args.no_sandbox:
        raise cli.UsageError("--sandbox and --no-sandbox contradict each other: pick one")
    if not 0 <= args.wait < float("inf"):
        raise cli.UsageError(f"--wait takes hours from 0 up, got {args.wait}")
    stall_usd, cap = getattr(args, "stall_usd", None), getattr(args, "max_usd", None)
    if stall_usd is not None and not stall_usd >= 0:
        raise cli.UsageError("--stall-usd must be a number ≥ 0")
    if cap is not None and not cap >= 0:
        raise cli.UsageError("--max-usd must be a number ≥ 0")
    from sampo import roles
    roles.apply_roles(args)  # T-10521: --roles build=N sets the pool width as --parallel N; the caps ride in args.role_caps
    if getattr(args, "runner", None):  # T-1773: each task through fm code --task on this runner (after the roles: a build or land refuses it, T-10522)
        from sampo import smith
        names = [n for n, r in smith.all_runners().items() if r.get("work")]
        if args.runner not in names:
            raise cli.UsageError(f"--runner {args.runner}: not a runner fm code can run ({', '.join(names)}; "
                                   "fm code runners lists them)")


def _mutate_waiting(p, tid, fn, event=None, data=None):
    """Retry contention before the mutation only. A later log or view timeout cannot safely replay it."""
    from sampo import cli
    started = False

    def change(brief):
        nonlocal started
        started = True
        return fn(brief)

    # c.lock uses jittered backoff within each window. Keep a single overall wait budget for the pool.
    tries = max(1, RUN_LOCK_TRIES)
    wait = min(c.LOCK_WAIT, RUN_LOCK_WAIT_S) / tries
    for attempt in range(1, tries + 1):
        try:
            return cli.mutate(p, tid, change, event, data, wait=wait)
        except c.LockTimeout:
            if started or attempt == tries:
                raise
            print(f"fm run: {tid}: waiting for the project lock (window {attempt}/{tries})", file=sys.stderr)


def _stamp_worker(brief, proc, *, serial=False):
    """T-9685: replace the lead's process with the live worker on the dispatch copy. No second lock."""
    from sampo import bus
    pid = getattr(proc, "pid", None)
    info = bus._proc(pid) if type(pid) is int and pid > 1 else None
    if info:  # Already exited workers are handled by their exit stamp.
        rec = f"{bus.host_id()}|{pid}|{info[1]}"
        brief.meta["worker_proc"] = rec
        if not serial:
            brief.meta["builder_proc"] = rec
        return True
    return False


class _SerialFocusGap(c.PolicyError):
    """The selected plan changed while a serial command was being prepared."""

    def __init__(self, tid, gaps):
        self.gaps = gaps
        super().__init__(f"{tid}: plan gate at focus: {c.redact(c.gap_line(gaps[0]))}")


class _SpendHold(Exception):
    """T-6504: a refused budget holds this serial start on its clock; the run goes on with the next task."""


_SPEND_HELD = {}  # (project slug, task) -> the reservation of its live builder session


def _spend_hold(p, tid, cmd=(), *, force=False, held=None):
    """T-6504: why a paid builder start for this task waits now (budget.admit: the day's, group, contract and task caps), or ''.
    When it may start, its reservation holds until _spend_free, once the session's cost is booked. force: a session that runs
    already (taken over from this run's last image) is counted, whatever the caps say, as `held`: what _spend_id said of it.
    cmd: the session's command; a claude under a contract with a USD bound gets a cap of its own (_spend_told)."""
    from sampo import budget
    from sampo import lanes
    try:
        est = budget.estimate("builder", 1, lanes.BUILDER_USD)
        runner = "--worker" in cmd  # sampo code (--runner): its claude turns and model calls each ask for themselves
        own = budget.session_cap(p, est) if cmd and os.path.basename(cmd[0]) == "claude" else None
        operation, cap, parent = held or (None, own, runner)
        lease = budget.hold("builder", p, est, task=tid, command=False, force=force, cap=cap, again=operation, parent=parent)
    except budget.BudgetError as ex:
        return str(ex)
    _spend_free(p, tid)
    _SPEND_HELD[p.slug, tid] = lease
    return ""


def _spend_id(p, tid):
    """(the reservation of this task's session, its cap, whether it is a parent: budget.admit), or None without one."""
    lease = _SPEND_HELD.get((p.slug, tid))
    return lease and (str(lease.operation), lease.operation.cap, lease.operation.parent)


def _spend_told(p, tid, cmd, env):
    """(cmd, env) of a session that _spend_hold admitted: its cap, and the reservation its own paid children run under."""
    from sampo import budget
    operation, cap, _ = _spend_id(p, tid) or (None, None, False)
    return budget.limited(cmd, cap), dict(env or os.environ, **{budget.OPERATION_ENV: operation}) if operation else env


def _spend_free(p, tid):
    """The reservation of this task's session ends: its cost is booked, or it never started."""
    if lease := _SPEND_HELD.pop((p.slug, tid), None):
        lease.close()


def _launch_serial(p, b, sid, cmd, **kwargs):
    """Check the window and record the child under lock. Return None if the run contract expired."""
    spend = _spend_hold(p, b.id, cmd)  # T-6504: every budget, read before the project lock is taken (T-12441)
    cmd, env = _spend_told(p, b.id, cmd, kwargs.get("env"))
    kwargs.update({"env": env} if env else {})
    proc = None
    try:
        proc = _launch_held(p, b, sid, cmd, spend, **kwargs)
        return proc
    finally:
        if proc is None:
            _spend_free(p, b.id)


def _launch_held(p, b, sid, cmd, spend, **kwargs):
    from sampo import contract
    with contract.launch_lock(p) as balance:
        current = c.find_brief(p, b.id)
        if (not _contract_ok(current, sid) or not _same_contract(b, current)
                or _worker_holds(current) or not c.fix_window_open(current.meta, sid)):
            raise c.PolicyError(f"{b.id}: contract or worker changed before launch")
        if current.status == "planned" and current.tier == "M" and (gaps := _lane_gaps(p, current, c.effective_autonomy(p))):
            raise _SerialFocusGap(b.id, gaps)
        if balance.bound():  # The bound can be crossed while waiting for the project lock.
            return None
        if spend:  # a refused budget holds this start and says why, as the pool's hold does
            raise _SpendHold(f"{b.id}: its session was not started: {spend}")
        proc = _launch_session(p, b.id, cmd, locked=True, **kwargs)
        try:
            if _stamp_worker(current, proc, serial=True):
                c.save_brief(p, current, touch=False)
            elif proc.poll() is None:
                raise c.PolicyError(f"{b.id}: cannot identify live worker")
        except BaseException:
            if proc.poll() is None:
                _stop(proc)
            raise
        _stage_start(p, b)
        return proc


def _stamp_return(p, tid, path, wait=0, expected=None):
    """T-9685: a session that stopped with work in its lane has returned: builder_returned, and the tip it returned with
    (returned_tip, read before the project lock). finished_lanes and the lane pilot judge a returned lane by these. A
    lane resumed in place clears them at its next launch. Only a runnable task is stamped (planned, active,
    verifying: a blocked or closed one is no pilot's to take). True when settled (stamped, or nothing to stamp, or a
    failed write printed: the next run stamps it); False on a busy lock or unreadable HEAD, so the caller asks again.
    wait: the lock wait (0 at a worker's exit, so the pool does not stall; None at the pool's end)."""
    from sampo import cli, lanes as slanes, pilotsig
    try:
        current = c.find_brief(p, tid)
        if expected is None:
            expected = _return_ticket(p, current, path)
            if not expected:
                return True
        elif not current or expected[0] != path or not _owns_retained(p, current, path):
            return True
        tip = slanes.return_tip(None, lane=str(path))  # read before the mutate, so git never runs under the project lock
        if not tip:  # T-14444: never publish a return with no commit for the pilot to judge
            if wait is not None:
                return False
            # Last pass. Only a busy shared lock should stop this pass from trying the remaining lanes.
            print(f"fm run: {tid}: cannot read lane HEAD. Return left for the next run.", file=sys.stderr)
            return True

        def back(x):
            # Recheck under the project lock, including sibling briefs that share this checkout.
            if (tip != expected[1] or _return_ticket(p, x, path) != expected
                    or pilotsig.held(x) or path in _held_paths(p, (), skip=(tid,))):
                return cli._NO_TASK_CHANGE
            x.meta["builder_returned"] = c.now()
            x.meta["returned_tip"] = tip
            stamped.append(tid)
        stamped = []
        cli.mutate(p, tid, back, None, wait=wait)
        if stamped:  # T-6897: as every other return, its builder's leases end with it. One second: the pool must not stall
            _sweep_soon(p)  # T-8883
            from sampo import bus
            with contextlib.suppress(c.LockTimeout, OSError):  # busy: they stand until they lapse
                bus.release(p, tid, preclaim=False, by=bus.BUILDER_TAGS, wait=1.0)
        return True
    except c.LockTimeout:
        return False
    except (cli.UsageError, OSError, subprocess.SubprocessError) as e:  # a brief gone, or git failing: printed, never raised
        print(f"fm run: {tid}: its return is not stamped ({e})", file=sys.stderr)
        return True


def _stamp_kept_returns(p, skip, tickets=None):
    """T-9685: at a run's start, each lane an earlier run kept with work (run_kept) whose worker is gone is stamped
    returned, so the lane pilot takes it when nothing resumes it. skip: the task ids this run has a session on or
    resumes (_queue_kept), which are no gone worker's lane. Assumes one runner per project: a kept lane's worker is gone
    once no live session of this run holds it, and its recorded worker_proc (the runner's own worker, T-9685) is not still
    running: a lane with no worker recorded (a lead session's builder_proc names only the session) has no worker left to
    wait for; an unverifiable worker, from another host or PID namespace, fails closed and keeps the lane. A pilot-held
    lane is the pilot's, never stamped. Returns {tid: path} for the lanes the project lock kept from stamping."""
    from sampo import cli, pilotsig
    busy = {}
    rows = c.load_briefs(p)
    reserved = _lead_paths(rows)
    for b in rows:
        path = b.meta.get("run_kept")
        if not path or path in reserved or b.id in skip or not _selected(skip, b.id) or not os.path.isdir(path) or pilotsig.held(b):
            continue
        try:
            # Capture the assignment before the scan. A later read after contention may name a new worker or commit.
            ticket = _return_ticket(p, b, path)
            if ticket and _lane_has_work(p, path) and not _stamp_return(p, b.id, path, expected=ticket):
                busy[b.id] = path  # the pool asks again (pending_returns)
                if tickets is not None:
                    tickets[b.id] = ticket
        except (c.LockTimeout, cli.UsageError, OSError, subprocess.SubprocessError) as e:  # fails open: the lane keeps its place
            print(f"fm run: {b.id}: its kept lane is not checked for a return ({e})", file=sys.stderr)
    return busy


def _queue_kept(p, skip, resumed, live, pending, tickets=None):
    """T-6442, T-9685: the run's start. Each lane an earlier run kept with work that this run resumes is queued (its take
    charged only after launch: [(brief, path)]), and resumed records it. Only then are the other kept lanes whose worker is gone stamped
    returned (_stamp_kept_returns), so a queued lane is never stamped: the lane pilot cannot take it before its start, and
    the start checks the claim again (_clear_return). Lanes the lock kept from a stamp go to pending (the pool asks again)."""
    from sampo import pilotsig
    queued = []
    excluded = Skip(set(skip) | resumed | live, only=getattr(skip, "only", None))
    kept = _kept_lanes(p, excluded)
    skip.update(excluded - resumed - live)  # includes lanes found busy by the scan
    claimed = set()
    for b, path in kept:
        claimed.add(b.id)
        if pilotsig.held(b):  # T-9685 review: a pilot's lane is not queued, so no recovery is counted against it (the start
            print(f"{b.id}: a lane pilot holds its kept lane, not resumed", flush=True)  # checks the claim again)
            continue
        queued.append((b, path))
    pending.update(_stamp_kept_returns(p, Skip(excluded | claimed, only=excluded.only), tickets))
    resumed.update(claimed)  # publish only after the complete scan can return the queue
    return queued


# T-10623: shadow mode. `sampo run --shadow` and `sampo lane pilot --shadow` run the runner's real pick (_next_runnable) and the
# pilot's real plan (lanepilot.plan: plan_for, lenses_for, review_depth) each tick, and start nothing: no agent, no
# lease, no lane. What they would have started is written as shadow_start ledger rows; `sampo shadow-report` joins those to
# the real starts (ledgerreplay.shadow_report). The shadow never reaches _cmd_run's spawn, lease or lane-start code: it
# returns before the run lock is taken, so a shadow beside a live run is not a second runner.
SHADOW_EVENT = "shadow_start"
SHADOW_EVERY_S = 60  # the tick gap of a shadow left running
SHADOW_LOCAL = ("local", "ollama", "llama", "qwen", "lfm", "jarvis", "gguf")  # a model named so is a local one


def shadow_local(model):
    """T-10623: whether a model name is a local one: two agents on one task are allowed then, marked as a quality comparison."""
    return str(model or "").lower().startswith(SHADOW_LOCAL)


def shadow_holders(p, tid):
    """T-10623: who holds the task now: the sessions with a live lease under it (a lane's own pre-claim is no agent), and
    'lane' when its last run_lane has no run_session after it (a builder still running)."""
    from sampo import bus
    who = {str(v.get("session") or "?") for v in bus._leases().values()
           if v.get("project") == p.slug and v.get("task") == tid and not str(v.get("session") or "").startswith("lane-")}
    last = None
    for e in c.ledger_tail(p, 400, ["run_lane", "run_session"]):
        if e.get("task") == tid:
            last = e.get("event")
    if last == "run_lane":
        who.add("lane")
    return sorted(who)


def shadow_record(p, tid, kind, model="", lane="", lenses=(), land="", holders=(), why=""):
    """T-10623: one shadow_start row (the only write a shadow makes): the task, what would start (kind build or review), the
    model, the lane, the lenses and what the lane ends in (land, or none). A task a live agent holds is would_double_start;
    with a local model it is a quality comparison and allowed (local_compare). Returns the row's data."""
    local = shadow_local(model)
    held = list(holders)
    data = {"kind": kind, "model": model or "default", "lane": lane, "lenses": list(lenses), "land": land,
            "would_double_start": bool(held) and not local, "local_compare": bool(held) and local, "held_by": held}
    if why:
        data["why"] = c.fit(str(why), 200)
    c.log_event(p, SHADOW_EVENT, task=tid, data=data)
    return data


def shadow_tick(p, main, models=None, seen=None, pick=True, ids=None, *, only=None, skip=(), fit=False):
    """T-10623: one shadow tick: the runner's pick and the pilot's plan for each returned lane, each written as a shadow_start
    row (a row only when it differs from the last one this tick's `seen` map holds for the task and kind, so a long shadow does
    not fill the chain with the same line). Starts no agent, takes no lease. pick=False leaves the runner out (the pilot's own
    shadow); ids names the lanes to plan, else every returned lane the sweep would take. Returns the rows written, each (task, data)."""
    from sampo import lanepilot
    seen = {} if seen is None else seen
    models = (c.read_meta(p).get("run_models") or {}) if models is None else models
    out = []

    def note(tid, kind, **kw):
        sig = json.dumps(kw, sort_keys=True, default=str)
        if seen.get((tid, kind)) == sig:
            return
        seen[(tid, kind)] = sig
        out.append((tid, shadow_record(p, tid, kind, holders=shadow_holders(p, tid), **kw)))

    excluded = Skip(skip, only=only)
    if pick:
        with contextlib.redirect_stdout(io.StringIO()):  # the pick's 'waits on the user' lines are the live run's, not the shadow's
            first = _next_runnable(p, excluded, set(), fit, preview=True)
        if first is not None:
            note(first.id, "build", model=models.get(str(first.tier).upper()) or "", lane=f"foreman/{first.id}")
    # Discovery can repair orphaned lanes and reconcile interrupted reviews. Use the dry
    # sweep's in-memory briefs so a preview never persists those changes.
    preview = {}
    review_ids = ids or [t for t, _ in lanepilot._awaiting(p, main, preview=preview)]
    for tid in review_ids:
        if tid in excluded or not _selected(excluded, tid):
            continue
        b = preview.get("briefs", {}).get(tid) or c.find_brief(p, tid)
        try:
            r = lanepilot.plan(p, b, main, preview=preview or None)
        except Exception as e:  # noqa: BLE001 - one lane's plan that cannot be read is its own row, never the shadow's end
            r = {"reason": f"the plan raised {type(e).__name__}: {e}", "lenses": [], "model": ""}
        note(tid, "review", model=r.get("model") or "", lane=f"foreman/{tid}", lenses=r.get("lenses") or [],
             land="none" if r.get("reason") else "land", why=r.get("reason") or "")
    return out


def _cmd_shadow(args):
    """T-10623: sampo run --shadow [--shadow-ticks N] [--shadow-every S]: N ticks (default 1; 0 runs until stopped) of
    shadow_tick, S seconds apart. Takes no run lock and starts nothing."""
    from sampo import cli
    ticks, gap = getattr(args, "shadow_ticks", None), getattr(args, "shadow_every", None)
    ticks = 1 if ticks is None else int(ticks)
    gap = SHADOW_EVERY_S if gap is None else float(gap)
    if ticks < 0:
        raise cli.UsageError("--shadow-ticks takes a nonnegative count (0 runs until stopped)")
    if not 0 < gap <= threading.TIMEOUT_MAX:
        raise cli.UsageError("--shadow-every takes a positive, finite wait in seconds")
    p = cli.resolve(args)
    main = c.main_worktree(p.root) or p.root
    models = _models(p, args) if getattr(args, "models", None) else None
    seen, n = {}, 0
    while True:
        n += 1
        rows = shadow_tick(p, main, models, seen, only=getattr(args, "task", None),
                           skip=getattr(args, "skip", None) or (), fit=getattr(args, "fit", False))
        print(f"shadow tick {n}: " + (", ".join(f"{t} {d['kind']} on {d['model']}" + (" (double start)" if d["would_double_start"] else "")
                                               for t, d in rows) or "nothing new"), flush=True)
        if ticks and n >= ticks:
            return 0
        time.sleep(gap)


def cmd_run(args):
    saved = c.LOCK_WAIT
    c.LOCK_WAIT = max(saved, RUN_LOCK_WAIT_S)  # T-7195: a daemon waits out a land's lock, never exits on it
    try:
        with _stamped(args):  # T-10412: every line the run prints carries a UTC stamp
            try:
                rc = _cmd_run(args)
            except BaseException:  # an interrupted or failed run stops its chores: the queued ones keep their place
                _end_chores(args, abandon=True)
                raise
            _end_chores(args)  # T-10522: the chore queue is worked to its end before the run returns
            return rc
    finally:
        c.LOCK_WAIT = saved  # an in-process caller keeps its own wait (cli.main restores the same way)


def _end_chores(args, abandon=False):
    """T-10522: the run's chores pool, once: worked to its end (close), or stopped (abandon) when the run failed."""
    pool, args._chores = getattr(args, "_chores", None), None
    if pool is not None:
        pool.abandon() if abandon else pool.close()


def _orphan_nice():
    """Lower the Linux worker thread and its Git children, never the dispatch thread."""
    if sys.platform.startswith("linux"):
        os.setpriority(os.PRIO_PROCESS, threading.get_native_id(), 19)


def _orphan_refresh(p, lease, stopped):
    from sampo import lanes

    def cancelled():
        return (stopped is not None and stopped.is_set()) or lanes._idle_launch_held(p)

    with lease:
        try:
            if cancelled():
                return
            _orphan_nice()
            # Even an interrupted exec leaves a short cooldown. The flock itself closes on exec.
            lease.seek(0)
            lease.write(str(int(time.time())))
            lease.truncate()
            lease.flush()
            lanes.orphan_audit(p, seconds=60, cancelled=cancelled)
        except Exception:  # the last dated reading stays visible, including after a stopped refresh
            return


def _orphan_notice(p, stopped=None):
    """Never walk Git on a runner tick. Only one worker across restarts may refresh a stale reading."""
    from sampo import lanes
    snapshot = lanes.orphan_state(p)
    summary = lanes.orphan_summary(snapshot)
    if ((snapshot and time.time() - snapshot["at"] < ORPHAN_EVERY_S)
            or (stopped is not None and stopped.is_set()) or lanes._idle_launch_held(p)):
        return summary
    lease = c.lock_hold(lanes._orphan_state_path(p) + ".refresh", blocking=False)
    if lease is None:
        return "orphan audit busy or unavailable. " + summary
    try:
        # A peer may have published after the read and before this lock.
        newer = lanes.orphan_state(p)
        if newer != snapshot:
            return lanes.orphan_summary(newer)
        st = os.fstat(lease.fileno())
        if st.st_nlink != 1 or not stat.S_ISREG(st.st_mode):
            return summary
        stamp = lease.read(32)
        if stamp.isdecimal() and 0 <= time.time() - int(stamp) < ORPHAN_RETRY_S:
            return "orphan audit incomplete (run sampo lane orphans). " + summary
        # Git children close the lease. A control re-exec inherits neither this daemon nor its fd.
        worker = threading.Thread(target=_orphan_refresh, args=(p, lease, stopped), daemon=True, name="sampo-orphan-audit")
        worker.start()
        lease = None  # ownership transferred
        return "orphan audit refreshing. " + summary
    finally:
        if lease is not None:
            lease.close()


def _orphan_tick(p, args):
    """One clock and cache across serial picks and a long-running pool. No state in the handoff."""
    if os.environ.get("FOREMAN_NO_BACKGROUND") or os.environ.get("SAMPO_NO_BACKGROUND"):
        return
    now = time.monotonic()
    if now < getattr(args, "_orphan_due", 0):
        return
    args._orphan_due = now + 60
    try:
        notice = _orphan_notice(p, getattr(args, "_orphan_stop", None))
    except Exception as e:
        notice = f"fm run: orphan audit unavailable ({type(e).__name__})"
    same = re.sub(r"\d+ min old", "aged", notice, count=1)
    if same != getattr(args, "_orphan_said", None):
        print(notice, flush=True)
        args._orphan_said = same


def _cmd_run(args):
    # Re-exec inherits the lock descriptor. In-process callers must release it even on an early return.
    with contextlib.ExitStack() as resources:
        return _run_with_resources(args, resources)


def _run_with_resources(args, resources):
    from sampo import cli
    global _UNIT_MARK
    unit_start = os.environ.pop("FOREMAN_RUN_UNIT", None)  # T-7051 review: only the unit's own start waits; popped so children don't inherit it
    _UNIT_MARK = unit_start  # T-12934: kept for _exec_self, so a re-exec'd image is the unit too (unattended, sandboxed)
    _check_run_args(args)
    if getattr(args, "shadow", False):  # T-10623: the pick and the plan, written down and not started: before the lock, the sandbox, any spawn
        return _cmd_shadow(args)
    if getattr(args, "supervise", None):  # T-11389: the supervisor is machine-wide, so no project is resolved
        return cmd_supervise(args)
    given = getattr(args, "parallel", None) is not None  # T-8474: a typed --parallel N is handed to a live run
    args.parallel = max(1, getattr(args, "parallel", None) or 1)
    if getattr(args, "service", None):  # T-7051, T-8313: the queue runner and the watch as user units, one project
        if getattr(args, "all_projects", False):
            raise cli.UsageError("--service works one project: drop --all-projects")
        return cmd_run_service(args, cli.resolve(args))
    _check_session_launch()  # before handing work to another run or starting a lane
    if getattr(args, "all_projects", False):  # T-1782
        return _run_all(args)
    _inhibit(unit_start)
    p = cli.resolve(args)
    try:  # T-12731: the lines this run prints are counted by kind into its project's problems.json; a counter never costs a run
        problems.bind(p)
    except Exception:
        pass
    if getattr(args, "task", None):
        target = c.find_brief(p, args.task)
        if not target:
            raise cli.UsageError(f"no task {args.task} in {p.slug}")
        if _worker_holds(target):
            raise c.PolicyError(f"{target.id}: a worker may still be running")
    args.unattended = bool(unit_start)  # T-12934: a run unit (fm run --service, the queue) is unattended, so its sandbox is on by default
    if _sandbox_wanted(p, args):  # T-1086: no working sandbox means no run, never a silently open one
        if not _sandbox_available():
            why = ("the sandbox is on but this host can't run it (needs bubblewrap that starts, plus socat; or "
                   "sandbox-exec): " + _without_sandbox(p, "sampo sandbox off, or sampo run --no-sandbox"))
            if unit_start:  # T-12934 review: a unit exits with the code its RestartPreventExitStatus names, not a restart loop
                print(f"sampo run: {why}", file=sys.stderr)
                raise SystemExit(STOPPED_EXIT)
            raise c.PolicyError(why)
        domains = _sandbox(p)["network"]["allowedDomains"]  # T-12934: the domains a worker really gets, the router's included
        print(f"sandbox: on ({', '.join(domains) or 'no network'})")
    meta = c.read_meta(p)  # a typed --parallel is this run's alone (review T-10864: a saved one made the next plain run wide)
    serving = bool(meta.get("serve"))  # T-6399: the Remote Control session owns the main checkout
    hand = _handoff_take(p)  # T-7360: a run that re-exec'd itself with sessions in flight picks them up here
    if hand:
        args._handoff = hand
        args._overload = hand.get("overload") is True
        if hand.get("announce"):  # T-9285: the re-exec's line, said once by the image that took the handoff
            print(hand["announce"], flush=True)
    elif given and not getattr(args, "task", None) and getattr(args, "max_usd", None) is None \
            and getattr(args, "stall_usd", None) is None and _hand_width(p, args):
        if getattr(args, "max", None) is not None:  # T-9715: the same call may raise the live run's --max too
            line = _raise_live_cap(p, args.max)
            if line:
                print(line, flush=True)
        return 0  # T-8474: the live run takes the width; a re-exec'd image (it has its handoff) never gets here
    lockf = _inherited_lock(p, hand["lock"]) if hand and hand.get("lock") is not None else None
    if lockf is not None:
        resources.enter_context(lockf)
    else:
        lockf = resources.enter_context(open(os.path.join(p.dir, "run.lock"), "a", opener=c.lock_opener))
        try:
            fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            if getattr(args, "task", None):
                return _hand_task(p, args, given)
            line = _raise_live_cap(p, args.max) if getattr(args, "max", None) is not None else None  # T-9715
            if line:
                print(line, flush=True)
                return 0
            if not unit_start:
                raise cli.UsageError(f"another fm run is already working on {p.slug}")
            _unit_lock_wait(lockf, p.slug)  # a unit's start waits, an hour at most, instead of failing at once
        if not hand:  # T-8474: a width handed to an earlier run that has ended is not this run's
            try:
                os.remove(_width_path(p))
            except OSError:
                pass
    args._lock_fd = lockf.fileno()  # the lock travels across a re-exec on this fd (T-7360)
    from sampo import procs
    procs.record("runner")  # T-10429: the code this image runs, so sampo procs --stale can name it once trunk moves past it
    from sampo import roles  # T-10522: the chores role's pool, its own slots beside the build and land roles; no thread or
    args._chores = roles.ChoresPool(p, cap=(getattr(args, "role_caps", None) or {}).get("chores", 0),  # process until a chore
                                    spend_cap=getattr(args, "chores_max_usd", None), timeout_s=args.timeout * 60)  # is queued
    # the loops tick it; cmd_run's end works the rest of the queue (close), an interrupted run stops it (abandon)
    if getattr(args, "max", None) is None:  # T-9715: --max is read as typed (an explicit one may raise a live run)
        args.max = RUN_MAX_DEFAULT
    log = os.path.join(c.state_dir(), "logs", f"run-{p.slug}.log")
    os.makedirs(os.path.dirname(log), exist_ok=True)
    if os.path.exists(log) and os.path.getsize(log) > RUN_LOG_MAX:
        os.replace(log, log + ".1")

    def block(tid, msg):  # T-0955: blocked with the reason, so the next fm run takes the next task instead; fm task
        from sampo import drill  # T-5771: under SAMPO_NO_LEAD a block waits for the lead's unblock: a recorded stop
        drill.lead_stop(p, "block", f"fm run blocked a task: {msg}", tid)
        try:  # block itself, so the pause snapshot and the eval case (T-0734) come with it
            r = _fm(p.root, "task", "block", tid, f"fm run: {msg}", timeout=120)
            if r.returncode:
                print(f"fm run: couldn't block {tid}: {(r.stderr or r.stdout).strip()[-200:]}", file=sys.stderr)
        except (OSError, subprocess.SubprocessError) as e:
            print(f"fm run: couldn't block {tid}: {e}", file=sys.stderr)

    def fail(msg, quarantine=None, code=1):
        if quarantine:
            block(quarantine, msg)
        print(f"fm run: {msg} (log: {log})", file=sys.stderr)
        _notify(p, f"fm run stopped: {msg}")
        sys.exit(code)

    models = _models(p, args)
    _servers(p, args)
    _slate(p, args)
    finished, skip, told, sessions, fails = 0, Skip(), set(), {}, 0  # fails: unfinished sessions in a row (T-0434)
    soft_notes = {}  # T-10424: task -> the line its next serial session starts from after a soft stop
    built = []  # tasks sampo code built in their lanes after a usage limit: they count toward --max, and close when they land
    if hand:  # T-7360: the counts and sets the previous image of this run had when it re-exec'd
        finished, told = int(hand.get("finished") or 0), set(hand.get("told") or ())
        skip = Skip(hand.get("skip") or (), hand.get("holds"))  # T-12250: the holds come with the skip set
        fails = int(hand.get("fails") or 0)
    if getattr(args, "task", None):  # T-5771: this one task and no other (the no-lead drill's run): the rest are skipped
        # A serving run still uses the pool. Preserve the selected task's unfinished hold and retry count.
        # Every sibling is excluded for the run, even when an old timed hold would otherwise expire.
        skip.only = args.task
        skip.holds = {tid: hold for tid, hold in skip.holds.items() if tid == args.task}
        skip.update(x.id for x in c.load_briefs(p) if x.id != args.task)
        args.parallel, args._width_fixed = 1, True
    skip.update(getattr(args, "skip", None) or [])  # T-5771: tasks another job of the night works (a skipped id never runs)
    budget, step = args.wait * 3600, WAIT_FIRST  # usage-limit waiting left for this run, and the next wait
    cap, run_usd, run_assumed, capped = getattr(args, "max_usd", None), 0.0, 0.0, False
    stall_usd, since_close, stalled_usd = getattr(args, "stall_usd", None), 0.0, False  # T-2669
    from sampo import contract
    if stall_usd is not None:
        args.parallel, args._width_fixed = 1, True  # lanes' sessions aren't measured
    if cap is not None or contract.tracks_usd(p):
        args.parallel, args._width_fixed = 1, True  # lanes' sessions aren't measured (T-1158: nor under a USD contract)
    if cap is not None:
        args.parallel, args._width_fixed = 1, True  # lanes' sessions aren't measured, so a capped run goes one at a time
    _set_measured(p, stall_usd is not None or cap is not None or contract.tracks_usd(p))  # review T-10864
    if serving and args.parallel == 1 and (cap is not None or stall_usd is not None or contract.tracks_usd(p)):
        raise c.PolicyError(f"fm serve is running Remote Control for {p.slug}, so fm run works beside it only in lanes, "
                            f"and a measured run (--max-usd, --stall-usd or a USD contract) works the main checkout: "
                            f"drop the cap, or fm serve stop first")
    # T-11387: a person's live session owns the main checkout as serve's does, so a worker beside it starts in a lane. The
    # run's own workers there are not that session. A measured run stays in the main checkout: a lane's spend isn't measured
    served, own = serving, set()
    unmeasured = cap is None and stall_usd is None and not contract.tracks_usd(p)
    if args.parallel == 1 and not serving and not getattr(args, "_handoff", None):
        # T-9685 review: a serial run resumes no kept lane (kept is pool-only), so each kept lane whose worker is gone is
        # stamped returned at its start, or the lane pilot never sees it when the run ends before its no-head stamp. A busy
        # lock is asked again by that stamp (the run's end) and by the next run's start.
        _stamp_kept_returns(p, skip)
    pin0, retry_at = _pin_sha(), 0.0  # T-7360: the control pin the run started on; a refused re-exec is asked again later
    idle_pass = _EmptyBackoff()  # T-11357: passes that fill nothing wait, 30 s doubling to 5 min, cut short by a ledger write
    continuation = None
    from sampo import bus, lanes as slanes
    pressure_waits = 0

    def defer_start(reason):
        nonlocal pressure_waits
        if not pressure_waits:
            print(f"fm run: waiting before new starts: {reason}", flush=True)
        pressure_waits += 1
        if pressure_waits >= LOAD_TRIES:
            sys.exit(f"fm run: {reason}, stopping (queued tasks keep their place)")
        time.sleep(LOAD_RETRY_S)

    args._orphan_due, args._orphan_said = 0.0, None
    args._orphan_stop = threading.Event()
    resources.callback(args._orphan_stop.set)
    closing = None  # T-14641: why the run stopped at a clean point
    while finished + len(built) < _run_cap(p, args.max):
        idle_pass.mark(p)  # T-12961
        if not skip.only:
            bus.steering_tick(p)
        previous, continuation = continuation, None  # any skip, failure, pool pass or retry discards a warm turn
        carried = getattr(args, "_handoff", None) or {}
        carried_count = len(carried.get("live") or []) + len(carried.get("to_merge") or [])
        handed = bool(carried_count or carried.get("pending_returns"))  # a missed exit needs the pool, but no slot
        _publish_run(p, _run_cap(p, args.max), finished, carried_count, roles=getattr(args, "role_caps", None), args=args)  # T-9715: the state a raise of --max reads
        if getattr(args, "_chores", None) is not None:  # T-10522: a chore that ended is recorded, the next one starts
            args._chores.tick()
        if _held(p):  # T-0436: before the first session and between every two (T-13638: or this project's own hold)
            fail(c.PAUSED if c.panicked() else c.PAUSED_PROJECT, code=STOPPED_EXIT)
        if not skip.only and not handed and (closing := _closing(args)):  # T-14641: a named task still runs
            print(f"fm run: stopped at a clean point: {closing['line']}\n" + _clean_stop(p, closing["line"], finished), flush=True)
            _notify(p, f"stopped at a clean point, {closing['line']}: {finished} task(s) done, the rest is kept")
            break
        _after_clean_stop(p)
        _report_overload(args, log, p=p)
        if not skip.only:  # T-10624: the project watchdog can stop independent jobs and file tasks.
            with contextlib.suppress(Exception):
                from sampo import overrun
                overrun.tick(p)
        from sampo import contract  # T-1158
        if bound := contract.over(p):
            print(f"fm run: contract {contract.said(bound)}; no more tasks started\n"
                  + contract.receipt(p), flush=True)
            break
        if cap is not None and run_usd >= cap:  # T-1046: measured from each session's JSON result
            print(f"fm run: spend cap reached (${run_usd:.2f} of ${cap:.2f}); no more tasks started", flush=True)
            capped = True
            break
        if stall_usd is not None and since_close >= stall_usd:
            print(f"fm run: --stall-usd reached (${since_close:.2f} spent since the last close, limit "
                  f"${stall_usd:.2f}); no more tasks started", flush=True)
            stalled_usd = True
            break
        if not handed and _reexec_due(pin0) and time.monotonic() >= retry_at:  # T-7360: a serial run takes changed code here too
            if not _hand_over(p, args, {}, skip, told, fails, finished):  # no session is live between serial rounds
                retry_at = time.monotonic() + CODE_CHECK_S
        # The one-task path can run entirely outside the pool. Check before lane
        # discovery and re-enter through pause, spend and contract checks on a retry.
        # An inherited run must first restore its watchers, even on a strained host.
        if not handed and (pressure := slanes.queue_pressure(p)):
            defer_start(pressure)
            continue
        fit = args.fit or bool(_ahead_of_pace(p))
        par = _live_parallel(p, args)  # T-8474: the width a later sampo run --parallel N handed this run, else its own
        b = None
        beside = unmeasured and not served and c.other_live_session(own, SESSION_LIVE_MIN, slug=p.slug) is not None
        serving = served or beside
        if not handed:  # restore watchers before the expensive discovery and leftover sweep
            if par > 1 or serving:  # T-6551: a scope is derived before the pool picks
                _fill_scopes(p, c.load_briefs(p), skip, told)
            _readmit_held(p, skip)  # T-12250: a held task is picked again once its time passed and trunk moved
            _stage_tick(p)
            b = _next_runnable(p, skip, told, fit=fit, retry=True)  # T-11405: the retry of a merged task's close
            if beside and b and b.status != "planned":  # its work so far stands in the main checkout: a lane starts without it
                beside = serving = False
            if beside and b and "beside a session" not in told:
                told.add("beside a session")
                print("a live session works in the main checkout: this run's workers start in lanes", flush=True)
            try:  # T-11406: a closed task's leftover lane is sorted by its content, once per tip: already on trunk → its worktree goes
                for tid, verdict, why in (() if skip.only else slanes.sort_leftovers(p)):
                    if verdict in ("unlanded", "kept", "error"):
                        print(f"{tid}: leftover lane {verdict}: {why}", flush=True)
            except Exception as e:  # noqa: BLE001 — a sweep that fails is said, and never stops the run
                print(f"fm run: leftover lanes not sorted ({e})", file=sys.stderr, flush=True)
            if not skip.only:
                _orphan_tick(p, args)
                _fix_wait_tick(p)
        slots = min(par, _pool_cap(p))  # the free slots; --max (a raise of it included) bounds the room in the pool
        cap_left = _run_cap(p, args.max) - finished - len(built)
        width = min(slots, cap_left)
        serial_trace = {}
        batch = _batch(p, b, skip, width, trace=serial_trace) if b else []
        # T-7259: under --parallel a head no lane takes (a plan gap) goes to the pool, which skips it naming the gap and
        # runs the rest; alone it would run in the main checkout, past the gate every lane start applies
        gapped = bool(b and width > 1 and not serving and _lane_gaps(p, b, c.effective_autonomy(p)))
        kept = not handed and (par > 1 or serving) and not (b and (serving or len(batch) > 1 or gapped))  # T-6442: lanes an earlier run kept with work are resumed by the pool
        try:
            if kept:
                kept = _kept_lanes(p, skip)
                if b and b.id in skip:  # a busy take-back invalidated the earlier fresh pick
                    continue
        except c.LockTimeout:  # a busy project lock (another session's long hold): no lane is taken this pass, the next one takes them
            kept = False
        if not b and not kept and not handed:
            # T-9685: no pool starts here, so the start's stamp (_queue_kept, in the pool) never runs: a kept lane past its
            # resume cap whose worker is gone is stamped returned here, or the pilot never sees it. A lock the stamp
            # finds busy leaves the lane for the next run's start.
            _stamp_kept_returns(p, skip)
            # TREE 2.3: a process of its own joins finished pieces; a move of a tree, a pause or a task filed meanwhile: pick again
            if not skip.only and bigjoin.settle(p, args, lambda: bool(_held(p) or _next_runnable(p, skip, told, fit=fit, preview=True))):
                continue
            break
        if getattr(args, "_warm_before_dispatch", False) is True:  # T-5433: one warm at operator session startup
            args._warm_before_dispatch = False
            cli._warm_index()
        # T-7319: kept is False (not a list) when no lane is kept, and batch is empty for a head that waits on a dependency
        beat(p, "run", args.timeout * 60, " ".join(x.id for x in batch) or " ".join(x.id for x, _ in kept or ()))
        # With just one admitted task the ordinary path would build in the main checkout.
        # Enter the pool only if that head is also lane-ready and has a possible partner.
        groupable = (len(batch) == 1 and width >= 2 and batch[0].tier == "S" and _batch_opt_in(p, args)
                     and any(x.id != batch[0].id and x.id not in skip and x.status == "planned"
                             and x.tier == "S" and x.type == batch[0].type and not c.intake_assigned(x)
                             and _batch_files(batch[0]).intersection(_batch_files(x))
                             for x in c.load_briefs(p))
                     and bool(_batch(p, batch[0], skip, 1, running=[])))
        # TREE 2.3: a piece is joined from a lane, never built on trunk; one that comes after a sibling needs big/<parent>, which trunk
        # lacks. The one a sibling waits for too, with the switch off: built on trunk it is never joined, and the sibling waits for ever
        piece = bool(batch and b.meta.get("big_key") and not c.is_big(b)
                     and (bigjoin.on(p) or b.meta.get("depends_on") or any(
                         b.id in (x.meta.get("depends_on") or []) and x.meta.get("parent") == b.meta.get("parent")
                         and x.meta.get("big_key") and x.status not in c.CLOSED for x in c.load_briefs(p))))
        if piece and b.status != "planned" and not (kept or handed):  # the pool starts planned tasks only: it would be picked for ever
            skip.add(b.id)  # for this run: whoever set it so may still be at work
            print(f"{b.id} is {b.status}; a piece of {b.meta.get('parent')} starts only from planned, in a lane of its own; held for "
                  f"this run. If nobody works on it: sampo task set {b.id} status=planned", flush=True)
            continue
        if kept or len(batch) > 1 or serving or gapped or handed or groupable or piece:  # T-0167: independent tasks at once, each in its lane, merged back one by one
            if par > width < cap_left:
                print(f"lanes at once: {width} (fm lane max N raises it, up to 100)", flush=True)
            idle_pass.pause(p)  # T-11357: the last pass filled nothing: wait for a ledger write or the backoff's time
            fails0 = fails
            args._planned_pass = False  # T-11357 review: set by this pool pass when a planning worker ends
            try:  # T-3294: a rolling pool: the next task starts when any lane ends
                c.log_event(p, "pool_start", data={"slots": slots, "left": args.max - finished, "fails": fails}, wait=False)  # T-14714
                done, fails, limited = _run_pool(p, args, models, log, skip, told, fit, slots, args.max - finished, fails)
                c.log_event(p, "pool_end", data={"done": done, "fails": fails, "limited": limited}, wait=False)  # T-14714
            except FileNotFoundError as e:  # T-12716: only the claude binary reads as "not on PATH"; any other is named
                raise _missing_file(e) from e
            finished += done
            idle_pass.note(bool(done or fails != fails0 or limited or args._planned_pass))  # T-11357: a pass that finished, failed, planned or hit a limit did work
            pressure_waits = 0
            args._handoff = None  # T-7360: consumed by this pool call; never offered to a second one
            if fails >= FAILS_MAX:
                fail(f"{fails} sessions in a row ended unfinished; stopping")
            if limited:
                args.parallel, args._width_fixed = 1, True  # one at a time from here, which waits a usage limit out
                print("usage limit hit: no more lanes this run; one task at a time from here", flush=True)
            continue
        if b and not batch:  # T-7319: the serial path never starts a head that waits on an open dependency alone here
            reason, dep = serial_trace.get(b.id, (HOLD_NO_BATCH, None))
            _hold_out(p, skip, b.id, reason)
            why = f"waits on {dep} (open){_join_hint(p, b, dep)}" if reason == HOLD_OPEN_DEP else reason
            print(f"{b.id} {why}; skipped", flush=True)
            continue
        if _run_batch_held(p, b, skip, args, cap_left):
            continue
        if _task_capped(p, b.id, skip):
            continue
        # T-6936: width one can fall through to a main-checkout worker. Give a planned M
        # task the usual fill before routing. A successful write requires a new pick because
        # ownership, dependencies and limits may have changed while the planner ran.
        if b.status == "planned" and b.tier == "M" and (gaps := _lane_gaps(p, b, c.effective_autonomy(p))):
            detail = ""
            if not getattr(args, "runner", None) and _fill_entry(p, b, c.effective_autonomy(p)):
                try:
                    written, refusals = _fill_plans(p, [b])
                    if b.id in written:
                        continue
                    detail = refusals.get(b.id, "")
                except Exception as exc:  # match the pool's failed planning pass
                    detail = f"planning pass failed ({type(exc).__name__})"
            _hold_out(p, skip, b.id, HOLD_PLAN_GAP)
            c.log_plan_gate_refused(p, gaps, task=b.id)
            note = f" ({c.fit(c.plain(c.redact(detail)), 180)})" if detail else ""
            print(f"{b.id}: held before focus: {c.redact(c.gap_line(gaps[0]))}{note}", flush=True)
            continue
        _on_server(p, b, None)  # T-12796: a serial session runs on the run's own server
        sess = _routed(p, b, models, args)
        if sess is not models:
            b = c.find_brief(p, b.id) or b  # the route stamped its model on the brief
        before, found = _fingerprint(b), _repeat_key(p, b)
        model = sess.get(b.tier)
        # T-8319: the run's own session id, with a window on its task (as the lane worker and the lane pilot): the session's
        # hooks trust the task's drive skips only for that id, never for a shell that sets the name
        from sampo import pilotsig
        scope = _warm_scope(p, b, model, args) if par == 1 and c.env_get("SAMPO_RUN_BATCH") == "1" else None
        chosen = accounts.env_for() if scope else None
        if chosen:
            scope = None
        if previous and (b.status != "planned" or previous["scope"] != scope or previous["task"] == b.id
                         or previous["tree"] != c.worktree_id(p.root)):
            previous = None
        sid = previous["sid"] if previous else str(uuid.uuid4())
        if _worker_holds(b):
            _hold_out(p, skip, b.id, HOLD_LIVE_WORKER)
            continue
        if not pilotsig.fix_window(p, b.id, sid, args.timeout * 60 + pilotsig.FIX_WINDOW_SLACK, held_by=_worker_holds):
            _hold_out(p, skip, b.id, HOLD_RUN_WINDOW)
            print(f"{b.id}: its run window could not be recorded; skipped", flush=True)
            continue
        current = c.find_brief(p, b.id)
        if not _contract_ok(current, sid) or not _same_contract(b, current):
            pilotsig.fix_window(p, b.id, only=sid)
            _hold_out(p, skip, b.id, HOLD_PLAN_GAP)
            c.log_event(p, "run_contract_hold", task=b.id, data={"reason": "missing or stale contract"})
            continue
        cmd = _session_cmd(p, b, args, sess, sid, warm=True) if previous else _session_cmd(p, b, args, sess, sid)
        advice = {} if previous else _runner_fix(p, b, cmd, sid)
        if soft_notes.get(b.id) and _direct_prompt(cmd):  # T-10424: the session before was stopped at its soft deadline
            cmd[2] += "\n" + soft_notes[b.id]
        # T-10424: the files as this session finds them: a changed tree at the soft deadline is work to go on from
        tree0 = None if getattr(args, "runner", None) else c.worktree_id(p.root)
        from sampo import budget as sbudget
        # A resumed transcript also contains the prior task. Never charge its entire history to this one.
        key = sbudget.session_hash(sid) if "--session-id" in cmd and sid in cmd else None
        t0 = time.monotonic()
        import tempfile
        acct_env = chosen if chosen is not None else accounts.env_for()
        from sampo import ideas  # T-5706: as the lane path does, a pool folder not ours to trust is not used
        if ideas.config_dir_problem(acct_env):
            acct_env = {}
        with tempfile.TemporaryFile("w+", errors="replace") as so, tempfile.TemporaryFile("w+", errors="replace") as se:
            try:
                # T-12089: reserve the serial worker before spawn. A concurrent --task must see the occupied last slot.
                _publish_run(p, _run_cap(p, args.max), finished, _run_units(b), roles=getattr(args, "role_caps", None),
                             args=args, slots=1, free=0, tasks=[b.id], skipped=skip)
                _runner_step(p.root, "runner_pre", p.root)  # T-13931
                own.add(sid)
                proc = _launch_serial(p, b, sid, cmd, cwd=p.root, env=_session_env(b, args, sid, acct_env),
                                      stdout=so, stderr=se, text=True, start_new_session=True)
                if proc is None:
                    pilotsig.fix_window(p, b.id, only=sid)
                    continue  # the loop reports the frozen contract and stops
                pressure_waits = 0
            except _SerialFocusGap as exc:
                pilotsig.fix_window(p, b.id, only=sid)
                _hold_out(p, skip, b.id, HOLD_PLAN_GAP)
                c.log_plan_gate_refused(p, exc.gaps, task=b.id)
                print(str(exc), flush=True)
                continue
            except _SpendHold as exc:  # T-6504: a refused budget holds the task on its clock; the loop goes on
                pilotsig.fix_window(p, b.id, only=sid)
                _hold_out(p, skip, b.id, HOLD_BUDGET)
                print(str(exc), flush=True)
                continue
            except StartPressure as e:
                pilotsig.fix_window(p, b.id, only=sid)
                defer_start(str(e))
                continue
            except FileNotFoundError as e:  # the window closes with the run that never started
                pilotsig.fix_window(p, b.id, only=sid)
                raise _missing_file(e) from e
            except BaseException:
                pilotsig.fix_window(p, b.id, only=sid)
                raise
            try:
                if getattr(args, "plain", False):  # T-13935: the serial run says it too, as the pool does
                    print(f"fm run: {b.id} started", flush=True)
                # No lane exists in the single-worker path. Keep run_lane specific to checked-out lanes.
                _record_builder_spawn(cmd, model)
                c.log_event(p, "run_serial", task=b.id, data={**advice, "model": model, "tier": b.tier, "session_hash": key})
                watch = functools.partial(_watch, proc, p.root, t0 + args.timeout * 60, getattr(args, "stall", 20) * 60,
                                          halt=lambda: c.project_hold(p))  # T-13638: this project's own hold stops it too
                ending = _end_watch(args, skip.only)  # T-14641: the usage may end before the session's time does
                soft_s = t0 + SOFT_FRAC * args.timeout * 60
                code, why = watch(soft=(lambda: 0.0 if ending() else soft_s) if tree0 else None)
                if why == "soft" and not ending() and (sessions.get(b.id, 0) + 1 >= SESSIONS_PER_TASK or c.worktree_id(p.root) == tree0):
                    code, why = watch()  # T-10424: nothing new to go on from, or no session left for it: it keeps its full time
            except BaseException:
                if proc.poll() is None:
                    _stop(proc)
                _record_stopped(p, b.id, so, key, p.root, args)
                raise
            finally:
                pilotsig.fix_window(p, b.id, only=sid)  # T-8319: the window closes with its run
            if code is None:
                _stop(proc)  # the whole process group: tools the session started go too
            so.seek(0)
            se.seek(0)
            streams = (so.read(), se.read())
        output = streams[0] + streams[1]
        if getattr(args, "plain", False):
            print(f"fm run: {b.id} left the run", flush=True)  # its outcome line follows
        _runner_step(p.root, "runner_post", p.root)  # T-13931
        from sampo import contract
        timing = _session_time(t0)
        runner, killed = getattr(args, "runner", None), bool(why) or code is None
        usd_session, spent = _record_session(p, b.id, streams[0], key, p.root, finished=code == 0 and not why,
                                             claude=not runner, killed=killed, since=time.time() - (time.monotonic() - t0) - 1)
        unchecked = _unchecked_exit(args, code, why, *streams)
        # Record every exit before a usage wait, failover, timeout or crash can leave the loop.
        turns = _reported_turns(streams[0], args, session_key=key)
        c.log_event(p, "run_session", task=b.id, data={**turns, "model": model or "default", "tokens": spent,
                                                       "session_hash": key, **timing, "exit": code, "stop": "unchecked_action" if unchecked else why})
        if cap is not None or stall_usd is not None or contract.tracks_usd(p):  # the result line's cost, counted even when the session didn't finish
            assumed = _assumed_session(usd_session, not runner, killed) or 0.0  # no cost told: counted, never as nothing
            if usd_session is None and runner:
                usd_session = _runner_usd(p, b.id, time.time() - (time.monotonic() - t0) - 1)
            run_usd += (usd_session or 0.0) + assumed  # (only read under --max-usd)
            since_close += (usd_session or 0.0) + assumed
            run_assumed += assumed
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"== {c.now()} {b.id} exit {code}{' (' + why + ')' if why else ''}\n{c.redact(output)}\n")
        if why == "stalled":  # T-0447: stopped; it resumes from its brief in a fresh session if it moved at all
            c.log_event(p, "run_stalled", task=b.id, data={"minutes": args.stall})
            print(f"{b.id}: stalled (its transcript didn't move for {args.stall:g} min); stopped it", flush=True)
            code = 0
        elif why == "soft":  # T-10424: its files stay in the checkout, and a fresh session goes on from them in this same run
            soft_notes[b.id] = _soft_note(p, b.id, args.timeout, streams[0] or streams[1], early=ending())
            print(f"{b.id} stopped before the usage ran out: its files are kept" if ending() else f"{b.id} reached its soft deadline ({int(SOFT_FRAC * 100)}% of the {args.timeout:g}-minute cap): "
                  "its files are kept and a fresh session goes on from them", flush=True)
            code = 0
        elif why == "paused":
            fail(f"{b.id}: stopped by fm pause --now; {c.PAUSED}", code=STOPPED_EXIT)
        elif code is None:  # T-7104: only an unattended run (a systemd unit, which restarts it) blocks the task it timed out on
            fail(f"{b.id}: the session hit the {args.timeout}-minute limit; stopping",
                 quarantine=b.id if os.environ.get("INVOCATION_ID") else None)
        # either stream's short last line (T-6823 review: a long log line is no limit; a stderr warning never hides it)
        if accounts.usage_limited(streams[0], streams[1], code):
            if _task_capped(p, b.id, skip, announce=False):
                fail(f"{b.id}: usage limit reached and retry held by the task budget")
            if acct_env:  # T-6403: that account is out; a free one of the pool takes the retry at once, no wait
                try:
                    nxt = accounts.fail_over_dir(acct_env["CLAUDE_CONFIG_DIR"])
                except (TimeoutError, OSError):  # the pool lock is busy or the registry is unwritable: no free account is known now, so the retry waits as before
                    nxt = None
                if nxt and accounts.headroom(nxt["name"]) > 0:
                    print(f"{b.id}: usage limit on one account; retrying on {nxt['name']} now", flush=True)
                    continue
            if budget <= 0:
                if args.failover and _task_capped(p, b.id, skip, handoff=True):
                    fail(f"{b.id}: usage limit reached and failover held by the task budget")
                if args.failover and args.failover != "code":
                    fail(_failover(p, b, args.failover))
                handoff = (args.failover == "code" and not unchecked and not why
                           and _code_failover(p, b, args, t0 + args.timeout * 60))
                if not handoff:
                    fail(f"{b.id}: usage limit still in effect after waiting {args.wait:g} h (--wait); stopping")
                line, handed_built = handoff
                if not handed_built:
                    fail(f"{line}; stopping", code=STOPPED_EXIT if _held(p) else 1)
                print(line, flush=True)
                _notify(p, f"{b.id} built in its lane, waits for review and land: {b.title[:80]}")
                built.append(b.id)
                continue
            else:
                pause, step = min(step, budget), min(step * 2, WAIT_STEP_MAX)
                budget -= pause
                msg = f"{b.id}: usage limit; retrying at {time.strftime('%H:%M', time.localtime(time.time() + pause))}"
                print(msg, flush=True)
                with open(log, "a", encoding="utf-8") as f:
                    f.write(f"== {c.now()} {msg}\n")
                beat(p, "run", pause, f"{b.id}: usage-limit wait")
                time.sleep(pause)
                continue
        if code != 0:
            fail(f"{b.id}: {'fm code on ' + args.runner if getattr(args, 'runner', None) else 'claude'} exited {code} "
                 f"({_UNCHECKED_REASON if unchecked else 'login or crash'}); stopping")
        step = WAIT_FIRST
        how = f" ({model or 'default model'}, {spent:,} input-equivalent tokens)" if spent else ""
        after = c.find_brief(p, b.id)
        if after.status == "done":
            finished, fails, since_close = finished + _run_units(b), 0, 0.0
            if scope and not (unchecked or why):
                continuation = _warm_after(p, after, sid, scope, previous, streams[0])
            print(f"{b.id} done{how}")
            _notify(p, f"{b.id} done: {b.title[:80]}")
        elif after.status in c.SET_ASIDE:
            # a block says why and the run moves on: it isn't a failure (a crash or no progress is)
            _hold_out(p, skip, b.id, HOLD_BLOCKED)
            print(f"{b.id} {after.status}{how}")
            _notify(p, f"{b.id} {after.status}: {b.title[:80]}")
        elif getattr(args, "runner", None) and after.meta.get("lane") and not b.meta.get("lane"):
            # sampo code --task took the task into its own lane (smith._task_in_lane) and exits 0 only when it is built there
            built.append(b.id)
            print(f"{b.id} built in its lane {after.meta['lane']}; it waits for its review and land (sampo lane list){how}", flush=True)
            _notify(p, f"{b.id} built in its lane, waits for review and land: {b.title[:80]}")
        elif why != "soft" and _fingerprint(after) == before:  # T-10424: a soft stop moved the files, which no brief line shows
            fail(f"{b.id}: no progress in a fresh session; stopping", quarantine=b.id)
        elif found and _repeat_key(p, after) == found:  # T-1825: the next session would start where this one did
            _hold_out(p, skip, b.id, HOLD_BLOCKED)
            block(b.id, f"its session left the files and the failing check unchanged ({found[1][2:240]}); another "
                        "session would repeat it: change the approach or the check first")
            print(f"{b.id} blocked: its session left the files and the failing check unchanged{how}", flush=True)
            _notify(p, f"{b.id} blocked (a session would repeat the last): {b.title[:80]}")
        else:
            sessions[b.id] = sessions.get(b.id, 0) + 1
            if sessions[b.id] >= SESSIONS_PER_TASK:
                fail(f"{b.id} still not done after {SESSIONS_PER_TASK} sessions; stopping", quarantine=b.id)
    _notify(p, f"fm run finished: {finished} task(s) done")
    print(f"fm run: {finished} task{'s' if finished != 1 else ''} done"
          + (f"; {len(built)} built in {'its lane' if len(built) == 1 else 'their lanes'}, waiting for review and land ({', '.join(built)})"
             if built else "")
          + ("; stopped before the usage ran out (sampo run --task ID still works one task)" if closing else
             "; spend cap reached" if capped else "; --stall-usd reached: spent without a close" if stalled_usd else "; the queue has nothing else runnable" if finished + len(built) < _run_cap(p, args.max)
             else f"; stopped at --max {_run_cap(p, args.max)}"))
    if run_usd > 0:  # T-2655: the run's spend (measured only under --max-usd or a USD contract) and what it bought
        from sampo import contract
        print(f"fm run: spend ${run_usd:.2f}" + (f" (${run_assumed:.2f} of it assumed: a session told no cost)" if run_assumed else "")
              + contract.yield_text(finished, run_usd), flush=True)
    try:  # T-2374: what waits on the user ends the run's report
        from sampo import grants
        if grants.line(p):
            print(grants.line(p))
    except Exception:
        pass
