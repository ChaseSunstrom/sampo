"""tests-for (T-10327): the test files, test names and run commands that cover a source file or a symbol. A test file
mirrors a source file (test_<stem>.py or <stem>_test.py) or imports it; a test covers a symbol when its body uses the
name. Read-only: it parses the worktree's test files and runs nothing."""
import ast
import difflib
import json
import keyword
import os
import shlex

from cardkit import defs, emit, fail, read_input, utf8_text

BUDGET = 60_000  # cardkit.emit serializes as ASCII JSON. Stay below the runner's 64 KiB capture limit.
LIMIT_FILES, LIMIT_CASES = 30, 40  # test files listed per call; test names per file
inp = read_input()
files_in = inp["inputs"].get("files") or []
symbols = inp["inputs"].get("symbols") or []
if not files_in and not symbols:
    fail("give files or symbols: the source files, or the names of functions, methods or classes, whose tests you want")
worktree = set(inp["files"])
for rel in files_in:
    if rel not in worktree:
        fail(f"{rel!r} isn't a Python file of the worktree")
for s in symbols:
    if keyword.iskeyword(s):
        fail(f"{s!r} is a Python keyword, not a name: give the function's, method's or class's name")


def is_test_file(rel):
    base = os.path.basename(rel)
    return rel.endswith((".py", ".pyi")) and (
        base == "tests.py" or base.startswith("test_") or base.endswith("_test.py")
        or "tests" in rel.split("/")[:-1] or "test" in rel.split("/")[:-1])


def stem(rel):
    return os.path.basename(rel).rsplit(".", 1)[0]


def tests_of(tree):
    """Collect addressable tests. A local function or class can only be reached through its enclosing test."""
    out, local, classes = [], set(), []
    for _, node, parent in defs(tree):
        if parent in local or isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef)):
            local.add(node)
        elif isinstance(node, ast.ClassDef):
            classes.append(node)
        elif node.name.startswith("test"):
            out.append((node.name, parent.name if parent else None, node))
    return out, classes


def uses(node, wanted):
    """Collect all requested names together. An attribute ends on the member's line even on a wrapped call."""
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and n.id in wanted:
            yield n.id, n.lineno
        elif isinstance(n, ast.Attribute) and n.attr in wanted:
            yield n.attr, n.end_lineno


def run_command(rel, cls, name, runner_dir, style):
    """The exact command that runs one test (or the whole file when name is None). Every path and name is shell-quoted:
    a test file's name may hold shell syntax, and the agent runs this line as written."""
    q = shlex.quote
    target = f"{cls}.{name}" if cls and name else (name or None)
    if runner_dir is not None:  # the repo's own runner: plugin/tests/run.py NAME -k TEST
        return f"python3 {q(os.path.join(runner_dir, 'run.py'))} {q(stem(rel))}" + (f" -k {q(target)}" if target else "")
    if style == "pytest":
        ident = rel + (f"::{cls}" if cls else "") + (f"::{name}" if name else "")
        return f"python3 -m pytest {q(ident)}"
    dotted = rel.rsplit(".", 1)[0].replace("/", ".") + (f".{cls}" if cls else "") + (f".{name}" if name else "")
    return f"python3 -m unittest {q(dotted)}"


def runner_for(rel):
    """The directory of the repo's run.py that holds this test file, or None."""
    d = os.path.dirname(rel)
    return d if os.path.join(d, "run.py") in worktree or (not d and "run.py" in worktree) else None


test_files = sorted(f for f in worktree if is_test_file(f))
test_stems = {stem(f): f for f in test_files}
skipped = []
found = {}  # rel -> {"why": [...], "cases": {(line): {...}}}
wanted = set(symbols)
for rel in test_files:
    text = utf8_text(rel)
    if text is None:  # not UTF-8: named as skipped, the other files still count
        skipped.append(f"{rel}: isn't UTF-8 text")
        continue
    try:
        tree = ast.parse(text.removeprefix("\ufeff"), filename=rel)
    except SyntaxError as e:
        skipped.append(f"{rel} line {e.lineno}: {e.msg}")
        continue
    cases, classes = tests_of(tree)
    imported = set()
    for n in ast.walk(tree) if files_in else ():
        if isinstance(n, ast.ImportFrom):
            imported.add((n.module or "").rsplit(".", 1)[-1])
            imported.update(a.name for a in n.names)
        elif isinstance(n, ast.Import):
            imported.update(a.name.rsplit(".", 1)[-1] for a in n.names)
    why, mark = [], {}
    for src in files_in:
        s = stem(src)
        if stem(rel) in (f"test_{s}", f"{s}_test"):  # the mirror: all its tests cover the file
            why.append(f"test module of {src}")
            mark.update({c[2].lineno: None for c in cases})
        elif s in imported:  # an importer: named as a file, its tests not listed one by one
            why.append(f"imports {s} ({src})")
    if wanted:
        matched = set()
        for _, _, node in cases:
            hits = set(uses(node, wanted))
            if hits:
                matched.update(sym for sym, _ in hits)
                mark[node.lineno] = sorted(f"{sym}@{line}" for sym, line in hits)
        why.extend(f"uses {sym}" for sym in dict.fromkeys(symbols) if sym in matched)
    if not why:
        continue
    unit = any("TestCase" in ast.unparse(b).rsplit(".", 1)[-1] for c in classes for b in c.bases)
    style = "unittest" if unit else "pytest"
    found[rel] = {"why": why, "style": style, "cases": [(name, cls, node.lineno, mark[node.lineno])
                                                          for name, cls, node in cases if node.lineno in mark]}

rows = []
for rel in sorted(found)[:LIMIT_FILES]:
    f = found[rel]
    rd = runner_for(rel)
    cases = []
    for name, cls, line, uses_ in f["cases"][:LIMIT_CASES]:
        cases.append({"name": name, "class": cls, "line": line, "in": f"{cls}.{name}" if cls else name,
                      "uses": uses_ or [], "run": run_command(rel, cls, name, rd, f["style"])})
    rows.append({"file": rel, "style": f["style"], "why": f["why"], "run": run_command(rel, None, None, rd, f["style"]),
                 "cases": cases})

# no test for an input: the test module whose name is closest to it (for a symbol, to its name), or None
nearest = {}
for rel in files_in:
    if not any(w in (f"test module of {rel}", f"imports {stem(rel)} ({rel})") for r in found.values() for w in r["why"]):
        near = difflib.get_close_matches(stem(rel), list(test_stems), n=1, cutoff=0.0)
        nearest[rel] = test_stems[near[0]] if near else None
for sym in symbols:
    if not any(f"uses {sym}" in r["why"] for r in found.values()):
        near = difflib.get_close_matches(sym, list(test_stems), n=1, cutoff=0.0)
        nearest[sym] = test_stems[near[0]] if near else None


def result(limit):
    """Keep each file and its run command. When case lists are cut, show how many matches the file had."""
    shown, covered = [], []
    truncated = len(found) > LIMIT_FILES
    for row in rows:
        name = row["file"]
        count = len(found[name]["cases"])
        if count > limit:
            truncated = True
            row = dict(row, cases=row["cases"][:limit], case_count=count)
        shown.append(row)
        detail = ("1 test" if count == 1 else f"{count} tests") if count else "imports it"
        covered.append(f"{name} ({detail})")
    summary = ("tests for " + ", ".join(files_in + symbols) + ": " + (", ".join(covered) if covered else "none found")
               + ("; no test for " + ", ".join(f"{k} (nearest module {v})" if v else f"{k} (no test module)"
                                               for k, v in nearest.items()) if nearest else "")
               + (", cut at the limits" if truncated else "") + (f"; {len(skipped)} file(s) don't parse" if skipped else ""))
    return {"tests": shown, "nearest": nearest, "truncated": truncated, "skipped": skipped, "summary": summary}


limit = LIMIT_CASES
while limit:
    facts = result(limit)
    if len(json.dumps(facts)) <= BUDGET:
        emit(facts)
        break
    limit //= 2
else:
    fail("the matching test files exceed the result limit even with one case per file, try fewer inputs")
