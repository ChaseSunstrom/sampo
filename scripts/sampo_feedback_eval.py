"""Offline Sampo helper repair trial. At most one correction from separate public checks."""
import argparse
import hashlib
import http.client
import json
from pathlib import Path
import sys

import sampo_lead_eval as lead
import sampo_local_eval as local

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugin/lib"))
from sampo.cli import _smith_failure  # noqa: E402

EXTRA = {
    "target": (([{"model": "v"}, {}], False),
               ([{"endpoint": "dev//", "model": "v"}, {"endpoint": "dev", "model": "v"}], False),
               ([{"endpoint": None, "model": "v"}, {"endpoint": "dev", "model": "v"}], True)),
    "proof": (([[["p", "verified"], ["p", "done"], ["p", "failed"]]], 0),
              ([[["p", "verified"], ["q", "done"]]], 0),
              ([[["p", "verified"], ["p", "done"], ["p", "done"], ["p", "note"]]], 1)),
    "streak": (([[[5, "err"], [6, "other"]]], 1),
               ([[[8, "err"], [9, ""]]], 0),
               ([[[7, "bad"], [8, "bad"], [9, "bad"], [10, "bad"], [10, "bad"]]], 3)),
    "workers": (([[{"pid": 19, "start": 0, "task": "z"}], {"19": 0}], ["z"]),
                ([[{"pid": "5", "start": 1}], {"5": 1}], []),
                ([[{"pid": "9", "task": "z", "start": None}], {"9": None}], [])),
}
LIMIT = 18_000


def public(name):
    return (local.RECOVERY_RED[name], local.RECOVERY_GREEN[name]) + EXTRA[name]


def check(name, draft):
    """Only public probes decide whether to retry or keep a change."""
    case = local.RECOVERY[name]
    results, reason = local.assess(case._replace(checks=public(name)), draft)
    if reason:
        raise RuntimeError("public probes failed: " + reason)
    return {i for i, result in enumerate(results) if result}


def feedback(name, draft, green):
    case = local.RECOVERY[name]
    index = next(i for i in range(len(public(name))) if i not in green)
    failure = "assert " + local._example(public(name)[index])
    footer = "progress\n" * 19 + "FAILED (failures=1)"
    output = f"FAIL: {name}.probe{index}\nAssertionError: {failure}\n" + footer
    receipt = _smith_failure(output, footer)
    return (f"Fix this draft. {case.request}\n{case.evidence}\nDraft Python:\n{draft}\n"
            f"Independent check failed:\n{receipt}\nFix the general case and preserve working behavior. "
            "Keep the signature. re and math are available. Return only the complete Python function repair.")


def contract_prompt(name):
    """A single implementation from the interface and public behavior, without the broken body."""
    case = local.RECOVERY[name]
    examples = "\n".join("assert " + local._example(probe) for probe in public(name))
    return (f"Implement one Python function.\n{case.request}\n{case.evidence}\n"
            f"Public examples:\n{examples}\n"
            "Implement the general rule using plain Python loops, dicts and sets as needed. "
            "No imports, classes, decorators, tests, comments or markdown. "
            f"Output only the function, starting with this exact signature:\n{case.source.splitlines()[0]}")


def preview(model, *, contract=False):
    h = hashlib.sha256((model + ("-contract" if contract else "")).encode())
    for path in (__file__, local.__file__, lead.__file__, sys.modules["sampo.cli"].__file__):
        h.update(Path(path).read_bytes())
    return dict(model=model, weights=lead.MODELS[model], digest=h.hexdigest(), port=lead.PORT,
                cases=list(EXTRA), max_calls=1 + (1 if contract else 2) * len(EXTRA), token_stop=LIMIT, output_limit=512,
                primary="all six hidden checks", keep="one submission" if contract else "strict superset of public passes",
                retries=0 if contract else 1, mode="contract" if contract else "repair")


class OutputLimit(RuntimeError):
    """Valid usage and context, but the model exhausted its answer budget."""


def session(model, emit):
    """Open an idle loopback server for a bounded trial, with a known-answer control."""
    if local.score(local.CONTROL, local.CONTROL.source) != len(local.CONTROL.checks):
        raise RuntimeError("sandbox failed calibration")
    if lead.resident():
        raise RuntimeError("server busy")
    if not any(row["name"] == model and row["digest"].startswith(lead.MODELS[model])
               for row in lead.request("tags")["models"]):
        raise RuntimeError("missing local weights")
    tokens = calls = 0

    def request(name, stage, text, *, schema=None):
        nonlocal tokens, calls
        lead.admit(lead.capacity(), 0 if calls else lead.NEEDED[list(lead.MODELS).index(model)])
        if lead.resident() != ({model} if calls else set()) or tokens + 4096 > LIMIT:
            raise RuntimeError("server residency or budget changed")
        calls += 1
        try:
            code, seconds, before, after, reason = local.ask(lead.PORT, model, text, True, timeout=30, schema=schema)
        except (KeyError, TypeError, ValueError, RuntimeError, OSError, http.client.HTTPException):
            emit(dict(call=calls, case=name, stage=stage, tokens=tokens, usage_complete=False, stop="unavailable"))
            raise
        counts = [n if type(n) is int and n > 0 else None for n in (before, after)]
        tokens += sum(n for n in counts if n is not None)
        emit(dict(call=calls, case=name, stage=stage, seconds=seconds, prompt=counts[0], output=counts[1],
                  usage_complete=None not in counts, tokens=tokens,
                  stop=reason if reason in ("stop", "length") else "incomplete"))
        if None in counts:
            raise RuntimeError("invalid usage")
        if reason not in ("length", "stop") or before >= 3584 or after > 512:
            raise RuntimeError("truncated response or context limit")
        if tokens > LIMIT or lead.resident() != {model}:
            raise RuntimeError("server residency or budget changed")
        if reason == "length":
            raise OutputLimit("truncated response or context limit")
        return code

    control = request("control", "control", local.prompt(local.CONTROL, True))
    if local.score(local.CONTROL, control) != len(local.CONTROL.checks):
        raise RuntimeError("control failed")
    emit(dict(case="control", passed=True))
    return request, lambda: tokens


def run(model, emit, *, contract=False):
    request, usage = session(model, emit)
    for name in EXTRA:
        draft = request(name, "draft", contract_prompt(name) if contract else local.repro_prompt(name, preserve=True))
        green = check(name, draft)
        item = dict(case=name, passed=len(green), kept=False)
        attempt = None
        if not contract and len(green) < len(public(name)):
            attempt = request(name, "retry", feedback(name, draft, green))
            fixed = check(name, attempt)
            item.update(revised=len(fixed), kept=fixed > green)
        # No hidden score is computed until after final selection. Never send it to a model.
        case = local.RECOVERY[name]
        item["before"] = local.score(case, draft)
        if attempt is not None:
            item["candidate"] = local.score(case, attempt)
        item["after"] = item["candidate"] if item["kept"] else item["before"]
        if min(item["before"], item.get("candidate", 0)) < 0:
            raise RuntimeError("unscorable submission")
        emit(item)
    emit(dict(complete=True, tokens=usage()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, choices=list(lead.MODELS))
    parser.add_argument("--contract", action="store_true", help="one pass with all public examples and no old body")
    parser.add_argument("--execute")
    args = parser.parse_args()
    plan = preview(args.model, contract=args.contract)

    def emit(row):
        print(json.dumps(row, sort_keys=True), flush=True)

    emit(dict(preview=plan))
    if args.execute is None:
        return
    if args.execute != plan["digest"]:
        parser.error("preview changed")
    try:
        run(args.model, emit, contract=args.contract)
    except (KeyError, TypeError, ValueError, RuntimeError, OSError, http.client.HTTPException) as exc:
        emit(dict(complete=False, reason=str(exc) if type(exc) is RuntimeError else type(exc).__name__))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
