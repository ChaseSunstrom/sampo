"""A frozen cross-package evaluation. Only --public output belongs in the coding worker.

Use --self-test on a disposable Linux checkout. Use --grade only after the final answer is selected.
Do not feed scores, fixture modules, reference code or private grader output back into the worker.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import textwrap

import smith_tasks as tasks
from smith_results import require
from transfer import stockroom, readings, graphics

MANIFEST = Path(__file__).parent / "transfer" / "manifest.json"
PACKAGES = {"stockroom": stockroom, "readings": readings, "graphics": graphics}


def suite(code):
    return "import unittest\n\nclass Contract(unittest.TestCase):\n    def test_contract(self):\n" + textwrap.indent(code, "        ")


def cases():
    for package, module in PACKAGES.items():
        for name, (request, edits, tests) in module.TASKS.items():
            base = module.BASE
            reference = {**base, **{f"{package}/{key}.py": code for key, code in edits.items()}}
            key, old, new = module.MUTATIONS[name]
            path = f"{package}/{key}.py"
            require(reference[path].count(old) == 1, f"stale mutation for {name}")
            partial = dict(reference)
            partial[path] = reference[path].replace(old, new)
            public = dict(name=name, message=request, base=dict(base),
                          regression={"tests/test_existing.py": suite(module.REGRESSION)})
            held = {"tests/test_change.py": suite(tests)}
            if package == "graphics":
                # Never let a candidate define its own compatibility oracle.
                held["pristine/__init__.py"] = ""
                held[f"pristine/{key}.py"] = base[path]
            yield public, held, reference, partial


def fingerprint():
    def digest(value):
        text = json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(text.encode()).hexdigest()

    return [dict(name=p["name"], public=digest(p), private=digest(h), reference=digest(r), partial=digest(m))
            for p, h, r, m in cases()]


def verify_freeze():
    require(fingerprint() == json.loads(MANIFEST.read_text()), "frozen task set changed")


def public_cases():
    verify_freeze()
    return [p for p, _, _, _ in cases()]


def overlay(base, edits):
    """Apply complete changed modules to a clean copy. Unread modules count only toward the input."""
    package, = {path.split("/")[0] for path in base}
    require(isinstance(edits, dict), "expected a mapping of changed files")
    for path, code in edits.items():
        require(re.fullmatch(rf"{package}/[a-zA-Z_]\w*\.py", path, re.ASCII), "invalid module path")
        if path in base and base[path] == code:
            continue
        require(isinstance(code, str) and code.strip() and "\x00" not in code, "invalid content")
    changed = {k: v for k, v in edits.items() if base.get(k) != v}
    require(changed and len(changed) <= 32, "empty or oversized submission")
    require(sum(len(v.encode()) for v in changed.values()) <= 48000, "edit budget exceeded")
    return {**base, **changed}


def grade(name, edits):
    verify_freeze()
    for case, held, _, _ in cases():
        if case["name"] == name:
            candidate = overlay(case["base"], edits)
            regression = tasks.check(candidate, case["regression"])
            hidden = tasks.check(candidate, held)
            return dict(name=name, regressions=regression, held_out=hidden, passed=regression and hidden)
    raise ValueError("unknown case")


def controls():
    failures = []
    for case, held, reference, partial in cases():
        name = case["name"]
        for kind, source in (("base", case["base"]), ("reference", reference), ("partial", partial)):
            if kind != "base":
                require(overlay(case["base"], source) == source, "invalid control")
            for suite_name, tests in (("regression", case["regression"]), ("independent", held)):
                passed, detail = tasks.verify(source, tests)
                expected = suite_name == "regression" or kind == "reference"
                unexpected = not expected and ("FAILED (" not in detail or
                                                kind == "partial" and "FAIL: test_contract" not in detail)
                if passed != expected or unexpected:
                    failures.append(f"{name} {kind} {suite_name} expected {expected}, got {passed}\n{detail}")
        print(name, "checked", flush=True)
    if failures:
        raise RuntimeError("\n".join(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    option = parser.add_mutually_exclusive_group(required=True)
    option.add_argument("--self-test", action="store_true")
    option.add_argument("--public", action="store_true")
    option.add_argument("--grade", metavar="CASE")
    parser.add_argument("--edits", type=Path, help="JSON mapping of paths to complete changed modules")
    args = parser.parse_args()
    if args.self_test:
        verify_freeze()
        controls()
    elif args.public:
        print(json.dumps(public_cases(), indent=2))
    elif args.edits:
        print(json.dumps(grade(args.grade, json.loads(args.edits.read_text()))))
    else:
        parser.error("--grade requires --edits")


if __name__ == "__main__":
    main()
