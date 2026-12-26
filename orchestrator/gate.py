"""Quality gate (T-12981 step 3).

Exact identity at temperature 0 fails even between two runs of the same config (batching changes the numerics: T-12982),
so the gate never asks for identity. It runs the baseline twice, measures how much the baseline agrees with itself, and
accepts a candidate only if its agreement with the baseline stays within `margin` of that self-agreement. Tool-call
JSON must stay as valid as the baseline's, and a candidate may not error more than the baseline did. The gate fails
closed: a baseline that errs or disagrees with itself too much gives no gate, and the check says so.
"""
import difflib
import json
import re

MAX_WORDS = 400          # words per window: SequenceMatcher's cost grows with the square, so long answers are compared window by window
MIN_SELF_AGREEMENT = 0.5


class GateError(ValueError):
    """The baseline cannot support a gate (it errs, is empty, or has no cases in common between its two runs)."""


def similarity(a, b):
    """Word-level similarity in [0, 1]: the mean difflib ratio of each MAX_WORDS-word window, paired by position over the
    whole answer. A window one side lacks scores 0, so a garbled or cut-off tail counts; two empty answers agree.
    # ponytail: cost is linear in answer length (answers are capped by max_tokens); a windowed pairing misreads an insertion
    # that shifts every later window: a word-diff over the whole answer would not."""
    wa, wb = a.split(), b.split()
    if not wa and not wb:
        return 1.0
    ratios = []
    for i in range(0, max(len(wa), len(wb)), MAX_WORDS):
        ratios.append(difflib.SequenceMatcher(None, wa[i:i + MAX_WORDS], wb[i:i + MAX_WORDS], autojunk=False).ratio())
    return sum(ratios) / len(ratios)


def parse_json(text):
    """The JSON value in an answer, tolerating one ```json fence; None when it is not JSON."""
    t = text.strip()
    m = re.match(r"^```(?:json)?\s*(.*?)\s*```$", t, re.S)
    if m:
        t = m.group(1)
    try:
        return json.loads(t)
    except ValueError:
        return None


def tool_call_valid(text):
    d = parse_json(text)
    return isinstance(d, dict) and isinstance(d.get("name"), str) and bool(d["name"]) and isinstance(d.get("arguments"), dict)


def tool_valid_rate(cases):
    """Share of the tool-kind cases whose answer is a valid tool call; None when there are no tool cases."""
    tools = [c for c in cases.values() if c["kind"] == "tool"]
    return None if not tools else sum(1 for c in tools if _answered(c) and tool_call_valid(c["text"])) / len(tools)


def mean_agreement(ref, other):
    ids = [i for i in ref if i in other and _answered(ref[i]) and _answered(other[i])]
    if not ids:
        return None
    return sum(similarity(ref[i]["text"], other[i]["text"]) for i in ids) / len(ids)


def _answered(case):
    return case["ok"] is True and isinstance(case["text"], str) and bool(case["text"].strip())


def _workload(cases):
    # Old records only compare with other old records. Never mix them with measured inputs.
    return {i: (c["kind"], c.get("input_sha256")) for i, c in cases.items()}


def make_baseline(run_a, run_b, margin=0.01):  # ponytail: a word-level margin; per-case drift counts would catch a shift spread thin
    """A baseline from two bench results of the same config on the same cases."""
    if type(margin) not in (float, int) or not 0 <= margin <= 1:
        raise GateError("agreement margin must be between 0 and 1")
    for r in (run_a, run_b):
        if r["errors"] or not r["cases"]:
            raise GateError(f"baseline run has {r['errors']} errors in {r['n']} requests: no gate on a broken baseline")
        if r["n"] != len(r["cases"]) or not all(_answered(c) for c in r["cases"].values()):
            raise GateError("incomplete baseline results")
    if _workload(run_a["cases"]) != _workload(run_b["cases"]):
        raise GateError("baseline runs used different case IDs, kinds or inputs")
    selfa = mean_agreement(run_a["cases"], run_b["cases"])
    if selfa is None:
        raise GateError("baseline runs share no answered case")
    return {"margin": margin, "self_agreement": selfa, "tool_valid": tool_valid_rate(run_a["cases"]),
            "runs": [{i: dict(c) for i, c in r["cases"].items()} for r in (run_a, run_b)], "n": len(run_a["cases"])}


def check(baseline, cand):
    """Gate a candidate bench result. Returns {"passed", "agreement", "threshold", "self_agreement", "tool_valid", "reasons"}."""
    reasons = []
    selfa, margin = baseline["self_agreement"], baseline["margin"]
    threshold = selfa - margin
    if selfa < MIN_SELF_AGREEMENT:
        reasons.append(f"baseline unstable: self-agreement {selfa:.3f} < {MIN_SELF_AGREEMENT}")
    if cand["errors"]:
        reasons.append(f"{cand['errors']} request errors ({', '.join(cand['error_samples'][:2])})")
    expected = baseline["runs"][0]
    if cand["n"] != len(expected) or _workload(cand["cases"]) != _workload(expected):
        reasons.append("candidate case IDs, kinds, inputs or count differ from the baseline")
    missing = [i for i in expected if i not in cand["cases"] or not _answered(cand["cases"][i])]
    if missing:
        reasons.append(f"{len(missing)} of {baseline['n']} cases unanswered")
    parts = [mean_agreement(run, cand["cases"]) for run in baseline["runs"]]
    parts = [p for p in parts if p is not None]
    agreement = sum(parts) / len(parts) if parts else None
    if agreement is None:
        reasons.append("no case answered by both")
    elif agreement < threshold:
        reasons.append(f"agreement {agreement:.3f} < baseline self-agreement {selfa:.3f} - margin {margin} = {threshold:.3f}")
    tv, btv = tool_valid_rate(cand["cases"]), baseline["tool_valid"]
    if btv is not None and (tv is None or tv < btv):
        reasons.append(f"tool-call JSON valid {tv if tv is None else round(tv, 3)} < baseline {round(btv, 3)}")
    return {"passed": not reasons, "agreement": agreement, "threshold": threshold, "self_agreement": selfa, "tool_valid": tv, "reasons": reasons}
