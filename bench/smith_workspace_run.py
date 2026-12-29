"""Isolated Python and JavaScript evaluation. Only --run uses a model, on loopback with explicit opt-in.

The separate grader receives only a verified batch of final answers. It is never imported by this script.
"""
import argparse
import datetime as dt
import fcntl
import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import re
import signal
import sys
import tempfile
import time

import smith_large
import smith_tasks as tasks
import smith_workspace as worker
from smith_results import read, require
from smith_transfer_run import save, validate

ROOT = Path(__file__).resolve().parent
PLAN = ROOT / "smith_workspace_plan.json"
PUBLIC = "353d0e280d06769962d64cf13c305cc787196be97982a046d707892f88f081a8"
GRADER = "d6dd520779e2e884853e7b18016b0a10444df4065d6b1cc2ef88af16c7fb7928"
SCRIPTS = ("smith_workspace.py", "smith_blind.py", "smith_blind_reader.py")
MODEL = dict(model="gpt-oss:20b", local_id="f38aa0c53da5", temperature=0, seed=42, context=24576)
OUTPUT = dict(select=1024, code=8192, repair=8192, tests=4608)
EFFORT = dict(select="low", code="medium", repair="medium", tests="low")
SECONDS = 420
CHECKS = ("regression", "control", "spec")
STOPPED = ("interrupted", "timeout", "error")
fingerprint = worker.fingerprint


def settings():
    files = (*SCRIPTS, "smith_workspace_run.py", "smith_transfer_run.py", "smith_tasks.py", "smith_large.py")
    return dict(model=MODEL, output=OUTPUT, effort=EFFORT, seconds=SECONDS, reads=worker.READS,
                read_bytes=worker.READ_BYTES, code_attempts=worker.TURNS, test_attempts=worker.WRITERS,
                public=PUBLIC, grader=GRADER,
                files={f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in files})


def load(folder, *, ready=True):
    require(settings() == read(PLAN) == read(folder / "plan.json"), "protocol mismatch")
    cases = read(folder / "public.json")
    require(fingerprint(cases) == PUBLIC, "wrong public inputs")
    require(len({c["name"] for c in cases}) == len(cases) == 6, "expected six unique tasks")
    for case in cases:
        require(set(case) == {"language", "name", "message", "base", "changed_bytes", "regression"},
                "unexpected case fields")
        lang = case["language"]
        require(lang in ("python", "javascript"), "unknown language")
        ext = "py" if lang == "python" else "js"
        require(all(re.fullmatch(rf"(?:[a-zA-Z_][\w-]*/)+[a-zA-Z_][\w-]*\.{ext}", path, re.ASCII)
                    for path in case["base"]), "unexpected module path")
    if ready:
        require(read(folder / "ready.json") == fingerprint(settings()), "incomplete public preflight")
    return cases


def action(case, history):
    with tempfile.TemporaryDirectory(prefix="sampo-workspace-") as temp:
        root = Path(temp)
        tree, logs = root / "tree", root / "logs"
        tree.mkdir()
        out = logs / "tmp"
        out.mkdir(parents=True)
        for name in SCRIPTS:
            (tree / name).write_bytes((ROOT / name).read_bytes())
        result = out / "action.json"
        packet = json.dumps(dict(case=case, history=history))
        run = tasks.callcards._spawn([sys.executable, "-I", "-S", "-B", SCRIPTS[0], str(result)],
                                     str(tree), packet, tasks.callcards._system_reads() + [str(tree)],
                                     [str(out)], str(logs), 15)
        require(not run["jail"] and run["rc"] == 0 and not run["timed_out"] and not run["over"],
                "worker action failed: " + (run["jail"] or run["err"][-600:]))
        with tasks.core.open_regular(result) as stream:
            return json.loads(stream.read(1 << 20))


def candidate(case, edits):
    base = case["base"]
    require(isinstance(edits, dict) and edits and edits.keys() <= base.keys(), "invalid file set")
    require(all(isinstance(v, str) and v.strip() and "\0" not in v and base[k] != v for k, v in edits.items()),
            "bad edit content")
    require(sum(map(worker.size, edits.values())) <= case["changed_bytes"], "edits exceed budget")
    return {**base, **edits}


def javascript(source, regression, extra, seconds):
    with tempfile.TemporaryDirectory(prefix="sampo-js-") as temp:
        tree, logs = Path(temp) / "tree", Path(temp) / "logs"
        (logs / "tmp").mkdir(parents=True)
        script = regression
        if extra:
            script += "\n;\n" + extra + '\n;console.log("checked");\n'
        tasks.smithbench._write(tree, {**source, "suite.cjs": script})
        run = tasks.callcards._spawn(["/usr/bin/node", "--jitless", "suite.cjs"], str(tree), "",
                                     tasks.callcards._system_reads() + [str(tree), "/etc/ssl/openssl.cnf"],
                                     [], str(logs), seconds)
        require(not run["jail"], run["jail"] or "Node confinement failed")
        ok = (run["rc"] == 0 and not run["timed_out"] and not run["over"]
              and run["out"] == ("done\nchecked\n" if extra else "done\n"))
        # A parse error, missing runtime or loading error cannot validate the baseline.
        failure = (not run["timed_out"] and not run["over"] and run["rc"] == 1 and run["out"] == "done\n"
                   and "AssertionError [ERR_ASSERTION]" in run["err"])
        detail = run["err"].replace(str(tree), ".")[-2400:] if not ok else ""
        return ok, failure, detail


def check(case, request, seconds):
    kind = request["kind"]
    require(kind in CHECKS, "unknown check")
    edits = request["edits"]
    require((kind == "control") == (edits == {}), "bad control")
    source = candidate(case, edits) if edits else case["base"]
    extra = None if kind == "regression" else request["tests"]
    if kind != "regression":
        require(isinstance(extra, str) and extra.strip(), "missing tests")
    if case["language"] == "javascript":
        ok, failure, detail = javascript(source, case["regression"], extra, seconds)
    else:
        ok, detail = tasks.verify(source, {"tests/test_suite.py": extra or case["regression"]}, seconds)
        failure = (not ok and "unittest.loader._FailedTest" not in detail and "FAILED (" in detail
                   and bool(re.search(r"(?m)^(?:FAIL|ERROR): test\w* \(", detail)))
        detail = "" if ok else re.sub(r"(?m)^Ran (\d+) tests? in [\d.]+s$", r"Ran \1 tests", detail)[-2400:]
    return dict(passed=ok, failure=failure, detail=detail)


def generate(request, seconds):
    def expire(*_):
        raise TimeoutError("case deadline")
    previous = signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        kind = request["kind"]
        config = dict(MODEL, think=EFFORT[kind], output=OUTPUT[kind])
        messages = [dict(role="system", content=request["system"]), dict(role="user", content=request["prompt"])]
        return smith_large.generate(config, messages, seconds)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def prepare(folder, public):
    require(settings() == read(PLAN), "freeze the protocol before loading any inputs")
    cases = read(public)
    require(fingerprint(cases) == PUBLIC, "wrong public inputs")
    folder.mkdir(mode=0o700, parents=True)
    save(folder / "plan.json", settings())
    save(folder / "public.json", cases)
    (folder / "records").mkdir(mode=0o700)
    for case in load(folder, ready=False):
        require(action(case, [])["kind"] == "select", "worker not ready")
        if case["language"] == "python":
            clean = tasks.check(case["base"], {"tests/test_suite.py": case["regression"]})
        else:
            clean = javascript(case["base"], case["regression"], None, 20)[0]
        require(clean, "starting package failed public checks")
    save(folder / "ready.json", fingerprint(settings()))


def attempt(case, path, ask=generate, clock=time.monotonic):
    if path.exists():
        record = read(path)
        if "final" not in record:
            record["final"] = dict(terminal="interrupted", edits={})
            save(path, record)
        return record
    start = clock()
    history = []
    record = dict(name=case["name"], history=history, elapsed=0)
    save(path, record)
    try:
        while True:
            request = action(case, history)
            remaining = SECONDS - (clock() - start)
            if remaining <= 0:
                raise TimeoutError
            kind = request["kind"]
            if kind == "done":
                record["final"] = {k: v for k, v in request.items() if k != "kind"}
                break
            entry = dict(kind=kind, request=fingerprint(request), response=None)
            history.append(entry)
            record["elapsed"] = clock() - start
            save(path, record)
            if kind in OUTPUT:
                response = ask(request, remaining)
                validate(response)
            else:
                response = check(case, request, min(20, remaining))
            entry["response"] = response
            record["elapsed"] = clock() - start
            save(path, record)
    except TimeoutError:
        record["final"] = dict(terminal="timeout", edits={})
    except (OSError, ValueError, RuntimeError, KeyError, http.client.HTTPException, SystemExit) as err:
        record["error"] = str(err)[:500]
        record["final"] = dict(terminal="error", edits={})
    record["elapsed"] = clock() - start
    if record["elapsed"] >= SECONDS:
        record["final"] = dict(terminal="timeout", edits={})
    save(path, record)
    return record


def paths(folder, cases):
    return [folder / "records" / f"{i:02d}.json" for i in range(1, len(cases)+1)]


def run(folder, stop_at=None):
    cases = load(folder)
    with (folder / "plan.json").open() as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not (folder / "seal.json").exists(), "already sealed")
        require(tasks.local_id(MODEL["model"]) == MODEL["local_id"], "wrong installed model")
        seals = []
        for i, (case, path) in enumerate(zip(cases, paths(folder, cases)), 1):
            if stop_at is not None and not path.exists() and time.time() + SECONDS + 15 >= stop_at:
                print("Paused before task", i, flush=True)
                return
            record = attempt(case, path)
            require(record == read(path) and record["name"] == case["name"], "record mismatch")
            seals.append(fingerprint(record))
            print(i, case["language"], record["final"]["terminal"], flush=True)
        save(folder / "seal.json", dict(plan=fingerprint(settings()), answers=seals))


def audit(case, record):
    """Rebuild the selected answer from saved model replies and rerun every public check."""
    final = record["final"]
    terminal = final["terminal"]
    stopped = terminal in STOPPED
    require(record["name"] == case["name"], "wrong task")
    require(math.isfinite(record["elapsed"]) and 0 <= record["elapsed"] and
            (stopped or record["elapsed"] < SECONDS), "invalid timing")
    history = record["history"]
    usage = dict(calls=0, input_tokens=0, output_tokens=0, unmetered=0)
    counts = dict.fromkeys(OUTPUT, 0)
    for i, event in enumerate(history):
        req = action(case, history[:i])
        kind, response = req["kind"], event["response"]
        require(kind == event["kind"] and event["request"] == fingerprint(req), "action mismatch")
        if kind in OUTPUT:
            counts[kind] += 1
            usage["calls"] += 1
        if response is None:
            require(stopped and i == len(history)-1, "missing response")
            usage["unmetered"] += int(kind in OUTPUT)
        elif kind in OUTPUT:
            validate(response)
            for key in ("input_tokens", "output_tokens"):
                usage[key] += response[key]
        else:
            again = check(case, req, 20)
            require(again == response, "public check changed")
    if stopped:
        require(not final["edits"], "stopped attempt submitted an answer")
    else:
        require(action(case, history) == dict(kind="done", **final), "final decision changed")
    if final["edits"]:
        candidate(case, final["edits"])
    return dict(language=case["language"], terminal=terminal, seconds=round(record["elapsed"], 3),
                submitted=bool(final["edits"]), accepted=terminal == "verified", stages=counts,
                read_files=final.get("read_files"), read_bytes=final.get("read_bytes"), **usage)


def replay(folder):
    cases = load(folder)
    seal = read(folder / "seal.json")
    records = [read(p) for p in paths(folder, cases)]
    require(seal == dict(plan=fingerprint(settings()), answers=list(map(fingerprint, records))), "seal mismatch")
    rows = [audit(c, r) for c, r in zip(cases, records)]
    answers = {r["name"]: r["final"]["edits"] for r in records}
    return answers, dict(seal=fingerprint(seal), answers=fingerprint(answers), attempts=rows)


def export(folder):
    answers, audit_data = replay(folder)
    save(folder / "answers.json", answers)
    save(folder / "audit.json", audit_data)


def report(folder, scores):
    """Join the operator's separate grader output with audited costs. Omit task names and source."""
    cases = load(folder)
    answers, manifest = replay(folder)
    require(read(folder / "answers.json") == answers and read(folder / "audit.json") == manifest, "export changed")
    require(scores["protocol"] == GRADER and len(scores["rows"]) == len(cases), "wrong grader or count")
    rows = manifest["attempts"]
    require(len(rows) == len(cases), "incomplete audit")
    for number, (case, row, grade) in enumerate(zip(cases, rows, scores["rows"]), 1):
        require(grade["name"] == case["name"] and row["language"] == case["language"], "wrong task order")
        require(all(type(grade[k]) is bool for k in ("submitted", "regression", "independent", "passed")),
                "invalid score")
        require(grade["submitted"] == grade["regression"] == row["submitted"] == bool(answers[case["name"]]),
                "submission or regression changed")
        require(grade["passed"] == (grade["regression"] and grade["independent"]), "inconsistent grade")
        row.update(case=number, independent=grade["passed"], passed=grade["passed"] and row["accepted"])
    total = {k: sum(row[k] for row in rows) for k in ("submitted", "accepted", "independent", "passed", "calls",
                                                        "input_tokens", "output_tokens", "unmetered", "seconds")}
    total.update(cases=len(cases), false_accepts=total["accepted"]-total["passed"],
                 false_rejections=total["independent"]-total["passed"], seconds=round(total["seconds"], 3))
    require(scores["passed"] == total["independent"], "grader total mismatch")
    return dict(plan=fingerprint(settings()), seal=manifest["seal"], totals=total, attempts=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    for name in ("prepare", "run", "export", "report"):
        actions.add_argument("--" + name, type=Path, metavar="DIRECTORY")
    parser.add_argument("--public", type=Path, help="immutable public inputs, for --prepare")
    parser.add_argument("--scores", type=Path, help="private grader output, for --report")
    parser.add_argument("--isolated-inference", action="store_true", help="permit local inference for --run only")
    parser.add_argument("--stop-at", help="UTC timestamp with offset, pause between tasks before this deadline")
    args = parser.parse_args()
    os.umask(0o077)
    if args.prepare and args.public:
        prepare(args.prepare, args.public)
    elif args.run and args.isolated_inference:
        until = dt.datetime.fromisoformat(args.stop_at) if args.stop_at else None
        if until and until.utcoffset() != dt.timedelta():
            parser.error("--stop-at needs a UTC timestamp with offset")
        run(args.run, until.timestamp() if until else None)
    elif args.export:
        export(args.export)
    elif args.report and args.scores:
        print(json.dumps(report(args.report, read(args.scores)), indent=2))
    else:
        parser.error("use --public with --prepare, --isolated-inference with --run or --scores with --report")


if __name__ == "__main__":
    main()
