"""T-3380: sampo lane train, a merge queue. Reviewed lanes merge one after another in a scratch integration worktree
(never the main checkout); the project's gates run once on the result; a red run names its culprit lanes from its own
output (T-3602: _blame), bisecting by prefix only what it can't pin on one lane, each probe the red gate alone on the
red classes alone; the culprits are dropped and a narrowed confirm run checks the rest; the main checkout's branch then
fast-forwards to the gated tip.
The train's check_run carries the code tree (core.code_tree: no CHANGELOG.md, no sync mirror), so `sampo check` after
each close reuses the pass while the code is unchanged. T-3544: the full-suite gate runs only the tests the batch's
changes reach (_affected_gate); the full suite then runs on the landed merges in the background (lanes.pm_run)."""
import ast
import collections
import concurrent.futures
import contextlib
import fcntl
import functools
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import signal
import stat
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import types
import typing

from sampo import core as c
from sampo import hooksmoke, killsafe, pymerge
from sampo.lanes import CLOSE_MARK, CriterionRed, _git, _ref_ok, _verify, andon_dropped, andon_resolved, \
    clear_git_locks, cpu_env, git_lock_lines, pm_after_train, pm_record, pm_rerun_cmd, pm_wait, train_lock, \
    train_lock_closing, _pm_check

FLAKY_ROUNDS = 8  # T-4676: a hard bound on the rounds of flaky classes one train goes on past (the cap proper is per class)
CUT_RERUNS = 1  # T-4889: a suite gate cut at its deadline with nothing failed runs once more; cut again, the train stops
WT_GONE = "the train's scratch worktree was removed by something else"  # T-4728: said by the first loss and the second
PROBE_RED = "its affected tests fail with the lane merged onto the base"  # T-3642: the probe's red reason
SKIPPED = "probe skipped"  # the note a held green run leaves; the report counts by it (T-3596)
PROBE_JOBS = 3 # T-3531: pre-filter probes at once
_FAILED = re.compile(r"^(?:FAIL|ERROR): (\S+) \(([\w.]+)\)", re.M)  # unittest's red line: test (where)
_LISTED = re.compile(r"^  failed class: (\S+)", re.M)  # run.py's every red class, one per line, never-started ones too
_CUT = re.compile(r"^  not run class: (\S+)", re.M)  # T-3936: run.py's classes the deadline cut (the train runs them too)
_COUNT = re.compile(r"^FAILED \((\d+) classes", re.M)  # run.py's summary count
_ANY_RED = re.compile(r"^(?:FAIL|ERROR): |^FAILED \(|^  failed class: ", re.M)  # T-4889: a run with any of these failed something
_FIXTURES = ("setUpModule", "tearDownModule", "setUpClass", "tearDownClass")  # unittest names the module or class
_FRAME = re.compile(r'^\s*File ".*", line \d+.*$', re.M)  # a traceback frame: the test and the code on its stack
_stem = lambda t: os.path.basename(t).rsplit(".", 1)[0]  # noqa: E731  a test file's module name


_WEDGED = object()  # T-5937: build()'s merge found its scratch tree there but unable to reset


class _Lost(Exception):
    """T-4728: a scratch worktree the train made is no longer a worktree: something else removed it."""


def _lost_check(wt):
    """T-4728: raise _Lost when `wt`'s folder is gone or no longer holds a worktree (its .git file goes with it). A run in
    a vanished folder ends 127, which reads as a red base or a guilty lane: it is checked before and after each run."""
    if not os.path.exists(os.path.join(wt, ".git")):
        raise _Lost(wt)


def _rebuilding(p, what, attempt):
    """T-4728: run `attempt()`, a whole piece of work on its own scratch tree that raises _Lost when the tree goes. The
    first loss says so and runs it again on a new tree; a second raises PolicyError naming the loss, so what it was
    judging (a lane, the base) is never called red for a loss. `attempt` removes its own tree (try/finally)."""
    for n in (1, 2):
        try:
            return attempt()
        except _Lost as e:
            with contextlib.suppress(Exception):
                c.log_event(p, "lane_train_wt_gone", data={"n": n, "what": what, "tree": os.path.basename(str(e)),
                                                           **c.scratch_loss(str(e))})  # T-4735: folder, time, age, root
            if n == 1:
                print(f"sampo lane train: {WT_GONE} ({what}); rebuilding it once", file=sys.stderr)
    raise c.PolicyError(f"{WT_GONE} again ({what}): the second loss, so it stops here with nothing landed, no lane blamed "
                        "and the base not called red; run it again")


def _mod(k):
    """A red name's module: the part before its class (mod.Class.test, pkg.mod.Class), else its last part (mod)."""
    parts = k.split(".")
    return parts[max(next((n for n, x in enumerate(parts) if x[:1].isupper()), len(parts)) - 1, 0)]


def _verify_of(b):
    """T-5982: the verify commands of brief `b`'s criteria (what a lane's own tests are named by, with its diff)."""
    try:
        return [cmd for _, cmd in b.verify_cmds() if cmd]
    except Exception:  # noqa: BLE001 — a brief whose criteria can't be read names no test: its diff still counts
        return []


def _lane_own(p, tid, main=None):
    """T-5982: c.own_test_modules for the task's lane (its diff against the main checkout's HEAD, its verify commands), or
    None when it can't be told (no brief, no lane, a diff that fails): every test then counts as the lane's, so no
    known-red wait, base-red excuse or baseline excuse applies (fails closed)."""
    from sampo import lanes
    try:
        b = c.find_brief(p, tid)
        path = (b.meta.get("lane") or "") if b else ""
        if not b or not path or not os.path.isdir(path):
            return None
        tip = _git(path, "rev-parse", "HEAD").stdout.strip()
        if not tip:
            return None
        root = main or p.root
        base = b.meta.get("base") or "HEAD"  # a merged lane (a leftover) has an empty diff against HEAD: its start commit names it
        if base == "HEAD" and _git(root, "merge-base", "--is-ancestor", tip, "HEAD").returncode == 0:
            return None  # merged, and no start commit to measure from: unknown
        return c.own_test_modules(lanes.lane_files(root, tip, base), _verify_of(b))
    except Exception:  # noqa: BLE001
        return None


_UNLISTED = ("its changed files could not be listed, so no red can be proven the base's or another lane's: it is held "
             "alone and no other lane is blamed")  # T-5982


def _unlisted(ids, owned_of):
    """T-5982: the lanes of `ids` whose own tests are unknown (owned_of(id) is None: their diff could not be listed)."""
    return [i for i in ids if owned_of(i) is None]


def _known_own(ids, owned_of):
    """T-5982: the sorted own-test modules of the lanes of `ids` whose diff is known; an unknown lane adds none (it is
    held by its own rule, _UNLISTED), so a red is never blamed on another lane for want of its list."""
    return sorted({m for i in ids if (got := owned_of(i)) is not None for m in got})


def _affected_gate(p, wt, base, checks):
    """T-3544: (the full-suite gate, the affected template, the tests the merged batch reaches) or None to run every
    gate as configured. The full suite is the gate equal to the affected template's runner with no names (`python3
    plugin/tests/run.py`); the tests are cli.affected's since the base on the merged tree, as the probes pick them,
    the rule tests among them. None: FOREMAN_FULL_GATE=1, no such gate, or nothing picked (the full suite decides).
    T-6160: the tests also take the test modules that depend on a module the batch changed (cli.dependents: an import, a
    mock.patch target, a name of its path or of its data file) in rank order, while their estimated wall (run.py's
    recorded seconds over the gate's slots) with each still fits cli.GATE_BUDGET_S (a hard stop); the rest of them run in
    the post-merge verify.
    Past half the test modules that is None, the full suite. The dependents picked, the modules read, the estimate
    and the wall are logged per train (lane_train_dependents), with the line "<n> dependents in the gate (<s> s est),
    <m> to verify"."""
    import time
    from sampo import cli
    meta = c.read_meta(p)
    tpl = meta.get("affected") or ""
    full = cli.suite_gate(p.root, tpl, checks)  # T-3566: a close checks its linked tests against this part the same way
    if os.environ.get("FOREMAN_FULL_GATE") or not full:
        return None
    dep = {}
    started = time.monotonic()
    try:
        width = cli.gate_width(tpl)  # T-6160: the slots the gate's run.py gets: the budget is wall seconds over them
        dep["budget"] = {"width": width, "limit": cli.GATE_BUDGET_S}
        _, tests, _ = cli.affected(c.Project(p.slug, wt, p.dir, p.lane), since=base, dependent=dep)
    except Exception:  # no affected command, no map or no run.py timing: the full suite decides
        return None
    picked, modules = len(dep.get("picked") or ()), int(dep.get("modules") or 0)
    skipped = bool(dep.get("skipped"))  # T-6160: past DEPENDENT_FILES changed files the map is not read at all
    over = skipped or (bool(modules) and picked > modules // 2)  # T-6160: past half the test modules, the full suite runs
    est, verify = (dep.get("budget") or {}).get("est", 0.0), len(dep.get("verify") or ())
    line = f"{picked} dependents in the gate ({est} s est), {verify} to verify"
    c.log_event(p, "lane_train_dependents", data={"picked": picked, "verify": verify, "modules": modules, "skipped": skipped,
                                                  "full": over, "est": est, "width": width,
                                                  "line": line, "wall": round(time.monotonic() - started, 2)})
    if over:
        return None
    tests = [t for t in tests if not t.endswith(tuple(meta.get("affected_by") or ()))]  # another runner's: its own gate
    return (full, tpl, tests) if tests else None


# the operator switches (tests' run.OPERATOR_SWITCHES) that change what a test or gate does; per-caller identity
# (DRIVE_TASK, QUIET, INHIBITED, GATE_HELD) and slot variables are not among them
_DIGEST_ENV = {"LOAD_GATE", "FULL_GATE", "SENTINEL", "SENTINEL_RUN", "SENTINEL_TREE", "NO_BACKGROUND", "NO_SUITE_SLOT",
               "SLOW_GATE", "NO_NET", "NO_LINK", "CONFINE", "SMOKE_RUNNER"}


def _env_digest():
    """A digest of the gate-changing switches in the FOREMAN_/SAMPO_ environment."""
    import hashlib
    import json
    env = sorted((k.split("_", 1)[1], v) for k, v in os.environ.items()
                 if k.startswith(("FOREMAN_", "SAMPO_")) and k.split("_", 1)[1] in _DIGEST_ENV)
    return hashlib.sha1(json.dumps(env).encode()).hexdigest()


def _green_path(p):
    return os.path.join(p.dir, "train_green_env.json")


def _mark_green(p):
    """Record the env of a train whose gate went green: the next train with the same env needs no base check."""
    import contextlib
    import json
    path = _green_path(p)
    with contextlib.suppress(OSError):  # a failed record only costs the next train one base check
        with open(path + ".tmp", "w") as f:
            json.dump(_env_digest(), f)
        os.replace(path + ".tmp", path)


def _base_red(p, main, base, sub, own=()):
    """T-3625: why the base's own affected tests (the batch's picks that exist on it) fail, or ''. A red base then
    stops the train in minutes, not after its full gate and bisection. It runs only when the FOREMAN_/SAMPO_
    environment differs from that of the last train whose gate went green (_mark_green), whatever its base: in
    steady state it costs nothing, and an env change that turns the base red is caught. A genuinely red base is
    still the per-lane probe's and the bisection's to name."""
    import json
    try:
        with open(_green_path(p)) as f:
            if json.load(f) == _env_digest():
                return ""
    except (OSError, ValueError):
        pass
    return _rebuilding(p, "the base probe", lambda: _base_red_once(main, base, sub, own))  # T-4728


def _base_red_once(main, base, sub, own=()):
    """_base_red's run on one scratch tree; raises _Lost when something else removes the tree (the caller reruns it once).
    T-5982 `own` (c.own_test_modules of the batch's lanes; None: unknown): a class of a lane's own test that is red on
    the base is no stop of the train here: it is judged as the lane's by the gate (a red base covers no lane that edits it)."""
    wt = c.scratch_tree("sampo-base-", main)  # T-4735: in Sampo's own scratch root, locked while this process lives
    try:
        if _git(main, "worktree", "add", "-q", "--detach", wt, base).returncode:
            return ""
        _lost_check(wt)
        ts = [t for t in sub[2] if os.path.exists(os.path.join(wt, t))]
        if not ts:
            return ""
        run = sub[1].replace("{tests}", shlex.join(ts)).replace("{names}", shlex.join(map(_stem, ts)))
        firsts = {}  # T-5047: class -> [(test, first exception line)] from the last run's record, when it left one

        def go(cmd):  # yields to the machine's load and to other work, as _probe's runs do
            c.wait_for_load("sampo lane train")
            rid = c.new_run_id(cmd)  # T-5047: stamped, so the record read below is this run's and no other's
            raw = cmd
            if shutil.which("nice"):
                cmd = "nice -n 10 bash -c " + shlex.quote(cmd)
            _lost_check(wt)
            got = c.run_command(wt, cmd, c.load_scaled(1800), run_id=rid, origin="probe")  # T-6006: metered as a probe; takes no reuse of its own (a run naming classes reuses as it always did)
            _lost_check(wt)  # a run in a vanished folder ends 127: that is the loss, not a red base
            firsts.clear()
            if rid and got[0] not in (0, 5, 124):
                firsts.update(_first_failures(wt, raw, rid))
            return got

        runs = []

        def counted():
            runs.append(1)
            return go(run)
        code, out = _measured_once(counted)  # T-3982/T-6681: a timing alone is measured again, then a WARN (one rule)
        if code not in (0, 5, 124) and len(runs) == 1:  # one flake rerun of the same affected tests
            code, out = _measured_once(counted)
        if code in (0, 5, 124):  # a run of no tests or a timeout proves nothing: the full gates decide
            return ""
        failing = [n for n in _failed(out) if not c.is_own_test(n, own)]
        if not failing and _failed(out):  # T-5982: only the lanes' own tests: the gate and the probes name them
            return ""
        return _why_red({"cmd": sub[1], "affected": ts, "failing": failing or _failed(out), "firsts": firsts,
                         "tail": out.rstrip().splitlines()[-15:]})
    finally:
        _git(main, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
        c.scratch_release(wt)


def _first_failures(root, cmd, run_id):
    """T-5047: {class: [(test, its first exception line)]} from the record the run stamped `run_id` left (run.py --last,
    T-4268; redacted and bounded), {} when `cmd` is not tests/run.py, it left no record or the record is unreadable."""
    rec = c.run_record(root, cmd, run_id)
    got = {}
    for f in (rec.get("failed") if rec else None) or []:
        if isinstance(f, dict) and f.get("class") and f.get("first"):
            line = " ".join(c.redact(str(f["first"])).split())  # one line, the redactor's
            got.setdefault(str(f["class"]), []).append((str(f.get("test") or ""), line[:160]))
    return got


def _with_first(names, firsts, n=6, per=2):
    """T-5047: `names` joined as c.joinmore does, each followed by `(test: first exception line)` of its failures in
    `firsts` (_first_failures') when the record has them, at most `per` tests a name; a name it lacks reads as before."""
    out = []
    for k in names:
        hits = [x for cls, xs in sorted((firsts or {}).items()) if _same(cls, k) for x in xs]
        shown = [f"{t}: {f}" if t else f for t, f in hits[:per]] + ([f"+{len(hits) - per} more"] if len(hits) > per else [])
        out.append(k + (f" ({'; '.join(shown)})" if shown else ""))
    return c.joinmore(out, n)


def _failing_test_line(out):
    """T-6673: the first FAIL:/ERROR: line of a red run's output, or the first "✗ name" line `claude plugin test` prints
    (the failing test's name), or ''. first_error_line gives the exception line under it, which names no test."""
    return next((ln.strip() for ln in (out or "").splitlines() if re.match(r"\s*(FAIL:|ERROR:|✗ )", ln)), "")


def _why_red(r, blame="", tail=None):
    """T-3544: a red gate run as a reason: the gate (on how many affected modules), the classes it names failing (T-5047:
    each with its failing tests and first exception lines, when the row carries `firsts`), what blamed the lane (T-3602)
    and the last 15 lines (`tail`: the blamed class's), so nobody reruns a suite to learn them."""
    s = r["cmd"] + (f" on {len(r['affected'])} affected test module(s)" if r.get("affected") else "")
    s += f", failing {_with_first(r['failing'], r.get('firsts'), 8)}" if r.get("failing") else ""
    if not r.get("failing") and r.get("out"):  # T-4703: a red run no parser reads (claude plugin test) names its first error
        first = c.first_error_line(r["out"])
        name = _failing_test_line(r["out"])  # T-6673: the failing test's name, even when the exception line is above the tail
        shown = " | ".join(dict.fromkeys(x[:200] for x in (name, first) if x))
        s += f"; first error: {shown}" if shown else ""
    s += f"; blamed: {blame}" if blame else ""
    return s + "".join("\n    " + ln for ln in (r.get("tail") if tail is None else tail) or ())


RED_FILES_CAP = 40   # T-10636: changed files a red event names
RED_SITES_CAP = 6    # T-10636: failing tests' file:line a red event names
_SITE_BYTES = 2_000_000  # a test file read for its lines is at most this big


def _red_site(root, files, name):
    """T-10636: where red test `name` (mod.Class.test, mod.Class or mod) is: 'path:line' of its test, else of its class,
    else the bare path of its module's file, or '' when no file is found. The file is one of the lane's changed files whose
    stem is the module, else plugin/tests/mod.py or tests/mod.py, read under `root` only (a link out of it is no file)."""
    parts = name.split(".")
    mod = _mod(name)
    if not re.fullmatch(r"\w+", mod) or mod not in parts:
        return ""
    rest = parts[parts.index(mod) + 1:]
    base = os.path.realpath(root)
    for rel in [f for f in sorted(files or ()) if f.endswith(".py") and _stem(f) == mod] \
            + [f"plugin/tests/{mod}.py", f"tests/{mod}.py"]:
        path = os.path.realpath(os.path.join(root, rel))
        if not path.startswith(base + os.sep) or not os.path.isfile(path) or os.path.getsize(path) > _SITE_BYTES:
            continue
        line = 0
        try:
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            cls = next((n for n in tree.body if isinstance(n, ast.ClassDef) and rest and n.name == rest[0]), None)
            if cls:
                fn = next((n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                           and len(rest) > 1 and n.name == rest[1]), None)
                line = (fn or cls).lineno
        except (OSError, SyntaxError, ValueError):
            pass
        return c.fit(c.plain(rel), 200) + (f":{line}" if line else "")
    return ""


def _red_fields(root, files, names):
    """T-10636: the extra keys of a red event, all additive: `files` (the lane's changed files, sorted, at most
    RED_FILES_CAP; `files_more` counts the rest), `sites` (the failing tests' file:line, at most RED_SITES_CAP), `rules` ({red
    name: the gap class id escapegap indexes it under}) and `rule` (the first of them) when any is indexed. {} when it
    cannot be told: a red event never fails for these keys."""
    try:
        from sampo import escapegap
        every = sorted({f for f in files or () if isinstance(f, str) and f})
        out = {"files": [c.fit(c.plain(f), 200) for f in every[:RED_FILES_CAP]]}
        if len(every) > RED_FILES_CAP:
            out["files_more"] = len(every) - RED_FILES_CAP
        names = [n for n in dict.fromkeys(names or ()) if isinstance(n, str) and n]
        out["sites"] = [s for s in (_red_site(root, every, n) for n in names[:RED_SITES_CAP]) if s]
        table = escapegap._table()
        out["rules"] = {c.fit(c.plain(n), 200): r for n in names[:RED_SITES_CAP] if (r := escapegap.rule_of(n, table))}
        if out["rules"]:
            out["rule"] = next(iter(out["rules"].values()))
        return out
    except Exception:  # noqa: BLE001
        return {}


def _log_left_out(p, i, why, cmd, failing, blamed, root, files):
    """T-10636: lane `i` left out of a merge train for `why`: its log line and the lane_train_red event (the old keys cmd,
    failing and blamed, and _red_fields' after them)."""
    from sampo import cli
    cli.mutate(p, i, lambda x, w=why: x.append_log("left out of a merge train: " + w), "lane_train_red",
               {"cmd": cmd, "failing": failing, "blamed": blamed, **_red_fields(root, files, failing)})


def _log_shape_cull(p, parked, kept, classes, trees, root):
    """T-10636: the lane_train_shape_cull event that closes a shape search: `parked` {lane: its changed files}, the lanes
    `kept` and the red classes (the old keys, and _red_fields' over every parked lane's files and the classes' names)."""
    names = [n for k in classes for n in re.split(r"[,\s]+", k) if n]
    c.log_event(p, "lane_train_shape_cull",
                data={"parked": sorted(parked), "kept": list(kept), "classes": ", ".join(classes), "trees": trees,
                      **_red_fields(root, {f for fs in parked.values() for f in fs}, names)})


def _red(out):
    """Every test name a red run fails, or [] when it can't be sure it has them all (then nothing narrows to them and
    the gate reruns whole). unittest's FAIL/ERROR lines give the class (mod.Class.test), the module or class a fixture
    failed in (setUpModule (mod)) and a module that won't import (unittest.loader._FailedTest.mod: by its name);
    run.py's `failed class:` lines add the ones that failed whole and its `not run class:` lines the ones that never started. [] when a line names nothing runnable, or
    run.py's count disagrees with its lines. A name inside another (mod.Class.test in mod.Class) is dropped."""
    got, lines = set(), _FAILED.findall(out)
    for test, where in lines:
        got.add(test if where.startswith("unittest.loader._FailedTest") else where if test in _FIXTURES
                else where.rsplit(".", 1)[0] if "." in where else "")
    listed = set(_LISTED.findall(out))
    cut = set(_CUT.findall(out))  # T-3936: classes the deadline cut: run, but not in FAILED's count
    count = _COUNT.findall(out)
    whole = len(lines) == len(re.findall(r"^(?:FAIL|ERROR): ", out, re.M)) and "" not in got  # every line read
    if (count and int(count[-1]) != len(listed)) or not (listed and count or whole):
        return []
    names = {n for n in got | listed | cut if n and not n.startswith("unittest.")}
    if any(n.startswith("unittest.") for n in listed) and not any(w.startswith("unittest.") for _, w in lines):
        return []  # run.py says a module failed to import but no line says which
    return sorted(n for n in names if not any(n.startswith(m + ".") for m in names))


def _cut(out):
    """T-4889: the classes a run's deadline cut (run.py's `not run class:` lines). They never ran, so they failed nothing:
    a train runs them again, it never probes a base on them or blames a lane for them."""
    return set(_CUT.findall(out or ""))


def _failed(out):
    """T-4889: _red's names without the ones the deadline cut: what really failed ([] when _red can't be sure)."""
    cut = _cut(out)
    return [n for n in _red(out) if n not in cut]


def _nothing_failed(row):
    """T-4889: a red row that only ran out of time: ended 124 or with cut classes, and no line says anything failed."""
    out = row.get("out") or ""
    return (row["exit"] == 124 or bool(_cut(out))) and not _ANY_RED.search(out)


def _defines(path):
    """T-4889: the names a test module defines at its top level (classes, assignments, imports, also under if/try), or
    None when that can't be told (unreadable, a syntax error, `import *`, classes made at run time: globals(), vars(),
    setattr(, exec(). A probe names
    only classes its tree has: the base lacks a class a lane adds to an old module, and tests/run.py fails a whole run
    on a name it can't match ('no test matches'), which stopped three lands on 2026-11-17."""
    import ast
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        tree = ast.parse(text)
    except (OSError, SyntaxError, ValueError):
        return None
    if any(k in text for k in ("globals()", "locals()", "vars()", "setattr(", "exec(")):  # classes made at run time
        return None
    got = set()

    def walk(body):
        for node in body:
            if isinstance(node, ast.ClassDef):
                got.add(node.name)
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                for t in node.targets if isinstance(node, ast.Assign) else [node.target]:
                    got.update(n.id for n in ast.walk(t) if isinstance(n, ast.Name))
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for a in node.names:
                    if a.name == "*":
                        raise LookupError
                    got.add((a.asname or a.name).split(".")[0])
            elif isinstance(node, (ast.If, ast.Try, getattr(ast, "TryStar", ast.Try), ast.With, ast.For, ast.While,
                                   ast.Match)):
                for part in ("body", "orelse", "finalbody"):
                    walk(getattr(node, part, None) or [])
                for h in [*(getattr(node, "handlers", None) or []), *(getattr(node, "cases", None) or [])]:
                    walk(h.body)
    try:
        walk(tree.body)
    except LookupError:
        return None
    return got


@functools.lru_cache(maxsize=None)
def _machine_patterns():
    """T-4658: (doctor's disk FAIL line, any other failing line), both built from doctor's own rendering (doctor.result_line
    and its DISK name), so the late matcher can't drift from the line doctor prints. T-4652: doctor's disk line is the
    machine's fail line. doctor loads here, not at import: a train reads it only at a red gate."""
    from sampo import doctor
    head = doctor.result_line(doctor.Result(doctor.DISK, "FAIL", "")).rstrip()
    fail = re.compile(rf"^{re.escape(head)}\b.*$", re.M)
    other = re.compile(rf"^(?:FAIL|ERROR)(?::|[ \t]+(?![ \t]*{re.escape(doctor.DISK)}\b))", re.M)
    return fail, other


def _machine_only(out):
    """T-4652: True when a red run's only failing line is doctor's disk FAIL: a machine condition, the same whatever the
    code is, never a red base. Any other failing line (a test, another doctor check) makes it a code failure."""
    fail, other = _machine_patterns()
    return bool(fail.search(out)) and not other.search(out)


@functools.lru_cache(maxsize=None)
def _timing_pattern():
    """T-3982: doctor's hook latency FAIL line, rendered by doctor itself (the same rendering the matcher and the report
    share). A p95 over its budget is the machine's load when the bench ran on a busy box, so it is no code failure."""
    from sampo import doctor
    head = doctor.result_line(doctor.Result("hook latency", "FAIL", "")).rstrip()
    return re.compile(rf"^{re.escape(head)}\b.*$", re.M)


def _ended_early(code, out):
    """A run that ended at its deadline (124, or the 'timed out after' _run_bash appends) or by a signal (a negative code,
    or above 128) gave no verdict, whatever its output says: it is never a timing."""
    return code in (124,) or code < 0 or code > 128 or "timed out after" in out


def _timing_only(out, code=1):
    """T-3982: True when a red run's failing lines are doctor's hook latency FAIL and nothing else. Any other FAIL or ERROR
    line (a test, a disk or other doctor check) makes it a red of its own, and so does a run cut at its deadline."""
    if _ended_early(code, out):
        return False
    timing = _timing_pattern()
    rest = timing.sub("", out)  # a traceback is a crash of its own, whatever the lines above say (T-3982 review)
    report = re.search(r"^(?:PASS|WARN)  \S", rest, re.M)  # T-6681 review: a timing is doctor's line, in a doctor report with its other rows
    failed = re.search(r"^\s*(?:FAILED|FAIL|ERROR)\b|^\s*failed class: |\b[1-9]\d* (?:failed|failing)\b|^Traceback \(most recent call last\)", rest, re.M)  # T-6681 review: run.py's marker
    return bool(timing.search(out) and report) and not failed  # T-6681 review: a runner indents its FAIL rows


def _hook_over_budget():
    """T-6681 review: the timing is measured by the gate, never read from a test's output (a test can print doctor's lines
    and exit red). True when the hook bench, run now, has a fixture over its budget. FOREMAN_DOCTOR_BENCH=0 (no bench):
    never a timing, so the red stands."""
    if os.environ.get("FOREMAN_DOCTOR_BENCH") == "0":
        return False
    from sampo import doctor
    return bool(doctor.hook_over(3))


def _timing_green(out, code):
    """T-3982: the exit a red run counts as: 0 when its only failure is doctor's hook latency (_timing_only) and the gate's
    own bench is over budget (_hook_over_budget), else code."""
    return 0 if code and _timing_only(out, code) and _hook_over_budget() else code


def _measured_once(run, mark=None):
    """T-3982: run() -> (exit, output). A red only on doctor's hook latency line is run once more; still only that timing
    and the gate's own bench over budget (_timing_green), it is green, with a WARN line on stderr: the doctor line stays in
    sampo doctor, and a timing never leaves a lane out or pins a file. A run cut at its deadline stays red. mark (a dict):
    set timing_warn when that green is a WARN, so the gate's row says it."""
    code, out = run()
    if code and _timing_only(out, code):
        code, out = run()
        if code and _timing_green(out, code) == 0:
            print("WARN: hook latency alone failed twice (a loaded box): the run counts green, sampo doctor shows the timing",
                  file=sys.stderr, flush=True)
            if mark is not None:
                mark["timing_warn"] = True
            return 0, out
    return code, out


def _machine_refusal(p, out):
    """T-4652: the refusal for a gate red only on the machine: it names the disk line, and that no base or lane is
    blamed (nothing is dropped for it; the train stops and the gate can run again once the disk has room)."""
    line = c.fit(_machine_patterns()[0].search(out).group(0).strip(), 200)
    c.log_event(p, "lane_train_machine", data={"line": line})
    return c.PolicyError(f"refused: the machine, not the base or a lane, fails the gate: {line}; no lane dropped for it, "
                         "nothing landed: free disk space (sampo tidy shows what Sampo could free) and run it again")


def machine_stop(p):
    """T-4652: the refusal a train gives before it merges or tests anything when the machine fails every gate whatever
    the code is: the disk at doctor's fail level (under 5 GB free, lanes.disk_level). The line is doctor's own (the free
    space, what Sampo could free and its verb). '' at warn or ok, and when the disk can't be read: those trains run."""
    from sampo import doctor, lanes
    try:
        u = lanes.disk_usage(c.state_dir())
    except OSError:
        return ""
    if lanes.disk_level(u) != "fail":
        return ""
    r = doctor.check_disk(verdict=True)  # T-4658: the refusal needs the free space, not what could be freed (sized: 10 s)
    if r.status != "FAIL":
        return ""
    detail = r.detail if "sampo tidy" in r.detail else r.detail + "; sampo tidy shows what Sampo could free"
    c.log_event(p, "lane_train_machine", data={"free": int(u.free)})
    return f"refused before any merge or test: the machine, not the code, fails every gate: {detail}"


def paused_stop(p):
    """T-5044: the refusal a train or a land gives before it merges or tests anything while Sampo is paused (the
    machine-wide pause or this project's own: ahead.paused). A pause refuses the gate runs, and the train reads a refused
    gate as a red base, so it stops here, saying the pause did it. Nothing is merged, parked or dropped for it, and the
    pause is the user's hold: it is named, never bypassed. '' when not paused."""
    from sampo import ahead
    if not ahead.paused(p):
        return ""
    c.log_event(p, "lane_train_paused", data={})
    if c.panicked():
        return ("refused before any merge or test: Sampo is paused, and a pause stops the gates, so no base or lane can "
                "be judged; nothing was merged, parked or dropped: resume first (sampo pause off; sampo pause says whose "
                "it is), then run it again")
    return ("refused before any merge or test: this project is paused, the user's hold on it (the gates themselves "
            "would run); nothing was merged, parked or dropped: resume first (sampo pause off; sampo pause says whose "
            "it is), then run it again")


def _texts(out, names):
    """T-3602: {red name: its failure text}. unittest's and run.py's ==== rules split the output; a block belongs to
    the names in its first two lines (`==== mod.Class`, `FAIL: test (mod.Class.test)`); a name heading none gets it all."""
    blocks = re.split(r"(?m)^(?====)", out)
    heads = lambda k, b: re.search(rf"(?<![\w.]){re.escape(k)}(?!\w)", "\n".join(b.splitlines()[:2]))  # noqa: E731  # not a list: a block's two head lines
    return {k: "".join(b for b in blocks if heads(k, b)) or out for k in names}


def _blame(out, names, ids, diff, reach, explained=None, who=None):
    """T-3602: who broke the gate, from its red run alone: {lane id: (why, red name)} for each red name (the whole
    output when it names none) one lane alone explains. Rules, strongest first, each narrowing the lanes the one
    before matched: (a) the failure text names a file the lane's diff changed (traceback frames aside: they name the
    test and the code on the stack, not the fault); (c) the lane changed the failing test; (b) its diff reaches the
    failing test (cli.affected's map, as the probes pick tests). A name matching no lane or several blames nobody.
    T-4986: each red name a lane was found for is added to the set `explained` (one lane may explain several; the
    result keeps its first), so the caller bisects the rest in the same round. T-3809: `who` (a dict) takes {red name:
    the lane that explains it}, so a caller that moves a lane's blame can hand its other names back."""
    blamed = {}
    out = _timing_pattern().sub("", out)  # T-3982: a timing row names no file: its line never pins a lane
    for k, text in (_texts(out, names) if names else {"": out}).items():
        text, cand = _FRAME.sub("", text), list(ids)
        for n in range(3 if k else 1):
            hits = [(i, w) for i in cand if (w := _rule(n, k, text, diff(i), reach(i) if n == 2 else ()))]
            if len(hits) == 1:
                blamed.setdefault(hits[0][0], (hits[0][1], k))
                if explained is not None:
                    explained.add(k)
                if who is not None:
                    who[k] = hits[0][0]
                break
            cand = [i for i, _ in hits] or cand
    return blamed


def _rule(n, k, text, files, tests):
    """_blame's rule n for one lane (the files its diff changed, the tests that diff reaches) and red name k: why the
    lane is to blame, or ''."""
    if n == 0:
        return next((f"the failure output names {f}" for f in sorted(files)
                     if re.search(rf"(?<![\w.-]){re.escape(f)}(?![\w-])", text)), "")
    if n == 1:
        return next((f"it changed {f}, the failing test" for f in sorted(files) if _stem(f) == _mod(k)), "")
    return f"{_WEAK} what {_mod(k)} tests" if any(_stem(t) == _mod(k) for t in tests) else ""


_WEAK = "its diff touches"  # T-4289: rule (b)'s wording: a map link, no proof; a base red in the same class is checked first


def budget_left_out(room, lanes):
    """T-5542: [(lane, why)] for the lanes that take a map file past its room, in train order. `room` {file: bytes left
    under its cap on the base}; `lanes` [(lane, {file: bytes it adds})]. A lane left out adds nothing for the lanes after
    it; a file with no room figure is no budget (the cap itself is the gate's check)."""
    used, out = {}, []
    for lane, grow in lanes:
        over = [(f, used.get(f, 0) + n) for f, n in sorted(grow.items())
                if n > 0 and f in room and used.get(f, 0) + n > room[f]]
        if over:
            f, want = over[0]
            out.append((lane, f"its map growth takes {f} to {want} bytes, past the {room[f]} bytes left under its cap "
                               f"once the lanes before it land: split the file (a docs/map shard) or shorten its entries"))
            continue
        for f, n in grow.items():
            used[f] = used.get(f, 0) + n
    return out


def room_left_out(cands, over):
    """T-6808: (cands kept, [(lane, why)] left out) for budget_left_out's `over`: a lane over the room never merges."""
    gone = dict(over)
    return [(b, t) for b, t in cands if b.id not in gone], [(i, f"map room: {why}") for i, why in over]


def _map_budget(p, main, base, cands):
    """T-5542: budget_left_out over the candidate lanes' growth of MASTER.md and its docs/map shards (each lane's tip
    against the base the train builds on), before round one: [(lane, why)]."""
    rels = sorted({os.path.relpath(f, p.root).replace(os.sep, "/")
                   for f in [os.path.join(p.root, "MASTER.md")] + list(c.map_shards(p.root))})

    def sizes(rev):
        got = {}
        for line in _git(main, "ls-tree", "-l", rev, "--", *rels).stdout.splitlines():
            head, _, path = line.partition("\t")
            size = head.split()[-1] if head.split() else ""
            if size.isdigit():
                got[path] = int(size)
        return got
    at_base = sizes(base)
    room = {f: c.MAP_FILE_BYTES - n for f, n in at_base.items()}
    lanes = []
    for b, tip in cands:
        now = sizes(tip)
        lanes.append((b.id, {f: now.get(f, 0) - n for f, n in at_base.items() if now.get(f, 0) > n}))
    return budget_left_out(room, lanes)


def blame_moved(seen, blamed):
    """T-5542: `seen` {red class: the lane blamed for it in an earlier round}; `blamed` {lane: (rule, class)} of this
    round. A class blamed on a different lane than before is a shared budget or an interaction, not one culprit that a
    later round would name: the train stops and names it. A class with no name is never a move. This round's blames
    are recorded in `seen`."""
    now = {}
    for lane, (_, k) in blamed.items():
        if k:
            now.setdefault(k, lane)
    for k, lane in now.items():
        was = seen.get(k)
        if was is not None and was != lane:
            raise c.PolicyError(f"the same class {k} is blamed on {was} in one round and on {lane} in the next: a shared "
                                f"budget or an interaction, not one lane, so the train stops and names it (nothing this "
                                f"round lands); fix the shared budget, then land again")
    seen.update(now)


def _same(a, b):
    """T-4289: test names a and b are one class's (equal, or one inside the other: mod.Class, mod.Class.test)."""
    return a == b or a.startswith(b + ".") or b.startswith(a + ".")


def _alone(row, names, out):
    """T-4289: (the names that fail on their own, the ones that don't) from `row`, the red `names` run alone, or None
    when that can't be told. A class red in a gate that passes alone is flaky under load (the gate's other classes run
    beside it), and tests/run.py's `failed class:` lines are what say each ran in a process of its own: for a gate that
    doesn't print them, or a run that names no failure, nothing here is proven and the old rules decide."""
    if row is None or (row["exit"] and not row.get("failing")):
        return None
    listed = set(_LISTED.findall(out))
    real = [n for n in names if row["exit"] and any(_same(f, n) for f in row["failing"])]
    flaky = [n for n in names if n not in real]
    return (real, flaky) if all(n in listed for n in flaky) else None


def _note_flaky(p, cmd, tree, out, names):
    """T-4289: the tests of the flaky `names` in flakes.json, as a red then a green run of `cmd` on one tree (what
    core.note_flakes turns into a flake); sampo doctor lists them by rate. The test ids it wrote ([]: the output named no
    failing test, nothing was recorded). A failure to record never costs the train."""
    ids = [i for i in c.failing_tests(out) if any(_same(i, n) for n in names)]
    text = "".join(f"FAIL: t ({i})\n" for i in ids)
    if ids:
        with contextlib.suppress(Exception):
            c.note_flakes(p, [(cmd, 1, text)], tree)
            c.note_flakes(p, [(cmd, 0, "")], tree)
    return ids


def _inconclusive(row, names):
    """T-4289 review: a red base probe that proves nothing (a timeout, no shell, or, when classes were asked for, a run
    that names none failing): it is neither red nor green on the base, so nothing is dropped, put back or called the
    base's on its account. A gate with no classes (a plain command) has none to name: its exit is its whole answer."""
    return row["exit"] in (124, 127) or bool(names and not row.get("failing"))


def _left_for(k, names):
    """T-4289 review: what a lane is left out for, to be put back if the base is red on it: the class blamed on it (k),
    or, for a bisection (k ''), the classes that failed alone (`names`), never a whole gate's failing set: a bisection
    proves only that the lane turns the gate red, not for which of its classes."""
    return {k} if k else set(names)


def _neighbours(root, mods, cap=8):
    """T-4676: the modules a flaky class's narrowed confirm runs: `mods` whole, then up to `cap` other test modules in the
    tree at `root` whose `# map-links:` header names a file one of `mods` names (the runner keeps no record of which
    classes shared a job, so the files they guard are what ties them: shared state shows in neighbours)."""
    from sampo import map as smap
    files = [f for f in _git(root, "ls-files", "-z").stdout.split("\0") if f]
    tests = {_stem(f): f for f in files if f.endswith(".py") and _stem(f).startswith("test_")}
    links = {w for m in mods if m in tests for w in smap._marked(root, tests[m])}
    near = sorted(s for s, f in tests.items() if s not in mods and links & set(smap._marked(root, f))) if links else []
    return sorted(mods) + near[:cap]


_MAP_FILE = re.compile(r"MASTER\.md|docs/map/[^/\0]+\.md")  # T-5472: MASTER.md too
_MARKER = re.compile(r"^(?:<{7}|>{7})(?: .*)?$|^={7}$", re.M)  # a conflict marker line


def _plain_file(wt, rel):
    """T-5836: the lstat of `rel` in the scratch tree `wt` when it is a plain file the train may write: a regular file
    (no link, folder, fifo or device), with one hard link, whose real path is `wt`/`rel` itself (no folder on the way
    is a link, inside the tree or out of it). Else None. A lane's tree is the lane's text: a map or test file it made
    a link, or a folder it made a link, would have the union's write change a file outside the scratch tree."""
    path = os.path.join(wt, rel)
    try:
        st = os.lstat(path)
    except OSError:
        return None
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        return None
    if os.path.realpath(path) != os.path.join(os.path.realpath(wt), os.path.normpath(rel)):
        return None
    return st


def _write_plain(wt, rel, data, trunk=None):
    """T-5836: write `data` over the plain file `rel` in `wt` (_plain_file), True when written, False when refused:
    the one write every train union goes through. The open refuses a link (O_NOFOLLOW) and never waits on a fifo
    (O_NONBLOCK), and the file it got must be the one the check saw (device and inode), so a swap between the check
    and the write writes nothing; it still has one hard link then too. It truncates only after that. A failing write
    (no space, say) is a refusal as well: False, never an exception, so the caller parks the lane and aborts the
    merge (the file may then be half written, which the abort undoes).
    T-6457 (fix round): a map file's write is refused too when it lists a module key more often than `trunk` did (the
    text trunk has: default, the file as HEAD has it), so a direct map or fragment write can't list one twice."""
    if _MAP_FILE.fullmatch(rel):
        if trunk is None:
            head = _git(wt, "show", f"HEAD:{rel}")
            trunk = head.stdout if head.returncode == 0 else ""
        if _twinned(data.decode("utf-8", "surrogateescape"), trunk):
            return False
    st = _plain_file(wt, rel)
    if st is None:
        return False
    try:
        fd = os.open(os.path.join(wt, rel), os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return False
    try:
        now = os.fstat(fd)
        if not stat.S_ISREG(now.st_mode) or now.st_nlink != 1 or (now.st_dev, now.st_ino) != (st.st_dev, st.st_ino):
            return False
        os.ftruncate(fd, 0)
        with os.fdopen(os.dup(fd), "wb") as fh:
            fh.write(data)
    except OSError:
        return False
    finally:
        os.close(fd)
    return True


def _heads(text):
    """The module key of each bullet ("- `key` (...)"), counted: a rewritten entry keeps its key, not its words."""
    return collections.Counter(ln.split("`")[1] for ln in text.split("\n") if ln.startswith("- `"))


def _twinned(text, trunk):
    """T-6457, T-6754: True when text lists a module key more often than trunk's text did, so a merge would leave one
    module listed twice, one copy stale. Trunk alone is the yardstick: a lane's own second line for a module is no
    excuse, because the lane side lists it twice too and would hide it. A facet trunk already lists twice stays
    allowed; a second facet for a module trunk lists once is refused and parked for a read."""
    got, base = _heads(text), _heads(trunk)
    return any(n > 1 and n > base[h] for h, n in got.items())


def _twins_in_merge(wt, before, tip):
    """T-6754: True when the clean merge just made at HEAD lists a module key twice in a map file more often than trunk
    (`before`) did. A lane's second line for a module, at a spot trunk did not touch, merges clean: git never hands
    that file to the union, so the twin check has to run on the merged result too."""
    for f in _git(wt, "diff", "--name-only", "-z", before, "HEAD").stdout.split("\0"):
        if f and _MAP_FILE.fullmatch(f):
            if _twinned(_git(wt, "show", f"HEAD:{f}").stdout, _git(wt, "show", f"{before}:{f}").stdout):
                return True
    return False


def _union_map(wt, files):
    """T-4375: resolve the merge in `wt`, conflicted only in map files `files`: each file's three index stages through
    the key-aware map merge (T-5472, sampo.mapmerge, keep_both: a line both sides rewrote is kept twice, never a line
    the lane still had at its base after trunk changed or moved it; no base stage, both sides added it: an empty base).
    All results are read first and written only when every one is clean (no marker line, a plain file). The files
    where a line was kept twice ([] for none), or None leaving the merge as it was, for the caller to abort."""
    from sampo import mapmerge
    stages = {}  # path: {stage: mode}
    r = _git(wt, "ls-files", "-u", "-z")
    for rec in r.stdout.split("\0"):
        head, _, path = rec.partition("\t")
        parts = head.split()
        if len(parts) == 3 and path in files:
            stages.setdefault(path, {})[parts[2]] = parts[0]
    done, doubled, trunk_of = {}, [], {}
    for f in files:
        got = stages.get(f, {})
        if "2" not in got or "3" not in got or any(m not in ("100644", "100755") for m in got.values()) \
                or _plain_file(wt, f) is None:
            return None  # deleted on one side, or not a plain file (T-5836: a link, a link on the way): a real disagreement
        texts = []
        for n in ("1", "2", "3"):
            out = subprocess.run(["git", "-C", wt, "show", f":{n}:{f}"], capture_output=True) if n in got else None
            if out is not None and out.returncode:
                return None
            texts.append(out.stdout.decode("utf-8", "surrogateescape") if out is not None else "")
        text, twice = mapmerge.merge(*texts, keep_both=True, path=f)
        if _MARKER.search(text) or _twinned(text, texts[1]):
            return None  # T-6457: a module listed twice, both rewrites kept: a read decides which one stays
        done[f] = text.encode("utf-8", "surrogateescape")
        trunk_of[f] = texts[1]  # T-6457 (fix round): the write's own twin check reads trunk (stage 2, ours)
        if twice:
            doubled.append(f)
    for f, data in done.items():
        if not _write_plain(wt, f, data, trunk=trunk_of[f]) or _git(wt, "add", "--", f).returncode:
            return None
    return doubled


def _merge_msg(b):
    """T-5033: a merge commit's message goes into the repo's history: the task's title with this machine's paths and the
    user's private terms out. An unreadable term list drops the title (the id alone says nothing private), never the merge;
    the subject keeps "Merge T-ID:" so _merged_among still sees the landing."""
    try:
        return c.redact_local(f"Merge {b.id}: {b.title}")
    except c.PrivateTermsUnreadable:
        return f"Merge {b.id}: title withheld"


UNION_KEY = "+union"  # T-5824, T-5937: kept[lane id + UNION_KEY] = the .py files the lane's merge resolved by keeping both insertions
_LIB_PY = re.compile(r"plugin/lib/[^\0]+\.py")  # T-5937: a lib union is proved by the tests the file reaches
_PY_FILE = re.compile(r"plugin/(?:lib|tests)/[^\0]+\.py")


def _py_file(f):
    """T-5937: True for a .py file of plugin/lib or plugin/tests, the files whose pure insertions are unioned (a hook
    or bin script such as fmguard.py is not: it parks as before)."""
    return bool(_PY_FILE.fullmatch(f))


def _unionable(files):
    """T-5937: True when there are conflicted files and each is a map file (_MAP_FILE) or a plugin/lib or plugin/tests
    .py file: the set _merge_in tries to resolve by keeping both sides (the map merge, the insertion union), a mix of
    both kinds included."""
    return bool(files) and all(_MAP_FILE.fullmatch(f) or _py_file(f) for f in files)


def _clash(repo, a, b, timeout=None):
    """T-5937: None when merging commit `b` into `a` (git merge-tree, no tree written to the work folder) does not conflict.
    Else (the conflicted files, why): why is None when every conflict is one the train resolves itself (a map file, or a .py
    file whose three stages _insertion_union unions), '' for a file the train never unions, else the words for a .py file it
    would not (the same lines edited, a union that does not compile or repeats a name). `timeout` (seconds, T-6014) bounds
    each git call: a caller in a detached process passes one; TimeoutExpired is the caller's to catch."""
    r = subprocess.run(["git", "-C", repo, "merge-tree", "--write-tree", "-z", "--no-messages", a, b],
                       capture_output=True, text=True, errors="surrogateescape", timeout=timeout)
    if r.returncode != 1:
        return None
    stages, parts = {}, r.stdout.split("\0")[1:]  # the first is the merged tree
    for rec in parts:
        if not rec:
            break
        head, _, path = rec.partition("\t")
        fields = head.split()
        if len(fields) == 3:
            stages.setdefault(path, {})[fields[2]] = (fields[0], fields[1])
    files = sorted(stages)
    if not _unionable(files):
        return files, ""
    for f in files:
        if not _py_file(f):
            continue
        got, texts = stages[f], []
        if sorted(got) != ["1", "2", "3"] or any(m not in ("100644", "100755") for m, _ in got.values()):
            return files, "a .py file deleted on one side or not a plain file"
        for n in ("2", "1", "3"):
            out = subprocess.run(["git", "-C", repo, "cat-file", "blob", got[n][1]], capture_output=True, timeout=timeout)
            if out.returncode:
                return files, "a .py file that could not be read"
            texts.append(out.stdout)
        if _insertion_union(*texts) is None:
            return files, "not a pure insertion on both sides that compiles with no repeated name"
    return files, None


def _refused_clash(repo, a, b, timeout=None):
    """T-5937: None when merging `b` into `a` does not conflict or every conflict is one the train resolves itself (_clash);
    else (the conflicted files, why) as _clash gives them. So a clash the train would park is known before any criteria or
    gate run, and a pure insertion is left to _merge_in. `timeout` bounds each git call (T-10182); TimeoutExpired is the caller's."""
    got = _clash(repo, a, b, timeout)
    return None if got is None or got[1] is None else got


def clash_shape(repo, a, b, timeout=None):
    """T-6014: the shape of merging commit `b` into `a`, as the train reads it: '' (no conflict), union-able (the train's own
    union takes it), non-python (a file the train never unions), same-line (a .py file edited on the same lines, or a union
    that does not compile or repeats a name), other (a .py file deleted on one side, not a plain file, or unreadable)."""
    got = _clash(repo, a, b, timeout)
    if got is None:
        return ""
    why = got[1]
    if why is None:
        return "union-able"
    return "non-python" if not why else "same-line" if why.startswith("not a pure insertion") else "other"


CLEAN_FIRST_MIN = 4  # T-10474: a lane clashing with an earlier lane waits for the next train only with this many clean lanes
CLEAN_FIRST_S = 120.0  # T-10474: the whole simulation's budget; lanes it did not reach keep their order, merged as before
_SIM_IDENT = {"GIT_AUTHOR_NAME": "sampo", "GIT_AUTHOR_EMAIL": "sampo@localhost",
              "GIT_COMMITTER_NAME": "sampo", "GIT_COMMITTER_EMAIL": "sampo@localhost"}


def _sim_merge(repo, a, b, timeout):
    """T-10474: (merged tree sha, conflicted files) of merging commit `b` into `a` (git merge-tree, nothing in a work
    folder), the files [] when it is clean; None when git could not say (an old git, a crash): TimeoutExpired is the caller's."""
    r = subprocess.run(["git", "-C", repo, "merge-tree", "--write-tree", "-z", "--no-messages", a, b],
                       capture_output=True, text=True, errors="surrogateescape", timeout=timeout)
    if r.returncode not in (0, 1):
        return None
    parts = r.stdout.split("\0")
    tree = parts[0].strip()
    if not re.fullmatch(r"[0-9a-f]{40,64}", tree):
        return None
    files = set()
    for rec in parts[1:] if r.returncode else ():
        if rec and len(rec.partition("\t")[0].split()) == 3:
            files.add(rec.partition("\t")[2])
    return (tree, sorted(files)) if not r.returncode or files else None


def _clean_first(repo, base, cands):
    """T-10474: (the lanes `cands` [(brief, tip)] in the order the train should merge them, [(brief, why)] deferred to the
    next train). Each lane's merge is simulated (git merge-tree, nothing written to a work folder) onto the tree of the lanes
    taken before it: one that merges clean (or conflicts in map files alone, which the train's map driver resolves) is taken;
    one that conflicts with `base` alone keeps the union path, merged after the clean ones; one that clashes only with an
    earlier lane of this train is a serial union proof (T-5937) that held a 49-lane land to 5 lanes in 42 min: with at least
    CLEAN_FIRST_MIN clean lanes it waits for the next train (logged, never parked), else it stays in the train where it was
    first tried, after the clean ones. A simulation that cannot say (an old git, a timeout, the budget CLEAN_FIRST_S spent)
    leaves the rest in their order, so the train merges as it did before."""
    clean, trunk, lane, rest = [], [], [], []
    ident, t0 = dict(os.environ, **_SIM_IDENT), time.monotonic()
    running = base
    for n, (b, tip) in enumerate(cands):
        left = CLEAN_FIRST_S - (time.monotonic() - t0)  # seconds of the budget still there
        try:
            if left <= 0:
                raise subprocess.TimeoutExpired("git merge-tree", CLEAN_FIRST_S)
            alone = _sim_merge(repo, base, tip, left)
            got = _sim_merge(repo, running, tip, left) if alone else None
            if not alone or not got:
                raise OSError("merge-tree could not say")
            if any(not _MAP_FILE.fullmatch(f) for f in alone[1]):  # a clash with trunk: the union path, whatever the lanes do
                trunk.append((b, tip))
                continue
            if any(not _MAP_FILE.fullmatch(f) for f in got[1]):  # clean on trunk, a clash with an earlier lane of this train
                lane.append((b, tip, got[1]))
                continue
            made = subprocess.run(["git", "-C", repo, "commit-tree", got[0], "-p", running, "-p", tip, "-m", "sim"],
                                  capture_output=True, text=True, env=ident, timeout=max(1.0, left))  # left > 0 here
            sha = made.stdout.strip()
            if made.returncode or not sha:
                raise OSError("commit-tree failed")
            running = sha
            clean.append((b, tip))
        except (subprocess.TimeoutExpired, OSError):
            rest = list(cands[n:])  # the lanes it did not reach: in their order, after the ones it placed
            break
    if len(clean) < CLEAN_FIRST_MIN:
        at = {b.id: i for i, (b, _) in enumerate(cands)}
        late = [(b, tip) for b, tip, _ in lane]  # too few clean lanes to spare a clash: it stays, tried in the train
        return clean + sorted(trunk + late, key=lambda x: at[x[0].id]) + rest, []
    return clean + trunk + rest, [(b, "deferred to the next train: it clashes with an earlier lane of this train in "
                                      f"{c.joinmore(files, 4)}, and {len(clean)} clean lanes go first instead of a serial union "
                                      "proof; nothing is parked, the next train takes it") for b, _, files in lane]


def _union_proof(p, wt, before, files):
    """T-5937: '' when the tests the unioned lib `files` reach (cli.affected on the merge in `wt`, since `before`, only those
    files) ran green there, or none reaches them (nothing to prove), else why not: no affected tests could be found, a
    timeout, a run of no test, or red. A lib
    union that compiles can still break behaviour, and a live train runs no gate: this is its only test of the union."""
    from sampo import cli
    if p is None:
        return "no project to find their tests in"
    try:
        cmd, tests, _ = cli.affected(c.Project(p.slug, wt, p.dir, p.lane), since=before, only=sorted(files))
    except Exception as e:
        return f"no affected tests could be found: {str(e)[:100]}"
    if not cmd or not tests:  # T-5937 review: no test reaches these files, so there is nothing to run: the union merges
        return ""
    cwd, cmd, _ = c.normalize_verify(wt, cmd)
    env, _ = cli._venv_env(wt, cpu_env(p), cmd)
    code, out = _measured_once(lambda: c.run_command(cwd, cmd, c.load_scaled(900), priority=True, env=env, origin="probe"))
    if code == 0:
        return ""
    bad = sorted(set(_failed(out)))
    if code not in (124, 5) and bad:  # as _probe_once: a flake is green on a rerun, a class red on `before` too is the base's
        again = pm_rerun_cmd(wt, bad) or cmd  # the red classes alone where the runner names them, else the command again
        code2, out2 = c.run_command(cwd, again, c.load_scaled(900), priority=True, env=env, origin="probe")
        if not code2:
            return ""  # green on a rerun of the merged tree: a flake, not the union's
        named = set(_failed(out2))
        if named:  # only the classes red twice are blamed; a rerun that names only other classes cleared these: a flake
            bad = sorted(set(bad) & named)
            if not bad:
                return ""  # a rerun that names no class stays red as it was
        merged = _git(wt, "rev-parse", "HEAD").stdout.strip()
        if _git(wt, "reset", "-q", "--hard", before).returncode:
            raise _Lost(wt)
        try:
            code3, out3 = c.run_command(cwd, pm_rerun_cmd(wt, bad) or cmd, c.load_scaled(900), priority=True, env=env,
                                        origin="probe")
            based = set(_failed(out3)) if code3 else set()
        finally:
            if _git(wt, "reset", "-q", "--hard", merged).returncode or _git(wt, "clean", "-fdq").returncode:
                raise _Lost(wt)
        bad = [k for k in bad if k not in based]
        return f"failing {c.joinmore(bad, 4)}" if bad else ""
    return {124: "their tests timed out", 5: "their run found no test"}.get(code) or (
        f"failing {c.joinmore(bad, 4)}" if bad else f"their tests fail: exit {code}")


_UNION_PROOFS = {}  # T-5937: (project dir, merged tree sha, files) -> _union_proof's answer, for the land's life


def _proved(p, wt, before, files):
    """T-5937: _union_proof's answer for the merge committed in `wt`, kept per (project, merged tree, files): a build is
    repeated (the first, each bisection rebuild, a batch check) and each distinct union that proved green is proved once.
    Only green is kept: the key holds no test command or environment, so a red (or a timeout, or a run of no test, which
    may be a busy machine's) is proved again. The dict holds the last 256 unions. The files the test run left in `wt` are
    cleaned after every proof, so no later gate judges them; a clean that fails is a lost tree (_Lost)."""
    tree = _git(wt, "rev-parse", "HEAD^{tree}").stdout.strip()
    key = (getattr(p, "dir", None), tree, tuple(sorted(files)))
    if tree and key in _UNION_PROOFS:
        return _UNION_PROOFS[key]
    why = _union_proof(p, wt, before, files)
    if _git(wt, "clean", "-fdq").returncode:
        raise _Lost(wt)
    if tree and p is not None and not why:
        if len(_UNION_PROOFS) >= 256:
            _UNION_PROOFS.pop(next(iter(_UNION_PROOFS)))
        _UNION_PROOFS[key] = why
    return why


# T-10732: the union rules (T-5824, T-5937, T-7832) live in pymerge (the sampo-py merge driver uses them too); these names stay
_insertion_union = pymerge.union
_class_bound = pymerge._class_bound
_without_repeated_imports = pymerge._without_repeated_imports


def _union_files(wt, files):
    """T-5824, T-5937: resolve the merge in `wt`, conflicted in the .py files `files` (plugin/lib code or tests): each
    file's three index stages through _insertion_union. All results are read first and written only when every one is a
    union (a plain file, all three stages present). The list of files, or None leaving the merge as it was, for the
    caller to abort."""
    stages = {}  # path: {stage: mode}
    for rec in _git(wt, "ls-files", "-u", "-z").stdout.split("\0"):
        head, _, path = rec.partition("\t")
        parts = head.split()
        if len(parts) == 3 and path in files:
            stages.setdefault(path, {})[parts[2]] = parts[0]
    done = {}
    for f in files:
        got = stages.get(f, {})
        if sorted(got) != ["1", "2", "3"] or any(m not in ("100644", "100755") for m in got.values()) \
                or _plain_file(wt, f) is None:  # T-5937: any .py file now, so the link checks every union has (T-5836)
            return None
        texts = []
        for n in ("2", "1", "3"):
            out = subprocess.run(["git", "-C", wt, "show", f":{n}:{f}"], capture_output=True)
            if out.returncode:
                return None
            texts.append(out.stdout)
        text = _insertion_union(*texts)
        if text is None:
            return None
        done[f] = text
    for f, data in done.items():
        if not _write_plain(wt, f, data) or _git(wt, "add", "--", f).returncode:
            return None
    return sorted(done)


def _andon_off(wt, b, before, ident, log):
    """T-6950: the merge just made keeps trunk's ANDON.md (lanes.andon_dropped); when git refuses that, the merge is
    undone and the lane left out, logged: a lane's note never rides a train onto trunk. False when it was left out."""
    if andon_dropped(wt, before, ident):
        return True
    if _git(wt, "reset", "-q", "--hard", before).returncode or _git(wt, "clean", "-fdq").returncode:
        _lost_check(wt)
        raise _Lost(wt)
    log.append((b.id, "its ANDON.md could not be set back to trunk's copy (git refused), so it is left out"))
    return False


def _lease_clashed(p, b, wt, tip, log, admitted=None):
    """T-3178: True (the lane left out, named in `log`) when the lane's change lands in a symbol another lane's builder
    leases. lanes.merge refuses that clash; the train judges the same lanes, so it leaves them out the same way.
    T-8969: `admitted` is the set of lane ids the train already judged at admission (their first build, before any gate).
    A lane in it is never left out here: a lease taken since (a builder during the gate's 35-65 min) lands over nothing
    the lane's gate did not see, and the event names it. A lane not yet in it is judged, and admitted when it is clean."""
    from sampo import lanes as slanes
    files = [f for f in _git(wt, "diff", "--name-only", "--no-renames", f"HEAD...{tip}").stdout.split("\n") if f]
    clashes = []
    if files:
        funcs = slanes.functions_changed(_git(wt, "diff", "-U0", "--no-renames", "--no-ext-diff", "--no-textconv",
                                              f"HEAD...{tip}").stdout)
        clashes = slanes._lease_clashes(p, b, files, funcs)
    if admitted is not None:
        if b.id in admitted:
            if clashes:  # T-8969: the lease it landed over, named (not a park)
                c.log_event(p, "lane_train_lease_landed", task=b.id, data={"leases": clashes[:20]})
            return False
        if not clashes:
            admitted.add(b.id)
            return False
    if clashes:
        log.append((b.id, f"its change lands in {c.joinmore(clashes, 5)}, which another lane's builder leases: wait for "
                          f"that lane to land or return, then the train takes it"))
    return bool(clashes)


def _lease_back(p, waiting, now, main, tip_of):
    """T-8969: the lanes of `waiting` (ids a land parked for a builder's lease) whose lease has ended: judged again, they
    join the land's next batch (the same land, not the next one). `now` {id: brief}, `tip_of(brief)` the lane's tip. A
    lane still leased, or no longer in `now`, stays parked."""
    return [i for i in waiting if i in now and not _lease_clashed(p, now[i], main, tip_of(now[i]), [])]


def _driver_unions(wt, before, tip):
    """T-10732: the .py files of plugin/lib and plugin/tests that the merge just committed in `wt` holds as the sampo-py merge
    driver (pymerge) wrote them, sorted. Git runs the driver for every file both sides changed and a union leaves no
    conflict, so the merge reads clean: the driver records each union's path and sha256 in a ledger in the git common dir,
    and a file counts when its committed bytes are in it and differ from both `before` and `tip` (a file one side left
    alone is that side's, never a union). Empty when the ledger is missing or unreadable."""
    common = _git(wt, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()
    seen = pymerge.recorded(common) if common else set()
    if not seen:
        return []
    names = {f for f in _git(wt, "diff", "--name-only", "--no-renames", "-z", before, "HEAD").stdout.split("\0") if f}
    names &= {f for f in _git(wt, "diff", "--name-only", "--no-renames", "-z", tip, "HEAD").stdout.split("\0") if f}
    got = []
    for f in sorted(names):
        if not pymerge.in_scope(f) or not f.endswith(".py"):
            continue
        out = subprocess.run(["git", "-C", wt, "show", f"HEAD:{f}"], capture_output=True)
        if not out.returncode and (f, hashlib.sha256(out.stdout).hexdigest()) in seen:
            got.append(f)
    return got


def _driver_proved(p, wt, b, before, tip, log, kept):
    """T-10732: after a merge that git made without a conflict (or with only an ANDON.md one) and committed in `wt`: when the
    sampo-py driver unioned files in it (_driver_unions), the lib ones are proved as a conflict union is (_proved: the
    tests that file reaches, red, a timeout or no test found parks the lane), and every one is recorded in
    `kept[lane id + UNION_KEY]`. True to go on; False (the merge undone, the lane left out, logged) on a red proof."""
    got = _driver_unions(wt, before, tip)
    libs = [f for f in got if _LIB_PY.fullmatch(f)]
    if not got:
        return True
    try:
        why = _proved(p, wt, before, libs) if libs else ""
        if why and (_git(wt, "reset", "-q", "--hard", before).returncode or _git(wt, "clean", "-fdq").returncode):
            raise _Lost(wt)
    except _Lost:
        if not os.path.exists(os.path.join(wt, ".git")):
            return False
        raise
    if why:
        log.append((b.id, f"the sampo-py merge driver kept both sides' added lines in {c.joinmore(libs, 4)}, and it fails the "
                          f"tests that file reaches: {why}"))
        return False
    if kept is not None:
        kept[b.id + UNION_KEY] = got
    return True


def _merge_in(wt, b, tip, log, kept=None, moved=None, p=None, admitted=None):
    """Merge `tip` into the scratch tree; a conflict is aborted and logged (id, files). The new head sha or None.
    T-4375: a conflict only in docs/map/*.md entries is resolved keeping both sides' lines, the files recorded in
    `kept` (lane id: files) for the train to say and follow up. T-5824, T-5937: a conflict only in .py files (plugin/lib
    code and tests) and map files, where every .py hunk is a pure insertion (both sides only added lines at that spot)
    and the union compiles and binds no top-level name twice, keeps ours then theirs, the .py files recorded
    in `kept` under the lane id + UNION_KEY; the train's gate judges the result as it does any merge. T-5937: a union
    of a plugin/lib file is also proved by the tests that file reaches (_union_proof, project `p`), run on the merged
    commit before it is kept (once per distinct union: _proved): red, a timeout or no test found parks the lane. The
    `test_union` ledger event and the `test_merged` key of the train's result keep the names T-5824 gave them, when
    only test files were unioned: other readers (ledger consumers, `sampo lane report`, the tests) look for those exact
    names, and the files they list now include lib files too. T-5381: map entries moved to keep a file under its cap
    are recorded in `moved` (lane id: [str])."""
    ident = ("-c", "user.name=sampo", "-c", "user.email=sampo@localhost")
    msg = _merge_msg(b)
    if kept is not None:
        kept.pop(b.id, None)
        kept.pop(b.id + UNION_KEY, None)
    before = _git(wt, "rev-parse", "HEAD").stdout.strip()
    if p is not None and _lease_clashed(p, b, wt, tip, log, admitted):  # T-3178: the train merges nothing lanes.merge would refuse
        return None
    r = _git(wt, *ident, "merge", "--no-ff", "-m", msg, tip)
    if not r.returncode:
        if _twins_in_merge(wt, before, tip):  # T-6754: a clean merge can still list a module twice
            _git(wt, "reset", "-q", "--hard", before)
            log.append((b.id, "its merge would list a module twice in a docs/map file, so it is left out"))
            return None
        if not _andon_off(wt, b, before, ident, log):  # T-6950: a lane's ANDON.md never lands
            return None
        if not _driver_proved(p, wt, b, before, tip, log, kept):  # T-10732: a union the sampo-py driver made is tested
            return None
        return _over_cap(wt, b, before, log, moved)
    clashed =[f for f in _git(wt, "diff", "--name-only", "--diff-filter=U", "-z").stdout.split("\0") if f]
    files = andon_resolved(wt, clashed)  # T-6950: ANDON.md takes trunk's side, whatever the lane did to it
    if clashed and not files and not _git(wt, *ident, "commit", "-q", "-m", msg).returncode:
        if not _andon_off(wt, b, before, ident, log):
            return None
        if not _driver_proved(p, wt, b, before, tip, log, kept):
            return None
        return _over_cap(wt, b, before, log, moved)
    doubled = unioned = None
    if kept is not None and _unionable(files):  # T-5937: map files and .py files in one set; any refusal aborts all
        maps, pys = [f for f in files if not _py_file(f)], [f for f in files if _py_file(f)]
        doubled = _union_map(wt, maps) if maps else []
        unioned = _union_files(wt, pys) if pys and doubled is not None else []
        if doubled is None or unioned is None:
            doubled = unioned = None
    if unioned is not None and doubled is not None and not _git(wt, *ident, "commit", "-m", msg).returncode:
        unioned = sorted(set(unioned) | set(_driver_unions(wt, before, tip)))  # T-10732: files the sampo-py driver unioned too
        libs = [f for f in unioned if _LIB_PY.fullmatch(f)]
        try:
            why = _proved(p, wt, before, libs) if libs else ""
            if why:  # T-5937: a union that compiles can still break behaviour: only its own tests say it does not
                if _git(wt, "reset", "-q", "--hard", before).returncode or _git(wt, "clean", "-fdq").returncode:
                    raise _Lost(wt)  # a tree that will not reset is lost, not a lane left out for a conflict
        except _Lost:
            if not os.path.exists(os.path.join(wt, ".git")):
                return None  # gone under the merge: the callers' loss checks (build's wt_gone, _lost_check) take it from here
            raise
        if why:
            log.append((b.id, f"its union keeping both sides' added lines in {c.joinmore(libs, 4)} fails the tests that "
                              f"file reaches: {why}"))
            return None
        if not _andon_off(wt, b, before, ident, log):  # T-6950
            return None
        if doubled:  # T-5472: only a line kept twice needs a read; a clean key-aware merge needs none
            kept[b.id] = sorted(doubled)
        if unioned:
            kept[b.id + UNION_KEY] = unioned
        return _over_cap(wt, b, before, log, moved)
    _git(wt, "merge", "--abort")
    log.append((b.id, "conflicts with an earlier lane in the train" + (f": {c.joinmore(files, 8)}" if files else "")))
    return None


_LIB_SHARD = re.compile(r"docs/map/(files-lib-(\d+))\.md")  # T-5381: the shards of independent module bullets
_BULLET_KEY = re.compile(r"- `([^`\n]+)`")
_INDEX_LINE = re.compile(r"(- `[^`\n]+`)\s.*?(\s?\[→ [^\]\n]+\]\(docs/map/[^)\n]+\))$")  # name, the words, the link


def _bullet_blocks(lines):
    """T-5381: [(key or None, first, end)] for each bullet of a shard: a `- ` line and the indented lines after it."""
    out, i = [], 0
    while i < len(lines):
        if not lines[i].startswith("- "):
            i += 1
            continue
        j = i + 1
        while j < len(lines) and lines[j].strip() and lines[j][0] in " \t":
            j += 1
        m = _BULLET_KEY.match(lines[i])
        out.append((m.group(1) if m else None, i, j))
        i = j
    return out


def _pure_additions(before, now):
    """T-5381: [(key, lines of the whole bullet)] a shard `now` added over `before`, or None unless that is all it did:
    each new bullet has a key `before` lacks and `now` minus those bullets is `before` word for word (an edit of an
    existing bullet, a changed header or a line anywhere else is no pure addition)."""
    was, here = before.split("\n"), now.split("\n")
    known = {k for k, _, _ in _bullet_blocks(was)}
    added = [(k, i, j) for k, i, j in _bullet_blocks(here) if k is not None and k not in known]
    if not added or len({k for k, _, _ in added}) != len(added):
        return None
    gone = {n for _, i, j in added for n in range(i, j)}
    if [ln for n, ln in enumerate(here) if n not in gone] != was or any("```" in here[n] for n in gone):
        return None
    return [(k, here[i:j]) for k, i, j in added]


def _new_shard(source, moves, cap):
    """T-5381: (name, text) of a new files-lib shard that holds `moves` and has the shape of `source`'s header, or None
    when they do not fit one Read."""
    n = max(int(m.group(2)) for f in source["all"] if (m := _LIB_SHARD.fullmatch(f))) + 1
    name = f"docs/map/files-lib-{n}.md"
    keys = sorted(k for k, _ in moves)
    body = "\n".join(ln for _, lines in moves for ln in lines)
    stem = _LIB_SHARD.fullmatch(source["name"]).group(1)
    text = (f"{source['title']}\n\n"
            f"Full entries for [MASTER.md](../../MASTER.md) section 3 (File map), split out of [{stem}]({stem}.md) when a "
            f"train's lanes together took it over its {cap}-byte cap (T-5381): {len(keys)} module(s), {keys[0]} to "
            f"{keys[-1]}.\n\n### plugin/lib modules, {keys[0]} to {keys[-1]}\n\n<details>\n"
            f"<summary>every module, one line each</summary>\n\n{body}\n\n</details>\n")
    return (name, text) if len(text.encode("utf-8", "surrogateescape")) <= cap else None


def _append_bullets(text, moves):
    """T-5381: `text` (a files-lib shard) with the bullets `moves` after its last bullet, or None when it has none."""
    lines = text.split("\n")
    blocks = _bullet_blocks(lines)
    if not blocks:
        return None
    end = blocks[-1][2]
    return "\n".join(lines[:end] + [ln for _, bl in moves for ln in bl] + lines[end:])


def _repoint(master, key, old, new):
    """T-5381: `master` with the one index line of `key` that links `old` (a shard's stem) linking `new`, or None when
    there is not exactly one such line."""
    lines = master.split("\n")
    hits = [n for n, ln in enumerate(lines) if ln.startswith(f"- `{key}`") and ln.endswith(f"](docs/map/{old}.md)")
            and "[→ " in ln]
    if len(hits) != 1:
        return None
    ln = lines[hits[0]]
    lines[hits[0]] = f"{ln[:ln.rfind('[→ ')]}[→ {new}](docs/map/{new}.md)"
    return "\n".join(lines)


def _make_room(over, before, now, cap):
    """T-5381: (the map files to write {path: text}, what moved [str]) that bring the files in `over` (paths this merge
    took over `cap`) back under it, or None when that needs more than moving the lane's own pure additions: a files-lib
    shard's new whole bullets go to the files-lib shard with the most room (or a new one) and their MASTER.md index lines
    follow; MASTER.md over its cap has the lane's new index lines cut to the name and the link, the longest saving first,
    only as many as it takes. `before` {path: text} holds each file in `over` as the merge's base had it; `now` {path:
    text} MASTER.md and every shard as they are. Pure: it reads no file and runs no git."""
    files, notes = dict(now), []
    size = lambda t: len(t.encode("utf-8", "surrogateescape"))  # noqa: E731
    for f in sorted(over):
        if f == "MASTER.md":
            continue
        m = _LIB_SHARD.fullmatch(f)
        moves = _pure_additions(before[f], now[f]) if m else None
        if not moves or "MASTER.md" not in files:
            return None
        master = files["MASTER.md"]
        need = size("".join(ln + "\n" for _, bl in moves for ln in bl))
        room = {p: cap - size(t) for p, t in files.items() if p != f and _LIB_SHARD.fullmatch(p)}
        target = max((p for p, r in room.items() if r >= need), key=lambda p: room[p], default=None)
        made = None
        if target:
            added = _append_bullets(files[target], moves)
        else:
            title = now[f].split("\n", 1)[0]
            made = _new_shard({"name": f, "title": title, "all": list(files)}, moves, cap)
            target, added = made if made else (None, None)
        if not target or added is None:
            return None
        stem, there = _LIB_SHARD.fullmatch(f).group(1), _LIB_SHARD.fullmatch(target).group(1)
        for k, _ in moves:
            master = _repoint(master, k, stem, there)
            if master is None:
                return None
        files["MASTER.md"], files[target], files[f] = master, added, before[f]
        keys = [k for k, _ in moves]
        notes.append(f"{len(keys)} new map entr{'y' if len(keys) == 1 else 'ies'} ({c.joinmore(keys, 4)}) moved from {f} to "
                     f"{target}{' (a new shard)' if made else ''}, their MASTER.md index links repointed")
    if "MASTER.md" in over:
        master, mine = files["MASTER.md"], before["MASTER.md"].split("\n")
        extra = collections.Counter(mine)
        lines, cuts = master.split("\n"), []
        for n, ln in enumerate(lines):
            if extra[ln] > 0:
                extra[ln] -= 1
                continue
            if (m := _INDEX_LINE.fullmatch(ln)) and m.group(1) + " " + m.group(2).strip() != ln:
                cuts.append((len(ln) - len(m.group(1) + " " + m.group(2).strip()), n, m.group(1) + " " + m.group(2).strip()))
        total, shortened = size(master), []
        for gain, n, short in sorted(cuts, reverse=True):
            if total <= cap:
                break
            lines[n], total = short, total - gain
            shortened.append(n)
        if total > cap:
            return None
        files["MASTER.md"] = "\n".join(lines)
        notes.append(f"{len(shortened)} new MASTER.md index line(s) cut to the name and the link")
    return {p: t for p, t in files.items() if t != now.get(p)}, notes


def _over_files(wt, before):
    """T-4980: [(path, size)] of MASTER.md and docs/map files the merge in `wt` took over the cap a Read opens whole
    (MAP_FILE_BYTES), alone or with the lanes merged before it. A file already over it before the merge is the base's, so
    no lane is blamed for it."""
    over = []
    for f in _git(wt, "diff", "--name-only", "-z", before, "HEAD").stdout.split("\0"):
        if f != "MASTER.md" and not (f.startswith("docs/map/") and f.endswith(".md")):
            continue
        try:
            size = os.path.getsize(os.path.join(wt, f))
        except OSError:
            continue
        was = _git(wt, "cat-file", "-s", f"{before}:{f}").stdout.strip()
        if size > c.MAP_FILE_BYTES and not (was.isdigit() and int(was) > c.MAP_FILE_BYTES):
            over.append((f, size))
    return over


def _map_path(wt, f):
    """T-5381: the path of the map file `f` in `wt`, or OSError when it is not a plain file the lane's own tree holds:
    a symlink (a lane commits one to a file outside the scratch tree, and a write through it lands as the user), a
    directory or device, or a path whose parents resolve anywhere but under `wt` (docs/map itself a link). A file that
    does not exist yet is fine: it is a new shard."""
    root = os.path.realpath(wt)
    path = os.path.join(root, f)
    if os.path.realpath(os.path.dirname(path)) != os.path.dirname(path):
        raise OSError(f"{f}: a parent directory is a link or leaves the tree")
    if os.path.lexists(path) and (os.path.islink(path) or not os.path.isfile(path)):
        raise OSError(f"{f}: not a regular file")
    return path


def _read_map(wt, paths):
    """T-5381: {path: text} of the files `paths` in `wt` (none for one that does not exist), as bytes kept apart from the
    platform's newline and encoding. OSError for a link or a file that is not a plain one (_map_path)."""
    out = {}
    for f in paths:
        path = _map_path(wt, f)
        if not os.path.lexists(path):
            continue
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as fh:
            out[f] = fh.read().decode("utf-8", "surrogateescape")
    return out


def _write_map(wt, f, text):
    """T-5381: write `text` to the map file `f` in `wt` without following a link: _map_path first, then O_NOFOLLOW so a
    link made between the check and the open fails too (OSError)."""
    path = _map_path(wt, f)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o644)
    with os.fdopen(fd, "wb") as fh:
        fh.write(text.encode("utf-8", "surrogateescape"))


def _relieve(wt, b, before, over, moved):
    """T-5381: True when the merge in `wt` was amended to fit the cap (_make_room), the notes in `moved` {lane id:
    [str]}; False with the tree reset to the merge as it was when that cannot be done. Anything that goes wrong
    (a file that can't be read or written, git refusing) is False: the caller leaves the lane out as before."""
    ident = ("-c", "user.name=sampo", "-c", "user.email=sampo@localhost")
    merged = _git(wt, "rev-parse", "HEAD").stdout.strip()
    try:
        names = ["MASTER.md"] + [os.path.relpath(p, wt).replace(os.sep, "/") for p in c.map_shards(wt)]
        now = _read_map(wt, names)
        old = {}
        for f in over:
            r = subprocess.run(["git", "-C", wt, "show", f"{before}:{f}"], capture_output=True, timeout=60)
            if r.returncode:
                return False
            old[f] = r.stdout.decode("utf-8", "surrogateescape")
        got = _make_room(over, old, now, c.MAP_FILE_BYTES)
        if got is None:
            return False
        for f in got[0]:  # every target checked before the first write: a link anywhere is a refusal, not a half move
            _map_path(wt, f)
        for f, text in got[0].items():
            _write_map(wt, f, text)
        if _git(wt, "add", "--", *got[0]).returncode or _git(wt, *ident, "commit", "-q", "--amend", "--no-edit").returncode:
            raise OSError("git refused the amend")
        if moved is not None:
            moved[b.id] = got[1]
        return True
    except (OSError, KeyError, ValueError, subprocess.SubprocessError):
        _git(wt, "reset", "-q", "--hard", merged)
        _git(wt, "clean", "-fdq", "--", "docs/map")
        return False


def _over_cap(wt, b, before, log, moved=None):
    """T-4980: the merge's head sha, or None with the merge undone and the lane left out when it took MASTER.md or a
    docs/map file over the cap a Read opens whole (MAP_FILE_BYTES), alone or with the lanes merged before it: a gate
    and its bisection found that in about 40 minutes (2026-11-15, twice). A file already over it before the merge is
    the base's, so no lane is blamed for it.
    T-5381: before it is left out, the merge is amended to fit when the lane only added (_make_room: a files-lib shard's
    new whole bullets move to a shard with room and their index links follow; MASTER.md's new index lines are cut to the
    short form): ~119 waiting lanes each fit alone and together took files-lib-4 from 76 to 119 KB. What moved goes in
    `moved` {lane id: [str]} for the train's report."""
    if moved is not None:
        moved.pop(b.id, None)
    over = _over_files(wt, before)
    if over and _relieve(wt, b, before, [f for f, _ in over], moved):
        over = _over_files(wt, before)
        if over and moved is not None:
            moved.pop(b.id, None)
    if not over:
        return _git(wt, "rev-parse", "HEAD").stdout.strip()
    _git(wt, "reset", "-q", "--hard", before)
    _git(wt, "clean", "-fdq", "--", "docs/map")
    log.append((b.id, f"takes {c.joinmore([f'{f} ({n} bytes)' for f, n in over], 4)} over its {c.MAP_FILE_BYTES}-byte cap "
                      "with the lanes merged before it: move its map line to a docs/map file with room (sampo selfcheck "
                      "names them)"))
    return None


def _probe(p, main, base, b, tip, notes, tests=True, stack=()):
    """T-3474: why this lane can't land, known before any full gate run, or ''. `git merge-tree` names a conflict with
    the base in milliseconds; the tests affected by the lane's change (cli.affected, as `sampo ship` runs them first)
    run on base+lane in a throwaway tree, naming a red lane in a minute instead of a bisection of full gate runs. A
    timeout (124) or a run of no tests (5) proves nothing, so the lane goes on to the gates. Before blaming, the red
    classes rerun once on base+lane (green: a flake) and then on the bare base (red there too: the base's); each goes
    on to the gates with a line in `notes`."""
    from sampo import cli
    refused = _refused_clash(main, base, tip)  # an old git without merge-tree: None, left to the train's own merge
    if refused:  # T-4375, T-5937: a clash only in map entries and unionable .py insertions is the train's to merge
        files, why = refused
        return "conflicts with the base" + (f": {c.joinmore(files, 8)}" if files else "") + (f" ({why})" if why else "")
    if not tests:  # T-3770: the gate runs this lane's affected tests itself, and a red gate names its lane (T-3602)
        return ""

    def attempt():  # T-4728: the tree can be removed under it; a second loss is the train's to stop, not this lane's fault
        seen = []
        return _probe_once(p, main, base, b, tip, seen, cli, stack), seen
    try:
        why, seen = _rebuilding(p, f"the probe of {b.id}", attempt)
    except c.PolicyError as e:  # starts with WT_GONE: the train raises it (a child's result names a lane's reason)
        return str(e)
    notes.extend(seen)
    return why


def _probe_once(p, main, base, b, tip, notes, cli, stack=()):
    """_probe's work on one scratch tree (base + the lane merged); raises _Lost when something else removes the tree.
    T-3642: `stack`, the tips of the lanes ahead of this one in its train that probed green, are merged in first, so a
    lane built on one of them (its tests import that lane's code) is probed on the tree the train would land it on."""
    wt = c.scratch_tree("sampo-probe-", main)  # T-4735
    try:
        if _git(main, "worktree", "add", "-q", "--detach", wt, base).returncode or any(
                _git(wt, "-c", "user.name=sampo", "-c", "user.email=sampo@localhost", "merge", "--no-ff", "--no-edit",
                     s).returncode for s in (*stack, tip)):
            _lost_check(wt)  # a merge git could not run in a vanished folder is no refusal of the lane
            return ""
        _lost_check(wt)
        pw = c.Project(p.slug, wt, p.dir, p.lane)
        try:
            cmd, tests, changed = cli.affected(pw, since=base)
        except Exception:  # no affected command configured, or no map: the full gates still decide
            return ""
        if not cmd:
            return ""
        held = _ran_green(pw, b, tests, changed)
        if held:
            notes.append((b.id, f"{SKIPPED}: its own green run of these {len(tests)} test(s) on tree {held[:9]} "
                                "still holds (nothing they cover differs from base+lane)"))
            return ""
        firsts = {}  # T-5047: class -> [(test, first exception line)] from the first run's record, when it left one

        def run(cmd, stamp=False):  # (exit, the classes it names red)
            cwd, cmd, _ = c.normalize_verify(wt, cmd)  # T-3411's cwd fix first: the nice wrapper would hide it
            env, _ = cli._venv_env(wt, cpu_env(p), cmd)  # T-4150: the project's own interpreter, as the lane ran it
            rid, raw = (c.new_run_id(cmd) if stamp else None), cmd  # T-5047: the first run's record names its failures
            if shutil.which("nice"):  # the probe yields to whatever else the machine runs
                cmd = "nice -n 10 bash -c " + shlex.quote(cmd)
            _lost_check(wt)
            code, out = _measured_once(lambda: c.run_command(cwd, cmd, c.load_scaled(900), priority=True,  # T-3614: ahead of lane runs
                                                            env=env, run_id=rid, origin="probe"))  # T-3757; T-3982: timing re-measured
            _lost_check(wt)  # a run in a vanished folder ends 127: that is the loss, not a red lane
            if rid and code not in (0, 5, 124):
                firsts.update(_first_failures(wt, raw, rid))
            return code, set(_failed(out))

        def again(classes):  # the red classes alone where the runner names them (pm_rerun_cmd), else cmd again
            return run(pm_rerun_cmd(wt, sorted(classes)) or cmd)

        code, bad = run(cmd, stamp=True)
        if code in (0, 5, 124):
            return ""
        if not bad:
            return f"{PROBE_RED}: exit {code}"
        code, red = again(bad)
        still = ((bad & red) or bad) if code else set()  # a flake is green on the rerun; a red naming none stays red
        if bad - still:
            notes.append((b.id, f"flaky (red once, green on a rerun): {_with_first(sorted(bad - still), firsts)}"))
        _git(wt, "reset", "-q", "--hard", base)
        based = (still & again(still)[1]) if still else set()  # red without the lane too: the base's, not the lane's
        mine = c.own_test_modules(list(changed or ()), _verify_of(b))  # T-5982: a lane's own test is never the base's
        based = {k for k in based if not c.is_own_test(k, mine)}
        if based:
            notes.append((b.id, f"its affected tests are red on the base itself: {c.joinmore(sorted(based), 6)}; "
                                "left to the gates"))
        blame = still - based
        return PROBE_RED + ": " + _with_first(sorted(blame), firsts) if blame else ""
    finally:
        _git(main, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
        c.scratch_release(wt)
        _git(main, "worktree", "prune")


def _ran_green(p, b, tests, changed):
    """T-3531: a tree the lane's own evidence ran every one of `tests` green on (ran, exit 0, each named by path or
    bare name), when its diff to base+lane (p.root's HEAD) touches none of the tests, the sources the map links them to
    or the lane's changed files: that run still holds, so the probe needn't repeat it; '' when none does. Evidence keeps
    no base, but its tree is base+lane as it ran, which is the base's diff and the lane's later edits in one. A wrong
    skip costs a bisection, never a red landing: the full gates still run."""
    from sampo import map as smap
    links = smap.load(p).get("tests") or {}
    cover = set(tests) | set(changed) | {s for t in tests for s in links.get(t, [])}
    dirs = tuple(s for s in cover if s.endswith("/"))  # a folder link (site/) covers what's under it
    now = _git(p.root, "rev-parse", "HEAD^{tree}").stdout.strip()
    holds, named, last = {}, set(), ""
    for line in b.evidence():
        m, t = re.match(r"- (?:\((?:step|ac) \d+\) )?`(.*?)` → exit 0 ", line), c._TREE_MARK.search(line)
        if not (m and t and c._RAN_MARK in line) or c.NEVER_RAN in line:
            continue
        tree = t.group(1)
        if tree not in holds:
            d = _git(p.root, "diff", "--name-only", tree, now)
            holds[tree] = not d.returncode and not any(f in cover or f.startswith(dirs) for f in d.stdout.splitlines())
        if holds[tree]:
            named |= c.runner_names(m.group(1))  # T-5862: only what a test runner was handed, not any word of the command
            last = tree
    return last if last and all(os.path.basename(t) in named or os.path.basename(t).rsplit(".", 1)[0] in named for t in tests) else ""


MOVED = "the lane moved while merging: run it again"  # T-4756: its tip is not the one `lane merge` judged


def live_mode(p):
    """T-5444 (T-4308's mode, a project's meta train_mode=live): a lane lands at once on its own record, with no criteria stage, no front
    gate and no batch cap; the full suite runs behind on the merged head (lanes.pm_run, T-3141/T-3446/T-3800) and reverts
    the merge that turned it red. On 2026-11-21 83 finished lanes waited here at 2 landed per 2 h, each train's front gate
    2-5 h. FOREMAN_FULL_GATE=1 forces the gated train; unset, a project is gated."""
    if os.environ.get("FOREMAN_FULL_GATE", "") not in ("", "0"):
        return False
    return c.read_meta(p).get("train_mode") == "live"  # set per project: sampo lane mode live|gated


def _dep_hold(p, b, main):
    """T-5725 review: why the land leaves out a lane stacked on another lane (meta stacked_on: built on that lane's
    unlanded tip), or None. Its commits carry the dependency's, so landing it first would put them on main unreviewed and
    unchecked, whatever land_key's order says: it waits until the dependency's tip is an ancestor of main. A dependency
    with no brief or no branch (landed and cleaned up) holds nothing; so does a dropped one, whose unmerged branch survives
    `lane rm` and never lands; git unable to say holds nothing either."""
    dep_id = str((b.meta or {}).get("stacked_on") or "")
    if not dep_id:
        return None
    dep = next((x for x in c.load_briefs(p) if x.id == dep_id), None)
    tip = _lane_tip(main, dep) if dep and dep.status != "dropped" else ""
    if not tip or _git(main, "merge-base", "--is-ancestor", tip, "HEAD").returncode != 1:
        return None
    if dep.status == "blocked":
        return _blocked_base_hold(p, b, dep)
    return f"held: built on {dep_id}, whose lane tip is not on main yet; it joins once {dep_id} has landed"


STACK_REQUEUE_H = 24  # T-7322: a stack held on a blocked base puts that base back in the queue at most this often


def _blocked_base_hold(p, b, dep):
    """T-7322: a stack on a blocked base waited with no end (T-6309/T-6312 on T-5731, 7+ hours, "joins once T-5731 has
    landed" every land). The hold names the base's block reason, and the base goes back in the queue (its recovery runs
    again) at most once a day: a base blocked again keeps the stack held and waits another day for its next re-queue."""
    from sampo import blocked as sblocked
    from sampo import cli
    from sampo import lanes
    _, reason = sblocked.last_block(dep)
    why = f"held: built on {dep.id}, which is blocked ({reason or 'no reason recorded'}); "
    if not dep.meta.get("lane_stop") or not lanes._capped(dep):  # T-8407: only a machine cap a lane stop made is reopened; a person's block (even on a stale lane_stop) is its owner's
        return why + f"{dep.id} is blocked and not by a lane stop, so it waits for its owner to move it"
    if len(lanes._recoveries(dep)) >= lanes.RECOVERIES_MAX:  # T-8407: the cap stands; a base at it stays blocked for a person
        return why + f"{dep.id} has used its {lanes.RECOVERIES_MAX} recoveries, so it stays blocked for a person"
    now = c.now()
    if _requeued_today(dep, now):
        return why + f"it is back in the queue once a day ({STACK_REQUEUE_H} h after {dep.meta['stack_requeued']})"

    def back(x):  # under the project lock: the checks again on the brief as it is now, not as the hold loaded it
        if not x.meta.get("lane_stop") or not lanes._capped(x) or len(lanes._recoveries(x)) >= lanes.RECOVERIES_MAX or _requeued_today(x, now):
            raise c.PolicyError(f"{x.id} changed since the hold read it")
        kept = x.meta.get("recoveries")  # reopen() clears the count; the cap (lanes.RECOVERIES_MAX) must still see it
        sblocked.reopen(x, f"unblocked: lane {b.id} is stacked on it and held")
        if kept:
            x.meta["recoveries"] = kept
        x.meta["stack_requeued"] = now
    try:
        cli.mutate(p, dep.id, back, "task_unblock", {"reason": f"stacked lane {b.id} held on this blocked base", "by": "stack"},
                   wait=0)  # T-9379: the land polls this every pass; a busy lock is named and retried next land, never waited on
    except c.LockTimeout:  # another process holds the lock: nothing changed, and the next land asks again
        return why + f"{dep.id} is not re-queued yet: the project lock is busy, the next land tries again"
    except c.PolicyError:  # no longer blocked by a lane stop (closed, re-queued or moved on): the hold names what it is
        return why + "it is no longer blocked by a lane stop: the hold clears when its lane lands"
    return why + f"{dep.id} is back in the queue to retry its recovery"


def _requeued_today(dep, now):
    """T-7322: a stack re-queued this base less than STACK_REQUEUE_H ago. A stamp later than now (a clock set ahead, a
    hand-edited brief) is not that: it would hold the base until the clock caught up."""
    last = c.parse_ts(dep.meta.get("stack_requeued") or "")
    return last is not None and 0 <= (c.parse_ts(now) - last).total_seconds() < STACK_REQUEUE_H * 3600


def _lane_hold(p, b, sha, main, memo=None):
    """Why the land leaves this lane out at `sha`, or None. A lane stacked on an unlanded dependency waits for it
    (_dep_hold, T-5725). Gated: its own check running, queued, red or missing
    (_check_hold, _unchecked). Live (T-5444): only a red check that its current checker gave; the behind suite judges
    the rest after the merge. T-5968: in both modes a lane with no review recorded at its tip is held first
    (lanes.review_hold: the accept's stamp, or audits on the lane's tree); the land asks the lane pilot for it (_land_trains)."""
    from sampo import lanes
    if dep := _dep_hold(p, b, main):
        return dep
    if why := lanes.review_hold(b, sha, memo):  # memo: the land's own (one look per lane and tip, not one per poll)
        return why
    why = _check_hold(b, sha, main) or (None if live_mode(p) else _unchecked(b, sha, main))
    if why and live_mode(p) and not (why.startswith("held: check red") and "has changed since it ran" not in why):
        return None
    return why


LIVE_SMOKE = ("-m", "compileall", "-q", "plugin/lib", "plugin/hooks")  # T-5444: a merged syntax error never reaches the hooks


def _live_smoke(wt):
    """T-5444: '' when the merged tree compiles (Sampo's own tree: its hooks run from trunk), else the error. Other
    projects (no plugin/lib/sampo) have nothing to brick: ''."""
    if not os.path.isdir(os.path.join(wt, "plugin", "lib", "sampo")):
        return ""
    # -I: a compileall.py planted in the tree is not run
    r = subprocess.run([sys.executable, "-I", *LIVE_SMOKE], cwd=wt, capture_output=True, text=True, timeout=300)
    return "" if r.returncode == 0 else (r.stdout + r.stderr).strip()[-600:] or f"exit {r.returncode}"


def _hook_smoke(wt, main=None, base=None):
    """T-5042 (a slice of T-4308): '' when the merged tree's hooks answer hooksmoke.run's payloads (a second or so, no
    background work), else why. Only a tree with plugin/hooks/hook has hooks to smoke: other projects get ''. A tree that
    lost the hook its base or trunk's HEAD (main) had is refused: a lane that deletes or moves it is not skipped. T-5042
    audit: a hook committed as a link is refused (it would run a file outside the tree); the why is plain() text."""
    hook = os.path.join(wt, "plugin", "hooks", "hook")
    if os.path.realpath(hook) != os.path.join(os.path.realpath(wt), "plugin", "hooks", "hook"):  # a link at any level
        return "plugin/hooks/hook is a symlink (or sits under one): a lane may not smoke a file outside its tree"
    if not os.path.isfile(hook):
        if main and any(_git(main, "cat-file", "-e", f"{ref}:plugin/hooks/hook").returncode == 0
                        for ref in ({base, "HEAD"} - {None, ""})):
            return "plugin/hooks/hook is gone from the merged tree (a lane deleted or moved it)"
        return ""
    ok, why = hooksmoke.run(os.path.join(wt, "plugin"))
    return "" if ok else c.plain(why)


class ShapeVerdict(typing.NamedTuple):
    """T-5806: a repo-shape run's result: verdict 'green' | 'red' | 'cut' (no verdict), names the red classes joined (for a
    cut built by the search: why there is no verdict), secs the seconds a fresh run took (0 for a verdict from the cache).
    T-7756: repo_reds, of a red, the names its repo-shape run gave: only those need the base's repo-shape verdict to be
    blamed on a lane ('' for a red only the live gate's extra modules gave, which _live_shape judged on the base itself)."""
    verdict: str
    names: str = ""
    secs: float = 0.0
    repo_reds: str = ""
    tests: str = ""  # T-5811: the failing tests (module.Class.test) the base was not red on, named in the refusal

    @property
    def why(self):
        """What a refusal says ('' when green): red names the classes, a cut (no verdict) is refused too."""
        if self.verdict == "red":
            return (f"the merged tree breaks the repo-shape classes: {self.names}"
                    + (f" (new tests: {self.tests})" if self.tests else ""))
        if self.verdict == "cut":
            return (f"its repo-shape run has no verdict: {self.names}" if self.names else
                    f"its repo-shape run was cut (no verdict) at {SHAPE_BATCH_WALL_ENV}={shape_batch_wall()} s")
        return ""


SHAPE_DOCS_ONLY = ("docs/map/", "docs/assets/", "site/assets/diagrams/", "research/models/", "CHANGELOG.md")  # test_docs reads these
SHAPE_INERT = ("docs/", "research/")  # (what is not in SHAPE_DOCS_ONLY) read by no module but the repo-wide old-namespace grep
SHAPE_ALWAYS = ("test_rename_scan",)  # git-greps the whole repo for the old namespace: any file can turn it red (one grep)


def shape_classes(files):
    """T-5935: the repo-shape modules (core.repo_shape_modules) a change to `files` can turn red. Only the files known to
    be read by one module narrow the run: the map, the diagrams, the frozen models (site build) and the changelog are
    test_docs's; a docs page or a research note is no module's input. Any other file (the plugin, the front docs and the
    site that test_rename_scan scans, a bench readme, a workflow) may reach any module. test_rename_scan always runs: its
    old-namespace grep covers every tracked file (SHAPE_ALWAYS). None for no list (every module runs, as before) and for
    a change that may reach every module."""
    if not files:
        return None
    docs = False
    for f in files:
        f = str(f)
        if f.startswith(SHAPE_DOCS_ONLY):
            docs = True
        elif not f.startswith(SHAPE_INERT):
            return None
    return [m for m in c.repo_shape_modules() if m in SHAPE_ALWAYS or docs and m == "test_docs"]


def _repo_shape_verdict(wt, p=None, main=None, base=None, classes=None, files=None, own=()):
    """T-5590: the live train's one repo-shape run on the merged tree, before anything lands (a module, an env name or a
    help position a lane adds is red here, not on trunk). T-5806: a ShapeVerdict, so _run splits a red batch by lane:
    green when the tree is green or not a Sampo tree (_shape_tree).
    T-5805: given the project, main and the base sha, a red tree runs the base's shape too (once per base, cached) and is
    red only for the classes not red on the base: those are trunk's, filed once as an express FIX (the key is the class
    set) and never stop a train (a class red on the merged tree but green on the base still does). A base with no
    verdict forgives nothing.
    T-5853: `classes` (the red classes a batch run named, joined) runs only those: a subset tree of the cull.
    T-5935: `files` (the train's changed files) runs only the modules whose inputs changed (shape_classes): none for a
    train that changed no input of any, which is green with no run.
    T-5982: `own` (c.own_test_modules of the batch's lanes; None: unknown, () none) names the tests a lane changed or
    whose criterion names them: such a class is the lane's even when the base is red on it, and is never forgiven.
    T-7756: a narrowed run (`classes`, a subset tree) whose reds are no repo-shape class asks no base run: they are the
    live gate's extra modules, judged on the base already (a whole repo-shape run of the base there was minutes for no
    verdict it could use)."""
    if not _shape_tree(wt):
        return ShapeVerdict("green")
    narrowed = bool(classes)
    if not classes and (sub := shape_classes(files)) is not None:
        if not sub:
            return ShapeVerdict("green")
        classes = ", ".join(sub)
    t0 = time.monotonic()
    mtests = []  # T-5811: the failing test ids the run's record carries (module.Class.test)
    fresh = []  # T-5811: the batch's own failing tests (set when a base run forgives some)
    verdict, names = _shape_run(wt, shape_batch_wall(), classes or None, priority=True, tests=mtests)
    secs = time.monotonic() - t0
    if verdict == "red" and p is not None and main and base and (not narrowed or _repo_shape_reds(names)):
        try:
            old = _base_shape_red(p, main, base)
        except Exception:  # noqa: BLE001: no base verdict forgives nothing
            old = None
        if old:  # T-5982: a class whose module a lane changed (`own`, None: unknown) is that lane's, red on the base or not
            own = own() if callable(own) else own  # asked only here: a green tree needs no diff
            new, fresh = _fresh_shape(names, mtests, old, _base_shape_tests(p, base), own)
            if not new:
                _trunk_red_capture(p, base, old)
                return ShapeVerdict("green", "", secs)
            names = ", ".join(new)
    if verdict != "red":
        return ShapeVerdict(verdict, names, secs)
    return ShapeVerdict(verdict, names, secs, ", ".join(_repo_shape_reds(names)) if narrowed else names,
                        tests=", ".join(fresh))


def _repo_shape_reds(names):
    """T-7756: the red names (joined) whose module is a repo-shape module (core.repo_shape_modules); the live gate's
    extra modules never are one (_live_extra_names leaves them out)."""
    mods = set(c.repo_shape_modules())
    return [n for n in re.split(r"[,\s]+", names or "") if n and _mod(n.partition("::")[0]) in mods]


def _fresh_shape(names, mtests, old, old_tests, own):
    """T-5811: (the red classes that are the batch's, the failing tests in them that are). A class red on the base is
    forgiven by its test ids: only the ids the base's run found red in it are, so a new test in the same class is the
    batch's, refused and named. A class the base kept no test ids for is forgiven as a whole only when the merged run
    carries no failing id in it either (T-6681: a new id there can't be proven the base's). `own` (None:
    unknown): a class whose module a lane owns is never forgiven."""
    fresh_cls, fresh_tests = [], []
    for n in (x.strip() for x in (names or "").split(",")):
        if not n:
            continue
        ids = [t for t in mtests if t.rpartition(".")[0] == n]
        if n not in old or c.is_own_test(n, own):
            fresh_cls.append(n)
            fresh_tests += ids
            continue
        known = {t for t in old_tests if t.rpartition(".")[0] == n}
        if not known:  # T-6681 review: no base ids to match: a failing id the merged run carries here is the batch's, not forgiven
            if ids:
                fresh_cls.append(n)
                fresh_tests += ids
            continue
        if not ids:  # the merged run red in this class but carried no failing id: nothing proves it is the base's, so it is refused
            fresh_cls.append(n)
            continue
        if fresh := [t for t in ids if t not in known]:
            fresh_cls.append(n)
            fresh_tests += fresh
    return fresh_cls, fresh_tests


SHAPE_CULL_WALLS = 2  # T-5806: the fresh shape seconds one cull may spend, in batch walls (shape_batch_wall()); cache hits are free


def _names_red(k, names):
    """T-8440: whether a run whose red named `names` (joined) is red on the class `k`: k itself or a name inside it (k a
    module, the run named its class). A base whose runner is red on test_docs, asked for test_run, is not red on test_run."""
    return any(n == k or n.startswith(k + ".") for n in (x.strip() for x in (names or "").split(",")) if n)


SHAPE_ALONE_SHARE = 0.7  # T-10486: the share of the free CPUs the alone probes of one cull may use at once
SHAPE_ALONE_MAX = 16  # T-10486: and the most of them at once, whatever the host has free


def _alone_jobs(n):
    """T-10486: how many of `n` alone probes run at once: SHAPE_ALONE_SHARE of the CPUs free now (the host's CPU count less
    its one-minute load), 1 to min(n, SHAPE_ALONE_MAX). A loaded host still gets one; an unreadable load, four."""
    host = c.host_load()
    free = (host[1] - host[0]) if host else 4
    return max(1, min(n, SHAPE_ALONE_MAX, int(free * SHAPE_ALONE_SHARE)))


def _alone_probe(ids, alone, jobs=None, wall=None):
    """T-10486: {lane id: its red ShapeVerdict} for the lanes of `ids` red alone, from `alone(id) -> ShapeVerdict` (a lane
    on the base, in a tree of its own) run `jobs` at once (default _alone_jobs). A probe that gave no verdict (a cut, None,
    a tree that would not build: any exception but a PolicyError) names no lane: that lane is left to the halving. A
    PolicyError (the trunk moved, a spent wall) ends the cull, once every probe is done. `wall` seconds (None: no limit)
    after the first probe no new one starts: the lanes left unprobed go to the halving, so the pass is bounded."""
    end = None if wall is None else time.monotonic() + wall

    def one(i):
        if end is not None and time.monotonic() >= end:
            return None
        try:
            v = alone(i)
        except c.PolicyError:
            raise
        except Exception:  # noqa: BLE001: no verdict is no blame
            return None
        return v if v is not None and v.verdict == "red" else None
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs or _alone_jobs(len(ids))) as pool:
        futs = {i: pool.submit(one, i) for i in ids}
    return {i: v for i, f in futs.items() if (v := f.result()) is not None}  # raises the first PolicyError, in lane order


JUST_MERGED_S = 3 * 3600  # T-10409: how long a merged lane's new test file counts as just merged (the tests of the last trains)


def _just_merged_tests(main, base, window=JUST_MERGED_S):
    """T-10409: the modules of the test files lanes added to `base`'s history in the last `window` seconds (a lane's merge
    commit's diff against its first parent: what that lane brought; a plain commit on trunk is no lane's merge and
    counts none). A class red in one of them is that merged lane's, not a later lane's: it stays the base's red until its
    own FIX closes. A base git cannot read gives none (nothing is known)."""
    r = _git(main, "log", base, "--first-parent", "--merges", "-m", "--diff-filter=A", "--name-only", "--format=", f"--since={int(window)} seconds ago")
    if r.returncode:
        return set()
    return {_stem(f) for f in r.stdout.splitlines() if os.path.basename(f).startswith("test_") and f.endswith(".py")}


def _fix_classes(p):
    """T-10409: the classes the open trunk-red FIXes name (meta trunk_red, filed by _trunk_red_capture and the lanes' own
    pm_inherited), as _fix_open reads them: a closed FIX names no class any more."""
    out = set()
    for b in c.load_briefs(p):
        red = b.meta.get("trunk_red")
        if isinstance(red, list) and b.status not in c.CLOSED:
            out.update(x for x in red if isinstance(x, str))
    return out


def _flaky_classes(p):
    """T-10409: the red names the flake ledger (flakes.json, the one flake source read) holds as known flakes: KNOWN_FAILS
    fails or more and one inside KNOWN_DAYS days (flake_forecast.classify's rule). {} when the ledger is not there."""
    from sampo import flake_forecast as ff
    flaky = ff.history(p.dir)
    known, _new = ff.classify(flaky, sorted(flaky), None) if flaky else ([], [])
    return {k["name"] for k in known}


def _known_shape(p, main, base, classes, own=(), merged_tests=True):
    """T-10409: {class: why it is no lane's} for the red `classes` that are known red before any lane is blamed: red on the
    base's cached shape run, named by an open trunk-red FIX that run.py's records still show red on trunk's tree (a stale FIX
    excuses nothing), a known flake, or a module a lane merged in the last JUST_MERGED_S seconds added as a test. A class in a
    module a lane of this batch changed or names in its criterion (`own`, c.own_test_modules) is the lane's, known or not;
    `own` None (unknown) knows nothing: fails closed. `merged_tests` False skips the just-merged source (the gate's blame).
    A class no source names is not in the answer."""
    names = [k for k in dict.fromkeys(classes) if not c.is_own_test(k, own)]
    if not names:
        return {}
    out = {}
    cached = set(_base_shape_cached(p, base) or ())
    out.update({k: "red on the base" for k in names if k in cached})
    fixes = _fix_classes(p) & set(names)
    if fixes := {k for k in fixes if k not in out}:
        out.update({k: "trunk red" for k in _known_red(main, fixes)})
    merged = _just_merged_tests(main, base) if merged_tests else set()  # the gate's blame skips it: a git log cannot tell a lane's own new test from a merged one's
    out.update({k: "a just-merged lane's new test" for k in names if k not in out and c.test_module(k) in merged})
    flaky = _flaky_classes(p)
    out.update({k: "a known flake" for k in names if k not in out and k in flaky})
    return out


def _live_shape_known(wt, p=None, main=None, base=None, classes=None, files=None, own=(), known=None):
    """T-10409: _live_shape's verdict less the classes `known` (_known_shape's closure) says are already red on trunk, a
    known flake or a just-merged lane's new test (_drop_known): a train whose only reds are those lands with nothing to
    split. The base's own judgment stays _live_shape's."""
    got = _live_shape(wt, p, main, base, classes, files, own)
    return _drop_known(got, known) if known else got


def _drop_known(v, known):
    """T-10409: the ShapeVerdict `v` less the red classes `known(classes)` says are no lane's (its repo_reds likewise); green
    when none is left. A verdict that is not red, or names no class, is returned as it is."""
    if v.verdict != "red":
        return v
    names = [n for n in re.split(r"[,\s]+", v.names or "") if n]
    kn = known(names) if names else {}
    if not kn:
        return v
    left = [n for n in names if n not in kn]
    if not left:
        return ShapeVerdict("green", "", v.secs)
    reds = [n for n in re.split(r"[,\s]+", v.repo_reds or "") if n and n not in kn]
    return v._replace(names=", ".join(left), repo_reds=", ".join(reds))


def _shape_cull(ids, shape, suspects=(), budget=None, base_rerun=None, notes=None, own=(), known=None, alone=None, jobs=None):
    """T-5806: {lane id: (why, its classes)} the lanes to park so the rest of `ids` (merge order) is green on the repo-shape
    classes, from `shape(ids subset, fresh=False) -> ShapeVerdict` (the caller merges that subset on a fresh tree and
    caches a verdict per tree; `fresh` skips the cache).
    T-10486 `alone(id) -> ShapeVerdict` (given, with more than one lane): every lane is first judged alone (the base plus
    that lane, a tree of its own), all at once (`jobs`, default _alone_jobs), and exactly the lanes red alone are parked
    (_alone_probe); the rest is judged in one rebuild, and only a red that no lane shows alone (a pair, a budget) goes on
    to the search below, over the lanes left. 72 lanes with three culprits took about 50 min by halving, a round each.
    The lanes the red classes name (`suspects`) go out first: the rest of the batch green means the culprits are among
    them, and only those are searched, on top of the rest (so a pair of which only one is named parks that one alone: the
    land stays safe, the other lane is judged on the next train). Else (or after that) the prefix bisect of _run's gate red:
    the lane whose merge turns the prefix red; one red alone with the lanes before it green is the culprit, one green alone
    is parked with the earlier lane it needs (a second bisect), both, as no lane is red alone there. The bisect takes a
    red to be monotonic: when no prefix of the whole batch is red, the batch's red is run once more, uncached, and a green
    rerun lands it all with nothing parked (a flake). A cut run (no verdict) raises, and so does a search that has spent
    `budget` fresh seconds (default SHAPE_CULL_WALLS batch walls): nothing is parked then.
    T-5880, T-7857: when any lane is parked, each class a parked lane names is judged once on the base alone
    (`base_rerun(class) -> ShapeVerdict`, as the subset trees ran it), and (class, the rerun's verdict, number of lanes) is
    appended to `notes`. A red on the base drops the class from every park (a lane left with none is not parked); a green
    one drops it only when it is red in every parked lane's tree (a flake under load, as 16 of 16 lanes parked for
    test_fast_equiv.Passthrough: no lane is to blame for it). A cut rerun raises when every lane is parked (nothing to keep
    the parks on); on a partial park it parks as before, the class staying the parked lanes' red.
    T-5982 `own` (None: unknown): a class whose module a lane changed or names in its criterion is never dropped as no
    lane's: it stays the parked lanes' red.
    T-10409 `known(classes) -> {class: why}` (_known_shape): the classes a verdict names that are already red on trunk, a
    known flake or a just-merged lane's new test are dropped from every verdict before the search reads it, so no lane is
    parked for them (nor a fresh second spent searching for them, nor a base rerun asked); a red verdict left with none is
    green. A cut is never touched."""
    if known:
        judged = shape

        def shape(sel, fresh=False):
            v = judged(sel, fresh=True) if fresh else judged(sel)
            return _drop_known(v, known)
    parked, spent = {}, [0.0]
    cap = SHAPE_CULL_WALLS * shape_batch_wall() if budget is None else budget
    order = {i: n for n, i in enumerate(ids)}

    def run(sel, fresh=False):
        if spent[0] >= cap:
            raise c.PolicyError(f"the repo-shape search for the lane(s) that turn it red spent {int(spent[0])} s of fresh runs "
                                f"(cap {int(cap)} s, {SHAPE_CULL_WALLS} x {SHAPE_BATCH_WALL_ENV}): nothing landed and no lane "
                                "parked; fix the red classes or land fewer lanes")
        v = shape(sorted(sel, key=order.get), fresh=True) if fresh else shape(sorted(sel, key=order.get))
        spent[0] += v.secs
        if v.verdict == "cut":
            raise c.PolicyError(v.why + ": nothing landed and no lane parked")
        return v

    if alone and len(ids) > 1:  # T-10486: every lane alone, at once: the lanes red alone are parked, the rest is judged below
        # its own wall (the cull's cap): the halving below keeps the whole cap, so the worst case is twice it, never more
        for i, v in _alone_probe(ids, alone, jobs, cap).items():
            if known:  # T-10409: a class no lane is to blame for parks no lane (judged here, once, not in the probe threads)
                v = _drop_known(v, known)
            if v.verdict == "red":
                parked[i] = (f"its merge turns the repo-shape classes red ({v.names or 'unnamed'}), alone on the base too", v.names)
    live = [i for i in ids if i not in parked]
    fixed, pool = [], list(live)  # fixed: lanes proven green together, never parked; pool: where the culprits are
    if (sus := [i for i in live if i in set(suspects)]) and len(sus) < len(live):
        rest = [i for i in live if i not in sus]
        if run(rest).verdict == "green":
            fixed, pool = rest, sus
    while pool:
        top = run(fixed + pool)
        if top.verdict == "green":
            break
        lo, hi, red = 0, len(pool), top
        while hi - lo > 1:
            mid = (lo + hi) // 2
            got = run(fixed + pool[:mid])
            lo, hi, red = (lo, mid, got) if got.verdict == "red" else (mid, hi, red)
        if hi == len(pool) and len(fixed) + len(pool) == len(live):  # the whole batch (less the lanes red alone), no prefix of it red
            if (again := run(fixed + pool, fresh=True)).verdict == "green":  # no prefix red: the batch's red was a flake
                break
            red = again
        h, group = pool[hi - 1], [pool[hi - 1]]
        if hi > 1 and run(fixed + [h]).verdict != "red":  # green alone: it needs an earlier lane of the pool
            lo2, hi2 = 0, hi - 1
            while hi2 - lo2 > 1:
                mid = (lo2 + hi2) // 2
                lo2, hi2 = (lo2, mid) if run(fixed + pool[:mid] + [h]).verdict == "red" else (mid, hi2)
            group = [pool[hi2 - 1], h]
        for i in group:
            other = [x for x in group if x != i]
            parked[i] = (f"its merge turns the repo-shape classes red ({red.names or 'unnamed'})" + (
                f" together with {other[0]}, parked with it: neither is red alone" if other else ""), red.names)
        pool = [i for i in pool if i not in group]
    if base_rerun and parked:  # T-5880, T-7857: a class red on the base is no lane's red, whichever parked lanes name it
        sets = [{n for n in re.split(r"[,\s]+", w[1]) if n} for w in parked.values()]
        all_parked = len(parked) == len(ids)
        every = set.intersection(*sets) if len(ids) > 1 and all_parked else set()  # red in every tree
        for k in sorted(k for k in set.union(*sets) if not c.is_own_test(k, own)):
            v = base_rerun(k)  # the class alone on the base, once, as the subset trees ran it
            if v.verdict == "red" and not _names_red(k, v.names):  # T-8440: a base red only on other classes is green on k
                v = ShapeVerdict("green", "", v.secs)
            if v.verdict == "cut":
                if all_parked:
                    raise c.PolicyError(f"the repo-shape class {k} is named by a parked lane's red and its rerun on the "
                                        f"base has no verdict ({v.why}): nothing landed and no lane parked")
                continue  # a partial park with no verdict on the base: the parked lanes keep the class as their red
            if notes is not None and k in every:  # the land.log line says 'red in all N subset trees': only those
                notes.append((k, v.verdict, len(ids)))
            if v.verdict != "red" and k not in every:
                continue  # green on the base and not in every tree: the lanes that name it are its culprits
            for i in list(parked):
                why, names = parked[i]
                left = [n for n in re.split(r"[,\s]+", names) if n and n != k]
                if left:
                    parked[i] = (why.replace(f"({names})", f"({', '.join(left)})", 1), ", ".join(left))
                else:
                    del parked[i]
    return parked


def _live_shape(wt, p=None, main=None, base=None, classes=None, files=None, own=()):
    """T-7666: the live gate's verdict on the merged tree: the repo-shape run (_repo_shape_verdict) and, on a whole run
    (`files` given, no narrowing `classes`), the extra modules: LIVE_SCANS (the whole-tree scans) and the modules the map
    links to the batch's changed files (its affected behavioural ones), run by _extra_run as one parallel run.py call
    under LIVE_EXTRA_WALL_S. A red extra is the batch's unless the base is red on it too (forgiven, as a repo-shape class
    is). The base's judgment gets its own wall, LIVE_BASE_EXTRA_WALL_S, so the extras cannot spend it (T-10104). What
    the wall leaves unrun is named in the land log and left to the post-merge verify, never blamed on a lane."""
    rep = _repo_shape_verdict(wt, p, main, base, classes, files, own)
    if files is None or classes:
        return rep
    extra = _live_extra_names(p, files)
    if rep.verdict == "cut":  # T-7666: a cut repo-shape run leaves the extras unrun too: named, not run
        _live_unrun(p, extra, 0, "the repo-shape run was cut")
        return rep
    # T-7666: a module the lane deleted or renamed is no verdict: its run said "no test matches" and read green
    gone = [m for m in extra if not os.path.isfile(os.path.join(wt, "plugin", "tests", m.partition(".")[0] + ".py"))]
    if gone:
        _live_unrun(p, gone, 0, "the tree has no such module")
    extra = [m for m in extra if m not in gone]
    if not extra:
        return rep
    extra = _extra_order(p, extra)  # T-10408: recent reds, then the touched files' modules, then the scans
    early, side = [], []
    if p is not None and main and base:  # T-10408: the base judges the recent reds beside the extras, not after them
        early = [m for m in extra if m in set(_extra_recent(p))]
    judge = None
    if early:
        def judge_early():
            try:
                side.append(_base_extra_judged(p, main, base, early, LIVE_BASE_EXTRA_WALL_S))
            except Exception:  # noqa: BLE001: no verdict: the sequential judgment below asks again
                pass
        judge = threading.Thread(target=judge_early, daemon=True, name="base-extra-judgment")
        judge.start()
    red, unrun, secs = _extra_run(wt, extra, LIVE_EXTRA_WALL_S)
    if judge is not None:
        judge.join(LIVE_BASE_EXTRA_WALL_S + 120)  # bounded by its own wall; one that outlives it gave no verdict
    if unrun:
        _live_unrun(p, unrun, secs, f"the {LIVE_EXTRA_WALL_S} s wall ran out")
    old, unknown = [], set()
    if red and p is not None and main and base:
        try:  # the base's verdict on the modules the merged tree turned red (a base with none forgives nothing), on what
            # its own wall (T-10104: not what the merged tree's extras left, which is often none): the live gate's extra
            # work is LIVE_EXTRA_WALL_S plus this bounded judgment, which runs only for the modules the merged tree turned
            # red. T-10408: a module judged on this base sha already (this land's earlier trains, or the recent reds
            # judged beside the extras) is answered from the kept verdict, never run twice
            redmods = sorted({n.partition(".")[0] for n in red})
            pre_red, pre_unrun = side[0] if side else ([], [])
            old = list(pre_red)
            unknown = {m for m in pre_unrun if m in redmods}
            rest = [m for m in redmods if not (side and m in early)]
            if rest:
                more, cut = _base_extra_judged(p, main, base, rest, LIVE_BASE_EXTRA_WALL_S)
                old += more
                unknown |= set(cut)
        except Exception:  # noqa: BLE001: no base verdict forgives nothing
            old, unknown = [], set()
    if p is not None and (red or old):
        _extra_note_red(p, sorted({n.partition(".")[0] for n in [*red, *old]}))
    if unknown:  # the base could not judge these modules: not forgiven (fails closed), so the batch's red reads red; logged too
        _live_unrun(p, sorted(unknown), 0, "the base's run had no time left, so its red is not forgiven (fails closed)")
    own_now = (own() if callable(own) else own) if red else ()
    judged = list(red)  # T-10104 fix: an unjudged base red is not dropped (that read a red extra as green)
    new = [n for n in judged if n not in old or c.is_own_test(n, own_now)]
    if old and p is not None:
        _trunk_red_capture(p, base, [n for n in judged if n not in new])
    names = [n for n in (x.strip() for x in (rep.names if rep.verdict == "red" else "").split(",")) if n]
    names = list(dict.fromkeys(names + new))
    if not names:
        return ShapeVerdict("green", "", rep.secs + secs)
    return ShapeVerdict("red", ", ".join(names), rep.secs + secs,
                        repo_reds=rep.repo_reds if rep.verdict == "red" else "", tests=rep.tests)


def _live_extra_names(p, files):
    """T-7666: the live gate's extra modules for a merged tree that changed `files`: LIVE_SCANS, then the modules the map
    links to them (the batch's affected behavioural ones), each once, minus the repo-shape modules (run already).
    T-7756: the map names a test by its path (plugin/tests/test_x.py): run.py's name for it is the module (test_x). A
    path read as a module named no file, so every affected module was left unrun ("the tree has no such module") and
    a class a lane turned red landed; a test run.py does not run (outside plugin/tests, not Python) is no extra."""
    from sampo import map as smap
    linked = smap.tests_for(smap.load(p), files) if p is not None and files else []
    affected = [_stem(t) for t in linked if os.path.dirname(t).replace(os.sep, "/") == "plugin/tests"
                and t.endswith(".py") and _stem(t).startswith("test_")]
    skip = set(c.repo_shape_modules())
    return [m for m in dict.fromkeys((*LIVE_SCANS, *affected)) if m not in skip]


def _base_extra_red(main, base, modules, wall):
    """T-7666: (red, unrun): the classes red on `base` in `modules` (a fresh tree of the base, the same runs as the merged
    tree's extras) within `wall` seconds, and the names the wall left unrun; None with no base tree.
    T-10408: a module the base has no file for (a lane added it) is green there and never run."""
    wt = c.scratch_tree("sampo-shape-base-", main)
    try:
        if _git(main, "worktree", "add", "-q", "--detach", wt, base).returncode or not _shape_tree(wt):
            return None
        there = [m for m in modules if os.path.isfile(os.path.join(wt, "plugin", "tests", m.partition(".")[0] + ".py"))]
        red, unrun, _secs = _extra_run(wt, there, wall)
    finally:
        _git(main, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
        c.scratch_release(wt)
    return red, unrun


LIVE_EXTRA_BASE = "live_extra_base"  # T-10408: meta key: {base sha: {module: [classes red on it there]}} (EXTRA_BASE_KEEP bases)
EXTRA_BASE_KEEP = 3  # the bases whose extra verdicts are kept (a land's trains, and the next land's, share one while trunk holds)
LIVE_EXTRA_RECENT = "live_extra_recent"  # T-10408: meta key: [the extra modules red on a merged tree or a base, newest first]
EXTRA_RECENT_KEEP = 30


def _extra_base_all(p):
    """T-10408: the kept extra verdicts ({sha: {module: [classes]}}), {} when none or the meta can't be read (then the
    base is simply asked again: a cache that can't be read only costs time, it never forgives)."""
    try:
        got = c.read_meta(p).get(LIVE_EXTRA_BASE)
    except Exception:  # noqa: BLE001
        return {}
    return got if isinstance(got, dict) else {}


def _extra_base_cached(p, base):
    """T-10408: {module: [classes red on `base`]} the base's judgment already gave, a module with [] green there."""
    got = _extra_base_all(p).get(base)
    return {m: [str(x) for x in v] for m, v in got.items() if isinstance(v, list)} if isinstance(got, dict) else {}


def _extra_base_keep(p, base, judged):
    """T-10408: keep `judged` ({module: [red classes]}) as `base`'s verdicts, beside the ones kept; the oldest bases past
    EXTRA_BASE_KEEP go. A meta that won't write costs the next train one more base run."""
    if not judged:
        return
    allv = _extra_base_all(p)
    prev = allv.pop(base, None)
    allv[base] = {**(prev if isinstance(prev, dict) else {}), **judged}
    allv = dict(list(allv.items())[-EXTRA_BASE_KEEP:])
    with contextlib.suppress(Exception):
        c.update_meta(p, **{LIVE_EXTRA_BASE: allv})


def _extra_recent(p):
    """T-10408: the extra modules red lately (on a merged tree or a base), newest first; [] with no project or meta."""
    try:
        got = c.read_meta(p).get(LIVE_EXTRA_RECENT)
    except Exception:  # noqa: BLE001
        return []
    return [str(m) for m in got] if isinstance(got, list) else []


def _extra_note_red(p, modules):
    """T-10408: `modules` (in their order) lead the recent-reds list; it keeps EXTRA_RECENT_KEEP. Never raises."""
    if not modules:
        return
    with contextlib.suppress(Exception):
        c.update_meta(p, **{LIVE_EXTRA_RECENT: list(dict.fromkeys([*modules, *_extra_recent(p)]))[:EXTRA_RECENT_KEEP]})


def _extra_order(p, names):
    """T-10408: `names` (extra modules) by risk: the recent reds first (newest first), then the modules the touched files
    link (every one that is no whole-tree scan), then the scans, each group in its given order. Under the wall a cut
    drops the end of the list, so the end is what a train least needs to know."""
    rank = {m: i for i, m in enumerate(_extra_recent(p))}
    scans = set(LIVE_SCANS)
    return sorted(names, key=lambda m: (0, rank[m]) if m in rank else (2 if m in scans else 1, 0))


def _base_extra_judged(p, main, base, modules, wall):
    """T-10408: (red classes, unrun modules) of `base` on the extra `modules`: a module the base was judged on already (any
    train on this base sha) is answered from the kept verdicts, only the others run (_base_extra_red, `wall` seconds), and
    the ones that ran are kept for the next train. A module the run cut, or a base with no tree, is unrun: no verdict, and
    a red there is not forgiven. A module red in a cut run is not kept (its red may be partial); one green is."""
    cached = _extra_base_cached(p, base)
    red = [n for m in modules if m in cached for n in cached[m]]
    todo = [m for m in modules if m not in cached]
    if not todo:
        return red, []
    got = _base_extra_red(main, base, todo, wall)
    if got is None:
        return red, todo
    new_red, cut = got
    cut_mods = {n.partition(".")[0] for n in cut}
    judged = {}
    for m in todo:
        mine = [n for n in new_red if n.partition(".")[0] == m]
        if m not in cut_mods and not (cut_mods and mine):
            judged[m] = mine
    _extra_base_keep(p, base, judged)
    return red + list(new_red), [m for m in todo if m in cut_mods]


def _live_unrun(p, names, secs, why):
    """T-7666: the live gate's extra modules it did not run (`why` says which): named in the land log, left to the
    post-merge verify, logged on the project when there is one."""
    print(f"sampo lane land: the live gate's extra modules, left to the post-merge verify ({why}): {', '.join(names)}",
          file=sys.stderr, flush=True)
    if p is not None:
        c.log_event(p, "lane_train_shape_unrun", data={"modules": c.fit(", ".join(names), 300), "secs": int(secs)})


LIVE_SHAPE_BASE = "live_shape_base"  # T-5805: meta key: {"sha": base, "red": [classes red on it], "tests": [their failing ids], "at": run time} (one entry, the last base run)


def _trunk_red_capture(p, base, classes):
    """T-5805: one express (urgent) trunk-red FIX for the shape classes red on the train's base, keyed on the class set
    (the key lanes.pm_inherited files under too, so a set is asked once). A capture that fails never changes the verdict."""
    try:
        from sampo import cli, eco
        names = c.joinmore([c.fit(c.plain(k), 100) for k in classes], 8)
        key = "Trunk red: " + ", ".join(c.fit(c.plain(k), 100) for k in sorted(classes))
        b, new = eco.trunk_red_file(p, f"Trunk red: {names}\n\nThe repo-shape classes fail on trunk at {base[:9]}; a live "
                                       "train lands past them and refuses only a class it turns red itself. Fix them or find "
                                       "what turned them red.", key, list(classes))
        if new:
            cli.mutate(p, b.id, lambda x: x.meta.update(priority="urgent"), "trunk_red_shape",
                       {"classes": classes[:20], "left_out": max(0, len(classes) - 20),
                        **_red_fields(p.root, (), classes[:20])})  # T-10636: no lane's files (trunk's own red); the site, the rule
    except Exception as e:  # noqa: BLE001
        c.log_event(p, "live_shape_capture_failed", data={"error": c.fit(str(e), 200)})


def _base_shape_entry(p, base):
    """T-5811: the last base run's kept entry when it is for `base` and carries both lists, else None: a run kept without
    its failing test ids (before they were kept) is no run kept, so the base runs again."""
    got = c.read_meta(p).get(LIVE_SHAPE_BASE)
    ok = isinstance(got, dict) and got.get("sha") == base and isinstance(got.get("red"), list) and isinstance(got.get("tests"), list)
    ok = ok and all(isinstance(x, str) for x in got["red"] + got["tests"])  # T-6681 review: a hand-edited id reruns the base, no AttributeError
    return got if ok else None


def _base_shape_cached(p, base):
    """T-5806: the classes the last base run found red on `base` (a list, [] when green), or None: no run kept for it."""
    got = _base_shape_entry(p, base)
    return got["red"] if got else None


def _base_shape_tests(p, base):
    """T-5811: the failing test ids (module.Class.test) the last base run found red on `base` ([] when none kept)."""
    got = _base_shape_entry(p, base)
    return list(got["tests"]) if got else []


def base_red_known(p, base):
    """T-10645: what the train's cache holds about the trunk `base`, for the builder brief and never a run: None when it
    kept nothing; else {"sha", "red" (the classes), "age_s" (seconds since that run, None when the entry has no stamp),
    "current" (it is `base`'s own run)}. A malformed entry reads as nothing."""
    got = c.read_meta(p).get(LIVE_SHAPE_BASE)
    if not isinstance(got, dict) or not isinstance(got.get("sha"), str) or not isinstance(got.get("red"), list):
        return None
    at = c.parse_ts(got.get("at"))
    return {"sha": got["sha"], "red": [str(k) for k in got["red"]], "current": got["sha"] == base,
            "age_s": max(0, int((c.clock() - at).total_seconds())) if at else None}


def _base_shape_red(p, main, base):
    """T-5805: the repo-shape classes red on `base` (a list, [] when green), or None with no verdict (a cut, a tree that
    would not build). Cached in meta per base sha: a land retried on the same base runs the base once."""
    if (got := _base_shape_cached(p, base)) is not None:
        return got
    wt = c.scratch_tree("sampo-shape-base-", main)
    tests = []
    try:
        if _git(main, "worktree", "add", "-q", "--detach", wt, base).returncode or not _shape_tree(wt):
            return None
        verdict, names = _shape_run(wt, shape_batch_wall(), priority=True, tests=tests)
    finally:
        _git(main, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
        c.scratch_release(wt)
    if verdict == "cut":
        return None
    red = sorted(n.strip() for n in names.split(",") if n.strip()) if verdict == "red" else []
    c.update_meta(p, **{LIVE_SHAPE_BASE: {"sha": base, "red": red, "at": c.now(), "tests": sorted(set(tests)) if red else []}})
    return red


def _base_shape_rerun(p, main, base, classes):
    """T-5880: a ShapeVerdict for the repo-shape `classes` (joined) run once more on the bare `base`, as a subset tree runs
    them (narrowed, niced, the same wall), never from the cache. A red run is kept as the base's (meta, with the classes
    already kept for it) and filed once as the trunk-red FIX (_trunk_red_capture never raises); a base that will not build
    is a cut (no verdict)."""
    wt = c.scratch_tree("sampo-shape-base-", main)
    t0 = time.monotonic()
    tests = []
    try:
        if _git(main, "worktree", "add", "-q", "--detach", wt, base).returncode or not _shape_tree(wt):
            return ShapeVerdict("cut", "the base tree would not build")
        verdict, names = _shape_run(wt, shape_batch_wall(), classes, priority=True, tests=tests)
    finally:
        _git(main, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
        c.scratch_release(wt)
    secs = time.monotonic() - t0
    if verdict == "red":
        with c.lock(p.dir):  # T-6681 review: two lanes' reruns on one base read and write the kept entry as one step
            red = sorted({*(_base_shape_cached(p, base) or []), *(n.strip() for n in names.split(",") if n.strip())})
            kept = sorted({*_base_shape_tests(p, base), *tests})  # T-5811: the ids the rerun found red join the kept ones
            meta = c.read_meta(p)
            meta[LIVE_SHAPE_BASE] = {"sha": base, "red": red, "at": c.now(), "tests": kept}
            c.write_meta(p, meta)
        _trunk_red_capture(p, base, red)
    return ShapeVerdict(verdict, names, secs)


def _held(p, b, main, tip):
    """The reason `sampo lane merge` would refuse this lane (private term, guard, self-change gate), or ''. T-4783: the
    private-term check is lanes.private_refusal, the function `merge` calls, first: a lane that carries a term never
    reaches a probe or a gate (the train once landed one that only ship met). Its reason names commit, file and line.
    T-4785: the body is lanes.land_holds, shared with fm serve's integrate and the pull-request train.
    T-4805 exempt: a hold with no landing of its own; _run records the landing (lanes.log_landed) after it fast-forwards.
    T-5446: a live train leaves the hook timing out of each lane's hold and times the merged batch once
    (_live_timing); after a merged timing hold the next land times each lane again, to find the one that slowed it."""
    from sampo import lanes
    return lanes.land_holds(p, b, main, tip, timing=not live_mode(p) or bool(c.read_meta(p).get(LIVE_TIMING_HOLD)))


HOLD_JOBS_ENV = "SAMPO_HOLD_JOBS"


def hold_jobs():
    """T-5465: how many lanes' holds run at once (SAMPO_HOLD_JOBS, default 4, 1 to 16). Each is a few git and replay
    subprocesses (about 20 s a lane on Sampo's own tree), so threads overlap them; 55 lanes one by one took about 18 min."""
    try:
        return min(16, max(1, int(c.env_get(HOLD_JOBS_ENV) or 4)))
    except ValueError:
        return 4


def _holds(p, main, lanes_tips):
    """T-5465: _held for each (brief, tip), up to hold_jobs() at once; the reasons in the order given. A hold that raises
    raises here, as the one-by-one loop did (ex.map re-raises the first in order)."""
    def one(bt):
        return _held(p, bt[0], main, bt[1])
    if len(lanes_tips) < 2 or hold_jobs() == 1:
        return [one(bt) for bt in lanes_tips]
    with concurrent.futures.ThreadPoolExecutor(max_workers=hold_jobs()) as ex:
        return list(ex.map(one, lanes_tips))


LIVE_TIMING_HOLD = "live_timing_hold"  # T-5446: meta key: the merged batch a live train's hook timing held


def _train_files(main, wt, base):
    """T-5935: the files the merged tree changes against `base` (both sides of a rename), or None when git can't say: the
    front gate's phases take it as 'unknown, run everything'."""
    sha = _git(wt, "rev-parse", "HEAD").stdout.strip()
    r = _git(main, "diff", "--name-only", "--no-renames", "-z", base, sha)
    if not sha or r.returncode:
        return None
    return [f for f in r.stdout.split("\0") if f]


def _live_timing(p, main, wt, base, files=None):
    """T-5446: the self-change gate with its hook timing on a live train's merged tree, once for the whole batch: [] when it
    holds, else its refusal rows (recorded in meta, so the next land times each lane and leaves out the one that slowed
    the hooks). Each lane's own hold already ran the guard replay, cases, footprint and verb rows.
    T-5935: no hook bench when no changed file is one a hook can run or read (`selfgate._benched`: docs, tests, notes), or
    when the saved hook map says no changed file is one a hook process loaded; a missing or stale map times as before.
    A skipped bench still runs the gate without it (timing=False) when a plugin/ file changed: the merged tree's footprint
    and verb rows are judged on the batch, as two lanes each under the ratchet can pass it together. `files` is the
    train's changed-file list (_train_files), read here when not given."""
    import types
    from sampo import selfgate
    sha = _git(wt, "rev-parse", "HEAD").stdout.strip()
    if files is None:
        files = [f for f in _git(main, "diff", "--name-only", base, sha).stdout.splitlines() if f.strip()]
    due, benched = selfgate.timing_due(p, main, base, files)  # T-6048: the push hold's range timing reads the same rule
    who = types.SimpleNamespace(id="live-train", meta={})
    if not due:
        c.log_event(p, "live_timing_skipped", data={"sha": sha[:12], "files": len(files), "benched": benched[:10]})
        rows = []
        if any(f.startswith("plugin/") for f in files):  # the bench is skipped, the merged tree's footprint and verbs are not:
            rows = selfgate.gate(p, who, main, sha, files, timing=False)  # two lanes each under the ratchet can pass it together
        c.update_meta(p, **{LIVE_TIMING_HOLD: sha if rows else None})
        return rows
    rows = selfgate.gate(p, who, main, sha, files)
    c.update_meta(p, **{LIVE_TIMING_HOLD: sha if rows else None})
    return rows


def _none(head, left):
    """The refusal when no lane lands, carrying `left` [(id, why)] for sampo lane land to park each (T-3500)."""
    e = c.PolicyError(head + "; ".join(f"{i}: {w}" for i, w in left))
    e.left = list(left)
    return e


_NAME_TOK, _PAT_TOK = re.compile(r"test_\w+(?:\.\w+){0,2}"), re.compile(r"[\w][\w.\-]*")


def _gate_names(cmd, suite):
    """T-3809: ([module names], [-k patterns]) of a criterion that is the suite gate `suite` on named modules
    (`python3 plugin/tests/run.py test_a test_b.Cls -k pat --deadline 30`), else None. Strict, as the shell would read
    it: the suite's own words first, then only `test_x[.Class[.test]]` names, `-k PATTERN` and `--deadline SECONDS`; an
    env prefix, `&&`, a pipe, a glob, `$(…)`, `-j`, a name-less run (the whole suite) or a quote that doesn't close is
    any other command, which runs in the lane as before."""
    if "\n" in cmd or "\r" in cmd:  # a line break ends a shell command: shlex reads what follows as more words
        return None
    try:
        want, got = shlex.split(suite), shlex.split(cmd)
    except ValueError:
        return None
    if not want or got[:len(want)] != want:
        return None
    names, pats, rest, i = [], [], got[len(want):], 0
    while i < len(rest):
        x = rest[i]
        if x in ("-k", "--deadline"):
            v = rest[i + 1] if i + 1 < len(rest) else ""
            if not (_PAT_TOK.fullmatch(v) if x == "-k" else v.isdigit()):
                return None
            pats += [v] if x == "-k" else []
            i += 2
        elif _NAME_TOK.fullmatch(x):
            names.append(x)
            i += 1
        else:
            return None
    return (names, pats) if names else None


def _test_names(path):
    """T-3809: the names a -k pattern (a substring of a test's id, as run.py reads it) can match in the test file `path`:
    its module stem, every class and every `test*` function. None when it can't be read or parsed."""
    import ast
    try:
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read())
    except (OSError, SyntaxError, ValueError):
        return None
    names = [_stem(path)] + [n.name for n in ast.walk(tree)
                             if isinstance(n, ast.ClassDef)
                             or isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")]
    return set(names)


def _covered(p, b, checks):
    """T-3809: {criterion number: (its command, the test files it runs at the lane's tip)} for the criteria the train's
    gate runs on the merged tree: the suite gate (the affected template's runner) on named modules, each an existing
    test file of the lane's tip (its name the file's whole stem: run.py matches names as substrings) holding the class
    a `.Class` names and each -k pattern in at least one of the criterion's files. {} unless the lane sits clean on its
    tip (the files read are the tip's), or when no gate runs affected tests; every other criterion runs in the lane."""
    from sampo import cli, lanes
    tpl = c.read_meta(p).get("affected") or ""
    suite = cli.suite_gate(p.root, tpl, checks) if "{names}" in tpl else None
    wt, branch = b.meta.get("lane"), b.meta.get("lane_branch") or f"foreman/{b.id}"
    if not suite or not wt or not os.path.isdir(wt) or not lanes._lane_tree(wt, branch):
        return {}
    have = {}
    for f in _git(wt, "ls-files", "-z").stdout.split("\0"):
        if f.endswith(".py") and _stem(f).startswith("test_"):  # a test_a.json or .md fixture is no module of the gate
            have.setdefault(_stem(f), []).append(f)
    out = {}
    for n, cmd in b.verify_cmds():
        got = _gate_names(cmd, suite) if cmd else None
        if not got:
            continue
        files, ok = [], True
        for name in got[0]:
            mod, _, cls = name.partition(".")
            fs = have.get(mod) or []
            defs = [_defines(os.path.join(wt, f)) for f in fs]
            if not fs or (cls and (None in defs or not any(cls.split(".")[0] in d for d in defs))):
                ok = False  # no such module, or a class it can't be told to hold: run it here
                break
            files += [f for f in fs if f not in files]
        names = set()
        for f in files if ok and got[1] else ():
            found = _test_names(os.path.join(wt, f))
            if found is None:
                ok = False  # can't be parsed: run it here
                break
            names |= found
        if ok and all(any(k in x for x in names) for k in got[1]):  # a -k pattern is a part of a test or class name
            out[n] = (cmd, files)
    return out


def _covered_evidence(p, b, cover, row, tree):
    """T-3809: the evidence of lane b's covered criteria ({n: (cmd, files)}), once its train landed: the gate's passing
    `row` (cmd, exit, the modules a narrowed run named; none: the whole suite ran) on `tree`, named in each line, and the
    box ticked, so the close takes it as it takes a run of its own. A criterion whose modules the row doesn't list gets
    nothing here: the close runs it. Returns notes [(id, text)]: a criterion whose evidence or box the brief refuses (a
    red run of that command still stands as its newest) is told, not hidden, and the close runs it."""
    from sampo import cli
    if row.get("exit"):
        return []
    ran, notes = row.get("affected"), []

    def mark(x):
        for n, (cmd, files) in sorted(cover.items()):
            mods = sorted({_stem(f) for f in files})
            if ran is not None and not set(mods) <= set(ran):
                continue
            what = "its evidence was not recorded"  # then, once the line is in: the box
            try:
                x.add_evidence(cmd, f"exit 0 · covered by the train's gate run: '{row['cmd']}' ran "
                                    f"{c.joinmore(mods, 6) if ran is not None else 'the whole suite'} on tree {tree}",
                               ac=n, tree=tree, ran=True)
                what = "its evidence is recorded, but the box is not ticked"
                x.check_ac(n)
            except c.PolicyError as e:
                notes.append((b.id, f"criterion {n}: covered, but {what}: "
                                    f"{c.fit(str(e).splitlines()[0] if str(e) else 'refused', 120)}"))
    cli.mutate(p, b.id, mark, "lane_criteria_covered", {"tree": tree, "criteria": sorted(cover)})
    return notes


def _record_covered(p, merged, cov, row, tree):
    """T-3809: after the landing, each merged lane's covered criteria get their evidence (_covered_evidence); the notes
    [(id, text)] of what it left for the close. A failure of the recording (a disk, a lock) is a note too: the lane
    is already on trunk, and its close runs the criterion."""
    notes = []
    for b, _ in merged:
        if cov.get(b.id):
            try:
                notes += _covered_evidence(p, b, cov[b.id], row, tree)
            except Exception as e:
                notes.append((b.id, f"covered criteria left for the close to run: {type(e).__name__}: "
                                    f"{c.fit(str(e), 120)}"))
    return notes


def _check(p, main, base, b, tip, probe_tests, judged=False, info=None, stack=()):
    """(why this lane can't land or '', notes): the lane's own acceptance commands re-run in its worktree, as `lane merge`
    does, then conflicts and red tests against the base (T-3474), all before any gate run. T-4756: `judged` is a lane
    `lane merge` already ran the criteria of (or waived them, logged) at this tip: only the probe runs. T-3809: the
    criteria the gate covers (_covered) don't run here; `info` takes them ("covered": {n: [cmd, files]}), how many
    criteria the lane has ("total") and the seconds the stage took ("s")."""
    from sampo import cli
    seen, info = [], info if info is not None else {}
    t0 = time.monotonic()
    try:
        try:
            if not judged:
                skip = _covered(p, b, list(c.read_meta(p).get("checks") or []))
                info.update(total=len([1 for _, v in b.verify_cmds() if v]), covered={n: list(v) for n, v in skip.items()})
                seen += [(b.id, f"criterion {n} covered by the gate: `{c.fit(v[0], 100)}` runs with the train's tests")
                         for n, v in sorted(skip.items())]
                _verify(b, skip=set(skip))
        except CriterionRed as e:  # T-3629: red once, green on a rerun is a load flake, as _probe treats it
            _verify(b, only=e.n)  # that criterion alone; the ones before it passed, the ones after it never ran (T-6673)
            _verify(b, skip=set(skip) | {k for k, _ in b.verify_cmds() if k <= e.n})
            seen.append((b.id, f"flaky (red once, green on a rerun): {str(e).splitlines()[0][:160]}"))
    except (c.PolicyError, cli.UsageError) as e:
        info["s"] = time.monotonic() - t0
        if isinstance(e, CriterionRed):  # T-3644: the failing classes and the output's last lines stay in the reason
            return str(e).replace("\n", "\n    "), seen
        return str(e).splitlines()[0], seen
    info["s"] = time.monotonic() - t0
    return _probe(p, main, base, b, tip, seen, probe_tests, stack), seen


MARK = "SAMPO-CHECK "  # the line a lane's check process prints its result on (its stdout holds the criteria's own too)


def _child_argv(p, main, base, tid, tip, probe_tests, judged=False, stack=()):
    """T-3119: the command line of one lane's check process: `python -m sampo.train JSON`, run in the main checkout.
    T-3642: `stack`, the tips of the green lanes ahead of it in the train (its probe runs on them too)."""
    arg = json.dumps({"project": [p.slug, p.root, p.dir, p.lane], "main": main, "base": base, "id": tid, "tip": tip,
                      "tests": bool(probe_tests), "judged": bool(judged), "stack": list(stack)})
    return c.module_argv("sampo.train", arg)  # T-6343: isolated (-I), the lib folder first (not `-m` with the cwd on sys.path)


def _fan(argvs, cwd, jobs, timeout=7200):
    """T-3119: run each command line in its own process, `jobs` at once; the finished processes in the order given.
    The threads here only wait on their processes, so no check's work holds this interpreter's GIL. A process over
    `timeout` seconds is killed (rc 124)."""
    lib = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = dict(os.environ, PYTHONPATH=lib + os.pathsep + os.environ.get("PYTHONPATH", ""))

    def one(argv):
        try:
            return subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, errors="replace",
                                  timeout=timeout)
        except subprocess.TimeoutExpired:
            return subprocess.CompletedProcess(argv, 124, "", f"timed out after {timeout}s")
    with concurrent.futures.ThreadPoolExecutor(max(1, jobs)) as ex:
        return list(ex.map(one, argvs))


def _child_result(r):
    """(why or '', notes, info) from a lane's finished check process; its stderr passes on (the criteria's reuse
    lines). T-3809: info is _check's ("covered", "total", "s"), {} when the process said none."""
    if r.stderr:
        sys.stderr.write(r.stderr)
    for line in reversed(r.stdout.splitlines()):
        if line.startswith(MARK):
            got = json.loads(line[len(MARK):])
            return got["why"], [tuple(x) for x in got["seen"]], got.get("info") or {}
    tail = (r.stderr.strip().splitlines() or ["no output"])[-1]
    return f"its check process ended with exit {r.returncode} and no result: {c.fit(tail, 200)}", [], {}


def _own_path_off():
    """T-4455: drop this lib's folder from PYTHONPATH once the child has imported sampo. Each parent (_fan, the ship's
    start, _spawn_check) adds it so `-m sampo.train` resolves; left in place it reached every command the child ran:
    a lane's check ran the lane's tests with the trunk's lib first on the path of each Python they started, and
    test_cli_speed.ForkServer and test_hooks.NoTaskGateKinds were red in every lane check that selected them."""
    lib = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rest = [x for x in os.environ.get("PYTHONPATH", "").split(os.pathsep) if x and os.path.abspath(x) != lib]
    if rest:
        os.environ["PYTHONPATH"] = os.pathsep.join(rest)
    else:
        os.environ.pop("PYTHONPATH", None)


def _main(arg):
    """T-3119: the lane's check process: read the lane's task here, check it, print the result on one MARK line."""
    from sampo import cli
    _own_path_off()
    a = json.loads(arg)
    if "probe_pythonpath" in a:  # T-4455: what a command this child runs would inherit
        print(os.environ.get("PYTHONPATH"))
        return 0
    if "ship" in a:  # T-4239: the land's detached ship
        return _ship_child(a["ship"])
    if "accept" in a:  # T-4286: sampo lane accept's detached check of one lane
        return _accept_check_child(a["accept"])
    if "hold" in a:  # T-10487: sampo lane accept's detached self-change hold of one lane
        return _hold_child(a["hold"])
    p = c.Project(*a["project"])
    info = {}
    why, seen = _check(p, a["main"], a["base"], cli.need_brief(p, a["id"]), a["tip"], a["tests"],
                    bool(a.get("judged")), info, tuple(a.get("stack") or ()))
    print(MARK + json.dumps({"why": why, "seen": seen, "info": info}))
    return 0


CLOSE_WAIT_S = 900.0  # T-4540: a hand close holds trunk across its finish (gates can run minutes): a train waits this long


def _closing(p):
    """T-4540: True while a live hand close holds the train's lock (lanes.train_lock_closing names it by pid)."""
    try:
        with open(os.path.join(p.dir, "train", CLOSE_MARK)) as f:
            pid = int(f.read().strip() or 0)
        if pid <= 0:
            return False
        os.kill(pid, 0)
    except (OSError, ValueError):
        return False
    return True


TRAIN_RUNNING = "running.json"  # T-5077: what a train writes under its lock, for the guard (fmguard's trunk-hold rule)


@contextlib.contextmanager
def _train_running(p, main, ids):
    """T-5077: while the train holds its lock, a record of it beside the lock: its process (host|ns|pid|start, so a reused
    pid is told), the checkout it holds, its lanes and when its gate began. The guard reads it to refuse a trunk-moving git
    command in that checkout (2026-11-18: a commit onto foreman/build voided train 4's 3 h 13 min gate). Best effort: a
    write that fails leaves the train running unguarded, as before; the file goes with the train, and a record a killed
    train leaves behind names a dead process, which holds nothing."""
    from sampo import bus
    path = os.path.join(p.dir, "train", TRAIN_RUNNING)
    me = os.getpid()
    info = bus._proc(me)
    if info:
        with contextlib.suppress(OSError):
            c.write_atomic(path, json.dumps({"proc": f"{bus.host_id()}|{me}|{info[1]}", "pid": me, "root": main,
                                             "lanes": list(ids), "at": time.time()}))
    try:
        yield
    finally:
        with contextlib.suppress(OSError):  # only our own record: a later train's is its own
            with open(path) as f:
                mine = json.load(f).get("pid") == me
            if mine:
                os.remove(path)


def train_hold(p, chain=None):
    """T-5077: {pid, root, lanes, at, held} of the train of this project that runs now (its record names a process that is
    alive and began when it said), else None. The train's own process tree (`chain`: pid and ancestors, default this
    process's) holds nothing against itself. Never touches the train's lock: a probe that took it would delay a train."""
    from sampo import bus
    try:
        with open(os.path.join(p.dir, "train", TRAIN_RUNNING)) as f:
            rec = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(rec, dict) or bus.proc_state(rec.get("proc")) != "alive":
        return None
    if chain is None:
        chain = [pid for pid, _ in bus._chain(os.getpid(), 12)]
    if rec.get("pid") in chain:
        return None
    at = rec.get("at")
    if not isinstance(at, (int, float)) or not -1e12 < at < 1e12:  # a damaged time (inf, nan, text) reads as now
        at = time.time()
    lanes = rec.get("lanes")
    return {"pid": rec.get("pid"), "root": rec.get("root"), "lanes": lanes if isinstance(lanes, list) else [], "at": at,
            "held": max(0.0, time.time() - at)}


OVERDUE_X = 2.0  # T-5793: a train running past this many times its typical time is overdue
OVERDUE_MIN_S = 300.0  # ...and past this many seconds: a typical of one minute never makes five overdue
OVERDUE_SAMPLES = 3  # the trains that must have been timed before a typical is claimed (the median of the last 20)


def overdue_train(p, now=None, chain=None):
    """T-5793: the train running now when it has run past twice its typical time, else None: {lanes, age, typical, pid,
    key} (seconds; key names this train, so a line about it is said once). Its age is from its record under the lock (when
    its gate began), the typical the median `seconds` of the last 20 land_train events (3 at least). Reads only: never
    the lock. The pulse and the hook's drive line say it (2026-11-22 a land stood an hour on one train, unremarked)."""
    hold = train_hold(p, chain)
    if not hold:
        return None
    now = time.time() if now is None else now
    age = now - hold["at"]
    if age < OVERDUE_MIN_S:
        return None
    secs = []
    for e in [e for e in c.ledger_tail(p, 3000, ["land_train"]) if not (isinstance(e.get("data"), dict)
                                                                       and e["data"].get("lanes") == [])][-20:]:
        # T-10408: a train that landed no lane (its record says lanes []) is no typical time of one that lands
        v = finite_num((e.get("data") or {}).get("seconds")) if isinstance(e.get("data"), dict) else None
        if v is not None and v > 0:
            secs.append(v)
    if len(secs) < OVERDUE_SAMPLES:
        return None
    typical = statistics.median(secs)
    if age <= OVERDUE_X * typical:
        return None
    return {"lanes": [str(t) for t in hold["lanes"]][:12], "age": round(age), "typical": round(typical),
            "pid": hold["pid"], "key": f"{hold['pid']}@{int(hold['at'])}"}


def overdue_text(o):
    """T-5793: `train overdue: T-1, T-2 running 90 min (typical 10 min)` for an overdue_train() result."""
    return (f"train overdue: {c.joinmore(o['lanes'], 4)} running {round(o['age'] / 60)} min "
            f"(typical {round(o['typical'] / 60)} min)")


OWN_COMMIT_WAIT_S = 10.0  # T-5368: a train waits this long, in all, for the land's own closer to let go of the lock
_own = {"n": 0, "end": 0.0}  # this process's closer commits: how many run now, and when the last one let go (monotonic)
_own_mu = threading.Lock()


@contextlib.contextmanager
def _own_commit():
    """T-5368: marks this process's close commit, from the instant it holds the train's lock (train_lock_closing enters it
    then, T-5873: a commit that only waits for another process's train is not a close this land's train waits for: three
    retries, 40 s) until after it lets go. The closing file only exists a moment after the lock is held, so a train that
    asked in the instants before it was written, or after it was removed (the lock goes a moment later), found no close
    and was refused: it stopped the land."""
    with _own_mu:
        _own["n"] += 1
    try:
        yield
    finally:
        with _own_mu:
            _own["n"] -= 1
            _own["end"] = time.monotonic()


def _own_closer(grace=2.0):
    """True while this process's closer commits, or let go of the lock within `grace` s."""
    with _own_mu:
        return _own["n"] > 0 or time.monotonic() - _own["end"] < grace


@contextlib.contextmanager
def _train_run_lock(p, main=None, ids=(), wait=1, stacking=False):
    """The train's lock for one run: a second train is refused after 1 s, but a hand close's commit is waited for, and so
    is this land's own closer (T-5368: for 10 s in all, however its closing file reads at that instant). T-5934:
    `stacking`: a second train that finds a live train's stack record yields that record instead (holding no lock)."""
    stk = None
    with contextlib.ExitStack() as st:
        try:
            st.enter_context(train_lock(p, timeout=wait))  # a second train, not a lane merge, waits on this one
        except c.LockTimeout:
            if stacking and (stk := _stack_for(p, ids)):
                pass
            elif _closing(p):
                st.enter_context(train_lock(p, timeout=CLOSE_WAIT_S))  # LockTimeout again if the close outlasts the wait
            elif _own_closer():
                end = time.monotonic() + OWN_COMMIT_WAIT_S
                while True:
                    try:
                        st.enter_context(train_lock(p, timeout=1))
                        break
                    except c.LockTimeout:
                        if _closing(p):
                            st.enter_context(train_lock(p, timeout=CLOSE_WAIT_S))
                            break
                        if time.monotonic() >= end or not _own_closer():
                            raise
            else:
                raise
        if main and stk is None:
            st.enter_context(_train_running(p, main, ids))
        yield stk


# T-5934: a train that starts while another gates stacks on that train's pending tip. The gating train publishes the
# tip (its merged tree, before its gate) in train/stack.json; the stacked train merges and gates on it with no lock held,
# takes the lock only to fast-forward, and reruns serially on trunk when its base is not trunk any more.
STACK_FILE = "stack.json"


class _Restack(Exception):
    """A stacked train's base is not trunk at its landing, or its gate went red there: it reruns serially on trunk."""


def _stack_path(p):
    return os.path.join(p.dir, "train", STACK_FILE)


def _publish_stack(p, base, tip, ids):
    """The gating train's record: its base (trunk), its merged tip, its lanes, and its pid (a dead pid's record is stale)."""
    path = _stack_path(p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w") as f:
        json.dump({"pid": os.getpid(), "ticks": c.proc_ticks(os.getpid()), "base": base, "tip": tip, "ids": list(ids)}, f)
    os.replace(path + ".tmp", path)


def _clear_stack(p):
    """Removes the record this process published (never another train's)."""
    try:
        with open(_stack_path(p)) as f:
            if json.load(f).get("pid") != os.getpid():
                return
        os.remove(_stack_path(p))
    except (OSError, ValueError, AttributeError):
        pass


def _stack_for(p, ids):
    """The live gating train's record a train of `ids` may stack on (its pid alive, its lanes apart from ours), else None."""
    try:
        with open(_stack_path(p)) as f:
            rec = json.load(f)
        if not c.same_process(int(rec["pid"]), rec.get("ticks") or 0):  # T-5985: pid AND start ticks, not a pid alone
            return None
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if not isinstance(rec, dict) or not rec.get("base") or not rec.get("tip") or set(rec.get("ids") or ()) & set(ids):
        return None
    return rec


class _Stack:
    """A stacked train's state: the base it merges on (the gating train's tip), and the lock it takes only to land."""

    def __init__(self, p, main, rec):
        self.p, self.main = p, main
        self.base, self.trunk0 = rec["tip"], rec["base"]
        self.landed = False
        self.locks = contextlib.ExitStack()

    def land(self, branch, ids):
        """Takes the train lock (waits for the gating train) and raises _Restack unless trunk is still the base."""
        self.locks.enter_context(train_lock(self.p, timeout=CLOSE_WAIT_S))
        self.locks.enter_context(_train_running(self.p, self.main, ids))
        head = _git(self.main, "rev-parse", "HEAD").stdout.strip()
        at = _git(self.main, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip()
        if head != self.base or at != branch:
            raise _Restack(f"trunk is at {head[:9]}, not the base {self.base[:9]} the gate ran on")
        # T-5934 review: the serial run's pm_wait refuses while a landed merge is red; a stack must refuse the same. Raised
        # before `landed` is set, so the lanes rerun on trunk, where that refusal is what the train says.
        _pm_check(self.p, self.main, list(ids))  # T-9079: a record that is trunk's own red excuses these lanes

    def close(self):
        self.locks.close()


def _stacked(p, main, ids, rec, defer_verify, judged):
    """T-5934: the stacked run; on any failure before it lands (a red gate, a moved base, an error) the lanes run serially
    on trunk, so a stack never gives a verdict the serial run would not."""
    stk = _Stack(p, main, rec)
    try:
        got = _run(p, main, ids, defer_verify, judged=dict(judged or {}), stack=stk)
    except Exception as e:
        if stk.landed:
            raise
        c.log_event(p, "train_restack", data={"why": c.fit(str(e), 200)})
    else:
        return _verify_owed(p, got, defer_verify)
    finally:
        stk.close()
    with contextlib.ExitStack() as rerun:  # the stack's base is gone: the lanes run on trunk, as serially
        try:
            rerun.enter_context(_train_run_lock(p, main, ids, wait=CLOSE_WAIT_S))
        except c.LockTimeout as e:  # T-5934 review: a train past the wait is a refusal, not a crash out of the stack
            raise c.PolicyError(f"the stacked train's base moved and the serial rerun could not take the train lock: "
                                f"{c.fit(str(e), 200)}") from e
        return _verify_owed(p, _run_held(p, main, ids, defer_verify, judged), defer_verify)


def _verify_owed(p, got, defer_verify):
    if defer_verify and not got["verify_owed"]:  # a red merge waiting for its revert is the verify's work too
        from sampo import lanes
        got["verify_owed"] = any(r["state"] == "red" for r in lanes.pm_records(p).values())
    return got


def _run_held(p, main, ids, defer_verify, judged):
    """One train's run, under the train lock its caller holds; its record is cleared when it ends (T-5934)."""
    for line in git_lock_lines(clear_git_locks(main)):  # T-4616: a stale lock would stop a merge or a builder's commit
        print(f"sampo: train: {line}", file=sys.stderr, flush=True)
    try:
        return _run(p, main, ids, defer_verify, judged=dict(judged or {}))
    finally:
        _clear_stack(p)


def _after_train_run(p, main):
    """T-4540: after a train that held the lock: a red merge whose revert waited for it is reverted now. It never
    raises: the train's trunk is already fast-forwarded, so its return value or error must stand."""
    try:
        pm_after_train(p, main)
    except Exception as e:
        with contextlib.suppress(Exception):
            c.log_event(p, "postmerge_spawn_failed", data={"why": c.fit(str(e), 200)})
    try:  # T-5948: the land's idle time: the caps run once the train's lock is released, never during a build
        from sampo import tidy
        tidy.idle_caps(p)
    except Exception as e:
        with contextlib.suppress(Exception):
            c.log_event(p, "caps_failed", data={"why": c.fit(str(e), 200)})


def train(p, main, ids=None, defer_verify=False, judged=None):
    """Land the named `ids` (a bare train would land lanes nobody picked) through one gate run, one train at a time.
    T-4756: `judged` {id: tip}: lanes whose criteria, guard and self-change gate `lane merge` already ran at that tip (it
    sends a single id here, as a train of one): the train runs no second judgment of a lane still at that tip, only its
    probe and gates; a lane whose branch moved since is refused (the new commits were judged by nothing).
    Returns a dict: merged, left_out [(id, why)], gate_runs, probes, tip, branch. Raises PolicyError when nothing can
    land, the base is red or the branch moved. T-4718: `defer_verify` leaves the background verify (and the revert pass)
    to the caller, who ships next and starts it after the ship was asked for (`verify_owed` says one is wanted): the
    verify and the ship's affected run compete for the same test slots."""
    from sampo import cli
    ids = list(dict.fromkeys(ids or []))
    if not ids:
        raise cli.UsageError("name the lanes to land: sampo lane train T-0001,T-0002 (it never lands a lane nobody picked)")
    why = paused_stop(p) or machine_stop(p)  # T-5044: a pause refuses every gate; T-4652: a full disk fails every one
    if why:  # known in a second, before any merge or test
        raise c.PolicyError(why)
    took = deferred = False
    try:
        with _train_run_lock(p, main, ids, stacking=True) as rec:  # T-5934: rec: a live train gates; this one stacks on it
            if rec is None:
                took = True
                got = _run_held(p, main, ids, defer_verify, judged)
                deferred = defer_verify
                return _verify_owed(p, got, defer_verify)
        took = True  # the lock is not held: the stacked run takes it only to land (or reruns serially under it)
        got = _stacked(p, main, ids, rec, defer_verify, judged)
        deferred = defer_verify
        return got
    finally:  # T-4540: only a train that held the lock runs the pass: a refused one spawns nothing
        if took and not deferred:
            _after_train_run(p, main)


TRUNK_POLL_S = 30.0  # T-4540: a running gate checks trunk this often (a commit there ends the gate at once)


def _run(p, main, ids, defer_verify=False, judged=None, stack=None):
    judged = judged or {}  # stack (T-5934): a stacked run merges and gates on stack.base, holding no lock until it lands
    from sampo import cli
    why = paused_stop(p)  # T-4195: a pause entered after the land's start check: its gate runs are refused, so no base is judged
    if why:  # red by the pause, and nothing is built or merged into the train
        raise c.PolicyError(why)
    checks = list(c.read_meta(p).get("checks") or [])
    if not checks:
        raise cli.UsageError("no checks configured: sampo check add '<cmd>'")
    branch = _git(main, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip()
    base = stack.base if stack is not None else _git(main, "rev-parse", "HEAD").stdout.strip()
    if not branch or not base:
        raise c.PolicyError(f"{main} is on no branch: check one out for the train to fast-forward")
    if stack is None:
        pm_wait(p, main, list(ids))  # T-9079: ids' own refusals judge each lane, the gate judges the rest
    pre_tree = c.worktree_tree(main) if stack is None else _git(main, "rev-parse", f"{base}^{{tree}}").stdout.strip()
    left, notes = [], []  # notes: (id, what a probe saw that still let the lane on)
    kept_maps = {}  # T-4375: lane id: the docs/map files its merge resolved keeping both sides' lines
    moved_maps = {}  # T-5381: lane id: the map entries its merge moved to keep a map file under its cap
    admitted = set()  # T-8969: lane ids the first build judged clean (admission, before any gate): a lease taken later never parks them
    cands, rows = [], []  # (brief, tip) in order; (brief, tip, why so far) in order
    from sampo import lanes, release
    try:  # T-4804: unreadable is not unset: the merge scan refuses each lane on it (held, nothing pushed); this only says so
        c.private_terms()
    except c.PrivateTermsUnreadable:
        print("sampo: train: " + c.PRIVATE_UNREADABLE + ": every lane is held by the private-term scan until it is repaired "
              "(sampo doctor)", file=sys.stderr, flush=True)
    else:  # T-4783: an unset list holds nothing: say so, never the path (T-4785: an empty one is said apart)
        release.say_no_list("train")
    todo = []  # T-5465: (row index, brief, tip) whose holds run HOLD_JOBS at once; rows keep the candidate order
    for tid in ids:
        b = cli.need_brief(p, tid)
        br = b.meta.get("lane_branch") or f"foreman/{b.id}"
        if b.meta.get("lane_spike"):
            rows.append((b, None, "a spike is never merged"))
        elif not _ref_ok(main, br):
            rows.append((b, None, f"no branch {br}"))
        else:
            tip = _git(main, "rev-parse", "--verify", f"{br}^{{commit}}").stdout.strip()
            if b.id in judged and judged[b.id] != tip:
                rows.append((b, tip, MOVED))
            elif judged.get(b.id) == tip:
                rows.append((b, tip, ""))
            else:
                todo.append((len(rows), b, tip))
                rows.append((b, tip, None))
    t_holds = time.monotonic()
    for i, why in zip([i for i, _, _ in todo], _holds(p, main, [(b, tip) for _, b, tip in todo])):
        rows[i] = (rows[i][0], rows[i][1], why)
    phases = {"holds": time.monotonic() - t_holds, "smoke": 0.0, "shape": 0.0, "timing": 0.0}  # T-5935: seconds per phase
    tfiles = None  # T-5935: the merged tree's changed files (None: unknown, every phase runs whole)

    # T-3770: when the gate is the suite the affected template runs (T-3544), it runs every lane's affected tests on the
    # merged tree, and a red one bisects on its red classes alone (T-3602): a probe per lane ran them all twice (the
    # 2026-11-07 trains: probes 55.8 and 71.8 min against gates of 14.9 and 10.1). The probes' test runs stay for a
    # gate that runs no affected tests, or with FOREMAN_TRAIN_PROBES=1.
    probe_tests = os.environ.get("FOREMAN_TRAIN_PROBES", "") not in ("", "0") or not cli.suite_gate(
        p.root, c.read_meta(p).get("affected") or "", checks)

    # T-3531: PROBE_JOBS lanes at once, each in its own scratch tree (one on a host over 2x its CPUs); results keep the
    # candidate order, so the left-out list and notes read as a serial run's. T-3119: each lane's check is its own
    # process (its own interpreter, no GIL shared), the lane's criteria and probe tests under it
    t0 = time.monotonic()  # T-3596: the phases' minutes, in the result and the report line
    jobs = 1 if c.host_strain(2.0) else PROBE_JOBS
    live = live_mode(p)  # T-5444: no criteria stage and no front gate: the behind suite judges the merged head
    outs = iter(_fan([_child_argv(p, main, base, b.id, tip, probe_tests, judged.get(b.id) == tip)
                      for b, tip, why in rows if not why], main, jobs)) if not live else iter(())
    infos = {}  # T-3809: lane id: what its check process said of the criteria stage (covered, total, s)
    results = []  # [lane, tip, why, notes], in candidate order
    for b, tip, why in rows:
        seen = []
        if not why and not live:
            why, seen, infos[b.id] = _child_result(next(outs))
            if why.startswith(WT_GONE):  # T-4728: a probe's tree lost twice: the train stops, no lane is left out for it
                raise c.PolicyError(why)
        results.append([b, tip, why, seen])
    # T-3642: a lane red on base + itself alone may need a lane ahead of it in this train (its tests import that lane's
    # code, which the base lacks until the train lands it): probed again, on the base with the green lanes ahead of it
    # merged in first (the re-probes run in parallel, each on its own stack). Only the red ones are probed again; a lane still red stays out with its first reason.
    ahead, again = [], []
    for row in results:
        if not row[2] and not live:
            ahead.append(row[1])
        elif row[2].startswith(PROBE_RED) and ahead:
            again.append((row, list(ahead)))
    if again:
        redo = iter(_fan([_child_argv(p, main, base, row[0].id, row[1], probe_tests, judged.get(row[0].id) == row[1],
                                      ahead_of) for row, ahead_of in again], main, jobs))
        for row, ahead_of in again:
            why2, seen2, info2 = _child_result(next(redo))
            if why2.startswith(WT_GONE):
                raise c.PolicyError(why2)
            if not why2:
                row[2] = ""
                row[3] = row[3] + seen2 + [(row[0].id, f"T-3642: red alone, green stacked on the {len(ahead_of)} lane(s) "
                                                       "ahead of it in this train")]
                infos[row[0].id] = info2
    for b, tip, why, seen in results:
        notes += seen
        left.append((b.id, why)) if why else cands.append((b, tip))
    t1 = time.monotonic()
    # T-5542, T-6808: a lane whose map growth overruns the room before round one is named here, a note only: the merge's
    # own cap check (_over_cap) decides, since it can land the lane by moving its module bullet to the next shard (T-5381)
    # and otherwise leaves it out before any gate (T-4980). (2026-12-05: leaving it out here, as T-6808 did, kept T-5381's
    # lanes out: test_lane_train's two map tests went red on trunk.)
    if cands:
        for i, why in _map_budget(p, main, base, cands):
            print(f"sampo lane land: {i}: map room note: {why} (the merge's cap check decides)", file=sys.stderr, flush=True)
    if not cands:
        raise _none("nothing to merge: ", left)
    from sampo import mapmerge
    mapmerge.ensure(main)  # T-5472: the key-aware map driver .gitattributes names, in the config the tree shares
    pymerge.ensure(main)  # T-10732: and the sampo-py driver for plugin/lib and plugin/tests .py files
    wt = c.scratch_tree("sampo-train-", main)  # outside the main checkout; git worktree add takes the empty dir (T-4735: in the scratch root)
    r = _git(main, "worktree", "add", "-q", "--detach", wt, base)
    if r.returncode:
        shutil.rmtree(wt, ignore_errors=True)  # T-4735: before the try below: nothing else would remove the tree and its lock
        c.scratch_release(wt)
        raise c.PolicyError(f"git worktree add failed: {r.stderr.strip()[:300]}")
    runs, probes, results, sub = [0], [0], [], None
    olds, head, lost = [wt], [base], [0]  # T-4728: the folders the train made; the commit the tree is at; losses so far
    tips ={b.id: t for b, t in cands}
    cov = {i: {int(n): v for n, v in (x.get("covered") or {}).items()} for i, x in infos.items()}  # T-3809: JSON keys are strings

    def covers(i):
        """The test files lane i's covered criteria name (repo-relative paths at its tip)."""
        return [f for _, fs in cov.get(i, {}).values() for f in fs]
    meta = c.read_meta(p)
    tpl, other = meta.get("affected") or "", tuple(meta.get("affected_by") or ())
    bare = lambda s: " ".join(s.split())  # noqa: E731
    # T-3602: the gate a run narrows to named tests: the affected template's runner with no names
    suite = next((g for g in checks if "{names}" in tpl and bare(g) == bare(tpl.replace("{names}", ""))), None)
    passed, diffs, reaches = {}, {}, {}  # (tree, command line): its passing row; lane id: its files; lane id: its tests
    classwall = {}  # T-6168: each test class named in a gate run: the wall seconds of the runs that named it (shared out)
    dropped = {}  # T-4289: lane id: the red classes it was left out for (put back when the base proves red on them)
    base_green, base_bad, confirm_s = set(), set(), [0.0]  # T-4676: classes a run of their own proved green on the bare
    # base (T-4700: red, base_bad); confirm seconds

    diff_failed = set()  # T-5365 review: lanes whose diff could not be listed (git failed): their reach is unknown

    def diff(i):
        """The files lane i's branch changed since it left the base."""
        if i not in diffs:
            r = _git(main, "diff", "--name-only", "--no-renames", "-z", f"{base}...{tips[i]}")
            if r.returncode:
                diff_failed.add(i)
            diffs[i] = {f for f in r.stdout.split("\0") if f}
        return diffs[i]

    owned, briefs = {}, {b.id: b for b, _ in cands}

    def owned_of(i):
        """T-5982: lane i's own tests (c.own_test_modules over its diff and verify commands; None: the diff could not be
        listed), asked once, for any lane of the train (a dropped one too: base_red's put-back)."""
        if i not in owned:
            owned[i] = c.own_test_modules(lane_diff(i), _verify_of(briefs[i])) if i in briefs and i in tips else None
        return owned[i]

    def own_tests():
        """T-5982: the train's lanes' own tests (the sorted modules of owned_of), or None when a diff could not be listed
        (every test then counts as a lane's: fails closed)."""
        got = []
        for i in [b.id for b, _ in merged] or list(tips):  # the lanes still in: a dropped lane's tests are no one's now
            if owned_of(i) is None:
                return None
            got += owned_of(i)
        return got

    kept_known = {}

    def known_of(classes, merged_tests=True):
        """T-10409: {class: why} of the red `classes` that no lane of the train is to blame for (_known_shape: red on the
        base, an open trunk-red FIX run.py confirms, a known flake, a just-merged lane's new test (the shape cull only:
        `merged_tests` False at the gate's blame); never a class of a lane's own tests, and none when a diff could not be
        listed), each judged once per train."""
        new = [k for k in classes if (k, merged_tests) not in kept_known]
        if new:
            try:
                got = _known_shape(p, main, base, new, own_tests(), merged_tests)
            except Exception as e:  # noqa: BLE001: a source that cannot be read knows nothing: the lane is judged as before
                c.log_event(p, "lane_train_known_failed", data={"error": c.fit(str(e), 200)})
                return {}
            kept_known.update({(k, merged_tests): got.get(k) for k in new})
        return {k: kept_known[k, merged_tests] for k in classes if kept_known.get((k, merged_tests))}

    def unlisted():
        """T-5982: the lanes still in whose diff could not be listed: no red of the tree can be proven theirs or not."""
        return _unlisted([b.id for b, _ in merged], owned_of)

    def site_root():
        """T-10636: where a red event looks up a failing test's line: the train's tree (it holds the lanes' new tests) while
        it stands, else the main checkout."""
        return wt if wt and os.path.isdir(wt) else main

    def lane_diff(i):
        r = _git(main, "diff", "--name-only", "--no-renames", "-z", f"{base}...{tips[i]}")
        return None if r.returncode else [f for f in r.stdout.split("\0") if f]

    unreached = set()  # T-5365: the lanes whose reach could not be listed (reach() gives none for them, not "reaches nothing")

    def reach(i):
        """The tests lane i's diff reaches, as the probes pick them (cli.affected on the scratch tree); none without
        an affected command or a map."""
        if i not in reaches:
            ensure_wt()  # T-4728: a tree removed since the last step is rebuilt, not read as "reaches nothing"
            files = diff(i)
            if i in diff_failed:  # T-5365 review: an empty diff from a failed git is no "reaches nothing": unknown
                unreached.add(i)
                return set()  # not cached: a later call may list it
            try:
                ts = cli.affected(c.Project(p.slug, wt, p.dir, p.lane), since=base, only=sorted(files))[1]
            except Exception:
                unreached.add(i)
                return set()  # not cached: a later call, on a sound tree, may know
            reaches[i] = {t for t in ts if not t.endswith(other)}  # another runner's tests: its own gate
        return reaches[i]

    def form(cmd, names=None):
        """(the command line gate `cmd` runs in the scratch tree, the test modules it names or None). T-3602: with
        `names` the suite runs only those whose module is in the tree (None, []: none is), a class left out when its
        module runs whole; the suite otherwise runs the batch's affected tests found there (T-3544: a prefix or the
        base lacks a later lane's new test file); any other gate runs as configured. T-4889: a class name needs its
        class in that tree's module too (a later lane's new class in an old module is no test of the base)."""
        ensure_wt()  # T-4728
        if names and cmd == suite:
            have = {}
            for f in _git(wt, "ls-files", "-z").stdout.split("\0"):
                if f:
                    have.setdefault(_stem(f), []).append(f)
            tops = {}

            def defined(n):  # the class of mod.Class(.test) is in a file of that module's name, or that can't be told
                parts, m = n.split("."), _mod(n)
                k = parts.index(m) + 1 if m in parts else len(parts)
                if k >= len(parts):
                    return True
                for f in (f for f in have[m] if f.endswith(".py")):
                    if f not in tops:
                        tops[f] = _defines(os.path.join(wt, f))
                    if tops[f] is None or parts[k] in tops[f]:
                        return True
                return not any(f.endswith(".py") for f in have[m])
            ns = sorted(n for n in set(names) if _mod(n) in have and ("." not in n or _mod(n) not in names) and defined(n))
            return (tpl.replace("{names}", shlex.join(ns)), ns) if ns else (None, [])
        ts = [t for t in sub[2] if os.path.exists(os.path.join(wt, t))] if sub and cmd == sub[0] else []
        if ts:
            return sub[1].replace("{tests}", shlex.join(ts)).replace("{names}", shlex.join(map(_stem, ts))), \
                [_stem(t) for t in ts]
        return cmd, None

    def wt_gone():
        """T-4728: True when the scratch tree's folder is no longer a worktree (its .git file is gone with it)."""
        return not os.path.exists(os.path.join(wt, ".git"))

    def ensure_wt(wedged=False):
        """T-4728: the scratch tree is the train's own, yet something else removed it (2026-11-15: a probe then ran in a folder
        that was not there and the train stopped on "base probe inconclusive ... exit 127"). Said by what it is: the first loss
        rebuilds the tree once, in a new folder at the commit it had reached (every state of it is a commit, kept by the
        repo), and the train goes on; a second loss stops it, nothing landed. Only the train's own folders are ever removed.
        T-5937: `wedged` rebuilds a tree that is still there but would not reset (_merge_in raised _Lost): not a loss of the
        tree, so it does not count toward the second-loss stop; build() bounds it to two rebuilds a lane."""
        nonlocal wt
        if not wedged and not wt_gone():
            return
        if wedged:
            c.log_event(p, "lane_train_wt_wedged", data={"at": head[0][:9]})
        else:
            lost[0] += 1
            c.log_event(p, "lane_train_wt_gone", data={"n": lost[0], "at": head[0][:9], **c.scratch_loss(wt)})  # T-4735
            if lost[0] > 1:
                raise c.PolicyError(f"{WT_GONE} again, at {head[0][:9]}: the second loss in this train, so it stops here with "
                                    "nothing landed and no lane blamed; run it again")
        new = c.scratch_tree("sampo-train-", main)  # a fresh path: the dead registration is the finally's to prune
        olds.append(new)  # the finally removes each folder the train made, and only those
        r = _git(main, "worktree", "add", "-q", "--detach", new, head[0])
        if r.returncode:
            raise c.PolicyError(f"{WT_GONE}, and it could not be rebuilt at {head[0][:9]}: {r.stderr.strip()[:300]}")
        wt = new
        notes.append(("gate", f"a scratch tree would not reset; rebuilt it at {head[0][:9]} and went on" if wedged else
                      f"{WT_GONE}; rebuilt it once at {head[0][:9]} and went on"))

    def here():
        ensure_wt()
        return _git(wt, "rev-parse", "HEAD").stdout.strip()

    def reset(sha):
        ensure_wt()
        r = _git(wt, "reset", "-q", "--hard", sha)  # T-5042: the caller checks the code (the smoke reads what it leaves)
        head[0] = sha
        return r.returncode

    def run1(cmd, names=None, fresh=False):
        """(row, ran): gate `cmd` on the scratch tree as it stands, worded by form(); a passing run of the same line on
        this very tree is reused (ran False) unless `fresh` (T-4676: a base proven green earlier may be red now); row
        None when nothing named is left. `affected` lists the modules a
        narrowed run named (cli._cached_pass reads it); a red row keeps the names it fails, its output and last lines.
        T-4728: a run the tree was removed under is run again on the rebuilt one (a second loss stops the train)."""
        ensure_wt()
        line, mods = form(cmd, names)
        key = (here(), line)
        if line is None or (key in passed and not fresh):
            return passed.get(key), False
        t0 = time.monotonic()

        def go():
            while True:
                ensure_wt()
                code, out = c.run_command(wt, line, c.load_scaled(1800), priority=True,  # T-3614, T-3757; T-4289: no test override
                                          env=c.scrubbed_env(cpu_env(p)), watch=trunk_watch, watch_every=TRUNK_POLL_S,
                                          origin="land")  # T-6006: metered as the land gate; reuses a class green at the same code
                if not wt_gone():
                    return code, out

        mark = {}
        code, out = _measured_once(go, mark)  # T-3982: a hook timing alone is measured again, then a WARN
        row = {"cmd": cmd, "exit": code, "s": round(time.monotonic() - t0, 1), **({"affected": mods} if mods else {}), **mark}
        named = [w for w in str(line or "").split() if w.startswith("test_")]  # T-6168: this run's wall, shared by the classes it named
        for w in named:  # T-6168 review: a class's wall is its longest run (a class named by three runs is not three runs' sum)
            classwall[w] = max(classwall.get(w, 0.0), row["s"])
        if code:
            if _machine_only(out):  # T-4652: the disk, not the code: no base is called red and no lane blamed for it
                raise _machine_refusal(p, out)
            row.update(failing=_failed(out), cut=sorted(_cut(out)), tail=out.rstrip().splitlines()[-15:], out=out)
        else:
            passed[key] = row
        return row, True

    def merge1(b, tip):
        """_merge_in on the scratch tree; _WEDGED when it raised _Lost for a tree that is still there (T-5937)."""
        try:
            return _merge_in(wt, b, tip, left, kept_maps, moved_maps, p, admitted)
        except _Lost:
            return None if wt_gone() else _WEDGED

    def build(start, lanes):
        """Reset the scratch tree to `start`, merge `lanes`; [(brief, sha after)] of those that merged."""
        reset(start)
        out = []
        for b, tip in lanes:
            n = len(left)
            ensure_wt()
            sha = merge1(b, tip)
            if sha is _WEDGED:  # T-5937: the tree is there but will not reset: a new one at head[0], one retry, then this lane only
                del left[n:]
                ensure_wt(wedged=True)
                sha = merge1(b, tip)
                if sha is _WEDGED:
                    del left[n:]
                    left.append((b.id, "its scratch tree would not reset after the tests of its union ran, twice: left "
                                       "out for that, not for a conflict; run it again"))
                    ensure_wt(wedged=True)  # the lanes after it merge on a tree that works
                    sha = None
            if not sha and wt_gone():  # T-4728: the tree went under the merge: that is no conflict, and no lane is left out for it
                del left[n:]
                ensure_wt()  # a second loss stops the train here
                sha = merge1(b, tip)
                if sha is _WEDGED:
                    ensure_wt(wedged=True)
                    sha = None
                if not sha and wt_gone():
                    ensure_wt()
            if sha:
                out.append((b, sha))
                head[0] = sha
        return out

    def moved():
        # T-5934: a stacked run's trunk may still be the base it gates on's parent until that train lands
        heads = (base,) if stack is None else (base, stack.trunk0)
        return _git(main, "rev-parse", "HEAD").stdout.strip() not in heads or \
            _git(main, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip() != branch

    def moved_why(when):
        """The refusal for a trunk that moved, naming the commit that moved it (T-4540: a stop is traced at once)."""
        tip = _git(main, "rev-parse", "HEAD").stdout.strip()
        if tip == base:
            return f"{branch} changed {when} (HEAD is no longer on it): nothing landed; run it again"
        by = c.fit(_git(main, "log", "-1", "--format=%s", tip).stdout.strip(), 80)
        return f"{branch} moved {when} (was {base[:9]}; now {tip[:9]} {by}): nothing landed; run it again"

    def trunk_watch():
        """T-4540: a gate's result is thrown away once trunk moved, so the gate ends at its next TRUNK_POLL_S check."""
        if moved():
            raise c.PolicyError(moved_why("while its gate ran"))

    def gate():
        """True when every gate passes in the scratch tree as it stands, each as form() words it."""
        c.wait_for_load("sampo lane train")
        runs[0] += 1
        results.clear()
        for cmd in checks:
            results.append(run1(cmd)[0])
            if results[-1]["exit"]:
                return False
        return True

    def probe(sha, cmd, names, fresh=False):
        """T-3602: the red gate alone on the tree at `sha`, the suite on only its red names: its row (None: nothing
        named is in that tree, so nothing there can fail). `fresh`: never a held pass."""
        reset(sha)
        row, ran = run1(cmd, names, fresh)
        probes[0] += ran
        return row

    def bisect(cmd, names, check=True):
        """T-3602: the lane (index + 1) that turns gate `cmd` red, by prefix: lo passes (0 = the base), hi fails. Each
        probe runs only that gate, the suite only on `names` (proven to fail alone on the whole set) or, with none, as
        the train runs it: seconds or the suite's part, where a whole gate run took minutes. T-4986: every such lane
        of one red run, [(index + 1, the classes of `names` it turns red, its probes)]: the classes still green at a
        blamed lane's prefix are bisected again over the lanes after it, in this round (train 3b found one culprit per
        40-100 minute round). With no names, or a probe that names no failing class, one lane for all of them. A class
        red only with an earlier culprit and a later lane both in leaves the later one out too: one train's wait for
        that lane, where finding it a round later cost every lane that round."""
        found, todo, start = [], list(names), 0
        while True:
            lo, hi, red, n0 = start, len(merged), None, probes[0]
            while hi - lo > 1:
                mid = (lo + hi) // 2
                row = probe(merged[mid - 1][1], cmd, todo)
                if row and row["exit"]:
                    hi, red = mid, row
                else:
                    lo = mid
            if hi == 1 and check:  # the first lane is blamed on the strength of a base nobody probed: probe it before blaming
                base_check(cmd, todo)
            failing = (red or {}).get("failing") or ()
            mine = [n for n in todo if any(_same(f, n) for f in failing)] if failing else list(todo)
            found.append((hi, mine or list(todo), probes[0] - n0))
            todo = [n for n in todo if n not in mine] if mine else []
            if not todo:  # the rest were green at lane hi's prefix and red on the whole tree: a lane after it
                return found
            start = hi

    def base_check(cmd, names, fresh=False):
        """T-4289: the base probed in gate `cmd`, on `names` alone (all of it with none) in this very environment, before
        a lane is blamed on what a base may fail too. Red in them: base_red's refusal; a probe that says nothing (a timeout,
        a crash) is no proof either way: the train stops and drops nothing on its account. The scratch tree is put back.
        T-4676 `fresh`: a run of its own, never a pass the train held for this base."""
        row, bad = base_split(cmd, names, fresh)
        if row and row["exit"] and (not names or bad):
            raise base_red(row, names)

    def base_split(cmd, names, fresh=False):
        """T-4700: (the base's row for gate `cmd` on `names` alone, the names it is red in): base_check's probe, the
        verdict left to the caller. A row red in none of `names` says nothing of them; an inconclusive one stops the train."""
        was = here()
        row = probe(base, cmd, names, fresh)
        reset(was)
        if not row or not row["exit"]:
            return row, []
        if _inconclusive(row, names):
            c.log_event(p, "lane_train_base_inconclusive", data={"base": base[:9], "exit": row["exit"], "names": list(names)})
            raise c.PolicyError(f"base probe inconclusive: the base {base[:9]} of {branch} ended {row['exit']} with no failing "
                                f"class named, so it is not proven red or green ({c.joinmore(list(names), 4) or 'the gate'}); "
                                f"no lane dropped on its account: {_why_red(row)}")
        # T-5982: a lane's own test, red on the base and with the lane, is never excused as the base's: it is judged
        # as the lane's (a red base is no cover for a lane that touches the test that is red)
        # an unlisted lane's tests are unknown: it is held alone by the blame step (_UNLISTED), so what is excused here is
        # judged on the known lanes' tests and no other lane is blamed for it
        mine = _known_own([b.id for b, _ in merged] or list(tips), owned_of)
        return row, [n for n in names if any(_same(f, n) for f in row["failing"]) and not c.is_own_test(n, mine)]

    def alone_row(lane, cmd, name):
        """T-3705: `name` run alone on base + `lane`'s merge (the train's side state put back): its row, or None when
        that merge is not built or `name` is not in its tree. What a blame is confirmed or moved by before a lane is left out."""
        n, was, kept = len(left), here(), {m: list(fs) for m, fs in kept_maps.items()}
        moves = {m: list(fs) for m, fs in moved_maps.items()}
        try:
            try:
                got = build(base, [(x, tips[x.id]) for x, _ in merged if x.id == lane])
            finally:  # build's merge pops and re-adds the lane's entry: the train's own state goes back even when it raises
                del left[n:]
                kept_maps.clear()
                kept_maps.update(kept)
                moved_maps.clear()
                moved_maps.update(moves)
            return probe(got[0][1], cmd, [name]) if got else None
        finally:  # the tree goes back even when the probe or build raises (T-3705 review)
            reset(was)

    def blame_confirmed(blamed, g, explained, who):
        """T-3705: a blame on a file the lane changed (rules a and c: the red output names it, or the lane changed the
        failing test) stands only when that test is red run alone on base + the lane. Green there, the lane is not left out
        and the names it alone explained go back to the bisection, which finds the lane that turns the gate red."""
        out = dict(blamed)
        for i, (rule, k) in blamed.items():
            if not k or rule.startswith(_WEAK):
                continue
            reach(i)  # T-5365: listed while the tree still holds the lane as merged: alone_row moves the tree, and a
            # reach listed after it misses the links to the lane's own files (the left-out reach stays unrun)
            row = alone_row(i, g, k)
            if not (row and row["exit"] and any(_same(f, k) for f in row.get("failing") or ())):
                del out[i]
                for m in [m for m, l in who.items() if l == i]:
                    who.pop(m)
                    explained.discard(m)
        return out

    def owner_probe(blamed, g, explained, who):
        """T-3809 review: a module a lane's criterion named no longer ran on base + that lane before the gate (the gate
        runs it): when rule (b) blames a lane for such a red name only because the map links its diff to the module, the
        lane that carries the module (it covers it) is probed first, alone on the base, on that name. Red there: it is
        the one to blame, and the map-linked lane stays in; the other names that lane alone explained (`who`: name ->
        lane) leave `explained`, so this round bisects them. Green (or no owner): the weak blame stands, and the probe's
        build leaves `left` and `kept_maps` as they were."""
        out = dict(blamed)
        for i, (rule, k) in blamed.items():
            if not (rule.startswith(_WEAK) and k):
                continue
            for o in (x.id for x, _ in merged if x.id != i and _mod(k) in {_stem(f) for f in covers(x.id)}):
                row = alone_row(o, g, k)
                if row and row["exit"] and any(_same(f, k) for f in row.get("failing") or ()):
                    del out[i]
                    out.setdefault(o, (f"it carries {_mod(k)}, red with it alone on the base", k))  # never over its first
                    explained -= {m for m, l in who.items() if l == i and m != k}
                    break
        return out

    def base_red(row, names):
        """T-4289: the refusal for a base found red: the classes of `names` red on it (the whole row's when none is
        named), and every lane already left out for one of them put back (a log line on its brief and the event), as the
        class was never theirs. No lane is dropped for it and the train stops: nothing can be blamed on a red base."""
        bad = [n for n in names if any(_same(f, n) for f in row.get("failing") or ())] or list(row.get("failing") or ())
        back = []
        for i, why in list(dropped.items()):
            if bad and any(_same(n, k) for n in bad for k in why) and not any(
                    c.is_own_test(n, owned_of(i)) for n in bad):  # T-5982: its own edit of a red test stays its, asked now
                # (a lane dropped before any own_tests() ran has no memo), and an unknown diff is the lane's too
                back.append(i)
                left[:] = [(j, w) for j, w in left if j != i]
                cli.mutate(p, i, lambda x: x.append_log(f"put back: {c.joinmore(bad, 4)} is red on the base "
                                                        f"{base[:9]}, not this lane's"), "lane_train_back", {"classes": bad})
        c.log_event(p, "lane_train_base_red", data={"base": base[:9], "classes": bad, "restored": back})
        note = "no lane dropped for it" + (f", {', '.join(back)} put back" if back else "")
        return c.PolicyError(f"the base {base[:9]} of {branch} is red; fix it before a train can blame a lane: red on "
                             f"the base ({note}): {_why_red(row)}")

    def confirm(need):
        """T-3602: True when the gates in `need` pass on the tree as it stands: the suite on only its names (the red
        ones, and what the left-out lanes' diffs reach: a lane may have needed them), every other gate whole (a lane
        left out can turn any of them red). A probe's pass on this very tree counts. T-4676: its minutes are the
        result's `confirm`."""
        c.wait_for_load("sampo lane train")
        results.clear()
        ran, t0c = False, time.monotonic()
        for cmd in (g for g in checks if g in need):
            row, fresh = run1(cmd, need[cmd])
            if row is None:  # nothing it named is left in the tree: the gate as the train runs it
                row, fresh = run1(cmd)
            ran |= fresh
            results.append(row)
            if row["exit"]:
                break
        runs[0] += ran
        confirm_s[0] += time.monotonic() - t0c
        return not results[-1]["exit"]

    def shape_split(first):
        """T-5806: the live batch whose merged tree is red on the repo-shape classes (`first`): the batch less the lane(s)
        _shape_cull blames, each left out with the classes named (its log, `left`), rebuilt on the base. Each subset is
        merged on a fresh tree and judged once per tree (a verdict is kept per tree hash, the batch's own included). A cut
        run is no verdict: the land stops with nothing parked, as before. The lanes whose diff (or the tests it reaches)
        touches a red class's module are tried first.
        T-5853: a subset tree runs only the red classes (`first.names`: seconds, where the whole set took minutes under
        load); the kept build then gets one whole run before it lands (none when it is the batch's own tree, whose
        narrowed rerun cleared its red). A class red only there (a subset never ran it) gets one more split on it; a
        red again, or a cut, ends the land with nothing parked: the lanes are marked only once the build is green.
        T-7756: only a red the repo-shape run gave needs the base's repo-shape verdict (a red of the extra modules alone
        was judged on the base by _live_shape, and left the cached verdict another base's), checked on each round's red."""
        if first.verdict != "red":
            raise c.PolicyError("the merged batch's repo-shape run did not pass, nothing landed: " + first.why)

        def base_judged(first):
            if first.repo_reds and _base_shape_cached(p, base) is None:  # _live_shape ran the base for this red: no verdict
                raise c.PolicyError(f"the repo-shape run of the base {base[:9]} has no verdict (cut at {SHAPE_BATCH_WALL_ENV}="
                                    f"{shape_batch_wall()} s, or its tree would not build), so no lane can be blamed for a "
                                    f"class the base may carry: nothing landed and no lane parked ({first.why})")

        base_judged(first)

        def split(first, pool):
            """(parked {id: (why, classes)}, the kept build, its whole-set ShapeVerdict, trees judged) for one red."""
            ids_m = [b.id for b, _ in pool]
            ensure_wt()
            tree0 = _git(wt, "rev-parse", "HEAD^{tree}").stdout.strip()
            seen = {tree0: first}  # narrowed verdicts per tree (the batch's own red names exactly those classes)

            def shape(sel, fresh=False):
                trunk_watch()  # a moved trunk ends the search: its verdicts are of a base that is gone
                n = len(left)
                got = build(base, [(b, tips[b.id]) for b, _ in pool if b.id in sel])
                conflicts, left[n:] = left[n:], []  # a merge conflict of a subset is the final build's to name
                if conflicts and not got:  # nothing of the subset merged
                    # T-8258: an empty subset is the base's tree: no lane of it is red there. T-9437: the whole pool too (a
                    # lease taken after the batch merged refuses every subset build): the kept build names each refused
                    # lane, so it waits and the land goes on, never a cut that stops it with nothing parked
                    return ShapeVerdict("green")
                # T-8258: a lane the subset leaves out (a builder's lease, a conflict) is absent from its tree: the subset is
                # judged on the lanes that merged, and the kept build names the lane, so it never stops the land
                ensure_wt()
                key = _git(wt, "rev-parse", "HEAD^{tree}").stdout.strip()
                if key in seen and not fresh:
                    return seen[key]._replace(secs=0.0)  # a cache hit costs no shape seconds
                # base-relative: a class red on the base is no lane's; T-5853: only the red classes run
                seen[key] = _live_shape(wt, p, main, base, first.names, own=own_tests)
                return seen[key]

            mods = {_mod(n) for n in re.split(r"[,\s]+", first.names) if n}
            sus = {i for i in ids_m if mods & ({_stem(f) for f in diff(i)} | {_stem(t) for t in reach(i)})}
            notes = []  # T-5880: (class, base rerun verdict, lanes) for a class red in every lane's subset tree
            own_now = own_tests()  # T-5982: asked once, here: the probe threads below read the value, never the memo
            briefs_m = {b.id: b for b, _ in pool}

            def alone(i):
                """T-10486: lane `i` on the bare base, in a scratch tree of its own (no shared state with the train's tree, so
                these run at once), judged on the red classes as every subset tree is. None: no verdict (the lane did not
                merge alone, the tree would not build), which leaves the lane to the halving."""
                trunk_watch()
                tree = c.scratch_tree("sampo-alone-", main)
                try:
                    if _git(main, "worktree", "add", "-q", "--detach", tree, base).returncode:
                        return None
                    if _merge_in(tree, briefs_m[i], tips[i], [], None, None, p) is None:
                        return None
                    return _live_shape(tree, p, main, base, first.names, own=own_now)
                finally:
                    _git(main, "worktree", "remove", "--force", tree)
                    shutil.rmtree(tree, ignore_errors=True)
                    c.scratch_release(tree)

            parked = _shape_cull(ids_m, shape, sus, base_rerun=lambda k: _base_shape_rerun(p, main, base, k), notes=notes,
                                 own=own_now,  # T-5982: a class whose module a lane changed is never dropped as no lane's
                                 known=known_of,  # T-10409: nor is one already red on trunk, a flake, a merged lane's new test
                                 alone=alone)  # T-10486: every lane alone at once first: the lanes red alone park in one round
            for k, verdict, n in notes:
                print(f"sampo lane land: repo-shape class {c.fit(c.plain(k), 100)} red in all {n} subset trees: base rerun "
                      f"{verdict}, no lane parked for it", file=sys.stderr, flush=True)
                c.log_event(p, "lane_train_shape_all_red", data={"class": c.fit(c.plain(k), 100), "lanes": n, "base_rerun": verdict,
                                                                 "kind": "base red" if verdict == "red" else "flaky under load"})
            kept = build(base, [(b, tips[b.id]) for b, _ in pool if b.id not in parked])
            ensure_wt()
            if not kept or _git(wt, "rev-parse", "HEAD^{tree}").stdout.strip() == tree0:
                return parked, kept, ShapeVerdict("green"), len(seen)
            trunk_watch()
            return parked, kept, _live_shape_known(wt, p, main, base, files=tfiles, own=own_tests, known=known_of), len(seen)  # the one whole run of the kept build

        ids_m, pool, parked, trees, classes = [b.id for b, _ in merged], merged, {}, 0, []
        for rnd in (1, 2):
            got, pool, full, n = split(first, pool)
            parked.update(got)
            trees += n
            classes.append(first.names)
            if full.verdict == "green":
                break
            if full.verdict == "cut" or rnd == 2:
                raise c.PolicyError(full.why + (f" (the split of {classes[-1]} left it red)" if full.verdict == "red" else "")
                                    + ": nothing landed and no lane parked")
            base_judged(full)
            first = full
        for i in (i for i in ids_m if i in parked):
            left.append((i, parked[i][0]))
            _log_left_out(p, i, parked[i][0], "repo-shape", [n for n in re.split(r"[,\s]+", parked[i][1]) if n],
                          "shape bisection", site_root(), diff(i))  # T-10636: + the lane's files, the site, the rule
        _log_shape_cull(p, {i: diff(i) for i in ids_m if i in parked}, [i for i in ids_m if i not in parked], classes, trees,
                        site_root())
        return pool

    try:
        t_sim = time.monotonic()
        cands, deferred = _clean_first(main, base, cands)  # T-10474: clean lanes first; a lane-lane clash waits a train
        left.extend((b.id, why) for b, why in deferred)
        if deferred:
            c.log_event(p, "lane_train_deferred", data={"lanes": [b.id for b, _ in deferred], "clean": len(cands),
                                                        "s": round(time.monotonic() - t_sim, 1)})
        merged = build(base, cands)
        ensure_wt()
        if merged and (hook := _hook_smoke(wt, main, base)):  # T-5042: a cheap early refusal, before the gate: the first merge's hooks answer
            raise c.PolicyError(f"the hook smoke did not pass on the merged tree, nothing landed: {hook}")
        smoked = here() if merged else ""  # T-5042: the tip the first smoke read; the tree that lands is smoked again only if it moved
        sub = _affected_gate(p, wt, base, checks)
        if moved():  # a lane merged meanwhile: don't spend a gate run on a base that is gone
            raise c.PolicyError(moved_why("since the train started"))
        why = _base_red(p, main, base, sub, own_tests()) if sub and merged and not live and stack is None else ""
        if why:  # T-3625: the base's affected tests first: a red base is known in minutes
            raise c.PolicyError(f"the base {base[:9]} of {branch} is red; fix it before a train can blame a lane: red on "
                                f"the base (no lane dropped for it): {why}")
        if sub:  # T-3809: the modules a merged lane's covered criteria name run in this gate (after the base probe: a new
            # lane's module is no test of the base); form() keeps those the tree has
            sub = (*sub[:2], list(dict.fromkeys([*sub[2], *(f for b, _ in merged for f in covers(b.id))])))
        if live and merged:
            tfiles = _train_files(main, wt, base)  # T-5935: what the merged tree changes: the shape and timing phases take what it reaches
        t_ph = time.monotonic()
        if live and merged and (smoke := _live_smoke(wt)):  # T-5444: the one front check: the merged tree compiles
            raise c.PolicyError(f"the merged tree does not compile, nothing landed: {smoke}")
        phases["smoke"], t_ph = time.monotonic() - t_ph, time.monotonic()
        if live and merged and (shape := _live_shape_known(wt, p, main, base, files=tfiles, own=own_tests, known=known_of)).verdict != "green":  # T-5590, T-5805, T-10409: the batch's new repo-shape reds, once
            merged = shape_split(shape)  # T-5806: a red parks the lane(s) that bring it and the rest land; a cut stops the land
        phases["shape"], t_ph = time.monotonic() - t_ph, time.monotonic()
        if live and merged and (slow := _live_timing(p, main, wt, base, tfiles)):  # T-5446: the hooks timed once per batch
            raise c.PolicyError("the self-change gate holds the merged batch, nothing landed: " + c.joinmore(slow, 4, "; ")
                                + "; the next land times each lane and leaves out the one that slowed the hooks")
        phases["timing"] = time.monotonic() - t_ph
        if merged and not live and stack is None:  # T-5934: a train that starts while this gate runs stacks on this tip
            _publish_stack(p, base, smoked, [b.id for b, _ in merged])
        ok = not merged or live or gate()
        if stack is not None and not ok:  # T-5934: a stacked gate red on its base is no verdict: the lanes rerun on trunk
            raise _Restack("the stacked gate is red on the base it ran on")
        first = list(results)
        last = {r["cmd"]: r for r in results if not r["exit"]}  # each gate's newest passing row
        # T-3602: what each confirm reruns: every gate but the suite whole; the suite whole only if the red cut it off
        need = {g: None for g in checks if g != suite or g in checks[len(results):]}
        # T-4289: flaky classes (red in the gate, green alone on the merged tree) are never taken on that word: a lane's
        # shared state looks the same. pending: (classes, gate, tree, output) cleared so far; a train whose reds were
        # all cleared that way runs one narrowed confirm (T-4676: their modules and the modules map-linked to them, never
        # a second whole gate) on the merged tree, uncached, before it lands, and records a flake only when a confirm is
        # green. notflaky: classes red again in the confirm right after, judged as a lane's as before. cleared: classes
        # green in a confirm that was red for another: red and green alone again, they are the same class twice, and the
        # cap (the only way a flaky class stops a train) is reached.
        flaked, said, pending, notflaky, cleared = 0, set(), [], set(), set()
        cutoffs = 0  # T-4889: suite gates cut at their deadline with nothing failed, each run once more
        unrun = set()  # T-5365: the left-out lanes' reach stems: no confirm reruns them, the landed tree claims none green
        unknown_reach = False  # T-5365: a left-out lane's reach could not be listed
        moves = {}  # T-5542: red class -> the lane blamed for it in the last round that named it
        while not ok or pending:  # T-3602: blame from the red run itself; bisect only what it can't pin on one lane
            if ok:
                passed.clear()
                reset(merged[-1][1])
                if need.get(suite, ()) is None:  # the whole suite is owed: no narrowing it
                    t0c = time.monotonic()
                    ok = gate()
                    confirm_s[0] += time.monotonic() - t0c
                else:
                    mods = {_mod(n) for fl, *_ in pending for n in fl}
                    nd = dict(need)
                    ensure_wt()  # T-4728
                    need[suite] = nd[suite] = (need.get(suite) or set()) | set(_neighbours(wt, sorted(mods)))
                    ok = confirm(nd)
                last.update((r["cmd"], r) for r in results if not r["exit"])
                if ok:
                    for fl, fg, ftree, fout in pending:
                        if new := [n for n in fl if n not in said and n not in notflaky]:
                            said.update(new)
                            ids = _note_flaky(p, fg, ftree, fout, new)
                            notes.append(("gate", f"flaky under load: {c.joinmore(new, 6)} (red in the gate, green alone on "
                                                  "the merged tree and green in a narrowed confirm of their modules and "
                                                  "the modules linked to them; "
                                                  + (f"recorded in flakes.json: {c.joinmore(ids, 4)}" if ids else
                                                     "nothing recorded: the failure named no test") + ", no lane blamed)"))
                            c.log_event(p, "lane_train_flaky", data={"classes": new, "lanes": [b.id for b, _ in merged],
                                                                      "cmd": c.cmd_for_log(fg, 200)})
                    pending = []
                    break
            if pending and results[-1]["cmd"] == suite and results[-1].get("failing"):
                now = results[-1]["failing"]  # the run after the pending classes were cleared: who is red again
                for n in (n for fl, *_ in pending for n in fl):
                    if not any(_same(f, n) for f in now):
                        cleared.add(n)
                    elif n not in cleared:
                        notflaky.add(n)
                # judged as a lane's now: nothing left to confirm for them
                pending = [([n for n in fl if n not in notflaky], *more) for fl, *more in pending
                           if any(n not in notflaky for n in fl)]
            red, g = results[-1], results[-1]["cmd"]
            cut = set(red.get("cut") or ()) if g == suite else set()  # T-4889: run1 keeps them out of `failing`
            owed = bool(cut) or (g == suite and red["exit"] == 124)  # the deadline cut it: what never ran failed nothing
            if owed:
                need[suite] = None  # the cut classes run in a whole gate before anything lands
                if _nothing_failed(red):  # no red, so nothing to probe on the base or blame on a lane
                    if cutoffs >= CUT_RERUNS:
                        c.log_event(p, "lane_train_cut_off", data={"cut": len(cut), "runs": cutoffs + 1, "cmd": c.cmd_for_log(g, 200)})
                        raise c.PolicyError(f"the gate was cut off at its deadline {cutoffs + 1}x ({len(cut)} classes not "
                                            "run, none failed): the box is too loaded for it; nothing landed and no lane "
                                            "blamed; run the train again")
                    cutoffs += 1
                    notes.append(("gate", f"cut off at its deadline ({len(cut)} classes not run, none failed): ran it "
                                          "once more, no lane blamed"))
                    passed.clear()
                    reset(merged[-1][1])
                    ok = gate()
                    last.update((r["cmd"], r) for r in results if not r["exit"])
                    continue
            names, flaky, ftree = (red["failing"] if g == suite else []), [], ""
            if names:  # a narrowed run sees them only if they fail alone (not by order or a flake): on this tree first
                row = probe(here(), g, names)
                ftree = _git(wt, "rev-parse", "HEAD^{tree}").stdout.strip()
                split = _alone(row, names, red["out"])
                names, flaky = split or ([], [])
                names += [n for n in flaky if n in notflaky]  # red again in the rerun: no flake, judged as a lane's
                flaky = [n for n in flaky if n not in notflaky]
            if flaky:
                again = [n for n in flaky if n in cleared]  # T-4676: the same class twice: red, green alone, green, red again
                if again or flaked >= FLAKY_ROUNDS:  # nothing is learnt from yet another run: stop, drop no lane for them
                    flaky = again or flaky
                    c.log_event(p, "lane_train_flaky_cap", data={"classes": flaky, "rounds": flaked, "alone": names,
                                                                  "cmd": c.cmd_for_log(g, 200)})
                    raise c.PolicyError(f"flaky, cap reached: {c.joinmore(flaky, 6)} red in the gate and green alone on the "
                                        f"merged tree, round {flaked + 1} of them"
                                        + (", red again after a confirm that was green" if again else "") +
                                        "; nothing landed and no lane dropped for them"
                                        + (f" (red alone too: {c.joinmore(names, 4)})" if names else "") +
                                        "; the box is too loaded for this gate: run the train again")
                flaked += 1
                pending.append((flaky, g, ftree, red["out"]))
                if not names:  # nothing else is red: on to the whole gate again, before anything lands
                    ok = True
                    continue
            # T-4676/T-4700: before a lane is blamed or dropped for these classes they run once, uncached, on the bare base in
            # this very environment: a class red there is the base's or the machine's (a test that turned red with time), never
            # a lane's. All of them red, or one a lane was already left out for, or none narrowed: the train stops and drops
            # no lane (the lanes put back). Some of them: they leave the blame (named in the result, one FIX capture) and the
            # lanes are judged on the rest. A class a run proved either way is not run again in this train.
            cls, shown = list(names or (red["failing"] if g == suite else [])), red
            brow, based = None, []
            if todo := [n for n in cls if n not in base_bad and (n not in base_green or
                                                                  any(_same(n, y) for s in dropped.values() for y in s))]:
                brow, based = base_split(g, todo, fresh=True)
                base_green.update(n for n in todo if n not in based)
                base_bad.update(based)
            if bad := [n for n in cls if n in base_bad]:
                have = list((brow or {}).get("failing") or [])
                row = dict(brow or {"cmd": g, "tail": []},
                           failing=have + [n for n in bad if not any(_same(f, n) for f in have)])
                rest = [n for n in names if n not in bad]
                if not rest or any(_same(n, y) for s in dropped.values() for y in s for n in bad):
                    _base_red_capture(p, bad, base)
                    raise base_red(row, bad)
                names, cls = rest, [n for n in cls if n in rest]
                shown = dict(red, failing=[f for f in red["failing"] if not any(_same(f, n) for n in bad)])
                if based:  # said once: the memo holds them red for the rest of the train
                    made = _base_red_capture(p, based, base)
                    notes.append(("gate", f"red on the bare base too, so not any lane's: {c.joinmore(based, 6)}"
                                          + (f" (captured {made})" if made else "")))
                    c.log_event(p, "lane_train_base_red_kept", data={"base": base[:9], "classes": based, "lanes_judged_on": rest})
            if names and (kn := known_of(names, merged_tests=False)):  # T-10409: red on the base cache or trunk, or a known flake: no lane's
                c.log_event(p, "lane_train_known_red", data={"base": base[:9], "classes": sorted(kn)[:20], "why": sorted(set(kn.values())),
                                                             "lanes_judged_on": [n for n in names if n not in kn][:20]})
                if not (rest := [n for n in names if n not in kn]):
                    raise c.PolicyError("every red class of the gate is already red on trunk or a known flake, so "
                                        f"no lane is blamed for it: {c.joinmore([f'{n} ({w})' for n, w in kn.items()], 4)}; nothing "
                                        "landed and no lane dropped; the train runs again when they are fixed")
                names, cls = rest, [n for n in cls if n in rest]
                shown = dict(shown, failing=[f for f in shown.get("failing") or () if not any(_same(f, n) for n in kn)])
                notes.append(("gate", f"already red, so not any lane's: {c.joinmore([f'{n} ({w})' for n, w in kn.items()], 6)}"))
            need[g] = (need.get(g) or set()) | set(names) | set(flaky) if names and not owed else None  # the suite's other tests passed here (T-4889: not the cut ones)
            ids = [b.id for b, _ in merged]
            explained, who = set(), {}
            # T-5982: a lane whose diff could not be listed is held alone for it (its own tests are unknown, so no red can
            # be proven another lane's, and no other lane is blamed for what it may have caused)
            unk = unlisted()
            blamed = {i: (_UNLISTED, "") for i in unk} if unk else _blame(red["out"], names or red["failing"], ids, diff,
                                                                           reach, explained, who)
            if blamed and not unk:  # T-3705: a name-based blame is confirmed alone on base + its lane before that lane is left out
                blamed = blame_confirmed(blamed, g, explained, who)
            if blamed and not unk and suite and g == suite and any(cov.values()):  # T-3809: the lane carrying a covered module first
                blamed = owner_probe(blamed, g, explained, who)
            mine = {}  # T-4986: a bisected lane's own classes: what it is left out for, and all its line names
            rest = [] if unk else [n for n in names if n not in explained] if blamed else list(names)
            if not blamed or rest:  # T-4986 review: what no lane's file explains is bisected in this round too
                for at, own, spent in bisect(g, rest, not cls):
                    only = "only " + c.joinmore(own, 4) if own else "the whole red gate"
                    blamed.setdefault(ids[at - 1], (f"bisection, {spent} probe(s) of {only}", ""))
                    mine.setdefault(ids[at - 1], own)
            blame_moved(moves, blamed)  # T-5542: a class blamed on another lane next round stops the train
            texts = _texts(red["out"], red.get("failing") or [])
            for i in (i for i in ids if i in blamed):
                rule, k = blamed[i]
                own = dict(shown, failing=[f for f in shown.get("failing") or () if any(_same(f, n) for n in mine[i])]) \
                    if mine.get(i) and not k else shown
                why = "its merge turns the gates red: " + _why_red(own, rule, texts[k].rstrip().splitlines()[-15:]
                                                                   if k else None)
                left.append((i, why))
                # T-4289: what it was left out for (put back if the base is red on it); T-4986: named and bisected, both
                dropped[i] = _left_for(k, mine.get(i) or names) | (set(mine[i]) if k and mine.get(i) else set())
                _log_left_out(p, i, why, red["cmd"], (own if own is not shown else red).get("failing") or [], rule,
                              site_root(), diff(i))  # T-10636: + the lane's files, the site, the rule
                if suite:  # T-5365: its reach is not rerun in a confirm (the post-merge verify runs the full suite on the merge)
                    unrun |= {_stem(t) for t in reach(i)}  # before the rebuild: its links need its files
                    if i in unreached:
                        unknown_reach = True  # its reach is unknown: the landed pass claims no affected module
            at = next(n for n, i in enumerate(ids) if i in blamed)
            rest = [(b, tips[b.id]) for b, _ in merged[at:] if b.id not in blamed]
            merged = merged[:at] + build(merged[at - 1][1] if at else base, rest)
            if not merged:
                break
            ok = confirm(need)
            last.update((r["cmd"], r) for r in results if not r["exit"])
        top = next((r for r in first if r["cmd"] == suite and r.get("affected")), None)
        if merged and top and suite in last and (suite in need or unrun or unknown_reach):  # what the train landed on: the batch's tests with every lane in, less the
            # left-out lanes' reach (T-5365: the landed tree lacks those lanes, so it claims none of it; a later gate may
            # have left one out with the suite green), then the red ones a confirm reran; a close reuses it (cli._cached_pass)
            rerun = set(last[suite].get("affected") or ()) if suite in need else set()
            claimed = set() if unknown_reach else set(top["affected"]) - unrun
            # an empty claim is kept as an empty list: cli reads the key's presence, so it is no pass of the whole suite
            last[suite] = dict(last[suite], affected=sorted(claimed | rerun))
        green = [last[g] for g in checks] if merged and not live else []  # T-5444: live ran no gate: no pass to record
        if not merged:
            raise _none("nothing landed: ", left)
        tip = here()  # T-4728: a tree lost since the last gate is rebuilt, never read as an empty tip
        if merged:  # T-5042 audit: the smoke reads the files that land: a gate may have left the scratch tree dirty, ignored files too
            if reset(tip) or _git(wt, "clean", "-qfdx").returncode:
                raise c.PolicyError("the scratch tree could not be reset to the tip before the hook smoke, nothing landed")
        if merged and tip != smoked and (hook := _hook_smoke(wt, main, base)):  # T-5042: the tree that lands (after the blame rebuilds): refused before the gate is marked green
            raise c.PolicyError(f"the hook smoke did not pass on the tree that would land, nothing landed: {hook}")
        if not live and stack is None:  # T-3625: this env's gate went green (T-5934: a stacked one may still restack: the serial run marks)
            _mark_green(p)
        t2 = time.monotonic()
        if stack is not None:
            stack.land(branch, ids)  # T-5934: the lock first: trunk must be the base the stacked gate ran on
        elif moved():
            raise c.PolicyError(moved_why("while the train ran"))
        ids_in = [b.id for b, _ in merged]
        for b, _ in merged:  # marked before the fast-forward, so a crash can't leave landed lanes unmarked: this lane_stop
            # is the ledger's mark of the merge; _run's merged_at below is the moment the fast-forward returned
            def done(x, b=b):
                for k in ("base", "base_tree", "paused_tree"):
                    x.meta.pop(k, None)
                x.meta.update({"base": base}, **({"base_tree": pre_tree} if pre_tree else {}))
                x.append_log(f"merged {b.meta.get('lane_branch') or 'foreman/' + b.id} in merge train")
                x.meta.update(lane_stop=f"merged {c.now()}")
            cli.mutate(p, b.id, done, "lane_merge", {"train": ids_in})
        ff, kept = _fast_forward(main, tip)
        merged_at = round(time.time(), 3)  # T-7441: the moment the fast-forward returned, not the gate's or the summary's
        if kept:
            notes.append((branch, kept))
        if ff.returncode:
            for b, _ in merged:
                cli.mutate(p, b.id, lambda x: x.meta.update(lane_stop=f"refused {c.now()}: the train's fast-forward failed"),
                           "lane_merge", {"train": ids_in, "undone": True})
            raise c.PolicyError(f"fast-forward of {branch} to {tip[:9]} refused: {(ff.stderr or ff.stdout).strip()[:300]}")
        if stack is not None:
            stack.landed = True  # T-5934: from here a failure is a result, never a reason to rerun the lanes
        lanes.log_landed(p, ",".join(ids_in), base, tip)  # T-4805: only now it landed; ship and release read it to skip these
        maps =[(i, kept_maps[i]) for i in ids_in if i in kept_maps]  # T-4375: only the lanes that landed this way
        map_task = _map_follow_up(p, maps) if maps else ""
        unions = [(i, kept_maps[i + UNION_KEY]) for i in ids_in if i + UNION_KEY in kept_maps]  # T-5824
        if unions:
            c.log_event(p, "test_union", data={"lanes": {i: fs for i, fs in unions}})
        # T-5444: verified behind. T-5365 review: an empty claim is present, not absent: it still owes the verify
        claims = [r["affected"] for r in green if "affected" in r]
        part = claims[0] if claims else (live and "live")
        if claims or part:  # T-3544: the full suite the gate skipped verifies each landed merge in the background, newest first
            for i, (b, sha) in enumerate(merged):  # T-4718: a caller that ships next starts the verify after the ship asked
                pm_record(p, sha, b.id, main, spawn=not defer_verify and i == len(merged) - 1)
        tree = _git(main, "rev-parse", f"{tip}^{{tree}}").stdout.strip()
        ct = c.code_tree(main, tree)
        if not live:  # T-5444: a live train ran no gate; its merges' verify is the behind suite's record
            c.log_event(p, "check_run", data={"tree": tree[:12], "code_tree": ct, "env": c.env_id(), "train": ids_in,
                                              "results": green})
        if suite and last.get(suite):  # T-3809: each covered criterion's evidence is this gate's pass, on the tree that landed
            notes += _record_covered(p, merged, cov, last[suite], tree[:12])
        t3 = time.monotonic()
        # T-3809: the criteria stage on its own: the lanes' criteria seconds spread over the lanes run at once, no more
        # than the fan took; the probes' minutes are what is left of it
        ran_c = [x for x in infos.values() if "s" in x]
        crit = min(t1 - t0, sum(x["s"] for x in ran_c) / max(1, min(jobs, len(ran_c))))
        # "covered K of M" counts every lane the criteria stage checked, those later left out too: it says what the stage
        # skipped, not what the landed lanes' evidence took
        mins = {"probe": round(max(0.0, t1 - t0 - crit) / 60, 1), "criteria": round(crit / 60, 1),
                "covered": sum(len(x.get("covered") or ()) for x in ran_c), "criteria_total": sum(x.get("total", 0) for x in ran_c),
                "gate": round(max(0.0, t2 - t1 - confirm_s[0]) / 60, 1),
                "confirm": round(confirm_s[0] / 60, 1), "land": round((t3 - t2) / 60, 1)}  # T-4676: gate + confirm = the gates
        return {"merged": ids_in, "left_out": left, "notes": notes, "kept": kept, "map_merged": maps,
                "test_merged": unions, "map_follow_up": map_task, "gate_runs": runs[0], "verify_owed": bool((claims or part) and defer_verify),
                "merged_at": merged_at,
                "map_moved": [(i, "; ".join(moved_maps[i])) for i in ids_in if moved_maps.get(i)],  # T-5381
                "reach_left": bool(unrun or unknown_reach),  # T-5365: the left-out lanes' reach (or its unknown one) is left to the post-merge verify
                "probes": probes[0], "tip": tip, "branch": branch, "affected": part, "minutes": mins, "phases": phases, "classes": {k: round(v, 1) for k, v in classwall.items()}, "probes_skipped": sum(
                    w.startswith(SKIPPED) for _, w in notes), "lanes_probed": len(rows)}
    finally:
        for folder in olds:  # T-4728: each one the train made (the first, and one rebuilt after a loss), nothing else
            _git(main, "worktree", "remove", "--force", folder)
            shutil.rmtree(folder, ignore_errors=True)
            c.scratch_release(folder)
        _git(main, "worktree", "prune")


def _map_follow_up(p, maps):
    """T-4375: one captured follow-up (source followup) for a train that merged lanes keeping both versions of a map line
    both sides rewrote (T-5472: only those), naming each lane and file: one of the two must go. One ledger
    event says what was merged. Returns the new task's id, '' when the capture failed (the landing never waits on it)."""
    from sampo import cli
    what = "; ".join(f"{i}: {', '.join(fs)}" for i, fs in maps)
    text = (f"Read the docs/map entries the train merged keeping both sides' lines ({what})\n\nThe lane train merged "
            "these lanes keeping both versions of a map line both sides rewrote (sampo.mapmerge, T-5472): read each "
            "merged entry and keep one.")
    made = ""
    try:
        with c.lock(p.dir, timeout=5):
            n = cli._create(p, cli._title(text), "CLEAN", "S", "captured", raw=text, source="followup", net=False)
            c.log_event(p, "capture", task=n.id, data={"source": "followup", "type": "CLEAN", "from": "map_union"})
            c.regen_views(p)
            made = n.id
    except Exception:  # noqa: BLE001 — a busy lock or a full disk costs the note, never the landed lanes
        pass
    c.log_event(p, "map_union", data={"lanes": {i: fs for i, fs in maps}, "followup": made})
    return made


SPEED_TRAINS = 5  # T-6168: a class or stage is judged against the median of the last five trains
SPEED_CLASS_RATIO, SPEED_CLASS_S = 1.5, 10.0  # a class: 50% over its median and 10 s over it (both)
SPEED_STAGE_RATIO = 2.0  # a stage: past twice its median


def _median(xs):
    s = sorted(xs)
    if not s:
        return None
    mid = len(s) // 2
    return s[mid] if len(s) % 2 else (s[mid - 1] + s[mid]) / 2


def speed_flags(classes, stages, history):
    """T-6168: the slowed classes and stages of this train, as (kind, name, seconds, median): a class past 50% and 10 s
    over its median, a stage past twice its median, both over the last five trains in `history` (dicts with classes and
    stages). A name no earlier train has is no slowdown."""
    recent = [h for h in (history or [])[-SPEED_TRAINS:] if isinstance(h, dict)]
    out = []
    for kind, now, key, ok in (("class", classes or {}, "classes", lambda cur, med: cur > med * SPEED_CLASS_RATIO
                                and cur - med >= SPEED_CLASS_S),
                               ("stage", stages or {}, "stages", lambda cur, med: cur > med * SPEED_STAGE_RATIO)):
        for name, cur in sorted(now.items()):
            med = _median([float(h[key][name]) for h in recent
                           if isinstance(h.get(key), dict) and isinstance(h[key].get(name), (int, float))])
            if med and ok(float(cur), med):
                out.append((kind, name, round(float(cur), 1), round(med, 1)))
    return out


LANE_STAGE_TRAINS = 20  # T-6168 review: a lane stage is judged against the median of the last twenty landed lanes


def lane_speed_flags(lane_stages, history):
    """T-6168 review: the lanes' own stages (LANE_OWN_STAGES: brief to launch and to return) past twice the median of that
    stage over the last twenty landed lanes in `history` (the land_train records' lanes_stages), as (kind, stage, seconds,
    median, lane) per flag. The merge-side stages and the train's own are not a lane's: speed_flags judges those."""
    from sampo import lanes
    seen = {}
    for h in history or ():
        ls = h.get("lanes_stages") if isinstance(h, dict) else None
        for st in (ls.values() if isinstance(ls, dict) else ()):
            for k in lanes.LANE_OWN_STAGES:
                if isinstance(st, dict) and isinstance(st.get(k), (int, float)) and not isinstance(st.get(k), bool):
                    seen.setdefault(k, []).append(float(st[k]))
    out = []
    for lane, st in sorted((lane_stages or {}).items()):
        for k in lanes.LANE_OWN_STAGES:  # T-6168 review: the merge-side stages hold the train's wait, the train's stages judge it
            cur = st.get(k) if isinstance(st, dict) else None
            med = _median(seen.get(k, [])[-LANE_STAGE_TRAINS:])
            if isinstance(cur, (int, float)) and not isinstance(cur, bool) and med and float(cur) > med * SPEED_STAGE_RATIO:
                out.append(("lane", k, round(float(cur), 1), round(med, 1), lane))
    return out


def file_speed_tasks(p, flags, lane):
    """T-6168: one discovered task a day per slowed class or stage (a ledger speed_task event holds the day and the key),
    naming the lane whose train slowed it. Returns the ids made; a busy lock or a full disk costs the task, never a land."""
    from sampo import cli
    if not flags:
        return []
    day = time.strftime("%Y-%m-%d")
    try:
        seen = {(e.get("data") or {}).get("key") for e in c.ledger_tail(p, 500, ["speed_task"])
                if (e.get("data") or {}).get("day") == day}
    except Exception:  # noqa: BLE001
        seen = set()
    made = []
    for flag in flags:
        kind, name, cur, med = flag[:4]
        lane_of = flag[4] if len(flag) > 4 else lane  # T-6168 review: a lane stage names the lane that ran it
        key = f"{kind}:{name}"
        if key in seen:
            continue
        title = f"Slowed {kind} {name}: {cur} s in a train, its median over the last trains {med} s"
        text = (f"{title}\n\nThe lane train that ran {c.fit(lane_of, 200)} took {cur} s on {kind} {name}, past 50% and 10 s "
                f"over its median of {med} s (a class) or past twice it (a stage). Find the change that made it slower: "
                "its NUMBERS line says what it costs, and the record's land_train event has each train's classes and stages.")
        try:
            with c.lock(p.dir, timeout=5):
                n = cli._create(p, title, "FIX", "S", "captured", raw=text, source="discovered", net=False)
                c.log_event(p, "speed_task", task=n.id, data={"key": key, "day": day, "lane": c.fit(lane_of, 200),
                                                              "source": "discovered"})
                c.regen_views(p)
            made.append(n.id)
            seen.add(key)
        except Exception:  # noqa: BLE001 — a busy lock or a full disk costs the task, never the train's verdict
            continue
    return made


def _base_red_capture(p, classes, base):
    """T-4700: one captured FIX (source discovered) for test classes red on the bare base a train found at the moment a
    lane would be left out for them (a test that turned red with time: outputs ageing, a date rolling over), unless one
    with that title is open. Returns the task's id, '' when none was made (the train never waits on it)."""
    title = f"Base test red on its own: {c.joinmore(sorted(classes), 4)} (red on the bare base)"
    text = (f"{title}\n\nA lane train ran {c.joinmore(sorted(classes), 8)} alone on the bare base {base[:9]} when a lane was to "
            "be left out for it, and it failed there: no lane broke it, so none was left out for it. Find why the base "
            "turns red with time (the machine's old outputs, a date) and make the test hold on any day.")
    tid, made = capture_fix(p, title, text, "train_base_red")
    return tid if made else ""


def capture_fix(p, title, text, origin):
    """One captured FIX (source discovered) titled `title`, unless an open task already carries that title: (its id, True)
    when made, (the open one's id, False) when one was there, ('', False) when none could be made. `origin` is the
    capture's ledger 'from'. Shared by the train's base-red capture (T-4700) and the hand closer's (T-6187)."""
    from sampo import cli
    try:
        with c.lock(p.dir, timeout=5):
            have = next((b.id for b in c.load_briefs(p) if b.status not in c.CLOSED and b.title == title), "")
            if have:
                return have, False
            n = cli._create(p, title, "FIX", "S", "captured", raw=text, source="discovered", net=False)
            c.log_event(p, "capture", task=n.id, data={"source": "discovered", "type": "FIX", "from": origin})
            c.regen_views(p)
            return n.id, True
    except Exception:  # noqa: BLE001 — a busy lock or a full disk costs the capture, never the caller's verdict
        return "", False


def _fast_forward(main, tip):
    """T-4007: (git merge --ff-only tip in the main checkout, a note or ''). git refuses to overwrite an uncommitted
    change to a file the train merged, and that threw a green train away; so those files are stashed first and put back
    after. One that no longer applies stays a named stash with the landed files in place: never conflict markers in the
    checkout the Ward runs from (the JARVIS box's outage, 2026-11-08)."""
    st = _git(main, "status", "--porcelain", "-z", "-uall", "--no-renames").stdout
    merged = set(_git(main, "diff", "--name-only", "-z", "HEAD", tip).stdout.split("\0"))
    dirty = sorted({e[3:] for e in st.split("\0") if len(e) > 3} & merged)
    tag = f"sampo train {time.strftime('%Y-%m-%d %H:%M:%S')} ({os.getpid()}): local changes to files it merged"
    if not dirty or _git(main, "stash", "push", "-q", "-u", "-m", tag, "--", *dirty).returncode:
        return _git(main, "merge", "-q", "--ff-only", tip), ""  # nothing to set aside, or git's own refusal stands
    ff = _git(main, "merge", "-q", "--ff-only", tip)
    # every worktree and session shares the stash stack: ours by its tag, never whatever stash@{0} is by now
    ours = lambda: next((r for r, _, s in (x.partition(" ") for x in _git(  # noqa: E731
        main, "stash", "list", "--format=%gd %gs").stdout.splitlines()) if s.endswith(tag)), "")
    if (ref := ours()) and not _git(main, "stash", "apply", "-q", ref).returncode:
        _git(main, "stash", "drop", "-q", ours() or ref)
        return ff, f"set aside and put back local changes to {c.joinmore(dirty, 4, ', ')}"
    known = set(_git(main, "ls-tree", "-r", "-z", "--name-only", "HEAD", "--", *dirty).stdout.split("\0"))
    _git(main, "reset", "-q", "--", *dirty)  # the apply's unmerged entries
    if known & set(dirty):
        _git(main, "checkout", "HEAD", "--", *sorted(known & set(dirty)))
    for f in set(dirty) - known:  # gone at the tip: the stash holds its local version
        with contextlib.suppress(OSError):
            os.remove(os.path.join(main, f))
    return ff, (f"local changes to {c.joinmore(dirty, 4, ', ')} no longer apply over the train: kept as stash "
                f"'{tag}' (git stash list)")


def _ids(args):
    """The ids a train was named: the first positional and every one after it (T-4833: `train T-1 T-2` read only T-1
    and landed it alone, naming no other), each split on commas too (T-1,T-2)."""
    words = [args.id or ""] + list(getattr(args, "more", None) or [])
    return [x for w in words for x in w.replace(",", " ").split() if x]


def cmd(p, args, main, close=False):
    """sampo lane train IDS; `close` (T-4596: the multi-id sampo lane merge) also closes each task it landed, through
    close_landed: the train's gate pass serves every close, so the merge costs no gate run beyond the train's."""
    ids = _ids(args)
    owed = [False]
    try:  # T-4718: the verify starts after the ship below (or at the end); a train that raises leaves records: it starts too
        got = train(p, main, ids, defer_verify=True)
        owed[0] = bool(got.get("verify_owed"))
        return _cmd_report(p, args, main, close, got, owed)
    finally:
        start_verify(p, main, owed)


def _move_lines(got):
    """T-5381: the report's line for each landed lane whose map entries the train moved to keep a map file under its cap."""
    return [f"  moved {i}: {what}" for i, what in got.get("map_moved") or []]


def _cmd_report(p, args, main, close, got, owed):
    from sampo import cli
    lines = [f"Train: {len(got['merged'])} lane(s) landed on {got['branch']} ({got['tip'][:9]}) in "
             f"{got['gate_runs']} gate run(s)" + (f" and {got['probes']} probe(s) of only the failing tests"
                                                  if got["probes"] else "") + f": {', '.join(got['merged'])}"]
    lines += [f"  left out {i}: {w}" for i, w in got["left_out"]] + [f"  note {i}: {w}" for i, w in got["notes"]]
    lines += [f"  merged {i} keeping both sides' lines in {', '.join(fs)} (both rewrote one map line)"
              for i, fs in got.get("map_merged") or []]  # T-4375
    lines += [f"  merged {i} keeping both sides' added lines in {', '.join(fs)} (both only added lines at one spot)"
              for i, fs in got.get("test_merged") or []]  # T-5824
    lines += _move_lines(got)
    if got.get("map_follow_up"):
        lines.append(f"  follow-up {got['map_follow_up']}: read the merged map entries (a line both sides rewrote is "
                     "kept twice)")
    m = got["minutes"]  # T-3596: where the time went; the serial closes after the train are not in it
    lines.append(f"Minutes: probe {m['probe']}, criteria {m.get('criteria', 0.0)} min, covered {m.get('covered', 0)} of "
                 f"{m.get('criteria_total', 0)}, gate {m['gate']}, confirm {m.get('confirm', 0.0)}, land {m['land']}; "
                 f"{got['probes_skipped']} of {got['lanes_probed']} probe(s) skipped (a held green run)"
                 + ("; the confirm reran the red names only: the left-out lanes' reach is left to the post-merge verify, "
                    "which reverts a merge it finds red" if got.get("reach_left") else ""))  # T-5365
    if got["affected"]:
        lines.append(f"The test gate ran {len(got['affected'])} affected test module(s), not the full suite "
                     "(FOREMAN_FULL_GATE=1 runs it); the full suite verifies the landed merges in the background.")
    lines.append("sampo check now reuses this pass while only CHANGELOG.md and the sync mirror change.")
    if close and got["merged"]:  # T-4596: what it landed closes through the same close a land makes
        try:
            with c.lock(os.path.join(p.dir, "land"), timeout=1):  # a running land closes them itself
                done, left = close_landed(p, main, got["merged"], who="sampo lane merge")
        except c.LockTimeout:
            done, left = [], []
            lines.append("A sampo lane land is running: it closes the lanes this merge landed.")
        got["closed"], got["hand"] = [t for t, _ in done], left
        lines += [f"  closed {t}: {c.fit(c.plain(x), 160)}" for t, x in done]
        lines += _hand_close_lines(left)  # T-5516: grouped by reason, then the per-lane lines
    try:
        sh = _ship(p, False, main) if got["merged"] else None  # T-3849: a train by hand ships too, on a grant already given
    finally:
        start_verify(p, main, owed)  # T-4718: in line, so the ship has ended: the verify's suite runs take the slots after
    if sh:
        got["ship"] = sh[1]
        lines.append(f"Ship ({sh[0]}'s grant): {c.fit(c.plain(sh[1]), REFUSAL_LINE)}")
    return cli.out(args, got, "\n".join(lines))


# ---------------------------------------------------------------- sampo lane land (T-3500)

LAND_AUDIT = ("sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train "
              "merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the "
              "merged tree")


# ---------------------------------------------------------------- the land lock, held first (T-5733)

LAND_HANDOFF_ENV = "FOREMAN_LAND_HANDOFF"  # a restart's exec hands the land lock on by the descriptor this variable names
# T-7189: not SAMPO_*: core.mirror_env runs at import and moves every SAMPO_* name to FOREMAN_* and drops the SAMPO_ one, so
# the exec'd land read no handoff and refused itself ("a land is already running") while its parent's lock was inherited
_LAND = {}  # this process's land lock while it holds one: the descriptor, the c._HELD key, the regen requests it defers


def _land_busy(takes):
    return c.PolicyError(f"a land is already running: another sampo lane land is running; it {takes}")


def _hold_land(p, fd):
    key = (threading.get_ident(), os.path.realpath(p.dir))  # the key regen_views looks up (T-5733 review)
    prior = c._HELD.get(key)  # a block of this thread that holds the project lock already: put back at the release
    pending = c._HELD[key] = []  # the views a block asks for while held wait here, as c.lock defers them
    _LAND.update(fd=fd, key=key, pending=pending, prior=prior)


def _take_land_lock(p):
    """T-5733: the project's land lock (the flock on land/.lock that c.lock takes) on a descriptor of its own, never
    waited for: LockTimeout while another open holds it, this process's own included."""
    directory = os.path.join(p.dir, "land")
    os.makedirs(directory, exist_ok=True)
    # O_NOFOLLOW: a symlink planted at land/.lock is refused, never opened, truncated or written through (T-5733 review)
    fd = os.open(os.path.join(directory, ".lock"), os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        who, held = c._lock_holder(fd)
        os.close(fd)
        e = c.LockTimeout(f"lock busy: {directory}{who}")
        e.held = held
        raise e from None
    os.ftruncate(fd, 0)  # who holds it, for a timeout elsewhere (the line c.lock writes)
    os.pwrite(fd, f"{os.getpid()} {time.time():.1f} sampo lane land".encode("utf-8"), 0)
    _hold_land(p, fd)
    return fd


def _adopt_land_handoff(p):
    """T-5733: a restart's exec keeps the land lock: the new process adopts the descriptor LAND_HANDOFF_ENV names when it
    is the lock file's own open (same device and inode) and can take the flock: the inherited descriptor already holds it,
    and another process's hold refuses it here, so no descriptor is adopted while another land runs. The variable is
    removed either way, and the descriptor stops being inheritable, so no child of the land holds the lock."""
    raw = os.environ.pop(LAND_HANDOFF_ENV, None)
    if raw is None:
        return False
    try:
        fd = int(raw)
        mine, got = os.stat(os.path.join(p.dir, "land", ".lock")), os.fstat(fd)
    except (ValueError, OverflowError, OSError):  # T-7189: an fd past C int is refused here, not raised
        return False
    if (got.st_dev, got.st_ino) != (mine.st_dev, mine.st_ino):
        return False
    try:  # the descriptor must hold the flock: a fresh open of the file holds nothing, and another hold refuses it here
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return False
    os.set_inheritable(fd, False)
    _hold_land(p, fd)
    return True


def _drop_land():
    """Releases this process's land lock: the descriptor closes, and the views a block asked for while held are built."""
    held = dict(_LAND)
    _LAND.clear()
    if not held:
        return
    if held["prior"] is None:
        c._HELD.pop(held["key"], None)
    else:  # a c.lock block of this thread still holds the project: its own entry comes back, so its exit finds it
        c._HELD[held["key"]] = held["prior"]
    os.close(held["fd"])  # closing the descriptor releases the flock
    if held["pending"]:
        c.regen_views(held["pending"][0], mirror=False)


def _build_views_before_exec():
    """T-5733: an exec replaces this process and no _drop_land runs after it: the views a block deferred while the land
    lock was held are built here, with the lock still held (its descriptor goes through the exec, so there is no window)."""
    if not _LAND or not _LAND["pending"]:
        return
    p = _LAND["pending"][0]
    _LAND["pending"].clear()
    c._HELD.pop(_LAND["key"], None)  # the lock's views are no longer deferred: this block builds them now
    c.regen_views(p, mirror=False)


@contextlib.contextmanager
def _land_lock(p, takes="lands these lanes too"):
    """T-5733: the land lock, held for the block and taken before any work of a land. A lock this process already holds
    (cmd_land through land, land through its close sweep) is joined, not taken twice; another process's hold raises
    PolicyError at once, so a second land exits before it touches a lane."""
    if _LAND or _adopt_land_handoff(p):
        yield
        return
    try:
        _take_land_lock(p)
    except c.LockTimeout:
        raise _land_busy(takes) from None
    try:
        yield
    finally:
        _drop_land()


def landing(p):
    """T-3500: True while a sampo lane land holds its lock (the drive then names no merge)."""
    try:
        with c.lock(os.path.join(p.dir, "land"), timeout=0):
            return False
    except c.LockTimeout:
        return True


def keeping(p):
    """T-6801 review: True while a sampo lane land --keep runs (it holds its own lock for its whole life, waiting or not:
    the land lock is free while it waits, so landing() cannot see it)."""
    try:
        with c.lock(os.path.join(p.dir, "land-keep"), timeout=0):
            return False
    except c.LockTimeout:
        return True


def train_live(p):
    """T-4692: True while a train of this project runs: it holds the train's own lock (a whole run, the kernel drops it with
    the process, so a dead train leaves nothing behind) and the holder is not a hand close's trunk commit (the close's
    marker names a live pid: _closing). Read from the lock, never from a process name."""
    try:
        with train_lock(p, timeout=0):
            return False
    except c.LockTimeout:
        return not _closing(p)
    except OSError:
        return False


def held_by_active(p, main, ids=None, briefs=None):
    """T-4692: why a task active in the main checkout holds the land, or '' when it does not. The land closes each lane's
    task by its id, so an unrelated focus holds nothing; what it holds is uncommitted work in the files the land writes
    there: a lane's changed files (the fast-forward would overwrite them) and the changelog every close adds a line to.
    Those are named. The focused task being one of the lanes itself holds too (its close is its own). `ids` are the
    lanes to land (default: the finished ones waiting on a merge). 2026-11-14 (T-4681): a focus made during a land left
    two lanes for hand closes; the blanket hold had made every focus a lost lane or a refusal."""
    from sampo import lanes
    busy = c.active_brief_fast(p)
    if not busy:
        return ""
    head = f"{busy.id} is active in the main checkout"
    tail = f"finish {busy.id} (or sampo task set {busy.id} status=planned), then land"
    try:
        briefs = briefs if briefs is not None else c.load_briefs(p)
        ids = list(ids) if ids is not None else lanes.awaiting_merge(p, briefs)
        if busy.id in ids:
            return f"{head} and is one of the lanes to land: {tail}"
        by = {b.id: b for b in briefs}
        watch = {"CHANGELOG.md"}
        for i in ids:
            b = by.get(i)
            tip = (b.meta.get("lane_branch") or f"foreman/{i}") if b else ""
            if tip:
                watch |= {f for f in _git(main, "diff", "--name-only", "-z", f"HEAD...{tip}").stdout.split("\0") if f}
        st = _git(main, "status", "--porcelain", "-z", "-uall", "--no-renames").stdout
        hit = sorted({e[3:] for e in st.split("\0") if len(e) > 3} & watch)
    except Exception:  # noqa: BLE001 — what can't be read can't be shown clear: the old hold stands
        return f"{head}, where sampo lane land closes each lane's task: {tail}"
    return (f"{head} with uncommitted changes to {c.joinmore(hit, 4, ', ')}, which the land writes: {tail}"
            if hit else "")


def _sampo(argv, env=None, timeout=None):
    """(exit code, stdout, stderr) of one sampo verb, the checks its command line runs, in a fresh process: a land
    outlives the trains it merges, so its own code would judge their verbs and docs as unknown (T-3970). `timeout`
    (T-5985): seconds before the verb is ended, rc 124 and a line saying so, never a hang on the land's own thread."""
    try:
        r = subprocess.run([sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), *argv], capture_output=True,
                           text=True, env=env, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, "", f"timed out: `sampo {' '.join(argv[:2])}` was ended after {timeout:g}s"  # not a list: the verb's name
    return r.returncode, r.stdout, r.stderr


SHIP_TERM_GRACE_S = 30  # T-6097: a ship at its phase cap gets SIGTERM and this long to keep what its suite left, then SIGKILL
REFUSAL_ROOM = 600  # T-5046: the width of a ship's refusal (release._full_refusal fits its clauses to it)
REFUSAL_LINE = REFUSAL_ROOM + 100  # and of the line that carries it wherever it is kept or shown: room for "refused: " and a "; failing …" tail
SHIPPED_AT = re.compile(r"\bmain at ([0-9a-f]{40})\b")  # release.ship's closing line: the commit it pushed
# T-5058: release._ship_gate's line when a running ship already carries every commit: that ship pushes them and spends
# the grant itself, so a land's last ship that printed it never spends it (twice on 2026-11-19 a land's last ship did,
# and the hand ship it named was refused at its push after its tests)
COVERED = re.compile(r"^nothing to ship here: .* already carries every commit", re.M)


def _grant_of(p):
    """The task holding a publish grant, or None. T-5938: with none, and `sampo ship auto on` holding, the project's standing
    grant (id c.STANDING_SHIP, no "allow" in its meta: nothing for a spend to clear): the land ships after every train that
    merged, and the grant stays. A task's own grant wins and is spent as before. T-5378: none read from a moved state."""
    own = next((b for b in c.load_briefs(p) if "publish" in c.consent_allow(b)), None)
    if own or not c.standing_ship(p):
        return own
    return types.SimpleNamespace(id=c.STANDING_SHIP, meta={"standing": True})


def _give_back(p, tid):
    """The grant a ship spent, held again for the land's next ship (a Log line says so); True when it was re-added."""
    if tid == c.STANDING_SHIP:  # T-5938: never spent, so nothing to give back
        return False
    with c.lock(p.dir):
        b = c.find_brief(p, tid)
        # T-5378: the raw key, deliberately: this only restores a grant a ship spent, and adding one here grants nothing
        # (every reader of a grant asks consent_allow); it must see the key as written, or it would add a second copy
        if b is None or "publish" in (b.meta.get("allow") or []):
            return False
        b.meta["allow"] = [*(b.meta.get("allow") or []), "publish"]
        b.append_log("publish grant kept for the land's next train (spent at its last ship)")
        c.save_brief(p, b)
    return True


def _ship_end(p, tid, head, rc, out, t0, t1):
    """T-4239: the record of one finished ship, as a ledger event (ship_done: head it read, sha it pushed, seconds, exit,
    the failing tests a red run names from its own output) and the line a land or sampo status tells. (line, data)."""
    sha = (SHIPPED_AT.findall(out) or [head])[-1]
    from sampo import release
    red = _failed(out) if rc and release.SLOTS_CUT not in out else []  # T-4718: a wait for slots names no failing test; T-4889: nor a cut
    # T-7502: every red class, uncapped (`red` keeps 20 tests): the next ship on a red trunk runs these first
    classes = sorted({*_LISTED.findall(out), *red}) if rc else []  # _failed's names are already the classes
    lines = out.splitlines()
    mine = [i for i, ln in enumerate(lines) if ln.startswith(("fm: ", "sampo: "))]  # T-4739: the refusal, not the run's start
    why = _why("\n".join(lines[mine[-1]:]) if mine else out, REFUSAL_ROOM)  # T-5046: a full refusal names its failing tests, then the path
    line = ((out.strip().splitlines() or ["shipped"])[-1] if not rc else
            "refused: " + why + (f"; failing {c.joinmore(red, 8)}" if red and not any(k in why for k in red) else ""))
    data = {"head": head, "sha": sha, "seconds": round(t1 - t0, 1), "exit": rc, "start": round(t0, 1),
            "end": round(t1, 1), "red": red[:20], "classes": classes,
            "outcome": "exception" if rc else "ok", "why": why if rc else ""}  # T-6180: a refusal's reason, counted by repeat_check
    try:
        c.log_event(p, "ship_done", task=tid, data=data)
        if rc:
            c.repeat_check(p, "ship")
        c.write_atomic(os.path.join(p.dir, "ship-last.json"), json.dumps({**data, "grant": tid, "seen": False,
                                                                           "line": c.fit(c.plain(line), REFUSAL_LINE)}))
    except Exception:  # noqa: BLE001 — a record that can't be written never undoes a ship
        pass
    return line, data


def _ship_log(p, text):
    """T-4739: `text` appended to the project's ship.log, where the detached ship writes its own output: a ship run in line
    (a train by hand, a land where nothing may run in the background) leaves the same block, so the newest ship is always
    the log's last. A log that can't be written never undoes a ship."""
    try:
        with open(os.path.join(p.dir, "ship.log"), "a", encoding="utf-8", errors="replace") as f:
            f.write(text)
    except OSError:
        pass


def _ship(p, keep, main=None):
    """T-3849: sampo ship on a publish grant someone already gave (never granted here): (grant id, one line) or None.
    keep=True (between a land's trains) gives a spent grant back with a Log line so the next train ships too; keep=False
    (the land's or a train's last ship) leaves it spent, spending it when nothing was left to push. A refusal is a
    line, never an error: it never stops the land. T-4239: in line, for a hand train and where nothing may run in the
    background; a land starts _ship_request's detached ship instead. `main`: the head is read once and the ship
    tests and pushes that snapshot."""
    from sampo import release
    grant = _grant_of(p)
    if not grant:
        return None
    _ship_reap(p)  # T-5938: a dead ship's marker is cleared with a line, then nothing waits on it
    running = _ship_alive(p)
    if running:  # review: never beside a detached ship (two pushes of one grant, a spent grant given back): join it, bounded
        secs = _land_ship_wait()  # T-6887: the land's own bound (default 0: not waited for), never the old 1800 s
        waiting = f"waiting up to {secs:g}s for it" if secs > 0 else "not waiting (FOREMAN_LAND_SHIP_WAIT_S unset or 0)"
        print(f"sampo lane land: a ship is running (pid {running['pid']}); {waiting}", file=sys.stderr, flush=True)
        if not _ship_wait(p, secs):
            return grant.id, f"a ship is already running (pid {running['pid']}): not shipping beside it"
        grant = _grant_of(p)  # the ship that ended may have spent it
        if not grant:
            return None
    print(f"sampo lane land: shipping on {grant.id}'s publish grant", file=sys.stderr, flush=True)
    head, t0 = (c._git(main, "rev-parse", "HEAD", timeout=10).strip() if main else ""), time.time()
    _ship_log(p, f"{_hms()} ship of {head[:9]} on {grant.id}'s publish grant (in line, from the land)\n")  # T-4739
    try:
        env = _ship_env(grant.id, head)  # T-4289: its gate's tests take no test override; T-5938: the marker, standing alone
        # T-5985: bounded by a ship's whole life (release.ship_life: every phase at its own bound, its wait too: this
        # ship may wait on a claim first), so a ship that hangs ends and the land goes on
        rc, out, err = _sampo(["ship", "--task", grant.id],  # T-4289: its gate's tests never take a test override
                              env=env, timeout=release.ship_life())
    except Exception as e:  # noqa: BLE001 — a failed ship is said, never stops the land
        rc, out, err = 1, "", f"{type(e).__name__}: {e}"
    line = (out.strip().splitlines() or ["shipped"])[-1] if not rc else "refused: " + _why(err or out, REFUSAL_ROOM)
    _, data = _ship_end(p, grant.id, head, rc, out + err, t0, time.time())
    if rc and data["red"] and not any(k in line for k in data["red"]):  # T-4739: the summary carries the classes
        line += f"; failing {c.joinmore(data['red'], 8)}"
    shown = (out + err).splitlines()[-5000:]
    _ship_log(p, "".join(ln + "\n" for ln in shown) + f"{_hms()} {c.fit(c.plain(line), REFUSAL_LINE)}\n")
    if rc:
        return grant.id, line
    if keep:  # review: only this ship's own push (its own "main at" line) spent it; else someone else's spend stands
        if SHIPPED_AT.search(out):
            _give_back(p, grant.id)
    elif COVERED.search(out):  # T-5058: the running ship it named carries these commits and spends the grant itself
        pass
    elif "publish" in c.consent_allow(c.find_brief(p, grant.id) or grant):  # nothing was left to push (T-5378: none read from a moved state)
        release._spend(p, grant.id, "sampo lane land")
    return grant.id, line


# ---------------------------------------------------------------- the land's ship, detached (T-4239)

def _ship_marker(p):
    """The file holding the running ship's pid and start time: its presence with a live pid is "a ship is running"."""
    return os.path.join(p.dir, "ship", "marker.json")


def _ticks(pid):
    """A process's start time in clock ticks (field 22 of /proc/PID/stat), the id a reused pid can't share; 0 when it
    isn't running or is a zombie. T-4633: a host with no /proc (macOS) gets the start time in epoch seconds from ps,
    which every liveness check here read as 'not running' (0) before."""
    return c.proc_ticks(pid)  # T-5985: one reading, in core, for the markers core and lanes read too


def _read_marker(p):
    try:
        with open(_ship_marker(p)) as f:
            m = json.load(f)
        return m if isinstance(m, dict) else None
    except (OSError, ValueError):
        return None


def _ship_alive(p):
    """The running ship's marker (pid, ticks, started, want, ship_head, again, final, log), or None: no marker, or its
    pid is gone, a zombie, or another process now (a dead ship's marker never blocks the next)."""
    m = _read_marker(p)
    if not m or not isinstance(m.get("pid"), int):
        return None
    return m if c.same_process(m["pid"], m.get("ticks") or 0) else None  # no ticks recorded: the pid answering


def _gone_line(pid, grant, started, what):
    """T-5938: the ship.log line for a ship that ended with no line of its own (SIGKILL, a machine restart): who, when it
    started, and that nothing waits on it. `what` names how it is known to have ended."""
    at = time.strftime("%H:%M:%S", time.localtime(float(started))) if isinstance(started, (int, float)) else "?"
    pid, grant = (c.fit(c.plain(str(x)), 40) for x in (pid, grant or "a"))  # the marker is a file: bounded, one line
    return (f"{_hms()} ship pid {pid} (on {grant}'s grant, started {at}) is {what}: it wrote no end line; "
            f"its record is cleared and the next ship goes ahead\n")


def _ship_reap(p):
    """T-5938: a ship's marker whose process is gone (killed, or the machine restarted) is cleared with a line in ship.log
    and a ship-last record (so sampo status says how it ended): the marker, or None when no ship is gone. A dead ship never
    blocked the next (_ship_alive reads it as no ship); until now it left no trace, and a land's wait on it read as a hang."""
    if _ship_alive(p) or not _read_marker(p):  # a cheap look first: the common case takes no lock
        return None
    path = _ship_marker(p)
    with c.lock(os.path.dirname(path), timeout=30):
        m = _read_marker(p)
        if not m or _ship_alive(p):
            return None
        with contextlib.suppress(OSError):
            os.remove(path)
    now = time.time()
    started = m.get("started") if isinstance(m.get("started"), (int, float)) else now
    line = _gone_line(m.get("pid"), m.get("grant"), started, "gone")
    _ship_log(p, line)
    with contextlib.suppress(Exception):  # a record that can't be written never stops the ship that goes ahead
        data = {"head": str(m.get("ship_head") or m.get("want") or ""), "sha": "", "seconds": round(now - started, 1),
                "exit": 137, "start": round(started, 1), "end": round(now, 1), "red": [], "grant": m.get("grant") or "",
                "seen": False, "line": c.fit(c.plain(line.split(" ", 1)[1].strip()), REFUSAL_LINE)}
        c.write_atomic(os.path.join(p.dir, "ship-last.json"), json.dumps(data))
    return m


def ship_last(p):
    """The record of the newest finished land ship (head, sha, seconds, exit, end, line, seen), or None."""
    try:
        with open(os.path.join(p.dir, "ship-last.json")) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _ship_request(p, main, final):
    """T-4239: a land asks for a ship of the head it just landed, never waiting for it. A running ship (its marker holds a
    live pid) is told to go again when it is done (N requests during one ship cost one more ship); else, with a publish
    grant held, one detached niced `sampo ship` starts on its own tree. `final`: no train follows this request, so the
    grant is spent at the last ship (the newest request decides). ("started"|"joined"|"failed", detail) or None (no
    grant, nothing started)."""
    head = c._git(main, "rev-parse", "HEAD", timeout=10).strip()
    path = _ship_marker(p)
    me = {"land_pid": os.getpid(), "land_ticks": _ticks(os.getpid())}  # the newest asker: the ship gives the grant back only while it lives
    _ship_reap(p)  # T-5938: a ship that died with no line leaves one (before the lock: the reap takes it)
    with c.lock(os.path.dirname(path), timeout=30):
        m = _ship_alive(p)
        if m:  # no grant check: the running ship spent it, and gives it back when it ends
            m.update(want=head, again=head != m.get("ship_head"), final=final, **me)
            c.write_atomic(path, json.dumps(m))
            return "joined", m
        with contextlib.suppress(OSError):  # a dead ship's marker
            os.remove(path)
        grant = _grant_of(p)
        if not grant:
            return None
        log = os.path.join(p.dir, "ship.log")
        lib = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        env = dict(os.environ, PYTHONPATH=lib + os.pathsep + os.environ.get("PYTHONPATH", ""))
        arg = json.dumps({"ship": {"project": [p.slug, p.root, p.dir, p.lane], "main": main, "grant": grant.id}})
        try:
            with open(log, "a", encoding="utf-8") as out:
                proc = subprocess.Popen(c.nice_argv(c.module_argv("sampo.train", arg)), cwd=main, env=env,
                                        stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                                        start_new_session=True)
        except OSError as e:
            return "failed", f"{type(e).__name__}: {e}"
        c.reap_later(proc)  # no zombie while this land lives (T-8705)
        m = {"pid": proc.pid, "ticks": _ticks(proc.pid), "started": round(time.time(), 1), "want": head,
             "ship_head": "", "again": False, "final": final, "grant": grant.id, "log": log, **me}
        c.write_atomic(path, json.dumps(m))
        return "started", m


def _hms():
    return time.strftime("%H:%M:%S")


def _ship_env(grant, head=""):
    """The environment of one `sampo ship --task GRANT`, the land's own (detached and in line): the snapshot it pins
    (FOREMAN_SHIP_AT), no test override (T-4289), and T-5938: the marker that says the land runs it, for the standing
    grant alone. The marker does not come through from the land's own environment (core.LAND_SHIP_ENV, the FOREMAN_ name
    core.mirror_env gives any SAMPO_ spelling at import): a task's grant gets none, the standing grant gets the one."""
    env = dict(os.environ, FOREMAN_SHIP_AT=head) if head else dict(os.environ)
    for k in c.LAND_SHIP_ENV_NAMES:  # T-9318: both spellings, so a task's grant's ship carries neither
        env.pop(k, None)
    env.pop("FOREMAN_DRIVE_TASK", None)  # T-8319 review: a skip hint the ship never needs; with a lane task's name it made caller_is_lane refuse the land's own ship
    if grant == c.STANDING_SHIP:  # only the land's own ship may name the standing grant; the marker says so
        env[c.LAND_SHIP_ENV] = "land"
    return c.scrubbed_env(env)


def _phase_named(path, caps):
    """T-5985: the phase a ship's phase file names last (a complete line, one of release.PHASES that `caps` bounds), or
    None: no file, an empty one, a partly written line or only names that are no phase ("ship" is the land's own label for
    the time before a phase is named, never a name a ship may give: it is skipped, it never restarts a clock). Only the
    file's tail is read: the ship appends a
    word per phase. The land's loop must never stall on it: the path is opened read-only, never through a link, never
    waiting for a writer (a FIFO), and only a regular file is read, at most 256 bytes (never an endless /dev/zero)."""
    from sampo import release
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    except OSError:
        return None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            return None
        os.lseek(fd, max(0, st.st_size - 256), os.SEEK_SET)
        tail = os.read(fd, 256)
    except OSError:
        return None
    finally:
        os.close(fd)
    lines = tail.decode("utf-8", errors="replace").split("\n")[:-1]  # the last piece has no newline yet
    for ln in reversed(lines):  # a line that is no phase ("ship", noise) is skipped: the last name that is one stands
        if ln in release.PHASES and ln in caps:
            return ln
    return None


def _ship_run(main, grant, head, argv=None):
    """(exit code, output) of one `sampo ship --task GRANT` pinned to `head` (SAMPO_SHIP_AT: it tests and pushes that
    snapshot), every output line stamped into this process's own log; ended after SAMPO_SHIP_TIMEOUT_S (7200).
    T-5985: that cap is the suite's own run, not the ship's whole life: the ship names each phase it enters in a file of
    its own (release._phase; never in its output, which a suite could forge) and each phase has its own bound that starts
    with it (release.ship_caps: a wait for an earlier ship, the self-gate's hook bench, the suite); a ship that names no
    phase (an older one, a probe) is bound by the cap from its start, as before. A ship ended for time says which phase
    ran out. The phase file is the child's alone: the land only reads it.
    Review: the output goes to a file, never a pipe: a process that left the group and holds a pipe's write end keeps
    the read loop waiting for an EOF that never comes (T-2255), so the cap would never fire. The deadline is
    wait(timeout) then a group kill; whoever still holds the file writes into an unlinked file."""
    from sampo import release
    env = _ship_env(grant, head)
    limit = float(os.environ.get("FOREMAN_SHIP_TIMEOUT_S") or 7200)  # SAMPO_SHIP_TIMEOUT_S, mirrored by core
    caps = {"ship": limit, **release.ship_caps(limit)}  # "ship": no phase named yet (the cap from the start)
    pfd, ppath = tempfile.mkstemp(prefix="ship-phase-", suffix=".txt")
    os.close(pfd)
    try:
        fd, path = tempfile.mkstemp(prefix="ship-run-", suffix=".log")
    except OSError:
        os.remove(ppath)
        raise
    env[release.PHASE_ENV] = ppath
    out, part, capped, proc = [], "", None, None
    try:
        with os.fdopen(fd, "ab") as w, open(path, encoding="utf-8", errors="replace") as r:
            def drain(last=False):
                nonlocal part
                part += r.read()
                *lines, part = part.split("\n")
                if last and part:
                    lines.append(part)
                    part = ""
                for ln in lines:
                    out.append(ln + "\n")
                    del out[:-5000]
                    print(f"{_hms()} {ln.rstrip()}", flush=True)
            try:
                proc = subprocess.Popen(argv or [sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), "ship",
                                                 "--task", grant],
                                        cwd=main, env=env, stdin=subprocess.DEVNULL, stdout=w, stderr=subprocess.STDOUT,
                                        start_new_session=True)
                phase = "ship"
                deadline = time.monotonic() + caps[phase]
                rc = None
                while rc is None:
                    try:
                        rc = proc.wait(timeout=max(0.0, min(0.4, deadline - time.monotonic())))
                    except subprocess.TimeoutExpired:
                        named = _phase_named(ppath, caps)
                        if named and named != phase:  # a new phase: its own clock starts now, the old one's is spent
                            phase = named
                            deadline = time.monotonic() + caps[phase]
                            print(f"{_hms()} ship phase {phase}: at most {caps[phase]:g}s", flush=True)
                        elif time.monotonic() >= deadline:
                            capped = f"{caps[phase]:g}s in its {phase} phase"
                            # T-6097: SIGTERM first: the ship's suite names the classes it never ran (run.py ends as its
                            # deadline does) and the ship keeps them for the next ship; what is left after the grace is killed
                            with contextlib.suppress(OSError):
                                killsafe.killpg(proc.pid, signal.SIGTERM)
                            try:
                                rc = proc.wait(timeout=SHIP_TERM_GRACE_S)
                            except subprocess.TimeoutExpired:
                                rc = None
                            with contextlib.suppress(OSError):
                                killsafe.killpg(proc.pid, signal.SIGKILL)
                            rc = proc.wait() if rc is None else rc
                    drain()
                drain(last=True)
            except BaseException as e:  # T-5938: this process is being ended (SIGTERM), or the loop broke: the ship it
                # runs goes with it, never on alone. Its group is killed whether or not the leader was already reaped
                # (it may have left a push running in the group); killsafe refuses a pid that is not a plain int above 1
                if proc is not None:
                    with contextlib.suppress(OSError):
                        killsafe.killpg(proc.pid, signal.SIGKILL)
                    with contextlib.suppress(Exception):  # what it printed up to its end: the caller reads it for a push
                        proc.wait(timeout=10)
                        drain(last=True)
                e.ship_out = "".join(out)
                raise
    finally:
        for f in (path, ppath):
            with contextlib.suppress(OSError):
                os.remove(f)
    if capped:
        out.append(f"timed out: the ship was ended after {capped}\n")
        rc = 124
    return rc, "".join(out)


def _land_alive(m):
    """False only when the marker names the land that requested the ship and that process is gone (or its pid is another
    process now: another start time); a marker without the land's identity reads alive."""
    pid = m.get("land_pid")
    return True if not pid else bool(m.get("land_ticks")) and _ticks(pid) == m.get("land_ticks")


def _settle(p, grant, rc, out, m):
    """Review: the grant after one detached ship (called under the marker lock). A ship that exited 0: the land's last
    ship (final, and none to follow) spends a grant still held (nothing was pushed); any other gives it back, but only
    when THIS ship's own push spent it (its output has its own "main at <sha>" line: a ship with no push of its own never
    undoes a hand ship's spend) and only while a request is waiting (`again`) or the land that asked is still alive to
    ask again (else it stays spent)."""
    from sampo import release
    if rc:
        return
    b = c.find_brief(p, grant)
    if bool(m.get("final")) and not m.get("again"):
        if b is not None and "publish" in c.consent_allow(b) and not COVERED.search(out or ""):  # T-5058; T-5378: none from a moved state
            with contextlib.suppress(Exception):
                release._spend(p, grant, "sampo lane land")
    elif SHIPPED_AT.search(out) and (m.get("again") or _land_alive(m)):  # a request is waiting, or its land can still ask
        _give_back(p, grant)


class _ShipTerm(BaseException):
    """T-5938: the detached ship was asked to end (SIGTERM, SIGHUP); args[0] is the signal. A BaseException: no `except
    Exception` of the ship's loop swallows it."""


def _ship_term(signum, frame):
    """The first end signal raises _ShipTerm; both are ignored from then on, so a second one can't cut the unwinding (the
    ship's group is killed, the line is written, the marker removed) short."""
    for s in (signal.SIGTERM, signal.SIGHUP):
        with contextlib.suppress(ValueError, OSError):
            signal.signal(s, signal.SIG_IGN)
    raise _ShipTerm(signum)


def _remote_main(p, grant):
    """T-5980: the sha origin's main is at before a ship of `grant` starts (the ship pushes to origin: the train never
    passes --remote); None for the standing grant (never spent, nothing to give back) and when it can't be told."""
    if grant == c.STANDING_SHIP:
        return None
    from sampo import release
    return release._main_at(p, "origin")


def _term_grant(p, grant, ran, seen, head="", before=None):
    """T-5938 review: what became of `grant` when its ship was ended by a signal, as the clause the ship's log line ends
    with (and the grant given back when that is the truth). A ship killed after its push spent a task's grant
    (release._push_main spends first) and before the push landed leaves it spent, and the killed ship can't give it back:
    it is given back here, unless the ship's own output shows its push landed ("main at <sha>", printed after the push).
    T-5980: the output is not proof the push did not land (the kill can come between the push and its print), so the
    remote is asked (release._main_at) and the grant is given back only when it answers and its main is where it was before
    the ship (`before`) and is not `head`; a remote that has the head, whose main moved, or that can't be reached leaves
    it spent (a missed give-back is one more `fm ask`; a double spend is a push nobody agreed to). The standing grant is
    never spent. A signal that came while no ship ran (`ran` False: the ship had ended and was being settled) says what
    is not known and touches nothing."""
    if grant == c.STANDING_SHIP:
        return "the standing ship stays on and the next ship goes ahead"
    if not ran:
        return "the grant is as its last ship left it and the next ship goes ahead"
    if SHIPPED_AT.search(seen or ""):
        return "its push had landed, so the grant stays spent and the next ship goes ahead"
    from sampo import release
    now = release._main_at(p, "origin")
    if now is None or before is None:
        return "the remote could not be asked whether its push landed, so the grant stays spent and the next ship goes ahead"
    if now != before or (head and now == head):
        return "origin's main moved or has its head, so the grant stays spent and the next ship goes ahead"
    try:
        gave = _give_back(p, grant)
    except Exception as e:  # noqa: BLE001 — the line says it didn't, never an exception out of the ship's end
        return f"the grant could not be given back ({type(e).__name__}) and the next ship goes ahead"
    return ("nothing was pushed: the spent grant is given back" if gave else
            "nothing was pushed and the grant was not spent") + " and the next ship goes ahead"


def _ship_child(a):
    """T-4239: the detached ship process (python -m sampo.train {"ship": ...}): ships the head the marker wants, writes
    the ship_done event, settles the grant, and goes again when a later train asked, else clears the marker. The grant
    is given back after a ship that is not the last (or that a later request will follow); the land's last ship leaves
    it spent. A refusal or a red run is a line and an event, never an exception."""
    p = c.Project(*a["project"])
    main, grant = a["main"], a["grant"]
    path = _ship_marker(p)
    t_start, old, running = time.time(), {}, False  # running: a ship of ours is between its start and its end
    head, before = "", None  # the head this ship tests, and where origin's main was before it (T-5980: for a give-back)
    try:  # T-5938: SIGTERM/SIGHUP end this ship with a line, never silently (SIGKILL can't: the next ship's reap says it)
        for sig in (signal.SIGTERM, signal.SIGHUP):
            old[sig] = signal.signal(sig, _ship_term)
    except ValueError:  # not the main thread (a test calling this in line): no handler, as before
        pass
    try:
        while True:
            with c.lock(os.path.dirname(path), timeout=30):
                m = _read_marker(p) or {}
                head = m.get("want") or c._git(main, "rev-parse", "HEAD", timeout=10).strip()
                m.update(ship_head=head, again=False)
                c.write_atomic(path, json.dumps(m))
            print(f"{_hms()} ship of {head[:9]} on {grant}'s publish grant", flush=True)
            before = _remote_main(p, grant)  # T-5980: where origin's main was before this ship's push could move it
            t0 = time.time()
            running = True
            try:
                rc, out = _ship_run(main, grant, head)
            except Exception as e:  # noqa: BLE001 — never an exception out of the loop
                # the ship's group was killed with it (_ship_run): a grant its push spent is given back, as for a signal
                rc, out = 1, (f"{type(e).__name__}: {e}; "
                              f"{_term_grant(p, grant, True, getattr(e, 'ship_out', ''), head, before)}")
            running = False
            line, _ = _ship_end(p, grant, head, rc, out, t0, time.time())
            print(f"{_hms()} {c.fit(c.plain(line), REFUSAL_LINE)}", flush=True)
            def said(e):  # a failure here is a timed line in the log, never the loss of a queued ship
                print(f"{_hms()} grant not settled after the ship: {type(e).__name__}: {c.fit(c.plain(str(e)), 200)}",
                      flush=True)
            try:
                with c.lock(os.path.dirname(path), timeout=30):
                    m = _read_marker(p) or {}
                    again = bool(m.get("again"))
                    try:
                        _settle(p, grant, rc, out, m)
                    except Exception as e:  # noqa: BLE001 — a hook holding the project lock, a brief that won't save
                        said(e)
                    if not again:
                        with contextlib.suppress(OSError):
                            os.remove(path)
                        return 0
            except Exception as e:  # noqa: BLE001 — the marker lock itself: the request is read without it
                said(e)
                if not (_read_marker(p) or {}).get("again"):
                    return 0  # the finally clears the marker
    except _ShipTerm as e:
        sig = int(e.args[0])
        for s in old:  # a second signal while this is written ends nothing: the line comes first
            signal.signal(s, signal.SIG_IGN)
        name = signal.Signals(sig).name
        what = "the grant could not be looked at and the next ship goes ahead"
        with contextlib.suppress(Exception):  # the grant first (a spent one is given back), then what became of it is said
            what = _term_grant(p, grant, running, getattr(e, "ship_out", ""), head, before)
        print(f"{_hms()} ship pid {os.getpid()} on {grant}'s grant ended by {name}: {what}", flush=True)
        _ship_end(p, grant, str((_read_marker(p) or {}).get("ship_head") or ""), 128 + sig,
                  f"sampo: ship ended by {name}", t_start, time.time())
        return 128 + sig
    finally:
        # no signal cuts the cleanup short: ignored first, the handlers come back last (a SIGTERM that lands between the
        # restore and the marker's removal would otherwise end this process with the marker left)
        for s in old:
            with contextlib.suppress(ValueError, OSError):
                signal.signal(s, signal.SIG_IGN)
        try:
            m = _read_marker(p)
            if m and m.get("pid") == os.getpid():  # an escaped exception: the marker never outlives its ship
                with contextlib.suppress(OSError):
                    os.remove(path)
        finally:
            for s, h in old.items():
                with contextlib.suppress(ValueError, TypeError):
                    signal.signal(s, h)


def _accepted(b):
    """The epoch sampo lane accept queued a lane at (its brief's accepted_at), or None."""
    try:
        return float(b.meta.get("accepted_at")) if b is not None and b.meta.get("accepted_at") else None
    except (TypeError, ValueError):
        return None


def _train_times(p, land_id, n, got, by, wall, closes=0.0, classes=None):
    """T-4239: one train's times: the summary row (lanes landed, minutes in the gate, minutes waiting: the train's wall
    time minus its gate run, the probes, the merge and the queue before them) and, for a train that landed lanes, a
    land_train ledger event (lanes, seconds, gate_s, wait_s, at, each lane's accept time). T-6168: also its picked
    classes' wall seconds and its stage seconds (precheck, gate, land), and a slowed class or stage files a task."""
    gate = round(float((got.get("minutes") or {}).get("gate") or 0) + float((got.get("minutes") or {}).get("confirm") or 0), 1)
    wait = max(0.0, round(wall / 60 - gate, 1))
    row = {"train": n, "lanes": list(got["merged"]), "gate": gate, "waiting": wait, "seconds": round(wall, 1)}
    if got["merged"]:
        acc = {t: a for t in got["merged"] if (a := _accepted(by.get(t)))}
        got_ph = got.get("phases") if isinstance(got.get("phases"), dict) else {}
        phases = {k: round(float(got_ph.get(k) or 0.0), 1) for k in ("holds", "smoke", "shape", "timing")}
        phases["closes"] = round(max(0.0, float(closes or 0.0)), 1)  # T-5935: seconds per phase (closes: the closer's, meanwhile)
        mins = got.get("minutes") if isinstance(got.get("minutes"), dict) else {}
        stages = {"precheck": phases["holds"], "gate": round(gate * 60, 1),  # T-6168: the lane stages' seconds this train
                  "land": round(float(mins.get("land") or 0) * 60, 1)}
        classes = {k: round(float(v), 1) for k, v in (classes or {}).items()}
        # T-6168 review: each merged lane's stage seconds: its own (from its task log and launch) and the train's
        # precheck, gate and land, which every merged lane waited through
        shared = {k: stages[k] for k in ("precheck", "gate", "land")}
        lanes_st = {t: {**st, **shared} for t, st in _lane_stages(by, got["merged"]).items()}
        hist = []  # T-6168: the last trains' records, read before this train's own is written (its flags compare with them)
        try:
            hist = [d for e in c.ledger_tail(p, 50, ["land_train"]) if (d := e.get("data") or {}).get("lanes") != []]  # T-10408: zero-lane trains compare with none
            c.log_event(p, "land_train", data={"land": land_id, "train": n, "lanes": list(got["merged"]),
                                               "seconds": round(wall, 1), "gate_s": round(gate * 60, 1),
                                               "wait_s": round(max(0.0, wall - gate * 60), 1),
                                               "at": round(time.time(), 3), "accepted": acc, "phases": phases,
                                               "classes": classes, "stages": stages, "lanes_stages": lanes_st})
        except Exception:  # noqa: BLE001 — a record that can't be written never stops the land
            pass
        flags = [(k, n, cur, med, _slow_lanes(p, got["merged"], n)) if k == "class" else (k, n, cur, med)
                 for k, n, cur, med in speed_flags(classes, stages, hist)]  # T-6168 review: a class names its lane(s)
        flags += lane_speed_flags(lanes_st, hist)  # T-6168: a slowed class, stage or lane stage files its task (never stops the land)
        if flags:
            file_speed_tasks(p, flags, c.joinmore(list(got["merged"]), 8))
    else:  # T-10408: a train that landed nothing is recorded too (83 such trains, 18 h, left no trace but the land log)
        try:
            c.log_event(p, "land_train", data={"land": land_id, "train": n, "lanes": [], "seconds": round(wall, 1),
                                               "gate_s": round(gate * 60, 1),
                                               "wait_s": round(max(0.0, wall - gate * 60), 1), "at": round(time.time(), 3),
                                               "accepted": {}, "left_out": [str(t) for t in got.get("left_out") or []][:40]})
        except Exception:  # noqa: BLE001 — a record that can't be written never stops the land
            pass
    return row


def _slow_lanes(p, merged, name):
    """T-6168 review: the merged lanes whose own tests (_lane_own) include the test module `name` names: the lane that
    changed the test that slowed. All of the merged lanes when none did (no lane touched that module, so the train names
    itself)."""
    mod = str(name).split(".")[0]
    hit = [t for t in merged if mod in (_lane_own(p, t) or ())]
    return c.joinmore(hit or list(merged), 8)


def _lane_stages(by, merged):
    """T-6168 review: {lane: its stage seconds} of the merged lanes, read from each brief's task log (lanes.lane_stages),
    with the brief→launch stage from its launch time; a lane whose log can't be read, or has no stage yet, has none."""
    from sampo import lanes
    out = {}
    for t in merged:
        b = by.get(t)
        if b is None:
            continue
        try:
            st = lanes.lane_stages(b.section("Log"), b.meta.get("builder"))
        except Exception:  # noqa: BLE001 — a log that can't be read costs the lane's stages, never the land
            continue
        if st:
            out[t] = st
    return out


def _speed_notes(p, b, notes):
    """T-6168 review: the accept's speed notes: each written to the lane's task log (one line each) and returned as the
    lines accept prints under its own line. A note that can't be logged still prints; it never refuses the accept."""
    from sampo import cli
    for n in notes:
        try:
            cli.mutate(p, b.id, lambda x, n=n: x.append_log(n), "speed_note")
        except Exception:  # noqa: BLE001
            pass
    return [f"  {n}" for n in notes]


def finite_num(v):
    """v as a finite float, or None: a ledger field is data; a bool, a string or a NaN is not a time."""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return float(v)


def train_accepts(d):
    """(at, [accept epochs]) of one land_train event's data, or None when its `at` is not a time."""
    if not isinstance(d, dict):
        return None
    at = finite_num(d.get("at"))
    if at is None:
        return None
    acc = d.get("accepted")
    return at, ([a for a in map(finite_num, acc.values()) if a] if isinstance(acc, dict) else [])


def pushed_seconds(evs, trains):
    """The one accept-to-pushed rule (status and sampo measure): for each (at, accepts) train, each accept's seconds to the
    end of the first ship_done with exit 0 that started at or after the train's `at` (first by start, whatever order the
    ledger holds them); a train no ship has followed gives none."""
    ships = []
    for e in evs:
        d = e.get("data") if isinstance(e, dict) and e.get("event") == "ship_done" else None
        if isinstance(d, dict) and d.get("exit") == 0 and finite_num(d.get("start")) is not None \
                and finite_num(d.get("end")) is not None:
            ships.append((float(d["start"]), float(d["end"])))
    got = []
    for at, accepts in trains:
        later = [s for s in ships if s[0] >= at]
        if later:
            end = min(later)[1]
            got += [max(0.0, end - a) for a in accepts]
    return got


def last_land(p):
    """T-4239: the newest land's trains from the ledger: {lanes, trains, gate, wait (minutes), live}: `live` (accept-to-pushed) is each
    accepted lane's seconds from its accept to the end of the first successful ship that started after its train. None
    when no land has recorded a train."""
    evs = c.ledger_tail(p, 3000, ["land_train", "ship_done"])
    trains = [e for e in evs if e.get("event") == "land_train"]
    if not trains:
        return None
    lid = (trains[-1].get("data") or {}).get("land")
    mine = [e["data"] for e in trains if (e.get("data") or {}).get("land") == lid]
    live = pushed_seconds(evs, [x for x in map(train_accepts, mine) if x])
    return {"land": lid, "lanes": sum(len(d.get("lanes") or []) for d in mine), "trains": len(mine),
            "gate": round(sum(d.get("gate_s", 0) for d in mine) / 60, 1),
            "wait": round(sum(d.get("wait_s", 0) for d in mine) / 60, 1), "live": live}


def land_line(p):
    """T-4239: sampo status's line about the newest land, or ''."""
    got = last_land(p)
    if not got:
        return ""
    tail = (f"accept-to-pushed median {statistics.median(got['live']) / 60:.1f} min" if got["live"] else
            f"gate {got['gate']} min, waiting {got['wait']} min")
    return f"Last land: {got['lanes']} lane(s) in {got['trains']} train(s); {tail}"


def ship_line(p):
    """T-4239: sampo status's line about a land ship that outlived its land: running (with its log), or how it ended
    when no land has told it yet; '' otherwise."""
    m = _ship_alive(p)
    if m:
        return f"Land ship running since {time.strftime('%H:%M:%S', time.localtime(m['started']))}: {m['log']}"
    rec = ship_last(p)
    if rec and not rec.get("seen"):
        return (f"Land ship ended at {time.strftime('%H:%M:%S', time.localtime(rec['end']))} ({rec['grant']}'s grant): "
                f"{rec['line']}")
    return ""


def _land_ship_wait():
    """T-6887 (the T-6858 review's bound): how long a ship that is running is waited for, in seconds, read the same way
    by the land's own ship and by the non-background _ship(). FOREMAN_LAND_SHIP_WAIT_S, default 0: a bad value ("abc") never
    stops the land, and nan, inf or a negative never makes the wait endless or a wait at all."""
    try:
        secs = float(os.environ.get("FOREMAN_LAND_SHIP_WAIT_S") or 0)
    except ValueError:
        secs = 0.0
    return secs if math.isfinite(secs) and secs >= 0 else 0.0


def _ship_wait(p, secs):
    """True once no ship runs (waits at most `secs`: a land's last wait is bounded)."""
    end = time.monotonic() + secs
    while _ship_alive(p):
        if time.monotonic() >= end:
            return False
        time.sleep(0.25)
    return True


def _why(text, limit=400):
    """A refusal's own lines (its Next: hint aside) as one line. T-4147: a finish refusal numbers its missing lines, each
    with a `fix:` line under it that repeats the item's own fix; the reason keeps the items and drops the repeats and the
    numbers, so the 400-character cut still reaches the last item (the docs line) as the bullets did."""
    lines = []
    for ln in text.splitlines():
        s = ln.strip().removeprefix("fm: ").removeprefix("sampo: ").removeprefix("refused: ").removeprefix("- ")
        if s.startswith("fix: ") or s.startswith("Next:"):  # the fix under a numbered item: the item already says it
            continue
        s = re.sub(r"^\d+\. ", "", s)  # a numbered item of the list
        lines.append(re.sub(r" missing:$", " missing", s))  # the count line's colon: the list follows it
    return c.fit("; ".join(ln for ln in lines if ln), limit) or "no reason given"


def _park_kind(why):
    """The lane_stop (kind, arg) a train's reason maps to, as `lane merge` marks the same refusals (lanes.STOP_CAUSES)."""
    if why.startswith("conflicts with"):
        return "conflict", ""
    if why.startswith("its change lands in"):  # T-8705: a lease wait, not a red: the leaseholder's land frees it
        return "refused", "leased"
    if why.startswith("the self-change gate"):
        return "guard", "core"
    if why.startswith("the guard refuses"):
        return "guard", why.rpartition("(")[2].rstrip(")")
    return "refused", ""


def clash_files(why):
    """T-5513: the files a conflict reason names ('conflicts with X: a.py, b.py (why)'), for the lane_stop event the
    park writes (fm lanes' trend counts them): [] for any other reason. The "K left out" item of a cut list is no file."""
    if not why.startswith("conflicts with") or ": " not in why:
        return []
    names = re.sub(r" \([^()]*\)$", "", why.partition(": ")[2]).split(", ")
    return [n.strip() for n in names if n.strip() and not re.match(r"\d+ left out", n.strip())][:50]


_RIDES = ("clean", "union")  # T-7134: merge statuses a file-only overlap may ride a train with (see _merge_status)


def _lane_head(lane):
    """T-7134: the commit a lane folder's HEAD is at, or None when git can't read it (no folder, no commit)."""
    if not lane:
        return None
    try:
        r = subprocess.run(["git", "-C", lane, "rev-parse", "--verify", "-q", "HEAD^{commit}"], capture_output=True,
                           text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0 or not r.stdout.strip():
        return None
    return r.stdout.strip()


def _merge_status(repo, a, b):
    """T-7134: how git merges commit b onto a, as the train would: 'clean'; 'union' (its only conflicts are ones the train
    resolves itself, _clash's why is None); 'conflict' (a real one); or 'error' (any other git exit, a timeout, a commit
    git can't read). Only clean and union let a file-only overlap ride a train: anything else fails closed."""
    try:
        r = subprocess.run(["git", "-C", repo, "merge-tree", "--write-tree", "-z", "--no-messages", a, b],
                           capture_output=True, text=True, errors="surrogateescape", timeout=60)
        if r.returncode == 0:
            return "clean"
        if r.returncode != 1 or r.stderr.strip():  # exit 1 with a message: a commit git can't read ("not something we can merge")
            return "error"
        got = _clash(repo, a, b, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return "error"
    if got is None:
        return "error"
    return "union" if got[1] is None else "conflict"


def _fold(main, run, tip):
    """T-7134: (status, tip): the running train tip after lane commit `tip` merges onto it. A clean merge makes a merge
    commit of the two (None when git can't write it); any other status keeps `run` as it is."""
    st = _merge_status(main, run, tip)
    if st != "clean":
        return st, run
    try:
        tree = subprocess.run(["git", "-C", main, "merge-tree", "--write-tree", "-z", "--no-messages", run, tip],
                              capture_output=True, text=True, errors="surrogateescape", timeout=60).stdout.split("\0", 1)[0]
        r = subprocess.run(["git", "-C", main, "-c", "user.name=sampo", "-c", "user.email=sampo@localhost",
                            "commit-tree", tree, "-p", run, "-p", tip, "-m", "train tip"],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return st, None
    sha = r.stdout.strip()
    return st, (sha if r.returncode == 0 and sha else None)


def _overlap_split(main, ids, by):
    """T-6102, T-6360: (kept, late): each lane of `ids` that overlaps no lane already kept goes in `kept` (greedy, in batch
    order); a lane that overlaps a kept lane goes in `late`, in order, and trains in the next pass. So batch [A, B, C] with
    B overlapping A trains A and C now and B next (it used to cut at B, parking C behind it: T-6183). lane_overlap's
    overlap (both add a def, or both touch a file, hub files aside). T-7134: a lane whose overlap with the kept lanes is
    files only stays in the batch when its tip merges clean (or with only the conflicts the train unions) onto the running
    train tip and onto each kept lane it shares a file with; a def overlap, a real conflict or a git error defers it. A
    lane git can't read is paired with nothing, as
    lane list pairs it (lane_overlap.facts); a batch with no overlap is (ids, [])."""
    if len(ids) < 2:
        return ids, []
    from sampo import lane_overlap
    base = c._git(main, "rev-parse", "HEAD", timeout=10).strip()
    lanes = {t: str((by[t].meta or {}).get("lane") or "") for t in ids}
    fx = {t: lane_overlap.facts(lanes[t], base) for t in ids}
    kept, late = [], []
    # T-7134: each kept lane's tip, and the running train tip: main plus the kept lanes folded into it (None: unknown)
    tips, run = {}, base
    for t in ids:
        # one pair at a time: overlap over the whole batch would cap its rows at MAX_PAIRS and miss the rest
        rows = {k: lane_overlap.overlap({k: fx[k], t: fx[t]}) for k in kept}
        if any(r["defs"] for rs in rows.values() for r in rs):
            late.append(t)  # a shared added def: git merges it silently, so it never shares a train
            continue
        shared = [k for k in kept if rows[k]]
        tip = _lane_head(lanes[t]) if run else None
        st, nxt = _fold(main, run, tip) if tip else ("error", None)
        if shared and (st not in _RIDES or any(tips[k] is None or _merge_status(main, tips[k], tip) not in _RIDES
                                               for k in shared)):
            late.append(t)  # a file overlap that conflicts, or that git can't read: the next pass
            continue
        kept.append(t)
        tips[t] = tip
        run = nxt if st in _RIDES else None
    return kept, late


def _pilot_parks(p, parked, tick=True):
    """T-5766: after the land marked its parks, the lane pilot is asked for each conflict park (a refusal or a guard's grant
    is a person's): one detached headless resolver, under the pilot's single-flight claim, 2 h cap and SAMPO_LANE_PILOT
    switch (pilotsig.resolve is quiet where none starts), then one pilotsig.tick for the lanes stopped before any merge.
    One lane's failure never costs the land or the other lanes."""
    from sampo import pilotsig
    for tid, why in parked:
        if _park_kind(why)[0] != "conflict":
            continue
        try:
            pilotsig.resolve(p, tid)
        except Exception as e:  # noqa: BLE001 - the land goes on; the lane waits as it did before the pilot
            print(f"lane pilot: {tid}: no resolver: {c.fit(str(e), 200)}", file=sys.stderr)
    if not tick:  # T-5876: a park's own ask (note_park) is for that lane; the land's end ticks for the rest
        return
    try:
        pilotsig.tick(p)  # the stopped (uncommitted) lanes: the one other start; the lead's reads start nothing
    except Exception as e:  # noqa: BLE001
        print(f"lane pilot: tick: {c.fit(str(e), 200)}", file=sys.stderr)


def _ask_pilot(p, tid, again=False):
    """T-5968: a lane the land holds as not reviewed at its tip is asked of the lane pilot: one detached headless review
    under its single-flight claim, 2 h cap and SAMPO_LANE_PILOT switch (pilotsig.spawn is quiet where none starts, and for
    a return it already reported unless `again`: the tip moved since). The pid, or None. Never raises into the land: the
    lane waits for its review, as it did."""
    from sampo import pilotsig
    try:
        return pilotsig.spawn(p, tid, again=again)
    except Exception as e:  # noqa: BLE001
        print(f"lane pilot: {tid}: no review started: {c.fit(c.plain(str(e)), 200)}", file=sys.stderr)
        return None


EXCEPTION_TRIES = 3  # T-6966: the pilot's exception outcomes at one tip before the land stops asking
EXCEPTION_COOLDOWN_S = 45 * 60  # T-6966: the wait after an exception settles before the land asks again


def _seconds_since(stamp):
    """Seconds from a stamp (core.now's form) to the clock, or None when the stamp is absent or unreadable (T-6966)."""
    t = c.parse_ts(stamp) if stamp else None
    return None if t is None else (c.clock() - t).total_seconds()


def _review_ask(p, b, sha, background, asked):
    """T-5968: ask the lane pilot to review `b` at `sha` and say what stands, as (a note for the hold line, whether a pilot
    is at work on it now). A live pilot is waited for (the land's `checking`); one that reported this return at this very
    tip and left it unreviewed is not asked again (it said what it could: the note names its outcome); one that reported
    at another tip is asked again, once per land (`asked`). Off (no background, the switch, a pause): said so."""
    from sampo import pilotsig
    try:
        if not background or pilotsig._off(p):
            return " [lane pilot: off; review it by hand]", False
        if pilotsig.held(b):
            return " [lane pilot: reviewing it now]", True
        from sampo import lanepilot  # T-9372: the close gate refused this tip under this brief: not asked until one moves
        if lanepilot._gate_wait(p, b, sha):
            return " [lane pilot: the close gate refused this tip; not asked again]", False
        m = b.meta
        # T-6966: a lane with no return (its builder never returned, or was relaunched after it) is served by its tip
        returned = str(m.get("builder_returned") or "") or f"tip:{sha}"
        done = m.get("pilot_done_for") == returned
        retry = ""  # the note's reason when an exception at this tip is asked again
        if done and m.get("pilot_done_tip") == sha:
            outcome = m.get("pilot_outcome") or "done"
            if outcome != "exception":
                return f" [lane pilot: reported {outcome} at this tip and recorded no review]", False
            # T-6966: an exception is not final: asked again after a cooldown, EXCEPTION_TRIES tries at a tip at most
            from sampo import lanepilot  # T-7740: per pilot code, as the sweep and the settle count
            tries = pilotsig.exception_tries(m, sha, lanepilot._code_digest())
            if tries >= EXCEPTION_TRIES:
                return f" [lane pilot: reported exception at this tip {tries} times; not asked again]", False
            since = _seconds_since(m.get("pilot_done_at"))
            if since is not None and 0 <= since < EXCEPTION_COOLDOWN_S:  # a stamp ahead of the clock is no wait (skew)
                return " [lane pilot: reported exception at this tip; asked again after the cooldown]", False
            retry = " [lane pilot: asked again, the exception at this tip was not final]"
        if b.id in asked:
            return " [lane pilot: asked, none running now]", False
        asked.add(b.id)  # once per land: pilotsig.spawn is single-flight and quiet where none starts
        pid = _ask_pilot(p, b.id, again=done)
        if not pid:
            return " [lane pilot: not started]", False
        if retry:
            return retry, True
        return (" [lane pilot: asked again, the tip moved since it reported]" if done else " [lane pilot: asked]"), True
    except Exception as e:  # noqa: BLE001 - the land goes on; the lane waits for its review
        return f" [lane pilot: unknown ({type(e).__name__})]", False


def announce_skills(root, before, after):
    """T-3851: a session lists its skills when it starts, so each SKILL.md a train added between `before` and `after`
    is told to every live session once (the bus), with its description and the file to Read. The names sent."""
    from sampo import bus, plugins
    added = (c._git(root, "diff", "--name-only", "--no-renames", "--diff-filter=A", before, after, "--", "plugin/skills", timeout=30,
                    fail="") or "").split("\n") if before and after and before != after else []
    sent = []
    for rel in (f for f in added if re.fullmatch(r"plugin/skills/[\w-]+/SKILL\.md", f)):
        path, name = os.path.join(root, rel), rel.split("/")[2]
        desc = c.fit(c.plain(plugins._frontmatter(path).get("description") or ""), 200)
        bus.send("all", f"New Sampo skill {c.NS}:{name} landed: {desc} Sessions started before it can't load it by "
                        f"name: Read {path}")
        sent.append(name)
    return sent


def _first_state(b, tid, why, landed, held_why=""):
    """T-4252: what `sampo lane land --first` finds for a lane not waiting on a merge: parked in this land (its why),
    held by this land's checks or review (its hold, T-4013), merged, parked by an earlier land, not a lane, or still
    building (its builder runs). The catch-all only when none of those can be told from the brief."""
    from sampo import bus
    from sampo import lanes
    if why:
        return f"parked: {why}"
    if held_why:  # T-4013: a held lane is in neither parked nor ready; its hold says what it waits for
        return held_why
    if b is None:
        return "not a task: no brief has that id"
    if tid in landed or lanes._stop(b)[0] == "merged":
        return "merged already"
    if lanes.parked(b):
        return f"parked by an earlier land (its last merge: {lanes._stop(b)[0]})"
    if not b.meta.get("lane"):
        return "not a lane: its task has no lane to land"
    if b.status not in c.CLOSED and bus.proc_state(b.meta.get("builder_proc")) == "alive":
        return "still building: its builder is running and its lane is not yet quiet"
    return ("not a finished lane waiting on a merge here (its state can't be told from here: merged, parked or "
            "still building)")


def _note_refusal(p, why):
    """T-4526: a refused land's reason as one stamped line of the state's land.log. A detached land's stderr is that log
    already (its refusal is printed there), so it adds nothing. 2026-11-12: a refusal for an active task went unread for
    2 h because nothing wrote it down where the land's output went."""
    if isinstance(sys.stderr, _Stamped):
        return
    with contextlib.suppress(OSError):
        with open(os.path.join(p.dir, "land.log"), "a", encoding="utf-8") as f:
            f.write(f"{_hms()} refused: {why}\n")


def land(p, main, batch=None, then=(), at=None):
    """T-6109: the land, then the failure-class pass whatever the land did: a refusal is a failure line too.
    T-5437: `then` lanes train as one train of their own, `at` (a train number) the boundary they take."""
    sweep = False
    try:
        with _land_lock(p):  # T-5733: the lock before any work; a land that holds it refuses this one at once
            before = _pilot_code_blobs(main)
            try:
                return _land_checked(p, main, batch, then, at)
            finally:
                _scan_failures(p)
                sweep = _pilot_code_blobs(main) != before  # T-6226: a merge that changed the pilot's code re-runs the sweep
    finally:
        if sweep:  # started after the lock is released: the sweep's own process takes none of this one's
            _start_pilot_sweep(p)


PILOT_CODE = ("plugin/lib/sampo/lanepilot.py", "plugin/lib/sampo/pilotsig.py")


def _pilot_code_blobs(main):
    """T-6226: the trunk's blob ids of the pilot's code files ('' when unreadable): a land that moves one starts the sweep."""
    out = []
    for f in PILOT_CODE:
        try:
            out.append(subprocess.run(["git", "rev-parse", f"HEAD:{f}"], cwd=main, capture_output=True, text=True,
                                      timeout=30).stdout.strip())
        except (OSError, subprocess.SubprocessError):
            out.append("")
    return tuple(out)


def _start_pilot_sweep(p):
    """T-6226: one detached `sampo lane pilot --all` per land, never while one is already running (its lock is held).
    T-6387: True when one was started, False when one is already running or the pilot is off, None when it could not
    start (bin/fm missing, pilot-sweep.log unwritable): sampo recover tells those apart. Never raises: a land never fails here."""
    from sampo import pilotsig, lanepilot  # T-6226: the pilot's own off gates (background, switch, panic, pause) apply here too
    if pilotsig._off(p) or c.lock_held(os.path.join(p.dir, lanepilot.SWEEP_DIR, ".lock")):
        return False
    try:
        with open(os.path.join(p.dir, "pilot-sweep.log"), "ab") as log:
            c.reap_later(subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "pilot", "--all"], cwd=p.root,
                                          stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True))  # T-8705
    except Exception:  # a sweep that cannot start is reported by its caller, never raised into a land
        return None
    return True


def _scan_failures(p):
    """T-6109: the land end's failure-class pass, as a detached `fm friction --failures` whose output goes to the
    project's friction-failures.log. The land never waits on it, and a failure in starting it never fails the land. A
    pass already running (its lock held) is not doubled."""
    if os.environ.get("FOREMAN_NO_BACKGROUND") or c.lock_held(os.path.join(p.dir, "failure-classes")):
        return
    with contextlib.suppress(Exception):
        with open(os.path.join(p.dir, "friction-failures.log"), "ab") as log:
            c.reap_later(subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "friction", "--failures"], cwd=p.root,
                                          stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True))  # T-8705


def _land_checked(p, main, batch=None, then=(), at=None):
    """T-3500: every finished lane waiting on a merge (lanes.awaiting_merge) through `train`, `batch` at a time (one
    that conflicts with the branch is parked before any criteria or gate run); each landed lane is removed and its task
    closed from its brief's Close fields through sampo task finish's own checks; the rest are parked (lane_stop and a
    Log line), which awaiting_merge leaves out until the lane has a new commit. Nothing is forced, reset or granted;
    a task already holding the publish grant ships after. One land at a time; an active main task holds it only by uncommitted changes to a lane's file or the changelog."""
    why = paused_stop(p) or machine_stop(p)  # T-5044: a pause, T-4652: the disk, refuse the land at once, before a lane
    if why:  # is parked or a batch trains
        raise c.PolicyError(why)
    if why := held_by_active(p, main):  # T-4692: an unrelated focus holds nothing; uncommitted lane files do
        _note_refusal(p, why)
        raise c.PolicyError(why)
    with _land_lock(p, "lands these lanes too"):  # T-5733: land() took it already: joined here, never taken twice
        return _land(p, main, batch, then, at)  # T-5848: None stays None down to _land_trains: only an explicit --batch caps express lanes


def first_ids(p, add=(), peek=False):
    """T-3796: the ids sampo lane land --first put ahead of the rest: `add` appends to them (returning them all);
    with none, they are taken (returned and emptied) at a train boundary. T-5368: `peek` only reads them."""
    d = os.path.join(p.dir, "land-first")
    path = os.path.join(d, "ids")
    with c.lock(d):
        try:
            with open(path) as f:
                have = f.read().split()
        except OSError:
            have = []
        if peek:
            return have
        keep = list(dict.fromkeys([*have, *add])) if add else []
        if keep or have:
            c.write_atomic(path, " ".join(keep))
    return keep if add else have


def _restart_carry(p, ready=None, alone=()):
    """T-5023: what a restarting land hands its successor besides the --first ids: the lanes it left ready, and which
    of them were express from --first (`alone`). Given `ready`, it writes them; without, it takes them (read and
    emptied): the successor promotes an express lane named --first, never one that only sat in the restart queue."""
    d = os.path.join(p.dir, "land-first")
    path = os.path.join(d, "carry")
    with c.lock(d):
        if ready is not None:
            c.write_atomic(path, json.dumps({"ready": list(ready), "alone": [t for t in ready if t in set(alone)]}))
            return None
        try:
            with open(path) as f:
                got = json.load(f)
            os.unlink(path)
        except (OSError, ValueError):
            got = {}
    got = got if isinstance(got, dict) else {}  # a hand-edited file is read as far as it makes sense
    return {k: [t for t in got[k] if isinstance(t, str)] if isinstance(got.get(k), list) else [] for k in ("ready", "alone")}


# T-5735: the files the lane pipeline itself runs on (a path ending in / is a folder). A lane whose diff touches one is a
# fix to the pipeline: it trains first, so the next land (and every loop that re-execs at a unit boundary) runs it.
# The land and train, lane brief/accept/start/recover (train, lanes and their helpers), the ship and the affected
# selection (release), the check gates the merge runs (selfgate, hooksmoke), the hot hooks and guard (hooks.py, the
# hooks/ entries and hooks.json), the test runner (tests/run.py) and the bin entries.
PIPELINE_PATHS = tuple("plugin/lib/sampo/" + f for f in (
    "train.py", "lanes.py", "landlock.py", "lane_overlap.py", "lane_preview.py", "mapmerge.py", "pymerge.py", "bisecthunk.py",
    "recover.py", "reverify.py", "greenref.py", "pilotsig.py", "ahead.py", "release.py", "selfgate.py", "hooksmoke.py",
    "hooks.py")) + ("plugin/hooks/", "plugin/tests/run.py", "plugin/bin/")
# cli.py (12k lines) and core.py (10k) are touched by most lanes: a whole-file match would make nearly every lane express.
# Only a change inside one of these top-level functions counts: the close/finish and check paths, and `sampo next`.
PIPELINE_FUNCS = {
    "plugin/lib/sampo/cli.py": ("task_finish", "_close_affected", "_finish_gaps", "affected", "_check_affected", "cmd_check",
                                "_affected_why"),
    "plugin/lib/sampo/core.py": ("next_for", "lock", "scratch_tree"),
}
_PIPE_TIPS = {}  # tip -> whether its diff touches the pipeline: a lane's tip never changes its diff, so asked once


def touches_pipeline(files):
    """T-5735: whether any of these repo paths is one of PIPELINE_PATHS (a file of PIPELINE_FUNCS is not: pipeline_lane
    reads which functions changed)."""
    return any(f in PIPELINE_PATHS or any(f.startswith(x) for x in PIPELINE_PATHS if x.endswith("/")) for f in files)


def _touches_pipeline_funcs(main, tip, files):
    """T-5735: whether the lane's diff in a PIPELINE_FUNCS file lies in one of its named functions: git's hunk header
    (-U0) names the top-level def a change sits under, and a def the change adds or removes is named by its own line."""
    for f in (f for f in files if f in PIPELINE_FUNCS):
        r = _git(main, "diff", "-U0", f"HEAD...{tip}", "--", f, timeout=30)
        if r.returncode:
            continue
        names = set(PIPELINE_FUNCS[f])
        for ln in r.stdout.split("\n"):
            m = (re.match(r"@@ [^@]*@@ (?:async )?def (\w+)", ln) if ln.startswith("@@")
                 else re.match(r"[+-](?:async )?def (\w+)", ln))
            if m and m.group(1) in names:
                return True
    return False


# T-10627: the pipeline files that decide a train's verdict: the gate, the search for a red lane (halving, parallel blame),
# the green reference and the re-verify. A land started before such a lane merges judges with the old copy of them, so
# in live mode these lanes train alone in the land's first train and the land restarts on them (T-3973) for the rest.
JUDGE_PATHS = tuple("plugin/lib/sampo/" + f for f in (
    "train.py", "lanes.py", "bisecthunk.py", "greenref.py", "selfgate.py", "reverify.py"))
_JUDGE_TIPS = {}  # tip -> whether its diff touches JUDGE_PATHS (filled with _PIPE_TIPS by one name-only diff)


def touches_judge(files):
    """T-10627: whether any of these repo paths is one of JUDGE_PATHS."""
    return any(f in JUDGE_PATHS for f in files)


def _tip_flags(main, tip):
    """T-5735, T-10627: whether the lane at `tip` changes a pipeline file or function and whether it changes a judge file,
    from one name-only diff of the lane from where it left trunk; both caches are filled. None: git could not diff the
    tip (nothing cached, the next ask tries again)."""
    r = _git(main, "diff", "--name-only", f"HEAD...{tip}", timeout=30)
    if r.returncode:
        return None
    if len(_PIPE_TIPS) > 4000:
        _PIPE_TIPS.clear()
    if len(_JUDGE_TIPS) > 4000:
        _JUDGE_TIPS.clear()
    files = r.stdout.split("\n")
    _PIPE_TIPS[tip] = touches_pipeline(files) or _touches_pipeline_funcs(main, tip, files)
    _JUDGE_TIPS[tip] = touches_judge(files)
    return True


def pipeline_lane(main, tip):
    """T-5735: whether the lane at `tip` changes a pipeline file or function (its diff from where it left trunk). Cached
    per tip: a land asks again at every sort, readmit and recheck, and an unchanged lane costs no git process. A tip
    git could not diff is no pipeline lane, and not cached (the next ask tries again)."""
    if not tip:
        return False
    if tip not in _PIPE_TIPS and not _tip_flags(main, tip):
        return False
    return _PIPE_TIPS[tip]


def judge_lane(main, tip):
    """T-10627: whether the lane at `tip` changes the train's own judging code (JUDGE_PATHS). Cached per tip with
    pipeline_lane's; a tip git could not diff is no judge lane."""
    if not tip:
        return False
    if tip not in _JUDGE_TIPS and not _tip_flags(main, tip):
        return False
    return _JUDGE_TIPS[tip]


def land_key(b, pipe=False):
    """T-3796: the order lanes train in: urgent, then performance and security fixes, then the user's own asks, then
    the rest (discovered work, follow-ups), oldest first in each. T-5735: a pipeline lane (`pipe`) leads them all."""
    kind = 0 if b.type in ("PERFORMANCE", "SECURITY") else 1 if b.meta.get("source") == "user" else 2
    return (not pipe, b.priority != "urgent", kind, c.id_num(b.id))


def is_express(b, pipe=False):
    """T-5023: a performance fix, a security fix or an urgent lane (the ones land_key sorts first): named --first, it
    trains next, ahead of the ordinary lanes, so no ordinary lane's gate holds it back. The gate itself is never skipped.
    T-6307: gated, the express lanes ready at one boundary train together as one train (one gate run, capped at the
    batch) with no ordinary lane in it; each still ahead of the ordinary lanes, and a red one bisects as in any train.
    T-5726: in live mode the express lanes at the head train together instead (one train; T-5848: all of them, an explicit --batch aside);
    T-5857/T-5932: and the ordinary ready lanes ride in that same train after them (the live default is uncapped, one
    train for all: a live gate costs the same at any size); under an explicit --batch smaller than the express count
    one slot is kept for the first ordinary lane while one is ready, so a steady express stream cannot starve them;
    the limit: --batch 1 has no slot to keep, so it stays strict priority (one lane per train, express lanes first).
    Express is the lane's own label (its type and priority fields, which its brief sets): nothing here checks it.
    Several express lanes train in the order they were named --first (FIFO), not re-sorted by land_key.
    T-5735: a lane that touches the pipeline (`pipe`, from pipeline_lane) is express whatever its type, named or not."""
    return pipe or b.type in ("PERFORMANCE", "SECURITY") or b.priority == "urgent"


def _stale_affected(b, sha, main):
    """T-3963: the note for a lane whose newest `sampo check --affected` run came before its own last commit (a merge of
    main's branch is not its work), else None. 2026-11-08 left out three lanes whose scans and exit-code tests only the
    rerun would have reached. T-4767: the land holds such a lane unless its check is green at the tip (_unchecked), so
    this note only reaches one whose green check postdates its stale evidence."""
    if _affected_state(b, sha, main)[0] == "stale":
        return (f"its newest affected run predates the lane tip {sha[:9]}: rerun sampo check --affected --evidence "
                f"{b.id} in its lane after the last commit")
    return None


LAND_CHECKS = 3  # T-5561: checks running at once (any lane's) past which the land starts no further stale lane's check


STALE_RETRY_S = 600.0  # T-5561 review: a lane whose check would not start is not tried again in this land for this long


def _live_checks(p, briefs=None):
    """T-5561: the lane checks running now in the project, started by an accept or a land alike (`briefs`: already loaded)."""
    return sum(1 for x in (c.load_briefs(p) if briefs is None else briefs)
               if x.meta.get("check_state") == "running" and _check_alive(x.meta))


def _stale_start(p, b, main, sha, failed=None, live=None):
    """T-5561: the land's own rerun of a stale lane's check. A lane whose newest affected run predates its tip `sha` (a
    fixer's commit after accept) waited for a hand-run `sampo check`: 11 lanes sat out a round on 2026-11-22. With no check
    on record at this tip, the lane's check starts as accept starts it (_start_check: in its lane, niced, behind the slot
    gate) and the lane is held while it runs (the returned `held: …` line); once LAND_CHECKS run it waits for one to end.
    None: not a stale lane, a check at this tip already on record (running, red, cut off or green: _check_hold's and the
    land's own rules apply), or none could start (paused, no background): the land holds or trains it as before.
    Review: `failed` (lane id -> when the land may try it again) notes a start that did not happen, so the land's 15 s
    polls do not start it again at once; `live` is a callable giving the running checks, counted once per poll."""
    m = b.meta
    if _affected_state(b, sha, main)[0] != "stale" or (m.get("check_state") and m.get("check_tip") == sha):
        return None
    note = f"its newest affected run predates the lane tip {sha[:9]}"
    if (n := live() if live else _live_checks(p)) >= LAND_CHECKS:
        return (f"held: {note}: {n} checks run already (the land runs at most {LAND_CHECKS}); its check starts when one ends "
                "and it joins the land when green")
    retry = time.monotonic() + STALE_RETRY_S
    try:  # priority 0 (low=True): the train gate's own runs, which wait on a slot at 1, keep first claim
        started = _start_check(p, b, main, sha, _check_since(main, b, sha), 1, low=True)
    except _ClaimLost:  # another process started it first: it runs
        return _check_hold(c.find_brief(p, b.id) or b, sha, main)
    except Exception as e:  # noqa: BLE001 — a check that cannot start leaves the lane as it was, never a land's crash
        print(f"sampo lane land: {b.id}: its check did not start: {type(e).__name__}: {c.fit(str(e), 200)}",
              file=sys.stderr, flush=True)
        if failed is not None:
            failed[b.id] = retry
        return None
    if not started:
        if failed is not None:
            failed[b.id] = retry
        return None
    return (f"held: {note}: the land started its check (pid {started[0]}, log {started[1]}); it joins the land when green")


def _code_stamp():
    """T-3973: path, mtime and size of every Sampo module on disk: a change means a train merged new code for this land."""
    d = os.path.join(c.PLUGIN_ROOT, "lib", "sampo")
    return tuple((f, s.st_mtime_ns, s.st_size) for f in sorted(os.listdir(d)) if f.endswith(".py")
                 for s in [os.stat(os.path.join(d, f))])


class CodeWatch:
    """T-5735: the code stamp a long-running loop started on, asked at each unit boundary whether Sampo's modules changed
    since. A stamp that can't be read (a module mid-rename) is no change: the next boundary asks again."""

    def __init__(self, stamp=None):
        self.stamp = stamp if stamp is not None else self._read()

    @staticmethod
    def _read():
        try:
            return _code_stamp()
        except OSError:
            return None

    def changed(self):
        now = self._read()
        return now is not None and self.stamp is not None and now != self.stamp


_BOOT_STAMP = CodeWatch._read()  # the code on disk when this process loaded train.py (what it runs, bar what it imports later)


def process_watch():
    """T-5735: the watch of a long-running loop: the stamp taken when train.py was imported, not when the loop began, so
    a merge that landed during the process's own start-up (imports, a first scan) is seen at the first boundary."""
    return CodeWatch(_BOOT_STAMP)


def reexec_on_new_code(watch, execv=None):
    """T-5735: at a unit boundary (never inside one), replace this process by a fresh run of the same command when Sampo's
    own modules changed since `watch` was taken: a pipeline fix lands and the loops already running (the verify pass,
    a watch follow) take it up at their next unit instead of running the old code for hours. The pid stays, so a record
    naming it still finds it alive; the new process takes its own stamp. Returns False (nothing done) when the code
    is unchanged, SAMPO_NO_REEXEC is set, the command can't be rebuilt or the exec fails (an OSError: said once on stderr;
    the watch takes the new stamp, so the loop goes on on the old code and is not retried until the code changes again);
    it only returns True from a stubbed execv."""
    if os.environ.get("SAMPO_NO_REEXEC") or os.environ.get("FOREMAN_NO_REEXEC") or not watch.changed():  # T-3472
        return False
    argv = list(getattr(sys, "orig_argv", None) or [sys.executable, *sys.argv])[1:]  # python's own name first: ours below
    if not argv:
        return False
    for f in (sys.stdout, sys.stderr):
        try:
            f.flush()
        except (OSError, ValueError):
            pass
    try:
        (execv or os.execv)(sys.executable, [sys.executable, *argv])
    except OSError as e:  # a refused exec leaves this process running: on the old code, and asking once, not every round
        watch.stamp = watch._read()
        print(f"sampo: could not restart on new code ({c.fit(c.plain(str(e)), 160)}): going on with the code this "
              f"process started on", file=sys.stderr)
        return False
    return True


def unit_boundary(watch, hold=False):
    """T-5735: the one call a long-running loop makes between its units (the verify pass between records, the watch
    follow between rounds): take up new Sampo code by re-exec, unless `hold` (the loop holds state a restart would lose
    and redo work for). True only from a stubbed exec."""
    return False if hold else reexec_on_new_code(watch)


def start_verify(p, main, owed):
    """T-4718: the background verify a train deferred, started now (once) when the caller owes one: after the ship was
    asked for or ran in line, so the verify's suite runs never take the slots the ship's affected run waits for. `owed`
    is the caller's one-item list, cleared here. It starts when the caller owes one OR a record is still pending/red
    on disk (a land that raised or was killed during its closes never set the flag, but its records stand with no
    runner: a young pending record even holds off the sentinel's own full run). The runner is single (it takes the
    queue's lock), so a second start is harmless. It never raises: the landed lanes and the ship's result must stand."""
    from sampo import lanes
    try:
        if (not owed[0] and not any(r.get("state") in ("pending", "red") for r in lanes.pm_records(p).values())
                and not lanes.pm_conflict_due(p, main)):  # T-5518: nor a conflict whose trunk moved since it was checked
            return
        owed[0] = False
        lanes.pm_spawn(p, main)
    except Exception as e:  # noqa: BLE001 — a failed spawn leaves the records pending: the next train or verify takes them
        with contextlib.suppress(Exception):
            c.log_event(p, "postmerge_spawn_failed", data={"why": c.fit(str(e), 200)})


CLOSE_POLL_S = 3.0  # T-5368: a land waiting on its closes looks for a lane named --first (one accepted is) this often
RESOLVE_WAIT_S = 20 * 60  # T-6102: a land with nothing else to train waits this long for a conflict park's resolve, at most
LOCK_RETRIES = 3  # T-5793: a train refused because a close held trunk is tried again this many times in a row, then the land stops
LOCK_FAST_S = 30.0  # T-5793: a refusal after a full close wait (CLOSE_WAIT_S) is tried again once, never three times: that was an hour
CLOSE_RETRIES = 2  # a close whose trunk moved under its run (a train's fast-forward) runs again this many times, then waits
TREE_AGAIN = 10  # T-6801: rounds a close refused only for a moved trunk goes round on the closer, after the trains (then a hand close)


class _Closer:
    """T-5368: a land's closes run on this thread, one at a time, so a train never waits for one: 2026-11-21 a land's
    closes took 30 to 100 s each for an hour, between its trains, and four lanes accepted meanwhile waited for them. The
    land puts ids on the queue and goes on training; its end waits for the queue (idle), looking for new lanes meanwhile.
    `work(ids)` is the land's close and never raises. A close whose commit waits for a running train (`holding`)
    goes to `later`, back on the queue when the train ends (hold(False))."""

    def __init__(self, par=1):
        self.cv = threading.Condition()
        self.work = None
        self.q, self.later, self.thread = [], [], None
        self.holding = self.stopped = False
        self.only = None  # trim(keep): the ids that may still close (None: any)
        self.fast = set()  # T-5873: ids whose close passed its criteria and waits only for its commit (after_train)
        self.spent = 0.0  # T-5935: seconds the work has run in all: a train's closes phase is the growth over its span
        # T-5912: the leftovers (merged and open before the land) close beside the train's own lanes, up to `par` at once:
        # the worker thread takes any batch, the extra ones (par - 1 at most) only a leftover's, and none starts until one
        # leftover has finished (its close recorded the gate pass on trunk's code that the others' closes then reuse)
        self.par, self.extra, self.left, self.left_ran = max(1, par), 0, set(), 0

    def _wake(self):  # under cv
        if self.stopped:
            return
        if self.thread is None and self.q:
            self.thread = threading.Thread(target=self._run, name="sampo-land-closes", daemon=True)
            self.thread.start()
        more = sum(1 for ids in self.q if self.left.issuperset(ids))
        while self.left_ran and self.extra < self.par - 1 and more > 0:  # a thread that finds none left ends at once
            self.extra += 1
            more -= 1
            threading.Thread(target=self._run, args=(True,), name="sampo-land-leftover-closes", daemon=True).start()

    def set_par(self, par):
        """The most closes at once, asked again (the host's load changes in an hour): extra threads start at once when
        a leftover has already passed."""
        with self.cv:
            self.par = max(1, par)
            self._wake()

    def put(self, ids, front=False, left=False):
        """ids close next (front: before what is queued, a train's own lanes before the leftovers) or last. `left`: a
        leftover's close (T-5912), which may run beside another."""
        ids = [t for t in ids if self.only is None or t in self.only]
        if ids:
            with self.cv:
                if left:
                    self.left.update(ids)
                self.q.insert(0, ids) if front else self.q.append(ids)
                self._wake()

    def hold(self, on):
        """A train is running (on): a close's commit waits for it in `later`; its end puts them back."""
        with self.cv:
            self.holding = on
            if not on and self.later:
                self.q[:0] = self.later  # T-5873: proven, waiting only for their commit: fast, so they go first
                self.later = []
                self._wake()

    def after_train(self, ids):
        with self.cv:
            ids = [t for t in ids if self.only is None or t in self.only]
            if not ids:
                return
            self.fast.update(ids)  # T-5873: proven: only the commit is owed (a restart's drain runs these, nothing else)
            if self.holding:
                self.later.append(list(ids))
            else:  # the train ended meanwhile
                self.q.append(list(ids))
                self._wake()

    def _run(self, extra=False):
        while True:
            with self.cv:
                at = next((i for i, ids in enumerate(self.q) if not extra or self.left.issuperset(ids)), None)
                if self.stopped or at is None:
                    if extra:
                        self.extra -= 1
                    else:
                        self.thread = None
                    self.cv.notify_all()
                    return
                ids = self.q.pop(at)
                self.fast.difference_update(ids)  # before the work: its own commit wait puts them back (after_train)
            t_work = time.monotonic()
            passed = False
            try:
                passed = bool(self.work(ids))
            except Exception as e:  # noqa: BLE001 — the work reports its own; one batch never ends the worker
                print(f"sampo lane land: a close batch failed: {type(e).__name__}: {c.fit(str(e), 200)}", file=sys.stderr, flush=True)
            self.spent += time.monotonic() - t_work
            with self.cv:
                if passed and self.left.issuperset(ids):
                    self.left_ran += 1
                    self._wake()  # a leftover's close passed (its gate pass is recorded): the others may run beside each other now
                self.cv.notify_all()

    def idle(self):
        with self.cv:
            return self.thread is None and not self.extra and not self.q and not self.later

    def wait(self, timeout):
        with self.cv:
            if self.thread is not None or self.extra:
                self.cv.wait(timeout)

    def trim(self, keep):
        """T-5793: the land stops: only the ids in `keep` (the lanes this land merged) close from now; the running batch
        finishes, and no other lane's close starts, not even one a train's end puts back. The ids dropped (queued, or
        held for the train's end), for the caller to name."""
        keep = set(keep)
        with self.cv:
            self.only = keep
            dropped = [t for ids in self.q + self.later for t in ids if t not in keep]
            self.q = [x for x in ([t for t in ids if t in keep] for ids in self.q) if x]
            self.later = [x for x in ([t for t in ids if t in keep] for ids in self.later) if x]
            return dropped

    def stop(self):
        """No batch begins from now (the running one finishes): what was queued, for the caller to say or leave."""
        with self.cv:
            self.stopped = True
            dropped = [t for ids in self.q + self.later for t in ids]
            self.q, self.later = [], []
            return dropped

    def drain(self, budget):
        """T-5873: the land restarts on new code: only the proven closes (`fast`: their criteria passed, only their commit
        is owed: a train's end put them first) still run, until the closer is idle or `budget` seconds pass; then it stops
        (the running batch finishes). The rest of the queue is not waited for: the successor queues every merged-and-open
        lane at its start (30 to 100 s each: sixty of them would hold every restart for the whole budget). The ids not
        closed, for the caller to say: each is merged and open for the next land."""
        end = time.monotonic() + budget
        with self.cv:
            if self.later and not self.holding:
                self.q[:0], self.later = self.later, []
                self._wake()
            skipped = [t for ids in self.q if not self.fast.issuperset(ids) for t in ids]
            self.q = [ids for ids in self.q if self.fast.issuperset(ids)]
            while not self.idle() and (left := end - time.monotonic()) > 0:
                self.cv.wait(min(left, 1.0))
        return skipped + self.stop()

    def join(self):
        with self.cv:
            while self.thread is not None or self.extra:
                self.cv.wait(1.0)


LEFTOVER_CLOSERS = 3  # T-5912: the most leftover closes that run at once (one per 4 cores the host has idle, at least one)


def _close_par(p=None):
    """T-5912: how many leftover closes may run at once: one per 4 cores that are idle now (the load average's one-minute
    figure against the CPU count), 1 to LEFTOVER_CLOSERS. The host is shared (up to ~100 agents): a loaded one gets one.
    T-5444: a live land's close is light (the behind suite judges the merge, the close waives its affected re-run), so
    its leftovers run LEFTOVER_CLOSERS at once whatever the load: at load 25-50 on 16 CPUs the budget gave one, and 100
    leftovers closed one at a time, 25-47 s each."""
    if p is not None and live_mode(p):
        return LEFTOVER_CLOSERS
    try:
        room = (os.cpu_count() or 4) - os.getloadavg()[0]
    except (OSError, AttributeError):
        room = 4
    return max(1, min(LEFTOVER_CLOSERS, int(room // 4)))


def _land(p, main, batch, then=(), at=None):
    """T-4718: the trains defer their background verify; it starts after the ship (or, whatever happens, at the end)."""
    owed = [False]
    closer = _Closer(_close_par(p))
    try:
        return _land_trains(p, main, batch, owed, closer, then, at)
    finally:
        closer.stop()  # T-5368: a land that raised leaves its queued closes to the next land (merged and open: it finds them)
        closer.join()
        start_verify(p, main, owed)


def _land_trains(p, main, batch, owed, closer=None, then=(), at=None):
    from sampo import cli
    from sampo import lanes
    closer = closer or _Closer()
    asked_batch = batch  # T-5848: the --batch the user gave (None: the default, which never caps a live train led by express lanes)
    batch = batch or c.TRAIN_BATCH
    code = CodeWatch()  # the code this land started on: T-5735 asked at each train boundary like the loops' unit boundaries
    from sampo import measure
    measure.note_pipeline_used(p)  # T-5735: this land runs on every pipeline fix merged before it started
    briefs = c.load_briefs(p)
    branch = _git(main, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip() or "HEAD"

    def tip(b):
        return _git(main, "rev-parse", "--verify", "-q",
                    f"{b.meta.get('lane_branch') or 'foreman/' + b.id}^{{commit}}").stdout.strip()
    def merged(b):
        # T-5861: a lane the accept reviewed at its tip, that a stacked lane's merge carried to trunk, is merged too
        # (lanes.landed, shared with the fix-session gate and the pilot's repair: T-7964)
        return b.meta.get("lane") and lanes.landed(main, b)
    # a land cut short (or a train by hand) left these merged and open: they only need their close
    landed = [b.id for b in briefs if b.status not in c.CLOSED and merged(b)]
    earlier = list(landed)  # T-5883: merged before this run: closed here, never counted among the lanes its trains landed
    # T-3969: closed already, its merged lane still on disk: _close's done branch removes it
    gone = [b.id for b in briefs if b.status == "done" and os.path.isdir(b.meta.get("lane") or "") and merged(b)]
    parked, ready, trains, stopped, stale, restart = [], [], 0, "", set(), False
    closed, hand, shipped = [], [], None
    settled = []  # T-5535: the closes that settled a gap of their own (the summary's "N settled")
    by, tested = {}, {}  # T-3994: each lane's brief, and the tip each verdict judged (a park holds only that tip)
    resolving = {}  # T-6102: a conflict park's lane -> the tip it parked at; a new commit after the lane pilot's resolve brings it back
    pipes = set()  # T-5735: the sorted lanes whose diff touches the pipeline (express, whatever their type)
    judges = set()  # T-10627: of those, the ones that change the train's own judging code (JUDGE_PATHS)
    times, background, asked = [], not os.environ.get("FOREMAN_NO_BACKGROUND") and not c.panicked(), False
    ship_failed = None  # the newest request's failure to start a ship (None once a later one started or joined)
    own_ship = False  # T-6858: a ship this land started (awaited at its end); a join of another land's ship is not
    land_id = f"{os.getpid()}-{int(time.time())}"
    if (rec := ship_last(p)) and not rec.get("seen"):  # T-4239: the end of a ship that outlived its land
        print(f"sampo lane land: the earlier ship ended at {time.strftime('%H:%M:%S', time.localtime(rec['end']))} "
              f"({rec['grant']}'s grant): {rec['line']}", file=sys.stderr, flush=True)
        with contextlib.suppress(OSError):
            c.write_atomic(os.path.join(p.dir, "ship-last.json"), json.dumps({**rec, "seen": True}))

    def ship(final):  # T-4239: where nothing runs detached the ship is in line, as before; else it is asked for
        nonlocal asked, ship_failed, own_ship
        if not background:
            return _ship(p, not final, main)
        got = _ship_request(p, main, final)
        if got:
            kind, m = got
            asked, ship_failed = kind in ("started", "joined"), (None if kind in ("started", "joined") else str(m))
            own_ship = own_ship or kind == "started"  # T-6858
            print("sampo lane land: " + (f"ship started (pid {m['pid']}, log {m['log']})" if kind == "started" else
                  f"ship joined for {m.get('want', '')[:9]}: the running ship goes again when it is done"
                  if kind == "joined" else f"ship not started: {m}"), file=sys.stderr, flush=True)
        return None

    queued = set()  # T-5368: the ids put on the closer (once each)
    redwait, red_look, drained = {}, [0.0], [False]  # T-5912: {leftover: classes} skipped as red on trunk; next look; drained
    red_tip = {}  # T-6822: {leftover: its lane's tip when skipped}: a new commit on the lane may be the fix, so it closes again
    fixwait, freed = {}, set()  # T-5791: {task: the express FIX its close waits for}, and the (task, FIX) pairs released
    tree_again = {}  # T-6801: {task: the rounds its close was refused only because trunk moved under it}

    def ensure_pm():  # T-5791: a pending behind verify with no runner gets one; never costs the land anything
        try:
            lanes.pm_ensure(p, main)
        except Exception as e:  # noqa: BLE001 — a safety net's own failure is said, never raised into the land
            print(f"sampo lane land: post-merge runner check failed: {type(e).__name__}: {c.fit(str(e), 160)}",
                  file=sys.stderr, flush=True)

    def retry(tid, why):  # on the closer's thread: a refusal that is no verdict on the task goes round again
        # (a moved trunk is _close's own retry, CLOSE_RETRIES reruns in all: one layer, not one on top of the other)
        if why.startswith(COMMIT_WAIT) and closer.holding:  # its proof stands: the train's end commits it
            closer.after_train([tid])
            return True
        # T-6801: trunk moved under its run more times than _close reruns it at once (a train lands beside it, the trains
        # go on): it goes round again on this closer, after them, so the land closes it rather than leaving it for a hand
        # close; TREE_AGAIN rounds in all, then the hand close as before
        if then and cli.TREE_MOVED in why and tree_again.get(tid, 0) < TREE_AGAIN:  # only a --then-train land: others keep the hand close
            tree_again[tid] = tree_again.get(tid, 0) + 1
            closer.put([tid])
            return True
        # T-5791: refused only for the classes an open express trunk-red FIX owns: it waits for that FIX's landing,
        # once per FIX (a close that fails again after the FIX landed is a verdict, left for a hand close)
        if (fid := _fix_open(p, why, tid)) and (tid, fid) not in freed and _fix_wait(p, main, tid, why):
            fixwait[tid] = fid
            print(f"sampo lane land: {tid}: its close waits for {fid} (an express trunk-red FIX) to land", file=sys.stderr, flush=True)
            return True
        # T-6137: a refusal that names only classes red on trunk would be retried at every train boundary and fail the same
        # way: it waits in redwait (not queued again), and look_red queues it once those classes go green
        if named := _red_retry(p, main, tid, why):
            redwait[tid], red_tip[tid] = named, _skip_tip(p, tid)
            print(f"sampo lane land: {tid}: close skipped: its refusal names only classes red on trunk "
                  f"({c.joinmore(sorted(named), 6)}): it closes again when they go green", file=sys.stderr, flush=True)
            return True
        return False

    def close(ids):  # T-3796: each lane closes once its train lands it, not after the whole pile has trained
        """True when a close passed its criteria (closed, or proven and waiting only for its commit: closer.fast): the
        gate pass it recorded on trunk's code is one the other closes reuse (T-5912)."""
        passed = False
        for tid in ids:  # T-5368: on the closer's thread, whose queue the trains' boundaries and the land's end feed
            if closer.stopped:  # a restart: what is not closed yet is merged and open, the next land finds it
                break
            if closer.only is not None and tid not in closer.only:  # T-5793: a stopped land closes only its own lanes
                continue
            try:
                done, left_ = close_landed(p, main, [tid], settled=settled, again=retry,
                                           commit_wait=lambda: 1.0 if closer.holding else None)
            except Exception as e:  # noqa: BLE001 — close_landed keeps each lane's own; this is all it could not
                done, left_ = [], [(tid, f"{type(e).__name__}: {e}")]
            passed = passed or bool(done) or tid in closer.fast
            closed.extend(done)
            hand.extend(left_)
        return passed
    closer.work = close

    def wait_closes():
        """T-5368: the trains are done and the closes are not: wait for them, but a lane named --first (a lane accepted
        meanwhile is) trains at once, its gate running beside the closes. True when one came, False once the closes are done."""
        while not closer.idle():
            ensure_pm()  # T-5791: the closes may wait for hours: each poll asks (pm_ensure's own gap limits the spawns)
            look_red()  # T-5912: a leftover skipped for a trunk red whose classes went green closes meanwhile
            closer.wait(CLOSE_POLL_S)
            if first_ids(p, peek=True):
                return True
        return bool(first_ids(p, peek=True))

    def to_close(ids, front=False, leftover=False):
        todo = [t for t in ids if t not in queued and t not in fixwait and t not in redwait]
        queued.update(todo)
        closer.put(todo, front, left=leftover)

    def drain_left():
        """T-5912: the leftovers go on the closer now: after the first train's merges (or at once when none trains), never
        in front of it. One batch each: a stop's trim and a restart's drain act between batches. A leftover the closer
        has already is not queued twice."""
        drained[0] = True
        closer.set_par(_close_par(p))  # the load at the drain, not at the land's start: a land lasts hours
        for t in left:
            to_close([t], leftover=True)

    def look_red(force=False):
        """T-5912: the leftovers skipped for classes red on trunk, looked at again (at most every KNOWN_RED_POLL_S unless
        `force`): one whose classes are not all red on trunk now (fixed, or its inputs changed) closes after all; it is said."""
        if not redwait or (not force and time.monotonic() < red_look[0]):
            return False
        red_look[0] = time.monotonic() + KNOWN_RED_POLL_S
        still = _red_waiting(p, main, list(redwait))
        moved = {t for t in redwait if _skip_tip(p, t) != red_tip.get(t)}  # T-6822: a new commit on the lane may be the fix
        out = [t for t in list(redwait) if t not in still or t in moved]
        for t in out:
            redwait.pop(t)
            red_tip.pop(t, None)
            why = ("its lane has a new commit" if t in moved
                   else "its failing classes are no longer red on trunk")
            print(f"sampo lane land: {t}: {why}: the close is queued again", file=sys.stderr, flush=True)
        if drained[0]:  # before the leftovers' own drain, drain_left queues them with the rest
            to_close(out, leftover=True)
        return bool(out)

    def release_waiting():
        """T-5791: the closes whose express FIX has landed (or closed) go on the closer again; True when any did."""
        out = [t for t in list(fixwait) if _fix_released(p, main, t, landed)]
        for t in out:
            freed.add((t, fixwait.pop(t)))
            queued.discard(t)
            print(f"sampo lane land: {t}: its FIX landed: the close is queued again", file=sys.stderr, flush=True)
        if out:
            to_close(out, front=True)
        return bool(out)

    marked = {}  # T-5852: {lane: (why, tip)} of each park already on the brief: the end pass marks only the rest

    def mark_park(i, w, at=None):
        """T-5852: the lane's lane_stop and Log line, written when the lane is parked, not at the land's end: a continuous
        land parked four lanes at 07:20 and they had no lane_stop at 07:54, so `sampo lane recover` and the lane pilot
        refused them as "builder may be working". A park already marked for the same reason at the same tip is not
        written again (no second Log line); a failed write is left for the end pass, which marks what `marked` lacks.
        `at` is the tip the park is for (T-10182: a held lane has no tested tip); else the tip the sort tested."""
        tip_ = at or tested.get(i, "")
        if marked.get(i) == (w, tip_):
            return
        kind, arg = _park_kind(w)
        lanes.stop_mark(p, i, kind, arg, log=f"land: parked: {c.fit(w, 300)}", tip=tip_, files=clash_files(w))
        marked[i] = (w, tip_)

    def note_park(pairs, at=None):  # T-4252: one line per lane left out, as it happens; plain() keeps a gate's output to one line
        for i, w in pairs:
            print(f"sampo lane land: parked {i}: {c.fit(c.plain(w), 400)}", file=sys.stderr, flush=True)
            try:  # T-5852: marked at once; a lane that can't be marked never costs the land its other lanes
                mark_park(i, w, at)
            except Exception as e:
                print(f"sampo lane land: {i}: its park is not marked yet: {c.fit(c.plain(str(e)), 160)}", file=sys.stderr, flush=True)
                continue  # unmarked: the pilot would see no park; the end pass marks it and asks
            if _park_kind(w)[0] == "conflict":  # T-5876: the resolver starts now, not 30 to 60 minutes later at the land's end
                resolving[i] = at or tested.get(i, "")  # T-6102: the land takes the lane back when its resolve commits
                _pilot_parks(p, [(i, w)], tick=False)  # (never raises into the land; the end pass asks again and ticks)

    clash_seen = {}  # T-10182: {lane: (its tip, trunk's HEAD) its trunk clash was last read at}: one merge-tree per pair

    def held_clash(b, sha):
        """T-10182: a held lane that conflicts with trunk gets its conflict park now (lane_stop, `lane say merge-trunk`, the
        resolver), not never: sort leaves a held lane out before its clash check, so a lane that waited on its review or
        its check never had a conflict record (T-9032: 6 trunk conflicts). The park is what the ready path records."""
        if not sha:
            return
        try:  # T-10182 review: any error (a hung merge-tree included) skips this one lane; the land goes on
            head = _git(main, "rev-parse", "HEAD").stdout.strip()
            if clash_seen.get(b.id) == (sha, head):
                return
            clash_seen[b.id] = (sha, head)  # stamped before the read: a hung or failed one is not retried each pass
            refused = _refused_clash(main, "HEAD", sha, timeout=60)
        except Exception as e:  # the lane stays held and unparked (fails closed) until the next trunk move
            print(f"sampo lane land: {b.id}: its trunk clash was not read: {type(e).__name__}: {c.fit(str(e), 160)}",
                  file=sys.stderr, flush=True)
            return
        if refused:
            files, why = refused
            note_park([(b.id, f"conflicts with {branch}" + (f": {c.joinmore(files, 8)}" if files else "")
                        + (f" ({why})" if why else ""))], at=sha)

    pilot_asked, review_memo = set(), {}  # T-5968: lanes whose review the land asked the lane pilot for; one review look per lane and tip
    held = set()  # T-4767: lanes the check hold left out: read again when a train starts or one is named --first
    held_why = {}  # T-4013: lane -> the hold's line when it was left out (read with `held` only)
    dead_said = set()  # T-9372: (lane, tip) pairs whose dead changes ask the land has already named: held, not named again each pass
    def dead_named(b, sha):
        """T-9372, T-9431: whether a dead changes ask at `sha` was already named. The brief keeps the tip it was named at
        (dead_ask_said), so a later land run (another process: the train's own runs each start fresh) holds it silently;
        a new tip is named again. Read only: name_dead stamps it."""
        if (b.id, sha) in dead_said or str(b.meta.get("dead_ask_said") or "") == sha:
            dead_said.add((b.id, sha))
            return True
        return False

    def named_dead(b, sha):
        """T-9372, T-9431: named once per tip: True when it was already named; else stamps it (name_dead) and returns False."""
        if dead_named(b, sha):
            return True
        name_dead(b, sha)
        return False

    def name_dead(b, sha):
        """T-9372, T-9431: stamps the brief with the tip its dead changes ask was named at (dead_ask_said)."""
        b.meta["dead_ask_said"] = sha
        try:  # `b` is this pass's snapshot: the stamp goes on a fresh read under the project lock, never undoing a newer write
            with c.lock(p.dir, timeout=5):
                nb = c.find_brief(p, b.id)
                if nb is not None and str(nb.meta.get("dead_ask_said") or "") != sha:
                    nb.meta["dead_ask_said"] = sha
                    c.save_brief(p, nb, touch=False)
        except (OSError, c.LockTimeout) as e:  # the stamp is a convenience: a busy lock or a brief that can't be written never stops the land
            print(f"sampo lane land: {b.id}: its dead-ask stamp was not saved: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
        dead_said.add((b.id, sha))
    checking, mine = set(), set()  # T-5561: lanes whose check this land started, and those still running (or waiting for a
    # slot): a land with nothing else to train waits for the second set
    failed, census = {}, []  # T-5561 review: lane -> when a check that would not start may be tried again; the running checks, counted once per poll
    capped = set()  # T-5691: stale lanes the LAND_CHECKS cap holds back: the land waits and re-polls them, even with nothing to train

    def running():
        if not census:
            census.append(_live_checks(p))
        return census[0]

    def hold(b):
        """T-4767's hold, and T-5561: a stale lane with no check at its tip gets its check started here (not in a no-background
        or paused land: those hold it as before); `checking` follows the lanes whose check is in flight."""
        sha = tip(b)
        why = _lane_hold(p, b, sha, main, review_memo)
        reviewing = False
        if why and why.startswith(lanes.REVIEW_HELD):  # T-5968: the pilot is asked (once per land); the line says what became of it
            # T-9372: a dead changes ask is held with no ask, pass after pass. T-10182: a delta ask (the builder committed
            # after the accept) is asked once per tip: the tip is stamped only when the ask is made (reviewing), so a land
            # where the pilot was off or not started asks again on its next pass instead of holding the lane with no owner
            delta = lanes._committed_after_accept(b, sha)
            if lanes.dead_changes_ask(b, sha) or (delta and dead_named(b, sha)):
                why = lanes.DEAD_ASK_HELD
            else:
                note, reviewing = _review_ask(p, b, sha, background, pilot_asked)
                if delta and reviewing:
                    name_dead(b, sha)
                why += note
        # live mode trains a stale lane at once with its note (sort): the land does not wait hours for a niced check there
        capped.discard(b.id)
        if (background and not live_mode(p) and failed.get(b.id, 0) <= time.monotonic()
                and (why is None or why.startswith("held: no passing affected check"))):
            if got := _stale_start(p, b, main, sha, failed, running):
                mine.add(b.id)  # only the checks this land started are waited for: an accept's check joins by its own queueing
                if "the land started its check" in got:
                    census[:] = [running() + 1]
                elif "checks run already" in got:  # T-5691: held by the cap: the wait keeps polling it until a slot frees
                    capped.add(b.id)
                why = got
        if reviewing or b.id in capped or (why and b.id in mine and (why.startswith(("held: check running", "held: check queued", "held: shape queued"))
                                                   or "predates the lane tip" in why)):
            checking.add(b.id)  # T-5968: and a lane whose review is in flight: a land of only those waits for its pilot
        else:
            checking.discard(b.id)
        return why

    def sort(bs):  # a conflict never costs a criteria or gate run (an old git without merge-tree: no check)
        for b in sorted(bs, key=lambda x: land_key(x, pipeline_lane(main, tip(x)))):  # T-5735: a pipeline fix leads
            if why := hold(b):  # T-4286: its check is running, red or cut off at this tip: left out; T-4767: no passing check at the tip at all; T-5561: a stale lane's check is started
                if held_why.get(b.id) != why and (why != lanes.DEAD_ASK_HELD or not named_dead(b, tip(b))):  # T-5362 (5): once per reason, not per sort pass; T-9372: a dead changes ask is named once per tip, then held silently
                    print(f"sampo lane land: {b.id}: {why}", file=sys.stderr, flush=True)
                held.add(b.id)
                held_why[b.id] = why
                held_clash(b, tip(b))  # T-10182: a held lane that conflicts with trunk is recorded as a park, as a ready one is
                continue
            held.discard(b.id)
            by[b.id], tested[b.id] = b, tip(b)
            pipes.discard(b.id)
            judges.discard(b.id)
            if pipeline_lane(main, tested[b.id]):
                pipes.add(b.id)
                if judge_lane(main, tested[b.id]):
                    judges.add(b.id)
            if refused := _refused_clash(main, "HEAD", tested[b.id] or "HEAD"):  # T-4375, T-5937: a map clash and a .py insertion are the train's to merge
                files, why = refused
                parked.append((b.id, f"conflicts with {branch}" + (f": {c.joinmore(files, 8)}" if files else "")
                               + (f" ({why})" if why else "")))
                note_park(parked[-1:])  # T-4252: said now, not at the land's end
            else:
                ready.append(b.id)
                if why := _stale_affected(b, tip(b), main):  # T-3963: trains after the fresh ones, still lands
                    stale.add(b.id)
                    print(f"sampo lane land: {b.id}: {why}", file=sys.stderr, flush=True)
                # T-3819: said before the trains, so the lines are added while they run; T-7329: lines the land drafts
                # itself are no refusal, unless another gap is (then all are named)
                lane_at = (b.meta.get("lane") or "", b.meta.get("base") or "")  # T-7957: what the land drafts from
                if (gaps := _close_gaps(b)) and not all(_lands_drafts(g, *lane_at) for g in gaps):
                    proof = [g for g in gaps if g.startswith("no red→green proof")]  # T-4209: recorded in the lane, not a Close field
                    fields = [g for g in gaps if g not in proof]
                    said = "; ".join(fields) + (" (add the lines to its Close fields before its train ends)" if fields else "")
                    print(f"sampo lane land: {b.id} lands but its close will be refused: "
                          + "; ".join(x for x in (said, *proof) if x), file=sys.stderr, flush=True)
        ready.sort(key=lambda t: t in stale)  # stable: fresh lanes first, each group in land order
    def recheck(ids):
        """T-4767: `ids` without the lanes the hold now catches: sort read it at the land's start, and a lane that waits
        for a later train (each one is minutes of gate) may since have a new commit with no check at it, or a check that
        ended red. A dropped lane is said, not parked: it joins again once its check is clean (readmit), else the next land."""
        now, keep = {b.id: b for b in c.load_briefs(p)}, []
        for t in ids:
            b = now.get(t)
            if b and (why := hold(b)):
                if why != lanes.DEAD_ASK_HELD or not named_dead(b, tip(b)):  # T-9431: named once per tip, as in sort
                    print(f"sampo lane land: {t}: {why}", file=sys.stderr, flush=True)
                held.add(t)
                held_why[t] = why
                held_clash(b, tip(b))  # T-10182: as in sort
            else:
                keep.append(t)
        return keep

    def readmit():
        """T-4767 review: the held lanes whose check is clean now (a hand check or an accept finished while a train ran)
        are sorted in, as the held line promises. Said once: a lane still held is not printed again."""
        now = c.load_briefs(p)
        census[:] = [_live_checks(p, now)]  # once for the poll, not per stale lane
        back = set()
        for b in now:
            if b.id not in held:
                continue
            flying = b.id in checking
            if not (why := hold(b)):
                back.add(b.id)
            elif flying and b.id not in checking:  # T-5561: its check ended and still holds it (red, cut off): said once
                print(f"sampo lane land: {b.id}: {why}", file=sys.stderr, flush=True)
        back &= set(lanes.awaiting_merge(p, now, 0, fresh=True))
        sort(b for b in now if b.id in back)
        census.clear()

    def wait_checks():
        """T-5561: nothing is ready and held lanes' checks run (the land started them): wait, bounded by STALE_WAIT_S, for
        one to end green and join. True when a lane is ready, a close waiting for its FIX was released or a lane was named
        --first; False when none is in flight (or the wait ran out). The cheap looks come every CLOSE_POLL_S, the held
        lanes' read (every brief loaded) every STALE_POLL_S."""
        end = time.monotonic() + STALE_WAIT_S
        again = 0.0
        while (checking or capped) and time.monotonic() < end and not c.panicked():  # T-5691: a cap-held lane is waited for too
            ensure_pm()
            time.sleep(CLOSE_POLL_S)
            if release_waiting():
                return True
            if time.monotonic() >= again:
                again = time.monotonic() + STALE_POLL_S
                readmit()
            if ready or first_ids(p, peek=True):
                return True
        return False
    resolve_end = [None]  # T-6102: the wait's deadline, set at its first entry: the bound counts across the trains it yields to

    def resolve_back():
        """T-6102: a conflict park the lane pilot resolved (a commit on the lane since it parked) joins this land's queue again,
        sorted as any lane is (its check at the new tip, its clash with trunk), and trains in the next train with no lead call.
        The headless resolve may still be running: with nothing else ready the land waits for it, up to RESOLVE_WAIT_S. A
        resolve still running at that bound stays parked (the pilot's own re-queue or the next land picks it up). A lane
        accepted meanwhile does not wait for it: the wait ends at once, the loop trains that work, and checks this again on
        its next pass (`resolving` kept). A park the pilot gave up on (no new commit) stays parked: its hand row names both
        sides' hunks. True when a lane came back or other work waits."""
        from sampo import pilotsig
        if resolve_end[0] is None:
            resolve_end[0] = time.monotonic() + RESOLVE_WAIT_S
        while resolving and time.monotonic() < resolve_end[0] and not c.panicked():
            now = {b.id: b for b in c.load_briefs(p)}
            if not any(t in now and pilotsig.held(now[t]) for t in resolving):
                break
            if ready or first_ids(p, peek=True):  # T-6102 review: other work is not held back by a resolve
                return True
            ensure_pm()
            time.sleep(CLOSE_POLL_S)
        resolve_end[0] = None  # the wait is over (the bound, the resolve's end, or a stop): a later park starts its own
        now = {b.id: b for b in c.load_briefs(p)}
        back = [t for t, at in resolving.items() if t in now and not pilotsig.held(now[t]) and tip(now[t]) != at]
        resolving.clear()  # a park the pilot is still running on (the bound ran out) is said as parked; a later park re-adds it
        if not back:
            return False
        parked[:] = [x for x in parked if x[0] not in back]
        print(f"sampo lane land: {', '.join(back)}: resolved by the lane pilot: back in the queue", file=sys.stderr, flush=True)
        sort(now[t] for t in back)
        return bool(ready)

    fresh, fresh_at, fresh_start = {}, {}, [""]  # T-10727: the sweep's memo; {lane: (tip, head) its own tests were judged at}; the land's first head

    def park_fresh(t, why, sha):
        """T-10727: lane `t`, waiting in the queue, is parked now (marked, said, its resolver asked when the reason is a
        conflict: note_park, which the user's pilot switch silences), not at its train's turn."""
        tested[t] = sha  # the park holds the tip it was judged at
        parked.append((t, why))
        if t in ready:
            ready.remove(t)
        note_park(parked[-1:], at=sha)

    def fresh_rerun(head):
        """T-10727: a waiting lane whose own test modules depend on a file the land changed since the lane's tests last
        stood (the land's first head, then the head they were judged at) reruns those modules on trunk's head with the
        lane merged in, before its train: green or no verdict leaves it waiting (the train's gates judge it); red parks it
        with the failing classes named (a refusal: no conflict, no resolver). Bounded: FRESH_RERUNS lanes and
        FRESH_RERUN_S seconds in all, per pass; a lane the bound did not reach is looked at in the next."""
        end, n = time.monotonic() + FRESH_RERUN_S, 0
        for t in list(ready):
            if n >= FRESH_RERUNS or time.monotonic() >= end:
                break
            if t not in by:
                continue
            s = tip(by[t])
            was = fresh_at.get(t)
            if was == (s, head):
                continue
            since = was[1] if was and was[0] == s else fresh_start[0]
            fresh_at[t] = (s, head)  # stamped before the work: a pair is judged once
            if not since or since == head:
                continue
            mods = _fresh_modules(p, main, by[t], s, since, head)
            if not mods:
                continue
            n += 1
            verdict, classes = _fresh_run(p, main, by[t], s, head, mods, limit=max(30, int(end - time.monotonic())))
            print(f"sampo lane land: {t}: its own tests ({c.joinmore(mods, 4)}) on the merged tree: {verdict}"
                  + (f" ({c.joinmore(classes, 6)})" if classes else ""), file=sys.stderr, flush=True)
            if verdict == "red" and classes:
                park_fresh(t, f"its own tests fail on the merged tree: {c.joinmore(classes, 8)}", s)

    def fresh_pass(rerun=True):
        """T-10727: the waiting lanes against trunk's new head, after each train and at the land's end: each ready lane
        is merge-tree checked (lane_fresh.sweep: no checkout, a pair once, a time budget); a conflicting one is parked at
        once and its resolver starts while the next train runs. Held lanes get held_clash's read. Then the reruns of
        the lanes' own tests (not at the end: no train follows). Never raises into the land."""
        from sampo import lane_fresh
        try:
            head = c._git(main, "rev-parse", "HEAD", timeout=10).strip()
            if not head:
                return
            sha = {t: tip(by[t]) for t in ready if t in by}
            for t, files, why in lane_fresh.sweep(
                    list(sha.items()), head, fresh,
                    lambda s: _refused_clash(main, "HEAD", s, timeout=lane_fresh.READ_S),
                    own_files=lambda t, s: lanes.lane_files(main, s, by[t].meta.get("base") or "HEAD"),
                    moved=lambda a, z: _moved(main, a, z)):
                park_fresh(t, lane_fresh.reasons(branch, files, why), sha[t])
            if held:
                now, end = {b.id: b for b in c.load_briefs(p)}, time.monotonic() + lane_fresh.SWEEP_BUDGET_S
                for t in sorted(held):
                    if t in now and time.monotonic() < end:
                        held_clash(now[t], tip(now[t]))
            if rerun and ready:
                fresh_rerun(head)
        except Exception as e:  # noqa: BLE001 — a sweep's own failure is said, never raised into the land
            print(f"sampo lane land: the waiting lanes were not read against trunk: {type(e).__name__}: "
                  f"{c.fit(c.plain(str(e)), 160)}", file=sys.stderr, flush=True)

    lease_wait = set()  # T-8969: lanes this land parked for a builder's lease (its change lands in a leased symbol)

    def lease_back():
        """T-8969: a lane parked for a lease whose lease has ended (judged again, the same test admission makes) joins this
        land's queue at once, sorted as any lane is: the next train of the same land takes it, not the next land. A lane
        still leased stays parked; a lane no longer open leaves the wait. True when a lane came back."""
        now = {b.id: b for b in c.load_briefs(p)}
        lease_wait.intersection_update(now)  # a lane that is gone (closed, removed) leaves the wait
        back = _lease_back(p, sorted(lease_wait), now, main, tip)
        if back:  # only an open lane (awaiting its merge) comes back
            open_ = set(lanes.awaiting_merge(p, list(now.values()), 0, fresh=True))
            back = [t for t in back if t in open_]
        lease_wait.difference_update(back)
        if not back:
            return False
        parked[:] = [x for x in parked if x[0] not in back]
        print(f"sampo lane land: {', '.join(back)}: the lease ended: back in the queue", file=sys.stderr, flush=True)
        sort(now[t] for t in back)
        return True

    left = landed + gone  # merged and open (a train by hand, a land cut short): closed after each train's own (T-3884)
    fixwait.update(_fix_waiting(p, main, left))  # T-5791: an earlier land's closes that wait for their FIX stay out of the closes
    # T-5873: every merged-and-open leftover goes on the closer in the land's first round (not a few per train boundary: a
    # land that restarts after its first train never reached the rest); a close refused before answers from its memo, fast.
    # T-5912: not before the first train (2026-11-22: twenty closes that could not pass ran for an hour in front of it): a
    # leftover whose last close failed only on classes red on trunk waits for them (skipped, said once, looked at again at
    # each train); the others go on the closer once the first train's merges are done (drain_left), up to _close_par at once
    redwait.update(_red_waiting(p, main, [t for t in left if t not in fixwait]))
    red_tip.update({t: _skip_tip(p, t) for t in redwait if t not in red_tip})  # T-6822: the tip these waits were read at
    for t, named in redwait.items():
        print(f"sampo lane land: {t}: close skipped: its last refusal names only classes red on trunk "
              f"({c.joinmore(sorted(named), 6)}): it closes again when they go green", file=sys.stderr, flush=True)
    red_look[0] = time.monotonic() + KNOWN_RED_POLL_S
    waiting = set(lanes.awaiting_merge(p, briefs)) - set(landed)
    sort(x for x in briefs if x.id in waiting)
    seen = set(waiting) | set(landed)
    alone = set()  # T-5023: the express lanes taken from --first, which lead the queue (T-5857, T-6307: they train together, ahead of the ordinary lanes)
    then_set, held_then, then_block = set(then), [], set()  # T-5437: --then-train lanes held out of the queue; the block they train as
    carry = _restart_carry(p)  # T-5023: a restarted land's queue: its lanes are promoted only if they were before
    first_taken = set()  # T-4013: every --first id this land took (`asked` is the ship request's flag, not this)
    retried, slow_retried = 0, False  # T-5793: the train's refusals by a close that held trunk, in a row; one after a long wait
    trained, shelved, said = set(), [], None  # T-5793: the lanes this land merged (not `mine`: the check-start set above); the leftovers a stop left; the train line said

    def halt():
        """T-5793: the land stops: before the train's hold ends (no new close starts in the gap), only the lanes this land
        merged close on (the running batch finishes); the leftovers wait for the next land and are named."""
        shelved[:] = closer.trim(trained)
    while True:
        ensure_pm()  # T-5791: once per train and per idle wait: the safety net behind the landing
        release_waiting()
        jump = first_ids(p)  # T-3796: asked for meanwhile go next, a lane finished since the land began too
        carried, carry = carry, {"ready": [], "alone": []}  # T-5023: the restart's queue counts at the first read only
        first_taken.update(jump)
        moved = {t for t, _ in parked if t in first_taken and tested.get(t) != tip(by[t])}
        if moved:  # T-4013: a --first lane parked on a conflict its tip has since moved past is judged again
            now = c.load_briefs(p)
            again = set(lanes.awaiting_merge(p, now, 0, fresh=True)) & moved  # T-4265: its new tip is seconds old
            parked[:] = [x for x in parked if x[0] not in again]
            sort(b for b in now if b.id in again)
            jump = jump + sorted(again - set(jump))
        if held and (trains or held & set(jump)):  # T-4767: a held lane whose check has turned green since is sorted in
            readmit()
        if lease_wait:  # T-8969: a lane a builder's lease held, its lease ended during the last train: this train takes it
            lease_back()
        if jump:
            late = set()
            if set(jump) - seen:
                now = c.load_briefs(p)
                # T-3824: named, so finished; T-4265: read fresh, its fix may be seconds old
                late = (set(lanes.awaiting_merge(p, now, 0, fresh=True)) - seen) & set(jump)
                sort(b for b in now if b.id in late)
                seen |= late
            front = [t for t in jump if t in ready]
            # T-5023: express lanes lead the queue and train together (T-6307); a restart's queue (first iteration only) carries
            # the lanes that were express then, and no ordinary-by-name lane turns express because it waited there
            fast = [t for t in front if is_express(by[t], t in pipes) and (t not in carried["ready"] or t in carried["alone"])]
            for t in fast:
                if t not in alone:
                    print(f"sampo lane land: {t} is express (performance, security or urgent): it trains next, "
                          + ("first in the train, ahead of the ordinary lanes" if live_mode(p) else "with the other express lanes ready here, ahead of the ordinary lanes"),
                          file=sys.stderr, flush=True)  # T-5857: live, the ordinary lanes ride behind them
            alone.update(fast)
            front = fast + [t for t in front if t not in fast]
            ready = front + [t for t in ready if t not in front]
            if any(t not in front for t in jump):  # (`now` above is a list of briefs; this one a map by id)
                by_id = {b.id: b for b in c.load_briefs(p)}
            for t in (t for t in jump if t not in front):
                why = next((w for i, w in parked if i == t), "")
                print(f"sampo lane land: --first {t}: " + _first_state(by_id.get(t), t, why, landed,
                                                                 held_why.get(t, "") if t in held else ""),
                      file=sys.stderr, flush=True)
        for t in (t for t in ready if t in pipes and t not in alone):  # T-5735: named or not, a pipeline fix is express
            alone.add(t)
            print(f"sampo lane land: {t} touches the pipeline (its own modules): it trains first, "
                  + ("first in the train, ahead of the ordinary lanes" if live_mode(p) else "with the other express lanes ready here, ahead of the ordinary lanes"),
                  file=sys.stderr, flush=True)
        ready.sort(key=lambda t: t not in alone)  # T-5023: stable; a held express lane sorted back in leads again
        if ready and trains:  # T-4767: a lane waits out the trains before it: its check is read again at this one's start
            ready = recheck(ready)
        if any(t in then_set for t in ready):  # T-5437: a --then-train lane waits out the queue, whatever its place
            held_then += [t for t in ready if t in then_set and t not in held_then]
            ready = [t for t in ready if t not in then_set]
        if held_then and (not ready or (at is not None and trains + 1 >= at)):  # T-5437: at the boundary, or after the last train
            print(f"sampo lane land: --then-train {', '.join(held_then)}: they train as one train now"
                  + (f" (before train {trains + 1})" if ready else ""), file=sys.stderr, flush=True)
            ready = held_then + ready
            then_block.update(held_then)
            held_then = []
        if not ready:
            drain_left()  # T-5368: the leftovers close now (T-5912: no train is left to wait for), a lane named meanwhile trains
            if wait_closes() or release_waiting():  # T-5791: a close that waited meanwhile may have its FIX landed already
                continue
            if wait_checks():  # T-5561: a stale lane's check the land started: it trains when that check is green
                continue
            if resolve_back():  # T-6102: a lane the pilot resolved is back in the queue: the next train takes it
                continue
            break
        # T-5444: live, one train for all. T-5023: gated, an express lane at the head leaves the ordinary lanes' train and
        # trains with the express lanes ready here (T-6307: one train, one gate run, capped at the batch); T-5857/T-5932: live the express lanes only lead (sorted first, merged first) and the ordinary
        # ready lanes behind them fill the train: the live default is uncapped (T-5848), an explicit --batch caps it
        # (ordinary-led trains too), and when that batch is no larger than the express count one slot goes to the first
        # ordinary lane, so an express stream never starves the queue (24 ordinary lanes waited out an hour of
        # one-to-three-lane express trains, each with its own gate); a red lane is bisected as in any train
        live = live_mode(p)
        lead = 0  # T-10627: live, the lanes that change the train's own judging code train alone, ahead of every other lane
        if live and judges:
            ready.sort(key=lambda t: t not in judges)  # stable: the order the sort gave inside each group is kept
            lead = next((i for i, t in enumerate(ready) if t not in judges), len(ready))
        if lead:
            cut = max(1, min(asked_batch or lead, lead))
            if said != (trains, tuple(ready[:cut])):  # (said below once a train is announced: a train tried again is not told again)
                print(f"sampo lane land: {', '.join(ready[:cut])} changes the train's own judging code: "
                      "it trains alone in this train, and the land restarts on it to judge the other lanes with the new code",
                      file=sys.stderr, flush=True)
        elif live:
            cut = max(1, min(asked_batch or len(ready), len(ready)))
        elif ready[0] in alone:  # T-6307: gated, the express lanes ready here train together (one gate run), no ordinary lane in it
            cut = max(1, min(batch, next((i for i, t in enumerate(ready) if t not in alone), len(ready))))
        else:
            cut = batch
        if cut < len(ready):  # T-10727: the waiting lanes folded onto one running tip in land order: a lane that clashes with an earlier one trains after it
            try:
                from sampo import lane_fresh
                order, back_ = lane_fresh.fold_order(
                    list(ready), {t: tip(by[t]) for t in ready}, c._git(main, "rev-parse", "HEAD", timeout=10).strip(),
                    alone | judges | first_taken | then_block, lambda run, t_: _fold(main, run, t_), fresh)
                if back_ and order != ready:
                    ready[:] = order
                    print(f"sampo lane land: {', '.join(back_)} clashes with a lane that trains before it (merge-tree): it "
                          "trains after that lane, not beside it", file=sys.stderr, flush=True)
            except Exception as e:  # noqa: BLE001 — the order is a convenience: the train's own split still judges the lanes
                print(f"sampo lane land: the train order was not folded: {type(e).__name__}: {c.fit(c.plain(str(e)), 160)}",
                      file=sys.stderr, flush=True)
        if then_block and ready[0] in then_block:  # T-5437: the then-lanes are one train, whatever --batch says
            cut = max(1, next((i for i, t in enumerate(ready) if t not in then_block), len(ready)))
        ids, ready = ready[:cut], ready[cut:]
        if live and not lead and asked_batch and asked_batch >= 2 and all(t in alone for t in ids):
            if (o := next((i for i, t in enumerate(ready) if t not in alone), None)) is not None:
                # the first ordinary lane takes the train's last slot; the express lane it displaces leads the next train
                ids, ready = ids[:-1] + [ready[o]], ids[-1:] + ready[:o] + ready[o + 1:]
        ids, late = _overlap_split(main, ids, by)  # T-6102: two OVERLAP lanes train in successive passes, the merge between them
        if late:
            ready = late + ready
            print(f"sampo lane land: {', '.join(late)} overlaps a lane of train {trains + 1} (lane list's OVERLAP): "
                  "it trains in the next, after that merge", file=sys.stderr, flush=True)
        if said != (trains, tuple(ids)):  # T-5793: a train tried again is not announced again
            print(f"sampo lane land: train {trains + 1}: {', '.join(ids)}", file=sys.stderr, flush=True)
            said = (trains, tuple(ids))
            if live and (nx := sum(t in alone for t in ids)):  # T-5857: what the train carries
                print(f"sampo lane land: train {trains + 1} carries {nx} express and {len(ids) - nx} ordinary lanes",
                      file=sys.stderr, flush=True)
        tested.update({i: tip(by[i]) for i in ids})  # train() reads the same heads as it starts
        head0 = c._git(main, "rev-parse", "HEAD", timeout=10).strip()  # T-3851: the skills this train adds
        fresh_start[0] = fresh_start[0] or head0  # T-10727: the trunk the waiting lanes' own tests last stood on
        t_train = time.monotonic()
        closes0 = getattr(closer, "spent", 0.0)  # T-5935
        closer.hold(True)  # T-5368: the closes run on, only their commits wait for this train's lock
        try:
            got = train(p, main, ids, defer_verify=True)
            owed[0] = owed[0] or bool(got.get("verify_owed"))
        except c.PolicyError as e:
            if not hasattr(e, "left"):  # a red base, a moved branch: no later batch would land either
                stopped = str(e)  # T-4029: with the red gate's own lines, so nobody reruns it to learn them
                halt()
                break
            got = {"merged": [], "left_out": e.left}
        except c.LockTimeout:
            # T-5793: a close (a hand close's, or this land's own closer's) holding trunk is no other train: tried again
            # after it, a few times; a train that really runs ends the land as before (land again after it)
            # (each wait for a hand close is CLOSE_WAIT_S: a refusal after a long wait is tried again once, not three times)
            slow = time.monotonic() - t_train >= LOCK_FAST_S
            if retried < LOCK_RETRIES and not (slow and slow_retried) and (_closing(p) or _own_closer()):
                retried, slow_retried = retried + 1, slow_retried or slow
                ready = ids + ready
                print(f"sampo lane land: train {trains + 1} waits for a close that holds trunk: tried again "
                      f"({retried}/{LOCK_RETRIES})", file=sys.stderr, flush=True)
                closer.wait(CLOSE_POLL_S)
                continue
            stopped = "a sampo lane train is running: land again after it"
            halt()
            break
        finally:
            closer.hold(False)
        retried, slow_retried = 0, False
        trained.update(got["merged"])
        then_block.difference_update(ids)  # T-5437
        note_park(got["left_out"])  # T-4252: before the next train starts, not in the summary
        if got.get("kept"):  # T-4007: the main checkout's local changes the fast-forward set aside
            print(f"sampo lane land: {got['kept']}", file=sys.stderr, flush=True)
        trains += 1
        for t in got["merged"]:
            if t in pipes:  # T-5735: filed and merged times of a pipeline lane; its first use comes with the next process
                measure.note_pipeline_merged(p, by[t])
        landed += got["merged"]
        parked += got["left_out"]
        lease_wait.update(i for i, w in got["left_out"] if _park_kind(w)[1] == "leased")  # T-8969: judged again at each pass
        times.append(_train_times(p, land_id, trains, got, by, time.monotonic() - t_train,
                                  closes=getattr(closer, "spent", 0.0) - closes0, classes=got.get("classes")))
        to_close(got["merged"], front=True)  # T-5368: on the closer's thread: the next train starts at once
        # T-5873: no leftover slice per train: all of them go on at once; T-5912: after the first train's merges, so that
        # train never waits behind them (the FIX-waiting and red-waiting ones are not: release_waiting, look_red)
        if not drained[0]:
            drain_left()
        look_red()
        fresh_pass()  # T-10727: the lanes still waiting, read against the trunk this train made; a conflict is parked and asked now
        if got["merged"]:
            try:  # a note to the sessions never costs the land
                announce_skills(main, head0, c._git(main, "rev-parse", "HEAD", timeout=10).strip())
            except Exception as e:
                print(f"sampo lane land: new skills not announced: {c.fit(c.plain(str(e)), 160)}", file=sys.stderr)
        # T-4718: the verify starts after the ship asked, never beside it, and (its suite run is one long run with no
        # per-class boundary to yield at) only once no further train of this land is queued: else it would starve the
        # next train's ship again. What is owed waits in `owed`; the land's end starts it whatever happened.
        if got["merged"]:  # T-3849: reaches the remote per train, the grant kept for the next
            try:
                shipped = ship(False) or shipped  # T-4239: asked for, never waited on: the next train starts at once
            finally:
                if not ready:
                    start_verify(p, main, owed)
        elif not ready:
            start_verify(p, main, owed)  # a red merge's revert pass owed by a train that landed nothing
        if ready and code.changed():  # T-3973: the train changed Sampo itself: the rest runs on the new code
            restart = True
            first_ids(p, held_then + ready)  # the restarted land trains them in this order, not re-sorted (T-5437: held too)
            _restart_carry(p, ready, alone)
            break
    if stopped:  # T-5793: said before anything is waited for (the summary comes after the closes' join)
        print(f"sampo lane land: stopped: {stopped}", file=sys.stderr, flush=True)
    if stopped:  # a stopped land's leftovers close at the next land (2026-11-22 it queued every leftover and joined their
        # closes); the lanes this land merged close (halt kept them): the running and the queued ones finish
        rest = shelved + [t for t in left if t not in queued and t not in shelved]
        if rest:
            print(f"sampo lane land: {len(rest)} landed lane(s) left merged and open for the next land: "
                  f"{', '.join(rest)}", file=sys.stderr, flush=True)
    elif restart:  # T-5873: the proven closes (only their commit owed) finish, bounded; the rest closes under the new code
        # (the next land queues every merged-and-open lane after its first train): stop() alone dropped them all, one close per land
        n0 = len(closed)
        dropped = closer.drain(RESTART_CLOSE_S)
        closer.join()
        print(f"sampo lane land: closed {len(closed) - n0} while draining ({len(dropped)} left for the next land)",
              file=sys.stderr, flush=True)
    else:
        drain_left()  # (a land that ended before any train: the leftovers close now)
        look_red(force=True)  # one last look: a class gone green since the land began closes its leftover too
    closer.join()  # T-5368: the land's last ship and its summary come after every close
    fresh_pass(rerun=False)  # T-10727: the closes moved trunk too: the lanes left waiting are read once more, and a conflict is parked
    for tid, why in parked:  # T-5852: marked as each was parked (note_park); this pass writes only what that did not
        mark_park(tid, why)
    _pilot_parks(p, parked)  # T-5766: the marks are on the briefs; each parked conflict gets its headless resolver
    try:
        last = ship(True) if landed and not restart else None  # the land's last ship spends the grant: a restart's successor does
    finally:
        start_verify(p, main, owed)
    shipped = last if last and not last[1].startswith("nothing to ship") else shipped or last
    grant, said = shipped or (None, "")
    hand.extend((t, f"waits for {f} (an express trunk-red FIX) to land, then closes again") for t, f in fixwait.items())  # T-5791
    hand.extend((t, f"skipped: its last refusal names only classes red on trunk ({c.joinmore(sorted(n), 6)}): it closes "
                    "again when they go green (sampo lane land --merged)") for t, n in redwait.items())  # T-5912
    # a leftover retried after its brief changed: its newest answer; one that closed on a later pass is not left for a hand
    hand = [(t, w) for t, w in dict(hand).items() if t not in {x for x, _ in closed}]
    return {"landed": landed, "merged_earlier": earlier, "closed": [t for t, _ in closed], "hand": hand, "settled": settled, "parked": parked, "trains": trains,
            "stopped": stopped, "restart": restart, "then_left": held_then, "ship": said, "ship_grant": grant, "lines": closed,
            "train_times": times, "ship_asked": asked, "ship_own": own_ship, "ship_failed": ship_failed}


def close_landed(p, main, ids, who="sampo lane land", settled=None, again=None, commit_wait=None):
    """T-4596: the one close every landing path makes (a land's trains, a multi-id sampo lane merge, sampo lane land
    --merged): each id's task closes through `_close` (sampo task finish's own checks, re-run on the trunk; nothing
    forced) and its lane goes with it. ([(id, the close's last line)], [(id, why it is left for a hand close)]); one
    lane's refusal or error never costs the others theirs. settled (T-5535) collects the ids whose close settled a gap.
    T-5368: `again(id, why)` is asked of a refusal and, True, takes the id over (it is queued to close again: neither
    closed nor left); `commit_wait` is the seconds (or a function giving them) a commit waits for a running train.
    The gates need no run of their own here: finish reuses the
    full pass on record for the trunk's code tree, which the CHANGELOG line each close commits leaves valid (the code
    tree leaves CHANGELOG.md out), so N closes cost one gate run at most, the first, and none after a train."""
    closed, hand = [], []
    for tid in ids:
        try:
            why, last = _close(p, main, tid, settled, commit_wait)
        except Exception as e:  # noqa: BLE001 — one lane's close never costs the others theirs
            why, last = f"{type(e).__name__}: {e}", ""
        if why and again and again(tid, why):
            print(f"{who}: {tid} goes round again: {c.fit(why, 200)}", file=sys.stderr, flush=True)
            continue
        (hand if why else closed).append((tid, why or last))
        steps = close_steps(last) if not why else ""  # T-4600: a slow close names its step in the land's own log
        print(f"{who}: left for a hand close {tid}: {c.fit(why, 400)}" if why else f"{who}: closed {tid}",
              file=sys.stderr, flush=True)  # T-3819: the reason, not hours later
        if steps:  # its own line: the 'closed T-N' line stays what land logs and tests read
            print(f"{who}: {tid} {c.fit(steps, 300)}", file=sys.stderr, flush=True)
    return closed, hand


def _worktree_dirty(path, main, base=""):
    """What a removal of a lane's folder would keep as work (lanes.removal_left: T-7411/T-7900 — Sampo's own ANDON.md
    note, caches and copies of merged content are not work): the `git status` lines naming it, '' when none; None when
    the folder is not a worktree git can read."""
    from sampo import lanes
    if not os.path.isdir(path):
        return None
    left = lanes.removal_left(path, main, base)[0]
    return None if left is None else "\n".join(left)


def _names_task(main, tid):
    """T-4603: True when a commit on the trunk names the task in its subject ('Merge T-0007', 'Fix it (T-0007)'): the id
    ends at a non-digit, so T-0007 is not found in T-00071."""
    r = _git(main, "log", "HEAD", "-E", f"--grep={re.escape(tid)}([^0-9]|$)", "--format=%s")
    return any(re.search(rf"{re.escape(tid)}(?!\d)", s) for s in r.stdout.splitlines())


def _empty_lane(main, first_parent, tid, tips):
    """T-4603: a lane in which nothing was ever built. Its tip (and its worktree's HEAD) is an ancestor of the trunk
    only because it is an old commit of the trunk's own first-parent line (a merged lane's commits are on a side line,
    reached through a merge), and no trunk commit names its task (a lane fast-forwarded in has its own commits on that
    line, and its subject names the task). `first_parent` is the trunk's first-parent line, read once for the sweep."""
    return all(t in first_parent for t in tips) and not _names_task(main, tid)


def _merged_lanes(p, main):
    """T-4596: ([(task id, its lane folder)] for every open task whose lane is wholly on the trunk, ordered by id;
    [(id, why)] for the ones the sweep leaves; T-4603: [(id, its lane folder, why it is kept or '')] for the lanes
    holding nothing, whose task was never built). On the trunk: the lane's branch tip and its worktree's own HEAD are
    both ancestors of the trunk's HEAD, so no commit of the lane's is ever lost; a lane with any other commit is not here."""
    on, left, empty = [], [], []
    first_parent = None  # the trunk's first-parent line, read at most once
    for b in sorted(c.load_briefs(p), key=lambda x: c.id_num(x.id)):
        path = b.meta.get("lane") or ""
        owes = b.status == "done" and _commit_pending(b)  # T-5368: proved and done, its CHANGELOG commit never made
        if (b.status in c.CLOSED and not owes) or not path:
            continue
        branch = b.meta.get("lane_branch") or f"foreman/{b.id}"
        tip = _git(main, "rev-parse", "--verify", "-q", f"{branch}^{{commit}}").stdout.strip()
        head = _git(path, "rev-parse", "--verify", "-q", "HEAD^{commit}").stdout.strip() if os.path.isdir(path) else ""
        if not tip or not all(_git(main, "merge-base", "--is-ancestor", t, "HEAD").returncode == 0
                              for t in (tip, head) if t):
            continue  # not merged (or no branch left to judge): the sweep's business ends here
        if first_parent is None:
            first_parent = set(_git(main, "rev-list", "--first-parent", "HEAD").stdout.split())
        dirty = _worktree_dirty(path, main, str(b.meta.get("base") or ""))
        if _empty_lane(main, first_parent, b.id, [t for t in (tip, head) if t]):
            why = ("" if dirty == "" else f"its folder {path} is gone or not a worktree git can read" if dirty is None
                   else f"its folder has uncommitted work ({dirty.splitlines()[0][3:]}): nothing is discarded")
            empty.append((b.id, path, why))
        elif dirty is None:
            left.append((b.id, f"its lane folder {path} is gone or not a worktree git can read"))
        elif dirty:
            lines = dirty.splitlines()
            first = lines[0][3:]
            if all(ln.startswith("!! ") for ln in lines):  # T-7900: ignored files no cache, a build output that holds a key
                left.append((b.id, f"its lane has ignored files ({first}{' and more' if len(lines) > 1 else ''})"
                                   ": move or delete them, nothing is discarded"))
            else:
                left.append((b.id, f"its lane has uncommitted work ({first}{' and more' if len(lines) > 1 else ''})"
                                   ": commit it or remove it, nothing is discarded"))
        else:
            on.append((b.id, path))
    return on, left, empty


def _drop_empty(p, main, empty):
    """T-4603: `sampo lane land --merged --drop-empty`: each clean empty lane goes through the lane remove verb
    (lanes.remove: its folder, registration and the branch it never added a commit to; its task returns to the queue,
    never closed). Returns ([ids dropped], [(id, path, why kept)]); a refusal keeps that lane and costs no other."""
    from sampo import cli
    from sampo import lanes
    dropped, kept = [], []
    for tid, path, why in empty:
        if why:
            kept.append((tid, path, why))
            continue
        try:
            lanes.remove(p, cli.need_brief(p, tid), main)
            dropped.append(tid)
        except Exception as e:  # noqa: BLE001 — one lane's refusal never costs the others theirs
            kept.append((tid, path, f"not dropped: {c.fit(c.plain(str(e)), 200)}"))
    return dropped, kept


PM_POLL_S = 5.0  # T-5368: how often a sweep looks again at a post-merge verify it waits for
PM_WAIT_S = 1800.0  # T-5368: the longest it waits (a verify that outlives it is closed beside, its tests rerun then)


def _pm_unsettled(p, ids):
    """T-5368: [(task id, merge sha, state)] of the post-merge verifies of these tasks' merges that are on their way to a
    result: running with a live runner, or pending and just landed (SENTINEL_MIN: older is stuck, no runner took it).
    A finished one (green, red, reverted), a dead runner's and another task's are not waited for."""
    from sampo import cli
    from sampo import lanes
    want = set(ids)
    out = []
    for r in lanes.pm_records(p).values():
        fresh = (a := c.age_days(r.get("at"))) is not None and a < cli.SENTINEL_MIN / 1440
        if r.get("task") in want and (r.get("state") == "running" and not lanes._pm_dead(r)
                                      or r.get("state") == "pending" and fresh):
            out.append((r["task"], r.get("sha") or "", r["state"]))
    return sorted(out)


def _wait_pm(p, ids, who):
    """T-5368: a sweep's closes rerun criteria that the post-merge verify of the same merges is running (and caches by
    class once it passes): the sweep waits for it, up to PM_WAIT_S, and says so. '' when none was running, else what it
    did for the gate line ('waited 41 s for the post-merge verify', or that it was still running at the deadline)."""
    first = _pm_unsettled(p, ids)
    if not first:
        return ""
    t0 = time.monotonic()
    if c.code_changed():  # T-6169: a land never re-execs here (its merges are done): it says what it runs
        print(f"{who}: running code from before the sampo files changed on disk (loaded at {time.ctime(c.LOADED_NS / 1e9)})",
              file=sys.stderr, flush=True)
    print(f"{who}: waiting for the post-merge verify of {', '.join(sorted({t for t, _, _ in first}))} "
          f"(up to {PM_WAIT_S:.0f} s) before the closes: its tests are theirs", file=sys.stderr, flush=True)
    while _pm_unsettled(p, ids):
        left = PM_WAIT_S - (time.monotonic() - t0)
        if left <= 0:
            s = f"the post-merge verify was still running after {time.monotonic() - t0:.0f} s"
            print(f"{who}: {s}: closing beside it", file=sys.stderr, flush=True)
            return s
        time.sleep(max(0.0, min(PM_POLL_S, left)))
    return f"waited {time.monotonic() - t0:.0f} s for the post-merge verify"


def land_merged(p, main, drop_empty=False):
    """T-4596: close the tasks of every lane whose tip is already on the trunk (a hand train, `sampo lane merge`, or a
    land cut short landed them and closed nothing): the lane goes and the task closes through `close_landed`. One gate
    pass serves them all: the one on record for the trunk's code tree, else a single `sampo check` first, whose red
    result leaves every task active. A dirty lane, a task with no close fields or audits and one whose own verify fails
    on the trunk stay active, the reason in the output and on the task's Log. T-4603: a lane in which nothing was built
    is not landed work: it is named empty (its task never built, left open and queued), and with drop_empty a clean
    one is removed, its task returned to the queue, never closed. {"closed", "left": [(id, why)], "gate",
    "empty": [(id, note)], "dropped": [ids]}."""
    from sampo import cli
    from sampo import lanes
    if why := held_by_active(p, main, ids=[]):  # T-4692: merged lanes are on the trunk: only the changelog is left to hold
        raise c.PolicyError(why)
    # T-5368: the wait for a post-merge verify (up to PM_WAIT_S) comes before the land lock: a land that came meanwhile
    # is not refused for it. The lanes it waits for are read once here; the sweep below reads them again under the lock.
    with _land_lock(p, "closes the lanes it lands"):  # T-5733: a land that runs is said at once, before any wait
        pass
    waiting = _merged_lanes(p, main)[0]
    waited =_wait_pm(p, [t for t, _ in waiting], "sampo lane land --merged") if waiting else ""
    with contextlib.ExitStack() as held:
        held.enter_context(_land_lock(p, "closes the lanes it lands"))
        on, left, empty = _merged_lanes(p, main)
        settled = []  # T-5535: the closes below that settled a gap of their own
        if on:  # T-4658: the machine before any gate or close, as land() and train() check it. Nothing is checked when no
            # merged lane waits for its close: the empty lanes' removal below frees disk, it takes none.
            why = paused_stop(p) or machine_stop(p)  # T-5044: a pause refuses its gate too
            if why:
                raise c.PolicyError(why)
        dropped, kept = _drop_empty(p, main, empty) if drop_empty else ([], [(t, x, w) for t, x, w in empty])
        gate = "no merged lane waits for a close" if not on else ""
        if on and cli._full_pass(p):
            gate = "reused the gate pass on record for the trunk's code tree"
        elif on:  # one run for all of them; finish then reuses it for each close (a red one closes nothing)
            print(f"sampo lane land --merged: no gate pass on record for the trunk: one sampo check for the "
                  f"{len(on)} lane(s)", file=sys.stderr, flush=True)
            # T-5483: a live project lands with no front gate and its behind verify already runs cached, so this one
            # check skips the classes green at the same code too (1 in 10 rerun): the hourly tick's land ran all 12,000
            # tests uncached, queued behind the verify on the same code
            live = c.read_meta(p).get("train_mode") == "live"
            rc, out, err = _sampo(["check"], env={**os.environ, "SAMPO_CACHE_FULL": "1"} if live else None)
            gate = "ran one sampo check on the trunk" if not rc else ""
            if rc:
                why = f"the trunk's gates are red, so no close rides on them: {c.fit(_why(err or out), 300)}"
                left.extend((t, why) for t, _ in on)
                on = []
                gate = "one sampo check on the trunk, red"
        gate += f" ({waited})" if waited else ""
        try:  # T-5791: the sweep is one of the two ways a stopped behind verify is started again; its failure costs nothing
            lanes.pm_ensure(p, main)
        except Exception as e:  # noqa: BLE001
            print(f"sampo lane land --merged: post-merge runner check failed: {type(e).__name__}: {c.fit(str(e), 160)}",
                  file=sys.stderr, flush=True)
        # T-5791: a close that waits for its express trunk-red FIX stays open until the FIX is on the trunk (here: merged
        # or closed); one that fails only on a FIX's classes now waits too, said in `left` with the FIX's id
        ids = [t for t, _ in on]
        waits, freed = {}, set()
        for t in list(_fix_waiting(p, main, ids)):
            if _fix_released(p, main, t, landed=ids):
                freed.add(t)
            else:
                waits[t] = _fix_waiting(p, main, [t])[t]

        def wait_for_fix(tid, why):
            if (fid := _fix_open(p, why, tid)) and tid not in freed and _fix_wait(p, main, tid, why):
                waits[tid] = fid
                return True
            return False
        closed, hand = close_landed(p, main, [t for t in ids if t not in waits], who="sampo lane land --merged",
                                    settled=settled, again=wait_for_fix) if on else ([], [])
        left.extend(hand)
        left.extend((t, f"waits for {f} (an express trunk-red FIX) to land, then closes again") for t, f in waits.items())
        for tid, why in left:
            try:
                _note_left(p, tid, why)
            except Exception as e:  # noqa: BLE001 — the Log line is a note: it never costs the sweep its result
                print(f"sampo lane land --merged: no note on {tid}: {type(e).__name__}", file=sys.stderr)
    return {"closed": [t for t, _ in closed], "left": left, "lines": closed, "gate": gate,
            "empty": [(t, w) for t, _, w in kept], "dropped": dropped, "settled": settled}


def _note_left(p, tid, why):
    """T-4596: the reason a sweep left a task active, on its Log once (the same reason twice in a row is not logged
    again: a sweep run every hour must not grow every brief it leaves)."""
    from sampo import cli
    b = cli.need_brief(p, tid)
    line = f"land --merged: left active: {c.fit(' '.join(why.split()), 300)}"
    log = [x for x in b.section("Log").splitlines() if x.strip()]
    if log and log[-1].endswith(line):
        return
    b.append_log(line)
    c.save_brief(p, b)


def _close_gaps(b, ptier=None):
    """T-3819: what a close would refuse for a line the brief lacks (CHANGELOG, DOCS, NUMBERS, LESSON, why not caught;
    T-4515: the WHY-NOT-CAUGHT line of its Close fields counts for the last; T-4209: a FIX's missing red→green proof
    comes first, said as the close would (Brief.proof_gap), since no Close field gives it).
    T-5715: `ptier`, the process tier the caller measured, decides which of docs, lesson and why-not-caught are owed
    (none given: the brief's stamped or claimed tier)."""
    from types import SimpleNamespace

    from sampo import cli
    from sampo import lanes
    proof = [g] if (g := b.proof_gap()) else []
    f, _ = _close_record(b, b.meta.get("lane") or "", b.id)  # T-5496 / T-6524: the brief's fields, then the lane's for the rest
    if not f.get("changelog"):
        return proof + ["no CHANGELOG line in its Close fields"]
    return proof + cli._field_gaps(b, SimpleNamespace(docs=f.get("docs"), numbers=f.get("numbers"), lesson=f.get("lesson"),
                                                      why_not_caught=f.get("why_not_caught")), ptier)


def _close_record(b, path, tid):
    """T-6524: the close fields a close writes, and the brief's own. The brief's Close fields win; a brief with no CHANGELOG
    line takes the lane's for what it lacks (its commits' trailers, or the newest qualifying subject when none says), so
    the land writes the line instead of leaving a hand close. Returns (fields, brief): brief is the brief's own fields
    ({} when it has none)."""
    from sampo import lanes
    brief = lanes.close_fields(b.section(lanes.CLOSE_FIELDS)) or {}
    if brief.get("changelog"):
        return brief, brief
    # T-6524 review: a builder report whose close lines the tail rule refused takes no subject line in their place
    derive = "close lines not stored" not in (b.section("Log") or "")
    return {**lanes.lane_trailers(path, b.meta.get("base") or "", tid, from_subject=derive, also=_batch_ids(b)),
            **brief}, brief


def _batch_ids(b):
    """T-7329: a batch host's member ids, whose 'T-NNNN: text' commit subjects are the batch's own."""
    v = b.meta.get("batch") or []
    return tuple(re.findall(r"T-\d{4,}", v if isinstance(v, str) else " ".join(map(str, v))))


# T-7329: the close lines a land drafts itself when a finish refuses for them alone: what was written and why, never
# what lands (numbers stay owed: a PERFORMANCE lane's measurement is its point, not a line to type)
_DRAFTABLE = re.compile(r"^(docs impact|lesson|why-not-caught) missing\b")
_DRAFT_FLAG = {"docs impact": "--docs", "lesson": "--lesson", "why-not-caught": "--why-not-caught"}
_REFUSAL_NOISE = re.compile(r"^(?:T-\d+ not finished, nothing ran: \d+ things? missing:?|its lane is kept|it becomes a "
                            r"follow-up|running the lane's own plugin at .*)$")


def _gap_text(gap):
    """T-7985: a gap's text, whitespace squeezed and one leading list number dropped: a close's refusal numbers its gaps
    ('1. docs impact missing: ...'), _close_gaps does not."""
    return re.sub(r"^\d+\.\s+", "", " ".join(str(gap).split()), count=1)


def _draftable(gap):
    return bool(_DRAFTABLE.match(_gap_text(gap)))


def _all_draftable(reason):
    """T-7329: whether a stored refusal (_why's text: its parts joined by '; ', maybe cut with '…') names only close lines
    the land drafts, and at least one."""
    parts = [x.strip() for x in str(reason).split("; ")]
    labels = [*(f"{k} missing" for k in _DRAFT_FLAG), "its lane is kept", "it becomes a follow-up"]
    found = False
    for i, x in enumerate(parts):
        if i == len(parts) - 1 and x.endswith("…"):  # the cut part: a draftable one, or the start of a known one
            stem = x[:-1].strip()
            if _draftable(stem):
                found = True
            elif stem and not any(s.startswith(stem) for s in labels):
                return False
            continue
        if not x or _REFUSAL_NOISE.match(x):
            continue
        if not _draftable(x):
            return False
        found = True
    return found


def _docs_file(name):
    """T-7329 review: a docs file of any kind (Markdown, reStructuredText, AsciiDoc, or anything under a top docs/ or
    doc/ folder), less the CHANGELOG the close writes itself."""
    name = name.strip()
    if not name or os.path.basename(name) == "CHANGELOG.md":
        return False
    return name.lower().endswith((".md", ".rst", ".adoc")) or name.split("/", 1)[0] in ("docs", "doc")


def _docs_readable(path, base):
    """T-7957: whether the land can read a lane's commits for its docs impact (a lane folder, a base that is a commit id)."""
    if not (path and os.path.isdir(path) and re.fullmatch(r"[0-9a-f]{7,64}", base or "")):
        return False
    # T-9061: a base the lane's repo doesn't hold (gc'd, shallow) cannot be read: _drafts would print nothing
    # T-9061 review: sampo's git runner, which drops GIT_* variables (a hook's GIT_DIR would answer for another repo)
    return _git(path, "cat-file", "-e", f"{base}^{{commit}}").returncode == 0


def _lands_drafts(gap, path, base):
    """T-7957: whether the land drafts this one gap of a lane at (path, base): a draftable line, and a docs impact only
    where _drafts can read the lane's commits. Accept and the land's pre-train note say a gap only when this is False."""
    if not _draftable(gap):
        return False
    return not _gap_text(gap).startswith("docs impact") or _docs_readable(path, base)


def _drafts(path, base, text, argv):
    """T-7329: the flags that write a refused finish's missing close lines when each one it numbered is a line the land
    drafts (docs impact, a lesson, why-not-caught), else []. The lane's builder left them out; its code passed its
    review and is on trunk, so a hand close would only type the same lines a day later. Docs impact names the docs
    files the lane's own commits change (git log, first parent: a trunk merge's files aren't the lane's)."""
    rows = re.findall(r"(?m)^\s*\d+\.\s+(\S.*)$", text or "")
    if not rows or not all(_draftable(r) for r in rows):
        return []
    given = {a.split("=", 1)[0] for a in argv if a.startswith("--")}
    flags = []
    for r in rows:
        kind = _DRAFTABLE.match(" ".join(r.split())).group(1)
        flag = _DRAFT_FLAG[kind]
        if flag in given:
            return []  # given and refused still: a draft can't settle it
        given.add(flag)
        if kind == "lesson":
            flags.append(f"{flag}=none: not given by the lane's builder (drafted by the land; its code is on trunk)")
        elif kind == "why-not-caught":  # 'none' files no T-0598 follow-up: the record says so, not silently
            flags.append(f"{flag}=none: not given by the lane's builder (drafted by the land; no catch-it-earlier "
                         "follow-up is filed)")
        else:
            # review: a lane it can't read keeps the gap; 'its commits change no docs file' would be a guess
            if not _docs_readable(path, base):
                return []
            r = _git(path, "log", "--first-parent", "--no-merges", "--name-only", "--format=", f"{base}..HEAD")
            if r.returncode:
                return []
            docs = sorted({n for n in r.stdout.splitlines() if _docs_file(n) and os.path.isfile(os.path.join(path, n))})
            flags.append(f"{flag}=updated {c.joinmore(docs, 8)} (drafted by the land from the lane's commits)" if docs
                         else f"{flag}=none: the lane's commits change no docs file (drafted by the land)")
    return flags


def _brief_hash(b):
    """T-3884: the brief's text without its Log (the refusal record lives there)."""
    return hashlib.sha1("\0".join(f"{h}\1{t}" for h, t in b.sections if h.strip() != "Log").encode()).hexdigest()[:12]


# ponytail: a refusal caused outside the brief, the tip and Sampo's own code (a tool on PATH, the machine) is retried
# after this long
REFUSAL_TTL_S = 6 * 3600
RESTART_CLOSE_S = 60  # T-5873: a land restarting on new code runs its proven closes (only their commit owed) this long before it execs


def _retry_due(p, tid):
    """T-3969: a leftover whose close may pass now: never refused, its brief or lane changed since, the refusal is
    older than its backoff (T-5823: a code-only change waits, doubling per identical refusal) or REFUSAL_TTL_S (a
    closed one: only a done task, whose lane is all that's left)."""
    from sampo import cli
    try:
        b = cli.need_brief(p, tid)
    except cli.UsageError:  # its brief is gone: nothing to retry
        return False
    if b.status in c.CLOSED and b.status != "done":
        return False
    path = b.meta.get("lane") or ""
    sha = _git(path, "rev-parse", "--short", "HEAD").stdout.strip() if os.path.isdir(path) else ""
    return _refused_before(b, sha) is None


def _code_id():
    """T-4080: the committed tree of the Sampo code running this land, '' outside git: a gate rule fixed on main
    changes a close's answer (T-3701 and T-3671 waited 6 h after T-4061 and T-4062 fixed their refusals)."""
    lib = os.path.dirname(os.path.dirname(os.path.abspath(c.__file__)))
    return (c._git(lib, "rev-parse", "HEAD:./", timeout=10, fail="") or "").strip()[:12]


REFUSAL_BACKOFF_S = 600  # T-5823: the wait after a refusal's first appearance when only Sampo's code changed; doubles per repeat


NO_FIELD = "-"  # T-4352: an empty tip or code id is written as this, so no empty field shifts the others on the read back
_REFUSED = re.compile(r"^- (\S+) land: close refused: (.*) @ (\S+) (\S+)(?: (\S+))? ?$")  # the Log line _refusal_record writes


def _refusal_record(why, b, sha):
    """T-4352: the Log line of a refused close: the reason, the brief's hash, the lane tip and Sampo's code id, each
    field a non-empty token (NO_FIELD when it is empty: outside a git checkout the code id is '')."""
    return f"land: close refused: {c.fit(why, 400)} @ {_brief_hash(b)} {sha or NO_FIELD} {_code_id() or NO_FIELD}"


def _refused_before(b, tip):
    """The reason the last land's close was refused when the brief and the lane tip are as they were then and Sampo's
    code is too, else None. T-5823: every train changes the code, so a code-only change (same reason, brief, tip) holds
    the refusal for REFUSAL_BACKOFF_S, doubling per identical refusal in a row, capped at REFUSAL_TTL_S, instead of
    retrying at once (eight leftovers cost a minute each at every train boundary). A brief or tip change, a
    different reason or a released FIX (QUEUED_AGAIN) retries at once."""
    last, n = None, 0
    for line in reversed(b.section("Log").splitlines()):
        if QUEUED_AGAIN in line:  # T-5791: the FIX the close waited for landed: the refusal before it no longer holds
            break
        if not (m := _REFUSED.search(line)):
            continue
        if last is None:
            last = m
        elif m.group(2, 3, 4) != last.group(2, 3, 4):  # another reason, brief or tip: the run of identical refusals ends
            break
        n += 1
    if last is None:
        return None
    at = c.parse_ts(last.group(1))
    if not at or last.group(3, 4) != (_brief_hash(b), tip or NO_FIELD):
        return None
    same_code = (last.group(5) or NO_FIELD) == (_code_id() or NO_FIELD)
    from sampo import smoke  # T-8380: stdlib only and small
    if not same_code and smoke.NO_TARGET in last.group(2):  # T-8380: newer code excuses a no-target smoke run: at once
        return None
    if not same_code and n <= 2 and _all_draftable(last.group(2)):  # T-7329: newer code drafts these lines: at once, twice at most
        return None
    wait = (REFUSAL_TTL_S if same_code
            else min(REFUSAL_TTL_S, REFUSAL_BACKOFF_S * 2 ** min(n - 1, 20)))
    return last.group(2) if time.time() - at.timestamp() <= wait else None


QUEUED_AGAIN = "land: close queued again"  # T-5791: the Log line of a close released when its express FIX landed
_CLASS_RE = re.compile(r"\b[A-Za-z_][A-Za-z_0-9]*\.[A-Z][A-Za-z_0-9]*\b")  # a class as the gates name it: test_docs.Agents


def _fix_open(p, why, tid=""):
    """T-5791: the id of an open FIX filed for a semantic trunk red (meta trunk_red = its classes) whose classes are
    every class this refusal names, else ''. A refusal naming no class, or one outside the FIX's, is a verdict on the lane."""
    named = set(_CLASS_RE.findall(why or ""))
    if not named:
        return ""
    lb = c.find_brief(p, tid) if tid else None
    if lb and (lb.meta.get("lane") or ""):  # a task that never had a lane changed no test of its own
        own = _lane_own(p, tid)  # None (unknown: a lane whose diff can't be told) counts every test as the lane's
        if any(c.is_own_test(n, own) for n in named):
            return ""  # T-5982: a refusal naming a test the lane itself added or changed is its own: no FIX's wait excuses it
    for b in sorted(c.load_briefs(p), key=lambda x: c.id_num(x.id)):
        red = b.meta.get("trunk_red")
        if isinstance(red, list) and red and b.id != tid and b.status not in c.CLOSED and named <= set(red):  # never itself
            return b.id
    return ""


def _fix_wait(p, main, tid, why):
    """T-5791: a close refused only for the classes an open express trunk-red FIX owns waits for that FIX: the id goes on
    the brief (close_waits_on) and its Log, and True is returned (the close is not a verdict on the lane). False else."""
    from sampo import cli
    fid = _fix_open(p, why, tid)
    if not fid:
        return False
    line = f"land: close waits for {fid}: its refusal names only that FIX's classes ({c.fit(c.plain(why), 160)})"

    def mark(b):
        if b.meta.get("close_waits_on") != fid:
            b.meta.update(close_waits_on=fid)
            b.append_log(line)
    cli.mutate(p, tid, mark, "close_waits", {"fix": fid})
    return True


def _fix_waiting(p, main, ids):
    """T-5791: {task id: the FIX it waits for} among `ids`: the sweep leaves these to their FIX's landing."""
    out = {}
    for t in ids:
        b = c.find_brief(p, t)
        if b and (fid := b.meta.get("close_waits_on")) and b.status not in c.CLOSED:
            out[t] = fid
    return out


def _fix_released(p, main, tid, landed=()):
    """T-5791: True once, when the FIX a close waited for is merged (in `landed`) or closed: the wait is cleared, the Log
    says the close is queued again (which also ends the refusal's memo) and the caller puts the id on the closer."""
    from sampo import cli
    b = c.find_brief(p, tid)
    if not b or not (fid := b.meta.get("close_waits_on")):
        return False
    fix = c.find_brief(p, fid)
    if fid not in landed and fix is not None and fix.status not in c.CLOSED:
        return False

    def free(x):
        if x.meta.pop("close_waits_on", None):
            x.append_log(f"{QUEUED_AGAIN}: {fid} landed")
    cli.mutate(p, tid, free, "close_queued_again", {"fix": fid})
    return True


KNOWN_RED_MAX = 40  # T-5912: the most classes one question to run.py's known-red reader names
KNOWN_RED_POLL_S = 30.0  # T-5912: the gap between two looks of a land at its skipped leftovers' classes


_TEST_CLASS = re.compile(r"([A-Za-z_]\w*\.[A-Z]\w*)(?:\.\w+)?")  # a failing test's class: test_x.Class[.test_name]


def _name_at(s, i):
    """T-5912: (the class of the failing name at s[i], the index after it and its `(test: first line)` note), or None
    when no class is there or the note's parenthesis never closes (a cut line)."""
    m = _TEST_CLASS.match(s, i)
    if not m:
        return None
    j = m.end()
    if not s.startswith(" (", j):
        return m.group(1), j
    depth = 0
    for k in range(j + 1, len(s)):
        depth += (s[k] == "(") - (s[k] == ")")
        if not depth:
            return m.group(1), k + 1
    return None


def _failed_named(why):
    """T-5912: the classes a refusal names as failing from its structured parts only, or set() when it names a failure
    that is no test's (or is not sure to name them all): `<gate> on N affected test module(s), failing A (test: first), B`
    (the gate's own reason: a run.py command), `N of M failed: A, B · <cmd> → …` (finish's evidence line) and run.py's
    `failed class: A`. A class mentioned anywhere else (a build or lint failure's text) counts for nothing, and a failed
    command that is not tests/run.py (`<cmd> → ✗ exit`) makes the whole refusal a verdict, never a known red."""
    for m in re.finditer(r" → ✗ exit", why):
        if "run.py" not in re.split(r"; | · ", why[:m.start()])[-1]:
            return set()
    names = set()
    for m in re.finditer(r"(?: on \d+ affected test module\(s\))?, failing ", why):
        if "tests/run.py" not in why[:m.start()].rsplit("; ", 1)[-1]:
            return set()
        i = m.end()
        while True:
            if (got := _name_at(why, i)) is None:  # "K left out", or a note cut short: not every class is known
                return set()
            names.add(got[0])
            i = got[1]
            if not why.startswith(", ", i):
                break
            i += 2
    for m in re.finditer(r"\d+ of \d+ failed: (.*?) · ", why):
        for part in m.group(1).split(", "):
            if not (x := _TEST_CLASS.fullmatch(part)):
                return set()
            names.add(x.group(1))
    for part in re.findall(r"failed class: (\S+)", why):
        if not (x := _TEST_CLASS.fullmatch(part)):
            return set()
        names.add(x.group(1))
    return names


def _refusal_classes(b, tip):
    """T-5912: the classes (test_x.Class) the newest close refusal of this task names as failing (_failed_named), when it
    still stands: the brief and the lane tip are as they were then and no released FIX (QUEUED_AGAIN) came after. set()
    for no such refusal, one that names no failing class, names a failure that is no test's, or one the Log line cut
    short (its tail may name a class that is not red)."""
    for line in reversed(b.section("Log").splitlines()):
        if QUEUED_AGAIN in line:
            return set()
        if m := _REFUSED.search(line):
            why = m.group(2)
            if m.group(3, 4) != (_brief_hash(b), tip or NO_FIELD) or why.endswith("…"):
                return set()
            return _failed_named(why)
    return set()


def _known_red(main, classes):
    """T-5912: {class: age in s} of the `classes` that tests/run.py's own records show red on trunk's tree as it is now
    (run.py --known-red: the inputs the class read digest as they did in the red record, within the record window). {} when
    run.py can't say (it is not there, it failed, it printed nothing readable): nothing is then known red."""
    run_py = os.path.join(main, "plugin", "tests", "run.py")
    names = sorted(classes)[:KNOWN_RED_MAX]
    if not names or not os.path.isfile(run_py):
        return {}
    try:
        r = subprocess.run([sys.executable, run_py, *[x for k in names for x in ("--known-red", k)]], cwd=main,
                           capture_output=True, text=True, timeout=90, stdin=subprocess.DEVNULL)
        got = json.loads(r.stdout) if r.returncode == 0 else {}
    except (OSError, ValueError, subprocess.SubprocessError):
        return {}
    return {k: v for k, v in got.items() if k in names} if isinstance(got, dict) else {}


FRESH_RERUNS = 3  # T-10727: the lanes whose own tests one sweep reruns on the merged tree (each costs a scratch tree and a run)
FRESH_RERUN_S = 300  # T-10727: the wall time of one such rerun; a run that outlasts it judges nothing (the train's gate decides)


def _moved(main, h0, h1):
    """T-10727: the paths that differ between trunk's commits h0 and h1 (--no-renames: a file moved away is listed by its
    old path too), or None when git could not list them."""
    try:
        r = subprocess.run(["git", "-C", main, "diff", "--name-only", "--no-renames", "-z", h0, h1], capture_output=True,
                           text=True, errors="surrogateescape", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return None if r.returncode else {f for f in r.stdout.split("\0") if f}


def _fresh_modules(p, main, b, tip, h0, h1):
    """T-10727: the test modules of lane `b`'s own (its diff's test files and the modules its criteria's verify commands
    name: core.own_test_modules) that depend on a file trunk changed from h0 to h1 (cli.dependents, read from h1's tree):
    what must run again on the merged tree before the lane's train. [] when none, or when any read fails (the train's gate
    still judges the lane)."""
    from sampo import cli, lane_fresh, lanes
    try:
        gone = _moved(main, h0, h1)
        files = lanes.lane_files(main, tip, b.meta.get("base") or "HEAD")
        if not gone or files is None:
            return []
        own = c.own_test_modules(files, _verify_of(b))
        if not own:
            return []
        deps, _ = cli.dependents(main, gone, h1)
        return lane_fresh.rerun_set(own, {os.path.basename(f)[:-3] for f in deps or () if f.endswith(".py")})
    except Exception as e:  # noqa: BLE001 — a rerun that cannot be planned is no verdict on the lane
        print(f"sampo lane land: {b.id}: its own tests were not matched to the trunk's changes: {type(e).__name__}: "
              f"{c.fit(c.plain(str(e)), 160)}", file=sys.stderr, flush=True)
        return []


def _fresh_run(p, main, b, tip, head, modules, limit=FRESH_RERUN_S):
    """T-10727: (verdict, classes): the lane's own test `modules` run on a scratch tree of trunk's `head` with the lane's
    `tip` merged in (nothing in any lane or the main checkout). 'green'; 'red' with the failing classes that are not red on
    trunk itself (a lane is parked for its own reds, never trunk's); 'cut' when no verdict came (the merge or the run could
    not be made, the run outlasted `limit`, a red named no class): the lane stays waiting and the train's gates judge it."""
    from sampo import cli
    wt = c.scratch_tree("sampo-fresh-", main)
    try:
        if _git(main, "worktree", "add", "-q", "--detach", wt, head).returncode or _git(
                wt, "-c", "user.name=sampo", "-c", "user.email=sampo@localhost", "merge", "--no-ff", "--no-edit",
                tip).returncode:
            return "cut", []
        cmd = pm_rerun_cmd(wt, modules)
        if not cmd:
            return "cut", []
        cwd, cmd, _ = c.normalize_verify(wt, cmd)
        env, _ = cli._venv_env(wt, cpu_env(p), cmd)
        if shutil.which("nice"):
            cmd = "nice -n 10 bash -c " + shlex.quote(cmd)
        code, out = c.run_command(cwd, cmd, limit, priority=True, env=env, origin="probe")
        if code in (0, 5):
            return "green", []
        bad = set(_failed(out))
        if code == 124 or not bad:
            return "cut", []
        bad -= set(_known_red(main, bad))
        if not bad:
            return "cut", []  # red on trunk too: not this lane's verdict
        again = pm_rerun_cmd(wt, sorted(bad))  # a flaky class parks no lane: the red classes alone run once more, as the gate does
        if again:
            code2, out2 = c.run_command(cwd, "nice -n 10 bash -c " + shlex.quote(again) if shutil.which("nice") else again,
                                        limit, priority=True, env=env, origin="probe")
            if code2 in (0, 5):
                return "green", []
            if code2 == 124:
                return "cut", []
            bad &= set(_failed(out2)) or bad
        return "red", sorted(bad)
    finally:
        _git(main, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
        c.scratch_release(wt)
        _git(main, "worktree", "prune")


def _red_waiting(p, main, ids):
    """T-5912: {task id: its classes} among `ids` (merged and open leftovers) whose last close was refused for failing
    classes only, every one of which tests/run.py records as red on trunk now: such a close would fail again, so it waits
    until they go green (the land looks again at each train and at its end; the next land starts from the Log again)."""
    from sampo import cli
    want = {}
    for t in ids:
        try:
            b = cli.need_brief(p, t)
            path = b.meta.get("lane") or ""
            sha = _git(path, "rev-parse", "--short", "HEAD").stdout.strip() if os.path.isdir(path) else ""
            if b.status not in c.CLOSED and sha and (named := _refusal_classes(b, sha)) and len(named) <= KNOWN_RED_MAX:
                own = _lane_own(p, t, main)  # T-5982: a lane's own tests are never waited out as trunk's known red
                if not any(c.is_own_test(n, own) for n in named):
                    want[t] = named
        except Exception:  # noqa: BLE001 — a brief that can't be read is simply closed as before
            continue
    if not want:
        return {}
    red = _known_red(main, set().union(*want.values()))
    return {t: named for t, named in want.items() if named <= set(red)}


def _skip_tip(p, tid):
    """T-6822: the short tip of the task's lane ('' when it has none or it can't be read). A close skipped as red on trunk
    waits for its classes only while its lane is at the tip it was skipped at: a new commit may be the fix."""
    from sampo import cli
    try:
        path = cli.need_brief(p, tid).meta.get("lane") or ""
        return _git(path, "rev-parse", "--short", "HEAD").stdout.strip() if os.path.isdir(path) else ""
    except Exception:  # noqa: BLE001 — an unreadable lane is no tip: nothing is known to have changed
        return ""


def _red_retry(p, main, tid, why):
    """T-6137: the failing classes a close's refusal names when every one is red on trunk now (run.py's own records), so
    a retry at the next train boundary would fail the same way again: the close waits for them (look_red), as a leftover
    whose last refusal says so waits at the land's start (_red_waiting). set() for any other refusal: one that names no
    class, a class the lane's own tests add (unknown ownership counts as its own, T-5982), or one not red on trunk."""
    named = _failed_named(why or "")  # the structured parts only: a class in a lint or build line's prose counts for nothing
    if not named or len(named) > KNOWN_RED_MAX:
        return set()
    own = _lane_own(p, tid, main)
    if any(c.is_own_test(n, own) for n in named):
        return set()
    red = _known_red(main, named)
    return named if named <= set(red) else set()


SETTLE_LOCK_S = 30  # T-5535: the wait for the brief's lock before a close settles its gaps (a timeout leaves them to finish)


def _settle_mechanical(p, tid, sha):
    """T-5535: settles the four mechanical blockers a merged, audited lane's close would otherwise leave to a hand close,
    and records each as one Log line: a file edited outside its scope gets a 'scope:' reason naming the reviewed tip;
    each open follow-up is captured to the inbox (triggers.settle_follow_ups); a step with no evidence of its own (an M
    or L task) takes the first criterion's command as its run; (T-5747) a missing red→green proof is made by running
    the accept-stamped criteria (_settle_proof, after the lock is released). ([the kinds settled], that run for finish's
    --run or None).
    The caller only asks once the task's audits are fresh: a lane without one settles nothing."""
    from sampo import cli, triggers
    kinds, run = [], None
    try:
        with c.lock(p.dir, timeout=SETTLE_LOCK_S):  # released before finish, which takes the same lock itself
            b = cli.need_brief(p, tid)
            touches, _, _ = cli._task_files(p, b)
            if cli._scope_gaps(p, b, touches):
                b.append_log(f"scope: widened by the lane diff reviewed and merged at tip {sha} (land)")
                kinds.append("scope")
            first = next(((n, cmd) for n, cmd in b.verify_cmds() if cmd), None) if b.tier != "S" else None
            bare = [s for s in b.steps() if not s.done and not b.has_evidence(step=s.n)] if first else []
            for s in bare:  # a retried close finds its step's line already logged: one line per step, once
                if f"steps settled (land): step {s.n} " not in b.section("Log"):
                    b.append_log(f"steps settled (land): step {s.n} took criterion {first[0]}'s run "
                                 f"({c.fit(first[1], 60)})")
                run = first[1]
            if bare:
                kinds.append("steps")
            if kinds:
                c.save_brief(p, b)
            if triggers.settle_follow_ups(p, b):
                kinds.append("follow-ups")
    except c.LockTimeout:  # the close goes on: what it still lacks, finish names and a hand close settles
        return [], None
    if _settle_proof(p, tid):  # T-5747: a task's red→green proof is its criterion's run, not a hand close's
        kinds.append("proof")
    return kinds, run


PROVE_S = 900  # T-5747: the longest a land's own proof run may take (each criterion: once on the start tree, once here)
PROVE_RUN_S = 300  # T-5747 review: each of prove's two criterion runs stops here, inside PROVE_S, so none outlives the land's kill


def _prove_run(argv, cwd, timeout):
    """T-6658 review: one prove run and everything it started, sessions included: a criterion's shell runs in a session
    of its own, so the process group alone is not enough. On the limit the tree gets TERM, then KILL for whatever
    ignored it. Python's default TERM skips prove's finally, so a killed prove may leave its fm-prove worktree behind
    (a known gap, captured). Raises TimeoutExpired, as subprocess.run does."""
    proc = subprocess.Popen(c.nice_argv(argv), cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            errors="replace", start_new_session=True,
                            env=_scrub_env(os.environ))  # T-6658 review: as a lane's check runs, no test override
    try:
        out, err = proc.communicate(timeout=timeout)
    except BaseException as e:  # T-6658 review: a land interrupted (SIGINT, SIGTERM as SystemExit) ends the run's tree too
        if not isinstance(e, subprocess.TimeoutExpired):
            c.kill_tree(proc.pid)
            raise
        # the limit: TERM first, then KILL for whatever ignored it
        c.kill_tree(proc.pid, 15)
        try:  # a grandchild that left the tree may hold the pipes: they are closed, not waited for
            proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            c.kill_tree(proc.pid)
            for f in (proc.stdout, proc.stderr):
                with contextlib.suppress(OSError):
                    f.close()
        raise
    return subprocess.CompletedProcess(argv, proc.returncode, out, err)


def _settle_proof(p, tid):
    """T-5747: a task whose only missing close line is its red→green proof gets it from its own criterion commands:
    `sampo task prove` runs each on the start tree (it must fail there) and on the lane (it must pass), niced, with no
    lock held (prove takes its own). True once one command proves it; any other gap, or no command that proves it,
    leaves the close as it was: a hand close says what is missing. T-6658 review: any type (proof_gap force), all the
    criteria share one PROVE_S deadline, each run's limit cut to what is left of it, and only the criteria the accept
    stamped (accepted_verify) run: one added after the review does not run at land. A brief accepted before the stamp
    has none, so it gets a hand close (on purpose: a fallback to the brief's criteria broke the land's gate count).
    T-6658 review round 2: every stamped criterion runs, naming a touched file or not; the red→green check is what
    makes a criterion count."""
    from sampo import cli
    b = cli.need_brief(p, tid)
    if b.proof_gap(force=True) is None:
        return False
    prove = [sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), "task", "prove", tid]
    allowed = set(b.meta.get("accepted_verify") or [])  # no stamp (accepted before it existed): no criterion runs
    deadline = time.monotonic() + PROVE_S
    for _, cmd in b.verify_cmds():
        if not cmd or cmd not in allowed:
            continue
        left = deadline - time.monotonic()
        if left <= 0:  # the land's proof budget is spent: the rest of the criteria are not run
            break
        run_s = min(PROVE_RUN_S, max(1, int(left // 2)))  # prove's red and green runs, each at most run_s
        try:
            _prove_run([*prove, "--timeout", str(run_s), "--run", cmd], p.root, left)
        except subprocess.TimeoutExpired:  # a criterion that hangs proves nothing; the next one may
            continue
        if cli.need_brief(p, tid).red_green():
            return True
    return False


def _closed_text(got):
    """T-5535: 'N closed', and 'N closed (M settled)' when M of those closes settled a gap of their own."""
    m = len(got.get("settled") or [])
    return f"{len(got['closed'])} closed" + (f" ({m} settled)" if m else "")


PENDING_COMMIT, COMMITTED = c.CLOSE_PENDING, c.CLOSE_COMMITTED  # T-5368: the Log's marks of a close's two phases


def _wait(w):
    """T-5368: a commit's wait for the train's lock: a number, or a function asked when the commit is reached (a train
    may have started during the criteria), or None for the default."""
    return w() if callable(w) else w


def _gate_refused(p, tid, gate, why):
    """T-6049: (why, ""), a close's refusal as _close returns it, after one ledger line naming the close gate it is: an
    id chosen at the refusal site (what `sampo gates --evidence` joins to what the lane did next), never parsed from
    the text. Never raises, never changes the answer. The finish's own refusals are logged by the finish (per gap)."""
    c.log_gate_refused(p, gate, task=tid, where="land", why=why)
    return why, ""


def _lane_busy(path):
    """T-3969: a process or a shell stands in the lane: the land leaves its folder to a later land (as stale() does)."""
    from sampo import lanes
    return lanes._in_use(path, lanes._busy_dirs())


def _close(p, main, tid, settled=None, commit_wait=None):
    """('', 'TITLE — the close's last line'), or (why it's left for a hand close, ''). The task closes from the main
    checkout with its lane still in place, which goes only once the close is done: a refused close keeps it for a fix.
    Only audits made after the lane's tip commit count, and the close's lenses name that tip. A close that settled a gap
    of its own (T-5535) appends its id to settled once finish has closed it."""
    from sampo import cli
    from sampo import lanes
    if why := held_by_active(p, main, ids=[]):  # T-4692: a focus that came meanwhile holds only by an uncommitted changelog
        return _gate_refused(p, tid, "close:held", f"{why.split(': finish')[0]}, so land closes nothing more")
    b = cli.need_brief(p, tid)
    path = b.meta.get("lane") or ""
    sha = _git(path, "rev-parse", "--short", "HEAD").stdout.strip() if path else ""
    if b.status == "done" and _commit_pending(b):  # T-5368: its criteria passed in an earlier land; the commit waited
        f, brief = _close_record(b, path, tid)  # T-5496 / T-6524: the brief's fields, the lane's for the rest, as at the close
        title = lanes.close_line(f.get("title"), "title", tid)[0] or lanes.close_line(b.title, "title", tid)[0]
        why, out = _commit_close(p, tid, title, path, _wait(commit_wait), "" if brief.get("changelog") else f.get("changelog", ""))
        if why:
            return why, ""
        return _finish_close(p, main, tid, path, title, out, 0.0)
    if b.status == "done":  # T-3907: closed inside its lane; the merge was all it lacked
        if not path:  # T-7987: closed, its lane meta gone: there is no lane left to remove
            return "", f"{b.title} — already closed; no lane left"
        if (was := _refused_before(b, sha)) is not None:  # T-3969: the same refusal, unchanged: no retry
            return c.fit(was, 340) + " (unchanged since the land that refused it: no retry)", ""
        if _lane_busy(path):  # T-3969: a process or a shell stands in it: a later land removes it (as lanes.stale does)
            return "merged; a process is working in its lane: left for a later land", ""
        try:
            lanes.remove(p, b, main)
        except (c.PolicyError, cli.UsageError) as e:
            reason = str(e).splitlines()[0]  # T-6970 review: "not merged" only when the lane really is unmerged
            why = (f"not merged; its lane stays: {reason}" if "isn't merged" in reason
                   else f"merged and closed; its lane stays: {reason}; clear it, then sampo lane rm {tid}")
            nb = cli.need_brief(p, tid)  # T-3969: logged as a refusal, so the next land leaves it until the brief or lane changes
            nb.append_log(_refusal_record(' '.join(why.split()), nb, sha))
            c.save_brief(p, nb)
            return why, ""
        return "", f"{b.title} — already closed in its lane"
    last = float(_git(path, "log", "-1", "--format=%ct").stdout.strip() or 0) if path else 0.0
    f, brief = _close_record(b, path, tid)  # T-5496 / T-6524: the brief's fields, the lane's trailers or subject for the rest
    if not f.get("changelog"):
        if "close lines not stored" in b.section("Log"):  # T-4599: the stop hook saw lines the tail rule refused
            return _gate_refused(p, tid, "close:fields", "no close fields on its brief (its builder's report had close lines, "
                                 "not at its end: fill them with sampo task set ID --section 'Close fields')")
        return _gate_refused(p, tid, "close:fields", "no close fields on its brief (none came from a builder's report or "
                             "its commits' trailers: it held no CHANGELOG line, or none stopped here)")
    line, why = lanes.close_line(f["changelog"], "changelog", tid)
    if why:
        return _gate_refused(p, tid, "close:changelog", why)
    title = lanes.close_line(f.get("title"), "title", tid)[0] or lanes.close_line(b.title, "title", tid)[0]
    newest = {}
    for (lens, ts, _), text in zip(b.audits(), [x for x in b.evidence() if c._AUDIT_RE.match(x)]):
        newest[lens] = (ts, text)
    if not newest:
        return _gate_refused(p, tid, "close:audit", "no audit recorded: review the merged diff and record it "
                             "(sampo task audit), then finish it")
    fresh = {lens: text for lens, (ts, text) in newest.items() if (at := c.parse_ts(ts)) and at.timestamp() >= last}
    if not fresh:
        return _gate_refused(p, tid, "close:audit", f"its audits predate the lane tip {sha}: review it again")
    asks = sorted(lens for lens, text in fresh.items() if "→ changes needed" in text)
    if asks:
        return _gate_refused(p, tid, "close:audit", f"its {', '.join(asks)} audit asks for changes")
    seen = f"as recorded before the merge, after lane tip {sha}"
    if (was := _refused_before(b, sha)) is not None:  # T-3884: same brief, same tip: the answer can't have changed
        note = " (unchanged since the land that refused it: no retry)"  # T-7329: kept whole by the 400-character print
        return c.fit(was, 400 - len(note)) + note, ""
    # T-4515: the builder's WHY-NOT-CAUGHT line goes on as the close's why-not-caught; the brief's own section wins
    own = b.section("Why not caught").strip() or not f.get("why_not_caught")
    why_arg = [] if own else [f"--why-not-caught={f['why_not_caught']}"]
    # T-5496: finish reads only its brief's Close fields, so a trailer's lines go to it as flags
    keys = ("changelog", "lesson", "numbers", "docs")
    tip = [f"--{k.replace('_', '-')}={f[k]}" for k in keys if f.get(k) and not brief.get(k)]
    kinds, run = _settle_mechanical(p, tid, sha)  # T-5535: the audits are fresh, so the gaps a hand close would settle are settled here
    run_arg = ["--run", run] if run else []
    t_finish = time.monotonic()  # T-4600: the close's wall time, lock wait included, beside the steps the finish itself reports
    # T-5444: a live land's close re-runs no linked tests: the behind suite runs them all on the merged head and reverts
    live_skip = ["--skip-affected", "live landing: the behind suite verifies the merged head and reverts a red merge"] \
        if live_mode(p) else []
    # T-5368: the criteria (and the audits, the evidence, the task's done) run with no lock: a slow one froze every train
    # and every later close for the whole of its tests. Only the CHANGELOG line and the commit take trunk's lock, below.
    argv = ["task", "finish", tid, "--audit", f"{LAND_AUDIT} (lane tip {sha})", "--result", seen,
            *[x for lens in sorted(set(fresh) - {"self"}) for x in ("--lens", f"{lens}: {seen}")],
            *why_arg, *tip, *live_skip, *run_arg, "--defer-changelog"]
    def run(av):
        rc, out, err = _sampo(av)
        for _ in range(CLOSE_RETRIES):  # trunk moved under the run (a train's fast-forward): again, at most CLOSE_RETRIES reruns
            if not (rc and cli.TREE_MOVED in (err or out)):
                break
            rc, out, err = _sampo(av)
        return rc, out, err
    rc, out, err = run(argv)
    # T-7329: refused for close lines the land may write alone (a lesson, docs impact, why-not-caught): drafted, run again
    if rc == cli.LOGGED_RC and (drafts := _drafts(path, b.meta.get("base") or "", f"{out}\n{err}", argv)):
        rc, out, err = run([*argv, *drafts])
        if not rc:
            print(f"sampo lane land: {tid}: close fields drafted by the land: "
                  + ", ".join(d.split("=", 1)[0] for d in drafts), file=sys.stderr, flush=True)
    if rc and cli.TREE_MOVED in (err or out):  # the next land, then
        return _why(err or out) + ("; its lane is kept" if path else ""), ""  # no verdict on the task: nothing logged
    if rc:
        why = _why(err or out) + ("; its lane is kept" if path else "")
        nb = cli.need_brief(p, tid)  # after the refusal: it may have touched the brief, and the hash must match then
        nb.append_log(_refusal_record(' '.join(why.split()), nb, sha))
        c.save_brief(p, nb)
        if rc == cli.LOGGED_RC:  # the finish logged each missing line's gate itself: its exit code says so, not its text
            return why, ""
        return _gate_refused(p, tid, "close:run", why)  # a failed run, a failed linked test: the gaps were all met
    # proved and done, and the finish wrote the mark that its commit is owed with the done itself (T-5368: a crash
    # between the two left the task done and its CHANGELOG line never committed); a land that can't take the lock now
    # leaves the commit to the next
    why, out2 = _commit_close(p, tid, title, path, _wait(commit_wait), "" if brief.get("changelog") else f["changelog"])
    if why:
        return why, ""
    if kinds and settled is not None:  # T-5535: counted once it has closed, not when it settled
        settled.append(tid)
    return _finish_close(p, main, tid, path, title, out + "\n" + out2, time.monotonic() - t_finish)


def _commit_pending(b):
    """T-5368: True when the task's newest close mark says its criteria passed and its commit is still owed. A mark is a
    Log line that is exactly `- <time> <mark>`: a note that merely ends with its text is none."""
    marks = [m for x in b.section("Log").splitlines()
             if (m := re.fullmatch(r"- \S+ (" + re.escape(PENDING_COMMIT) + "|" + re.escape(COMMITTED) + r")", x.rstrip()))]
    return bool(marks) and marks[-1].group(1) == PENDING_COMMIT


COMMIT_WAIT = "a running train holds trunk"  # T-5368: the start of the refusal a commit that timed out on a train's lock gives


def _commit_close(p, tid, title, path, timeout=None, changelog=""):
    """T-5368: the second half of a land's close: the CHANGELOG line and the commit of a done task, under the train's
    lock (T-4540: a running train is waited for, bounded, never committed beside; `timeout` seconds, default
    lanes.TRUNK_WAIT_S). ('', the finish's output), or (why it is left, ''): the mark stays, and the next land commits it.
    `changelog`: the line a lane's commit trailers gave (T-5496), which this finish can't read off the brief's Close fields."""
    from sampo import cli
    keep = "; its lane is kept" if path else ""
    try:
        with train_lock_closing(p, timeout, mark=_own_commit):  # T-5873: own once it holds the lock, not while it waits for one
            rc, out, err = _sampo(["task", "finish", tid, "--commit", title,
                                   *([f"--changelog={changelog}"] if changelog else [])])
    except c.LockTimeout:
        return _gate_refused(p, tid, "close:commit", COMMIT_WAIT + ": the close's commit waits for it, and the next land "
                             "retries it" + keep)
    if rc:  # this finish defers nothing, so it logs no gaps of its own: the refusal is the commit's
        return _gate_refused(p, tid, "close:commit", _why(err or out) + keep)
    nb = cli.need_brief(p, tid)
    nb.append_mark(COMMITTED)
    c.save_brief(p, nb)
    return "", out


def _finish_close(p, main, tid, path, title, out, finish_s):
    """The lane goes once its task is closed and committed ('', the close's last line)."""
    from sampo import cli
    from sampo import lanes
    done =cli.need_brief(p, tid)
    t_lane = time.monotonic()
    if path and done.meta.get("lane"):
        try:
            lanes.remove(p, done, main)
        except (c.PolicyError, cli.UsageError) as e:  # closed; only the folder is left: fm tidy offers it
            out += f"\nclosed; its lane stays: {str(e).splitlines()[0]}"
    steps = close_steps(out)  # T-4600: where this close's seconds went, so a slow one in a land's log names its step
    note = (f" [{steps}; finish {finish_s:.0f} s wall, lane removal {time.monotonic() - t_lane:.0f} s]" if steps else "")
    return "", f"{title} — {(out.strip().splitlines() or ['closed'])[-1]}{note}"


CLOSE_STEPS = re.compile(r"Close steps \([^)]*\): [^\]\n]*")


def close_steps(text):
    """T-4600: the `Close steps (N s): verify …, affected … (ran), …` line a `sampo task finish` printed, '' when it
    printed none (an older sampo, a refusal)."""
    m = CLOSE_STEPS.search(text or "")
    return m.group(0).strip() if m else ""


class _Stamped:
    """T-4239: a text stream that starts every line with its local time (HH:MM:SS), so land.log says when each thing
    happened. Whole lines go to the stream in one write each; a partial line waits for its newline (flush ends it)."""

    def __init__(self, raw):
        self.raw, self.part = raw, ""

    def write(self, s):
        self.part += s
        *whole, self.part = self.part.split("\n")
        if whole:
            self.raw.write("".join(f"{_hms()} {ln}\n" for ln in whole))
            self.raw.flush()  # stdout and stderr share one log: their lines stay in the order they were said
        return len(s)

    def flush(self):
        if self.part:
            self.raw.write(f"{_hms()} {self.part}\n")
            self.part = ""
        self.raw.flush()

    def __getattr__(self, name):
        return getattr(self.raw, name)


def _stamp_output(args):
    """T-4239: SAMPO_LAND_STAMP=1 (a detached land sets it) puts the time at the start of every line the land prints,
    its traceback and the summary too; never on --json output, which a script reads."""
    if os.environ.get("FOREMAN_LAND_STAMP") and not getattr(args, "json", False) and not isinstance(sys.stdout, _Stamped):
        sys.stdout, sys.stderr = _Stamped(sys.stdout), _Stamped(sys.stderr)


def cmd_land(p, args, main):
    from sampo import cli
    _stamp_output(args)
    if args.batch is not None and args.batch < 1:
        raise cli.UsageError("--batch takes a whole number of lanes per train, 1 or more")
    if getattr(args, "merged", False):  # T-4596: close the tasks of lanes already on the trunk; no train, no merge
        if args.batch is not None or getattr(args, "first", None) or getattr(args, "bg", False):
            raise cli.UsageError("sampo lane land --merged takes none of --batch, --first or --bg: it trains nothing")
        got = land_merged(p, main, drop_empty=getattr(args, "drop_empty", False))
        from sampo import handclose  # T-6187: a merged lane whose close was cut short is finished by Sampo here too
        sub = {"parked": [], "hand": got["left"], "lines": got["lines"], "closed": got["closed"]}
        hc = handclose.after_land(p, main, sub)
        got["left"] = sub["hand"]
        lines = [f"Land --merged: {len(got['closed']) + len(got['left'])} lane(s) already on the trunk: "
                 f"{_closed_text(got)}, {len(got['left'])} left active ({got['gate']})."
                 if got["closed"] or got["left"] else "Land --merged: no lane with an open task is on the trunk."
                 if not got["empty"] and not got["dropped"] else "Land --merged: no lane with landed work is on the trunk."]
        lines += [f"  closed {t}: {c.fit(c.plain(x), 160)}" for t, x in got.pop("lines")]
        lines += [f"  left {t}: {c.fit(c.plain(w), 400)}" for t, w in got["left"]]
        lines += [f"  dropped {t}: its lane was empty, the task was never built; the lane is removed and the task is back "
                  "in the queue, not closed" for t in got["dropped"]]
        lines += [f"  empty {t}: its lane is empty, the task was never built; it stays open"
                  + (f" ({w})" if w else " (sampo lane land --merged --drop-empty removes the lane and returns the task "
                                         "to the queue)") for t, w in got["empty"]]
        lines += [hc] if hc else []  # T-6187: the digest of the hand closes Sampo finished or started
        return cli.out(args, got, "\n".join(lines))
    if getattr(args, "drop_empty", False):
        raise cli.UsageError("sampo lane land --drop-empty goes with --merged: it removes the empty lanes that sweep finds")
    first = [x.upper() for x in (getattr(args, "first", None) or "").replace(",", " ").split() if x]
    if first:  # T-3796: ahead of the rest; into a running land at its next train boundary
        for t in first:
            cli.need_brief(p, t)
        first_ids(p, first)
        if landing(p):
            return cli.out(args, {"queued": first}, f"Land: {', '.join(first)} train next, at the running land's next "
                                                    "train boundary.")
    then = _then_ids(args)  # T-5437: lanes to train as one train of their own (checked here, so a typo never waits in a land)
    for t in then:
        cli.need_brief(p, t)
    at = getattr(args, "at", None)
    if at is not None and not then:
        raise cli.UsageError("sampo lane land --at goes with --then-train IDS: it names the train the lanes take the boundary before")
    if at is not None and at < 1:
        raise cli.UsageError("sampo lane land --at takes a train number, 1 or more")
    if getattr(args, "until", None) and not getattr(args, "keep", False):
        raise cli.UsageError("sampo lane land --until goes with --keep: it names the local time the keeping land stops at")
    until = _keep_until(args)  # T-5436: HH:MM local, today or tomorrow if that has passed
    if getattr(args, "bg", False):  # T-3922: started detached, returned at once; a land takes hours
        if landing(p) or keeping(p):  # T-6801 review: a keep waiting has released the land lock, not its own
            return cli.out(args, {"land": "running"}, "A land is already running: it trains the finished lanes at its "
                                                      "next train boundary.")
        started = spawn_land(p, main, _land_flags(args))
        if started is None:
            return cli.out(args, {"land": "not started"}, "Land not started in the background (FOREMAN_NO_BACKGROUND or "
                                                          "paused): sampo lane land runs it here.")
        pid, log = started
        return cli.out(args, {"land": "started", "pid": pid, "log": log},
                       f"land started in the background (pid {pid}, log {log}); it trains the finished lanes.")
    if getattr(args, "keep", False):  # T-5436: stays up; the lock is never held while it waits for a lane
        return _land_keep(p, args, main, until)
    t_land = time.time()
    with _land_lock(p, "lands these lanes too"):  # T-5733: taken before the land, and held to a restart's exec
        return _land_report(p, args, main, t_land)


def _then_ids(args):
    """T-5437: the ids --then-train names, read as the --first ids are (commas or spaces, upper case)."""
    return [x.upper() for x in (getattr(args, "then_train", None) or "").replace(",", " ").split() if x]


def _land_flags(args):
    """T-5436/T-5437: the flags a detached land (--bg) is started with: it keeps, stops at --until, trains the lanes."""
    out = []
    if getattr(args, "keep", False):
        out.append("--keep")
    if getattr(args, "until", None):
        out += ["--until", args.until]
    if getattr(args, "then_train", None):
        out += ["--then-train", args.then_train]
    if getattr(args, "at", None) is not None:
        out += ["--at", str(args.at)]
    return out


KEEP_POLL_S = 30.0  # T-5436: how often an idle --keep looks for a finished lane (SAMPO_LAND_KEEP_POLL_S: tests only)
KEEP_PAUSE_POLL_S = 1.0  # T-5436: how often it looks for a pause, --until or a panic while it waits


def _keep_until(args):
    """T-5436: --until HH:MM as the naive local time it stops at: today, or tomorrow when today's has passed. None without
    it. A naive clock, so a DST change does not move the stop by an hour."""
    text = getattr(args, "until", None)
    if not text:
        return None
    import datetime
    from sampo import cli
    full = re.fullmatch(r"\d{4}-\d{2}-\d{2} ([01]\d|2[0-3]):[0-5]\d", text.strip())
    if full:  # T-6801: a restart's exec passes the stop already resolved: it is never rolled on to tomorrow
        end = datetime.datetime.strptime(full[0], "%Y-%m-%d %H:%M")
    else:
        m = re.fullmatch(r"([01]\d|2[0-3]):([0-5]\d)", text.strip())
        if not m:
            raise cli.UsageError("sampo lane land --until takes a local time as HH:MM, for example 18:30")
        now = datetime.datetime.now()
        end = now.replace(hour=int(m[1]), minute=int(m[2]), second=0, microsecond=0)
        end = end + datetime.timedelta(days=1) if end <= now else end
    args.until_at = end  # T-6801: the exec of a restart carries this stop, not HH:MM (either form)
    return end


def _keep_seen(p, briefs=None):
    """T-5436: what an idle --keep compares against: the finished lanes (their ids) and the --first ids, each keyed by
    kind, so a first id the land refused does not look new again and spin the loop."""
    from sampo import lanes
    return set(lanes.awaiting_merge(p, briefs if briefs is not None else c.load_briefs(p), fresh=True)) | {
        ("first", i) for i in first_ids(p, peek=True)}


def _keep_stop(p, seen, until, poll, retry=False):
    """T-5436: why an idle --keep stops ('' while it waits). A pause, --until or a panic stops it. A lane that finished
    or a --first id that came since `seen` (what the last cycle started from) sends it round again; the lanes are read
    every `poll` seconds, the pause and the clock every KEEP_PAUSE_POLL_S. T-6801 review: after a cycle that left a lane
    it had seen (refused, or held by a lane file or the disk), `retry` sends it round after one poll, since that lane is
    not new and would never wake the wait."""
    import datetime
    step = min(poll, KEEP_PAUSE_POLL_S)
    last_look = None
    started = time.monotonic()
    while True:
        if paused_stop(p) or c.panicked():
            return "paused"
        if until and datetime.datetime.now() >= until:
            return f"until {until:%H:%M} reached"
        if retry and time.monotonic() - started >= poll:
            return ""
        if {("first", i) for i in first_ids(p, peek=True)} - seen:  # a --first id wakes it at once
            return ""
        now = time.monotonic()
        if last_look is None or now - last_look >= poll:
            last_look = now
            if _keep_seen(p) - seen:
                return ""
        time.sleep(step)


def _land_keep(p, args, main, until):
    """T-5436: sampo lane land --keep: a land, then it waits (the land lock released) for a lane to finish and lands it
    with no new command. It stops at a pause, --until or a panic. A cycle that cannot take the land lock (another land
    runs it) is not an error: the wait goes on. T-6801 review: the keep holds its own lock for its whole life, so a
    second `--keep` or `--bg --keep` finds it running instead of spawning a twin."""
    from sampo import cli
    stack = contextlib.ExitStack()
    try:
        stack.enter_context(c.lock(os.path.join(p.dir, "land-keep"), timeout=0))
    except c.LockTimeout:
        return cli.out(args, {"keep": "running"}, "A land --keep is already running: it trains the finished lanes with no "
                                                   "new command.")
    with stack:
        return _land_keep_loop(p, args, main, until)


def _land_keep_loop(p, args, main, until):
    from sampo import cli
    try:
        poll = float(os.environ.get("FOREMAN_LAND_KEEP_POLL_S") or KEEP_POLL_S)
        poll = max(0.05, poll) if math.isfinite(poll) else KEEP_POLL_S  # 'inf'/'nan' parse as floats: a sleep of inf never ends
    except ValueError:
        poll = KEEP_POLL_S
    seen = None  # what the last cycle started from; None until the first cycle has run
    retry = False  # T-6801 review: the last cycle left a lane it had seen (refused or held): look again after one poll
    while True:
        if seen is not None:
            why = _keep_stop(p, seen, until, poll, retry)
            if why:
                return cli.out(args, {"keep": "stopped", "why": why}, f"Land --keep stopped: {why}.")
        # taken before the cycle, not after it: a lane that finishes while the cycle runs is new to the next look
        seen = _keep_seen(p)
        t_land = time.time()
        refused = False
        try:
            with _land_lock(p, "lands these lanes too"):  # T-5733: held only while a cycle runs
                _land_report(p, args, main, t_land)
        except c.PolicyError as e:
            refused = True
            if paused_stop(p):
                return cli.out(args, {"keep": "stopped", "why": "paused"}, "Land --keep stopped: paused.")
            print(f"sampo lane land --keep: {c.fit(c.plain(str(e)), 160)}: waiting for the next finished lane",
                  file=sys.stderr, flush=True)
        # a lane the cycle left behind is not new to the next look: it is retried after one poll, not never
        retry = refused or bool(_keep_seen(p) & seen)


def _land_report(p, args, main, t_land):
    from sampo import cli
    got = land(p, main, args.batch, _then_ids(args), getattr(args, "at", None))
    go = got["restart"] and not os.environ.get("FOREMAN_NO_BACKGROUND") and not c.panicked()
    wait = ""
    if got.get("ship_failed"):  # the newest request never started a ship: no record of an earlier one stands in for it
        wait = f"Ship not started: {c.fit(c.plain(got['ship_failed']), 300)} (the next land ships the head)"
        got["ship"] = wait
    elif got.get("ship_asked") and not got.get("ship_own") and not got["restart"]:  # T-6858: a join is not awaited
        wait = f"ship joined: the running ship goes again on the new trunk when it is done ({os.path.join(p.dir, 'ship.log')})"
        got["ship"], got["ship_log"] = wait, os.path.join(p.dir, "ship.log")
    elif got.get("ship_asked") and not got["restart"]:  # T-4239: the land's last ship, read if it already ended
        # T-6858 review: the land never waits for its own ship either (the 19:08 land sat 30 min on one); a ship still
        # running is named with its log. SAMPO_LAND_SHIP_WAIT_S (mirrored by core) asks for a bounded wait (tests, hand runs)
        secs = _land_ship_wait()
        if _ship_wait(p, secs):
            rec = ship_last(p)
            if rec and float(rec.get("start") or 0) >= t_land - 0.2:  # this land's ship (start is rounded to 0.1 s)
                got["ship_grant"], got["ship"] = rec["grant"], rec["line"]
                with contextlib.suppress(OSError):
                    c.write_atomic(os.path.join(p.dir, "ship-last.json"), json.dumps({**rec, "seen": True}))
            else:  # the ship died before its record, or it was never this land's: the earlier line is not its result
                wait = "Ship ended without a result (the next land ships the head)"
                got["ship"] = wait
        else:
            wait = f"ship still running: {os.path.join(p.dir, 'ship.log')}"
            got["ship"], got["ship_log"] = wait, os.path.join(p.dir, "ship.log")
    from sampo import handclose  # T-6187: the hand closes the land left that Sampo finishes itself (one process each, bounded)
    hc = handclose.after_land(p, main, got)
    old = len(got.get("merged_earlier") or [])  # T-5883: the summary's landed count is this run's trains' lanes; the carried are named apart
    lines = [f"Land: {len(got['landed']) - old} lane(s) landed in {got['trains']} train(s)"
             f"{f' (and {old} merged earlier)' if old else ''}: {_closed_text(got)}, "
             f"{len(got['hand'])} left for a hand close, {len(got['parked'])} parked."
             if got["landed"] or got["parked"] or got["stopped"] else "Land: no finished lane waits on a merge."]
    lines += [f"  Train {t['train']}: {len(t['lanes'])} lane(s), gate {t['gate']} min, waiting {t['waiting']} min"
              for t in got.get("train_times", [])]
    skipped = sum("no retry)" in w for _, w in got["hand"])
    lines += [f"  {skipped} refused close(s) not retried: brief and lane tip unchanged since the last land"] * bool(skipped)
    lines += [f"  closed {t}: {c.fit(c.plain(x), 160)}" for t, x in got.pop("lines")]
    lines += [hc] if hc else []  # T-6187: the digest line of the hand closes Sampo finished or started
    lines += _hand_close_lines(got["hand"])  # T-5516: grouped by reason, then the per-lane lines
    lines += [f"  parked {t}: {w}" for t, w in got["parked"]]
    lines += [f"Stopped: {got['stopped']}"] if got["stopped"] else []
    lines += ([wait] if wait else [f"Ship ({got['ship_grant']}'s grant): {c.fit(c.plain(got['ship']), REFUSAL_LINE)}"]
              if got["ship_grant"] else [])
    lines += ["Restarting on new code: a train merged changes to Sampo's modules; the lanes still waiting land under them."
              if go else "The land restarts on new code: a train merged changes to Sampo's modules (run sampo lane land "
                         "again for the lanes still waiting)."] * bool(got["restart"])
    rv = cli.out(args, got, "\n".join(lines))
    if go:  # the same pid and log carry on under the new code (--first ids persist in first_ids). The land lock goes with
        # it: its descriptor is handed through the exec, so no other land starts between the two (T-5733)
        _build_views_before_exec()  # the views a block deferred under the lock: the exec runs no _drop_land after it
        sys.stdout.flush()
        sys.stderr.flush()
        fd = _LAND["fd"]
        os.set_inheritable(fd, True)
        os.environ[LAND_HANDOFF_ENV] = str(fd)
        # T-5436: --keep and --until carry on. T-6801: the --then-train lanes still held carry on with --at as the boundaries
        # still to come (--at counts trains from the new process's first one; the trains this one ran come off it)
        then_left = got.get("then_left") or []
        at_left = max(1, args.at - got["trains"]) if then_left and getattr(args, "at", None) is not None else None
        try:
            os.execv(sys.executable, [sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), "lane", "land",
                                      *(["--batch", str(args.batch)] if args.batch else []),
                                      *(["--keep"] if getattr(args, "keep", False) else []),
                                      *(["--until", f"{args.until_at:%Y-%m-%d %H:%M}"]
                                        if getattr(args, "until_at", None) else []),
                                      *(["--then-train", ",".join(then_left)] if then_left else []),
                                      *(["--at", str(at_left)] if at_left else [])])
        finally:  # only a failed exec, or a stub's return, comes back here: the block that took the lock drops it
            os.environ.pop(LAND_HANDOFF_ENV, None)
            os.set_inheritable(fd, False)
    return rv


def spawn_land(p, main, extra=()):
    """T-3922: a detached `fm lane land` in its own session, its output appended to the state's land.log; never waited on.
    None when FOREMAN_NO_BACKGROUND is set (the tests'), sampo is paused (T-0591: paused, it waits) or a land holds the
    lock (T-5733: a second land starts none)."""
    if os.environ.get("FOREMAN_NO_BACKGROUND") or c.panicked() or landing(p):
        return None
    log = os.path.join(p.dir, "land.log")
    keep = ("FM_POSTMERGE",)  # the operator's post-merge settings: the land's own process reads them (lanes.py)
    dropped = c.override_names(os.environ, keep)
    env = c.scrubbed_env(os.environ, keep)
    with open(log, "a", encoding="utf-8") as out:  # ponytail: the log only appends; rotate it when it grows
        if dropped:  # T-4289: the caller's test overrides never reach the land's gate; say which went
            out.write(f"{_hms()} sampo: dropped {', '.join(dropped)} from the land's environment: test overrides never reach a gate\n")  # stamped like the land's lines
        proc = c.reap_later(subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "land", *extra], cwd=main,
                                             stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True,
                                             env={**env, "FOREMAN_LAND_STAMP": "1"}))  # T-4239: every log line starts with its time; T-8705: reaped
    return proc.pid, log


# ---------------------------------------------------------------- the check accept starts (T-4286)

CHECK_TRIES = 2  # a check cut off at its deadline is started once more (its green classes are cached), then reported
CHECK_WALL_S = 4 * 3600  # a check process still running after this is killed and counts as cut off
STALE_POLL_S = 15.0  # T-5561 review: how often a land waiting on the checks it started reads every lane's brief again
STALE_WAIT_S = CHECK_WALL_S + 600  # T-5561: the longest a land with nothing to train waits for the checks it started
# T-4892: past CHECK_TRIES, a cut-off try that still ran classes is started again (run.py runs only what is left), up to
# this many tries and CHECK_WALL_S from the first one's start (check_first); a try that ran none is reported
CHECK_TRIES_MAX = 8
LANE_CHECKS_ENV = "SAMPO_LANE_CHECKS"
LANE_CHECKS_MAX = 64
TURN_POLL_S = 0.5  # T-4491: a queued check looks for a free slot this often


def lane_checks():
    """T-4491: how many lane checks run at once in a project (SAMPO_LANE_CHECKS, default 2, at least 1, at most
    LANE_CHECKS_MAX: each slot is an open lock file). A further one waits as 'check queued' until a running one ends."""
    try:
        return min(LANE_CHECKS_MAX, max(1, int(c.env_get(LANE_CHECKS_ENV) or 2)))
    except ValueError:
        return 2


SHAPE_RUNS_ENV = "SAMPO_SHAPE_RUNS"


def shape_runs():
    """T-4947: how many lanes' repo-shape stages run at once in a project (SAMPO_SHAPE_RUNS, default 3, at least 1, at
    most LANE_CHECKS_MAX). T-4563 ran them before the turn with no cap: 15 lanes accepted together ran 15 at once
    (2026-11-17: load 76 on 16 cores, every other run slowed ~5x, and a stage near SHAPE_WALL_S is cut, which also
    keeps its lane out of a batch check). A further one waits as 'shape queued'; the stage's wall starts with its slot."""
    try:
        return min(LANE_CHECKS_MAX, max(1, int(c.env_get(SHAPE_RUNS_ENV) or 3)))
    except ValueError:
        return 3
_SCRUBBED = ("FM_STALL", c.RUN_ID_ENV, "FOREMAN_TEST_RUN_ID")  # env prefixes a lane's check never inherits: a test's override, a nested run's id (the legacy name too)
_CHECK_KEYS = ("check_state", "check_tip", "check_pid", "check_ticks", "check_log", "check_tries", "check_failed",
               "check_queued", "check_solo", "check_shape",  # T-4563: the tip the repo-shape modules ran green at
               "check_shape_solo",  # T-5380: the tip a shape batch went red or was cut at: its own stage runs alone
               "check_shape_lead",  # T-5380: "<leader id>:<pid>:<ticks>" while a live shape batch holds the lane
               "check_first",  # T-4892: when this tip's first try started (the wall budget over all its tries)
               "check_code",  # T-4404: the checker's code stamp at the start
               "check_cut_timeout")  # T-4767: the --timeout a cut-off check's deadline line advised
BATCH_MAX = 8  # T-4528, T-5380: lanes (the turn's own included) checked as one candidate (a long check's, a shape stage's); the rest wait their own turn


def _scrub_env(env):
    """T-4286: `env` without the FM_STALL-style overrides (a session that ran tests set them) and a run id."""
    return {k: v for k, v in env.items() if not k.startswith(_SCRUBBED)}


def _check_argv(b, since):
    """T-4286: the lane's own check: the affected tests plus the repo-shape classes, its evidence on the task, its
    result (exit, failed classes, cut_off) as JSON on stdout. `since`: a merge-commit tip's whole branch."""
    return [os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), "check", "--affected", "--hold", "--evidence", b.id, "--json",
            *(["--since", since] if since else [])]


def _lane_tip(main, b):
    return _git(main, "rev-parse", "--verify", "-q",
                f"{b.meta.get('lane_branch') or 'foreman/' + b.id}^{{commit}}").stdout.strip()


def _check_since(main, b, tip):
    """T-4355: the base a merge-commit tip's check diffs from (such a tip has no diff of its own), else None."""
    if len(_git(main, "rev-list", "--parents", "-n", "1", tip).stdout.split()) > 2:
        return b.meta.get("base") or None
    return None


def _spawn_check(p, b, main, *, tip, since, tries, low=False):
    """T-4286: the detached, niced process that runs the lane's check (see _accept_check_child) in its own session,
    its output in the state's check/ID.log; never waited on. (pid, log), or None when FOREMAN_NO_BACKGROUND is set
    (the tests') or sampo is paused. The one function the tests replace: none starts a real check.
    T-4862: try 1 starts the log afresh; a retry (tries > 1) appends, so the cut-off try's lines stay. Each try writes a
    header (try N, the tip, the UTC time) before its process starts, so the file reads as one block per try."""
    if os.environ.get("FOREMAN_NO_BACKGROUND") or c.panicked():
        return None
    d = os.path.join(p.dir, "check")
    os.makedirs(d, exist_ok=True)
    log = os.path.join(d, f"{b.id}.log")
    arg = json.dumps({"accept": {"project": [p.slug, p.root, p.dir, p.lane], "main": main, "id": b.id, "tip": tip,
                                 "tries": tries, "since": since, "argv": _check_argv(b, since)}})
    lib = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = _scrub_env({**os.environ, "PYTHONPATH": lib + os.pathsep + os.environ.get("PYTHONPATH", "")})
    if low:  # T-5561 review: the land's own start of a stale lane's check: its tests take freed slots after the train gate's
        env[c.SLOT_PRIORITY] = "0"
    with open(log, "a" if tries > 1 else "w", encoding="utf-8") as out:  # T-4862: a retry keeps the try before it
        out.write(f"sampo: try {tries} on {tip[:9]} at {c.now()}\n")
        out.flush()  # the header precedes the child's own lines, which it writes to this file as it runs
        proc = c.reap_later(subprocess.Popen(c.nice_argv(c.module_argv("sampo.train", arg)), cwd=b.meta.get("lane") or main,
                                             stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True,
                                             env=env))  # T-8705: the check is detached; nothing here waits on it
    return proc.pid, log


HOLD_ACCEPT_SLOTS = 2  # T-10487: accept-time self-change holds run at most this many at once in a project
HOLD_ACCEPT_WAIT_S = 1800.0  # T-10487: a hold that has waited this long for a slot gives up (the train judges the lane itself)


def _spawn_hold(p, b, main, tip):
    """T-10487: the detached, niced process that judges the lane's self-change hold (_hold_child) in its own session, its
    output in the state's check/ID.hold.log; never waited on. pid, or None when FOREMAN_NO_BACKGROUND is set (the tests')
    or sampo is paused. The one function the tests replace: none starts a real hold."""
    if os.environ.get("FOREMAN_NO_BACKGROUND") or c.panicked():
        return None
    d = os.path.join(p.dir, "check")
    os.makedirs(d, exist_ok=True)
    arg = json.dumps({"hold": {"project": [p.slug, p.root, p.dir, p.lane], "main": main, "id": b.id, "tip": tip}})
    lib = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = _scrub_env({**os.environ, "PYTHONPATH": lib + os.pathsep + os.environ.get("PYTHONPATH", "")})
    env[c.SLOT_PRIORITY] = "0"
    with open(os.path.join(d, f"{b.id}.hold.log"), "w", encoding="utf-8") as out:
        proc = c.reap_later(subprocess.Popen(c.nice_argv([sys.executable, "-m", "sampo.train", arg], 19), cwd=main,
                                             stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                                             start_new_session=True, env=env))
    return proc.pid


def hold_at_accept(p, b, main, tip):
    """T-10487: a lane accepted with a change under plugin/ starts its self-change hold now, in the background, so the
    train that lands it reuses the verdict (selfgate keeps a clean one per lane tip and hold_basis: the digest of the trunk
    files a hold reads, T-10723) instead of judging every lane at its start (a 72-lane train spent about an hour in
    holds). Started once per (tip, digest): the task's `hold_started` stamp is `tip:digest`; none when a clean verdict is
    already kept, or when trunk's digest can't be read (a verdict could be kept under none). Returns the pid, or None when
    nothing was started. Only a hint: the train's own hold decides the same with or without it, and a start that fails
    costs nothing."""
    from sampo import cli
    from sampo import lanes
    from sampo import selfgate
    try:
        files = lanes.lane_files(main, tip) if tip else None
        head = _git(main, "rev-parse", "HEAD").stdout.strip()
        if not files or not head or not any(f.startswith("plugin/") for f in files):
            return None
        basis = selfgate.hold_basis(main, head)
        if not basis or selfgate.hold_cached(p, tip, basis, not live_mode(p), files) \
                or b.meta.get("hold_started") == f"{tip}:{basis}":
            return None
        pid = _spawn_hold(p, b, main, tip)
        if pid:
            cli.mutate(p, b.id, lambda x: x.meta.__setitem__("hold_started", f"{tip}:{basis}"), "hold_started",
                       {"tip": tip[:12], "base": head[:12], "basis": basis[:12], "pid": pid})
        return pid
    except (OSError, ValueError, subprocess.SubprocessError, cli.UsageError, c.PolicyError):
        return None


def _hold_child(a):
    """T-10487: the lane's self-change hold in its own process: wait for a slot (at most HOLD_ACCEPT_SLOTS at once, never
    longer than HOLD_ACCEPT_WAIT_S), then the same gate the train runs (lanes.land_holds' own call), which keeps a clean
    verdict for this tip and the base it ran on. A lane whose tip moved meanwhile is judged by none of it; a refusal is
    kept nowhere (the train judges it again and logs it)."""
    from sampo import cli
    from sampo import lanes
    from sampo import selfgate
    p = c.Project(*a["project"])
    b, main, tip = cli.need_brief(p, a["id"]), a["main"], a["tip"]
    deadline = time.monotonic() + HOLD_ACCEPT_WAIT_S
    with _check_turn(p, name="hold", n=HOLD_ACCEPT_SLOTS, until=lambda: time.monotonic() > deadline) as slot:
        if not slot or _lane_tip(main, cli.need_brief(p, b.id)) != tip:
            return 0
        files = lanes.lane_files(main, tip)
        if files:
            selfgate.gate(p, b, main, tip, files, timing=not live_mode(p))
    return 0


def _affected_state(b, sha, main):
    """T-4286: ('none' | 'stale' | 'fresh', the newest affected run's evidence line): a lane with no run, one whose
    newest run came before its own last commit (a merge of main's branch is not its work), one with a run at its tip.
    T-3963's stale test, and what sampo lane accept starts a check on."""
    runs = [(t, l) for l in b.evidence() if "--affected (affected tests only): " in l  # the label, in its sampo and older fm forms
            and (m := c._TS_TAIL.search(l)) and (t := c.parse_ts(m.group(1)))]
    if not runs or not sha:
        return "none", ""
    t, line = max(runs, key=lambda x: x[0])
    last = _git(main, "log", "-1", "--no-merges", "--format=%ct", sha).stdout.strip()
    return ("stale" if last and t.timestamp() < float(last) else "fresh"), line


def _held_shape(line):
    """T-10628: whether an affected run's evidence line ran every repo-shape MODULE whole (the train judges the modules,
    c.repo_shape_modules(): a run of their classes alone, as T-4286's four were, left the closure-reuse sweep unjudged and
    a lane failed the train it had passed every gate before). Each module is a bare word of the command: `test_run.X` or
    `test_run::X` names a part of one, and any -k narrows the run to a part."""
    words = line.split("` → ", 1)[0].lstrip("`").split()
    return "-k" not in words and all(n in words for n in c.repo_shape_modules())


def _run_passed(line):
    """T-4286: whether an affected run's evidence line is a passing one (a failed run's result starts with the cross)."""
    return not line.partition("` → ")[2].startswith("✗")


def _clean_run(b, sha, main):
    """T-4286, the one rule for what lets a lane skip its check: its newest affected run is at its tip (not before its
    own last commit), passed, and the repo-shape MODULES are proven for this tip: its command ran them whole, or they ran
    green at this tip (T-4563: check_shape). T-10628: the four classes a hold run named are no proof (the train judges the
    modules). A failing line (a red check records one too), or a run with neither, is not it. Accept and the land's hold
    both read this."""
    state, line = _affected_state(b, sha, main)
    return state == "fresh" and _run_passed(line) and (_held_shape(line) or b.meta.get("check_shape") == sha)


def _check_alive(m):
    """T-4286: whether the check process a lane's meta names still runs (its pid and start time: a reused pid is not it)."""
    pid, ticks = m.get("check_pid"), m.get("check_ticks")
    return bool(pid) and (_ticks(pid) == int(ticks) if ticks else _ticks(pid) > 0)  # meta holds strings


def _restartable(m):
    """T-4286: a check that ended without a result, with tries left: sampo lane accept starts it again."""
    return m.get("check_state") == "running" and not _check_alive(m) and int(m.get("check_tries") or 1) < CHECK_TRIES


CHECKER_FILES = (("lib", "sampo", "cli.py"), ("lib", "sampo", "train.py"), ("lib", "sampo", "core.py"),
                 ("lib", "sampo", "map.py"))  # T-4404: the trunk's code a check runs (cli.affected picks tests through map.py;
# core.py has run_command, run_record, REPO_SHAPE, check_claim, kill_tree). Not tests/run.py: the check runs the lane's own.
RESTART_MAX = 2  # T-4404: explicit accept restarts of a held check at one tip, then it is run by hand in the lane
_STAMPS = {}  # trunk plugin root -> ((mtime_ns, size) of each file, the digest): a file read once until it changes


def _trunk_plugin(main):
    """The trunk's plugin folder: the `main` checkout's own when it has one, else this process's. A lane_reexec'd caller
    (accept typed inside a lane) has the lane's PLUGIN_ROOT, which must not flip the stamp."""
    mine = os.path.join(main or "", "plugin")
    return mine if main and os.path.isfile(os.path.join(mine, *CHECKER_FILES[0])) else c.PLUGIN_ROOT


def _checker_stamp(main=None):
    """T-4404: a short hash of the trunk's checker code (CHECKER_FILES, by content: a checkout's mtimes move with every
    trunk commit, a commit that leaves these alone must not look like a fix). Recorded by the check's process before its
    run; a red check is worth running again only when it differs, since the same code gives the same answer. Memoized
    by each file's (mtime_ns, size): about 1.2 MB is read once per change, not per call."""
    root = _trunk_plugin(main)
    paths = [os.path.join(root, *parts) for parts in CHECKER_FILES]
    sig = []
    for path in paths:
        try:
            s = os.stat(path)
            sig.append((s.st_mtime_ns, s.st_size))
        except OSError:
            sig.append(None)
    hit = _STAMPS.get(root)
    if hit and hit[0] == sig:
        return hit[1]
    h = hashlib.sha1(usedforsecurity=False)  # a content fingerprint to compare two stamps, not a security control
    for path in paths:
        with contextlib.suppress(OSError), open(path, "rb") as f:
            h.update(f.read())
        h.update(b"\0")
    _STAMPS[root] = (sig, h.hexdigest()[:12])
    return _STAMPS[root][1]


def _rerun_reason(m, main=None):
    """T-4404: why an explicit accept may start a held check again (as try 1; the land never does), else None: cut off or
    without a result twice (a process that died on its second try too: a reboot, an OOM kill), or red with the checker's
    code differing from the stamp recorded when it ran (none recorded: it ran before the stamp existed)."""
    st = m.get("check_state")
    if st == "cut_off":
        return "its check was cut off or ended without a result twice"
    if st == "running" and not _check_alive(m) and int(m.get("check_tries") or 1) >= CHECK_TRIES:
        return "its check ended without a result twice"
    if st == "red" and m.get("check_code") != _checker_stamp(main):
        return f"it was red: {m.get('check_failed') or 'no failing class recorded'}; the checker's code has changed since"
    return None


def _restart_count(m, tip):
    """T-4404: the explicit restarts of this lane's held check at `tip`: check_restarts is "<tip>:<n>", so a record wipe
    (a paused start's give-back, a discarded run) that drops check_tip does not reset the cap, and another tip's is 0."""
    head, _, n = str(m.get("check_restarts") or "").rpartition(":")
    return int(n) if head == tip and n.isdigit() else 0


def _rerunnable(m, main=None):
    return _rerun_reason(m, main) is not None


def _check_hold(b, sha, main):
    """T-4286: why a lane waits on its check (running, red, cut off) at tip `sha`, else None: a check that never ran, or
    one for an older tip, holds nothing, and a newer green run at the tip with the repo-shape modules proven (_clean_run)
    clears a red, cut-off or dead check. One rule: the land leaves such a lane out and accept says the same."""
    m = b.meta
    st = m.get("check_state")
    if not st or m.get("check_tip") != sha or st == "green":
        return None
    if st == "running" and _check_alive(m):
        if m.get("check_queued") == "shape":  # T-4947: its process waits for one of the shape_runs() slots
            return (f"held: shape queued: its repo-shape modules wait behind {shape_runs()} lanes' running at most (pid "
                    f"{m.get('check_pid')}); they start when one ends, then its check")
        if m.get("check_queued"):  # T-4491: its process waits for one of the project's lane_checks() slots
            return (f"held: check queued behind {lane_checks()} running at most (pid {m.get('check_pid')}); it starts "
                    "when one ends and joins the land when green")
        return f"held: check running (pid {m.get('check_pid')}); it joins the land when green"
    if _clean_run(b, sha, main):
        return None
    mine = f"sampo check --affected --hold --evidence {b.id}"
    n = int(m.get("check_tries") or CHECK_TRIES)  # T-4892: tries that still ran classes went on past two
    times = "twice" if n == 2 else f"{n}x"
    seen = f" (its output: {m['check_log']})" if m.get("check_log") else ""  # T-4851: what it printed before it ended
    if st == "running":
        return (f"held: its check ended without a result: sampo lane accept {b.id} starts it again" if _restartable(m) else
                f"held: its check ended without a result {times}: sampo lane accept {b.id} starts it again (or run {mine} "
                f"in the lane){seen}")
    if st == "red":
        if _rerunnable(m, main):  # T-4404: the checker's code is not the code that said red
            return (f"held: check red: {m.get('check_failed') or 'no failing class recorded'}; the checker's code has "
                    f"changed since it ran: sampo lane accept {b.id} starts it again")
        return (f"held: check red: {m.get('check_failed') or 'no failing class recorded'}; left out, no retry until the "
                "tip moves or the repo-shape modules run green at a newer one")
    big = m.get("check_cut_timeout") or 1200  # T-4767: the hand run's way back is a larger limit than the one that cut it
    return (f"held: its check was cut off or ended without a result {times}: sampo lane accept {b.id} starts it again "
            f"(T-4404), or run sampo check --affected --timeout {big} --hold --evidence {b.id} in the lane, in the "
            f"background (a foreground run is cut off at about 10 minutes){seen}")


def _unchecked(b, sha, main):
    """T-4767: why the land leaves a lane out for having no check at its tip, else None. Train 1115k took four lanes that
    had no check on record at all (_check_hold holds 'a check that never ran' nothing), each carried a red its builder
    never saw, and the gate ran 100 minutes for nothing. A lane trains when its check is green at this tip or its
    newest affected run is a clean one (_clean_run: at the tip, passed, held the repo-shape classes); any other is held
    with the reason and the two ways to a check, the lane's own accept and the run by hand."""
    m = b.meta
    if (m.get("check_state") == "green" and m.get("check_tip") == sha) or _clean_run(b, sha, main):
        return None
    state, line = _affected_state(b, sha, main)
    why = ("it has no affected run on record" if state == "none" else
           "its newest affected run is older than its last commit" if state == "stale" else
           "its newest affected run failed" if not _run_passed(line) else
           "the repo-shape modules are not proven at its tip (its newest affected run did not run them)")
    return (f"held: no passing affected check at its tip ({why}): run sampo lane accept {b.id} --audit LENS HOW RESULT "
            f"(it runs the modules, then queues the lane); it joins the land when its check is green")


def check_notes(briefs, main, ids=None):
    """T-4286: {task id: 'checking' | 'check queued' | 'check red: CLASSES' | 'check cut off: accept again' | 'check ended:
    accept again'} for the lanes whose own check holds them at their current tip (sampo lane list, sampo next): one git call
    per lane that has a check on record. T-4404: a red one says `accept again` when the checker's code changed since it ran
    (the stamp is hashed only for a red one, and memoized by file stat)."""
    out = {}
    for b in briefs:
        if (ids is not None and b.id not in ids) or b.meta.get("check_state") in (None, "", "green"):
            continue
        why = _check_hold(b, _lane_tip(main, b), main)
        if why:
            st = b.meta["check_state"]
            queued = st == "running" and _check_alive(b.meta) and b.meta.get("check_queued")
            out[b.id] = ("shape queued" if queued == "shape" else "check queued" if queued else
                         "checking" if st == "running" and _check_alive(b.meta) else
                         f"check red: {b.meta.get('check_failed') or '?'}"
                         + (" (checker changed: accept again)" if st == "red" and _rerunnable(b.meta, main) else "")
                         if st == "red" else
                         "check cut off: accept again" if st == "cut_off" else
                         "check ended: accept again" if _restartable(b.meta) or _rerunnable(b.meta, main) else
                         "check ended: run it in the lane")
    return out


def stop_check(b):
    """T-4286: end the check process a lane's meta names (sampo lane rm): SIGTERM to that pid alone, once its start time
    says it is still that process; its handler (_run_check) ends the check's own session first. Whether one was signalled."""
    m = b.meta
    if not _check_alive(m) or str(m.get("check_pid")) == str(os.getpid()):  # never this process
        return False
    with contextlib.suppress(OSError, ValueError):
        return killsafe.kill_other(int(m["check_pid"]), signal.SIGTERM)  # T-6095: started by an earlier sampo run; _check_alive checked its start time
    return False


def _add_audit_once(x, lens, how, result, tree):
    """T-4286: one audit row per (lens, how, result, tree): accepting the same review twice records it once. Whether a
    row was added. The text is cleaned the way Brief.add_audit cleans it, so the comparison is on what is stored."""
    how_s = c.defang(c._unmarked(c.redact(str(how)).replace("`", "'").strip()))
    res_s = c.defang(c._unmarked(c.redact(str(result)).replace("\n", " ").strip()))
    head, mark = f"- (audit {lens}) `{how_s}` → {res_s}", (f" [tree {tree}]" if tree else "")
    for line in x.evidence():
        if line.startswith(head) and (line[len(head):].startswith(mark + " (") if mark else
                                      not line[len(head):].startswith(" [tree ")):
            return False
    x.add_audit(lens, how, result, tree=tree)
    return True


def _queue(p, main, tid):
    """T-3922: the lane queued first: ('running', None) into a running land at its next train boundary; else a detached
    land starts and trains it first, ('started', (pid, log)), or ('not started', None) in the tests and when paused;
    T-5816: ('merging', None) while a lane merge holds the train lock (no land starts; the lane waits in the queue).
    T-4528: `tid` may be a list (a batch's members, in order): one call, so one land is started for all of them."""
    first_ids(p, [tid] if isinstance(tid, str) else list(tid))
    if landing(p):
        return "running", None
    if train_live(p):  # T-5816: a lane merge (a train by hand) holds the train lock: a land started now is refused at once
        return "merging", None  # and logs a refusal; the lane waits in first_ids for the next land
    started = spawn_land(p, main)  # a land takes hours: never waited on
    return ("started", started) if started else ("not started", None)


def _set_check(p, tid, note=None, **meta):
    """T-4286: the lane's check record in its task's meta (flat scalars; None removes one), `note` on its Log."""
    def go(x):
        for k, v in meta.items():
            if v is None:
                x.meta.pop(k, None)
            else:
                x.meta[k] = v
        if note:
            x.append_log(note)
    from sampo import cli
    cli.mutate(p, tid, go, "check", {k: v for k, v in meta.items() if k == "check_state"} | ({"note": note[:200]} if note else {}))


class _ClaimLost(Exception):
    """Another process claimed the lane's check between what the caller read and its own claim."""

    def __init__(self, m):
        super().__init__(f"check is running (pid {m.get('check_pid')}, log {m.get('check_log')})")
        self.meta = dict(m)


def _check_seen(m):
    """What a caller saw of a lane's check: (state, tip, pid) as strings (meta holds strings once saved)."""
    return tuple(str(m.get(k) or "") for k in ("check_state", "check_tip", "check_pid"))


def _start_check(p, b, main, tip, since, tries, restarts=None, low=False):
    """T-4286: start the lane's check (try number `tries`) and record it on the task; the started pid and log, or None.
    The claim comes first, inside the project lock: check_state=running with this process's own pid, only if the task's
    check is still what `b` showed (else _ClaimLost: another accept or the check's own retry got there), so two accepts
    at once start one check. The spawn follows; a start that does not happen (or raises) gives the claim back.
    T-4404: `restarts` (an explicit accept's restart of a held check, the count at this tip) is kept in check_restarts as
    "<tip>:<n>", outside _CHECK_KEYS so it survives a restart's own clearing, and counts only for that tip (a record
    wipe that drops check_tip does not reset it: _restart_count). A start that does not happen writes the record back
    as it was (nothing, for a first start), so a held lane stays held: a failed try-2 start used to wipe check_tip and
    the cut-off written after it had none."""
    from sampo import cli
    seen, me, prior = _check_seen(b.meta), os.getpid(), {}

    def claim(x):
        if _check_seen(x.meta) != seen:
            raise _ClaimLost(x.meta)
        prior.update({k: x.meta.get(k) for k in (*_CHECK_KEYS, "check_restarts")})
        x.meta.update(check_state="running", check_tip=tip, check_pid=me, check_ticks=_ticks(me), check_tries=tries,
                      check_first=x.meta.get("check_first") if tries > 1 and x.meta.get("check_first") else
                      round(time.time()))  # T-4892: a retry keeps the first try's start
        for k in ("check_failed", "check_log", "check_queued"):
            x.meta.pop(k, None)
        if restarts is not None:
            x.meta["check_restarts"] = f"{tip}:{restarts}"
        elif _restart_count(x.meta, tip) == 0:
            x.meta.pop("check_restarts", None)  # another tip's count: gone

    def give_back():
        _set_check(p, b.id, **prior)
    cli.mutate(p, b.id, claim, "check", {"check_state": "running"})
    try:
        started = _spawn_check(p, b, main, tip=tip, since=since, tries=tries, **({"low": True} if low else {}))
    except BaseException:
        give_back()
        raise
    if not started:
        give_back()
        return None
    pid, log = started
    _set_check(p, b.id, f"check started on {tip[:9]} (pid {pid}, try {tries}, log {log})", check_pid=pid,
               check_ticks=_ticks(pid), check_log=log)
    return started


def _result_of(r):
    """The result the lane's `sampo check --affected --json` printed, or None: the last JSON object in the output that
    starts a line and carries "exit". T-4418: cli.out prints it over many lines (indent 2) and this read one line, so
    from T-4286's landing no check ever had a result: each ran its suite twice and ended 'cut off 2x at its
    deadline' (10 of 10 on 2026-11-11). Decoded from where it starts, so other output before and after it (the
    lane hand-over's line, a hook's) is passed over, and an object of a test's own is not taken for it."""
    text, decoder = r.stdout or "", json.JSONDecoder()
    for m in reversed(list(re.finditer(r"(?m)^\{", text))):
        try:
            got, _ = decoder.raw_decode(text, m.start())
        except ValueError:
            continue
        if isinstance(got, dict) and "exit" in got:
            return got
    return None


def _run_check(argv, cwd):
    """(CompletedProcess, timed_out): the check in its own session, killed whole past CHECK_WALL_S. T-4410: with
    SAMPO_LANE_CHILD set, so the trunk's sampo checks the lane's tree itself (py.lane_reexec would hand over to the
    lane's own copy, which may not know --hold or may carry a check bug the trunk has fixed); the tests it runs are
    the lane's either way."""
    # T-4514: SAMPO_CHECK_LOG is the file this process writes to, which a second check of the kind is told to read
    log = c.stdout_log()
    env = {**_scrub_env(os.environ), "SAMPO_LANE_CHILD": "1"}
    # T-5589: the check `sampo lane accept` starts is one someone waits on: its tests take freed slots ahead of the
    # background and ordinary runs (an explicit SAMPO_SLOT_PRIORITY=0 opts out, as c.run_command keeps it)
    env[c.SLOT_PRIORITY] = env.get(c.SLOT_PRIORITY) or "1"
    if log:
        env["SAMPO_CHECK_LOG"] = log
    proc = subprocess.Popen(argv, cwd=cwd, env=env,
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, errors="replace", start_new_session=True)
    def stopped(signum, frame):  # sampo lane rm (stop_check): everything the check started ends with this process
        c.kill_tree(proc.pid)  # T-4417: its commands and their test classes run in sessions of their own
        os._exit(128 + signum)
    try:
        before = signal.signal(signal.SIGTERM, stopped)
    except ValueError:  # not the main thread: no handler, the deadline still ends it
        before = None
    # T-4851: the check's lines are copied to this process's stdout (the log 'check started ... log ...' names) as they
    # arrive, and kept whole for _result_of: a check cut off at its deadline leaves what it printed before the kill
    chunks, to_log = [], [True]

    def pump():
        for line in iter(proc.stdout.readline, ""):
            chunks.append(line)
            if to_log[0]:
                try:
                    sys.stdout.write(line)
                    sys.stdout.flush()
                except (OSError, ValueError):  # a log that cannot be written (disk full, closed) must not stall the check's pipe
                    to_log[0] = False
    reader = threading.Thread(target=pump, daemon=True)
    reader.start()
    try:
        start = time.monotonic()
        proc.wait(timeout=CHECK_WALL_S)
        reader.join(max(CHECK_WALL_S - (time.monotonic() - start), 0))  # a survivor holding the pipe open past the deadline
        if reader.is_alive():
            raise subprocess.TimeoutExpired(argv, CHECK_WALL_S)
        return subprocess.CompletedProcess(argv, proc.returncode, "".join(chunks), ""), False
    except subprocess.TimeoutExpired:
        c.kill_tree(proc.pid)  # T-4417: the whole tree, or a survivor keeps its test slots and this pipe open
        reader.join(30)  # something outside the tree holding the pipe: what came before is kept, the rest not waited for
        to_log[0] = False
        return subprocess.CompletedProcess(argv, 124, "".join(chunks), ""), True
    finally:
        if before is not None:
            signal.signal(signal.SIGTERM, before)
        if not reader.is_alive():
            proc.stdout.close()


def _take_slot(slots):
    """T-4491: an flock on the first free slot of `slots` (open files), True; False when every one is held."""
    for f in slots:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            continue
    return False


@contextlib.contextmanager
def _check_turn(p, waits=None, started=None, name="turn", n=None, until=None):
    """T-4416, T-4491: at most lane_checks() lane checks at a time in a project. Five started together (2026-11-11: 1,275
    test modules for 16 slots) were each still running after 15 to 25 minutes and a 59-module one was cut off at its
    run's deadline; in turn the work is the same and the first result comes after one run. One flock per slot
    (check/turn-N.lock), held by the check's own process around its run and released by the kernel however that process
    ends. A free slot is taken at once. With none free, `waits()` once (the task is told: check queued), then the process
    polls for one every TURN_POLL_S, with no session open; `started()` once it has one, if it waited. No signal handler
    is set here, so the SIGTERM of sampo lane rm (stop_check) ends a waiting one. The land's gate and ship do not take it.
    T-4947: `name` and `n` make another pool of the same kind (check/shape-N.lock, shape_runs() of them).
    T-5380: `until`, asked at each poll (never when a slot is free), ends the wait with no slot: the turn yields False
    (True when it holds one), and `started()` is called if it had waited."""
    d = os.path.join(p.dir, "check")
    os.makedirs(d, exist_ok=True)
    slots = [open(os.path.join(d, f"{name}-{i}.lock"), "a") for i in range(n or lane_checks())]
    try:
        waited, got = False, True
        while not _take_slot(slots):
            if until and until():
                got = False
                break
            if not waited:
                waited = True
                if waits:
                    waits()
            time.sleep(TURN_POLL_S)
        if waited and started:
            started()
        yield got
    finally:
        for f in slots:
            f.close()


def _outcome(r, timed_out):
    """T-4528: ('green' | 'red' | 'cut', the check's JSON or None) for a finished `sampo check --affected --json`: green
    is an exit 0 with a result inside the deadline; red is a result that names failures; anything else (the deadline, a
    kill, a crash, no result at all) is cut. One reading for a lane's own check and for a batch's."""
    got = _result_of(r)
    if got is not None and r.returncode == 0 and not timed_out:
        return "green", got
    if got is not None and not got.get("cut_off") and not timed_out:
        return "red", got
    return "cut", got


def _batch_peers(p, main, me, tip):
    """T-4528: the lanes whose check waits its turn behind this one, as (brief, tip), oldest task first, at most
    BATCH_MAX - 1: its process alive and queued (T-4491: with several slots, a check running in another one is no peer:
    marking it green mid-run would send it to a redundant solo check), claimed at the lane's current tip on its first
    try, and not marked for a solo run
    (a batch that went red or was cut off marks its members). T-4563: and whose repo-shape modules ran green at that tip
    (_shape_clear: a batch's run holds the classes, not the other modules). One git call per lane that passes the task's
    own record."""
    out = []
    for x in c.load_briefs(p):
        m = x.meta
        if (x.id == me or m.get("check_state") != "running" or m.get("check_queued") in (None, "", "shape")
                or not _check_alive(m) or int(m.get("check_tries") or 1) != 1):  # T-4947: a shape wait is no turn wait
            continue
        t = _lane_tip(main, x)
        if t and m.get("check_tip") == t and m.get("check_solo") != t and _shape_clear(x, t, main):
            out.append((x, t))
    return sorted(out, key=lambda r: c.id_num(r[0].id))[:max(BATCH_MAX - 1, 0)]


def _batch_argv(base):
    """T-4528: the candidate's check: the lane check's command over everything changed since the trunk it sits on, and
    no --evidence (the run is no one lane's own)."""
    return [os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), "check", "--affected", "--hold", "--json", "--since", base]


def _mark_members(p, main, members, note, solo=False, solo_key="check_solo", queued=None, **meta):
    """T-4528: write `meta` (None removes a key), `solo_key` (check_solo; T-5380: the shape stage's own) = the member's
    tip when `solo`, and `note` on each member (brief, tip) whose check still waits at that tip, and only those: a lane
    whose tip moved or whose check ended meanwhile keeps whatever it has. T-5380: `queued` also requires its
    check_queued to be that still (a shape peer that took a slot meanwhile runs its own stage). The ids written."""
    from sampo import cli
    wrote = []
    for x, t in members:
        def go(y, t=t):
            if y.meta.get("check_state") != "running" or y.meta.get("check_tip") != t or _lane_tip(main, y) != t:
                return
            if queued and y.meta.get("check_queued") != queued:
                return
            for k, v in meta.items():
                if v is None:
                    y.meta.pop(k, None)
                else:
                    y.meta[k] = v
            if solo:
                y.meta[solo_key] = t
            y.append_log(note.replace("{tip}", t[:9]))
            wrote.append(y.id)
        cli.mutate(p, x.id, go, "check", {k: v for k, v in meta.items() if k == "check_state"})
    return wrote


def _batch_check(p, main, b, tip, peers, run=None):
    """T-4528: this lane and the lanes waiting behind it as one candidate: a scratch copy of the trunk with their branches
    merged (a lane that conflicts with the others is left out, as the train leaves it; this lane conflicting means no
    batch), one affected run over the union of their changes. Green: every member that still waits at its tip is marked
    green and queued, in order; the ids covered. Red or cut off: nothing is written for the lanes but a solo mark, so
    each takes its own turn and a red lane is named by its own check (the cost of a miss is this one run). [] when no
    batch ran (a single lane, a conflict with the trunk): the caller checks this lane alone."""
    run = run or _run_check
    base = _git(main, "rev-parse", "HEAD").stdout.strip()
    if not base:
        return []
    try:  # T-4728: a tree removed under the batch is rebuilt once; lost twice, no batch: each lane is checked alone
        return _rebuilding(p, "the batch check", lambda: _batch_once(p, main, b, tip, peers, run, base))
    except c.PolicyError as e:
        print(f"sampo lane accept: {e}", file=sys.stderr)
        return []


def _batch_once(p, main, b, tip, peers, run, base):
    """_batch_check's work on one scratch tree; raises _Lost when something else removes the tree."""
    wt = c.scratch_tree("sampo-batch-", main)  # T-4735
    try:
        if _git(main, "worktree", "add", "-q", "--detach", wt, base).returncode:
            return []
        merged, log = [], []
        for x, t in [(b, tip), *peers]:
            _lost_check(wt)
            if _merge_in(wt, x, t, log, kept={}, p=p):
                merged.append((x, t))
            elif x.id == b.id:
                _lost_check(wt)
                return []
        if len(merged) < 2:
            return []
        got = run(_batch_argv(base), wt)
        _lost_check(wt)  # a run in a vanished folder is no red batch
        what, _ = _outcome(*got)
        if what != "green":
            _mark_members(p, main, merged, f"batch check of {len(merged)} lanes was {'red' if what == 'red' else 'cut off'} "
                                           "on {tip}: each lane is checked alone in turn", solo=True)
            return []
        wrote = _mark_members(p, main, merged, f"check green on {{tip}} as one of a batch of {len(merged)} lanes checked "
                                               f"together on {base[:9]} (one run)", check_state="green", check_pid=None,
                              check_ticks=None, check_failed=None, check_solo=None, check_queued=None,
                              accepted_at=round(time.time(), 1))
        if wrote:
            _queue(p, main, wrote)
        return wrote
    finally:
        _git(main, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
        c.scratch_release(wt)
        _git(main, "worktree", "prune")


def _went_on(got, m, tries):
    """T-4892: whether cut-off try `tries` earns one more past CHECK_TRIES: its check's progress record (cli's
    {classes, not_run}) says it ran at least one class, so the next try, run.py's green classes cached, starts further
    on; within CHECK_TRIES_MAX tries and CHECK_WALL_S of the first try's start (check_first). No record: no."""
    prog = (got or {}).get("progress") or {}
    try:
        ran = int(prog["classes"]) - int(prog["not_run"])
        first = float(m.get("check_first") or 0)
    except (KeyError, TypeError, ValueError):
        return False
    return ran > 0 and tries < CHECK_TRIES_MAX and 0 < first and time.time() - first < CHECK_WALL_S


def _accept_check_child(a):
    """T-4286: the lane's check process: run the check in the lane, then act on its result. Green: the lane is queued
    first, the same call accept makes (a land not running is started). Red: left out, its failing classes (from the
    run's record, via the check's JSON) on the task and no retry until the tip moves. Cut off (the deadline, a kill, no
    result at all): started once more, then reported. A lane whose tip moved meanwhile is judged by none of it.
    T-4528: taking the turn, a lane whose check a batch already marked green at its tip runs nothing, and one with
    other lanes waiting behind it checks them with itself as one candidate (_batch_check); a batch that did not go
    green falls through to this lane's own check."""
    from sampo import cli
    p = c.Project(*a["project"])
    b = cli.need_brief(p, a["id"])
    main, tip, tries = a["main"], a["tip"], int(a.get("tries") or 1)
    if tries == 1 and _shape_wanted(b, main, tip):  # T-4563: the modules first, before the turn: lanes run theirs together
        with _check_turn(p, lambda: _set_check(p, b.id, f"shape queued: {shape_runs()} lanes' repo-shape modules run at once "
                                                        "in this project (T-4947); they start when one ends", check_queued="shape"),
                         lambda: _set_check(p, b.id, check_queued=None), name="shape", n=shape_runs(),
                         until=lambda: _shape_cleared(p, main, b.id, tip)) as slot:
            # T-4947: at most shape_runs() at once; a tip that moved during the wait runs nothing
            if not slot:  # T-5380: a batch cleared it while it waited: out of the shape queue at once, no slot taken
                _set_check(p, b.id, check_queued=None)
                verdict = "green"
            else:
                verdict = _shape_stage(p, b, main, tip) if _lane_tip(main, cli.need_brief(p, b.id)) == tip else "moved"
        if verdict == "red":
            return 1  # refused at its tip: recorded on the lane, and no long check runs
        if verdict == "moved":
            return 0
        cur = cli.need_brief(p, b.id)
        if _lane_tip(main, cur) == tip and _clean_run(cur, tip, main):
            # T-10628: the lane's own affected run passed at this tip and the modules just ran green at it (the run held
            # no modules: the old four classes, or none): that is the whole of what the long check would prove
            _set_check(p, b.id, f"check green on {tip[:9]}: its affected run passed at the tip, the repo-shape modules ran green",
                       check_state="green", check_pid=None, check_ticks=None, check_failed=None, check_queued=None,
                       accepted_at=round(time.time(), 1))
            _queue(p, main, b.id)
            return 0
    r, timed_out = None, False
    with _check_turn(p, lambda: _set_check(p, b.id, f"check queued: {lane_checks()} lane check(s) run at once in this "
                                                    "project (T-4491); it starts when one ends", check_queued="1"),
                     lambda: _set_check(p, b.id, check_queued=None)):
        cur = cli.need_brief(p, b.id)
        if _lane_tip(main, cur) == tip:  # a tip that moved during the wait: no suite for nothing
            if cur.meta.get("check_state") == "green" and cur.meta.get("check_tip") == tip:
                return 0  # T-4528: a batch checked it while it waited, and queued it
            if tries == 1 and cur.meta.get("check_solo") != tip and _shape_clear(cur, tip, main):
                try:
                    peers = _batch_peers(p, main, b.id, tip)
                    if peers and b.id in _batch_check(p, main, cur, tip, peers):
                        return 0
                except Exception as e:  # a batch that cannot be built costs nothing: the lane's own check follows
                    print(f"batch check skipped: {type(e).__name__}: {c.redact(str(e))[:200]}", file=sys.stderr)
            # T-4563: the modules ran green at this tip (they hold the classes): the hold check runs the rest without them
            argv = [*a["argv"], "--shape-green"] if cur.meta.get("check_shape") == tip else a["argv"]
            # T-4404: the code this run starts with, taken after the wait for a slot: a red one is held against this stamp
            _set_check(p, b.id, check_code=_checker_stamp(main))
            r, timed_out = _run_check(argv, b.meta.get("lane") or main)
    got = _result_of(r) if r is not None else None
    b = cli.need_brief(p, b.id)
    if r is None or _lane_tip(main, b) != tip:
        _set_check(p, b.id, f"check on {tip[:9]} discarded: the lane tip moved; sampo lane accept {b.id} checks the new one",
                   **dict.fromkeys(_CHECK_KEYS))  # every key: a leftover tries or failed list would mislead the next one
        return 0
    what, got = _outcome(r, timed_out)
    if what == "green":
        _set_check(p, b.id, f"check green on {tip[:9]}", check_state="green", check_pid=None, check_ticks=None,
                   check_failed=None, check_queued=None, accepted_at=round(time.time(), 1))
        _queue(p, main, b.id)
        return 0
    if what == "red":
        failed = " ".join(str(x) for x in got.get("failed") or [])[:500]
        _set_check(p, b.id, f"its lane's check is red: {failed or 'no failing class recorded'} (tip {tip[:9]}; no retry "
                            "until the tip moves)", check_state="red", check_failed=failed, check_pid=None, check_ticks=None,
                   check_shape=None, check_queued=None)  # T-4563: a red check no longer rests on the shape modules' green
        return 1
    try:
        if (tries < CHECK_TRIES or _went_on(got, b.meta, tries)) and _start_check(p, b, main, tip, a.get("since"), tries + 1):
            return 1
    except _ClaimLost:  # another process started this lane's check meanwhile: it reports
        return 1
    rerun = None  # T-4767: the --timeout the deadline line advised, kept for the hold line (a hand run is the way back)
    if got is None and not timed_out:  # T-4410: it ended on its own (a usage error, a crash): nothing was cut off
        last = next((x.strip() for x in reversed((r.stdout or "").splitlines()) if x.strip()), "no output")
        what = f"check gave no result {tries}x on {tip[:9]} (exit {r.returncode}): {c.redact(last)[:200]}"
        tail = f"run sampo check --affected --hold --evidence {b.id} in the lane"
    else:  # T-4491: the deadline line cli's check printed (its limit, the classes that ran, the larger rerun), when it did
        dl = c.redact(str((got or {}).get("deadline") or ""))[:400]
        what = f"check cut off {tries}x on {tip[:9]}" if dl else f"check cut off {tries}x at its deadline on {tip[:9]}"
        tail = dl or f"run sampo check --affected --hold --evidence {b.id} in the lane"
        rerun = (re.search(r"--timeout (\d+(?:\.\d+)?)\b", dl) or [None, None])[1]
    log = b.meta.get("check_log")  # T-4851: the check's lines, as far as it got
    _set_check(p, b.id, f"{what}: {tail}" + (f" (its output: {log})" if log else ""), check_state="cut_off",
               check_pid=None, check_ticks=None, check_queued=None, check_cut_timeout=rerun)
    return 1


# ---------------------------------------------------------------- sampo lane accept (T-3922)

AUDIT_FORM = "--audit LENS HOW RESULT"


def _audit_rows(args):
    """T-4391: the audits typed to `lane accept`, every one read before anything is recorded or started. Python 3.14's
    argparse lets an option taking three values take the next option as its last value when one is short, so
    `--audit intent TEXT --audit adversary TEXT` was one audit whose RESULT was "--audit"; the words after it fell into the
    command's task-id list, and the second audit was dropped without a word. A refused audit names the lens it could
    not read and shows the form; a known lens, a non-empty HOW and RESULT, and no value that is one of the command's own
    options are all it takes."""
    from sampo import cli
    rows = [tuple(x) for x in (getattr(args, "audit", None) or [])]  # T-5516: none typed is fine: audits on the brief count
    lane = next(a for a in cli.build_parser()._actions if isinstance(a, cli.argparse._SubParsersAction)).choices["lane"]
    flags = set(lane._option_string_actions)
    form = f"{AUDIT_FORM}: a lens ({', '.join(c.AUDIT_LENSES)}), then how it was done, then the result, each one word or quoted"
    for lens, how, result in rows:
        for name, value in (("HOW", how), ("RESULT", result)):
            if value.startswith("--") and value.partition("=")[0] in flags:
                raise cli.UsageError(f"could not read the {lens} audit: its {name} is the option {value} (an audit takes "
                                     f"three values, repeat --audit for each lens); {form}")
            if not value.strip():
                raise cli.UsageError(f"could not read the {lens} audit: its {name} is empty; {form}")
    bad = sorted({lens for lens, _, _ in rows if lens not in c.AUDIT_LENSES})
    if bad:
        raise cli.UsageError(f"unknown lens {', '.join(bad)}; {form}")
    more = list(getattr(args, "more", None) or [])
    if more:  # words after the audits that no audit took: a dropped audit's, never a task id (accept takes one lane)
        raise cli.UsageError(f"could not read {', '.join(repr(w) for w in more)} after the "
                             f"{rows[-1][0] + ' audit' if rows else 'audit options'}; {form}")
    return rows


# T-5516: the hand-close reasons with a known clearing command, in the order their groups print. The first text that holds
# one of them names the group. Any other reason clears the way its per-lane line says: focus, then finish.
_HAND_REASONS = [
    ("no audit recorded", 'sampo task audit {t} <lens> "<what you checked>" "<result>"'),
    ("audits predate the lane tip", 'sampo task audit {t} <lens> "<what you checked>" "<result>"'),
]
_HAND_FALLBACK = "sampo focus {t}; sampo task finish {t}"


def _lane_only(text):
    """T-3969: True for a hand-close reason about a closed, merged task's lane folder only (nothing left to finish)."""
    return "merged and closed; its lane stays" in text or "a process is working in its lane" in text


def _hand_close_lines(left):
    """T-5516: the hand-close leftovers [(id, why)] as one line per reason, `  hand close group (N) REASON: IDS (clear with:
    COMMAND, once for each id)`, N the lanes it leaves and COMMAND filled for the first id, then the per-lane lines as
    they were. The known reasons come first in _HAND_REASONS order; any other reason groups by its text with shas and
    task ids blanked, in first-seen order."""
    groups = {}  # reason: (command, [ids])
    for t, w in left:
        text = " ".join(str(w).split())
        if _lane_only(text):
            continue
        known = next(((lab, cmd) for lab, cmd in _HAND_REASONS if lab in text), None)
        label, cmd = known or (re.sub(r"\bT-\d+\b", "<id>", re.sub(r"\b[0-9a-f]{7,40}\b", "<sha>", text)), _HAND_FALLBACK)
        groups.setdefault(label, (cmd, []))[1].append(t)
    known_labels = [lab for lab, _ in _HAND_REASONS]
    order = [lab for lab in known_labels if lab in groups] + [lab for lab in groups if lab not in known_labels]
    lines = [f"  hand close group ({len(groups[lab][1])}) {lab}: {', '.join(groups[lab][1])} (clear with: "
             f"{groups[lab][0].format(t=groups[lab][1][0])}, once for each id)" for lab in order]
    # T-3969: a closed task's lane that stays names its own way out (or waits for the process in it): no focus and finish
    return lines + [f"  hand close {t}: {w}" + ("" if _lane_only(" ".join(str(w).split())) else
                                              f" (then sampo focus {t}; sampo task finish {t})") for t, w in left]


def _counted_lenses(b, path):
    """T-5516: the lenses with an audit on the brief recorded against the lane's current tree, whoever recorded it
    (sampo task audit, a reviewer's report, or accept's own rows). The tree decides, as audit_blockers judges it, not
    the clock: an audit with no tree, or one against another tree, counts none."""
    tree = c.worktree_id(path)
    return {lens for lens, _, t in b.audits() if tree and t == tree} if tree else set()


def _accept_gaps(b, path, main, rows, counted=(), p=None, tier_out=None):
    """T-4487: what the close would refuse for the lane at `path` once these audits (rows) are on its brief: the lens
    groups its process tier needs (cli._audit_gaps, the close's own rule), and adversary when the lane's own diff is
    security-sensitive (the close's _audit_gaps). Judged against the lane's tree, before anything is recorded.
    T-5516: a lens in `counted` (an audit on the lane's tree, see _counted_lenses) is given without a row.
    T-5715: the lane's diff is read once, for the sensitive check and the process tier (core.ptier_now, linked tests
    from project `p`'s map); `tier_out`, a dict, gets the tier and its reasons for the caller to stamp."""
    from sampo import cli
    from sampo import lanes
    tree = c.worktree_id(path)
    base = c.task_base(main, b)  # the close reads the same start point: a task with none is judged on its audits alone
    if base:  # T-7292: once the lane merged trunk, its own diff starts at their merge-base: trunk's code isn't its change
        base = c.lane_base(path, b) or base
    # T-6168 review: a task whose start is pruned (or never kept) is read against main for the speed gate, so a hook-path
    # child can't pass by its base being gone; the audit side keeps the no-base rule
    from sampo import foresight
    # T-6168 review: the integration branch this clone names, else the first of main/master that exists (a master-only
    # clone with no origin/HEAD has no 'main' to read the lane against)
    # T-7325: a task with no start (captured, then handed a lane) is read from where the lane left the main checkout's
    # branch (lane_base's merge-base), not from origin's main, which trails trunk: trunk's own hook-path code read as
    # the lane's and refused T-7190's accept
    use = base or (c.lane_base(path, b) if tree else None) or next(
        (ref for ref in dict.fromkeys([foresight.default_branch(main), "main", "master"])
         if c._git(main, "rev-parse", "--verify", "-q", ref + "^{commit}", fail=None)), "main")
    names = c.task_diff(path, use, "--name-only", "--no-renames") if tree else None
    diff = c.task_diff(path, use, "--no-renames") if names is not None else None  # T-6168 review: a rename adds no lines
    if not base:
        risky = []
        ptier, why = c.unmeasured_ptier(b), []
    elif names is None:  # unreadable: counted as sensitive, as the close does
        risky = ["diff unavailable, so its content wasn't checked"]
        ptier, why = c.unmeasured_ptier(b), []
    else:
        files = sorted(set(names.splitlines()))
        risky = c.sensitive(files, diff or "")
        ptier, why = c.ptier_now(b, files, diff or "", cli._tests_linked(p, b, files) if p else {})
    speed, speed_notes = [], []  # T-6168: a blatant slowdown on a hot path blocks; a measured win with a bound passes (its note in tier_out)
    if names is None or diff is None:  # T-6168 review: fail closed: a diff git can't read is a hot path nobody checked
        speed = ["speed: the lane's diff can't be read, so its hot path wasn't checked (T-6168): accept again once git reads it"]
    else:
        speed, speed_notes = lanes.speed_blocks(sorted(set(names.splitlines())), diff, lambda: lanes.lane_numbers(b),
                                                root=path)  # T-7377 review: the lane's files, parsed for import-time lines
    if tier_out is not None:
        tier_out["speed_notes"] = speed_notes
    if tier_out is not None:
        tier_out.update(ptier=ptier, why=why)
    given = [(lens, how) for lens, how, _ in rows] + [(lens, "") for lens in sorted(counted)]
    # T-4502: the close's own rule (cli._audit_gaps): a security-sensitive diff asks the adversary lens once
    gaps = cli._audit_gaps(b, given, b.audit_blockers(tree=tree, groups=c.audit_groups(b.tier, ptier)), ptier, risky,
                           tree)
    return gaps + speed


def _close_refusals(p, b, path, ptier=None):
    """T-9061: what the close would refuse for the lane at `path` that the land cannot settle itself: each close line the
    brief lacks (_close_gaps) that the land does not draft (_lands_drafts), and the brief-and-diff gates finish checks
    before its runs (scope, children, self docs, file map, test-only plans, .fmproved proofs). A red→green proof is one
    of them: the land cannot record it, so the lane must (sampo task prove). Read before anything is recorded or merged,
    so a lane that could not close is never merged into the trunk. An open andon (the lane's ANDON.md) is a gap too: the
    lane stopped to ask, so it cannot close until the andon is answered (the land itself keeps trunk's ANDON.md, _andon_off)."""
    from sampo import cli, miss, triggers, grants
    from sampo import docs as sdocs
    base = b.meta.get("base") or ""
    gaps = [g for g in _close_gaps(b, ptier) if not _lands_drafts(g, path, base)]
    lb = c.lane_base(path, b)  # the lane's own start: its files are read from the lane, which the trunk has not got yet
    names = c.task_diff(path, lb, "--name-only", "--no-renames") if lb else None
    view = cli._own_view(p, b, lb, changed=set(names.splitlines()), landing=False) if names is not None else None
    touches, _risky, _gone, _diff = cli._task_view(p, b)
    gaps += cli._scope_gaps(p, b, touches) + cli._child_gaps(p, b) + cli._self_docs_gaps(p, b, view, tree=path) \
        + cli._file_map_gaps(p, b, view) + cli._tests_only_gaps(p, b, view) + cli._proved_gaps(p, b, view=view)
    gaps += cli._kind_gaps(b, c.first_touch(p, b.id))  # the CLEAN lock and the RESEARCH decision: the brief and the hooks
    if lb and c.owes_close_fields(ptier or c.ptier_now(b)[0], b.tier):  # docs drift, read from the lane (T-6026's base)
        gaps += sdocs.task_docs(path, b.section("Docs impact"), lb)[0]
    gaps += miss.safe_gaps(p, b) + triggers.safe_follow_gaps(p, b) + grants.safe_secret_gaps(p, b)
    first = c.andon_first(path)  # T-9061 review: an open andon names itself as a gap, first line only
    if first is not None:
        gaps.append(f"an open andon in the lane's ANDON.md: {first[:160]} (answer it with sampo lane andon)")
    return gaps


SHAPE_WALL_S = 900  # T-4542: the repo-shape modules in a lane before its long check; past it, no verdict (the check runs them)


def _shape_tree(path):
    """T-4542: whether a lane's tree is a Sampo tree with the repo-shape modules (another project's is not held to them)."""
    return os.path.isfile(os.path.join(path, "plugin", "tests", "run.py"))


SHAPE_BATCH_WALL_S = 2 * SHAPE_WALL_S  # T-5380: a batch's run, over the merged tree of up to BATCH_MAX lanes; a cut one costs each lane its own run on top
SHAPE_BATCH_WALL_ENV = "SAMPO_SHAPE_BATCH_WALL_S"


def shape_batch_wall():
    """T-5380: the wall of a shape batch's run in seconds (SAMPO_SHAPE_BATCH_WALL_S, a positive whole number; else
    SHAPE_BATCH_WALL_S): a larger tree than one lane's, and a cut one makes every member run its own stage after it."""
    try:
        got = int(c.env_get(SHAPE_BATCH_WALL_ENV) or SHAPE_BATCH_WALL_S)
    except ValueError:
        return SHAPE_BATCH_WALL_S
    return got if got > 0 else SHAPE_BATCH_WALL_S


LIVE_SCANS = ("test_state_write_inventory", "test_guard_option_inventory", "test_outward_sink_inventory",  # T-7666: the
              "test_private_sink_inventory", "test_code_write_hygiene", "test_crash_hygiene", "test_suite_hygiene",  # whole-tree
              "test_budget", "test_cpu_budget", "test_smith_budget", "test_map_room", "test_private_terms")  # scans
LIVE_EXTRA_WALL_S = SHAPE_WALL_S  # T-7666: the live gate's extra run (one run.py call, its -j workers in parallel): past it, the rest are named, not run
LIVE_BASE_EXTRA_WALL_S = SHAPE_WALL_S // 3  # T-10104: the base's own judgment of a red extra, its wall of its own (never what the extras left)


def _extra_run(path, names, wall):
    """T-7666, T-10104: (red, unrun, secs) for the extra modules or classes `names` run in `path` as ONE run.py call (its
    -j workers run them in parallel), `wall` seconds. A cut run names its names unrun (no verdict: neither red nor
    forgiven) except the classes its record shows red, which stay red. A spent wall runs none. Red is the failing classes
    the run named (the names it ran, when it named none)."""
    bad = [n for n in names if not _SHAPE_CLASS_ID.fullmatch(n)]  # no run takes it: unrun, never the default set
    names = [n for n in names if n not in bad]
    red, unrun, t0 = [], list(bad), time.monotonic()
    if not names:
        return red, unrun, 0.0
    if wall <= 0:  # _shape_run reads a 0 wall as its default: a spent wall runs nothing
        return red, unrun + names, 0.0
    failed = []
    verdict, got = _shape_run(path, wall, ", ".join(n.replace(".", "::", 1) for n in names), priority=True, failed=failed)
    if verdict == "red":
        red += [n.strip() for n in (got or "").split(",") if n.strip()] or names
    elif verdict == "cut":
        red += failed
        unrun += [n for n in names if n not in failed]
    return red, unrun, time.monotonic() - t0


_SHAPE_CLASS_ID = re.compile(r"[A-Za-z_]\w*(?:(?:\.|::)[A-Za-z_]\w*)?")  # a failing class as the run record names it: module[.Class]
_NO_TEST_MATCHES = re.compile(r"(?m)^run\.py: no test matches ([^\n;]*)")  # run.py's own line, as its early exit prints it
_TESTS_RAN = re.compile(r"(?m)^Ran [1-9]\d* tests?\b")  # a run that ran tests did not end for want of a match


def _shape_selectors(classes):
    """T-5853: run.py's names for `classes` (the red classes a run named, joined: `module.Class` becomes `module::Class`,
    a bare module stays), or None for the whole repo-shape set: no class, or a name that is no class id (never put
    into a command)."""
    names = [n for n in re.split(r"[,\s]+", classes or "") if n]
    if not names or not all(_SHAPE_CLASS_ID.fullmatch(n) for n in names):
        return None
    return list(dict.fromkeys(n.replace(".", "::") for n in names))


SHAPE_KEEP_BYTES = 200_000  # T-7901: the tail of a red repo-shape run a refusal keeps beside it


def _keep_output(path, out):
    """T-7901: a red or cut repo-shape run's output (redacted, its last SHAPE_KEEP_BYTES) written to `path`, for the
    refusal to name; a file nobody can write is left unwritten (the refusal still names its classes)."""
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        c.write_atomic(path, c.redact(out or "")[-SHAPE_KEEP_BYTES:])
    except OSError:
        pass


def _shape_run(path, wall=None, classes=None, priority=False, keep=None, failed=None, tests=None):
    """T-4542: ('green' | 'red' | 'cut', the failing classes named) for the repo-shape modules run once in the lane's tree,
    niced. Red names the classes its run record carries (else the classes its output names). Cut is no verdict (the
    deadline, a run that left no record and named no class): the lane's own check runs the same classes with --hold.
    T-5380: `wall` (seconds) replaces SHAPE_WALL_S: a batch's run has its own.
    T-5853: `classes` (the names a red run gave) narrows the run to them: a tree that has none of a class (a lane adds
    its module, and the subset leaves that lane out) is not red there, so run.py's "no test matches" for a name drops
    it and the rest run (none left: green). Only run.py's own line counts (at a line start, no "Ran N tests" line), and
    a class whose module file is in the tree runs as the bare module (it may fail to import).
    T-8484: `priority` (the land's runs: batch, base, extra) takes the next freed test slot ahead of ordinary runs, as
    the land's gate runs do; a builder-busy machine otherwise spends the whole wall waiting for one and cuts the run.
    T-7901: `keep` (a file path) gets a run's output when it isn't green (_keep_output), so a refusal can name it.
    T-10104: `failed` (a list) gets the classes the run's record (or output) shows failed, cut or not: a cut run's reds
    it did find stay red for the caller, its unfinished names stay unrun.
    T-5811: `tests` (a list) gets the failing test ids the record carries (module.Class.test)."""
    names = _shape_selectors(classes)
    while True:
        cmd = c.repo_shape_cmd(names)
        rid = c.new_run_id(cmd)
        code, out = c.run_command(path, cmd, wall or SHAPE_WALL_S, niced=True, run_id=rid, origin="land",
                                  priority=priority)
        if code == 0:
            return "green", ""
        gone = {n.strip() for n in m.group(1).split(",")} & set(names) if names and code == 1 and (
            m := _NO_TEST_MATCHES.search(out or "")) and not _TESTS_RAN.search(out) else set()
        if not gone:
            break
        # a `module::Class` whose module file is in the tree matches nothing when that module fails to import (run.py
        # names it `unittest.loader._FailedTest.<module>`): the bare module runs, and its import failure is the red
        left = []
        for n in names:
            mod = n.partition("::")[0]
            if n not in gone:
                left.append(n)
            elif "::" in n and mod not in gone and os.path.isfile(os.path.join(path, "plugin", "tests", mod + ".py")):
                left.append(mod)  # a bare module is dropped when it matches nothing too, so this ends
        if not (names := list(dict.fromkeys(left))):
            return "green", ""
    rec = c.run_record(path, cmd, rid) if code else None
    if keep:
        _keep_output(keep, out)
    got = sorted({f["class"] for f in (rec or {}).get("failed") or [] if f.get("class")}) or c.failed_classes(out)
    if failed is not None:
        failed += got
    if code == 124 or (rec or {}).get("not_run"):
        return "cut", ""
    if tests is not None:  # T-5811: the failing test ids the record carries, module.Class.test (one with a name)
        tests.extend(f"{f['class']}.{f['test']}" for f in (rec or {}).get("failed") or []
                     if f.get("class") and f.get("test"))
    return ("red", ", ".join(got)) if got else ("cut", "")


def _shape_wanted(b, main, tip):
    """T-4563: whether a lane's check child runs its repo-shape modules first: a Sampo tree with the modules, and no green
    at this tip yet (a green one, or a batch's, needs no run)."""
    m = b.meta
    if m.get("check_shape") == tip or (m.get("check_state") == "green" and m.get("check_tip") == tip):
        return False
    return _shape_tree(m.get("lane") or main)


def _shape_clear(b, tip, main):
    """T-4563: whether a lane's repo-shape modules are clear at `tip` for a batch to queue it: they ran green there, or the
    lane's tree has none (another project's)."""
    return b.meta.get("check_shape") == tip or not _shape_tree(b.meta.get("lane") or main)


def _shape_peers(p, main, me, tip):
    """T-5380: the lanes whose shape stage waits for a slot behind this one, as (brief, tip), oldest task first, at most
    BATCH_MAX - 1: their process alive and queued as 'shape' (one that took a slot is running its own stage), claimed
    at the lane's current tip on its first try, not already cleared there, not marked for a solo stage, and not held by
    another live leader's batch (check_shape_lead: a second slot's leader would run the same lanes again)."""
    out = []
    for x in c.load_briefs(p):
        m = x.meta
        if (x.id == me or m.get("check_state") != "running" or m.get("check_queued") != "shape" or not _check_alive(m)
                or int(m.get("check_tries") or 1) != 1 or _shape_held(m, me)):
            continue
        t = _lane_tip(main, x)
        if t and m.get("check_tip") == t and m.get("check_shape") != t and m.get("check_shape_solo") != t:
            out.append((x, t))
    return sorted(out, key=lambda r: c.id_num(r[0].id))[:max(BATCH_MAX - 1, 0)]


def _shape_held(m, me):
    """T-5380: whether a lane's meta carries a shape batch's claim ('<leader id>:<pid>:<ticks>') of a live process other
    than lane `me`'s (a dead leader's, a reused pid's, a malformed one is no claim)."""
    lead, _, rest = str(m.get("check_shape_lead") or "").partition(":")
    try:
        pid, ticks = (int(x) for x in rest.split(":"))
    except ValueError:
        return False
    return bool(lead) and lead != me and ticks > 0 and _ticks(pid) == ticks


def _shape_claim_id(lead):
    """T-5380: '<lead lane id>:<this pid>:<its start ticks>', the value a leader writes as check_shape_lead."""
    return f"{lead}:{os.getpid()}:{_ticks(os.getpid())}"


def _shape_claim(p, main, members, claim, held):
    """T-5380: write check_shape_lead = `claim` on each member (brief, tip) that still waits for a shape slot at that tip
    and that no other live leader holds, under the brief's lock (two leaders asking at once get disjoint lanes). Each
    one written is appended to `held` as it is (so a failure part way still leaves the caller what to drop): the list."""
    from sampo import cli
    lead = claim.partition(":")[0]
    for x, t in members:
        def go(y, t=t):
            m = y.meta
            if (m.get("check_state") != "running" or m.get("check_tip") != t or m.get("check_queued") != "shape"
                    or _lane_tip(main, y) != t or _shape_held(m, lead)):
                return
            m["check_shape_lead"] = claim
            held.append((y, t))
        cli.mutate(p, x.id, go, "check", {})
    return held


def _shape_unclaim(p, members, claim):
    """T-5380: drop `claim` from each member's brief (a claim another leader has since written stays)."""
    from sampo import cli
    for x, _ in members:
        def go(y):
            if y.meta.get("check_shape_lead") == claim:
                y.meta.pop("check_shape_lead", None)
        try:
            cli.mutate(p, x.id, go, "check", {})
        except Exception as e:  # a lane removed meanwhile; a dead leader's claim reads as none anyway
            print(f"shape claim not dropped on {x.id}: {type(e).__name__}", file=sys.stderr)


def _shape_cleared(p, main, me, tip):
    """T-5380: whether a batch has cleared lane `me`'s repo-shape modules at `tip` (its tip still that): the lane
    waiting for a shape slot leaves the queue at once."""
    from sampo import cli
    cur = cli.need_brief(p, me)
    return cur.meta.get("check_shape") == tip and _lane_tip(main, cur) == tip


def _shape_batch(p, main, b, tip, peers, run=None):
    """T-5380: this lane and the lanes waiting for a shape slot as one candidate: a scratch copy of the trunk with their
    branches merged (a lane that conflicts with the others is left out; this lane conflicting means no batch), the
    repo-shape modules run once on it. Green: every member that still waits at its tip is marked check_shape = tip (the
    peers also still queued as 'shape'), so each skips its own stage; True when this lane is one. Red or cut off: no one
    is cleared, each member gets a check_shape_solo mark and runs its own stage (the cost of a miss is this one run).
    False when no batch ran (a single lane, a conflict with the trunk): the caller runs this lane's stage alone.
    The peers are claimed first (check_shape_lead, dropped when the batch ends) so a second slot's leader batches others;
    the run has its own wall (shape_batch_wall())."""
    run = run or _shape_run
    base = _git(main, "rev-parse", "HEAD").stdout.strip()
    if not base:
        return False
    claim, held = _shape_claim_id(b.id), []
    try:
        peers = _shape_claim(p, main, peers, claim, held)
        if not peers:
            return False
        # T-4728: a tree removed under the batch is rebuilt once; lost twice, no batch
        return _rebuilding(p, "the shape batch", lambda: _shape_batch_once(p, main, b, tip, peers, run, base))
    except c.PolicyError as e:
        print(f"shape batch skipped: {c.redact(str(e))[:200]}", file=sys.stderr)  # the check child's own line
        return False
    finally:
        _shape_unclaim(p, held, claim)


def _shape_batch_once(p, main, b, tip, peers, run, base):
    """_shape_batch's work on one scratch tree; raises _Lost when something else removes the tree."""
    wt = c.scratch_tree("sampo-shape-", main)  # T-4735
    try:
        if _git(main, "worktree", "add", "-q", "--detach", wt, base).returncode:
            return False
        merged, log = [], []
        for x, t in [(b, tip), *peers]:
            _lost_check(wt)
            if _merge_in(wt, x, t, log, kept={}, p=p):
                merged.append((x, t))
            elif x.id == b.id:
                _lost_check(wt)
                return False
        if len(merged) < 2:
            return False
        what = run(wt, shape_batch_wall())[0]
        _lost_check(wt)  # a run in a vanished folder is no red batch
        n, mine, theirs = len(merged), merged[:1], merged[1:]
        if what != "green":
            _mark_members(p, main, merged, f"shape batch of {n} lanes was {'red' if what == 'red' else 'cut off'} on {{tip}}: "
                                           "each lane runs its own repo-shape stage", solo=True, solo_key="check_shape_solo")
            return False
        note = f"repo-shape modules green on {{tip}} as one of a batch of {n} lanes (one run on {base[:9]}): no stage of its own"
        got = _mark_members(p, main, mine, note, check_shape=tip)
        for x, t in theirs:  # check_shape is each member's own tip: one call each; only those still waiting for a slot
            _mark_members(p, main, [(x, t)], note, queued="shape", check_shape=t)
        return b.id in got
    finally:
        _git(main, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
        c.scratch_release(wt)
        _git(main, "worktree", "prune")


def _shape_stage(p, b, main, tip):
    """T-4563: the lane's repo-shape modules, run first in its check child, before the turn (so lanes run theirs at once).
    'red': the lane's tip is recorded red with the failing classes (no retry until it moves) and no long check runs.
    'green': check_shape = tip, so the hold check runs without the classes. 'cut': no verdict, the long check runs them.
    'moved': the tip changed meanwhile; nothing is written, the newer tip's check decides."""
    from sampo import cli
    cur = cli.need_brief(p, b.id)
    if cur.meta.get("check_shape") == tip and _lane_tip(main, cur) == tip:
        return "green"  # T-5380: a batch run by another lane's stage cleared it while it waited for its slot
    if cur.meta.get("check_shape_solo") != tip:
        try:
            peers = _shape_peers(p, main, b.id, tip)
            if peers and _shape_batch(p, main, cur, tip, peers):
                return "green"
        except Exception as e:  # a batch that cannot be built costs nothing: the lane's own stage follows
            print(f"shape batch skipped: {type(e).__name__}: {c.redact(str(e))[:200]}", file=sys.stderr)
    code = _checker_stamp(main)  # T-4404: taken before the run, as the long check's is: this red is held against it too
    verdict, names = _shape_run(b.meta.get("lane") or main)
    if _lane_tip(main, cli.need_brief(p, b.id)) != tip:
        return "moved"
    if verdict == "red":
        failed = " ".join(names.split(", "))[:500]
        _set_check(p, b.id, f"its repo-shape modules are red in its lane: {failed} (tip {tip[:9]}; no long check was run; "
                            "fix them, commit, and accept again)", check_state="red", check_tip=tip, check_failed=failed,
                   check_pid=None, check_ticks=None, check_shape=None, check_code=code)
    elif verdict == "green":
        _set_check(p, b.id, f"repo-shape modules green on {tip[:9]}: the check runs the rest without the classes",
                   check_shape=tip)
    return verdict


def accept(p, b, main, args):
    """T-3922: a reviewed lane in one call: each --audit (lens, how, result) recorded on its brief from the lane's tree,
    the close's missing lines named, and the lane queued first (first_ids): into a running land at its next train
    boundary, or with none running a detached land starts now and trains it first (accept never waits on it). Only a lane awaiting a merge is queued (quiet 0:
    the review just happened); any other lane says why. Nothing is forced, granted or closed beyond land's own close."""
    from sampo import cli
    from sampo import lanes
    try:
        rows = _audit_rows(args)  # T-4391: refused before anything is recorded or started
    except cli.UsageError as e:  # T-5716: a mistyped audit logs one gate event, then refuses as before
        c.log_gate_refused(p, "accept:audit", task=b.id, where="accept", why=str(e))
        raise
    path = b.meta.get("lane") or ""
    if not path or not os.path.isdir(path):
        msg = f"{b.id} has no lane to accept (fm lane brief {b.id} starts a builder)"
        # T-5716: each accept refusal logs one gate event
        c.log_gate_refused(p, "accept:no-lane", task=b.id, where="accept", why=msg)
        raise c.PolicyError(msg)
    tip = _lane_tip(main, b)
    clean = _clean_run(b, tip, main)  # T-4286: a passing run at its tip with the repo-shape modules proven (T-10628, see there)
    skip_check = bool(getattr(args, "no_check", False))
    if skip_check and not clean:  # refused before anything is recorded
        msg = (f"{b.id} has no passing affected run at its tip with the repo-shape modules proven "
               f"({', '.join(c.repo_shape_modules())}): --no-check would queue it without them. Drop --no-check: accept runs "
               f"the modules in seconds (closure reuse) and, with the lane's own affected run passing at its tip, queues it "
               f"without the long check")
        c.log_gate_refused(p, "accept:no-check", task=b.id, where="accept", why=msg)
        raise c.PolicyError(msg)
    counted = _counted_lenses(b, path)  # T-5516: audits already on the brief for the lane's tree count, typed or not
    tier = {}  # T-5715: the process tier the lane's diff scored, filled by _accept_gaps
    gaps = _accept_gaps(b, path, main, rows, counted, p=p, tier_out=tier)
    gaps += _close_refusals(p, b, path, tier.get("ptier") or None)  # T-9061: the land merges only a lane its close accepts
    if gaps:  # T-4487: refused before anything is recorded or started: the close would refuse the lane for these
        msg = (f"{b.id} not accepted, nothing recorded: the close would refuse this lane: {'; '.join(gaps)}. "
               f"Accept again with the audits it names ({AUDIT_FORM}, one per lens) and the lines it names")
        c.log_gate_refused(p, "accept:gaps", task=b.id, where="accept", why=msg)
        if not rows and not counted:  # T-5516: nothing typed and nothing on the brief after the tip: a usage refusal
            raise cli.UsageError(msg)
        raise c.PolicyError(msg)
    tree = c.worktree_id(path)
    added = 0
    for lens, how, result in rows:
        _, new = cli.mutate(p, b.id, lambda x, lens=lens, how=how, result=result: _add_audit_once(x, lens, how, result, tree),
                            "audit", {"lens": lens, "how": how, "result": result})  # T-5555: whole, as the task keeps it
        added += bool(new)
    if tip and (rows or counted):  # T-5359: the review saw this tip: for a lane whose launcher lives (no builder_returned)
        # that is its return, so the awaiting test below counts it; accepted_at is still stamped only when the lane really
        # queues (T-4239). T-5516 item 8: an accept that recorded and counted no audit saw nothing, so it stamps nothing
        cli.mutate(p, b.id, lambda x: x.meta.__setitem__("reviewed_tip", tip), "reviewed", {"tip": tip[:12]})
    ptier, ptier_why = tier.get("ptier") or "", tier.get("why") or []
    # T-5715: the tier the review judged the lane at, raise-only (the close reads it as a floor); written and logged
    # only when the stamp rises
    if ptier_why and c.ptier_rises(cli.need_brief(p, b.id), ptier):
        cli.mutate(p, b.id, lambda x: c.stamp_ptier(x, ptier, ptier_why), "ptier", {"ptier": ptier})
    b = cli.need_brief(p, b.id)
    lines = [f"accept {b.id}: {added} audit(s) recorded"
             + (f" ({', '.join(sorted({lens for lens, _, _ in rows}))})" if rows else "")
             + (f", {len(rows) - added} already on the brief" if added < len(rows) else "")
             + (f"; counted from audits after the lane tip: {', '.join(sorted(counted))}" if counted else "") + "."]
    lines += _speed_notes(p, b, tier.get("speed_notes") or [])  # T-6168 review: printed and in the task log, not only in tier
    if stale := lanes.stale_stack(p, b):  # T-5725 review: the dependency this lane is stacked on has a newer tip
        lines.append(f"  {stale}")
    gaps = _close_gaps(b, ptier or None)
    lines += [f"  the close will be refused: {g}" + ("" if g.startswith("no red→green proof") else
                                                     " (add it to the brief's Close fields before the land closes it)")
              # T-4209: the proof is recorded in the lane (sampo task prove), not a Close field; T-7329: lines the land
              # drafts itself are said only beside a gap it can't settle
              for g in ([] if all(_lands_drafts(x, path, b.meta.get("base") or "") for x in gaps) else gaps)]
    if b.id not in lanes.awaiting_merge(p, c.load_briefs(p), 0, fresh=True):  # T-4265: the review just saw its tip
        lines.append(f"  not queued: {b.id} is not a finished lane waiting on a merge (commits, a clean tree); "
                     "fm lane list says what it waits on")
        c.log_gate_refused(p, "accept:not-queued", task=b.id, where="accept", why="not a finished lane waiting on a merge")
        return cli.out(args, {"id": b.id, "queued": False, "audits": len(rows)}, "\n".join(lines))
    if tip:  # T-5968: the close's own audit rule passed at this tip (a self-alone tier asks no audit, so none may be on the
        # brief) and the lane is going to the land (queued below, or on its check's green): every path to a trunk reads
        # this stamp (lanes.review_hold), a lane whose tip moves needs a new accept, and an accept that queued nothing
        # (not awaiting a merge) stamps nothing
        # T-6658 review: the criteria the accept saw are the only ones a land may run (_settle_proof): one added later does not run
        seen = [cmd for _, cmd in b.verify_cmds() if cmd]
        cli.mutate(p, b.id, lambda x: (x.meta.__setitem__("accepted_tip", tip), x.meta.__setitem__("accepted_verify", seen)),
                   "accepted_tip", {"tip": tip[:12], "accepted_verify": seen})
        hold_at_accept(p, cli.need_brief(p, b.id), main, tip)  # T-10487: the self-change hold, ready before the train starts
    if not skip_check and not live_mode(p) and (not clean or _check_hold(b, tip, main)):
        # T-4286: no clean run at its tip, or its check holds it (running, red, cut off: what the land would skip it for):
        # the lane's own check decides, then it queues; a hold is said as "held", never as queued. T-5447: a live
        # project starts no lane check: the behind suite judges the merge and the land still holds a red check
        return _accept_check(p, b, main, args, tip, lines)

    def accepted(x):  # T-4239: the start of its accept-to-live time; a check a newer green run cleared is green now
        x.meta["accepted_at"] = round(time.time(), 1)
        if ptier_why:
            c.stamp_ptier(x, ptier, ptier_why)  # T-5715: raise-only, idempotent with the stamp above
        if x.meta.get("check_state") in ("running", "red", "cut_off") and x.meta.get("check_tip") == tip:
            x.meta["check_state"] = "green"
            for k in ("check_failed", "check_pid", "check_ticks"):
                x.meta.pop(k, None)
    cli.mutate(p, b.id, accepted, "accepted", {"at": round(time.time(), 1)})
    how, started = _queue(p, main, b.id)
    if how == "running":
        lines.append(f"  {b.id} queued first in the running land: it trains at the land's next train boundary.")
        return cli.out(args, {"id": b.id, "queued": True, "land": "running"}, "\n".join(lines))
    if how == "merging":  # T-5816
        lines.append(f"  {b.id} queued first, no land started: a sampo lane merge is running (it holds the train lock); "
                     "run sampo lane land once it ends and it trains this lane first.")
        return cli.out(args, {"id": b.id, "queued": True, "land": "merge running"}, "\n".join(lines))
    if started is None:
        lines.append("  land not started in the background (FOREMAN_NO_BACKGROUND or paused): sampo lane land runs it here")
        return cli.out(args, {"id": b.id, "queued": True, "land": "not started"}, "\n".join(lines))
    pid, log = started
    lines.append(f"  land started in the background (pid {pid}, log {log}); it trains {b.id} first.")
    return cli.out(args, {"id": b.id, "queued": True, "land": "started", "pid": pid, "log": log}, "\n".join(lines))


def _accept_check(p, b, main, args, tip, lines):
    """T-4286: accept for a lane with no clean run at its tip (or one its check holds): the check running (said), held
    red at this tip (said as `held: …`, the land's own words), else started detached (a dead one once more, claimed
    first so two accepts start one); the lane queues when it is green. T-4404: a held check _rerun_reason names (cut off
    or without a result twice; red with the checker's code changed) starts again as try 1, at most RESTART_MAX times per
    tip (then the hand command) and not while other lanes' checks wait for a slot (`restarts when the check queue is
    empty`); a restart that does not start leaves the held record as it was."""
    from sampo import cli
    m = b.meta
    st = m.get("check_state") if m.get("check_tip") == tip else None
    tries = int(m.get("check_tries") or 1)
    restarts = None

    def running(meta):
        lines.append(f"  {b.id}: check is running (pid {meta.get('check_pid')}, log {meta.get('check_log')}); the lane "
                     "joins the land when it is green")
        return cli.out(args, {"id": b.id, "queued": False, "check": "running", "pid": meta.get("check_pid")}, "\n".join(lines))
    if st == "running" and _check_alive(m):
        return running(m)
    def held(why):
        lines.append(f"  {b.id}: {why}")
        return cli.out(args, {"id": b.id, "queued": False, "check": st, "held": why,
                              "failed": m.get("check_failed") or ""}, "\n".join(lines))
    if why := _check_hold(b, tip, main):
        if reason := _rerun_reason(m, main):  # T-4404: asked again
            done, mine = _restart_count(m, tip), f"sampo check --affected --hold --evidence {b.id}"
            if done >= RESTART_MAX:
                return held(f"held: {reason}; accept restarted it {done} times at this tip already: run {mine} in the lane")
            if any(x.id != b.id and x.meta.get("check_state") == "running" and x.meta.get("check_queued")
                   and _check_alive(x.meta) for x in c.load_briefs(p)):
                return held(f"held: {reason}; sampo lane accept {b.id} restarts it when the check queue is empty "
                            "(other lanes' checks wait for a slot)")
            restarts = done + 1
            lines.append(f"  {b.id}: starting its check again as try 1 ({reason}; restart {restarts} of {RESTART_MAX})")
        elif not _restartable(m):
            return held(why)
    since = _check_since(main, b, tip)
    try:
        started = _start_check(p, b, main, tip, since, tries + 1 if st == "running" and restarts is None else 1, restarts)
    except _ClaimLost as e:  # another accept claimed it after this one read the task
        return running(e.meta)
    if not started:
        lines.append(f"  check not started in the background (FOREMAN_NO_BACKGROUND or paused): run `sampo check --affected "
                     f"--hold --evidence {b.id}` in the lane, then accept again")
        return cli.out(args, {"id": b.id, "queued": False, "check": "not started"}, "\n".join(lines))
    pid, log = started
    lines.append(f"  check started in the background (pid {pid}, log {log}): the lane joins the land when it is green; a red "
                 "one is left out with its failing classes named on the task")
    return cli.out(args, {"id": b.id, "queued": False, "check": "started", "pid": pid, "log": log}, "\n".join(lines))


if __name__ == "__main__":  # T-3119: a lane's check process (see _child_argv)
    sys.exit(_main(sys.argv[1]))

