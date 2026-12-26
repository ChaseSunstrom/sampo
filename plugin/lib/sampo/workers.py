"""T-11091: remote test workers. tests/run.py sends test classes to the user's other boxes beside its local slots, so a
gate or a train finishes sooner, with results that mean the same as local ones.

What is here, in the order a run meets it:
- the registry (`workers.json`, in the machine-local profile folder, mode 0600: a box's address and login live there and
  nowhere in the repo): name, transport, address, cores cap, enabled. `sampo workers add|list|check|rm|enable|disable|bench`.
- transports behind one interface (`Transport`): `ssh-docker` (rsync the tree, run a class in a container of a pinned
  python image over ssh), `local` (a folder standing in for a box: the tests' transport) and `kith` (a kith cluster's pod,
  reached by `kith exec`).
- runtime parity: a worker takes classes only when its Python's runtime id equals this machine's (`runtime_id`: the
  implementation and the exact version). `check` refuses a mismatch; a run re-checks (cached an hour) before it syncs.
- the tree sync: the tracked files (as they are now, edits included; an untracked file never goes, and a class that needs
  one stays on this machine: T-13171), keyed by a tree id (paths, sizes, mtimes), never state/,
  secrets, caches or .git (a worker makes its own repo of the tree, for the repo-shape classes).
- a repeat put to a kith pod is a delta (T-12342): the copy the worker's last successful put left is its base, copied on the
  pod with cp -a; only the files whose size, mtime (ns) or mode differ go in the tar, and the copy's paths the tree no longer
  has are removed. The base is that run's copy, kept until its lease runs out; no base, or a refused delta, is the whole tree.
- the pool a run holds (`Pool`): `open_pool` returns at once (the probe, the runtime check and the sync run on a
  background thread per worker), `take(cid, est, waited)` is non-blocking and gives a lease only on a synced, healthy worker with a free
  slot and only when `worth_sending` says its expected finish beats the local queue's (T-11383), so with no worker reachable a run pays nothing. A class lost to a dead worker, or red only on a worker, is rerun
  locally by run.py. A worker with LOST_BENCH separate losses inside SUSPECT_S is suspect for every run (the health cache)
  until a run that opens TTL_BAD after its last bad answer probes it and it passes.
- a worker that lost a class, failed its sync or is short of disk is out, and asked again after RETURN_PAUSES with a small
  probe (it answers, its disk has room, a trivial command runs in the run's copy); it comes back when that passes, and one
  failure more than the pauses takes it out for the run (`Pool._out`, `_ask`). Pool.summary says how long it was out and why.
- a kith pod's disk: a run that ends drops its copy unless it is the next put's base; a sync clears what ended runs and
  killed classes left (`Kith.sweep`), and no tree or class goes to a node with under KITH_ROOM_KB free.
- one container per run and worker: the tree is copied once into a run's own folder on the box and ONE long-lived container
  (memory, cpu and capability limits; a hard time limit of the run's deadline plus a margin) is started on it; each class is a
  `docker exec` in it with its own temp folder, so a class costs one ssh round trip, no tree copy and no container start. The
  run ends the container and removes the copy at its end and when the worker is lost; a lease file per run keeps the box's
  trim from deleting a tree a run still uses.
- observability: `Pool.summary()` is run.py's per-worker line (classes and seconds, by name only: no address is logged).
- speed (T-11383): at close each worker's classes, seconds (including setup and launch) and local seconds are added to its health row
  (`note_speed`): per_class_s and ratio. The next run's choice reads the ratio.
A class that ran on a worker has no coverage record (nothing was read from this tree's files), so the cache never records
a remote pass: a remote result only saves wall time, it never stands in for a local record."""
import ast
import base64
import contextlib
import fcntl
import hashlib
import json
import math
import os
import random
import re
import shlex
import shutil
import signal
import stat
import sys
import tempfile
import threading
import time
from collections import namedtuple

from sampo import core as c
from sampo import gatereach  # T-14595: which lib modules reach a cargo build or a browser, solved once per lib
from sampo import killsafe  # imported before any Popen below: it records the children's pids (T-5900)
from sampo.core import subprocess  # T-2023: imported on first use

REGISTRY = "workers.json"
HEALTH = "workers-health.json"
TREE_DIGESTS = "workers-tree-v1.json"  # last local tree only, never sent to a worker
KITH_DIGESTS = "workers-kith-digests.json"  # T-12342 review (intent): each kith worker's last successful put's per-file content digests, so a delta put sees an edit whose stamp the pod's copy kept
TTL_BAD = 120          # a worker that failed is not tried again for this long
SUSPECT_S = 900        # a worker with LOST_BENCH separate losses inside this long is suspect for every run, this long
LOST_BENCH = 3         # T-12678: one loss keeps a worker out of the run that met it only; this many bench it for every run
LATE_MARGIN = 600      # T-14703: a run with less than this left after a box's time on the bench does without it: a tree sync has taken 421 s
RUNTIME_TTL = 3600     # the runtime check's answer is kept this long
BROWSER_TTL = 3600     # T-12429: a box's headless Chrome answer is kept this long (one probe an hour, not one per run)
PROBE_S = 30           # one probe of a box (T-12277: 8 s ran out on a loaded pod; a kith exec is a session, not a ping)
SYNC_PUT_S = 1800      # T-12277: the kith tree put's limit (a 18,600-file tree took 421 s to put on a loaded pod; 600 ran out)
SYNC_S = 900           # a tree sync
SWEEP_S = 600          # clearing a pod: thirty old tree copies are 700,000 files
CTL_S = 60             # a short ssh step on a box (its cache folder, its facts)
FLOOR_KB = 5 * 1024 * 1024  # free disk a box keeps after a sync, beside the tree itself
KITH_ROOM_KB = 2 * 1024 * 1024  # free disk a kith pod's node keeps: under it no class and no tree goes there (kith itself replaces the pod under 1 GiB)
RETURN_PAUSES = (10, 30, 90, 270, 600)  # seconds before a worker that lost a class or failed its sync is asked again; one more failure than these and it is out for the run
RETURN_CLEAR = 20      # classes a worker finishes after it came back before its earlier failures no longer count
MAX_TREES = 3          # trees a box keeps (the newest), beside the ones a run's lease holds
CAP_KB = 10 * 1024 * 1024  # the most a box's worker folder may hold (its registry entry's cap_gb overrides)
RUN_GRACE = 15         # seconds a class's own time limit runs past the class's timeout
DEFAULT_MAX_RUNS = 2   # runs (test runs, each its own pool) one box takes at once; the entry's max_runs overrides (1-64)
REMOTE_ONLY_KEEP = 400  # T-12277: the remote-only verdicts one worker's row keeps (the newest); a stale runtime key is dropped on write
LOSS_WINDOW_S = 3600  # T-13152: `sampo workers` counts a worker's lost and red-there classes over this window (the last hour)
LOSS_KEEP = 500  # T-13152: the loss times one worker's row keeps (the newest; the window's count is capped here)
RAN_KEEP = 200  # T-13151: the (time, classes) run entries one worker's row keeps for the last hour's count
NO_SLOT = -4           # a Result's rc: every class slot on the box was busy, so the class never ran there
NO_ROOM = -5           # a Result's rc: the box is short of disk, so the class never ran there
NO_SLOT_PAUSE, NO_SLOT_PAUSE_MAX = 1.0, 15.0  # T-11826: workers first: the pause before a full box is tried again, doubling
LAND_NO_SLOT_PAUSE_MAX = 0.25  # T-13148: a land's retry pause on a full box (its wait there is about its local slot's)
LIFE_MARGIN = 300      # seconds a run's container and lease outlive the run's deadline (the run kills them sooner)
DEFAULT_ROOT = ".cache/sampo-worker"  # under the worker's home
NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")
ADDRESS = re.compile(r"[A-Za-z0-9_.@:\[\]/-]{1,200}")
ROOT_OK = re.compile(r"[A-Za-z0-9_.][A-Za-z0-9_./-]{0,100}")
ROOT_OK_ABS = re.compile(r"/?[A-Za-z0-9_.][A-Za-z0-9_./-]{0,200}")  # a path, absolute or not, with no odd characters
NAME_ANY = re.compile(r"[A-Za-z0-9_.-]{1,64}")  # a kith context's name
POD = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")  # a kith pod's name (NAME-nN for a NodeWorkload's copy)
TRANSPORTS = ("ssh-docker", "local", "kith")
# classes that need the host itself (a sandbox, a tmux server, docker, systemd, ssh) stay home; the registry's own
# "local_only" list (regexes on the class id) adds to these
LOCAL_ONLY = (r"sandbox", r"bwrap", r"tmux", r"docker", r"systemd", r"browser", r"playwright", r"test_workers", r"ssh",
              # bound to this machine's home or its dotfiles (a container's HOME is /tmp)
              r"profile", r"home", r"install", r"gitconfig", r"dotfile",
              # T-12134: the kith pods' kernel has no Landlock, so a card that runs for real refuses to run there
              # (the confinement is required, never skipped); the card classes stay home
              r"^test_callcards\.", r"^test_smith_cards\.", r"^test_landlock\.",
              # T-12134: the pod's copy is no git repository (the tree has no .git): a class that reads the repo's git stays home
              r"^test_core\.PlanAutoFill",
              r"^test_agent_tools\.Names(?:\.test_no_live_file_names_an_agent_by_its_old_name)?$",  # git grep over the tracked files
              r"^test_repro\.Smoke(?:\.|$)",  # builds HEAD in a worktree of the actual checkout
              # The index check runs git check-ignore and ls-files on this checkout. Other split jobs can travel.
              r"^test_close_step_times\.CloseStepTimes(?:\.test_this_repo_ignores_the_index_files_a_test_leaked_and_tracks_none)?$")
# the classes that build with cargo (T-12134: rustup's default toolchain is the HOME a pod class does not have) are found by
# their source (needs_cargo, T-14595), not listed here
# source that is code whatever its name: a test_*.py and the lib's own modules that read secrets (they hold none)
_CODE_NAMES = {"secrets.py", "fmsecrets.py"}
# T-12134, T-12429: files the tests read in the pod; their names match the token rule below but they hold no secret
# (the readme and Factory tests read board-tokens.json, which the pod's tree lacked)
_SHIPPED_NAMES = {"design/sampo/tokens.json", "plugin/web/live/board-tokens.json",
                  "plugin/tests/fixtures/design-tokens/ui/tokens.css",
                  # T-12134: the factory UI's own colour tokens (CSS and JSON), which test_factory_ui reads in the pod
                  "plugin/web/factory/design/tokens.json", "plugin/web/factory/design/tokens.css",
                  "plugin/web/factory/tokens.css"}
# files never synced: state, secrets, caches, other lanes' trees
_SKIP_DIRS = {"state", ".fm-scratch", ".venv", "__pycache__", "node_modules", ".git", ".mypy_cache", ".pytest_cache",
              ".ruff_cache", ".tox", ".idea", ".vscode"}
_SKIP_NAME = re.compile(r"(?i)^(\.env(\..*)?|\.netrc|\.npmrc|\.pypirc|id_(rsa|ed25519|ecdsa|dsa)(\.pub)?|"
                        r".*\.(pem|key|p12|pfx|kdbx|keystore|gpg)|credentials.*|.*secret.*|.*token.*)$")
Result = namedtuple("Result", "rc err seconds lost why", defaults=("",))  # lost: the transport failed, its verdict unknown; why: its reason
SENTINEL = "SAMPO-WORKER-RC"
AGENT = "SAMPO-AGENT"  # T-11098: the marks around what a pod's agent printed and changed
UP = "SAMPO-WORKER-UP"
BUSY = "SAMPO-WORKER-BUSY"  # printed when every class slot on the box is taken
SHORT = "SAMPO-WORKER-SHORT"  # printed, with the free KB, when a kith pod's disk is under KITH_ROOM_KB
# T-11382: the pod's own code for a class it did not run, with the reason a lost class carries (no path, no address in it)
LOST_WHY = {125: "the pod's work folder is open to others or not this user's (a shared folder must be sticky)",
            126: "the class's copy is not in the pod (the tree did not land there)",
            127: "python is not on the pod's PATH"}
# T-14389: the reason a class was red on a worker, from its unittest output: each failing test's dotted name and the exception
# type its traceback ends with (never a path or a message). A red with no such lines (a crash, a kill) is named by its exit code.
_RED_HEAD = re.compile(r"^(?:FAIL|ERROR): \S+ \(([A-Za-z_][\w.]*)\)")
_RED_EXC = re.compile(r"^([A-Za-z_][\w.]*)(?::|$)")


def red_reason(text="", *, saved=None, now=None):
    """Summarize a live test report, or validate a previously recorded summary for display."""
    if saved is not None:
        if isinstance(saved, dict):
            stamp, reason = saved.get("ts"), saved.get("reason")
            now = time.time() if now is None else now
            if (type(stamp) in (int, float) and now - LOSS_WINDOW_S <= stamp <= now
                    and isinstance(reason, str) and len(reason) <= 200 and _RED_SUMMARY.fullmatch(reason)):
                return reason
        return ""
    found = []  # [dotted name, exception type or ""], in the order the output names them
    for line in str(text or "").splitlines():
        head = _RED_HEAD.match(line)
        if head:
            found.append([head.group(1), ""])
        elif found and not found[-1][1] and not line.startswith((" ", "Traceback")):
            exc = _RED_EXC.match(line)
            if exc:
                found[-1][1] = exc.group(1)
    parts = list(dict.fromkeys(f"{name} {exc}".strip() for name, exc in found))
    return "; ".join(parts)[:200]


KITH_RETRY =("exec sessions open", "cannot reach kithd")  # kith's transient refusals: its root has no session to spare, or its server dropped the connection
KITH_TRIES = 12  # an exec refused that way is tried this many times, a short wait apart (a session frees in seconds)
POD_OLD_TMP = "/tmp"  # T-13095: the pod's /tmp, where a class's TMPDIR was made before the slot-named folders (the sweep's old ones)
POD_OLD_MIN = 60  # T-13095: minutes a /tmp folder must be old before the sweep takes it (a fresh one may be another process's)
STATUS_S = 10  # T-13095: the pod's status answer, asked on a failed probe only: a short wait, not a probe's
KITH_STATUS = re.compile(r"reserve|state disk|fork|clone|replaced|out of memory|no space|pids", re.I)  # T-13095: the pod's status words a worker's why keeps
POD_SLOT_MB = 1024  # T-14839: the memory a class slot is sized for in a pod (its memory limit / this = its slots); a guess until measured
EARLY_KILL_WHY = "killed before its time limit with no failing test: the box's memory or a signal from outside, not the class's verdict"  # T-14839
RUN_PREFIX = "sampo-w-"     # the name of every run's container on a box: the count of live runs is `docker ps` by it
# T-11091 live: the classes' homes. ideas.safe_root refuses a folder with any group- or world-writable ancestor, so a HOME
# under /tmp (1777) made every lane-pilot class red on the boxes; the container mounts a 0700 tmpfs of the user's own uid
# here (its ancestor is / alone) and each class makes its 0700 HOME inside it
HOMES = "/sampo-homes"
RUNTIME_CODE = ("import sys;v=sys.version_info;print(f'{sys.implementation.name}-{v.major}.{v.minor}.{v.micro}-"
                "{v.releaselevel}{v.serial}')")
RUNTIME_ID = re.compile(r"[A-Za-z0-9_.+-]{1,64}")  # what a worker's Python may report as its id (T-11091 review 4 F4d)
# T-12429: a class that drives a headless Chrome is one whose own source calls a browser gate (needs_browser): red on a
# node with none, green here. BROWSER_CODE mirrors tests/helpers.headless_chrome's candidates (without its smoke start):
# 1 when one is there, 0 otherwise, and 0 under FOREMAN_CHROME=none. A box's answer is kept BROWSER_TTL, then read again.
BROWSER_GATE = re.compile(r"(?<![A-Za-z])(headless_chrome|find_browser|devtools|playwright|chrome)\(|ms-playwright|chrome-headless-shell")
# T-14595: a class that builds the binary with cargo (rustup's default toolchain, which the pods do not have: T-12134). Its own
# source text marks it (needs_cargo): a call of a build helper, or cargo's argv. The text is matched, not parsed, so a comment or a
# string in the class that names a helper routes it home too: that fails safe (it runs here, never on a pod without cargo).
CARGO_GATE = re.compile(r"(?<![A-Za-z_])(find_cargo|build_fast|fast_bin|cargo_build)\(|[\"']cargo[\"']\s*,\s*[\"'](build|run|test|install)\b|\bcargo build\b")
# a helper module is gated by what its code does (gatereach, from the AST): a call of these names, or cargo run as a program; a
# comment names nothing there
CARGO_CALLS, BROWSER_CALLS = gatereach.GATE_CALLS  # one source: gatereach indexes its tables by these two sets
_LIB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # plugin/lib: the sampo package's folder
BROWSER_CODE = ("import glob,os,shutil;e=os.environ.get('FOREMAN_CHROME');"
                "r=os.environ.get('PLAYWRIGHT_BROWSERS_PATH');"
                "r=r if r and r!='0' else os.path.expanduser('~/.cache/ms-playwright');"
                "g=glob.glob(os.path.join(r,'chromium_headless_shell-*/"
                "chrome-headless-shell-*/chrome-headless-shell'));"
                "c=[e]+[shutil.which(n) for n in ('chrome-headless-shell','chromium','chromium-browser','google-chrome')]+g;"
                "print(0 if e=='none' else int(any(p and os.path.isfile(p) and os.access(p,os.X_OK) for p in c)))")
HARDEN = "--cap-drop ALL --security-opt no-new-privileges"  # as sandbox.py's own docker run: no capability, no setuid gain
DOCKERFILE = ("FROM {base}\nRUN apt-get update -qq && apt-get install -y -qq --no-install-recommends git bash rsync procps "
              "&& rm -rf /var/lib/apt/lists/*\n")


class WorkerError(Exception):
    """A worker step failed (reach, runtime, sync): the message is safe to show (it names no address)."""


class WorkerTimeout(WorkerError):
    """A step on a box outran its time."""


class WorkerUnfit(WorkerError):
    """Asking again gives the same answer (another Python there, a tree that cannot be listed here): out for the run."""


class WorkerStep(WorkerError):
    """A step on a box failed and said why. The message has our words and, after the first colon, the step's own output
    (`said`: one line, already scrubbed by _said), which a run's line may print."""

    def __init__(self, what, said=""):
        super().__init__(what + (f": {said}" if said else ""))
        self.said = said


class WorkerRefused(WorkerError):
    """The box is up but takes no run now (its runs are at max_runs, or no slot is free for a class): not a failed box, so
    it is never marked bad or suspect; the run keeps its work here."""


def control_dir():
    """The folder ssh's control sockets live in: `sampo-w` under XDG_RUNTIME_DIR (else under the state folder), made 0700 and
    checked as a real directory of this user with no group or other bits, else WorkerError (a fixed name in /tmp is another
    user's to pre-create). None when the path would be too long for a socket (ssh then runs without multiplexing)."""
    base = os.environ.get("XDG_RUNTIME_DIR") or ""
    if not os.path.isabs(base) or not os.path.isdir(base):
        base = c.state_dir()
    path = os.path.join(base, "sampo-w")
    if "%" in path:  # ssh expands %-tokens in a ControlPath: a % in the base would point the socket elsewhere
        raise WorkerError("the ssh control folder's path holds a %: refused")
    too_long = len(os.fsencode(path)) > 64  # a socket's path is at most 107 bytes and %C adds 41
    if too_long and not os.path.lexists(base):
        return None
    try:
        os.makedirs(base, mode=0o700, exist_ok=True)
        bst = os.lstat(base)  # the base too is a real folder of this user nobody else may write (not a link into another's)
        if not stat.S_ISDIR(bst.st_mode) or bst.st_uid != os.getuid() or bst.st_mode & 0o022:
            raise WorkerError("the ssh control folder's base is not a folder only this user may write: refused")
        if too_long:  # Check existing paths even when this host cannot use a control socket.
            if not os.path.lexists(path):
                return None
        else:
            try:
                os.mkdir(path, 0o700)
            except FileExistsError:
                pass
        st = os.lstat(path)
    except OSError:
        raise WorkerError("the ssh control folder could not be made") from None
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise WorkerError("the ssh control folder is not a private folder of this user: refused")
    return None if too_long else path


def runtime_id():
    """This Python's identity for parity: the implementation and the exact version. sys.version carries the build date and
    compiler, which differ between a distro's build and the pinned image's, so it is not compared."""
    v = sys.version_info
    return f"{sys.implementation.name}-{v.major}.{v.minor}.{v.micro}-{v.releaselevel}{v.serial}"


def runtime_reply(text, why):
    """The runtime id a worker's Python printed last (its last line), or WorkerError `why` when that is not a plain id: a
    worker's stdout is its own text, so it is never kept whole (T-11091 review 4 F4d)."""
    lines = (text or "").strip().splitlines()
    rid = lines[-1].strip() if lines else ""
    if not RUNTIME_ID.fullmatch(rid):
        raise WorkerError(why)
    return rid


def _version(rid):
    m = re.fullmatch(r"\w+-(\d+\.\d+\.\d+)-(\w+?)(\d*)", rid)
    return m.group(1) + ("" if m.group(2) == "final" else m.group(2) + m.group(3)) if m else None


def image_tag(rid=None):
    """The pinned image's tag for a runtime id: sampo-worker:<version> (built from python:<version>-slim + git)."""
    return f"sampo-worker:{_version(rid or runtime_id()) or 'unknown'}"


def base_image(rid=None):
    return f"python:{_version(rid or runtime_id())}-slim"


# ------------------------------------------------------------------ the registry (machine-local)
def folder():
    return os.path.join(c.state_dir(), "profile")


def _path(name):
    return os.path.join(c.state_dir(), "profile", name)  # folder()'s, spelt from state_dir() so the sink walk places it


def _read(name, default):
    try:
        with open(_path(name), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, type(default)) else default
    except (OSError, ValueError):
        return default


def _save_state(name, data):  # worker profile files, mode 0600: the path is
    # spelt from _path(name) here, so the sink walk places the write (a caller's path argument it could not place)
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    cache = name == TREE_DIGESTS  # derived from local files, a lost write costs one cold lookup
    text = json.dumps(data, separators=(",", ":")) if cache else json.dumps(data, indent=1, sort_keys=True)
    c.write_atomic(_path(name), text, durable=not cache, mode=0o600)
    os.chmod(_path(name), 0o600)


def registry():
    """{"workers": {name: entry}, "local_only": [regex], "first": bool}, an unreadable file as empty. T-11509: first is
    the workers-first switch (sampo workers first on|off); every writer saves what this returns, so it is kept."""
    data = _read(REGISTRY, {})
    ws, lo = data.get("workers"), data.get("local_only")
    # a hand-edited file is checked as `add` checks: an entry no transport may take is left out, not run
    return {"workers": {k: v for k, v in (ws if isinstance(ws, dict) else {}).items() if isinstance(v, dict) and "transport" in v
                        and v.get("name") == k and _valid(v, on_load=True) is None},
            "local_only": [x for x in (lo if isinstance(lo, list) else []) if isinstance(x, str)],
            "first": data.get("first") is True}


def ssh_dir():
    return os.path.join(os.path.expanduser("~"), ".ssh")


def _identity_why(path, on_load):
    """The refusal text for a worker's identity file (never the path), else None: an existing file under ~/.ssh. A link
    out of ~/.ssh is out of it (the real path is checked); on load only the name is (the file may be off this host's disk)."""
    why = "identity is an existing file under ~/.ssh, its path with no spaces (rsync splits its ssh command on them)"
    if not isinstance(path, str) or not path or "\0" in path or not os.path.isabs(path) or re.search(r"\s", path):
        return why
    base = os.path.realpath(ssh_dir())
    if on_load:
        return None if os.path.normpath(path).startswith(os.path.normpath(ssh_dir()) + os.sep) else why
    real = os.path.realpath(path)
    return None if real.startswith(base + os.sep) and os.path.isfile(real) else why


def _valid(entry, on_load=False):
    """The refusal text for an entry no transport may take, else None: an address starting with a dash would be an ssh
    option, a root with .. leaves the worker's cache folder."""
    if not NAME.fullmatch(str(entry.get("name", ""))):
        return "a worker name is lowercase letters, digits, - and _ (at most 32)"
    if entry.get("transport") not in TRANSPORTS:
        return f"transport is one of {', '.join(TRANSPORTS)}"
    addr = str(entry.get("address", ""))
    if entry["transport"] != "kith" and (not ADDRESS.fullmatch(addr) or addr.startswith("-")):
        return "the address is [user@]host (or a folder for the local transport), never dash-led or with spaces"
    root = str(entry.get("root") or DEFAULT_ROOT)
    if not ROOT_OK.fullmatch(root) or ".." in root.split("/") or root.startswith("/"):
        return "root is a plain folder under the worker's home"
    cores = entry.get("cores", 0)
    if not isinstance(cores, int) or isinstance(cores, bool) or not 0 <= cores <= 256:
        return "cores is 0 (as many as the box has) to 256"
    img = entry.get("image")
    if img is not None and not re.fullmatch(r"[A-Za-z0-9_./:@-]{1,200}", str(img)):
        return "image is a plain image reference"
    server = entry.get("server")
    if server is not None and (not ADDRESS.fullmatch(str(server)) or str(server).startswith("-")):
        return "the server is a host or host:port, never dash-led or with spaces"
    for key, hi in (("cpus", 256), ("memory_mb", 4 * 1024 * 1024), ("cap_gb", 4096)):
        v = entry.get(key, 0)
        if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= hi or (key == "memory_mb" and 0 < v < 256):
            return f"{key} is 0 (the default) or a whole number up to {hi}" + (", at least 256" if key == "memory_mb" else "")
    mr = entry.get("max_runs", DEFAULT_MAX_RUNS)
    if not isinstance(mr, int) or isinstance(mr, bool) or not 1 <= mr <= 64:
        return "max_runs is a whole number of runs at once, 1 to 64"
    idir = entry.get("identity_dir")
    if idir is not None and (not isinstance(idir, str) or not ROOT_OK_ABS.fullmatch(idir) or ".." in idir.split("/")):
        return "the identity folder is a plain path"
    # kith (T-11091): the client's name or path, a context's name, a pod's name and the work folder in the pod
    # F4b/F4c (T-11091 review 4): the client is an absolute path or a bare name on PATH (a relative path would run from the
    # repo's cwd), and a context never starts with a dash (it would be read as a client option)
    client = entry.get("client")
    if client is not None and (not isinstance(client, str) or not ROOT_OK_ABS.fullmatch(client) or ".." in client.split("/")
                               or client.startswith("-") or ("/" in client and not client.startswith("/"))):
        return "client is the kith client's name on PATH or an absolute path, with no spaces"
    ctx = entry.get("context")
    if ctx is not None and (not NAME_ANY.fullmatch(str(ctx)) or str(ctx).startswith("-")):
        return "context is a plain name"
    pod = entry.get("pod")
    if pod is not None and not POD.fullmatch(str(pod)):
        return "pod is a plain pod name"
    work = entry.get("work")
    if work is not None and (not isinstance(work, str) or not ROOT_OK_ABS.fullmatch(work) or ".." in work.split("/")
                             or not work.startswith("/")):
        return "work is an absolute folder in the pod"
    if entry.get("identity") is not None:
        return _identity_why(entry["identity"], on_load)
    return None


def add(name, transport, address, cores=0, image=None, root=None, identity=None, server=None, identity_dir=None, **more):
    """One worker into the registry. `identity` (ssh-docker): the key file ssh uses for this box, an existing file under
    ~/.ssh. `server` and `identity_dir` (kith): its kith-remote server and the folder holding its identity."""
    entry = {"name": name, "transport": transport, "address": address, "cores": cores, "enabled": True, **more}
    for k, v in (("image", image), ("root", root), ("identity", identity), ("server", server), ("identity_dir", identity_dir)):
        if v:
            entry[k] = v
    why = _valid(entry)
    if why:
        raise WorkerError(why)
    reg = registry()
    reg["workers"][name] = entry
    _save_state(REGISTRY, reg)
    return entry


def remove(name):
    reg = registry()
    gone = reg["workers"].pop(name, None)
    if gone is not None:
        _save_state(REGISTRY, reg)
        with _health_lock():  # T-12429: the health file's read and write are one locked step, as every writer's
            data = health()
            if data.pop(name, None) is not None:
                _save_state(HEALTH, data)
    return gone is not None


def set_enabled(name, on):
    reg = registry()
    if name not in reg["workers"]:
        return False
    reg["workers"][name]["enabled"] = bool(on)
    _save_state(REGISTRY, reg)
    return True


def set_trusted(name, on, why=""):
    """T-11385: whether the greens of this worker may join the run cache (the user's own box). Each yes is a new trust with a
    mark of its own, and every record names the mark it was made under: what a worker called green before a no, a catch or
    another yes never counts again. Either answer takes back a catch or a doubt (runs use the worker again), and the row keeps
    what was taken back and `why`: the command asks for it (_give_trust)."""
    with _health_lock():
        reg = registry()
        if name not in reg["workers"]:
            return False
        mark = os.urandom(8).hex() if on else None
        data = health()
        row = data.get(name) if isinstance(data.get(name), dict) else {}
        if was := _ended(row):
            row["taken_back"] = {"at": c.now(), "was": was, "why": str(why)[:300], "on": bool(on)}
        for k in ("distrusted", "doubts", "trust"):
            row.pop(k, None)
        if mark:
            row["trust"] = mark
        data[name] = row
        _save_state(HEALTH, data)
        reg["workers"][name]["trusted"] = mark or False
        _save_state(REGISTRY, reg)
    return True


def _trust_row(name, change):
    """One change of a worker's health row under the lock."""
    with _health_lock():
        data = health()
        row = data.get(name) if isinstance(data.get(name), dict) else {}
        change(row)
        data[name] = row
        _save_state(HEALTH, data)


def _set_distrusted(name, why):
    """A run caught it: its trust is over, and no run gives it a new one (_give_trust)."""
    def change(row):
        row["distrusted"] = str(why)[:200]
        row.pop("trust", None)
    _trust_row(name, change)


def doubt(name, why):
    """T-11385: a class it called green was red here once and is looked at again: until settle() its trust is off, so a run
    that ends between the two looks leaves it off. -> the doubt's key."""
    key = os.urandom(4).hex()
    _trust_row(name, lambda row: row.update(doubts={**_doubts(row), key: str(why)[:200]}))
    return key


def settle(name, key):
    """The second look was green: this doubt is over, another run's stays."""
    def change(row):
        left = {k: v for k, v in _doubts(row).items() if k != key}
        row.pop("doubts", None)
        if left:
            row["doubts"] = left
    _trust_row(name, change)


def _doubts(row):
    got = row.get("doubts")
    return got if isinstance(got, dict) else {}


def _ended(row):
    """T-11385: why a run ended this worker's trust, a catch or an open doubt, "" when none did."""
    return str(row.get("distrusted") or next(iter(_doubts(row).values()), ""))


def _no_lead():
    """T-11385: what this process is when it is not the lead (or the user) at work, "" when it is."""
    if os.environ.get("FOREMAN_WORKER_OF"):
        return "a worker session"
    if c.headless():
        return "a headless run"
    return "a builder's lane" if c.caller_is_lane(os.getcwd()) or c.caller_is_builder() else ""


def _give_trust(args, words):
    """`sampo workers trust NAME [on|off]`. The lead gives trust, for the user or by himself; a builder, a worker session or a
    headless run never does, for it would vouch for its own tests' results. When a run had ended the trust, either answer
    needs a reason (--why), kept in the ledger and on the worker's row. Anyone may ask for less trust."""
    from sampo import cli
    if not 1 <= len(words) <= 2 or words[1:] not in ([], ["on"], ["off"]):
        raise cli.UsageError('sampo workers trust NAME [on|off] [--why "<what you found>"]')
    name, on = words[0], words[1:] != ["off"]
    if name not in registry()["workers"]:
        raise cli.UsageError(f"no worker named {name}")
    row = health().get(name)
    was = _ended(row) if isinstance(row, dict) else ""
    if (on or was) and (who := _no_lead()):
        raise c.PolicyError(f"the lead decides whose test results count: {who} can't " + ("give trust" if on else "take a catch back")
                            + (f" ({name}: {c.plain(was)})" if was else "") + c.as_builder(), then="sampo workers list", lead_only=True)
    why = " ".join(str(getattr(args, "why", None) or "").split())
    if was and len(why) < 7:
        raise cli.UsageError(f"a run ended {name}'s trust: {c.plain(was)}. Find out why first, then say it: "
                             f'sampo workers trust {name}{"" if on else " off"} --why "<what you found>"')
    if not set_trusted(name, on, why):
        raise cli.UsageError(f"no worker named {name}")
    if p := c.find_project(os.getcwd()):
        c.log_event(p, "worker_trust", data={"worker": name, "on": on, "was": was, "why": why[:300]})
    return cli.out(args, {"trust": name, "on": on, "was": was}, f"{name}: a test class that passes there is "
                   + ("kept as one that passed here (one in fifty runs here too)." if on else
                      "not kept: every run sends it again, and no pass it gave before counts any more."))


def distrusted(name):
    """T-11385: why a run caught this worker, or None. Such a worker takes no class until somebody takes that back."""
    row = health().get(name)
    return (row.get("distrusted") or None) if isinstance(row, dict) else None


def trust_marks():
    """T-11385: {name: the mark of its trust} for the workers whose greens count now. The registry and the health file must
    both be read and hold the same mark, with no catch and no doubt beside it: a file that is damaged or gone, or a write of
    either that came late, ends a trust and never brings one back."""
    try:
        rows = []
        for name in (REGISTRY, HEALTH):
            with open(_path(name), encoding="utf-8") as f:
                rows.append(json.load(f))
        rows = [rows[0]["workers"], rows[1]]
        return {n: e["trusted"] for n, e in rows[0].items()
                if isinstance(e, dict) and isinstance(e.get("trusted"), str) and e["trusted"] and isinstance(rows[1].get(n), dict)
                and rows[1][n].get("trust") == e["trusted"] and not rows[1][n].get("distrusted") and "doubts" not in rows[1][n]}
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return {}


def trusted(name):
    """T-11385: whether a run may keep this worker's greens now."""
    return name in trust_marks()


def first_on(env=None):
    """T-11618: workers first holds for this run: SAMPO_WORKERS=first, or the registry's switch unless SAMPO_WORKERS
    says race or off for this run."""
    env = os.environ if env is None else env
    mode = (env.get("SAMPO_WORKERS") or env.get("FOREMAN_WORKERS") or "").strip().lower()
    if mode in (*c.OFF_WORDS, "race"):
        return False
    return mode == "first" or registry()["first"]


def set_first(on):
    """T-11509: the machine-local workers-first switch. On, a test run sends every class a live worker may take to a
    worker and waits for its slot, so this machine's CPU goes to the agents (the user, 2026-12-07)."""
    reg = registry()
    reg["first"] = bool(on)
    _save_state(REGISTRY, reg)


SPEED_KEEP = 400  # T-11383: classes a worker's speed record keeps before its sums halve (the newest runs weigh most)


def _num(v):
    """T-11383: a number from a health file's row; anything else (a hand-edited or damaged value) counts as 0."""
    try:
        value = float(v or 0.0)
        return value if not isinstance(v, bool) and math.isfinite(value) and value > 0 else 0.0
    except (TypeError, ValueError, OverflowError):
        return 0.0


def note_speed(name, classes, secs, est, sync_s=0.0, *, launch_s=0.0, paired_s=None):
    """T-11383: all completed classes count toward per_class_s, with setup included once.
    Only classes with local estimates (est seconds) contribute their remote seconds (paired_s)
    to the comparison ratio. Older callers and records measured only paired classes."""
    with _health_lock():  # T-12429: read and write under the lock, so another writer's row is not rewritten from a stale read
        data = health()
        row = data.get(name) if isinstance(data.get(name), dict) else {}
        old = row.get("speed") if isinstance(row.get("speed"), dict) else {}
        tot = {k: _num(old.get(k)) for k in ("classes", "secs_s", "est_s")}
        tot["paired_s"] = _num(old.get("paired_s", tot["secs_s"]))
        # A damaged numerator must not leave a healthy denominator behind (an instant worker).
        # No local times is valid only with zero paired seconds. Discard old idle-only sync charges.
        if (not tot["classes"] or not tot["secs_s"] or tot["paired_s"] > tot["secs_s"]
                or bool(tot["paired_s"]) != bool(tot["est_s"])):
            tot = dict.fromkeys(tot, 0.0)
        if paired_s is None:
            paired_s = secs if _num(est) else 0
        for k, v in (("classes", classes), ("secs_s", secs), ("est_s", est), ("paired_s", paired_s)):
            tot[k] += _num(v)
        if tot["classes"] > SPEED_KEEP:
            tot = {k: v / 2 for k, v in tot.items()}
        speed = {k: round(v, 3) for k, v in tot.items()}
        if tot["classes"] > 0:
            speed["per_class_s"] = round(tot["secs_s"] / tot["classes"], 3)
        if tot["est_s"] > 0:
            speed["ratio"] = round(tot["paired_s"] / tot["est_s"], 4)
        if sync_s:
            speed["sync_s"] = round(_num(sync_s), 2)
        elif "sync_s" in old:
            speed["sync_s"] = round(_num(old["sync_s"]), 2)
        if launch_s:
            speed["launch_s"] = round(_num(launch_s), 2)
        row["speed"] = speed
        stamp = time.time()  # T-13151: one (time, classes) entry per run: the classes this node ran in the last hour
        ran = [e for e in (row.get("ran") if isinstance(row.get("ran"), list) else [])
               if isinstance(e, list) and len(e) == 2 and isinstance(e[0], (int, float)) and stamp - LOSS_WINDOW_S <= e[0]]
        row["ran"] = (ran + [[round(stamp, 1), int(_num(classes))]])[-RAN_KEEP:]
        data[name] = row
        _save_state(HEALTH, data)


def ran_classes(name, now=None, saved=None):
    """T-13151: the test classes one worker ran in the last LOSS_WINDOW_S, from its run entries. A worker that ran none
    counts 0 (idle), and a damaged entry counts 0 as well. `saved`: its row, for a caller that has read the health file."""
    now = time.time() if now is None else now
    row = health().get(name) if saved is None else saved
    runs = row.get("ran") if isinstance(row, dict) and isinstance(row.get("ran"), list) else []
    return sum(int(e[1]) for e in runs if isinstance(e, list) and len(e) == 2 and isinstance(e[0], (int, float))
               and isinstance(e[1], (int, float)) and not isinstance(e[0], bool) and now - LOSS_WINDOW_S <= e[0])


def _speed_number(speed, key):
    value = speed.get(key) if isinstance(speed, dict) else None
    return _num(value) if isinstance(value, (float, int)) else 0.0


def worth_sending(speed, est, waited):
    """T-11383: a class goes to a worker only when its expected finish there beats the local queue's. The worker's measured
    ratio (its seconds per local second, sync in) says what the class takes there, and the local queue is at least as far
    off as the class has already waited: the worker wins when ratio * est < est + waited. A worker with no measure yet is
    tried once the local queue has held the class for est. A class with no time on record (no times file, a shard run)
    has nothing to compare against, so it is sent: a worker-only run still finishes its classes there."""
    if not est or est <= 0:
        return True  # ponytail: no local time to race against; add a per-class estimate when a times file is missing
    ratio = _speed_number(speed, "ratio")
    if not ratio:
        return waited >= est  # a damaged or missing measurement has the same cautious first trial
    return (ratio - 1) * est < waited


def _read_module(path):
    """T-12429: the bytes of the regular file at `path`, or None when it is gone, not regular or unreadable now. It never
    blocks (O_NONBLOCK: a FIFO that appeared since the lstat) and never follows a link (O_NOFOLLOW)."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    except OSError:
        return None
    with os.fdopen(fd, "rb") as f:
        try:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                return None
            return f.read()
        except OSError:
            return None


_MODULE_KEY = {}  # T-12429: path -> ((mtime_ns, size), digest): a module's content digest, read again only when its stat changes


def class_inputs(tests, cid):
    """T-12429: what a remote-only verdict of class `cid` is tied to: the digest of its own module under `tests`. "" when the
    class names no module or no tests folder is given; "gone" when the module is not a readable regular file now. An edit to
    any other file of the tree leaves it unchanged. ponytail: a helper the module imports is not in the digest, so an edit to
    only a helper keeps a verdict until the module or the runtime changes; a digest of the helpers too is the upgrade."""
    module, _, _ = str(cid).partition(".")
    if not tests or not re.fullmatch(r"[A-Za-z0-9_]+", module):
        return ""
    path = os.path.join(tests, module + ".py")
    try:
        st = os.lstat(path)
    except OSError:
        return "gone"
    if not stat.S_ISREG(st.st_mode):
        return "gone"
    key = (st.st_mtime_ns, st.st_ctime_ns, st.st_size)
    hit = _MODULE_KEY.get(path)
    if hit and hit[0] == key:
        return hit[1]
    data = _read_module(path)
    if data is None:
        return "gone"
    digest = hashlib.sha256(data).hexdigest()[:16]
    _MODULE_KEY[path] = (key, digest)
    return digest


def _uses(text, gate, aliases):
    """T-14595: True when `text` calls the gate, or names one of the gated helpers `aliases`."""
    return bool(gate.search(text)) or any(re.search(r"(?<!\w)" + re.escape(a) + r"\b", text) for a in aliases)


def _outside_text(tree, lines):
    """T-14595: the source of the module's top-level code that is no class and no import (setUpModule, a fixture, a helper
    a class calls): every class of the module runs it too. A bare string (a docstring) names nothing."""
    parts = []
    for node in tree.body:
        if isinstance(node, (ast.ClassDef, ast.Import, ast.ImportFrom)):
            continue
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue
        start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
        parts.append("\n".join(lines[start - 1:node.end_lineno]))
    return "\n".join(parts)


def _browser_source(path, gate=BROWSER_GATE, calls=BROWSER_CALLS):
    """T-12429: what a test module's source says about a gate (the browser's by default), or None when there is no regular file
    there. T-14595: a class counts when its own body, or the module's code outside every class, uses the gate or a name bound to a
    helper that reaches it (gatereach.gated_text: one lookup per import, the lib's answer solved once). The entry is read again
    when the module, the lib, or a helper beside the tests changed."""
    try:
        st = os.lstat(path)  # not stat: a symlink under the name is no module of this tree, and its target is never read
    except OSError:
        return None
    if not stat.S_ISREG(st.st_mode):  # a FIFO, a folder or a link under the name is no module: never read it (it could block)
        return None
    key = [st.st_mtime_ns, st.st_ctime_ns, st.st_size]
    kept = gatereach.recall(gate.pattern, path)
    if kept and kept["own"] == key and all(gatereach.stamp_ok(p, s) for p, s in kept["deps"]):
        return (kept["out"][0], kept["out"][1])
    data = _read_module(path)
    if data is None:  # there at the lstat, gone or unreadable since: judged a gated module (fail toward the gate), not kept
        return (True, {})
    src = data.decode("utf-8", "replace")
    aliases, touched, tree = gatereach.gated_text(src, os.path.dirname(path), calls)
    if aliases is None:  # a module that does not parse is judged as a gated one: it goes to a box that has the tool, or runs here
        return (True, {})
    deps = [[p, list(s) if s else None] for p, s in touched.items()]  # the helpers read, with their stamps: the entry's inputs
    if not aliases and not gate.search(src):  # no helper it names reaches the gate, and no class text does: nothing routes here
        out = (False, {})
        gatereach.remember(gate.pattern, path, {"own": key, "deps": deps, "out": [out[0], out[1]]})
        return out
    lines = src.splitlines()
    classes = {}
    for node in tree.body:
        if isinstance(node, ast.ClassDef):  # its decorators too: a class-level skipUnless(headless_chrome()) is a gate
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            classes[node.name] = _uses("\n".join(lines[start - 1:node.end_lineno]), gate, aliases)
    outside = _uses(_outside_text(tree, lines), gate, aliases)  # the module's code outside every class: every class runs it
    classes = {n: own or outside for n, own in classes.items()}
    bases = {n.name: [b.id for b in n.bases if isinstance(b, ast.Name)] for n in tree.body if isinstance(n, ast.ClassDef)}
    # A class can borrow a fixture without inheriting its owner's tests. Treat that edge
    # like a base class, including for subclasses of the borrower (Factory LooksBase).
    fixtures = {"setUp", "tearDown", "setUpClass", "tearDownClass"}
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        for binding in node.body:
            if not isinstance(binding, ast.Assign) or not isinstance(binding.value, ast.Attribute):
                continue
            owner = binding.value.value
            if isinstance(owner, ast.Name) and any(isinstance(t, ast.Name) and t.id in fixtures for t in binding.targets):
                bases[node.name].append(owner.id)
    grown = True
    while grown:  # a class of a gated class is gated too: test_fast_equiv.Recorded(Base), and Base calls fast_bin
        grown = False
        for n, bs in bases.items():
            if not classes.get(n) and any(classes.get(b) for b in bs):
                classes[n] = grown = True
    out = (bool(aliases) or bool(gate.search(src)), classes)
    gatereach.remember(gate.pattern, path, {"own": key, "deps": deps, "out": [out[0], out[1]]})
    return out


def needs_browser(cid, tests=""):
    """T-12429: True for a class whose own source calls a browser gate (BROWSER_GATE): only a worker that reports a headless
    Chrome may take it. A class id with no class part is judged by its whole module, and a class the module does not define
    by the whole module too. A module not in `tests` says no: nothing there to gate. T-14595: a class that uses a name bound
    to a helper which calls the gate counts too (gatereach.gated_text)."""
    return _needs(cid, tests, BROWSER_GATE, BROWSER_CALLS)


def needs_cargo(cid, tests=""):
    """T-14595: True for a class that builds with cargo (CARGO_GATE, its own call or a helper's): a pod has no rustup default
    toolchain, so it stays on a box that has one (this host). Judged as needs_browser judges a browser class."""
    return _needs(cid, tests, CARGO_GATE, CARGO_CALLS)


# Cargo and browser queries share the same lazy library scan and mutable module caches.
# Only serialize the source lookup. Slots, leases and worker I/O stay independent.
_ROUTE_LOCK = threading.Lock()


def _needs(cid, tests, gate, calls):
    module, _, rest = str(cid).partition(".")
    cls = rest.partition(".")[0]  # test_mod.Class.test_method: the class is the second part, not the method
    if not tests or not re.fullmatch(r"[A-Za-z0-9_]+", module):
        return False
    with _ROUTE_LOCK:
        info = _browser_source(os.path.join(tests, module + ".py"), gate, calls)
    if info is None:
        return False
    whole, classes = info
    return classes.get(cls, whole) if cls else whole


# a class that reaches a HOME-based safe folder (ideas.safe_root, through fresh_cwd): judged per class, by its own body,
# so a module with one such class still sends its other classes to the pods. The hook test base is not in it: its
# tests need pytest (the test fixture's stand-in), and only the classes that drive the pilot's scratch folder reach safe_root.
PRIVATE_GATE = re.compile(r"\bsafe_root\b|\bfresh_cwd\b|\bideas\.|\bfrom sampo import ideas\b|\bimport ideas\b")
_PRIVATE_CLASSES = {}


def needs_private(cid, tests=""):
    """True for a class whose own body reads a HOME-based safe folder (PRIVATE_GATE). A class id with no class part (a
    whole module) is judged by the module. False when the module or the class cannot be read."""
    parts = str(cid).split(".")
    module = parts[0]
    if not tests or not re.fullmatch(r"[A-Za-z0-9_]+", module):
        return False
    path = os.path.join(tests, module + ".py")
    try:
        st = os.lstat(path)
    except OSError:
        return False
    if not stat.S_ISREG(st.st_mode):
        return False
    stamp = (st.st_dev, st.st_ino, st.st_mtime_ns, st.st_ctime_ns, st.st_size)
    cached = _PRIVATE_CLASSES.get(path)
    if cached is None or cached[0] != stamp:
        data = _read_module(path)
        if data is None:
            return False
        # Split jobs share their class's answer. Keep only the flags, never the source.
        text = data.decode("utf-8", "replace")
        whole, classes = False, {}
        if "safe_root" in text or "fresh_cwd" in text or "ideas" in text:
            blocks = re.split(r"^class ", text, flags=re.M)
            whole = bool(PRIVATE_GATE.search(blocks[0]))
            for body in blocks[1:]:
                found = bool(PRIVATE_GATE.search(body))
                whole |= found
                if name := re.match(r"\w+", body):
                    classes.setdefault(name[0], found)
        cached = _PRIVATE_CLASSES[path] = (stamp, whole, classes)
    return cached[1] if len(parts) < 2 else cached[2].get(parts[1], False)


# a class that needs a package the pods do not have: Pillow (PIL) is in no node image (the worker's image declares
# git and rsync only). A test that decodes images imports it, and a class that runs child discovery over the whole tests
# folder (test_run.UnknownNames) imports every module there, so one missing PIL fails it on the pod. Those classes run
# here, always: a stand-in cannot stand in for image decoding.
PILLOW_GATE = re.compile(r"^\s*(?:from PIL\b|import PIL\b)", re.M)
WHOLE_FOLDER_DISCOVERY = {"test_run.UnknownNames"}
_PILLOW_MODULES = {}


def needs_pillow(cid, tests=""):
    """True for a class that needs Pillow on this machine: it discovers the whole tests folder, or its module imports PIL."""
    parts = str(cid).split(".")
    if ".".join(parts[:2]) in WHOLE_FOLDER_DISCOVERY:  # not a list: the module.Class part of one id
        return True
    module = parts[0]
    if not tests or not re.fullmatch(r"[A-Za-z0-9_]+", module):
        return False
    key = (tests, module)
    if key not in _PILLOW_MODULES:
        try:
            with open(os.path.join(tests, module + ".py"), encoding="utf-8", errors="replace") as fh:
                _PILLOW_MODULES[key] = bool(PILLOW_GATE.search(fh.read()))
        except OSError:
            _PILLOW_MODULES[key] = False
    return _PILLOW_MODULES[key]


# What ideas.safe_root says when it finds no private folder (its own words, pinned by a test). A class that reaches it only
# through a child sampo names none of PRIVATE_GATE's words, so its output on a pod with no private folder is what tells
NO_PRIVATE_SAID = "no folder of ours to run children in"
PRIVATE_KEEP_S = 30 * 86400  # a class that met it is not sent to such a pod for this long, then tried once more


def private_met(now=None):
    """The classes that met NO_PRIVATE_SAID on a pod with no private folder, on any worker, in the last PRIVATE_KEEP_S."""
    now = time.time() if now is None else now
    met = set()
    for row in health().values():
        rows = row.get("needs_private") if isinstance(row, dict) else None
        met.update(cid for cid, ts in (rows.items() if isinstance(rows, dict) else ())
                   if type(ts) in (int, float) and now - PRIVATE_KEEP_S <= ts <= now)
    return met


def note_private_met(name, cid, now=None):
    """Remember that class `cid` met NO_PRIVATE_SAID on this worker: the class id and the time, nothing of its output. No
    verdict and no module digest: the pod lacks the folder whatever the class's text says, so an edit does not send it back."""
    now = time.time() if now is None else now
    with _health_lock():
        data = health()
        row = data.get(name) if isinstance(data.get(name), dict) else {}
        old = row.get("needs_private") if isinstance(row.get("needs_private"), dict) else {}
        kept = {k: v for k, v in old.items() if type(v) in (int, float) and now - PRIVATE_KEEP_S <= v <= now}
        kept[str(cid)] = now
        row["needs_private"] = dict(sorted(kept.items(), key=lambda kv: kv[1])[-REMOTE_ONLY_KEEP:])
        data[name] = row
        _save_state(HEALTH, data)


def local_only(cid, extra=()):
    """True when the class needs this host (LOCAL_ONLY and the registry's list match its id)."""
    for pat in (*LOCAL_ONLY, *extra):
        try:
            if re.search(pat, cid):
                return True
        except re.error:
            continue
    return False


# ------------------------------------------------------------------ health (a tiny cache: a run reads it, never waits)
def health():
    return _read(HEALTH, {})


def note_health(name, ok, why="", runtime=None, now=None, browser=None):
    """Remember one worker's state: ok and when; a good answer ends a suspect mark (note_lost). No address in it.
    `browser` (T-12429) is the box's headless Chrome answer when this run probed it (None: not probed, the row keeps its own)."""
    now = time.time() if now is None else now
    with _health_lock():  # T-12429: every write of the health file reads and writes it under the lock
        data = health()
        row = data.get(name) if isinstance(data.get(name), dict) else {}
        row.update(ok=bool(ok), ts=now, why=str(why)[:200])
        if runtime and RUNTIME_ID.fullmatch(str(runtime)):  # only a plain id is kept: a worker's reply is text it sent (F4d)
            row["runtime"], row["runtime_ts"] = str(runtime), now
        if ok:
            row.pop("suspect_until", None)
        if browser is not None:
            row["browser"], row["browser_ts"] = bool(browser), now
        data[name] = row
        _save_state(HEALTH, data)


def note_lost(name, why, apart=True, now=None):
    """T-12678: count one class lost to a worker. Its run keeps it out until it passes a probe (Pool._out); another run asks
    the box itself, so one loss says nothing to it. `apart` is False for a class lost together with one already counted. Only
    LOST_BENCH separate losses inside SUSPECT_S mark the worker suspect for every run (until a probe passes: back_at)."""
    now = time.time() if now is None else now
    with _health_lock():
        data = health()
        row = data.get(name) if isinstance(data.get(name), dict) else {}
        row["lost_ts"] = _recent_stamps(row.get("lost_ts"), now, [now])
        row["why"] = str(why)[:200]  # T-11382: the last loss says why, whether or not it benches the worker
        if apart:
            row["apart_ts"] = [t for t in _recent_stamps(row.get("apart_ts"), now, [now]) if now - t <= SUSPECT_S]
            if len(row["apart_ts"]) >= LOST_BENCH:
                row.update(ok=False, ts=now, suspect_until=now + SUSPECT_S)
        data[name] = row
        _save_state(HEALTH, data)


def _recent_stamps(stamps, now, add=()):
    """T-13152: the stamps (epoch seconds) of the last LOSS_WINDOW_S plus `add`, oldest first, the newest LOSS_KEEP. A value
    that is not a number (a hand-edited or old row) is dropped, never raised on."""
    kept = stamps if isinstance(stamps, list) else []
    fresh = [t for t in [*kept, *add] if isinstance(t, (int, float)) and not isinstance(t, bool) and now - LOSS_WINDOW_S <= t]
    return sorted(fresh)[-LOSS_KEEP:]


# T-14389. The failure is diagnostic, separate from the later local verdict and worker eligibility.
_RED_ID = r"test_\w+\.[A-Za-z_]\w*"
_RED_SUMMARY = re.compile(_RED_ID + r"(?:\.test\w* [A-Za-z_]\w*(?:Error|Exception|Failure)|(?:\.test\w*)? exit -?\d{1,5})", re.ASCII)


def _note_red(name, cid, result):
    """Keep the first failing test and exception type or the exit code. Never store output or an address."""
    if not isinstance(cid, str) or len(cid) > 180 or not re.fullmatch(_RED_ID + r"(?:\.test\w*)?", cid, re.ASCII):
        return
    reason = red_reason(result.err).partition(";")[0]
    if not (reason.startswith((cid + ".", cid + " ")) and _RED_SUMMARY.fullmatch(reason)):
        reason = f"{cid} exit {result.rc}"
    if len(reason) > 200 or not _RED_SUMMARY.fullmatch(reason):
        return
    with _health_lock():
        data = health()
        row = data.get(name) if isinstance(data.get(name), dict) else {}
        row["last_red"] = {"ts": time.time(), "reason": reason}
        data[name] = row
        _save_state(HEALTH, data)


def losses(name, now=None):
    """T-13152: {"lost": n, "red_there": n} for one worker over the last LOSS_WINDOW_S. lost counts the suspect marks (a class
    lost to it, or red only there, that reran here); red_there counts the remote-only verdicts stamped in the window. Both
    are counted from the health row alone (no address, no output), and a worker with no row counts 0 and 0."""
    now = time.time() if now is None else now
    row = health().get(name)
    row = row if isinstance(row, dict) else {}
    ro = row.get("remote_only") if isinstance(row.get("remote_only"), dict) else {}
    red = [v for v in ro.values() if isinstance(v, list) and v and isinstance(v[0], (int, float))
           and not isinstance(v[0], bool) and now - LOSS_WINDOW_S <= v[0]]
    return {"lost": len(_recent_stamps(row.get("lost_ts"), now)), "red_there": len(red)}


def note_swept(name, nbytes, now=None):
    """T-13095: the bytes a worker's session-begin sweep freed (to the KiB), kept in its health row; no address in it."""
    now = time.time() if now is None else now
    with _health_lock():
        data = health()
        row = data.get(name) if isinstance(data.get(name), dict) else {}
        row["swept"], row["swept_ts"] = int(nbytes), now
        data[name] = row
        _save_state(HEALTH, data)


def _status_texts(node):  # T-13095: every "message" or "reason" text in a kith status, in document order
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("message", "reason") and isinstance(v, str):
                yield v
            else:
                yield from _status_texts(v)
    elif isinstance(node, list):
        for v in node:
            yield from _status_texts(v)


def skipped(name, now=None):
    """The reason a run leaves this worker alone until back_at (cached bad, suspect), else None."""
    now = time.time() if now is None else now
    row = health().get(name)
    if not isinstance(row, dict):
        return None
    if row.get("distrusted"):  # T-11385: no time ends it
        return f'distrusted: it {row["distrusted"]} (the lead takes it back: sampo workers trust {name} on|off --why "<what you found>")'
    if now < row.get("suspect_until", 0):
        return "suspect: it lost or failed a class a local run passed"
    if row.get("ok") is False and now - row.get("ts", 0) < TTL_BAD:
        return f"not usable a moment ago: {row.get('why', '')}"
    return None


def back_at(name):
    """T-14703: when a worker that sits out (skipped) may be asked again, 0 when nothing keeps it out. T-12678: TTL_BAD after
    its last bad answer, for a suspect one too: a run that opens then probes it first, and a pass frees it for every run."""
    row = health().get(name)
    if not isinstance(row, dict) or row.get("ok") is not False:
        return 0.0
    return _num(row.get("ts")) + TTL_BAD


POD_TOOL_ENV = ("LD_LIBRARY_PATH", "GIT_EXEC_PATH", "GIT_TEMPLATE_DIR")  # T-11637: the pod's tool paths a kith class keeps
CLASS_ENV = "podtools5"  # T-14723: recheck verdicts recorded before workers used a private bytecode cache.
# T-12134: bumped with the fixes above. The verdicts of 2026-12-09 were made with the sync's name filter dropping a tracked
# design file, with the cards and the repo's git classes sent to pods that cannot run them, and with a worker sidelined
# mid-run (its copy ended under the classes still on it); the classes they named now go to the workers again to be measured.


HEALTH_LOCK_S = 5.0  # T-12429: how long a health write waits for another process's write; then it fails (the verdict is measured again)


@contextlib.contextmanager
def _health_lock():
    """T-12429: one read-modify-write of the health file at a time, across processes (flock on a lock file beside it). A lock
    still held after HEALTH_LOCK_S raises OSError: the caller keeps no verdict rather than dropping another writer's."""
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    with open(_path("health.lock"), "a", encoding="utf-8", opener=c.lock_opener) as f:
        end = time.time() + HEALTH_LOCK_S
        while True:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.time() >= end:
                    raise OSError("the health file is held by another run") from None
                time.sleep(0.05)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def _ro_key(inputs=""):
    """T-11637: what a remote-only verdict is tied to: this machine's runtime and the class env it ran under. T-12429: and the
    class's own inputs (`inputs`: class_inputs, the digest of its module), so an edit to any other file of the tree leaves
    the verdict standing. Only a changed module or runtime measures the class again."""
    return f"{runtime_id()}+{CLASS_ENV}" + (f"+{inputs}" if inputs else "")


def remote_only(name, now=None, tests=""):
    """{class id: key} of the classes this worker's health row keeps as red only there: every one of them, until the
    runtime, the class env or the class's own module changes (T-12277: no count cap and no age limit; a class red for its
    own reason stays local for that worker, nothing else is evicted). The run never sends them. `tests` is the folder the
    run's classes come from (T-12429: each class's verdict is kept on its own module's digest)."""
    row = health().get(name)
    ro = row.get("remote_only") if isinstance(row, dict) else None
    if not isinstance(ro, dict):
        return {}
    return {cid: v[1] for cid, v in ro.items()
            if isinstance(v, list) and len(v) == 2 and v[1] == _ro_key(class_inputs(tests, cid))}


def note_remote_only(name, cid, now=None, tests=""):
    """Remember that class `cid` was red only on this worker (and not here), on this runtime, class env and the class's own
    module (`tests`: the folder the run's classes come from). The class id is the only thing kept (no address, no output).
    T-12277: a write drops the verdicts of every other runtime or class env on every worker's row (a stale key never matches
    again, so it would stay on disk for ever), and this row keeps its REMOTE_ONLY_KEEP newest. T-12429: the read and the
    write are one locked step (two lanes on one node write this row too), and a verdict of an earlier module stays on the
    row until the row's cap drops it."""
    now = time.time() if now is None else now
    key = _ro_key(class_inputs(tests, cid))
    base = _ro_key()  # this runtime and class env, whatever the tree
    with _health_lock():
        data = health()
        for other in data.values():
            if isinstance(other, dict) and isinstance(other.get("remote_only"), dict):
                other["remote_only"] = {k: v for k, v in other["remote_only"].items()
                                        if isinstance(v, list) and len(v) == 2
                                        and (v[1] == base or str(v[1]).startswith(base + "+"))}
        row = data.get(name) if isinstance(data.get(name), dict) else {}
        ro = row.get("remote_only") if isinstance(row.get("remote_only"), dict) else {}
        ro[str(cid)[:200]] = [now, key]
        if len(ro) > REMOTE_ONLY_KEEP:
            newest = sorted(ro, key=lambda k: ro[k][0], reverse=True)[:REMOTE_ONLY_KEEP]
            ro = {k: ro[k] for k in newest}
        row["remote_only"] = ro
        data[name] = row
        _save_state(HEALTH, data)


# ------------------------------------------------------------------ the tree
def _skipped_path(rel):
    if rel in _SHIPPED_NAMES:
        return False
    parts = rel.split("/")
    if any(p in _SKIP_DIRS for p in parts) or parts[:2] == [".claude", "worktrees"]:
        return True
    name = parts[-1]
    if name in _CODE_NAMES or (name.startswith("test_") and name.endswith(".py")):  # a tracked test_secrets.py is code
        return False
    return bool(_SKIP_NAME.match(name))  # every other name, .py too: a secrets_store.py or token.py stays home


def tree_files(root):
    """The files a worker needs: the tracked ones as they are now (a modified one with its edit), less what never leaves
    this machine and less what a dirty tree deleted. Untracked files never go (no --others). A submodule's own tracked files
    are listed and judged one by one; a nested repository git can't list is its bare folder (tar gets --no-recursion, or its
    ignored .env went too). Sorted. Raises WorkerError outside a git tree."""
    p = subprocess.run(["git", "-c", "core.fsmonitor=false", "ls-files", "-z", "--cached", "--recurse-submodules"], cwd=root, capture_output=True, timeout=60)
    if p.returncode:
        raise WorkerError("the tests' folder is not in a git tree")
    out = []
    for raw in sorted(set(p.stdout.decode("utf-8", "surrogateescape").split("\0"))):
        if raw and not _skipped_path(raw) and os.path.lexists(os.path.join(root, raw)):
            out.append(raw)
    return out


def tree_kb(root, files, block=4096):
    """The KB a copy of the tree takes on a box's disk: each file rounded up to `block` bytes."""
    total = 0
    for rel in files:
        try:
            total += -(-os.lstat(os.path.join(root, rel)).st_size // block) * block
        except OSError:
            pass
    return total // 1024 + 1


def _tree_stamp(st):
    return [st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_mode]


def tree_id(root, files, rid=None):
    """T-12835: paths, modes and exact contents (target text for a symlink), with the runtime.
    Memoize only settled regular files. An edit that restores mtime still changes ctime."""
    h = hashlib.sha256((rid or runtime_id()).encode())
    kept = _read(TREE_DIGESTS, {})
    fresh = {}
    cutoff = time.time_ns() - 2_000_000_000  # avoid reusing metadata in the filesystem's current clock tick
    for rel in files:
        path = os.path.join(root, rel)
        try:
            st = os.lstat(path)
            if stat.S_ISLNK(st.st_mode):
                body = hashlib.sha256(os.readlink(path).encode("utf-8", "surrogateescape")).hexdigest()
            elif stat.S_ISREG(st.st_mode):
                key = _tree_stamp(st)
                settled = max(st.st_ctime_ns, st.st_mtime_ns) < cutoff
                row = kept.get(rel)
                if (settled and isinstance(row, list) and len(row) == 2 and row[0] == key
                        and isinstance(row[1], str) and re.fullmatch("[0-9a-f]{64}", row[1])):
                    body = row[1]
                    fresh[rel] = row
                else:
                    with open(path, "rb") as fh:
                        body = hashlib.file_digest(fh, "sha256").hexdigest()
                        if settled and _tree_stamp(os.fstat(fh.fileno())) == key:
                            fresh[rel] = [key, body]
            else:
                body = ""
        except OSError:
            continue
        h.update(f"{rel}\0{st.st_mode}\0{body}\n".encode("utf-8", "surrogateescape"))
    if fresh != kept:
        with contextlib.suppress(OSError):  # disposable, concurrent writers may evict each other's entries
            _save_state(TREE_DIGESTS, fresh)
    return h.hexdigest()[:16]


# what a worker's class gets of ours, besides the flags below (the plain locale, colour and Python switches local classes see)
_CLASS_ENV = ("LANG", "LC_ALL", "LC_CTYPE", "LC_MESSAGES", "TZ", "PYTHONHASHSEED", "PYTHONUTF8", "PYTHONIOENCODING",
              "PYTHONDONTWRITEBYTECODE", "CI", "NO_COLOR", "TERM")
# a flag is FOREMAN_*, SAMPO_* or FM_* with a short plain value (the local child_env passes all three); a name that points
# at a machine, a login or a secret stays home, and so does a test's own override (core.TEST_OVERRIDES: a test sets its own)
_FLAG = re.compile(r"(FOREMAN|SAMPO|FM)_[A-Z0-9_]+")
_NOT_A_FLAG = re.compile(r"HOME|DIR|PATH|TOKEN|KEY|SECRET|PASS|ROOT|ADDR|HOST|USER|STATE|FILE|URL|SOCK|CRED|AUTH")
# review 5: a name can avoid every word above (FM_GH=ghp_…), so the value is judged too: a run of 20 or more letters and
# digits holding both is token-shaped (a flag is a number, a word or a model name), and so is anything redact() masks
_TOKEN_RUN = re.compile(r"[A-Za-z0-9]{20,}")
# T-12134: the identity a class's git commits get on a pod (author and committer alike): neutral, and not the operator's
_GIT_IDENTITY = {"GIT_AUTHOR_NAME": "sampo-worker", "GIT_AUTHOR_EMAIL": "worker@sampo.invalid",
                 "GIT_COMMITTER_NAME": "sampo-worker", "GIT_COMMITTER_EMAIL": "worker@sampo.invalid"}


def _token_like(v):
    return any(re.search(r"[A-Za-z]", r) and re.search(r"\d", r) for r in _TOKEN_RUN.findall(v)) or c.redact(v) != v


def class_env(slot_env, mem, environ=None, operator=()):
    """The environment of a class on a worker, as the local child_env gives a class here (the run's own flags: a test
    reads them the same on a worker) less what is bound to this machine (our paths, tokens, home). `slot_env` is run.py's
    slot variable (set to none so a run.py inside never queues); `mem` the data cap in MB BOOT applies, or 0; `operator`
    the names (without the prefix) that are the operator's switches for this run and no class's."""
    environ = os.environ if environ is None else environ
    env = {k: environ[k] for k in _CLASS_ENV if k in environ}
    for k, v in environ.items():
        if (_FLAG.fullmatch(k) and not _NOT_A_FLAG.search(k) and k.split("_", 1)[1] not in operator and len(v) <= 64
                and "/" not in v and "\0" not in v and not k.startswith(c.TEST_OVERRIDES) and not _token_like(v)):
            env[k] = v
    env.setdefault("FOREMAN_NO_LOCAL_MODELS", "1")
    # As in run.child_env, classes do not rank captures or fall back to live state.
    env.update(FOREMAN_AUTO_RANK="off", FOREMAN_STATE_FALLBACK="0")
    # T-12134: a pod's HOME is empty, so no global git config names an author: a commit a class makes without -c identity
    # exits 128 there. A fixed neutral identity (never this machine's own, a person's name and address) answers it.
    env.update(_GIT_IDENTITY)
    env.update({"TMPDIR": "/tmp", "RUNPY_CPU": "/tmp/.runcpu", "FOREMAN_SCRATCH_ROOT": "/tmp/scratch", slot_env: "none"})
    if mem:
        env["RUNPY_MEM"] = str(mem)
    return env


def toplevel(start):
    p = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=start, capture_output=True, text=True, timeout=30)
    if p.returncode or not p.stdout.strip():
        raise WorkerError("not in a git tree")
    return p.stdout.strip()


# ------------------------------------------------------------------ transports
class Transport:
    """One interface for every way to reach a box. A handle is what sync returns and run takes (opaque to the caller)."""
    kind = ""

    def __init__(self, entry):
        self.entry = entry
        self.name = entry["name"]
        self.address = entry.get("address", "")
        self.max_runs = int(entry.get("max_runs") or DEFAULT_MAX_RUNS)  # runs (pools) this box takes at once, all users' runs
        self.live = 0  # the runs already on the box, as the probe counted them

    def probe(self, timeout=None):  # -> (True, cores) or (False, why); None is PROBE_S, read when called
        raise NotImplementedError

    def admit(self):
        """Refuses (WorkerRefused) a run the box already has max_runs of, before any sync: the probe's count, and a run that
        begins checks again under the box's own lock."""
        if self.live >= self.max_runs:
            raise WorkerRefused(f"{self.live} runs are on this worker already (its max_runs is {self.max_runs})")

    def runtime(self, timeout=None):  # -> the runtime id the worker's Python reports; raises WorkerError
        raise NotImplementedError

    def browser(self, timeout=None):  # -> True when the worker reports a headless Chrome; any doubt is False (T-12429)
        return False

    def prepare(self, timeout=900):  # build what the runtime needs (the image); raises WorkerError
        raise NotImplementedError

    lease_s = 3600  # how long (seconds, on the box's clock) this run holds its synced tree against the box's trim

    def sync(self, root, files, tid):  # -> handle
        raise NotImplementedError

    def limits(self, cores):  # -> (cpus, memory in MB; 0 = no cap) the run's one container may use
        return cores, 0

    def tidy(self):  # clears what ended runs and classes left on the box; -> why it has no room for a class, or ""
        return ""

    def begin(self, handle, secs, cpus=0, mem_mb=0):  # -> session: what run takes; ready for classes, lives at most `secs`
        return handle

    def end(self, session=None):  # ends what begin and sync left on the box for this run; never raises
        return None

    def run_pyargs(self, session, rel, pyargs, env, timeout):  # -> Result (rc, stderr text, seconds, lost)
        raise NotImplementedError


class Local(Transport):
    """A folder standing in for a box (the tests' transport): the tree is copied under it and a class runs with this
    Python in the copy. Entry keys for tests: runtime (what it reports), lose (every run is lost), cores."""
    kind = "local"

    def probe(self, timeout=None):
        return (True, int(self.entry.get("cores") or 2)) if os.path.isdir(self.address) else (False, "folder missing")

    def runtime(self, timeout=None):
        return self.entry.get("runtime") or runtime_id()

    def browser(self, timeout=None):  # T-12429: the entry says so (the tests' stand-in for a box with a browser)
        return bool(self.entry.get("browser"))

    def prepare(self, timeout=900):
        return None

    def sync(self, root, files, tid):
        import shutil
        # the local transport copies the repo's own tracked files (no text redacted: a copy) into the worker folder the user
        # registered, a fresh t-<tree id> folder: no task, brief or machine text. The sink walk counts it unplaced (the ratchet)
        dest = os.path.join(self.address, f"t-{tid}")
        if not os.path.isdir(dest):
            tmp = dest + f".tmp{os.getpid()}"
            shutil.rmtree(tmp, ignore_errors=True)
            os.makedirs(tmp)
            for rel in files:
                to = os.path.join(tmp, rel)
                os.makedirs(os.path.dirname(to), exist_ok=True)
                shutil.copy2(os.path.join(root, rel), to, follow_symlinks=False)
            try:
                os.rename(tmp, dest)
            except OSError:
                shutil.rmtree(tmp, ignore_errors=True)
        return dest

    def run_pyargs(self, handle, rel, pyargs, env, timeout):
        if self.entry.get("delay"):
            time.sleep(float(self.entry["delay"]))
        if self.entry.get("lose"):
            return Result(255, "", float(self.entry.get("delay") or 0), True)
        t0, tmp = time.time(), tempfile.mkdtemp(prefix="sampo-wl-")
        # a box has a PATH of its own, and a /tmp of its own: the class's /tmp paths (a container's) are this folder here
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), **env, "TMPDIR": tmp}
        for k, leaf in (("RUNPY_CPU", ".runcpu"), ("FOREMAN_SCRATCH_ROOT", "scratch")):
            if k in env:
                env[k] = os.path.join(tmp, leaf)
        try:
            with open(os.path.join(tmp, "err"), "wb") as errf:
                p = subprocess.Popen([sys.executable, *pyargs], cwd=os.path.join(handle, rel), env=env,
                                     stdout=subprocess.DEVNULL, stderr=errf, stdin=subprocess.DEVNULL, start_new_session=True)
                try:
                    p.wait(timeout)
                    rc = p.returncode
                except subprocess.TimeoutExpired:
                    _killpg(p.pid)
                    p.wait()
                    rc = -9
                _killpg(p.pid)  # what it left in its group goes with it
            with open(os.path.join(tmp, "err"), encoding="utf-8", errors="replace") as f:
                return Result(rc, f.read(), time.time() - t0, False)
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)


def _killpg(pid):
    """review 5: through the one kill guard (killsafe.killpg): only a plain pid above 1 that this process started, so a
    stubbed Popen's pid 0 never kills the runner's own group."""
    try:
        killsafe.killpg(pid, signal.SIGKILL)
    except OSError:
        pass


class SshDocker(Transport):
    """rsync the tree to <root>/t-<tree id> under the box's home, run a class in a container of the pinned image
    (`sampo-worker:<python version>`: python:<version>-slim with git) over ssh: no network, the user's uid, the tree
    mounted, a tmpfs for /tmp. The box's python is the image's, so parity is the image's version."""
    kind = "ssh-docker"

    def __init__(self, entry):
        super().__init__(entry)
        self.root = str(entry.get("root") or DEFAULT_ROOT)
        self.image = entry.get("image") or image_tag()
        self.token = os.urandom(6).hex()  # this run's on this box: its lease files and its container are named by it
        self.leased, self.begun, self.ended, self.cores, self.mem_kb = False, False, False, 0, 0
        self.cname, self.copy = RUN_PREFIX + self.token, "r-" + self.token

    def scrub(self, text):
        """`text` with this box's address (and its host part) replaced, for a message that may carry ssh's own words."""
        text = str(text)
        for bit in {self.address, self.address.rsplit("@", 1)[-1]}:
            if len(bit) >= 3:  # a shorter bit would mangle the text more than it hides
                text = text.replace(bit, "<box>")
        return text

    def _opts(self):
        opts = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "StrictHostKeyChecking=yes"]
        ctl = control_dir()
        if ctl:
            opts += ["-o", "ControlMaster=auto", "-o", f"ControlPath={ctl}/%C", "-o", "ControlPersist=120"]
        ident = self.entry.get("identity")
        if ident:
            why = _identity_why(ident, False)
            if why:
                raise WorkerError(why)
            opts += ["-i", ident, "-o", "IdentitiesOnly=yes"]  # this box's own key and no other the agent offers
        return opts

    def _ssh(self, command, timeout=None, stdin=None):
        """One command on the box. A timeout or a failure to run ssh is a WorkerError with no address in it."""
        timeout = CTL_S if timeout is None else timeout
        try:
            return subprocess.run(["ssh", *self._opts(), "--", self.address, command], capture_output=True, text=True,
                                  errors="replace", timeout=timeout, stdin=subprocess.DEVNULL if stdin is None else None,
                                  input=stdin)
        except subprocess.TimeoutExpired:
            raise WorkerTimeout("the box did not answer in time") from None
        except (OSError, subprocess.SubprocessError):
            raise WorkerError("ssh did not run") from None

    def probe(self, timeout=None):
        try:
            p = self._ssh("nproc && docker info --format ok && awk '/^MemTotal:/{print $2}' /proc/meminfo && "
                          f"docker ps -q --filter name={RUN_PREFIX} | wc -l", PROBE_S if timeout is None else timeout)
        except WorkerError as e:
            return False, str(e)
        words = p.stdout.split()
        if p.returncode or len(words) < 2 or not words[0].isdigit():
            return False, "ssh or docker is not usable there"
        self.cores = int(words[0])
        self.mem_kb = int(words[2]) if len(words) > 2 and words[2].isdigit() else 0
        self.live = int(words[3]) if len(words) > 3 and words[3].isdigit() else 0  # the runs on the box (their containers)
        return True, self.cores

    def limits(self, cores):
        """(cpus, MB) of the run's container: the entry's own cpus and memory_mb, else the box's cores less a tenth (one at
        least) and 80% of the RAM the probe saw (4 GB when it saw none), so the box's own work keeps its headroom."""
        cpus = int(self.entry.get("cpus") or 0) or max(1, cores - max(1, cores // 10))
        mem = int(self.entry.get("memory_mb") or 0) or (self.mem_kb * 8 // 10 // 1024 if self.mem_kb else 4096)
        return cpus, max(256, mem)

    def prepare(self, timeout=900):
        if not self._ssh(f"docker image inspect {shlex.quote(self.image)} >/dev/null 2>&1", 30).returncode:
            return
        if self.entry.get("image"):
            raise WorkerError("the worker's own image is not on the box (docker pull it there)")
        p = self._ssh(f"timeout {int(timeout)} docker build -q -t {shlex.quote(self.image)} -", timeout,
                      stdin=DOCKERFILE.format(base=base_image()))
        if p.returncode:
            raise WorkerError("building the worker image failed: " + self.scrub((p.stderr or "")[-200:]))

    def runtime(self, timeout=None):
        p = self._ssh(f"docker run --rm --network none {shlex.quote(self.image)} timeout 60 python -c "
                      f"{shlex.quote(RUNTIME_CODE)}", timeout)
        if p.returncode or not p.stdout.strip():
            raise WorkerError("the worker image did not run (build it: sampo workers check NAME --build)")
        return runtime_reply(p.stdout, "the worker image did not report a plain runtime id")

    def browser(self, timeout=None):  # T-12429: BROWSER_CODE run in the class's own image; no answer raises (the box is out)
        p = self._ssh(f"docker run --rm --network none {shlex.quote(self.image)} timeout 60 python -c "
                      f"{shlex.quote(BROWSER_CODE)}", timeout)
        if p.returncode or p.stdout.split()[-1:] not in (["0"], ["1"]):
            raise WorkerError("the worker's browser probe did not answer")
        return p.stdout.split()[-1:] == ["1"]

    def _dir(self):
        return f'"$HOME"/{shlex.quote(self.root)}'

    def _facts(self, name):
        """One ssh for everything a sync decides on: the cache folder's absolute path, its free KB, the box's uid and gid,
        whether the host has rsync, and whether the tree is in hand (else the newest tree there)."""
        d = self._dir()
        # the lease first: from here this run's tree is not the trim's to delete (its expiry is on the box's own clock)
        r = self._ssh(f"mkdir -p {d} && cd {d} && echo $(( $(date +%s) + {int(self.lease_s)} )) > l-{name}-{self.token} && "
                      f"echo \"ROOT $(pwd)\" && echo \"FREE $(df -Pk . | awk 'NR==2{{print $4}}')\" && "
                      f"echo \"USED $(du -sk . | awk '{{print $1}}')\" && "
                      "echo \"IDS $(id -u) $(id -g)\" && { command -v rsync >/dev/null 2>&1 && echo RSYNC 1 || echo RSYNC 0; } && "
                      f"if [ -d {name} ]; then echo HAVE; else echo \"LAST $(readlink last 2>/dev/null)\"; fi")
        if r.returncode:
            raise WorkerError("the worker's cache folder could not be made")
        self.leased = True
        facts = {}
        for line in r.stdout.splitlines():
            k, _, v = line.partition(" ")
            facts[k] = v.strip()
        ids = facts.get("IDS", "").split()
        if not re.fullmatch(r"/[A-Za-z0-9_./-]{1,200}", facts.get("ROOT", "")) or len(ids) != 2 or not all(i.isdigit() for i in ids):
            raise WorkerError("the box answered with something else than its cache folder's facts")
        facts["uid"], facts["gid"] = ids
        return facts

    def _kb(self, root, files):
        return tree_kb(root, files, 1)

    def _send_rsync(self, root, files, abs_root, dest, last, facts):
        # T-12835: --checksum, or --link-dest links a stale same-size, same-mtime file into the tree under the new id
        rsync = ["rsync", "-a", "--checksum", "--files-from=-", "--from0", "-e", shlex.join(["ssh", *self._opts()])]
        if facts.get("RSYNC") != "1":  # the host has none: the receiving rsync runs in the worker image, as the user, on the cache folder
            rsync.append(f"--rsync-path=docker run --rm -i --network none --user {facts['uid']}:{facts['gid']} "
                         f"-v {abs_root}:{abs_root} {self.image} timeout {SYNC_S} rsync")
        if last:
            rsync.append(f"--link-dest={abs_root}/{last}")  # the files the last tree had are linked on the box, not sent again
        rsync += [root.rstrip("/") + "/", f"{self.address}:{dest}/"]
        try:
            p = subprocess.run(rsync, input=("\0".join(files) + "\0").encode("utf-8", "surrogateescape"),
                               capture_output=True, timeout=SYNC_S)
        except subprocess.TimeoutExpired:
            raise WorkerError("the tree sync did not finish") from None
        except (OSError, subprocess.SubprocessError):
            raise WorkerError("the tree sync did not run") from None
        if p.returncode:
            raise WorkerError(f"the tree sync failed (rsync {p.returncode})")

    def _send_tar(self, root, files, dest):
        """Neither the host nor the image has rsync: the files as one tar stream into `tar -x` over ssh."""
        with tempfile.NamedTemporaryFile(prefix="sampo-tar-") as lst:
            lst.write(("\0".join(files) + "\0").encode("utf-8", "surrogateescape"))
            lst.flush()
            tar = ssh = None
            try:
                tar = subprocess.Popen(["tar", "-C", root, "--no-recursion", "--null", "-T", lst.name, "-cf", "-"], stdout=subprocess.PIPE,
                                       stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                ssh = subprocess.Popen(["ssh", *self._opts(), "--", self.address,
                                        f"mkdir -p {shlex.quote(dest)} && tar -xf - -C {shlex.quote(dest)}"],
                                       stdin=tar.stdout, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                tar.stdout.close()
                ssh.wait(SYNC_S)
                tar.wait(30)
            except subprocess.TimeoutExpired:
                raise WorkerError("the tree sync did not finish") from None
            except (OSError, subprocess.SubprocessError):
                raise WorkerError("the tree sync did not run") from None
            finally:
                for p in (tar, ssh):
                    if p is not None and p.poll() is None:
                        p.kill()
                        p.wait()
        if ssh.returncode or tar.returncode:
            raise WorkerError("the tree sync failed (tar)")

    def sync(self, root, files, tid):
        d, name = self._dir(), f"t-{tid}"
        facts = self._facts(name)
        if "HAVE" in facts:
            self._ssh(f"touch {d}/{name}")  # the newest of its folder: the trim below keeps it
            return name
        need = FLOOR_KB + self._kb(root, files)
        free = int(facts["FREE"]) if facts.get("FREE", "").isdigit() else 0
        if free < need:
            raise WorkerError(f"the box is short of disk: {free // 1024} MB free, a sync needs {need // 1024} MB")
        cap = (int(self.entry.get("cap_gb") or 0) * 1024 * 1024) or CAP_KB  # the box's worker folder never outgrows its cap
        used = int(facts["USED"]) if facts.get("USED", "").isdigit() else 0
        if used + self._kb(root, files) > cap:
            raise WorkerError(f"the worker folder on the box is over its size cap ({used // 1024} MB held, cap {cap // 1024} MB)")
        abs_root, tmp = facts["ROOT"], f"{name}.tmp{os.getpid()}"
        dest = f"{abs_root}/{tmp}"
        last = facts.get("LAST", "")
        last = last if re.fullmatch(r"t-[0-9a-f]{16}", last) else ""
        self._ssh(f"rm -rf {shlex.quote(dest)}")
        if facts.get("RSYNC") != "1" and self._ssh(
                f"docker run --rm --network none {shlex.quote(self.image)} timeout 60 sh -c 'command -v rsync'").returncode:
            self._send_tar(root, files, dest)
        else:
            self._send_rsync(root, files, abs_root, dest, last, facts)
        # a repo of the tree for the repo-shape classes (no history), then the folder takes the tree's name at once, and
        # the box keeps the newest MAX_TREES (a run's private copies and a sync's leftovers older than a day go too)
        git = (f"docker run --rm --network none {HARDEN} --user {facts['uid']}:{facts['gid']} -e HOME=/tmp -v {dest}:/w -w /w "
               f"{shlex.quote(self.image)} timeout 300 sh -c 'git init -q && git add -A && git -c user.name=w -c user.email=w@w "
               "commit -qm tree --no-gpg-sign'")
        # the trim: a lease (`l-<tree>-<run>`, holding its expiry on this box's clock) keeps its tree whatever its age; an
        # expired lease is removed first, so a run that died leaves its tree to the next trim after its deadline
        trim = ("now=$(date +%s); for l in l-*; do [ -f \"$l\" ] && [ \"$(cat \"$l\")\" -le \"$now\" ] && rm -f \"$l\"; done; "
                f"for t in $(ls -dt t-???????????????? 2>/dev/null | grep -vx {name} | tail -n +{MAX_TREES}); do live=0; "
                "for l in l-$t-*; do [ -f \"$l\" ] && live=1; done; [ $live = 1 ] || rm -rf $t; done; ")
        fin = (f"cd {d} && {git} >/dev/null && if [ -d {name} ]; then rm -rf {tmp}; else mv {tmp} {name}; fi && "
               f"touch {name} && ln -sfn {name} last && {{ {trim}find . -maxdepth 1 \\( -name 'r-*' -mmin +1440 -o -name 't-*.tmp*' "
               "-mmin +120 \\) -exec rm -rf {} + ; true; }")
        if self._ssh(fin, 600).returncode:
            raise WorkerError("the tree could not be set up on the box")
        return name

    def begin(self, handle, secs, cpus=0, mem_mb=0):
        """This run's one copy of the synced tree and its one container on the box, started once: every class then runs by
        `docker exec` in it. The container is capped (memory, cpus, no capability, no privilege gain) and ends itself at
        `secs` plus LIFE_MARGIN whatever happens to this process (`timeout -s KILL` on its main process), so a run that
        dies leaves nothing running; `end` removes it and the copy earlier. A box short of disk for the copy is refused."""
        if not (cpus and mem_mb):
            dc, dm = self.limits(self.cores or 1)
            cpus, mem_mb = cpus or dc, mem_mb or dm
        d, life = self._dir(), max(1, int(secs)) + LIFE_MARGIN
        etc = f"{self.copy}-etc"  # this run's passwd and group: the image's, plus the box's uid (getpwuid needs an entry)
        # the box's own lock (admit.lock) is taken for the count, the copy and the start: two runs starting at once cannot
        # both pass a count of max_runs - 1; the run that comes second is refused, not queued
        inner = (f"n=$(docker ps -q --filter name={RUN_PREFIX} | wc -l); [ $n -lt {int(self.max_runs)} ] || {{ echo FULL; exit 4; }}; "
                 f"[ \"$(df -Pk . | awk 'NR==2{{print $4}}')\" -ge {FLOOR_KB} ] || {{ echo SHORT; exit 3; }}; "
                 f"cp -a {shlex.quote(handle)} {self.copy} && mkdir -p {etc} && "
                 f"docker run --rm --network none {HARDEN} --user \"$(id -u):$(id -g)\" -v {d}/{etc}:/o {shlex.quote(self.image)} "
                 "sh -c 'cat /etc/passwd > /o/passwd; cat /etc/group > /o/group' ; "
                 f"echo \"sampo-w:x:$(id -u):$(id -g)::/tmp:/bin/sh\" >> {d}/{etc}/passwd; "
                 f"echo \"sampo-w:x:$(id -g):\" >> {d}/{etc}/group; "
                 f"docker run -d --rm --name {self.cname} --network none {HARDEN} "
                 f"--user \"$(id -u):$(id -g)\" --memory {int(mem_mb)}m --cpus {cpus} --pids-limit 4096 "
                 f"--tmpfs /tmp:rw,exec,mode=1777,size=2g "
                 f"--tmpfs {HOMES}:rw,exec,mode=0700,uid=\"$(id -u)\",gid=\"$(id -g)\",size=1g -e HOME={HOMES} "
                 f"-v {d}/{self.copy}:/w -v {d}/{etc}/passwd:/etc/passwd:ro -v {d}/{etc}/group:/etc/group:ro -w /w "
                 f"{shlex.quote(self.image)} timeout -s KILL {life} sleep {life} >/dev/null && echo {UP}")
        cmd = (f"cd {d} && mkdir -p slots && flock -w 120 admit.lock sh -c {shlex.quote(inner)}")
        try:
            p = self._ssh(cmd, 600)
        except WorkerError:
            self.end()
            raise
        if UP not in (p.stdout or ""):
            out = p.stdout or ""
            self.end()
            if "FULL" in out:
                raise WorkerRefused(f"the worker's runs are at its max_runs ({self.max_runs}): this run stays here")
            raise WorkerError("the box is short of disk for this run's copy of the tree" if "SHORT" in out
                              else "the run's container did not start on the box")
        self.begun = True
        return {"handle": handle, "cname": self.cname}

    def end(self, session=None):
        """Kills this run's container and removes its copy and its lease, once; never raises. A box that cannot be reached
        keeps them until the container's own time limit and the lease's expiry (the trim then takes them)."""
        if self.ended or not (self.begun or self.leased):
            return
        self.ended = True
        try:
            self._ssh(f"docker kill {self.cname} >/dev/null 2>&1; docker rm -f {self.cname} >/dev/null 2>&1; cd {self._dir()} "
                      f"&& rm -rf {self.copy} {self.copy}-etc l-t-*-{self.token}; true", 30)
        except WorkerError:
            pass

    def run_pyargs(self, session, rel, pyargs, env, timeout):
        """The class by `docker exec` in this run's container, in its own temp folder (removed after), under
        `timeout -s KILL` at its limit. A class that outruns it is red there (it reruns here); a dropped ssh or a box that
        cannot exec is a lost class."""
        t0 = time.time()
        envs = " ".join(f"-e {shlex.quote(k + '=' + v)}" for k, v in sorted(env.items()))
        limit = max(1, int(timeout))
        # T-11091 live: Sampo refuses a folder to run children in under any world-writable ancestor (ideas.safe_root), so
        # every lane-pilot class went red there with HOME at or under /tmp; the class gets a 0700 HOME of its own under the
        # container's private home mount (HOMES), removed with its temp folder
        script = (f"t=$(mktemp -d) && h=$(mktemp -d -p {HOMES}) && export HOME=\"$h\" TMPDIR=$t RUNPY_CPU=$t/.runcpu "
                  "FOREMAN_SCRATCH_ROOT=$t/scratch || exit 125; "
                  f"timeout -s KILL {limit} python \"$@\" >/dev/null; rc=$?; rm -rf \"$t\" \"$h\"; exit $rc")
        wd = shlex.quote("/w/" + rel if rel else "/w")
        execcmd = (f"docker exec {envs} -w {wd} {session['cname']} sh -c {shlex.quote(script)} sh {shlex.join(pyargs)}; "
                   f"echo {SENTINEL} $?")
        # a class takes one of the box's slots (flock -n slots/s-K.lock, K below the box's cores) for as long as it runs:
        # every slot busy means the box has no room for it, and the class runs here (NO_SLOT, no suspect mark)
        slots = " ".join(str(k) for k in range(max(1, int(self.cores or 1))))
        cmd = (f"cd {self._dir()} && mkdir -p slots && for k in {slots}; do "
               f"flock -n slots/s-$k.lock -c {shlex.quote(execcmd)} && exit 0; done; echo {BUSY}")
        try:
            p = self._ssh(cmd, limit + RUN_GRACE)
        except WorkerTimeout:  # T-12277: the box's step outran its time: a lost class (the node is marked, the class reruns here), never a red
            return Result(255, "", time.time() - t0, True, "the box's step outran its time")
        except WorkerError:
            return Result(255, "", time.time() - t0, True)
        if BUSY in (p.stdout or "") and not re.search(rf"{SENTINEL} \d+", p.stdout or ""):
            return Result(NO_SLOT, "", time.time() - t0, False)
        m = re.search(rf"{SENTINEL} (\d+)\s*\Z", p.stdout or "")
        if not m or p.returncode == 255 or m.group(1) in ("125", "126", "127"):  # ssh failed, or docker could not exec the class
            return Result(255, "", time.time() - t0, True)
        return Result(int(m.group(1)), self.scrub(p.stderr or ""), time.time() - t0, False)


# the private folder for a class's HOME and XDG_RUNTIME_DIR (ideas.safe_root refuses any folder with a group- or
# other-writable ancestor, and the pod's /work is sticky and shared, so a folder under it is refused). The first of these
# that holds, with every ancestor owned by root or by us and nothing but us able to write above it, gets a 0700 folder
# of ours: its own HOME, then /opt (tools are unpacked there), /run and /var/lib. None fits: SAMPO-PRIVATE none.
PRIVATE_SETUP = (
    'ok_dir() { d="$1"; while :; do s=$(stat -c %A "$d" 2>/dev/null) || return 1; u=$(stat -c %u "$d" 2>/dev/null) || return 1; '
    '[ "$u" = 0 ] || [ "$u" = "$(id -u)" ] || return 1; '
    'case "$s" in d*) ;; *) return 1;; esac; '
    'case "$s" in ?????w*|????????[wt]*) return 1;; esac; '
    '[ "$d" = / ] && return 0; d=$(dirname "$d"); done; }; '
    'priv=none; why=""; '
    'try() { l=$1; c=$2; if [ -z "$c" ]; then r=unset; elif [ ! -d "$c" ]; then r=absent; elif ! ok_dir "$c"; then r=unsafe; '
    'else b="$c/sampo-private-$(id -u)"; mkdir -p "$b/home" 2>/dev/null; chmod 700 "$b" "$b/home" 2>/dev/null; '
    'if [ "$(stat -c %u "$b" 2>/dev/null)" != "$(id -u)" ]; then r=mkdir; elif ! ok_dir "$b"; then r=unsafe; '
    'else r=ok; priv=$b; fi; fi; why="$why $l=$r"; [ "$r" = ok ]; }; '
    'try home "$HOME" || try opt /opt || try run /run || try var /var/lib; '
    'echo SAMPO-PRIVATE "$priv"; echo SAMPO-PRIVATE-WHY "$why"; ')


def work_check(work):
    """T-11382: the shell check of a kith pod's WORK folder, prefixed to every class and every probe. Ours (not group or
    other writable, owned by this user) is fine; so is a sticky folder of root's or ours, the pod's shared /work: others
    cannot remove or rename this run's entries there. Anything else open to others, or not this user's, is refused with
    SENTINEL 125 (the class is lost with LOST_WHY[125], and no class runs in it). Written so the probe and a class agree."""
    work = shlex.quote(work)
    return (f"ok=1; s=$(stat -c %A {work}) || ok=0; u=$(stat -c %u {work}) || ok=0; "
            f"case \"$s\" in ?????????[tT]) st=1;; *) st=0;; esac; "
            f"if [ $st = 1 ]; then [ \"$u\" = 0 ] || [ \"$u\" = \"$(id -u)\" ] || ok=0; "
            f"else case \"$s\" in ?????w*|????????w*) ok=0;; esac; [ \"$u\" = \"$(id -u)\" ] || ok=0; fi; "
            f"[ $ok = 1 ] || {{ echo {SENTINEL} 125; exit 0; }}; ")


EXTRAS = ".sampo-extras"  # T-12342: a delta put's list (NUL-separated) of the copy's paths the tree no longer has; the pod removes them
NO_BASE = "SAMPO-NO-BASE"  # T-12342: the pod's answer when there is no base to copy: the put is the whole tree
KITH_COPY = re.compile(r"r-[0-9a-f]{12}")  # a kith copy's folder name (the run's token: 6 random bytes in hex)


def base_of(name):
    """T-12342: the pod copy that the worker's last successful tree put left (its folder name), or '' when none is recorded."""
    row = health().get(name)
    b = row.get("base") if isinstance(row, dict) else None
    return b if isinstance(b, str) and KITH_COPY.fullmatch(b) else ""


def note_base(name, copy, digests=None):
    """T-12342: the copy a successful tree put left on the pod, kept as the worker's base for the next put (under the health lock).
    T-12342 review (intent): `digests`, the put's per-file content digests, are saved first, so a base is recorded only once
    the next put can compare content against it (a stamp alone misses an edit that kept size and mtime)."""
    with _health_lock():
        if digests is not None:
            saved = _read(KITH_DIGESTS, {})
            saved[name] = {"copy": copy, "digests": digests}
            _save_state(KITH_DIGESTS, saved)
        data = health()
        row = data.get(name) if isinstance(data.get(name), dict) else {}
        row["base"] = copy
        data[name] = row
        _save_state(HEALTH, data)


def _base_digests(name, base):
    """T-12342 review (intent): the per-file content digests the worker's last successful put recorded, {} when none: a file
    without a recorded digest is sent, so a worker whose record was lost pays one whole tree."""
    rec = _read(KITH_DIGESTS, {}).get(name)
    # Another run may have published a new base while we copied the previous one.
    if not base or not isinstance(rec, dict) or rec.get("copy") != base:
        return {}
    dig = rec.get("digests")
    return dig if isinstance(dig, dict) else {}


def _digest(path):
    """T-12342 review (intent): what a delta put compares content by — a file's bytes as sha256, a symlink its target string.
    A stamp can be kept through an edit (cp -p, a tar extract, an editor that restores mtime); content cannot."""
    if stat.S_ISLNK(os.lstat(path).st_mode):
        return hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _stamp(path):
    """T-12342: what a delta put compares, a file's size, mtime in ns and mode (the pod's copy keeps all three through tar and cp -a).
    A symlink is compared as the link itself (lstat), as the pod's find lists it.
    T-12342 review (intent): a stamp is no proof of same content — _digest is what an edit a stamp keeps is caught by."""
    st = os.lstat(path)
    return st.st_size, st.st_mtime_ns, stat.S_IMODE(st.st_mode)


def _ns(text):  # find's %T@ ("secs.frac") as whole nanoseconds, never through a float
    secs, _, frac = str(text).partition(".")
    return int(secs) * 10**9 + int((frac + "000000000")[:9])


def _free_kb(path):
    """Shell: $free is the free KB of the disk `path` (already quoted) is on, empty when df does not say. No awk or tail."""
    return (f"free=$(df -Pk {path} 2>/dev/null | while read -r a b c d e; do case $d in (''|*[!0-9]*) ;; (*) echo $d ;; esac; done); ")


def _trim(base):
    """Shell, run in a pod's WORK: removes the tree copies of ended runs (a lease l-TOKEN at or before now) but `base`, the next
    put's source, and a copy with no lease at all (a put that went on after its run's end). Adds their bytes to $freed."""
    keep = shlex.quote(base or "none")
    return ("now=$(date +%s); drop() { n=$(du -sk \"$1\" 2>/dev/null); rm -rf \"$1\"; n=${n%%[[:space:]]*}; "
            "freed=$((freed + ${n:-0} * 1024)); }; "
            "ended() { [ \"$(cat \"$1\" 2>/dev/null || echo \"$now\")\" -le \"$now\" ] 2>/dev/null; }; "
            f"for l in l-*; do [ -f \"$l\" ] && [ \"r-${{l#l-}}\" != {keep} ] && ended \"$l\" || continue; "
            "drop \"r-${l#l-}\"; rm -f \"$l\"; done; "
            f"for r in r-*; do [ -d \"$r\" ] && [ \"$r\" != {keep} ] && [ ! -e \"l-${{r#r-}}\" ] && drop \"$r\"; done; ")


def masked(text, scrub=str):
    """A worker's text as it may be kept or shown: the box's names (`scrub`), secrets, addresses and token-shaped runs masked."""
    text = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b|\[[0-9a-fA-F:]{3,}\](?::\d+)?", "<address>", c.redact(scrub(str(text or ""))))
    return _TOKEN_RUN.sub(lambda m: "<...>" if _token_like(m.group(0)) else m.group(0), text)


def _said(text, scrub=str):
    """A failed step's own words for a line people read: its last non-empty line, with the box's names (`scrub`), any address
    and anything secret-shaped masked, 160 characters at most."""
    lines = [x.strip() for x in str(text or "").splitlines() if x.strip()]
    if not lines:
        return ""
    return masked(lines[-1], scrub)[:160]


class Kith(Transport):
    """A kith cluster's worker (kith's guide, docs/guide/workers.md): a pod of the cluster (a NodeWorkload's copy, NAME-nN)
    runs the class by `kith exec`, and the tree goes in by tar through the same exec into WORK/t-<tree id>. The client is
    kith's own, built with the remote feature; the server, the identity folder or the context are machine-local in this
    entry and never printed. Each class takes one of the pod's slots (flock on WORK/slots), as on an ssh-docker box."""
    kind = "kith"

    def __init__(self, entry):
        super().__init__(entry)
        self.client = str(entry.get("client") or "kith")
        self.context = str(entry.get("context") or "")
        self.server = str(entry.get("server") or "")
        self.identity_dir = str(entry.get("identity_dir") or "")
        self.pod = str(entry.get("pod") or "")
        self.work = str(entry.get("work") or "/work")
        self.private_why = ""
        self.missing_fixtures = frozenset()  # only positive reports of a missing prerequisite restrict this pod
        self.private = None  # the pod's private folder for a class's HOME, set by the probe (PRIVATE_SETUP); None when none fits
        self.max_runs = int(entry.get("max_runs") or DEFAULT_MAX_RUNS)
        self.live, self.cores, self.ended = 0, 0, False  # live: kith keeps no run count (the slots do)
        # T-11091 review 4 F3: this run's own copy of the tree and its lease, named by a token no other run shares
        self.token = os.urandom(6).hex()
        self.copy, self.lease = "r-" + self.token, "l-" + self.token
        self.leased = self.putting = self.swept = False
        self.room_kb = self.trees = None  # the pod's free disk and its tree copies as the last sweep counted them; None: not known

    def scrub(self, text):
        text = str(text)
        # F4a: the server's host part, the pod and the work folder reach health and check too, so they are scrubbed as well
        for bit in {self.server, self.server.partition(":")[0], self.identity_dir, self.context, self.pod, self.work}:
            if len(bit) >= 3:
                text = text.replace(bit, "<kith>")
        return text

    def _conn(self):
        if self.context:
            return [self.client, "--context", self.context]
        return [self.client, "--server", self.server, "--identity", self.identity_dir]

    def missing(self):
        """What is not there for a kith worker, each piece named plainly (no address, no path)."""
        import shutil
        out = []
        if not shutil.which(self.client):
            out.append(f"the kith client ({self.client}) is not on PATH")
        if not self.context and not self.server:
            out.append("the entry names no context or server (sampo workers add NAME --transport kith --context NAME)")
        if not self.context and (not self.identity_dir or not os.path.isdir(self.identity_dir)):
            out.append("the entry names no identity folder that exists (--identity-dir PATH)")
        if not self.pod:
            out.append("the entry names no pod (--pod NAME-nN, the copy of sampo-worker on that node)")
        return out

    def _cli(self, args, timeout=None, stdin=None):
        """kith with `args`: (rc, stdout bytes, stderr text scrubbed). A client that cannot run is a WorkerError."""
        try:
            p = subprocess.run([*self._conn(), *args], input=stdin, capture_output=True, timeout=timeout or CTL_S, check=False)
        except subprocess.TimeoutExpired:
            raise WorkerTimeout("the kith step outran its time")
        except OSError:
            raise WorkerError(f"the kith client ({self.client}) could not be run")
        return p.returncode, p.stdout or b"", self.scrub((p.stderr or b"").decode("utf-8", "replace"))

    def _exec(self, script, timeout=None, stdin=None):
        return self._cli(["exec", self.pod, "--", "sh", "-c", script], timeout, stdin)

    def probe(self, timeout=None):
        why = self.missing()
        if why:
            return False, "; ".join(why)
        try:  # T-11382: the WORK check runs here too, so `sampo workers check` says what a class would be refused for
            work = shlex.quote(self.work)  # the sync makes the folder too: an absent one is made here, then checked
            rc, out, err = self._exec(f"mkdir -p {work} 2>/dev/null; " + work_check(self.work) + PRIVATE_SETUP
                                      + "command -v bwrap >/dev/null 2>&1 || echo SAMPO-NO-BWRAP; "
                                      + "if [ -d /var/tmp ] && [ ! -w /var/tmp ]; then echo SAMPO-VARTMP-RO; fi; "
                                      + "echo SAMPO-KITH-UP; echo SAMPO-MEM $(cat /sys/fs/cgroup/memory.max 2>/dev/null || echo none); nproc",
                                      PROBE_S if timeout is None else timeout)
        except WorkerError as e:
            return False, str(e)
        if rc != 0:
            if "remote feature" in err:
                return False, f"the kith client was built without the remote feature: no --server and no exec ({self.client})"
            if "exec" in err and ("unrecognized" in err or "unknown" in err or "no such" in err):
                return False, f"the kith client has no exec subcommand yet ({self.client})"
            why = "kith exec into the pod failed" + (f": {err.strip().splitlines()[0][:160]}" if err.strip() else "")
            status = self.pod_status()  # T-13095: the pod's own words (its disk under reserve, fork refused) say why it is down
            return False, why + (f"; the pod says: {status}" if status else "")
        if f"{SENTINEL} 125" in out.decode("utf-8", "replace"):
            return False, LOST_WHY[125]
        lines = out.decode("utf-8", "replace").split()
        if "SAMPO-KITH-UP" not in lines:
            return False, "the pod did not answer the exec"
        cores = int(lines[-1]) if lines[-1].isdigit() else 0
        missing = set()
        if "SAMPO-NO-BWRAP" in lines:
            missing.add("bwrap")
        if "SAMPO-VARTMP-RO" in lines:
            missing.add("var_tmp")
            # helpers.worker_temp only falls back to /var/tmp for slots outside the two temporary roots.
            if not (os.path.normpath(self.work) + "/").startswith(("/tmp/", "/var/tmp/")):
                missing.add("worker_temp")
        self.missing_fixtures = frozenset(missing)
        priv = re.search(r"SAMPO-PRIVATE (\S+)", out.decode("utf-8", "replace"))
        self.private = None if not priv or priv.group(1) == "none" else priv.group(1)  # None: no folder fits (see PRIVATE_SETUP)
        why = re.search(r"SAMPO-PRIVATE-WHY(.*)", out.decode("utf-8", "replace"))
        self.private_why = why.group(1).strip() if why else "no answer"  # each candidate's code: unset, absent, unsafe, mkdir, ok
        mem = re.search(r"SAMPO-MEM (\d+)", out.decode("utf-8", "replace"))  # T-14839: the pod's memory limit in bytes, when it has one
        if mem and cores:  # the classes share the pod's memory: as many slots as POD_SLOT_MB each fit, never more than its cores
            cores = min(cores, max(1, int(mem.group(1)) // (POD_SLOT_MB << 20)))
        cap = int(self.entry.get("cores") or 0)
        self.cores = max(1, min(cap, cores) if cap and cores else (cap or cores or 2))
        return True, self.cores

    def runtime(self, timeout=None):
        rc, out, err = self._exec(f"python3 -c {shlex.quote(RUNTIME_CODE)}", timeout)
        if rc:
            raise WorkerError("the pod's Python did not report its runtime")
        return runtime_reply(out.decode("utf-8", "replace"), "the pod's Python did not report a plain runtime id")

    def browser(self, timeout=None):  # T-12429: BROWSER_CODE in the pod; no answer raises (the pod is out for the run)
        rc, out, err = self._exec(f"python3 -c {shlex.quote(BROWSER_CODE)}", timeout)
        text = out.decode("utf-8", "replace").split()[-1:]
        if rc or text not in (["0"], ["1"]):
            raise WorkerError("the pod's browser probe did not answer")
        return text == ["1"]

    def prepare(self, timeout=900):
        return None  # the pod's image is the cluster's: nothing to build here

    def sync(self, root, files, tid):
        """The tree in: tar of the listed files (a list file, not a pipe: a long list cannot wedge the pipes), through one
        kith exec that unpacks it into this run's own folder of the pod's WORK (r-TOKEN, never a folder another run uses).
        Before it, the pod's WORK drops the copies whose leases ran out (l-TOKEN holds its expiry on the pod's clock); this
        run's lease is written first, so a copy never exists without one (T-11091 review 4 F3).
        T-12342: when the pod holds the worker's base (its last successful put's copy, still leased), this run's copy is
        that base copied with cp -a, and only the files whose size, mtime (ns), mode or content digest differ from the pod's
        copy go in the tar (T-12342 review intent: a stamp the pod's copy kept through an edit — same size, mtime restored —
        is no proof of same content, so every file's sha256 is compared against the last put's recorded digests); the paths
        the copy has and the tree does not are removed on the pod. No base, or a copy that failed, is the whole tree as
        before. The base and the digests are recorded only after the put lands."""
        dest = f"{self.work}/{self.copy}"
        work, copy = shlex.quote(self.work), shlex.quote(self.copy)
        base = base_of(self.name)
        self.leased = True  # from here the pod may hold this run's lease and copy: end leaves them to the lease's expiry
        self.putting = True  # an end that comes now (the run closed) is left to the warm-up's own end, after the put
        try:
            return self._put(root, files, dest, work, copy, base)
        finally:
            self.putting = False

    def _put(self, root, files, dest, work, copy, base):
        # what ended runs and classes left goes first, and the tree is put only where it leaves the node its reserve
        copy_kb = tree_kb(root, files)
        need = KITH_ROOM_KB + copy_kb
        self.sweep(need)
        if self.room_kb is not None and self.room_kb < need:
            raise WorkerError(self._short(need))
        # one exec: the lease first (a copy never exists without one), this run's copy made from the base (or empty) and,
        # when the copy is a base, its manifest (size, mtime ns, mode, path; NUL-separated)
        prep = (f"mkdir -p {work} && cd {work} && now=$(date +%s) && "
                f"echo $(( now + {int(self.lease_s)} )) > {self.lease} && rm -rf {copy} && mkdir {copy} && "
                f"if [ -n {shlex.quote(base)} ] && [ -d {shlex.quote(base)} ] && cp -a {shlex.quote(base)}/. {copy}/ 2>/dev/null && "
                f"cd {copy} && find . \\( -type f -o -type l \\) -printf '%s %T@ %m %P\\0' 2>/dev/null; "
                f"then :; else cd {work} && rm -rf {copy} && mkdir {copy} && printf '%s\\0' {NO_BASE}; fi")
        rc, out, err = self._exec(prep, SYNC_PUT_S)
        if rc:
            raise self._failed(f"the pod's folder for the tree could not be made (exit {rc})", err)
        recs = out.split(b"\0")
        delta = NO_BASE.encode() not in recs  # a failed listing ends in the NO_BASE record, whatever it printed before
        pod = {}
        if delta:
            for rec in recs:
                if rec:
                    size, mtime, mode, rel = rec.decode("utf-8", "surrogateescape").split(" ", 3)
                    pod[rel] = (int(size), _ns(mtime), int(mode, 8))
        # T-12342 review (intent): every file's content digest, on every put (delta or whole tree): the put that lands
        # records them and the next one compares them, so an edit that kept the stamp (same size, mtime restored — cp -p,
        # a tar extract, an editor) is still sent. The record is the tree as seen at this decision; a file that changes
        # afterwards differs from its recorded digest and is sent again, never the reverse.
        digests = {}
        for rel in files:
            try:
                digests[rel] = _digest(os.path.join(root, rel))
            except OSError:
                digests[rel] = None  # unreadable: sent, as its stamp says when it is gone
        send, extras = list(files), []
        if delta:  # the files to send: those the pod's copy does not hold as they are; the extras: those the tree no longer has
            have = set(files)
            recorded = _base_digests(self.name, base)
            send = []
            for rel in files:
                try:
                    stamp = _stamp(os.path.join(root, rel))
                except OSError:
                    stamp = None  # gone under us: sent, so the tar says so as it does for a whole-tree put
                if not digests[rel] or pod.get(rel) != stamp or recorded.get(rel) != digests[rel]:
                    send.append(rel)
            extras = [rel for rel in pod if rel not in have]
        tmp = tempfile.mkdtemp(prefix="sampo-kith-")
        try:
            ok, err = self._put_tar(root, send, extras if delta else None, tmp)
            if not ok and delta:  # T-12342: a delta the pod could not take (a path that changed kind, say): the whole tree, from a fresh copy
                ok, err = self._put_tar(root, files, None, tmp)
            if not ok:
                raise self._failed("the tree could not be put into the pod", err)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        # The sweep measured free space before this copy. Even a delta leaves a whole tree on disk.
        if self.room_kb is not None:
            self.room_kb -= copy_kb
        # This transfer already succeeded. A read-only profile or a busy health lock costs
        # the next run its cache update, just as a failed health write leaves a ready worker up.
        with contextlib.suppress(OSError):
            note_base(self.name, self.copy, digests)
        return dest

    def _failed(self, what, err):
        """The error of a step in the pod: its own output, and the pod's status where kith has one to give (its disk, a kill)."""
        said, status = _said(err, self.scrub), self.pod_status()
        return WorkerStep(what, "; ".join(x for x in (said or "it printed nothing", status and f"the pod says: {_said(status)}") if x))

    def _short(self, need):
        return (f"the pod is short of disk ({self.room_kb // 1024} MB free, {need // 1024} MB needed"
                + (f", {self.trees} tree copies there)" if self.trees is not None else ")"))

    def tidy(self):
        self.sweep(KITH_ROOM_KB)
        return self._short(KITH_ROOM_KB) if self.room_kb is not None and self.room_kb < KITH_ROOM_KB else ""

    def _put_tar(self, root, send, extras, tmp):
        """One put: tar of `send` (and the EXTRAS list when `extras` is not None: a delta) through one kith exec into this
        run's copy. -> (True, "") when it landed, (False, stderr) when the pod refused it; a put that outran its time or a
        client that cannot run raises WorkerError."""
        work, copy = shlex.quote(self.work), shlex.quote(self.copy)
        listing = os.path.join(tmp, "list")
        with open(listing, "wb") as f:
            f.write(b"\0".join(os.fsencode(x) for x in send))
        tar_args = ["tar", "-c", "--format=pax", "-C", root, "--no-recursion", "--null", "-T", listing]  # pax keeps the mtime's ns
        # the whole put starts from an empty copy; a delta lands on the copy the prep made from the base
        put = f"cd {work} && rm -rf {copy} && mkdir {copy} && cd {copy} && tar x"
        if extras is not None:
            with open(os.path.join(tmp, EXTRAS), "wb") as f:
                f.write(b"\0".join(os.fsencode(x) for x in extras))
            tar_args += ["-C", tmp, EXTRAS]  # EXTRAS always goes (even empty), so the archive is never an empty one
            # T-12342 review (adversary): the chain's exit status must outlive the cleanup — a trailing bare `rm -f`
            # reported a failed `tar x` as landed, and the partial copy was recorded as the next base
            put = (f"cd {work}/{copy} && {{ tar x && xargs -0 -r rm -f -- < {EXTRAS}; }}; "
                   f"rc=$?; rm -f {EXTRAS}; exit $rc")
        try:
            with open(os.path.join(tmp, "tar.err"), "wb") as tar_err:
                tar = subprocess.Popen(tar_args, stdout=subprocess.PIPE, stderr=tar_err)
            ex = None
            try:
                ex = subprocess.Popen([*self._conn(), "exec", self.pod, "--", "sh", "-c", put],
                                      stdin=tar.stdout, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
                tar.stdout.close()
                _, err = ex.communicate(timeout=SYNC_PUT_S)
                tar.wait(timeout=60)
            finally:
                if ex is not None and ex.poll() is None:  # a put that outran its time: its exec goes too
                    ex.kill()
                    ex.wait()
                if tar.poll() is None:
                    tar.kill()
                    tar.wait()
        except (subprocess.TimeoutExpired, subprocess.SubprocessError) as e:
            raise WorkerError("the tree could not be put into the pod" if not isinstance(e, subprocess.TimeoutExpired)
                              else "the tree's put outran its time")
        except OSError:
            raise WorkerError(f"the kith client ({self.client}) could not be run")
        said = (err or b"").decode("utf-8", "replace")
        if ex.returncode == 0 and tar.returncode:  # the pod took what it got: this machine's own tar failed (a file that went)
            with open(os.path.join(tmp, "tar.err"), "rb") as f:
                lines = f.read().decode("utf-8", "replace").strip().splitlines()[:1]  # the first names the file, the last says "exiting"
            said = "tar on this machine: " + (lines[0] if lines else f"exit {tar.returncode}")
        return (ex.returncode == 0 and tar.returncode == 0), said

    def begin(self, handle, secs, cpus=0, mem_mb=0):
        self.begun = True
        if not self.swept:  # T-13095: what a class left behind goes before this run's first class (the sync did it already)
            self.sweep()
        return {"handle": handle, "cname": self.pod}

    def sweep(self, want_kb=0):
        """T-13095: removes what classes and runs left in the pod and records the bytes in the health file: the tree copies of
        ended runs (_trim; the base too when the disk has under `want_kb` free), WORK/tmp/sK.*, WORK/home/sK.* and the
        private folder's home/sK.* of a slot K that no class holds (its flock is free), and POD_OLD_TMP/tmp.* folders of this
        user while every slot is free (made before the slot names). It reads the pod's free disk and its copies (room_kb,
        trees). /opt/tools is the pod's own git and stays. Best effort: a pod that does not answer sweeps nothing. -> the bytes."""
        work, old = shlex.quote(self.work), shlex.quote(POD_OLD_TMP)
        homes = f" {shlex.quote(self.private + '/home')}/s*.*" if self.private else ""
        base = base_of(self.name)
        # a slot's folder goes while its lock is held, so a class that takes the slot after the test cannot lose its folder
        take = ("n=$(du -sk \"$1\" 2>/dev/null) && rm -rf \"$1\" && echo \"${n%%[[:space:]]*}\"")  # du's first field: KiB
        script = (f"cd {work} 2>/dev/null || {{ echo SWEPT 0; exit 0; }}; mkdir -p slots; freed=0; {_trim(base)}"
                  f"for d in tmp/s*.* home/s*.*{homes}; do [ -d \"$d\" ] || continue; k=${{d##*/s}}; k=${{k%%.*}}; "
                  "case $k in ''|*[!0-9]*) continue ;; esac; "
                  f"n=$(flock -n slots/s-$k.lock sh -c {shlex.quote(take)} sh \"$d\" 2>/dev/null); "
                  "freed=$((freed + ${n:-0} * 1024)); done; "
                  # A previous session can hold a slot above this run's CPU allowance.
                  "free=1; for lock in slots/s-*.lock; do [ -f \"$lock\" ] || continue; "
                  "flock -n \"$lock\" sh -c : 2>/dev/null || { free=0; break; }; done; "
                  f"if [ $free = 1 ]; then for d in {old}/tmp.*; do [ -d \"$d\" ] && [ -O \"$d\" ] || continue; "
                  f"[ -n \"$(find \"$d\" -maxdepth 0 -mmin +{POD_OLD_MIN} 2>/dev/null)\" ] || continue; "
                  "drop \"$d\"; done; fi; "
                  f"{_free_kb('.')}"
                  + (f"if [ \"${{free:-{int(want_kb)}}}\" -lt {int(want_kb)} ] && [ -f l-{base[2:]} ] && ended l-{base[2:]}; then "
                     f"drop {base}; rm -f l-{base[2:]}; {_free_kb('.')}fi; " if base else "")
                  + "n=0; for r in r-*; do [ -d \"$r\" ] && n=$((n + 1)); done; echo ROOM ${free:-none} $n; echo SWEPT $freed")
        self.room_kb = self.trees = None
        try:
            rc, out, err = self._exec(script, SWEEP_S)
        except WorkerError:
            return 0
        text = out.decode("utf-8", "replace")
        m, room = re.search(r"SWEPT (\d+)", text), re.search(r"ROOM (\d+) (\d+)", text)
        if room and rc == 0:
            self.room_kb, self.trees = int(room.group(1)), int(room.group(2))
        self.swept = rc == 0
        swept = int(m.group(1)) if m and rc == 0 else 0
        with contextlib.suppress(OSError):  # accounting cannot disable a worker with a read-only profile
            note_swept(self.entry["name"], swept)
        return swept

    def pod_status(self):  # T-13095: the pod's own status message (its NodeWorkload's, by kith get), only the kinds KITH_STATUS names
        try:
            rc, out, err = self._cli(["get", "NodeWorkload", re.sub(r"-n\d+$", "", self.pod), "-o", "json"], STATUS_S)
            data = json.loads(out.decode("utf-8", "replace")) if rc == 0 else None
        except (WorkerError, ValueError):
            return ""
        for text in _status_texts(data.get("status") if isinstance(data, dict) else None):
            if KITH_STATUS.search(text):
                return self.scrub(text)[:200]
        return ""

    def run_pyargs(self, session, rel, pyargs, env, timeout):
        """The class by `kith exec` in the pod, in a temp HOME of its own, under `timeout -s KILL` at its limit, on one of the
        pod's slots (flock -n WORK/slots/s-K.lock for K below its cores). Red there is a result; a dropped exec is lost;
        every slot busy is NO_SLOT."""
        envs = " ".join(f"{k}={shlex.quote(v)}" for k, v in sorted(env.items()))
        return self._in_slot(session, rel, f"python {shlex.join(pyargs)} >/dev/null", envs, timeout)

    def run_agent(self, session, argv, prompt, timeout, token_file, bill=None):
        """T-11098: a headless agent (`argv`, its prompt on stdin) in the pod: (Result, what it printed, the diff of what it
        changed). It works in a copy of this run's tree made for it alone, on one of the pod's slots, and takes that copy with
        it, so no test class ever runs on an agent's edits. Task state, leases and the lane stay on this machine.
        token_file: a file on the node that the owner put there for agents. This machine never sends, reads or prints a login:
        the node's shell hands that token to the agent's process alone (never on a command line), HOME is an empty folder,
        and what comes back is searched for it there before it leaves. The tools open nothing outside the copied tree:
        AGENT_GATE judges every call by its real path, beside claude's own path rules, and a link that leads out is not copied.
        exit 3: no such command, or no copy; 5: no usable token file; 6: the token was in what came back, so nothing is kept.
        bill: a dict that gets `ran` (False only when the agent never started) and what agent_answer read of the cost."""
        put = lambda name, text: f'printf %s {shlex.quote(text)} >"$TMPDIR/{name}"; '  # noqa: E731
        run = " ".join(shlex.quote(a) for a in argv) + ' --settings "$TMPDIR/settings.json"'
        git = 'git --git-dir="$TMPDIR/git" --work-tree=. '  # outside the tree: the agent can't write a hook or a filter into it
        hook = {"type": "command", "command": 'python3 "$TMPDIR/gate.py" "$TMPDIR/tree" || exit 2', "timeout": 20}
        steps = (f'umask 077; f={shlex.quote(token_file)}; tok=; [ -f "$f" ] && [ ! -L "$f" ] && case $(stat -c %a "$f") in *00) '
                 'IFS= read -r tok <"$f" || :;; esac; [ -n "$tok" ] || exit 5; cat >"$TMPDIR/prompt"; '
                 + put("gate.py", AGENT_GATE) + put("settings.json", json.dumps({"hooks": {"PreToolUse": [{"matcher": "*", "hooks": [hook]}]}}))
                 + 'cp -a . "$TMPDIR/tree" && cd "$TMPDIR/tree" && rm -rf .git || exit 3; here=$(pwd -P); '
                 'find . -type l | while IFS= read -r l; do case "$(readlink -f -- "$l")" in "$here"/*) ;; *) rm -f -- "$l";; esac; done; '
                 + f'{git}init -q && {git}add -A -f . && {git}-c user.name=sampo -c user.email=sampo@localhost commit -q -m base || exit 3; '
                 f'command -v {shlex.quote(argv[0])} >/dev/null || {{ echo "the agent command is not on the PATH" >&2; exit 3; }}; '
                 f'( CLAUDE_CODE_OAUTH_TOKEN=$tok; export CLAUDE_CODE_OAUTH_TOKEN; exec {run} ) <"$TMPDIR/prompt" >"$TMPDIR/out" 2>"$TMPDIR/err"; '
                 f'r=$?; {git}add -A .; {git}diff --cached --binary HEAD >"$TMPDIR/diff"; '
                 'printf "%s\\n" "$tok" >"$TMPDIR/pat"; grep -qFf "$TMPDIR/pat" "$TMPDIR/out" "$TMPDIR/err" "$TMPDIR/diff" && exit 6; '
                 'cat "$TMPDIR/err" >&2; '
                 f'echo {AGENT}-OUT; head -c {AGENT_OUT_MAX + 1} "$TMPDIR/out" | base64; echo {AGENT}-DIFF; base64 "$TMPDIR/diff"; echo {AGENT}-END; '
                 'case $r in 3|5|6|125|126|127) r=1;; esac; exit $r')
        heard = []
        got = self._in_slot(session, "", f"sh -c {shlex.quote(steps)}", "", timeout, stdin=prompt.encode("utf-8"), heard=heard)
        m = re.search(rf"(?s){AGENT}-OUT\n(.*?){AGENT}-DIFF\n(.*?){AGENT}-END", heard[-1] if heard else "")
        bill = {} if bill is None else bill
        bill["ran"] = bool(m) or got.lost or got.rc not in (NO_SLOT, NO_ROOM, 3, 5)
        out, diff = (base64.b64decode(x).decode("utf-8", "replace") for x in m.groups()) if m and len(m[1]) <= 2 * AGENT_OUT_MAX else ("", "")
        said, cost = agent_answer(out, argv)
        bill.update(cost)
        clean = lambda text: self.scrub(c.redact(text))  # noqa: E731
        if why := patch_fault(diff):
            return got._replace(rc=got.rc or 1, err=f"its change is not kept: {why}"), clean(said), ""
        return got._replace(err=clean(got.err)), clean(said), diff

    def _in_slot(self, session, rel, program, envs, timeout, stdin=None, heard=None):
        """`program` (shell text) in `rel` of this run's copy, on a free slot of the pod, under the class rules above. heard
        gets the text the pod sent back, for a caller that reads more than the exit code."""
        t0 = time.time()
        limit = max(1, int(timeout))
        until = time.monotonic() + limit
        wd = shlex.quote(session["handle"] + ("/" + rel if rel else ""))
        work = shlex.quote(self.work)
        # the class's HOME and runtime dir: a folder in the pod's private one (the probe found it: PRIVATE_SETUP), else under WORK,
        # which ideas.safe_root refuses when WORK is shared, so the classes that need it run here instead
        home_base = shlex.quote(f"{self.private}/home" if self.private else f"{self.work}/home")
        # WORK must be the run's own, or sticky (work_check), or no class runs there
        check = work_check(self.work)
        # the class's open-file limit is the pod's hard limit: kith starts processes at a soft 1024, and a class that opens
        # more files than that is red for no reason of its own (T-11397)
        # T-11637: the pod's own tool paths go through (git and rsync are unpacked into /opt/tools, reached by PATH,
        # LD_LIBRARY_PATH, GIT_EXEC_PATH and GIT_TEMPLATE_DIR); a fixed PATH lost git, so every class that made a repo
        # was red there and ran here. A variable the pod does not set stays unset, never set empty.
        keep = " ".join(f"${{{v}:+{v}=\"${v}\"}}" for v in POD_TOOL_ENV)
        # what an earlier class of this slot left (its shell was killed) goes first: the slot's lock is held, so none runs there
        stale = f"rm -rf {work}/tmp/s$1.* {home_base}/s$1.*; "
        # under the reserve no class starts: it would fill the node's disk, and kith would replace the pod with all it runs
        room = _free_kb(work) + f"[ \"${{free:-{KITH_ROOM_KB}}}\" -ge {KITH_ROOM_KB} ] || {{ echo {SHORT} $free; exit 0; }}; "
        # T-13095: the class's TMPDIR and HOME are folders of its slot ($1) under WORK, never the pod's /tmp (the container's
        # root, which a dropped exec never sweeps). The cleanup on every exit kills each process that has this TMPDIR (a child
        # that left the class's process group too, which kept the exec's pipe open) and removes both folders; a killed shell
        # leaves them to the next session's sweep (Kith.sweep)
        cleanup = ("cleanup() { for f in $(grep -lszFx \"TMPDIR=$t\" /proc/[0-9]*/environ 2>/dev/null); do "
                   "p=${f#/proc/}; kill -KILL \"${p%/environ}\" 2>/dev/null; done; rm -rf \"$t\" \"$h\"; }; ")
        inner = (f"ulimit -n \"$(ulimit -Hn)\" 2>/dev/null; {stale}"
                 f"t=$(mktemp -d {work}/tmp/s$1.XXXXXX) && h=$(mktemp -d {home_base}/s$1.XXXXXX) || {{ echo {SENTINEL} 126; exit 0; }}; "
                 f"{cleanup}trap cleanup EXIT; cd {wd} || {{ echo {SENTINEL} 126; exit 0; }}; "
                 # A partial reply after this marker must never lead to another exec of the class.
                 f"echo {SENTINEL} START; "
                 # T-12134: the runtime dir is the class's own folder too: env -i leaves it unset, and ideas.safe_root then
                 # takes a folder under HOME, which the tests place under /tmp (refused), so hook and lane classes were red
                 # T-14389: class_env hands every class TMPDIR=/tmp, RUNPY_CPU=/tmp/.runcpu and FOREMAN_SCRATCH_ROOT=/tmp/scratch,
                 # which the classes of every run on the pod then shared (the ssh-docker path gives each class its own). They
                 # come after {envs}, so this class's own folder is the one it sees, and rm -rf removes what it wrote there
                 f"env -i PATH=\"${{PATH:-/usr/local/bin:/usr/bin:/bin}}\" {keep} HOME=$h XDG_RUNTIME_DIR=$h TMPDIR=$t {envs} "
                 f"TMPDIR=$t RUNPY_CPU=$t/.runcpu FOREMAN_SCRATCH_ROOT=$t/scratch ")
        slots = " ".join(str(k) for k in range(max(1, int(self.cores or 1))))
        for attempt in range(KITH_TRIES):
            if attempt:
                # T-11383: refusals and backoff spend the original budget. Keep fractional
                # seconds so a retry cannot turn the suite's deadline kill into an early red.
                limit = until - time.monotonic()
                if limit < 1:
                    return Result(NO_SLOT, "", time.time() - t0, False)
            command = inner + f"timeout -s KILL {limit} {program}; rc=$?; cleanup; trap - EXIT; echo {SENTINEL} $rc"
            script = (f"{check}{room}mkdir -p {work}/slots {work}/tmp {work}/home && for k in {slots}; do "
                      f"flock -n {work}/slots/s-$k.lock sh -c {shlex.quote(command)} sh $k && exit 0; done; echo {BUSY}")
            try:
                rc, out, err = self._exec(script, limit + RUN_GRACE, **({} if stdin is None else {"stdin": stdin}))
            except WorkerTimeout:  # T-12277: the step ran out of its time, not the class: a lost class, never a red verdict
                return Result(255, "", time.time() - t0, True, "the kith step outran its time")
            except WorkerError:
                return Result(255, "", time.time() - t0, True, "the kith client could not run the class")
            # Retry only a known client refusal with no pod reply, even a partial one.
            refused = next((s for s in KITH_RETRY if s in err), None) if rc and not out else None
            if refused is None or attempt == KITH_TRIES - 1:
                break
            pause = min(2.0, 0.25 * (attempt + 1))
            if until - time.monotonic() < pause + 1:
                return Result(NO_SLOT, "", time.time() - t0, False)
            time.sleep(pause)
        text = out.decode("utf-8", "replace")
        if heard is not None:
            heard.append(text)
        m = re.search(rf"{SENTINEL} (\d+)", text)
        if m is None:
            if BUSY in text and SENTINEL not in text:
                return Result(NO_SLOT, "", time.time() - t0, False)
            if short := re.fullmatch(rf"\s*{SHORT} (\d+)\s*", text):  # the class did not start: nothing was red or lost
                self.room_kb, self.trees = int(short.group(1)), None
                return Result(NO_ROOM, "", time.time() - t0, False, self._short(KITH_ROOM_KB))
            # the exec dropped: the reason names the client's known refusal, never its other words (they may hold a secret)
            why = f"kith refused the exec ({refused})" if refused else "the pod's exec sent no reply for the class"
            return Result(255, "", time.time() - t0, True, why)  # the exec dropped
        code = int(m.group(1))
        if code in LOST_WHY:  # the pod's own refusal: the reason is named, never a path
            return Result(255, "", time.time() - t0, True, LOST_WHY[code])
        return Result(code, err, time.time() - t0, False)

    def end(self, session=None):
        """T-12342: this run's copy stays on the pod while it is the worker's base for the next tree put (base_of). Its lease
        ends now, not at the run's deadline, and every other ended run's copy goes: each run used to leave its whole tree
        (383 MB) for over an hour, so thirty short runs filled a node's disk. Never raises; a pod that does not answer keeps
        them to the lease's expiry."""
        self.ended = True
        if not self.leased or self.putting:
            return
        self.leased = False
        with contextlib.suppress(WorkerError, OSError):
            self._exec(f"cd {shlex.quote(self.work)} 2>/dev/null || exit 0; freed=0; [ ! -f {self.lease} ] || echo 0 > {self.lease}; "
                       + _trim(base_of(self.name)) + "exit 0", CTL_S)


def transport_for(entry):
    return {"ssh-docker": SshDocker, "local": Local, "kith": Kith}[entry["transport"]](entry)


# ------------------------------------------------------------------ check and bench
def check(entry, build=False, tp=None):
    """(ok, [lines]) for one worker: reach, then the runtime id against this machine's (building the image first when
    asked). A worker whose Python differs from this machine's is refused: tests on it would mean something else."""
    tp, name = tp or transport_for(entry), entry["name"]
    ok, got = tp.probe()
    if not ok:
        note_health(name, False, got)
        return False, [f"{name}: not reachable: {got}"]
    lines = [f"{name}: reachable, {got} cores"]
    try:
        if build:
            tp.prepare()
        rid = tp.runtime()
    except WorkerError as e:
        note_health(name, False, str(e))
        return False, lines + [f"{name}: {e}"]
    if rid != runtime_id():
        why = f"runtime {rid} differs from this machine's {runtime_id()}: refused"
        note_health(name, False, why, runtime=rid)
        return False, lines + [f"{name}: {why}"]
    note_health(name, True, "checked", runtime=rid)
    return True, lines + [f"{name}: runtime {rid} matches, ready"]


_SPIN = "sum(i * i for i in range(2_000_000))"


def bench(entry, start=None, tp=None):
    """Timings for one worker: the probe, a sync of this tree, one empty class and a fixed CPU spin here and there."""
    tp, row = tp or transport_for(entry), {"name": entry["name"]}
    t = time.time()
    ok, got = tp.probe()
    row["probe_s"] = round(time.time() - t, 3)
    if not ok:
        return dict(row, ok=False, why=got)
    row["cores"] = got
    try:
        root = toplevel(start or os.getcwd())
        files = tree_files(root)
        t = time.time()
        handle = tp.sync(root, files, tree_id(root, files))
        row.update(sync_s=round(time.time() - t, 2), files=len(files))
        env = dict(os.environ) if tp.kind == "local" else {}
        t = time.time()
        session = tp.begin(handle, 300)  # the run's one copy and container: its cost once, then each class
        try:
            row["begin_s"] = round(time.time() - t, 2)
            row["exec_s"] = round(tp.run_pyargs(session, "", ["-c", "pass"], env, 60).seconds, 2)
            there = tp.run_pyargs(session, "", ["-c", _SPIN], env, 120)
        finally:
            tp.end(session)
    except (WorkerError, OSError, subprocess.SubprocessError) as e:
        tp.end()
        return dict(row, ok=False, why=str(e)[:200])
    t = time.time()
    sum(i * i for i in range(2_000_000))  # the same work _SPIN gives the worker
    here = time.time() - t
    row.update(ok=not there.lost and there.rc == 0, spin_here_s=round(here, 2), spin_there_s=round(there.seconds, 2))
    return row


# ------------------------------------------------------------------ the pool a run holds
def early_kill(r, timeout):
    """T-14839: True when a class was killed (137 or -9) before its own time limit and no test reported a failure. The cause
    is the box's (the pod's memory limit, a signal from outside), so the class is lost there, not red: a red would make the
    class remote-only on this worker for the run, and a rerun here would be paid for a verdict the box never gave."""
    return r.rc in (137, -9) and not r.lost and r.seconds < timeout - 1 and not red_reason(r.err)


def _reason(e):
    """Why a worker is out, for a line people read: our own fixed text (the part of a WorkerError before its first colon: a
    client's words after the colon are never printed) with a failed step's scrubbed output, or the exception's class name.
    No address, no command."""
    if not isinstance(e, WorkerError):
        return type(e).__name__
    said = getattr(e, "said", "")
    return (str(e).split(":")[0].strip()[:200] + (f": {said}" if said else "")) or type(e).__name__


def _span(secs):
    return f"{secs:.0f} s" if secs < 120 else f"{secs / 60:.0f} min"


class Lease:
    def __init__(self, pool, w, cid=None):
        self.cid = cid
        self.pool, self.w, self.name, self.done, self.marked = pool, w, w.name, False, False
        self.wait_until = self.deadline = None  # T-3913: monotonic queue limit and wall-clock run deadline
        self.deadline_cut = False
        self.turn = w.turn  # which of the worker's stays in the run this is: a loss of an earlier one is not held against it again
        self.nofree = False  # the class was not sent: the box had no free slot (or no time), so nothing was red there

    def release(self):
        if not self.done:
            self.done = True
            with self.pool.lock:
                self.w.busy -= 1


class _W:
    def __init__(self, entry):
        self.entry, self.name = entry, entry["name"]
        self.caught = None  # T-11385: why this run stopped believing it (Pool.distrust)
        self.tp = self.handle = self.session = self.dead = None  # dead: why it is out for this run
        self.no_private = False  # the pod has no private folder for a class's HOME: the classes that need one stay here
        self.ready, self.slots, self.busy, self.classes, self.lost, self.seconds = False, 0, 0, 0, 0, 0.0
        self.after = 0.0  # T-14703: the time before which this run leaves it alone
        self.ro = {}  # exact worker-only verdicts
        self.warned_ro = False  # at most one notice per worker and run if its health file cannot be written
        self.whole = set()  # classes containing a worker-only method
        self.browser = None  # T-12429: this run's read of the worker's headless Chrome; None until _warm reads it (then True or False)
        self.speed, self.sync_s, self.launch_s = {}, 0.0, 0.0  # T-11383: health at start and this run's setup costs
        self.why = ""  # T-11382: the reason of the last class lost here, kept for the run's line
        self.strikes, self.turn, self.since = 0, 0, 0  # failures in a row, times it came in, its `timed` when it last did
        self.out_at, self.out_s, self.outs = None, 0.0, []  # out since (monotonic; None: in), out before that, and the reasons
        self.stage = "probe"  # the step a failure is named by: probe, sync, lease, launch, run or return
        self.timed, self.timed_s = 0, 0.0  # completed dispatches and their total seconds
        self.paired, self.paired_s, self.est_s = 0, 0.0, 0.0  # subset with an estimate on this machine

    def excludes(self, cid):
        """A failed method blocks its whole class here, never a sibling method. A failed class covers all its methods."""
        return cid in self.ro or cid in self.whole or (cid.count(".") == 2 and cid.rpartition(".")[0] in self.ro)


class Pool:
    """The workers one run uses. `start` returns at once; `take` never waits."""

    def __init__(self, entries, root, rel, files=None, extra_local=(), deadline=None, first=False, after=None, left=None):
        self.began = time.monotonic()
        self.left = dict(left or {})  # name -> why: the registered workers this run does without from its start
        self.root, self.rel, self.files, self.extra = root, rel, files, tuple(extra_local)
        self.first = bool(first)  # T-11509: workers first: a class waits for a worker while one serves it (run.py's slot loop)
        self.until = time.time() + (deadline if deadline else 3600)  # the run's end: a box's container and lease last to it
        self.closed = False
        self.private = set()  # the classes that met NO_PRIVATE_SAID (private_met), read when a pod has no private folder
        self.over = threading.Event()  # T-14703: set with closed, so a box's wait on the bench ends with the run
        self.lock = threading.Lock()
        self.tree_lock, self._tree_is = threading.Lock(), None
        self._untracked = None  # T-13171: (untracked .py paths, their stems), read once
        self.fixture_needs = {}  # module.Class -> tools or writable folders needed by its fixtures
        self.scratch_kb = {}  # module.Class -> scratch floor for a nested runner, supplied after discovery
        self.ws = [_W(e) for e in entries]
        hp = health()
        for w in self.ws:  # T-14703: dead while it sits out, so no class is sent to it or waits for it
            if w.name in (after or {}):
                w.after, w.dead, w.out_at = after[w.name], "sits out", self.began
                w.outs.append("it sat out at the start")
        for w in self.ws:  # T-11383: each worker's speed as the last runs left it (one read, the run's own numbers come after)
            row = hp.get(w.name)
            w.speed = row.get("speed") if isinstance(row, dict) and isinstance(row.get("speed"), dict) else {}
        self.noted = False
        self.threads = []
        self.rid = runtime_id()
        self.mismatched = []  # workers whose runtime differs: never sent a class, so a remote pass is this machine's env

    def start(self):
        for w in self.ws:
            t = threading.Thread(target=self._warm, args=(w,), name=f"worker-{w.name}", daemon=True)
            self.threads.append(t)
            t.start()
        return self

    def _tree(self):
        """(files, tree id), listed once for every worker thread (a failure too: it is the same for all)."""
        with self.tree_lock:
            if self._tree_is is None:
                try:
                    files = self.files if self.files is not None else tree_files(self.root)
                    self._tree_is = (files, tree_id(self.root, files, self.rid))
                except (WorkerError, OSError, subprocess.SubprocessError) as e:
                    self._tree_is = e if isinstance(e, WorkerError) else WorkerError("the tree could not be listed")
            if isinstance(self._tree_is, Exception):
                raise self._tree_is
            return self._tree_is

    def sent(self):
        """T-11385: the files every worker's copy of the tree holds, () when they could not be listed."""
        try:
            return self._tree()[0]
        except WorkerError:
            return ()

    def distrust(self, lease, why):
        """T-11385: the worker called a class green that is red here: it takes no class for the rest of this run, and no run
        keeps its greens until it is trusted again. Its container stays until close: another class may still run in it."""
        self.catch(lease.w.name, why)

    def catch(self, name, why):
        """distrust, by the worker's name."""
        self.leave(name, why)
        try:
            _set_distrusted(name, why)
        except OSError:  # the health file can't be written: the registry's mark goes instead, either one ends the trust
            reg = registry()
            if name in reg["workers"]:
                reg["workers"][name]["trusted"] = False
                try:
                    _save_state(REGISTRY, reg)
                except OSError:
                    sys.stderr.write(f"run.py: worker {name} was caught and neither of its files can be written: run "
                                     f"sampo workers trust {name} off before the next run\n")

    def leave(self, name, why):
        """T-11385: a caught worker, by this run or one beside it, takes no more classes of this run."""
        with self.lock:
            for w in self.ws:
                if w.name == name:
                    w.dead = w.caught = f"distrusted: {why}"[:200]

    def _browser_of(self, w):
        """T-12429: (has a headless Chrome, probed now): the box's answer as its health row kept it for BROWSER_TTL, else a
        probe now. A run that sends no browser class still reads it once an hour, not once a run."""
        row = health().get(w.name)
        if isinstance(row, dict) and isinstance(row.get("browser"), bool) and time.time() - _num(row.get("browser_ts")) < BROWSER_TTL:
            return row["browser"], False
        try:
            return w.tp.browser(), True
        except (WorkerError, OSError, subprocess.SubprocessError, ValueError):
            # no answer (a slow or loaded box, a probe that timed out): this run treats it as having no browser, and the
            # health row keeps its last answer. Raised here, it would bench a box that answered its tree and runs
            # ponytail: no retry within the run; the next run probes again
            return False, False

    def _warm(self, w):
        if w.after:  # T-14703: its time on the bench first, then it is probed as any box is
            if self.over.wait(max(0.0, w.after - time.time())):
                return
            w.dead = None
        if self._step(w, self._prepare):
            self._count_in(w)

    def _step(self, w, step):
        """One try at having the worker in the run: True, or False once it is marked out (and asked again later: _out)."""
        try:
            step(w)
            return True
        except WorkerRefused as e:  # the box is fine and busy: it takes no run now, and its health row says nothing bad
            err, again = e, False
        except Exception as e:  # noqa: BLE001 — T-14703: any error puts the box out; one that only ended this thread left it neither ready nor dead, and a workers-first run waited for it
            err, again = e, isinstance(e, (WorkerError, OSError)) and not isinstance(e, WorkerUnfit)
        # only our own messages are kept: an OSError's text may carry a path or an address
        dead = (str(err) if isinstance(err, WorkerError) else f"{type(err).__name__} while preparing")[:200]
        w.dead = dead  # before the clean-up and the health file's lock, which can wait
        if not w.ready and w.tp is not None:
            w.tp.end()  # a lease or a copy a failed warm-up left; a worker that is only asked again keeps its classes' copy
        if not self.closed and not isinstance(err, WorkerRefused):  # T-11509: a warm-up the run's own end cut short is no verdict on the box
            with contextlib.suppress(OSError):
                note_health(w.name, False, dead)
        self._out(w, dead, _reason(err), again)
        return False

    def _out(self, w, dead, reason, again=True):
        """The worker is out from now. It is asked again after a pause that grows with each failure in a row (RETURN_PAUSES),
        while the run has time for it; after the last one it is out for the run. One line says which, and why."""
        with self.lock:
            w.dead = dead
            if w.out_at is None:
                w.out_at = time.monotonic() if w.turn else self.began
                if w.timed - w.since >= RETURN_CLEAR:  # it worked since it last came in: this failure is a first one
                    w.strikes = 0
            new = not w.strikes or reason not in w.outs
            if reason not in w.outs:
                w.outs.append(reason)
            pause = RETURN_PAUSES[w.strikes] if again and w.strikes < len(RETURN_PAUSES) else None
            w.strikes += 1
            if pause is not None and time.time() + pause + PROBE_S > self.until:
                pause = None  # the run is over before it could take a class
        if self.closed:  # the run's own end, not the box's fault
            return
        if pause is None:
            sys.stderr.write(f"run.py: worker {w.name} out for this run at {w.stage}: {reason}\n")
            return
        if new:
            sys.stderr.write(f"run.py: worker {w.name} is out at {w.stage}: {reason}; asked again in {_span(pause)}\n")
        threading.Thread(target=self._return, args=(w, pause), name=f"worker-back-{w.name}", daemon=True).start()

    def _return(self, w, pause):
        if self.over.wait(pause) or not self._step(w, self._ask) or self.closed:
            return
        sys.stderr.write(f"run.py: worker {w.name} is back after {_span(self._count_in(w))}\n")

    def _count_in(self, w):
        """The worker takes classes from here. -> the seconds it was out."""
        with self.lock:
            out = 0.0 if w.out_at is None else time.monotonic() - w.out_at
            w.out_s, w.out_at, w.dead = w.out_s + out, None, w.caught  # T-11385: one that was caught does not come back
            w.turn, w.since, w.stage = w.turn + 1, w.timed, "run"
            w.ready = True
        return out

    def _ask(self, w):
        """The small probe a worker passes to come back: it answers, its disk has room and a trivial command runs in this
        run's copy of the tree. A copy that is gone (kith replaced the pod) is put again, once no class is left on the box."""
        if w.ready:
            w.stage = "return"
            ok, got = w.tp.probe()
            if not ok:
                raise WorkerError(f"not reachable: {got}")
            if short := w.tp.tidy():
                raise WorkerError(short)
            r = w.tp.run_pyargs(w.session, self.rel, ["-c", "pass"], {}, PROBE_S)
            if r.rc in (0, NO_SLOT) and not r.lost:  # every slot busy: its classes run, which says as much
                with contextlib.suppress(OSError):
                    note_health(w.name, True, "ready")
                return
            with self.lock:
                busy = w.busy
            if busy:  # T-12678: its copy stays while a class may run in it
                raise WorkerError(f"a trivial command failed there ({r.why or f'exit {r.rc}'})")
            w.ready = False
            w.tp.end(w.session)
        self._prepare(w)

    def _prepare(self, w):
        w.stage = "probe"
        preparing = time.monotonic()  # exclude a scheduled wait on the bench
        w.tp = transport_for(w.entry)
        ok, cores = w.tp.probe()
        if not ok:
            raise WorkerError(f"not reachable: {cores}")
        if isinstance(w.tp, Kith) and w.tp.private is None:  # no private folder fits: the classes that need one run here
            said, w.no_private = w.no_private, True
            met = private_met()
            with self.lock:
                self.private |= met
            if not self.closed and not said:
                sys.stderr.write(f"run.py: worker {w.name} keeps /work for this run: the classes that need a private HOME "
                                 f"run here (no folder fits: {w.tp.private_why})\n")
        row = health().get(w.name)
        fresh = isinstance(row, dict) and row.get("runtime") and time.time() - row.get("runtime_ts", 0) < RUNTIME_TTL
        rid = row["runtime"] if fresh and not w.turn else w.tp.runtime()  # a worker that lost its copy may be another pod now
        if rid != self.rid:
            self.mismatched.append(w.name)
            raise WorkerUnfit(f"runtime {rid} differs from this machine's {self.rid}")
        w.tp.admit()  # refused before any sync when the box has its max_runs of runs already
        try:
            files, tid = self._tree()  # the tree the sync sends (its id names the copy on the box)
        except WorkerError as e:
            raise WorkerUnfit(str(e)) from None
        # A replacement copy can arrive after a failed health write. Keep this run's matching
        # verdicts alongside any saved by other runs. A local retry can finish after
        # releasing the worker lease, even during this refresh. Check files outside the lock.
        tests = self._tests()
        saved = remote_only(w.name, tests=tests)
        with self.lock:
            previous = w.ro.copy()
        expired = {cid: key for cid, key in previous.items()
                   if cid not in saved and key != _ro_key(class_inputs(tests, cid))}
        with self.lock:
            for cid, key in expired.items():
                if w.ro.get(cid) == key:
                    del w.ro[cid]
            w.ro.update(saved)
            w.whole = {cid.rpartition(".")[0] for cid in w.ro if cid.count(".") == 2}
        w.browser, probed = self._browser_of(w)  # T-12429: the box's headless Chrome, read again once BROWSER_TTL has passed
        w.tp.lease_s = max(60, int(self.until - time.time())) + LIFE_MARGIN  # its tree is safe from a trim to the run's end
        t_sync = time.monotonic()
        w.stage = "sync"
        w.handle = w.tp.sync(self.root, files, tid)
        sync_s = time.monotonic() - t_sync
        w.sync_s += sync_s
        cap = int(w.entry.get("cores") or 0)
        w.slots = max(1, min(cap, cores) if cap else cores)
        cpus, mem = w.tp.limits(cores)
        w.stage = "lease"
        w.session = w.tp.begin(w.handle, max(60, int(self.until - time.time())), cpus, mem)
        w.stage = "launch"
        w.launch_s += time.monotonic() - preparing - sync_s  # probe, admission and launch, excluding sync
        if self.closed:  # the run ended while this box was warming: what it just made goes at once
            w.tp.end(w.session)
            # T-11509: refused, not failed: a short run that ends before the box is warm says nothing bad about the box.
            # As a WorkerError it wrote ok=False, and every run for TTL_BAD seconds skipped the worker unprobed
            raise WorkerRefused("the run ended first")
        try:
            note_health(w.name, True, "ready", runtime=rid, browser=w.browser if probed else None)
        except OSError:  # T-12429: another run held the health file past HEALTH_LOCK_S; the box is ready, the next write records it
            pass

    def _fits(self, w, cid):
        """Waiting for a worker and leasing its slot must agree. A missing measurement is not a refusal."""
        if w.no_private and self._private(cid):
            return False
        cls = cid.rpartition(".")[0] if cid.count(".") == 2 else cid
        if (need := self.fixture_needs.get(cls)) and not need.isdisjoint(getattr(w.tp, "missing_fixtures", ())):
            return False
        room = getattr(w.tp, "room_kb", None)
        if room is None or not self.scratch_kb:
            return True
        return room >= self.scratch_kb.get(cls, 0)

    def take(self, cid, est=None, waited=0.0):
        """A lease on a ready worker with a free slot, else None at once. A class that needs this host never gets one, nor
        does a class this worker was red for only (its remote-only list): that class stays here for that worker. T-11383:
        `est` is the class's seconds on this machine (None: none on record) and `waited` how long it has waited for a local
        slot; a worker gets the class only when worth_sending says its finish there beats the local queue's. T-11509: with
        workers first there is no race: any ready worker with a free slot takes it."""
        if local_only(cid, self.extra) or self._unsynced(cid) or needs_cargo(cid, self._tests()):
            return None
        browser = needs_browser(cid, self._tests())
        with self.lock:
            best = None
            for w in self.ws:
                if not w.ready or w.dead or w.busy >= w.slots or w.excludes(cid) or (browser and w.browser is not True):
                    continue
                if not self._fits(w, cid):
                    continue
                if needs_pillow(cid, self._tests()):
                    continue
                if not (self.first or worth_sending(w.speed, est, waited)):
                    continue
                # T-11383: free slots run this one job in parallel with others, never with itself.
                # Prefer the earliest finish including sync. Spare capacity only breaks a tie.
                seconds = (_speed_number(w.speed, "ratio") * est if est and est > 0 else
                           _speed_number(w.speed, "per_class_s"))
                rank = (seconds or math.inf, w.busy - w.slots)
                if best is None or rank < best_rank:
                    best, best_rank = w, rank
            if best is None:
                return None
            best.busy += 1
            return Lease(self, best, cid)

    def _unsynced(self, cid):
        """T-13171: True when class cid needs a file the sync never sends: its test module is untracked, or imports an
        untracked .py module (a new lib file beside a tracked test). A new file a lane has not committed yet is on this
        machine only, so the class sent to a worker failed there (test_selfstate on node0) and passed here. True as well where a
        checkout's new files can't be listed: the class runs here."""
        with self.tree_lock:
            if self._untracked is None:
                try:
                    p = subprocess.run(c.git_argv(self.root, "ls-files", "-z", "--others", "--exclude-standard", "--", "*.py"),
                                       cwd=self.root, capture_output=True, timeout=60)
                    names = [n for n in p.stdout.decode("utf-8", "surrogateescape").split("\0") if n] if p.returncode == 0 else None
                except (OSError, subprocess.SubprocessError):
                    names = None
                if names is None:
                    if c.git_root(self.root):
                        return True
                    names = []
                stems = {os.path.splitext(os.path.basename(n))[0] for n in names}
                self._untracked = (set(names), stems)
            names, stems = self._untracked
        if not names:
            return False
        module = str(cid).split(".")[0]
        rel = f"{self.rel}/{module}.py" if self.rel else f"{module}.py"
        if rel in names:
            return True
        try:
            with open(os.path.join(self.root, rel), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            return False
        return any(re.search(rf"^\s*(?:from|import)\s+(?:[\w.]+\.)?{re.escape(st)}\b", text, re.M)
                   for st in stems if st.isidentifier())

    def browser_reason(self, cid):
        """T-12429: record a local route explained by browser capability or prior remote-only failures.
        Do not infer a missing browser from a dead worker or an outstanding probe."""
        browser = needs_browser(cid, self._tests())
        with self.lock:
            live = [w for w in self.ws if not w.dead]
            if not live:
                return ""
            eligible = [w for w in live if not browser or w.browser is not False]
            if not eligible:
                return "no live worker reports a headless Chrome"
            if all(w.excludes(cid) for w in eligible):
                return ("remote-only failure on every live worker eligible by browser capability"
                        if browser else "remote-only failure on every live worker")
        return ""

    def _tests(self):
        """T-12429: the tests folder the run's classes come from; a remote verdict is kept on its module's content."""
        return os.path.join(self.root, self.rel)

    def _private(self, cid):
        """True when the class needs a private folder: its module's own text says so, or it (or its class, or one of its
        methods) met the refusal on a pod that has none."""
        return (needs_private(cid, self._tests()) or cid in self.private or cid.rpartition(".")[0] in self.private
                or any(met.startswith(cid + ".") for met in self.private))

    def serves(self, cid):
        """T-11509: True when a worker still in this run (ready, or warming up: not dead, refused or sidelined) may take
        class cid, so a workers-first run waits for its slot instead of a local one. False for a class that needs this
        host, a class every live worker was red for only, and a run whose workers are all out: those run here."""
        if self.closed or local_only(cid, self.extra) or self._unsynced(cid) or needs_cargo(cid, self._tests()):
            return False
        if needs_pillow(cid, self._tests()):
            return False
        browser = needs_browser(cid, self._tests())
        with self.lock:
            # a worker still warming (browser None: not read yet) may take it, so a workers-first run waits for it
            return any(not w.dead and not w.excludes(cid) and (w.browser is not False or not browser)
                       and self._fits(w, cid) for w in self.ws)

    def remote_red(self, lease, cid):
        """A class red on the worker and green here stays off that worker. True when recorded
        for this run. A successful health write also lets later runs use the same verdict."""
        try:
            self._tree()  # the tree must be listable for the run to have sent the class: else no verdict
        except WorkerError:
            return False
        w = lease.w
        with self.lock:
            if lease.marked:  # lost there (already a suspect mark) or the same class said twice
                return False
            lease.marked = True  # T-12277: a red is the class's own verdict; the worker is not sidelined for it
        tests = self._tests()
        key = _ro_key(class_inputs(tests, cid))
        with self.lock:
            w.ro[str(cid)] = key
            if str(cid).count(".") == 2:
                w.whole.add(str(cid).rpartition(".")[0])
        try:
            note_remote_only(w.name, cid, tests=tests)
        except OSError:
            with self.lock:
                warn, w.warned_ro = not w.warned_ro, True
            if warn:
                sys.stderr.write(f"run.py: worker {w.name} could not save a remote-only verdict, "
                                 "unsaved verdicts apply only to this run\n")
        return True

    @staticmethod
    def _time_class(w, elapsed, est):
        """Worker totals under the pool lock. A cold class has no local speed to compare with."""
        w.timed += 1
        w.timed_s += elapsed
        if estimate := _num(est):
            w.paired += 1
            w.paired_s += elapsed
            w.est_s += estimate

    def execute(self, lease, pyargs, env, timeout, est=None, land=False, yields=None):
        """The class on the lease's worker. T-11826: each run counts only its own leases, so with many runs at once a box
        answers every slot busy (NO_SLOT) and run.py ran the class here. With workers first the box is tried again after
        a pause that doubles up to NO_SLOT_PAUSE_MAX, while the pool is open and its run has time left; only then is
        NO_SLOT the answer. T-13148: `yields()` (run.py's local land rule) is asked before each try: True leaves the box
        alone (NO_SLOT at once, the class then waits in the local slot loop, which yields to the land). A land (`land`)
        retries a full box at most LAND_NO_SLOT_PAUSE_MAX apart, so its wait for a freed slot is about its local wait."""
        w, tries, t0 = lease.w, 0, time.time()
        started = time.monotonic()
        cap = LAND_NO_SLOT_PAUSE_MAX if land else NO_SLOT_PAUSE_MAX
        deadline = getattr(lease, "deadline", None)
        until = min(self.until, deadline) if deadline is not None else self.until
        wait_until = getattr(lease, "wait_until", None)
        while True:
            if yields is not None and yields():
                return Result(NO_SLOT, "", time.time() - t0, False)
            sent = time.monotonic()
            r = w.tp.run_pyargs(w.session, self.rel, pyargs, env, timeout)
            if r.rc == NO_ROOM:  # not sent: nothing was red or lost, so it runs here unmarked while the box is cleared
                with self.lock:
                    new = w.dead is None and lease.turn == w.turn
                    if new:
                        w.dead = r.why
                if new:
                    with contextlib.suppress(OSError):
                        note_health(w.name, False, r.why)
                    self._out(w, r.why, r.why)
                return Result(NO_SLOT, "", r.seconds, False)
            returned = time.monotonic()
            finished = time.time()
            left = until - finished
            # The remote shell uses timeout -s KILL with an integer cap. A kill at the suite boundary
            # supplies neither a test verdict nor a useful runtime. An early kill still retries locally.
            lease.deadline_cut = (deadline is not None and not r.lost and r.rc in (137, -9)
                                  and finished >= deadline - 0.5 and r.seconds >= timeout
                                  and not red_reason(r.err))
            if early_kill(r, timeout):  # T-14839: a kill the class's own limit did not make is the box's loss, not a red
                r = Result(255, "", r.seconds, True, EARLY_KILL_WHY)
            done = r.rc != NO_SLOT or not self.first or self.closed or left < 3
            if r.rc != NO_SLOT and wait_until is not None:
                # Execution time counts against the run deadline, not a local retry's queue allowance.
                lease.wait_until += returned - sent
            if not done:
                pause = min(NO_SLOT_PAUSE * 2 ** min(tries, 8), cap, left - 2) * random.uniform(0.75, 1.0)
                if wait_until is not None:
                    pause = min(pause, max(0.0, wait_until - time.monotonic()))
                time.sleep(pause)
                left = until - time.time()
                done = left < 1 or self.closed or (wait_until is not None and time.monotonic() >= wait_until)
            with self.lock:
                w.classes += done  # one class, however many tries a full box took
                w.seconds += r.seconds
                if not r.lost and r.rc != NO_SLOT and not lease.deadline_cut:  # T-11383: a measured class
                    # The next race pays for dispatch, including a busy worker's refusals and pauses.
                    # Measure once across all attempts. The transport's own duration overlaps this interval.
                    self._time_class(w, returned - started, est)
            if done:
                if w.no_private and r.rc not in (0, NO_SLOT) and not r.lost and NO_PRIVATE_SAID in (r.err or ""):
                    # the pod has no folder only its user can write to: nothing the class can answer for. It runs here,
                    # unmarked (NO_SLOT), and no such pod is sent it again
                    with self.lock:
                        self.private.add(lease.cid)
                    with contextlib.suppress(OSError):
                        note_private_met(w.name, lease.cid)
                    sys.stderr.write(f"run.py: {lease.cid} needs a private folder, which worker {w.name} has none of: "
                                     "running it here\n")
                    return Result(NO_SLOT, "", r.seconds, False)
                if r.rc not in (0, NO_SLOT) and not r.lost and not lease.deadline_cut:
                    with contextlib.suppress(OSError):  # a busy health file cannot change the result or its local retry
                        _note_red(w.name, lease.cid, r)
                return r
            tries += 1
            timeout = min(timeout, int(left))  # as run.py caps it: the class ends with its run

    def suspect(self, lease, why):
        """The class was lost to this worker: it takes no class of this run until it passes a small probe (_out, _ask). Other
        runs leave it alone only after LOST_BENCH such losses (note_lost). Classes lost together, when a pod goes with all it
        runs, are one failure."""
        w = lease.w
        with self.lock:
            if lease.marked:  # one loss, one mark: lost there and green here is the same loss said twice
                return
            lease.marked = True
            w.lost += 1
            w.why = str(why)[:160]
            new = w.dead is None and lease.turn == w.turn
            if new:
                w.dead = f"suspect: {why}"
        with contextlib.suppress(OSError):  # one lost with it, or said after it came back, is counted and no more
            note_lost(w.name, why, apart=new)
        if new:
            self._out(w, f"suspect: {why}", f"it lost a class ({w.why})")
        # T-12678: no new leases (w.dead), but the container stays until Pool.close: a class already leased there runs in
        # it, and ending it now killed those classes (exit 126), as remote_red keeps its copy for the same reason
        # (T-12134). A successful health probe clears suspect_until early (note_health).

    def close(self, wait=40):
        """The run is over: every box's container, copy and lease for this run are ended (in parallel, never raising), and
        a box still warming ends its own when it finishes. Safe to call twice."""
        self.closed = True
        self.over.set()
        if not self.noted:  # T-11383: each worker's speed for the next run's choice, written once
            self.noted = True
            for w in self.ws:
                if w.timed:  # an idle warm-up cannot change the cost of a previous run's classes
                    try:
                        setup = w.sync_s + w.launch_s
                        note_speed(w.name, w.timed, w.timed_s + setup, w.est_s, w.sync_s, launch_s=w.launch_s,
                                   paired_s=w.paired_s + setup * (w.paired / w.timed))
                    except OSError:
                        pass
        ts = [threading.Thread(target=w.tp.end, daemon=True, name=f"worker-end-{w.name}") for w in self.ws if w.tp is not None]
        for t in ts:
            t.start()
        stop = time.time() + wait
        for t in ts:
            t.join(max(0.1, stop - time.time()))

    def slots(self):
        return sum(w.slots for w in self.ws if w.ready and not w.dead)

    def capacity(self):
        """The most slots the pool may have (before any probe): each entry's cap, 8 where it names none. It sizes the
        run's thread pool; a worker not ready only makes its threads wait for a local slot."""
        return sum(int(w.entry.get("cores") or 8) for w in self.ws)

    def summary(self):
        """One line, by name only (no address): per worker its classes, how long it was out of the run and why, so one that
        idled is seen. '' when no worker took a class and none was out."""
        now, rows = time.monotonic(), []
        if not any(w.classes or w.lost or w.outs for w in self.ws):
            return ""
        for w in self.ws:
            row = f"{w.name} {w.classes} classes {w.seconds:.0f} s"
            if w.lost:
                row += f" ({w.lost} rerun locally: {w.why or 'lost a class'})"  # T-11382: the reason, no path
            if w.outs:
                out = w.out_s + (now - w.out_at if w.out_at is not None else 0.0)
                row += (f", out {_span(out)} of {_span(now - self.began)}{'' if w.out_at is None else ' and at the end'}"
                        f" ({'; '.join(w.outs)[:400]})")
            elif not w.ready:
                row += ", not ready before the end"
            rows.append(row)
        rows += [f"{name} 0 classes, left out from the start ({why})" for name, why in self.left.items()]
        return "workers: " + ", ".join(rows)


def open_pool(root_from, extra_local=None, env=None, deadline=None):
    """The run's pool, started, or None when no worker is registered and enabled (SAMPO_WORKERS=0 turns it off). Returns
    at once: it reads the registry and the health cache (two small files), never the network. `root_from` is the tests'
    folder; the pool's tree is the git tree around it."""
    env = os.environ if env is None else env
    # T-11091: the words people type, under either name (importing sampo renames SAMPO_X to FOREMAN_X: core.mirror_env)
    mode = (env.get("SAMPO_WORKERS") or env.get("FOREMAN_WORKERS") or "").strip().lower()
    if mode in c.OFF_WORDS:
        return None
    reg = registry()
    entries, after, left_out, now = [], {}, {}, time.time()
    for e in (e for e in reg["workers"].values() if e.get("enabled", True)):
        # T-14703: a run that outlasts the box's time on the bench takes it back then. A run with no deadline is not known
        # to. Another run can free the box between the two reads: nothing is left to wait for then.
        caught = distrusted(e["name"])  # T-11385: no time ends this one, only _give_trust
        if (why := skipped(e["name"], now)) and ((left := back_at(e["name"]) - now) > 0 or caught):
            later = deadline is not None and left + LATE_MARGIN < deadline and not caught
            sys.stderr.write(f"run.py: worker {e['name']} sits out ({why}); "
                             + (f"asked again in {left / 60:.0f} min\n" if later else "this run does without it\n"))
            if not later:
                left_out[e["name"]] = why.partition(":")[0]
                continue
            after[e["name"]] = now + left
        entries.append(e)
    if not entries:
        return None
    try:
        root = toplevel(root_from)
        rel = os.path.relpath(os.path.realpath(root_from), os.path.realpath(root))
    except (WorkerError, OSError, subprocess.SubprocessError):
        return None
    if rel.startswith(".."):
        return None
    # T-11509: workers first from the registry (sampo workers first on), or for one run SAMPO_WORKERS=first; =race keeps
    # one run on the speed race (worth_sending) whatever the registry says
    first = first_on(env)
    pool = Pool(entries, root, "" if rel == "." else rel, extra_local=reg["local_only"] if extra_local is None else extra_local,
                deadline=deadline, first=first, after=after, left=left_out).start()
    import atexit
    atexit.register(pool.close, 20)  # a run that exits any way still ends its containers
    return pool


# ------------------------------------------------------------------ sampo workers
def _first_line(on):
    """T-11509: the switch in words, for list and first."""
    if on:
        return ("workers first: on (a test class waits for a worker; this machine runs only what needs it, a remote red's "
                "rerun, and every class when no worker is alive; sampo workers first off)")
    return "workers first: off (a class goes to a worker only when it would finish there sooner; sampo workers first on)"


# T-11098: the hook that judges each tool call of an agent on a node, in the node's own python: only these tools, and only a
# path whose real place is inside the copied tree. Exit 0 lets the call go on; anything else refuses it (a crash too: the
# hook's command turns every other exit into claude's 2).
AGENT_GATE = """import json, os, sys
try:
    root = os.path.realpath(sys.argv[1])
    call = json.load(sys.stdin)
    tool, ti = call["tool_name"], call["tool_input"]
    paths = {"Read": ["file_path"], "Edit": ["file_path"], "Write": ["file_path"], "Grep": ["path"], "Glob": ["path"]}[tool]
    asked = [ti[k] for k in paths if ti.get(k) is not None] or ([] if tool in ("Grep", "Glob") else [None])
    masks = [m for m in (ti.get("glob"), ti.get("pattern") if tool == "Glob" else None) if m is not None]
    ok = isinstance(ti, dict)
    for m in masks:
        ok = ok and isinstance(m, str) and not m.startswith(("/", "~")) and ".." not in m.replace(",", "/").replace("{", "/").replace("}", "/").split("/")
    for p in asked:
        real = os.path.realpath(os.path.join(root, p)) if isinstance(p, str) and p and not p.startswith("~") else ""
        ok = ok and (real == root or real.startswith(root + os.sep))
        # git and claude run or load what stands in these, with the token in their environment
        ok = ok and not (tool in ("Edit", "Write") and {".git", ".claude"} & set(real[len(root):].lower().split(os.sep)))
except Exception:
    ok = False
if not ok:
    sys.stderr.write("only files inside the copied tree, with Read, Grep, Glob, Edit and Write\\n")
sys.exit(0 if ok else 2)
"""
AGENT_READS = ("Read", "Grep", "Glob")
AGENT_WRITES = ("Edit", "Write")  # no shell: a test it wrote and ran would be any code at all, on a node that holds a token
TOKEN_HOW = ("the owner makes a token for agents (claude setup-token), puts it alone in a file on that node that only the worker's "
             "user can read, and names it in their own terminal: sampo workers agent {name} --allow --token-file /PATH/ON/THE/NODE. "
             "Test classes on that worker run as the same user and can read the file too: use a worker kept for agents")


AGENT_OUT_MAX = 4 << 20  # bytes of an agent's answer that are read: a reply is far smaller, and more is no answer of claude's
# --max-budget-usd stops a run after the reply that passed it, so a run can cost its cap and one reply more. At most about this:
# 1M tokens written to the cache and 128k tokens out, at the dearest family's price (data/model-prices.json)
AGENT_OVER_USD = 15.0
AGENT_SPEND = {"builder": "builder", "reviewer": "review"}  # {role: the feature its spend is booked under, as such a run here}


def agent_argv(model=None, read_only=False, *, cap):
    """The one command `sampo workers agent` runs in a pod: claude -p with no hook, server or plugin of the tree, reading
    only for a reviewer, and edits for a builder: neither runs a command, so its change is tested here. Its rules allow the
    tree and nothing else (dontAsk refuses what no rule allows). Never a command of the caller's own. ideas.harden keeps the
    tree's skills and slash commands out, as in each headless start here. cap: the most dollars the run may spend; there is
    no default, so no caller can leave it out."""
    from sampo import ideas
    argv = ["claude", "-p", "--output-format", "json", "--strict-mcp-config"]  # no server that a .mcp.json of the tree names
    argv += ["--max-budget-usd", f"{cap:g}", "--setting-sources", "user", "--tools", ",".join((*AGENT_READS, *(() if read_only else AGENT_WRITES)))]
    if model:
        argv += ["--model", model]
    return ideas.harden([*argv, "--permission-mode", "dontAsk", "--allowedTools", "Read(./**)", *(() if read_only else ("Edit(./**)",))])


def agent_prompt(text):
    """A brief for an agent on a node with each `@path` mention that leads out of the tree (@/x, @~/x, @a/../x) taken apart:
    claude puts the file of a mention into the talk itself, before any tool call AGENT_GATE could judge."""
    return re.sub(r"@(?=[\"'<(/~\\]|(?:[^\s@]|\\\s)*\.\.)", "@ ", text)  # each quoted one: its path may hold a space


def patch_fault(diff):
    """Why a patch from a node is not kept, or "": what sampo secrets finds in the lines it adds and the names it gives
    (secrets.scan_diff, and core.secret_kinds, which no allow mark silences), or a binary file, which neither can read."""
    from sampo import secrets as leaks
    lines = diff.split("\n")
    if any(ln.startswith(("GIT binary patch", "Binary files ")) for ln in lines):
        return "it holds a binary file, which no scan can read"
    if found := leaks.scan_diff(diff):
        return f"it adds a secret ({found[0][2]})"
    kinds = c.secret_kinds("\n".join(ln for ln in lines if ln.startswith(("+", "diff --git ", "rename ", "copy "))))
    return f"it adds a secret ({kinds[0]})" if kinds else ""


def _token_file_ok(entry, path):
    """A token file's name as a worker keeps it: an absolute plain path on the node, outside the folder the trees go to."""
    work = str(entry.get("work") or "/work").rstrip("/")
    return bool(isinstance(path, str) and path.startswith("/") and ROOT_OK_ABS.fullmatch(path) and ".." not in path.split("/")
                and not (path + "/").startswith(work + "/"))


def _agent_cap(p, asked=None):
    """The dollars one agent run may spend: a headless builder's own cap (lanes.builder_cap: the per-command run budget, never
    past what the contract has left), or the lower one `asked` for. It never goes over the setting."""
    from sampo import cli, lanes
    cap = lanes.builder_cap(p)
    if cap < 0.01:
        raise c.PolicyError(f"no agent is started: ${cap:.2f} is left for one run (the run budget and the contract)", then="sampo budget")
    if asked is None:
        return cap
    if not 0.01 <= asked <= cap:  # not a number (nan) is refused here too
        raise cli.UsageError(f"--max-usd {asked:g}: from 0.01 to {cap:g}, the cap of one run here")
    return asked


def agent_answer(out, argv):
    """(its text, its bill) from what `claude -p --output-format json` printed on a node. All of it is data from outside: over
    AGENT_OUT_MAX, or not one result object, it is only text, and its bill is {}. The text is what the text format prints. The
    bill holds usd (a finite number of 0 or more, else None), the token counts, and the model names that are Claude's."""
    from sampo import budget
    head, _, last = out.rstrip().rpartition("\n")
    try:
        data = json.loads(last) if len(out) <= AGENT_OUT_MAX else None
    except (ValueError, RecursionError):
        data = None
    if not isinstance(data, dict) or data.get("type") != "result":
        return out, {}
    said = data.get("result")
    if not isinstance(said, str):  # a run that was stopped has no result: the text format prints one of these
        cap = dict(zip(argv, argv[1:])).get("--max-budget-usd", "")
        said = f"Error: Exceeded USD budget ({cap})" if data.get("subtype") == "error_max_budget_usd" else "Execution error"
    usd, usage, by_model = (data.get(k) for k in ("total_cost_usd", "usage", "modelUsage"))
    count = lambda v: v if type(v) is int and 0 <= v < 10 ** 12 else 0  # noqa: E731
    return (head + "\n" if head else "") + said, {
        "usd": usd if budget._num(usd) and usd >= 0 else None,
        "usage": {k: count(usage.get(k)) for k, _ in budget.CHILD_USE} if isinstance(usage, dict) else {},
        "modelUsage": {m: {} for m in by_model if budget._reply_family(m)} if isinstance(by_model, dict) else {}}


def _book_agent(args, cap, bill, tid, receipt):
    """One row in the spend ledger for an agent run that started, where each headless builder's run is booked: on the focused
    task at dispatch, or on the project alone. It counts too much rather than too little: with no cost to read (it timed out, was killed,
    its pod was lost), or one that no run can reach, the row says so (usd null) and every cap counts the whole cap for it
    (assumed_usd), which `sampo cost` lists apart as estimated."""
    from sampo import budget
    usd = bill.get("usd")
    known = usd is not None and usd <= cap + AGENT_OVER_USD
    role = "reviewer" if args.read_only else "builder"
    try:
        fields = budget.child_fields(json.dumps({"total_cost_usd": usd, "usage": bill["usage"], "modelUsage": bill["modelUsage"]})
                                     if known else "", tid, role, args.model)
        budget.finish_agent(receipt, bill["ran"], usd if known else None, fields)
    except Exception as e:  # the paid answer is kept, and the gap in the ledger is said
        print(f"sampo: this agent's spend (${usd if known else cap:g}) could not be booked: {type(e).__name__}", file=sys.stderr)


def _cmd_agent(args, words, reg):
    """T-11098: one headless builder or reviewer in a kith pod, in a copy of this checkout: its answer is printed and what it
    changed is a patch file here. Task state, leases and the close stay here.
    Off by default. The owner opens a worker to agents at their own terminal (--allow --token-file; off again from anywhere)
    and names the file on the node that holds the token they put there for it: Sampo copies no login of this machine. Then
    the lead session or the person may start one, never a lane or a headless builder. What goes there: the files a test run
    sends (tracked, less the secret-named ones) and the brief, secrets out of it; nothing of a sensitive or an unknown project.
    What comes back is unproven, like any patch from outside: no check ran on it, nobody here applies it, and nothing the agent
    says counts as evidence, an audit or a close."""
    from sampo import cli, hitl
    usage = ("sampo workers agent NAME --prompt FILE [--model M] [--read-only] [--timeout S] [--max-usd USD] | "
             "NAME --allow --token-file PATH | NAME --deny")
    allow, deny, token_file = (getattr(args, k, None) for k in ("allow", "deny", "token_file"))
    if len(words) != 1 or sum(map(bool, (allow, deny, getattr(args, "prompt", None)))) != 1 or bool(token_file) != bool(allow):
        raise cli.UsageError(usage)
    name = words[0]
    entry = reg["workers"].get(name)
    if entry is None or entry["transport"] != "kith" or not entry.get("enabled", True):
        raise cli.UsageError(f"{name} is no enabled kith worker ({usage})")
    root = toplevel(os.getcwd())
    p = c.find_project(root, create=False)
    if allow or deny:
        why = hitl.agent_session(p) or ("" if sys.stdin and sys.stdin.isatty() else "no person at a terminal")
        if allow and why:
            raise c.PolicyError(f"only the owner opens a worker to agents, in their own terminal ({why})",
                                then=f"sampo workers agent {name} --allow --token-file /PATH/ON/THE/NODE")
        if allow and not _token_file_ok(entry, token_file):
            raise cli.UsageError("--token-file is an absolute path on the node, outside the folder its trees go to")
        entry.pop("agent_token_file", None)
        if allow:
            entry["agent_token_file"] = token_file
        _save_state(REGISTRY, reg)
        return cli.out(args, {"worker": name, "agents": bool(allow)}, f"{name}: agents {'allowed' if allow else 'off'}")
    token_file = entry.get("agent_token_file")
    if not _token_file_ok(entry, token_file):
        raise c.PolicyError(f"{name} takes no agent, there is no token for one: {TOKEN_HOW.format(name=name)}",
                            then=f"sampo workers agent {name} --allow --token-file /PATH/ON/THE/NODE")
    if p is None or c.read_meta(p).get("sensitive"):
        raise c.PolicyError("no agent is sent this project: it is sensitive, or Sampo does not know it", then="sampo sensitive suggest")
    if confined := hitl.confinement(p):
        raise c.PolicyError(f"no agent is started from here: {confined}", then="sampo workers list")
    from sampo import budget, models
    if models.local_only():
        raise c.PolicyError("no agent is started: it is a Claude run, and this is local-only mode (SAMPO_LOCAL_ONLY)", then="sampo models")
    if args.model and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", args.model):
        raise cli.UsageError(f"--model {args.model!r}: a model name")
    if c.launch_paused(p):
        raise c.PolicyError("Sampo is paused here: no agent is started", then="sampo pause")
    cap = _agent_cap(p, getattr(args, "max_usd", None))
    try:
        with open(args.prompt, encoding="utf-8") as f:
            prompt = agent_prompt(c.redact(f.read()))
    except (OSError, UnicodeDecodeError) as e:
        raise cli.UsageError(f"--prompt {args.prompt}: {type(e).__name__}") from e
    limit = max(60, min(int(args.timeout or 1800), 7200))
    tp = transport_for(entry)
    ok, why = tp.probe()
    if not ok:
        raise c.PolicyError(f"{name}: {why}", then=f"sampo workers check {name}")
    bill, role = {}, "reviewer" if args.read_only else "builder"
    # Focus can change during sync or dispatch. Only a builder uses a launch from this task's allowance.
    active = c.active_brief_fast(p, p.lane)
    tid = active.id if active else None
    try:
        with budget.admit(AGENT_SPEND[role], p, cap, task=tid if role == "builder" else None,
                          smaller="a lower --max-usd", cap=cap) as operation:
            cap = operation.cap  # never past what the contract has left beside all that runs
            print(f"{name}: an agent starts, for at most ${cap:g} and {limit} s", file=sys.stderr, flush=True)
            files = tree_files(root)
            session = tp.begin(tp.sync(root, files, tree_id(root, files)), limit)
            try:
                receipt = budget.begin_agent(operation, p.slug, tid, role, args.model)
            except (OSError, c.LockTimeout) as e:
                raise budget.BudgetError("the remote agent charge could not be saved") from e
            bill["ran"] = True  # until the pod says that it never started: a run that is cut off here is booked too
            try:
                got, said, diff = tp.run_agent(session, agent_argv(args.model, args.read_only, cap=cap), prompt, limit, token_file, bill)
            finally:
                _book_agent(args, cap, bill, tid, receipt)
    except budget.BudgetError as e:
        raise c.PolicyError(f"no agent is started: {e}", then="sampo budget") from e
    except (WorkerError, OSError, subprocess.SubprocessError) as e:
        raise c.PolicyError(f"{name}: {_reason(e)}", then=f"sampo workers check {name}") from e
    finally:
        tp.end()
    patch = None
    if diff and not args.read_only:
        folder = os.path.join(c.state_dir(), "agents")
        os.makedirs(folder, mode=0o700, exist_ok=True)
        patch = os.path.join(folder, f"{name}-{int(time.time())}-{os.getpid()}.patch")
        c.write_atomic(patch, diff, mode=0o600)
    if got.rc in (NO_SLOT, NO_ROOM):
        end = "no free slot" if got.rc == NO_SLOT else "its disk is short"
    elif got.lost:
        end = f"lost: {got.why}"
    else:
        end = f"exit {got.rc}" + {3: " (no claude command there, or no room for its copy)",
                                  5: f" (no token file only its user can read: {TOKEN_HOW.format(name=name)})",
                                  6: " (the token was in what came back: nothing of it is kept)"}.get(got.rc, "")
    c.log_event(p, "node_agent", data={"worker": name, "model": args.model, "read_only": bool(args.read_only), "rc": got.rc,
                                       "lost": got.lost, "patch": patch and hashlib.sha256(diff.encode("utf-8")).hexdigest()[:16]})
    note = f"{name}: {end} after {got.seconds:.0f} s" + (
        f". Its change, on which no check ran yet: {patch}. Apply it in the task's lane, whose checks and review then judge it"
        if patch else "")
    if got.rc and got.err.strip():
        note += "\n" + c.fit(c.plain(got.err.strip()), 400)
    cli.out(args, {"worker": name, "rc": got.rc, "lost": got.lost, "seconds": round(got.seconds, 1), "said": said, "patch": patch},
            (said.rstrip() + "\n\n" if said.strip() else "") + note)
    return 0 if got.rc == 0 and not got.lost else 1


def cmd_workers(args):
    from sampo import cli
    act, words = args.action or "list", list(args.words or [])
    reg = registry()
    if act == "list":
        h = health()
        rows = []
        for n, e in sorted(reg["workers"].items()):
            row = h.get(n) if isinstance(h.get(n), dict) else {}
            state = "off" if not e.get("enabled", True) else skipped(n) or ("ok" if row.get("ok") else "unchecked")
            lo = losses(n)  # T-13152: the last hour's lost and red-there classes, so a worker that takes none shows why
            rows.append({"name": n, "transport": e["transport"], "cores": e.get("cores", 0),
                         "enabled": e.get("enabled", True), "state": state, "runtime": row.get("runtime"),
                         "lost_1h": lo["lost"], "red_there_1h": lo["red_there"]})
            if reason := red_reason(saved=row.get("last_red")):
                rows[-1]["last_red"] = reason
            why = _ended(row)
            if isinstance(row.get("taken_back"), dict):
                rows[-1]["taken_back"] = row["taken_back"]
            rows[-1]["greens"] = "kept" if trusted(n) else "not kept" + (f": {c.plain(why)}" if why else "")
            if getattr(args, "show_address", False):  # a box's address is on screen only when asked (never its key file)
                rows[-1]["address"] = e.get("address") or e.get("server", "")
        text = "\n".join(f"{r['name']}: {r['transport']} {r.get('address', '')} cores={r['cores'] or 'all'} {r['state']}"
                         f" · last hour: lost {r['lost_1h']}, red there {r['red_there_1h']}"
                         f"{' · last failure ' + r['last_red'] if 'last_red' in r else ''} · greens {r['greens']}"
                         .replace("  ", " ") for r in rows)
        if text:
            text += "\n" + _first_line(reg["first"])
        return cli.out(args, {"workers": rows, "first": reg["first"]},
                       text or "No workers (sampo workers add NAME --transport ssh-docker --address HOST).")
    if act == "first":  # T-11509
        if len(words) > 1 or (words and words[0] not in ("on", "off")):
            raise cli.UsageError("sampo workers first [on|off]")
        if words:
            set_first(words[0] == "on")
        on = registry()["first"]
        return cli.out(args, {"first": on}, _first_line(on))
    if act == "add":
        if len(words) != 1:
            raise cli.UsageError("sampo workers add NAME --transport ssh-docker --address [user@]host [--cores N] [--image REF]")
        try:
            e = add(words[0], args.transport, args.address or "", args.cores or 0, args.image,
                    identity=getattr(args, "identity", None), server=getattr(args, "server", None),
                    identity_dir=getattr(args, "identity_dir", None),
                    **{k: getattr(args, k) for k in ("pod", "work", "context", "client", "max_runs")
                       if getattr(args, k, None) is not None})
        except WorkerError as ex:
            raise cli.UsageError(str(ex))
        return cli.out(args, {"added": words[0]}, f"Added {e['name']} ({e['transport']}). Next: sampo workers check {e['name']} --build")
    if act == "trust":  # T-11385
        return _give_trust(args, words)
    if act in ("rm", "enable", "disable"):
        if len(words) != 1:
            raise cli.UsageError(f"sampo workers {act} NAME")
        done = remove(words[0]) if act == "rm" else set_enabled(words[0], act == "enable")
        if not done:
            raise cli.UsageError(f"no worker named {words[0]}")
        return cli.out(args, {act: words[0]}, f"{act}: {words[0]}")
    if act == "agent":  # T-11098
        return _cmd_agent(args, words, reg)
    names = words or sorted(reg["workers"])
    unknown = [n for n in names if n not in reg["workers"]]
    if act not in ("check", "bench"):
        raise cli.UsageError("sampo workers [list | add NAME | check [NAME] [--build] | rm NAME | enable NAME | disable NAME | "
                             "bench [NAME] | agent NAME --prompt FILE]")
    if unknown:
        raise cli.UsageError(f"no worker named {unknown[0]}")
    if act == "check":
        bad, out = 0, []
        for n in names:
            ok, lines = check(reg["workers"][n], build=bool(args.build))
            bad += not ok
            out += lines
        cli.out(args, {"ok": not bad, "lines": out}, "\n".join(out) or "No workers to check.")
        return 1 if bad else 0
    rows = [bench(reg["workers"][n]) for n in names]
    text = "\n".join(f"{r['name']}: " + (f"probe {r['probe_s']} s, {r.get('cores')} cores, sync {r.get('sync_s')} s "
                                          f"({r.get('files')} files), begin {r.get('begin_s')} s, empty class {r.get('exec_s')} s, spin here "
                                          f"{r.get('spin_here_s')} s there {r.get('spin_there_s')} s" if r.get("ok")
                                          else f"failed: {r.get('why', 'the spin did not run')}") for r in rows)
    return cli.out(args, {"bench": rows}, text or "No workers to bench.")
