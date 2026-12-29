"""Public side of the frozen transfer evaluation. Only the host calls a model or runs a test."""
import ast
import hashlib
import json
from pathlib import Path
import re
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from smith_blind_reader import PatchError, _FILE, read_patch

READ_BYTES = 34000
TURNS = 3
SELECT = """Choose the Python modules you need to read for this request, including callers. Return only a JSON list
of exact paths, most important first. Prefer a small set containing the implementation and any callers that must change."""
CODE = """Implement the entire request in this Python package, preserving unrelated behaviour. Use the standard
library. Update every affected caller. Do not change tests. Return only a patch against the current files:
*** Begin Patch
*** Update File: pkg/module.py
@@
 unchanged line, with a space before it
-old line
+new line
*** Add File: pkg/new.py
+new file line
*** End Patch
Use one section per changed file, and @@ before each separate hunk. Copy enough original lines to locate it uniquely.
Use exact listed paths. Only edit files shown in full or add new Python modules in the same package."""
TEST = """Independently write a unittest suite for the requested behaviour. You have only the request and original code.
Check the specific change and boundary cases using the documented API. Derive expected values from the request.
Use one unittest.TestCase class. Begin each test method with a docstring containing a verbatim, nontrivial phrase
from the request that this method checks. Import the package inside the test methods. Return only Python source.
Use only the standard library, no external files or subprocesses. Do not call unittest.main()."""


def fingerprint(value):
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def size(code):
    return len(code.encode())


def inventory(base):
    lines = []
    for path, code in sorted(base.items()):
        tree = ast.parse(code)
        symbols = [node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef))]
        lines.append(f"{path} ({size(code)} bytes) " + ", ".join(symbols)[:600])
    return "\n".join(lines)


def unfence(text):
    block = re.fullmatch(r"```(?:python|py|json)?[ \t]*\n(.*?)\n```", text.strip(), re.S)
    return block[1] if block else text.strip()


def select(base, request, ask):
    if sum(map(size, base.values())) <= READ_BYTES:
        return dict(base)
    text = ask("select", SELECT, request + "\n\n" + inventory(base))
    try:
        order = json.loads(unfence(text))
    except ValueError:
        order = []
    paths = [p for p in order if isinstance(p, str) and p in base] if isinstance(order, list) else []
    if not paths:
        # Stable fallback on an unusable selection. Never silently pass the entire large package.
        words = set(re.findall(r"\w+", request.lower()))
        paths = sorted(base, key=lambda p: (-len(words.intersection(re.findall(r"\w+", inventory({p: base[p]}).lower()))), p))
    selected = {}
    for path in paths:
        if not selected or sum(map(size, selected.values())) + size(base[path]) <= READ_BYTES:
            selected[path] = base[path]
    return selected


def listing(files):
    return "\n\n".join(f"=== {key}\n{value}" for key, value in sorted(files.items()))


def suite(text, request):
    """Reject missing citations and incomplete suites. Running it is always a separate confined operation."""
    code = unfence(text) + "\n"
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError, RecursionError):
        return None
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
            quote = " ".join((ast.get_docstring(node) or "").split())
            if len(quote) < 12 or quote not in " ".join(request.split()) or node.name in names:
                return None
            names.add(node.name)
    return code if names and "unittest" in code else None


def apply(base, current, text):
    """Work in memory. Unread files can never become additions."""
    if not text.strip().endswith(("*** End Patch", "*** End Patch ***", "@@ end", "*** End of File ***")):
        raise PatchError("finish the patch with *** End Patch")
    for line in text.splitlines():
        if line.startswith(("*** Update File:", "*** Add File:", "*** Write File:", "@@ file ", "+++ ")):
            match = _FILE.fullmatch(line)
            if not match:
                raise PatchError("invalid module header, only package/module.py paths are allowed")
            if match[1] in base and match[1] not in current:
                raise PatchError("an existing module was not selected for reading")
    updated = read_patch(current, text)
    edits = {p: v for p, v in updated.items() if v != base.get(p)}
    if (set(updated) - set(current)) & set(base):
        raise PatchError("an existing module was not selected for reading")
    if (not edits or len(edits) > 32 or sum(map(size, edits.values())) > 48000
            or any(not v.strip() or not p.isascii() for p, v in edits.items())):
        raise PatchError("submit nonempty changed Python modules totaling at most 48000 bytes")
    return updated, edits


def solve(case, exchange):
    """One first attempt, at most two repairs, one independent test writer. No hidden feedback."""
    request, base = case["message"], case["base"]

    def ask(kind, system, prompt):
        answer = exchange(dict(kind=kind, system=system, prompt=prompt))
        return "" if answer["reason"] == "length" else answer["reply"]

    def check(kind, edits, tests=None):
        return exchange(dict(kind=kind, edits=edits, tests=tests))

    current = select(base, request, ask)
    original = listing(current)
    intro = "Request\n" + request + "\n\nPackage inventory\n" + inventory(base)
    best, problem, tests, status = {}, "", None, "format"
    for turn in range(TURNS):
        text = ask("code" if not turn else "repair", CODE,
                   intro + "\n\nCurrent files\n" + listing(current) + problem)
        try:
            current, edits = apply(base, current, text)
        except (ValueError, RecursionError, OverflowError) as exc:
            problem = f"\n\nLast patch refused, files unchanged. {exc}\n" + text[-2000:]
            continue
        regression = check("regression", edits)
        if not regression["passed"]:
            if not best:
                status = "regression_failed"
            problem = "\n\nFix this regression on the current files\n" + regression["detail"]
            continue
        best = edits
        if tests is None:
            tests = suite(ask("tests", TEST, intro + "\n\nOriginal files\n" + original), request)
            if not tests:
                return dict(terminal="no_suite", edits=best)
            control = check("control", {}, tests)
            if control["passed"] or not control["test_failure"]:
                return dict(terminal="weak_suite", edits=best)
        result = check("spec", edits, tests)
        if result["passed"]:
            return dict(terminal="verified", edits=edits)
        status = "spec_failed"
        problem = ("\n\nAn independently written check failed. Check it against the request before repairing the code.\n"
                   + tests[:4000] + "\n" + result["detail"])
    return dict(terminal=status, edits=best)


def step(case, history):
    """Reconstruct the next request from public responses only. The host checks the full transcript on replay."""
    previous = iter(history)

    class Pending(Exception):
        pass

    def exchange(request):
        item = next(previous, None)
        if item is None:
            raise Pending(request)
        if item["request"] != fingerprint(request):
            raise ValueError("request mismatch")
        return item["response"]

    try:
        answer = solve(case, exchange)
    except Pending as pending:
        return pending.args[0]
    if next(previous, None) is not None:
        raise ValueError("unexpected extra event")
    return dict(kind="done", **answer)


if __name__ == "__main__":
    packet = json.load(sys.stdin)
    with open(sys.argv[1], "x") as output:
        json.dump(step(packet["case"], packet["history"]), output)
