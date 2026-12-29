"""Offline replay of the completed native-worker transfer run. Requires its local Git revision and private evidence.

Recreate prompts from public inputs, recorded replies and rerun public checks. No model, network or
saved edits are used to produce a candidate. Independent checks run only after every replay matches.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
from types import ModuleType

from smith_results import read, require
import smith_tasks as tasks
import smith_transfer as transfer


REVISION = "367a576e1e694666fc078f84b582030576689543"
SHA = "4a70bbec76296c2c718bc17d5c5ec884683925912a1778f1c4686e15b5673e9d"
MANIFEST = "36650672831da28b70fe92a19f84182adb56a0fcb2bf962326a41544b760863d"
PLAN = dict(model="qwen4-35b", think="high", context=65536, output=61036, temperature=0, seed=42,
            seconds=1800, turns=8, suites=1)
USAGE = ("input_tokens", "output_tokens")


def frozen_worker():
    """Load only a known worker from this checkout's Git history, never from a trace."""
    path = "bench/smith_native.py"
    source = subprocess.check_output(["git", "show", f"{REVISION}:{path}"], cwd=Path(__file__).resolve().parent)
    require(hashlib.sha256(source).hexdigest() == SHA, "wrong worker revision")
    native = ModuleType("frozen_native")
    exec(compile(source, path, "exec"), vars(native))
    return native


def stable(detail):
    # Preserve even the original time in subsequent prompts, but allow unittest's clock to vary.
    return re.sub(r"(?m)^(Ran \d+ tests? in )\d+\.\d+s$", r"\1<elapsed>", detail)


class Mismatch(Exception):
    """The worker handles its own ValueErrors, so replay mismatches must propagate separately."""


class Replay:
    def __init__(self, case, events):
        self.case, self.events = case, events
        self.cursor = 0
        self.spec = None
        self.retained = {}
        self.count = Counter()

    def expect(self, ok):
        if not ok:
            raise Mismatch(f"{self.case['name']} event {self.cursor + 1} did not replay")

    def peek(self, name):
        self.expect(self.cursor < len(self.events))
        row = self.events[self.cursor]
        self.expect(row["event"] == name)
        return row

    def log(self, event):
        self.expect(self.peek(event["event"]) == event)
        self.cursor += 1
        self.count[event["event"]] += 1

    def ask(self, messages, seconds, **options):
        answer = self.peek("answer")
        request = self.events[self.cursor - 1]
        self.expect(request["event"] == "request" and request["kind"] == answer["kind"])
        self.expect(messages == [dict(role="system", content=request["messages"][0]),
                                 dict(role="user", content=request["messages"][1])])
        self.expect(all(type(answer[k]) is int and answer[k] > 0 for k in USAGE))
        self.count[answer["kind"]] += 1
        if answer["reason"] == "length":
            self.count["truncated"] += 1
        if answer["kind"] == "judge":
            match = re.search(r"\{.*\}", answer["reply"], re.S)
            try:
                verdict = json.loads(match[0]) if match else {}
            except ValueError:
                verdict = {}
            self.count["blamed_test"] += int(verdict.get("wrong") == "test")
        for k in USAGE:
            self.count[k] += answer[k]
            self.count[answer["kind"] + "_tokens"] += answer[k]
        return {k: answer[k] for k in ("reply", "reason", *USAGE)}

    def verify(self, source, tests, timeout):
        row = self.peek("check")
        self.expect(transfer.overlay(self.case["base"], source) == source)
        if tests != self.case["regression"]:
            self.expect(len(tests) == 1 and re.fullmatch(r"tests/test_spec_[01]\.py", next(iter(tests))))
            # After a repair the worker can rerun the same suite with dismissed tests removed.
            if self.spec is None:
                self.spec = dict(tests)
            self.expect(tests.keys() == self.spec.keys())
            self.count["spec_runs"] += 1
        ok, detail = tasks.verify(source, tests, timeout)
        self.expect(ok is row["passed"] and stable(detail) == stable(row["detail"]))
        self.count[row["kind"] + "_green"] += int(ok)
        if row["kind"] == "visible" and not ok:
            self.count["regression_failures"] += 1
        return ok, row["detail"]

    def finish(self, native, place, number):
        case = self.case
        trace = self

        class ObservedWorker(native.Worker):
            def upheld(self, source, suites, again=False):
                result = super().upheld(source, suites, again)
                # Observe the worker's actual decision, including whole suites dropped on a load error.
                trace.retained = dict(suites)
                return result

        worker = ObservedWorker(case["message"], case["base"], case["regression"], "", self.ask, self.log,
                                verify=self.verify, clock=lambda: 0)
        source, terminal = worker.solve()
        self.expect(self.cursor == len(self.events) and self.count["code"] and self.count["visible_green"])
        edits = {k: v for k, v in source.items() if case["base"].get(k) != v}
        self.expect(edits and edits == read(place / "edits.json"))
        run = read(place / "run.json")
        seconds = run["seconds"]
        self.expect(type(seconds) in (float, int) and math.isfinite(seconds) and 0 < seconds <= PLAN["seconds"])
        self.expect(run == dict(case=number, terminal=terminal, seconds=seconds, calls=self.count["answer"],
                                **{k: self.count[k] for k in USAGE}))
        return run, edits


def replay(native, folder, number, case):
    place = folder / f"{number:02d}-{case['name']}"
    events = []
    for line in (place / "events.jsonl").read_text().splitlines():
        row = json.loads(line)
        row.pop("thinking", None)
        events.append(row)
    trace = Replay(case, events)
    run, edits = trace.finish(native, place, number)
    return run, edits, trace.spec, trace.retained, trace.count


def control_result(source, suite):
    """Separate a real failure inside a test from a test that never ran."""
    passed, detail = tasks.verify(source, suite)
    if passed:
        return "passed"
    if ("unittest.loader._FailedTest" not in detail and "FAILED (" in detail
            and re.search(r"(?m)^(?:FAIL|ERROR): test\w* \(", detail)):
        return "detected"
    return "unusable"


def suite_checks(case, reference, partial, suite):
    old = control_result(case["base"], suite)
    incomplete = control_result(partial, suite)
    correct = tasks.check(reference, suite)
    return dict(base=int(old == "passed"), partial=int(incomplete == "passed"), reference=int(correct),
                detects_base=int(old == "detected"), detects_partial=int(incomplete == "detected"),
                distinguishes=int(correct and old == incomplete == "detected"))


def probe(case, held, reference, partial, edits, spec, retained=None):
    """Revert edits individually, then compare the tests before and after judgment on known controls."""
    base = case["base"]
    removable = 0
    for key in edits:
        restored = {**base, **{k: v for k, v in edits.items() if k != key}}
        if tasks.check(restored, held) and tasks.check(restored, case["regression"]):
            removable += 1
    metrics = dict(modules=len(edits), removable=removable, suites=int(bool(spec)), retained=int(bool(retained)))
    if spec:
        original = suite_checks(case, reference, partial, spec)
        metrics.update({"spec_" + k: v for k, v in original.items()})
        # Preserve the initial audit's weaker measure, which includes import failures.
        metrics["distinguishes"] = int(original["reference"] and not original["base"] and not original["partial"])
        if retained:
            after = original if spec == retained else suite_checks(case, reference, partial, retained)
            metrics.update({"retained_" + k: v for k, v in after.items()})
            metrics["retained_candidate"] = int(tasks.check(transfer.overlay(base, edits), retained))
    return metrics


# Written after reading the submissions. These check boundaries, not the frozen score.
BOUNDARIES = {
    "journals": {
        "event_iterable": """from stockroom.lots import Lot
from stockroom.journal import apply

class Once:
    def __init__(self):
        self.moves = [("tx", "b", "a", 1)]

    def __getitem__(self, n):
        if n or not self.moves:
            raise IndexError
        return self.moves.pop()

lots = [Lot("a", "p", 0), Lot("b", "p", 2)]
self.assertEqual(apply(lots, Once()), {"a": 1, "b": -1})
""",
        "negative_balance": """from stockroom.lots import Lot
from stockroom.journal import apply

lots = [Lot("a", "p", -1), Lot("b", "p", 2)]
with self.assertRaises(ValueError):
    apply(lots, iter([("tx", "b", "a", 1)]))
self.assertEqual([lot.units for lot in lots], [-1, 2])
""",
    },
    "inventory": {
        "lot_iterable": """from stockroom.lots import Lot
from stockroom.snapshot import dumps, loads

class Lots:
    def __getitem__(self, n):
        return [Lot("a", "p", 1)][n]

self.assertEqual(loads(dumps(Lots())), list(Lots()))
""",
    },
    "symbols": {
        "prefix_whitespace": """from graphics.marks import sprite, ICONS
import xml.etree.ElementTree as ET

prefix = "sheet&\\t1"
name = next(iter(ICONS))
self.assertEqual(ET.fromstring(sprite(names=[name], prefix=prefix))[0].get("id"), prefix + name)
""",
    },
}


def boundaries(case, reference, edits):
    results = {}
    source = transfer.overlay(case["base"], edits)
    for label, code in BOUNDARIES.get(case["name"], {}).items():
        suite = {"tests/test_boundary.py": transfer.suite(code)}
        results[label] = dict(candidate=tasks.check(source, suite), reference=tasks.check(reference, suite))
    return results


def audit(folder):
    plan = read(folder / "plan.json")
    require(all(plan.get(k) == v for k, v in PLAN.items()), "unexpected model plan")
    require(hashlib.sha256(transfer.MANIFEST.read_bytes()).hexdigest() == MANIFEST, "unexpected manifest")
    public = transfer.public_cases()
    require(sorted(p.parent.name for p in folder.glob("*/edits.json")) ==
            [f"{i:02d}-{case['name']}" for i, case in enumerate(public, 1)], "unexpected case list")
    native = frozen_worker()
    rebuilt = [replay(native, folder, i, case) for i, case in enumerate(public, 1)]
    scores = read(folder / "scores.json")
    rows, counts, checks, extra = [], Counter(), {}, {}
    for (case, held, reference, partial), record in zip(transfer.cases(), rebuilt, strict=True):
        run, edits, spec, retained, count = record
        name = case["name"]
        score = transfer.grade(name, edits)
        rows.append({**run, **score})
        metrics = probe(case, held, reference, partial, edits, spec, retained)
        checks[name] = {**count, **metrics}
        counts.update(checks[name])
        extra.update(boundaries(case, reference, edits))
    total = dict(cases=len(rows), passed=sum(row["passed"] for row in rows),
                 false_verified=sum(row["terminal"] == "verified" and not row["passed"] for row in rows),
                 seconds=round(sum(row["seconds"] for row in rows)), **{k: counts[k] for k in USAGE})
    require(dict(rows=rows, total=total) == scores, "score discrepancy")
    return dict(worker=REVISION, model=PLAN["model"], total=total, counts=dict(counts), checks=checks, boundaries=extra)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    print(json.dumps(audit(parser.parse_args().folder), indent=2))
