"""The native worker on the frozen cross-package tasks: first every answer, then one scoring of them all.

The worker gets a task's public input only. Nothing is graded before all twelve answers are saved, and a folder is graded
once: a second scoring, or a run after someone has read the scores, would not be a test on unseen work.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import smith_native as native
import smith_transfer as transfer


def answer(folder, config, only=()):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    (folder / "plan.json").write_text(json.dumps(config, indent=1))
    public = subprocess.run([sys.executable, transfer.__file__, "--public"], capture_output=True, text=True, check=True).stdout
    for n, case in enumerate(json.loads(public), 1):
        place = folder / f"{n:02d}-{case['name']}"
        if only and n not in only or (place / "edits.json").exists():
            continue
        place.mkdir(mode=0o700, exist_ok=True)
        spent = dict(calls=0, input_tokens=0, output_tokens=0)
        with (place / "events.jsonl").open("w") as stream:
            def log(row):
                print(json.dumps(row), file=stream, flush=True)
                if row["event"] == "answer":
                    spent["calls"] += 1
                    spent["input_tokens"] += row["input_tokens"]
                    spent["output_tokens"] += row["output_tokens"]
            start = time.monotonic()
            source, terminal = native.Worker(case["message"], case["base"], case["regression"], "",
                                             lambda m, s, **o: native.caller(config)(config, m, s, **o), log).solve()
        row = dict(case=n, terminal=terminal, seconds=round(time.monotonic() - start, 1), **spent)
        (place / "run.json").write_text(json.dumps(row))
        (place / "edits.json").write_text(json.dumps({p: s for p, s in source.items() if case["base"].get(p) != s}))
        print(json.dumps(row), flush=True)


def score(folder):
    places = sorted(p.parent for p in folder.glob("[0-9][0-9]-*/edits.json"))
    if len(places) != 12:
        raise SystemExit(f"{len(places)} of 12 answers are saved: score them when all are")
    if (folder / "scores.json").exists():
        raise SystemExit("these answers were scored already")
    rows = []
    for place in places:
        run = json.loads((place / "run.json").read_text())
        edits = json.loads((place / "edits.json").read_text())
        name = place.name[3:]
        rows.append({**run, **(transfer.grade(name, edits) if edits else dict(name=name, passed=False, regressions=True, held_out=False))})
    total = dict(cases=len(rows), passed=sum(r["passed"] for r in rows),
                 false_verified=sum(r["terminal"] == "verified" and not r["passed"] for r in rows),
                 input_tokens=sum(r["input_tokens"] for r in rows), output_tokens=sum(r["output_tokens"] for r in rows),
                 seconds=round(sum(r["seconds"] for r in rows)))
    (folder / "scores.json").write_text(json.dumps(dict(total=total, rows=rows), indent=1))
    print(json.dumps(total))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--score", action="store_true", help="grade the twelve saved answers, once")
    parser.add_argument("--model", default="gpt-oss:20b")
    parser.add_argument("--url", default="", help="the user's own model server, as in smith_native.py")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--context", type=int, default=65536)
    parser.add_argument("--cases", type=int, nargs="*", default=())
    args = parser.parse_args()
    os.umask(0o077)
    if args.score:
        return score(args.evidence)
    answer(args.evidence, dict(model=args.model, url=args.url, port=args.port, think="high", context=args.context,
                               output=args.context - 4500, temperature=0, seed=42, seconds=native.SECONDS,
                               turns=native.TURNS, suites=native.SUITES), args.cases)


if __name__ == "__main__":
    main()
