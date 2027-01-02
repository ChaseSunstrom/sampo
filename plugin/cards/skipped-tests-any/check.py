"""skipped-tests-any's checker: each row's line is a marked line of its file's language that names the marker and reason it
says, and the total is a fresh count of the marked lines across the scope."""
import glob
import os
import re

from cardkit import fail, read_input, utf8_text

PY, JS, GO, RUST = (".py", ".pyi"), (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"), (".go",), (".rs",)
JVM, RUBY = (".java", ".kt", ".kts"), (".rb",)
RULES = [
    (PY, r"^\s*@pytest\.mark\.(skip|skipif|xfail)\b", "pytest.mark.{1}", r"""reason\s*=\s*['"]([^'"]*)['"]"""),
    (PY, r"^\s*@unittest\.(skip|skipIf|skipUnless|expectedFailure)\b", "unittest.{1}",
     r"^\s*@unittest\.skip\(\s*['\"]([^'\"]*)['\"]"),
    (PY, r"\b(pytest\.skip|self\.skipTest)\(", "{1}()", r"""['"]([^'"]*)['"]"""),
    (JS, r"\b(it|test|describe)\.skip\s*\(", "{1}.skip", None),
    (JS, r"\b(xit|xtest|xdescribe)\s*\(", "{1}", None),
    (JS, r"\b(it|test)\.todo\s*\(", "{1}.todo", None),
    (GO, r"\b(t|b|tb)\.Skip(?:f|Now)?\(", "{1}.Skip", r"""['"]([^'"]*)['"]"""),
    (RUST, r"^\s*#\[ignore\b", "#[ignore]", r"""#\[ignore\s*=\s*"([^"]*)"\]"""),
    (JVM, r"^\s*@(Disabled|Ignore)\b", "@{1}", r"""['"]([^'"]*)['"]"""),
    (RUBY, r"^\s*(xit|xdescribe|xcontext|xexample|pending|skip)(?=\s*(?:[\"'(]|do\b|$))", "{1}",
     r"""['"]([^'"]*)['"]"""),
]
inp = read_input()
facts, root = inp["facts"], inp["inputs"]["root"]
if not isinstance(facts, dict) or not isinstance(facts.get("skips"), list) or not isinstance(facts.get("total"), int) \
        or not isinstance(facts.get("omitted"), int) or not isinstance(facts.get("by_marker"), dict):
    fail("the skip list isn't an object with skips, total, by_marker and omitted")
names = sorted(p for p in glob.glob("**/*", recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))


def fits(ext, ln):
    """(marker, reason) of the first rule that marks this line for this extension, else None."""
    for exts, rx, marker, reason_rx in RULES:
        if ext not in exts:
            continue
        m = re.search(rx, ln)
        if m:
            rm = re.search(reason_rx, ln) if reason_rx else None
            return (marker.replace("{1}", m.group(1)) if "{1}" in marker else marker), (rm.group(1) if rm else "")
    return None


for r in facts["skips"]:
    f, n = r.get("file"), r.get("line")
    if f not in names or not isinstance(n, int):
        fail(f"a row names {f!r}, which is no file in the scope, or has no line")
    text = utf8_text(f)
    lines = text.split("\n") if text is not None else []
    if not 1 <= n <= len(lines):
        fail(f"{f} line {n} is outside the file")
    got = fits(os.path.splitext(f)[1].lower(), lines[n - 1])
    if got is None:
        fail(f"{f} line {n} is no skip, pending or ignore marker: {lines[n - 1].strip()[:80]!r}")
    if got != (r.get("marker"), r.get("reason")):
        fail(f"{f} line {n} gives marker and reason {got}; the row says {(r.get('marker'), r.get('reason'))}")
marked, by = [], {}
for f in names:
    text = utf8_text(f)
    if text is None:
        continue
    ext = os.path.splitext(f)[1].lower()
    for i, ln in enumerate(text.split("\n"), 1):
        got = fits(ext, ln)
        if got is not None:
            marked.append((f, i))
            by[got[0]] = by.get(got[0], 0) + 1
if facts["omitted"] != max(0, len(marked) - 300):
    fail(f"{max(0, len(marked) - 300)} rows are omitted; the report says omitted {facts['omitted']}")
if len(marked) != facts["total"] or [(r["file"], r["line"]) for r in facts["skips"]] != marked[:300]:
    fail(f"the scope holds {len(marked)} marked lines; the report lists {len(facts['skips'])} of {facts['total']}")
if facts["by_marker"] != dict(sorted(by.items())):
    fail(f"the markers say {facts['by_marker']}; the files give {dict(sorted(by.items()))}")
