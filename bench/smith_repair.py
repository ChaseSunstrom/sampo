"""Replay the first compact answer, then escalate visible failures and untested requests locally.

Reads only the first request/reply from each trace. No original grade, candidate, reference, or
further conversation is supplied to the repair model. Run the six first with smith_compact.py.
"""
import argparse
import http.client
import json
import os
from pathlib import Path
import re
import time

import smith_compact as compact
import smith_tasks as tasks

TRIES = 2
LIMIT = 8192
FENCE = re.compile(r"^```(?:py|python)?[ \t]*\n# ([A-Za-z_]\w*/[A-Za-z_]\w*\.py)\n(.*?)^```[ \t]*$", re.M | re.S)


MODULE = re.compile(r"^@@ (?:file )?([A-Za-z_]\w*/[A-Za-z_]\w*\.py)$", re.M)


def single_module(source, reply):
    """Recognize one unnamed Python fence in memory if it preserves a unique module docstring."""
    if reply.count("```") != 2 or "@@ file " in reply or "</think>" in reply:
        return None
    block = re.search(r"^```(?:py|python)[ \t]*\n(.*?)^```[ \t]*$", reply, re.M | re.S)
    if not block:
        return None
    first = block[1].strip().partition("\n")[0]
    if len(first) < 16 or not first.startswith('"""') or not first.endswith('"""'):
        return None
    names = [p for p, s in source.items() if s.strip().partition("\n")[0] == first]
    if len(names) != 1:
        return None
    outside = reply[:block.start()] + reply[block.end():]
    if any(path != names[0] for path in re.findall(r"\b\w+/\w+\.py\b", outside)):
        return None
    return f"@@ file {names[0]}\n{block[1]}@@ end"


def parse(source, reply):
    """Decode complete modules only. Reject ambiguous or partial submissions."""
    text = reply.replace("\r\n", "\n").strip()
    text = single_module(source, text) or text
    if text.startswith("```"):
        blocks, offset = [], 0
        for match in FENCE.finditer(text):
            if text[offset:match.start()].strip() or "```" in match[2] or "@@ file " in match[2]:
                raise ValueError("mixed or incomplete file blocks")
            blocks.append(f"@@ file {match[1]}\n{match[2]}@@ end")
            offset = match.end()
        if not blocks or text[offset:].strip():
            raise ValueError("each code fence needs a path comment and a closing fence")
        text = "\n".join(blocks)
    elif text.startswith("@@ ") and text.endswith("\n@@ end") and text.count("\n@@ end") == 1:
        # Some local models use a single closing marker for the entire group.
        # Keep every boundary explicit and reject stray markers and duplicate paths.
        lines = text.splitlines()
        blocks = []
        for line in lines[:-1]:
            if header := MODULE.fullmatch(line):
                if blocks:
                    blocks.append("@@ end")
                blocks.append("@@ file " + header[1])
            elif not blocks or line.startswith("@@"):
                raise ValueError("invalid module boundary")
            else:
                blocks.append(line)
        text = "\n".join(blocks + ["@@ end"])
    return compact.apply(source, text)


def prompt(source, request, public, detail, review=False):
    errors = [line for line in detail.splitlines() if re.match(r"^\w+(?:Error|Exception):", line)]
    focus = "\n".join(dict.fromkeys(errors))[:750] or detail[-640:]
    # Lead with the failed contract. Keep the current files as data, then repeat the target at the end.
    problem = (f"The last implementation failed. Diagnose this first:\n{focus}\n\n"
               "Find the defining module and fix the underlying API or logic there. Check that every public "
               "name is accessible exactly as requested, argument types are distinguished, and every operation "
               "works in each stated direction. Handle edge cases. Keep working definitions and callers intact.\n")
    current = "\n".join(f"@@ file {k}\n{v.rstrip()}\n@@ end" for k, v in sorted(source.items()))
    text = "\n\n".join([problem, "Original request\n" + request.strip(), "Current package\n" + current,
                        "Visible example\n" + public if public else "", "Check output\n" + detail,
                        "Correct this failure and the rest of the original request. " + focus +
                        "\nReturn only the modules you actually change, in full."])
    if review:
        text = "\n\n".join([request.strip(), "Candidate package\n" + current,
                            "Only existing regression tests ran. No example tests the new behavior.", compact.REVIEW])
    return [dict(role="system", content=compact.SYSTEM), dict(role="user", content=text)]


def reason(model, messages, timeout):
    body = dict(model=model, messages=messages, stream=False, think=True, keep_alive="2m",
                options=dict(num_ctx=32768, num_predict=LIMIT, temperature=0.2, seed=compact.SEED))
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=timeout)
    try:
        conn.request("POST", "/api/chat", json.dumps(body), {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"local model HTTP {response.status}")
        data = json.loads(response.read(2**20))
    finally:
        conn.close()
    if data.get("model") != model or not data.get("done"):
        raise RuntimeError("unexpected model or incomplete response")
    return dict(reply=data["message"]["content"], reason=data.get("done_reason"),
                input_tokens=data["prompt_eval_count"], output_tokens=data["eval_count"])


def first(folder, request, source, public):
    with (folder / "events.jsonl").open() as lines:
        query = json.loads(next(lines))
        answer = json.loads(next(lines))
    expected = compact.messages(request, source, public, "", False)
    if query["event"] != "request" or query["messages"] != expected or answer["event"] != "answer":
        raise ValueError("first prompt or response does not match this task")
    return answer


def improve(model, request, base, visible, public, initial, log, *, ask=reason, verify=tasks.verify):
    remaining = tasks.SECONDS - initial["seconds"]
    deadline = time.monotonic() + remaining
    current = base
    answer, review = initial, False
    for turn in range(TRIES + 1):
        log(dict(event="answer", reused=not turn, **{k: answer[k] for k in
                                                    ("reply", "input_tokens", "output_tokens", "reason")}))
        if time.monotonic() >= deadline:
            return current, "timeout"
        if review and answer["reason"] != "length" and answer["reply"].strip() == "ACCEPT":
            return current, "verified"
        try:
            if answer["reason"] == "length":
                raise ValueError("the last reply hit the output limit")
            current = parse(current, answer["reply"])
        except ValueError as exc:
            detail = "Invalid module submission. " + str(exc)
            log(dict(event="format", detail=detail))
        else:
            left = deadline - time.monotonic()
            if left <= 0:
                return current, "timeout"
            ok, detail = verify(current, visible, timeout=min(left, 20))
            log(dict(event="check", passed=ok, detail=detail))
            if time.monotonic() >= deadline:
                return current, "timeout"
            review = ok and current != base and not public and not turn
            if ok and current != base and not review:
                return current, "verified"
            if ok and current == base:
                detail = "The request remains unimplemented. You restored the initial package."
        if turn == TRIES:
            break
        messages = prompt(current, request, public, detail, review)
        log(dict(event="request", messages=messages, turn=turn + 1))
        left = deadline - time.monotonic()
        if left <= 0:
            return current, "timeout"
        try:
            answer = ask(model, messages, left)
        except TimeoutError:
            return current, "timeout"
        except (OSError, RuntimeError, KeyError, ValueError, http.client.HTTPException) as exc:
            log(dict(event="error", detail=str(exc)))
            return current, "model_error"
    return current, "exhausted"


def attempt(source, dest, task, mode, tag, fallback, digest):
    name = task["name"]
    public = tasks.example(name) if mode == "example" else ""
    tests = tasks.regressions(name)
    if public:
        tests["tests/test_contract.py"] = public
    initial = first(source, task["message"], tasks.BASE, public)
    dest.mkdir(mode=0o700)
    if tasks.local_id(fallback) != digest:
        raise RuntimeError("local model changed")
    started = time.monotonic()
    records = []
    with (dest / "events.jsonl").open("x") as output:
        def log(row):
            records.append(row)
            print(json.dumps(row), file=output, flush=True)

        candidate, status = improve(fallback, task["message"], tasks.BASE, tests, public, initial, log)
        log(dict(event="terminal", terminal=status))
    elapsed = round(time.monotonic() - started, 3)
    (dest / "candidate.json").write_text(json.dumps(candidate))
    grades = tasks.grade(candidate, task)
    answers = [r for r in records if r["event"] == "answer"]
    counts = {key: sum(r[key] for r in answers) for key in ("input_tokens", "output_tokens")}
    passed = status == "verified" and candidate != tasks.BASE and all(grades.values())
    row = dict(task=name, mode=mode, model=tag, fallback=fallback, fallback_id=digest,
               terminal=status, changed=candidate != tasks.BASE, passed=passed, **grades, **counts,
               calls=len(answers), reused_seconds=initial["seconds"], elapsed_seconds=elapsed)
    (dest / "score.json").write_text(json.dumps(row, indent=2) + "\n")
    return row


def evaluate_single(item, base, regression, task):
    """Grade the first complete submission. Never choose among candidates using hidden results."""
    if item["event"] != "answer" or item["reason"] == "length" or item["seconds"] >= tasks.SECONDS:
        return dict(parsed=False, recovered=False, passed=False)
    try:
        source = compact.apply(base, item["reply"])
        recovered = False
    except ValueError:
        try:
            source = parse(base, item["reply"])
        except ValueError:
            return dict(parsed=False, recovered=False, passed=False)
        recovered = True
    checks = dict(regressions=tasks.check(source, regression),
                  held_out=tasks.check(source, {task["hidden"]: task["tests"]}))
    if task["name"] in tasks.EXAMPLES:
        checks["example"] = tasks.check(source, {"tests/test_contract.py": tasks.example(task["name"])})
    return dict(parsed=True, recovered=recovered, passed=all(checks.values()), **checks)


def single_holdout(folder, model, digest):
    """One local reply per holdout task using the original compact prompt and improved module reader."""
    for index, (task, mode, tag, base, regression) in enumerate(compact.workload("holdout", model), 1):
        if tasks.local_id(tag) != digest:
            raise RuntimeError("local model changed")
        path = folder / f"{index:02d}-{task['name']}"
        path.mkdir(mode=0o700)
        messages = compact.messages(task["message"], base, "", "", False)
        start = time.monotonic()
        with (path / "events.jsonl").open("x") as stream:
            print(json.dumps(dict(event="request", messages=messages)), file=stream, flush=True)
            try:
                outcome = dict(event="answer", **compact.generate(tag, messages, tasks.SECONDS))
            except (OSError, RuntimeError, KeyError, ValueError, http.client.HTTPException) as exc:
                outcome = dict(event="timeout" if isinstance(exc, TimeoutError) else "model_error")
            outcome["seconds"] = round(time.monotonic() - start, 3)
            print(json.dumps(outcome), file=stream)
        row = dict(task=task["name"], mode=mode, model=tag, local_id=digest,
                   **single_score(outcome, base, regression, task))
        (path / "score.json").write_text(json.dumps(row, indent=2) + "\n")
        print(json.dumps(row), flush=True)


def single_score(item, base, regression, task):
    score = evaluate_single(item, base, regression, task)
    elapsed = item.get("seconds", 0)
    if item["event"] != "answer":
        status = "timeout" if item["event"] == "timeout" else "model_error"
    elif elapsed >= tasks.SECONDS:
        status = "timeout"
    elif score["parsed"]:
        status = "verified" if score["regressions"] else "failed"
    else:
        status = "format"
    return dict(**score, terminal=status, elapsed_seconds=elapsed, calls=int(item["event"] == "answer"),
                input_tokens=item.get("input_tokens", 0), output_tokens=item.get("output_tokens", 0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--six", type=Path, help="Repair the first replies from this six-run trace folder")
    group.add_argument("--single-holdout", action="store_true", help="Use one fresh local reply per holdout task")
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--allow-local-eval", action="store_true")
    args = parser.parse_args()
    if tasks.models.local_off() and not args.allow_local_eval:
        parser.error("local models are off. Explicit --allow-local-eval consent is required.")
    if args.single_holdout:
        digest = tasks.local_id(args.model)
        os.umask(0o077)
        args.evidence.mkdir(mode=0o700, parents=True)
        return single_holdout(args.evidence, args.model, digest)
    plan = json.loads((args.six / "plan.json").read_text())
    jobs = compact.matrix("six", None)
    old = json.loads(Path(tasks.__file__).with_name("smith_tasks.json").read_text())
    if (plan["cases"] != [list(job) for job in jobs] or
            any(plan["ids"][r["model"]] != r["local_id"] for r in old["pilot_runs"] + old["runs"])):
        parser.error("source runs must match the original six")
    digest = tasks.local_id(args.model)
    os.umask(0o077)
    args.evidence.mkdir(mode=0o700, parents=True)
    for index, (name, mode, tag) in enumerate(jobs, 1):
        folder = f"{index:02d}-{name}"
        row = attempt(args.six / folder, args.evidence / folder, tasks.cases()[name], mode, tag, args.model, digest)
        print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
