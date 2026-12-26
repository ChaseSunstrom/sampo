"""T-13806: Sampo's built-in sampling profiler, for every Sampo process at once: hooks, CLI verbs, the run, lands,
closes and tests. `sampo flame on --minutes N` writes an expiry; while it holds, every process that imports sampo.py
(bin/sampo, bin/fm and hooks/hook import it first; one stat) samples its own threads' stacks every few ms and writes them as
folded stacks when it ends. `sampo flame report` merges them per entry point (hook PostToolUse, sampo task finish, …)
into a ranked table and a flame graph per entry, so a bottleneck is named by its function and its share of the wall
time, waits included (a thread blocked on a lock, a subprocess or the disk is sampled where it waits).

Pure Python, no ptrace or perf (this kernel refuses both to a user), so it works under the fence and the sandbox. Off,
it costs one stat per process; on, about 1-3% (a thread that wakes every interval and walks each frame chain)."""
import collections
import html
import os
import re
import sys
import threading
import time

_cache = os.environ.get("XDG_CACHE_HOME", "")
if not os.path.isabs(_cache):
    _cache = os.path.join(os.path.expanduser("~"), ".cache")
ROOT = os.path.join(_cache, "sampo", "profile")
UNTIL = os.path.join(ROOT, "until")
ALWAYS = os.path.join(ROOT, "always")  # T-13815: "N": with no window open, 1 process in N samples itself, slower
RUNS = os.path.join(ROOT, "runs")
INTERVAL = 0.005  # seconds between samples (FOREMAN_PROFILE_INTERVAL or SAMPO_PROFILE_INTERVAL overrides)
ALWAYS_INTERVAL = 0.02  # T-13815: the always-on mode's sampling interval (a quarter of the window's cost)
KEEP_HOURS = 48  # T-13815: hour folders older than this are removed by the always-on mode's own processes
ALWAYS_EVERY = 50  # T-13815: the always-on mode's default N (~15k sampled processes a day here, ~600 MB kept 48 h)
MAX_MINUTES = 240
FLUSH = 2.0  # a long process rewrites its file this often, so a kill loses at most this much
_TASK = r"(?<![\w-])(T-\d+)(?![\w-])"  # a task id as a word (compiled on use: the hook path compiles no pattern at import)

_started = False


def expiry():
    """The epoch the profiling window ends at, or 0 when it is off (no file, unreadable, or past)."""
    try:
        with open(UNTIL, encoding="utf-8") as f:
            until = float(f.read().strip() or 0)
    except (OSError, ValueError):
        return 0.0
    return until if until > time.time() else 0.0


def always_rate():
    """T-13815: N when the always-on mode is set (1 process in N samples itself at ALWAYS_INTERVAL), else 0."""
    try:
        with open(ALWAYS, encoding="utf-8") as f:
            n = int(f.read().strip() or 0)
    except (OSError, ValueError):
        return 0
    return n if n > 0 else 0


def task_of(argv=None, cwd=None):
    """T-13815: the task a process works for: the first task id among its words, else the lane folder it runs in
    (.../T-123 or .../T-123/sub); "" when neither names one."""
    argv = list(sys.argv if argv is None else argv)
    for a in argv[1:]:
        m = re.search(_TASK, str(a))
        if m:
            return m.group(1)
    try:
        here = os.getcwd() if cwd is None else cwd
    except OSError:
        return ""
    m = re.search(r"[/\\](T-\d+)(?:[/\\]|$)", here)
    return m.group(1) if m else ""


def entry(argv=None):
    """A process's entry point in words: "hook PostToolUse", "sampo task finish", "sampo lane land", "test test_core"."""
    argv = list(sys.argv if argv is None else argv) or ["?"]
    base = os.path.basename(argv[0] or "?")
    words = [a for a in argv[1:] if a and a[0].isalpha() and a.replace("-", "").replace("_", "").isalnum()
             and not a[:2] == "T-" and len(a) < 30]
    if base == "hook":
        flags = [a for a in argv[1:] if a and not a.startswith("-")]
        return "hook " + (flags[-1] if flags else "?")
    if base in ("sampo", "fm"):
        return "sampo " + " ".join(words[:2]) if words else "sampo"  # not a list: the verb words
    if base == "run.py" or base.startswith("test_"):
        return "test " + (base[:-3] if base.endswith(".py") else base)
    if base in ("-c", "-m", "python3", "python"):
        return ("python " + " ".join(words[:1])).strip()  # not a list: the module word
    return base[:-3] if base.endswith(".py") else base


def _slug(text):
    return "".join(ch if ch.isalnum() else "-" for ch in text).strip("-")[:60] or "x"


def _frames(f):
    out = []
    while f is not None:
        code = f.f_code
        name = getattr(code, "co_qualname", code.co_name)
        out.append(f"{os.path.basename(code.co_filename)}:{name}".replace(";", ","))
        f = f.f_back
    out.reverse()
    return ";".join(out)


def start(argv=None):
    """Sample this process until it ends, when the window is open. Never raises; returns whether it started."""
    global _started
    if _started:
        return False
    try:
        until, mode = expiry(), "window"
        if not until:  # T-13815: no window open: the always-on mode samples 1 process in N, at a slower interval
            rate = always_rate()
            if not rate or int.from_bytes(os.urandom(4), "big") % rate:
                return False
            until, mode = float("inf"), "always"
        _started = True
        name, task = entry(argv), task_of(argv)
        try:
            interval = float(os.environ.get("FOREMAN_PROFILE_INTERVAL") or os.environ.get("SAMPO_PROFILE_INTERVAL")
                             or (INTERVAL if mode == "window" else ALWAYS_INTERVAL))
        except ValueError:
            interval = INTERVAL if mode == "window" else ALWAYS_INTERVAL
        hour = time.strftime("%Y%m%d-%H")
        folder = os.path.join(RUNS, hour)
        os.makedirs(folder, exist_ok=True)
        if mode == "always" and not int.from_bytes(os.urandom(2), "big") % 200:
            prune()  # one sampled process in 200 removes the hours past KEEP_HOURS
        path = os.path.join(folder, f"{_slug(name)}{'.' + task if task else ''}.{os.getpid()}."
                                    f"{threading.get_ident() % 10000}.folded")  # T-13815: the task in the name, to filter by
        counts = collections.Counter()
        t0, wall0 = time.monotonic(), time.time()
        lock = threading.Lock()
        stop = threading.Event()

        def dump():
            with lock:
                lines = [f"# entry={name}\tpid={os.getpid()}\tstart={wall0:.3f}\twall={time.monotonic() - t0:.4f}"
                         f"\tinterval={interval}\tsamples={sum(counts.values())}\tmode={mode}"
                         + (f"\ttask={task}" if task else "")]
                lines += [f"{stack} {n}" for stack, n in counts.most_common()]
            from sampo.base.infra import nofollow
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8", opener=nofollow) as f:
                f.write("\n".join(lines) + "\n")
            os.replace(tmp, path)

        def loop():
            me = threading.get_ident()
            last = time.monotonic()
            while not stop.wait(interval):
                frames = sys._current_frames()
                with lock:
                    for tid, frame in frames.items():
                        if tid != me:
                            counts[_frames(frame)] += 1
                if time.monotonic() - last >= FLUSH:
                    last = time.monotonic()
                    try:
                        dump()
                    except OSError:
                        pass
                if time.time() > until:  # the window closed while this process ran: what it has is kept
                    break

        def finish():
            stop.set()
            try:
                dump()
            except Exception:
                pass

        import atexit
        atexit.register(finish)
        real_exit = os._exit

        def _exit(code):  # a process that leaves by os._exit skips atexit: its samples are written first
            finish()
            real_exit(code)
        os._exit = _exit
        threading.Thread(target=loop, name="sampo-profile", daemon=True).start()
        return True
    except Exception:
        return False


def prune(keep_hours=KEEP_HOURS, now=None):
    """T-13815: removes the hour folders under RUNS older than keep_hours (their files first); returns how many went."""
    now = time.time() if now is None else now
    gone = 0
    try:
        hours = os.listdir(RUNS)
    except OSError:
        return 0
    for hour in hours:
        try:
            at = time.mktime(time.strptime(hour, "%Y%m%d-%H"))
        except ValueError:
            continue
        if now - at <= keep_hours * 3600:
            continue
        d = os.path.join(RUNS, hour)
        try:
            for n in os.listdir(d):
                if n.endswith((".folded", ".tmp")):
                    os.remove(os.path.join(d, n))
            os.rmdir(d)
            gone += 1
        except OSError:
            continue
    return gone


# ---------------------------------------------------------------- report

# T-13815: what a sample's own (leaf) frame was doing, by the frame's file and name. A wait in C (a read, a lock, a pipe)
# shows as the Python frame that made the call, so the classes are named from the callers Sampo waits in.
WAIT_KINDS = (
    ("child process", ("selectors.py:", "subprocess.py:Popen._communicate", "subprocess.py:Popen.wait",
                       "subprocess.py:Popen._wait", "subprocess.py:Popen._try_wait", "subprocess.py:_eintr_retry_call")),
    ("lock", ("core.py:lock", "watch.py:_build_lock", "fcntl", "core.py:_flock", "train.py:_land_lock")),
    ("thread wait", ("threading.py:Event.wait", "threading.py:Condition.wait", "threading.py:Thread.join",
                     "thread.py:_worker", "queue.py:")),
    ("network", ("socket.py:", "ssl.py:", "client.py:HTTP", "request.py:", "http")),
    ("sleep", ("time.sleep",)),
)


def wait_kind(frame):
    """T-13815: the WAIT_KINDS class of a leaf frame, or "python" (its own code running)."""
    for kind, marks in WAIT_KINDS:
        if any(m in frame for m in marks):
            return kind
    return "python"


def waits(stacks):
    """T-13815: {kind: samples} of a set of stacks by their leaf frame's wait_kind."""
    out = collections.Counter()
    for stack, n in stacks.items():
        out[wait_kind(stack.rpartition(";")[2])] += n
    return out


def _wait_line(stacks):
    total = max(sum(stacks.values()), 1)
    return "waits: " + ", ".join(f"{k} {v / total * 100:.0f}%" for k, v in waits(stacks).most_common())


def _read(path):
    """(meta, {stack: count}) of one folded file; None when unreadable."""
    meta, stacks = {}, collections.Counter()
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                if line.startswith("# "):
                    meta = dict(kv.split("=", 1) for kv in line[2:].split("\t") if "=" in kv)
                elif line:
                    stack, _, n = line.rpartition(" ")
                    if stack and n.isdigit():
                        stacks[stack] += int(n)
    except OSError:
        return None
    return meta, stacks


def _period_us(meta):
    """The recording process chooses the period. Old files may only have the mode."""
    try:
        period = round(float(meta.get("interval")) * 1_000_000)
        if period > 0:
            return period
    except (TypeError, ValueError, OverflowError):
        pass
    return round((ALWAYS_INTERVAL if meta.get("mode") == "always" else INTERVAL) * 1_000_000)


def collect(since=0.0, folder=None, task=None, *, timed=False):
    """{entry: {"procs", "wall", "samples", "stacks"}} from every folded file written since `since` (epoch); with `task`,
    only the processes that worked for that task (T-13815: their header's task= tag). With timed, stack weights are
    sampled thread microseconds. Keep the physical sample count and a common period (zero for mixed intervals)."""
    out, folder = {}, folder or RUNS
    try:
        hours = sorted(os.listdir(folder))
    except OSError:
        return out
    for hour in hours:
        d = os.path.join(folder, hour)
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in names:
            if not n.endswith(".folded") or task and f".{task}." not in n:
                continue
            p = os.path.join(d, n)
            try:
                if os.stat(p).st_mtime < since:
                    continue
            except OSError:
                continue
            got = _read(p)
            if not got:
                continue
            meta, stacks = got
            if task and meta.get("task") != task:
                continue
            e = out.setdefault(meta.get("entry", "?"), {"procs": 0, "wall": 0.0, "samples": 0,
                                                       "stacks": collections.Counter()})
            e["procs"] += 1
            try:
                e["wall"] += float(meta.get("wall", 0))
            except ValueError:
                pass
            e["samples"] += sum(stacks.values())
            if timed:
                period = _period_us(meta)
                e["period"] = period if e.get("period", period) == period else 0
                for stack, n in stacks.items():
                    e["stacks"][stack] += n * period
            else:
                e["stacks"].update(stacks)
    return out


# the frames every entry point passes through (the CLI's dispatch, the hook runner, the stdlib's waits): ranked, they
# fill the top of every list at ~100% and name nothing to fix, so the list skips them (the flame graph keeps them)
PLUMBING = ("cli.py:main", "fm:<module>", "sampo:<module>", "hook:<module>", "<frozen", "cli.py:lazy",
            "recover.py:around", "threading.py:", "contextlib.py:", "hooks.py:_run_body", "fm_trusting.py:",
            "selectors.py:", "subprocess.py:", "killsafe.py:", "lanes.py:cmd_lane", "lanes.py:_cmd_lane")


def hot(stacks, top=15, plumbing=False):
    """[(function, inclusive, self)] by inclusive samples: each function counted once per stack it is on; the dispatch
    and stdlib frames in PLUMBING are left out unless plumbing is set."""
    incl, self_ = collections.Counter(), collections.Counter()
    for stack, n in stacks.items():
        frames = stack.split(";")
        for fn in set(frames):
            incl[fn] += n
        self_[frames[-1]] += n
    keep = [fn for fn, _ in incl.most_common() if plumbing or not fn.startswith(PLUMBING)]
    return [(fn, incl[fn], self_[fn]) for fn in keep[:top]]


def _color(name):
    h = 0
    for ch in name.split(":")[0]:
        h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return f"hsl({h % 55},{70 + h % 20}%,{55 + h % 12}%)"


def flame_svg(stacks, title, width=1600, row=17, *, period=1):
    """A flame graph (root at the bottom, callees above), one rect per call path, width by weight; a <title> on each
    rect is its tooltip. Paths under half a pixel are dropped (their parent keeps their width)."""
    tree = {"n": 0, "kids": {}}
    for stack, n in stacks.items():
        node = tree
        node["n"] += n
        for fn in stack.split(";"):
            node = node["kids"].setdefault(fn, {"n": 0, "kids": {}})
            node["n"] += n
    total = tree["n"] or 1
    rects, depth_max = [], [0]

    def walk(node, name, x, depth):
        w = node["n"] / total * width
        if w < 0.5:
            return
        depth_max[0] = max(depth_max[0], depth)
        rects.append((x, depth, w, name, node["n"]))
        cx = x
        for kid, sub in sorted(node["kids"].items(), key=lambda kv: -kv[1]["n"]):
            walk(sub, kid, cx, depth + 1)
            cx += sub["n"] / total * width
    walk(tree, "all", 0.0, 0)
    height = (depth_max[0] + 1) * row + 40
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" font-family="monospace" '
           f'font-size="11"><rect width="100%" height="100%" fill="#fbfaf7"/>'
           f'<text x="8" y="20" font-size="14" font-weight="bold">{html.escape(title)}</text>']
    for x, depth, w, name, n in rects:
        y = height - (depth + 1) * row
        pct = n / total * 100
        amount = f"{n // period} samples" if period else f"{n / 1_000_000:.3f} s sampled"
        label = html.escape(f"{name} ({amount}, {pct:.1f}%)")
        fill = "#d9d4c7" if name == "all" else _color(name)
        out.append(f'<g><title>{label}</title><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{row - 1}" '
                   f'fill="{fill}" rx="1"/>')
        chars = int((w - 6) / 6.6)
        if chars >= 4:
            text = name if len(name) <= chars else name[:chars - 1] + "…"
            out.append(f'<text x="{x + 3:.1f}" y="{y + row - 5}">{html.escape(text)}</text>')
        out.append("</g>")
    out.append("</svg>")
    return "\n".join(out)


def stage_lines(task, since=0.0, top=3, folder=None):
    """T-13815: one line per pipeline stage (entry point) the task's processes ran, most wall time first: its process
    count and wall seconds, its top functions (inclusive %) and its waits; [] when no sample names the task."""
    data = collect(since, folder, task=task, timed=True)
    out = []
    for name, e in sorted(data.items(), key=lambda kv: -kv[1]["wall"]):
        total = sum(e["stacks"].values()) or 1
        fns = ", ".join(f"{fn} {incl / total * 100:.0f}%" for fn, incl, _ in hot(e["stacks"], top))
        out.append(f"{name}: {e['procs']} process(es), {e['wall']:.1f} s; top: {fns or 'none'}; {_wait_line(e['stacks'])}")
    return out


def report(since, out_dir, top=15, entries=12, only=None, task=None):
    """Writes one flame graph per entry (the `entries` with the most wall time, or the ones named in `only`) and
    all.svg, plus summary.txt; returns the summary text. `task` (T-13815): only that task's processes."""
    data = collect(since, task=task, timed=True)
    os.makedirs(out_dir, exist_ok=True)
    ranked = sorted(data.items(), key=lambda kv: -kv[1]["wall"])
    if only:
        ranked = [kv for kv in ranked if kv[0] in only]
        entries = len(ranked)
    lines = [f"Sampo profile since {time.strftime('%Y-%m-%d %H:%M', time.localtime(since))}"
             + (f", task {task}" if task else "") + f": "
             f"{sum(e['procs'] for e in data.values())} processes, {len(data)} entry points", "",
             f"{'entry':40} {'procs':>6} {'wall s':>9} {'mean s':>8} {'samples':>9}"]
    for name, e in ranked:
        lines.append(f"{name[:40]:40} {e['procs']:>6} {e['wall']:>9.1f} {e['wall'] / max(e['procs'], 1):>8.3f} "
                     f"{e['samples']:>9}")
    everything = collections.Counter()
    for name, e in ranked:
        for stack, n in e["stacks"].items():
            everything[f"{name};{stack}"] += n
    periods = {e["period"] for _, e in ranked}
    with open(os.path.join(out_dir, "all.svg"), "w", encoding="utf-8") as f:
        f.write(flame_svg(everything, "Sampo by entry point (sampled thread time, waits included)",
                          period=periods.pop() if len(periods) == 1 else 0))
    for name, e in ranked[:entries]:
        lines += ["", f"== {name}: {e['procs']} processes, {e['wall']:.1f} s wall; top functions (inclusive %, self %)",
                  f"  {_wait_line(e['stacks'])}"]
        total = sum(e["stacks"].values()) or 1
        for fn, incl, self_ in hot(e["stacks"], top):
            lines.append(f"  {incl / total * 100:5.1f}% {self_ / total * 100:5.1f}%  {fn}")
        with open(os.path.join(out_dir, _slug(name) + ".svg"), "w", encoding="utf-8") as f:
            f.write(flame_svg(e["stacks"], f"{name}: {e['procs']} processes, {e['wall']:.1f} s wall", period=e["period"]))
    # the functions whose own frame holds the most samples across every entry point: where the time is spent (or waited:
    # a C call such as a read, a lock or a child's pipe counts to the Python frame that made it), so a fix list starts here
    total = max(sum(everything.values()), 1)
    lines += ["", f"== self time, every entry point: the {top * 2} frames by sampled thread time (self %, seconds)"]
    for fn, _, self_ in sorted(hot(everything, 10 ** 6), key=lambda r: -r[2])[:top * 2]:
        secs = self_ / 1_000_000
        lines.append(f"  {self_ / total * 100:5.1f}% {secs:8.3f} s  {fn}")
    text = "\n".join(lines) + "\n"
    with open(os.path.join(out_dir, "summary.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    return text


def cmd(args):
    action = getattr(args, "action", None) or "status"
    if action == "on":
        minutes = max(1, min(int(getattr(args, "minutes", None) or 15), MAX_MINUTES))
        os.makedirs(ROOT, exist_ok=True)
        until = time.time() + minutes * 60
        with open(UNTIL, "w", encoding="utf-8") as f:
            f.write(f"{until:.0f}\n")
        with open(os.path.join(ROOT, "since"), "w", encoding="utf-8") as f:
            f.write(f"{time.time():.0f}\n")
        print(f"sampo flame: on for {minutes} min (until {time.strftime('%H:%M', time.localtime(until))}): every "
              f"Sampo process samples itself; sampo flame report draws the flame graphs")
        return 0
    if action == "off":
        for path in (UNTIL, ALWAYS):  # T-13815: off ends the window and the always-on mode
            try:
                os.remove(path)
            except OSError:
                pass
        print("sampo flame: off")
        return 0
    if action == "always":  # T-13815: 1 process in N samples itself while no window is open
        n = max(1, int(getattr(args, "every", None) or ALWAYS_EVERY))
        os.makedirs(ROOT, exist_ok=True)
        with open(ALWAYS, "w", encoding="utf-8") as f:
            f.write(f"{n}\n")
        print(f"sampo flame: always on: 1 process in {n} samples itself every {ALWAYS_INTERVAL * 1000:.0f} ms; "
              f"sampo flame report --task ID or sampo slow ID read it; sampo flame off ends it")
        return 0
    if action == "report":
        since = 0.0
        if getattr(args, "minutes", None):
            since = time.time() - int(args.minutes) * 60
        else:
            try:
                with open(os.path.join(ROOT, "since"), encoding="utf-8") as f:
                    since = float(f.read().strip() or 0)
            except (OSError, ValueError):
                since = time.time() - 3600
        out_dir = getattr(args, "out", None) or os.path.join(ROOT, "reports", time.strftime("%Y%m%d-%H%M%S"))
        text = report(since, out_dir, top=int(getattr(args, "top", None) or 15), only=getattr(args, "entry", None),
                      task=getattr(args, "task", None))
        print(text + f"\nflame graphs: {out_dir}/all.svg and one .svg per entry")
        return 0
    until, rate = expiry(), always_rate()
    print(f"sampo flame: {'on until ' + time.strftime('%H:%M', time.localtime(until)) if until else 'off'}"
          + (f"; always on, 1 process in {rate}" if rate else ""))
    return 0
