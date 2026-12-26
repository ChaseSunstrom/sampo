"""Paired local-only Sampo helper repairs. Never apply generated code or give it repository access."""
import argparse
import hashlib
import http.client
import json
import os
import re
import subprocess
import time
from pathlib import Path
from typing import NamedTuple


class Exercise(NamedTuple):
    request: str
    source: str
    evidence: str
    checks: tuple


# Small adaptations of Sampo failure modes. Only the request, starting function and (in focused mode)
# producer/caller evidence are visible to the model. The expected results stay in this process.
EXERCISES = {
    "tail": Exercise(
        "Return sorted unique failing class names. A truncated log loses the traceback but keeps a footer. "
        "Keep the fallback if neither names a failure.",
        r'''def repair(out, code):
    names = re.findall(r"^(?:FAIL|ERROR): \w+ \(([\w.]+)\)", out, re.M)
    return sorted({m.rpartition('.')[0] or m for m in names}) or [f"suite exit {code}"]''',
        "The runner can emit both 'FAIL: test_a (mod.C.test_a)' and footer lines '  failed class: mod.C' "
        "or '  failed class: mod.C.test_a'. Only the latter method suffix is optional in a footer. "
        "Ignore '  not run class:' lines and prose. A module alone is also a valid job.",
        ((["  failed class: jobs.A\n", 1], ["jobs.A"]),
         (["ERROR: test_b (aa.B.test_b)\n  failed class: zz.Z.test_foo\n  failed class: aa.B", 1], ["aa.B", "zz.Z"]),
         (["  not run class: mod.C\nwe saw failed class: x.Y", 7], ["suite exit 7"]),
         (["  failed class: plain\n  failed class: a.b.Test", 1], ["a.b.Test", "plain"]),
         (["FAIL: test_one (x.Y.test_one)", 1], ["x.Y"]))),
    "cut": Exercise(
        "Identify incomplete test runs even when a named failure makes the exit status 1. "
        "Keep the existing timeout handling. Do not treat ordinary failures as incomplete.",
        '''def repair(code, out):
    return code == 124 and "timed out after" in (out or "")''',
        "run.py prints one or more lines starting exactly 'INCOMPLETE (', 'not run (', '  not run class: ', "
        "or 'run.py: stopped at its deadline'. An inner timeout can exit 124 on its own.",
        (([1, "FAIL: case\nnot run (5)"], True), ([124, "child process"], False),
         ([124, "timed out after 900s"], True), ([1, "  not run class: z.Test"], True),
         ([1, "the text INCOMPLETE (5) in a test"], False), ([1, None], False),
         ([1, "x\nrun.py: stopped at its deadline"], True), ([1, "INCOMPLETE (1 job)"], True))),
    "deadline": Exercise(
        "Fix a replay deadline computed from the last stopped run. A huge or malformed recorded limit crashes it. "
        "Keep the backoff and its ceiling.",
        '''def repair(base, secs, limit, ceiling):
    return max(base, min(2 * max(secs, float(limit)), ceiling))''',
        "base, secs and ceiling are positive finite numbers. Valid limits are positive finite int or float only, "
        "excluding bool. Ignore invalid limits and use secs. The ledger can contain 400-digit integers.",
        (([10, 2, 10**400, 100], 10), ([1, 0.25, True, 40], 1), ([10, 20, None, 90], 40),
         ([10, 3, "35", 80], 10), ([20, 3, 35, 80], 70), ([3, 6, 79, 40], 40), ([30, 5, [], 40], 30))),
    "spend": Exercise(
        "Report total token use for one task in one project. A reused task number bills unrelated sessions. "
        "Keep the optional all-project mode.",
        '''def repair(rows, task, project=None):
    return sum(row.get("tokens", 0) for row in rows if row.get("task") == task)''',
        "Rows are dictionaries with 'task', 'project' and 'tokens'. Missing project has unknown origin. "
        "Only project=None requests all projects. Unknown rows are excluded from named totals.",
        (([[{"task":"T-1","project":"A","tokens":3},{"task":"T-1","project":"B","tokens":4}], "T-1","B"], 4),
         ([[{"task":"T-1","tokens":3},{"task":"T-1","project":"B","tokens":4}], "T-1"], 7),
         ([[{"task":"T-1","tokens":3},{"task":"T-2","project":"B","tokens":4}], "T-1","B"], 0),
         ([[{"task":"T-1","project":"A","tokens":3}], "T-1",""], 0))),
}


def prompt(case, focused):
    content = case.request + "\n" + case.source
    if focused:
        content += "\nProducer and caller contract\n" + case.evidence
    return content + "\nReturn only the corrected Python function repair with the same signature. re and math are available."


# One visible, reproducible failure on the starting code, separate from the grading examples.
REPRO = {
    "tail": (["  failed class: auth.Login.test_ok", 1], ["auth.Login"]),
    "cut": ([1, "FAIL: one\n  not run class: db.Query"], True),
    "deadline": ([12, 9, "99", 80], 18),
    "spend": ([[{"task": "T-8", "project": "other", "tokens": 2}], "T-8", "mine"], 0),
}


# Sampo recovery paths introduced after the original evaluation. A paired arm sees one
# additional passing example. Neither visible example is a grading input.
RECOVERY = {
    "waiting": Exercise(
        "Say whether a close must keep waiting for its dependency.",
        """def repair(fix, states, landed):
    return bool(fix and states.get(fix) != 'done')""",
        "states maps task IDs to statuses. Wait only for a known open dependency. Both done and dropped "
        "are closed. A task ID in the landed list is already integrated even if still active. Empty fix means none.",
        ((["T-3", {"T-3": "planned"}, ["T-3"]], False),
         (["T-7", {"T-7": "blocked"}, ["T-1"]], True),
         (["T-5", {"T-2": "done"}, []], False),
         (["T-6", {"T-6": "dropped"}, []], False),
         (["", {"": "active"}, []], False),
         (["T-4", {"T-4": "done"}, []], False))),
    "journal": Exercise(
        "Select current execution journals for the requested task from a list of filenames, in input order.",
        """def repair(names, task):
    return [n for n in names if n.startswith(task) and n.endswith('.jsonl')]""",
        "Only the exact task ID followed by .jsonl is current. Ignore display events, numbered backups and longer IDs. "
        "When task is empty accept any current filename whose ID is T- followed by one or more ASCII digits.",
        (([["T-5.jsonl", "T-51.jsonl", "T-5.events.jsonl"], "T-5"], ["T-5.jsonl"]),
         ([["T-4.7.jsonl", "T-4.events.jsonl"], "T-4"], []),
         ([["T-3.jsonl", "T-x.jsonl", "T-02.jsonl", "T-1.3.jsonl"], ""], ["T-3.jsonl", "T-02.jsonl"]),
         ([["T-2.jsonl.bak", "x.jsonl", "T-3.jsonl.tmp", "T-７.jsonl"], ""], []),
         ([["T-1.jsonl", "T-1.jsonl"], "T-1"], ["T-1.jsonl", "T-1.jsonl"]),
         ([[], ""], []))),
    "target": Exercise(
        "Say whether switching to the proposed model is a real escalation target change.",
        """def repair(current, proposed):
    return current.get('name') != proposed.get('name')""",
        "Each profile is a dict. Ignore labels. Compare endpoint and model exactly except for trailing slashes on "
        "the endpoint. A missing or null endpoint equals the empty string. No proposal (an empty dict) means false.",
        (([{"name": "a", "endpoint": "local///", "model": "m"}, {"name": "b", "endpoint": "local", "model": "m"}], False),
         ([{"name": "a", "model": "m"}, {}], False),
         ([{"model": "a", "endpoint": "x"}, {"model": "b", "endpoint": "x"}], True),
         ([{"model": "a", "endpoint": "X"}, {"model": "a", "endpoint": "x"}], True),
         ([{"model": "m", "endpoint": None}, {"name": "b", "model": "m"}], False),
         ([{"model": "M"}, {"model": "m"}], True))),
    "proof": Exercise(
        "Count distinct tasks with current independent proof of completion.",
        """def repair(events):
    return sum(1 for task, event in events if event == 'done')""",
        "Each pair is [task ID, event] in time order. verified grants proof, then done counts the task once. "
        "A later edit or failed event clears both proof and completion for that task. Ignore all other events.",
        (([[["a", "verified"], ["a", "done"], ["a", "done"]]], 1),
         ([[["a", "done"], ["a", "verified"]]], 0),
         ([[["a", "verified"], ["a", "done"], ["a", "edit"], ["a", "done"]]], 0),
         ([[["a", "verified"], ["b", "done"], ["a", "done"], ["a", "failed"]]], 0),
         ([[["a", "verified"], ["b", "verified"], ["a", "note"], ["a", "done"], ["b", "done"]]], 2),
         ([[["b", "verified"], ["b", "failed"], ["b", "verified"], ["b", "done"]]], 1))),
    "streak": Exercise(
        "Return the current number of consecutive attempts with the same failure, capped at three.",
        """def repair(results):
    return min(3, len(results))""",
        "Rows in time order are [attempt ID, failure string]. Each consecutive identical row may be replayed "
        "and counts once. A different failure starts a new streak of one. An empty failure means success and resets to zero.",
        (([[]], 0), ([[[1, "a"], [2, "a"], [3, "b"]]], 1),
         ([[[1, "a"], [1, "a"], [2, "a"]]], 2),
         ([[[1, "a"], [2, "a"], [3, ""]]], 0),
         ([[[1, "x"], [2, "x"], [3, "x"], [4, "x"]]], 3),
         ([[[1, "a"], [2, ""], [3, "a"], [4, "a"]]], 2))),
    "workers": Exercise(
        "Return sorted unique task IDs whose checked worker is still running.",
        """def repair(rows, live):
    return sorted(row['task'] for row in rows if row['pid'] in live)""",
        "rows are dicts with task, pid and start. live maps string PID to start time. Both start times must be "
        "present, non-null and equal. Integer and string PIDs are equivalent. Ignore rows missing required fields.",
        (([[{"pid": 3, "task": "T-1", "start": 2}], {"3": 2}], ["T-1"]),
         ([[{"pid": "7", "task": "T-2", "start": 4}], {"7": 5}], []),
         ([[{"pid": "3", "task": "T-2", "start": None}], {"3": None}], []),
         ([[{"pid": 1}, {}, {"start": 7, "pid": 1}], {"1": 7}], []),
         ([[{"task": "b", "pid": "8", "start": 0}, {"task": "a", "pid": 2, "start": 1},
            {"task": "b", "pid": 8, "start": 0}], {"8": 0, "2": 1}], ["a", "b"]),
         ([[{"task": "x", "pid": "2", "start": 3}], {}], []))),
}

RECOVERY_RED = {
    "waiting": (["T-1", {"T-1": "active"}, ["T-1"]], False),
    "journal": ([["T-12.events.jsonl"], "T-12"], []),
    "target": ([{"name": "mini", "model": "x"}, {"name": "alias", "model": "x"}], False),
    "proof": ([[["z", "done"]]], 0),
    "streak": ([[[7, "oops"], [7, "oops"]]], 1),
    "workers": ([[{"pid": "45", "start": 7, "task": "A"}], {"45": 6}], []),
}

RECOVERY_GREEN = {
    "waiting": (["T-2", {"T-2": "active"}, ["T-22"]], True),
    "journal": ([["T-12.jsonl"], "T-12"], ["T-12.jsonl"]),
    "target": ([{"name": "mini", "model": "x"}, {"name": "big", "model": "y"}], True),
    "proof": ([[["z", "verified"], ["z", "done"]]], 1),
    "streak": ([[[6, "oops"], [7, "oops"]]], 2),
    "workers": ([[{"pid": "45", "start": 7, "task": "A"}], {"45": 7}], ["A"]),
}


def _example(example):
    args, expected = example
    return "repair(" + ", ".join(map(repr, args)) + ") == " + repr(expected)


def repro_prompt(name, *, preserve=False):
    case = RECOVERY[name] if name in RECOVERY else EXERCISES[name]
    red = _example(RECOVERY_RED[name] if name in RECOVERY else REPRO[name])
    green = f"Keep this passing: assert {_example(RECOVERY_GREEN[name])}\n" if preserve else ""
    return (f"Fix this function. {case.request}\n{case.evidence}\n"
            f"Failing check on current code: assert {red}\n"
            f"{green}Current Python:\n{case.source}\n"
            "Write the replacement function now. Keep the signature. re and math are available. "
            "Output just Python beginning with def repair. No explanations, tests or markdown.")


# No shell, network, checkout, home, inherited environment or writes to the host. Results only, no tests
# or expected answers in the guest. A missing sandbox must fail the calibration before model use.
GUEST = r'''
import ast, json, math, re, resource, sys
for key, limit in [(resource.RLIMIT_CPU, 1), (resource.RLIMIT_AS, 96*1024*1024),
                   (resource.RLIMIT_FSIZE, 0), (resource.RLIMIT_NPROC, 0), (resource.RLIMIT_CORE, 0)]:
    resource.setrlimit(key, (limit, limit))
s, rows, original = json.load(sys.stdin)
try:
    tree = ast.parse(s)
except (SyntaxError, ValueError, RecursionError):
    sys.exit(40)
class Preloaded(ast.NodeTransformer):
    def visit_Import(self, node):
        if all(alias.name in ('re', 'math') and alias.asname is None for alias in node.names):
            return None
        return node
try:
    tree = Preloaded().visit(tree)
    assert len(tree.body) == 1 and isinstance(tree.body[0], ast.FunctionDef) and tree.body[0].name == 'repair'
    assert not tree.body[0].decorator_list
    def shape(node):
        args = node.args
        return ([a.arg for a in args.args], len(args.posonlyargs), len(args.kwonlyargs), bool(args.vararg),
                bool(args.kwarg), [ast.dump(expr) for expr in args.defaults])
    assert shape(tree.body[0]) == shape(ast.parse(original).body[0])
    for node in ast.walk(tree):
        assert not isinstance(node, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal, ast.ClassDef))
        assert not getattr(node, 'attr', '').startswith('_') and not getattr(node, 'id', '').startswith('__')
    ns = {'re':re, 'math':math, '__builtins__':{name:vars(__builtins__)[name] for name in
          'abs all any bool dict enumerate Exception filter float int isinstance len list map max min OverflowError range round set sorted str sum tuple type TypeError ValueError zip'.split()}}
    exec(compile(tree, '<repair>', 'exec'), ns)
except Exception:
    sys.exit(41)
def run(row):
    try:
        return [ns['repair'](*row)]
    except Exception:
        return []
try:
    sys.stdout.write(json.dumps([run(row) for row in rows],allow_nan=False)[:8192])
except (ValueError, TypeError, RecursionError):
    sys.exit(42)
'''


def _matches(actual, expected):
    if isinstance(expected, list):
        return (isinstance(actual, list) and len(actual) == len(expected)
                and all(_matches(x, y) for x, y in zip(actual, expected)))
    if isinstance(expected, dict):
        return (isinstance(actual, dict) and actual.keys() == expected.keys()
                and all(_matches(actual[k], v) for k, v in expected.items()))
    # Seconds and counts can be represented exactly by an int or float. True must never pass as 1.
    return actual == expected and (type(actual) is type(expected) or {type(actual), type(expected)} == {int, float})


def assess(case, source):
    """One isolated batch. An empty envelope denotes an exception, distinct from returning None."""
    if not isinstance(source, str):
        return None, "format"
    if "```" in source:
        parts = source.split("```")
        if len(parts) != 3:
            return None, "format"
        source = re.sub(r"^(?:python|py)?[ \t]*\r?\n", "", parts[1])
    source = source.strip()
    inputs, answers = zip(*case.checks)
    cmd = ["/usr/bin/bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--ro-bind", "/usr", "/usr",
           "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64", "--chdir", "/",
           "/usr/bin/python3", "-ISB", "-c", GUEST]
    try:
        run = subprocess.run(cmd, env={}, input=json.dumps([source, inputs, case.source]), text=True, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, timeout=3)
        if run.returncode:
            return None, {40: "syntax", 41: "rejected", 42: "output"}.get(run.returncode, "sandbox")
        got = json.loads(run.stdout)
        if (not isinstance(got, list) or len(got) != len(answers)
                or any(not isinstance(row, list) or len(row) > 1 for row in got)):
            return None, "output"
        return tuple(bool(row) and _matches(row[0], y) for row, y in zip(got, answers)), None
    except subprocess.TimeoutExpired:
        return None, "timeout"
    except OSError:
        return None, "sandbox"
    except (ValueError, RecursionError):
        return None, "output"


def score(case, source):
    results, _ = assess(case, source)
    return -1 if results is None else sum(results)


def ask(port, model, content, ollama, timeout=90, *, schema=None):
    body = dict(model=model, messages=[dict(role="user", content=content)], stream=False)
    if ollama:
        body.update(think=False, keep_alive="1m", options=dict(temperature=0, num_ctx=4096, num_predict=512))
        if schema is not None:
            body["format"] = schema
    else:
        body.update(temperature=0, max_tokens=512)
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    start = time.monotonic()
    try:
        headers = {"Content-Type": "application/json"}
        if not ollama and os.getenv("SAMPO_LOCAL_EVAL_KEY"):
            headers["Authorization"] = "Bearer " + os.environ["SAMPO_LOCAL_EVAL_KEY"]
        connection.request("POST", "/api/chat" if ollama else "/v1/chat/completions", json.dumps(body), headers)
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"local inference returned HTTP {response.status}")
        data = json.loads(response.read(1024*1024))
    finally:
        connection.close()
    seconds = round(time.monotonic()-start, 3)
    if ollama:
        return data["message"]["content"], seconds, data["prompt_eval_count"], data["eval_count"], data.get("done_reason")
    item = data["choices"][0]
    usage = data["usage"]
    return item["message"].get("content") or "", seconds, usage["prompt_tokens"], usage["completion_tokens"], item.get("finish_reason")


# A working function with the same interface as a repair. No answer from this case enters a repair prompt.
CONTROL = Exercise(
    "Count tokens for one task. Restrict the count to a project when supplied. Preserve correct behavior.",
    """def repair(rows, task, project=None):
    return sum(r.get("tokens", 0) for r in rows
               if r.get("task") == task and (project is None or r.get("project") == project))""",
    EXERCISES["spend"].evidence, EXERCISES["spend"].checks)


def read_plan(path):
    """Freeze the exact input, scoring code and prompts together. A preview authorizes no inference."""
    with Path(path).open("rb") as handle:
        raw = handle.read(16385)
    if len(raw) > 16384:
        raise ValueError("plan exceeds 16 KiB")
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate plan field")
        return result

    spec = json.loads(raw, object_pairs_hook=unique)

    def fields(obj, names):
        if not isinstance(obj, dict) or set(obj) != set(names.split()):
            raise ValueError("expected fields " + names)

    def integer(value, low, high):
        if type(value) is not int or not low <= value <= high:
            raise ValueError(f"expected an integer from {low} through {high}")

    fields(spec, "version backend port arms pilot remaining decoys bars stop")
    integer(spec["version"], 1, 2)
    recovery = spec["version"] == 2
    exercises = RECOVERY if recovery else EXERCISES
    modes = ("repro", "preserve") if recovery else ("plain", "focused", "repro")
    integer(spec["port"], 1, 65535)
    if spec["backend"] not in ("ollama", "basalt"):
        raise ValueError("unknown local backend")
    arms = spec["arms"]
    if not isinstance(arms, list) or not 2 <= len(arms) <= 8:
        raise ValueError("declare two to eight arms")
    for arm in arms:
        fields(arm, "model mode")
        if not isinstance(arm["model"], str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,127}", arm["model"]):
            raise ValueError("invalid model name")
        if arm["mode"] not in modes:
            raise ValueError("invalid prompt mode")
    if len({(a["model"], a["mode"]) for a in arms}) != len(arms):
        raise ValueError("comparison arms must differ")
    pilot, rest = spec["pilot"], spec["remaining"]
    if not isinstance(pilot, list) or not isinstance(rest, list) or len(pilot) != 3 or "control" not in pilot \
            or spec["decoys"] != ["control"] or not all(isinstance(x, str) for x in pilot + rest) \
            or sorted(pilot + rest) != sorted([*exercises, "control"]):
        raise ValueError("pilot two repairs and the control, then cover the other repairs once")
    bars, stop = spec["bars"], spec["stop"]
    fields(bars, "pilot_repairs full_repairs")
    integer(bars["pilot_repairs"], 1, 2)
    integer(bars["full_repairs"], bars["pilot_repairs"], len(exercises))
    fields(stop, "max_calls max_tokens max_seconds_per_call")
    integer(stop["max_calls"], len(arms) * (len(exercises) + 1), 40)
    integer(stop["max_tokens"], 1, 200000)
    integer(stop["max_seconds_per_call"], 1, 90)
    digest = hashlib.sha256(raw + b"\\0" + Path(__file__).read_bytes()).hexdigest()
    return spec, digest


def compare(spec, digest, emit):
    """Call only the named loopback service. Pilot rows count once. Any stop invalidates the comparison."""
    if score(CONTROL, CONTROL.source) != len(CONTROL.checks) or score(EXERCISES["spend"], EXERCISES["spend"].source) != 1:
        raise RuntimeError("isolated evaluator failed calibration")
    exercises = RECOVERY if spec["version"] == 2 else EXERCISES
    arms, stop = spec["arms"], spec["stop"]
    solved, tokens = [0] * len(arms), [0] * len(arms)
    calls = 0
    for i, name in enumerate(spec["pilot"] + spec["remaining"]):
        pilot = i < len(spec["pilot"])
        decoy = name in spec["decoys"]
        case = CONTROL if decoy else exercises[name]
        for k in range(len(arms)):
            j = (i + k) % len(arms)
            arm = arms[j]
            if calls >= stop["max_calls"] or sum(tokens) >= stop["max_tokens"]:
                raise RuntimeError("comparison budget exhausted")
            mode = arm["mode"]
            if not decoy and mode in ("repro", "preserve"):
                text = repro_prompt(name, preserve=mode == "preserve")
            else:
                text = prompt(case, mode != "plain")
            calls += 1
            code, secs, before, after, reason = ask(spec["port"], arm["model"], text, spec["backend"] == "ollama",
                                                    timeout=stop["max_seconds_per_call"])
            if not isinstance(code, str) or any(type(v) is not int or v < 0 for v in (before, after)) or before == 0 or after == 0:
                raise RuntimeError("missing or invalid model usage")
            tokens[j] += before + after
            passed = score(case, code) if reason == "stop" else -1
            green = passed == len(case.checks)
            solved[j] += int(green and not decoy)
            emit(dict(**arm, plan=digest, case=name, pilot=pilot, decoy=decoy, passed=passed, checks=len(case.checks),
                      seconds=secs, prompt=before, output=after, stop="stop" if reason == "stop" else "incomplete"))
            if sum(tokens) > stop["max_tokens"] or secs > stop["max_seconds_per_call"]:
                raise RuntimeError("comparison budget exceeded")
            if reason != "stop" or passed < 0 or (decoy and not green):
                raise RuntimeError("invalid answer, truncated output or broken control")
        if i == len(spec["pilot"]) - 1:
            if min(solved) < spec["bars"]["pilot_repairs"]:
                raise RuntimeError("pilot below the registered bar")
            emit(dict(plan=digest, pilot_passed=True, calls=calls))
    emit(dict(plan=digest, repairs=solved, tokens=tokens, calls=calls, full_bar_met=[
        n >= spec["bars"]["full_repairs"] for n in solved]))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, help="preregistered JSON plan")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="show the plan without contacting a model (default)")
    mode.add_argument("--execute", metavar="DIGEST", help="run the previewed plan, starting with its three-item pilot")
    parser.add_argument("--port", type=int, help="confirm the loopback port registered for execution")
    args = parser.parse_args(argv)

    def emit(row):
        print(json.dumps(row, sort_keys=True), flush=True)

    try:
        spec, digest = read_plan(args.plan)
        emit(dict(plan=digest, preview=spec, calls=0, hard_stops=["invalid response", "broken decoy", "pilot bar"]))
        if args.execute is not None:
            if args.execute != digest:
                raise ValueError("preview has changed, dry-run again")
            if args.port != spec["port"]:
                raise ValueError("execution requires the registered --port")
            compare(spec, digest, emit)
    except (OSError, ValueError, RuntimeError, http.client.HTTPException, TypeError, KeyError, IndexError) as exc:
        reason = str(exc) if type(exc) in (ValueError, RuntimeError) else type(exc).__name__
        parser.exit(1, "evaluation stopped before a complete result (" + reason + ")\\n")


if __name__ == "__main__":
    main()
