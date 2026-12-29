"""Audit recorded Ledger first replies. Accept only exact, unambiguous patch hunks in memory.

The decision to read a patch uses only its syntax and original source. Neither visible nor hidden
scores are used to select an answer. The normal multi-turn results stay unchanged.
"""
import argparse
import json
from pathlib import Path

import smith_compact as compact
import smith_large as large
import smith_tasks as tasks
from smith_results import read, require, summary


def apply_hunks(original, body):
    """Match context and deletions on whole lines against the unmodified original exactly once."""
    lines = body.splitlines()
    if lines[:1] == ["@@"]:
        lines = lines[1:]
    if original is None:
        require(lines and all(line.startswith("+") for line in lines), "new module must consist of additions")
        return "\n".join(line[1:] for line in lines) + "\n"
    source = original.splitlines()
    result, cursor = [], 0
    before, after = [], []
    for line in lines + ["@@"]:
        if line == "@@":
            require(any(s.strip() for s in before), "no anchor for hunk")
            where = [i for i, item in enumerate(source)
                     if item == before[0] and source[i:i + len(before)] == before]
            require(len(where) == 1 and where[0] >= cursor, "ambiguous, overlapping or stale hunk")
            result.extend(source[cursor:where[0]])
            result.extend(after)
            cursor = where[0] + len(before)
            before, after = [], []
        else:
            require(line and line[0] in " +-", "every hunk line needs an explicit prefix")
            if line[0] != "+":
                before.append(line[1:])
            if line[0] != "-":
                after.append(line[1:])
    return "\n".join(result + source[cursor:]) + ("\n" if original.endswith("\n") else "")


def decode(base, reply):
    """Return (source, is_patch). The compact reader enforces path, size and duplicate checks."""
    text = reply.replace("\r\n", "\n").strip()
    blocks = list(compact.FORMAT.finditer(text))
    if not any(line == "@@" or line.startswith(("+", "-")) for b in blocks for line in b[2].splitlines()):
        return large.repair.parse(base, text), False
    # Validate the original envelope before doing any interpretation of file content.
    compact.apply(base, text)
    files = []
    for block in blocks:
        path, body = block.groups()
        code = apply_hunks(base.get(path), body)
        if not code.endswith("\n"):
            code += "\n"
        files.append(f"@@ file {path}\n{code}@@ end")
    return compact.apply(base, "\n".join(files)), True


def first(item, task, base, tests, mode, patches):
    score = dict(calls=1, input_tokens=item["input_tokens"], output_tokens=item["output_tokens"])
    try:
        require(item["reason"] != "length", "truncated response")
        if patches:
            source, patch = decode(base, item["reply"])
        else:
            source, patch = large.repair.parse(base, item["reply"]), False
    except ValueError:
        return dict(score, patch=False, passed=False, terminal="format")
    checks = large.grade(task, tests, source, base, "verified")
    visible = checks["regressions"] and (mode != "example" or checks["example"])
    return dict(score, **checks, patch=patch, terminal="verified" if visible else "failed")


def audit(root, model):
    config = read(root / "plan.json")
    require(config == large.plan(model, config["local_id"]), "configuration changed")
    scored = large.run(root, config, replay=True)
    lookup = {t["name"]: t for t in tasks.queue_suite.TASKS}
    for key, start in [("six", 1), ("eight", 7)]:
        batch = scored[key]
        initial, patches = [], []
        for i, row in enumerate(batch["attempts"], start):
            task = lookup[row["task"]]
            base, tests = (large.extra.fixtures(task) if key == "eight" else
                           (tasks.BASE, tasks.regressions(row["task"])))
            path = root / f"{i:02d}-{row['task']}" / "events.jsonl"
            with path.open() as stream:
                next(stream)
                item = json.loads(next(stream))
            # A complete attempt under the shared deadline bounds the duration of its first reply.
            require(item["event"] == "answer" and row["elapsed_seconds"] < tasks.SECONDS,
                    "cannot certify a timed first answer")
            initial.append(first(item, task, base, tests, row["mode"], False))
            patches.append(first(item, task, base, tests, row["mode"], True))
        batch.update(first_reply_summary=summary(initial), first_reply_audit=initial,
                     patch_summary=summary(patches), patch_audit=patches)
    return dict(local_id=config["local_id"], think=config["think"], **scored)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--model", choices=list(large.MODELS), required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.evidence, args.model), indent=2))
