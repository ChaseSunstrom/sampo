"""tests-for's checker (T-10327): every test name sits at its line in a test file of the worktree, every run command
names that file, every use names the symbol at its line, and no test file that uses a symbol in a test, or that
mirrors or imports a source file, is missing. Check test boundaries from the grammar and lines with an independent token scan."""
import ast
import io
import os
import shlex
import tokenize

from cardkit import fail, read_input, source, utf8_text

LIMIT_FILES = 30  # gen.py's LIMIT_FILES: the files listed per call, in sorted order
inp = read_input()
facts, files = inp["facts"], set(inp["files"])
inputs = inp["inputs"]
files_in, symbols = inputs.get("files") or [], inputs.get("symbols") or []
if not isinstance(facts, dict):
    fail("the result isn't an object")
rows = facts.get("tests")
if not isinstance(rows, list):
    fail("the result has no tests list")


def is_test_file(rel):
    base = os.path.basename(rel)
    return base == "tests.py" or base.startswith("test_") or base.endswith("_test.py") or "tests" in rel.split("/")[:-1] \
        or "test" in rel.split("/")[:-1]


def stem(rel):
    return os.path.basename(rel).rsplit(".", 1)[0]


def test_defs(tree):
    """Identify the exact owner of each reported line, including inline suites, decorators and local helpers."""
    found, pending = {}, [tree]
    while pending:
        n = pending.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if n.name.startswith("test"):
                found[n.lineno, n.name] = n
            continue  # local defs cannot be targeted by a run command
        pending.extend(ast.iter_child_nodes(n))
    return found


def symbol_refs(node):
    """A NAME token in a keyword label, comment or import alias is not a reference."""
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and n.id in wanted:
            yield n.id, n.lineno
        elif isinstance(n, ast.Attribute) and n.attr in wanted:
            yield n.attr, n.end_lineno


def tokens(text, rel):
    """Independently confirm all uses against one lexical index per listed file."""
    try:
        return {(t.string, t.start[0]) for t in tokenize.generate_tokens(io.StringIO(text).readline)
                if t.type == tokenize.NAME and t.string in wanted}
    except (tokenize.TokenError, SyntaxError) as e:
        fail(f"{rel} doesn't tokenize: {e}")


def imports(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.ImportFrom) and node.module:
                yield node.module.split(".")[-1], node.lineno
            for alias in node.names:
                yield alias.name.split(".")[-1], node.lineno


wanted = set(symbols)
listed = {}
for row in rows:
    if not isinstance(row, dict) or not isinstance(row.get("file"), str) or not isinstance(row.get("cases"), list):
        fail("a test file row needs file, cases and run")
    rel = row["file"]
    if rel not in files:
        fail(f"{rel!r} isn't a Python file of the worktree")
    listed[rel] = row
    text = source(rel).removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    try:
        tree = ast.parse(text, filename=rel)
    except SyntaxError as e:
        fail(f"{rel} doesn't parse: {e}")
    functions = test_defs(tree)
    classes = [c for c in ast.walk(tree) if isinstance(c, ast.ClassDef)]
    names = tokens(text, rel) if wanted else set()
    if "case_count" in row:
        mirror = any(stem(rel) in (f"test_{stem(src)}", f"{stem(src)}_test") for src in files_in)
        matches = len(functions) if mirror else sum(any(symbol_refs(test)) for test in functions.values())
        if facts.get("truncated") is not True or row["case_count"] != matches or not 0 < len(row["cases"]) < matches:
            fail(f"{rel}: a cut case list must report the actual {matches} matches")
    run = row.get("run")
    if isinstance(run, str):
        try:
            parts = shlex.split(run)
        except ValueError:
            fail(f"{rel}: the run command {run!r} doesn't parse as a shell command")
        if len(parts) > 1 and parts[1].endswith("run.py") and parts[1] not in files:
            fail(f"{rel}: the run command names {parts[1]!r}, which isn't a file of the worktree")
    for case in row["cases"]:
        if not isinstance(case, dict) or not isinstance(case.get("line"), int) or not isinstance(case.get("name"), str):
            fail(f"{rel}: a test case needs name and line")
        n, name = case["line"], case["name"]
        test = functions.get((n, name))
        if test is None:
            fail(f"{rel} has no def {name} at line {n}")
        if case.get("class"):
            if not any(c.name == case["class"] and c.lineno < n <= c.end_lineno for c in classes):
                fail(f"{rel}: test {name} at line {n} has no class {case['class']} above it")
        refs = set(symbol_refs(test)) if wanted else set()
        for use in case.get("uses") or []:
            sym, _, at = str(use).partition("@")
            if not at.isdecimal() or (sym, int(at)) not in names:
                fail(f"{rel} line {at} doesn't use {sym!r}, which the result claims")
            if (sym, int(at)) not in refs:
                fail(f"{rel} line {at} uses {sym!r} outside {name}")
        cmd = str(case.get("run", ""))
        dotted = rel.rsplit(".", 1)[0].replace("/", ".")
        if shlex.quote(rel) not in cmd and dotted not in cmd and f"{stem(rel)}" not in cmd:
            fail(f"{rel}: the run command {cmd!r} doesn't name the file")

# completeness: a test file that uses a symbol inside a test, or imports or mirrors a source file, is listed.
# When the result was cut at LIMIT_FILES, the files sorting after the last listed one are past the cut it names.
cut_after = rows[-1]["file"] if rows and facts.get("truncated") is True and len(rows) >= LIMIT_FILES else None
for rel in sorted(files):
    if not is_test_file(rel) or rel in listed or (cut_after is not None and rel > cut_after):
        continue
    text = utf8_text(rel)
    if text is None:  # not UTF-8: gen.py names it as skipped
        continue
    try:
        tree = ast.parse(text.removeprefix("\ufeff"), filename=rel)
    except SyntaxError:
        if not any(msg.startswith(f"{rel} line ") for msg in facts.get("skipped", [])):
            fail(f"{rel} doesn't parse and isn't named as skipped")
        continue
    functions = test_defs(tree)
    if not functions:
        continue
    if wanted:
        for test in functions.values():
            for sym, line in symbol_refs(test):
                fail(f"{rel} uses {sym!r} in a test (line {line}), and the result misses that file")
    if files_in:
        imported = dict(imports(tree))
        for src in files_in:
            s = stem(src)
            if stem(rel) in (f"test_{s}", f"{s}_test"):
                fail(f"{rel} is the test module of {src}, and the result misses it")
            if s in imported:
                fail(f"{rel} imports {s} (line {imported[s]}), and the result misses that file")
