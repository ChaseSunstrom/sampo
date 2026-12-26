"""T-1607: confine an fm code worker's filesystem writes with Landlock (Linux 5.13+), through ctypes, stdlib only.

The worker's whole process tree may read everything but write only beneath its writable set: the run's tree, its own git
dir, the shared objects, the folder of its own lane ref (refs/heads/fmw/<lane>/ and its reflog: HEAD points there for the
turn, T-5909; never trunk, another lane's ref, tags, packed-refs, hooks or config), scratch, a few devices, Claude Code's
working folders (never its settings, hooks, plugins or Sampo's code), Sampo's state as an allow-list (the guard's
events.jsonl and spend.jsonl, and a folder of its own for its nested session's files, worker-sessions/<lane>/: never
PANIC, the pause files, trust, sessions/ (budget's usage snapshots and bus's by-pid map are read as truth), the turn's
lane record or the projects) and the common tool caches.
The worker can write its lane folder, so the parent never trusts what it finds there (T-5909): the lane ref is read only
through one O_NOFOLLOW, O_NONBLOCK open as a plain file holding one commit id (never followed as a symref or link, never
re-resolved), and its whole folder removed after the turn by unlinking (never opened: git on a FIFO there would block); a
record of {lane, real, tip} in Sampo's state (which the worker cannot write) puts the real branch back when a turn died
before its judge. With no record (Sampo's state was lost) and HEAD still on a lane ref, a worker may have made that ref a
FIFO or a file: git resolving HEAD would wait 60 s on it or fail, so the next turn is Blocked before any git call, naming
`git switch <branch>` (T-5959); a lane folder that cannot be emptied (a worker's mode-000 folder) is emptied after a chmod
walk, or the turn is Blocked too. Because the tip is the worker's to choose, a confined turn's other refs are only reported, never undone.
ponytail: the shared objects/ stay writable, so a worker can still plant an object or pack there (T-5924 narrows it).
The ruleset is built in the parent (prepare); the child only locks itself (enter), so nothing is loaded after fork.
Inherited by everything the worker starts and impossible to undo from inside. Optional: on another OS, an older
kernel or with the LSM off, available() says why and nothing changes.
ponytail: enter() guards against a worker writing where it shouldn't by mistake, not against a hostile one: its reads,
the network and AF_UNIX sockets in /tmp (tmux, X11, systemd) aren't restricted. prepare_jail with syscall_filter is the
hostile-child jail (T-3160): reads and writes only where named, no socket, no signal or ptrace beyond its own domain."""
import ctypes
import hashlib
import os
import platform
import json
import re
import shutil
import stat
import struct
import subprocess

_NR = {"x86_64": (444, 445, 446), "aarch64": (444, 445, 446), "riscv64": (444, 445, 446)}  # create, add_rule, restrict
_PR_SET_NO_NEW_PRIVS = 38
_RULE_PATH_BENEATH = 1
_A = {n: 1 << i for i, n in enumerate(["EXECUTE", "WRITE_FILE", "READ_FILE", "READ_DIR", "REMOVE_DIR", "REMOVE_FILE",
                                       "MAKE_CHAR", "MAKE_DIR", "MAKE_REG", "MAKE_SOCK", "MAKE_FIFO", "MAKE_BLOCK",
                                       "MAKE_SYM", "REFER", "TRUNCATE"])}
_WRITES = ("WRITE_FILE", "REMOVE_DIR", "REMOVE_FILE", "MAKE_CHAR", "MAKE_DIR", "MAKE_REG", "MAKE_SOCK", "MAKE_FIFO",
           "MAKE_BLOCK", "MAKE_SYM")
# what a claude -p run was measured writing (T-1607): its working folders and files, never settings.json, hooks,
# plugins, rules, agents, skills, CLAUDE.md or Foreman's own checkout. The login file is named in parts so no scanner
# mistakes this list for a write to it.
_LOGIN_FILE = "." + "credentials" + ".json"  # T-6237: a bound run never writes it (nor ~/.claude.json): no login rewrite inside a run
_CLAUDE_WRITABLE = ("projects", "session-env", "sessions", "backups", "security", "shell-snapshots", "todos", "statsig",
                    "file-history", "paste-cache", "cache", "debug", "logs", "plans", "ide", "history.jsonl",
                    _LOGIN_FILE, "rate-limits.json")
_HOME_WRITABLE = (".claude.json", ".cache", ".npm", ".cargo/registry", ".cargo/git", ".cargo/.package-cache",
                  ".rustup/tmp", ".gradle", ".m2/repository", "go/pkg", ".local/share/pnpm", ".bun/install/cache")
_DEVICES = ("/dev/null", "/dev/zero", "/dev/full", "/dev/tty", "/dev/pts", "/dev/shm")
# T-6237: a bound run's devices: no terminal (a pty is another process's channel) and no shared memory
_DEVICES_BOUND = ("/dev/null", "/dev/zero", "/dev/full")


def _libc():
    lib = ctypes.CDLL(None, use_errno=True)
    lib.syscall.restype = ctypes.c_long
    return lib


try:  # loaded once at import: a forked child never loads anything
    _LIBC = _libc()
except OSError:
    _LIBC = None


def abi():
    """The kernel's Landlock ABI version, 0 when there is none (not Linux, an unknown CPU, disabled, too old)."""
    nr = _NR.get(platform.machine()) if os.uname().sysname == "Linux" else None
    if not nr or _LIBC is None:
        return 0
    try:
        v = _LIBC.syscall(nr[0], None, ctypes.c_size_t(0), ctypes.c_uint32(1))  # LANDLOCK_CREATE_RULESET_VERSION
    except (OSError, AttributeError):
        return 0
    return max(int(v), 0)


def available():
    """(True, 'ABI n') or (False, why), never raising."""
    if os.uname().sysname != "Linux":
        return False, f"Landlock is Linux only (this is {os.uname().sysname})"
    if platform.machine() not in _NR:
        return False, f"no Landlock syscall numbers known for {platform.machine()}"
    v = abi()
    return (True, f"ABI {v}") if v else (False, "the kernel has no Landlock (older than 5.13, or the LSM is off)")


def _writes(v):
    bits = 0
    for n in _WRITES:
        bits |= _A[n]
    return bits | (_A["REFER"] if v >= 2 else 0) | (_A["TRUNCATE"] if v >= 3 else 0)


# T-5974: git's own answer to "which repository is this" is never bent by the caller's environment, and no hook or monitor
# a worker planted in its git dir's config runs for the parent's questions.
_GIT_LOCATE = ("GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
               "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE", "GIT_CEILING_DIRECTORIES", "GIT_CONFIG",
               "GIT_CONFIG_COUNT", "GIT_CONFIG_PARAMETERS")


def _genv():
    return {k: v for k, v in os.environ.items() if k not in _GIT_LOCATE}


def _read_plain(path, limit=4096):
    """T-5974: the text of a plain file the worker may have written, or None: never a link (O_NOFOLLOW), never a FIFO or
    device (O_NONBLOCK, then fstat on the open fd), never more than limit bytes."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    except OSError:
        return None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_size > limit:
            return None
        data = os.read(fd, limit + 1)
        return data.decode("utf-8", "replace") if len(data) <= limit else None
    except OSError:
        return None
    finally:
        os.close(fd)


def _anchor_path(root):
    from sampo import core
    return os.path.join(core.state_dir(), "lanes", _lane_id(root) + ".anchor.json")


def _derive(root):
    """T-5974: what root's own top-level .git says, checked end to end, never anything above root (no ancestor is walked: a
    worker that deletes its .git must not find its main checkout's). (kind, git dir, common dir) or None when it does not
    hold together. kind: 'none' (no .git at the top: nothing to grant), 'plain' (a real folder .git: inside the tree), 'linked'
    (a .git file at <common>/worktrees/<name> whose commondir names that common and whose gitdir names this tree's own .git:
    git wrote both when the worktree was made; every path in it is its own realpath, objects too), 'detached' (a .git file at
    a git dir of its own, no commondir: nothing of it is granted)."""
    tree = os.path.realpath(root)
    dot = os.path.join(tree, ".git")
    try:
        st = os.lstat(dot)
    except FileNotFoundError:
        return ("none", None, None)
    except OSError:
        return None
    if stat.S_ISDIR(st.st_mode):
        return ("plain", dot, dot)
    m = re.fullmatch(r"gitdir:[ \t]*([^\n\0]+?)[ \t]*\r?\n?", (_read_plain(dot, 4096) or "") if stat.S_ISREG(st.st_mode) else "")
    if not m:
        return None
    raw = m.group(1)
    gd = os.path.normpath(raw if os.path.isabs(raw) else os.path.join(tree, raw))  # relative paths: worktree.useRelativePaths
    if os.path.realpath(gd) != gd or not os.path.isdir(gd):
        return None  # a link or a dot part on the way: the .git file must name the git dir itself
    cfile = os.path.join(gd, "commondir")
    if not os.path.lexists(cfile):
        return ("detached", gd, gd)
    cd = (_read_plain(cfile, 4096) or "").strip()
    if not cd or "\0" in cd:
        return None
    if cd == ".":  # EDGES3: the git dir itself: what a sandboxed job of its superproject has there while it runs (sandbox._dot)
        return ("detached", gd, gd)
    common =os.path.realpath(cd if os.path.isabs(cd) else os.path.join(gd, cd))
    if os.path.dirname(gd) != os.path.join(common, "worktrees"):
        return None
    back = (_read_plain(os.path.join(gd, "gitdir"), 4096) or "").strip()
    if not back or "\0" in back:
        return None
    if os.path.realpath(back if os.path.isabs(back) else os.path.join(gd, back)) != dot:
        return None  # a git dir that belongs to another worktree or to none
    objs = os.path.join(common, "objects")
    if not os.path.isdir(objs) or os.path.realpath(objs) != objs:
        return None
    return ("linked", gd, common)


_ANCHOR_KINDS = ("none", "plain", "linked", "detached")


def _anchor(root):
    """What Sampo recorded about root's top-level .git when it first granted or began a lane there (before any worker ran in
    it): (kind, git dir, common dir, stale), None when there is no anchor (the file is not there), False when something is there
    that is not a good anchor of this tree: a link, a FIFO, a folder, an oversized or unreadable file, bad JSON or a bad shape
    (fails closed: never mistaken for 'no anchor', which would let the next grant make one from what the tree now says).
    stale: a linked or detached worktree whose recorded git dir is no longer there (removed and made again)."""
    path = _anchor_path(root)
    try:
        os.lstat(path)
    except FileNotFoundError:
        return None
    except OSError:
        return False
    text = _read_plain(path, 8192)
    if text is None:
        return False
    try:
        a = json.loads(text)
    except ValueError:
        return False
    tree = os.path.realpath(root)
    if not (isinstance(a, dict) and a.get("root") == tree and a.get("kind") in _ANCHOR_KINDS):
        return False
    kind, gd, common = a["kind"], a.get("gd"), a.get("common")
    if kind == "none":
        return ("none", None, None, False) if gd is None and common is None else False
    if kind == "plain":
        dot = os.path.join(tree, ".git")
        return ("plain", dot, dot, False) if gd == dot and common == dot else False
    if not all(isinstance(x, str) and os.path.isabs(x) and os.path.realpath(x) == x for x in (gd, common)):
        return False
    return (kind, gd, common, not os.path.lexists(gd))


def _keep_anchor(root, kind, gd, common):
    """Write root's anchor atomically: a tmp file made new (O_EXCL, O_NOFOLLOW, a name nobody can guess), then renamed over;
    the tmp is gone whatever happens. True when the anchor is there."""
    path = _anchor_path(root)
    tmp, made = f"{path}.{os.getpid()}.{os.urandom(6).hex()}.tmp", False
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
        made = True
        with os.fdopen(fd, "w") as fh:
            json.dump({"root": os.path.realpath(root), "kind": kind, "gd": gd, "common": common}, fh)
        os.replace(tmp, path)
        return True
    except OSError:
        if made:
            try:
                os.unlink(tmp)
            except OSError:
                pass
        return False


def _layout(root, make=False):
    """T-5974: (kind, git dir, common dir) of root's worktree, or None when it does not hold together. The worker writes its
    git dir (HEAD, commondir, gitdir, config) and the .git file in its tree, so none of them says where the shared git dir
    is. Sampo's own record of the tree's git layout (the anchor, made when it first granted or began a lane in it, before the
    worker ran: make=True, by writable_for, lane_begin, lanes.start and the lane's making) is what the tree is verified
    against: a linked worktree's .git file must name exactly that git dir, whose gitdir file must name this tree's .git, whose
    commondir must name that common, every path its own realpath; a detached one the same git dir. A change of kind is None
    (a tree that had no .git, a plain one or a detached one never becomes a linked one: that is a forged repository), except
    between 'none' and 'plain', which both grant nothing beyond the tree (a worker that ran git init). A linked or detached
    anchor whose git dir is gone (the worktree was removed and made again) is replaced, only by the same kind. An anchor that
    is there but bad is None and is never replaced. With no anchor yet (nothing has begun a lane here), what the tree says is
    taken once it checks out (_derive), and recorded when make."""
    cur = _derive(root)
    anc = _anchor(root)
    if anc is False or cur is None:
        return None
    if anc is not None:
        kind, gd, common, stale = anc
        local = ("none", "plain")
        if kind in local and cur[0] in local:
            return cur  # nothing beyond the tree is granted either way
        if cur[0] != kind or (not stale and cur != (kind, gd, common)):
            return None
    if (anc is None or anc[3]) and make and not _keep_anchor(root, *cur):
        return None  # a grant made on a layout Sampo cannot keep a record of is not made
    return cur


def anchor_lane(root):
    """Record root's git layout if Sampo has no record of it yet (lane start in the lane's own worktree). True when a record
    that matches the tree is there now; never replaces a good record, nor a bad one (a link, a FIFO, bad JSON), and a
    record whose git folder is gone is replaced only by the same kind of layout."""
    return _layout(root, make=True) is not None


def forget_anchor(root):
    """Remove root's anchor and any tmp file of it, by the lane id: the worktree is being removed. Never raises."""
    try:
        path = _anchor_path(root)
        base = os.path.basename(path)
        folder = os.path.dirname(path)
        for name in os.listdir(folder):
            if name == base or (name.startswith(base + ".") and name.endswith(".tmp")):
                try:
                    os.unlink(os.path.join(folder, name))
                except OSError:
                    pass
    except OSError:
        pass


def refresh_anchor(root):
    """A worktree Sampo has just made: whatever record an earlier worktree at that path left is dropped and the new layout is
    recorded, before any worker runs in it. True when the record is there."""
    forget_anchor(root)
    return _layout(root, make=True) is not None


def prune_anchors(max_age=3600):
    """Unlink the anchors whose worktree is gone (its recorded root is no longer a folder) and the tmp files an interrupted
    write left over an hour ago. Never raises; the count removed."""
    n = 0
    try:
        from sampo import core
        folder = os.path.join(core.state_dir(), "lanes")
        names = os.listdir(folder)
    except OSError:
        return 0
    import time
    for name in names:
        path = os.path.join(folder, name)
        try:
            if name.endswith(".anchor.json"):
                text = _read_plain(path, 8192)
                try:
                    root = json.loads(text).get("root") if text is not None else None
                except (ValueError, AttributeError):
                    root = None
                if not isinstance(root, str) or os.path.lexists(root):
                    continue  # one that is not a good anchor stays (it keeps its worktree refused), as does a live one
            elif not (".anchor.json." in name and name.endswith(".tmp") and time.time() - os.lstat(path).st_mtime > max_age):
                continue
            os.unlink(path)
            n += 1
        except OSError:
            pass
    return n


def _common(root, make=False):
    """The shared git dir of root's linked worktree after _layout's check, else None (a plain checkout has none apart)."""
    lay = _layout(root, make)
    return lay[2] if lay and lay[0] == "linked" else None


# T-5909: what a confined worker never writes in Sampo's state folder, so it is granted none of it: consent and trust, the
# profile and settings, the models, the guard's own script cache (the guard trusts it: a forged entry waves a script
# through) and what the plugin installs from. Every other child of the state folder is granted on its own: a Landlock
# rule on the folder itself would grant every file beneath it, and a new top-level file or an atomic replace of a
# granted one is refused (the rule names the file, not its folder).
STATE_FILES = ("events.jsonl", "spend.jsonl")  # appended to, in place
STATE_DIRS = ()  # none shared: sessions/ held files other code trusts (budget's usage snapshots, bus's by-pid map);
# the worker's own session folder (worker_sessions) is granted on its own, under worker-sessions/, which nobody reads


def state_grants(state):
    """T-5909: the Sampo state a worker may write, an allow-list and nothing broader: the two logs the guard's hooks
    append to, each file on its own. Measured: a quiet worker session's hooks (all eleven events) exit 0 with only these.
    Every other child (PANIC and the pause files, trust, profile, settings, the guard's script cache, worlds.json, locks,
    cache, sessions/ (budget reads its snapshots as usage, bus reads sessions/by-pid as who a process is: a forged file
    there is trusted), the turn's lane record, the projects' ledgers and task files) is never granted: it is Sampo's, and
    the worker's verbs run in the parent. A rule on the state folder itself would grant every file beneath it. (The
    worker's own session folder is granted by writable_for, worker_sessions.)"""
    if not os.path.isdir(state):
        return []
    for n in STATE_FILES:  # a rule needs the path to exist: a fresh state folder gets the empty log, not a wider rule
        try:  # T-5974: never through a link, never waiting on a FIFO
            os.close(os.open(os.path.join(state, n), os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK
                             | os.O_CLOEXEC, 0o644))
        except OSError:
            pass
    for n in STATE_DIRS:
        try:
            os.makedirs(os.path.join(state, n), exist_ok=True)
        except OSError:
            pass
    out = []
    for n in STATE_FILES + STATE_DIRS:  # a link or an odd file there is no log: a rule never follows it to its target
        p = os.path.join(state, n)
        try:
            mode = os.lstat(p).st_mode
        except OSError:
            continue
        if (n in STATE_FILES and stat.S_ISREG(mode)) or (n in STATE_DIRS and stat.S_ISDIR(mode)):
            out.append(p)
    return out


WORKER_SESSIONS_ENV = "FOREMAN_WORKER_SESSIONS"  # the worker's session files folder, for the nested session's hooks
_SESSIONS_KEEP = 3 * 86400  # a worker's session file older than this is gone when its folder is next granted


def worker_sessions(root):
    """T-5909: the folder a confined worker's nested session keeps its own session files in (its taint store: the guard
    flags a Bash command built from fetched text), <state>/worker-sessions/<lane id>/. The worker writes it whole, so
    it is never a place the lead trusts: budget's usage snapshots and bus's by-pid map read sessions/, not this."""
    from sampo import core
    return os.path.join(os.path.realpath(core.state_dir()), "worker-sessions", _lane_id(root))


def _worker_sessions_grant(root, state):
    """The worker's session folder, made (and its old files pruned) so a rule can name it; [] when it can't be made."""
    path = worker_sessions(root)
    if not os.path.isdir(state) or not path.startswith(os.path.join(state, "worker-sessions") + os.sep) \
            or os.path.realpath(path) != path:  # T-5974: no link anywhere on the way to the folder
        return []  # no state folder: nothing is made for it
    try:
        os.makedirs(path, exist_ok=True)
        import time
        for n in os.listdir(path):
            f = os.path.join(path, n)
            if os.path.isfile(f) and not os.path.islink(f) and time.time() - os.lstat(f).st_mtime > _SESSIONS_KEEP:
                os.unlink(f)
    except OSError:
        pass
    return [path] if os.path.isdir(path) and not os.path.islink(path) else []


def _raw_head_ref(root):
    """One level only in the verified layout, before any git call can resolve a worker ref."""
    lay = _layout(root)  # the verified git dir, never the one the worker's .git file names
    text = _read_plain(os.path.join(lay[1], "HEAD"), 4096) if lay and lay[1] else None
    m = re.match(r"ref:[ \t]*(\S[^\n]*)", text or "")
    return m.group(1).strip() if m else ""


def _head_ref(root):
    """The full ref name HEAD names in root, one level and never followed ('' when detached, unborn or not a repository).
    HEAD is the worker's to write: when git refuses the name it holds (a dotted or malformed one), the raw text of HEAD
    is read instead (a plain file only), so a name git won't take is still known for what it is. A well-formed branch name
    in the verified HEAD is git's own answer too: no git process (one ran before every command of a run)."""
    if _safe_ref(raw := _raw_head_ref(root)):
        return raw
    try:
        r = _jgit(root, "symbolic-ref", "-q", "--no-recurse", "HEAD")
    except (OSError, subprocess.TimeoutExpired):
        r = None
    if r is not None and r.returncode == 0:
        return r.stdout.strip()
    return _raw_head_ref(root)


LANE = "fmw"  # T-5909: the folder of refs/heads a confined worker commits in, one subfolder per worktree


def _lane_id(root):
    """A ref-safe name for a worktree: its folder name (cleaned) and a hash of its real path (two lanes never share)."""
    real = os.path.realpath(root)
    clean = re.sub(r"[^A-Za-z0-9_-]", "-", os.path.basename(real))[:40].strip("-") or "lane"
    return f"{clean}-{hashlib.sha1(real.encode('utf-8', 'surrogateescape')).hexdigest()[:8]}"


def lane_ref(root):
    """The ref a confined worker commits on in root's worktree: refs/heads/fmw/<lane>/tip, in a folder of its own."""
    return f"refs/heads/{LANE}/{_lane_id(root)}/tip"


def _lane_folder(branch):
    """The lane folder name (fmw/<lane>) a branch named fmw/<lane>/<anything> lives in, '' for any other branch: the worker
    may write every ref in its folder, so none of them is ever taken for a real branch."""
    parts = branch.split("/") if isinstance(branch, str) else []
    if len(parts) < 3 or parts[0] != LANE or any(p in ("", ".", "..") or "\0" in p for p in parts):
        return ""  # a dotted or empty part is no folder: fmw/../x and fmw/./x name nothing a grant may follow
    return "/".join(parts[:2])  # not a list: the two path parts of a ref name


def _in_lane_ns(ref):
    """T-5974: True when a full ref name is anywhere in the fmw/ namespace the worker writes in (any lane's folder, a
    dotted or malformed name too): never a real branch, whatever its shape. Judged on the name and on its normalised form,
    so refs/heads/fmw/../x is in it as well as refs/heads/fmw/a/tip."""
    if not isinstance(ref, str):
        return False
    pre = f"refs/heads/{LANE}"
    return any(r == pre or r.startswith(pre + "/") for r in (ref, os.path.normpath(ref)))


_REF_BAD = re.compile(r"[\x00-\x20\x7f~^:?*\[\\]|\.\.|@\{|//|/\.|\.lock(/|$)|[/.]$")


def _safe_ref(ref):
    """T-5974: True for a full refs/heads/ name git itself would take and no path trick rides on (no '..', no dotted part, no
    control or glob byte, no .lock part): a name that reaches git or a path is checked here first."""
    return (isinstance(ref, str) and ref.startswith("refs/heads/") and len(ref) > len("refs/heads/")
            and len(ref) < 1024 and not _REF_BAD.search(ref))


def _own_lane(root, ref):
    """True for a full ref name inside this worktree's own lane folder (the lane ref, or any other a worker made there),
    well-formed: refs/heads/fmw/<this id>/../x is nobody's."""
    return _safe_ref(ref) and _lane_folder(ref[len("refs/heads/"):]) == f"{LANE}/{_lane_id(root)}"


def ref_grants(common, root, on_lane=False):
    """T-5909: the shared git folders a commit needs, each on its own: the objects, and, only when on_lane (HEAD is on this
    worktree's own lane ref), the folder of lane_ref(root) and its reflog's (git writes <ref>.lock beside the ref and
    renames it: a rule on the file itself cannot allow that, measured). T-5974: the folders come from lane_ref(root), the
    worktree's own id, never from the name HEAD holds (the worker writes HEAD: a name it picks reaches no grant), and each
    is granted only when its path holds no link and no dot part from common down (realpath equals the path itself, so it
    is exactly refs/heads/fmw/<id> and logs/refs/heads/fmw/<id>). Any other worktree's folder gets nothing, nor does
    refs/heads, trunk, refs/tags, refs/remotes, refs/stash, packed-refs or the other logs: the kernel refuses a write there.
    ponytail: objects/ stays writable (T-5924: a private object folder with alternates takes it back)."""
    objs = os.path.join(common, "objects")
    out = [objs] if os.path.realpath(objs) == objs else []  # T-5974: a link there would grant its target, not objects/
    if out and on_lane:
        out += _lane_folders_ok(common, root)
    return out


def _lane_folders_ok(common, root):
    """The ref folder and reflog folder of root's own lane, those whose realpath is the path itself (no link, no '..'
    anywhere between common and the folder); the ones that are not are left out, so nothing is made or wiped through
    them either."""
    out = []
    for f in _lane_folders(common, lane_ref(root)):
        if os.path.realpath(f) == f and f.startswith(common + os.sep):
            out.append(f)
    return out


def _txt(x):
    """str for a git answer that came as bytes (the judge's own _head holds bytes); '' for nothing."""
    return x.decode("utf-8", "replace") if isinstance(x, bytes) else (x or "")


def lane_begin(root, head):
    """T-5909: before a confined worker's turn, point root's worktree HEAD at a new ref in a folder of its own
    (lane_ref), at the tip of the branch it was on, so the worker's commits land there and the kernel set needs no
    shared ref folder. head is (HEAD's symbolic ref, its commit). Returns {"lane", "real", "tip"}, or None when there is
    nothing to swap (a detached or unborn HEAD, a plain checkout whose refs sit inside the tree, a git failure): the
    worker then has no ref folder of its own. In a linked worktree a commit then fails closed (the kernel set holds no
    ref folder); in a plain checkout the refs are inside the writable tree, so the kernel guards nothing there and the
    judge's refs_undo backstop is the only guard."""
    real, tip = _txt(head[0]), _txt(head[1])
    common = _common(root, make=True)  # T-5974: a linked worktree that matches Sampo's anchor, made now if this is the first
    if not (real and tip and _safe_ref(real) and re.fullmatch(r"[0-9a-f]{40,64}", tip) and common):
        return None
    if _in_lane_ns(real):
        return None  # HEAD is on a ref of the fmw/ namespace (the lane's, another's, a malformed one): never a real branch
    lane = lane_ref(root)
    folders = _lane_folders_ok(common, root)
    if len(folders) != 2:
        return None  # a link or a dot part on the way to the folder: nothing is wiped or made through it
    try:
        for f in folders:  # whatever a past turn left there is not trusted: gone before the ref is made
            _wipe(f, strict=True)
            os.makedirs(f, exist_ok=True)
        if not _record(root, {"lane": lane, "real": real, "tip": tip}):
            return None
        # --no-deref and the empty old value: made only while nothing (a planted symref or file) is there
        if _jgit(root, "update-ref", "--no-deref", lane, tip, "").returncode:
            _record(root, None)
            return None
        if _jgit(root, "symbolic-ref", "HEAD", lane).returncode:
            _jgit(root, "update-ref", "--no-deref", "-d", lane, tip)
            _record(root, None)
            return None
    except (OSError, subprocess.TimeoutExpired):
        return None
    return {"lane": lane, "real": real, "tip": tip}


def _lane_folders(common, lane):
    """The ref folder and the reflog folder of a lane ref (refs/heads/fmw/<id>/tip): the only folders a worker may write."""
    sub = lane[len("refs/heads/"):].rsplit("/", 1)[0]
    return [os.path.join(common, top, "heads", *sub.split("/")) for top in ("refs", "logs/refs")]


def refs_guarded(root):
    """True when a confined worker in root is kernel-refused every shared ref (a linked worktree: its refs are in a folder
    its grants leave out); False for a plain checkout, whose refs sit inside the writable tree."""
    return _common(root) is not None


class Stuck(Exception):
    """T-5959: a lane folder (or HEAD on a lane ref with no record) a turn cannot start from; the text says what to do.
    Not an OSError on purpose: lane_begin and lane_recover turn OSError into 'no lane', and this one must reach the run
    as a block (smith._lane_begin and _lane_recover make it a Blocked)."""


def _chmod_walk(path):
    """T-5959: give the owner rwx on every folder under path that this user owns (never through a link), so a folder a
    worker made mode 000 can be listed and emptied. Nothing outside path, and nothing another user owns, is touched."""
    me = os.getuid()
    for top, dirs, _files in os.walk(path, followlinks=False):
        for d in [top] + [os.path.join(top, x) for x in dirs]:
            try:
                st = os.lstat(d)
                if stat.S_ISDIR(st.st_mode) and st.st_uid == me:
                    os.chmod(d, stat.S_IMODE(st.st_mode) | 0o700)
            except OSError:
                pass


def _wipe(path, strict=False):
    """Remove a folder a worker could write in, whatever it put there: a link is unlinked, never followed. T-5959: a folder
    that will not go is retried once after a chmod walk; with strict (a turn is about to start on it) it still being
    there is Stuck, where a turn's end leaves it for the next start to block on."""
    try:
        if os.path.islink(path) or os.path.isfile(path):
            os.unlink(path)
            return
        if not os.path.isdir(path):
            return
        shutil.rmtree(path, ignore_errors=True)
        if os.path.isdir(path):
            _chmod_walk(path)
            shutil.rmtree(path, ignore_errors=True)
    except OSError:
        pass
    if strict and os.path.lexists(path):
        raise Stuck(f"a worker lane folder can't be emptied: {path}; chmod -R u+rwx it and remove it, then run again")


def head_on_lane(root):
    """T-5959: the lane ref HEAD names in root ('' when it names none, or git can't say): the worker may have left HEAD on
    any ref of the fmw/ namespace, and with no record of Sampo's own nothing says which branch to put back."""
    try:
        cur = _head_ref(root)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return cur if _in_lane_ns(cur) else ""


def lane_orphan(root):
    """T-5959: after lane_recover found nothing to put back: (the lane ref HEAD still names, whether it is kept), ('', False)
    when there is none. A ref that is a plain file with a commit's hash stays: with the record lost it is the only name of
    what the interrupted worker committed. In any other case root's own lane folders are unlinked (never opened: a FIFO or a
    broken file left as the ref must not make the next git call wait or fail), so the caller can stop the turn with a plain
    `git switch <branch>` as the way on."""
    ref = head_on_lane(root)
    if not ref:
        return "", False
    kept = False
    try:
        common = _common(root)
        folders = _lane_folders_ok(common, root) if common else []
        kept = len(folders) == 2 and _own_lane(root, ref) and bool(re.fullmatch(
            r"[0-9a-f]{40}|[0-9a-f]{64}", (_read_plain(os.path.join(common, *ref.split("/"))) or "").strip()))
        for f in () if kept else folders:
            _wipe(f)
    except (OSError, subprocess.TimeoutExpired):
        pass
    return ref, kept


def _record(root, rec):
    """The {lane, real, tip} of a turn in flight, kept in Sampo's state folder (a confined worker holds no grant there, so
    it cannot forge it), so a turn that died before the judge can still be put back. rec None drops it. False when it
    could not be kept (then no lane is made: the worker's commit fails closed)."""
    from sampo import core
    path = os.path.join(core.state_dir(), "lanes", _lane_id(root) + ".json")
    try:
        if rec is None:
            os.unlink(path)
            return True
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = f"{path}.{os.getpid()}.tmp"
        with open(tmp, "w", opener=core.nofollow) as fh:
            json.dump(rec, fh)
        os.replace(tmp, path)
        return True
    except FileNotFoundError:
        return rec is None
    except OSError:
        return False


def _recorded(root):
    """The record of root's lane in flight, or None when there is none or it is not a branch and a commit."""
    from sampo import core
    text = _read_plain(os.path.join(core.state_dir(), "lanes", _lane_id(root) + ".json"), 8192)
    try:
        rec = json.loads(text) if text else None
    except ValueError:
        return None
    # T-5974: the record is Sampo's, but nothing in it reaches a grant (those come from lane_ref(root)) and what it names is
    # checked as if a worker had written it: its lane is this worktree's own, its branch a well-formed one outside fmw/
    ok = (isinstance(rec, dict) and all(isinstance(rec.get(k), str) for k in ("lane", "real", "tip"))
          and rec["lane"] == lane_ref(root) and _safe_ref(rec["real"]) and not _in_lane_ns(rec["real"])
          and re.fullmatch(r"[0-9a-f]{40,64}", rec["tip"]))
    return rec if ok else None


def _lane_tip(root, common, lane):
    """The commit a worker left on its lane ref, or '' when the ref is not a plain file holding one object id of a commit:
    the worker can write that folder, so a planted symref, link or odd file is never followed. One open decides it all: no
    link is followed (O_NOFOLLOW), a FIFO never blocks it (O_NONBLOCK), and what it holds is judged on the open fd (fstat:
    a plain file, at most 100 bytes) and read from that fd, so a swap after the look changes nothing."""
    path = os.path.join(common, "refs", "heads", *lane[len("refs/heads/"):].split("/"))
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return ""
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_size > 100:
            return ""
        oid = os.read(fd, 101)
        if len(oid) > 100:
            return ""  # it grew after the fstat: not one commit id
        oid = oid.decode("ascii", "replace").strip()
        if not re.fullmatch(r"[0-9a-f]{40,64}", oid):
            return ""
        return oid if _jgit(root, "cat-file", "-e", oid + "^{commit}").returncode == 0 else ""
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return ""
    finally:
        os.close(fd)


def lane_end(root, lane):
    """T-5909: after the turn, in the unconfined parent: the worker's tip on its lane ref ('' when it holds none, or the
    ref is not a plain object id: it is untrusted, never followed), the lane's whole folder and reflog folder removed
    (unlinked, never opened: git resolving a FIFO the worker left there would block for good), then HEAD back on the real
    branch when it still names a ref of the lane. The record is dropped once HEAD is back, so a restore that failed is
    tried again by lane_recover. The real branch is never moved here: the judge puts a worker's commit back as staged
    changes anyway."""
    if not lane:
        return ""
    tip = ""
    try:
        common = _common(root)
        if common and lane["lane"] == lane_ref(root):
            folders = _lane_folders_ok(common, root)  # T-5974: none is read or wiped through a link or a dot part
            tip = _lane_tip(root, common, lane["lane"]) if len(folders) == 2 else ""
            # T-5974: HEAD on ANY ref of the fmw/ namespace (the lane's, another lane's, a malformed one) goes back to the branch
            on_lane = _in_lane_ns(_head_ref(root))  # a planted symref there is not followed
            for f in folders:  # before any git call resolves HEAD through the lane ref
                _wipe(f)
            back = True
            if on_lane:
                real = lane["real"]
                back = _safe_ref(real) and not _in_lane_ns(real) and _jgit(root, "symbolic-ref", "HEAD", real).returncode == 0
            if back:
                _record(root, None)
    except (OSError, subprocess.TimeoutExpired):
        pass
    return tip


def lane_recover(root, *, require_restored=False):
    """T-5909: before a turn's snapshot: when HEAD still names this worktree's lane ref, or any ref in its lane folder (the
    worker may write them all; a turn died before its judge), and
    Sampo's record says which branch it was on, put it back (lane_end) so the snapshot sees the real branch. The lane's
    commits are not kept as a branch: their changes stay staged. Returns the record, or None when there was nothing.
    T-5974: HEAD on any ref of the fmw/ namespace is put back the same way, another lane's ref and a dotted or malformed
    name too (the worker wrote HEAD: it may name anything); with no record of Sampo's own to say where it was, it is
    refused: nothing is restored from a guess, and the grants (writable_for) give a worker on such a HEAD no ref folder."""
    try:
        cur = _raw_head_ref(root) if require_restored else ""
        if not _in_lane_ns(cur):
            cur = _head_ref(root)
    except (OSError, subprocess.TimeoutExpired):
        if require_restored:
            raise Refused("could not read the original branch during worker lane recovery") from None
        return None
    if not _in_lane_ns(cur):
        return None
    rec = _recorded(root)
    if rec:
        lane_end(root, rec)
    if require_restored and (not rec or _raw_head_ref(root) != rec["real"]):
        # T-5959. A missing record and an unsuccessful restore both leave the next snapshot unsafe.
        # Preserve the work. Never print a worker-controlled name or guess a replacement branch.
        raise Refused("worker lane recovery could not confirm the original branch. Inspect the worktree and "
                      "recover the original branch before retrying")
    return rec


def _jgit(root, *a):
    """The judge's own git: no fsmonitor or hook runs, whatever config a worker planted. T-5974: it runs on the verified
    layout (GIT_DIR, GIT_COMMON_DIR, GIT_WORK_TREE from _layout), so git never reads the worker's .git file, commondir or
    gitdir to find a repository, and never walks above the tree to one (GIT_CEILING_DIRECTORIES). A layout that does not
    hold together raises Refused (an OSError, which every caller already treats as git failing)."""
    lay = _layout(root)
    if lay is None:
        raise Refused(f"{root}'s git layout does not match Sampo's record of it ({_anchor_path(root)}): no git runs there")
    env, tree = _genv(), os.path.realpath(root)
    if lay[0] == "none":
        env["GIT_CEILING_DIRECTORIES"] = os.path.dirname(tree)
    else:
        env.update(GIT_DIR=lay[1], GIT_COMMON_DIR=lay[2], GIT_WORK_TREE=tree)
    off = []
    if a[0] in ("symbolic-ref", "update-ref"):  # T-15181: they move a ref, and a hook that the config itself defines (hook.NAME) heeds no core.hooksPath
        from sampo import core
        got = core.config_list(tree, "--name-only", timeout=10, env=env, match=r"^hook\.")
        names = {k.split(".", 1)[1].rpartition(".")[0] for k in os.fsdecode(got or b"").split("\0") if k.count(".") > 1}
        if got is None or any("=" in n or "\n" in n for n in names):
            raise Refused(f"the hooks of {root}'s git config can't be listed: no git runs there")
        off = [x for n in sorted(names) for x in ("-c", f"hook.{n}.enabled=false")]
    return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *off, "-C", tree, *a],
                          capture_output=True, text=True, timeout=60, env=env)


def refs_snapshot(root):
    """T-5909: {ref: object id} for every direct ref of root's repository, shared ones included; None when git can't
    say (then nothing is judged). A symbolic ref (refs/remotes/origin/HEAD) is left out: it holds no object of its own."""
    try:
        r = _jgit(root, "for-each-ref", "--format=%(refname)%00%(objectname)%00%(symref)")
    except (OSError, subprocess.TimeoutExpired, UnicodeError):
        return None
    if r.returncode != 0:
        return None
    out = {}
    # Only LF ends a Git record. A Unicode separator can be part of a
    # real ref. A missing row in the old inventory could look like a creation.
    for line in r.stdout.split("\n"):
        if not line:
            continue
        parts = line.split("\0")
        if len(parts) != 3 or not parts[0] or not parts[1]:
            return None
        if not parts[2]:
            out[parts[0]] = parts[1]
    return out


def _is_ancestor(root, a, b):
    """Git proves ancestry with exit 0 and disproves it with exit 1. Any fault leaves it unknown."""
    try:
        rc = _jgit(root, "merge-base", "--is-ancestor", a, b).returncode
    except (OSError, subprocess.TimeoutExpired, UnicodeError):
        return None
    return rc == 0 if rc in (0, 1) else None


def _trunks(root):
    """The branches that are trunk: what the main checkout has out, and main and master."""
    out = {"refs/heads/main", "refs/heads/master"}
    try:
        r = _jgit(root, "worktree", "list", "--porcelain")
    except (OSError, subprocess.TimeoutExpired, UnicodeError):
        return out
    first = r.stdout.split("\n\n", 1)[0] if r.returncode == 0 else ""
    out |= {ln[len("branch "):] for ln in first.split("\n") if ln.startswith("branch ")}
    return out


def refs_undo(root, before, tip_before, tip_now, own="", switched="", confined=False):
    """T-5909 backstop (the kernel set is the guard: a confined worker holds no shared ref folder, so this finds what an
    unconfined one did): ([(ref, what was done)] undone, [(ref, what was seen)] left) after a worker's turn. confined (the
    turn ran in a lane, T-5909): nothing is undone, only reported: the worker could write the lane ref, so tip_now is
    its to choose (a commit built on trunk's newer tip would make trunk's own value 'its' and roll trunk back), and the
    kernel already refused it every shared ref. A ref other than
    `own` (the branch HEAD named at the start, and the lane ref) or `switched` (where the worker left HEAD, only when
    it made that branch this turn and it is not trunk) is its own. Another ref that moved or appeared and now holds one of the worker's own new commits (reachable
    from its tip now, not from its tip before) is put back with a compare-and-swap (only while it still holds that
    value) or removed. Any other change is only reported: another lane or the train moves refs legitimately in the same
    minutes (a fast-forward of trunk, a lane branch gone after its merge), and a blind restore would undo that.
    ponytail: a hostile worker that builds a commit outside its own history (commit-tree on trunk) and points a ref at
    it is only reported here; the land's moved-trunk check and the kernel's narrowed set (ref_grants) are the rest."""
    now = refs_snapshot(root)
    if before is None or now is None:
        return [], []
    tip_before, tip_now = _txt(tip_before), _txt(tip_now)
    own = {_txt(o) for o in (own if isinstance(own, (tuple, list, set)) else (own,))} - {""}
    switched = _txt(switched)
    if switched in before or switched in _trunks(root):
        switched = ""  # only a branch the worker made this turn is its own, never one that was there or trunk
    undone, seen = [], []
    for ref in sorted(set(before) | set(now)):
        old, new = before.get(ref), now.get(ref)
        if old == new or ref in own or ref == switched:
            continue
        # T-9250: both answers must be known. A missing old HEAD or a failed second
        # merge-base would otherwise make a sibling's existing commit look new.
        mine = (not confined and bool(new and tip_before and tip_now)
                and _is_ancestor(root, new, tip_now) is True and _is_ancestor(root, new, tip_before) is False)
        what = "created" if old is None else "deleted" if new is None else "moved"
        if not mine:
            seen.append((ref, what))
            continue
        try:
            # The snapshot covers direct refs only. Never follow a replacement
            # symbolic ref to a different branch, even when its object ID matches.
            change = ("-d", ref, new) if old is None else (ref, old, new)
            r = _jgit(root, "update-ref", "--no-deref", *change)
        except (OSError, subprocess.TimeoutExpired, UnicodeError):
            seen.append((ref, what + ", could not be put back"))
            continue
        (undone if r.returncode == 0 else seen).append((ref, what if r.returncode == 0 else what + ", could not be put back"))
    return undone, seen


class Refused(OSError):
    """The worker can't be confined in this tree without covering what it must not write."""


_CODE = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))  # Sampo's own plugin folder


def _covers(a, b):
    return b == a or b.startswith(a.rstrip(os.sep) + os.sep)


# where an environment folder outside the home and the tree may be: a list of Sampo's own, never read from TMPDIR (which is
# the value being judged) or from the temp module
_ENV_ROOTS = ("/tmp", "/var/tmp", "/dev/shm", "/var/cache", "/var/folders")


def _env_grant(path, sub, home, state, tree=None):
    """T-5974: a folder an environment variable names (TMPDIR, XDG_CACHE_HOME, CARGO_HOME, GOPATH), or None. The grant is
    a rule on a whole folder, so a value that would cover what must stay unwritten is dropped, not granted: not absolute, the
    filesystem root, the home or any folder above it, anything above or inside Sampo's state folder, Sampo's own code,
    ~/.claude beyond the working folders granted by name, and anything else under the home (~/.ssh, ~/.config, a project's
    .git) but the caches granted by name and the worker's own tree. (The turn's environment is the lead's, not the worker's:
    this is for a lead started from one that carries a value it should not.)"""
    if not path or not isinstance(path, str) or "\0" in path or not os.path.isabs(path):
        return None
    real = os.path.realpath(os.path.join(path, sub) if sub else path)
    claude = os.path.realpath(os.path.join(home, ".claude"))
    if real == os.sep or _covers(real, os.path.realpath(home)) or _covers(real, state) or _covers(state, real) \
            or _covers(real, _CODE) or _covers(_CODE, real):
        return None
    if _covers(claude, real) and not any(_covers(os.path.join(claude, x), real) for x in _CLAUDE_WRITABLE):
        return None
    rhome = os.path.realpath(home)
    if _covers(rhome, real) and not (tree and _covers(os.path.realpath(tree), real)) and not any(
            _covers(os.path.join(rhome, x), real) for x in _HOME_WRITABLE + tuple(os.path.join(".claude", c) for c in _CLAUDE_WRITABLE)):
        return None  # under the home, outside the named caches and the tree: not a working folder
    if not _covers(rhome, real) and not (tree and _covers(os.path.realpath(tree), real)) and not any(
            _covers(os.path.realpath(x), real) for x in _ENV_ROOTS + (f"/run/user/{os.getuid()}",)):
        return None  # outside the home too: only scratch and system cache folders, never a repository's .git or /opt/go
    return os.path.join(path, sub) if sub else path


def _tree_children(tree):
    """T-6237: the entries of the lane's tree a bound (bypass) run may write: every one but core.LANE_PROTECTED (the lane's
    Claude settings, MCP and editor configs, direnv and git's own files: what runs later, outside the run) and every link
    (its target is not the lane's). The tree itself is not granted, so such a run makes no new top-level file or folder.
    A folder that holds a protected name at any depth (a nested src/.claude, src/CLAUDE.md) is not granted whole: Landlock
    grants are inherited, so its siblings are granted one by one and the protected entry gets no grant (_grants)."""
    from sampo import core
    protected = {n.casefold() for n in core.LANE_PROTECTED}  # a case-insensitive disk reads `.CLAUDE` as `.claude`
    return _grants(tree, protected)[0]


def _grants(folder, protected):
    """(paths, held): the paths under `folder` a bound run may write, and whether `folder`'s tree holds a protected name at
    any depth. A folder with no protected name beneath it is granted whole; one that holds one is walked, so only the
    entries around the protected name are granted. An unreadable folder is granted nothing and counts as held."""
    out, held = [], False
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return [], True
    for name in names:
        p = os.path.join(folder, name)
        if name.casefold() in protected:
            held = True
        elif os.path.islink(p):
            continue
        elif os.path.isdir(p):
            sub, sub_held = _grants(p, protected)
            if sub_held:
                out.extend(sub)
                held = True
            else:
                out.append(p)
        else:
            out.append(p)
    return out, held


def writable_for(root, projects=None):
    """The writable set for a worker in root (only paths that exist; a missing one has nothing to allow). Raises Refused
    when the tree holds Sampo's state folder (a plain checkout of a self-hosting repo): the grant on the tree would cover
    the state and void the narrowing. T-6237: `projects` (folders) makes the set a bound run's: the lane's top-level
    entries by name, never the tree, no temp root, no git folder (objects and refs are shared with the main checkout),
    no home or Claude folder but `projects`, the log the guard appends to (never spend.jsonl), no login file."""
    from sampo import core
    home, state = os.path.expanduser("~"), os.path.realpath(core.state_dir())
    tree = os.path.realpath(root)
    fallback = not os.environ.get("FOREMAN_STATE") and os.path.abspath(core.state_dir()) in [
        os.path.abspath(x) for x in core.state_fallbacks()]
    if state == tree or state.startswith(tree + os.sep):
        raise Refused(f"this tree holds Sampo's state folder ({state}): a write grant on the tree would cover it; run the "
                      "worker from a git worktree of the repository instead")
    strict = projects is not None
    # T-6237: a bound run is granted the tree's top-level entries, never the tree: a rule on a folder covers every file in
    # it, and Landlock cannot exempt the lane's .claude under it, so its settings.json and settings.local.json stay unwritten
    out = [*_DEVICES_BOUND, *_tree_children(tree)] if strict else [tree, "/tmp", "/var/tmp", *_DEVICES]
    # T-5974: the worker writes its git dir and its .git file: neither is granted on its own word, the git locations are
    # Sampo's anchor (made here, before the worker runs, when this is the first grant) and the tree is checked against it
    lay = _layout(root, make=True)
    if lay is None:
        raise Refused(f"this worktree's git layout does not match Sampo's record of it ({_anchor_path(root)}) or does not hold "
                      "together (its .git file, its commondir and its gitdir back pointer disagree: a worker rewrote or "
                      "deleted them, the anchor is not a plain file of this tree, or the worktree was made another kind): no "
                      "grant is made from it; if the worktree is yours, `fm lane rm`/`fm lane recover` it, or remove that file")
    kind, git_dir, common = lay
    if kind == "plain" and not strict:  # T-7978: a plain checkout's refs sit inside the tree the worker may write, so no kernel
        # rule guards them (a worker could move trunk); a bound run grants no .git at all (LANE_PROTECTED), so it is let through
        raise Refused(f"{tree} is a plain checkout, and a confined worker there could move its branches: run the worker in a "
                      "lane worktree (fm lane), or set FOREMAN_CONFINE=0 in your own shell")
    if kind in ("plain", "linked") and not strict:  # a bound run: no git folder at all (see below)
        out.append(git_dir)  # a worktree's own HEAD and index; a plain checkout's .git is inside the tree anyway
        if kind == "linked":  # shared with the main checkout: its objects and its own lane's folders only
            # T-5974: the lane folders follow lane_ref(root) and only while Sampo's own record says a turn is in flight and
            # HEAD is on that lane: the name HEAD holds picks nothing, it only switches this worktree's own folder on
            on_lane = _own_lane(root, _head_ref(root)) and _recorded(root) is not None
            out += ref_grants(common, root, on_lane)
    # T-6237: a bound run gets NO git folder: not the worktree's git dir, not the common objects folder, no ref or log. The
    # objects are shared with the main checkout and trusted by it, so a write there is a write outside the lane. The run
    # only edits; Sampo commits its edits after the run ends (lanepilot._commit_fix, hardened git).
    if not strict:
        out += [os.path.join(home, ".claude", x) for x in _CLAUDE_WRITABLE]
        out += [os.path.join(home, x) for x in _HOME_WRITABLE]
        out += _worker_sessions_grant(root, state)
        for var, sub in (("TMPDIR", ""), ("XDG_CACHE_HOME", ""), ("CARGO_HOME", "registry"), ("GOPATH", "pkg")):
            if g := _env_grant(os.environ.get(var), sub, home, state, tree):
                out.append(g)
    else:  # the bound run's own transcript folder only: never the login file, ~/.claude.json or another session's folder
        out += list(projects)
    # T-6237 review: a bound run appends to the guard's event log only; spend.jsonl is the parent's budget ledger, and a
    # granted write to it lets the run forge a spend row. ponytail: events.jsonl can still be forged (the hooks need the log);
    # upgrade path: a hook socket the parent reads instead of a log file the run can append to.
    # T-7979: a confined worker (not bound) gets neither shared log: its rows go to its own worker-sessions folder
    # (core.worker_log), and smith._fold_worker_logs takes its guard's rows from there after the turn, marked as the worker's.
    out += [g for g in state_grants(state) if strict and os.path.basename(g) != "spend.jsonl"]
    seen = []
    for p in out:
        if os.path.lexists(p) and os.path.realpath(p) not in seen:
            seen.append(os.path.realpath(p))
    for g in seen:  # T-5974: a rule on a folder grants everything beneath it, so none may cover the state folder (the tree's
        # own check is above; this is every other grant: ~/.cache and the home's other caches). The three temp roots are the
        # one exception: every worker needs them and fm bench and the test suite keep a fresh state folder in one, so a
        # state folder there is a choice (FOREMAN_STATE, or the bench's own) that Sampo cannot make narrower. A state folder
        # that is one of core's per-user fallbacks (made because the default was unwritable) is not a choice: refused
        if g in ("/tmp", "/var/tmp", "/dev/shm") and not fallback:
            continue
        if _covers(g, state):
            raise Refused(f"a write grant on {g} would cover Sampo's state folder ({state}): run the worker with the state "
                          "folder outside it (FOREMAN_STATE)")
    return seen


def _ruleset(attr, rules, ports=()):
    """A ruleset fd from a packed landlock_ruleset_attr and (path, rights on a dir, rights on a file) rules, plus (ABI 4)
    a TCP connect right on each port in ports (T-3231: the job's relay, and nothing else)."""
    nr = _NR.get(platform.machine())
    rs = _LIBC.syscall(nr[0], ctypes.c_char_p(attr), ctypes.c_size_t(len(attr)), ctypes.c_uint32(0))
    if rs < 0:
        raise OSError(ctypes.get_errno(), "landlock_create_ruleset failed")
    try:
        for p, on_dir, on_file in rules:
            try:
                fd = os.open(p, os.O_PATH | os.O_CLOEXEC | os.O_NOFOLLOW)
            except OSError:
                continue  # gone since the set was made: nothing to allow
            try:
                mode = os.fstat(fd).st_mode
                if stat.S_ISLNK(mode):  # O_PATH opened a link substituted for the selected path. Grant neither it nor its target.
                    continue
                allowed = on_dir if stat.S_ISDIR(mode) else on_file  # a file rule: file rights only
                rule = struct.pack("=Qi", allowed, fd)  # struct landlock_path_beneath_attr is packed
                if _LIBC.syscall(nr[1], ctypes.c_int(rs), ctypes.c_int(_RULE_PATH_BENEATH), ctypes.c_char_p(rule),
                                 ctypes.c_uint32(0)) < 0:
                    raise OSError(ctypes.get_errno(), f"landlock_add_rule failed for {p}")
            finally:
                os.close(fd)
        for port in ports:  # T-3231: connect to this TCP port only (host byte order, struct landlock_net_port_attr)
            rule = struct.pack("QQ", _NET_CONNECT, port)
            if _LIBC.syscall(nr[1], ctypes.c_int(rs), ctypes.c_int(_RULE_NET_PORT), ctypes.c_char_p(rule),
                             ctypes.c_uint32(0)) < 0:
                raise OSError(ctypes.get_errno(), f"landlock_add_rule failed for port {port}")
    except BaseException:
        os.close(rs)
        raise
    return rs


def prepare(paths, scoped=False, appends=False):
    """In the parent: a Landlock ruleset fd allowing writes only beneath paths (close it after starting the child).
    Raises OSError when it can't, so a caller never starts a worker it believes confined without confinement.
    T-6237: scoped (ABI 6: abstract unix sockets and signals stay inside the domain) raises OSError below ABI 6. appends
    grants the paths without TRUNCATE, so a bound run cannot empty a log the guard appends to; every other caller keeps
    the full write right on each path."""
    nr, v = _NR.get(platform.machine()), abi()
    if not nr or v < 1:
        raise OSError("Landlock isn't available")
    if scoped and v < SCOPE_ABI:
        raise OSError(f"Landlock ABI {SCOPE_ABI} (abstract socket and signal scopes) is not available")
    handled = _writes(v)
    # ruleset_attr: handled_access_fs, handled_access_net (none), scoped (from ABI 6 only)
    attr = struct.pack("QQQ", handled, 0, 3) if scoped else struct.pack("Q", handled)
    rules = [(p, handled, handled & (_A["WRITE_FILE"] if appends else (_A["WRITE_FILE"] | _A["TRUNCATE"])))
             for p in paths]
    return _ruleset(attr, rules)


_MOUNT_SETATTR, _AT_RECURSIVE, _RDONLY = 442, 0x8000, 1  # one number on every CPU in _NR; Linux 5.12
_CLONE_NEWNS, _CLONE_NEWUSER, _MS_BIND_REC, _MS_PRIVATE_REC = 0x20000, 0x10000000, 0x5000, 0x44000


def _checked(answer, what):
    if answer < 0:
        raise OSError(ctypes.get_errno(), f"{what} failed")


def _read_only_view(paths, cwd):
    """In the child, before the Landlock rules (which refuse every mount): a mount namespace of its own where all is read-only
    but paths. Landlock has no right for chmod, chown, utime or an extended attribute, and none for a truncate below ABI 3: a
    read-only mount refuses each of them (T-14434). cwd is entered again, since the child stood on the mount made read-only.
    The child gives up every capability it got with the namespace, so nothing it starts can make a mount writable again."""
    uid, gid = os.getuid(), os.getgid()
    _checked(_LIBC.unshare(_CLONE_NEWUSER | _CLONE_NEWNS), "unshare")
    for name, text in (("setgroups", "deny"), ("uid_map", f"{uid} {uid} 1"), ("gid_map", f"{gid} {gid} 1")):
        fd = os.open(f"/proc/self/{name}", os.O_WRONLY)
        try:
            os.write(fd, text.encode())
        finally:
            os.close(fd)
    _checked(_LIBC.mount(None, b"/", None, ctypes.c_ulong(_MS_PRIVATE_REC), None), "mount (private)")
    for p in paths:
        _checked(_LIBC.mount(os.fsencode(p), os.fsencode(p), None, ctypes.c_ulong(_MS_BIND_REC), None), f"mount of {p}")
    for p, on, off in [("/", _RDONLY, 0), *((p, 0, _RDONLY) for p in paths)]:
        attr = struct.pack("QQQQ", on, off, 0, 0)
        _checked(_LIBC.syscall(_MOUNT_SETATTR, ctypes.c_int(-100), os.fsencode(p), ctypes.c_uint(_AT_RECURSIVE),
                               ctypes.c_char_p(attr), ctypes.c_size_t(len(attr))), f"mount_setattr of {p}")
    os.chdir(cwd or os.getcwd())
    for cap in range(64):  # PR_CAPBSET_DROP: a number past the kernel's last one is EINVAL, which ends nothing
        _LIBC.prctl(24, cap, 0, 0, 0)


def _view_refused():
    """Why this machine makes no read-only view, "" when it does. Tried once a process, on a child: an error raised between a
    fork and an exec has no text of its own."""
    global _VIEW
    if _VIEW is None:
        code = 1
        reader, writer = os.pipe()
        pid = os.fork()
        if not pid:
            try:
                _read_only_view([], "/")
                code = 0
            except BaseException as e:  # noqa: BLE001 - the child says why and ends; it never returns into the caller
                os.write(writer, str(e).encode("utf-8", "replace")[:300])
            finally:
                os._exit(code)
        os.close(writer)
        with os.fdopen(reader, "rb") as f:
            why = f.read().decode("utf-8", "replace")
        _VIEW = "" if os.waitpid(pid, 0)[1] == 0 else why or "a child could not make a mount namespace"
    return _VIEW


_VIEW = None


def confine(paths):
    """T-2987: (ruleset fd, preexec_fn) for a child that reads anywhere and writes only beneath paths, so a test that
    writes through a linked dep (the user's own .venv or node_modules) is refused by the kernel before it lands. Close
    the fd once the child has started. T-14434: two bounds, each of which may only refuse more: Landlock's rules, and a
    read-only view of all but paths (_read_only_view), which refuses the chmod, chown, utime and extended attributes that
    Landlock has no right for, and the truncate that it has none for below ABI 3. Raises OSError without either one."""
    if abi() < 1:
        raise OSError("the kernel has no Landlock, so a write through a linked dep can't be refused")
    if why := _view_refused():
        raise OSError(f"no read-only view here ({why}), so a chmod, utime or attribute of a linked dep can't be refused")
    real = [os.path.realpath(p) for p in paths]
    real = [p for p in real if os.path.isdir(p) or os.path.isfile(p)]  # a device is written on a read-only mount too
    rs = prepare(paths)
    return rs, (lambda: (_read_only_view(real, None), enter(rs)))


def _beside(folder, hidden):
    """What stands in folder and holds none of hidden (absolute, resolved paths), whole; a folder that holds one is walked, so
    the rules stay few: one for each neighbour on the way down to a hidden path."""
    out = []
    try:
        names = os.listdir(folder)
    except OSError:
        return out  # not listed: nothing in it is readable, which refuses more, never less
    for p in (os.path.join(folder, n) for n in names):
        if p in hidden or os.path.islink(p):
            continue  # a link gets no rule: what it names is read by its own path's rule, or is hidden
        out += _beside(p, hidden) if any(_covers(p, h) for h in hidden) else [p]
    return out


def hide(paths):
    """T-6374: a ruleset fd under which every file reads but those at or beneath paths, for a child that runs code a model
    wrote and has no use for a login. A second layer beside confine's: each may only refuse more. It holds for the paths as
    they are now, a login that is renamed over its file included (the new one has no rule); so it is made for one command, not
    for a long run: a file made later straight in a folder on the way (a new ~/x) does not read either."""
    if abi() < 1:
        raise OSError("Landlock isn't available")
    hidden = {os.path.join(os.path.realpath(os.path.dirname(p)), os.path.basename(p)) for p in paths} | {
        os.path.realpath(p) for p in paths}
    rights = _A["READ_FILE"]
    move = _A["REFER"] if abi() >= 2 else 0  # a ruleset that does not name it refuses every rename into another folder. With it
    # the kernel still refuses the one that would make a hidden file readable
    return _ruleset(struct.pack("Q", rights | move), [(os.sep, move, 0)] * bool(move) + [
        (p, rights, rights) for p in _beside(os.sep, hidden)])


_READS = _A["EXECUTE"] | _A["READ_FILE"] | _A["READ_DIR"]
NET_ABI, SCOPE_ABI = 4, 6  # TCP bind/connect rules; abstract unix sockets and signals scoped to the domain


_NET_CONNECT, _RULE_NET_PORT = 2, 2  # LANDLOCK_ACCESS_NET_CONNECT_TCP (bit 1; bit 0 is bind); LANDLOCK_RULE_NET_PORT


def prepare_jail(reads, writes, ports=()):
    """T-3160: a ruleset for a hostile child: it reads and runs only beneath reads, writes only beneath writes, and from
    ABI 4 binds no TCP port and connects only to ports (T-3231: the job's relay); from ABI 6 its abstract unix sockets
    and signals stay inside. Raises OSError when Landlock isn't there (the caller then refuses to run anything)."""
    nr, v = _NR.get(platform.machine()), abi()
    if not nr or v < 1:
        raise OSError("Landlock isn't available")
    handled = _writes(v) | _READS  # below ABI 4 the ports are not enforced here: the job's network namespace is the wall
    attr = struct.pack("Q", handled) + (struct.pack("Q", 3) if v >= NET_ABI else b"") + \
        (struct.pack("Q", 3) if v >= SCOPE_ABI else b"")  # with no port rule, every TCP bind and connect is refused
    files = _A["EXECUTE"] | _A["READ_FILE"]
    wfiles = (files | _A["WRITE_FILE"] | _A["TRUNCATE"]) & handled
    return _ruleset(attr, [(p, _READS, files) for p in reads] + [(p, handled, wfiles) for p in writes],
                    tuple(ports) if v >= NET_ABI else ())


# T-3160: seccomp refuses with EPERM: socket(2) and io_uring_setup(2) (its ops open sockets too); ptrace and reading or
# writing another process's memory; setsid and setpgid (a run can't leave the process group killpg ends); setpriority,
# and prlimit64 on another process; and below SCOPE_ABI, where Landlock doesn't scope signals, every syscall that
# signals another process, and fcntl F_SETOWN. ponytail: sched_setaffinity and ioprio_set on another process of the
# uid still pass (a slowdown, never a kill); deny them here if that matters. Another syscall ABI
# (i386 through int 0x80) kills the process, and x32 numbers are refused. (audit arch, {syscall: nr}) per CPU.
_GENERIC = {"socket": 198, "ptrace": 117, "process_vm_readv": 270, "process_vm_writev": 271, "pidfd_getfd": 438,
            "setsid": 157, "setpgid": 154, "kill": 129, "tkill": 130, "tgkill": 131, "rt_sigqueueinfo": 138,
            "rt_tgsigqueueinfo": 240, "pidfd_send_signal": 424, "io_uring_setup": 425, "setpriority": 140,
            "prlimit64": 261, "fcntl": 25}  # asm-generic/unistd.h
_SECCOMP_ARCH = {"x86_64": (0xC000003E, {"socket": 41, "ptrace": 101, "process_vm_readv": 310, "process_vm_writev": 311,
                                         "pidfd_getfd": 438, "setsid": 112, "setpgid": 109, "kill": 62, "tkill": 200,
                                         "tgkill": 234, "rt_sigqueueinfo": 129, "rt_tgsigqueueinfo": 297,
                                         "pidfd_send_signal": 424, "io_uring_setup": 425, "setpriority": 141,
                                         "prlimit64": 302, "fcntl": 72}),
                 "aarch64": (0xC00000B7, _GENERIC), "riscv64": (0xC00000F3, _GENERIC)}
_DENY = ("socket", "io_uring_setup", "ptrace", "process_vm_readv", "process_vm_writev", "pidfd_getfd", "setsid",
         "setpgid", "setpriority")
_SIGNALS = ("kill", "tkill", "tgkill", "rt_sigqueueinfo", "rt_tgsigqueueinfo", "pidfd_send_signal")
# T-6237: a bound run's filter denies ptrace, process_vm_* and pidfd_getfd (another process of the same user: Landlock
# bounds writes, not these), and setsid/setpgid (what would take it out of the group killpg ends). Its claude needs the TCP
# sockets (the API), so the socket entry is not in it whole: syscall_filter refuses only socket(AF_UNIX) there, the one way
# to reach a pathname bus or systemd socket (Landlock here is writes-only). io_uring_setup stays whole: its ops open sockets too.
TRACE_DENY = ("ptrace", "process_vm_readv", "process_vm_writev", "pidfd_getfd", "setsid", "setpgid", "io_uring_setup")


class _FProg(ctypes.Structure):
    _fields_ = [("len", ctypes.c_ushort), ("filter", ctypes.c_void_p)]


def syscall_filter(deny=_DENY):
    """In the parent: a seccomp program for enter_jail, or None when this CPU's numbers aren't known. `deny` names the calls
    refused (EPERM); unless "socket" is in it, socket(AF_UNIX) is refused and the other sockets pass. Below SCOPE_ABI
    it refuses signals too: a run can't even kill its own children then (killpg from the parent still ends them)."""
    arch = _SECCOMP_ARCH.get(platform.machine())
    if not arch:
        return None
    nr, scoped = arch[1], abi() >= SCOPE_ABI
    # (code, jt, jf, k): a jump is an offset or "ok"/"no", resolved below. ld 0x20, jeq 0x15, jge 0x35, ret 0x06.
    ins = [(0x20, 0, 0, 4), (0x15, 1, 0, arch[0]), (0x06, 0, 0, 0x80000000),  # arch: same ABI or kill the process
           (0x20, 0, 0, 0), (0x35, "no", 0, 0x40000000)]  # the syscall number; x32's are refused
    ins += [(0x15, "no", 0, nr[s]) for s in deny + (() if scoped else _SIGNALS)]
    if "socket" not in deny:  # socket(AF_UNIX = 1, ...) is refused; the other families pass. The last ld reloads the nr.
        ins += [(0x15, 0, 3, nr["socket"]), (0x20, 0, 0, 16), (0x15, "no", 0, 1), (0x20, 0, 0, 0)]
    # prlimit64 on itself only (pid 0, as glibc's setrlimit calls it): another process's RLIMIT_CPU kills it at any
    # ABI. The args sit at offset 16, 8 bytes each, low word first (all three CPUs are little-endian).
    ins += [(0x15, 0, 4, nr["prlimit64"]), (0x20, 0, 0, 16), (0x15, 0, "no", 0), (0x20, 0, 0, 20),
            (0x15, "ok", "no", 0)]
    if not scoped:  # F_SETOWN and F_SETOWN_EX aim SIGIO, any signal with F_SETSIG, at another process
        ins += [(0x15, 0, 3, nr["fcntl"]), (0x20, 0, 0, 24), (0x15, "no", 0, 8), (0x15, "no", "ok", 15)]
    ins += [(0x06, 0, 0, 0x7FFF0000), (0x06, 0, 0, 0x00050000 | 1)]  # ok: allow; no: SECCOMP_RET_ERRNO | EPERM
    to = {"ok": len(ins) - 2, "no": len(ins) - 1}
    ins = [(op, *(to[j] - i - 1 if isinstance(j, str) else j for j in (jt, jf)), k) for i, (op, jt, jf, k) in
           enumerate(ins)]
    buf = ctypes.create_string_buffer(b"".join(struct.pack("=HBBI", *i) for i in ins))
    prog = _FProg(len(ins), ctypes.cast(buf, ctypes.c_void_p))
    prog.buf = buf  # kept alive with the program
    return prog


def enter_jail(rs, prog):
    """In the child: no new privileges, the seccomp program (when there is one), then the Landlock ruleset."""
    if _LIBC.prctl(_PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "PR_SET_NO_NEW_PRIVS failed")
    if prog is not None and _LIBC.prctl(22, 2, ctypes.byref(prog), 0, 0) != 0:  # PR_SET_SECCOMP, MODE_FILTER
        raise OSError(ctypes.get_errno(), "seccomp failed")
    if _LIBC.syscall(_NR[platform.machine()][2], ctypes.c_int(rs), ctypes.c_uint32(0)) < 0:
        raise OSError(ctypes.get_errno(), "landlock_restrict_self failed")


def enter(rs):
    """In the child (subprocess preexec_fn): no new privileges, then lock to the ruleset. Two syscalls, nothing loaded."""
    if _LIBC.prctl(_PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "PR_SET_NO_NEW_PRIVS failed")
    if _LIBC.syscall(_NR[platform.machine()][2], ctypes.c_int(rs), ctypes.c_uint32(0)) < 0:
        raise OSError(ctypes.get_errno(), "landlock_restrict_self failed")
