"""Replay one optional fallback after public checks on the eight Ledger requests.

Only run on trusted private evidence. Model work and model switching are not performed here.
Published first-call counts are checked against independent, previously audited reports.
"""
import argparse
import hashlib
import json
from pathlib import Path

import smith_patch as patch
import smith_probes as probes
import smith_sample as sample
import smith_tasks as tasks
from smith_results import read, require, summary


def select(first, second):
    """Stop on a public pass, including one that would fail the hidden suite."""
    require(first["task"] == second["task"], "different tasks")
    picked = first if first["public"] else second
    charged = [first] if picked is first else [first, second]
    return dict(task=first["task"], calls=len(charged),
                selected=len(charged) if picked["public"] else 0,
                terminal="verified" if picked["public"] else "abstain",
                input_tokens=sum(r["input_tokens"] for r in charged),
                output_tokens=sum(r["output_tokens"] for r in charged),
                passed=picked["public"] and picked["passed"])


def compare(rows):
    results = {}
    for backup in ("mimo", "qwen", "single"):
        for a, b in (("original", backup), (backup, "original")):
            scores = [select(x, y) for x, y in zip(rows[a], rows[b], strict=True)]
            results[f"{a}_{b}"] = dict(summary=summary(scores), attempts=scores)
    return results


def measure(root, task, i, recorded, reader, mode="request"):
    base, tests, messages = sample.inputs(task, mode)
    if mode == "example":
        tests["tests/test_contract.py"] = tasks.example(task["name"])
    folder = root / f"{i:02d}-{task['name']}"
    with (folder / "events.jsonl").open() as log:
        query, item = json.loads(next(log)), json.loads(next(log))
    require(query["event"] == "request" and query["messages"] == messages, "different request")
    require(item["event"] == "answer" and recorded["calls"] == 1, "missing metered first reply")
    require(0 <= item.get("seconds", read(folder / "score.json")["elapsed_seconds"]) < tasks.SECONDS, "late reply")
    usage = {k: item[k] for k in ("input_tokens", "output_tokens")}
    require(all(type(n) is int and n >= 0 and n == recorded[k] for k, n in usage.items()), "usage changed")
    row = dict(task=task["name"], visible=False, public=False, held_out=None, passed=False, **usage)
    if item["reason"] == "length":
        return row
    try:
        source = reader(base, item["reply"])
    except ValueError:
        return row
    require(set(source) >= set(base) and source != base, "incomplete source")
    for path in source:
        require(path.startswith("ledger/") and path.count("/") == 1 and path.endswith(".py"), "unexpected path")
    row["visible"] = tasks.check(source, tests)
    extra = probes.checks(task["name"])
    row["public"] = row["visible"] and (not extra or tasks.check(source, extra))
    if row["visible"]:
        # Audit rejected candidates too, after the public decision. A probe can reject a correct change.
        row["held_out"] = tasks.check(source, {task["hidden"]: task["tests"]})
        row["passed"] = row["public"] and row["held_out"]
    return row


def audit(args, original):
    lookup = {t["name"]: t for t in tasks.queue_suite.TASKS}
    compact = read(Path(__file__).with_name("smith_compact_results.json"))
    rows = {}
    for key in ("original", "mimo", "qwen", "single"):
        if key == "original":
            offset, recorded, reader = 7, original["eight"]["first_reply_audit"], args.reader
        else:
            offset, reader = 1, probes.large.repair.parse
            recorded = compact[key].get("first_reply_audit", compact[key]["attempts"])
        rows[key] = [measure(getattr(args, key), lookup[name], i, expected, reader)
                     for i, (name, expected) in enumerate(zip(probes.large.extra.NAMES, recorded, strict=True), offset)]
    six = [measure(args.original, lookup[row["task"]], i, record, args.reader, row["mode"])
           for i, (row, record) in enumerate(zip(original["six"]["attempts"],
                                                original["six"]["first_reply_audit"], strict=True), 1)]
    result = dict(reader_sha256=args.digest, candidates=rows, orders=compare(rows), six=six)
    if args.fresh:
        cfg = read(args.fresh / "plan.json")
        require(cfg == sample.settings(original["local_id"]), "second draw configuration changed")
        fresh = [measure(args.fresh, lookup[name], i, read(args.fresh / f"{i:02d}-{name}" / "score.json"),
                         args.reader, mode) for i, (name, mode) in enumerate(cfg["cases"], 1)]
        result["fresh"] = fresh
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("original", "mimo", "qwen", "single"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--fresh", type=Path, help="also recheck the independently sampled replies")
    parser.add_argument("--native", action="store_true", help="use the experimental smith_native module on PYTHONPATH")
    args = parser.parse_args()
    if args.native:
        import smith_native as reader
        args.reader = reader.read_patch
    else:
        reader = patch
        args.reader = lambda base, reply: patch.decode(base, reply)[0]
    args.digest = hashlib.sha256(Path(reader.__file__).read_bytes()).hexdigest()
    original = patch.audit(args.original, sample.MODEL)
    print(json.dumps(audit(args, original), indent=2))


if __name__ == "__main__":
    main()
