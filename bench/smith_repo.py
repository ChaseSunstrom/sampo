"""A local model on real past tasks of a full-size project (the goals of `sampo exam long gen`).

The worker gets the goal and the repository as it stood before the change. It works in a sandbox with no network, no home
folder and no later history, through the model's own tool calls: run a command, replace text in a file, write a file. When
it says it is done, a fresh context tries the change on real inputs in a copy of the tree and reports what it saw go wrong.
The goal's hidden tests are run only by `score`.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

import smith_native as native

sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "plugin" / "lib"))
from sampo.sealed import OUTPUT, PLAIN, PROBE_LAST, PROBE_TURNS, TOOLS, Folder, change, copy_tree, jail, lay_over, one_test, solve, talk, trim, use  # noqa: E402,F401

SECONDS = 5400  # for one goal; the project's own slow tests take most of it


def score(key, work):
    """The goal's hidden tests, laid over a copy of the answer and run in the sandbox: {test id: passed}."""
    copy = Path(work).parent / "graded"
    shutil.rmtree(copy, ignore_errors=True)
    copy_tree(work, copy)
    try:
        for name in key["test_files"]:
            got = subprocess.run(["git", "-C", key["src"], "show", f"{key['target']}:{name}"], capture_output=True)
            lay_over(copy, name, None if got.returncode else got.stdout)
        said = {}
        for test in key["checks"] + key["sample"]:
            green, out = one_test(copy, test)
            said[test] = green, out[-1200:]
    finally:
        shutil.rmtree(copy, ignore_errors=True)
    why = {t: said[t][1] for t in said if not said[t][0]}
    if not key["checks"]:
        why["checks"] = "the key names no check, so nothing shows that the goal is met"
    return dict(done=bool(key["checks"]) and all(said[t][0] for t in key["checks"]), checks=len(key["checks"]), passed=sum(said[t][0] for t in key["checks"]),
                broken=[t for t in key["sample"] if not said[t][0]], why=why)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("goals", type=Path, help="the folder of a long exam's run: run.json, and a key and a starting tree for each goal")
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--only", nargs="*", default=())
    parser.add_argument("--model", default="")
    parser.add_argument("--url", default="", help="the user's own model server, https and ending in /v1")
    parser.add_argument("--score", action="store_true", help="grade the saved answers; no model is asked")
    parser.add_argument("--control", action="store_true", help="grade the change that was really made, to prove the grader")
    args = parser.parse_args()
    os.umask(0o077)
    config, rows = dict(model=args.model, url=args.url, temperature=0.2, seed=42), []
    for scenario in json.loads((args.goals / "run.json").read_text())["scenarios"]:
        goal = scenario["id"]
        if not isinstance(goal, str) or not re.fullmatch(r"\w[\w.-]*", goal, re.A):  # its folder is emptied below
            raise SystemExit(f"not a goal's name: {goal!r}")
        if args.only and goal not in args.only:
            continue
        place = args.evidence / args.goals.name / goal
        work = place / "repo"
        if args.control:
            key = json.loads((args.goals / goal / "key.json").read_text())
            shutil.rmtree(place, ignore_errors=True)
            shutil.copytree(args.goals / goal / "repo", work, symlinks=True)
            before = score(key, work)
            for name in key["files"]:
                got = subprocess.run(["git", "-C", key["src"], "show", f"{key['target']}:{name}"], capture_output=True)
                (work / name).parent.mkdir(parents=True, exist_ok=True)
                if not got.returncode:
                    (work / name).write_bytes(got.stdout)
            after = score(key, work)
            print(json.dumps(dict(goal=goal, untouched=before["passed"], real=after["passed"], checks=after["checks"], broken=after["broken"])), flush=True)
            continue
        if args.score:
            if (place / "run.json").exists():
                rows.append({**json.loads((place / "run.json").read_text()), **score(json.loads((args.goals / goal / "key.json").read_text()), work)})
                print(json.dumps({k: v for k, v in rows[-1].items() if k != "why"}), flush=True)
            continue
        if (place / "run.json").exists():
            continue
        shutil.rmtree(place, ignore_errors=True)
        place.mkdir(parents=True)
        shutil.copytree(args.goals / goal / "repo", work, symlinks=True)
        tmp = place / "tmp"
        tmp.mkdir()
        spent = dict(calls=0, input_tokens=0, output_tokens=0)
        with (place / "events.jsonl").open("w") as stream:
            def log(row):
                print(json.dumps(row), file=stream, flush=True)
                if row["event"] == "answer":
                    spent["calls"] += 1
                    spent["input_tokens"] += row["input_tokens"]
                    spent["output_tokens"] += row["output_tokens"]
            start = time.monotonic()
            try:
                terminal = solve(scenario["goal"], Folder(work, lambda work, command: jail(work, command, tmp=tmp)),
                                 lambda m, s, **o: native.lan_call(config, m, s, **o), log)
            except (OSError, RuntimeError, TimeoutError) as e:
                terminal = "error"
                log(dict(event="error", error=str(e)[:300]))
        shutil.rmtree(tmp, ignore_errors=True)
        row = dict(goal=goal, terminal=terminal, seconds=round(time.monotonic() - start), **spent)
        (place / "run.json").write_text(json.dumps(row))
        print(json.dumps(row), flush=True)
    if args.score:
        (args.evidence / args.goals.name / "scores.json").write_text(json.dumps(rows, indent=1))
        print(json.dumps(dict(goals=len(rows), done=sum(r["done"] for r in rows), checks=sum(r["checks"] for r in rows),
                              passed=sum(r["passed"] for r in rows), broken=sum(len(r["broken"]) for r in rows))))


if __name__ == "__main__":
    main()
