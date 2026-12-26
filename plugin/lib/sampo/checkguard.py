"""TREE 2.2 (d), the guard: the check that was written for a task before its builder started decides, and the builder has no hand
in it.

decide() is the wall, at `sampo lane accept` (train) and at the close (cli._check_file_gaps): the recorded check runs on a
fresh export of the committed tree (checkrun.trial), and exactly the recorded tests must be reported as passed. Nothing in the
builder's folder takes part. What its limits are is said in checkrun.

touched() reads the change and is the early warning: it names an edit, a deletion, a rename or a link in the check's place, a
dropped criterion, a check that was never placed, and what would mislead the builder's own runs of it (a conftest, a test config,
a module that loads instead). A name it does not know is no hole: decide() does not run the check there. Every read that fails is
a gap: it is never taken as untouched.

The brief's meta holds check_file (its path), check_sha (sha256 of its bytes), check_blob (git's id of it), check_commit (the
commit that brought it), check_cmd (the command its criterion runs), check_lang, check_top and check_names (how it is run, and the
tests it must report). withdraw() is the one way they go: the lead's word, with a reason, never from a lane."""
import ast
import configparser
import hashlib
import json
import os
import posixpath
import re
import sys
import tomllib

from sampo import checkrun
from sampo import core as c
from sampo.checkrun import bad_path

FILE_MAX = 200_000  # bytes of the check on disk that are read
KEYS = ("check_file", "check_sha", "check_blob", "check_commit", "check_cmd", "check_lang", "check_top", "check_names")
WHOLE = {"pytest.ini", ".pytest.ini", "pytest.toml", ".pytest.toml", "node.config.json", "go.work", "rust-toolchain",
         "rust-toolchain.toml"}  # a config that says nothing but how code runs: any change of it counts
RUNNERS = {"unittest", "pytest", "_pytest", "pluggy", "sitecustomize", "usercustomize"}
# what `python3 -m unittest` loads before a test: a project module of such a name at the root ends every run of it
UNITTEST_LOADS = {"argparse", "asyncio", "ast", "collections", "contextlib", "copy", "dataclasses", "difflib", "dis", "enum", "fnmatch",
                  "functools", "gettext", "heapq", "inspect", "io", "keyword", "linecache", "logging", "operator", "os", "pprint", "re",
                  "reprlib", "shutil", "signal", "string", "textwrap", "threading", "token", "tokenize", "traceback", "types",
                  "warnings", "weakref"}
KINDS = {"conftest": "pytest runs it first", "config": "it changes how a test runs", "module": "it loads instead, or first"}
_MODULE = re.compile(r"\.(?:py|pyc|pyd|so)$")


# --- the wall

def _runs(p, tid):
    return os.path.join(p.dir, "checkwriter", f"{tid}.runs.json")


def _passed(p, tid):
    """The keys of the trees tid's check passed on already."""
    try:
        with c.open_regular(_runs(p, tid)) as f:
            got = json.loads(f.read())
    except (OSError, ValueError):
        return []
    return [k for k in got if isinstance(k, str)] if isinstance(got, list) else []


def decide(p, b, root, rev="HEAD"):
    """[] when b's check passes on the commit rev of the repository at root, else the gap that says why not. A pass is kept for
    that very tree and check, so the close of an accepted, unmoved tree runs nothing again."""
    from sampo import checkwriter
    path, blob, sha, names = (b.meta.get(k) for k in c.CHECK_KEYS)
    if not path:
        return []
    spec = checkwriter.spec_of(b)
    if spec is None or not blob or not isinstance(names, list) or not names or not all(isinstance(n, str) for n in names):
        return [f"the owner's check of {b.id} was never placed, or what is recorded of it is incomplete: it can't be run"]
    said = f"the owner's check {path}"
    text = c._git(root, "cat-file", "blob", blob, timeout=30, fail=None)
    if text is None or hashlib.sha256(text.encode("utf-8", "replace")).hexdigest() != sha:
        return [f"{said} can't be read as it was written, so it was not run"]
    kept, in_lane = _passed(p, b.id), os.path.isfile(os.path.join(root, ".git"))  # a linked checkout; asked of no git: that can time out
    try:
        tree = checkrun.tree_of(root, rev)
        key = hashlib.sha256(json.dumps([tree, sha, list(spec), sorted(names), checkrun.RUNNER]).encode()).hexdigest()
        if key in kept:
            return []
        if in_lane or f"judged {sha}" not in kept:  # on trunk after its lane was judged, a difference is another task's
            odd = _unseen(b, root, rev, tree)
            if odd:
                return [f"{said} can't speak for the tree that would be merged: no run of it holds {checkrun.named(odd)}, and this "
                        f"task adds, changes or removes that: leave it out of this task"]
        with c.scratch_dir("fm-check-", c.main_worktree(root) or root) as top:
            clean, before = os.path.join(top, "tip"), None
            os.mkdir(clean)
            checkrun.export(root, tree, clean)
            if spec.lang == "rust":  # Cargo's own settings are read from before the work
                before = os.path.join(top, "before")
                os.mkdir(before)
                checkrun.export(root, str(b.meta.get("check_commit") or ""), before)
            got, out = checkrun.trial(clean, spec, text, base=before)
    except checkrun.CannotRun as e:
        return [f"{said} could not be run, so nothing says the work is right: {e}"]
    if got.state == "broken":
        return [f"{said} gave no result on the committed tree: {got.why}"]
    if got.failing:
        return [f"{said} fails on the committed tree: {checkrun.said(c.joinmore(sorted(got.failing), 4))}. Its output ended: {c.fit(' '.join(out.split()), 400)}"]
    if got.passing != set(names):
        return [f"{said} did not report exactly its {len(names)} recorded tests on the committed tree: "
                f"{checkrun.said(c.joinmore(sorted(got.passing ^ set(names)), 4))}"]
    os.makedirs(os.path.dirname(_runs(p, b.id)), exist_ok=True)
    judged = f"judged {sha}"
    marks = [judged] if in_lane or judged in kept else []
    c.write_atomic(_runs(p, b.id), json.dumps([*marks, *[k for k in kept if k not in marks][-18:], key]) + "\n")
    return []


def _unseen(b, root, rev, tree):
    """What an export leaves out (a link out of the project, a submodule, a compiled or a credential's file) and this task changed:
    the tree at rev against the commit that brought the check, or, once the lane merged a newer trunk, against that trunk point:
    what trunk changed there is not this task's."""
    since = str(b.meta.get("check_commit") or "")
    main = c.main_worktree(root)
    if main:
        trunk = c._git(main, "rev-parse", "HEAD", timeout=10, fresh=True).strip()
        point = c._git(root, "merge-base", str(rev), trunk, timeout=30).strip() if trunk else ""
        if point and c._git(root, "merge-base", "--is-ancestor", point, since, timeout=30, proc=True).returncode == 1:
            since = point
    was, now = checkrun.left_out(root, checkrun.tree_of(root, since)), checkrun.left_out(root, tree)
    return {rel: now.get(rel) or was[rel] for rel in was.keys() | now.keys() if was.get(rel) != now.get(rel)}


def _uncommitted(b, root):
    """Whether files of b's own work stand uncommitted in the checkout at root: only a commit is judged."""
    raw = c._git(root, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all", timeout=30, fail="")
    files = [row[3:] for row in raw.split("\0") if len(row) > 3 and not checkrun.compiled(row[3:])]
    return any(not b.meta.get("scope") or c.in_scope(b, f) for f in files)


# --- the early warning

def _ini(text, section):
    got = configparser.ConfigParser(interpolation=None, strict=False)
    got.read_string(text)
    return dict(got.items(section)) if got.has_section(section) else {}


def _cargo(text):
    doc = tomllib.loads(text)
    pkg, lib = doc.get("package") or {}, doc.get("lib") or {}
    return [doc.get("test"), pkg.get("autotests"), pkg.get("edition"), lib.get("harness"), lib.get("test"),
            (doc.get("profile") or {}).get("test")]


PARTS = {  # a config that says more: only what decides how a test runs counts, so a new dependency is no refusal
    "pyproject.toml": lambda t: {k: v for k, v in (tomllib.loads(t).get("tool") or {}).items() if k.startswith("pytest")},
    "setup.cfg": lambda t: _ini(t, "tool:pytest"), "tox.ini": lambda t: _ini(t, "pytest"),
    "package.json": lambda t: [json.loads(t).get(k) for k in ("type", "imports")] if t else [None, None],
    "Cargo.toml": _cargo}


def _part(name, text):
    """What of a config decides how a test runs; the whole text when it can't be read as its kind."""
    try:
        return PARTS[name](text)
    except Exception:  # noqa: BLE001 - tomllib, json and configparser each raise their own: unread is compared whole
        return text


def _taken(path, text):
    """The module names a new file or folder beside or above the check would take from it: its own, its folders', the test
    runner's, what that loads, and each standard module it imports."""
    out = {posixpath.basename(path).split(".")[0]}
    if path.endswith(".py"):
        out |= set(path.split("/")[:-1]) | RUNNERS | UNITTEST_LOADS
        try:
            nodes = list(ast.walk(ast.parse(text)))
        except (SyntaxError, ValueError):
            nodes = []
        used = {a.name.split(".")[0] for n in nodes if isinstance(n, ast.Import) for a in n.names}
        used |= {n.module.split(".")[0] for n in nodes if isinstance(n, ast.ImportFrom) and n.module and not n.level}
        out |= used & set(sys.stdlib_module_names)
    return out


def _tops(path):
    """The folders above the check, the project's root ('') first."""
    parts = path.split("/")[:-1]
    return ["/".join(parts[:i]) for i in range(len(parts) + 1)]


def _shadow(rel, path, tops, taken):
    """(kind, what) of a file at rel that could decide the check's result, by its name only: "conftest", "config", "init" or
    "module" ('' for none); what is the file, or the file or folder that takes a module's name."""
    folder, base = posixpath.split(rel)
    if folder in tops and base == "conftest.py":
        return "conftest", rel
    if folder in tops and (base in WHOLE or base in PARTS) or (
            posixpath.basename(folder) == ".cargo" and posixpath.dirname(folder) in tops and base in ("config", "config.toml")):
        return "config", rel
    if folder and folder in tops and base == "__init__.py":
        return "init", rel
    stem = posixpath.basename(path).split(".")[0]
    if folder == posixpath.join(posixpath.dirname(path), "__pycache__") and base.split(".")[0] == stem:
        return "module", rel
    for top in tops:
        if top and not rel.startswith(top + "/"):
            continue
        head, _, rest = rel[len(top) + 1 if top else 0:].partition("/")
        here = posixpath.join(top, head)
        if here == path or rest and path.startswith(here + "/"):
            continue
        name = head.split(".")[0]
        own = top == posixpath.dirname(path) and name == stem
        if own or name in taken and (rest and "." not in head or not rest and _MODULE.search(head)):
            return "module", here
    return "", rel


def _listed(root, tree, names):
    """{path: (mode, object id)} of the names a git tree holds; None when git can't say."""
    if not names:
        return {}
    raw = c._git(root, "--literal-pathspecs", "ls-tree", "-z", tree, "--", *names, timeout=30, fail=None)
    if raw is None:
        return None
    rows = [r.partition("\t") for r in raw.split("\0") if r]
    return {name: (meta.split()[0], meta.split()[2]) for meta, _, name in rows}


def _code(text):
    """A Python file without its plain strings: an empty __init__.py or one with only a docstring runs nothing."""
    try:
        return [ast.dump(x) for x in ast.parse(text or "").body
                if not (isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant))]
    except (SyntaxError, ValueError):
        return text


def _test_main(text):
    """Whether a Go file declares a TestMain, comments aside."""
    return bool(re.search(r"\bfunc\s+TestMain\s*\(", re.sub(r"/\*.*?\*/|//[^\n]*", " ", text, flags=re.S)))


def _ignored(root, tree, path, tops, taken):
    """What stands beside or above the check on disk, would decide a run there, and is not in the tree: git was told to
    ignore it."""
    near = []
    for top in tops:
        folder = os.path.join(root, top)
        try:
            rows = sorted(os.listdir(folder))
        except OSError:
            rows = []
        for n in rows:
            rel = posixpath.join(top, n)
            if n == ".cargo":
                near += [f"{rel}/{x}" for x in ("config", "config.toml") if os.path.lexists(os.path.join(folder, n, x))]
            elif _shadow(rel + "/x" if os.path.isdir(os.path.join(folder, n)) else rel, path, tops, taken)[0] in KINDS:
                near.append(rel)
    known = _listed(root, tree, near)
    return [rel for rel in near if known is None or rel not in known]


def touched(b, root, *, base=None, tree=None, names=None):
    """The gaps an accept or a close refuses the checkout at root for ([] for a task with no check). base, tree and names (every
    path that changed between them) are given for a lane; without them only the file itself is judged."""
    path, blob, sha, cmd = (b.meta.get(k) for k in ("check_file", "check_blob", "check_sha", "check_cmd"))
    if not path:
        return []
    if why := bad_path(path):
        return [f"the owner's check: {why}"]
    if not blob:
        return [f"the owner's check {path} was written for {b.id} and never put in place, so its work was not started on it: "
                f"start it in a lane (sampo lane start {b.id})"]
    back = f"put it back as it was written (git checkout {str(b.meta.get('check_commit') or '')[:12]} -- {path})"
    gaps = [] if cmd in [v for _, v in b.verify_cmds()] else [f"the criterion that runs the owner's check ({cmd}) is gone from {b.id}"]
    if tree:
        held = _listed(root, tree, [path])
        if held is None:
            return gaps + [f"git could not read the owner's check {path}, so whether it was changed is unknown"]
        if path not in held:
            gaps.append(f"the owner's check {path} was deleted or renamed: {back}")
        elif held[path] != ("100644", blob):
            gaps.append(f"the owner's check {path} was changed, and a builder never edits it: {back}")
    full = os.path.join(root, path)
    try:  # git can be told to look away from a file (assume-unchanged, a filter): the bytes a run reads are read too
        straight = os.path.realpath(full) == os.path.join(os.path.realpath(root), path) and os.path.isfile(full)
        with open(full, "rb") as f:
            data = f.read(FILE_MAX + 1) if straight else b""
    except OSError:
        data = b""
    if not gaps and hashlib.sha256(data).hexdigest() != sha:
        gaps.append(f"the owner's check {path} is not on disk as it was written: {back}")
    if gaps or not (base and tree):
        return gaps
    if names is None:
        return [f"git could not list what changed, so whether something runs in place of {path} is unknown"]
    tops, taken = _tops(path), _taken(path, data.decode("utf-8", "replace"))

    def read(rev, rel):
        return c._git(root, "show", f"{rev}:{rel}", timeout=30, fail="")
    for rel in sorted(set(names) - {path}):
        (kind, what), name = _shadow(rel, path, tops, taken), posixpath.basename(rel)
        if kind == "module" and "__pycache__" in rel.split("/") and not _listed(root, "HEAD", [rel]):
            kind = ""  # every run of the check leaves one beside it; only a committed one is somebody's doing
        elif kind == "config" and name in PARTS and _part(name, read(base, rel)) == _part(name, read(tree, rel)):
            kind = ""
        elif kind == "init":  # an empty one only makes the folder a package
            kind = "module" if _code(read(tree, rel)) != _code(read(base, rel)) else ""
        elif kind == "module" and _listed(root, base, [what]):
            kind = ""  # the project had it before the task: the check was proven beside it
        elif not kind and path.endswith("_test.go") and rel.endswith("_test.go") \
                and posixpath.dirname(rel) == posixpath.dirname(path) and _test_main(read(tree, rel)) and not _test_main(read(base, rel)):
            kind = "module"
        if kind:
            gaps.append(f"{rel} would decide the owner's check {path} ({KINDS[kind]}): leave it out of this task")
    return gaps + [f"{rel} is ignored by git and would decide the owner's check {path}: remove it"
                   for rel in _ignored(root, tree, path, tops, taken)]


def close_gaps(p, b, run=True):
    """What a close of b is refused for: touched(), then decide() (run) on the commit the close stands on, the lane's or, once the
    work landed there, the main checkout's. On the main checkout touched() judges only the file itself: other tasks' changes
    are on it too, and the accept judged this one's."""
    path, lane = b.meta.get("check_file"), b.meta.get("lane")
    if not path:
        return []
    root = p.root
    if not p.lane and (not lane or not os.path.isdir(lane) or os.path.lexists(os.path.join(root, path))):
        gaps = touched(b, root, tree="HEAD")
    else:
        root = p.root if p.lane else lane
        tree, base = c.worktree_tree(root), c.lane_base(root, b)
        raw = c.task_diff(root, base, "--name-only", "--no-renames", "-z", tree=tree) if tree and base else None
        gaps = touched(b, root, base=base or "HEAD", tree=tree or "HEAD", names=None if raw is None else c.git_paths(raw))
    if gaps or not run:
        return gaps
    gaps = decide(p, b, root)
    if gaps and _uncommitted(b, root):
        gaps[0] = f"commit the work first: {root} holds changes of this task that are not committed, and only a commit is judged. {gaps[0]}"
    return gaps


# --- the way out

def _without_criterion(b, n):
    """Take criterion n and its evidence out of the brief and renumber the later ones, their evidence with them."""
    lines, k = [], 0
    for line in b.section("Acceptance criteria").splitlines():
        if c._AC_RE.match(line):
            k += 1
            if k == n:
                continue
        lines.append(line)
    b.set_section("Acceptance criteria", "\n".join(lines) + "\n")
    kept, dropped = [], 0
    for line in b.section("Verification evidence").splitlines():
        m = c._EV_RE.match(line)
        if m and m[1] == "ac" and int(m[2]) == n:
            dropped += 1
            continue
        if m and m[1] == "ac" and int(m[2]) > n:
            line = line[:m.start(2)] + str(int(m[2]) - 1) + line[m.end(2):]
        kept.append(line)
    if b.section("Verification evidence").strip():
        b.set_section("Verification evidence", "\n".join(kept) + "\n")
    return dropped


def withdraw(p, b, args):
    """`sampo task prove ID --withdraw-check "<why>"`: the user or the lead takes back a check that is wrong about the work. Its
    criterion, that criterion's evidence and every recorded value go together, the file leaves the lane, and the reason stays:
    in the log, in the ledger and in the close's own warnings. A builder would clear its own refusal, so a call from a lane or
    from a builder's session is refused, by the rule of `sampo task step ID unchanged`."""
    from sampo import checkwriter, cli, lanes
    if c.builder_why(p) or os.environ.get("FOREMAN_DRIVE_TASK") or any(os.environ.get(k) for k in c.BUILDER_MARKS):  # T-13991: after a cd too
        raise c.PolicyError("a check is the lead's to withdraw, from the main checkout: say in your last message why it is wrong "
                            "about the work, nothing was recorded", then=f"sampo task show {b.id}")
    why = c.redact(" ".join((args.withdraw_check or "").split()))
    if len(why) < 10:
        raise cli.UsageError("--withdraw-check needs the reason: what the check gets wrong about the owner's words")
    path, blob, lane = b.meta.get("check_file"), b.meta.get("check_blob"), b.meta.get("lane")
    if not path:
        raise cli.UsageError(f"{b.id} has no check to withdraw")
    if b.status in c.CLOSED:
        raise cli.UsageError(f"{b.id} is {b.status}")

    def put(x):
        if x.meta.get("check_file") != path or x.status in c.CLOSED:
            raise c.PolicyError(f"{x.id} changed meanwhile: nothing was withdrawn", then=f"sampo task show {x.id}")
        n = next((n for n, v in x.verify_cmds() if v and v == x.meta.get("check_cmd")), None)
        gone = _without_criterion(x, n) if n else 0
        for k in KEYS:
            x.meta.pop(k, None)
        x.meta.update(check_withdrawn=f"{c.now()}: {why}", check_withdrawn_file=path, check_withdrawn_key=checkwriter._key(p, x))
        x.append_log(f"the owner's check {path} was withdrawn, with its criterion {n or '(already gone)'} and {gone} run(s) of it: {why}")
    cli.mutate(p, b.id, put, "check_withdrawn", {"path": path, "why": c.fit(why, 300)})
    left = ""
    if lane and os.path.isdir(lane) and blob and checkwriter._held(lane, path):
        for git in (("rm", "-q", "-f", "--", path), (*c.SAMPO_IDENT, "commit", "-q", "--no-verify", "-m",
                                                     f"{b.id} The owner's check is withdrawn", "--", path)):
            got = lanes._lane_git(lane, *git)
            if got.returncode:
                left = f" The file is still in {lane}: remove it there ({c.fit((got.stderr or got.stdout).strip(), 160)})."
                break
    return cli.out(args, {"id": b.id, "withdrawn": path, "why": why, "left": bool(left)},
                   f"{b.id}: its check {path} is withdrawn, with its criterion. The close will say so: {why}.{left}")
