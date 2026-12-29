"""Run the pinned transfer worker on a disposable Linux machine with Landlock.

--prepare and --grade never make model calls. Only --run requests local inference. The controller
sends the isolated worker just one public input at a time and runs candidate code in a different jail.
"""
import argparse
import fcntl
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import signal
import sys
import tempfile
import time

import smith_blind as blind
import smith_large as large
import smith_tasks as tasks
from smith_results import read, require

ROOT = Path(__file__).resolve().parent
PLAN = ROOT / "smith_transfer_plan.json"
SCRIPTS = ("smith_blind.py", "smith_blind_reader.py")
MODEL = dict(model="gpt-oss:20b", local_id="f38aa0c53da5", temperature=0, seed=42, think="low", context=24576)
LIMITS = dict(select=512, code=6144, repair=6144, tests=4096)
SECONDS = 360
CHECKS = {"regression", "control", "spec"}


def settings():
    manifest = ROOT / "transfer/manifest.json"
    files = (*SCRIPTS, "smith_transfer_run.py", "smith_large.py", "smith_tasks.py", "smith_transfer.py",
             "transfer/manifest.json")
    return dict(model=MODEL, output=LIMITS, turns=blind.TURNS, read_bytes=blind.READ_BYTES, seconds=SECONDS,
                files={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in files},
                inputs=[dict(name=row["name"], digest=row["public"]) for row in read(manifest)])


def save(path, value):
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(value, sort_keys=True) + "\n")
    tmp.replace(path)


def answer_path(folder, name):
    # Task names can equal controller filenames, including "sealed", "plan" or "public".
    require(isinstance(name, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name), "invalid case name")
    return folder / ("answer-" + name + ".json")


def load_run(folder):
    require(read(folder / "plan.json") == read(PLAN) == settings(), "transfer protocol changed")
    cases = read(folder / "public.json")
    manifest = [dict(name=c["name"], digest=blind.fingerprint(c)) for c in cases]
    require(len({answer_path(folder, c["name"]) for c in cases}) == len(cases), "duplicate case name")
    require(manifest == settings()["inputs"], "changed, missing or reordered public inputs")
    return cases


def next_request(case, history):
    """A fresh process reconstructs the next public action. No model access or checkout in its jail."""
    with tempfile.TemporaryDirectory(prefix="blind-step-") as folder:
        root = Path(folder)
        tree, scratch = root / "worker", root / "scratch"
        out = scratch / "tmp"
        tree.mkdir()
        out.mkdir(parents=True)
        for name in SCRIPTS:
            (tree / name).write_bytes((ROOT / name).read_bytes())
        output = out / "request.json"
        packet = json.dumps(dict(case=case, history=history))
        result = tasks.callcards._spawn([sys.executable, "-I", "-S", "-B", SCRIPTS[0], str(output)], str(tree),
                                       packet, tasks.callcards._system_reads() + [str(tree)], [str(out)], str(scratch), 10)
        require(not result["jail"] and result["rc"] == 0 and not result["timed_out"] and not result["over"],
                "isolated worker could not reconstruct a public step: " + (result["jail"] or result["err"][-500:]))
        with tasks.core.open_regular(output) as stream:
            return json.loads(stream.read(1 << 20))


def prepare(folder):
    """Check the protocol before opening the dataset. Only one public case enters each worker."""
    require(settings() == read(PLAN), "freeze the worker before exporting requests")
    from smith_transfer import public_cases
    cases = public_cases()
    folder.mkdir(mode=0o700, parents=True)
    save(folder / "plan.json", settings())
    save(folder / "public.json", cases)
    for case in load_run(folder):
        first = next_request(case, [])
        require(first["kind"] in ("select", "code"), "invalid first action")
        print(case["name"], first["kind"], "ready", flush=True)


def check(case, request, seconds):
    """Run either the frozen regressions or generated tests. Never expose the private grader."""
    kind, edits = request["kind"], request["edits"]
    package, = {p.split("/")[0] for p in case["base"]}
    require(kind in CHECKS and (kind == "control") == (edits == {}), "bad check")
    require(all(re.fullmatch(rf"{package}/[a-zA-Z_]\w*\.py", p, re.ASCII) and isinstance(s, str) and s.strip()
                for p, s in edits.items()) and sum(blind.size(s) for s in edits.values()) <= 48000, "bad file")
    tests = case["regression"] if kind == "regression" else {"tests/test_requested.py": request["tests"]}
    passed, detail = tasks.verify({**case["base"], **edits}, tests, min(20, seconds))
    failed = ("unittest.loader._FailedTest" not in detail
              and bool(re.search(r"(?m)^(FAIL|ERROR): test\w* \(", detail)))
    return dict(passed=passed, test_failure=failed, detail=detail)


def generate(request, seconds):
    """Loopback only. A case deadline includes connection, generation and reading the response."""
    def expire(*_):
        raise TimeoutError("case deadline")

    previous = signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        messages = [dict(role="system", content=request["system"]), dict(role="user", content=request["prompt"])]
        return large.generate(dict(MODEL, output=LIMITS[request["kind"]]), messages, seconds)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def validate(answer):
    require(isinstance(answer, dict) and isinstance(answer.get("reply"), str)
            and answer.get("reason") in ("stop", "length"), "bad local answer")
    require(all(type(answer[k]) is int and answer[k] >= 0 for k in ("input_tokens", "output_tokens")),
            "unmetered local answer")


def attempt(case, path, ask=generate, clock=time.monotonic):
    """Checkpoint before each call. A crash costs the attempt and never buys an extra draw."""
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
            request = next_request(case, history)
            kind = request["kind"]
            remaining = SECONDS - (clock() - start)
            if remaining <= 0:
                raise TimeoutError
            if kind == "done":
                record["final"] = dict(terminal=request["terminal"], edits=request["edits"])
                break
            item = dict(kind=kind, request=blind.fingerprint(request), response=None)
            history.append(item)
            record["elapsed"] = clock() - start
            save(path, record)
            if kind in LIMITS:
                answer = ask(request, remaining)
                validate(answer)
            else:
                answer = check(case, request, remaining)
            item["response"] = answer
            record["elapsed"] = clock() - start
            save(path, record)
            if record["elapsed"] >= SECONDS:
                raise TimeoutError
    except TimeoutError:
        record["final"] = dict(terminal="timeout", edits={})
    except (ValueError, OSError, RuntimeError, KeyError, http.client.HTTPException, SystemExit) as exc:
        record["error"] = str(exc)[:500]
        record["final"] = dict(terminal="error", edits={})
    record["elapsed"] = clock() - start
    if record["elapsed"] >= SECONDS and record["final"]["terminal"] != "error":
        record["final"] = dict(terminal="timeout", edits={})
    save(path, record)
    return record


def run(folder):
    cases = load_run(folder)
    with (folder / "plan.json").open() as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not (folder / "sealed.json").exists(), "already sealed")
        require(tasks.local_id(MODEL["model"]) == MODEL["local_id"], "wrong installed model")
        seals = {}
        for case in cases:
            name = case["name"]
            path = answer_path(folder, name)
            record = attempt(case, path)
            require(read(path) == record, "answer checkpoint did not round trip")
            seals[name] = blind.fingerprint(record)
            print(name, record["final"]["terminal"], flush=True)
        save(folder / "sealed.json", seals)


def audit(case, record):
    """Reconstruct every request and decision and rerun the public checks without calling a model."""
    require(record["name"] == case["name"], "mismatched record")
    history = record["history"]
    final = record["final"]
    terminal = final["terminal"]
    stopped = terminal in ("timeout", "error", "interrupted")
    require(0 <= record["elapsed"] and (stopped or record["elapsed"] < SECONDS), "late answer")
    calls = tokens_in = tokens_out = unmetered = 0
    for i, event in enumerate(history):
        request = next_request(case, history[:i])
        kind, response = event["kind"], event["response"]
        require(request["kind"] == kind and blind.fingerprint(request) == event["request"], "action changed")
        calls += int(kind in LIMITS)
        if response is None:
            require(stopped and i == len(history) - 1, "missing response")
            unmetered += int(kind in LIMITS)
        elif kind in LIMITS:
            validate(response)
            tokens_in += response["input_tokens"]
            tokens_out += response["output_tokens"]
        else:
            new = check(case, request, 20)
            require(all(new[k] == response[k] for k in ("passed", "test_failure")), "public check changed")
    if stopped:
        require(not final["edits"], "interrupted work cannot be accepted")
    else:
        require(next_request(case, history) == dict(kind="done", **final), "submission changed")
    return dict(name=case["name"], terminal=terminal, calls=calls, input_tokens=tokens_in, output_tokens=tokens_out,
                unmetered=unmetered, seconds=round(record["elapsed"], 3), interrupted=terminal == "interrupted",
                submitted=bool(final["edits"]))


def grade(folder):
    """Check the whole sealed batch before even loading the first private test."""
    cases = load_run(folder)
    seal = read(folder / "sealed.json")
    records = [read(answer_path(folder, c["name"])) for c in cases]
    require(seal == {c["name"]: blind.fingerprint(r) for c, r in zip(cases, records)}, "answer set changed")
    rows = [audit(c, r) for c, r in zip(cases, records)]
    from smith_transfer import grade as independent
    for row, record in zip(rows, records):
        correct = False
        if row["submitted"]:
            result = independent(row["name"], record["final"]["edits"])
            require(result["regressions"], "previously green submission failed regressions")
            correct = result["passed"]
        row["independent"] = correct
        row["accepted"] = row["terminal"] == "verified"
        row["passed"] = row["accepted"] and correct
    totals = {k: sum(r[k] for r in rows) for k in ("calls", "unmetered", "input_tokens", "output_tokens",
                                                   "seconds", "interrupted", "submitted", "independent", "accepted", "passed")}
    totals["seconds"] = round(totals["seconds"], 3)
    totals["false_accepts"] = totals["accepted"] - totals["passed"]
    totals["false_rejections"] = totals["independent"] - totals["passed"]
    return dict(protocol=blind.fingerprint(settings()), attempts=rows, totals=totals)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--prepare", type=Path, help="create a new private folder and check the first action of all cases")
    group.add_argument("--run", type=Path, help="explicitly run the pinned local model on a prepared set")
    group.add_argument("--grade", type=Path, help="offline replay and independent grading after all cases are sealed")
    args = parser.parse_args()
    if args.prepare:
        prepare(args.prepare)
    elif args.run:
        run(args.run)
    else:
        print(json.dumps(grade(args.grade), indent=2))


if __name__ == "__main__":
    main()
