"""One fresh GPT-OSS draw with the patch reader. Replay both temperatures without another model call."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import time

import smith_large as large
import smith_patch as patch
import smith_tasks as tasks
from smith_results import read, require, summary

MODEL = "gpt-oss:20b"


def settings(digest):
    cfg = large.plan(MODEL, digest)
    for path in (Path(__file__), Path(patch.__file__)):
        cfg["files"][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return dict(cfg, temperature=0.35, calls=1)


def pair(a, b):
    """Charge both calls. A passing public check on the first reply always wins the tie."""
    selected = a if a["terminal"] == "verified" else b
    usage = {k: a[k] + b[k] for k in ("calls", "input_tokens", "output_tokens")}
    unmetered = any(x["terminal"] in ("timeout", "model_error") for x in (a, b))
    return dict(**usage, selected=1 if selected is a else 2, unmetered=unmetered,
                terminal=selected["terminal"], passed=selected["passed"])


def pair_summary(rows):
    result = summary(rows)
    omitted = sum(row["unmetered"] for row in rows)
    if omitted:
        result.update(possibly_unmetered=omitted, tokens_per_pass=None)
    return result


def inputs(task, mode):
    base, tests = (large.extra.fixtures(task) if task["name"] in large.extra.NAMES
                   else (tasks.BASE, tasks.regressions(task["name"])))
    public = tasks.example(task["name"]) if mode == "example" else ""
    return base, tests, large.compact.messages(task["message"], base, public, "", False)


def generate(folder, config, messages):
    folder.mkdir(mode=0o700)
    start = time.monotonic()
    with (folder / "events.jsonl").open("x") as stream:
        print(json.dumps(dict(event="request", messages=messages)), file=stream, flush=True)
        try:
            item = dict(event="answer", **large.generate(config, messages, tasks.SECONDS))
        except (OSError, RuntimeError, KeyError, ValueError, http.client.HTTPException) as exc:
            item = dict(event="timeout" if isinstance(exc, TimeoutError) else "model_error", error=str(exc))
        item["seconds"] = round(time.monotonic() - start, 3)
        print(json.dumps(item), file=stream)
    return item


def score(item, task, base, tests, mode):
    if item["event"] != "answer" or item["seconds"] >= tasks.SECONDS:
        return dict(calls=int(item["event"] == "answer"), input_tokens=item.get("input_tokens", 0),
                    output_tokens=item.get("output_tokens", 0), passed=False, patch=False,
                    terminal="model_error" if item["event"] == "model_error" else "timeout")
    return patch.first(item, task, base, tests, mode, True)


def run(root, cfg, previous=None, before=None):
    """A fresh run never reads the original answers. Only --compare opens the two private folders."""
    if previous:
        require(read(previous / "plan.json") == large.plan(MODEL, cfg["local_id"]), "original run changed")
    lookup = {t["name"]: t for t in tasks.queue_suite.TASKS}
    rows, pairs = [], []
    for i, (name, mode) in enumerate(cfg["cases"], 1):
        task = lookup[name]
        base, tests, messages = inputs(task, mode)
        folder = root / f"{i:02d}-{name}"
        if previous:
            query, item = map(json.loads, (folder / "events.jsonl").read_text().splitlines())
            require(query == dict(event="request", messages=messages), "prompt changed")
        else:
            if before:
                before(i, cfg)
            item = generate(folder, cfg, messages)
        row = dict(task=name, mode=mode, elapsed_seconds=item["seconds"], **score(item, task, base, tests, mode))
        rows.append(row)
        if previous:
            require(read(folder / "score.json") == row, "fresh answer grade changed")
            original = previous / folder.name
            with (original / "events.jsonl").open() as trace:
                require(json.loads(next(trace)) == query, "different original prompt")
                first = json.loads(next(trace))
            require(first["event"] == "answer" and read(original / "score.json")["elapsed_seconds"] < tasks.SECONDS,
                    "missing first answer or duration")
            initial = patch.first(first, task, base, tests, mode, True)
            pairs.append(pair(initial, row))
        else:
            (folder / "score.json").write_text(json.dumps(row, indent=2))
            print(json.dumps(row), flush=True)
    if previous:
        return {key: dict(summary=summary(rows[s]), attempts=rows[s],
                          pair_summary=pair_summary(pairs[s]), pairs=pairs[s])
                for key, s in (("six", slice(6)), ("eight", slice(6, None)))}


def main(before=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--compare", type=Path, help="Regrade locally and compare with a smith_large trace")
    parser.add_argument("--allow-local-eval", action="store_true")
    args = parser.parse_args()
    root = args.evidence
    if args.compare:
        cfg = read(root / "plan.json")
        require(cfg == settings(cfg["local_id"]), "sampling plan changed")
        print(json.dumps(run(root, cfg, args.compare), indent=2))
        return
    if tasks.models.local_off() and not args.allow_local_eval:
        parser.error("local models are off. Explicit --allow-local-eval consent is required.")
    cfg = settings(tasks.local_id(MODEL))
    os.umask(0o077)
    root.mkdir(mode=0o700, parents=True)
    (root / "plan.json").write_text(json.dumps(cfg, indent=2))
    run(root, cfg, before=before)


if __name__ == "__main__":
    main()
