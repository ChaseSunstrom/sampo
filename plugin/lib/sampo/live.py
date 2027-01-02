"""T-2998: sampo watch --web: everything Sampo is doing, as a read-only page on 127.0.0.1 (T-2997).

The server is settingsserve's: the one-time token swapped for an HttpOnly SameSite=Strict cookie, the Host check against
DNS rebinding, a CSP with nonces (its Handler, subclassed, not copied). Its one write is POST /api/act (T-3026, below); it never stops on idle:
it runs until Ctrl-C or SIGTERM. Its URL is written to the project's state (live.url, mode 0600); a spent token is
replaced at once, so `sampo watch --web --url` always prints a URL that still works.

GET /            the page: plugin/web/live/index.html (its __NONCE__ becomes the CSP nonce), or a placeholder
GET /static/NAME a file of plugin/web/live/ (live.css, live.js)
GET /api/panel   a kit SVG by key, scheme and current snapshot hash
GET /api/state   one snapshot (the contract: research live-schema)
GET /api/stream  Server-Sent Events: a `state` event with the snapshot every STREAM_S (2 s); a new stream gets the last frame
                 at once, marked `"stale": true` while a fresh one is held (T-5549)
POST /api/act    {action, project?, session?, text?, confirmed?}: one of ACTIONS as a sampo child process (or a bus note); needs
                 Content-Type application/json, the server's own Origin and an X-Sampo-Nonce minted for a page load

Each collector is cheap (no model call, nothing beyond 127.0.0.1: Ollama's /api/ps, the Jeff server's /v1/models,
nvidia-smi, /proc) and fails soft: its field is empty, never a 500. The whole snapshot is cached CACHE_S seconds, so any
number of pages cost one build; a stream's frames come from one builder thread per view, rebuilt only when the input
stamp moved (or FRAME_MAX_S passed), and kept on disk for the next run (T-5549).
Model calls come from what the code already logs: the ledger's cards_grow, moons_grow,
moons_funnel, run_session, genesis_confirm and genesis_review events (each names its models) and state/spend.jsonl."""
import calendar
import contextlib
from contextvars import ContextVar
import fcntl
import hmac
import itertools
import json
import math
import os
import re
import secrets
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request

from sampo import core as c
from sampo import jobprog, jobsreg, killsafe, pulse, settingsserve

WEB = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "web", "live"))
CACHE_S = 2.5  # T-5549: above STREAM_S, so /api/state's one-off build is never older than a stream tick's
SLOW_S = 30  # the stats read whole card and moon files
NATIVE_S = 600  # the dollars-per-lane trend reads 3 weeks of transcripts and the trunk's log (T-6060)
STREAM_S = 2  # a stream's frame every STREAM_S seconds; one build per view serves every stream of it
FRAME_MAX_S = 30  # T-5549: a frame whose input stamp is unchanged is still rebuilt this often (git and GPU are not stamped)
KEEP_S = 30  # T-5549: the last frame is kept on disk at most this often
KEPT_MAX = 8 << 20  # T-5549: a kept frame larger than this is not read
STATIC_MAX = 4 << 20  # T-3015: a /static file over this is refused (413), never sent cut short
ALL_S = 10  # T-3730: the All view refreshes each other project's slice this often
STREAMS_MAX = 8  # open streams at once: a thread each
FLOW_S, CALL_S = 60, 300
NET_TIMEOUT = 1.0
TAIL_B = 1 << 20  # jeff-train's events: the last megabyte holds the steps and, usually, the latest start
OLLAMA = "http://127.0.0.1:11434/api/ps"  # T-10597: the jeff decider's port 8766 is no longer polled (its service is stopped)
TYPES = {".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".png": "image/png",
         ".json": "application/json", ".woff2": "font/woff2", ".html": "text/html"}
JOBS = ((r"(?:moons|genesis moonshot) funnel", "funnel"), (r"(?:playbooks small|moons|genesis moonshot) grow", "grow"),
        (r"(?:exam|louhi) run|(?:genesis|rune) exam", "exam"), (r"(?:exam|louhi) models", "bench"),
        (r"\bcheck\b", "check"))  # T-3044: each loop by its verb and its old name (louhi, rune, moons)
FLOW_OF = {"cards_grow": ("card grow", "write"), "moons_grow": ("moon grow", "write"),
           "cards_author": ("calling cards", "write"),  # T-5642: the calling-card authoring run
           "moons_funnel": ("moon funnel", "judge"), "run_session": ("session run", "act"),
           "genesis_confirm": ("genesis", "review"), "genesis_review": ("genesis", "review")}
CALL_KINDS = ((r"grow|card|write", "write"), (r"funnel|judge|moon", "judge"), (r"embed", "embed"), (r"train", "train"),
              (r"plan", "plan"), (r"review|audit", "review"))  # T-3014: the calling verb's spark colour; else act
_CACHE, _LOCK = {}, threading.Lock()
CACHE_MAX = 256  # T-3946: the most keys _CACHE keeps; past it the longest-written go (a key is cheap to recompute)
_STALE = {}  # T-4071: key -> the one thread refreshing it


def _evict():
    """T-3946: the cache's bound. The caller holds _LOCK; the keys written longest ago go first, and a key a refresh
    thread is rebuilding (_STALE) stays."""
    over = len(_CACHE) - CACHE_MAX
    if over > 0:
        for k in sorted((k for k in _CACHE if k not in _STALE), key=lambda k: _CACHE[k][0])[:over]:
            del _CACHE[k]


def _cached(key, ttl, fn, *, stamp=None, fresh=False):
    with _LOCK:
        hit = _CACHE.get(key)
        if not fresh and hit and time.monotonic() - hit[0] < ttl and hit[2:] == (stamp,):
            return hit[1]
    val = fn()
    with _LOCK:
        _CACHE[key] = (time.monotonic(), val, stamp)
        _evict()
    return val


def _stale(key, ttl, fn, empty):
    """T-4071: the last value at once (`empty` before the first), refreshed by one background thread once older than
    ttl: a reader never waits on a slow fn, and readers arriving together never each run it."""
    with _LOCK:
        hit = _CACHE.get(key)
        if (not hit or time.monotonic() - hit[0] >= ttl) and key not in _STALE:
            def run():
                try:
                    val = fn()
                except Exception:  # an optional collector: keep what the page had, retry after ttl
                    val = hit[1] if hit else empty
                with _LOCK:
                    _CACHE[key] = (time.monotonic(), val)
                    _STALE.pop(key, None)
                    _evict()
            _STALE[key] = threading.Thread(target=run, daemon=True, name="live-stale")
            _STALE[key].start()
    return hit[1] if hit else empty


def _get_json(url):
    """The JSON at a loopback URL, None when it is down or isn't JSON."""
    try:
        with urllib.request.urlopen(url, timeout=NET_TIMEOUT) as r:  # nosec: a constant 127.0.0.1 URL
            return json.loads(r.read(1 << 20))
    except (OSError, ValueError, RecursionError):
        return None


def _smi():
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.used,memory.total,utilization.gpu",
                            "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=2)
    except (OSError, subprocess.SubprocessError):
        return ""
    return r.stdout if r.returncode == 0 else ""


PROC = "/proc"  # T-15067: the process table's root; a host without it (macOS) is asked through ps and lsof


def _ps(*argv):
    """T-15067: the lines ps prints, for a host with no /proc; [] when it can't say."""
    try:
        got = subprocess.run(["ps", *argv], capture_output=True, text=True, errors="replace", timeout=5)
    except (OSError, subprocess.SubprocessError):
        return []
    return got.stdout.splitlines()


def _ps_procs():
    """[(pid, command line)] of every process ps lists but this one."""
    rows = (line.strip().partition(" ") for line in _ps("-axww", "-o", "pid=,args="))
    return [(int(n), args.strip()) for n, _, args in rows if n.isdecimal() and int(n) != os.getpid()]


def _procs():
    """[(pid, command line)] of every process /proc lists, or ps where there is none (T-15067: an empty list on a Mac hid
    every job, and _progress_files removed the running jobs' files)."""
    out = []
    try:
        names = os.listdir(PROC)
    except OSError:
        return [(n, args[:4096]) for n, args in _ps_procs()]
    for n in names:
        if n.isdigit() and int(n) != os.getpid():
            try:
                with open(f"{PROC}/{n}/cmdline", "rb") as f:
                    out.append((int(n), f.read(4096).replace(b"\0", b" ").decode("utf-8", "replace").strip()))
            except OSError:
                continue
    return out


# ---------------------------------------------------------------- collectors: each takes the project, returns its field

BRIEFS_S = 25  # T-6013: the parsed briefs are kept this long while no brief file moved; under FRAME_MAX_S
_BRIEFS = {}  # project dir -> (the tasks folder's listing, monotonic time, the briefs)


_FRAME_BRIEFS = ContextVar("live_frame_briefs", default=None)


def _briefs(p):
    # All synchronous collectors see one consistent parse. Do not share it with a concurrent request.
    frame = _FRAME_BRIEFS.get()
    if frame is None:
        return _read_briefs(p)
    if p.dir not in frame:
        frame[p.dir] = _read_briefs(p)
    return frame[p.dir]


def _tasks_listing(p):
    """The tasks folder's listing, read once per frame build: the briefs and the Board both key on it (T-3811 shared it per
    frame; T-6740's Board key read it a second time). Outside a frame it is read on each call."""
    frame = _FRAME_BRIEFS.get()
    if frame is None:
        return _listing(os.path.join(p.dir, "tasks"))
    k = ("listing", p.dir)
    if k not in frame:
        frame[k] = _listing(os.path.join(p.dir, "tasks"))
    return frame[k]


def _read_briefs(p):
    """The project's briefs. T-6013: a build re-parsed them every tick; they are now kept while the tasks folder's listing
    (each brief's name, mtime and size) is the one they were read under, for at most BRIEFS_S seconds. Only the parse is
    kept: every collector still reads its own live inputs (the autonomy, git, the clock, processes) on each build, so
    nothing it derives is stale."""
    now = time.monotonic()
    try:
        key = _tasks_listing(p)
    except Exception:
        key = None
    with _LOCK:
        hit = _BRIEFS.get(p.dir)
    if key is not None and hit and hit[0] == key and now - hit[1] < BRIEFS_S:
        return hit[2]
    got = c.load_briefs(p)
    if key is not None:
        with _LOCK:
            _BRIEFS[p.dir] = (key, now, got)
    return got


def project(p):
    meta = c.read_meta(p)
    return {"slug": p.slug, "drive": bool(meta.get("drive", True)), "autonomy": c.effective_autonomy(p, meta)}


def focus(p):
    b = c.active_brief(_briefs(p), p.lane)
    if not b:
        return None
    steps = b.steps()
    return {"id": b.id, "title": b.title, "step": f"{sum(s.done for s in steps)}/{len(steps)}",
            "stage": c.stage(b, c.effective_autonomy(p), root=p.root)}


def queue(p):
    open_, a = sorted((b for b in _briefs(p) if b.status in c.RUNNABLE), key=c._key)[:12], c.effective_autonomy(p)
    return [{"id": b.id, "title": b.title, "type": b.type, "tier": b.tier, "status": b.status,
             "step": f"{sum(s.done for s in b.steps())}/{len(b.steps())}", "stage": c.stage(b, a, root=p.root)} for b in open_]  # T-3044


def _closed_today(p):
    from sampo import outcomes
    today = c.now()[:10]
    done = [b for b in _briefs(p) if b.status == "done" and str(b.meta.get("updated") or "").startswith(today)]
    rows = sorted(({"id": b.id, "title": b.title, "at": outcomes.done_at(b)} for b in done), key=lambda r: r["at"], reverse=True)
    return [r for r in rows if r["at"].startswith(today)]


def closed_today(p):
    return _closed_today(p)[:30]


def lanes(p, *, for_report=False):
    """The Board shows every wait flag. A Factory report uses it only to count lanes at work."""
    from sampo import lanes as lanes_mod
    out, briefs, candidates = [], _briefs(p), []
    auto = None
    for b in briefs:
        if b.status in c.CLOSED or not b.meta.get("lane"):
            continue
        steps = b.steps()
        wait = bool(b.meta.get("builder_returned")) or lanes_mod._stop(b)[0] == "merged"
        if auto is None:  # T-6013: read once per build: it loads meta.json and the risk budget, and a build has 100+ lanes
            auto = c.effective_autonomy(p)
        stage = c.stage(b, auto, root=p.root)
        if for_report and not wait and stage in AT_WORK:
            candidates.append(b)
        out.append({"task": b.id, "waiting": wait, "title": b.title, "model": b.meta.get("builder_model"), "since": b.meta.get("updated"),
                    "step": f"{sum(s.done for s in steps)}/{len(steps)}", "stage": stage})
        if for_report and b.meta.get("lane"):  # T-10619: the lane's tip, read from its files (no git child process)
            out[-1]["head"] = c._git_head(b.meta["lane"])
        if for_report and b.status == "blocked":  # T-12761: the Factory's Pipeline page says why a lane is held
            from sampo import blocked
            out[-1]["why"] = _cut(blocked.last_block(b)[1], 300) or None
    # T-12600: a scoped read keeps a partial lane list out of the scheduler's full cache.
    if for_report and not candidates:
        return out
    try:
        if for_report and len(candidates) < len(briefs):
            done = set(c.finished_lanes(p, candidates, quiet_min=0, scoped=True))
        else:
            done = set(c.finished_lanes(p, briefs, quiet_min=0))
    except Exception:
        done = set()
    for row in out:
        if row["task"] in done:
            row["waiting"] = True
    return out


def _ticks(pid):
    """Process pid's start time in clock ticks since boot (field 22 of /proc/PID/stat; the comm field may hold spaces
    and parens, so count from the last ')'), or None. Unlike /proc/PID's ctime it is the real start. T-4672: where
    there is no /proc at all (macOS) the start in epoch seconds from ps: the same stamp every call for one process."""
    try:
        with open(f"{PROC}/{pid}/stat") as f:
            return int(f.read(4096).rsplit(")", 1)[1].split()[19])
    except (IndexError, ValueError):
        return None
    except OSError:
        pass
    try:
        with open(f"{PROC}/self/stat"):  # a /proc that answers for this process: the pid just isn't there
            return None
    except OSError:
        return c.ps_start(pid)


def _started(pid):
    """Epoch seconds the process started (start ticks + boot time from /proc/stat; ps's start where there is no /proc,
    T-4672), or None."""
    t = _ticks(pid)
    if t is None:
        return None
    try:
        with open(f"{PROC}/stat") as f:
            boot = next(int(x.split()[1]) for x in f if x.startswith("btime "))
        return boot + t / os.sysconf("SC_CLK_TCK")
    except OSError:  # no /proc/stat: no boot time to add ticks to
        return c.ps_start(pid)
    except (StopIteration, ValueError, IndexError):
        return None


def _mine(pid):
    try:
        return os.stat(f"{PROC}/{pid}").st_uid == os.getuid()
    except OSError:
        return False


def _environ(pid):
    """The environment of this user's process pid, {} where it can't be read: no /proc (macOS), another user's, gone."""
    if not _mine(pid):
        return {}
    try:
        with open(f"{PROC}/{pid}/environ", "rb") as f:  # the kernel lets only the same uid read it
            return dict(x.split("=", 1) for x in f.read(65536).decode("utf-8", "replace").split("\0") if "=" in x)
    except OSError:
        return {}


def _open_mine(path, cap=None):
    """A binary file object on a regular file this uid owns, or None: no symlink at the end (O_NOFOLLOW), no waiting on
    a FIFO (O_NONBLOCK), and the type and owner are read from the open fd, so nothing swaps in after the check."""
    try:
        f = c.open_regular(path)
    except (OSError, TypeError, ValueError):
        return None
    st = os.fstat(f.fileno())
    if st.st_uid != os.getuid() or (cap and st.st_size > cap):
        f.close()
        return None
    return f


def _num(x):
    return x if type(x) in (int, float) and x == x and abs(x) < 1e15 else None


def _shape(done, total, unit, note, rate):
    """The progress dict a job carries; None when done or total isn't a sane count."""
    done, total = _num(done), _num(total)
    if done is None or not total or total <= 0 or done < 0:
        return None
    eta = round((total - done) / rate) if rate and rate > 0 and done < total else None
    return {"done": done, "total": total, "unit": str(unit or "")[:20], "note": str(note or "")[:80],
            "rate": rate, "eta_s": eta}


def _file_progress(pid, rec):
    try:
        have = _ticks(pid)
        if have is None or rec.get("start") != have:  # the pid was reused (or can't be told): not this process's file
            return None
        t0, t, d0 = float(rec["t0"]), float(rec["t"]), float(rec["d0"])
    except (KeyError, TypeError, ValueError):
        return None
    rate = (_num(rec.get("done")) or 0) - d0
    rate = rate / (t - t0) if t > t0 and rate > 0 else None
    return _shape(rec.get("done"), rec.get("total"), rec.get("unit"), rec.get("note"), rate)


def _train_progress(pid):
    """jeff-train's own events (JEFF_EVENTS in its environment): the last step of total_steps, loss, and a rate over the
    steps still in the tail. Only a regular file this uid owns is read, through one fd.
    Events (one JSON object a line): {"kind": "training_started", "total_steps": N, ...} once per start, and a resumed
    run appends another; {"kind": "training_step", "step": i, "loss": x, "process_elapsed_seconds": s, ...} each step."""
    path = _environ(pid).get("JEFF_EVENTS")
    if not path:
        return None
    try:
        if not os.path.isabs(path):  # relative to the trainer's own directory
            path = os.path.join(os.readlink(f"{PROC}/{pid}/cwd"), path)
    except OSError:
        return None
    f = _open_mine(path)
    if not f:
        return None
    with f:
        try:
            size = f.seek(0, 2)
            f.seek(max(0, size - TAIL_B))
            rows = []
            for line in f.read(TAIL_B).splitlines()[1 if size > TAIL_B else 0:]:  # the cut first line is partial
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    pass
            if not any(isinstance(e, dict) and e.get("kind") == "training_started" for e in rows):
                f.seek(0)  # the start fell out of the tail: its line is the file's first
                try:
                    rows.insert(0, json.loads(f.readline(1 << 20)))
                except ValueError:
                    pass
        except OSError:
            return None
    started = [e for e in rows if isinstance(e, dict) and e.get("kind") == "training_started"]
    total = started[-1].get("total_steps") if started else None  # the latest start: a resume appends its own
    steps = [e for e in rows if isinstance(e, dict) and e.get("kind") == "training_step"][-40:]
    if not steps:
        return None
    a, b = steps[0], steps[-1]
    try:
        dt, ds = b["process_elapsed_seconds"] - a["process_elapsed_seconds"], b["step"] - a["step"]
        rate = ds / dt if dt > 0 and ds > 0 else None
    except (KeyError, TypeError):
        rate = None
    loss = _num(b.get("loss"))
    return _shape(b.get("step"), total, "steps", f"loss {loss:.3g}" if loss is not None else "", rate)


def _progress_record(path):
    f = _open_mine(path, 4096)  # not a symlink, FIFO or big file
    if f:
        with f:
            try:
                rec = json.loads(f.read(4096))
            except (OSError, ValueError):
                return None
        return rec if isinstance(rec, dict) else None
    return None


def _progress_files(alive):
    """{pid: parsed progress file} for live pids; a file whose pid is gone is removed. No pid at all means the process
    list could not be read, never that nothing runs: then nothing is removed (T-15067)."""
    d, out = os.path.join(c.state_dir(), "progress"), {}
    if not alive:
        return out
    try:
        names = os.listdir(d)
    except OSError:
        return out
    for n in names:
        pid = int(n[:-5]) if n.endswith(".json") and n[:-5].isascii() and n[:-5].isdecimal() else None
        if pid is None:
            continue
        if pid not in alive:
            try:
                os.unlink(os.path.join(d, n))
            except OSError:
                pass
            continue
        out[pid] = _progress_record(os.path.join(d, n))
    return out


PY_VALUE_OPTS = ("-X", "-W", "--check-hash-based-pycs")  # T-3199: python3 options whose next word is their value


def _program_at(words):
    """The index of the program in a python command (python3 [options] PROGRAM ...): an option's value is skipped, -m
    MODULE names the module, -c CODE runs no program (None)."""
    i = 1
    while i < len(words):
        w = words[i]
        if w == "-c":
            return None
        if w == "-m":
            return i + 1 if i + 1 < len(words) else None
        if not w.startswith("-"):
            return i
        i += 2 if w in PY_VALUE_OPTS else 1
    return None


GAUGE_LINES = 5  # the log's last lines a gauge is read from
ENDED_REG_S, ENDED_REG_MAX = 24 * 3600, 12  # a registered job that ended this recently is listed with ended=True, newest 12
GAUGE = re.compile(r"(?<![\w/.:-])(\d{1,12})(?:\s*/\s*|\s+of\s+)(\d{1,12})(?!\d|/|\.\d)(?:\s+([A-Za-z][\w-]{0,19}))?")
GAUGE_FILLER = {"done", "complete", "completed", "finished", "so", "in", "at", "of", "and", "by", "after", "from", "on",
                "with", "for", "the", "to", "is", "are", "was"}  # a word after the count that is no unit


def _log_progress(path):
    """T-4108: {done, total, unit} from the last count a log's tail reads like ('412/1800 tests', '37 of 90 rows',
    'train 3 of 8'); None with no count, a done above its total, or a log pulse._tail won't read (a credential, a symlink,
    a FIFO, another uid's file)."""
    for line in reversed(pulse._tail(path, GAUGE_LINES)):
        found = list(GAUGE.finditer(line))
        if not found:
            continue
        m = found[-1]
        done, total = int(m[1]), int(m[2])
        if done > total:
            return None  # the newest count is not progress: an older line's would be stale
        unit = m[3] if m[3] and m[3].lower() not in GAUGE_FILLER else ""
        before = re.search(r"([A-Za-z][\w-]{0,19})\s+$", line[:m.start()])
        return _shape(done, total, unit or (before[1] if before else ""), "", None)
    return None


def _reg_log(p, r):
    """A registry row's log when the registry may name it (under the project's state, ~/.cache or a temp folder, never a
    credential: jobsreg.log_ok, re-checked here since the entry is a file a hand could have edited), else None."""
    try:
        return str(r["log"]) if r.get("log") and jobsreg.log_ok(p, str(r["log"])) else None
    except (OSError, ValueError):
        return None


def _registered(p, out):
    """T-4108: the registry's running jobs (hand-registered and this boot's journal), merged into `out` by pid: a pid the
    process list already shows gets the registry's why and id (and its log's gauge when it has none), any other is a new
    row. A manual registration hides its journal twin (the verb registered itself too). The registry rows (all states),
    [] when the registry can't be read: the process rows stand."""
    try:
        regs = jobsreg.rows(p)
    except Exception:
        return []
    pids = {r["pid"] for r in regs if r["source"] == "manual" and r["state"] == "running" and isinstance(r["pid"], int)}
    by_pid = {r["pid"]: r for r in out if isinstance(r.get("pid"), int)}
    for r in regs:
        pid = r["pid"] if isinstance(r["pid"], int) else None
        if r["state"] != "running" or (r["source"] == "journal" and pid in pids):
            continue
        row = by_pid.get(pid) if pid is not None else None
        log = _reg_log(p, r)
        if row is None:
            since = c.iso(r["start"]) if r.get("start") else None
            row = {"name": c.fit(str(r["name"]), 60), "kind": r["kind"], "pid": pid, "since": since, "model": None,
                   "progress": None, "line": ""}
            out.append(row)
            if pid is not None:
                by_pid[pid] = row
            own = jobprog.log_path(pid) if pid is not None and not r.get("log") else None
            log = log or (own if own and not jobsreg.is_secret(own) else None)
            row["log"] = log  # the key is present: a registered job's log is the one its row reads, even none
        elif r.get("why") and row.get("why"):
            continue  # a second registration of one pid: the first one's why stands
        elif log:
            row["log"] = log
        row.update(id=r["id"], why=r.get("why"))
        if not row.get("progress"):
            row["progress"] = _log_progress(log or (jobprog.log_path(pid) if pid is not None else None))
    return regs


def _ended_registered(p, rows, regs, now):
    """T-4108: `rows` (jobprog's) with the registry's ended and gone jobs of the last ENDED_REG_S added, newest first, each
    with the registry's own result ('gone' for one whose process died without an end); a row jobprog kept for the same
    job (its pid and start) is replaced, since the registry's result is the real one."""
    done = []
    for r in regs:
        if r["source"] != "manual" or r["state"] not in ("ended", "gone"):
            continue
        end = float(r.get("end") or r.get("gone_at") or now)
        if now - end <= ENDED_REG_S and r.get("start"):
            done.append((end, r))
    done.sort(key=lambda x: -x[0])
    seen = {(r["pid"], c.iso(r["start"])) for _, r in done[:ENDED_REG_MAX] if isinstance(r["pid"], int)}
    out = [x for x in rows if not (x.get("ended") and (x.get("pid"), x.get("since")) in seen)]
    for end, r in done[:ENDED_REG_MAX]:
        log = _reg_log(p, r)
        row = {"name": c.fit(str(r["name"]), 60), "kind": r["kind"], "pid": r["pid"], "since": c.iso(r["start"]), "model": None,
               "progress": None, "line": "", "id": r["id"], "why": r.get("why")}
        out.append(jobprog.ended_row(p, row, end, jobprog.last_line(log) if log else None,
                                     r.get("result") or "done" if r["state"] == "ended" else "gone"))
    return out


def jobs(p, ended=False, *, include=None):
    """The running background jobs, each with elapsed, typical, ratio and last log line (jobprog, T-5034), the process
    list's and the registry's (sampo jobs add, a long verb's journal entry: each with its why, and a gauge read from its
    own log, T-4108); ended=True adds the ones that ended in the last few minutes, each with its result, and the registry
    jobs that ended in the last day with theirs."""
    out = []
    procs = _procs()
    # A scoped pane only reads the selected jobs. It never sweeps the
    # machine's progress directory or prunes another process's records.
    files = _progress_files({pid for pid, _ in procs}) if include is None else {}
    for pid, cmd in procs:
        words = cmd.split()
        if not words or os.path.basename(words[0]) not in ("sampo", "fm") and not os.path.basename(words[0]).startswith("python"):
            continue
        # the program: sampo itself, or python3 [-u] PROGRAM ..., never a word in its args (T-3044 review: "fix jeff-train")
        at = 0 if os.path.basename(words[0]) in ("sampo", "fm") else _program_at(words)
        prog = os.path.basename(words[at]) if at is not None else ""
        at = at if prog in ("sampo", "fm") else None
        rest = " ".join(words[at + 1:]) if at is not None else cmd
        rest = re.sub(r"(?:^|\s)(?:-p|--project)(?:\s+|=)\S+", "", rest).strip()  # -p SLUG anywhere: the verb names the job
        kind = "train" if prog == "jeff-train" else next((k for rx, k in JOBS if at is not None and re.match(rx, rest)), None)
        if not kind or (include is not None and not include(pid, cmd)):
            continue
        if include is not None and kind != "train":
            files[pid] = _progress_record(os.path.join(c.state_dir(), "progress", f"{pid}.json"))
        m = re.search(r"--(?:profile|model)[ =](\S+)", cmd)
        since = _started(pid)
        since = c.iso(since) if since else None
        out.append({"name": c.fit(rest, 60), "kind": kind, "pid": pid, "since": since, "model": m and m.group(1),
                    "progress": _train_progress(pid) if kind == "train" else
                    _file_progress(pid, files[pid]) if files.get(pid) else None, "line": c.fit(cmd, 100)})
    regs = _registered(p, out)
    now = time.time()
    rows = jobprog.rows(p, out, now, ended)
    return _ended_registered(p, rows, regs, now) if ended else rows


def _calls(p):
    """[(at, from, to, kind, where)] (where: local/remote from the call log, else None) of the last CALL_S seconds' model calls the code already logged."""
    since = c.iso(time.time() - CALL_S)
    out = []
    for e in c.ledger_tail(p, 300):
        spec, at, d = FLOW_OF.get(e.get("event")), str(e.get("ts") or ""), e.get("data") or {}
        if not spec or at < since:
            continue
        names = d.get("models") if isinstance(d.get("models"), dict) else {d.get("model"): 1} if d.get("model") else {}
        out += [(at, spec[0], str(m), spec[1], None) for m in names if m]
    for e in c.tail_jsonl(os.path.join(c.state_dir(), "spend.jsonl"), 200):
        f, at = str(e.get("feature") or ""), str(e.get("ts") or "")
        if f and at >= since:
            out.append((at, f, "claude", "review" if re.search("review|audit", f) else "plan" if "plan" in f else "act", None))
    for e in c.tail_jsonl(os.path.join(c.state_dir(), "calls.jsonl"), 400):  # T-3014: every models.complete call
        f, at, to = str(e.get("from") or ""), str(e.get("ts") or ""), str(e.get("to") or "")
        if to and at >= since:
            out.append((at, f, to, str(e.get("kind") or next((k for pat, k in CALL_KINDS if re.search(pat, f)), "act")),
                    e.get("where") if e.get("where") in ("local", "remote") else None))
    return sorted(out, reverse=True)


def flows(p):
    since = c.iso(time.time() - FLOW_S)
    return [{"from": a, "to": b, "kind": k, "at": at} for at, a, b, k, _ in _calls(p) if at >= since]


def _family(name):
    n = name.lower()
    return ("claude" if re.match(r"(claude|haiku|sonnet|opus)", n) else "jeff" if "jeff" in n else
            "embed" if "embed" in n or "bge" in n else "ollama")


def models(p):
    out, seen = [], {}
    for r in (_cached("ps", 2, lambda: _get_json(OLLAMA)) or {}).get("models") or []:
        name = str(r.get("name") or r.get("model") or "")
        vram = int(r.get("size_vram") or 0) // 1048576
        if name:
            seen[name] = {"name": name, "family": _family(name), "where": "gpu" if vram else "cpu", "loaded": True,
                          "vram_mb": vram}
    calls = _calls(p)
    local = {to for _, _, to, _, w in calls if w == "local"}  # any local row wins over a ledger row seen first
    for _, _, to, _, _ in calls:
        seen.setdefault(to, {"name": to, "family": _family(to),
                             "where": "cloud" if _family(to) == "claude" else "gpu" if to in local else "remote",
                             "loaded": _family(to) == "claude", "vram_mb": None})
    for name, m in seen.items():
        hits = [at for at, _, to, _, _ in calls if to == name]
        out.append(dict(m, calls_5m=len(hits), last_call=hits[0] if hits else None))
    return out


def gpu(p):
    for line in _smi().splitlines():
        name, *nums = [x.strip() for x in line.split(",")]
        if len(nums) == 3 and all(x.isdigit() for x in nums):
            from sampo import models as _models  # T-10149: calls running plus waiting; None when the ledger is busy
            return {"name": name, "used_mb": int(nums[0]), "total_mb": int(nums[1]), "util_pct": int(nums[2]),
                    "queue": _models.gpu_depth()}
    return None


def events(p):
    """The ledger's and state/events.jsonl's newest, plain text, redacted (hook timing and tool rows are noise)."""
    rows = []
    for e in c.ledger_tail(p, 80):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        rows.append((str(e.get("ts") or ""), str(e.get("event") or ""), f"{e.get('task') or ''} {_words(d)}".strip()))
    for e in c.tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"), 200):
        if e.get("kind") not in ("hook_ms", "tool"):
            rows.append((str(e.get("ts") or ""), str(e.get("kind") or ""), _words(e)))
    return [{"at": at, "kind": k, "text": c.fit(c.redact(t), 160)} for at, k, t in sorted(rows, reverse=True)[:60]]


_QUIET = {"ts", "kind", "session_id", "task", "project", "h", "prev", "hash", "file", "tool", "step"}


def _words(d):
    """T-3014: a payload as the ticker's words, never JSON: the tool, the file's name and the step, then counts, then
    its prose fields: `Edit test_traces.py`, `step 3 · python3 plugin/bin/sampo shot x`."""
    head = [str(d[k]) for k in ("tool",) if d.get(k)] + ([os.path.basename(str(d["file"]))] if d.get("file") else [])
    head += [f"step {d['step']}"] if d.get("step") is not None else []
    head += [f"{k} {v}" for k, v in d.items() if k not in _QUIET and isinstance(v, (int, float)) and not isinstance(v, bool)]
    prose = [v for k, v in d.items() if k not in _QUIET and isinstance(v, str) and v]
    return " · ".join(x for x in (" ".join(head), *prose) if x)


def spend_today():
    """T-3092: dollars spent in each local hour of today so far (state/spend.jsonl), for the page's spend chart."""
    t0 = time.localtime()
    start = time.mktime((t0.tm_year, t0.tm_mon, t0.tm_mday, 0, 0, 0, 0, 0, -1))
    hrs = [0.0] * (t0.tm_hour + 1)
    for e in c.tail_jsonl(os.path.join(c.state_dir(), "spend.jsonl"), 5000):
        try:
            at, usd = calendar.timegm(time.strptime(str(e["ts"]), "%Y-%m-%dT%H:%M:%SZ")), float(e.get("usd") or 0)
        except (KeyError, TypeError, ValueError):
            continue
        h = int((at - start) // 3600)
        if 0 <= h < len(hrs) and math.isfinite(usd):
            hrs[h] += usd
    return [round(x, 2) for x in hrs]


def stats(p, wait=True):
    """The card and moon totals read every card and moon (12.8 s here): wait=False (the live page) serves the last ones
    and refreshes them in the background (T-4071)."""
    def slow():
        from sampo import moonscale, smallcards
        cov, st = smallcards.coverage(), moonscale.status(p)
        return {"cards": {"general": cov["total"], "ui": cov["ui"].get("total", 0), "ui_cells": cov["ui"].get("filled", 0),
                          "grid_ui": cov["ui"].get("grid", 0), "fill": smallcards.fill_pace()},  # T-3105: the fill to 30,000
                "moons": {"candidates": st["total"], "stages": st["stages"], "pace": moonscale.pace(p)},
                "spend": spend_today(), "bench": []}  # ponytail: the bench table is a model read away; the page shows none until a cheap one exists
    from sampo import cost, louhi
    key = ("stats", p.dir)
    native = (lambda: cost.native_series(p, cost.NATIVE_DAYS))  # T-6060: 14 days of transcripts: never read in a page's request
    gap = (lambda: louhi.gap_series(p))
    return dict(_cached(key, SLOW_S, slow) if wait else _stale(key, SLOW_S, slow, {}), closed_today=len(_closed_today(p)),
                # T-3930: the models panel's trend; T-5679: read in the background by a page's request, as the totals above
                gap=_cached(("gap", p.dir), 30, gap) if wait else _stale(("gap", p.dir), 30, gap, {}),
                native=_stale(("native", p.dir), NATIVE_S, native, {}))  # background only, even for wait=True; an error there keeps the last trend (or {}) and leaves the cards and moons alone


_BOARD = {}  # project dir -> (the input stamp, monotonic time, the Board's facts)


def board(p):
    """T-6040, T-6069: the Board's facts, kept while the frame's input stamp (the project folder, the layout, the progress
    folder) and the tasks folder's listing are the ones they were read under, for at most FRAME_MAX_S seconds. Each part
    of sampo.board costs ~0.2 s cold; a page build used to pay that on every tick (T-6013 left it the largest one)."""
    now = time.monotonic()
    try:
        key = (_stamp(p), _tasks_listing(p))
    except Exception:  # an input that will not read: the facts are collected rather than trusted
        key = None
    with _LOCK:
        hit = _BOARD.get(p.dir)
    if key is not None and key[0] is not None and hit and hit[0] == key and now - hit[1] < FRAME_MAX_S:
        return hit[2]
    got = _board_facts(p)
    if key is not None and key[0] is not None:
        with _LOCK:
            _BOARD[p.dir] = (key, now, got)
    return got


def _board_facts(p):
    """T-3659: the Board's own facts (sampo.board imports this module, so it loads here), with the layout in force
    (T-3739)."""
    from sampo import board as b
    try:  # a bad layout file must not blank the panel facts
        view = b.layout_view(p)
    except Exception as e:
        view = {"errors": [f"layout: {type(e).__name__}"]}
    try:  # the global layout this one builds on: the page sends it back on a save (T-3739 review: a stale page)
        glob = b.layout_view(None)
    except Exception:
        glob = None
    return {**b.collect(p), "layout": view, "layout_global": glob}


COLLECTORS = {"project": project, "focus": focus, "queue": queue, "closed_today": closed_today, "lanes": lanes, "jobs": lambda p: jobs(p, ended=True),
              "models": models, "gpu": gpu, "flows": flows, "events": events,
              "stats": lambda p: stats(p, wait=False), "board": board}
EMPTY = {"project": {}, "focus": None, "gpu": None, "stats": {}, "board": {}}  # every other field's empty is []
SCOPED = ("project", "focus", "queue", "closed_today", "lanes", "jobs", "flows", "events", "stats", "board")  # T-3834: a project's own


def _build_one(p):
    """The contract's snapshot of one project, built now; a collector that raises leaves its field empty."""
    s = {"at": c.now()}
    token = _FRAME_BRIEFS.set({})
    try:
        for name, fn in COLLECTORS.items():
            try:
                s[name] = fn(p)
            except Exception:  # a collector is cheap and optional; the rest of the page stands
                s[name] = EMPTY.get(name, [])
    finally:
        _FRAME_BRIEFS.reset(token)
    # Keep the public jobs counter running-only. Rebinding a drawing uses
    # this same tiny projection, without a second process or registry scan.
    recent = [r for r in s.get("jobs") or [] if r.get("ended")]
    if recent:
        s["jobs"] = [r for r in s["jobs"] if not r.get("ended")]
        if isinstance(s.get("board"), dict):
            summaries = _recent_jobs(recent)
            if summaries:
                s["board"] = dict(s["board"], recent_jobs=summaries, recent_more=len(recent) - len(summaries))
    # Do not mutate a shared collector result (in particular EMPTY["board"]).
    if isinstance(s.get("board"), dict):
        s["board"] = dict(s["board"], kit=_one_kit(s))
    return s


def snapshot(p, fresh=False):
    """/api/state's snapshot: _build_one, cached CACHE_S seconds per project. A stream's frame builder asks for a `fresh`
    build, which also refreshes that cache, so a project's build is shared by the frames and /api/state (T-5549)."""
    # Sampo replaces briefs atomically. A save changes the directory even within the short TTL.
    stamp = _meta(os.path.join(p.dir, "tasks"))
    return _cached(("snap", p.dir), CACHE_S, lambda: _build_one(p), stamp=stamp, fresh=fresh)


def _recent_jobs(rows):
    """Only sanitized result fields from the selected snapshot. Never carry process names, logs or paths."""
    try:
        terms = c.private_terms()
        def text(value, width):
            return c.fit(c.redact_local(c.redact(c.plain(str(value or ""))), terms), width)
        return [dict(kind=text(r.get("kind"), 12), result=text(r.get("result"), 30), ended=True,
                     last=text(r.get("last"), 32), why=text(r.get("why"), 23)) for r in rows[:5]]
    except Exception:
        return []


def _project_jobs(p):
    """Only the project's own registered jobs belong to its slice. Never copy the global command list."""
    try:
        terms = c.private_terms()
        def text(value, width):
            return c.fit(c.redact_local(c.redact(c.plain(str(value or ""))), terms), width)
        return [{"name": text(r["name"], 60), "why": text(r.get("why"), 120),
                 "kind": text(r["kind"], 32), "since": c.iso(r["start"]) if r.get("start") else None,
                 "pid": r.get("pid"), "id": text(r["id"], 60)}
                for r in jobsreg.rows(p) if r.get("state") == "running"]
    except Exception:
        return []


def _one_kit(s, *, required=None):
    try:
        projects = [{"slug": p.slug, "name": os.path.basename(p.root.rstrip("/")) or p.slug,
                     "sensitive": bool(meta.get("sensitive"))} for p, meta in c.all_projects()]
        if required is not None and not any(row["slug"] == required and not row["sensitive"] for row in projects):
            return []
        return _kit(s, projects)
    except Exception:
        return []


def _kit(s, projects):
    """Mount only authorized machine rows. Current visibility takes precedence over the machine cache."""
    from sampo import boardkit
    try:
        cached = {r["slug"]: r for r in machine()["projects"]}
    except Exception:
        cached = {}
    rows = []
    for row in projects:
        data = dict(row)
        source = cached.get(row["slug"]) or {}
        if not row.get("sensitive") and not source.get("sensitive"):
            data.update({k: source[k] for k in ("task", "stage", "queue") if k in source})
        rows.append(data)
    try:
        # A machine collector can predate a privacy change. Never feed cached session details for hidden slugs.
        board = s.get("board") or {}
        sessions = board.get("sessions")
        if isinstance(sessions, dict):
            allowed = {r["slug"] for r in rows if not r["sensitive"]}
            kept = [r for r in sessions.get("rows") or [] if r.get("project") in allowed]
            s = dict(s, board=dict(board, sessions=dict(sessions, rows=kept)))
        return boardkit.panels(s, ctx={"machine": {"projects": rows}})
    except Exception:
        return []  # private-term failures and invalid inputs must never fall back to unredacted data


def _slice(p):
    """T-3730: what the All view draws of one project (queue, lanes, train, loop; T-3731: its asks and last push), kept
    ALL_S seconds."""
    def build():
        from sampo import board as bd
        out = {"queue": queue(p), "jobs": _project_jobs(p)}
        for name in ("lanes", "train", "loop", "asks", "ship", "bigs", "bigs_more"):
            try:
                out[name] = getattr(bd, "part_" + name)(p)
            except Exception:
                out[name] = [] if name == "lanes" else None
        return out
    return _cached(("slice", p.dir), ALL_S, build)


def _tag(rows, slug):
    return [{**r, "project": slug} for r in rows or []]


def snapshot_all(default, base=None, *, hidden=()):
    """T-3730: every open project at once. The machine-wide fields are the server's own project's snapshot (built once,
    or `base` when a frame builder has just built it); each other project adds its slice, cached ALL_S seconds. Items
    carry "project"; a sensitive project is its name only, with no items."""
    base = snapshot(default) if base is None else base
    omitted = set(hidden)
    if default.slug in omitted or c.read_meta(default).get("sensitive"):  # T-3834: the server's own project is then no items here, only its name
        base = {**{k: EMPTY.get(k, []) for k in SCOPED}, "at": base.get("at"), "models": base.get("models") or [],
                "gpu": base.get("gpu")}  # models and gpu are the machine's, not the project's
    s = dict(base)
    queue_, lanes_, rows, trains, loops, asks, ships, slugs = [], [], [], [], [], [], [], []
    more, bigs, bigs_more, running = 0, [], 0, []
    for p, meta in c.all_projects():
        if p.slug in omitted:
            continue
        name = os.path.basename(p.root.rstrip("/")) or p.slug
        if meta.get("sensitive"):
            rows.append({"slug": p.slug, "name": name, "sensitive": True})
            continue
        rows.append({"slug": p.slug, "name": name, "sensitive": False})
        slugs.append(p.slug)
        if p.slug == default.slug:
            b = base.get("board") or {}
            sl = {"queue": base.get("queue"), "lanes": b.get("lanes"), "train": b.get("train"), "loop": b.get("loop"),
                  "asks": b.get("asks"), "ship": b.get("ship"), "bigs": b.get("bigs"), "bigs_more": b.get("bigs_more"),
                  "jobs": _cached(("own-jobs", p.dir), CACHE_S, lambda: _project_jobs(p))}
        else:
            sl = _slice(p)
        bigs += _tag(sl.get("bigs"), p.slug)
        bigs_more += sl.get("bigs_more") or 0
        running += _tag(sl.get("jobs"), p.slug)
        queue_ += _tag(sl["queue"], p.slug)
        lanes_ += _tag(sl["lanes"], p.slug)
        if sl["train"]:
            trains.append({**sl["train"], "project": p.slug})
        if sl["loop"]:
            loops.append({**sl["loop"], "project": p.slug})
        a = sl.get("asks") if isinstance(sl.get("asks"), dict) else {}
        asks += _tag(a.get("rows"), p.slug)
        more += a.get("more") or 0
        if isinstance(sl.get("ship"), dict):
            ships.append({**sl["ship"], "project": p.slug})
    s["project"] = {"slug": "all", "name": "All projects"}
    s["all"] = True
    s["projects"] = rows
    s["queue"] = queue_
    s["jobs"] = running
    s["lanes"] = [{**r, "project": default.slug} for r in base.get("lanes") or []]
    s["board"] = {**(base.get("board") or {}), "lanes": lanes_, "trains": trains, "loops": loops, "ships": ships}
    s["board"].pop("recent_jobs", None)  # selected-project history never belongs to All
    s["board"].pop("recent_more", None)
    from sampo import board as bd
    s["board"].update(bigs=bd.once_each(bigs), bigs_more=bigs_more)
    sessions = s["board"].get("sessions")
    if isinstance(sessions, dict):
        s["board"]["sessions"] = dict(sessions, rows=[r for r in sessions.get("rows", []) if r.get("project") in slugs])
    asks.sort(key=lambda r: r.get("age_h") or 0)  # T-3731: every project's asks on one river: the newest kept,
    kept = asks[:bd.ASKS_MAX][::-1]  # drawn oldest first
    s["board"]["asks"] = {"rows": kept, "days": bd.ASK_DAYS, "more": more + len(asks) - len(kept)}
    try:  # T-3739: All is no one project, so it reads the global layout
        s["board"]["layout"] = s["board"]["layout_global"] = bd.layout_view(None)
    except Exception:
        s["board"].pop("layout", None)
    try:
        s["board"]["guard"] = bd.guard_all(slugs)
    except Exception:  # noqa: BLE001 - the gate's picture is optional
        s["board"]["guard"] = None
    s["board"]["kit"] = _kit(s, rows)
    return s


FRAME_KEPT = "live-frame"  # T-5549: a kept frame's file name starts with this; it is no input to the stamp


def _meta(path):
    try:
        st = os.stat(path)
    except OSError:
        return None
    return (st.st_mtime_ns, st.st_size)


FRAME_SELF = ("cache", "lastcmd", ".lock")  # T-6013: written by the build itself (cache/), by every guarded command and by every locked verb: read by no collector, and each woke a rebuild


def _listing(d):
    """A folder's entries by name, size and mtime (a subfolder by its own mtime only); () when there is no folder. Not
    the kept frames' files and not FRAME_SELF's names."""
    try:
        with os.scandir(d) as it:
            return tuple(sorted((e.name, _meta(e.path)) for e in it if FRAME_KEPT not in e.name and e.name not in FRAME_SELF))
    except FileNotFoundError:
        return ()


def _stamp(p):
    """T-5549: what a project's frame is built from, read cheaply: the project folder's entries, the board layout (global
    and this project's) and the job progress folder. None when a read fails: that frame is rebuilt. The event log is not
    in it: a hook writes it every few seconds, so FRAME_MAX_S alone bounds how stale the ticker can be. Git refs, the
    network and the GPU are not in it either."""
    from sampo import board as bd
    try:
        sd = c.state_dir()
        return (_listing(p.dir), _meta(os.path.join(sd, bd.LAYOUT_FILE)), _listing(os.path.join(sd, "progress")))
    except Exception:  # an input that will not read: the frame is rebuilt rather than trusted
        return None


def _stamp_all(default):
    return tuple(_stamp(q) for q in [default, *(q for q, _ in c.all_projects())])


def _encode(s):
    return json.dumps(s, ensure_ascii=False).encode("utf-8")


def _strip_hidden(s):
    """T-5549: a kept All frame, read back later, with the sensitive projects taken out as a live build would draw them:
    their items go and their rows keep only the name. None when a sensitive project's slug still shows elsewhere."""
    hidden = {q.slug for q, meta in c.all_projects() if meta.get("sensitive")}
    if not hidden:
        return s

    def keep(rows):
        return [r for r in rows if not (isinstance(r, dict) and r.get("project") in hidden)] if isinstance(rows, list) else rows
    out = dict(s)
    for k in ("queue", "lanes", "jobs"):
        if k in out:
            out[k] = keep(out[k])
    b = dict(s["board"]) if isinstance(s.get("board"), dict) else {}
    b.pop("kit", None)  # cached metadata predates this visibility check
    for k in ("lanes", "trains", "loops", "ships", "bigs"):
        if k in b:
            b[k] = keep(b[k])
    if isinstance(b.get("asks"), dict):
        b["asks"] = {**b["asks"], "rows": keep(b["asks"].get("rows"))}
    if "board" in s or b:
        out["board"] = b
    if isinstance(s.get("projects"), list):
        out["projects"] = [{"slug": r.get("slug"), "name": r.get("name"), "sensitive": True}
                           if isinstance(r, dict) and r.get("slug") in hidden else r for r in s["projects"]]
    rest = _encode({k: v for k, v in out.items() if k != "projects"}).decode("utf-8")  # the rows' names are by design
    return None if any(slug in rest for slug in hidden) else out


class _Frame:
    """One frame: the snapshot, its bytes (encoded once for every stream) and the stale bytes, encoded on first need."""

    def __init__(self, s, stamp, built, kept=False):
        self.s, self.stamp, self.built, self.kept, self.seq = s, stamp, built, kept, 0
        self.body, self._stale = _encode(s), None

    def stale_body(self):
        if self._stale is None:
            self._stale = _encode({**self.s, "stale": True})
        return self._stale


class Frames:
    """T-5549: one view's frames (a project's, or All's), built by one thread (`live-frames`) that runs while a stream
    is open and is shared by all of them. Every STREAM_S the thread publishes a frame: rebuilt when the input stamp
    changed or FRAME_MAX_S has passed, else the held frame again with `at` set to now. A new stream gets the held frame
    at once, marked stale (`"stale": true`) while a build is held, when it was kept by an earlier run, or before this
    run's first tick. A kept frame (`path`, 0600, written at most every KEEP_S seconds) is read back at start."""

    def __init__(self, build, stamp, path, clean=None):
        self.build, self.stamp, self.path, self.clean = build, stamp, path, clean
        self.cond = threading.Condition()
        self.frame = self._kept()
        self.seq = self.frame.seq if self.frame else 0
        self.subs, self.closed, self.building, self.redo, self.ticked = 0, False, False, False, False
        self.kept_at, self.thread = None, None

    def _kept(self):
        """The frame an earlier run kept, or None: no link, a non-file, another owner, a torn or a large file, or one
        `clean` refuses: none."""
        try:
            f = _open_mine(self.path, KEPT_MAX)
            if f is None:
                return None
            with f:
                raw = f.read(KEPT_MAX + 1)
            s = json.loads(raw) if len(raw) <= KEPT_MAX else None
        except (OSError, ValueError, RecursionError):
            return None
        if not isinstance(s, dict) or not isinstance(s.get("at"), str):
            return None
        if self.clean is not None:
            try:
                s = self.clean(s)
            except Exception:  # a project list that will not read: the kept frame is not served
                return None
            if s is None:
                return None
        fr = _Frame(s, None, float("-inf"), kept=True)
        fr.seq = 1
        return fr

    def _keep(self, body):
        """The frame's bytes to the kept file: a temp file made 0600 (mkstemp, so never world-readable, even for an
        instant) that replaces the old one. A failure leaves the old file: a kept frame is a convenience."""
        tmp = None
        try:
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(self.path), prefix="." + FRAME_KEPT + ".", suffix=".tmp")
            with os.fdopen(fd, "wb") as f:
                f.write(body)
            os.replace(tmp, self.path)
        except (OSError, ValueError):
            if tmp:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass

    def subscribe(self):
        with self.cond:
            if self.subs == 0:
                self.ticked = False  # this run has not ticked yet: a frame held until it does is stale
            self.subs += 1
            self.cond.notify_all()
            if self.thread is None:
                self.thread = threading.Thread(target=self._run, daemon=True, name="live-frames")
                self.thread.start()

    def unsubscribe(self):
        with self.cond:
            self.subs -= 1

    def close(self):
        with self.cond:
            self.closed = True
            self.cond.notify_all()

    def take(self, seen):
        """The newest frame after the sequence number `seen`, waiting up to STREAM_S for one: (frame, stale), or
        (None, False) when there is none yet or the views closed. A stream's first frame is stale when it is held over."""
        with self.cond:
            self.cond.wait_for(lambda: self.closed or (self.frame is not None and self.frame.seq > seen), STREAM_S)
            f = self.frame
            if self.closed or f is None or f.seq <= seen:
                return None, False
            first = seen == 0 and (f.kept or self.building or self.redo or not self.ticked)  # redo: a build failed
        if seen == 0 and not first and f.stamp is not None:
            first = self._moved(f.stamp)  # the inputs changed since that frame: its rebuild is due, so it is stale
        return f, first

    def _moved(self, stamp):
        try:
            return self.stamp() != stamp
        except Exception:  # an input that will not read now: the frame is not trusted as current
            return True

    def _run(self):
        while True:
            with self.cond:
                while not self.closed and not self.subs:  # idle with no stream: no build (subscribe and close notify)
                    self.cond.wait()
                if self.closed:
                    return
            try:
                self._tick()
            except Exception:  # the thread outlives a bad tick: the next one builds again
                with self.cond:
                    self.building, self.redo = False, True
            with self.cond:
                end = time.monotonic() + STREAM_S
                while not self.closed and time.monotonic() < end:
                    self.cond.wait(end - time.monotonic())
                if self.closed:
                    return

    def _tick(self):
        now = time.monotonic()
        try:
            stamp = self.stamp()
        except Exception:  # an input that will not read: rebuild rather than trust the held frame
            stamp = None
        f = self.frame
        if f is not None and not self.redo and stamp is not None and f.stamp == stamp and now - f.built < FRAME_MAX_S:
            return self._publish(_Frame(dict(f.s, at=c.now()), stamp, f.built), keep=False)  # the stamp held: no build
        with self.cond:
            self.building = True
        try:
            s = self.build()
        except Exception:  # a build that raises: the held frame stays, and the next tick builds again
            with self.cond:
                self.building, self.redo = False, True
            return None
        self._publish(_Frame(s, stamp, now), keep=True)

    def _publish(self, fr, keep):
        """Hold the frame and wake the streams; then, after them, write the kept file (at most every KEEP_S)."""
        with self.cond:
            self.seq += 1
            fr.seq = self.seq
            self.frame, self.building, self.redo, self.ticked = fr, False, False, True
            self.cond.notify_all()
        if keep and (self.kept_at is None or time.monotonic() - self.kept_at >= KEEP_S):
            self.kept_at = time.monotonic()
            self._keep(fr.body)  # the bytes already encoded for the streams: no second encode


def _frames_of(srv, p, all_):
    """The view's Frames, made on first use. The caller holds srv.once."""
    key = ("all",) if all_ else ("p", p.dir)
    f = srv.frames.get(key)
    if f is None:
        if all_:
            d = srv.project
            f = Frames(lambda: snapshot_all(d, base=snapshot(d, fresh=True)), lambda: _stamp_all(d),
                       os.path.join(d.dir, "live-frame-all.json"), clean=_strip_hidden)
        else:
            f = Frames(lambda: snapshot(p, fresh=True), lambda: _stamp(p), os.path.join(p.dir, "live-frame.json"))
        srv.frames[key] = f
    return f


def _machine_registry():
    registry = list(c.all_projects())
    stamp = tuple((p.slug, p.dir, p.root, bool(meta.get("sensitive")), meta.get("drive", True),
                   None if meta.get("sensitive") else _meta(os.path.join(p.dir, "tasks")))
                  for p, meta in registry)
    return registry, stamp


def report_key():
    """What decides which projects a report may name (T-13981): a kept report is dropped the moment it changes."""
    registry = list(c.all_projects())
    return (tuple(sorted((p.slug, p.root, bool(meta.get("sensitive"))) for p, meta in registry)),
            tuple(sorted(c.unreadable_slugs(registry))))


COMMIT_ROWS = 12  # T-12266: the newest asks the rail shows per project


def _commit_rows(p):
    """T-12266: a project's user asks with their probe verdicts, newest first, read through commitments.scoreboard (the
    same rows `sampo commitments` prints). Sanitized like _recent_jobs; a failed read shows no rows, never an error."""
    try:
        from sampo import commitments
        terms = c.private_terms()
        def text(value, width):
            return c.fit(c.redact_local(c.redact(c.plain(str(value or ""))), terms), width)
        rows = commitments.scoreboard(p)[-COMMIT_ROWS:][::-1]
        return [dict(project=p.slug, id=text(r["id"], 24), text=text(r["text"], 90), verdict=text(r["verdict"], 10),
                     status=text(r["status"], 8), repeated=int(r["repeated"] or 1)) for r in rows]
    except Exception:
        return []


def machine():
    """T-3023: every registered project and every live session here. Only the name of a sensitive project is visible."""
    return _machine(*_machine_registry())


def _machine(registry, stamp):
    def build():
        from sampo import bus
        projects, hidden, replies, commits = [], c.unreadable_slugs(registry), [], []  # T-12452: an unreadable project is hidden too
        for p, meta in registry:
            name = os.path.basename(p.root.rstrip("/")) or p.slug
            if meta.get("sensitive"):
                hidden.add(p.slug)
                projects.append({"slug": p.slug, "name": name, "sensitive": True})
                continue
            briefs = []
            try:
                briefs = _briefs(p)
                b = c.active_brief(briefs, p.lane)
                row = {"slug": p.slug, "name": name, "sensitive": False, "drive": bool(meta.get("drive", True)),
                       "task": b.id if b else None, "stage": c.stage(b, c.effective_autonomy(p, meta), root=p.root) if b else None,
                       "queue": sum(x.status in c.RUNNABLE for x in briefs)}
            except Exception:  # one unreadable project doesn't hide the rest
                row = {"slug": p.slug, "name": name, "sensitive": False}
            replies += _andon_replies(p, briefs)  # a sensitive project never reached this line
            commits += _commit_rows(p)  # T-12266: the asks' verdicts, shown in the rail; a sensitive project never reaches it
            projects.append(row)
        sessions = []
        try:
            live_ = bus.live()
            rows = {r["session"]: r for r in bus.rows(live_)}
        except Exception:
            live_, rows = [], {}
        for s in live_:
            r = rows.get(s["session_id"], {})
            quiet = s.get("project") in hidden
            sessions.append({"id": str(s["session_id"])[:8], "project": s.get("project"),
                             "task": None if quiet else r.get("task"), "model": None if quiet else s.get("model"),
                             "context_pct": s.get("context_pct"), "seen": s.get("ts")})
        return {"at": c.now(), "projects": projects, "sessions": sessions, "replies": replies, "commitments": commits}
    return _cached("machine", CACHE_S, build, stamp=stamp)


def _steps(text):
    """T-12236: a lane's 'n/m' step text as two whole numbers; None for each when it reads otherwise."""
    a, _, b = str(text or "").partition("/")
    try:
        return int(a), int(b)
    except ValueError:
        return None, None


SPEND_ROWS = 200  # T-12236: the newest spend rows a report posts; a re-posted window is stored once (usage.record_report)
SPEND_AT = "%Y-%m-%dT%H:%M:%SZ"
SPEND_LOOKBACK = 4096  # extra lines of the same second to inspect for duplicates, even with a frozen clock


def _spend_window():
    """T-14681: (row, id input) in ledger order. Keep the old id for the first occurrence so an existing hub
    counts it once after an upgrade. Distinguish repeats by their absolute byte offsets. A second can straddle the
    window, so look back for earlier copies without posting them."""
    rows, first = [], {}
    try:
        with open(os.path.join(c.state_dir(), "spend.jsonl"), "rb") as f:
            end = f.seek(0, os.SEEK_END)
            if not end:
                return
            f.seek(end - 1)
            delimiter = int(f.read(1) == b"\n")
            for i in range(SPEND_ROWS + SPEND_LOOKBACK):
                if end <= 0:
                    break
                raw = c._last_line(f, end)
                end -= len(raw) + delimiter
                delimiter = 1  # earlier lines always have the delimiter
                try:
                    row = json.loads(raw)
                except ValueError:
                    continue
                if not isinstance(row, dict) or not isinstance(row.get("ts"), str):
                    continue
                if i >= SPEND_ROWS and (not rows or row["ts"] != rows[-1][1]["ts"]):
                    break
                key = json.dumps(row, sort_keys=True).encode()
                if i < SPEND_ROWS:
                    rows.append((end, row, key))
                if i < SPEND_ROWS or key in first:
                    first[key] = end
    except FileNotFoundError:
        return
    for offset, row, key in reversed(rows):
        if first[key] != offset:
            key += b":" + str(offset).encode()
        yield row, key


def _spend_rows(hidden):
    """T-12236: this machine's newest spend rows (state/spend.jsonl) as usage rows. A row that the hub's usage checks would
    refuse, or that belongs to a sensitive project, is left out: one refused row would refuse the whole post. The id is
    stable across retries, so a window posted again stores nothing twice. A row with a child's model and token use (T-8635)
    names its provider and tokens; a row without them, and any account the row does not name, is 'unknown', null and 0.
    A run that told no cost is sent at 0: what the caps assume for it is no spend (_spend_day names it)."""
    import hashlib
    out = []
    for e, key in _spend_window():
        try:
            time.strptime(str(e["ts"]), SPEND_AT)
            usd = float(e.get("usd") or 0)
        except (KeyError, TypeError, ValueError):
            continue
        if not math.isfinite(usd) or usd < 0:
            continue
        proj = e.get("project")
        proj = proj.strip() if isinstance(proj, str) and proj.strip() else ""
        if proj in hidden or (not proj and hidden):  # T-12452: a row naming no project may be a sensitive one's
            continue
        proj = proj or "unknown"
        if proj in hidden:
            continue
        digest = hashlib.sha256(key).hexdigest()[:32]
        # T-14080: a paid child's row names its model and token use (budget.child_fields); a row without them stays 0
        model = e.get("model") if isinstance(e.get("model"), str) else ""
        use = e.get("use") if isinstance(e.get("use"), dict) else {}
        tok = {k: v if isinstance(v, int) and not isinstance(v, bool) and 0 <= v < 10**12 else 0
               for k, v in use.items()}
        acct = e.get("account")
        out.append({"id": digest, "project": proj,
                    "provider": "anthropic" if re.search(r"claude|anthropic|opus|sonnet|haiku", model, re.I) else "unknown",
                    "account": acct if isinstance(acct, str) and acct else None, "model": model[:120],
                    "tokens_in": min(10**12, tok.get("input", 0) + tok.get("cache_read", 0) + tok.get("cache_write", 0)),
                    "tokens_out": tok.get("output", 0), "cost_usd": usd, "at": e["ts"]})  # usage.py's per-row bound
    return out


AT_WORK = ("executing", "verifying", "documenting", "auditing", "closing")  # T-12776: a lane doing work now

# T-13761: the Factory overview's feeds, read from the project state the looks' concept pages replayed: the ledger's
# landings and trains, the spend ledger against the day's cap, the statusline's weekly allowance, the active brief and
# the guard's last hour. Each is rebuilt at most FEED_S seconds apart (the report itself is asked for every 15 s).
FEED_S = 60
LANDED_H = 24  # the landings window, hours
LANDINGS_MAX, QUEUE_MAX, SERIES_MAX, CRITERIA_MAX = 60, 12, 84, 4
TRAINS_MAX = 12  # T-12605: the newest trains a report carries
FEED_ROWS = 30  # T-11284: the most jobs, and the most failing or running test classes, one report names
SPEND_HOURS = 24  # the hourly spend bars: the last day of hours
_ISO = "%Y-%m-%dT%H:%M:%SZ"


def _iso_of(ts):
    """Epoch seconds as the report's UTC stamp; None for anything that is not a finite number."""
    return time.strftime(_ISO, time.gmtime(ts)) if isinstance(ts, (int, float)) and math.isfinite(ts) else None


def _epoch_of(iso):
    try:
        return calendar.timegm(time.strptime(str(iso), _ISO))
    except (TypeError, ValueError, OverflowError):
        return None


def _cut(text, n):
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[:n - 1].rstrip() + "…"


def landed(p, now=None):
    """T-13761: what project p landed on its trunk in the last LANDED_H hours, from its ledger. landings: each lane_landed
    row (when, which tasks), oldest first, the newest LANDINGS_MAX; lanes: the tasks they carried (each once); trains: the
    land_train rows in the window that merged a lane; left_out: how many lanes the newest train left out (None: no train in
    the window); min_per_lane: the median minutes from a landed lane's birth to its landing (None: no birth known);
    recent_trains (T-12605): the newest TRAINS_MAX trains, newest first: when each ended, how many lanes it merged and left
    out, and its seconds in all and in its gates (None: the row has no such figure)."""
    def figure(v):
        return round(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v < 1e9 else None
    now = time.time() if now is None else now
    rows = c.ledger_events(p, ("lane_landed", "land_train"), since=_iso_of(now - LANDED_H * 3600))
    landings, trains, left_out, seen, recent = [], 0, None, {}, []
    for e in rows:
        if not isinstance(e, dict):
            continue
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        if e.get("event") == "land_train":
            trains += 1 if d.get("lanes") else 0
            lo = d.get("left_out")
            left_out = len(lo) if isinstance(lo, list) else 0
            if _epoch_of(e.get("ts")) is not None:
                merged = d.get("lanes")
                recent.append({"at": e["ts"], "lanes": len(merged) if isinstance(merged, list) else 0, "left_out": left_out,
                               "seconds": figure(d.get("seconds")), "gate_s": figure(d.get("gate_s"))})
            continue
        at = _epoch_of(e.get("ts"))
        tasks = [t for t in (d.get("tasks") or [e.get("task")]) if isinstance(t, str) and t]
        if at is None or not tasks:
            continue
        landings.append({"at": e["ts"], "tasks": tasks[:20]})
        for t in tasks:
            seen[t] = at
    born = {b.id: _epoch_of(b.meta.get("lane_born")) for b in _briefs(p) if b.id in seen}
    mins = sorted((seen[t] - b) / 60 for t, b in born.items() if b is not None and seen[t] >= b)
    mid = (mins[len(mins) // 2] if len(mins) % 2 else (mins[len(mins) // 2 - 1] + mins[len(mins) // 2]) / 2) if mins else None
    return {"window_h": LANDED_H, "lanes": len(seen), "landings": landings[-LANDINGS_MAX:], "trains": trains,
            "left_out": left_out, "min_per_lane": None if mid is None else round(mid),
            "recent_trains": recent[-TRAINS_MAX:][::-1]}


def _spend_day(hidden, now=None):
    """T-13761: today's spend (local day) from state/spend.jsonl against the day's cap (budget's day cap, which the pooled
    accounts share: pooled is how many), and each hour's dollars over the last SPEND_HOURS hours, oldest first, the
    current hour last (hour0: when the first began), so a page drawn just after midnight still has a day of bars. A
    sensitive project's rows are left out, as _spend_rows does."""
    from sampo import accounts, budget
    now = time.time() if now is None else now
    t0 = time.localtime(now)
    start = time.mktime((t0.tm_year, t0.tm_mon, t0.tm_mday, 0, 0, 0, 0, 0, -1))
    first = (now // 3600 - (SPEND_HOURS - 1)) * 3600
    hrs, today, unsure = [0.0] * SPEND_HOURS, 0.0, 0.0
    for e in c.tail_jsonl(os.path.join(c.state_dir(), "spend.jsonl"), 10000):
        if not isinstance(e, dict):
            continue
        proj = e.get("project") if isinstance(e.get("project"), str) else ""
        if proj.strip() in hidden or (not proj.strip() and hidden):
            continue
        at = _epoch_of(e.get("ts"))
        try:
            usd = float(budget.charged(e))  # as the cap counts it
        except (TypeError, ValueError):
            continue
        if at is None or not math.isfinite(usd) or usd < 0 or at > now + 60:
            continue
        today += usd if at >= start else 0
        unsure += (e.get("assumed_usd") or 0) if at >= start else 0
        h = int((at - first) // 3600)
        if 0 <= h < SPEND_HOURS:
            hrs[h] += usd
    n = len(accounts.accounts())
    return {"day": time.strftime("%Y-%m-%d", t0), "usd": round(today, 2), "cap": budget.caps()["day"],
            **({"assumed": round(unsure, 2)} if unsure else {}),  # the part of usd whose cost nobody knows
            "pooled": n if n > 1 else 1, "hourly": [round(x, 2) for x in hrs], "hour0": _iso_of(first)}


def _allowance(now=None):
    """T-13761: the weekly allowance the statusline last read (budget.forecast's seven_day window): used %, the share of
    the week gone, the projection at the reset at the pace so far, when it fills (before the reset), and this week's
    samples (state/usage-samples.jsonl) thinned to SERIES_MAX. None when no reading stands. A week's use only grows until
    its reset, so the series is its running high: a stray low sample (the file holds some) draws no dip."""
    from sampo import budget
    now = time.time() if now is None else now
    w, rows = budget.forecast(now).get("seven_day"), budget.samples()
    if not isinstance(w, dict) or w.get("used") is None:
        last = rows[-1] if rows else None
        if last is not None:
            same = [float(e["used"]) for e in rows if abs(float(e["resets"]) - float(last["resets"])) < 3600]
            last = dict(last, used=max(same))
        w = _week_from_sample(last, now, budget.READ_STALE_S)
        if w is None:
            return None
    resets = w.get("resets_at")
    xs = list(itertools.accumulate((float(e["used"]) for e in rows
                                    if resets is None or abs(float(e["resets"]) - resets) < 3600), max))
    if len(xs) > SERIES_MAX:
        xs = [xs[int(i * (len(xs) - 1) / (SERIES_MAX - 1))] for i in range(SERIES_MAX)]
    return {"used": round(float(w["used"]), 1), "gone": w.get("gone"), "projected": budget.figure(w),  # T-14080: blended
            "resets_at": _iso_of(resets), "full_at": _iso_of(w.get("full_at")),
            "read_at": _iso_of(budget._windows(now).get("read") or (rows[-1]["ts"] if rows else None)),
            "series": [round(x, 1) for x in xs]}


def _week_from_sample(row, now, stale_s):
    """T-13761: the newest weekly usage sample as forecast()'s seven_day shape, when the statusline snapshots at hand
    carry no weekly figure (the newest sessions are headless, say): a sample no older than stale_s whose week has not
    reset, projected at its pace so far. None otherwise."""
    span = 7 * 86400
    try:
        ts, used, resets = float(row["ts"]), float(row["used"]), float(row["resets"])
    except (TypeError, KeyError, ValueError):
        return None
    if not (math.isfinite(used) and now - ts <= stale_s and resets > now):
        return None
    left = min(resets - now, span)
    gone = span - left
    rate = used / gone if gone > 0 else 0
    full_at = now + (100 - used) / rate if rate and used < 100 else None
    return {"used": used, "resets_at": resets, "projected": round(used + rate * left, 1),
            "full_at": full_at if full_at is not None and full_at < resets else None, "gone": round(gone / span, 4)}


def _focus_feed(projects):
    """T-13761: the task in focus on this machine: the active brief of a project's main checkout, the most recently
    updated one; its stage, steps (the current one's words) and acceptance criteria (how many checked, the first few)."""
    best = None
    for p in projects:
        b = c.active_brief(_briefs(p), p.lane)
        if b and (best is None or str(b.meta.get("updated") or "") > str(best[1].meta.get("updated") or "")):
            best = (p, b)
    if not best:
        return None
    p, b = best
    steps, acs = b.steps(), b.acceptance()
    cur = next((s for s in steps if s.current), None) or next((s for s in steps if not s.done), None)
    return {"project": p.slug, "id": b.id, "title": _cut(b.title, 200), "type": b.type, "tier": b.tier,
            "stage": c.stage(b, c.effective_autonomy(p), root=p.root),
            "steps_done": sum(1 for s in steps if s.done), "steps_total": len(steps),
            "step_text": _cut(cur.text, 160) if cur else None,
            "criteria_done": sum(1 for a in acs if a.checked), "criteria_total": len(acs),
            "criteria": [{"text": _cut(a.text.split(" — verify")[0], 140), "ok": bool(a.checked)} for a in acs[:CRITERIA_MAX]]}


def _guard_feed(slugs):
    """T-13761: the guard's last hour across these projects (board.guard_all): calls let through, refused, top rules."""
    from sampo import board
    g = board.guard_all(slugs)
    return {"window_s": 3600, "allowed": int(g.get("allowed") or 0), "refused": int(g.get("refused") or 0),
            "rules": [{"rule": _cut(r.get("rule"), 40), "n": int(r.get("n") or 0)} for r in (g.get("rules") or [])[:3]]}


def _queue_feed(projects):
    """A bounded preview in rounds, preserving each project's own run order.
    One large backlog or unreadable project must not hide the next project."""
    groups, failed = [], False
    for p in projects:
        try:
            rows = [dict(r, title=_cut(r["title"], 120), project=p.slug) for r in queue(p)]
        except Exception:  # like the lane collector, isolate a failed project
            failed = True
            continue
        if rows:
            groups.append(rows)
        if len(groups) >= QUEUE_MAX:
            break
    if not groups and failed:
        return None
    in_order = (r for batch in itertools.zip_longest(*groups) for r in batch if r is not None)
    return list(itertools.islice(in_order, QUEUE_MAX))


def _gates_feed(projects):
    """T-11208: the newest GATES_MAX trains' gates of the last day across these projects, oldest first: {train, gate,
    result}, pass when the train landed a lane, fail when its gate let none through."""
    out, since = [], _iso_of(time.time() - LANDED_H * 3600)
    for p in projects:
        for e in c.ledger_events(p, ("land_train",), since=since):
            d = e.get("data") if isinstance(e, dict) and isinstance(e.get("data"), dict) else {}
            start = _num(d.get("start"))
            if start is not None:
                kind = d.get("gate_kind")
                out.append((start, {"train": f"{p.slug}-{int(start)}", "gate": _cut(kind, 20) if kind else "suite",
                                    "result": "pass" if d.get("lanes") else "fail"}))
    return [row for _, row in sorted(out, key=lambda x: x[0])[-GATES_MAX:]]


GATES_MAX, TESTS_MAX = 24, 60
_TEST_ID = re.compile(r"(test_\w+)(?:\.([A-Za-z_]\w*))?(?:\.\w+)?")


def _load_feed():
    """T-11208, T-11481: this machine's CPU load (the 1-minute average over its CPUs), memory in use and the state disk's use, each a
    percentage; one that cannot be read is left out."""
    out = {}
    got = c.host_load()
    if got and got[1] > 0:
        out["cpu"] = min(100, round(100 * got[0] / got[1]))
    try:
        total = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") / 1048576
        out["mem"] = round(100 * (1 - c._mem_available_mb() / total))
    except (OSError, ValueError, StopIteration, ZeroDivisionError):
        pass
    try:
        st = os.statvfs(c.state_dir())
        out["disk"] = round(100 * (1 - st.f_bavail / st.f_blocks))
    except (OSError, ZeroDivisionError):
        pass
    return out or None


def _test_procs(proc=None):
    """[(argv, cwd)] of the processes that run a test class here (python) or send one to a test worker (its client). A
    test child's argv holds its whole boot script, so it is read past _procs' 4 KB. T-15067: from ps and lsof where there
    is no /proc."""
    out, proc = [], proc or PROC
    if not os.path.isdir(proc):
        from sampo import lanes
        found = [(n, args.split()) for n, args in _ps_procs() if "test_" in args]
        cwds = dict(lanes.proc_table() or []) if found else {}
        return [(argv, cwds[n]) for n, argv in found if n in cwds]
    for n in os.listdir(proc):
        if not n.isdigit():
            continue
        try:
            with open(os.path.join(proc, n, "cmdline"), "rb") as f:
                argv = [a.decode("utf-8", "replace") for a in f.read(1 << 16).split(b"\0") if a]
            if argv and any("test_" in a for a in argv):
                out.append((argv, os.readlink(os.path.join(proc, n, "cwd"))))
        except OSError:
            continue
    return out


def _tests_feed(projects, hidden, procs=None):
    """T-11208: the test slots of this machine and the test classes running now, each with where it runs: `here`, or the
    name of the test worker its class was sent to. A class run here in a tree no shown project owns is a count without its
    name; a sent class carries no tree, so its name shows only while no project is hidden."""
    from sampo import cli, workers
    pool = cli._run_timing()
    folder, n = pool.slot_path(), min(pool.slot_count(), 1024)
    used = len(pool.slot_holders(folder, n)) if pool.fcntl and os.path.isdir(folder) else 0
    boxes = [(name, {str(e.get(k)) for k in ("address", "pod") if e.get(k)}, os.path.basename(str(e.get("client") or "kith")))
             for name, e in workers.registry()["workers"].items()]
    roots = [os.path.realpath(p.root) for p in projects]
    rows, private = {}, 0
    for argv, cwd in _test_procs() if procs is None else procs:
        exe, where = os.path.basename(argv[0]), None
        if exe.startswith("python"):
            ids = [m for m in map(_TEST_ID.fullmatch, argv[1:]) if m] if any("unittest" in a for a in argv) else []
            where, known = "here", any(cwd == r or cwd.startswith((r + os.sep, r + ".lanes" + os.sep)) for r in roots)
        else:
            where = next((name for name, at, client in boxes if exe in ("ssh", client) and at & set(argv)), None)
            ids, known = [m for m in _TEST_ID.finditer(" ".join(argv)) if m[2] and m[2] != "py"] if where else [], not hidden
        for m in ids[:4]:
            if known:
                rows[(f"{m[1]}.{m[2]}" if m[2] else m[1], where)] = None
            else:
                private += 1
    return {"slots": n, "used": used, "private": private,
            "running": [{"class": _cut(k, 120), "on": w} for k, w in sorted(rows)[:TESTS_MAX]]}


def _test_colours(projects):
    """T-11284: the test classes of these projects by their last run: the failing ones by name (a trunk's red classes, else
    the module), and how many modules are green."""
    from sampo import board
    failing, green = [], 0
    for p in projects:
        part = board.part_tests(p)
        red = list(part["trunk_classes"])
        whole = {x.split(".")[0] for x in red}
        failing += red + [m["name"] for m in part["modules"] if m["state"] == "fail" and m["name"] not in whole]
        green += sum(m["state"] == "cached" for m in part["modules"])
    return {"failing": failing[:FEED_ROWS], "green": green}


def _machine_feeds(projects, hidden):
    """T-11208: load and tests, read with each report (the live map shows them move), None when unread. The tests' colours
    move with a run and cost a read of each project's verdicts, so they are kept FEED_S."""
    shown = tuple(sorted(p.slug for p in projects))
    out = {}
    for key, fn in (("load", _load_feed), ("tests", lambda: _tests_feed(projects, hidden)),
                    ("colours", lambda: _cached(("report-colours", shown), FEED_S, lambda: _test_colours(projects)))):
        try:
            out[key] = fn()
        except Exception:  # noqa: BLE001 — as feeds(): a feed that will not read is None, never a failed report
            out[key] = None
    colours = out.pop("colours")
    if out["tests"] is not None or colours:
        out["tests"] = {**(colours or {}), **(out["tests"] or {})}
    return out


def _jobs_feed(projects):
    """T-11284: each project's own registered jobs that run now: how far each is, its time against its typical, its last
    line. Only a registered job is named, never a command of the process list (it could be a sensitive project's)."""
    terms = c.private_terms()

    def text(value, width):
        return c.fit(c.redact_local(c.redact(c.plain(str(value or ""))), terms), width)
    out = []
    for p in projects:
        for r in jobs(p, include=lambda pid, cmd: False):
            g = r.get("progress") if isinstance(r.get("progress"), dict) else None
            out.append({"project": p.slug, "kind": text(r.get("kind"), 32), "name": text(r.get("name"), 60),
                        "since": r.get("since"), "elapsed": r.get("elapsed"), "typical": r.get("typical"), "ratio": r.get("ratio"),
                        "last": text(r.get("last"), 120), "progress": g and {k: g.get(k) for k in ("done", "total", "eta_s")}})
    return out[:FEED_ROWS]


RUN_FILES, RUN_BYTES, RUN_DAYS = 8, 512 * 1024, 14  # T-2740: the newest `sampo code` histories one report reads, and how much of each


def code_runs(path):
    """T-2740: the runs one task's `sampo code` history (code/T-N.events.jsonl) holds, oldest first: when each started, how it
    ended (closed, blocked, error, or open: it runs or was killed), the steps and fix rounds it began, how many of its
    actions were refused, and how many of the checks it ran last passed. Counts only: no command, prompt or diff."""
    out, run, checks = [], None, {}
    try:
        with open(path, "rb") as f:
            f.seek(max(0, os.fstat(f.fileno()).st_size - RUN_BYTES))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return []
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        kind = e.get("event") if isinstance(e, dict) else None
        if kind == "start":
            run, checks = {"task": os.path.basename(path).split(".")[0], "at": _iso_of(e.get("ts")), "state": "open", "steps": 0,
                           "fixes": 0, "refused": 0, "checks": 0, "passed": 0}, {}
            out.append(run)
        elif run is None:
            continue  # the cut of the tail: this run's start is not in it
        elif kind in ("step", "fix"):
            run["steps" if kind == "step" else "fixes"] += 1
        elif kind == "action":
            run["refused"] += e.get("result") == "refused"
        elif kind == "verify" and e.get("label") == "verify":
            checks[str(e.get("criterion"))] = e.get("exit") == 0
            run.update(checks=len(checks), passed=sum(checks.values()))
        elif kind in c.RUN_ENDS:
            run["state"] = kind
    return out


def _runs_feed(projects):
    """T-2740: the newest `sampo code` runs of these projects, for the hub's task pages."""
    found = []
    for p in projects:
        try:
            with os.scandir(os.path.join(p.dir, "code")) as it:
                found += [(e.stat().st_mtime, e.path) for e in it if re.fullmatch(r"T-\d+\.events\.jsonl", e.name)]
        except OSError:
            continue
    keep = sorted(f for f in found if f[0] > time.time() - RUN_DAYS * 86400)[-RUN_FILES:]
    return [r for _, path in keep for r in code_runs(path)][-FEED_ROWS:]


def _asks_feed(projects):
    """T-10555: the asks whose stage names the page channel, for the hub's Queue page to list. Told there, never answered there."""
    from sampo import hitl
    return [r for p in projects for r in hitl.page_asks(p)][:FEED_ROWS]


def _bigs_feed(projects):
    """T-11284: each project's open big tasks (T-4223): children done of all, the wave, and a mark per child."""
    from sampo import board
    return board.once_each([{"project": p.slug, "id": t["id"], "title": _cut(t["title"], 80), "tier": t["tier"], "done": t["done"],
             "total": t["total"], "wave": t["wave"], "waves": t["waves"],
             "children": [{"id": k["id"], "status": k["status"]} for k in t["children"]]}
            for p in projects for t in board.part_bigs(p) if t["status"] not in c.CLOSED])[:QUEUE_MAX]


def feeds(hidden, registry=None):
    """T-13761: the overview feeds of report(), each None when it cannot be read (one unreadable feed hides no other).
    report() passes the registry it has already read, so the projects are read once per report (T-12236)."""
    def build():
        reg = c.all_projects() if registry is None else registry
        projects = [p for p, meta in reg if p.slug not in hidden]
        out = {}
        for key, fn in (("landed", lambda: _merge_landed([landed(p) for p in projects])),
                        ("spend_day", lambda: _spend_day(hidden)), ("allowance", _allowance),
                        ("focus", lambda: _focus_feed(projects)), ("guard", lambda: _guard_feed([p.slug for p in projects])),
                        ("queue", lambda: _queue_feed(projects)), ("gates", lambda: _gates_feed(projects)),
                        ("jobs", lambda: _jobs_feed(projects)), ("bigs", lambda: _bigs_feed(projects)),
                        ("runs", lambda: _runs_feed(projects)), ("asks", lambda: _asks_feed(projects))):
            try:
                out[key] = fn()
            except Exception:  # noqa: BLE001 — a feed that will not read is None, never a failed report
                out[key] = None
        return out
    return _cached(("report-feeds", tuple(sorted(hidden))), FEED_S, build)


def _merge_landed(rows):
    """Each project's landed() as one: landings merged by time, lanes and trains summed, the newest train's left_out."""
    rows = [r for r in rows if r]
    if not rows:
        return None
    lands = sorted((x for r in rows for x in r["landings"]), key=lambda x: x["at"])[-LANDINGS_MAX:]
    mids = [r["min_per_lane"] for r in rows if r["min_per_lane"] is not None]
    lo = [r["left_out"] for r in rows if r["left_out"] is not None]
    return {"window_h": LANDED_H, "lanes": sum(r["lanes"] for r in rows), "landings": lands,
            "trains": sum(r["trains"] for r in rows), "left_out": max(lo) if lo else None,
            "min_per_lane": round(sorted(mids)[len(mids) // 2]) if mids else None}


def _system():
    """T-12776: this machine's system ('Linux 7.3.5') and Sampo's version, for the hub's Machines page."""
    import platform
    try:
        with open(os.path.join(c.PLUGIN_ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            ver = str(json.load(f).get("version") or "")
    except (OSError, ValueError, AttributeError):
        ver = ""
    kind = platform.system() or "unknown"
    rel = platform.release().split("-")[0]
    return (f"{kind} {rel}".strip() if rel else kind), (ver or "unknown")


def report():
    """T-12236: what this machine posts to the Factory hub, in the shapes the native views read: sessions, lanes, trains,
    tasks and usage. Built from machine()'s snapshot and each project's own collectors (lanes, train_hold, _closed_today),
    so each is read once for the live page and once for the hub, never copied. A sensitive project contributes no lane,
    train, task count or spend row; its name is only what machine() already shows. Its session has no project name on
    the hub. The result is cached CACHE_S seconds.
    T-13761: it also carries the overview feeds (feeds(): landed, spend_day, allowance, focus, guard, queue; T-11208: gates;
    T-11284: the live map's jobs and bigs; T-2740: runs for a task's page; T-10555: asks) and _machine_feeds()'s load and
    tests, each None when it cannot be read; a sensitive project adds nothing to any of them."""
    registry, stamp = _machine_registry()

    def build():
        token = _FRAME_BRIEFS.set({})
        try:
            return collect()
        finally:
            _FRAME_BRIEFS.reset(token)

    def collect():
        from sampo import train
        base = _machine(registry, stamp)
        hidden = {p.slug for p, meta in registry if meta.get("sensitive")} | c.unreadable_slugs(registry)  # T-12452
        lanes_out, trains, done, at_work = [], [], 0, 0
        for p, meta in registry:
            if p.slug in hidden:
                continue
            try:  # one unreadable train record (a bad at, lanes not a list of ids) doesn't hide the rest
                held = train.train_hold(p)
                tid = f"{p.slug}-{int(held['at'])}" if held else None
                in_train = set(held["lanes"]) if held else set()
            except Exception:
                held, tid, in_train = None, None, set()
            if held:
                trains.append({"id": tid, "state": "running", "started": held["at"]})
            try:
                rows = lanes(p, for_report=True)
            except Exception:
                rows = []
            for r in rows:
                step, steps = _steps(r["step"])
                lane = {"task": r["task"], "title": _cut(r["title"], 300), "project": p.slug, "stage": r["stage"],
                        "model": r["model"] or "not briefed", "started": r["since"], "step": step, "steps": steps}
                if r.get("stage") in AT_WORK and not r.get("waiting"):
                    at_work += 1
                if r["task"] in in_train:
                    lane["train"] = {"id": tid}
                if r.get("head"):  # T-10619: the tip; the hub's lane.commit reads a moved one
                    lane["head"] = r["head"]
                if r.get("why"):
                    lane["why"] = r["why"]
                lanes_out.append(lane)
            try:
                done += len(_closed_today(p))
            except Exception:
                pass
        queued = sum(r.get("queue", 0) for r in base["projects"] if not r.get("sensitive"))
        blocked = sum(1 for lane in lanes_out if lane["stage"] == "blocked")
        tasks = {"active": at_work, "queued": queued, "blocked": blocked, "done_today": done}
        system, version = _system()
        # T-14681: the local machine page names quiet projects. Keep that cached snapshot intact.
        sessions = [dict(s, project=None) if s["project"] in hidden else s for s in base["sessions"]]
        return {"at": base["at"], "os": system, "version": version, "sessions": sessions, "lanes": lanes_out,
                "trains": trains, "tasks": tasks, "usage": _spend_rows(hidden), **feeds(hidden, registry),
                **_machine_feeds([p for p, _ in registry if p.slug not in hidden], hidden)}
    return _cached("report", CACHE_S, build, stamp=stamp)


def resolve(default, slug):
    """T-3023: the project ?project= names (None: unknown, or sensitive and not the server's own); no slug: the newest
    live session's project, else the server's own."""
    from sampo import bus
    asked = bool(slug)
    if not asked:
        try:
            slug = next((s["project"] for s in bus.live() if s.get("project")), None)
        except Exception:
            slug = None
    if slug == default.slug:
        return default
    for p, meta in c.all_projects():
        if p.slug == slug:
            if meta.get("sensitive"):
                break
            return p
    return None if asked else default  # a busiest session's project that is gone or hidden: the server's own


_LOOP = {"127.0.0.1": ("0100007F", "0000000000000000FFFF00000100007F"), "::1": ("00000000000000000000000001000000",)}


def peer_uid(caddr, cport, sport, root=PROC, saddr="127.0.0.1"):
    """T-3023: the uid owning the client-side socket of a loopback connection, from root/net/tcp and tcp6 (IPv4-mapped
    rows too). T-3027: the row's local address must be the client's own (caddr:cport) and its remote end the server
    (saddr:sport): matching ports alone let another uid connect from 127.0.0.2 with the user's port number and inherit
    the user's uid. Exactly one such row, else None: the link's cookie answers, as it always does where there is no /proc."""
    mine, server = _LOOP.get(caddr), _LOOP.get(saddr)
    if not mine or not server:
        return None
    hits = []
    for name in ("tcp", "tcp6"):
        try:
            with open(os.path.join(root, "net", name), encoding="ascii", errors="replace") as f:
                lines = f.read(4 << 20).splitlines()[1:]
        except OSError:
            continue
        for line in lines:
            f = line.split()
            try:
                (la, lp), (ra, rp) = f[1].split(":"), f[2].split(":")
                if la.upper() in mine and int(lp, 16) == cport and ra.upper() in server and int(rp, 16) == sport:
                    hits.append(int(f[7]))
            except (ValueError, IndexError):
                continue
    return hits[0] if len(hits) == 1 else None


# ---------------------------------------------------------------- the server

PLACEHOLDER = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Sampo live</title></head><body>'
               '<h1>Sampo live</h1><p>The page files (plugin/web/live) are not here; /api/state has the data.</p></body></html>')


ACT_MAX, ACT_TIMEOUT, NOTE_MAX = 4096, 30, 2000
SLOW_ACT_TIMEOUT = 150  # sampo resume re-runs the last green check (up to 120 s)


def act_token(server):
    """T-3026: stateless, so no number of page loads evicts it; derived from the server's secret, put in the page's HTML
    only (a cross-origin page can't read it)."""
    return hmac.new(server.session.encode(), b"sampo-live-act", "sha256").hexdigest()
ACTIONS = {  # T-3026: action -> (needs a project, the sampo argv); nothing else runs, and no shell
    "drive_on": (True, ["drive", "on"]), "drive_off": (True, ["drive", "off"]), "checkpoint": (True, ["checkpoint"]),
    "resume": (True, ["resume"]), "pause_now": (False, ["pause", "on", "--now"]), "pause_off": (False, ["pause", "off"]),
    "note": (False, None), "board_layout": (False, None), "board_layout_reset": (False, None),
    "works_pick": (False, ["works", "pick"]),  # T-3111: the user's verdict on one work of the gallery
    "lane_reply": (True, None),  # T-3345: the phone's answer to a lane's open andon
    "say": (True, None)}  # T-8398: the console's typed request (the same writer as `sampo say`)


def _run(argv, p):
    """The exit code of `sampo ARGV` as a child process (no shell, no stdin, a timeout; 124 on it, 127 if it can't start)."""
    try:  # its own process group, so a timeout kills what the verb started too
        child = subprocess.Popen([sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), *argv], cwd=p.root,
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 start_new_session=True)
    except OSError:
        return 127
    try:
        return child.wait(timeout=SLOW_ACT_TIMEOUT if argv[0] == "resume" else ACT_TIMEOUT)
    except subprocess.TimeoutExpired:
        try:
            killsafe.killpg(child.pid, signal.SIGKILL)
        except OSError:
            pass
        child.wait()
        return 124


def _board_layout(default, body, data):
    """T-3739: the Board's edit mode saves (board_layout: {scope, project?, layout}, the page's whole layout) or resets
    (board_layout_reset: {scope, project?}) a scope's layout in this process, no child: 400 naming the bad field, else
    a live_act row of action, scope and project (never the layout) and the snapshots rebuilt so the next one shows it."""
    from sampo import board as b
    scope, p = body.get("scope"), None
    if scope not in ("global", "project"):
        return 400, {"ok": False, "error": "scope: global or project"}
    if scope == "project":
        slug = body.get("project")
        p = resolve(default, slug) if isinstance(slug, str) and slug and slug != "all" else None
        if p is None:
            return 400, {"ok": False, "error": "unknown project"}
    try:
        if data["action"] == "board_layout":
            b.layout_set(scope, p, body.get("layout"), replace=True, base=body.get("base"), before=body.get("before"))
        else:
            b.layout_reset(scope, p)
        code = 0
    except ValueError as e:
        return 400, {"ok": False, "error": str(e)[:300]}
    except Exception as e:  # a busy lock or a full disk: said, not a dropped connection
        return 500, {"ok": False, "error": f"layout not saved: {type(e).__name__}"}
    with _LOCK:
        for k in [k for k in _CACHE if k[0] == "snap"]:
            _CACHE.pop(k, None)
    data.update(scope=scope, project=p.slug if p else None, exit=code)
    c.log_event(p or default, "live_act", data=data)
    return 200, {"ok": True, "exit": code, "action": data["action"]}


def _andons(p):
    """T-3345: [(task, the andon's first line)] for the open lanes of one project (the lane's own ANDON.md, redacted)."""
    return list(c.andons(c.load_briefs(p)))


def _andon_replies(p, briefs):
    """T-3345: the reply targets of one project: {project, task, text} per open andon, text cut to 240 characters.
    A failed read leaves the project's row alone and no targets."""
    try:
        return [{"project": p.slug, "task": t, "text": x[:240]} for t, x in c.andons(briefs)]
    except Exception:
        return []


def act(default, body):
    """T-3026: (status, JSON) for a checked POST body {action, project?, session?, text?, confirmed?}. 400 for anything not
    in ACTIONS, an unknown or hidden (sensitive) project or session, a bad note or an unconfirmed pause now; each act that
    ran is a `live_act` ledger row of action, project and exit (a note: its length, never the text)."""
    if not isinstance(body, dict) or not isinstance(body.get("action"), str) or body["action"] not in ACTIONS:
        return 400, {"ok": False, "error": "unknown action"}
    name = body["action"]
    needs, argv = ACTIONS[name]
    if name == "pause_now" and body.get("confirmed") is not True:
        return 400, {"ok": False, "error": "pause now needs confirmed: true"}
    p, data = default, {"action": name}
    if name == "works_pick":  # T-3111: the id names a file and rides the command line, so only a plain work id gets through
        from sampo import worksgallery
        wid, label = body.get("id"), body.get("label")
        if not worksgallery.valid_id(wid) or not isinstance(label, str) or label not in worksgallery.VERDICTS:
            return 400, {"ok": False, "error": "a pick needs a work id and a label: pick, veto or clear"}
        argv, data = argv + [wid, label], {"action": name, "id": wid, "label": label}
    if needs:
        slug = body.get("project")
        p = resolve(default, slug) if isinstance(slug, str) and slug else None
        if p is None:
            return 400, {"ok": False, "error": "unknown project"}
    if name == "note":
        from sampo import bus
        text, sid = body.get("text"), body.get("session")
        if not isinstance(text, str) or not text.strip() or len(text) > NOTE_MAX or not isinstance(sid, str) or not sid:
            return 400, {"ok": False, "error": "a note needs a session and 1-2000 characters"}
        try:
            hit = [s for s in bus.live() if str(s.get("session_id", "")).startswith(sid)]
        except Exception:
            hit = []
        hidden = {q.slug for q, meta in c.all_projects() if meta.get("sensitive")}
        if len(hit) != 1 or not hit[0].get("project") or hit[0]["project"] in hidden:
            return 400, {"ok": False, "error": "unknown session"}
        try:
            bus.send(hit[0]["session_id"], text, kind="note", sender="live")
            code = 0
        except Exception:
            code = 1
        data.update(len=len(text), session=str(hit[0]["session_id"])[:8])
    elif name == "lane_reply":  # T-3345: bus send to the lane's own address; only a lane with an open andon takes one
        from sampo import bus
        task, text = body.get("task"), body.get("text")
        if not isinstance(task, str) or not isinstance(text, str) or not text.strip() or len(text) > NOTE_MAX:
            return 400, {"ok": False, "error": "a reply needs a lane's task and 1-2000 characters"}
        if task not in {t for t, _ in _andons(p)}:
            return 400, {"ok": False, "error": "no open andon on that lane"}
        try:
            bus.send(f"lane-{task}", text, kind="note", sender="live")
            code = 0
        except Exception:
            code = 1
        data.update(len=len(text), task=task)
    elif name == "say":  # T-8398: a typed request to a session, task or all, through bus.say (no shell, no wake)
        from sampo import bus
        text, kind, to = body.get("text"), body.get("kind"), body.get("to")
        if not isinstance(text, str) or not text.strip() or len(text) > NOTE_MAX or kind not in bus._STEER_TYPES \
                or not isinstance(to, str) or not to:
            return 400, {"ok": False, "error": "a say needs a kind, a target and 1-2000 characters"}
        if p.slug in {q.slug for q, meta in c.all_projects() if meta.get("sensitive")}:
            return 400, {"ok": False, "error": "unknown project"}
        from sampo import cli
        try:
            bus.say(p, text.strip(), kind, to)
            code = 0
        except cli.UsageError as e:  # a refusal (a target that names no live session) is said, not a 500
            return 400, {"ok": False, "error": str(e)[:200]}
        data.update(len=len(text.strip()), kind=kind, to=to[:12])
    elif name in ("board_layout", "board_layout_reset"):
        return _board_layout(default, body, data)
    else:
        code = _run(argv + (["-p", p.slug] if needs else []), p)
        data.update(project=p.slug if needs else None)
    data["exit"] = code
    c.log_event(p, "live_act", data=data)
    return 200, {"ok": code == 0, "exit": code, "action": name}


def panel_for(default, query, recorded=None):
    """Resolve the requested view before looking up any drawing. Cache membership conveys no access. recorded: the entries
    of a recording (T-3870), which has one view and no project to resolve."""
    from sampo import boardkit
    if len(query) > 4096:
        return None
    args = urllib.parse.parse_qs(query, keep_blank_values=True)
    if set(args) - {"project", "key", "h", "scheme", "hide", "still", "body"} or any(len(v) != 1 for v in args.values()):
        return None
    slug, key, digest, scheme, hide = (args.get(k, [""])[0] for k in ("project", "key", "h", "scheme", "hide"))
    if (not re.fullmatch("[a-z][a-z0-9_-]{0,39}", key) or not re.fullmatch("[0-9a-f]{64}", digest)
            or scheme not in ("light", "dark") or (hide and slug != "all")):
        return None
    if recorded is not None:
        entries = recorded
    elif slug == "all":
        merged = snapshot_all(default, hidden=hide.split(",") if hide else ())
        # A slow slice may have outlived a privacy change in another project.
        current = {p.slug for p, meta in c.all_projects() if not meta.get("sensitive")}
        if any(row["slug"] not in current and not row["sensitive"] for row in merged["projects"]):
            return None
        entries = merged["board"]["kit"]
    else:
        project = resolve(default, slug)
        if project is None:
            return None
        # Rebind against current visibility even within the collector cache lifetime.
        selected = None if project.slug == default.slug else project.slug
        entries = _one_kit(snapshot(project), required=selected)
    if not any(e["key"] == key and e["hash"] == digest for e in entries):
        return None
    if "still" in args and args["still"] != ["1"]:
        return None
    body = boardkit.shape(args["body"][0]) if "body" in args else None
    if "body" in args and body is None:
        return None
    picture = boardkit.svg(key, scheme, digest, body)
    if picture and "still" in args:
        from sampo import panelmotion
        return panelmotion.frame(picture, 0)
    return picture


class Handler(settingsserve.Handler):
    CMD, PATHS = "sampo watch --web --url", ()  # the 403 names the command that prints a fresh link

    def _json(self, obj):
        self._send(200, json.dumps(obj, ensure_ascii=False), ctype="application/json; charset=utf-8")

    def _page(self, name="index.html"):
        nonce = secrets.token_urlsafe(16)
        try:
            with open(os.path.join(WEB, name), encoding="utf-8") as f:
                body = f.read().replace("__NONCE__", nonce)
        except OSError:
            body = PLACEHOLDER
        try:  # T-3055: the setting live_theme is the look a browser gets until its viewer picks one
            from sampo import smithtui
            theme = smithtui.load_config()[0].get("live_theme")
        except Exception:
            theme = None
        if theme == "forge":
            body = body.replace('data-theme="modern"', 'data-theme="forge"', 1)
        meta = f'<meta name="sampo-act" content="{act_token(self.server)}">'  # T-3026: the page sends it as X-Sampo-Nonce
        body = body.replace("</head>", meta + "</head>", 1) if "</head>" in body else meta + body
        self._send(200, body, nonce, csp=(f"default-src 'none'; script-src 'self' 'nonce-{nonce}'; style-src 'self' "
                                          f"'nonce-{nonce}'; img-src 'self' data:; font-src 'self'; connect-src 'self'; "
                                          "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"))

    def _static(self, name):
        ext = os.path.splitext(name)[1]
        try:
            if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*", name) or ext not in TYPES:
                raise OSError
            with open(os.path.join(WEB, name), "rb") as f:
                data = f.read(STATIC_MAX + 1)  # T-3015: one byte past the cap shows it is over; never a cut 200
            if len(data) > STATIC_MAX:
                return self._bad(413, f"over {STATIC_MAX} bytes")
            if ext in (".css", ".js", ".svg", ".json"):
                data = data.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            return self._send(404, "not found")
        self._send(200, data, ctype=TYPES[ext] + ("; charset=utf-8" if ext in (".css", ".js", ".svg", ".json") else ""))

    def _work(self, name):
        """T-3111: one work's render for a theme (<id>.light.svg), its clean source with its ink set, and no other file of the
        store. Untrusted drawing: the CSP gives it no network, no script and a sandbox, even if it is opened on its own."""
        from sampo import worksgallery
        hit = worksgallery.THEME_FILE.fullmatch(name)
        svg = worksgallery.render(hit.group(1), hit.group(2), dirname=worksgallery.store_dir(self.server.project)) if hit else None
        if svg is None:
            return self._send(404, "not found")
        self._send(200, svg, ctype="image/svg+xml; charset=utf-8", csp="default-src 'none'; sandbox")

    def _stream(self, p, all_=False):
        """T-5549: the view's frames (one builder for every stream of it); the first event at once, from the held frame."""
        srv = self.server
        with srv.once:
            if srv.streams >= STREAMS_MAX:
                return self._send(503, "too many streams")
            frames = _frames_of(srv, p, all_)
            srv.streams += 1
        try:
            self.send_response(200)
            for k, v in (("Content-Type", "text/event-stream"), ("Cache-Control", "no-store"), ("Connection", "close"),
                         ("Content-Security-Policy", "default-src 'none'"), ("X-Content-Type-Options", "nosniff")):
                self.send_header(k, v)
            self.end_headers()
            frames.subscribe()
            try:
                seen = 0
                while not srv.stop.is_set():
                    f, stale = frames.take(seen)
                    if f is None:
                        continue
                    seen = f.seq
                    self.wfile.write(b"event: state\ndata: " + (f.stale_body() if stale else f.body) + b"\n\n")
                    self.wfile.flush()
            finally:
                frames.unsubscribe()
        except (OSError, ValueError):
            pass  # the page went away
        finally:
            with srv.once:
                srv.streams -= 1
            self.close_connection = True

    def _allowed(self):
        """T-3023: a loopback peer whose socket is the server's own uid needs no link (Host is still checked); another uid,
        or none found, takes the token and cookie path. T-3063: a request a proxy has marked (Forwarded, X-Forwarded-*) came
        from beyond this machine however its socket reads, so it is refused outright."""
        if any(h.lower() == "forwarded" or h.lower().startswith("x-forwarded-") for h in self.headers.keys()):
            self._send(403, "refused: forwarded request")
            return None
        if (self.headers.get("Host") or "").lower() in self._mine():
            me = self.server.server_address[1]
            if peer_uid(self.client_address[0], self.client_address[1], me, saddr=self.server.server_address[0]) == os.getuid():
                return urllib.parse.urlsplit(self.path).path
        return super()._allowed()

    def _bad(self, status, why):
        self._send(status, json.dumps({"ok": False, "error": why}), ctype="application/json; charset=utf-8")

    def do_POST(self):
        """T-3026: POST /api/act. The browser's own uid passes _allowed, so these checks, in this order, are the whole CSRF
        defence: JSON only (a cross-site form can't send it without a preflight, which is never answered), Origin the
        server's own, the act token only this page's HTML carries. Nothing runs before all pass.

        Limit (T-3063, measured by test_each_act_refuses_an_attacker_and_runs_for_the_user): a forwarder the user runs
        (ssh -L, a VS Code port forward, socat) makes its remote clients look like the user's uid, so they pass _allowed.
        A forward onto another port or a proxy's header fails the Host / Forwarded checks; a same-port forward that adds
        nothing is a second copy of the user's own browser, and can load the page and its token: that one stays open."""
        path = self._allowed()
        if path is None:
            return
        if path != "/api/act":
            return self._send(404, "not found")
        if self.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin":  # a browser says cross-site when it is
            return self._bad(403, "refused: cross-site")
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if ctype != "application/json":
            return self._bad(403, "refused: JSON only")
        if (self.headers.get("Origin") or "").lower() not in [f"http://{h}" for h in self._mine()]:
            return self._bad(403, "refused: not posted from this page")
        if not hmac.compare_digest((self.headers.get("X-Sampo-Nonce") or "").encode("utf-8", "replace"),
                                   act_token(self.server).encode()):
            return self._bad(403, "refused: reload the page")
        size = self.headers.get("Content-Length") or ""
        if self.headers.get_all("Transfer-Encoding") or not (size.isascii() and size.isdigit()):  # any one, even empty: get() sees the first only
            return self._bad(411, "a Content-Length is required")
        if int(size) > ACT_MAX:
            return self._bad(413, f"over {ACT_MAX} bytes")
        try:
            body = json.loads(self.rfile.read(int(size)).decode("utf-8"))
        except (ValueError, RecursionError):
            return self._bad(400, "not JSON")
        status, out = act(self.server.project, body)
        self._send(status, json.dumps(out, ensure_ascii=False), ctype="application/json; charset=utf-8")

    def do_GET(self):
        path = self._allowed()
        if path is None:
            return
        if path == "/api/act":
            return self._bad(405, "POST only")
        if path == "/":
            return self._page()
        if path == "/works":  # T-3111: the gallery, with the act token its pick buttons send
            return self._page("works.html")
        if path == "/api/works":  # T-3111: a page of the list (?offset=N); the page asks for the next until it has them all
            from sampo import worksgallery
            query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get("offset", ["0"])[0]
            offset = int(query) if query.isascii() and query.isdigit() and len(query) <= 9 else 0  # ASCII only: '²' is a digit to isdigit, not to int
            return self._json(worksgallery.gallery(worksgallery.store_dir(self.server.project), offset=offset))
        if path.startswith("/works/"):
            return self._work(path[len("/works/"):])
        if path == "/api/panel":
            try:
                picture = panel_for(self.server.project, urllib.parse.urlsplit(self.path).query)
            except Exception:
                picture = None
            if picture is None:
                return self._send(404, "unknown panel")
            # The server keeps immutable pictures by content hash. The browser must reauthorize every request.
            return self._send(200, picture, ctype="image/svg+xml; charset=utf-8", csp="default-src 'none'; sandbox")
        if path in ("/api/state", "/api/stream", "/api/machine"):
            if path == "/api/machine":
                return self._json(machine())
            slug = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get("project", [""])[0]
            if slug == "all":  # T-3730
                return self._json(snapshot_all(self.server.project)) if path == "/api/state" else self._stream(
                    self.server.project, all_=True)
            p = resolve(self.server.project, slug)
            if p is None:
                return self._send(404, "unknown project")
            return self._json(snapshot(p)) if path == "/api/state" else self._stream(p)
        if path.startswith("/static/"):
            return self._static(path[len("/static/"):])
        self._send(404, "not found")


class RecordedHandler(Handler):
    """T-3870: the page fed one recorded snapshot, for a public shot: no project, machine or gallery of this host is read."""

    def do_GET(self):
        path = self._allowed()
        if path is None:
            return
        if path == "/":
            return self._page()
        if path.startswith("/static/"):
            return self._static(path[len("/static/"):])
        if path == "/api/state":
            return self._json(self.server.recorded)
        if path == "/api/panel":
            picture = panel_for(None, urllib.parse.urlsplit(self.path).query, recorded=self.server.recorded["board"]["kit"])
            if picture is None:
                return self._send(404, "unknown panel")
            return self._send(200, picture, ctype="image/svg+xml; charset=utf-8", csp="default-src 'none'; sandbox")
        if path != "/api/stream":  # /api/machine and the works are this host's own: a recording has none
            return self._send(404, "not in the recording")
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b"event: state\ndata: " + json.dumps(self.server.recorded).encode() + b"\n\n")
            self.wfile.flush()
            self.server.stop.wait()
        except OSError:
            pass  # the page went away
        self.close_connection = True

    def do_POST(self):
        self._send(403, "a recording takes no action")


@contextlib.contextmanager
def recorded(path):
    """T-3870: the live page's URL while it is fed the snapshot in the JSON file `path`; ValueError when it holds none."""
    try:
        with open(path, encoding="utf-8") as f:
            snap = json.load(f)
    except (OSError, ValueError, RecursionError) as e:
        raise ValueError(f"{path} can't be read as a JSON snapshot: {e}") from None
    if not isinstance(snap, dict) or not isinstance(snap.get("project"), dict) or not isinstance(snap.get("board"), dict):
        raise ValueError(f"{path} is no live page snapshot (an object with a project and a board, as /api/state answers)")
    from sampo import boardkit
    # The pictures are drawn from the snapshot by today's kit: a recorded kit names pictures this process never drew.
    slug = str(snap["project"].get("slug") or "")
    snap["board"] = dict(snap["board"], kit=boardkit.panels(snap, ctx={"machine": {"projects": [
        {"slug": slug, "name": slug, "sensitive": False}]}}))
    server, _ = settingsserve.make(handler=RecordedHandler)
    server.recorded, server.stop = snap, threading.Event()
    server.handle_error = lambda request, client_address: None  # a page closed in mid-request is no fault to print
    threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/"
    finally:
        server.stop.set()
        server.shutdown()
        server.server_close()


def _session(p):
    """T-3021: the cookie's secret outlives a restart (a deploy, the systemd unit): an open tab keeps working. Kept 0600
    in the project's state; the URL's token still works once per start."""
    path = os.path.join(p.dir, "live.session")
    # T-14291: one flock on a sidecar (never unlinked) across the read and the create, so two starts can't each write a
    # secret and return a different one; closing the descriptor releases it
    lock = os.open(path + ".lock", os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return _session_under_lock(path)
    finally:
        os.close(lock)


def _session_under_lock(path):
    try:  # T-13998: read and chmod through O_NOFOLLOW: a link planted at the name is never read or re-moded
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        with os.fdopen(fd, encoding="utf-8") as f:
            s = f.read().strip()
            if len(s) >= 40:
                os.fchmod(f.fileno(), 0o600)
                return s
    except OSError:
        pass
    s = secrets.token_urlsafe(32)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(s)
    os.chmod(path, 0o600)
    return s


def make(p, port=0):
    """A server bound to 127.0.0.1 (port 0: a random one), not yet serving: (server, the URL's one-time token)."""
    server = settingsserve.Server(("127.0.0.1", port), Handler)
    server.token, server.session = secrets.token_urlsafe(32), _session(p)
    server.once, server.project, server.last = threading.Lock(), p, time.monotonic()
    server.stop, server.streams = threading.Event(), 0
    server.frames = {}  # T-5549: the views' Frames, by view (made by the first stream of each)
    return server, server.token


def url_path(p):
    return os.path.join(p.dir, "live.url")


def write_url(p, url):
    c.write_atomic(url_path(p), url + "\n", mode=0o600)  # T-13998: the temp file is 0600 before the token is written
    os.chmod(url_path(p), 0o600)  # the URL holds a token that opens the page (an older file keeps its own mode)


def _url(server):
    return f"http://127.0.0.1:{server.server_address[1]}/?t={server.token}"


RELOAD_S = 30  # T-3852: how often the server looks for new code of its own


def _code_id():
    """The committed plugin tree's id: changes when a merge changes Sampo's code ('' outside git)."""
    return (c._git(c.PLUGIN_ROOT, "rev-parse", "HEAD:./", timeout=10, fail="") or "").strip()


def _again(argv, port):
    """argv for the re-exec, pinned to the port it serves, so an open tab reconnects (its cookie outlives it, T-3021)."""
    return argv if any(a == "--port" or a.startswith("--port=") for a in argv) else [*argv, "--port", str(port)]


def serve(server, stop=None):
    """Answer requests until `stop` is set; a spent token is replaced and live.url rewritten. No idle timeout.
    T-3852: returns with server.reload set once the committed plugin code changed, for cmd_live to re-exec."""
    stop = server.stop = stop or server.stop
    server.timeout, server.reload = 0.5, False
    code, looked = _code_id(), time.monotonic()
    try:
        while not stop.is_set():
            if time.monotonic() - looked >= RELOAD_S:
                looked = time.monotonic()
                if code and _code_id() not in ("", code):
                    server.reload = True
                    break
            server.handle_request()
            with server.once:
                if server.token is None:
                    server.token = secrets.token_urlsafe(32)
                    if server.project is not None:
                        write_url(server.project, _url(server))
    finally:
        stop.set()  # open streams end
        with server.once:  # T-5549: and the frame builders stop with them
            views = list(getattr(server, "frames", {}).values())
        for f in views:
            f.close()
        server.server_close()


def cmd_live(args):
    from sampo import cli
    p = cli.resolve(args, create=False)
    if args.url:
        try:
            with open(url_path(p), encoding="utf-8") as f:
                print(f.read().strip())
            return 0
        except OSError:
            raise cli.UsageError("sampo watch --web isn't running here (sampo watch --web starts it)") from None
    from sampo import procs
    procs.record("live")  # T-10429: the code this page runs, so sampo procs --stale can name it once trunk moves past it
    server, _ = make(p, args.port or 0)
    write_url(p, _url(server))
    print(f"Sampo live: {_url(server)}\n(read-only, 127.0.0.1 only; the link works once, `sampo watch --web --url` prints a fresh one; "
          "Ctrl-C stops it)", flush=True)
    stop = threading.Event()
    old = signal.signal(signal.SIGTERM, lambda *a: stop.set())
    try:
        serve(server, stop)
    except KeyboardInterrupt:
        pass
    finally:
        signal.signal(signal.SIGTERM, old)
        try:
            os.remove(url_path(p))
        except OSError:
            pass
    if server.reload and not os.environ.get("FOREMAN_NO_BACKGROUND"):  # T-3852: same pid (systemd's unit), new code
        print("new code: restarting", flush=True)
        os.execv(sys.executable, [sys.executable, *_again(sys.argv, server.server_address[1])])
    print("stopped", flush=True)
    return 0
