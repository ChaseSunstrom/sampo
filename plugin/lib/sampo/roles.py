"""T-10521 (role runners 1/3 of T-6423): `sampo run --roles build=N,land=M,chores=K` names how many workers each role gets.
build is the lane pool's width (what --parallel N gives), land is the one merge worker (the train lands one lane at a
time, so it is 0 or 1), chores is its own pool (T-10522): the project's chore queue (`sampo chores add/list/rm`) is
worked K at a time beside the build and land roles, never in a build slot. Parsing is pure; apply_roles maps it onto
run's args."""
import json
import os
import re
import signal
import subprocess
import sys
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

ROLES = ("build", "land", "chores")
LAND_MAX = 1  # the train merges one lane at a time
CAP_MAX = 100  # the most lanes `fm lane max` allows, so no role asks for more than a pool can hold
_USAGE = "--roles takes role=N pairs, e.g. --roles build=3,land=1,chores=2 (roles: build, land, chores)"
CHORE_VERB = re.compile(r"[a-z][a-z0-9-]*\Z")  # a sampo verb: a word, never a shell string
CHORE_RUNNER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
NOT_CHORES = ("run", "chores")  # the verbs that start the pools which work chores (it holds the run lock), and the queue itself
RUNNER_VERB = "code"  # a local runner (--runner NAME) works a `sampo code` chore: the only verb a runner can take
CHORES_FILE = "chores.json"
CHORES_CHECK_S = 5  # with a chore running, the run's wait ends at least this often so a finished one is recorded


def parse_roles(text):
    """{role: cap} for the roles `text` names, each at most once. Raises cli.UsageError naming the problem: an empty or
    malformed pair, an unknown or repeated role, a cap that is not a whole number from 0 to CAP_MAX, land above 1, or
    every cap zero (nothing would run)."""
    from sampo import cli
    if not isinstance(text, str) or not text.strip():
        raise cli.UsageError(f"--roles is empty: {_USAGE}")
    caps = {}
    for part in text.split(","):
        pair = part.strip()
        if not pair:
            raise cli.UsageError(f"--roles {text!r} has an empty entry: {_USAGE}")
        role, eq, num = (x.strip() for x in pair.partition("="))
        if not eq:
            raise cli.UsageError(f"--roles entry {pair!r} is not role=N: {_USAGE}")
        if role not in ROLES:
            raise cli.UsageError(f"--roles: unknown role {role!r} (roles: {', '.join(ROLES)})")
        if role in caps:
            raise cli.UsageError(f"--roles: {role} is repeated; name each role once")
        if not (num.isascii() and num.isdigit()):
            why = "negative" if num.startswith("-") and num[1:].isascii() and num[1:].isdigit() else "not a whole number"
            raise cli.UsageError(f"--roles: {role}={num} is {why}; a cap is a whole number from 0 to {CAP_MAX}")
        n = int(num) if len(num) < 8 else CAP_MAX + 1
        if n > CAP_MAX:
            raise cli.UsageError(f"--roles: {role}={num[:12]} is too large; the most is {CAP_MAX}")
        if role == "land" and n > LAND_MAX:
            raise cli.UsageError(f"--roles: land={n} is above {LAND_MAX}: the train lands one lane at a time (land=0 or 1)")
        caps[role] = n
    if not any(caps.values()):
        raise cli.UsageError(f"--roles {text!r} is all zero: no role would run; give one role a cap above 0")
    return caps


def apply_roles(args):
    """Read args.roles (the flag's text, or None) into args.role_caps and set the pool width from build, as --parallel N
    does. No --roles leaves args untouched. Raises cli.UsageError for a bad spec, for --parallel N naming another width
    than build, for a build or land of 0 (the pools need the chores pool, T-10521), for a local runner on build or land
    (a runner is for chores only, T-10522), and for --chores-max-usd without chores=K."""
    from sampo import cli
    text = getattr(args, "roles", None)
    if text is None:
        if getattr(args, "chores_max_usd", None) is not None:
            raise cli.UsageError("--chores-max-usd caps the chores role: name chores=K in --roles")
        return
    caps = parse_roles(text)
    for role in ("build", "land"):
        if caps.get(role) == 0:
            raise cli.UsageError(f"--roles {role}=0 isn't supported yet: the {role} pool runs only with the chores pool "
                                 "(T-10522); give it 1 or more")
    if getattr(args, "runner", None) == "local" and (caps.get("build") or caps.get("land")):  # a local runner is for chores only
        raise cli.UsageError("--runner local works a chore, not a build or land: name it on `sampo chores add --runner "
                             "local -- code ...` (a build and land refuse a local runner)")
    if "build" in caps:
        typed = getattr(args, "parallel", None) or 1  # T-8474: no --parallel typed is None
        if typed not in (1, caps["build"]):
            raise cli.UsageError(f"--roles build={caps['build']} and --parallel {typed} name two pool widths: drop one")
        args.parallel = caps["build"]
    args.role_caps = caps


# ---------------------------------------------------------------- the project's chore queue (T-10522)

def _chores_path(p):
    return os.path.join(p.dir, CHORES_FILE)


def _read(p):
    """The queue file: {"next": the next id number, "chores": [entry, ...]}; empty when there is none yet."""
    try:
        with open(_chores_path(p), encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return {"next": 1, "chores": []}
    return {"next": int(data.get("next", 1)), "chores": list(data.get("chores") or [])}


def _save(p, data):
    from sampo import core as c
    c.write_atomic(_chores_path(p), json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def load_chores(p):
    """The queue's entries, oldest first. Each is {id, argv, runner, status, added, exit, usd, at}: argv is the sampo
    verb and its args as a list (never a shell string); status is queued, running, done or failed."""
    return _read(p)["chores"]


def _locked(p, fn):
    """fn(data) under the project's lock, the file written after it returns: the queue is read and written by `sampo
    chores` in another process and by the run's pool."""
    from sampo import core as c
    with c.lock(p.dir):
        data = _read(p)
        result = fn(data)
        _save(p, data)
    return result


def add_chore(p, argv, runner=None):
    """Queue one chore: argv is [VERB, ARGS...] as a list of words. Raises cli.UsageError for anything else: a string
    rather than a list, a verb that is not a plain word, the verbs that start a run, a word with a NUL or a newline, or
    a runner on any verb but `code` (the one verb a local runner works)."""
    from sampo import cli
    from sampo import core as c
    if not isinstance(argv, list) or not argv or not all(isinstance(x, str) for x in argv):
        raise cli.UsageError("a chore is a sampo verb and its args as a list of words (sampo chores add -- VERB ARGS...)")
    verb = argv[0]
    if not CHORE_VERB.match(verb):
        raise cli.UsageError(f"a chore starts with a sampo verb (lowercase words), not {verb[:40]!r}")
    why = chore_refusal(verb, argv[1:])
    if why:
        raise cli.UsageError(why)
    if any("\x00" in x or "\n" in x for x in argv):
        raise cli.UsageError("a chore's words hold no NUL or newline")
    if runner is not None:
        if not isinstance(runner, str) or not CHORE_RUNNER.match(runner):
            raise cli.UsageError(f"a runner is a name like local or codex, not {str(runner)[:40]!r}")
        if verb != RUNNER_VERB:
            raise cli.UsageError(f"a local runner works a {RUNNER_VERB} chore, not {verb!r}: a runner takes no other verb")

    def add(data):
        cid = f"C{data['next']}"
        data["next"] += 1
        entry = {"id": cid, "argv": list(argv), "runner": runner, "status": "queued", "added": c.now(), "exit": None,
                 "usd": 0.0, "at": None}
        data["chores"].append(entry)
        return entry
    return _locked(p, add)


def rm_chore(p, cid):
    """Remove a queued or finished chore. A running one stays until it ends. False when there is no such chore."""
    from sampo import cli

    def rm(data):
        for e in data["chores"]:
            if e["id"] == cid:
                if e["status"] == "running":
                    raise cli.UsageError(f"{cid} is running: it ends before it can be removed")
                data["chores"].remove(e)
                return True
        return False
    return _locked(p, rm)


def chore_refusal(verb, words=()):
    """Why a chore may not be `verb WORDS`, or None. A chore runs `sampo VERB` from the pool, outside any tool call, so
    the guard never judges it: a chore holds only verbs an agent may run itself. The guard's own tables name the verbs
    the user keeps (USER_ONLY_FM), the verbs that start a run or a service (FM_GATED), the verbs whose trailing words
    are a command (FM_TRAILING), and the options that store or run a command (FM_CMD_FLAGS, judged only when typed);
    NOT_CHORES adds the queue and its pool starters (S-04 repair, T-10522)."""
    import fmguard
    if verb in NOT_CHORES:
        return f"{verb} can't be a chore: it starts the pools that work the chores"
    if verb in fmguard.USER_ONLY_FM or verb in fmguard.FM_GATED or verb in fmguard.FM_TRAILING:
        return f"{verb} can't be a chore: the user runs it, and a chore runs without the guard"
    if row := fmguard._user_only_flag(verb, [str(w) for w in words]):
        return f"{verb} {row[0]} can't be a chore: the user runs it, in their own terminal"
    command_flags = set(fmguard.FM_CMD_FLAGS.get(verb, ())) | {f for f, v, _ in fmguard._STORE_FLAGS if v == verb}
    for w in words:
        flag = str(w).split("=", 1)[0]
        if flag in command_flags:
            return f"{verb} {flag} stores or runs a command: a chore can't carry one (the guard judges it only when typed)"
    return None


def chore_command(p, entry):
    """The argv one chore runs: `sampo VERB ARGS...`, or with a runner `sampo code --worker NAME ARGS...`. A list for
    Popen, never a shell. Raises for a verb no chore may hold: the queue file can predate the rule, so it is checked
    again here, and the pool records the failure."""
    from sampo import core as c
    from sampo import cli
    why = chore_refusal(entry["argv"][0], entry["argv"][1:])
    if why:
        raise cli.UsageError(why)
    fm = os.path.join(c.PLUGIN_ROOT, "bin", "fm")
    if entry.get("runner"):
        return [sys.executable, fm, RUNNER_VERB, "--worker", entry["runner"], *entry["argv"][1:]]
    return [sys.executable, fm, *entry["argv"]]


def _usd(out):
    """The cost a chore printed: the last JSON line's total_cost_usd, as a session's result line carries it (0 if none)."""
    for line in reversed(out.strip().splitlines()):
        try:
            return float(json.loads(line).get("total_cost_usd") or 0)
        except (ValueError, AttributeError, TypeError):
            continue
    return 0.0


CHORE_USD = 0.5  # what a killed chore is assumed to have spent until the ledger has a mean of its own


class ChoresPool:
    """The chores role's pool: up to `cap` queued chores at once, each its own process in its own thread. It has no
    build slot and takes none: a chore beside a busy build role runs on its own slot (T-10522). Nothing starts while the
    cap is 0, while no chore is queued (no thread pool is made until one is taken), or once the role's spend cap
    (`spend_cap`, USD) is reached, which stops only this role: the rest of the queue keeps its place.

    The queue is read and written on the caller's thread only (tick, drain, abandon and close); a worker thread just
    runs its process and returns what it printed, so a chore's failure is a recorded result and never an exception in
    the build loop."""

    def __init__(self, p, cap, spend_cap=None, timeout_s=3600, command=None):
        self.p, self.cap = p, max(0, int(cap or 0))
        self.spend_cap, self.timeout_s = spend_cap, timeout_s
        self.command = command or chore_command
        self.executor = None  # made when the first chore is taken: an idle role has no threads
        self.live = {}  # chore id -> its future
        self.procs = {}  # chore id -> its process, so an interrupted run can stop it
        self.usd = 0.0  # the role's measured spend this run (each chore's total_cost_usd)
        self.stopped = None  # why the role stopped taking chores: "spend" or "interrupted"
        self.requeued = False

    def _requeue_running(self):
        """A chore a dead run left running is queued again: its process is gone with that run."""
        def fix(data):
            for e in data["chores"]:
                if e["status"] == "running":
                    e["status"] = "queued"
        _locked(self.p, fix)
        self.requeued = True

    def tick(self):
        """Record the chores that ended, then start queued ones while the cap has room."""
        if self.cap <= 0:
            return
        if not self.requeued:
            self._requeue_running()
        self._reap(wait_s=0)
        if self.stopped:
            return
        room = self.cap - len(self.live)
        queued = [e for e in load_chores(self.p) if e["status"] == "queued" and e["id"] not in self.live]
        if room <= 0 or not queued:
            return
        if self.executor is None:
            self.executor = ThreadPoolExecutor(max_workers=self.cap, thread_name_prefix="chores")
        for e in queued[:room]:
            _set(self.p, e["id"], status="running")
            self.live[e["id"]] = self.executor.submit(self._run, e)

    def _run(self, entry):
        """A worker thread: the chore's process, its output read, its cost parsed. Nothing here writes the queue, and no
        error leaves this thread: a chore that cannot run is a result with its reason, recorded as failed."""
        proc = None
        try:
            proc = subprocess.Popen(self.command(self.p, entry), cwd=self.p.root, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
            self.procs[entry["id"]] = proc
            try:
                out, _ = proc.communicate(timeout=self.timeout_s)
            except subprocess.TimeoutExpired:
                _kill(proc)
                out, _ = proc.communicate()
                return {"code": None, "usd": _usd(out or ""), "out": f"timed out after {self.timeout_s}s\n{out or ''}"}
            return {"code": proc.returncode, "usd": _usd(out or ""), "out": out or ""}
        except Exception as e:  # noqa: BLE001 - a chore's failure is its result, never the build loop's exception
            if proc is not None:
                _kill(proc)
            return {"code": None, "usd": 0.0, "out": f"{type(e).__name__}: {e}", "ran": proc is not None}
        finally:
            self.procs.pop(entry["id"], None)

    def _reap(self, wait_s):
        """Record the chores that have ended; wait_s None waits for at least one, 0 looks and goes on."""
        if not self.live:
            return
        done, _ = wait(list(self.live.values()), timeout=wait_s, return_when=FIRST_COMPLETED)
        for cid, fut in list(self.live.items()):
            if fut in done:
                del self.live[cid]
                self._finish(cid, fut)

    def _finish(self, cid, fut):
        from sampo import core as c
        if fut.cancelled():  # an interrupted run cancelled it before it started: it keeps its place in the queue
            _set(self.p, cid, status="queued")
            return
        res = fut.result()
        ok = res["code"] == 0
        from sampo import budget as sbudget
        # A chore that ended by itself has booked what it paid for. One that was killed (or timed out) before it told a cost
        # may have had a paid call running: the cap and the ledger count its estimate.
        killed = (res["code"] is None or res["code"] < 0) and res.get("ran", True)
        unknown = sbudget.assume(res["usd"] or None, "chores", CHORE_USD) if killed else None
        self.usd += res["usd"] + (unknown or 0.0)
        _set(self.p, cid, status="done" if ok else "failed", exit=res["code"], usd=res["usd"], at=c.now())
        if res["usd"] > 0 or unknown:
            sbudget.record("chores", res["usd"] or None, project=self.p.slug, detail=cid, assumed=unknown)
        log = os.path.join(c.state_dir(), "logs", f"run-{self.p.slug}.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"== {c.now()} chore {cid} exit {res['code']}\n{c.redact(res['out'])}\n")
        if self.spend_cap is not None and self.usd >= self.spend_cap:
            self.stopped = "spend"

    def drain(self):
        """Work the queue to its end: start what the cap allows, wait for one to end, start the next, until none is
        running and none can start (the queue is empty, or the role stopped)."""
        while True:
            self.tick()
            if not self.live:
                return
            self._reap(wait_s=None)

    def close(self):
        """The run's end: work what is queued, then stop the pool's threads."""
        self.drain()
        if self.executor is not None:
            self.executor.shutdown(wait=True)
            self.executor = None

    def abandon(self):
        """An interrupted run: no chore starts; the running ones are stopped and recorded as failed, the queued ones
        keep their place."""
        self.stopped = "interrupted"
        for proc in list(self.procs.values()):
            _kill(proc)
        if self.executor is not None:
            self.executor.shutdown(wait=True, cancel_futures=True)
            self.executor = None
        self._reap(wait_s=0)  # every future is done now: recorded here, cancelled ones re-queued


def _kill(proc):
    """Stop a chore's whole process group (it starts its own session), or the process if the group is gone."""
    from sampo import killsafe
    try:
        killsafe.killpg(proc.pid, signal.SIGTERM)
    except OSError:
        try:
            proc.kill()
        except OSError:
            pass


def _set(p, cid, **fields):
    """Set fields on one chore under the lock."""
    def upd(data):
        for e in data["chores"]:
            if e["id"] == cid:
                e.update(fields)
                return
    _locked(p, upd)


def cmd_chores(args):
    """`sampo chores add [--runner NAME] -- VERB ARGS...`, `sampo chores list`, `sampo chores rm ID`: the project's
    queue of offline sampo jobs, worked by `sampo run --roles chores=K` (T-10522)."""
    from sampo import cli
    p = cli.resolve(args)
    words = list(getattr(args, "words", None) or [])
    if args.action == "add":
        if not words:
            raise cli.UsageError("sampo chores add [--runner NAME] -- VERB ARGS...: the chore's sampo verb and its args")
        entry = add_chore(p, words, runner=getattr(args, "runner", None))
        return cli.out(args, entry, f"Chore {entry['id']} queued: sampo {' '.join(entry['argv'])}"
                       + (f" on runner {entry['runner']}" if entry["runner"] else ""))
    if args.action == "rm":
        if len(words) != 1:
            raise cli.UsageError("sampo chores rm ID: the chore's id (sampo chores list shows them)")
        if not rm_chore(p, words[0]):
            raise cli.UsageError(f"no chore {words[0]} in {p.slug}")
        return cli.out(args, {"removed": words[0]}, f"Chore {words[0]} removed.")
    entries = load_chores(p)
    lines = [f"{e['id']:<6} {e['status']:<8} " + (f"[runner {e['runner']}] " if e["runner"] else "")
             + "sampo " + " ".join(e["argv"]) for e in entries]
    return cli.out(args, entries, "\n".join(lines) if lines else "No chores queued.")
