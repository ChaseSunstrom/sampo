"""TREE 2.2 (d), the run that decides a check: at its proof, at accept and at the close, always the same way.

trial() never runs in a builder's folder. It works on a fresh export of a commit, written blob by blob (export): no untracked
file, no compiled copy, no attribute or filter applied; a link that ends inside the project is a link there too. What an export
leaves out it names, and checkguard refuses a change of it: the tree that is judged is the tree that is merged. The check itself
comes from the caller, never from the tree. Each run has its own empty home and its own empty place for compiled files, no
network, and only the environment set here; and it needs Sampo's job sandbox. What no longer decides anything: a conftest, a
pytest or tox config, an __init__.py, another Go test file beside the check, a module at the project's root with a standard
module's name.

An exit code is not believed. A run passed only when the runner names every test that ran, and each report carries a value drawn
for this one run, which nobody can write into the project beforehand:
- Python: RUNNER below runs the file under unittest (the only kind of Python check there is) and writes the names with the value.
  The standard library is searched before the project, and the framework is compared with what it was before the project loaded:
  that finds a project that changes it, not one that means to hide it.
- Go and Rust: each test function is renamed with the value, and the language's own runner names it.
- any other language (sh): the value is written into the CHECK lines the script prints.
- JavaScript: node's own runner, a process beside the one that runs the check, names the tests. No value is in the report: what
  the check's process prints reaches it only as a comment. node's assert is frozen before the project loads.

Known limit, for every language: the code under test runs while the check runs, and in Python, Go and Rust in its process. Code
written to find the value or the check at run time and forge a report is not caught here: it stands in the diff for the review.
"""
import contextlib
import json
import os
import posixpath
import pwd
import re
import secrets
import shutil
import stat
import subprocess
import tempfile
from collections import namedtuple

from sampo import core as c

RUN_S = 300  # seconds one run of a check may take
EXPORT_S = 120  # seconds one read of git for an export may take
OUT_MAX = 200_000  # characters of a run's output that are judged: its head and its tail

Run = namedtuple("Run", "state why failing passing")  # state: "failed" (by assertion), "passed" or "broken"
Spec = namedtuple("Spec", "lang path top name")  # top: the folder of its go.mod or Cargo.toml; name: a Go test's prefix


class CannotRun(RuntimeError):
    """The machine can't run a check safely now: no verdict about the check or the work."""


def command(spec):
    """The command a builder runs and the task's criterion holds. It decides nothing by itself: trial() does."""
    import shlex
    path, top, q = spec.path, spec.top, shlex.quote
    if spec.lang == "python":
        return f"python3 -m unittest -v {q(path)}"
    if spec.lang == "node":
        return f"node --test --test-reporter=tap {q(path)}"
    if spec.lang == "go":
        return f"go {'-C ' + q(top) + ' ' if top else ''}test -v -count=1 -run {spec.name} {q(_inner(spec))}"
    if spec.lang == "rust":
        return (f"cargo test --offline {'--manifest-path ' + q(top + '/Cargo.toml') + ' ' if top else ''}"
                f"--test {posixpath.basename(path)[:-3]}")
    return f"sh {q(path)}"


def _inner(spec):
    """The Go package of the check, from its module's folder."""
    inner = posixpath.relpath(posixpath.dirname(spec.path) or ".", spec.top or ".")
    return "." if inner == "." else "./" + inner


# --- telling an assertion from a crash

def _broken(why):  # a test's name or a file's can hold what a run computed
    return Run("broken", said(why), frozenset(), frozenset())


def said(text, n=None):
    """What a run printed, as it may be kept: no secret, private name or path of this machine, and only then cut to n: a cut in
    the middle of one would leave its other half."""
    text = c.redact_display(c.redact(text))
    return c.fit(text, n) if n else text


def _own(names, value):
    """The names without this run's value, or None when one lacks it: it was not the check that reported it."""
    tail = "_" + value
    return frozenset(n[:-len(tail)] for n in names) if all(n.endswith(tail) for n in names) else None


def _verdict(failing, passing):
    if failing is None or passing is None:
        return _broken("a test that is not the check's reported a result")
    if not failing and not passing:
        return _broken("no tests ran")
    return Run("failed" if failing else "passed", "", frozenset(failing), frozenset(passing))


def _python(code, out, value):
    got = re.findall(rf"(?m)^SAMPO-RESULT {value} (.*)$", out)
    try:
        res = json.loads(got[0]) if len(got) == 1 else None
    except ValueError:
        res = None
    if res is None:
        return _broken("the run ended before it could report its tests")
    if res["patched"]:
        return _broken(f"the project changes the test framework itself ({', '.join(res['patched'])})")
    if res["errors"]:
        name, why = res["errors"][0]
        return _broken(f"{name} stops with an error before its assertion: {said(why, 160)}")
    if res["odd"]:
        return _broken(f"{res['odd'][0]} is skipped or expected to fail")
    if res["foreign"]:
        return _broken(f"the check loads {', '.join(res['foreign'])}, neither the project's nor the standard library's")
    failing = frozenset(res["failed"])
    if len(set(res["ran"])) != len(res["ran"]) or not failing <= set(res["ran"]):
        return _broken("a test reported twice, or one that never started")
    return _verdict(failing, frozenset(res["ran"]) - failing)


def _go(code, out, value):
    if re.search(r"\[(?:build|setup) failed\]|(?m:^panic: )|no test files|no tests to run|(?m:^\s*--- SKIP: )", out):
        return _broken("it did not build, panicked, skipped or ran no test")
    rows = lambda word: [n for n in re.findall(rf"(?m)^--- {word}: (\S+)", out)]  # noqa: E731 - a subtest is indented
    got = _verdict(_own(rows("FAIL"), value), _own(rows("PASS"), value))
    return got if got.state == "broken" or code == (1 if got.failing else 0) else _broken("the exit code and the tests disagree")


def _rust(code, out, value):
    rows = re.findall(r"(?m)^test result: \w+\. (\d+) passed; (\d+) failed; (\d+) ignored;", out)
    if len(rows) != 1:
        return _broken("it did not build, or no test ran")
    ok, bad, left = (int(x) for x in rows[0])
    named = lambda word: re.findall(rf"(?m)^test (\S+) \.\.\. {word}$", out)  # noqa: E731
    if left or len(named("FAILED")) != bad or len(named("ok")) != ok:
        return _broken("a test is ignored, or the count and the names disagree")
    # a panic is an assertion only when it says so: unwrap() on an error is a crash of the test
    panics = re.findall(r"panicked at (.*)\n(.*)", out)
    if bad and (len(panics) < bad or any(not re.search(r"assertion .*failed", a + " " + b) for a, b in panics)):
        return _broken("a test panics on something other than an assertion")
    got = _verdict(_own(named("FAILED"), value), _own(named("ok"), value))
    return got if got.state == "broken" or bool(code) == bool(got.failing) else _broken("the exit code and the tests disagree")


def _node(code, out, value):
    if re.search(r"(?m)^# (?:skipped|todo|cancelled) [1-9]", out):
        return _broken("a test is skipped, cancelled or left to do")
    failing, passing = set(), set()
    for m in re.finditer(r"(?m)^( *)(not ok|ok) \d+ - (.+)\n\1  ---\n((?:\1  .*\n|\s*\n)*?)\1  \.\.\.$", out):
        word, name, detail = m[2], m[3], m[4]
        if re.search(r"\.[cm]?[jt]s$", name):  # the file itself: node reports one with no test in it as a passed test
            if word == "not ok":
                return _broken("the file stops before any test")
        elif word == "ok":
            passing.add(name)
        elif "failureType: 'subtestsFailed'" not in detail:
            if not re.search(r"(?m)^ +code: 'ERR_ASSERTION'$", detail):
                return _broken(f"{said(name, 80)} stops with an error before its assertion")
            failing.add(name)
    if bool(code) != bool(failing):
        return _broken("the exit code and the tests disagree")
    return _verdict(failing, passing - failing)


def _lines(code, out, value):
    failing = frozenset(re.findall(rf"(?m)^CHECK {value} FAILED: (.+)$", out))
    passing = frozenset(re.findall(rf"(?m)^CHECK {value} PASSED: (.+)$", out))
    if not failing and not passing:
        return _broken("it prints no CHECK FAILED or CHECK PASSED line")
    if code not in (0, 1) or bool(code) != bool(failing) or failing & passing:
        return _broken("the exit code and the CHECK lines disagree")
    return _verdict(failing, passing)


# Runs in the sandbox, isolated (-I: no user site, no PYTHON* variable, the folder it starts in not on the path) and without
# compiled files. argv: the project's root, the check's path in it. stdin: this run's value. All of it lives in one function:
# the project finds neither the value nor the report under __main__. Result and the framework are compared with what they were.
RUNNER = r'''
def run():
    import os, sys
    value = sys.stdin.readline().strip()
    os.dup2(os.open(os.devnull, os.O_RDONLY), 0)
    report = os.dup(1)
    import ast, json, traceback, types, unittest, unittest.mock
    root, rel = os.path.realpath(sys.argv[1]), sys.argv[2]
    first = [p for p in sys.path if "site-packages" not in p and "dist-packages" not in p]
    sys.path[:] = first + [root] + [p for p in sys.path if p not in first]
    res = {"ran": [], "failed": [], "errors": [], "odd": [], "patched": [], "foreign": []}

    def named(test):
        return type(test).__name__ + "." + test._testMethodName if hasattr(test, "_testMethodName") else str(test)

    def said(err):
        traceback.print_exception(*err)
        return "".join(traceback.format_exception_only(err[0], err[1])).strip().splitlines()[-1][:4000]

    class Result(unittest.TestResult):
        def startTest(self, test):
            unittest.TestResult.startTest(self, test)
            res["ran"].append(named(test))

        def addFailure(self, test, err):
            said(err)
            res["failed"].append(named(test))

        def addError(self, test, err):
            res["errors"].append([named(test), said(err)])

        def addSubTest(self, test, subtest, err):
            if err is not None:
                (self.addFailure if issubclass(err[0], test.failureException) else self.addError)(test, err)

        def addSkip(self, test, reason):
            res["odd"].append(named(test))

        def addExpectedFailure(self, test, err):
            res["odd"].append(named(test))

        def addUnexpectedSuccess(self, test):
            res["odd"].append(named(test))

    frame = [Result, unittest.TestCase, unittest.TestResult, unittest.TestSuite, unittest.BaseTestSuite, unittest.TestLoader,
             unittest.case, unittest.suite, unittest.loader, unittest.result]
    now = lambda k: {n: v for n, v in vars(k).items() if not (isinstance(k, types.ModuleType) and n.startswith("__"))}
    same = lambda a, b: a.keys() == b.keys() and all(a[n] is b[n] for n in a)
    before = [now(k) for k in frame]
    try:
        path = os.path.join(root, rel)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        tree = ast.parse(text)
        module = types.ModuleType("owner_check")
        module.__file__ = path
        sys.modules["owner_check"] = module
        exec(compile(tree, path, "exec"), module.__dict__)
        unittest.TestLoader().loadTestsFromModule(module).run(Result())
        names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module and not n.level}
        for n in sorted(names - set(sys.stdlib_module_names)):
            where = getattr(sys.modules.get(n), "__file__", None)
            if where and not os.path.realpath(where).startswith(root + os.sep):
                res["foreign"].append(n)
    except BaseException as e:
        res["errors"].append(["the check file", said((type(e), e, e.__traceback__))])
    res["patched"] = [k.__name__ for k, was in zip(frame, before) if not same(now(k), was)]
    sys.stdout.flush()
    sys.stderr.flush()
    os.write(report, ("\nSAMPO-RESULT " + value + " " + json.dumps(res) + "\n").encode())
    os._exit(0)


run()
'''


# --- the tree

def bad_path(rel):
    """Why rel is no plain path inside the project, or ''."""
    if not isinstance(rel, str) or not rel or rel != os.path.normpath(rel) or os.path.isabs(rel) or "\\" in rel \
            or any(x in ("..", ".git", "") for x in rel.split("/")) or re.search(r"[\x00-\x1f\x7f]", rel):
        return f"{c.plain(str(rel))[:80]!r} is no plain path inside the project"
    return ""


def compiled(rel):
    """Whether rel is a compiled Python file: it can run in place of the source beside it."""
    return rel.endswith((".pyc", ".pyo")) or "__pycache__" in rel.split("/")


def _git(root, *args, **kw):
    """What one read of the repository prints, as bytes: none of the caller's GIT_ variables, and no stand-in for an object
    (git replace)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {"GIT_NO_REPLACE_OBJECTS": "1"}
    try:
        got = subprocess.run(c.git_argv(root, "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *args),
                             timeout=EXPORT_S, env=env, **{"stdout": subprocess.PIPE, "stderr": subprocess.DEVNULL, **kw})
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        raise CannotRun(f"git could not read the repository ({type(e).__name__})") from None
    if got.returncode:
        raise CannotRun(f"git could not read {c.plain(str(args[-1]))[:60]}")
    return got.stdout


def tree_of(root, rev):
    """The id of the tree the commit rev really has."""
    if not re.fullmatch(r"\w[\w./-]*", str(rev or "")):
        raise CannotRun("no commit is named")
    return _git(root, "rev-parse", "--verify", "-q", f"{rev}^{{tree}}").decode().strip()


def _blobs(root, oids):
    """The bytes of each object, in order."""
    from sampo import redfirst
    with tempfile.TemporaryFile() as asked, tempfile.TemporaryFile() as held:
        asked.write(b"".join(oid.encode() + b"\n" for oid in oids))
        asked.seek(0)
        _git(root, "cat-file", "--batch", stdin=asked, stdout=held)
        if held.tell() > redfirst.ARCHIVE_MAX + redfirst.TAR_SLACK:
            raise CannotRun("the project holds more than the scratch cap")
        held.seek(0)
        for oid in oids:
            head = held.readline().split()
            if len(head) != 3 or head[0] != oid.encode() or head[1] != b"blob":
                raise CannotRun(f"git could not read the object {oid[:12]}")
            yield held.read(int(head[2]))
            held.read(1)


def _stays(rel, links, left):
    """Whether the link rel, followed through every other link of the tree, ends inside the project, outside its .git and at
    nothing an export leaves out: written as a link there, it would lead nowhere while the merged one leads to that. Nor may it
    pass through a .cargo or climb (`..`) out of where another link led it: _as_at_base and _unlinked put a folder in such a
    link's place, and the same climb would then end elsewhere than in the merged tree."""
    at, todo, hops, floor = [], rel.split("/"), 0, 0
    while todo:
        x = todo.pop(0)
        if x is None:  # a link's own text ends here: what follows it may not climb above this
            floor = len(at)
            continue
        if x in ("", "."):
            continue
        if x.lower() == ".git" or hops and x.lower() == ".cargo" or x == ".." and len(at) <= floor:
            return False
        if x == "..":
            at.pop()
            continue
        at.append(x)
        here = "/".join(at)
        if here in left or compiled(here):
            return False
        to = links.get(here)
        if to is not None:
            hops += 1
            if to.startswith("/") or hops > 40:
                return False
            at.pop()
            todo, floor = [*to.split("/"), None, *todo], 0
    return True


def withheld(root, rel):
    """Why an export of the project at root leaves out a file of that name, or ''."""
    from sampo import lanes
    return ("a name that is no plain path" if bad_path(rel) else "a compiled file" if compiled(rel) else
            "a name that says it holds a secret" if lanes.is_credential(os.path.join(root, rel)) else "")


def _listing(root, rev):
    """What the commit or tree rev holds: files [(path, runs, id)], links {path: target}, and left {path: (why, mode and id)}, what
    no export holds."""
    files, ids, left = [], {}, {}
    for row in _git(root, "ls-tree", "-r", "-z", "--full-tree", rev).split(b"\0"):
        if not row:
            continue
        meta, _, name = row.partition(b"\t")
        mode, _, oid = meta.decode().split()
        rel = os.fsdecode(name)
        why = "a submodule" if mode == "160000" else withheld(root, rel)
        if why:
            left[rel] = (why, f"{mode} {oid}")
        elif mode == "120000":
            ids[rel] = oid
        else:
            files.append((rel, mode == "100755", oid))
    links = {rel: os.fsdecode(to) for rel, to in zip(ids, _blobs(root, list(ids.values())))} if ids else {}
    out = {rel for rel in links if not _stays(rel, links, left)}
    left |= {rel: ("a link out of the project, through .cargo, up through another link or to a file left out", f"120000 {ids[rel]}") for rel in out}
    return files, {rel: to for rel, to in links.items() if rel not in out}, left


def left_out(root, rev):
    """{path: (why, mode and id)} of what no run on rev holds as it is: what an export leaves out, and each link _unlinked copies."""
    from sampo import sandbox
    _, links, left = _listing(root, rev)
    return left | {n: ("a link, which a run is given as a copy", f"120000 {links[n]}") for n in sandbox.PROTECTED if n in links}


def named(left):
    """A few of the left-out paths with the reason each is, for a refusal."""
    return c.joinmore([f"{c.plain(rel)[:80]} ({why})" for rel, (why, _) in sorted(left.items())], 4)


def _inside(path, root):
    return path == root or path.startswith(root + os.sep)


def _write(tree, rel, data=None, *, link=None, runs=False, fresh=False):
    """The one way anything is written in a copy of the project: a file (data), a link, or nothing in rel's place. Its folder is
    looked up through the links there are now, must lie in the copy, and is then opened from the copy's root, no step through a
    link. CannotRun when a link leads it out: another took a folder's place since the export looked. fresh: rel must be new."""
    root = os.path.realpath(tree)
    folder = os.path.realpath(os.path.join(root, os.path.dirname(rel)))
    if not _inside(folder, root):
        raise CannotRun(f"{c.plain(rel)[:80]} leads out of the project through a link")
    flags, gone = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, data is None and link is None
    at, name = os.open(root, flags), os.path.basename(rel)
    try:
        for x in folder[len(root) + 1:].split(os.sep) if folder != root else ():
            if not gone:
                with contextlib.suppress(FileExistsError):
                    os.mkdir(x, dir_fd=at)
            deeper = os.open(x, flags, dir_fd=at)
            os.close(at)
            at = deeper
        if not fresh:
            with contextlib.suppress(FileNotFoundError):
                if stat.S_ISDIR(os.lstat(name, dir_fd=at).st_mode):
                    shutil.rmtree(name, dir_fd=at)
                else:
                    os.unlink(name, dir_fd=at)
        if link is not None:
            os.symlink(link, name, dir_fd=at)
        elif data is not None:
            with open(os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o666, dir_fd=at), "wb") as f:
                f.write(data)
                if runs:
                    os.fchmod(f.fileno(), 0o755)
    except FileNotFoundError:
        if not gone:  # a folder that is not there holds nothing to remove
            raise
    finally:
        os.close(at)


def _copy(src, tree, rel):
    """The plain file src, looked up to its real place already, as rel in the copy."""
    with open(os.open(src, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC), "rb") as f:
        _write(tree, rel, f.read(), runs=os.access(src, os.X_OK))


def _links_stay(tree):
    """CannotRun when a link of the copy leads out of it now: the export looked at it, and a folder it passes was replaced since."""
    root = os.path.realpath(tree)
    for folder, dirs, names in os.walk(root):
        for one in (os.path.join(folder, n) for n in dirs + names):
            if os.path.islink(one) and not _inside(os.path.realpath(one), root):
                raise CannotRun(f"the link {c.plain(os.path.relpath(one, root))[:80]} leads out of the project once another link is a copy")


def export(root, rev, dest):
    """Every file of the commit or tree rev under dest, byte for byte as git holds it: `git archive` would obey the tree's own
    .gitattributes, so what a builder writes there could make the tested files differ from the merged ones. A link that ends
    inside the project is written as a link. Returns {path: (why, mode and id)} of what is left out."""
    files, links, left = _listing(root, rev)
    try:
        for (rel, runs, _), data in zip(files, _blobs(root, [oid for _, _, oid in files])):
            _write(dest, rel, data, runs=runs, fresh=True)
        for rel, to in links.items():  # last: nothing is written through one
            _write(dest, rel, link=to, fresh=True)
    except (OSError, ValueError) as e:
        raise CannotRun(f"{str(rev)[:12]} could not be exported ({type(e).__name__})") from None
    return left


def _unlinked(tree):
    """The job sandbox mounts something on each of sandbox.PROTECTED, and bubblewrap can't mount on a link: such a link of the tree
    becomes a plain copy of what it leads to. Done for each run, after an answer's files are laid: the copy holds them too. A link
    inside the copied folder leads where it led. Where each one leads is looked up before the first is replaced: another can pass
    through it."""
    from sampo import sandbox
    tree = os.path.realpath(tree)
    leads = {n: os.path.realpath(os.path.join(tree, n)) for n in sandbox.PROTECTED if os.path.islink(os.path.join(tree, n))}
    for name, src in leads.items():
        if not _inside(src, tree):
            raise CannotRun(f"the link {name} leads out of the project")
        _write(tree, name)
        if os.path.isfile(src):
            _copy(src, tree, name)
        for folder, dirs, names in os.walk(src) if os.path.isdir(src) else ():
            to = os.path.normpath(os.path.join(name, os.path.relpath(folder, src)))
            for n in dirs + names:
                one = os.path.join(folder, n)
                if os.path.islink(one):
                    _write(tree, os.path.join(to, n), link=os.path.relpath(os.path.realpath(one), os.path.join(tree, to)))
                elif n in names:
                    _copy(one, tree, os.path.join(to, n))


_CARGO_CONFIG = re.compile(r"(?:^|/)(?:\.cargo/config(?:\.toml)?|rust-toolchain(?:\.toml)?)$")


def _as_at_base(tree, clean):
    """Cargo reads who runs a test, and with which compiler, from files in the project: they are the ones from before the work. A
    link among them, or a linked .cargo, becomes the plain files it led to then: what it leads to now may be the builder's."""
    old = os.path.realpath(clean)
    for top in (os.path.realpath(tree), old):
        for folder, dirs, names in os.walk(top):
            for n in names + [d for d in dirs if d == ".cargo" and os.path.islink(os.path.join(folder, d))]:
                full = os.path.join(folder, n)
                rel = os.path.relpath(full, top).replace(os.sep, "/")
                if n != ".cargo" and not _CARGO_CONFIG.search(rel):
                    continue
                if top != old:
                    _write(tree, rel)
                    continue
                src = os.path.realpath(full)
                held = [(src, rel)] if os.path.isfile(src) else [
                    (os.path.realpath(os.path.join(d, x)), os.path.normpath(os.path.join(rel, os.path.relpath(d, src), x)))
                    for d, _, files in os.walk(src) for x in files]
                for one, to in held:
                    if _inside(one, old) and os.path.isfile(one):
                        _copy(one, tree, to)


# --- the run

def _run(tree, home, argv, value=None):
    """(exit, output) of argv in tree inside the job sandbox: no network, no credentials, only tree and home writable. value is
    given on stdin to the one runner that asks for it; any other command has nothing there. Trusted as the account holds them:
    the toolchains themselves, Go's module cache and Cargo's registry. Cargo's settings are not: its home is an empty one with
    the registry linked in, and the settings files of the folders above tree, where it looks too, are empty in the sandbox."""
    from sampo import sandbox
    real = pwd.getpwuid(os.getuid()).pw_dir
    cargo = os.path.join(home, "cargo")
    env = {"HOME": home, "LANG": "C.UTF-8", "COLUMNS": "400",
           "PATH": "/usr/local/bin:/usr/bin:/bin:" + os.path.join(real, ".cargo", "bin"),  # fixed, as callcards._spawn's jail
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": os.path.join(home, "pyc"),  # for what the check starts
           "GOTOOLCHAIN": "local", "GOPROXY": "off", "GOWORK": "off", "GOENV": "off", "GOMODCACHE": os.path.join(real, "go", "pkg", "mod"),
           "CARGO_NET_OFFLINE": "true", "CARGO_TARGET_DIR": os.path.join(home, "target"), "CARGO_TERM_COLOR": "never",
           "CARGO_HOME": cargo, "RUSTUP_HOME": os.path.join(real, ".rustup")}
    given = {"stdin": subprocess.DEVNULL} if value is None else {"input": value + "\n"}
    above, hide = os.path.realpath(tree), []
    try:  # Cargo's part for every language: a Python or shell check can start cargo too
        while above != os.path.dirname(above):
            above = os.path.dirname(above)
            hide += [f for f in (os.path.join(above, ".cargo", n) for n in ("config", "config.toml")) if os.path.isfile(f)]
        os.mkdir(cargo)
        for n in ("registry", "git"):
            if os.path.isdir(os.path.join(real, ".cargo", n)):
                os.symlink(os.path.join(real, ".cargo", n), os.path.join(cargo, n))
        r = sandbox.run(argv, tree, writes=(home,), cwd=tree, env=env, hide=hide, timeout=RUN_S, stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, text=True, errors="replace", **given)
    except subprocess.TimeoutExpired:
        return 124, ""
    except (sandbox.Unavailable, OSError, ValueError) as e:
        raise CannotRun(f"no sandbox to run the check in: {c.fit(str(e), 160)}") from None
    if r.returncode and re.match(r"bwrap: ", r.stdout):
        raise CannotRun(f"the sandbox failed: {c.fit(r.stdout, 160)}")
    out = r.stdout
    return r.returncode, out if len(out) <= OUT_MAX else out[:OUT_MAX // 2] + "\n[...]\n" + out[-OUT_MAX // 2:]


# node hands every module the same assert object: frozen before the project loads, it can't be replaced by one that never fails
_FROZEN = "data:text/javascript,import%20a%20from%20%22node:assert%22;Object.freeze(a.strict);Object.freeze(a)"
_RUST_TEST = re.compile(rf"({c.RUST_TEST}\s*(?:#\[[^\]]*\]\s*)*(?:pub\s+)?(?:async\s+)?fn\s+)(\w+)")


def _marked(spec, text, value):
    """(the check's path, its text, argv) for one run: the value of this run goes into every name it will report."""
    if spec.lang == "python":
        return spec.path, text, ["python3", "-I", "-B", "-X", "utf8", "-c", RUNNER, ".", spec.path]
    if spec.lang == "go":
        return spec.path, re.sub(rf"\b({re.escape(spec.name)}\w*)\b", rf"\1_{value}", text), [
            "go", *(["-C", spec.top] if spec.top else []), "test", "-v", "-count=1", "-run", f"^{spec.name}", _inner(spec)]
    if spec.lang == "rust":  # the file too: no [[test]] of the project can name it
        target = f"{posixpath.basename(spec.path)[:-3]}_{value}"
        return posixpath.join(posixpath.dirname(spec.path), target + ".rs"), _RUST_TEST.sub(rf"\1\2_{value}", text), [
            "cargo", "test", "--offline", "--manifest-path", posixpath.join(spec.top, "Cargo.toml"), "--test", target]
    if spec.lang == "node":
        return spec.path, text, ["node", "--import", _FROZEN, "--test", "--test-reporter=tap", spec.path]
    return spec.path, re.sub(r"\bCHECK (PASSED|FAILED):", rf"CHECK {value} \1:", text), ["sh", spec.path]


_READ = {"python": _python, "go": _go, "rust": _rust, "node": _node, "sh": _lines}


def trial(clean, spec, text, *, over=None, base=None):
    """(Run, output) of the check `text` on a copy of the exported tree `clean`, with the files `over` ({path: text, None for
    a removed one}) laid on it. base: the export from before the work, for Cargo's own settings (None: clean is that)."""
    top = os.path.dirname(clean)
    value = secrets.token_hex(12)
    path, marked, argv = _marked(spec, text, value)
    tree, home = tempfile.mkdtemp(prefix="run-", dir=top), tempfile.mkdtemp(prefix="home-", dir=top)
    try:
        shutil.copytree(clean, tree, symlinks=True, dirs_exist_ok=True)
        for rel, body in (over or {}).items():
            if not compiled(rel):
                _put(tree, rel, body)
        if spec.lang == "rust":
            _as_at_base(tree, base or clean)
        if spec.lang == "go":  # a TestMain or an init of another test file would run before the check, or instead of it
            folder = os.path.join(tree, posixpath.dirname(path))
            for n in os.listdir(folder) if os.path.isdir(folder) else ():
                if n.endswith("_test.go"):
                    _write(tree, posixpath.join(posixpath.dirname(path), n))
        _put(tree, spec.path, None)
        _put(tree, path, marked)
        _unlinked(tree)
        _links_stay(tree)
        code, out = _run(tree, home, argv, value if spec.lang == "python" else None)
        got = _broken("it timed out") if code == 124 else _broken("the command was not found") if code in (126, 127) else \
            _broken("it was killed") if code < 0 else _READ[spec.lang](code, out, value)
        return got, said(c.plain_lines(re.sub(rf"(?m)^SAMPO-RESULT .*$|_?{value} ?", "", out)))[-2000:]
    except (OSError, ValueError) as e:
        return _broken(f"its files could not be laid out: {said(str(e), 120)}"), ""
    finally:
        shutil.rmtree(tree, ignore_errors=True)
        shutil.rmtree(home, ignore_errors=True)


def _put(tree, rel, text):
    """Write text at rel, whatever stands there; None removes it. A file keeps the executable bit of the one it replaces, and a new
    one that starts with #! gets it."""
    full = os.path.join(tree, rel)
    runs = os.access(full, os.X_OK) if os.path.isfile(full) else (text or "").startswith("#!")
    _write(tree, rel, None if text is None else text.encode("utf-8"), runs=runs)
