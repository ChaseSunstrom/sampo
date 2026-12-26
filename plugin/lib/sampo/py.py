"""fmpy (T-0368): fm and every hook start with `env python3`; when that one is below Sampo's floor (JARVIS: 3.11.2,
where argparse drops `fm task evidence ID --step N CMD RESULT`), re-run under a supported interpreter found on this
machine. The first old-Python call searches once and saves the answer in state/python ("none" when there is none);
`fm doctor` searches again. Standard library only, and syntax old interpreters still parse."""
import os
import sys

NAMES = ("python3.14", "python3.13", "python3.12")


def ok(v):
    """3.12.7+, but not 3.13.0 (T-0319: argparse before 3.12.7 and in 3.13.0 drops trailing positionals)."""
    return tuple(v[:3]) >= (3, 12, 7) and tuple(v[:3]) != (3, 13, 0)


def _home():
    home = os.environ.get("SAMPO_HOME") or os.environ.get("FOREMAN_HOME")  # before core's mirror
    if not home:  # T-5060: core.foreman_home's rule (test_home_slug pins them equal)
        base = os.path.join(os.path.expanduser("~"), ".claude")
        new, old = os.path.join(base, "sampo"), os.path.join(base, "foreman")
        home = new if os.path.isdir(new) and (os.path.islink(old) or not os.path.isdir(old)) else old
    return home


def saved_path():
    return os.path.join(_home(), "state", "python")


# T-7045: the control pin. Pipeline verbs run the code of a promoted commit (state/control/<sha>/plugin) instead of the
# live checkout's HEAD. The pin file is the only thing a pipeline verb reads here: no git call on the hook path.
CONTROL_VERBS = ("lane", "run", "ship", "serve", "train", "pilot", "verify")  # the hook is plugin/hooks/hook, not a verb
_pin_notice_pid = None


def _verb(argv):
    """The first word that is not a global option: -p/--project take a value (`sampo -p SLUG run` is run)."""
    i = 1
    while i < len(argv):
        t = argv[i]
        if t in ("-p", "--project"):
            i += 2
        elif t.startswith("-"):
            i += 1
        else:
            return t
    return None


def state_root():
    """FOREMAN_STATE, else <home>/state: core.state_dir's first rule (the sandbox fallback is not followed here)."""
    s = os.environ.get("FOREMAN_STATE")
    return os.path.abspath(os.path.expanduser(s)) if s else os.path.join(_home(), "state")


def is_commit(s):
    """A full object name: 40 (sha1) or 64 (sha256) lowercase hex digits."""
    return isinstance(s, str) and len(s) in (40, 64) and all(c in "0123456789abcdef" for c in s)


def control_pin_record(state=None, *, with_move=False):
    """{"sha", "previous"} from the pin file, or None: none, unreadable, not ours, group/world-writable, or not a commit."""
    import json
    import stat
    path = os.path.join(state or state_root(), "control", "pin")
    try:
        st = os.lstat(path)
        if not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o022:
            return None
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
    except (OSError, ValueError, AttributeError):
        return None
    if not isinstance(rec, dict) or not is_commit(rec.get("sha")):
        return None
    prev = rec.get("previous")
    pin = {"sha": rec["sha"], "previous": prev if is_commit(prev) else None}
    if with_move and "move" in rec:  # T-9874: only the ledger reader needs the recovery fields
        if prev is not None and not is_commit(prev):
            return None
        pin["move"] = rec["move"]
    return pin


def control_pin_sha():
    rec = control_pin_record()
    return rec["sha"] if rec else None


def _trusted_file(path):
    import stat
    try:
        st = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid() and not st.st_mode & 0o022


def trusted_exec_tree(plugin):
    """Check the export from control/ down to both import roots. No git, no link traversal,
    no skipping an unreadable subtree. Never clean up or change permissions during validation."""
    import stat
    uid = os.getuid()

    def owned(st):
        return st.st_uid == uid and not st.st_mode & 0o022

    try:
        export = os.path.dirname(plugin)
        todo = [os.path.join(plugin, name) for name in ("bin", "lib")]
        for directory in [os.path.dirname(export), export, plugin, *todo]:
            st = os.lstat(directory)
            if not owned(st) or not stat.S_ISDIR(st.st_mode):
                return False
        while todo:
            with os.scandir(todo.pop()) as entries:
                for entry in entries:
                    st = entry.stat(follow_symlinks=False)
                    if not owned(st):
                        return False
                    if stat.S_ISDIR(st.st_mode):
                        todo.append(entry.path)
                    elif not stat.S_ISREG(st.st_mode):
                        return False
    except OSError:
        return False
    return True


def control_reexec(me, argv):
    """T-7045: a pipeline verb (CONTROL_VERBS) run while a pin exists execs the pinned tree's bin of the same name. The
    verb is the first word after the global options (`sampo -p SLUG run`). Editing verbs and a missing pin run HEAD as
    before. A lane's own bin (its repo's `.git` is a file: a linked worktree) keeps its lane's code: lane_reexec already
    handed over to it, and the pin never applies there. Any other bin (the main checkout, a copy, the plugin cache) takes
    the pin, env-independent, so a child that inherited SAMPO_LANE_CHILD still gets it. Once: the pinned bin itself is
    `me`, so it does not hand over again. Checks the pin file and exported code without git. Never raises: any doubt runs HEAD, and the
    reason is printed when the pin could not be used."""
    global _pin_notice_pid
    try:
        me = os.path.realpath(me)
        if os.path.isfile(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(me))), ".git")):
            return  # a lane worktree's bin
        if _verb(argv) not in CONTROL_VERBS:
            return
        sha = control_pin_sha()
        if not sha:
            return
        # T-13242 review 5: the fence's exempt run never follows a pin (they live in state). Both names: this runs before core's
        # mirror_env (bin/sampo calls control_reexec first), so the fence's SAMPO_FENCE_EXEMPT is still the name set (T-12772)
        if _fence_exempt() or _fence_first(me):
            if _pin_notice_pid != os.getpid():
                _pin_notice_pid = os.getpid()
                print("sampo: the write fence's exempt run does not follow a control pin. Only this checkout's HEAD runs.",
                      file=sys.stderr)
            return
        # resolve once: the trust test and the exec both take this path, so a symlink can't be checked as one file and run as another
        plugin = os.path.join(os.path.realpath(state_root()), "control", sha, "plugin")
        target = os.path.realpath(os.path.join(plugin, "bin", os.path.basename(me)))
        if me == target:
            return
        if not _trusted_file(target) or not trusted_exec_tree(plugin):
            print("sampo: the pinned build %s is missing or not trusted here; running this checkout's HEAD. Fix: sampo control promote HEAD"
                  % sha, file=sys.stderr)
            return
        os.execv(sys.executable, [sys.executable, "-B", target] + list(argv[1:]))
    except Exception as e:  # fail open: this checkout's own code runs, and says why
        print(f"sampo: the control pin could not be used ({type(e).__name__}: {e}); running this checkout's HEAD",
              file=sys.stderr)
        return


def _read():
    """The saved answer: a path, "none", or None when there is no trustworthy file. It picks the interpreter the
    guard runs on, so a file someone else owns or can write is ignored."""
    path = saved_path()
    try:
        st = os.lstat(path)
        if not os.path.isfile(path) or os.path.islink(path) or st.st_uid != os.getuid() or st.st_mode & 0o022:
            return None
        with open(path, encoding="utf-8") as f:
            return f.read().strip() or None
    except OSError:
        return None


def find(names=NAMES, uv="python3.1[2-9]"):
    """A supported interpreter on this machine, or None: versioned names on PATH and in ~/.local/bin, then uv's.
    names, uv: only these (T-1805: fm check --python 3.12 passes ("python3.12",), "python3.12")."""
    import glob  # T-2023: only a search, rare, pays for these
    import subprocess
    # only absolute PATH entries: a relative one (or "") names the caller's cwd, a cloned repo's bin/ that a background
    # probe must not run (T-6343). A user whose PATH holds a relative dir loses that interpreter here: a decision
    dirs = [d for d in os.environ.get("PATH", "").split(os.pathsep) if os.path.isabs(d)]
    dirs.append(os.path.join(os.path.expanduser("~"), ".local", "bin"))
    cands = [os.path.join(d, n) for n in names for d in dirs]
    cands += sorted(glob.glob(os.path.join(os.path.expanduser("~"), ".local", "share", "uv", "python",
                                           "cpython-3.1[2-9]*", "bin", uv)), reverse=True)
    # T-7315: a pyenv shim run from / (the probe's cwd) resolves the global version, not the one it names: its own versions
    cands += sorted(glob.glob(os.path.join(os.path.expanduser("~"), ".pyenv", "versions", "3.1[2-9]*", "bin",
                                           "python3.1[2-9]")), reverse=True)
    seen = set()
    for exe in cands:
        real = os.path.realpath(exe)
        if real in seen or not os.access(exe, os.X_OK):
            continue
        seen.add(real)
        try:
            out = subprocess.run([exe, "-I", "-c", "import sys; print(*sys.version_info[:3])"], capture_output=True,
                                 text=True, timeout=10, cwd=os.sep).stdout.split()
            if ok(tuple(int(x) for x in out)):
                return exe
        except (OSError, ValueError, subprocess.SubprocessError):
            continue
    return None


def _save(answer):
    path = saved_path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = f"{path}.{os.getpid()}"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o644)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(answer + "\n")
        os.replace(tmp, path)
    except OSError:
        pass


def refresh():
    """Search again and save the answer (fm doctor): the interpreter, or None."""
    exe = find()
    _save(exe or "none")
    return exe


def target(v):
    """The interpreter to re-run under, or None: only below the floor, and never the one already running."""
    if ok(v) or os.environ.get("FOREMAN_PY_CHILD"):  # the child it started never starts another
        return None
    exe = _read()
    if exe is None and not os.path.lexists(saved_path()):
        exe = refresh() or "none"
    if not exe or exe == "none" or not os.access(exe, os.X_OK):
        return None
    return None if os.path.realpath(exe) == os.path.realpath(sys.executable) else exe


def _git(root, *args):
    """git's stdout (bytes) in root, or None on any failure; GIT_* variables ignored."""
    import subprocess
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        r = subprocess.run(["git", "-C", root, *args], capture_output=True, timeout=20, env=env)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def config_list(root, *flags, timeout, most, env=None, given=(), match=""):
    """The bytes of `git config -z --list FLAGS`, or None when they can't be had whole: core.config_list says it all, and is what callers
    use. It stands here because heal needs it before any other module of Sampo's can be trusted: this file imports none of them."""
    import select
    import subprocess
    import time
    if env is None:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    deadline, got = time.monotonic() + timeout, bytearray()
    try:
        proc = subprocess.Popen(["git", "-C", root, *given, "config", "-z", *flags, *(("--get-regexp", match) if match else ("--list",))],
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)
    except (OSError, subprocess.SubprocessError):
        return None
    try:
        poller = select.poll()
        poller.register(proc.stdout.fileno(), select.POLLIN)
        while True:
            left = deadline - time.monotonic()
            if left <= 0 or len(got) > most:
                return None
            if poller.poll(left * 1000):
                chunk = os.read(proc.stdout.fileno(), 1 << 16)
                if not chunk:
                    break
                got += chunk
        code = proc.wait(timeout=max(deadline - time.monotonic(), 0.001))
        if code and not (match and code == 1 and not got):  # git's 1: no such key
            return None
    except (OSError, subprocess.SubprocessError):
        return None
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        proc.stdout.close()
    return bytes(got)


def _worktree_clean(root):
    """A read-only fast negative for heal. Never run content filters or external filesystem monitors.
    Git skips some entries regardless of their actual size. Any such flag or unknown result needs a real scan."""
    keys = config_list(root, "--name-only", timeout=20, most=16 << 20)
    if keys is None or any(k.startswith((b"filter.", b"core.fsmonitor")) for k in keys.lower().split(b"\0")):
        return False
    flags = _git(root, "ls-files", "-v", "-z")
    # Count literal record boundaries in bytes. No Python object per path on the first start after a reboot.
    # Require a complete listing with only ordinary cached entries. A truncated or skipped row needs a scan.
    if not flags or not flags.startswith(b"H ") or not flags.endswith(b"\0") or flags.count(b"\0H ") + 1 != flags.count(b"\0"):
        return False
    return _git(root, "-c", "core.fsmonitor=false", "-c", "core.ignoreStat=false", "-c", "core.trustctime=true",
                "-c", "core.checkStat=default", "diff-files", "--quiet", "--no-ext-diff", "--no-textconv",
                "--ignore-submodules=all", "--") == b""


def heal(root, dry=False):
    """T-3727: a crash right after git wrote files leaves some empty on disk (ext4 drops data no fsync forced) while
    its commits stay whole. Restore from HEAD every tracked file that is empty here, staged as HEAD has it and
    non-empty in HEAD: nothing is lost, as the file holds nothing. A file emptied on purpose is staged (or empty in
    HEAD too) and stays. Only a repo's top folder. Returns (restored paths, paths git could not give back); dry: the
    paths it would restore, writing nothing. T-3830: it returns nothing while .git has an index.lock (a checkout or
    merge is writing), so an empty file in transit is not replaced.
    ponytail: a file emptied on purpose and left unstaged looks like crash damage; it is refilled from HEAD (a
    `git checkout` does the same). Content filters (autocrlf) are not applied to the blob written back."""
    import stat
    root = os.path.realpath(root)
    # Resolve the root and checkout-specific index together. Match the full root even if it contains LF.
    prefix = os.fsencode(root) + b"\n"
    paths = _git(root, "rev-parse", "--show-toplevel", "--git-path", "index")
    if not paths or not paths.startswith(prefix) or not paths.endswith(b"\n"):
        return [], []
    relative = paths[len(prefix):-1]
    if not relative:
        return [], []
    index = os.path.join(root, os.fsdecode(relative))

    def stamp(path):
        try:
            st = os.lstat(path)
            return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns
        except OSError:
            return None

    before = stamp(index)
    if before is None or os.path.lexists(index + ".lock"):
        return [], []
    if _worktree_clean(root) and stamp(index) == before and not os.path.lexists(index + ".lock"):
        return [], []
    staged = _git(root, "ls-files", "-s", "-z")
    if not staged:
        return [], []

    # Check actual sizes even on assume-unchanged, skip-worktree and racy index entries.
    # A cached Git clean verdict can miss precisely the crash damage we need to find.
    prefix = os.fsencode(os.path.join(root, ""))
    empty = (b"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",  # git hash-object of zero bytes, SHA-1 and SHA-256
             b"473a0f4c3be8a93681a267e3b1e9a7dcda1185436fe141f7749120a303721813")
    healed, failed = [], []
    # A sparse checkout may keep .sampo/ but omit .sampo/tasks/ and .sampo/archive/.
    # Remember only a directory proved absent in this pass. An index flag is not enough.
    absent = checked = None
    for rec in staged.split(b"\0"):
        meta, _, path = rec.partition(b"\t")
        if not path or (absent and path.startswith(absent)):
            continue
        try:
            st = os.lstat(prefix + path)
        except FileNotFoundError:
            folder, slash, _ = path.rpartition(b"/")
            if slash and folder != checked:
                checked = folder
                end = path.find(b"/")
                while end >= 0:
                    try:
                        os.lstat(prefix + path[:end])
                    except FileNotFoundError:
                        absent = path[:end + 1]
                        break
                    except OSError:
                        break
                    end = path.find(b"/", end + 1)
            continue
        except OSError:
            continue  # missing is a deletion, the user's to judge
        if st.st_size or not stat.S_ISREG(st.st_mode):
            continue
        bits = meta.split()
        if len(bits) != 3 or bits[2] != b"0" or bits[0] not in (b"100644", b"100755") or bits[1] in empty:
            continue
        rel = os.fsdecode(path)
        full = os.path.join(root, rel)
        if os.path.realpath(full) != full:
            continue
        if os.path.commonpath([os.path.realpath(root), os.path.realpath(full)]) != os.path.realpath(root):
            continue  # T-14165: an index path that leaves the repo (absolute or '..') is never read or replaced
        original = st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns

        def unchanged():
            return (_git(root, "--literal-pathspecs", "ls-tree", "-z", "HEAD", "--", rel)
                    == bits[0] + b" blob " + bits[1] + b"\t" + path + b"\0"
                    and stamp(index) == before and not os.path.lexists(index + ".lock")
                    and os.path.realpath(full) == full and stamp(full) == original)

        if not unchanged():
            continue
        blob = _git(root, "cat-file", "-s" if dry else "blob", os.fsdecode(bits[1]))
        if not blob:
            failed.append(rel)
            continue
        if dry:
            if blob.strip() != b"0" and unchanged():
                healed.append(rel)
            continue
        import tempfile
        tmp = None
        try:
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(full), suffix=".heal.tmp")
            with os.fdopen(fd, "wb") as f:
                f.write(blob)
                f.flush()
                os.fsync(f.fileno())
            os.chmod(tmp, 0o755 if bits[0] == b"100755" else 0o644)
            if unchanged():
                os.replace(tmp, full)
                tmp = None
                healed.append(rel)
        except OSError:
            failed.append(rel)
        finally:
            if tmp:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
    return healed, failed


FSYNC = "objects,reference,index"


def fsync_ok(root):
    """Whether root's own git config makes git fsync loose objects, refs and the index (core.fsync)."""
    got = (_git(root, "config", "--local", "--get", "core.fsync") or b"").decode("utf-8", "replace")
    parts = {p.strip() for p in got.replace(" ", "").split(",") if p.strip()}
    for alias, more in (("objects", ("loose-object", "pack")), ("committed", ("loose-object", "pack", "reference")),
                        ("added", ("loose-object", "pack", "reference", "index")),
                        ("all", ("loose-object", "pack", "reference", "index"))):
        if alias in parts:
            parts |= set(more)
    return {"loose-object", "reference", "index"} <= parts


def ensure_fsync(root):
    """Set core.fsync so a crash can't leave empty objects, refs or index. True when it changed something; False
    when already right or root is no repo."""
    if fsync_ok(root) or _git(root, "rev-parse", "--git-dir") is None:
        return False
    return _git(root, "config", "--local", "core.fsync", FSYNC) is not None


def empty_modules(plugin):
    """Sampo's own .py files that are empty on disk (an empty __init__.py is normal): the ones whose emptiness
    breaks an import. [paths]"""
    out = []
    for sub in ("lib", os.path.join("lib", "sampo")):
        try:
            for e in os.scandir(os.path.join(plugin, sub)):
                if e.name.endswith(".py") and e.name != "__init__.py" and e.is_file() and e.stat().st_size == 0:
                    out.append(e.path)
        except OSError:
            pass
    return sorted(out)


def crash_heal(plugin, err=None):
    """bin/sampo, before it imports anything of Sampo's: if a module is empty, restore it (and any other empty tracked
    file) from HEAD and say so; the paths still empty come back, with the one fix said on err. []: nothing wrong."""
    err = err or sys.stderr
    if not empty_modules(plugin):
        return []
    root = os.path.dirname(plugin)
    healed, _ = heal(root)
    if healed:
        print("sampo: restored from git HEAD (a crash emptied them): " + ", ".join(healed), file=err)
    left = empty_modules(plugin)
    for path in left:
        rel = os.path.relpath(path, root)
        print("sampo: %s is empty on disk and git has no content for it. Fix: git -C %s checkout HEAD -- %s"
              % (rel, root, rel), file=err)
    return left


def lane_cli(root, cli_file):
    """T-14450: report the CLI module orchestrating checks on this tree. Never authorize execution here.
    A child marker can deliberately keep the trunk CLI (T-4410). The files and the CLI can be different."""
    import stat

    def line(path):
        # A foreign .git file can point anywhere. Never follow a link or block on a pipe for a notice.
        def opener(name, flags):
            return os.open(name, flags | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
        with open(path, encoding="utf-8", opener=opener) as f:
            return f.readline(4096).strip() if stat.S_ISREG(os.fstat(f.fileno()).st_mode) else ""

    try:
        lane = os.path.realpath(root)
        link = os.path.join(lane, ".git")
        if not os.path.isfile(link):
            return
        entry = line(link)
        if not entry.startswith("gitdir:"):
            return
        gd = os.path.realpath(os.path.join(lane, entry[7:].strip()))
        registry = os.path.dirname(gd)
        common = os.path.dirname(registry)
        if os.path.basename(registry) != "worktrees" or os.path.basename(common) != ".git":
            return
        back = line(os.path.join(gd, "gitdir"))
        if not back or os.path.realpath(os.path.join(gd, back)) != link:
            return
        # Resolve the loaded file only. A lane's lib linked back to main is still trunk code.
        loaded = os.path.realpath(cli_file)
        rel = os.path.join("plugin", "lib", "sampo", "cli.py")
        main = os.path.join(os.path.dirname(common), rel)
        if loaded == os.path.join(lane, rel):
            return "lane plugin"
        if loaded == main:
            return "trunk plugin fallback"
        if os.path.isfile(main):  # a cached or copied Sampo checking itself, not another project's worktree
            return "installed plugin fallback"
    except (OSError, ValueError):
        return


_LANE_CHILD = ("SAMPO_LANE_CHILD", "FOREMAN_LANE_CHILD")
_EVIDENCE_CHILD = "evidence:"


def _lane_markers():
    return {k: os.environ[k] for k in _LANE_CHILD if os.environ.get(k)}


def _fence_exempt():
    """T-14385: SAMPO_FENCE_EXEMPT wins when it is set, even empty (mirror_env writes that value over FOREMAN_FENCE_EXEMPT,
    so the reads before and after mirror_env agree); FOREMAN_FENCE_EXEMPT counts only when SAMPO_FENCE_EXEMPT is unset."""
    return os.environ["SAMPO_FENCE_EXEMPT"] if "SAMPO_FENCE_EXEMPT" in os.environ else os.environ.get("FOREMAN_FENCE_EXEMPT")


def _fence_first(me):
    """T-14716: whether the write fence's folder beside this bin is first on PATH. Then the hook read the whole line as plain calls of
    the CLI and the fence let it keep the caller's environment (fence/cli). It started this file and no other copy, so the run is
    never handed over: a lane's own code would write the state that the fence keeps from it."""
    first = os.environ.get("PATH", "").split(os.pathsep)[0]
    fence = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(me))), "fence")
    return bool(first) and os.path.realpath(first) == os.path.realpath(fence)


def lane_evidence_env(root, cli_file):
    """T-14787: a fresh evidence command can ask the installed bin to hand back to this same lane once.
    Keep the marker truthy for worker restrictions. Trunk checks and unrelated projects keep their defaults."""
    markers = _lane_markers()
    if not root or set(markers.values()) != {"1"} or _fence_exempt():
        return None
    lane = os.path.realpath(root)
    if os.path.realpath(cli_file) != os.path.join(lane, "plugin", "lib", "sampo", "cli.py") or not os.path.isfile(
            os.path.join(lane, ".git")):
        return None
    # Mirror run_command's default environment. Only the subprocess receives the one-use value.
    return {k: _EVIDENCE_CHILD + lane if k in markers else v
            for k, v in os.environ.items() if k != "FOREMAN_SKIP_TESTS"}


def lane_reexec(me):
    """T-2843: run from inside a lane (a git worktree of this checkout), the main install's fm hands over to the lane's own
    plugin/bin/<same name>, so PLUGIN_ROOT is the lane (fm lib check lints its cards; writes land in it). Once (SAMPO_LANE_CHILD).
    No git call: the nearest `.git` above the cwd must be a file naming a worktrees/<x> folder of the .git dir beside this bin
    whose own `gitdir` file names that .git file back, and the lane, that file and the bin must be ours and not group/world-writable."""
    try:
        if _fence_first(me):
            return
        markers = _lane_markers()
        if markers:
            if _fence_exempt() or not all(v.startswith(_EVIDENCE_CHILD) for v in markers.values()):
                return
            # Consume before any checkout lookup or exec. The marker never supplies a path to open.
            for name in markers:
                os.environ[name] = "1"
        me = os.path.realpath(me)
        git = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(me))), ".git")
        if not os.path.isdir(git):  # not the main checkout (a copy, a lane itself, the plugin cache)
            return
        d = os.path.realpath(os.getcwd())
        while not os.path.exists(os.path.join(d, ".git")):
            if os.path.dirname(d) == d:
                return
            d = os.path.dirname(d)
        if markers and set(markers.values()) != {_EVIDENCE_CHILD + d}:
            return  # the evidence changed directories into another checkout
        link = os.path.join(d, ".git")
        if not os.path.isfile(link):
            return
        with open(link, encoding="utf-8") as f:
            line = f.readline(4096)
        if not line.startswith("gitdir:"):
            return
        # The folder's own text proves nothing (a tarball can say anything): the main repo's registry, which git writes
        # when it makes the worktree, must point back at this very .git file.
        gd = os.path.realpath(os.path.join(d, line[7:].strip()))
        if os.path.dirname(gd) != os.path.join(os.path.realpath(git), "worktrees") or not os.path.isdir(gd):
            return
        with open(os.path.join(gd, "gitdir"), encoding="utf-8") as f:
            back = f.readline(4096).strip()
        cand = os.path.realpath(os.path.join(d, "plugin", "bin", os.path.basename(me)))  # resolved once: checked and exec'd alike
        if not back or os.path.realpath(os.path.join(gd, back)) != os.path.realpath(link) or not os.path.isfile(cand) \
                or os.path.realpath(cand) == me:
            return
        for p in (d, link, cand):  # ours alone: nobody else can swap what we are about to run
            st = os.stat(p)
            if st.st_uid != os.getuid() or st.st_mode & 0o022:
                return
        os.environ["SAMPO_LANE_CHILD"] = "1"
        sys.stderr.write("sampo: running the lane's own plugin at %s\n" % d)
        sys.stderr.flush()
        os.execv(sys.executable, [sys.executable, cand] + sys.argv[1:])
    except Exception:  # fail closed: any doubt runs the main install as before
        return


def reexec():
    """Call first in an entry point, before stdin is read: re-runs this process under a supported Python if needed."""
    exe = target(sys.version_info)
    if exe:
        os.environ["FOREMAN_PY_CHILD"] = "1"
        os.execv(exe, [exe] + sys.argv)


# T-3584: each hook call is a new process, so re's own cache starts empty: a PreToolUse Bash compiled ~120 patterns
# (none twice) for ~8.7 ms CPU. keep_regexes keeps the compiled programs per hook event in this module's __pycache__.
RX = {"have": {}, "new": {}, "mtime": 0.0}
RX_MIN_NEW = 4  # a process saves once it compiled this many new patterns (one built from a command's text stays out)
RX_STALE = 3600  # or when the file is an hour old, so a rare path's few patterns get in too
RX_LIMIT = 1000  # entries (an event uses ~50-200, ~0.5 us each to load); past it the file restarts from this process's


def keep_regexes(event, folder=None):
    """Route re's compiles through the programs kept for this hook event. A hit rebuilds the Pattern from its program,
    without parsing; a miss returns re's own Pattern and keeps the program only when it rebuilds to an equal one (flags
    and code compared), so a kept program is the one re makes. Every doubt compiles as re would. The file sits in the
    protected plugin/lib, read like the .pyc beside it (marshal; a valid program swapped for another can't be told
    apart, so no tool may write there: the guard's core). Never raises."""
    try:
        import atexit
        import _sre
        import types
        from re import _compiler
        if "orig" in RX or not sys.implementation.cache_tag or _sre.CODESIZE != 4:
            return
        # A probe without an event must not leave a file outside the lane's cache grammar.
        name = "".join(c for c in event if c.isascii() and c.isalnum())[:40]
        if not name:
            return
        RX["path"] = os.path.join(folder or os.path.join(os.path.dirname(os.path.abspath(__file__)), "__pycache__"),
                                  "regex-%s.%s.marshal" % (name, sys.implementation.cache_tag))
        RX["stamp"] = (sys.version, _sre.MAGIC, sys.byteorder)
        have, new, orig = RX["have"], RX["new"], _compiler.compile
        if not isinstance(orig, types.FunctionType) or orig.__globals__ is not vars(_compiler) or orig.__closure__:
            return

        def build(p, e):  # the code is kept as bytes: one object to load, a list only for the patterns used
            return _sre.compile(p, e[0], memoryview(e[1]).cast("I").tolist(), *e[2:])

        def compile_(p, flags=0):
            if type(p) not in (str, bytes) or not isinstance(flags, int) or flags & _compiler.SRE_FLAG_DEBUG:
                return orig(p, flags)
            key = (type(p) is bytes, p, int(flags))
            e = have.get(key)
            if e is not None:
                try:
                    return build(p, e)
                except Exception:  # a bad entry: compiled below and replaced
                    pass
            # Use the stdlib compiler's actual output instead of parsing and compiling a
            # second time. Capture only this call's final arguments. Never patch _sre
            # globally or share a capture between concurrent or nested compiles.
            emitted = []

            def capture(*args, **kwargs):
                result = _sre.compile(*args, **kwargs)
                if not kwargs and len(args) == 6 and args[0] is p:
                    emitted.append(args[1:])
                return result

            try:
                local = dict(orig.__globals__, _sre=types.SimpleNamespace(compile=capture))
                compiler = types.FunctionType(orig.__code__, local)
            except Exception:  # A restricted interpreter may prohibit constructing functions.
                return orig(p, flags)
            try:
                pat = compiler(p, flags)
            except (AttributeError, TypeError):
                return orig(p, flags)  # unsupported interpreter internals
            if len(emitted) != 1:
                return pat
            try:
                import array
                effective, code, groups, index, names = emitted[0]
                e = (int(effective), array.array("I", code).tobytes(), groups, dict(index), tuple(names))
                x = build(p, e)
                if x == pat and x.groups == pat.groups and x.groupindex == pat.groupindex:
                    have[key] = new[key] = e
            except Exception:
                pass
            return pat
        have.update(_rx_load())
        RX["orig"] = orig
        _compiler.compile = compile_
        atexit.register(_rx_save)
    except Exception:
        return


def _rx_load():
    """The kept programs; {} for a missing, unreadable or other Python's file, or one another user owns or can write."""
    try:
        import marshal
        with open(RX["path"], "rb") as f:
            st = os.fstat(f.fileno())
            if st.st_uid != os.getuid() or st.st_mode & 0o022:
                return {}
            stamp, have = marshal.loads(f.read())  # load(f) reads object by object: 10x slower
        if stamp != RX["stamp"] or type(have) is not dict:
            return {}
        RX["mtime"] = st.st_mtime
        return have
    except Exception:
        return {}


def _rx_save():
    """At exit: this process's new programs merged into the file (atomically; a lost race only loses a few for now)."""
    import time
    new = RX["new"]
    if not new or sys.dont_write_bytecode or len(new) < RX_MIN_NEW and time.time() - RX["mtime"] < RX_STALE:
        return
    tmp = "%s.%d.tmp" % (RX["path"], os.getpid())
    try:
        import marshal
        have = _rx_load()
        have.update(new)
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
            marshal.dump((RX["stamp"], have if len(have) <= RX_LIMIT else new), f)
        os.replace(tmp, RX["path"])
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def _profile():
    """T-13806: while `sampo flame on` holds, this process samples itself (sampo/prof.py). bin/sampo, bin/fm and
    hooks/hook import this module first, so every Sampo process is covered; off, it costs two stats (T-13815: the
    always-on mode's file too, which samples 1 process in N)."""
    cache = os.environ.get("XDG_CACHE_HOME", "")
    if not os.path.isabs(cache):
        cache = os.path.join(os.path.expanduser("~"), ".cache")
    root = os.path.join(cache, "sampo", "profile")
    if os.path.exists(os.path.join(root, "until")) or os.path.exists(os.path.join(root, "always")):
        try:
            from sampo import prof
            prof.start()
        except Exception:
            pass


_profile()
