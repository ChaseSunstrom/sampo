"""Compare a local model on the same 6 + 8 Ledger cases, with at most one revision.

Use a new private evidence folder. --replay checks saved answers offline and runs candidate code again.
"""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import time

import smith_compact as compact
import smith_holdout as extra
import smith_repair as repair
import smith_tasks as tasks
from smith_results import read, require, summary

MODELS = {"gpt-oss:20b": "low", "gemma4:12b": False}
CONTEXT = 16384


def plan(model, digest):
    root = Path(__file__).parent
    files = [Path(__file__), *(root / f"smith_{s}.py" for s in ("compact", "repair", "tasks", "holdout")),
             root / "smith_tasks.json", root / "spec-suite/hard.py", root / "spec-suite/queue_suite.py"]
    cases = [[task, mode] for task, mode, _ in compact.matrix("six", None)]
    cases += [[task, "request"] for task in extra.NAMES]
    return dict(model=model, local_id=digest, cases=cases, calls=2, seconds=tasks.SECONDS, think=MODELS[model],
                temperature=0, seed=compact.SEED, context=CONTEXT, output=compact.MAX_OUTPUT,
                files={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files})


def generate(config, messages, seconds):
    model = config["model"]
    require(tasks.local_id(model) == config["local_id"], "model changed")
    body = dict(model=model, messages=messages, stream=False, think=config["think"], keep_alive="60s",
                options=dict(num_ctx=config["context"], num_predict=config["output"],
                             temperature=config["temperature"], seed=config["seed"]))
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=seconds)
    try:
        conn.request("POST", "/api/chat", json.dumps(body), {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"local model HTTP {response.status}")
        data = json.loads(response.read(2**20))
    finally:
        conn.close()
    require(data["model"] == model and data["done"], "incomplete or unexpected response")
    return dict(reply=data["message"]["content"], reason=data.get("done_reason"),
                input_tokens=data["prompt_eval_count"], output_tokens=data["eval_count"])


def solve(request, base, visible, public, ask, log, verify=tasks.verify):
    start = time.monotonic()
    prompt = compact.messages(request, base, public, "", False)
    current, best = base, None
    for turn in range(2):
        left = tasks.SECONDS - (time.monotonic() - start)
        if left <= 0:
            return current, "timeout"
        log(dict(event="request", messages=prompt))
        try:
            answer = ask(prompt, left)
        except (OSError, RuntimeError, KeyError, ValueError, http.client.HTTPException) as exc:
            log(dict(event="error", error=str(exc)))
            return current, "timeout" if isinstance(exc, TimeoutError) else "model_error"
        log(dict(event="answer", **answer))
        if time.monotonic() - start >= tasks.SECONDS:
            return current, "timeout"
        if best and answer["reason"] != "length" and answer["reply"].strip() == "ACCEPT":
            break
        try:
            if answer["reason"] == "length":
                raise ValueError("response truncated, write fewer complete modules")
            current = repair.parse(current, answer["reply"])
        except ValueError as exc:
            detail = f"Invalid module submission. {exc}"
            log(dict(event="format", detail=detail))
        else:
            left = tasks.SECONDS - (time.monotonic() - start)
            if left <= 0:
                return current, "timeout"
            ok, detail = verify(current, visible, min(20, left))
            log(dict(event="check", passed=ok, detail=detail))
            if time.monotonic() - start >= tasks.SECONDS:
                return current, "timeout"
            if ok and current != base:
                best = current
                if public:
                    break
        if not turn:
            prompt = repair.prompt(current, request, public, detail, review=best is not None)
    return (best, "verified") if best else (current, "exhausted")


def grade(task, tests, source, base, terminal):
    checks = dict(regressions=tasks.check(source, tests),
                  held_out=tasks.check(source, {task["hidden"]: task["tests"]}))
    if task["name"] in tasks.EXAMPLES:
        checks["example"] = tasks.check(source, {"tests/test_contract.py": tasks.example(task["name"])})
    return dict(**checks, changed=source != base,
                passed=source != base and terminal == "verified" and all(checks.values()))


def run_case(folder, config, task, mode, base, tests, replay):
    public = tasks.example(task["name"]) if mode == "example" else ""
    visible = {**tests, **({"tests/test_contract.py": public} if public else {})}
    path = folder / "events.jsonl"
    trace = []
    if replay:
        events = list(map(json.loads, path.read_text().splitlines()))
        stored = read(folder / "score.json")
        pending = iter(e for e in events if e["event"] in ("answer", "error"))
        checks = iter(e for e in events if e["event"] == "check")

        def ask(messages, seconds):
            item = next(pending)
            if item["event"] == "error":
                exc = TimeoutError if stored["terminal"] == "timeout" else RuntimeError
                raise exc(item["error"])
            return {k: item[k] for k in ("reply", "reason", "input_tokens", "output_tokens")}

        def verify(source, suite, timeout):
            original = next(checks)
            ok, _ = tasks.verify(source, suite, timeout)
            require(ok is original["passed"], "visible result changed")
            return ok, original["detail"]

        source, terminal = solve(task["message"], base, visible, public, ask, trace.append, verify)
        require(trace == events and source == read(folder / "candidate.json"), "trace or source changed")
        elapsed = stored["elapsed_seconds"]
    else:
        folder.mkdir(mode=0o700)
        start = time.monotonic()
        with path.open("x") as stream:
            def log(item):
                trace.append(item)
                print(json.dumps(item), file=stream, flush=True)

            source, terminal = solve(task["message"], base, visible, public,
                                     lambda m, s: generate(config, m, s), log)
        elapsed = round(time.monotonic() - start, 3)
        (folder / "candidate.json").write_text(json.dumps(source))
    answers = [e for e in trace if e["event"] == "answer"]
    counts = {}
    for key in ("input_tokens", "output_tokens"):
        require(all(type(r[key]) is int and r[key] >= 0 for r in answers), "invalid count")
        counts[key] = sum(r[key] for r in answers)
    row = dict(task=task["name"], mode=mode, model=config["model"], local_id=config["local_id"],
               calls=len(answers), terminal=terminal, elapsed_seconds=elapsed, **counts,
               format_errors=sum(e["event"] == "format" for e in trace), **grade(task, tests, source, base, terminal))
    if replay:
        require(row == stored, "grade differs from recorded outcome")
    else:
        (folder / "score.json").write_text(json.dumps(row, indent=2))
    return row


def run(root, config, replay=False, before=None):
    by_name = {t["name"]: t for t in tasks.queue_suite.TASKS}
    rows = []
    for i, (name, mode) in enumerate(config["cases"], 1):
        if before and not replay:
            before(i, config)
        task = by_name[name]
        base, tests = extra.fixtures(task) if name in extra.NAMES else (tasks.BASE, tasks.regressions(name))
        item = run_case(root / f"{i:02d}-{name}", config, task, mode, base, tests, replay)
        rows.append(item)
        if not replay:
            print(json.dumps(item), flush=True)
    return {k: dict(summary=summary(group), attempts=group) for k, group in (("six", rows[:6]), ("eight", rows[6:]))}


def main(before=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--model", choices=list(MODELS), required=True)
    parser.add_argument("--allow-local-eval", action="store_true")
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    root = args.evidence
    if args.replay:
        stored = read(root / "plan.json")
        config = plan(args.model, stored["local_id"])
        require(config == stored, "plan changed")
        print(json.dumps(run(root, config, replay=True), indent=2))
        return
    if tasks.models.local_off() and not args.allow_local_eval:
        parser.error("local models are off. Explicit --allow-local-eval consent is required.")
    os.umask(0o077)
    config = plan(args.model, tasks.local_id(args.model))
    root.mkdir(mode=0o700, parents=True)
    (root / "plan.json").write_text(json.dumps(config, indent=2))
    run(root, config, before=before)


if __name__ == "__main__":
    main()
