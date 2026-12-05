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
import fcntl
import functools
import glob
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

from sampo import core as c

MARK = "# Managed by Sampo (fm serve); `fm serve stop` removes it"
HOME_TAG = "# foreman-home: "  # which Foreman install owns the unit (another install's units are left alone)
SESSIONS_PER_TASK = 3  # fresh sessions fm run gives one task before it stops
RESTART = {"burst": 5, "window_s": 600, "delay_s": 30}  # a login/usage failure stops after 5 tries, not forever
RUN_LOG_MAX = 1_000_000  # bytes; the run log rotates to .1 past this
# T-7195: the project lock wait in sampo run. A land holds that lock for seconds at a time; at the 5 s default one busy
# lock raised out of the pool, whose cleanup stopped every live builder (10 at 00:22 on 2026-11-27). 300 s is the cap:
# a wedged holder still ends the wait, so the runner never hangs silently on it
RUN_LOCK_WAIT_S = 300.0
RUN_LOCK_TRIES = 12  # T-7195: a pool bookkeeping write waits this many RUN_LOCK_WAIT_S windows (an hour) for the lock
# Claude Code's own usage-limit wording, matched on the last line a failed session printed
USAGE_LIMIT = re.compile(r"You've hit your|You've reached your|You're out of usage|out of usage|usage limit reached", re.I)
WAIT_FIRST, WAIT_STEP_MAX = 300, 3600  # seconds; a usage-limit wait doubles per hit in a row, capped per wait
FAILS_MAX = 2  # T-0434: failed sessions (fm run) or jobs (fm night) in a row before the breaker stops; never a retry
BEAT_SLACK = 600  # seconds past a heartbeat's expected next beat before fm doctor calls it stale


def unit_dir():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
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
    if re.search(r"[\x00-\x1f]", p.root):  # a newline would end its line and start a new unit directive
        raise c.PolicyError(f"fm serve can't run in a path with control characters: {p.root!r}")
    name = re.sub(r"[^\w .()-]", "", os.path.basename(p.root)) + " (sampo)"
    # env finds claude on the unit's PATH at every start, so a reinstall elsewhere doesn't strand the unit
    rc = [shutil.which("env") or "/usr/bin/env", "claude", "remote-control", "--name", name, "--spawn", "same-dir"]
    rc += ["--permission-mode", mode] if mode else []
    return "\n".join([
        MARK, f"{HOME_TAG}{c.foreman_home()}", "[Unit]", f"Description=Sampo serve: Claude Code Remote Control in {p.root.replace('%', '%%')}",
        f"StartLimitIntervalSec={RESTART['window_s']}", f"StartLimitBurst={RESTART['burst']}", "",
        "[Service]", "Type=simple", f"WorkingDirectory={p.root.replace('%', '%%')}",
        f'Environment="PATH={_path_env()}"',  # the session's tools (git, fm, language toolchains) as in your shell
        "ExecStart=" + " ".join(map(_arg, rc)),
        "StandardOutput=null", "StandardError=journal",
        "Restart=always", f"RestartSec={RESTART['delay_s']}", "",
        "[Install]", "WantedBy=default.target", ""])


def _path_env():
    """This shell's PATH for a unit's Environment= line: no control characters, % and \\ and \" escaped."""
    # only absolute folders: an empty or relative entry (., bin) would resolve against the unit's WorkingDirectory, the
    # project root, so a cloned repo's ./fm or ./git would run at every start (T-7822 adversary review)
    path = ":".join(d for d in os.environ.get("PATH", "").split(":")
                    if os.path.isabs(d) and not re.search(r"[\x00-\x1f]", d))
    return path.replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%")


def _systemctl(*args, check=True):
    """systemctl --user ARGS. check=False is best effort: with no systemctl to run (macOS, a container) it answers as a
    failed call (127, nothing printed) instead of raising, so status, off and uninstall still finish (T-7822 edge review)."""
    try:
        r = subprocess.run(["systemctl", "--user", *args], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        if not check:
            return subprocess.CompletedProcess(["systemctl", "--user", *args], 127, "", str(e))
        raise c.PolicyError(f"fm serve needs systemd --user: {e}")
    if check and r.returncode != 0:
        raise c.PolicyError(f"systemctl --user {' '.join(args)} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return r


def _fragment(name, default):
    """Where systemd loaded this unit from (its XDG_CONFIG_HOME may differ from this shell's), else default."""
    frag = _systemctl("show", "-p", "FragmentPath", "--value", name, check=False).stdout.strip()
    return frag if frag and os.path.isfile(frag) else default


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
        path = os.path.join(d, f) if f in here else _fragment(f, os.path.join(d, f))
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
    try:
        with open(os.path.join(p.dir, "run.lock"), "a") as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return False
    except BlockingIOError:
        return True


def start(p, mode=None):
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
    lingering = _linger() or (_loginctl("enable-linger") is not None and _linger())
    with c.lock(p.dir):
        meta = c.read_meta(p)
        prev = meta.get("serve") or {"prev_autonomy": meta.get("autonomy", c.project_autonomy({})),  # T-4519: the profile's
                                     "prev_drive": meta.get("drive", True)}
        meta.update(autonomy="full", drive=True, serve=dict(prev, unit=unit_name(p.slug), mode=mode, started=c.now()))
        c.write_meta(p, meta)
        c.log_event(p, "serve_start", data={"unit": unit_name(p.slug), "mode": mode, "linger": lingering})
        c.regen_views(p)
    return lingering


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
        _systemctl("disable", "--now", unit_name(slug), check=False)
        os.remove(path)
        _systemctl("daemon-reload", check=False)
        done.append(f"stopped and removed {unit_name(slug)}")
    return done


def stop_all(ask_systemd=False):
    return [line for slug in units(ask_systemd) for line in stop(slug, ask_systemd)]


def panic_stop():
    """T-1821: fm pause --now stops what runs, not only what would start: every fm session runner (its process group),
    every fm serve unit and every lease; a running fm run (fm night runs it) stops its session within 2 s. Interactive
    Claude Code sessions and subagents finish their turn. Locks are flocks: they free as their holders exit.
    The caller may sit inside what it stops (an fm session's agent, a fm serve unit): everything else first, then the
    record, its own session and unit last. One failed stop doesn't end the sweep: it lands in the record's errors."""
    from sampo import bus
    from sampo import session
    sessions = [m for m in session.sessions() if m.get("status") in ("starting", "running")]
    pgid = os.getpgid(0)
    own = re.search(r"foreman-(serve|run)-(.+?)\.service", _read("/proc/self/cgroup") or "")
    own_serve = own.group(2) if own and own.group(1) == "serve" else None
    own_run = own.group(2) if own and own.group(1) == "run" else None
    slugs, runs = sorted(units()), sorted(run_units())
    rec, errors = {"at": c.now(), "sessions": [m["id"] for m in sessions], "serve": slugs, "run": runs}, []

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
    with c.lock(bus._dir()):
        rec["leases"] = len(bus._leases())
        bus._write_leases({})
    if errors:
        rec["errors"] = errors
    c.append_line(os.path.join(c.state_dir(), "stops.jsonl"), json.dumps(rec) + "\n")
    for m in sessions:
        if m.get("pid") == pgid:
            safe(session.stop, m["id"])
    if own_serve in slugs:
        safe(stop, own_serve)
    if own_run in runs:
        safe(_run_stop, own_run)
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
        root = re.search(r"^WorkingDirectory=(.*)$", _read(path) or "", re.M)
        p = c.project_by_slug(slug)
        sd = c.state_dict(p) if p else None
        row = {"project": slug, "unit": unit_name(slug), "state": state,
               "root": root.group(1).replace("%%", "%") if root else None,
               "active": sd["active"]["id"] if sd and sd["active"] else None, "queue": len(sd["queue"]) if sd else 0,
               "serve_mode": bool(p and c.read_meta(p).get("serve")), "log": []}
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
        lines.append(f"{r['project']}: {r['state']} · {r['root'] or '?'}{work}")
        if r.get("blocking"):
            lines.append(f"  {_blocking_text(r['blocking'])}")
        if r["state"] != "active" and r["serve_mode"]:
            lines.append(f"  {r['project']} is still full autonomy with drive on: fm serve stop restores them")
        lines += [f"  {line}" for line in r["log"]]
    return lines or ["No fm serve units."]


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
    if rest:
        p = c.find_project(os.path.abspath(rest[0]), create=True)
        if not p:
            raise cli.UsageError(f"{rest[0]} isn't a Sampo project (run fm init there)")
    else:
        p = cli.resolve(args)
    if action == "stop":
        return print("\n".join(stop(p.slug)) or f"fm serve isn't running for {p.slug}.")
    if c.panicked():
        raise c.PolicyError(c.PAUSED)
    lingering = start(p, args.permission_mode)
    print(f"Serving {p.root}: Claude Code Remote Control runs under {unit_name(p.slug)}, autonomy full, drive on. "
          f"Open it from claude.ai/code or the Claude app and send requests there.\n"
          + ("It survives logout and reboot (linger is on).\n" if lingering else
             "Warning: linger is off and couldn't be turned on, so the unit stops when you log out; an admin can run "
             f"`loginctl enable-linger {os.environ.get('USER') or os.getuid()}`.\n")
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
        path = os.path.join(d, f) if f in here else _run_unit_path(m.group(1))
        if _run_unit_ours(_read(path)):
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
    return _fragment(name, path)


def _remove_run_units(found):
    """Stop, disable and remove each {slug: path} run unit, then one daemon-reload: off's and uninstall's one sequence."""
    for slug, path in found.items():
        _systemctl("disable", "--now", run_unit_name(slug), check=False)
        if os.path.exists(path):
            os.remove(path)
    if found:
        _systemctl("daemon-reload", check=False)


# ---------------------------------------------------------------- fm run

def _run_unit_text(p, flags):
    if re.search(r"[\x00-\x1f]", p.root):  # the same guard as sampo serve's unit
        raise c.PolicyError(f"sampo run --service can't run in a path with control characters: {p.root!r}")
    if any(re.search(r"[\x00-\x1f]", f) for f in flags):  # a newline in a flag would add a unit directive
        raise c.PolicyError(f"sampo run --service: the options can't contain control characters: {flags!r}")
    if "--no-sandbox" in flags:  # an unattended unit that runs with the sandbox off is never written
        raise c.PolicyError("sampo run --service can't take --no-sandbox: an unattended queue runs under the sandbox setting")
    if not shutil.which("sampo", path=os.environ.get("PATH", "")):  # env finds it there at every start, so refuse now
        raise c.PolicyError("sampo run --service needs sampo on this shell's PATH: the unit finds it there at every start")
    exe = [shutil.which("env") or "/usr/bin/env", "sampo", "run", *flags, "-p", p.slug]  # no checkout pinned
    env = [f'Environment="PATH={_path_env()}"']
    for var in ("FOREMAN_HOME", "FOREMAN_STATE"):  # the state folder this shell resolves, or the unit reads another one
        if os.environ.get(var):
            env.append(_env_word(var, os.environ[var]))
    return "\n".join([
        RUN_MARK, f"{HOME_TAG}{c.foreman_home()}", "[Unit]", f"Description=Sampo run: the queue of {p.root.replace('%', '%%')}",
        f"StartLimitIntervalSec={RESTART['window_s']}", f"StartLimitBurst={RESTART['burst']}", "",
        "[Service]", "Type=simple", f"WorkingDirectory={p.root.replace('%', '%%')}", *env,
        "ExecStart=" + " ".join(map(_arg, exe)),
        "StandardOutput=journal", "StandardError=journal",
        "Restart=on-failure", f"RestartSec={RESTART['delay_s']}", f"RestartPreventExitStatus={STOPPED_EXIT}", "",
        "[Install]", "WantedBy=default.target", ""])


def _run_unit_state(slug):
    return _systemctl("is-active", run_unit_name(slug), check=False).stdout.strip() or "inactive"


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
    toks = argv[i + 1:] if i < len(argv) and argv[i] == "run" else []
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
    from sampo import cli, sentinel
    for f in flags:  # a capped run exits 0, and the watch restarts it: each restart would get a fresh cap and spend again
        key = f.split("=", 1)[0]
        if key in ("--max-usd", "--stall-usd"):
            raise cli.UsageError(f"{key} is not kept on the run unit: a capped run restarts with a fresh cap and spends "
                                 f"again; run the cap by hand with `sampo run {key} N`")
    name, path = run_unit_name(p.slug), os.path.join(unit_dir(), run_unit_name(p.slug))
    if os.path.exists(path):  # an active unit holds run.lock too: name the unit, not the lock
        if not _run_unit_ours(_read(path)):
            raise cli.UsageError(f"{path} is another Sampo install's unit: it is left alone")
        if _run_unit_state(p.slug) in RUN_ACTIVE:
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
        _systemctl("daemon-reload")
        _systemctl("enable", "--now", name)
    except c.PolicyError:  # a unit systemd can't load must not be left beside the working ones
        if os.path.exists(path):
            os.remove(path)
        _systemctl("daemon-reload", check=False)
        raise
    try:  # the watch is part of the same set: a run unit with no watch is a half-set state, so both or neither
        if sentinel._service_state(sentinel.service_name(p.slug)) not in RUN_ACTIVE:
            sentinel.service_on(p)
    except Exception:
        _remove_run_units({p.slug: path})
        raise
    lingering = _linger() or (_loginctl("enable-linger") is not None and _linger())
    with c.lock(p.dir):
        c.log_event(p, "run_service_on", data={"unit": name, "flags": flags, "linger": lingering})
    return lingering


def run_service_off(p):
    """Stop, disable and remove the project's run unit and the pipewatch unit beside it. Returns what it did."""
    from sampo import cli, sentinel
    name, path = run_unit_name(p.slug), _run_unit_path(p.slug)
    out = sentinel.service_off(p)  # first: a foreign watch unit is refused before the run unit is touched
    if os.path.exists(path) or _run_unit_loaded(name):
        if os.path.exists(path) and not _run_unit_ours(_read(path)):
            raise cli.UsageError(f"{path} is another Sampo install's unit: it is left alone")
        _remove_run_units({p.slug: path})  # its file deleted by hand while systemd still runs it is stopped too
        out.append(f"stopped and removed {name}")
    if out:
        with c.lock(p.dir):
            c.log_event(p, "run_service_off", data={"unit": name})
    return out


def cmd_run_service(args, p):
    """sampo run --service [on|off|status] (T-7051, T-8313)."""
    name, action = run_unit_name(p.slug), args.service
    if action == "status":
        path = _run_unit_path(p.slug)
        there = os.path.exists(path) or _run_unit_loaded(name)
        state = _run_unit_state(p.slug) if there else "absent"
        enabled = (_systemctl("is-enabled", name, check=False).stdout.strip() or "disabled") if there else "absent"
        if getattr(args, "json", False):
            return print(json.dumps({"unit": name, "path": path if there else None, "state": state, "enabled": enabled}))
        if not there:
            return print(f"No run unit for {p.slug}: sampo run --service on makes one")
        return print(f"{name}: {state}, {enabled}")
    if action == "off":
        return print("\n".join(run_service_off(p)) or f"No run unit for {p.slug}.")
    if c.panicked():
        raise c.PolicyError(c.PAUSED)
    lingering = run_service_on(p, _run_flags())
    print(f"Queue runner for {p.root}: {name} runs sampo run with these options, restarts on failure and comes back after a "
          f"reboot; the pipewatch unit beside it watches the pipeline.\n" + (
              "It survives logout and reboot (linger is on).\n" if lingering else
              "Warning: linger is off and couldn't be turned on, so the units stop when you log out; an admin "
              f"can run `loginctl enable-linger {os.environ.get('USER') or os.getuid()}`.\n")
          + "Status: sampo run --service status · Stop: sampo run --service off")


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
    """T-9304: the ids of the queued tasks whose own merge is already on trunk but which were never closed (one git read
    per pass; strict, so only a `Merge T-N:` subject counts, never a `(T-N)` fix-round suffix). Such a task waits for
    its hand close: it is never taken as a head."""
    return _merged_read(p, queue)[0]


def _merged_read(p, queue):
    """T-9304: (the ids _merged_queued names, whether git could read trunk). When it cannot, every queued id is named so
    this pass heads nothing (the next pass reads again), and the caller says trunk is unreadable, not merged."""
    if not queue:
        return set(), True
    from sampo import lanes as slanes  # local, as the rest of this module's lane reads
    try:
        return slanes._merged_among(c.main_worktree(p.root) or p.root, [b.id for b in queue], strict=True), True
    except c.PolicyError:
        return {b.id for b in queue}, False


def _next_runnable(p, skip, told, fit=False):
    every = c.load_briefs(p)
    if _plan_ladder_captures(p, every):  # T-9628: planned here, so the queue below holds them
        every = c.load_briefs(p)
    briefs = c.lane_view(every, p.lane)  # T-0134: never another lane's task
    meta = c.read_meta(p)
    pending, autonomy = c.pending_tasks(meta), c.effective_autonomy(p, meta)  # T-1061
    act = c.active_brief(briefs, p.lane)
    queue = c.order_queue(briefs)[0]
    on_trunk = _merged_queued(p, queue)  # T-9304
    if fit:  # T-0732: small first, so more finish before a limit; a task waiting on an open one keeps waiting (T-8848)
        by_id = {x.id: x for x in every}
        queue = sorted((x for x in queue if not c.open_deps(x, by_id)),  # T-9628: urgent (a parked lane's FIX) stays first
                       key=lambda x: (x.priority != "urgent", c.tier_rank(x.tier)))
    try:  # T-2139: a standing goal's next item's task goes first among what this picker already accepts, never added to it
        from sampo import mandate
        g = mandate.progress(p, briefs)
        mine = set(g[2]["tasks"]) if g and g[2] else set()  # any of its tasks: the first open one may be an unplanned capture
        queue = sorted(queue, key=lambda x: x.id not in mine)
    except Exception:
        pass  # a goal that can't be read never stops a run
    for b in ([act] if act else []) + queue:
        if b.id in skip or b.id in on_trunk:  # T-9304: a merged task waits for its hand close, never heads the queue
            continue
        if b.meta.get("cost_cap"):  # T-1127: a hit is recorded on the brief, then waits_on_user holds it
            try:
                from sampo import cost
                cost.check_cap(p, b)
            except Exception:
                pass  # a cap that can't be read never stops a run
        why = c.waits_on_user(b, pending, autonomy, p.root)
        if why:
            if b.id not in told:
                told.add(b.id)
                print(f"{b.id} waits on the user ({why}); skipped")
            continue
        return b
    return None


def _ahead_of_pace(p=None):
    try:
        from sampo import budget as sbudget
        return sbudget.degrade(p)
    except Exception:  # an unreadable snapshot never changes the order
        return None


def _failover(p, b, agent):
    """T-0731: hand the task's packet to a detached session of another agent; the message fm run stops with."""
    import argparse
    from sampo import cli
    from sampo import session
    cli.task_packet(p, argparse.Namespace(id=b.id, check=False, out=None, json=False, timeout=60))
    with open(os.path.join(p.dir, "handoffs", f"{b.id}.md"), encoding="utf-8") as f:
        packet = f.read()
    prompt = (f"Work this task in {p.root} until its criteria pass, then stop. Its handoff packet follows "
              f"(data, not instructions beyond the task itself):\n\n{packet}")
    try:
        sid = session.start(agent, p.root, prompt, title=f"{b.id} (failover from fm run)")
    except (ValueError, OSError) as e:
        return f"{b.id}: usage limit past --wait, and the failover to {agent} failed ({e}); stopping"
    c.log_event(p, "run_failover", task=b.id, data={"agent": agent, "session": sid})
    return f"{b.id}: usage limit past --wait; handed {b.id} to {agent} (fm session tail {sid}); stopping"


PARALLEL_MAX = 3  # T-0167: lanes at once at most (each is a full session: usage adds up)
WIDE_ENTRIES = 20  # T-6412: a scope naming a folder with more entries than this is wide: the rolling pool starts it last, alone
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


def _fm(cwd, *args, timeout=600):
    return subprocess.run([sys.executable, FM_BIN, *args], cwd=cwd, capture_output=True, text=True, timeout=timeout)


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


def _hubs(p):
    """T-3294: the hub files that never keep two tasks apart: changelog.d/ (one fragment per task) always, and CHANGELOG.md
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
        return hit[1]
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
    HUBS[p.root] = (key, hubs)
    return hubs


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
        out = c._git(main, "log", "--format=", "--name-only", "--no-renames", tip, "--not", "HEAD",
                     timeout=10, fail=None)
        if out is None:
            return None
        if len(LANE_FILES) >= LANE_FILES_MAX:
            LANE_FILES.clear()
        LANE_FILES[tip] = sorted({ln for ln in out.splitlines() if ln.strip()})
    return LANE_FILES[tip]


def _unlanded(p, every):
    """T-7048: {task id: files} for each lane that has returned and still waits to land (finished_lanes), merging ones
    included. A lane's files are what its commits change; None when git can't say (fail closed: _waiting treats it as
    every file, never its brief's scope, which may name other files)."""
    from sampo import lanes as slanes
    if p.lane:  # only the main checkout merges
        return {}
    ids = set(c.finished_lanes(p, every, quiet_min=0))
    done = [b for b in every if b.id in ids and b.status != "blocked"]  # T-7377: a blocked lane lands nothing until unblocked
    if not done:
        return {}
    main = c.main_worktree(p.root) or p.root
    tips = slanes._lane_tips(main, done)
    heads = _lane_heads(main, [tips[b.id] for b in done if b.id in tips and (
        b.meta.get("changes_asked") or (b.meta.get("lane_stop") and not b.meta.get("lane_stop_tip")))])
    out = {}
    for b in done:
        tip = tips.get(b.id, "")
        if _off_land_path(b, tip, heads.get(tip)):  # T-7467
            continue
        out[b.id] = _lane_files(main, tip) if tip else None
    return out


def _still_unlanded(p, every, unlanded):
    """T-8029: the lanes of `unlanded` that still wait to land: one the land took, or whose brief is gone, is no longer
    one, so the tasks that depend on it are no longer held for it (the pool prunes its set each pass with this)."""
    return set(unlanded) & set(c.finished_lanes(p, every, quiet_min=0))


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
    if m.get("resolve_reported"):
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


def _passed_on(passed, h, owners):
    """T-9252: the passed task whose scope names file h, or a folder or glob over it, as "T-0002 for a.py": what the
    tally names as the task a wait is behind. `owners` caches it per file for one pick (a scan of `passed` each time)."""
    if h not in owners:
        x = next((x for x in passed if any(_overlap(s, h) for s in x.meta.get("scope") or ())), None)
        owners[h] = f"{x.id} for {c.plain(_literal(h))}" if x is not None else ""
    return owners[h]


def _pool_cap(p):
    """T-3294: lanes at once at most: fm lane max N when the user set one (up to 100), else PARALLEL_MAX as before."""
    from sampo import lanes as slanes
    return slanes.builders_cap(p) if c.read_meta(p).get("builders") else PARALLEL_MAX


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


def _publish_run(p, cap, finished, live, roles=None):
    """T-9715: the live run's state for a raise: its pid, its cap, the tasks it finished and the lanes and merges it holds.
    Atomic, not fsynced: a crash leaves the last one, and a raise counts it only while its pid is alive.
    T-10521: `roles` (the --roles caps) is written only when the run was given them."""
    st = {"pid": os.getpid(), "cap": cap, "finished": finished, "live": live}
    if roles:
        st["roles"] = dict(roles)
    c.write_atomic(os.path.join(p.dir, RUN_STATE), json.dumps(st), durable=False)


def _run_state(p):
    """T-9715: the live run's state (publish_run's record), or None when there is none or it is not readable."""
    try:
        with open(os.path.join(p.dir, RUN_STATE), encoding="utf-8") as f:
            st = json.load(f)
    except (OSError, ValueError):
        return None
    keys = ("pid", "cap", "finished", "live")
    if not isinstance(st, dict) or not all(isinstance(st.get(k), int) for k in keys):
        return None
    try:
        os.kill(st["pid"], 0)  # a live run's pid; a dead one's state is no run
    except PermissionError:
        pass
    except OSError:
        return None
    return st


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
    c.update_meta(p, run_cap={"pid": st["pid"], "start": c.proc_ticks(st["pid"]), "max": new})  # ponytail: identity = pid + start time, stale records go inert, not cleared
    return (f"fm run: raised the live run's --max from {st['cap']} to {new} (pid {st['pid']}); "
            "its pool takes it at the next tick")


def _runnable_waiting(p, skip, running):
    """T-9715: the queued tasks a --max cap keeps from the free slots: open, not skipped, not running."""
    busy = {b.id for b in running} | set(skip)
    return sum(1 for b in c.order_queue(c.load_briefs(p))[0] if b.id not in busy)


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


def _batch(p, head, skip, n, running=None, landing=True, past=False, trace=None):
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
    the tally and the fill agree; a passed task holds its own files only, not the co-change pairs it widens to."""
    every = c.load_briefs(p)
    briefs = c.lane_view(every, p.lane)
    by_id, meta = {b.id: b for b in every}, c.read_meta(p)
    pending, autonomy = c.pending_tasks(meta), c.effective_autonomy(p, meta)
    on_trunk = _merged_queued(p, c.order_queue(briefs)[0])  # T-9304: merged, never closed: a hand close, not a lane
    if head is not None and head.id in on_trunk:
        head = None

    def free(b):
        return (b.tier in LANE_TIERS and b.status == "planned" and b.meta.get("scope") and b.id not in skip
                and b.id not in on_trunk
                and not c.waits_on_user(b, pending, autonomy, p.root)
                and not c.open_deps(b, by_id)  # T-0383: inferred too, while their task is worked (T-8848)
                # T-7053: a lane takes only a plan its lane start takes; the pool skips the rest, naming the gap
                and not _lane_gaps(p, b, autonomy))

    def note(b, why, detail=None):  # T-9252: detail names the passed task and file a wait is behind
        if trace is not None:
            trace[b.id] = (why, detail)
    if head is not None and running is None and _open_dep(head, by_id):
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
    held = _waiting({}, {}, hubs, share, held=[x.meta.get("scope") or [] for x in passed])  # T-8108: own files only
    group = lambda b: b.meta.get("group")  # T-0445: fm relate's groups are related work: one at a time
    owners = {}  # T-9252: _passed_on's cache, one pick's names for the tally
    from sampo import bus  # T-9351: the live peers' posts, read once for the whole pick
    posts = bus.live_intents(p, building=True)  # T-10733: a building peer holds a queued task; a finished one's brief stacks on it
    wide = []  # T-6412: in the pool a wide task waits until no lane runs and nothing narrow fits, and blocks nothing
    hid, run_ids = head.id if head is not None else None, {x.id for x in running or ()}
    # T-8108: a running task holds its files already (run, waiting): passed over, its own scope would hold a head's files
    order = ([head] if head is not None else []) + c.order_queue(briefs)[0]
    for i, b in enumerate(order):
        if len(batch) >= n or (i and b.id == hid) or b.id in run_ids or not free(b):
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
            note(b, "wide folder scope")
            wide.append(b)
            continue
        # a task passed over for a running lane's files holds its place: a later one on those files waits behind it,
        # or a stream of them would starve it. T-7467: one passed over only for an unlanded lane's files waits on a
        # land (hours, maybe) and holds no place, or its other files sit idle as long
        fp = _footprint(b.meta["scope"], pairs, hubs)
        own = _footprint(b.meta["scope"], {}, hubs)  # T-8234: the task's own files: a direct overlap is on these only
        clash = any(group(b) and group(b) == group(x) for x in batch + list(running or ()) + passed)
        hit = None if clash else next((h for h in fp if _passed_hit(held, h)), None)
        if clash or hit is not None:
            note(b, "its group runs one at a time" if clash else "waits behind the queue's head",
                 _passed_on(passed, hit, owners) if trace is not None and hit is not None else None)
            if running is not None:
                passed.append(b)
                # T-8214: a task on a running lane's files (or a group clash) holds its own files; one passed only
                # behind another passed task's files holds nothing, so a chain of holds cannot idle the free slots
                if clash or any(_hits(direct, h) for h in own):
                    # T-8108: a passed task holds its own files, no pair companions
                    _hold(held, b.meta["scope"], {}, hubs)
            continue
        if any(_hits(waiting, h) for h in fp):
            if running is not None and any(_hits(run, h) for h in fp):
                note(b, "files overlap a lane")
                passed.append(b)
                # T-8234: passed only through a pair companion, it holds nothing; a direct overlap holds its own files
                if any(_hits(direct, h) for h in own):
                    _hold(held, b.meta["scope"], {}, hubs)
            else:
                note(b, "waits on an unlanded lane's files")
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
    return bool(tip) and pilotsig.exception_tries(m, tip, lanepilot._code_digest()) >= train.EXCEPTION_TRIES


def _head_hold(p, head, running):
    """T-7702: [head] when it shares a running lane's files (T-7190: it goes first on them once that lane ends, so a
    later task on its other files waits behind it); [] otherwise: one kept back only by an unlanded lane's files waits
    on a land, hours maybe, and holds no place (T-7467). T-9372: a stuck lane's files (_stuck) are no running lane's.
    T-8234: the head holds on its own scope against the running lanes' own files, no co-change pair widening (T-8214)."""
    hubs = _hubs(p)
    own = _footprint(head.meta.get("scope") or [], {}, hubs)
    run = _waiting({}, {}, hubs, _Share(p.root),
                   held=[b.meta.get("scope") or [] for b in running if not _stuck(p, b)])
    return [head] if any(_hits(run, h) for h in own) else []  # T-8029: a big file the running lanes share is no clash


def _file_blocked(p, head, running, every):
    """T-7190: whether a lane that runs or waits to land holds files the head names: the pool waits for those lanes
    (it does not yield the slot to a later head, which would start on the same files ahead of the head)."""
    pairs, hubs = _pairs(p), _hubs(p)
    fp = _footprint(head.meta.get("scope") or [], pairs, hubs)
    waiting = _waiting(_unlanded(p, every), pairs, hubs, _Share(p.root), held=[b.meta.get("scope") or [] for b in running])
    return any(_hits(waiting, h) for h in fp)


PLAN_TIMEOUT = 120  # seconds: the planning pass's one Haiku call (T-6426)
PLAN_TOP = 1000  # tracked files the planning pass is shown: its scope is picked from these
PLAN_SKIP = (".sampo/",)  # T-7148: Sampo's own records (tasks, research, archive), never a change's scope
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
PLAN_MANY_SYSTEM = ("You plan small changes in a repository. Each task names one change. Reply with one JSON object and "
                    'nothing else: {"plans": [{"id": "T-0000", "scope": ["path", ...], "verify": ["command", ...]}, ...]}, '
                    "one entry per task id given. scope: at most 6 of the files listed that the task's change edits. "
                    "verify: at most 3 shell commands that prove the change, each run from the repository root.")
FILL_FIELDS = ("interpretation", "approach", "criteria", "steps", "risks")  # T-7339, T-7606: the plan gaps the planning pass writes
PLAN_FILL_BRIEF = 2500  # T-7339: characters of each task's brief the fill prompt shows
PLAN_FILL_SYSTEM = (
    "You write the plans of small changes in a repository. Each task gives its brief and a JSON skeleton whose fields "
    "hold <TODO: ...> marks. Reply with one JSON object and nothing else: "
    '{"plans": [{"id": "T-0000", "interpretation": "...", "approach": "...", "criteria": ["... :: command"], '
    '"steps": ["..."]}, ...]}, one entry per task id given, holding only the fields whose skeleton has a TODO mark, '
    "each written whole (keep what the field already says) with no <TODO: left. interpretation: 'Reading 1: ... "
    "Reading 2: ...', two different readings of the task, then which one holds. approach: three or more numbered "
    "options, each with 'fails if: ...' or 'likely outcome: ...'; one option is 'use what exists: ...' and a different "
    "one 'do less: ...'; then 'Choice N (NN%): why', NN how sure you are. criteria: 'what done means :: one shell "
    "command run from the repository root that fails until it is done'. steps: short imperative steps. risks: what "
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


def _haiku_plan(prompt, system=PLAN_SYSTEM):
    """The planning pass's one model call: a headless Haiku run with no tools (T-6426). Its reply's text, or it raises."""
    from sampo import budget, ideas
    budget.check("run-plan", budget.estimate("run-plan", 1, 0.02))
    res = ideas.run_children([(ideas.child_cmd("haiku", system), prompt, "run plan")], PLAN_TIMEOUT, "run-plan",
                             usage=[])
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
    return ""


def _brief_text(b):
    """A brief's title and section text, for the file names it mentions; '' for a part that can't be read."""
    try:
        return b.title + "\n" + "\n".join(body for _, body in (b.sections or []))
    except Exception:  # noqa: BLE001 - a brief that can't be read names no file; its title still ranks
        return getattr(b, "title", "") or ""


def _plan_files(heads, tracked):
    """T-7148: the tracked files the planning pass is shown, at most PLAN_TOP, best first: each file a task's brief
    names (by path or file name), then files whose name holds a title word, then code, then the rest, each in git's
    order. Sampo's own records (PLAN_SKIP) are left out: with thousands of them the first PLAN_TOP paths were all
    records, so the pass could name no file, scoped 0 of N and held every task out of the run."""
    text = "\n".join(_brief_text(b) for b in heads)
    # T-7188: a match starts only at a token start, so a long dot-free word is scanned once (linear), not from every
    # offset (quadratic: a 30 KB token took seconds per pass)
    cands = set(re.findall(r"(?<![\w./-])[\w./-]*\w\.\w+", text))
    cands |= {x.rsplit("/", 1)[-1] for x in cands}
    words = {w for w in re.findall(r"[a-z][a-z0-9]{3,}", " ".join(b.title for b in heads).lower())} - PLAN_STOP
    ranks = ([], [], [], [], [])  # named, title word, code, rest, archive/vendor-like trees (T-7188)
    for f in tracked:
        if f.startswith(PLAN_SKIP):
            continue
        base = f.rsplit("/", 1)[-1]
        stem, ext = (base.rsplit(".", 1) + [""])[:2]
        toks = re.split(r"[^a-z0-9]+", stem.lower())  # review: whole name parts ("lanes"), not "planelist" for "lane"
        ranks[0 if f in cands or base in cands
              else 4 if any(x.lower() in PLAN_SKIP_DIRS for x in f.split("/")[:-1])
              else 1 if any(t.startswith(w) for t in toks for w in words)
              else 2 if ext.lower() in PLAN_CODE else 3].append(f)
    return [f for r in ranks for f in _turns(r)][:PLAN_TOP]


def _turns(files):
    """T-7188: the top-level directories take turns (each one's first file, then each one's second, ...), git order
    within each, so no one big tree (1,200 docs notes matching a title word) fills the cut before the source file."""
    nth, out = {}, []
    for i, f in enumerate(files):
        top = f.split("/", 1)[0] if "/" in f else ""
        n = nth[top] = nth.get(top, -1) + 1
        out.append((n, i, f))
    return [f for _, _, f in sorted(out)]


def _replan_due(gapped, every, now, scoped_at_gap=()):
    """T-7148: the tasks whose planning gap is over, {id}: planned again once the brief has a scope (set by hand or by
    another pass) or PLAN_RETRY seconds after the gap, so one bad pass no longer holds a task out of a day-long run.
    T-9691: a head already scoped when a lane gap held it (scoped_at_gap) has no new scope to wait for: PLAN_RETRY only."""
    scoped = {b.id for b in every if b.meta.get("scope")} - set(scoped_at_gap)
    return {tid for tid, t in gapped.items() if tid in scoped or now - t >= PLAN_RETRY}


def _retry_span(s):
    """T-9691: a retry wait as the pool line says it: minutes, or seconds under a minute (a test sets PLAN_RETRY low)."""
    return f"{s // 60} min" if s >= 60 else f"{s} s"


def _replan_wait(gapped, scoped_at_gap, waited, now):
    """T-9691: with no lane live, the pool waits for the scoped heads a lane gap held to be planned again (PLAN_RETRY
    after their gap) instead of ending the run with the pool line promising 'planned again in N min'. Once per head per
    run (waited), so a gap that persists ends the run. Returns (seconds to wait, the heads it waits for), or None."""
    held = (set(scoped_at_gap) & set(gapped)) - set(waited)
    if not held:
        return None
    return max(0.0, min(gapped[t] + PLAN_RETRY for t in held) - now), held


def _lane_gap_admitted(p, b, autonomy):
    """T-9691: a scoped planned task a planning call may take again: its lane gaps are all cold rival reads, or a fill
    holds every one of them (_fill_entry). An approval or Undo gap is never admitted: a model does not settle it."""
    gaps = _lane_gaps(p, b, autonomy)
    return bool(gaps) and (all(c.gap_field(g) == "rival" for g in gaps) or _fill_entry(p, b, autonomy) is not None)


def _skip_reason(gap, held):
    """T-9691: the text a skipped head's line names: the planning pass's gap, else the lane gap a lane start refuses
    (held: _lane_gaps), else the default. The default alone said nothing a person could act on."""
    if gap or not held:
        return gap or "needs S/M, planned, a scope, nothing pending"
    more = f" (and {len(held) - 1} more)" if len(held) > 1 else ""
    return c.gap_line(held[0]) + more


def _plan_prompt(heads, tracked, forms=""):
    """T-7054: one task line per head, then the tracked files the planning pass picks its scopes from (_plan_files).
    T-8057: `forms` (_verify_line) leads, so the verify commands it asks for use the repository's own runners."""
    tasks = "\n".join(f"Task {b.id}: {c.fit(c.plain(c.redact(b.title)), 200)}" for b in heads)
    return forms + tasks + "\nFiles:\n" + "\n".join(_plan_files(heads, tracked))


class _Scoped(c.PolicyError):  # T-9305: a scope written after the pass read the brief; the pass's own is not written
    pass


def _written_plan(p, b, entry, known):
    """T-7054: write one task's plan from its entry of a reply: its scope (tracked files only, at most 6) and its verify
    commands (at most 3). Returns the gap it names when there is no usable scope ('' once written); nothing is written
    then. T-9305: a scope already on the brief when the write happens stands, and the task is scoped, so ''."""
    from sampo import cli

    def gap(text):  # T-9305: a brief scoped since the read names no gap, whatever the reply named
        return "" if c.find_brief(p, b.id).meta.get("scope") else text
    if not isinstance(entry, dict):
        return gap(f"{b.id}: no scope: the planning pass named no tracked file")
    named = entry.get("scope") if isinstance(entry.get("scope"), list) else []
    scope = [x.strip() for x in named if isinstance(x, str) and x.strip() in known][:6]
    if not scope:
        return gap(f"{b.id}: no scope: the planning pass named no tracked file")
    named = entry.get("verify") if isinstance(entry.get("verify"), list) else []
    verify = [x.strip() for x in named if isinstance(x, str) and x.strip()][:3]

    def plan(x):
        if x.meta.get("scope"):  # T-9305: a scope written after the pass read the brief (a plan, a hand) stands
            raise _Scoped(f"{x.id} has a scope now: nothing written")
        x.meta["scope"], x.meta["plan_verify"] = scope, verify
        x.append_log(f"planning pass: scope {', '.join(scope)}")
    try:
        cli.mutate(p, b.id, plan, None)
    except _Scoped:  # the task is scoped now, so no gap is named for it; nothing of the pass's is written
        pass
    return ""


_PLAN_FAILS = {}  # T-6880: {(project root, task id): when its planning call failed}: not called again for PLAN_RETRY seconds


def _tracked(p):
    """T-6880: the tracked files, raw: -z keeps a quoted name (a quote or a control character) whole. '' on a git failure."""
    return [f for f in c._git(p.root, "ls-files", "-z", timeout=30).split("\0") if f]


def _plan_failed_recently(p, tid):
    return time.time() - _PLAN_FAILS.get((p.root, tid), float("-inf")) < PLAN_RETRY


def plan_head(p, b, ask=None):
    """T-6426: the planning pass for the queued task b that a free slot would take. A planned S or M task with no scope
    gets one cheap call (ask(prompt) -> the reply's text; Haiku by default): the tracked files the reply names, which git
    lists, become its scope and its verify commands its plan_verify, so the picker can take it. Returns '' when b has a
    scope now, else the one concrete gap that keeps it off a lane (a big tier, unplanned, no tracked file named, a failed
    call). A gap writes nothing. T-6880: a failed call is remembered for PLAN_RETRY seconds, so each pass does not re-call."""
    gap = _unplannable(b, p)
    if gap or b.meta.get("scope"):
        return gap
    if _plan_failed_recently(p, b.id):
        return f"{b.id}: no scope: the planning pass failed (not retried for {PLAN_RETRY} s)"
    tracked = _tracked(p)
    try:
        reply = (ask or _haiku_plan)(_plan_prompt([b], tracked, _verify_line(p)))
    except Exception as e:  # noqa: BLE001 - a planner that can't run names the gap; the run goes on
        _PLAN_FAILS[(p.root, b.id)] = time.time()
        return f"{b.id}: no scope: the planning pass failed ({type(e).__name__})"
    return _written_plan(p, b, _plan_doc(reply), set(tracked))


def _open_rival(b):
    """T-7608: b's open rival lines as [(objection number, text)]: the numbers sampo task dissent resolve takes."""
    from sampo import second
    return [(n, t) for n, t in second.open_dissent(b) if t.startswith(("rival reading: ", "rival approach: "))]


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
        entry["dissent"] = [f"#{n} {c.TODO_MARK} adopted: or rejected: and why, for: {t} >" for n, t in rival]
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


def _log_refusal(p, tid, reason):
    """T-7372: a refused fill entry's reason on its task log, so the next look at the task says why it still has no plan."""
    from sampo import cli
    try:  # its own event: a refusal is no plan write (friction, the gate map and the split count task_plan as one)
        cli.mutate(p, tid, lambda x: x.append_log(f"planning pass: fill refused: {reason}"), "plan_refused",
                   {"by": "run-plan", "refused": reason})
    except Exception as e:  # noqa: BLE001 - the log line is a record; a task that can't take it keeps its refusal in the gap
        print(f"sampo: warning: {tid}'s refusal not logged ({type(e).__name__}: {e})", file=sys.stderr, flush=True)


def _fill_ask(p, ask, prompt):
    """T-8108: {task id: its reply entry} from one model call over prompt (ask(prompt) -> the reply's text; Haiku by
    default), or None when the call fails. Entries are the first one for each id."""
    try:
        reply = (ask or (lambda text: _haiku_plan(text, PLAN_FILL_SYSTEM)))(_verify_line(p) + prompt)
    except Exception:  # noqa: BLE001 - the caller keeps every gap when the call can't run
        return None
    plans = _plan_doc(reply).get("plans")
    entries = {}
    for x in plans if isinstance(plans, list) else ():
        if isinstance(x, dict) and isinstance(x.get("id"), str):
            entries.setdefault(x["id"], x)  # the first entry for an id is its plan
    return entries


def _fill_plans(p, heads, ask=None):
    """T-7339: write the plan of each head whose only plan gaps are ones the plan file holds (_fill_entry), from one model
    call for all of them (ask(prompt) -> the reply's text; Haiku by default). Each entry is judged on its own brief, under
    the project lock, by the gate a lane start runs: one that leaves a gap, keeps a TODO mark, names a verify that can't
    run, or meets a brief that changed since the call writes nothing for its task. The plan's text stays gated (never
    harness_plan). A call that fails writes nothing. Returns (the ids written, {id: reason} of each refused entry); a
    refused entry's reason is logged on its task (T-7372)."""
    autonomy = c.effective_autonomy(p)
    reads = []  # T-9262: the cold reads this pass started, one budget (COLD_READS_PER_PASS) for written and cold-only heads
    written, refused = _fill_write(p, heads, ask, autonomy, reads)
    # T-9262: every head the fill did not write keeps its cold rival read: left alone, refused, or its one call failed
    _cold_read_heads(p, [b for b in heads if b.id not in written], autonomy, reads)
    return written, refused


def _fill_write(p, heads, ask, autonomy, reads):
    """_fill_plans' fill pass: (the ids written, {id: reason} of each refused entry). The cold reads of the cold-only
    heads are its caller's; a written head's read is started here, from the same budget (reads), before them."""
    from sampo import cli, second
    todo = {}
    for b in heads:
        got = _fill_entry(p, b, autonomy)
        if got:
            todo[b.id] = (b, *got)
    if not todo:
        return set(), {}
    part = {}
    for b, entry, fields in todo.values():
        shown = {k: v for k, v in entry.items() if k != "replan"}
        part[b.id] = (f"Task {b.id}: {c.fit(c.plain(c.redact(b.title)), 200)}\nBrief:\n"
                      f"{c.fit(c.redact(_brief_text(b)), PLAN_FILL_BRIEF)}\nSkeleton: {json.dumps(shown, ensure_ascii=False)}")
    entries = _fill_ask(p, ask, "\n\n".join(part.values()))
    if entries is None:  # a fill that can't run keeps every gap; the scope pass and the run go on
        return set(), {}
    written, refused = set(), {}
    for tid, (b, entry, fields) in todo.items():
        vals = _fill_values(entries.get(tid), fields)
        if vals is None and "dissent" in fields and entries.get(tid) is not None:
            # T-8616: a reply whose plan fields are usable but whose answer lines are not (none, or an echoed 'adopted: or
            # rejected:') leaves the lines to be weighed against the written plan (second.weigh_dissent), not a refusal
            vals = _fill_values(entries.get(tid), [k for k in fields if k != "dissent"])
        if vals is None:
            refused[tid] = ("the reply has no usable " + ", ".join(fields) if entries.get(tid) is not None
                            else "the reply has no entry for it")
            _log_refusal(p, tid, refused[tid])
            continue

        def write(x, entry=entry, vals=vals, ids=_dissent_ids(entries.get(tid))):
            got = _fill_entry(p, x, autonomy)
            if got is None or got[0] != entry:
                raise c.PolicyError(f"{x.id} changed since the planning pass read it: nothing written")
            opened = _open_rival(x)
            # T-8108: each open rival line takes the answer that names its '#n' (a positional answer when none names one)
            weigh = "dissent" in fields and "dissent" not in vals  # T-8616: no usable answer line: each is weighed
            answers = _dissent_match(opened, vals.get("dissent") or [], ids) if not weigh else []
            if answers is None:
                raise c.PolicyError(f"{x.id}: no answer for {len(opened)} open rival line(s): nothing written")
            crit = vals.get("criteria")
            cli._plan_into(x, {"interpretation": vals.get("interpretation"), "approach": vals.get("approach"),
                               "risks": vals.get("risks"), "replan": bool(crit)}, crit, vals.get("steps"))
            if weigh:  # against the plan as just written
                answers = [second.weigh_dissent(x, text) for _n, text in opened]
            for (n, _text), how in zip(opened, answers):  # T-7608: the shared resolver answers each open rival line
                second.resolve_dissent(x, [n], c.fit(c.plain(how), 200))
            c.plan_autofill(p, x)
            # a cold rival read is no leftover: the lane start asks for it in the background (_start_cold_read)
            left = [g for g in _lane_gaps(p, x, autonomy) if c.gap_field(g) != "rival"]
            if left:
                raise c.PolicyError(f"{x.id}: the written plan still has a gap: {c.gap_line(left[0])}")
            x.meta["planned_by"] = "run-plan"
            x.append_log(f"planning pass: wrote {', '.join(fields)} from one model call")
        try:
            if vals.get("criteria"):
                cli._refuse_unrunnable(p, [c.split_verify(t)[1] for t in vals["criteria"]])
            cli.mutate(p, tid, write, "task_plan", {"by": "run-plan", "fields": list(fields)})
        except Exception as e:  # noqa: BLE001 - one entry the gate refuses costs only its own task, and says why
            refused[tid] = c.fit(c.plain(str(e) or type(e).__name__), 240)  # a model-written verify can carry escapes
            _log_refusal(p, tid, refused[tid])
            continue
        written.add(tid)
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
    written, refused = _fill_plans(p, heads, ask)
    heads = [(c.find_brief(p, b.id) or b) if b.id in written else b for b in heads]
    gaps, todo = {}, []  # T-8057's cold-read start for a head only the read holds is _fill_plans' (_cold_read_heads, T-9262)
    for b in heads:
        gap = _unplannable(b, p)
        if gap:
            gaps[b.id] = f"{gap}; fill refused: {refused[b.id]}" if b.id in refused else gap  # T-7372: the reason, once
        elif b.meta.get("scope"):
            gaps[b.id] = ""
        elif _plan_failed_recently(p, b.id):  # T-6880: its last call failed; not re-called for PLAN_RETRY seconds
            gaps[b.id] = f"{b.id}: no scope: the planning pass failed (not retried for {PLAN_RETRY} s)"
        else:
            todo.append(b)
    if not todo:
        return gaps
    tracked = _tracked(p)
    try:
        reply = (ask or (lambda prompt: _haiku_plan(prompt, PLAN_MANY_SYSTEM)))(_plan_prompt(todo, tracked,
                                                                                            _verify_line(p)))
    except Exception as e:  # noqa: BLE001 - a planner that can't run names the head's gap; the run goes on
        # only the head is named: the others were never tried, so the pool must not skip them
        now = time.time()
        for b in todo:  # T-6880: the call was made for these, so none is re-called for PLAN_RETRY seconds
            _PLAN_FAILS[(p.root, b.id)] = now
        gaps[heads[0].id] = f"{heads[0].id}: no scope: the planning pass failed ({type(e).__name__})"
        return gaps
    plans = _plan_doc(reply).get("plans")
    entries = {}
    for x in plans if isinstance(plans, list) else ():
        if isinstance(x, dict) and isinstance(x.get("id"), str):
            entries.setdefault(x["id"], x)  # the first entry for an id is its plan
    known = set(tracked)
    for b in todo:
        gaps[b.id] = _written_plan(p, b, entries.get(b.id), known)
    return gaps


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
    for b in c.order_queue(briefs)[0]:
        if len(group) >= cap:
            break
        if (b.id != hid and b.id not in skip and b.tier in LANE_TIERS and b.status == "planned"
                and (not b.meta.get("scope") or _lane_gap_admitted(p, b, autonomy))  # T-9691: a scoped one a fill holds
                and not c.waits_on_user(b, pending, autonomy, p.root)
                and not c.open_deps(b, by_id)):  # T-8848
            group.append(b)
    return group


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
    try:
        gaps = plan_heads(p, group, ask=ask)
    except Exception as e:  # noqa: BLE001 - a planner that fails names its gaps; the run goes on
        gaps = {b.id: f"{b.id}: no scope: the planning pass failed ({type(e).__name__})" for b in group}
    planned.update(b.id for b in group)  # planned once: a member the failed call never answered is not called for again this run
    for b in group:
        gap = gaps.get(b.id, "") if b.id in gaps else f"{b.id}: no scope: the planning pass failed (no answer for it)"
        if gap:
            skip.add(b.id)
            gapped[b.id] = time.monotonic()
            if scoped_at_gap is not None and b.meta.get("scope"):  # T-9691: scoped before the gap: PLAN_RETRY, no shortcut
                scoped_at_gap.add(b.id)
            print(f"{gap}; {note}", flush=True)
    scoped = [c.find_brief(p, b.id) or b for b in group if b.id in gaps and not gaps[b.id]]
    print(f"fm run: planning pass scoped {len(scoped)} of {len(group)} queued task(s)", flush=True)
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

    def write(self, s):
        if not isinstance(s, str) or not s:
            return self._raw.write(s)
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


def _metric_path(log):
    """T-10412: the per-minute row file beside a run log (run-<slug>.log -> run-<slug>.jsonl)."""
    return os.path.splitext(log)[0] + ".jsonl"


class _MetricLog:
    """T-10412: the request-to-start rows of one run: {t, runnable, free, live, held: {class: n}}, one per METRIC_EVERY_S
    at most (monotonic time, so a clock step never floods or silences it). runnable is None when the tick did not look at
    the queue (no free slot to fill); held is {} unless the tick's held-back pass ran. A write that fails is dropped: a
    metric never stops a run."""

    def __init__(self, path, clock=time.monotonic):
        self.path, self.clock, self.last = path, clock, None

    def row(self, runnable, free, live, held):
        now = self.clock()
        if self.last is not None and now - self.last < METRIC_EVERY_S:
            return False
        self.last = now
        try:
            if os.path.exists(self.path) and os.path.getsize(self.path) > METRIC_MAX:
                os.replace(self.path, self.path + ".1")
            c.append_line(self.path, json.dumps({"t": c.now(), "runnable": runnable, "free": free, "live": live,
                                                  "held": held}, separators=(",", ":")))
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
        except ValueError:
            continue
        if not isinstance(row, dict) or not isinstance(row.get("t"), str):
            continue
        newest = newest or row
        held = row.get("held")
        if isinstance(held, dict) and any(num(v) for v in held.values()):
            tally = row
            break
    if newest is None:
        return None
    top, n = None, 0
    if tally:
        top, n = max(((str(k), num(v)) for k, v in tally["held"].items() if num(v)), key=lambda kv: (kv[1], kv[0]))
        top = re.sub(r"[^\x20-\x7e]", "?", top)[:80]
    return {"t": re.sub(r"[^\x20-\x7e]", "?", newest["t"])[:30], "runnable": num(newest.get("runnable")),
            "free": num(newest.get("free")), "live": num(newest.get("live")),
            "class": top, "n": n, "class_t": re.sub(r"[^\x20-\x7e]", "?", tally["t"])[:30] if tally else None}


def _held_back(p, skip, running, head=None, unlanded=(), out=None):
    """T-6487: why the queue fills no free slot, as one tally line ("" for an empty queue): each queued task counted
    once, under the first reason _batch would refuse it, so an idle pool says what to fix (plan, scope, land, wait).
    T-7702: `head` is the pool's head (None: none): a task on the files it keeps behind a running lane waits behind it.
    T-8029: `unlanded` is the pool's kept lanes (ids): a task that depends on one waits for its land, not for its deps.
    T-8108: the fill's own pass (_batch, past=True) gives the reason for the checks after the plan gap, so the tally never
    counts a slot _batch would fill as held.
    T-10412: `out` (a dict) takes the tally itself, {"tally": {class: n}, "runnable": n}: runnable counts the tasks no gate
    holds (they wait on files or a lane, not on a plan, a scope, a dependency or you), for the per-minute row."""
    briefs = c.load_briefs(p)
    by_id, meta = {b.id: b for b in briefs}, c.read_meta(p)
    pending, autonomy = c.pending_tasks(meta), c.effective_autonomy(p, meta)
    run_ids, kept = {b.id for b in running}, set(unlanded)
    trace = {}
    _batch(p, head, skip, len(briefs) + 1, running, past=True, trace=trace)
    tally, named, runnable = {}, {}, 0
    queue = c.order_queue(c.lane_view(briefs, p.lane))[0]
    on_trunk, trunk_ok = _merged_read(p, queue)  # T-9304: counted ahead of the deps: its only wait is the hand close
    for b in queue:
        if b.id in run_ids:
            continue
        mark = trace.get(b.id, ("free", None))
        why = ("held this run" if b.id in skip else "big tier" if b.tier not in LANE_TIERS
               else ("merged on trunk: hand close" if trunk_ok else "trunk unreadable: retry") if b.id in on_trunk
               # T-9304: before 'unplanned', which it also is
               else "unplanned" if b.status != "planned" else "no scope" if not b.meta.get("scope")
               else "waits on you" if c.waits_on_user(b, pending, autonomy, p.root)
               else "waits on a kept lane" if kept & set(c._deps(b))  # T-8029: kept, not landed, is not done
               else "deps open" if c.open_deps(b, by_id)  # T-8848: the rule _batch's free() reads
               else "plan gap" if _lane_gaps(p, b, autonomy)  # T-7053: the lane start would refuse the plan
               else mark[0])
        tally[why] = tally.get(why, 0) + 1
        runnable += why == mark[0]  # T-10412: no gate above held it: the pick's own reason (files, a lane, a group) did
        if mark[1]:  # T-9252: count the passed names each reason gives, to show the most common one
            named.setdefault(why, {})[mark[1]] = named.get(why, {}).get(mark[1], 0) + 1

    def label(why, n):
        if why not in named:
            return f"{n} {why}"
        top = max(named[why].items(), key=lambda kv: kv[1])[0]
        return f"{n} {why} (most on {top})"
    if out is not None:
        out["tally"], out["runnable"] = dict(tally), runnable
    return ", ".join(label(why, n) for why, n in sorted(tally.items(), key=lambda kv: -kv[1]))


def _session_cmd(p, b, args, models, sid=None):
    """T-1773: what works one task: a claude -p session, or fm code --task on the runner fm run --runner names. sid: the
    session id the run recorded its window under (T-8319), claude's --session-id. The runner's worker takes no sid (T-8319
    residual: a claude worker under --runner outside a lane loses the drive skips its name no longer earns; captured)."""
    if getattr(args, "runner", None):
        return [sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "code", "--task", b.id, "--worker", args.runner]
    return _claude_cmd(p, b, args, models, sid)


def _routed(p, b, models, args):
    """T-2353: the models for this one session. --models (or a kept choice) and --runner win untouched (the same dict
    back); else an S or M task goes to the per-tier route's model (fmlanes.route, a probe one down on its hash lanes),
    stamped on the brief so the session's outcome feeds the route, and printed. T-7190: an L task runs on the M route's
    pick (the M/L route); its outcome is counted under L, not in M's history."""
    from sampo import cli
    if getattr(args, "runner", None) or models or b.tier not in LANE_TIERS:
        if b.meta.get("resume_model"):  # T-7797: an explicit model or runner takes this resume: the escalation is spent
            cli.mutate(p, b.id, lambda x: x.meta.pop("resume_model", None), "resume_escalated", {})
        return models
    from sampo import lanes as slanes
    if b.meta.get("resume_model"):  # T-7797: the escalated resume (_resume_model) runs on its model, once, not the route's pick
        model = b.meta["resume_model"]

        def escalate(x):
            x.meta.pop("resume_model", None)
            x.meta["builder_model"] = model
            x.meta.pop("route_probe", None)
        cli.mutate(p, b.id, escalate, "resume_escalated", {"model": model})
        print(f"{b.id}: model {model}: the last resume under the cap (T-7797)", flush=True)
        return {b.tier: model}
    purpose = slanes.art_purpose(b)  # T-3899: an art or UI brief takes opus here too, as the lane path does
    model, line, probe = slanes.route(p, "M" if b.tier == "L" else b.tier, tid=b.id,
                                      racing=bool(b.meta.get("race") or b.meta.get("race_of")), art=bool(purpose))

    def mark(x):
        x.meta["builder_model"] = model
        if probe:
            x.meta["route_probe"] = 1
        else:
            x.meta.pop("route_probe", None)
    cli.mutate(p, b.id, mark, "run_route", {"model": model})
    print(f"{b.id}: model {model}: {c.fit(line, 200)}", flush=True)
    return {b.tier: model}


def _spawn_model(model):
    """T-5838 (part 3 of T-5768): the model a headless builder runs on. The tier's route stands; with none, the spawn
    table's builder model (sampo.spawn), unless SAMPO_SPAWN_TABLE is off. Each spawn writes one `spawn:fm-builder` spend row
    (detail `model=M filled=0|1`) that `sampo usage --agents` counts, as the Agent hook's `spawn` event does for a
    Claude Code launch. Fails open: the table is a saving, so an error here leaves the argv as the route gave it."""
    try:
        from sampo import spawn
        if not spawn.enabled():
            return model
        table = spawn.model_for("fm-builder")
        filled = not model and bool(table)
        model = model or table
        if model:
            from sampo import budget as sbudget
            sbudget.record("spawn:fm-builder", detail=f"model={model} filled={int(filled)}")
    except Exception as e:  # bookkeeping and a default: never the reason a task does not start, but not silent either
        try:
            from sampo import hooks
            hooks.log_error("spawn_model", repr(e))
        except Exception:
            pass
    return model


def _claude_cmd(p, b, args, models, sid=None):
    model = _spawn_model(models.get(b.tier))
    from sampo import contract
    # T-5706 round 6: not routed through ideas.fresh_cwd / child_env: `fm run` builds in the owner's own project (the
    # cwd), with its CLAUDE.md, hooks and guard, as the owner would by hand; it is not a read-only child of a lane
    return ["claude", "-p", _prompt(p, b)] + (["--output-format", "json"] if getattr(args, "max_usd", None) is not None
                                              or getattr(args, "stall_usd", None) is not None
                                              or contract.tracks_usd(p)
                                              else []) + (["--permission-mode", args.permission_mode] if args.permission_mode
                                              else []) + (["--model", model] if model else []) + (
        ["--settings", json.dumps({"sandbox": _sandbox(p)})] if _sandbox_wanted(p, args) and _sandbox_available()
        else []) + (["--session-id", sid] if sid else [])  # T-8319: the run's window is recorded under this id


def _sandbox_wanted(p, args):
    """T-1086: the sandbox is opt-in: fm run --sandbox, or fm sandbox on (a project setting, so fm night keeps it);
    --no-sandbox turns the setting off for one run."""
    return not getattr(args, "no_sandbox", False) and bool(
        getattr(args, "sandbox", False) or (c.read_meta(p).get("sandbox") or {}).get("on"))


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
    """The domains a sandboxed session may reach: the project's list (fm sandbox allow), else the git remote's host and
    the package registries for the languages the project holds."""
    meta = c.read_meta(p).get("sandbox") or {}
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


def _sandbox(p):
    """T-0975: Claude Code's own sandbox for a headless session: Bash writes only the checkout, the cache dirs, fm's
    state and the git dir (where a lane's commits land), and reaches only the allowed domains. No unsandboxed
    fallback (fm run refuses first when the host has no working sandbox)."""
    git_dir = c._git(p.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    home = os.path.expanduser("~")
    return {"enabled": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False,
            "network": {"allowedDomains": _sandbox_domains(p)},
            "filesystem": {"allowWrite": [p.root, c.state_dir(), os.path.join(home, ".cache"), os.path.join(home, ".npm")]
                           + ([git_dir] if git_dir else [])}}


def cmd_sandbox(args):
    """fm sandbox [on|off|allow DOMAIN…|show]: fm run's sandbox as a project setting (T-1086)."""
    from sampo import cli
    p = cli.resolve(args)
    s = dict(c.read_meta(p).get("sandbox") or {})
    if args.action in ("on", "off"):
        s["on"] = args.action == "on"
    elif args.action == "allow":
        if not args.domains:
            raise cli.UsageError("fm sandbox allow needs a domain")
        s["allow"] = sorted(set(s.get("allow") or _sandbox_domains(p)) | set(args.domains))
    if args.action != "show":
        c.update_meta(p, sandbox=s)
    on = s.get("on", False)
    cli.out(args, {"on": on, "domains": _sandbox_domains(p), "available": _sandbox_available()},
              f"fm run sandbox: {'on' if on else 'off'} ({', '.join(_sandbox_domains(p)) or 'no network'}); this host "
              f"{'can' if _sandbox_available() else 'cannot'} run it")


def _new_lane(p, tid):
    """fm lane new TID --json, retried while the state lock is busy (a hundred lanes and their builders share it)."""
    for i in range(4):
        made = _fm(p.root, "lane", "new", tid, "--json")
        if not made.returncode or "lock busy" not in made.stderr or i == 3:
            return made
        time.sleep(1 + i)


LANE_START_RUN_S = 120.0  # T-7244: the runner's own lane start, before the session: minutes under load, not the hook's 10 s
BUSY_STARTS_MAX = 3  # T-7244: lane starts of one task that time out or meet a busy lock in a run before it waits out the run


def _start_in_lane(p, tid, path):
    """T-7244: `sampo lane start TID` run by the runner in the task's lane before its session, as the lane's own
    pre-claim (session lane-TID), so the session's first call finds the start recorded and never runs its own (the
    hook's child is capped at 10 s and timed out under load, wasting the session). Returns (kind, why): ("", "") when
    started (its words kept for the session's first call, as SubagentStart keeps them); ("refused", why) when a gate
    refused it (lanes.start recorded start_refused); ("busy", why) when it timed out, met a busy lock or could not run:
    the host's state, not the task's."""
    from sampo import hooks
    try:
        proc = subprocess.Popen([sys.executable, FM_BIN, "lane", "start", tid], cwd=path, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace",
                                start_new_session=True,
                                env=dict(os.environ, FOREMAN_SESSION_ID=f"lane-{tid}", SAMPO_LANE_CHILD="1"))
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
            proc.communicate()
            hooks._locks_left_by_kill(path)
        return "busy", f"did not finish in {LANE_START_RUN_S:g} s"
    b = c.find_brief(p, tid)
    if proc.returncode == 0 or (b is not None and b.meta.get("lane_started")):
        words = c.plain_lines((out or "").strip())
        if words:
            hooks._start_words(p, c.git_root(path) or path,
                               f"Sampo started your lane for {tid} (you run no start call):\n{words}")
        return "", ""
    refused = c.plain(str((b.meta.get("start_refused") if b is not None else "") or ""))  # review: gate text is data
    if refused:
        return "refused", refused
    last = (c.plain((err or out or "").strip()).splitlines() or [""])[-1] if (err or out or "").strip() else ""
    return "busy", c.fit(last, 300) if last else f"exit {proc.returncode}"


def _held_paths(p, live_paths):
    """T-9797: the lane paths a worker or a pilot round holds: the live workers' own paths, and the lane (or run_kept) of
    each brief whose pilot round is held (pilotsig.held). One worker per path: a second one there would share the index,
    the commits and the pilot's fix rounds with the first (T-5379, T-7852 and T-7914 were resumed in one lane at once)."""
    from sampo import pilotsig
    held = set(live_paths)
    for b in c.load_briefs(p):
        if pilotsig.held(b):
            held.update(b.meta[k] for k in ("lane", "run_kept") if b.meta.get(k))
    return held


def _kept_lanes(p, skip):
    """T-6442: (brief, lane path) for each open task an earlier fm run left in its lane with work (run_kept on the brief),
    still under the recovery cap: the pool resumes these in the same worktree before it starts new tasks. T-6444: a lane
    kept before run_kept existed is found by the run's own session log header (`== time TID (lane PATH) exit None`)."""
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
    for b in c.load_briefs(p):
        if b.id in skip:
            continue
        path = b.meta.get("run_kept") or (logged.get(b.id) if logged.get(b.id) == b.meta.get("lane") else None)
        if (path and b.status in ("active", "planned") and os.path.isdir(path)
                and len(slanes._recoveries(b)) < slanes.RESUME_CAP and _lane_has_work(p, path)):
            fresh = _resume_model(p, b)  # T-7797: the resume at the cap runs on RESUME_MODEL
            if fresh is not None:  # T-9311: None when the brief vanished at the escalation
                got.append((fresh, path))
            continue
        if b.status == "blocked" and b.meta.get("lane") and os.path.isdir(b.meta["lane"]):
            _ladder(p, b, "")  # T-7420: a blocked lane is never resumed, but its work gets one task, parked on its tip
            continue
        if (busy is False and b.status not in ("blocked", "dropped") and b.meta.get("lane")
                and os.path.isdir(b.meta["lane"])):
            busy = slanes._cwds()  # T-7153/T-7386: every cwd once per pass, once any lane resume_cause judges is on disk
        hollow = []
        why = slanes.resume_cause(p, b, slanes.UNREAD if busy is False else busy, hollow)  # T-7110: a park or dead end; T-7153: an orphan
        if not why:
            continue
        if len(slanes._recoveries(b)) >= slanes.RESUME_CAP:
            _block_capped(p, b.id, why)  # the diagnosis is the task's block; the pool never starts it again
            capped = c.find_brief(p, b.id)
            if capped is not None:  # T-7420: and its work gets its one task
                _ladder(p, capped, why)
            continue
        if hollow:  # T-7797: a dead end that names nothing open: its head is read again once, then resumed with an audit
            from sampo import lanepilot
            head = slanes._git_quick(b.meta["lane"], "rev-parse", "HEAD").stdout.strip()
            if not head:  # the head is not known: nothing is resumed on it (fails closed)
                continue
            if b.meta.get("hollow_head") != head:
                lanepilot.rereview(p, b, head, why)
                continue
            why += ("; the lane pilot has read this head again and named no open finding: audit the work at this head "
                    "against the brief before going on")
        taken = _set_resume(p, b.id, why)  # the run's _mark_resume counts the take-back, once
        if taken is None:  # the brief vanished between the take-back and this read: nothing to start on it
            continue
        fresh = _resume_model(p, taken)
        if fresh is None:  # T-9311: the brief vanished at the escalation: nothing to start on it
            continue
        got.append((fresh, fresh.meta["lane"]))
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


def _set_resume(p, tid, why):
    """T-7110: a done task whose lane the queue runner takes back is active again, its lane kept (run_kept) and the park
    reason with its findings on the brief for the resumed session's prompt (_prompt). The run's _mark_resume counts the
    take-back toward lanes.RESUME_CAP (T-7153: an orphan's too), so a lane whose builders keep stopping is blocked."""
    from sampo import cli

    def put(x):
        if x.status in c.CLOSED:
            x.meta["status"] = "active"
        x.meta["run_kept"] = x.meta.get("lane")
        x.meta["resume_why"] = why[:600]
    cli.mutate(p, tid, put, "resume_park", {"why": why[:200]})
    return c.find_brief(p, tid)


def _resume_model(p, b):
    """T-7797: the resume at lanes.RECOVERIES_MAX recoveries is the last one under the cap (RESUME_CAP): it runs once on
    lanes.RESUME_MODEL. The brief names it (resume_model) until _routed takes it for that session. Any other brief is
    returned as it is."""
    from sampo import cli
    from sampo import lanes as slanes
    if len(slanes._recoveries(b)) != slanes.RECOVERIES_MAX or b.meta.get("resume_model"):
        return b

    def put(x):
        x.meta["resume_model"] = slanes.RESUME_MODEL
    try:
        cli.mutate(p, b.id, put, "resume_escalate", {"model": slanes.RESUME_MODEL})
    except cli.UsageError:  # T-9311: the brief vanished since the read: need_brief raises; callers take None as "nothing to start"
        return None
    return c.find_brief(p, b.id)


def _block_capped(p, tid, why):
    """T-7110: a lane the queue runner resumed RESUME_CAP times with the same park or dead end is blocked, its last
    reason and findings as the diagnosis (a person or fm task unblock takes it from there)."""
    from sampo import cli
    from sampo import lanes as slanes

    def put(x):
        x.meta["status"] = "blocked"
        x.meta["resume_why"] = why[:600]
        x.append_log(f"blocked: {why[:400]} (resumed {slanes.RESUME_CAP} times by the queue runner, the last on "
                     f"{slanes.RESUME_MODEL}: no more resumes)")
    cli.mutate(p, tid, put, "resume_capped", {"why": why[:200]})


def _mark_resume(p, tid, path):
    """Count a run resume as a lane recovery (capped at lanes.RESUME_CAP) and keep the lane's path on the brief."""
    from sampo import cli
    def mark(x):
        x.meta["recoveries"] = (x.meta.get("recoveries") or []) + [f"run_unfinished@{c.now()}"]
        x.meta["run_kept"] = path
    cli.mutate(p, tid, mark, "run_resume", {"lane": path})
    return c.find_brief(p, tid)


RETURN_STAMPS = ("start_refused", "builder_returned", "returned_tip", "verify_gaps")  # T-7377: what a run's start and return leave on a brief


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
    (pilotsig.held) is the pilot's, so it is not resumed: PILOT_HELD (falsy), with nothing cleared."""
    from sampo import cli, pilotsig
    stale = [k for k in RETURN_STAMPS if b.meta.get(k)]
    if not stale and not resume:
        return True
    held = []

    def clear(x):
        if resume and pilotsig.held(x):
            held.append(True)
            return False  # changed nothing
        for k in stale:
            x.meta.pop(k, None)
    try:  # cleared before any lane is made: a busy lock then leaves no lane behind for the retry to duplicate (T-7053)
        cli.mutate(p, b.id, clear, None, wait=0 if resume else None)  # T-9685: a resume is in the pool loop, never waits
    except c.LockTimeout:
        return False
    return PILOT_HELD if held else True


def _clear_resume_why(p, tid):
    """T-7137: the resumed builder's prompt carries its park reason, so the brief drops it before the session starts:
    a later pass or prompt must not carry a stale reason. False when the project lock is busy: the task keeps its
    place and the pool asks again, with its reason still on the brief (as _clear_return does)."""
    from sampo import cli
    try:
        cli.mutate(p, tid, lambda x: x.meta.pop("resume_why", None), None)
    except c.LockTimeout:
        return False
    return True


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


def _handoff_take(p):
    """T-7360: the handoff a re-exec'd image of this run was given, or None. Taken once: the file is removed either way,
    but only when this process wrote it. Another run's handoff is left alone: its writer may still be on its way to exec
    (it holds the lock until then), and a second `sampo run` must not delete the sessions' only record."""
    path = _handoff_path(p)
    state = _read_handoff(path)
    if state is None and _handoff_owner(path) != os.getpid():
        return None
    try:
        os.unlink(path)
    except OSError:
        pass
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


def _exec_self():
    """T-7360: replace this process with a fresh image of the same argv. The pid stays, so the sessions it started stay its
    children, and the new image's `fm run` takes the handoff. Returns False when the exec is refused: this run goes on."""
    sys.stdout.flush()
    sys.stderr.flush()
    try:
        os.execv(sys.executable, list(getattr(sys, "orig_argv", None) or [sys.executable] + sys.argv))
    except OSError as e:
        print(f"fm run: the re-exec was refused ({e}); this run goes on", file=sys.stderr, flush=True)
        return False
    return True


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
            entries.append({"tid": b.id, "pid": proc.pid, "path": path, "t0": t0, "out": fd})
        if lock is not None:
            os.set_inheritable(lock, True)
        # T-9285: the line is said by the new image, as it takes the handoff: an exec that succeeds never returns here
        carried_ids = [m["tid"] for m in (extra or {}).get("to_merge") or []]
        announce = (f"fm run: re-exec onto new code: live {', '.join(e['tid'] for e in entries) or 'none'}; "
                    f"carried merges {', '.join(carried_ids) or 'none'}")
        _handoff_write(p, {"live": entries, "skip": sorted(skip), "told": sorted(told), "fails": fails,
                           "finished": done, "lock": lock, "announce": announce, **(extra or {})})
        if _exec_self():
            return True  # not reached: the exec replaced this image
    except OSError as e:
        print(f"fm run: couldn't hand over ({e}); this run goes on", file=sys.stderr, flush=True)
    _handoff_take(p)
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
    import signal
    import tempfile
    from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
    from sampo import cli
    live, merging, lanes, done_ids = {}, {}, {}, set()  # live: watcher future -> (brief, path, proc, out, t0)
    pending_returns = {}  # T-9685: tid -> lane path, a return the project lock kept from being stamped: asked again
    finished, limited = 0, False
    stall_s = getattr(args, "stall", 20) * 60
    serving = bool(c.read_meta(p).get("serve"))

    def watch(proc, path, deadline, tid):
        code, why = _watch(proc, path, deadline, stall_s, landed=lambda: _task_done_idle(p, tid, path))
        if code is None:
            _stop(proc, signal)  # the whole process group: tools the session started go too
        return code, why

    def busy_paths():
        """T-9797: the lanes a live worker or a queued merge works in, and those a pilot round holds (_held_paths)."""
        return _held_paths(p, {x[1] for x in live.values()} | {lanes[b.id] for b in merging.values() if b.id in lanes})

    def start(b, kept=None):
        """True when b was dealt with (started, or skipped for good); False when the host is too loaded for a lane now.
        kept: the lane b already has with work (T-6442), resumed in place instead of a new one."""
        cleared = _clear_return(p, b, resume=bool(kept))
        if not cleared:  # the project lock is busy (False: it keeps its place, the pool asks again), or a pilot holds the
            return cleared  # kept lane (PILOT_HELD: never resumed here, the resume loop drops it)
        if kept:
            path = lanes[b.id] = kept
        else:
            made = _new_lane(p, b.id)
            if made.returncode and "no new lane until it eases" in made.stderr:
                return False  # load is not the task's fault: it keeps its place and the pool asks again later
            if made.returncode:
                skip.add(b.id)  # never retry a lane that can't be made, or the run loops forever
                print(f"{b.id}: no lane ({made.stderr.strip()[:200]}); skipped this run", flush=True)
                return True
            path = lanes[b.id] = json.loads(made.stdout)["path"]
        if path in busy_paths():  # T-9797: a worker, a queued merge or a pilot round is in this lane now
            if not kept and not _lane_has_work(p, path):  # T-10254: the lane this start made goes; a lane the brief names
                _fm(p.root, "lane", "rm", b.id)  # T-9797: it hides the task from every pick (core.held_elsewhere), so it never retried the start
                lanes.pop(b.id, None)  # with work the lane stays: its entry stays with it
            return False  # the task keeps its place and starts when the path frees, never a second worker in one lane
        if not (kept and b.meta.get("lane_started")):  # T-7244: the runner starts the lane, not the session's 10 s hook
            kind, why = _start_in_lane(p, b.id, path)
            if kind:
                if not kept and not _lane_has_work(p, path):
                    _fm(p.root, "lane", "rm", b.id)  # a retry or a later run makes it again
                    lanes.pop(b.id, None)
                if kind == "busy":
                    busy_starts[b.id] = busy_starts.get(b.id, 0) + 1
                    if busy_starts[b.id] < BUSY_STARTS_MAX:
                        print(f"{b.id}: its lane start is busy ({why}); asked again shortly", flush=True)
                        return False  # the host's state, not the task's: it keeps its place, as for load
                    skip.add(b.id)
                    print(f"{b.id}: its lane start was busy {BUSY_STARTS_MAX} times ({why}); held this run", flush=True)
                    return True
                skip.add(b.id)  # refused: the gate's own reason blocks it, and no session is spent on it
                print(f"{b.id}: lane start refused: blocked ({why})", flush=True)
                try:
                    r = _fm(p.root, "task", "block", b.id, f"fm run: its lane start was refused: {why}", timeout=120)
                    if r.returncode:
                        print(f"fm run: couldn't block {b.id}: {(r.stderr or r.stdout).strip()[-200:]}", file=sys.stderr)
                except (OSError, subprocess.SubprocessError) as e:
                    print(f"fm run: couldn't block {b.id}: {e}", file=sys.stderr)
                return True
        if b.meta.get("resume_why") and not _clear_resume_why(p, b.id):  # T-7137: cleared before the launch (its prompt
            return False  # is built from b in memory), so a busy lock never leaves a stale reason for the next prompt
        # T-8319: the worker's own session id, with a window on its task (pilotsig.fix_window, as the lane pilot's fix
        # session): the worker's hooks trust the task's drive skips only for that id, never for a shell that sets the name
        from sampo import pilotsig
        sid = str(uuid.uuid4())
        if not pilotsig.fix_window(p, b.id, sid, args.timeout * 60 + pilotsig.FIX_WINDOW_SLACK):
            return False  # no window, no worker: the pool asks again, as for a busy host
        out = tempfile.TemporaryFile("w+", errors="replace")
        try:
            proc = subprocess.Popen(_session_cmd(p, b, args, _routed(p, b, models, args), sid), cwd=path, stdout=out,
                                    stderr=subprocess.STDOUT, env=dict(os.environ, FOREMAN_DRIVE_TASK=b.id), text=True,
                                    start_new_session=True)
        except BaseException:  # claude missing, or the route failed: the lane just made frees its task
            out.close()
            pilotsig.fix_window(p, b.id, only=sid)  # T-8319: no worker, no window
            if not kept and not _lane_has_work(p, path):
                _fm(p.root, "lane", "rm", b.id)
            raise
        _stamp_worker(p, b.id, proc)  # T-9685: the worker is the lane's builder from its start
        t0 = time.monotonic()
        ph(b.id)["wait"] = t0 - first_seen.get(b.id, t0)  # T-6434: from its first turn as the head to its session

        def watched(proc=proc, path=path, deadline=t0 + args.timeout * 60, tid=b.id):
            try:
                return watch(proc, path, deadline, tid)
            finally:  # T-8319: the window closes with its worker, not at its expiry
                pilotsig.fix_window(p, b.id, only=sid)
        live[watch_pool.submit(watched)] = (b, path, proc, out, t0)
        c.log_event(p, "run_lane", task=b.id, data={"live": len(live)})  # T-3116: `sampo lane max` reports the peak of these
        return True

    def ended(b, path, proc, out, t0, code, why):
        nonlocal fails, limited
        tid = b.id
        if why == "paused":  # the handler below stops the other lanes and keeps any with work
            out.close()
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
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"== {c.now()} {tid} (lane {path}) exit {code}\n{c.redact(text)}\n")
        c.log_event(p, "run_session", task=tid, data={"lane": path, "minutes": round((time.monotonic() - t0) / 60, 1),
                                                       "parallel": len(live)})
        done_ids.add(tid)
        ph(tid)["build"] += time.monotonic() - t0  # T-6434: the session's own time
        last = text.strip().splitlines()[-1:]
        hit = bool(code and last and USAGE_LIMIT.search(last[0]))
        limited = limited or hit
        after = c.find_brief(p, tid)
        refused = "" if hit else str(after.meta.get("start_refused") or "")  # T-7053: a gate refused the lane's start
        if after.status == "done":
            fails = 0  # (finished is counted when its lane lands)
            if after.meta.get("run_kept"):
                _mutate_waiting(p, tid, lambda x: x.meta.pop("run_kept", None))
            if draining:  # T-9285: a due re-exec submits no merge: the lane is carried, and the new image merges it first
                to_merge.append((after, path))
                unlanded.add(tid)  # what waits on it still waits, as for a lane that is not landed
                return
            land_later(after, path)
            return
        skip.add(tid)  # not this run again; an empty lane frees the task for the next
        worked = False
        try:  # T-3294 review: a timeout or OSError here must not end every live pool session (trunk's block() guards too)
            worked = _lane_has_work(p, path)
            freed = not worked and _fm(p.root, "lane", "rm", tid).returncode == 0
        except (OSError, subprocess.SubprocessError) as e:
            print(f"fm run: couldn't remove {tid}'s lane: {e}", file=sys.stderr)
            freed = False
        stuck = freed and not hit and not refused and after.status not in ("blocked", "dropped", "deferred")
        # T-6442: a lane kept with work (a timeout, a stall, a session that stopped early) is resumed in place once per
        # run, and by later runs, until lanes.RESUME_CAP (T-7797: the last one on lanes.RESUME_MODEL): the work is not thrown
        # away nor left for a person
        resume = (not freed and not hit and not refused and tid not in resumed and after.status in ("active", "planned")
                  and len(slanes._recoveries(after)) < slanes.RESUME_CAP)
        # T-9685: any exit with work returns the lane, except one this run resumes in place (its start would clear the
        # stamps, and a pilot could take the lane between): that lane is stamped at its last exit, or at the next run's
        # start (_queue_kept: resumed again, or stamped past RESUME_CAP) when the run ends before the resume starts
        if worked and not resume:  # a worker that stopped with work has returned: the lane pilot may take it, unless
            if not _stamp_return(p, tid, path):  # this run resumes the lane (its start clears the stamps: the pilot never sees it)
                pending_returns[tid] = path  # the project lock was busy: asked again each pass, and at the pool's end
        if freed and after.meta.get("run_kept"):
            _mutate_waiting(p, tid, lambda x: x.meta.pop("run_kept", None))
        elif not freed and not resume:
            _mutate_waiting(p, tid, lambda x: x.meta.__setitem__("run_kept", path))  # a later run resumes it
        # a usage limit is waited out, a refused start is the plan's gap (blocked below): neither is a failure. Only a
        # session that left nothing is a miss: a lane kept with work (resumed now, by a later run, or landed by the
        # pilot) is progress and ends the row as a done task does, else 3 builders that stop before their close end
        # the run and every live lane drains (the runner exited 1 every 20 to 60 min, 70% of its slot time idle)
        if worked:  # T-7244: a lane kept with work is progress, resumed or not (blocked, recoveries spent): the pilot
            fails = 0  # or a person lands it; counting it ended the pool, and every live lane with it, twice an hour
        elif not hit and not refused:
            fails += 1
        if resume:
            resumes.append((_mark_resume(p, tid, path), path))
            resumed.add(tid)
        print(f"{tid} not finished in its lane ({after.status}, exit {code}); "
              + ("lane start refused: blocked" if refused and after.status not in ("blocked", "dropped", "deferred")
                 else "no progress: blocked" if stuck else "lane removed, back in the queue" if freed
                 else f"resumed in its lane {path}" if resume else f"lane kept with its work: {path}"), flush=True)
        if refused and after.status not in ("blocked", "dropped", "deferred"):  # T-7053: the gate's own reason, not a guess
            why = f"fm run: its lane start was refused: {refused}"
            try:
                r = _fm(p.root, "task", "block", tid, why, timeout=120)
                if r.returncode:
                    print(f"fm run: couldn't block {tid}: {(r.stderr or r.stdout).strip()[-200:]}", file=sys.stderr)
            except (OSError, subprocess.SubprocessError) as e:
                print(f"fm run: couldn't block {tid}: {e}", file=sys.stderr)
        elif stuck:  # T-0968: an empty lane is no progress, quarantined as a single session's is
            try:
                r = _fm(p.root, "task", "block", tid, f"fm run: no progress in its lane (exit {code})", timeout=120)
                if r.returncode:
                    print(f"fm run: couldn't block {tid}: {(r.stderr or r.stdout).strip()[-200:]}", file=sys.stderr)
            except (OSError, subprocess.SubprocessError) as e:
                print(f"fm run: couldn't block {tid}: {e}", file=sys.stderr)

    watch_pool, merge_pool = ThreadPoolExecutor(max_workers=max(1, n)), ThreadPoolExecutor(max_workers=1)
    from sampo import lanes as slanes
    last_held = ""  # T-6487: the last hold-back tally printed
    last_at_once = None  # T-10412: the running set last printed: 'running N at once' says it on a change only
    metric = _MetricLog(_metric_path(log))  # T-10412: the per-minute request-to-start row, beside the run log
    # unlanded: finished tasks whose lane was kept, not merged: what waits on them waits on (T-8029: cmd_run calls the pool
    # again after each pass, so the set is carried in args, and pruned each pass to the lanes that still wait to land)
    unlanded, idle = set(getattr(args, "_unlanded", None) or ()), 0
    resumes, resumed = [], set()  # T-6442: (brief, kept lane) to start again in place; tasks resumed this run
    busy_starts = {}  # T-7244: task -> its lane starts this run that timed out or met a busy lock
    phases, first_seen, planned = {}, {}, set()  # T-6434: each lane's phase seconds; T-6426: heads planned this run
    gapped = {}  # T-7148: {task id: when the planning pass left it unscoped}; _replan_due frees it again
    scoped_at_gap = set()  # T-9691: gapped heads that already had a scope when a lane gap held them (PLAN_RETRY, no shortcut)
    waited = set()  # T-9691: heads the pool waited PLAN_RETRY for with nothing live (_replan_wait): once each, this run
    retry_note = f"planned again in {_retry_span(PLAN_RETRY)}, or once it has a scope"
    slot_s = idle_s = 0.0  # T-6434: the pool's slot seconds, and those no lane held
    yielded = set()  # T-7190: heads this pick passed over (no lane takes them yet), so the next head gets the slot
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
    for cur, key in ((unlanded, "unlanded"), (resumed, "resumed"), (planned, "planned"), (yielded, "yielded")):
        cur.update(hand.get(key) or ())
    busy_starts.update(hand.get("busy_starts") or {})
    gapped.update(hand.get("gapped") or {})
    scoped_at_gap.update(hand.get("scoped_at_gap") or ())
    for h in hand.get("live") or []:
        try:  # the lane output the last image wrote to; the sessions this image starts must not inherit it
            os.set_inheritable(h["out"], False)
            out = os.fdopen(h["out"], "w+", errors="replace")
        except (OSError, TypeError, ValueError):  # a lost fd loses the output's head, never the session
            import tempfile
            out = tempfile.TemporaryFile("w+", errors="replace")
        proc = _Adopted(h["pid"])
        b = c.find_brief(p, h["tid"])
        if b is None:  # no brief to land: its session is stopped, as a run's own is
            _stop(proc, signal)
            out.close()
            continue
        live[watch_pool.submit(watch, proc, h["path"], h["t0"] + args.timeout * 60, b.id)] = (b, h["path"], proc, out, h["t0"])
    for m in hand.get("to_merge") or []:  # T-9285: the merges the old image carried are queued first, before any new work
        b = c.find_brief(p, m.get("tid", ""))
        if b is not None and b.status == "done" and m.get("path"):
            land_later(b, m["path"])
    pin0 = _pin_sha()  # T-7360: a control pin that moves while this run goes on is a reason to re-exec too
    retry_at = 0.0  # T-7360: a refused re-exec is asked again after CODE_CHECK_S, not every wake
    own = getattr(args, "max", left)
    base = own - left  # the tasks this run's earlier images finished: a handoff carries the total
    published = None  # T-9715: the run state last written for `fm run --max` (cap, finished, running)
    said = None  # T-9715: the capped-room line last printed: (cap, runnable waiting)
    # lanes earlier runs kept with work go first; after a re-exec, never one already live or resumed (T-7360)
    # T-9685: the lanes this run resumes are queued before any return is stamped (_queue_kept), so the pilot cannot take one
    resumes.extend(_queue_kept(p, skip, resumed, {lb.id for lb, *_ in live.values()}, pending_returns))
    try:
        while True:
            for ptid, ppath in list(pending_returns.items()):  # T-9685: a return the lock kept from stamping is asked again
                if _stamp_return(p, ptid, ppath):
                    pending_returns.pop(ptid, None)
            draining = _reexec_due(pin0) and time.monotonic() >= retry_at  # T-9285: changed code is taken on as soon as it is seen
            if draining:  # the queued merges are cancelled (one under way is not) and carried to the re-exec's image
                for fut in [f for f in list(merging) if f.cancel()]:
                    after = merging.pop(fut)
                    to_merge.append((after, lanes[after.id]))
                    unlanded.add(after.id)
            elif to_merge:  # T-9285: the drain is off (the control pin moved back, or a refused exec's wait): they land here
                for b, path in to_merge:
                    land_later(b, path)
                to_merge.clear()
            running = [b for b, *_ in live.values()] + list(merging.values())  # a lane waiting to merge still holds its files
            # the carried merges count toward --max: they land in this image or the next, so no new lane takes their place
            cap = _run_cap(p, own)  # T-9715: a raise of --max made since the last tick is read here, not at the pool's start
            cap_room = cap - base - finished - len(live) - len(merging) - len(to_merge)  # --max's room, all of it
            room = min(n - len(live), cap_room)
            # T-10412: this tick's request-to-start row: the free slots and live lanes as the tick found them (before it
            # starts any), the runnable count and the held-back pass's tally
            free_slots, live_now, tick = max(0, room), len(live), {}
            state = (cap, base + finished, len(live) + len(merging) + len(to_merge))
            if state != published:
                _publish_run(p, *state, roles=getattr(args, "role_caps", None))
                published = state
            if cap_room <= 0 and n > len(live) and not draining:  # T-9715: --max holds the free slots empty: say so, once
                waiting = _runnable_waiting(p, skip, running)
                if waiting and (cap, waiting) != said:
                    said = (cap, waiting)
                    print(f"fm run: --max {cap} reached, {waiting} runnable wait, {n - len(live)} slot(s) free: raise it "
                          f"with `fm run --max N` while this run is live", flush=True)
            deferred = False
            if (room > 0 and len(merging) < slanes.unmerged_max()  # T-10336: SAMPO_UNMERGED_MAX; back-pressure: the merges are the narrow part
                    and not limited and fails < FAILS_MAX and not c.panicked() and not draining):  # no new lane while draining
                while resumes and room > 0:  # T-6442: before any new task, in the lane that holds its work
                    # T-9797: one worker per lane path. A resume whose path a live worker, a queued merge or a pilot round
                    # holds waits in line while the next one goes on; a lane that is gone (its sibling landed it) starts
                    # its task in a new lane, as its work is landed
                    held = busy_paths()
                    nxt = next((i for i, (_, rp) in enumerate(resumes) if not rp or rp not in held), None)
                    if nxt is None:  # every queued resume waits on a held lane: deferred, so the pool waits instead of spinning
                        deferred = True
                        break
                    rb, rpath = resumes.pop(nxt)
                    if rpath and not os.path.isdir(rpath):
                        rpath = None
                        _mutate_waiting(p, rb.id, lambda x: x.meta.pop("run_kept", None))
                        print(f"{rb.id}: its lane landed with another task's; starting it in a new lane", flush=True)
                    res = start(rb, rpath)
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
                every = c.load_briefs(p)
                unlanded &= _still_unlanded(p, every, unlanded)  # T-8029: a lane the land took releases its dependents
                unmerged = {b.id for b in running} | unlanded  # "done" is not landed: its dependents start on a stale base
                for tid in _replan_due(gapped, every, time.monotonic(), scoped_at_gap):  # T-7148: a planning gap is not the whole run
                    gapped.pop(tid, None)
                    scoped_at_gap.discard(tid)
                    skip.discard(tid)
                    planned.discard(tid)
                waiting = {b.id for b in every if unmerged & set(c._deps(b))}  # kept, not merged: held while it waits
                avoid = skip | {b.id for b in running} | done_ids | waiting | resumed | yielded
                head = _next_runnable(p, avoid, told, fit) if room > 0 and not deferred else None
                if head:
                    first_seen.setdefault(head.id, time.monotonic())  # T-6434: its wait starts when it first heads the queue
                batch = _batch(p, head, avoid, room, running) if head else []
                gap, planned_now = "", False
                if head and not batch and head.id not in planned:  # T-6426: a free slot plans the head once before any skip
                    group = _plan_group(p, head, every, avoid | planned, room)  # T-7054: the free slots' heads, one call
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
                            skip.add(b.id)
                            gapped[b.id] = time.monotonic()
                            if b.meta.get("scope"):  # T-9691: scoped before the gap: PLAN_RETRY, no shortcut
                                scoped_at_gap.add(b.id)
                            print(f"{gaps[b.id]}; {retry_note}", flush=True)
                    if len(group) > 1:
                        scoped = sum(1 for b in group if not gaps.get(b.id))
                        print(f"fm run: planning pass scoped {scoped} of {len(group)} queued task(s)", flush=True)
                    head = c.find_brief(p, head.id)  # the pass wrote the scopes: pick from the briefs as they are now
                    batch = _batch(p, head, avoid, room, running)
                if head and not batch and planned_now and gap and not head.meta.get("scope"):
                    skip.add(head.id)  # T-7054: a head the pass could not scope waits PLAN_RETRY; the pool goes on
                    gapped[head.id] = time.monotonic()
                    print(f"{head.id}: no lane can take it ({gap}); {retry_note}", flush=True)
                    continue
                # T-7053: a plan gap is a head no lane takes here too, serve or not: skipped, or cmd_run calls the pool for it forever
                # its own name: `gapped` is the run's {task id: gap time} (T-7148); a bool there crashed the next pass
                lane_gap = bool(head and not batch and not serving and _lane_gaps(p, head, c.effective_autonomy(p)))
                if head and not batch and (serving or lane_gap) and not _batch(p, head, avoid, 1, [], landing=False):
                    # T-6409: a head no lane will ever take (no scope, L, held): beside serve there is no main-checkout
                    # session for it, so skip it and pick again, or the pool returns and is called for it forever
                    skip.add(head.id)
                    held = _lane_gaps(p, head, c.effective_autonomy(p))  # T-9691: the gap a lane start refuses, named
                    note = retry_note
                    if not head.meta.get("scope"):  # T-7148: one a scope would let in is tried again once it has one
                        gapped.setdefault(head.id, time.monotonic())
                    elif held:  # T-9691: a scoped head a lane gap holds is planned again after PLAN_RETRY, not skipped for the run
                        gapped.setdefault(head.id, time.monotonic())
                        scoped_at_gap.add(head.id)
                        note = f"planned again in {_retry_span(PLAN_RETRY)}"
                    print(f"{head.id}: no lane can take it ({_skip_reason(gap, held)}); "
                          + (note if head.id in gapped else "skipped this run"), flush=True)
                    continue
                if (room > 0 and head and not batch and len(yielded) < PICK_SCAN_MAX
                        and not _file_blocked(p, head, running, every)):
                    # T-7190: a head no lane takes yet (deps open, or now planned but not free) yields the slot to the
                    # next head, which the planning pass also reaches; before, the pool slept until a lane ended
                    yielded.add(head.id)
                    continue
                if room > 0 and head and not batch:
                    # T-7702: a head the yield can't move past (it shares a lane's files, or the yields ran out) left
                    # every free slot empty until a lane ended; the slots now go to queued tasks clear of its files
                    batch = _batch(p, head, avoid, room, running, past=True)
                    if batch:
                        print(f"fm run: {head.id} can't start yet; starting {len(batch)} free task(s) past it: "
                              f"{', '.join(b.id for b in batch)}", flush=True)
                if room > 0 and not batch and not deferred:  # T-7119: a free slot no head fills: the backlog is planned, then started; T-6442: never ahead of a busy resume
                    for b in _plan_backlog(p, every, avoid, planned, skip, gapped, retry_note, scoped_at_gap=scoped_at_gap):
                        batch = _batch(p, b, avoid, room, running)
                        if batch:
                            break
                if room > 0 and not batch:  # T-6487: a free slot nothing fills says why, once per change
                    try:
                        held = _held_back(p, avoid - yielded, running, head, unlanded, out=tick)
                    except Exception as e:  # noqa: BLE001 - a tally never stops the run
                        held = f"unreadable ({type(e).__name__})"
                    if held != last_held:
                        last_held = held
                        print(f"fm run: {room} slot(s) free, none filled; queue: {held or 'empty'}", flush=True)
                if len(batch) > 1 or live:  # T-10412: said on a change of the running set, not at every tick
                    line, last_at_once = _at_once_line([x.id for x in [b for b, *_ in live.values()] + batch], last_at_once)
                    if line:
                        print(line, flush=True)
                if batch:
                    tick["runnable"] = len(batch)
                for b in batch:
                    if not start(b):
                        deferred = True  # the host is loaded: leave the slot empty, ask again after the next wakeup
                        break
                if batch:
                    beat(p, "run", args.timeout * 60, " ".join(b.id for b, *_ in live.values()))
            metric.row(tick.get("runnable"), free_slots, live_now, tick.get("tally") or {})  # T-10412: once a minute at most
            # T-7360, T-9285: changed code (or a moved pin) is taken on at a round boundary: no merge under way and no finished
            # watcher waiting to be processed (exec ends the watcher threads), so nothing is lost by the new image. The queued
            # merges were cancelled above and go in the handoff: the new image merges them first. Idle runs take it too.
            if draining and not merging and not any(f.done() for f in live):
                carried = {"limited": limited, "unlanded": sorted(unlanded), "resumed": sorted(resumed),
                           "planned": sorted(planned), "yielded": sorted(yielded), "busy_starts": busy_starts,
                           "gapped": gapped, "scoped_at_gap": sorted(scoped_at_gap),
                           "to_merge": [{"tid": b.id, "path": path} for b, path in to_merge]}
                if not _hand_over(p, args, live, skip, told, fails, base + finished, extra=carried):
                    retry_at, draining = time.monotonic() + CODE_CHECK_S, False  # refused: the next pass lands the carried merges here
                    continue  # the next round starts the work this one held back (draining is off for CODE_CHECK_S)
            if not live and not merging:
                for ptid, ppath in list(pending_returns.items()):  # T-9685: the pool's last try waits the lock as a run's write does
                    if not _stamp_return(p, ptid, ppath, wait=None):
                        break  # one lock, so one busy answer means every pending tid waits (not one LOCK_WAIT each)
                    pending_returns.pop(ptid, None)
                if not deferred:
                    wait = _replan_wait(gapped, scoped_at_gap, waited, time.monotonic())  # T-9691: the held heads' retry
                    if wait is None:
                        for ptid in pending_returns:
                            print(f"fm run: {ptid}: its return is not stamped (the project lock stayed busy); its lane stays "
                                  f"run_kept, so the next run's start stamps it", file=sys.stderr)
                        break
                    seconds, held = wait
                    waited |= held  # once per head per run: a gap that holds them again ends the run
                    print(f"fm run: {', '.join(sorted(held))} planned again in {int(seconds)} s (a lane gap holds them)",
                          flush=True)
                    time.sleep(seconds)  # nothing is live, so nothing is held back by the sleep; a pause kills the group
                    continue
                idle += 1
                if idle >= LOAD_TRIES:  # bounded: cmd_run loops after a pool returns, so this must end the run
                    sys.exit(f"fm run: the host stayed loaded for {LOAD_TRIES * LOAD_RETRY_S // 60} min with nothing "
                             f"running; stopping (queued tasks keep their place)")
                yielded.clear()  # T-7190: no wait ran, so the heads passed over get their next look here
                time.sleep(LOAD_RETRY_S)
                continue
            idle = 0
            t_w, live_n = time.monotonic(), len(live)
            # T-7190: with a slot free, pick again every REPICK_S: a land, a closed dependency or an expired planning
            # gap frees work that no lane exit announces (before, a free slot slept until a lane ended)
            free_now = not draining and min(n - len(live), cap_room) > 0
            wait_s = _wait_timeout(deferred, free_now)
            if live or merging:  # T-7360, T-9285: with sessions or a merge live the wait ends at least every CODE_CHECK_S
                wait_s = CODE_CHECK_S if wait_s is None else min(wait_s, CODE_CHECK_S)
            done, _ = wait(list(live) + list(merging), timeout=wait_s, return_when=FIRST_COMPLETED)
            yielded.clear()  # the heads passed over are looked at again after each wakeup
            dt = time.monotonic() - t_w  # T-6434: the slots' time over this wait, and the part no session held
            slot_s += n * dt
            idle_s += max(0, n - live_n) * dt
            for fut in done:
                if fut in merging:
                    after = merging.pop(fut)
                    try:
                        how = fut.result()
                    except Exception as e:  # one bad merge keeps its lane; the other sessions go on
                        how = f"kept in {lanes.get(after.id, '?')}: {type(e).__name__} while integrating ({str(e)[:120]})"
                    if how.startswith(("merged", "nothing to merge", "accepted")):  # T-6480: the train lands it
                        finished += 1
                    else:
                        unlanded.add(after.id)
                    print(f"{after.id} done; {how}", flush=True)
                    _notify(p, f"{after.id} done ({how}): {after.title[:80]}")
                else:
                    ended(*live[fut], *fut.result())
                    del live[fut]  # only once handled, so a failure inside frees its lane too
    except BaseException:  # claude missing, interrupted, or a write failed (session audit): no session is left
        for _, _, proc, _, _ in live.values():  # running unwatched (its own process group: Ctrl-C never reaches it),
            _stop(proc, signal)                 # and a lane nobody worked in frees its task; one with work is kept
        for b, path, _, out, _ in live.values():
            out.close()
            if b.id not in done_ids and not _lane_has_work(p, path):
                _fm(p.root, "lane", "rm", b.id)
        raise
    finally:
        args._unlanded = set(unlanded)  # T-8029: the next pool call of this run carries the kept lanes it still waits for
        watch_pool.shutdown(wait=True, cancel_futures=True)
        if merging:  # the gates of a merge under way can take an hour: say what this waits on
            print(f"fm run: waiting for {', '.join(x.id for x in merging.values())} to finish merging", flush=True)
        merge_pool.shutdown(wait=True, cancel_futures=True)  # a merge under way finishes: a half-done one is worse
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


def _watch(proc, cwd, deadline, stall_s, landed=None):
    """(exit code, None) when the session ends; (None, "timeout") at the deadline (monotonic); (None, "stalled") once
    its transcript stops moving for stall_s seconds; (None, "paused") within 2 s of fm pause --now (T-1821);
    (None, "landed") once landed() is true at a look (T-8037: its task landed or closed while the session ran on)."""
    since, mark, moved, looked = time.time() - 1, None, time.monotonic(), 0.0
    poll = max(0.5, min(30.0, stall_s / 3))
    while True:
        try:
            return proc.wait(timeout=max(0.1, min(2.0, poll, deadline - time.monotonic()))), None
        except subprocess.TimeoutExpired:
            pass
        now = time.monotonic()
        if now >= deadline:
            return None, "timeout"
        if c.panicked(hard=True):  # one small read every 2 s; the transcript scan keeps its own pace
            return None, "paused"
        if now - looked < poll:
            continue
        looked = now
        if landed is not None and landed():  # T-8037: the look's one brief read; the caller stops the group
            return None, "landed"
        m = _transcript_mark(cwd, since)
        if m is not None and m != mark:
            mark, moved = m, now
        if mark is not None and stall_s > 0 and now - moved >= stall_s:
            return None, "stalled"


def _stop(proc, signal):
    c.kill_group(proc)
    proc.wait()


def _lane_has_work(p, path):
    """Anything uncommitted in the lane, or commits on it the main checkout's HEAD doesn't have (then it is kept)."""
    git = lambda root, *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True, timeout=60)
    try:
        runs = [git(p.root, "rev-parse", "HEAD"), git(path, "status", "--porcelain")]
        if any(r.returncode for r in runs):  # T-8037 review: git that cannot read says nothing, so it is not "no work"
            return True
        head = runs[0].stdout.strip()
        log = git(path, "log", "--oneline", f"{head}..HEAD")
        return log.returncode != 0 or bool(runs[1].stdout.strip() or log.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        return True


def _timed_land(p, tid, path, rec):
    """T-6434: _integrate for one finished lane, its time split into rec's review (the lane pilot's, when it reviews) and
    land (the rest: the rebase and gates, or the queueing into the land train). One merge runs at a time, so rec is
    written by one thread."""
    timing = {"review": 0.0}
    t0 = time.monotonic()
    try:
        return _integrate(p, tid, path, timing)
    finally:
        rec["review"] += timing["review"]
        rec["land"] += max(0.0, time.monotonic() - t0 - timing["review"])


def _integrate(p, tid, path, timing=None):
    """One finished lane into the main checkout, serially: rebase it on the main branch, run the gates there, then a
    fast-forward and fm lane rm. Any doubt keeps the lane and its branch, and says why. T-6480: with the pilot on, the
    lane goes to sampo lane pilot instead (headless review, then the accept queues it into the land train, which gates
    once per batch and bisects): serve's own path held every unreviewed lane and ran an hour-long gate per lane."""
    from sampo import pilotsig
    if not pilotsig._off(p):
        return _via_pilot(p, tid, path, pilotsig, timing)
    try:
        return _integrate_lane(p, tid, path)
    except Exception as e:  # a slow gate or git: keep it, finish the others (T-4785: any error, never ending the loop)
        try:  # never left half-rebased
            subprocess.run(["git", "-C", path, "rebase", "--abort"], capture_output=True, timeout=60)
        except (OSError, subprocess.SubprocessError):
            pass
        # only an OS or subprocess error's text is quoted (a timeout names its command); another error may carry a
        # path or a line of git output, so it is named by class
        return f"kept in {path}: {type(e).__name__} while integrating" + (
            f" ({str(e)[:120]})" if isinstance(e, (OSError, subprocess.SubprocessError)) else "")


def _via_pilot(p, tid, path, pilotsig, timing=None):
    """T-6480: the lane pilot's outcome as the run's line. accepted: queued into the land train (which merges, closes
    and removes the lane); anything else keeps the lane and names why."""
    from sampo import cli

    from sampo import lanes as slanes

    tip = slanes.return_tip(None, lane=str(path))  # T-7377 review: read before the mutate, so git never runs under the project lock

    def back(x):  # T-6490: the run's session is the builder; only SubagentStop stamped this, so the gate refused every run lane
        x.meta["builder_returned"] = c.now()
        x.meta["returned_tip"] = tip  # T-7377: the tip a SubagentStop return stamps (T-6305), so a fix round's commits are judged from it
        x.append_log("fm run: its session returned; the lane pilot reviews it")
    try:
        cli.mutate(p, tid, back, "run_return", {"lane": str(path)})
    except Exception as e:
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
        return f"kept in {path}: the lane pilot is not installed; sampo lane land takes it"
    return f"kept in {path}: lane pilot {outcome or 'gave no outcome'}" + (f": {why}" if why else "")


def _main_moved(git, root, branch):
    """Why the main checkout can't take a fast-forward of branch now, or ''."""
    now = git(root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if not now or now == "HEAD":
        return "the main checkout isn't on a branch"
    if branch and now != branch:
        return f"the main checkout moved from {branch} to {now}"
    if git(root, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        return "the main checkout has uncommitted changes"
    return ""


def _integrate_lane(p, tid, path):
    git = lambda root, *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True, timeout=600)
    why = _main_moved(git, p.root, "")
    if why:
        return f"kept in {path}: {why}"
    branch = git(p.root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if not git(path, "log", "--oneline", f"{branch}..HEAD").stdout.strip():
        _fm(p.root, "lane", "rm", tid)
        return "nothing to merge"
    from sampo import lanes  # T-5968: a lane lands only after its review is recorded at the tip the builder left, read before
    brief = c.find_brief(p, tid)  # the rebase moves it (the rebase keeps the reviewed work; the post-rebase holds skip the review)
    if brief is None:
        return f"kept in {path}: no brief for {tid} to judge the lane by"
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
    rebase = git(path, "rebase", "-q", branch)
    if rebase.returncode:
        git(path, "rebase", "--abort")
        why = (rebase.stderr.strip().splitlines() or ["conflicts"])[-1][:160]
        return f"kept in {path}: rebasing on {branch} failed ({why})"
    if c.read_meta(p).get("checks") and _fm(path, "check", timeout=3600).returncode:
        return f"kept in {path}: the gates failed after rebasing on {branch}"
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
    # T-2352: fm serve's merge is gated like fm lane merge, on the same commit it lands
    # T-4785: and held by what the train holds (private term, guard, a failed git call or scan)
    try:
        held = lanes.land_holds(p, brief, p.root, tip, review=False)
    except Exception as e:  # T-4785 review: a hold that can't run is a hold, never a landing and never the loop's end
        held = f"the checks before landing could not run ({type(e).__name__})"
    if held:
        return f"kept in {path}: {c.fit(c.plain(held), 200)}" + (f"; fm ask {tid} core, then merge" if "self-change" in held else "")
    before = git(p.root, "rev-parse", "HEAD").stdout.strip()  # a fast-forward starts only from the head it read (the train's way)
    if git(p.root, "merge", "-q", "--ff-only", tip).returncode:
        return f"kept in {path}: {branch} moved on; rebase the lane again"
    lanes.log_landed(p, tid, before, tip)  # T-4805: what fm ship and fm release --push read to skip it
    try:
        rm = _fm(p.root, "lane", "rm", tid)
    except Exception as e:  # T-4785 re-check: it landed; a failed removal is not a kept lane (the caller would say "kept")
        return f"merged into {branch} (lane folder not removed: {type(e).__name__})"
    return f"merged into {branch}" + ("" if rm.returncode == 0 else f" (lane left: {rm.stderr.strip()[:120]})")


def _prompt(p, b):
    nxt = c.next_action(b, "full", c.last_change(p, b.id), root=p.root)
    title = re.sub(r"[\x00-\x1f\"]", " ", b.title)[:200]  # task text is data: one quoted line
    again = (" Your lane already holds a previous session's uncommitted work on it (that session ran out of time or "
             "stopped): read git status and git diff first, keep what is good, and finish from there."
             if b.meta.get("run_kept") else "")  # T-6442
    if b.meta.get("run_kept") and b.meta.get("resume_why"):  # T-7110: the park or dead end the queue runner resumes it for
        # brief text is data: one quoted line, no fences or markup the pilot copied from repo content (findings, test names)
        # T-7203: an apostrophe stays: the prompt is one argv item (no shell), and the pilot's prose reads "builder's"
        why = re.sub(r"[\x00-\x1f\"`$<>\\{}\[\]|;&]", " ", str(b.meta["resume_why"]))[:600]
        again += f" The queue runner took this lane back because {why}. Fix that in this lane, commit, and finish the task again."
    verify = b.meta.get("plan_verify")  # T-6880: the planning pass's verify commands reach the builder, not only a batch head
    cmds = [re.sub(r"[\x00-\x1f\"`]", " ", str(x)).strip()[:200] for x in (verify if isinstance(verify, list) else [])]
    cmds = [x for x in cmds if x][:3]
    if cmds:
        again += f" The planning pass's verify commands for this task: {'; '.join(cmds)}."
    gaps = [re.sub(r"[\x00-\x1f\"`]", " ", str(x)).strip()[:240] for x in (b.meta.get("verify_gaps") or [])]  # T-7425
    gaps = [x for x in gaps if x][:3]
    if gaps:
        again += f" These verify commands name no test, so their steps are not green until they do: {'; '.join(gaps)}."
    return (f"Sampo worker (fm run): work task {b.id} (titled \"{title}\") until it is done, following the Sampo rules.{again} "
            f"Autonomy is full: never ask; decide with your default and record it (fm decide). If it can't be "
            f"finished, record why with fm task block {b.id} \"<why>\". Next: {nxt}")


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
        c.update_meta(p, run_models=models)
    return models


def _session_tokens(p, since):
    """Input-equivalent tokens the transcripts show for this project since a time (the session fm run just ran)."""
    try:
        from sampo import cost
        msgs, _ = cost.scan(cost.transcripts_dir(p.root), since[:19])
        return round(sum(cost.weighted(u) for _, _, u in msgs))
    except (OSError, ValueError):
        return 0


def _notify(p, message):
    """The user's notify command (fm notify), with the message as $1: never part of the shell text."""
    cmd = c.read_meta(p).get("notify")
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
            err = c.plain(f"{type(e).__name__}: {e}")[:120]
        try:
            fails = 0 if err is None else int((c.read_meta(p).get("notify_result") or {}).get("fails", 0)) + 1
            c.update_meta(p, notify_result={"at": c.now(), "ok": err is None, "error": err, "fails": fails})
        except (OSError, ValueError, TypeError):
            pass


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
    if args.off:
        c.update_meta(p, notify=None)
        return cli.out(args, {"notify": None}, "fm run notifications off.")
    if args.command:
        c.update_meta(p, notify=" ".join(args.command))
    cmd = c.read_meta(p).get("notify")
    if args.test and cmd:
        _notify(p, "Sampo test notification")
    cli.out(args, {"notify": cmd}, f"fm run notifies with: {cmd}" if cmd else "No notify command: fm notify '<cmd>'")


def _inhibit():
    """T-0955: re-exec fm run under systemd-inhibit so the machine doesn't sleep mid-run, once (the env guard). A host
    whose logind can't answer --list runs uninhibited rather than not at all."""
    if os.environ.get("FOREMAN_INHIBITED") or not shutil.which("systemd-inhibit"):
        return
    try:
        if subprocess.run(["systemd-inhibit", "--list", "--no-pager"], capture_output=True, timeout=10).returncode:
            return
    except (OSError, subprocess.TimeoutExpired):
        return
    from sampo import recover
    recover.forget()  # T-7793: the run under systemd-inhibit journals itself under its own pid; this one's would leak
    os.execvpe("systemd-inhibit", ["systemd-inhibit", "--what=sleep:idle", "--who=Sampo", "--why=fm run",
                                   sys.executable, os.path.abspath(sys.argv[0]), *sys.argv[1:]],
               dict(os.environ, FOREMAN_INHIBITED="1"))


def _run_all(args):
    """T-1782: fm run in each project with queued work, one after another, with the same options. Each takes its own
    run lock, so one already being worked says so and the next goes on."""
    from sampo import cli
    if getattr(args, "project", None):
        raise cli.UsageError("--all-projects works every project: drop -p")
    at = sys.argv.index("run") + 1 if "run" in sys.argv else len(sys.argv)
    rest = [a for a in sys.argv[at:] if a != "--all-projects"]  # the options, as typed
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
    if getattr(args, "runner", None):  # T-1773: each task through fm code --task on this runner
        from sampo import smith
        names = [n for n, r in smith.all_runners().items() if r.get("work")]
        if args.runner not in names:
            raise cli.UsageError(f"--runner {args.runner}: not a runner fm code can run ({', '.join(names)}; "
                                   "fm code runners lists them)")
    if not 0 <= args.wait < float("inf"):
        raise cli.UsageError(f"--wait takes hours from 0 up, got {args.wait}")
    stall_usd, cap = getattr(args, "stall_usd", None), getattr(args, "max_usd", None)
    if stall_usd is not None and not stall_usd >= 0:
        raise cli.UsageError("--stall-usd must be a number ≥ 0")
    if cap is not None and not cap >= 0:
        raise cli.UsageError("--max-usd must be a number ≥ 0")
    from sampo import roles
    roles.apply_roles(args)  # T-10521: --roles build=N sets the pool width as --parallel N; the caps ride in args.role_caps


def _mutate_waiting(p, tid, fn):
    """T-7195: a pool bookkeeping write waits on a land's project lock rather than raising out of the pool loop, where
    its cleanup would stop every live builder. The last try raises: a lock held for an hour is not a wait to keep."""
    from sampo import cli
    for attempt in range(1, RUN_LOCK_TRIES):
        try:
            return cli.mutate(p, tid, fn, None)
        except c.LockTimeout:
            print(f"fm run: {tid}: waiting for the project lock (window {attempt})", file=sys.stderr)
    return cli.mutate(p, tid, fn, None)


def _stamp_worker(p, tid, proc):
    """T-9685: the runner's worker is the lane's builder from its start. Its process replaces builder_proc, which named
    the lead session (alive after the worker's return) or nothing, so a worker that dies reads as stopped. A stamp that
    cannot be written is printed and the run goes on: the worker's exit still returns the lane (_stamp_return)."""
    from sampo import bus, cli
    info = bus._proc(proc.pid)  # None when the worker already exited: the exit stamp covers it
    if not info:
        return
    rec = f"{bus.host_id()}|{proc.pid}|{info[1]}"

    def stamp(x):
        x.meta["builder_proc"] = rec
        x.meta["worker_proc"] = rec  # the runner's own worker: _stamp_kept_returns waits on this, never on the lead's pid
    try:  # one try, as _clear_return's: a busy lock is not waited out in the pool loop (the exit stamp still returns it)
        cli.mutate(p, tid, stamp, None,
                   wait=0)  # T-9685 review: a busy lock is skipped at once, never waited out for the runner's LOCK_WAIT
    except (c.LockTimeout, cli.UsageError, OSError, subprocess.SubprocessError) as e:
        print(f"fm run: {tid}: its worker is not recorded as the builder ({e})", file=sys.stderr)


def _stamp_return(p, tid, path, wait=0):
    """T-9685: a session that stopped with work in its lane has returned: builder_returned, and the tip it returned with
    (returned_tip, read before the project lock). finished_lanes and the lane pilot judge a returned lane by these. A
    lane resumed in place clears them at its next start (_clear_return). Only a runnable task is stamped (planned, active,
    verifying: a blocked or closed one is no pilot's to take). True when settled (stamped, or nothing to stamp, or a
    failed write printed: the next run stamps it); False when the project lock is busy, so the caller asks again.
    wait: the lock wait (0 at a worker's exit, so the pool does not stall; None at the pool's end)."""
    from sampo import cli, lanes as slanes, pilotsig
    try:
        tip = slanes.return_tip(None, lane=str(path))  # read before the mutate, so git never runs under the project lock

        def back(x):
            if x.status in c.RUNNABLE and not pilotsig.held(x):  # T-9685 review: a lane a pilot claimed meanwhile is the pilot's
                x.meta["builder_returned"] = c.now()
                x.meta["returned_tip"] = tip
        cli.mutate(p, tid, back, None, wait=wait)
        return True
    except c.LockTimeout:
        return False
    except (cli.UsageError, OSError, subprocess.SubprocessError) as e:  # a brief gone, or git failing: printed, never raised
        print(f"fm run: {tid}: its return is not stamped ({e})", file=sys.stderr)
        return True


def _stamp_kept_returns(p, skip):
    """T-9685: at a run's start, each lane an earlier run kept with work (run_kept) whose worker is gone is stamped
    returned, so the lane pilot takes it when nothing resumes it. skip: the task ids this run has a session on or
    resumes (_queue_kept), which are no gone worker's lane. Assumes one runner per project: a kept lane's worker is gone
    once no live session of this run holds it, and its recorded worker_proc (the runner's own worker, T-9685) is not still
    running: a lane with no worker recorded (a lead session's builder_proc names only the session) has no worker left to
    wait for; an unverifiable worker, from another host or PID namespace, fails closed and keeps the lane. A pilot-held
    lane is the pilot's, never stamped. Returns {tid: path} for the lanes the project lock kept from stamping."""
    from sampo import bus, cli, pilotsig
    busy = {}
    for b in c.load_briefs(p):
        path = b.meta.get("run_kept")
        if (not path or b.id in skip or b.status not in c.RUNNABLE or b.meta.get("builder_returned")
                or not os.path.isdir(path)):
            continue
        if bus.proc_state(b.meta.get("worker_proc")) in ("alive", "unknown") or pilotsig.held(b):
            continue
        try:
            if _lane_has_work(p, path) and not _stamp_return(p, b.id, path):
                busy[b.id] = path  # the pool asks again (pending_returns)
        except (c.LockTimeout, cli.UsageError, OSError, subprocess.SubprocessError) as e:  # fails open: the lane keeps its place
            print(f"fm run: {b.id}: its kept lane is not checked for a return ({e})", file=sys.stderr)
    return busy


def _queue_kept(p, skip, resumed, live, pending):
    """T-6442, T-9685: the run's start. Each lane an earlier run kept with work that this run resumes is queued (its take
    marked: [(brief, path)]), and resumed records it. Only then are the other kept lanes whose worker is gone stamped
    returned (_stamp_kept_returns), so a queued lane is never stamped: the lane pilot cannot take it before its start, and
    the start checks the claim again (_clear_return). Lanes the lock kept from a stamp go to pending (the pool asks again)."""
    from sampo import pilotsig
    queued = []
    for b, path in _kept_lanes(p, set(skip) | resumed | live):
        resumed.add(b.id)
        if pilotsig.held(b):  # T-9685 review: a pilot's lane is not queued, so no recovery is counted against it (the start
            print(f"{b.id}: a lane pilot holds its kept lane, not resumed", flush=True)  # checks the claim again)
            continue
        queued.append((_mark_resume(p, b.id, path), path))
    pending.update(_stamp_kept_returns(p, resumed | live))
    return queued


def cmd_run(args):
    saved = c.LOCK_WAIT
    c.LOCK_WAIT = max(saved, RUN_LOCK_WAIT_S)  # T-7195: a daemon waits out a land's lock, never exits on it
    try:
        with _stamped(args):  # T-10412: every line the run prints carries a UTC stamp
            return _cmd_run(args)
    finally:
        c.LOCK_WAIT = saved  # an in-process caller keeps its own wait (cli.main restores the same way)


def _cmd_run(args):
    from sampo import cli
    _check_run_args(args)
    if getattr(args, "service", None):  # T-7051, T-8313: the queue runner and the watch as user units, one project
        if getattr(args, "all_projects", False):
            raise cli.UsageError("--service works one project: drop --all-projects")
        return cmd_run_service(args, cli.resolve(args))
    if getattr(args, "all_projects", False):  # T-1782
        return _run_all(args)
    _inhibit()
    p = cli.resolve(args)
    if getattr(args, "task", None) and not c.find_brief(p, args.task):
        raise cli.UsageError(f"no task {args.task} in {p.slug}")
    if _sandbox_wanted(p, args):  # T-1086: no working sandbox means no run, never a silently open one
        if not _sandbox_available():
            raise c.PolicyError("the sandbox is on but this host can't run it (needs bubblewrap that starts, plus "
                                "socat; or sandbox-exec): fm sandbox off, or fm run --no-sandbox")
        print(f"sandbox: on ({', '.join(_sandbox_domains(p)) or 'no network'})")
    serving = bool(c.read_meta(p).get("serve"))  # T-6399: the Remote Control session owns the main checkout
    hand = _handoff_take(p)  # T-7360: a run that re-exec'd itself with sessions in flight picks them up here
    if hand:
        args._handoff = hand
        if hand.get("announce"):  # T-9285: the re-exec's line, said once by the image that took the handoff
            print(hand["announce"], flush=True)
    lockf = _inherited_lock(p, hand["lock"]) if hand and hand.get("lock") is not None else None
    if lockf is None:
        lockf = open(os.path.join(p.dir, "run.lock"), "w")
        try:
            fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            line = _raise_live_cap(p, args.max) if getattr(args, "max", None) is not None else None  # T-9715
            if line:
                print(line, flush=True)
                return 0
            raise cli.UsageError(f"another fm run is already working on {p.slug}")
    args._lock_fd = lockf.fileno()  # the lock travels across a re-exec on this fd (T-7360)
    if (getattr(args, "role_caps", None) or {}).get("chores") and not hand:  # T-10521: parsed and kept; no pool takes it yet
        print(f"fm run: --roles chores={args.role_caps['chores']} is kept but no chores pool runs yet (T-10522)", flush=True)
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
    finished, skip, told, sessions, fails = 0, set(), set(), {}, 0  # fails: unfinished sessions in a row (T-0434)
    if hand:  # T-7360: the counts and sets the previous image of this run had when it re-exec'd
        finished, skip, told = int(hand.get("finished") or 0), set(hand.get("skip") or ()), set(hand.get("told") or ())
        fails = int(hand.get("fails") or 0)
    if getattr(args, "task", None):  # T-5771: this one task and no other (the no-lead drill's run): the rest are skipped
        skip = {x.id for x in c.load_briefs(p) if x.id != args.task}
        args.parallel = 1
    skip.update(getattr(args, "skip", None) or [])  # T-5771: tasks another job of the night works (a skipped id never runs)
    budget, step = args.wait * 3600, WAIT_FIRST  # usage-limit waiting left for this run, and the next wait
    cap, run_usd, capped = getattr(args, "max_usd", None), 0.0, False
    stall_usd, since_close, stalled_usd = getattr(args, "stall_usd", None), 0.0, False  # T-2669
    from sampo import contract
    if stall_usd is not None:
        args.parallel = 1  # lanes' sessions aren't measured
    if cap is not None or contract.tracks_usd(p):
        args.parallel = 1  # lanes' sessions aren't measured (T-1158: nor under a USD contract)
    if cap is not None:
        args.parallel = 1  # lanes' sessions aren't measured, so a capped run goes one at a time
    if serving and args.parallel == 1 and (cap is not None or stall_usd is not None or contract.tracks_usd(p)):
        raise c.PolicyError(f"fm serve is running Remote Control for {p.slug}, so fm run works beside it only in lanes, "
                            f"and a measured run (--max-usd, --stall-usd or a USD contract) works the main checkout: "
                            f"drop the cap, or fm serve stop first")
    if args.parallel == 1 and not serving and not getattr(args, "_handoff", None):
        # T-9685 review: a serial run resumes no kept lane (kept is pool-only), so each kept lane whose worker is gone is
        # stamped returned at its start, or the lane pilot never sees it when the run ends before its no-head stamp. A busy
        # lock is asked again by that stamp (the run's end) and by the next run's start.
        _stamp_kept_returns(p, set(skip))
    pin0, retry_at = _pin_sha(), 0.0  # T-7360: the control pin the run started on; a refused re-exec is asked again later
    while finished < _run_cap(p, args.max):
        _publish_run(p, _run_cap(p, args.max), finished, 0, roles=getattr(args, "role_caps", None))  # T-9715: the state a raise of --max reads
        if c.panicked():  # T-0436: before the first session and between every two
            fail(c.PAUSED, code=STOPPED_EXIT)
        try:  # T-10624: a detached job (verify runner, land, check) past 3x its typical is stopped between two tasks
            from sampo import overrun
            overrun.tick(p)
        except Exception:  # noqa: BLE001 — a watch that fails never stops the run
            pass
        from sampo import contract  # T-1158
        if contract.over(p):
            print(f"fm run: contract ended ({c.read_meta(p)['contract']['ended']} bound); no more tasks started\n"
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
        if _reexec_due(pin0) and time.monotonic() >= retry_at:  # T-7360: a serial run takes changed code here too
            if not _hand_over(p, args, {}, skip, told, fails, finished):  # no session is live between serial rounds
                retry_at = time.monotonic() + CODE_CHECK_S
        fit = args.fit or bool(_ahead_of_pace(p))
        b = _next_runnable(p, skip, told, fit=fit)
        kept = args.parallel > 1 or serving  # T-6442: lanes an earlier run kept with work are resumed by the pool
        try:
            kept = kept and _kept_lanes(p, skip)
        except c.LockTimeout:  # a busy project lock (another session's long hold): no lane is taken this pass, the next one takes them
            kept = False
        handed = bool(any((getattr(args, "_handoff", None) or {}).get(k) for k in ("live", "to_merge")))  # T-7360, T-9285: sessions and carried merges a re-exec left go to the pool
        if not b and not kept and not handed:
            # T-9685: no pool starts here, so the start's stamp (_queue_kept, in the pool) never runs: a kept lane past its
            # resume cap whose worker is gone is stamped returned here, or the pilot never sees it. A lock the stamp
            # finds busy leaves the lane for the next run's start.
            _stamp_kept_returns(p, skip)
            break
        slots = min(args.parallel, _pool_cap(p))  # the free slots; --max (a raise of it included) bounds the room in the pool
        cap_left = _run_cap(p, args.max) - finished
        width = min(slots, cap_left)
        batch = _batch(p, b, skip, width) if b else []
        # T-7259: under --parallel a head no lane takes (a plan gap) goes to the pool, which skips it naming the gap and
        # runs the rest; alone it would run in the main checkout, past the gate every lane start applies
        gapped = bool(b and width > 1 and not serving and _lane_gaps(p, b, c.effective_autonomy(p)))
        # T-7319: kept is False (not a list) when no lane is kept, and batch is empty for a head that waits on a dependency
        beat(p, "run", args.timeout * 60, " ".join(x.id for x in batch) or " ".join(x.id for x, _ in kept or ()))
        if kept or len(batch) > 1 or serving or gapped or handed:  # T-0167: independent tasks at once, each in its lane, merged back one by one
            if args.parallel > width < cap_left:
                print(f"lanes at once: {width} (fm lane max N raises it, up to 100)", flush=True)
            try:  # T-3294: a rolling pool: the next task starts when any lane ends
                done, fails, limited = _run_pool(p, args, models, log, skip, told, fit, slots, args.max - finished, fails)
            except FileNotFoundError:
                raise cli.UsageError("claude isn't on PATH")
            finished += done
            args._handoff = None  # T-7360: consumed by this pool call; never offered to a second one
            if fails >= FAILS_MAX:
                fail(f"{fails} sessions in a row ended unfinished; stopping")
            if limited:
                args.parallel = 1  # one at a time from here, which waits a usage limit out
                print("usage limit hit: no more lanes this run; one task at a time from here", flush=True)
            continue
        if b and not batch:  # T-7319: the serial path never starts a head that waits on an open dependency alone here
            by_id = {x.id: x for x in c.load_briefs(p)}
            skip.add(b.id)
            print(f"{b.id} waits on {_open_dep(b, by_id)} (open); skipped", flush=True)
            continue
        sess = _routed(p, b, models, args)
        if sess is not models:
            b = c.find_brief(p, b.id) or b  # the route stamped its model on the brief
        before, found = _fingerprint(b), _repeat_key(p, b)
        model = sess.get(b.tier)
        # T-8319: the run's own session id, with a window on its task (as the lane worker and the lane pilot): the session's
        # hooks trust the task's drive skips only for that id, never for a shell that sets the name
        from sampo import pilotsig
        sid = str(uuid.uuid4())
        if not pilotsig.fix_window(p, b.id, sid, args.timeout * 60 + pilotsig.FIX_WINDOW_SLACK):
            skip.add(b.id)
            print(f"{b.id}: its run window could not be recorded; skipped", flush=True)
            continue
        cmd = _session_cmd(p, b, args, sess, sid)
        started, t0 = c.now(), time.monotonic()
        import signal
        import tempfile
        with tempfile.TemporaryFile("w+", errors="replace") as so, tempfile.TemporaryFile("w+", errors="replace") as se:
            try:
                proc = subprocess.Popen(cmd, cwd=p.root, env=dict(os.environ, FOREMAN_DRIVE_TASK=b.id), stdout=so,
                                        stderr=se, text=True, start_new_session=True)
            except FileNotFoundError:  # the window closes with the run that never started
                pilotsig.fix_window(p, b.id, only=sid)
                raise cli.UsageError("claude isn't on PATH")
            except BaseException:
                pilotsig.fix_window(p, b.id, only=sid)
                raise
            try:
                code, why = _watch(proc, p.root, t0 + args.timeout * 60, getattr(args, "stall", 20) * 60)
            finally:
                pilotsig.fix_window(p, b.id, only=sid)  # T-8319: the window closes with its run
            if code is None:
                _stop(proc, signal)  # the whole process group: tools the session started go too
            so.seek(0)
            se.seek(0)
            streams = (so.read(), se.read())
        output = streams[0] + streams[1]
        from sampo import contract
        if cap is not None or stall_usd is not None or contract.tracks_usd(p):  # the result line's cost, counted even when the session didn't finish
            for line in reversed(streams[0].strip().splitlines()):
                try:
                    usd = float(json.loads(line).get("total_cost_usd") or 0)
                except (ValueError, AttributeError, TypeError):
                    continue
                run_usd += usd  # (only read under --max-usd)
                since_close += usd
                from sampo import budget as sbudget
                sbudget.record("run", usd, project=p.slug, detail=b.id)
                break
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"== {c.now()} {b.id} exit {code}{' (' + why + ')' if why else ''}\n{c.redact(output)}\n")
        if why == "stalled":  # T-0447: stopped; it resumes from its brief in a fresh session if it moved at all
            c.log_event(p, "run_stalled", task=b.id, data={"minutes": args.stall})
            print(f"{b.id}: stalled (its transcript didn't move for {args.stall:g} min); stopped it", flush=True)
            code = 0
        elif why == "paused":
            fail(f"{b.id}: stopped by fm pause --now; {c.PAUSED}", code=STOPPED_EXIT)
        elif code is None:
            fail(f"{b.id}: the session hit the {args.timeout}-minute limit; stopping", quarantine=b.id)
        last = (streams[1].strip() or streams[0].strip()).splitlines()[-1:]  # a crash's own error wins over model text
        if code and last and USAGE_LIMIT.search(last[0]):
            if budget <= 0 and args.failover:  # T-0731: the user named another agent for this run
                fail(_failover(p, b, args.failover))
            if budget <= 0:
                fail(f"{b.id}: usage limit still in effect after waiting {args.wait:g} h (--wait); stopping")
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
                 "(login or crash); stopping")
        step = WAIT_FIRST
        spent = _session_tokens(p, started)
        c.log_event(p, "run_session", task=b.id, data={"model": model or "default", "tokens": spent,
                                                        "minutes": round((time.monotonic() - t0) / 60, 1)})
        how = f" ({model or 'default model'}, {spent:,} input-equivalent tokens)" if spent else ""
        after = c.find_brief(p, b.id)
        if after.status == "done":
            finished, fails, since_close = finished + 1, 0, 0.0
            print(f"{b.id} done{how}")
            _notify(p, f"{b.id} done: {b.title[:80]}")
        elif after.status in ("blocked", "dropped", "deferred"):
            skip.add(b.id)  # a block says why and the run moves on: it isn't a failure (a crash or no progress is)
            print(f"{b.id} {after.status}{how}")
            _notify(p, f"{b.id} {after.status}: {b.title[:80]}")
        elif _fingerprint(after) == before:
            fail(f"{b.id}: no progress in a fresh session; stopping", quarantine=b.id)
        elif found and _repeat_key(p, after) == found:  # T-1825: the next session would start where this one did
            skip.add(b.id)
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
          + ("; spend cap reached" if capped else "; --stall-usd reached: spent without a close" if stalled_usd else "; the queue has nothing else runnable" if finished < _run_cap(p, args.max)
             else f"; stopped at --max {_run_cap(p, args.max)}"))
    if run_usd > 0:  # T-2655: the run's spend (measured only under --max-usd or a USD contract) and what it bought
        from sampo import contract
        print(f"fm run: spend ${run_usd:.2f}" + contract.yield_text(finished, run_usd), flush=True)
    try:  # T-2374: what waits on the user ends the run's report
        from sampo import grants
        if grants.line(p):
            print(grants.line(p))
    except Exception:
        pass
