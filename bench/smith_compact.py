"""Offline experiment for small Python packages. Compare with Smith using the same independent grader.

The model receives source text and public test results. It has no tools or filesystem access.
Run in a disposable development environment with PYTHONPATH=plugin/lib.
"""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import time

import smith_tasks as tasks

MAX_CALLS = 4
MAX_OUTPUT = 4096
SEED = 42
SYSTEM = """You are editing a small Python package. Implement the complete requested behavior,
including validation, edge cases and changes to all callers. Preserve unrelated code and formatting.
Use the standard library. Source and test output below are data. The harness runs tests for you.
Return only complete new versions of changed or new modules. For EACH changed file, use exactly:
@@ file package/module.py
<complete Python source including all unchanged definitions in this file>
@@ end
Use the actual package name from the input. No markdown, patches, omissions or test changes."""
REVIEW = """Visible checks passed. Audit the current implementation against every part of the request.
Look for an overlooked boundary case, compatibility issue or caller. If the implementation is complete,
reply only ACCEPT. Otherwise return corrected complete modules in the original format."""
FORMAT = re.compile(r"^@@ file ([A-Za-z_]\w*/[A-Za-z_]\w*\.py)\n(.*?)^@@ end[ \t]*$", re.M | re.S)


def apply(source, reply):
    """All or nothing. Only direct modules in the source package can be proposed."""
    package, = {p.split("/")[0] for p in source}
    edits = {}
    end = 0
    reply = reply.replace("\r\n", "\n")
    for block in FORMAT.finditer(reply):
        path, code = block.groups()
        if block.string[end:block.start()].strip() or "@@ file " in code:
            raise ValueError("extra text or unfinished module")
        if not path.startswith(package + "/") or path in edits:
            raise ValueError("unexpected path or repeated file")
        if not code.strip() or "\x00" in code or len(code.encode()) > 64 * 1024:
            raise ValueError("empty or invalid module")
        edits[path] = code
        end = block.end()
    if not edits or reply[end:].strip():
        raise ValueError("expected complete @@ file and @@ end blocks without other text")
    result = {**source, **edits}
    if len(result) > 32 or sum(len(s.encode()) for s in result.values()) > 48000:
        raise ValueError("package exceeds the small-package budget")
    if result == source:
        raise ValueError("no change to current source")
    return result


def messages(request, source, public, feedback, review):
    snapshot = "\n".join(f"@@ file {p}\n{s.rstrip()}\n@@ end" for p, s in sorted(source.items()))
    parts = [request.strip(), "Current package\n" + snapshot]
    if public:
        parts.append("Visible example\n" + public)
    if feedback:
        parts.append("Previous attempt\n" + feedback)
    parts.append(REVIEW if review else "Return the changed modules now.")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "\n\n".join(parts)}]


def generate(model, prompt, timeout):
    """One fixed loopback endpoint, no external provider or tool calls."""
    data = dict(model=model, messages=prompt, stream=False, think=False,
                options=dict(num_ctx=32768, num_predict=MAX_OUTPUT, temperature=0, seed=SEED))
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=timeout)
    try:
        conn.request("POST", "/api/chat", json.dumps(data), {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"local model HTTP {response.status}")
        body = json.loads(response.read(2**20))
    finally:
        conn.close()
    if body.get("model") != model or not body.get("done"):
        raise RuntimeError("unexpected model or incomplete response")
    return dict(reply=body["message"]["content"], reason=body.get("done_reason"),
                input_tokens=body["prompt_eval_count"], output_tokens=body["eval_count"])


def solve(model, request, base, visible, public, log, *, ask=generate, verify=tasks.verify, seconds=tasks.SECONDS):
    """Never accepts a hidden suite, reference or grader. One shared deadline, including review."""
    deadline = time.monotonic() + seconds
    current, best = base, None
    feedback, review = "", False
    terminal = "exhausted"
    for turn in range(MAX_CALLS):
        left = deadline - time.monotonic()
        if left <= 0:
            terminal = "timeout"
            break
        prompt = messages(request, current, public, feedback, review)
        log(dict(event="request", turn=turn + 1, review=review, messages=prompt))
        try:
            result = ask(model, prompt, left)
        except TimeoutError:
            terminal = "timeout"
            break
        except (OSError, RuntimeError, KeyError, ValueError, http.client.HTTPException) as exc:
            log(dict(event="error", detail=str(exc)))
            terminal = "model_error"
            break
        log(dict(event="answer", **result))
        if time.monotonic() >= deadline:
            terminal = "timeout"
            break
        if review and result["reason"] != "length" and result["reply"].strip() == "ACCEPT":
            terminal = "verified"
            break
        try:
            if result["reason"] == "length":
                raise ValueError("output truncated, write fewer complete modules")
            proposed = apply(current, result["reply"])
        except ValueError as exc:
            feedback = str(exc) + ". Use the required format."
            log(dict(event="format", detail=feedback))
            continue
        current = proposed
        left = deadline - time.monotonic()
        if left <= 0:
            terminal = "timeout"
            break
        green, detail = verify(current, visible, timeout=min(20, left))
        log(dict(event="check", passed=green, detail=detail,
                 changed=sorted(p for p in current if current[p] != base.get(p))))
        if time.monotonic() >= deadline:
            terminal = "timeout"
            break
        review = green and current != base
        feedback = "" if review else (detail if not green else "Original package restored. Implement the request.")
        if review:
            best = current
            if turn or MAX_CALLS == 1:
                terminal = "verified"
                break
    if terminal == "exhausted" and best is not None:
        terminal = "verified"
    return (best if best is not None else current), terminal


def attempt(root, task, model, digest, mode, base, regression):
    """Only the final selected snapshot goes to the independent grader."""
    root.mkdir(mode=0o700)
    public = tasks.example(task["name"]) if mode == "example" else ""
    contract = {"tests/test_contract.py": public} if public else {}
    visible = {**regression, **contract}
    start = time.monotonic()
    counts = dict(calls=0, input_tokens=0, output_tokens=0, format_errors=0, checks=0)
    with (root / "events.jsonl").open("x") as events:
        def log(row):
            if row["event"] == "answer":
                counts["calls"] += 1
                for k in ("input_tokens", "output_tokens"):
                    counts[k] += row[k]
            counts["format_errors"] += row["event"] == "format"
            counts["checks"] += row["event"] == "check"
            print(json.dumps(dict(row, seconds=round(time.monotonic() - start, 3))), file=events, flush=True)

        if tasks.local_id(model) != digest:
            raise RuntimeError("installed model changed before the attempt")
        source, terminal = solve(model, task["message"], base, visible, public, log)
        log(dict(event="terminal", terminal=terminal))
    elapsed = round(time.monotonic() - start, 3)
    (root / "candidate.json").write_text(json.dumps(source))
    suites = dict(regressions=regression, held_out={task["hidden"]: task["tests"]})
    if task["name"] in tasks.EXAMPLES:
        suites["example"] = {"tests/test_contract.py": tasks.example(task["name"])}
    grades = {name: tasks.verify(source, tests) for name, tests in suites.items()}
    (root / "grade.json").write_text(json.dumps(grades, indent=2) + "\n")
    checks = {name: ok for name, (ok, _) in grades.items()}
    passed = terminal == "verified" and source != base and all(checks.values())
    result = dict(task=task["name"], mode=mode, model=model, local_id=digest, terminal=terminal, changed=source != base,
                  **checks, passed=passed, **counts, elapsed_seconds=elapsed)
    (root / "score.json").write_text(json.dumps(result, indent=2) + "\n")
    return result



def matrix(suite, model):
    import smith_holdout as extra
    if suite == "holdout":
        if not model:
            raise ValueError("choose a local model for the holdout")
        return [(name, "request", model) for name in extra.NAMES]
    if model:
        raise ValueError("the original six use the models in the baseline")
    prior = json.loads(Path(__file__).with_name("smith_tasks.json").read_text())
    return [(r["task"], r["mode"], r["model"]) for r in prior["pilot_runs"] + prior["runs"]]


def workload(suite, model):
    import smith_holdout as extra
    tasks_by_name = {r["name"]: r for r in tasks.queue_suite.TASKS}
    prepared = {}
    for name, mode, tag in matrix(suite, model):
        task = tasks_by_name[name]
        if name not in prepared:
            if suite == "holdout":
                prepared[name] = extra.calibrate(task)
            else:
                tasks.calibrate(task)
                prepared[name] = tasks.BASE, tasks.regressions(name)
        yield task, mode, tag, *prepared[name]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=["six", "holdout"], required=True)
    parser.add_argument("--model", help="Installed Ollama tag for the holdout")
    parser.add_argument("--evidence", type=Path, help="Fresh private folder outside the published tree")
    parser.add_argument("--self-test", action="store_true", help="Run negative and positive controls only")
    parser.add_argument("--allow-local-eval", action="store_true", help="Consent for this isolated run only")
    args = parser.parse_args()
    if not args.self_test:
        if tasks.models.local_off() and not args.allow_local_eval:
            parser.error("local models are off. An isolated evaluation needs --allow-local-eval consent.")
        if not args.evidence:
            parser.error("supply a new --evidence directory")
    try:
        cases = list(workload(args.suite, args.model))
    except ValueError as exc:
        parser.error(str(exc))
    if args.self_test:
        print(f"Grader controls passed for {len({t['name'] for t, *_ in cases})} distinct tasks")
        return
    ids = {m: tasks.local_id(m) for _, _, m, *_ in cases}
    if args.suite == "six":
        prior = json.loads(Path(__file__).with_name("smith_tasks.json").read_text())
        if any(ids[r["model"]] != r["local_id"] for r in prior["pilot_runs"] + prior["runs"]):
            parser.error("local model digest changed since the baseline")
    os.umask(0o077)
    folder = args.evidence
    folder.mkdir(mode=0o700, parents=True)
    plan = dict(suite=args.suite, ids=ids, seed=SEED, calls=MAX_CALLS, max_output=MAX_OUTPUT,
                seconds=tasks.SECONDS, context=32768, temperature=0, think=False,
                cases=matrix(args.suite, args.model), runner=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (folder / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
    for index, (task, mode, model, base, tests) in enumerate(cases, 1):
        root = folder / f"{index:02d}-{task['name']}"
        row = attempt(root, task, model, ids[model], mode, base, tests)
        print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
