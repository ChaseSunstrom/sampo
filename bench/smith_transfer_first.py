"""Offline audit of one damaged December 27 batch, identified by its exact plan and seal.

The first controller replaced sealed.json (one task's reply) with sealed.json (the batch seal).
Do not repair the files, resample the missing answer or relax the normal grader. Costs are subtotals.
"""
import argparse
import ast
from collections import Counter
import json
from pathlib import Path

import smith_transfer_run as host
from smith_blind import fingerprint
from smith_results import read, require


FIRST_PLAN = "f10ba2ddc33591e6e546c06b232ee775ea88ffabc48b5151050587a78033d95a"
FIRST_SEAL = "d1f59f9fd421f9f90d82c9efd3a55bccb2b7a6aa69c69acd618bf7c913893045"
LOST = "sealed"


def evidence(folder):
    plan, seal = read(folder / "plan.json"), read(folder / "sealed.json")
    require(fingerprint(plan) == FIRST_PLAN and fingerprint(seal) == FIRST_SEAL, "not the original batch")
    current = host.settings()
    require(current == read(host.PLAN), "changed replay code")
    current["files"]["smith_transfer_run.py"] = plan["files"]["smith_transfer_run.py"]
    require(current == plan, "changed model, worker, tests or inputs")
    cases = read(folder / "public.json")
    inputs = [dict(name=c["name"], digest=fingerprint(c)) for c in cases]
    require(inputs == plan["inputs"] and set(seal) == {c["name"] for c in cases}, "wrong case list")
    records = {}
    for case in cases:
        name = case["name"]
        if name == LOST:
            continue
        record = read(folder / (name + ".json"))
        require(fingerprint(record) == seal[name], "changed answer")
        records[name] = record
    return cases, records


def diagnose(case, record, reference, partial):
    """After grading, measure how often the original generated suite would distinguish known controls."""
    reply, = (e["response"] for e in record["history"] if e["kind"] == "tests")
    require(reply["reason"] == "stop", "incomplete suite")
    code = host.blind.unfence(reply["reply"]) + "\n"
    methods = [n for n in ast.walk(ast.parse(code))
               if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")]
    request = " ".join(case["message"].split())
    quotes = [" ".join((ast.get_docstring(n) or "").split()) for n in methods]
    invalid = sum(len(q) < 12 or q not in request for q in quotes)
    require(invalid and "unittest" in code and len({n.name for n in methods}) == len(methods), "different refusal")
    out = Counter(suites=1, methods=len(methods), invalid_quotes=invalid, missing_quotes=quotes.count(""))
    source = case["base"]
    edits = record["final"]["edits"]
    control = host.check(case, dict(kind="control", edits={}, tests=code), 20)
    spec = host.check(case, dict(kind="spec", edits=edits, tests=code), 20)
    suite = {"tests/test_requested.py": code}
    ref = host.tasks.check(reference, suite)
    wrong = host.tasks.check(partial, suite)
    rejected = not control["passed"] and control["test_failure"]
    out.update(control_green=int(control["passed"]), candidate_green=int(spec["passed"]),
               reference_green=int(ref), partial_green=int(wrong), accepted_without_quotes=int(rejected and spec["passed"]),
               distinguishes=int(ref and rejected and not wrong))
    if sum(map(host.blind.size, source.values())) > host.blind.READ_BYTES:
        choice, = (e["response"] for e in record["history"] if e["kind"] == "select")
        files = host.blind.select(source, case["message"], lambda *_: choice["reply"] if choice["reason"] == "stop" else "")
        required = {k for k in source if source[k] != reference[k]}
        out.update(large=1, read_required=int(required <= files.keys()))
    return out


def report(folder):
    cases, records = evidence(folder)
    checked = {c["name"]: host.audit(c, records[c["name"]]) for c in cases if c["name"] != LOST}
    require(len(checked) == 11 and all(r["terminal"] == "no_suite" and r["submitted"] for r in checked.values()),
            "unexpected replay outcome")
    from smith_transfer import grade, cases as fixtures
    attempts = []
    for case in cases:
        name = case["name"]
        if name == LOST:
            attempts.append(dict(name=name, terminal="record_lost", submitted=None, independent=None,
                                 accepted=None, passed=False))
            continue
        result = grade(name, records[name]["final"]["edits"])
        require(result["regressions"], "regression changed")
        attempts.append(dict(checked[name], independent=result["passed"], accepted=False, passed=False))
    known = list(checked.values())
    costs = {k: sum(r[k] for r in known) for k in ("calls", "input_tokens", "output_tokens", "unmetered", "seconds")}
    costs["seconds"] = round(costs["seconds"], 3)
    correct = sum(r["independent"] is True for r in attempts)
    totals = dict(cases=len(cases), audited=len(known), missing=1, submitted=len(known), independent=correct,
                  accepted=0, passed=0, false_accepts=0, false_rejections=correct)
    probes = Counter()
    for case, _, reference, partial in fixtures():
        if case["name"] != LOST:
            probes.update(diagnose(case, records[case["name"]], reference, partial))
    return dict(protocol=FIRST_PLAN, seal=FIRST_SEAL, attempts=attempts, totals=totals, audited_costs=costs,
                post_hoc=dict(probes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    print(json.dumps(report(parser.parse_args().folder), indent=2))
