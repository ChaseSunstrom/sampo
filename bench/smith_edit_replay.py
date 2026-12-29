"""Audit saved Smith action failures and independently grade recorded Ledger first replies.

No inference. The second audit runs model-written Python in the same Linux sandbox as smith_tasks.
Use a disposable development machine. Only counts are emitted, never saved prompts or file contents.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import tempfile

import smith_large as large
import smith_sample as sample
import smith_tasks as tasks
from smith_results import read, require
from sampo import smith

LOCAL = {"kind": "openai", "base_url": "http://127.0.0.1:11434"}


def runner(folder):
    """Use the production reader and validation, without a model, journal or live project."""
    run = smith.Run.__new__(smith.Run)
    run.root = str(Path(folder).resolve())
    run.read_only = run.only_done = False

    def unexpected(*args, **kwargs):
        raise AssertionError("a rejected action must not reach a file operation")

    run.touch = run.edit = run.write = run.fm = run.guard = unexpected
    return run


def action_counts(paths):
    """The Smith traces saved a bounded target and action key, not complete tool arguments."""
    counts = Counter(traces=len(paths))
    with tempfile.TemporaryDirectory() as folder:
        run = runner(folder)
        for path in paths:
            for line in path.read_text().splitlines():
                event = json.loads(line)
                name = event.get("action")
                if event["event"] != "action" or name not in ("edit", "write"):
                    continue
                counts[name] += 1
                if event["result"] == "ok":
                    continue
                counts["failed"] += 1
                if name == "edit" and "old text not found" in event["detail"]:
                    counts["missing_anchor"] += 1
                    continue
                require(name == "write" and event["detail"].startswith(
                    "error: write needs content as str (you sent: file)"), "unclassified failure")
                target = event["target"]
                args = smith.canon_args(name, {"file": target})
                if len(target) == 200:
                    counts["bounded_targets"] += 1
                else:
                    require(run.repeat_key(name, args) == event["key"], "action key mismatch")
                    counts["matched_keys"] += 1
                result, done = run.act(name, args)
                multiline = "\n" in target
                expected = "file must be a single path" if multiline else "write needs content"
                require(not done and expected in result and run.target(name, args) is None, "unexpected write")
                counts["missing_content"] += 1
                counts["multiline_targets"] += int(multiline)
    return dict(counts)


def proposal(base, reply):
    """Read the proposal as Smith would, then materialize its one allowed module in memory only."""
    if smith._cut_action(reply):
        return "cut", None
    require(not smith._edits(reply), "first reply already contains a JSON edit")
    with tempfile.TemporaryDirectory() as folder:
        tasks.smithbench._write(folder, base)
        prepared = smith.patch_reply(runner(folder), reply, LOCAL, smith.TOOLS)
    edits = smith._edits(prepared)
    if not edits:
        return "refused", None
    [(name, args)] = edits
    path = args["file"]
    require(args.get("_patch") and re.fullmatch(r"ledger/[a-z_]+\.py", path), "unexpected target")
    old = base.get(path)
    if name == "write":
        require(old is None, "write would overwrite a file")
        updated = args["content"]
    else:
        require(old == args["old"], "stale edit")
        updated = args["new"]
    if smith.elided(updated, old or ""):
        return "refused", None
    return "parsed", {**base, path: updated}


def worker_counts(root, condition):
    """Replay only the first response to each frozen prompt. No retry or selection on test scores."""
    folder = root / condition
    config = read(folder / "plan.json")
    expected = (large.plan(sample.MODEL, config["local_id"]) if condition == "oss"
                else sample.settings(config["local_id"]))
    require(config == expected, "worker plan changed")
    lookup = {t["name"]: t for t in tasks.queue_suite.TASKS}
    groups = {k: Counter(parsed=0, refused=0, cut=0, visible=0, passed=0) for k in ("six", "eight")}
    outcomes = []
    for index, (name, mode) in enumerate(config["cases"], 1):
        task = lookup[name]
        base, tests, messages = sample.inputs(task, mode)
        with (folder / f"{index:02d}-{name}" / "events.jsonl").open() as stream:
            query, item = json.loads(next(stream)), json.loads(next(stream))
        require(query == dict(event="request", messages=messages) and item["event"] == "answer"
                and item["reason"] in ("stop", "length"), "missing or different first answer")
        status, source = proposal(base, dict(text=item["reply"], tool_calls=[], stop=item["reason"]))
        counts = groups["six" if index <= 6 else "eight"]
        counts["attempts"] += 1
        counts[status] += 1
        if source is not None:
            checks = large.grade(task, tests, source, base, "verified")
            visible = checks["regressions"] and (mode != "example" or checks["example"])
            counts["visible"] += int(visible)
            counts["passed"] += int(checks["passed"])
            status = "passed" if checks["passed"] else "visible_only" if visible else "failed"
        sections = sum(line.startswith("@@ file ") for line in item["reply"].splitlines())
        outcomes.append(dict(task=name, mode=mode, file_sections=sections, result=status))
    return dict(**groups, attempts=outcomes, temperature=config["temperature"])


def audit(root):
    paths, batches = [], {}
    for group, count in (("original", 3), ("control", 3), ("planner", 6)):
        found = sorted((root / group).glob("**/events"))
        require(len(found) == count, "different Smith trace set")
        paths.extend(found)
        batches[group] = action_counts(found)
    return dict(smith=action_counts(paths), batches=batches,
                first_replies={s: worker_counts(root, s) for s in ("oss", "resample")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", required=True, type=Path)
    print(json.dumps(audit(parser.parse_args().evidence), indent=2, sort_keys=True))
