"""Run the workspace tool protocol with one automatic initial read. All subsequent calls use the frozen tools.

Only --run --isolated-inference contacts the local model. --one pauses after one new task.
The saved history includes the automatic selection for the original worker to replay.
"""
import argparse
from collections import Counter
import fcntl
import hashlib
import json
import os
from pathlib import Path

import smith_workspace_context as selector
import smith_workspace_tools as tools
from smith_results import read, require
from smith_transfer_run import save

host = tools.host
digest = host.fingerprint
PLAN = Path(__file__).with_name("smith_workspace_paired_plan.json")


def settings():
    return dict(parent=digest(tools.settings()), selector=hashlib.sha256(Path(selector.__file__).read_bytes()).hexdigest(),
                controller=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


def selection(case):
    paths = selector.propose(case)
    windows, errors = host.worker.selections(case["base"], paths)
    require(not errors and len(paths) <= 32 and len(windows) == 2, "invalid automatic read")
    return dict(reply=json.dumps(paths), reason="stop", input_tokens=0, output_tokens=0, automatic=digest(settings()))


def prepare(folder, public):
    require(settings() == read(PLAN), "freeze paired settings first")
    tools.prepare(folder, public)
    for case in tools.load(folder):
        first = host.action(case, [])
        event = dict(kind="select", request=digest(first), response=selection(case))
        require(host.action(case, [event])["kind"] == "code", "automatic read did not reach implementation")
    save(folder / "paired.json", settings())


def load(folder):
    require(settings() == read(PLAN) == read(folder / "paired.json"), "paired protocol mismatch")
    return tools.load(folder)


def attempt(case, path):
    model = tools.Transport(tools.query)

    def ask(request, seconds):
        if request["kind"] == "select":
            return selection(case)
        return model(request, seconds)

    return host.attempt(case, path, ask=ask)


def run(folder, one=False):
    cases = load(folder)
    with (folder / "plan.json").open() as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(not (folder / "seal.json").exists(), "already sealed")
        seals = []
        started = False
        for i, (case, path) in enumerate(zip(cases, host.paths(folder, cases)), 1):
            if not path.exists():
                if one and started:
                    return
                require(host.tasks.local_id(host.MODEL["model"]) == host.MODEL["local_id"], "wrong installed model")
                started = True
            record = attempt(case, path)
            require(record == read(path) and record["name"] == case["name"], "record mismatch")
            seals.append(digest(record))
            print(i, case["language"], record["final"]["terminal"], flush=True)
        save(folder / "seal.json", dict(plan=digest(host.settings()), answers=seals))


def replay(folder):
    """Check the automatic read and re-create each wire request from the original public history."""
    cases = load(folder)
    records = [read(path) for path in host.paths(folder, cases)]
    require(read(folder / "seal.json") == dict(plan=digest(host.settings()), answers=list(map(digest, records))),
            "seal mismatch")
    replies, selections = Counter(), []
    for case, record in zip(cases, records):
        history = record["history"]
        automatic = False
        wires = iter(e["response"]["wire"] for e in history[1:] if e["kind"] in host.OUTPUT and e["response"] is not None)
        transport = tools.Transport(lambda *_, saved=wires: next(saved))
        for i, event in enumerate(history):
            kind, response = event["kind"], event["response"]
            if i == 0:
                require(kind == "select", "missing selection")
                if response is not None:
                    require(response == selection(case), "automatic selection changed")
                    automatic = True
            elif kind in host.OUTPUT:
                require(kind != "select" and automatic, "unexpected selection")
                if response is not None:
                    request = host.action(case, history[:i])
                    require(transport(request, 0) == response, "tool response changed")
        selections.append(automatic)
        replies.update(transport.counts)
    return dict(replies), selections


def export(folder):
    replay(folder)
    host.export(folder)


def report(folder, scores):
    replies, selections = replay(folder)
    result = host.report(folder, scores)
    # The original worker counts every selection as a model call, even when the controller supplied it.
    rows, totals = result["attempts"], result["totals"]
    for row, automatic in zip(rows, selections):
        count = row["stages"].pop("select")
        require(count in (0, 1) and count >= int(automatic), "unexpected selection count")
        row["automatic"] = automatic
        row["calls"] -= count
        row["unmetered"] -= count - int(automatic)
        require(row["calls"] == sum(row["stages"].values()) and 0 <= row["unmetered"] <= row["calls"],
                "invalid call count")
    for key in ("calls", "unmetered", "automatic"):
        totals[key] = sum(row[key] for row in rows)
    require(sum(replies.values()) == totals["calls"] - totals["unmetered"], "missing model replies")
    return dict(result, plan=digest(settings()), replies=replies)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    for name in ("prepare", "run", "export", "report"):
        actions.add_argument("--" + name, type=Path, metavar="DIRECTORY")
    parser.add_argument("--public", type=Path)
    parser.add_argument("--scores", type=Path)
    parser.add_argument("--isolated-inference", action="store_true")
    parser.add_argument("--one", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    if args.prepare and args.public:
        prepare(args.prepare, args.public)
    elif args.run and args.isolated_inference:
        run(args.run, one=args.one)
    elif args.export:
        export(args.export)
    elif args.report and args.scores:
        print(json.dumps(report(args.report, read(args.scores)), indent=2))
    else:
        parser.error("use --public with --prepare, --isolated-inference with --run or --scores with --report")


if __name__ == "__main__":
    main()
