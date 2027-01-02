"""T-3592: this session's CPU, measured. The user's goal (2026-11-06): ~100 subagents plus the merge queue at most 10%
of the machine, so the PC stays usable. 10% is what every efficiency change is measured against, not a limit.

`sampo cpu [--window S]` reads the session scope's cgroup v2 cpu.stat (usage_usec: every process the session ran,
short-lived hooks and tests included) at both ends of the window: cores used and % of the machine's cores. Sampling
/proc for the scope's processes every quarter second splits it by kind; what no scan saw is shown as unsampled. It
shows the scope's cpu.max too. The self-check (selfcheck.cpu_goal) keeps (time, usage) samples per scope in
state/cpu.json and reports how far the average since the newest sample 10+ minutes old is over the goal (default 10%;
`sampo cpu goal PCT` per project), with the top consumer from a half-second scan made only then.

`sampo cpu cap PCT|off` (optional; Sampo never sets it) puts CPUQuota on the session's own scope with
`systemctl --user set-property --runtime` (gone when the scope ends) and records it; the guard files it under system,
as it does a typed set-property. Linux with systemd user sessions only, and only a .scope (or a .service other than
user@N) under the user manager. FOREMAN_CGROUP names the folder the meter reads (tests); the cap never reads it.

T-4988: `sampo cpu idle on|off` puts that scope at idle CPU priority (CPUWeight=idle: cgroup cpu.idle=1), so the user's
own programs get the CPU they ask for first and the session every cycle they leave. Each session start does it
(idle_at_start) on a scope that holds only that Claude Code's processes and its shell, and a detached waiter puts it back
when that Claude Code ends; `sampo cpu idle off` turns that off for later sessions.

T-8475: `sampo cpu when APP PCT` caps every systemd user unit holding Sampo, Claude or Codex processes at PCT of the
machine while a process matching APP runs (rules in state/cpu.json; the match is APP with its spaces removed). The
sampo-appcap.service user unit runs `sampo cpu watch`, a loop every APP_TICK_S that lifts each cap APP_GRACE_S after
the app is gone (back to the unit's prior cpu.max and cpu.idle). `sampo cpu when off` lifts every cap at once and
keeps them lifted until `sampo cpu when on`; `sampo cpu when` lists the rules.

T-8495: `sampo cpu lifted` (read-only) is the check of the standing rule "no CPU cap unless asked" (user 2026-11-30): exit 1
naming each cap in force (a non-max cpu.max on the session scope or a Sampo unit, an applied app cap, a recorded `cap`
whose scope still exists) with the command that lifts it, else 0. Idle priority is only a note."""
import json
import os
import re
import shutil
import subprocess
import sys
import time

from sampo import core as c

TICK = os.sysconf("SC_CLK_TCK") if hasattr(os, "sysconf") else 100
GOAL = 10.0  # % of the machine's cores
WINDOW_S, KEEP_S, EVERY_S = 600, 1800, 60  # the average's span; samples kept; at most one sample a minute
SCAN_S = 0.5  # ponytail: the top consumer is what runs in this half second, not over the 10 minutes
# Kinds that own their descendants, matched on the nearest process up the parent chain; then the process's own kind
OWNERS = (("tests", re.compile(r"plugin/tests/|\bunittest\b|\bpytest\b|\bplugin test\b|\b(?:fm|sampo) check\b")),
          ("hooks", re.compile(r"/hooks/hook\b")),
          ("fm ui", re.compile(r"/hooks/(?:subagent-)?statusline\b|\b(?:fm|sampo) (?:ui|watch)\b")),
          ("merge queue", re.compile(r"\b(?:fm|sampo) (?:lane (?:train|merge|land)|ship)\b")))


def ncores():
    return os.cpu_count() or 1


def scope():
    """The scope folder the meter reads: FOREMAN_CGROUP (tests), else this process's own."""
    return os.environ.get("FOREMAN_CGROUP") or own_scope()


def own_scope():
    """The cgroup v2 folder this process runs in, or None (no cgroup v2: not Linux, or v1 only)."""
    try:
        with open("/proc/self/cgroup") as f:
            for line in f:
                if line.startswith("0::"):
                    return "/sys/fs/cgroup" + line[3:].strip()
    except OSError:
        pass
    return None


def _read(path):
    """The file's text, or None. Bytes that are no UTF-8 are replaced: a process may have any name, and the kernel cuts it
    at 15 bytes, in the middle of a letter too. As an error one such name ended every scan of /proc (T-16048)."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def _total_ram():
    total = re.search(r"(?m)^MemTotal:\s+([0-9]+) kB", _read("/proc/meminfo") or "")
    return int(total[1]) * 1024 if total else 0


def lane_memory_plan():
    """T-6009: a sibling group changes service accounting and shutdown, so only enter one on explicit opt-in."""
    try:
        pct = int(c.env_get("SAMPO_LANE_MEMORY_PERCENT") or 0)
        score = int(c.env_get("SAMPO_LANE_OOM_ADJ") or 500)
        if not 1 <= pct <= 100 or not 0 <= score <= 1000:
            return None
        scope = own_scope()  # deliberately ignore FOREMAN_CGROUP, the meter's test override
        if not scope or os.path.realpath(scope) != scope or not scope.endswith((".scope", ".service")):
            return None
        parent = os.path.dirname(scope)
        controls = (_read(os.path.join(parent, "cgroup.subtree_control")) or "").split()
        if ("memory" not in controls or not os.access(parent, os.W_OK)
                or not os.access(os.path.join(parent, "cgroup.procs"), os.W_OK)):
            return None
        for knob in ("cpu.max", "memory.high", "memory.max", "pids.max"):
            if (_read(os.path.join(scope, knob)) or "").split()[:1] != ["max"]:
                return None
        if (_read(os.path.join(scope, "cpu.idle")) or "").strip() == "1":
            return None
        total = _total_ram()
        bound = (_read(os.path.join(parent, "memory.max")) or "").strip()
        if bound.isdecimal():
            total = min(total, int(bound))
        high = total * pct // 100 >> 20
        if high:
            return os.path.join(parent, f"sampo-lanes-{os.getuid()}-{high}"), high << 20, score
    except (OSError, ValueError):
        pass
    return None


def _write_control(path, value):
    # No creation or symlink following. The kernel must expose this controller itself.
    fd = os.open(path, os.O_WRONLY | os.O_TRUNC | os.O_NOFOLLOW)
    with os.fdopen(fd, "w") as out:
        out.write(str(value))


def _enter_lane_memory(proc="/proc/self"):
    """Called in the child only. Writing 0 to cgroup.procs moves the calling process alone."""
    plan = lane_memory_plan()
    if not plan:
        return False
    folder, high, score = plan
    try:
        oom = os.path.join(proc, "oom_score_adj")
        current = int(_read(oom) or "")
        ceiling = os.path.join(folder, "memory.high")
        try:
            os.mkdir(folder, mode=0o700)
        except FileExistsError:
            if (os.path.realpath(folder) != folder or os.stat(folder).st_uid != os.getuid()
                    or int(_read(ceiling) or "") != high):
                return False  # never reconfigure a group already in use
        else:
            _write_control(ceiling, high)
        _write_control(os.path.join(folder, "cgroup.procs"), 0)
        if score > current:
            _write_control(oom, score)
        return True
    except (OSError, ValueError):
        return False  # missing delegation or read-only controller: the child still runs


def guard_argv(argv, *, owned):
    """Only dedicated detached lanes. An exec preserves the pid and group already tracked by the pilot."""
    return c.module_argv("sampo.cpu", "--lane-child", *argv) if owned and lane_memory_plan() else argv


def _exec_lane(argv):
    _enter_lane_memory()
    os.execvp(argv[0], argv)


def busy_ticks(proc):
    """The machine's busy clock ticks since boot: every /proc/stat cpu field but idle and iowait (guest is in user)."""
    head = (_read(os.path.join(proc, "stat")) or "").split("\n", 1)[0].split()
    try:
        v = [int(x) for x in head[1:9]]
        return sum(v) - v[3] - v[4] if head[0] == "cpu" and len(v) == 8 else None
    except (IndexError, ValueError):
        return None


def usage(d):
    """cpu.stat usage_usec, or None."""
    m = re.search(r"^usage_usec (\d+)", _read(os.path.join(d, "cpu.stat")) or "", re.M)
    return int(m.group(1)) if m else None


def limit(text):
    """Cores cpu.max allows ("quota period"), None for max or unreadable."""
    try:
        quota, period = text.split()
        return int(quota) / int(period)
    except (AttributeError, ValueError, ZeroDivisionError):
        return None


def _scan(d, proc, facts, pids=None):
    """{(pid, start): (own ticks, reaped children's ticks)} for the scope's processes now (or for pids: T-3659's Board
    reads the whole machine); facts gets what each is."""
    out = {}
    for pid in (_read(os.path.join(d, "cgroup.procs")) or "").split() if pids is None else pids:
        s = _read(os.path.join(proc, pid, "stat"))
        if not s:
            continue  # gone
        comm, rest = s[s.find("(") + 1:s.rfind(")")], s[s.rfind(")") + 2:].split()
        key = (pid, rest[19])
        out[key] = (int(rest[11]) + int(rest[12]), int(rest[13]) + int(rest[14]))
        if key not in facts:
            info = {"ppid": rest[1], "comm": comm,
                    "cmd": " ".join((_read(os.path.join(proc, pid, "cmdline")) or "").split("\0")).strip()}
            for link in ("cwd", "exe"):
                try:
                    info[link] = os.readlink(os.path.join(proc, pid, link))
                except OSError:
                    info[link] = ""
            facts[key] = info
    return out


def kind(pid, table):
    """The nearest owner kind up the parent chain, else this process's own: Claude itself, git, builders' commands
    (run in a lane), other."""
    q, seen = pid, set()
    while q in table and q not in seen:
        seen.add(q)
        for name, rx in OWNERS:
            if rx.search(table[q]["cmd"]):
                return name
        q = table[q]["ppid"]
    me = table[pid]
    if me["comm"] == "claude" or "/claude/versions/" in me["exe"]:
        return "Claude itself"
    if me["comm"] == "git":
        return "git"
    return "builders' commands" if ".lanes/" in me["cwd"] + " " + me["cmd"] else "other"


def sample(d, secs, proc="/proc", every=0.25, sleep=time.sleep, clock=time.monotonic):
    """The scope's CPU over secs: {cores, pct, kinds: {kind: cores}, unsampled, secs}. A process first seen after the
    first scan started inside the window, so all its CPU counts. A child that lived between two scans shows up in its
    parent's reaped-children ticks (cutime + cstime), less the children seen and gone: counted as the parent's kind,
    Claude's own as short-lived under Claude (hooks, the status line, quick commands)."""
    facts, first, last, now, scans = {}, {}, {}, {}, 0
    t0, u0 = clock(), usage(d)
    end = t0 + secs
    while True:
        now = _scan(d, proc, facts)
        for k, v in now.items():
            first.setdefault(k, (0, 0) if scans else v)
        last.update(now)
        scans += 1
        if clock() >= end:
            break
        sleep(min(every, end - clock()))
    elapsed, u1 = clock() - t0, usage(d)
    if u0 is None or u1 is None:
        return None
    if elapsed <= 0:
        return {"cores": None, "pct": None, "kinds": {}, "unsampled": None, "secs": 0}
    bypid = {k[0]: info for k, info in facts.items()}  # a reused pid: its newest process
    gone = {}
    for k in last.keys() - now.keys():  # seen, then reaped: its whole life lands in the parent's reaped ticks
        gone[facts[k]["ppid"]] = gone.get(facts[k]["ppid"], 0) + sum(last[k])
    kinds = {}
    for k, (own, reaped) in last.items():
        name = kind(k[0], bypid)
        kinds[name] = kinds.get(name, 0) + own - first[k][0]
        rest = reaped - first[k][1] - gone.get(k[0], 0)
        if rest > 0:
            name = "short-lived under Claude" if name == "Claude itself" else name
            kinds[name] = kinds.get(name, 0) + rest
    kinds = dict(sorted(((k, v / TICK / elapsed) for k, v in kinds.items() if v > 0), key=lambda kv: -kv[1]))
    cores = (u1 - u0) / 1e6 / elapsed
    return {"cores": cores, "pct": cores / ncores() * 100, "kinds": kinds,
            "unsampled": max(0.0, cores - sum(kinds.values())), "secs": elapsed}


def top(got):
    """(kind, cores) using the most, the unsampled rest counted as one."""
    rows = dict(got["kinds"], **({"short-lived (unsampled)": got["unsampled"]} if got["unsampled"] else {}))
    return max(rows.items(), key=lambda kv: kv[1]) if rows else None


def _state_path():
    return os.path.join(c.state_dir(), "cpu.json")  # the one state file: the walk in test_private_sink_inventory places it


def _state(*, writing=False):
    path = _state_path()
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            return path, d
    except FileNotFoundError:
        if not os.path.lexists(path):
            return path, {}
    except (OSError, ValueError):
        pass
    if writing:
        raise c.PolicyError("cannot read cpu.json safely. Keeping the saved CPU settings unchanged")
    return path, {}


def _state_lock(timeout=None):
    # T-12775: share a short read/modify/write lock, never across /proc or systemctl.
    return c.lock(os.path.join(c.state_dir(), "cpu-state"), timeout=timeout)


def _store_cpu(**fields):
    with _state_lock():
        path, st = _state(writing=True)
        st.update(fields)
        c.write_atomic(path, json.dumps(st))


def remember(d, now, used):
    """Adds (now, used) to the scope's samples (one a minute at most); returns the newest one WINDOW_S or more old."""
    try:
        with _state_lock(timeout=0):
            return _sample_locked(d, now, used)
    except (OSError, c.PolicyError, c.LockTimeout):
        return None  # skip a sample rather than holding up a hook


def _sample_locked(d, now, used):
    path, st = _state(writing=True)
    every = st.get("samples") if isinstance(st.get("samples"), dict) else {}
    rows = [r for r in every.get(d) or [] if isinstance(r, list) and len(r) == 2 and 0 <= now - r[0] <= KEEP_S
            and r[1] <= used]  # a counter that went back is another scope's
    old = max((r for r in rows if now - r[0] >= WINDOW_S), default=None, key=lambda r: r[0])
    if not rows or now - rows[-1][0] >= EVERY_S:
        rows.append([now, used])
        st["samples"] = {k: v for k, v in every.items() if k != d and v and now - v[-1][0] <= KEEP_S}
        st["samples"][d] = rows
        # A lost sample costs one measurement window. Preserve durable settings in this shared file.
        c.write_atomic(path, json.dumps(st), durable=bool(st.keys() - {"samples"}))
    return old


def goal(p):
    try:
        return float(c.read_meta(p).get("cpu_goal") or GOAL)
    except (TypeError, ValueError, OSError):
        return GOAL


def series(goal_pct=GOAL, now=None, span_s=WINDOW_S * 3, step_s=150):
    """T-3701: the Sampo sessions' CPU for the pane's CPU panel, from the samples the self-check keeps in state/cpu.json
    (one small file read; no /proc or cgroup reads): per scope, % of the machine's cores in step_s buckets over the last
    span_s, oldest first. A bucket takes the rate of the sampled interval round its middle; after the newest sample the
    newest rate holds (up to WINDOW_S), before the oldest it is 0. None when no scope has two samples in the span."""
    now = time.time() if now is None else now
    _, st = _state()
    every = st.get("samples") if isinstance(st.get("samples"), dict) else {}
    n, cores, out = int(span_s // step_s), ncores(), []
    for d, rows in every.items():
        rows = sorted(r for r in rows or [] if isinstance(r, list) and len(r) == 2
                      and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in r))
        pairs = [(a, b) for a, b in zip(rows, rows[1:]) if b[0] > a[0] and b[1] >= a[1] and b[0] > now - span_s]
        if not pairs:
            continue
        rate = lambda a, b: (b[1] - a[1]) / 1e6 / (b[0] - a[0]) / cores * 100  # noqa: E731
        pct = []
        for k in range(n):
            mid = now - span_s + (k + 0.5) * step_s
            hit = next(((a, b) for a, b in pairs if a[0] <= mid < b[0]), None)
            if hit is None and pairs[-1][1][0] <= mid <= pairs[-1][1][0] + WINDOW_S:
                hit = pairs[-1]
            pct.append(round(rate(*hit), 1) if hit else 0.0)
        if any(pct):
            out.append({"name": os.path.basename(str(d)).removesuffix(".scope")[:24], "pct": pct})
    if not out:
        return None
    total = [sum(s["pct"][k] for s in out) for k in range(n)]  # T-15258: every scope's share per step, before the top six
    out = sorted(out, key=lambda s: -sum(s["pct"]))[:6]
    return {"goal": goal_pct, "cores": cores, "step_s": step_s, "now": round(sum(s["pct"][-1] for s in out), 1),
            "avg": round(sum(total) / n, 1), "sessions": out}  # avg: the mean over the window's kept samples


def goal_line(p, now=None):
    """The self-check: None under the goal or without 10 minutes of samples; else how far over, and the top consumer."""
    d = scope()
    used = usage(d) if d else None
    if used is None:
        return None
    now = time.time() if now is None else now
    old = remember(d, now, used)
    if not old:
        return None
    cores = (used - old[1]) / 1e6 / (now - old[0])
    pct, g = cores / ncores() * 100, goal(p)
    if pct <= g:
        return None
    got = sample(d, SCAN_S)
    t = got and top(got)
    return (f"CPU: this session averaged {cores:.1f} cores, {pct:.0f}% of the machine's {ncores()}, over "
            f"{(now - old[0]) / 60:.0f} min: {pct - g:.0f} points over the {g:g}% goal"
            + (f"; top now: {t[0]} {t[1]:.1f} cores" if t else "") + " → sampo cpu")


def _pct(text, what):
    from sampo import cli
    try:
        v = float(text)
    except (TypeError, ValueError):
        v = None
    if v is None or not 0 < v <= 100:
        raise cli.UsageError(f"{what} is a percent of the machine's {ncores()} cores, above 0 and at most 100 "
                             f"(sampo cpu {what} 10 is {ncores() / 10:g} cores)")
    return v


def suite_trend(path, n=7):
    """T-3757: [(day, CPU s)] the test suite costs, estimated per day from the baseline the merge train and the
    post-merge verify keep (every test class's usual, summed), the last n days; [] when there is none."""
    try:
        with open(path, encoding="utf-8") as f:
            days = json.load(f).get("days") or {}
        return [(str(k), round(float(v), 1)) for k, v in sorted(days.items())][-n:]
    except (OSError, ValueError, AttributeError, TypeError):
        return []


def _session_unit(d):
    """The unit name when d is a scope (or a service that isn't the user manager) under systemd's user manager, else
    None: a slice or user@N.service would reach every app the user runs."""
    unit = os.path.basename(d or "")
    ok = d and "/user@" in d and (unit.endswith(".scope") or unit.endswith(".service") and not unit.startswith("user@"))
    return unit if ok else None


def cap(pct):
    """pct of the machine for all of Sampo's units together (T-7437), None lifts it. This session's scope gets its CPUQuota
    at once; the watcher (app_tick) then shares pct between the sessions, builders, live page and services that run, until
    cap(None). A rule for a running app (sampo cpu when) goes before it. Recorded in state/cpu.json."""
    d = own_scope()  # never FOREMAN_CGROUP: the cap is for the scope this process is in, nothing else
    unit = _session_unit(d)
    if not unit:
        raise c.PolicyError(f"sampo cpu cap needs a session scope that systemd user manages: this one's cgroup is "
                            f"{d or 'unknown (no cgroup v2 here)'}; nothing was set")
    exe = shutil.which("systemctl")
    if not exe:
        raise c.PolicyError("sampo cpu cap needs systemctl (systemd user sessions); nothing was set")
    prior = _uncapped(d)
    quota = f"{max(1, round(pct * ncores()))}%" if pct else ""
    r = subprocess.run([exe, "--user", "set-property", "--runtime", unit, f"CPUQuota={quota}"],
                       capture_output=True, text=True, timeout=30)
    if r.returncode:
        raise c.PolicyError(f"systemctl --user set-property {unit} failed: {(r.stderr or r.stdout).strip()[:300]}")
    rec = {"pct": pct, "unit": unit, "scope": d, "quota": quota, "at": c.now(), "prior": prior} if pct else None
    _store_cpu(cap=rec)
    with _state_lock():
        _, st, app = _app_state(writing=True)
        app.pop("always", None)
        if pct:
            app["always"] = pct
        _save_app(st, app)
    if pct:
        try:
            _install_watch()
        except (c.PolicyError, OSError, subprocess.SubprocessError) as e:
            rec["unwatched"] = c.fit(c.plain(str(e)), 200)
    elif app.get("applied") and not (app.get("now") or {}).get("apps"):  # no app's rule holds now: all are lifted at once
        app["applied"], app["failed"] = _lift_all(app["applied"]), {}
        _save_runtime(app)
    return rec


def _uncapped(d):
    """The unit's limits as they were before `sampo cpu cap`, for the watcher's lift: a record of it holds them, since the
    unit's own files show the cap by then."""
    rec = _state()[1].get("cap")
    kept = rec.get("prior") if isinstance(rec, dict) and rec.get("scope") == d else None
    return kept if isinstance(kept, dict) else _prior(d)


def _standing(app):
    """The percent `sampo cpu cap` holds all of Sampo's units to while no app's rule does, or None."""
    v = app.get("always")
    return float(v) if type(v) in (int, float) and 0 < v <= 100 else None


def idle_now(d):
    """The scope's cgroup cpu.idle: True, False, or None (no such file: an older kernel, or no cgroup v2)."""
    v = (_read(os.path.join(d, "cpu.idle")) or "").strip() if d else ""
    return {"1": True, "0": False}.get(v)


def _set_idle(d, unit, on, timeout=30):
    """CPUWeight=idle (systemd's name for cgroup cpu.idle=1, kept when systemd re-applies the unit) or back to the
    default; written to cpu.idle directly when systemctl is missing or didn't take. The way it went, or None."""
    exe, how = shutil.which("systemctl"), None
    if exe:
        try:
            r = subprocess.run([exe, "--user", "set-property", "--runtime", unit, "CPUWeight=" + ("idle" if on else "")],
                               capture_output=True, text=True, timeout=timeout)
            how = "CPUWeight=" + ("idle" if on else "") if not r.returncode else None
        except (OSError, subprocess.SubprocessError):
            pass
    if idle_now(d) is not on:
        try:
            with open(os.path.join(d, "cpu.idle"), "w") as f:
                f.write("1" if on else "0")
            how = f"cpu.idle={int(on)}"
        except OSError:
            pass
    return how if idle_now(d) is on else None


def idle(on):
    """T-4988: the session's scope at idle CPU priority beside the user's own programs (they get the CPU they ask for
    first; the session takes every cycle they leave), or back at normal. Recorded in state/cpu.json, where the choice
    also decides whether later sessions start idle (idle_at_start)."""
    d = own_scope()  # as the cap: the scope this process is in, never FOREMAN_CGROUP
    unit = _session_unit(d)
    if not unit:
        raise c.PolicyError(f"sampo cpu idle needs a session scope that systemd user manages: this one's cgroup is "
                            f"{d or 'unknown (no cgroup v2 here)'}; nothing was set")
    if idle_now(d) is None:
        raise c.PolicyError(f"sampo cpu idle needs the kernel's cgroup cpu.idle (Linux 5.15 or later): {unit} has none; "
                            f"nothing was set")
    how = _set_idle(d, unit, on)
    if not how:
        raise c.PolicyError(f"neither systemctl --user set-property {unit} CPUWeight= nor a write to its cpu.idle took; "
                            f"nothing was set")
    rec = {"on": bool(on), "unit": unit, "scope": d, "how": how, "at": c.now()}
    _store_cpu(idle=rec, idle_at_start=bool(on))
    return rec


SHELLS = frozenset(("sh", "bash", "zsh", "fish", "dash", "ksh", "mksh", "tcsh", "csh", "nu", "xonsh", "elvish"))


def _proc(pid, proc, memo):
    """(parent pid, command name) from /proc/PID/stat, or (None, None) when it's gone."""
    if pid not in memo:
        s = _read(os.path.join(proc, pid, "stat")) or ""
        memo[pid] = (s[s.rfind(")") + 2:].split()[1], s[s.find("(") + 1:s.rfind(")")]) if ")" in s else (None, None)
    return memo[pid]


def claudes_own(d, pid, proc="/proc"):
    """True when every process in the scope is pid (the session's Claude Code), one of its descendants or a shell it
    runs under (the terminal window's): a scope Claude shares with anything else (another tab's shell, an editor it
    runs inside, an app that runs it as an extension) holds the user's own programs, and stays at normal priority."""
    memo, mine, up, q = {}, {str(pid)}, set(), _proc(str(pid), proc, {})[0]
    while q and q not in up and q != "0":
        up.add(q)
        q = _proc(q, proc, memo)[0]
    for p in (_read(os.path.join(d, "cgroup.procs")) or "").split():
        chain, q = [], p
        while q and q not in mine and q not in chain and q != "0":
            chain.append(q)
            q = _proc(q, proc, memo)[0]
        if q in mine:
            mine.update(chain)
        elif _proc(p, proc, memo)[0] is None:  # gone since the list was read: not anyone's
            continue
        elif p not in up or _proc(p, proc, memo)[1] not in SHELLS:
            return False
    return True


def release(d, unit, proc="/proc"):
    """After the session's Claude Code ended: the scope back to normal priority, so the window's shell (which outlives
    it) runs the user's next build at normal priority, unless another Claude Code still runs in the scope."""
    if idle_now(d) is not True:
        return None
    memo = {}
    if any(_proc(p, proc, memo)[1] == "claude" for p in (_read(os.path.join(d, "cgroup.procs")) or "").split()):
        return None
    return _set_idle(d, unit, False, timeout=10)


def _release_main(d, unit, pid):
    """What idle_at_start's detached waiter runs: blocks until pid ends (a pidfd: no polling), then release."""
    try:
        import select
        fd = os.pidfd_open(int(pid))
        select.select([fd], [], [])
    except (AttributeError, OSError):  # no pidfd (an older kernel or Python): look once every 5 s
        while True:
            try:
                os.kill(int(pid), 0)
            except ProcessLookupError:
                break
            except OSError:
                pass
            time.sleep(5)
    release(d, unit)


def idle_at_start(claude_pid, proc="/proc", spawn=True):
    """SessionStart (T-4988): puts this session's scope at idle priority, so its tests and builds take only the CPU
    the user's own programs leave, and starts a detached waiter that puts it back when this Claude Code ends (release).
    Only a scope systemd's user manager runs that holds nothing but this Claude Code's processes and the shell it runs
    under; not for a worker (its parent's scope), not when the user turned it off (sampo cpu idle off) or
    FOREMAN_NO_CPU_IDLE is set (the test suite), and nothing at all when it's idle already (a resume or compaction).
    How it went, or None. Never raises."""
    try:
        if os.environ.get("FOREMAN_NO_CPU_IDLE") or os.environ.get("FOREMAN_WORKER_OF") or not claude_pid:
            return None
        d = own_scope()
        unit = _session_unit(d)
        if not unit or idle_now(d) is not False or _state()[1].get("idle_at_start") is False:
            return None
        if not claudes_own(d, claude_pid, proc):
            return None
        how = _set_idle(d, unit, True, timeout=2)  # a hung user manager costs the start 2 s; the file write follows
        if how:
            _store_cpu(idle={"on": True, "unit": unit, "scope": d, "how": how, "at": c.now(), "by": "session start"})
            if spawn and not os.environ.get("FOREMAN_NO_BACKGROUND"):
                # -I: no cwd on sys.path, so a module planted in the user's repo can't shadow the stdlib (T-6343)
                subprocess.Popen([sys.executable, "-I", "-c",
                                  "import os, sys; os.nice(10); sys.path.insert(0, sys.argv[1]); "
                                  "from sampo import cpu; cpu._release_main(*sys.argv[2:])",
                                  os.path.dirname(os.path.dirname(os.path.abspath(__file__))), d, unit, str(claude_pid)],
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 start_new_session=True, cwd=os.sep, env=c.detached_env())
        return how
    except Exception:  # noqa: BLE001 — a priority that isn't set must never cost the session its start
        return None


# T-8475: a rule per app ("sampo cpu when APP PCT") caps every systemd user unit holding Sampo, Claude Code or Codex
# processes at PCT of the machine while a process matching APP runs, and lifts it APP_GRACE_S after the app is gone.
# `sampo cpu watch` is the loop (the sampo-appcap.service user unit that `when` installs); its state is in cpu.json.
APP_TICK_S, APP_GRACE_S, APP_SMALL = 4, 15, 5  # scan interval; the lift's grace; a unit under this many is "small"
_last_sighting = None  # (state path, time) for the watcher in this process only
APP_UNIT = "sampo-appcap.service"
APP_ALSO = ("jeff-serve", "kith-remote")  # T-13226: programs of Sampo's that are not `sampo` itself, capped alike
AGENT_BINARIES = ("codex",)  # T-15522: coding agents by the file they run (claude runs from its versions folder)
APP_STOP = ("sampo-jeff.service",)  # T-13226: units that hold the GPU (jeff: 2.2 GB): stopped while the app runs
SYS_CGROUP = "/sys/fs/cgroup"


def _program(pdir):
    """T-15522: the resolved program of a process (the target of its exe link), "" when it cannot be read. Linux marks
    a program replaced while it runs (an agent's own update) " (deleted)": the mark is not part of its name."""
    try:
        return os.readlink(os.path.join(pdir, "exe")).removesuffix(" (deleted)")
    except OSError:
        return ""


def _is_agent(program):
    """T-15522: a coding agent by its resolved program, so its units are held like Sampo's own. A wrapper named codex
    runs bash, and a process renamed codex keeps its own program, so neither is one; no program is no agent."""
    return os.path.basename(program) in AGENT_BINARIES or "/claude/versions/" in program


def _is_sampo(argv, program=""):
    """A Sampo process by its program and first words only: the sampo or foreman command, `python -m sampo`, a hook
    script, a claude or codex agent (by its resolved program). So `vim ~/foreman/notes.md` is not one."""
    exe = argv[0] if argv else ""
    if os.path.basename(exe) in ("sampo", "foreman") or "/claude/versions/" in exe or _is_agent(program):
        return True
    if re.match(r"python[\d.]*$", os.path.basename(exe)) and len(argv) > 1 and os.path.basename(argv[1]) in (
            "sampo", "foreman"):  # T-13226: `python3 …/plugin/bin/sampo factory agent` (the factory services' form)
        return True
    if any(os.path.basename(a) in APP_ALSO for a in argv[:2]):  # T-13226: Sampo's own companions (the local model
        return True  # server, the cluster dashboard): they eat the same cores the app needs
    return (any(a == "-m" and b == "sampo" for a, b in zip(argv[:5], argv[1:6]))
            or any(a.endswith("/hooks/hook") for a in argv[1:3]))


def _app_state(*, writing=False):
    path, st = _state(writing=writing)
    if writing and "app" in st and not isinstance(st["app"], dict):
        raise c.PolicyError("cannot update invalid app settings in cpu.json")
    app = st.get("app") if isinstance(st.get("app"), dict) else {}
    return path, st, app


class PendingAppQuota(float):
    """The full gate's projected share in cores when a rule matches before the watcher records a cap."""


def app_quota(proc="/proc", root=SYS_CGROUP, cores=None):
    """A verified watcher quota, or a read-only estimate for a full gate about to run in this unit."""
    d = own_scope()
    if not d:
        return None
    active = limit(_read(os.path.join(d, "cpu.max")))
    app = _app_state()[2]
    applied = app.get("applied")
    rec = applied.get(d) if isinstance(applied, dict) else None
    if active and active > 0 and isinstance(rec, dict) and rec.get("quota") == f"{active * 100:g}%":
        return active
    # Do not trust an old sighting or an unrelated cpu.max. Check live matches just as the next tick will.
    rules = app.get("rules")
    if app.get("override") == "unlimited" or not _session_unit(d) or not isinstance(rules, list):
        return None
    valid = [r for r in rules if isinstance(r, dict) and isinstance(r.get("name"), str)
             and isinstance(r.get("match"), str) and r["match"] and type(r.get("pct")) in (int, float)
             and 0 < r["pct"] <= 100]
    if not valid:
        return None
    try:
        pct, units, _ = app_scan(valid, proc, root, pending_suite=d)
    except (OSError, UnicodeError):
        return None
    if pct is None or d not in units:
        return None
    current = _app_state()[2]
    if current.get("override") == "unlimited" or current.get("rules") != rules:
        return None
    return PendingAppQuota(round(split(pct, units, cores)[d] * 100) / 100)


def _save_app(st, app):
    st["app"] = app
    c.write_atomic(_state_path(), json.dumps(st))


def _save_runtime(snapshot):
    """Apply only watcher-owned fields to the latest settings. Return the current override."""
    with _state_lock():
        _, st, app = _app_state(writing=True)
        app.pop("seen", None)  # older watchers checkpointed every sighting
        for k in ("stop_checked", "stopped", "applied", "now", "failed"):
            if k in snapshot:
                app[k] = snapshot[k]
        _save_app(st, app)
        return app.get("override")


def _release_app(app):
    app["applied"] = _lift_all(app.get("applied", {}))
    app["failed"] = {}
    _start_held(app)
    _save_runtime(app)


def _unit_dir(rel, root):
    return os.path.join(root, rel.lstrip("/"))


def _sampo_runner(argv, proc, pid):
    """Recognize Sampo's Python suite without treating another project's run.py or a quoted path as Sampo."""
    if len(argv) < 2 or not re.fullmatch(r"python[\d.]*", os.path.basename(argv[0])):
        return False
    path = os.path.normpath(argv[1])
    if path not in ("plugin/tests/run.py", "tests/run.py") and not path.endswith("/plugin/tests/run.py"):
        return False
    script = os.path.join(proc, pid, "cwd", path)
    return os.path.isfile(script) and os.path.isfile(os.path.join(os.path.dirname(script), "_run_sampo.py"))


def app_scan(rules, proc="/proc", root=SYS_CGROUP, *, pending_suite=None):
    """(pct of the strictest matching rule or None, {unit dir: {"n": Sampo processes, "game": bool}}, [app names]).
    A rule matches a process whose comm or argv[0] contains its match text (case-insensitive). Units are systemd user
    scopes or services (never a slice: that would reach every app the user runs); a unit holding the app is left out."""
    me, hits, units = os.getpid(), [], {}
    if pending_suite:  # account for a future runner before excluding units that also hold the app
        units[pending_suite] = {"n": 1, "game": False, "full_suite": True}
    for pid in os.listdir(proc):
        if not pid.isdigit() or int(pid) == me:
            continue
        comm = (_read(os.path.join(proc, pid, "comm")) or "").strip()
        argv = [a for a in (_read(os.path.join(proc, pid, "cmdline")) or "").split("\0") if a]
        if not comm:
            continue  # gone
        names = {comm.lower(), os.path.basename(argv[0]).lower() if argv else ""}
        rule = next((r for r in rules if any(r["match"].lower() in n for n in names if n)), None)
        cg = next((ln[3:].strip() for ln in (_read(os.path.join(proc, pid, "cgroup")) or "").splitlines()
                   if ln.startswith("0::")), "")
        d = _unit_dir(cg, root) if cg else None
        if rule is not None:
            hits.append(rule)
        suite = rule is None and _sampo_runner(argv, proc, pid)
        sampo = rule is None and (suite or "claude" in names or _is_sampo(argv, _program(os.path.join(proc, pid))))
        if not (rule is not None or sampo) or not d or not _session_unit(d):
            continue
        u = units.setdefault(d, {"n": 0, "game": False})
        if rule is not None:
            u["game"] = True
        else:
            u["n"] += 1
            if suite:  # the full gate may have just one process during discovery
                from sampo import ledger
                if ledger._suite_args(argv[2:]) is not None:
                    u["full_suite"] = True
    for d in [d for d, u in units.items() if u["game"]]:  # the app's own unit is never capped
        del units[d]
    pct = min((float(r["pct"]) for r in hits), default=None)
    return pct, units, sorted({r["name"] for r in hits})


def split(pct, units, cores=None, few=0.25):
    """{unit dir: cores}: pct of the machine's cores shared by the units. A unit with few Sampo processes gets `few`
    cores at most (a quarter beside an app) unless it runs the full gate. The others share the rest. The floor is 5% of a core."""
    if not units:
        return {}
    budget = pct / 100 * (cores or ncores())
    small = [d for d in sorted(units) if units[d]["n"] < APP_SMALL and not units[d].get("full_suite")]
    big = [d for d in sorted(units) if d not in small]
    share = {d: min(few, budget / len(units)) for d in small}
    left = budget - sum(share.values())
    for d in big:
        share[d] = left / len(big)
    return {d: max(0.05, v) for d, v in share.items()}


def _prior(d):
    """The unit's cpu.max ("quota period", or "max") and cpu.idle as they were before the cap: the lift gives back
    exactly that."""
    return {"max": (_read(os.path.join(d, "cpu.max")) or "max 100000").strip(),
            "idle": (_read(os.path.join(d, "cpu.idle")) or "0").strip()}


CPU_TOPOLOGY = "/sys/devices/system/cpu"


def _cpu_ids(text):
    """Linux CPU lists are comma-separated decimal numbers and inclusive ranges."""
    ids = set()
    for span in text.strip().split(","):
        if not re.fullmatch(r"[0-9]{1,5}(-[0-9]{1,5})?", span):
            return set()
        lo, _, hi = span.partition("-")
        if int(hi or lo) < int(lo):
            return set()
        ids.update(range(int(lo), int(hi or lo) + 1))
    return ids


def _upper_threads():
    online = _cpu_ids(_read(os.path.join(CPU_TOPOLOGY, "online")) or "")
    todo, groups = online.copy(), []
    while todo:
        n = min(todo)
        path = os.path.join(CPU_TOPOLOGY, f"cpu{n}", "topology", "thread_siblings_list")
        group = _cpu_ids(_read(path) or "") & online
        if n not in group or not group <= todo:
            return set()
        groups.append(group)
        todo -= group
    return set().union(*groups[(len(groups) + 1) // 2:])


def _pinned_cpus(d, rec, threads):
    # A blank cpuset inherits its parent. Save that distinction for the lift.
    prior = _read(os.path.join(d, "cpuset.cpus"))
    if prior is None or (prior.strip() and not _cpu_ids(prior)):
        return None
    allowed = threads & _cpu_ids(_read(os.path.join(d, "cpuset.cpus.effective")) or "")
    if prior.strip():
        allowed &= _cpu_ids(prior)
    if not allowed:
        return None
    rec["prior"]["cpus"] = prior.strip()
    return ",".join(map(str, sorted(allowed)))


def _set_props(unit, quota, weight, *, cpus=None):
    """systemctl --user set-property --runtime (quota/weight '' resets); True when it took."""
    exe = shutil.which("systemctl")
    if not exe:
        return False
    try:
        cmd = [exe, "--user", "set-property", "--runtime", unit, f"CPUQuota={quota}", f"CPUWeight={weight}"]
        if cpus is not None:
            cmd.append("AllowedCPUs=" + cpus)
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _lift_one(d, rec):
    """Gives the unit back what it had before the cap (its CPUQuota and CPUWeight, idle or default)."""
    if d.endswith(".scope"):
        # A transient scope disappears with its last process. With a visible parent controller
        # there is nothing left to restore. Keep a service's settings even while it is stopped.
        try:
            os.stat(d)
        except FileNotFoundError:
            if os.path.isfile(os.path.join(os.path.dirname(d), "cgroup.controllers")):
                return True
        except OSError:
            pass
    parts = ((rec.get("prior") or {}).get("max") or "max").split()
    quota = f"{int(parts[0]) / int(parts[1]) * 100:g}%" if len(parts) == 2 and parts[0] != "max" else ""
    prior = rec.get("prior") or {}
    return _set_props(os.path.basename(d), quota, "idle" if prior.get("idle") == "1" else "",
                      **({"cpus": prior["cpus"]} if rec.get("pin") else {}))


def _lift_all(applied):
    """Lifts every unit in applied; the ones systemd refused are returned, so the next tick retries them."""
    return {d: rec for d, rec in applied.items() if not _lift_one(d, rec)}


def _unit_cmd(verb, unit):
    """systemctl --user VERB UNIT: True when it exited 0 (is-active: the unit runs)."""
    exe = shutil.which("systemctl")
    if not exe:
        return False
    try:
        return subprocess.run([exe, "--user", verb, unit], capture_output=True, text=True, timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _stop_held(app, active):
    """Only Sampo model units on the fixed list are eligible, including on recovery."""
    wanted = [u for u in APP_STOP if any(u in (rule.get("pause_units", APP_STOP) or ()) for rule in active)]
    checked = app.get("stop_checked")
    if checked is True:
        checked = list(APP_STOP)  # older records used the default for every matching app
    stopped = [u for u in APP_STOP if u in (app.get("stopped") or [])]
    if checked == wanted and all(u in wanted for u in stopped):
        return
    held = [u for u in stopped if u in wanted or not _unit_cmd("start", u)]
    app["stopped"] = held + [u for u in wanted if u not in held and u not in (checked or [])
                             and _unit_cmd("is-active", u) and _unit_cmd("stop", u)]
    app["stop_checked"] = wanted


def _start_held(app):
    """T-13226: the units _stop_held stopped are started again; a start systemd refused is kept for the next lift."""
    app["stopped"] = [u for u in APP_STOP if u in (app.get("stopped") or []) and not _unit_cmd("start", u)]
    app["stop_checked"] = False


def app_tick(now, proc="/proc", root=SYS_CGROUP, cores=None):
    """One pass of the watcher: cap the units while a rule's app runs, lift them GRACE after it's gone or on
    'unlimited'. Returns the {unit: quota} it holds now."""
    global _last_sighting
    path, _, app = _app_state(writing=True)
    applied = app.get("applied") if isinstance(app.get("applied"), dict) else {}
    always, rules = _standing(app), app.get("rules") or []  # T-7437: the cap that holds while no app's rule does
    if app.get("override") == "unlimited":
        if always is None:
            if applied or app.get("stopped") or app.get("stop_checked"):
                _release_app(app)
            return {}
        rules = []  # `sampo cpu when off` lifts the app rules; the standing cap is lifted by its own command
    if not rules and always is None and not applied and not app.get("stopped") and not app.get("stop_checked"):
        return {}  # nothing to cap and nothing to lift: no scan of /proc, no write, every tick
    before = json.dumps(app, sort_keys=True)
    pct, units, names = app_scan(rules, proc, root)
    current = _app_state(writing=True)[2]
    if current != app:
        # A newer rule or override invalidates the scan. The next tick uses the new settings.
        return {d: r.get("quota") for d, r in (current.get("applied") or {}).items()}
    # A restarted watcher with outstanding caps allows one bounded grace
    # interval. Keep the restoration records durable, but not the ticking clock.
    if pct is not None or _last_sighting is None or _last_sighting[0] != path or _last_sighting[1] > now:
        _last_sighting = path, now
    if pct is not None:
        active = [rule for rule in app["rules"] if rule["name"] in names]
        _stop_held(app, active)
    elif (applied and (always is None or (app.get("now") or {}).get("apps")) or app.get("stopped")) \
            and now - _last_sighting[1] < APP_GRACE_S:
        return {d: r.get("quota") for d, r in applied.items()}
    else:
        if app.get("stopped") or app.get("stop_checked"):
            _start_held(app)
    want = split(pct, units, cores) if pct is not None else split(always, units, cores, few=1.0) if always is not None else {}
    pin = pct is not None and any(r.get("pin") == "auto" for r in active)
    threads = None
    failed = {d: f for d, f in (app.get("failed") or {}).items() if d in want}
    for d in [d for d in applied if d not in want]:
        if _lift_one(d, applied[d]):  # a lift systemd refused stays in applied: the next tick retries it
            del applied[d]
    for d in sorted(want):
        quota = f"{round(want[d] * 100)}%"
        rec = applied.get(d) or {"prior": _uncapped(d)}
        # beside a running app Sampo's units also run idle; a standing cap leaves their priority as it was
        weight = "idle" if pct is not None or rec["prior"].get("idle") == "1" else ""
        mask = None
        if pin:
            mask = rec.get("pin")
            if not mask:
                if threads is None:
                    threads = _upper_threads()
                mask = _pinned_cpus(d, rec, threads)
        if rec.get("quota") != quota or rec.get("pin") != mask or rec.get("weight", "idle") != weight:
            refusal = failed.get(d, {})
            count = refusal.get("count", 0) if refusal.get("quota") == quota and refusal.get("pin") == mask else 0
            if count >= 3 or (count and now < refusal["retry"]):
                continue
            props = {"cpus": mask or rec["prior"]["cpus"]} if mask or rec.get("pin") else {}
            if not _set_props(os.path.basename(d), quota, weight, **props):
                failed[d] = dict(quota=quota, pin=mask, count=count + 1, retry=now + APP_TICK_S * 2 ** count)
                continue  # leave any prior successful cap and its restore record intact
            if mask:
                rec["pin"] = mask
            else:
                rec.pop("pin", None)
            rec["quota"] = quota
            rec.pop("weight", None)
            if not weight:
                rec["weight"] = weight
        failed.pop(d, None)
        applied[d] = rec
    app["failed"] = failed
    app["applied"] = applied
    app["now"] = {"apps": names, "pct": always if pct is None else pct, "units": len(units)}
    if pin:
        app["now"]["unpinned"] = sum(not applied.get(d, {}).get("pin") for d in want)
    if json.dumps(app, sort_keys=True) != before:  # a durable write (fsync) only when something changed
        if _save_runtime(app) == "unlimited" and always is None:  # an off command during systemctl wins too
            _release_app(app)
            return {}
    return {d: r.get("quota") for d, r in applied.items()}


def watch(proc="/proc", root=SYS_CGROUP, ticks=None, sleep=time.sleep, clock=time.time):
    """The loop: app_tick every APP_TICK_S; SIGTERM (a stop) lifts every cap before it exits."""
    import signal

    stopping = False

    def stop(*_):
        # Finish recording an in-flight systemctl result before restoring it.
        nonlocal stopping
        stopping = True

    previous = signal.signal(signal.SIGTERM, stop)
    n = 0
    try:
        while not stopping and (ticks is None or n < ticks):
            app_tick(clock(), proc, root)
            if not stopping:
                sleep(APP_TICK_S)
            n += 1
    finally:
        try:
            _release_app(_app_state(writing=True)[2])
        finally:
            signal.signal(signal.SIGTERM, previous)


def _unit_value(v):
    """v inside a quoted systemd Environment= assignment: a newline would start a new directive, so it is refused; a
    quote, a backslash or a % (a specifier) is escaped."""
    if any(ch in v for ch in "\r\n\0"):
        raise c.PolicyError("sampo cpu when: the state folder path has a line break, which a systemd unit cannot hold")
    return v.replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%")


def _install_watch():
    """Writes the sampo-appcap.service user unit (it runs `sampo cpu watch`) and starts it. The rule is saved either way;
    without systemctl --user nothing is capped and the error says so."""
    exe, ctl = shutil.which("sampo"), shutil.which("systemctl")
    if not exe or not ctl:
        raise c.PolicyError("sampo cpu when needs the sampo command and systemctl --user to run its watcher; the rule is "
                            "saved, not active")
    # systemd's user manager loads units from $XDG_CONFIG_HOME/systemd/user, else ~/.config/systemd/user
    unit_dir = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config"),
                            "systemd", "user")
    os.makedirs(unit_dir, exist_ok=True)
    path = os.path.join(unit_dir, APP_UNIT)
    # the watcher reads and writes the same state folder the rule was saved in (FOREMAN_STATE/FOREMAN_HOME)
    env = "".join(f'Environment="{k}={_unit_value(os.environ[k])}"\n' for k in ("FOREMAN_STATE", "FOREMAN_HOME")
                  if os.environ.get(k))
    # A unit runs without the login shell. Supply the launcher directory and standard interpreter paths.
    search = os.path.dirname(os.path.abspath(exe)) + ":/usr/local/bin:/usr/bin:/bin"
    env += f'Environment="PATH={_unit_value(search)}"\n'
    exe = '"' + _unit_value(os.path.abspath(exe)) + '"'
    c.write_atomic(path, "[Unit]\nDescription=Sampo: cap Sampo's CPU while a named app runs (sampo cpu when)\n"
                         f"[Service]\nExecStart={exe} cpu watch\n{env}Restart=on-failure\n"
                         "[Install]\nWantedBy=default.target\n")
    for args in (["daemon-reload"], ["enable", "--now", APP_UNIT]):
        r = subprocess.run([ctl, "--user", *args], capture_output=True, text=True, timeout=30)
        if r.returncode:
            raise c.PolicyError(f"systemctl --user {' '.join(args)} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return path


def when(value, pct, out, *, pause_unit=None, pin=None):
    """T-8475: `sampo cpu when` lists the rules; `when APP PCT` sets one (installs the watcher); `when off` lifts every
    cap now and keeps them lifted; `when on` lets the rules cap again."""
    _, st, app = _app_state()
    rules = [r for r in app.get("rules") or [] if isinstance(r, dict) and r.get("name") and r.get("match")]
    if value in (None, "list"):
        text = "; ".join(f"{r['name']} {r['pct']:g}%" for r in rules) or "no rules"
        if app.get("override") == "unlimited":
            text += "; unlimited (lifted until sampo cpu when on)"
        failed = app.get("failed") or {}
        if failed:
            text += f" ({len(failed)} failed cap updates. Check systemd and run sampo cpu when off then on to retry)"
        return out({"rules": rules, "override": app.get("override"), "active": app.get("now"), "failed": failed}, text)
    if value in ("off", "on"):
        with _state_lock():
            _, st, app = _app_state(writing=True)
            app["override"] = "unlimited" if value == "off" else None
            _save_app(st, app)
        if value == "off":
            _release_app(app)
            stays = _standing(app)
            return out({"override": "unlimited"}, "cpu: unlimited — every cap lifted now, kept lifted until sampo cpu when on" if stays is None
                       else f"cpu: the app rules are off until sampo cpu when on; the cap of {stays:g}% stays (sampo cpu cap off lifts it)")
        return out({"override": None}, "cpu: rules back on")
    if pct is None:
        raise c.PolicyError("sampo cpu when APP PCT (for example: sampo cpu when \"Rocket League\" 40)")
    try:
        p = float(pct)
    except ValueError:
        p = 0
    if not 0 < p <= 100:
        raise c.PolicyError(f"sampo cpu when {value} needs a percent of the machine above 0 and at most 100")
    match = re.sub(r"\s+", "", value)
    if not match:
        raise c.PolicyError("sampo cpu when needs an app name with letters in it, not only spaces")
    rule = {"name": value, "match": match, "pct": p}
    if pin is not None:
        rule["pin"] = pin
    if pause_unit is not None:
        if pause_unit not in (*APP_STOP, "none"):
            raise c.PolicyError("choose a Sampo model unit or none")
        rule["pause_units"] = [] if pause_unit == "none" else [pause_unit]
    with _state_lock():
        _, st, app = _app_state(writing=True)
        existing = [r for r in app.get("rules") or [] if isinstance(r, dict)]
        for old in existing:
            if old.get("name") == value:
                for option in ("pause_units", "pin"):
                    if option in old:
                        rule.setdefault(option, old[option])
        app["rules"] = [r for r in existing if r.get("name") != value] + [rule]
        _save_app(st, app)
    where = _install_watch()
    return out({"rule": rule, "watcher": where}, f"cpu: {value} caps Sampo at {p:g}% of the machine while it runs "
                                                 f"(watcher {APP_UNIT}; lifted {APP_GRACE_S} s after it exits)")


MACHINE_TELL = ("the machine's load is over its bar: new lanes wait (start_strain, the idle start and the land start), "
                "and Sampo's running lanes drop to nice 19 (they stay there until they finish: only root can raise a "
                "process's nice back)")


def nice0_load(sample=True):
    """T-4122 review: (the host's load at nice 0, CPUs), or None when unreadable: the 1-minute load times the share of it
    that is work at nice 0 (core._strain_share, the weight the lane gates read), so the lanes this pass reniced to 19 stop
    counting and the episode can end. With no share the whole load stands."""
    got = c.host_load()
    if not got:
        return None
    load, cpus = got
    try:
        fake = dict(kv.split("=", 1) for kv in os.environ.get("FOREMAN_HOST", "").split(",") if "=" in kv)
        share = c._strain_share(fake, sample)
    except (OSError, ValueError, StopIteration, KeyError):
        share = None
    if share is not None and 0 <= share[0] <= 1:
        load *= share[0]
    return load, cpus


def machine_load(load=None, cpus=None, lanes=None, setnice=None, told=None):
    """T-4122: the desktop's load (the whole host, not this session's cgroup) against its bar (core.LOAD_BAR per CPU).
    Read at nice 0 (nice0_load) when no `load` is given: load of work already at nice 19 does not keep the episode open.
    Over the bar: each Sampo-started lane in `lanes` ({task id: pid}) drops to nice 19, and the user is told once per
    episode (`told` is the last episode's note, kept by the caller; it clears once the load is back under). Back under:
    the same lanes go back to nice 0 (T-4122 review: a lowering fails for an unprivileged process, and that is swallowed).
    Returns {over, nice: [pids reniced], restored: [pids], tell: bool, told}, with the load and cpus it judged, or
    unreadable: True when there was none to judge. Only Sampo's lanes are reniced, never the user's own processes."""
    if load is None or cpus is None:
        got = nice0_load()
        if not got:  # unreadable: the load never blocks, as host_strain never does
            return {"over": False, "nice": [], "restored": [], "tell": False, "told": None, "unreadable": True}
        load, cpus = got
    over = load > c.LOAD_BAR * cpus
    out = {"over": over, "load": load, "cpus": cpus, "nice": [], "restored": [], "tell": False,
           "told": told if over else None}
    if setnice is None:
        setnice = lambda pid, n: os.setpriority(os.PRIO_PROCESS, pid, n)  # noqa: E731
    for _tid, pid in sorted((lanes or {}).items()):
        try:
            setnice(int(pid), 19 if over else 0)
            out["nice" if over else "restored"].append(int(pid))
        except (OSError, ValueError, TypeError):  # a lane that already ended is nothing to renice
            continue
    if over and not told:
        out["tell"], out["told"] = True, MACHINE_TELL
    return out


def machine_lanes(briefs, alive):
    """T-4122 review: {task id: pid} of the lanes Sampo started: an open brief with its lane folder and a builder_proc
    the bus reads as alive (`alive(rec)` == "alive"). An Agent-tool builder records the lead session as builder_proc and
    has no lane, so the user's own session is never reniced."""
    out = {}
    for b in briefs:
        rec = b.meta.get("builder_proc")  # host|ns|pid|start: the bus's record of the builder's session
        if rec and b.meta.get("lane") and b.status not in c.CLOSED and alive(rec) == "alive":
            out[b.id] = int(str(rec).split("|", 3)[2])
    return out


SPIKE_STALE_S = 9000  # T-13182: two and a half hourly ticks: a `logged` flag no tick or run has rewritten since is an old spike's


EPISODE = "machine_load.json"  # under p.dir, named at each write so test_private_sink_inventory can place it


def _load_episode(p):
    """(path, {told, logged}) of machine_load.json; logged is False once the file is older than SPIKE_STALE_S."""
    path = os.path.join(p.dir, EPISODE)
    try:
        with open(path) as f:
            got = json.load(f)
            fresh = time.time() - os.fstat(f.fileno()).st_mtime < SPIKE_STALE_S
        return path, {"told": got.get("told"), "logged": bool(got.get("logged")) and fresh}
    except (OSError, ValueError, AttributeError):
        return path, {"told": None, "logged": False}


def spike_logged(p):
    """T-13182: whether this load spike has its line in the run log, by the night tick or by a run."""
    return _load_episode(p)[1]["logged"]


def mark_spike(p, logged):
    """T-13182: a run says it logged this spike, or that it saw the load clear; who was told is kept."""
    got = _load_episode(p)[1]
    if got["logged"] != logged:
        c.write_atomic(os.path.join(p.dir, EPISODE), json.dumps({"told": got["told"], "logged": logged}))


def machine_tick(p):
    """T-4122: the night tick's pass over machine_load: the lanes Sampo started (machine_lanes) drop to 19 while the host
    is over its bar, and the user is told once per episode (machine_load.json keeps the episode)."""
    from sampo import bus
    prev = _load_episode(p)[1]
    pids = machine_lanes(c.load_briefs(p), bus.proc_state)
    got = machine_load(lanes=pids, told=prev["told"])
    if got.get("unreadable"):  # T-13182: no sample neither ends the spike nor tells it again
        return None
    logged = prev["logged"]
    slug = getattr(p, "slug", None)  # no slug, no run log to write to
    if got["over"] and not logged and slug:  # T-13182: one report-only line per spike in the run log; serve skips it then
        try:
            c.append_line(os.path.join(c.state_dir(), "logs", f"run-{slug}.log"),
                          f"{c.now()} overload report-only (night tick) load={got['load']:.2f} cpus={got['cpus']} "
                          f"bar={c.LOAD_BAR * got['cpus']:.2f}", nofollow=True)
            logged = True
        except OSError:
            pass  # a log that can't be written is not a reason to fail the tick; the next tick tries again
    c.write_atomic(os.path.join(p.dir, EPISODE), json.dumps({"told": got["told"], "logged": logged if got["over"] else False}))
    return got if got["over"] else None


def lifted(proc="/proc", root=SYS_CGROUP):
    """T-8495: every CPU cap in force on Sampo's units, read only. {"lifted": bool, "caps": [{unit, scope, what, lift}],
    "notes": [...]}. A cap is a non-max cpu.max on the session scope or a user unit holding Sampo, Claude or Codex
    processes (app_scan's finder), a cap the app watcher applied (state/cpu.json app.applied), or a `sampo cpu cap` record
    whose scope still exists; a unit that is gone caps nothing. Idle priority (cpu.idle) is a note, never a cap."""
    _, st, app = _app_state()
    d0 = scope()
    applied = app.get("applied") if isinstance(app.get("applied"), dict) else {}
    rec = st.get("cap") if isinstance(st.get("cap"), dict) else {}
    recorded = rec.get("scope") if isinstance(rec.get("scope"), str) and os.path.isdir(rec["scope"]) else None
    standing = _standing(app) is not None and not (app.get("now") or {}).get("apps")  # T-7437: which command holds the units now
    try:
        found = app_scan([], proc, root)[1]
    except OSError:  # no /proc to scan (not Linux): the session scope and the records are still read
        found = {}
    caps = []
    scopes = {x for x in (d0, recorded, *applied, *found) if x and os.path.isdir(x)}
    # T-7766: a session or pipeline job with an unlimited leaf still shares the
    # quota of every parent slice. Never suggest removing a shared quota here.
    boundary = os.path.realpath(root)
    parents = set()
    for path in scopes:
        d = os.path.realpath(path)
        while d != boundary and os.path.commonpath((d, boundary)) == boundary:
            d = os.path.dirname(d)
            if d in parents:
                break
            parents.add(d)
    for d in sorted(scopes | parents):
        text = (_read(os.path.join(d, "cpu.max")) or "").strip()
        why = []
        if limit(text):
            inherited = "inherited " if d not in scopes else ""
            why.append(f"{inherited}cpu.max {text} ({limit(text):g} cores)")
        if d in applied:
            why.append(f"app cap {(applied[d] or {}).get('quota') or '?'} applied by {'sampo cpu cap' if standing else 'sampo cpu when'}")
        if d == recorded:
            why.append(f"sampo cpu cap {rec.get('pct')} recorded {rec.get('at') or ''}".strip())
        if not why:
            continue
        unit = os.path.basename(d)
        lift = ("review the parent slice with its owner" if d not in scopes else
                "sampo cpu when off" if d in applied and not standing else "sampo cpu cap off" if d in (d0, recorded) or d in applied else
                f"systemctl --user set-property --runtime {unit} CPUQuota=")
        caps.append({"unit": unit, "scope": d, "what": "; ".join(why), "lift": lift})
    notes = []
    if d0 and idle_now(d0):
        notes.append(f"{os.path.basename(d0)} is at idle priority (cpu.idle 1): a priority, not a cap; the user's own "
                     f"programs get the CPU first and Sampo every cycle they leave")
    rules = [r for r in app.get("rules") or [] if isinstance(r, dict) and r.get("name")]
    if rules:
        notes.append("sampo cpu when rules: " + "; ".join(f"{r['name']} {r.get('pct')}%" for r in rules)
                     + (" (lifted: sampo cpu when on lets them cap again)" if app.get("override") == "unlimited" else
                        " (they cap only while the app runs; sampo cpu when off keeps them lifted)"))
    return {"lifted": not caps, "caps": caps, "notes": notes}


def cmd_cpu(args):
    from sampo import cli
    pause = getattr(args, "pause_unit", None)
    pin = getattr(args, "pin", None)
    if (pause or pin) and (args.action != "when" or args.value in (None, "on", "off", "list")):
        raise c.PolicyError("--pause-unit and --pin need sampo cpu when APP PCT")
    if args.action == "forecast":
        from sampo import cpuforecast
        return cpuforecast.report(args)
    if args.action == "lifted":
        got = lifted()
        lines = ["cpu: no CPU cap in force (Sampo may use every core the user's programs leave)" if got["lifted"] else
                 f"cpu: {len(got['caps'])} CPU cap(s) in force:"]
        lines += [f"  {k['unit']}: {k['what']}; lift: {k['lift']}" for k in got["caps"]]
        lines += [f"note: {n}" for n in got["notes"]]
        cli.out(args, got, "\n".join(lines))
        return 0 if got["lifted"] else 1
    if args.action == "when":
        return when(args.value, getattr(args, "pct", None), lambda data, text: cli.out(args, data, text), pause_unit=pause, pin=pin)
    if args.action == "watch":
        watch()
        return 0
    if args.action == "goal":
        p = cli.resolve(args)
        if args.value is None:
            return cli.out(args, {"goal_pct": goal(p)}, f"goal: {goal(p):g}% of the machine")
        c.update_meta(p, cpu_goal=_pct(args.value, "goal"))
        return cli.out(args, {"goal_pct": goal(p)}, f"goal: {goal(p):g}% of the machine's {ncores()} cores")
    if args.action == "cap":
        if args.value is None:
            raise cli.UsageError("sampo cpu cap PCT (a percent of the machine) or sampo cpu cap off")
        rec = cap(None if args.value == "off" else _pct(args.value, "cap"))
        text = "cap: off"
        if rec and rec.get("unwatched"):
            text = (f"cap: {rec['pct']:g}% of the machine on {rec['unit']} alone (CPUQuota={rec['quota']}); Sampo's other units "
                    f"are not capped, the watcher did not start: {rec['unwatched']}")
        elif rec:
            text = (f"cap: {rec['pct']:g}% of the machine for all of Sampo's units together (sessions, builders, live page, "
                    f"services), until sampo cpu cap off; a rule of sampo cpu when goes before it while its app runs")
        return cli.out(args, {"cap": rec}, text)
    if args.action == "idle":
        if args.value not in ("on", "off"):
            raise cli.UsageError("sampo cpu idle on (the user's own programs get the CPU first) or sampo cpu idle off")
        rec = idle(args.value == "on")
        return cli.out(args, {"idle": rec}, (
            f"priority: idle on {rec['unit']} ({rec['how']}): the user's own programs get the CPU they ask for first, "
            f"this session every cycle they leave; later sessions start idle too" if rec["on"] else
            f"priority: normal on {rec['unit']} ({rec['how']}); later sessions start at normal priority too"))
    d = scope()
    got = sample(d, max(0.0, args.window)) if d else None
    if got is None:
        raise c.PolicyError(f"sampo cpu reads cgroup v2 CPU accounting, which this session hasn't "
                            f"({d or 'no /proc/self/cgroup'}): Linux with a systemd session only")
    try:
        p = cli.resolve(args, create=False)
        g, trend = goal(p), suite_trend(os.path.join(p.dir, "test-cpu.json"))
    except Exception:  # noqa: BLE001 — outside a project the default goal
        g, trend = GOAL, []
    cpu_max = (_read(os.path.join(d, "cpu.max")) or "").strip()
    rec = _state()[1].get("cap")
    rec = rec if isinstance(rec, dict) and rec.get("scope") == d else None
    idle_on = idle_now(d)
    data = dict(got, scope=d, machine_cores=ncores(), goal_pct=g, cpu_max=cpu_max, limit_cores=limit(cpu_max), cap=rec,
                idle=idle_on, tests_trend=[{"day": k, "cpu_s": v} for k, v in trend])
    lines = [f"{os.path.basename(d)}: " + (
        f"{got['cores']:.2f} cores, {got['pct']:.1f}% of the machine's {ncores()} over {got['secs']:.1f} s "
        f"({'over' if got['pct'] > g else 'within'} the {g:g}% goal)" if got["cores"] is not None
        else "not measured (--window 0)")]
    lines.append("limit: " + (f"{limit(cpu_max):g} cores (cpu.max {cpu_max})" if limit(cpu_max) else "none (cpu.max max)")
                 + (f", set by sampo cpu cap {rec['pct']:g} at {rec['at']}" if rec else ""))
    how = _state()[1].get("idle")
    how = how if isinstance(how, dict) and how.get("scope") == d and how.get("on") == idle_on else None
    if idle_on is not None:
        lines.append(("priority: idle (cpu.idle 1): the user's own programs get the CPU first" if idle_on else
                      "priority: normal (cpu.idle 0): sampo cpu idle on gives the user's own programs the CPU first")
                     + (f"; set by {how.get('by') or 'sampo cpu idle'} at {how['at']} ({how['how']})" if how else ""))
    data["slot_holders"] = []
    try:
        pool = cli._run_timing()
        count = pool.slot_count()
        if count and pool.fcntl and (folder := pool._slot_folder()):
            for row in pool.slot_holders(folder, min(count, 1024), details=True).values():
                row["cwd"] = c.plain(c.redact(row["cwd"]))
                data["slot_holders"].append(row)
                lines.append(f"slot {row['slot']}  pid {row['pid']}  {row['kind']}  {row['cwd'] or 'cwd unavailable'}")
    except (OSError, ImportError, AttributeError):
        data["slot_holders"] = None
        lines.append("test slot information unavailable")
    rows = list(got["kinds"].items()) + ([("short-lived (unsampled)", got["unsampled"])] if got["unsampled"] else [])
    lines += [f"  {k:<24} {v:5.2f} cores" for k, v in rows]
    if trend:  # T-3757: a cost that creeps in under the train's margins shows here day by day
        lines.append(f"test suite: about {trend[-1][1]:,.0f} CPU s a full run ("
                     + " · ".join(f"{k[5:]} {v:,.0f}" for k, v in trend) + ")")
    return cli.out(args, data, "\n".join(lines))


if __name__ == "__main__" and sys.argv[1:2] == ["--lane-child"] and len(sys.argv) > 2:
    _exec_lane(sys.argv[2:])
