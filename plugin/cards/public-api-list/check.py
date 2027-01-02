"""public-api-list's checker: the scanned and skipped counts are recounted, each Python file's public names are found again
by the ast (compared in full when the report omits nothing), and every other row must name itself on its line with the
visibility its language gives it. Other languages' rows are not re-found in full, so a public declaration they missed
would pass here (the repo check compares the list by hand)."""
import ast
import os
import re

from cardkit import fail, read_input

LANG = {".py": "python", ".pyi": "python", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js",
        ".tsx": "js", ".go": "go", ".rs": "rust", ".java": "clike", ".cs": "clike", ".kt": "kotlin", ".kts": "kotlin",
        ".swift": "swift"}
inp = read_input()
facts, files = inp["facts"], inp["files"]
if not isinstance(facts, dict):
    fail("the report isn't an object")
def module_stmts(body):
    """Module-level statements, those under an if, for, while, with or try included, not inside a def or class."""
    for st in body:
        yield st
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for field in ("body", "orelse", "finalbody"):
            yield from module_stmts(getattr(st, field, None) or [])
        for h in getattr(st, "handlers", None) or []:
            yield from module_stmts(h.body)


def target_names(t):
    if isinstance(t, ast.Name):
        return [t.id]
    if isinstance(t, (ast.Tuple, ast.List)):
        return [n for e in t.elts for n in target_names(e)]
    if isinstance(t, ast.Starred):
        return target_names(t.value)
    return []


scanned = skipped = 0
py_want = {}  # file -> sorted [(line, kind, name)] of its public top-level Python names, by the ast
texts = {}  # file -> its lines, for the files the scope reads as text
for rel in files:
    lang = LANG.get(os.path.splitext(rel)[1].lower())
    with open(rel, "rb") as fh:
        data = fh.read()
    try:
        text = None if (lang is None or b"\x00" in data) else data.decode("utf-8")
    except UnicodeDecodeError:
        text = None
    if text is None:
        skipped += 1
        continue
    scanned += 1
    texts[rel] = text.split("\n")
    if lang != "python":
        continue
    want = []
    for st in module_stmts(ast.parse(text, filename=rel).body):
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not st.name.startswith("_"):
            want.append((st.lineno, "class" if isinstance(st, ast.ClassDef) else "function", st.name))
        elif isinstance(st, ast.Assign):
            want += [(st.lineno, "variable", n) for t in st.targets for n in target_names(t) if not n.startswith("_")]
        elif isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name) and not st.target.id.startswith("_"):
            want.append((st.lineno, "variable", st.target.id))
    py_want[rel] = sorted(want)
if facts.get("scanned") != scanned or facts.get("skipped") != skipped:
    fail(f"the report says scanned {facts.get('scanned')} and skipped {facts.get('skipped')}; the files give "
         f"{scanned} and {skipped}")
rows = facts.get("declarations") or []
for r in rows:
    rel, ln, name = r.get("file"), r.get("line"), str(r.get("name"))
    if rel not in texts or not isinstance(ln, int) or not 1 <= ln <= len(texts[rel]):
        fail(f"{rel!r} line {ln} is a row of a file the scope doesn't hold")
    line = texts[rel][ln - 1]
    lang = LANG[os.path.splitext(rel)[1].lower()]
    if r.get("kind") != "export" and not re.search(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])", line):
        fail(f"{rel} line {ln} doesn't name {name!r}")
    if lang == "python" and name.startswith("_"):
        fail(f"{rel} line {ln}: {name!r} is private by its underscore")
    if lang == "js" and r.get("kind") != "export" and not line.lstrip().startswith("export"):
        fail(f"{rel} line {ln} isn't an export")
    if lang == "go" and not name[:1].isupper():
        fail(f"{rel} line {ln}: {name!r} isn't capitalised")
    if lang == "rust" and not re.match(r"\s*pub\s", line):
        fail(f"{rel} line {ln} isn't a pub item")
    if lang in ("clike", "swift") and not re.search(r"\b(public|open)\b", line):
        fail(f"{rel} line {ln} isn't public")
    if lang == "kotlin" and re.search(r"\b(private|internal|protected)\b", line):
        fail(f"{rel} line {ln} isn't public in Kotlin")
if facts.get("omitted") == 0:
    for rel, want in py_want.items():
        have = sorted((r.get("line"), r.get("kind"), r.get("name")) for r in rows if r.get("file") == rel
                      and LANG[os.path.splitext(rel)[1].lower()] == "python")
        if have != want:
            fail(f"{rel}: the report's python names {have} differ from the ast's {want}")
