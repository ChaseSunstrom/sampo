"""JOBGIT: the one gate where git starts in a process of Sampo's.

A sandboxed job writes in its folder, so it can leave a .git of its own there (a submodule's, a nested one, a pointer, a bare
folder), and git on this machine runs the programs that one's config names. So where a job can write git discovers nothing: it is
given the repository Sampo wrote down before the job started, or it is not started. What a .git there says is never read here.

What is known lies in Sampo's state (devcontainer/), where no job writes: a record (.job) for each job that lives or whose end
isn't known, and a note (.left) for each plant the clean-up could not take away (sandbox._tidy). Both name the job's folder
(root), the repositories in it and their linked worktrees (repos), the folders above it that have one (above), and the folders in
it no job can write (walls), all as git and the disk had them before the job.

The gate is an audit hook on subprocess.Popen, so it stands in front of every git a Sampo process starts, through core._git or
not. By the folder git is started in, links resolved:
  in no root, above none   git as it is (one stat of the notes folder)
  in a root                --git-dir and --work-tree of the recorded repository that holds it, and core.beside_call's hardening
  there, a noted plant     Planted; in gentle mode (hooks, and the commands that must never stop) as the line above
  there, no repository     Planted: one that came after the record, or a command that goes into submodules. Gentle: an OSError
  above a root             core.beside_call's hardening alone: no job writes there, but git goes down into submodules by itself
Not covered: git in a shell's words or in a program Sampo starts, and a person's own."""
import _thread
import errno
import functools
import json
import os
import sys
import time

from sampo.base.infra import _Later

GONE = (errno.ENOENT, errno.ENOTDIR, errno.ENAMETOOLONG, errno.ELOOP)  # nothing is there that git could follow
WRAPPERS = frozenset(("nice", "ionice", "env", "timeout", "setsid", "taskset", "chrt", "stdbuf"))
REDIRECTS = ("GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE")  # the variables that name git a repository or a work tree
GENTLE = False  # set by a hook's process, and by cli for the verbs in ALWAYS
ALWAYS = frozenset(("status", "doctor", "help", "pause", "resume", "sandbox", "version",
                    "ui", "watch", "projects"))  # these only show: what one of them starts for a person asks for itself
SETTLED = 100_000_000  # ns: a folder that changed less than this ago can change again under the same mtime


class Planted(BaseException):
    """Git was not started: a job's plant is there. A BaseException, as hooks._OutOfTime is: `except Exception: return ""`
    around a git call would read it as "clean" or "no commits". cli.main says it and ends with 2."""
    then = "sampo status"


contextlib = _Later("contextlib")  # on a hook's path it is needed only once a job's note is there
try:
    _HERE = _thread._local()  # threading.local itself, without that module on each hook's path (as core's _CLOSE_CREDIT)
except AttributeError:
    from threading import local as _local
    _HERE = _local()


def _contextmanager(fn):
    """contextlib.contextmanager, contextlib imported at the first call (as core's own)."""
    @functools.wraps(fn)
    def cm(*args, **kwargs):
        return contextlib.contextmanager(fn)(*args, **kwargs)
    return cm


@_contextmanager
def turn():
    """One command's turn: a verb that made the process gentle for itself leaves it as it was."""
    global GENTLE
    was = GENTLE
    try:
        yield
    finally:
        GENTLE = was


@_contextmanager
def aside():
    """The gate itself, and the clean-up, which judges each path before its own git runs."""
    was = getattr(_HERE, "off", False)
    _HERE.off = True
    try:
        yield
    finally:
        _HERE.off = was


def born(path):
    """[inode, time of birth in ns or None] of the thing at path (no link followed), or None with none there. No write, rename
    or touch changes either, so what has others was made anew; a freed inode number is given out again, hence the birth."""
    try:
        st = os.stat(path, follow_symlinks=False)
    except OSError:
        return None
    when = getattr(st, "st_birthtime_ns", None)
    if when is None and hasattr(st, "st_birthtime"):
        when = int(st.st_birthtime * 1e9)
    if when is None and sys.platform == "linux":
        import ctypes  # os.stat has no birth on Linux before Python 3.15
        try:
            buf = ctypes.create_string_buffer(256)
            if not ctypes.CDLL(None).statx(-100, os.fsencode(path), 0x100, 0x800, buf) and int.from_bytes(buf[0:4], sys.byteorder) & 0x800:
                when = int.from_bytes(buf[80:88], sys.byteorder, signed=True) * 10**9 + int.from_bytes(buf[88:92], sys.byteorder)
        except (AttributeError, OSError, ValueError):
            pass
    return [st.st_ino, when]


def same(was, now):
    """Whether two born() are of one thing; a birth neither knows is not held against it."""
    return bool(was and now) and was[0] == now[0] and (None in (was[1], now[1]) or was[1] == now[1])


def under(path, base):
    return path == base or path.startswith(base.rstrip(os.sep) + os.sep)


_FOLDER = {}  # what the environment says of the state -> (when it was asked, the notes folder)
_SAYS = ("FOREMAN_STATE", "FOREMAN_HOME", "HOME", "XDG_STATE_HOME", "TMPDIR", "FOREMAN_STATE_FALLBACK")


def folder():
    """The notes folder. Where the state is takes a dozen looks (core.state_dir), so that is asked again after 5 seconds, or when
    the environment says otherwise."""
    from sampo import core
    key, now = tuple(os.environ.get(k) for k in _SAYS), time.monotonic()
    had = _FOLDER.get(key)
    if had and now - had[0] < 5:
        return had[1]
    _FOLDER[key] = now, os.path.join(core.state_dir(), "devcontainer")
    return _FOLDER[key][1]


class Index(str):
    """The path of an index that hides some of what a job made (a plant's path is a plain one, whatever its name)."""


class Entry:
    """A record or a note. root: the folder it is of; here: [born(root), born(root/.git)]; note: whether it is one; repos: [work
    tree, git folder, common folder] of each repository of before the job; above, walls: folders; paths: a note's plants {path:
    (what was there before the job, the plant)}; index_of: checkouts whose index hides some; broken: why it can't be read (then
    root can be None, and key is all there is)."""

    def __init__(self, at, note):
        self.at, self.note, self.root, self.here, self.paths, self.index_of, self.broken = at, note, None, None, {}, [], None
        self.repos, self.above, self.walls, self.gone = [], [], [], False
        self.key = os.path.basename(at).partition("-")[0].partition(".")[0]
        try:
            fd = os.open(at, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with open(fd, encoding="utf-8") as fh:
                d = json.load(fh)
            root, here = d["root"], d["born"]
            self.repos, self.above, self.walls = [tuple(x) for x in d["repos"]], list(d["above"]), list(d["walls"])
            if note:
                self.paths = {p: (was, d["is"].get(p)) for p, was in d["paths"].items()}
                self.index_of = list(d["index_of"])
            if type(root) is not str or type(here) is not list or len(here) != 2 or any(len(x) != 3 for x in self.repos):
                raise ValueError("another form")
            self.root, self.here = root, here
        except FileNotFoundError:
            self.gone = True
        except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as e:
            self.broken = getattr(e, "strerror", None) or type(e).__name__
            if note:  # its root is beside it in words of its own
                with contextlib.suppress(OSError, UnicodeDecodeError), open(at[:-5] + ".root", encoding="utf-8") as fh:
                    self.root = fh.read() or None

    def place(self, up):
        """The folder it is of, where that is now: moved, it is known by its birth among up (folders). None when it is not there,
        or another one is."""
        if self.here is None:  # broken
            from sampo import sandbox
            return self.root or next((t for t in up if sandbox._box_key(t) == self.key), None)
        for t in (self.root, *up):
            if same(self.here[0], born(t)) and (not self.here[1] or same(self.here[1], born(os.path.join(t, ".git")))):
                return t
        return None

    def moved(self, p, place):
        """A path of before the job, where it is now."""
        return place + p[len(self.root):] if self.root and place != self.root and under(p, self.root) else p

    def plants(self, place, sure):
        """The noted plants that are there still. sure: no record touches the place, so no job can have changed them since: one
        that is another thing than the note saw is the person's own."""
        out = []
        for p, (was, seen) in self.paths.items():
            p = self.moved(p, place)
            now = born(p)
            if now is None:
                try:
                    os.stat(p, follow_symlinks=False)
                except OSError as e:
                    if e.errno in GONE:
                        continue
            elif was and now[0] == was[1] or sure and seen and not same(seen, now):
                continue
            out.append(p)
        return out

    def refusal(self, what):
        """Why git is not started, with the way out in its order. A path is the job's own words: shown clean and cut."""
        from sampo import sandbox
        shown = sandbox._shown(what)
        if self.broken:
            return f"{self.at}, Sampo's note of what a job left in {sandbox._shown(self.root)}, can't be read ({self.broken}), and git on this machine would run " \
                   f"what is there: look for a .git that is not yours, remove it, then delete {self.at}"
        if isinstance(what, Index):
            return f"'{shown}' can't be checked (an earlier job left it so), and a submodule it hides can have programs that git on this machine would run: " \
                   f"put it right (remove it, then run git reset), then run sampo status; if it is as you want it, delete {self.at}"
        return f"'{shown}' can't be checked (an earlier job left it), and git on this machine would run the programs its config names: remove it, or set the " \
               f"submodule up again yourself, then run sampo status; if it is yours as it is, delete {self.at}"


_SEEN = {}  # the notes folder -> (its inode and mtime, the entries)


def entries():
    """Every record and note: read again only when the folder changed, each being made and changed by a rename into it."""
    at = folder()
    try:
        st = os.stat(at)
    except OSError as e:
        return () if e.errno in GONE else None
    key, had = (st.st_ino, st.st_mtime_ns), _SEEN.get(at)
    if had and had[0] == key:
        return had[1]
    try:
        names = os.listdir(at)
    except OSError:
        return None
    out = tuple(e for n in names if n.endswith((".job", ".left")) for e in [Entry(os.path.join(at, n), n.endswith(".left"))] if not e.gone)
    if time.time_ns() - st.st_mtime_ns > SETTLED:
        _SEEN[at] = key, out
    return out


def ups(path):
    """The folder at path, links resolved, and all above it."""
    out = [os.path.realpath(path)]
    while os.path.dirname(out[-1]) != out[-1]:
        out.append(os.path.dirname(out[-1]))
    return out


def standing(known, up):
    """[(an entry, the folder it is of now)] for those whose folder is there."""
    return [(e, where) for e in known for where in [e.place(up)] if where]


def inside(e, where, path):
    """Whether git started in path is in the hands of the entry's job: path is in its folder. A repository behind one of its walls
    is not: no job writes there (an agent's worktree under .claude/worktrees)."""
    if not under(path, where):
        return False
    wall = next((w for w in (e.moved(x, where) for x in e.walls) if under(path, w)), None)
    while wall and under(path, wall):
        if os.path.lexists(os.path.join(path, ".git")):
            return False
        path = os.path.dirname(path)
    return True


def repo_of(e, where, path):
    """(work tree or None, git folder, common folder) of the recorded repository that holds path: the deepest work tree, or the git
    folder path is in. None when there is none, or when a .git stands between: a repository of after the record, whatever it is."""
    found = [(tree, *(e.moved(x, where) for x in (git, common))) for a, git, common in e.repos for tree in [e.moved(a, where)] if under(path, tree)]
    for _, git, common in e.repos:
        git, common = e.moved(git, where), e.moved(common, where)
        if under(path, git) and not any(under(path, g) and len(g) > len(git) for g in (e.moved(x[1], where) for x in e.repos)):
            return None, git, common
    if not found:
        return None
    tree, git, common = max(found, key=lambda x: len(x[0]))
    d = path
    while d != tree:
        if os.path.lexists(os.path.join(d, ".git")):
            return None
        d = os.path.dirname(d)
    return tree, git, common


def left_of(e, where, known):
    """What is there still of a note's plants, and the indexes that hide some."""
    if e.broken:
        return [Index(where)]
    free = not any(not o.note and (under(r, where) or under(where, r)) for o, r in known)
    return e.plants(where, free) + [Index(os.path.join(e.moved(i, where), ".git", "index")) for i in e.index_of]


def met(e, left, path, repo):
    """The plant of a note that git for the recorded repository `repo` would meet when it is started in path, or None: one it stands
    in, one in its work tree or its git folders. A worktree's entry in the shared git folder is that one's alone, and the main
    checkout's submodules are not a linked worktree's. What an index hides can be anywhere."""
    tree, git, common = repo or (None, None, None)
    for p in left:
        if isinstance(p, Index) or under(path, os.path.dirname(p) if os.path.basename(p) == ".git" else p) or tree and under(p, tree) or git and under(p, git):
            return p
        if common and common != git and under(p, common) and not any(under(p, os.path.join(common, x)) for x in ("worktrees", "modules")):
            return p
    return None


def judge(path, known=None):
    """What is known of the folder path: (how, the refusal, the recorded repository). how: None (nothing), "above" a job's folder,
    or "in" one; then the refusal of a noted plant or None, and the repository or None."""
    known = entries() if known is None else known
    if not known:
        return (None if known is not None else "above"), None, None
    up = ups(path)
    path, known = up[0], standing(known, up)
    how, why, repo = None, None, None
    for e, where in known:
        if inside(e, where, path):
            mine = None if e.broken else repo_of(e, where, path)
            repo = mine if how != "in" else repo and mine and max(repo, mine, key=lambda x: len(x[0] or x[1]))  # each has to know one
            how = "in"
            if e.note and not why and (hit := met(e, left_of(e, where, known), path, mine)):
                why = e.refusal(hit)
        elif not how and (any(under(path, a) for a in e.above) or e.broken and under(where, path)):
            how = "above"
        if e.note and not why and not e.broken:  # a linked worktree elsewhere shares the checkout's git folder
            for tree, git, common in e.repos:
                if under(path, tree) and not under(tree, where) and (hit := met(e, [p for p in left_of(e, where, known) if not isinstance(p, Index)], path, (tree, git, common))):
                    why, how, repo = e.refusal(hit), how or "in", repo or (tree, git, common)
    return how, why, repo


def places(args, cwd=None, env=None):
    """(where git's own -C leads from cwd, {variable: the folder that it or its option names}) for git's arguments, `git` left out."""
    from sampo import core
    try:
        here = os.getcwd()
    except OSError:
        here = os.sep  # its folder is gone: git finds nothing from there either
    base = os.path.join(here, os.fsdecode(cwd)) if cwd else here
    _, where, redirect = core.git_command(base, args)
    env = os.environ if env is None else env
    named = {k: env.get(k) for k in REDIRECTS if env.get(k)}
    words = [os.fsdecode(a) if isinstance(a, bytes) else str(a) for a in args] if redirect else []
    for i, a in enumerate(words):
        for option, k in (("--git-dir", "GIT_DIR"), ("--work-tree", "GIT_WORK_TREE")):
            if a == option and i + 1 < len(words):
                named[k] = words[i + 1]
            elif a.startswith(option + "="):
                named[k] = a.partition("=")[2]
    return where, {k: os.path.join(where, os.fsdecode(v)) for k, v in named.items()}  # not folded: the disk follows a link before a ..


NO_REPOSITORY = frozenset(("init", "clone", "version", "help"))  # they take none from the folder they are started in


def taken(where, named, known):
    """(how, the refusal of a noted plant or None, (work tree, git folder, common folder) or None) for git started in where with
    these folders named. Where a job can write, both the git folder and the work tree have to be named, and be one recorded
    repository's: git takes a part that isn't named from the folder it stands in, and reads that one's .gitmodules. A git folder
    that lies in no job's folder goes on as it is named."""
    how, why, repo = judge(where, known)
    looks = {k: judge(p, known) for k, p in named.items()}
    if named:
        why = next((x[1] for x in looks.values() if x[1]), None if "GIT_DIR" in named else why)
        how = "in" if "in" in (how, *(x[0] for x in looks.values())) else how or next((x[0] for x in looks.values() if x[0]), None)
        if "GIT_DIR" in named:
            g = os.path.realpath(named["GIT_DIR"])
            up = ups(where)
            repo = next(((tree, git, common) for e, there in standing(known or (), up) for tree, git, common in ([e.moved(x, there) for x in r] for r in e.repos)
                         if git == g or os.path.join(tree, ".git") == g), None)
            if not repo and looks["GIT_DIR"][0] != "in":
                repo = named.get("GIT_WORK_TREE") and os.path.realpath(named["GIT_WORK_TREE"]), g, named.get("GIT_COMMON_DIR")
                if any(looks[k][0] == "in" for k in ("GIT_WORK_TREE", "GIT_COMMON_DIR") if k in named):
                    repo = None
                return how, why, repo
        if how == "in" and not ("GIT_DIR" in named and "GIT_WORK_TREE" in named):
            repo = None
        if repo and any(k in named and os.path.realpath(named[k]) != repo[i] for k, i in (("GIT_WORK_TREE", 0), ("GIT_COMMON_DIR", 2))):
            repo = None
    return how, why, repo


def gate(args, cwd=None, env=None):
    """git's arguments (`git` left out) as it may be started with them: as they are, or with the recorded repository and hardened.
    Planted where it may not start."""
    if getattr(_HERE, "off", False):
        return args
    known = entries()
    if known is not None and not known:
        return args
    from sampo import core
    with aside():
        where, named = places(args, cwd, env)
        sub = next((str(a) for a in args[core.git_command(where, args)[0]:]), "")
        if not sub or sub in NO_REPOSITORY:
            return args
        how, why, repo = taken(where, named, known)
        if not how:
            return args
        from sampo import sandbox
        if why and not GENTLE:
            raise Planted(f"git was not started in '{sandbox._shown(where)}': {why}")
        if how == "in" and (sub == "submodule" or not repo):
            what = "git submodule goes into what a job can have made" if repo else "a sandboxed job runs or ran in this folder, and Sampo wrote down no such repository before it"
            raise _refused(where, f"{what}. Try again when that job is over")
        got = core.beside_call(where, args, env=env, repo=repo if how == "in" or "GIT_DIR" in named else None)
        if got is None:
            raise _refused(where, f"git {sub} could go into a submodule there that a sandboxed job can have made. Try again when that job is over")
        return list(got)


_SAID = set()  # the folders a gentle process has spoken of


def _refused(where, why):
    """What to raise for git that is not started: Planted. A gentle process goes on without that answer, which reads as an empty one
    where it is used: so it says, once a folder, that it is missing."""
    from sampo import sandbox
    what = f"git was not started in '{sandbox._shown(where)}': {why}"
    if not GENTLE:
        return Planted(what)
    if where not in _SAID:
        _SAID.add(where)
        with contextlib.suppress(OSError, ValueError, AttributeError):  # a closed stderr, or none
            print(f"sampo: warning: {what}. What git would say of that folder is missing from this answer", file=sys.stderr)
    return PermissionError(errno.EPERM, what)


def _git_at(argv):
    """The index of `git` in a command line, behind a wrapper or not, or None."""
    for i, word in enumerate(argv[:12]):
        try:
            name = os.path.basename(os.fsdecode(word))
        except TypeError:
            return None
        if name == "git":
            return i
        if not i and name not in WRAPPERS:
            return None
    return None


def _audit(event, args):
    if event != "subprocess.Popen" or getattr(_HERE, "off", False):
        return
    now = getattr(sys.modules.get(__name__), "_audit", _audit)
    if now is not _audit:  # the library was loaded anew (hooks/hook, from the last commit): its gate asks, with what it was told
        return now(event, args)
    argv, cwd, env = args[1:]
    if (i := _git_at(argv)) is not None:
        rest = argv[i + 1:]
        got = gate(rest, cwd, env)
        if got is not rest:
            argv[i + 1:] = got  # Popen starts what is in this list (test_jobgit holds each Python to that)


def install():
    """Once a process, for good: no audit hook can be taken away."""
    if not getattr(sys, "_sampo_jobgit", False):
        sys._sampo_jobgit = True
        sys.addaudithook(_audit)


def said(path):
    """The refusal of a noted plant for the folder path, for a gentle process to say, or ""."""
    with aside():
        return judge(path)[1] or ""
