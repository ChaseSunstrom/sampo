"""skipped-tests-any: the tests a folder or glob marks as skipped, pending, expected to fail, disabled or ignored, each with its
file, line, marker, reason and test name where the line gives one. Python: pytest.mark.skip, skipif and xfail; unittest skip,
skipIf, skipUnless and expectedFailure; pytest.skip() and skipTest() calls. JS and TS: it.skip, test.skip, describe.skip,
xit, xtest, xdescribe and it.todo. Go: t.Skip, t.Skipf, t.SkipNow. Rust: #[ignore]. Java and Kotlin: @Disabled and @Ignore.
Ruby RSpec: xit, xdescribe, xcontext, xexample, pending and skip. A reason is the text the marker itself gives, else empty."""
import glob
import os
import re

from cardkit import emit, fail, read_input, utf8_text

ROWS = 300  # rows the facts keep (the rest are counted in omitted)
PY, JS, GO, RUST = (".py", ".pyi"), (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"), (".go",), (".rs",)
JVM, RUBY = (".java", ".kt", ".kts"), (".rb",)
FIRST = r"""['"]([^'"]*)['"]"""  # the first quoted string on the line
KEYWORD = r"""reason\s*=\s*['"]([^'"]*)['"]"""
NAME = {"py": re.compile(r"^\s*(?:async\s+)?(?:def|class)\s+(\w+)"), "rs": re.compile(r"\bfn\s+(\w+)"),
        "jvm": re.compile(r"(\w+)\s*\(")}
# (extensions, line pattern, marker ({1} is its first group), reason pattern or None, test name: FIRST, NEXTDEF or None)
RULES = [
    (PY, r"^\s*@pytest\.mark\.(skip|skipif|xfail)\b", "pytest.mark.{1}", KEYWORD, "NEXTDEF"),
    (PY, r"^\s*@unittest\.(skip|skipIf|skipUnless|expectedFailure)\b", "unittest.{1}",
     r"^\s*@unittest\.skip\(\s*['\"]([^'\"]*)['\"]", "NEXTDEF"),
    (PY, r"\b(pytest\.skip|self\.skipTest)\(", "{1}()", FIRST, None),
    (JS, r"\b(it|test|describe)\.skip\s*\(", "{1}.skip", None, FIRST),
    (JS, r"\b(xit|xtest|xdescribe)\s*\(", "{1}", None, FIRST),
    (JS, r"\b(it|test)\.todo\s*\(", "{1}.todo", None, FIRST),
    (GO, r"\b(t|b|tb)\.Skip(?:f|Now)?\(", "{1}.Skip", FIRST, None),
    (RUST, r"^\s*#\[ignore\b", "#[ignore]", r"""#\[ignore\s*=\s*"([^"]*)"\]""", "NEXTDEF"),
    (JVM, r"^\s*@(Disabled|Ignore)\b", "@{1}", FIRST, "NEXTDEF"),
    (RUBY, r"^\s*(xit|xdescribe|xcontext|xexample|pending|skip)(?=\s*(?:[\"'(]|do\b|$))", "{1}", FIRST, None),
]


def kind_of(ext):
    return "py" if ext in PY else "rs" if ext in RUST else "jvm" if ext in JVM else None


def next_def(lines, i, ext):
    """The name of the def, fn or method the marker on lines[i] sits on: the first non-annotation line after it that names one."""
    rx = NAME[kind_of(ext)]
    for x in lines[i + 1:i + 8]:
        if x.lstrip().startswith("@"):
            continue
        m = rx.search(x)
        if m:
            return m.group(1)
    return ""


def scan(name, text):
    ext = os.path.splitext(name)[1].lower()
    lines, out = text.split("\n"), []
    for i, ln in enumerate(lines):
        for exts, rx, marker, reason_rx, name_rx in RULES:
            if ext not in exts:
                continue
            m = re.search(rx, ln)
            if not m:
                continue
            rm = re.search(reason_rx, ln) if reason_rx else None
            if name_rx == "NEXTDEF":
                test = next_def(lines, i, ext)
            elif name_rx == FIRST:
                tm = re.search(FIRST, ln)
                test = tm.group(1) if tm else ""
            else:
                test = ""
            out.append({"file": name, "line": i + 1,
                        "marker": marker.replace("{1}", m.group(1)) if "{1}" in marker else marker,
                        "reason": rm.group(1) if rm else "", "test": test})
            break  # the first rule that fits a line names it
    return out


inp = read_input()["inputs"]
root = inp["root"]
names = sorted(p for p in glob.glob("**/*", recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))
if not names:
    fail(f"no file in the worktree matches {root!r}")
rows = []
for name in names:
    text = utf8_text(name)
    if text is not None:
        rows += scan(name, text)
by_marker = {}
for r in rows:
    by_marker[r["marker"]] = by_marker.get(r["marker"], 0) + 1
emit({"root": root, "total": len(rows), "by_marker": dict(sorted(by_marker.items())), "skips": rows[:ROWS],
      "omitted": max(0, len(rows) - ROWS)})
