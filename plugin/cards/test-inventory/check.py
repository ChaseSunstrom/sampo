"""test-inventory's checker: a fresh pass over the scope's files (gen.py's reading, run again on the snapshot), then every
fact is compared with it: each row, the totals, and how many rows were left out."""
import glob
import os
import re

from cardkit import fail, read_input, utf8_text

ROWS = 300
JS = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx")
PY_TEST = re.compile(r"^\s*(?:async\s+)?def\s+test\w*\s*\(")
JS_TEST = re.compile(r"^\s*(?:it|test)(?:\.only)?\s*\(")
GO_TEST = re.compile(r"^func\s+Test(?!Main\b)(?![a-z])\w*\s*\(")
RUST_TEST = re.compile(r"^\s*#\[(?:[\w:]*::)?test\b")
JUNIT = re.compile(r"^\s*@(?:Parameterized|Repeated)?Test\b")
RSPEC = re.compile(r"^\s*it(?:\s|\()")
PY_SKIP = re.compile(r"^\s*(?:@(?:pytest\.mark\.|unittest\.|mark\.)?skip\b|pytestmark\s*=\s*(?:pytest\.)?mark\.skip\b)")
PY_SKIP_CALL = re.compile(r"^\s*(?:pytest\.skip|self\.skipTest)\(")
PY_DECL = re.compile(r"^\s*(?:async\s+)?(?:def|class)\s")
PY_HEAD_END = re.compile(r"\)\s*(?:->[^:]*)?:")
JS_SKIP_BLOCK = re.compile(r"^\s*(?:describe\.skip|xdescribe)\s*\(")
RSPEC_SKIP_BLOCK = re.compile(r"^\s*x(?:describe|context)\b")
RSPEC_SKIP_LINE = re.compile(r"[,(]\s*skip:\s*(?!false|nil)")
RSPEC_SKIP_CALL = re.compile(r"^\s*(?:skip|pending)\b(?=\s*(?:[\"'(]|$))")
GO_SKIP = re.compile(r"^\t\w+\.Skip(?:f|Now)?\(")
GO_ONE_LINE_SKIP = re.compile(r"\{\s*\w+\.Skip(?:f|Now)?\(")
RUST_IGNORE = re.compile(r"^\s*(?:#\[[^\]]*\]\s*)*#\[ignore\b")
JVM_IGNORE = re.compile(r"^\s*(?:@[\w.]+(?:\([^()]*\))?\s+)*@(?:Disabled|Ignore)\b")
JVM_ANNOTATIONS = re.compile(r"^(?:[ \t]*@[\w.]+(?:\([^()]*\))?)+")
JVM_DECL = re.compile(r"(?<![.\w])(void|fun|class|object)\s+[\w`<]")


def count(lines, rx):
    return sum(1 for ln in lines if rx.match(ln))


def indent(line):
    return len(line) - len(line.lstrip())


def outside(lines, opener):
    below = None
    for ln in lines:
        if below is not None:
            if not ln.strip() or indent(ln) > below:
                continue
            below = None
        if opener.match(ln):
            below = indent(ln)
            continue
        yield ln


def py_live(lines):
    live, below, marked, test = 0, None, False, None
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        ind = indent(ln)
        if below is not None and ind <= below and s[0] not in ")]}":
            below = None
        if test:
            if not test[2]:
                test[2] = bool(PY_HEAD_END.search(s))
            elif ind > test[0]:
                test[1] = ind if test[1] is None else test[1]
                if ind == test[1] and PY_SKIP_CALL.match(ln):
                    live, test = live - 1, None
        if PY_SKIP.match(ln):
            if s.startswith("pytestmark"):
                return 0
            marked = True
        elif PY_DECL.match(ln):
            if s.startswith("class"):
                below = ind if marked and below is None else below
            elif PY_TEST.match(ln) and not marked and below is None:
                live, test = live + 1, [ind, None, bool(PY_HEAD_END.search(s))]
            marked = False
    return live


def go_live(lines):
    live, inside = 0, False
    for ln in lines:
        if GO_TEST.match(ln):
            skipped = bool(GO_ONE_LINE_SKIP.search(ln))
            live, inside = live + (not skipped), not skipped
        elif inside and (ln.startswith("}") or GO_SKIP.match(ln)):
            live, inside = live - bool(GO_SKIP.match(ln)), False
    return live


def rust_live(lines):
    live, tests, ignored = 0, 0, False
    for ln in lines:
        code = ln.split("//")[0]
        ignored = ignored or bool(RUST_IGNORE.match(code))
        tests += bool(RUST_TEST.match(code))
        if re.search(r"\bfn\s+\w+", code):
            live, tests, ignored = live + (0 if ignored else tests), 0, False
    return live + (0 if ignored else tests)


def jvm_live(lines):
    live, tests, ignored, below = 0, 0, False, None
    for ln in lines:
        code = ln.split("//")[0]
        if below is not None and code.strip().startswith("}") and indent(ln) <= below:
            below = None
        ignored = ignored or bool(JVM_IGNORE.match(code))
        tests += bool(JUNIT.match(code))
        decl = JVM_DECL.search(JVM_ANNOTATIONS.sub("", code))
        if decl:
            if decl[1] in ("class", "object"):
                below = indent(ln) if ignored and below is None else below
            elif below is None and not ignored:
                live += tests
            tests, ignored = 0, False
    return live + (0 if ignored or below is not None else tests)


def rspec_live(lines):
    live, opened = 0, False
    for ln in outside(lines, RSPEC_SKIP_BLOCK):
        if not ln.strip():
            continue
        if opened and RSPEC_SKIP_CALL.match(ln):
            live -= 1
        opened = False
        if RSPEC.match(ln) and not RSPEC_SKIP_LINE.search(ln):
            live, opened = live + 1, ln.rstrip().endswith(" do")
    return live


def framework_of(name, text):
    base, ext, lines = os.path.basename(name), os.path.splitext(name)[1], text.split("\n")
    if ext == ".py" and (base.startswith("test_") or base.endswith("_test.py") or base == "tests.py"):
        return ("unittest" if "unittest" in text else "pytest"), py_live(lines)
    if ext in JS and (".test." in base or ".spec." in base or "__tests__" in name.split("/")):
        fw = "vitest" if re.search(r"""from\s+['"]vitest['"]""", text) else "jest"
        return fw, count(outside(lines, JS_SKIP_BLOCK), JS_TEST)
    if name.endswith("_test.go"):
        return "go test", go_live(lines)
    if ext == ".rb" and base.endswith("_spec.rb"):
        return "RSpec", rspec_live(lines)
    if ext in (".java", ".kt", ".kts") and (re.search(r"(Tests?|IT)\.(java|kt|kts)$", base) or "/src/test/" in "/" + name):
        return "JUnit", jvm_live(lines)
    if ext == ".rs" and count(lines, RUST_TEST):
        return "cargo test", rust_live(lines)
    return None


inp = read_input()
facts, root = inp["facts"], inp["inputs"]["root"]
if not isinstance(facts, dict):
    fail("the test inventory isn't an object with files, by_framework, total and omitted")
names = sorted(p for p in glob.glob("**/*", recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))
rows = []
for name in names:
    text = utf8_text(name)
    found = None if text is None else framework_of(name, text)
    if found:
        rows.append({"file": name, "framework": found[0], "tests": found[1]})
by_framework = {}
for r in rows:
    by_framework[r["framework"]] = by_framework.get(r["framework"], 0) + r["tests"]
want = {"root": root, "total": sum(r["tests"] for r in rows), "by_framework": dict(sorted(by_framework.items())),
        "files": rows[:ROWS], "omitted": max(0, len(rows) - ROWS)}
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the inventory differs from the files in {', '.join(bad)}; the files give "
         f"{str({k: want[k] for k in bad})[:400]}")
