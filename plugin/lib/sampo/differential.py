"""T-8992: differential checks on changed functions. The old and the new source of a Python module are each loaded and
run on the same generated inputs (seeded, stdlib only); the report names the inputs where the two disagree, the inputs
where the new one runs past its time bound, and a review line for each changed function that differs or was not checked
(whether a criterion names it is said in the line, not used to silence it).

Off the critical path: nothing in finish, check or land imports this module (the verifier's close_score stays shadow
and never asks for a verdict here). Both runs happen in one child process under sandbox.run (no network, the job's
own tmp, read-only tree), with a wall-clock bound on the child and a SIGALRM bound on each call, so a runaway input is
cut and reported rather than hung on. Models advise, proof decides: nothing here gates a close."""
import ast
import itertools
import json
import os
import random
import re
import subprocess
import sys
import tempfile

from sampo import sandbox

MAX_INPUTS = 60  # generated argument tuples per function, at most
CALL_SHARE = 4  # the budget divided across calls: one runaway input costs budget / CALL_SHARE at most
EDGE = {"int": [0, 1, -1, 2, -7, 10 ** 6], "float": [0.0, -0.5, 1.5, 1e9], "str": ["", "a", "x y", "'\""],
        "bool": [True, False], "list": [[], [1], [-1, 2]]}
UNTYPED = [0, 1, -1, "", "ab", None, [1, 2]]  # no annotation and no default: a few values of every kind

# The child: loads each side, calls it on every input under an alarm, and prints one JSON line. Module prints go to a
# buffer, so they never reach the report. Shipped as a string: run as `python -I -c`, reading its payload on stdin.
RUNNER = r'''
import hashlib, json, os, resource, signal, sys, time
payload = json.loads(sys.stdin.read())
real = sys.stdout  # the report file the parent gave us: capped at 1 MiB by RLIMIT_FSIZE below
sys.stdout = open(os.devnull, "w")  # module prints never reach the report
cpu = int(payload["budget"]) + 5
resource.setrlimit(resource.RLIMIT_FSIZE, (1 << 20, 1 << 20))
resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))  # SIGXCPU cuts a C-level loop the alarm cannot reach


class Timeout(BaseException):
    pass


def on_alarm(signum, frame):
    raise Timeout()


signal.signal(signal.SIGALRM, on_alarm)


def load(src):
    ns = {"__name__": "__sampo_differential__"}
    try:
        exec(compile(src, "<side>", "exec"), ns)
        return ns[payload["name"]], None
    except Exception as e:
        return None, "load:" + type(e).__name__


def call(fn, args):
    # the alarm repeats until the call returns: a bare `except:` in the module under test can swallow one Timeout,
    # and the next one lands; RLIMIT_CPU is the backstop for a loop that swallows them all
    signal.setitimer(signal.ITIMER_REAL, payload["per_call"], 0.05)
    try:
        text = repr(fn(*args))
        return "ok:" + hashlib.sha256(text.encode()).hexdigest()[:16], text[:60]
    except Timeout:
        return "timeout", "timeout"
    except Exception as e:
        return "err:" + type(e).__name__, "err:" + type(e).__name__
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


sides = [load(payload["old"]), load(payload["new"])]
start = time.monotonic()
end = "done"  # "budget" when the run's total budget stops it before the last input
for i, args in enumerate(payload["inputs"]):
    if time.monotonic() - start > payload["budget"]:
        end = "budget"
        break
    got = []
    for fn, err in sides:
        if fn is None:
            got.append((err, err))
        else:
            got.append(call(fn, args))
    real.write(json.dumps({"row": [i, got[0][0], got[0][1], got[1][0], got[1][1]]}) + "\n")
    real.flush()
real.write(json.dumps({"end": end}) + "\n")
real.flush()
'''


class PythonAdapter:
    """What a Python module offers the check: its top-level functions by name, and the inputs to run them on."""

    def extract(self, src, name):
        """The top-level def or async def called name in src, or None (also when src does not parse)."""
        try:
            tree = ast.parse(src)
        except (SyntaxError, ValueError):  # ValueError: a NUL byte in the source
            return None
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
                return node
        return None

    def functions(self, src):
        """{name: ast dump} of the top-level functions: a dump ignores line numbers and comments, so a reformat is no change."""
        try:
            tree = ast.parse(src)
        except (SyntaxError, ValueError):
            return None
        return {n.name: ast.dump(n) for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}

    def inputs(self, fn, seed=0, n=MAX_INPUTS):
        """Argument tuples for fn: per positional parameter a pool (its annotation's edge values, its default, or a few
        untyped values); every combination when there are at most n, else n seeded draws with the first combination
        kept. Returned as JSON-able lists, in a stable order."""
        args = fn.args
        params = list(args.posonlyargs) + list(args.args)
        defaults = [None] * (len(params) - len(args.defaults)) + list(args.defaults)
        pools = []
        for p, d in zip(params, defaults):
            pool = []
            ann = p.annotation.id if isinstance(p.annotation, ast.Name) else None
            if ann in EDGE:
                pool += EDGE[ann]
            if d is not None:
                try:
                    dv = ast.literal_eval(d)
                    if isinstance(dv, (int, float, str, bool, list, type(None))):
                        pool.append(dv)
                except (ValueError, TypeError, SyntaxError, RecursionError):  # not a literal: the untyped pool
                    pass
            if not pool:
                pool = list(UNTYPED)
            pools.append(list({json.dumps(x): x for x in pool}.values()))  # de-duplicated, order kept
        if not pools:
            return [[]]
        size = 1
        for pool in pools:
            size *= len(pool)
        if size <= n:
            combos = [list(t) for t in itertools.product(*pools)]
        else:
            rng = random.Random(seed)
            combos = [[pool[0] for pool in pools]]
            combos += [[rng.choice(pool) for pool in pools] for _ in range(n - 1)]
        seen, out = set(), []
        for c in combos:
            key = json.dumps(c, sort_keys=True)
            if key not in seen:
                seen.add(key)
                out.append(c)
        return out

    def run(self, old_src, new_src, name, inputs, budget_s):
        """Both sides on the inputs in one sandboxed child. Returns (rows, state): rows of [index, old key, old text, new key,
        new text] as the child streamed them, and state "done" (every input ran), "budget" (the run's budget ran out first)
        or "cut" (the child was stopped at its time bound, or died, before its end line: rows before the cut are kept).
        None when the child did not start. The report is read from a file outside the job's root,
        at most 1 MiB. Trust limit: the child runs the new source, so that source can forge its own rows; the sandbox
        bounds what the code does, not what it reports."""
        payload = {"name": name, "old": old_src, "new": new_src, "inputs": inputs, "budget": budget_s,
                   "per_call": max(0.05, budget_s / CALL_SHARE)}
        try:
            with tempfile.TemporaryDirectory(prefix="sampo-diff-") as root, tempfile.TemporaryFile() as out:
                try:
                    # no fallback: without a sandbox nothing runs, rather than generated code with this process's environment
                    sandbox.run([sys.executable, "-I", "-c", RUNNER], root, net="off", cwd=root, input=json.dumps(payload),
                                stdout=out, stderr=subprocess.DEVNULL, text=True, timeout=budget_s + 15)
                    finished = True
                except subprocess.TimeoutExpired:
                    finished = False
                except (sandbox.Unavailable, OSError):
                    return None
                out.seek(0)
                data = out.read(1 << 20).decode("utf-8", "replace")
        except OSError:  # no temp directory to run in
            return None
        rows, end = [], None
        for line in data.splitlines():
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if isinstance(m, dict) and isinstance(m.get("row"), list) and len(m["row"]) == 5:
                rows.append(m["row"])
            elif isinstance(m, dict) and m.get("end") in ("done", "budget"):
                end = m["end"]
        return rows, (end if finished and end else "cut")


ADAPTERS = {"py": PythonAdapter()}


def changed_functions(old_src, new_src):
    """The top-level functions whose code differs, or that exist on one side only; sorted. Python only. None when either
    side does not parse: that is no answer, not an empty change."""
    a = ADAPTERS["py"].functions(old_src)
    b = ADAPTERS["py"].functions(new_src)
    if a is None or b is None:
        return None
    return sorted(n for n in set(a) | set(b) if a.get(n) != b.get(n))


def diff(old_src, new_src, name, seed=0, budget_s=10.0, adapter="py"):
    """Old versus new of one function on generated inputs. differs: inputs where the results (or their errors) differ,
    with a short text of each side; timeouts: inputs where a side hit the time bound; checked and unchecked: how many
    inputs ran to the end before the budget ran out and how many did not; both_raised: checked inputs where both sides
    raised the same error (nothing was compared but the error, so they are not a proof of equal behaviour)."""
    ad = ADAPTERS[adapter]
    fo, fn = ad.extract(old_src, name), ad.extract(new_src, name)
    if fo is None or fn is None:
        side = "old" if fo is None else "new"
        return {"name": name, "differs": [], "timeouts": [], "checked": 0, "unchecked": 0, "both_raised": 0,
                "error": f"{name} is not defined in {side} (a new or a deleted function)"}
    inputs = ad.inputs(fn, seed)
    got = ad.run(old_src, new_src, name, inputs, budget_s)
    if got is None:
        return {"name": name, "differs": [], "timeouts": [], "checked": 0, "unchecked": len(inputs), "both_raised": 0,
                "error": "no report: the child failed to start"}
    rows, state = got
    rows = [r for r in rows if isinstance(r[0], int) and 0 <= r[0] < len(inputs)]
    differs, timeouts, both_raised, unloaded = [], [], 0, None
    for i, ok, ot, nk, nt in rows:
        args = inputs[i]
        if ok.startswith("load:") or nk.startswith("load:"):  # a side that does not load compared nothing
            unloaded = unloaded or (ok if ok.startswith("load:") else nk)
            continue
        if ok != nk:
            differs.append({"args": args, "old": ot, "new": nt})
        if ok.startswith("err:") and nk.startswith("err:"):
            both_raised += 1
        if "timeout" in (ok, nk):
            timeouts.append({"args": args, "side": "old" if ok == "timeout" else "new"})
    res = {"name": name, "differs": differs, "timeouts": timeouts, "checked": len(rows),
           "unchecked": len(inputs) - len(rows), "both_raised": both_raised}
    if unloaded:
        res["error"] = f"a side did not load ({unloaded}); nothing was compared"
    elif state == "cut" and len(rows) < len(inputs):
        # cut mid-run: the input it was on ran past the bound (a C-level loop the alarm cannot reach)
        timeouts.append({"args": inputs[len(rows)], "side": "unknown"})
        res["error"] = "the run was cut at its time bound"
    elif state == "budget":
        res["error"] = f"the budget ran out after {len(rows)} of {len(inputs)} input(s)"
    return res


def _show(text):
    """A side's text as one plain line: escapes and control characters shown, not written raw."""
    return str(text).encode("unicode_escape").decode("ascii")


def finding(res, name, criteria, changed=True):
    """A review line for a changed function: a behaviour difference, a run not fully checked, inputs where both sides
    only raised, or (for a changed function no criterion names) a line saying so even when every checked input matched.
    None when nothing needs saying: an unchanged function that matched on every input. Whether a criterion names the
    function is said in the line, never used to silence it: the reading of a criterion is a judgement for the reviewer."""
    named = any(re.search(rf"\b{re.escape(name)}\b", c) for c in criteria)
    tag = "a criterion names it: check that it asks for this change" if named else "no criterion names it"
    if res.get("differs"):
        ex = res["differs"][0]
        return (f"review: {name} changes behaviour ({name}{tuple(ex['args'])}: {_show(ex['old'])} -> "
                f"{_show(ex['new'])}); {tag}")
    if res.get("error") or res.get("timeouts"):
        why = res.get("error") or f"{len(res['timeouts'])} input(s) hit the time bound"
        return f"review: {name} changed and was not fully checked ({_show(why)}); {tag}"
    if changed and res.get("both_raised"):
        return (f"review: {name} changed; {res['both_raised']} of {res['checked']} input(s) raised on both sides, so "
                f"those were not compared; {tag}")
    if changed:
        return f"review: {name} changed, and its {res.get('checked', 0)} checked input(s) match; {tag}"
    return None


def _git(root, *args):
    """stdout of a git command in root, or None when it fails (a path the base never had)."""
    from sampo import core
    try:
        r = subprocess.run(core.git_argv(root, *args), capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def cmd_differential(args):
    """sampo differential [PATH…] [--base REF] [--criterion TEXT]…: for each changed Python function (the working file
    against REF, default HEAD), old versus new on generated inputs. Prints one review line per changed function: what
    differs, what timed out or was not fully checked, and a line saying so when it matched and no criterion names it.
    Advice only: it never fails a close."""
    from sampo import cli
    from sampo import core as c
    root = c.git_root(os.getcwd())
    if not root:
        raise cli.UsageError("sampo differential runs inside a git repository")
    base = args.base or "HEAD"
    if base.startswith("-"):  # a ref, never a git option
        raise cli.UsageError(f"--base {base}: a git ref, not an option")
    if args.paths:  # typed by the user: relative to the directory they are in
        paths = [os.path.relpath(os.path.abspath(p), root) for p in args.paths]
    else:
        changed = _git(root, "diff", "-z", "--name-only", base, "--", "*.py")
        if changed is None:  # no such ref, or no commit yet: that is not "nothing changed"
            raise cli.UsageError(f"no diff against {base}: no such ref, or the repository has no commit yet")
        changed_names = c.git_paths(changed)
        if changed_names is None:  # unreadable listing: refuse, never a shorter list of files to check
            raise cli.UsageError(f"no diff against {base}: git could not list the changed files. Retry.")
        new_names = c.git_paths(_git(root, "ls-files", "-z", "--others", "--exclude-standard", "--", "*.py"))  # untracked new files too
        if new_names is None:  # same refusal for the untracked listing (a failed read is None, not "no new files")
            raise cli.UsageError("git could not list the untracked Python files. Retry.")
        paths = list(dict.fromkeys(p for p in changed_names + new_names if p))
    files, lines = [], []
    for rel in paths:
        if not rel.endswith(".py"):
            raise cli.UsageError(f"{rel}: only Python files are checked (the adapter is py)")
        try:
            with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as f:
                new_src = f.read()
        except OSError:
            lines.append(f"{rel}: not present in the working tree (deleted or moved); nothing to compare")
            continue
        old_src = _git(root, "show", f"{base}:{rel}") or ""  # a file the base never had: every function is new
        names = changed_functions(old_src, new_src)
        if names is None:
            lines.append(f"{rel}: not parsed (old or new side); no answer")
            files.append({"path": rel, "unparsed": True, "functions": []})
            continue
        fns = []
        for name in names:
            res = diff(old_src, new_src, name, seed=args.seed, budget_s=args.budget)
            fns.append(res)
            lines.append(f"{rel}: {finding(res, name, args.criterion)}")  # a changed function always gets its line
        files.append({"path": rel, "unparsed": False, "functions": fns})
    if not lines:
        lines.append(f"no changed Python function against {base}")
    return cli.out(args, {"base": base, "files": files}, "\n".join(lines))
