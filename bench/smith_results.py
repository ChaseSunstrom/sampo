"""Rebuild compact scores from local traces, regrade the selected files and emit aggregate numbers only."""
from collections import Counter
import argparse
import hashlib
from itertools import permutations
import json
import math
from pathlib import Path
import re

import smith_compact as worker
import smith_holdout as holdout
import smith_tasks as tasks


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    return json.loads(path.read_text())


def replay(folder, model, digest, task, mode, base, regression):
    """Use recorded replies only. Recreate each prompt and independently run the tests again."""
    recorded = read(folder / "score.json")
    events = [json.loads(s) for s in (folder / "events.jsonl").read_text().splitlines()]
    require(events and events[-1]["event"] == "terminal", "incomplete attempt")
    elapsed = recorded["elapsed_seconds"]
    times = [event["seconds"] for event in events] + [elapsed]
    require(all(type(t) in (int, float) and math.isfinite(t) and t >= 0 for t in times)
            and times == sorted(times), "invalid event times")
    answers = [e for e in events if e["event"] == "answer"]
    require(len(answers) <= worker.MAX_CALLS, "too many replies")
    pending = iter(answers)
    actual = []
    public = tasks.example(task["name"]) if mode == "example" else ""
    visible = {**regression, **({"tests/test_contract.py": public} if public else {})}

    def ask(_model, _prompt, _left):
        reply = next(pending, None)
        if reply is None:
            if events[-1]["terminal"] == "timeout":
                raise TimeoutError()
            raise RuntimeError("incomplete reply")
        return {k: reply[k] for k in ("reply", "reason", "input_tokens", "output_tokens")}

    # A new unittest invocation includes a different elapsed time. Replay the original
    # failure text only after independently checking the outcome on the same files.
    checks = iter(e for e in events if e["event"] == "check")

    def verify(source, tests, timeout):
        original = next(checks, None)
        ok, _ = tasks.verify(source, tests, timeout)
        require(original is not None and ok is original["passed"], "different test outcome")
        return ok, original["detail"]

    source, status = worker.solve(model, task["message"], base, visible, public, actual.append, ask=ask, verify=verify)
    require(status == events[-1]["terminal"] == recorded["terminal"], "inconsistent finish")
    require(source == read(folder / "candidate.json"), "candidate changed")
    require([r["event"] for r in actual] == [r["event"] for r in events[:-1]], "event sequence changed")
    for a, b in zip(actual, events):
        if a["event"] == "request":
            require(a["messages"] == b["messages"], "request mismatch")
        if a["event"] == "check":
            require(a["passed"] == b["passed"], "visible check changed")
    suites = dict(regressions=regression, held_out={task["hidden"]: task["tests"]})
    if task["name"] in tasks.EXAMPLES:
        suites["example"] = {"tests/test_contract.py": tasks.example(task["name"])}
    checks = {k: tasks.check(source, tests) for k, tests in suites.items()}
    require(all(read(folder / "grade.json")[k][0] is ok for k, ok in checks.items()), "independent grade changed")
    passed = status == "verified" and source != base and all(checks.values())
    for row in answers:
        for k in ("input_tokens", "output_tokens"):
            require(type(row[k]) is int and row[k] >= 0, "invalid token count")
    counts = Counter(e["event"] for e in actual)
    result = dict(task=task["name"], mode=mode, model=model, local_id=digest, terminal=status,
                  changed=source != base, **checks, passed=passed, calls=len(answers),
                  input_tokens=sum(r["input_tokens"] for r in answers),
                  output_tokens=sum(r["output_tokens"] for r in answers),
                  checks=counts["check"], format_errors=counts["format"], elapsed_seconds=elapsed)
    require(result == recorded, "score differs from trace")
    return result


def summary(rows):
    require(bool(rows), "empty cohort")
    totals = {k: sum(r[k] for r in rows) for k in ("calls", "input_tokens", "output_tokens")}
    wins = sum(r["passed"] for r in rows)
    tokens = totals["input_tokens"] + totals["output_tokens"]
    unmetered = sum(r["terminal"] in ("timeout", "model_error") for r in rows)
    visible_only = sum(r["terminal"] in ("verified", "closed") and not r["passed"] for r in rows)
    return dict(attempts=len(rows), passed=wins, **totals, tokens=tokens, possibly_unmetered=unmetered,
                visible_only=visible_only, tokens_per_pass=round(tokens / wins) if wins and not unmetered else None,
                seconds=round(sum(r["elapsed_seconds"] for r in rows), 2)
                if all("elapsed_seconds" in r for r in rows) else None)


def first_reply_audit(folder, base, regression, task):
    """Score exactly the first reply without another generation or any hidden-test feedback."""
    import smith_repair as repair
    with (folder / "events.jsonl").open() as stream:
        next(stream)
        item = json.loads(next(stream))
    if item["event"] == "terminal" and item["terminal"] == "timeout":
        item = dict(event="timeout", seconds=item["seconds"])
    return repair.single_score(item, base, regression, task)


def batch(root, suite, model):
    config = read(root / "plan.json")
    jobs = worker.matrix(suite, model)
    require(config["cases"] == [list(case) for case in jobs], "unexpected task or order")
    require(config["runner"] == hashlib.sha256(Path(worker.__file__).read_bytes()).hexdigest(), "runner changed")
    require(config["suite"] == suite and config["calls"] == worker.MAX_CALLS
            and config["max_output"] == worker.MAX_OUTPUT and config["seed"] == worker.SEED
            and config["seconds"] == tasks.SECONDS and config["context"] == 32768
            and config["temperature"] == 0 and config["think"] is False, "configuration mismatch")
    lookup = {r["name"]: r for r in tasks.queue_suite.TASKS}
    rows, initial = [], []
    for index, (name, mode, tag) in enumerate(jobs, 1):
        digest = config["ids"][tag]
        require(re.fullmatch("[0-9a-f]{12}", digest), "invalid model ID")
        task = lookup[name]
        base, tests = holdout.fixtures(task) if suite == "holdout" else (tasks.BASE, tasks.regressions(name))
        folder = root / f"{index:02d}-{name}"
        rows.append(replay(folder, tag, digest, task, mode, base, tests))
        initial.append(first_reply_audit(folder, base, tests, task))
    return dict(summary=summary(rows), attempts=rows, first_reply_audit=initial,
                first_reply_summary=summary(initial))


def repairs(root, six, model):
    """Replay second-stage edits. Count the reused first call and its time once per attempt."""
    import smith_repair as repair
    rows, reused = [], 0
    for index, (name, mode, tag) in enumerate(worker.matrix("six", None), 1):
        folder = root / f"{index:02d}-{name}"
        task = tasks.cases()[name]
        public = tasks.example(name) if mode == "example" else ""
        initial = repair.first(six / folder.name, task["message"], tasks.BASE, public)
        reused += initial["input_tokens"] + initial["output_tokens"]
        visible = tasks.regressions(name)
        if public:
            visible["tests/test_contract.py"] = public
        events = [json.loads(line) for line in (folder / "events.jsonl").read_text().splitlines()]
        answers = [r for r in events if r["event"] == "answer"]
        pending = iter(answers[1:])
        original = iter(e for e in events if e["event"] == "check")
        replayed = []

        def ask(_model, _prompt, _time):
            reply = next(pending, None)
            if reply is None:
                if events[-1]["terminal"] == "timeout":
                    raise TimeoutError()
                raise RuntimeError("unavailable")
            return reply

        def verify(source, tests, timeout):
            recorded = next(original)
            ok, _ = tasks.verify(source, tests, timeout)
            require(ok is recorded["passed"], "repair outcome changed")
            return ok, recorded["detail"]

        candidate, terminal = repair.improve(model, task["message"], tasks.BASE, visible, public,
                                             initial, replayed.append, ask=ask, verify=verify)
        require(candidate == read(folder / "candidate.json"), "repair candidate changed")
        require(len(replayed) == len(events) - 1 and events[-1] == dict(event="terminal", terminal=terminal),
                "repair trace incomplete")
        for actual, recorded in zip(replayed, events):
            require(actual == recorded or actual["event"] == recorded["event"] == "error", "repair prompt changed")
        scores = tasks.grade(candidate, task)
        saved = read(folder / "score.json")
        require(re.fullmatch("[0-9a-f]{12}", saved["fallback_id"]), "invalid fallback digest")
        require(type(saved["elapsed_seconds"]) in (int, float) and math.isfinite(saved["elapsed_seconds"])
                and saved["elapsed_seconds"] >= 0, "invalid repair duration")
        counts = {}
        for k in ("input_tokens", "output_tokens"):
            require(all(type(r[k]) is int and r[k] >= 0 for r in answers), "invalid count")
            counts[k] = sum(r[k] for r in answers)
        row = dict(task=name, mode=mode, model=tag, fallback=model, fallback_id=saved["fallback_id"],
                   terminal=terminal, changed=candidate != tasks.BASE,
                   passed=terminal == "verified" and candidate != tasks.BASE and all(scores.values()),
                   **scores, **counts, calls=len(answers), reused_seconds=initial["seconds"],
                   elapsed_seconds=saved["elapsed_seconds"])
        require(row == saved, "repair grade does not match replay")
        rows.append(row)
    require(len({r["fallback_id"] for r in rows}) == 1, "repair model changed")
    totals = summary(rows)
    totals["seconds_including_reused"] = round(sum(r["elapsed_seconds"] + r["reused_seconds"] for r in rows), 2)
    totals["new_tokens"] = totals["tokens"] - reused
    return dict(summary=totals, attempts=rows)


def single_batch(root, model):
    """Independently validate the one-call run, including the exact original prompt."""
    import smith_repair as repair
    rows = []
    lookup = {r["name"]: r for r in tasks.queue_suite.TASKS}
    for index, name in enumerate(holdout.NAMES, 1):
        folder = root / f"{index:02d}-{name}"
        task = lookup[name]
        base, regression = holdout.fixtures(task)
        query, item = [json.loads(line) for line in (folder / "events.jsonl").read_text().splitlines()]
        require(query == dict(event="request", messages=worker.messages(task["message"], base, "", "", False)),
                "unexpected one-call prompt")
        recorded = read(folder / "score.json")
        digest = recorded["local_id"]
        require(re.fullmatch("[0-9a-f]{12}", digest), "bad model digest")
        require(type(item["seconds"]) in (float, int) and math.isfinite(item["seconds"]) and item["seconds"] >= 0,
                "invalid duration")
        score = repair.single_score(item, base, regression, task)
        require(all(type(score[k]) is int and score[k] >= 0 for k in ("input_tokens", "output_tokens")),
                "invalid usage")
        row = dict(task=name, mode="request", model=model, local_id=digest, **score)
        require(row == recorded, "one-call grade changed")
        rows.append(row)
    require(len({r["local_id"] for r in rows}) == 1, "model changed during evaluation")
    return dict(summary=summary(rows), attempts=rows)


def fallback_replay(primary, backup):
    """Simulate one fallback from identical holdout prompts. Only visible results decide when to stop."""
    rows = []
    for first, second in zip(primary, backup, strict=True):
        retry = not (first["parsed"] and first["regressions"])
        selected = second if retry else first
        paid = [first, second] if retry else [first]
        totals = {k: sum(r[k] for r in paid) for k in ("calls", "input_tokens", "output_tokens", "elapsed_seconds")}
        # This is a token comparison. Do not count a slow or unmetered pair as a success.
        unknown = any(r["terminal"] in ("timeout", "model_error") for r in paid)
        late = totals["elapsed_seconds"] >= tasks.SECONDS
        rows.append(dict(passed=selected["passed"] and not (late or unknown),
                         terminal="timeout" if late or unknown else selected["terminal"], **totals))
    return summary(rows)


def fallback_pairs(report):
    """Report every ordered pair, including the ones that add cost without improving coverage."""
    trials = {}
    for key in ("qwen", "mimo", "single"):
        data = report[key]
        attempts = data["attempts"]
        require([r["task"] for r in attempts] == list(holdout.NAMES) and
                all(r["mode"] == "request" for r in attempts), "unpaired holdout tasks")
        model, = {r["model"] for r in attempts}
        trials[model] = data.get("first_reply_audit", attempts)
        require(len(trials[model]) == len(holdout.NAMES), "incomplete first responses")
    return [dict(first=a, fallback=b, **fallback_replay(trials[a], trials[b]))
            for a, b in permutations(trials, 2)]


def build(six, qwen, mimo, repair=None, single=None):
    prior = read(Path(tasks.__file__).with_name("smith_tasks.json"))
    old = prior["pilot_runs"] + prior["runs"]
    result = dict(baseline=summary(old), six=batch(six, "six", None))
    ids = {r["model"]: r["local_id"] for r in old}
    for row, reference in zip(result["six"]["attempts"], old):
        require(all(row[k] == reference[k] for k in ("model", "local_id", "task", "mode")), "unpaired attempt")
    for key, path, name in [("qwen", qwen, "qwen3.5-4b-32k:latest"), ("mimo", mimo, "mimo-v2.6:9b")]:
        result[key] = batch(path, "holdout", name)
        require(all(r["local_id"] == ids[name] for r in result[key]["attempts"]), "holdout model changed")
    if single is not None:
        result["single"] = single_batch(single, "qwen3.5:9b")
        result["fallback_pairs"] = fallback_pairs(result)
    if repair is not None:
        result["repair"] = repairs(repair, six, "qwen3.5:9b")
    if single is not None and repair is not None:
        require(result["single"]["attempts"][0]["local_id"] == result["repair"]["attempts"][0]["fallback_id"],
                "different repair and one-call model weights")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("six", "qwen", "mimo"):
        parser.add_argument("--" + arg, type=Path, required=True)
    parser.add_argument("--repair", type=Path)
    parser.add_argument("--single", type=Path)
    print(json.dumps(build(**vars(parser.parse_args())), indent=2))
