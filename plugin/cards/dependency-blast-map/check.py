"""dep-blast's checker: the depth-1 dependents are exactly the direct importers, each direct line is an import naming the
target, each deeper file imports something one level up, and the counts add up."""
import ast
import os
import posixpath
import re

from cardkit import fail, read_input

IMPORT_WORD = re.compile(r"\b(import|from|require)\b")
RELATIVE_SPEC = re.compile(r"""['"]\.{1,2}(/[^'"]*)?['"]""")


def stem_of(p):
    stem = posixpath.splitext(posixpath.basename(p))[0]
    return posixpath.basename(posixpath.dirname(p)) if stem in ("__init__", "index") else stem


def is_package_file(p):
    return posixpath.splitext(posixpath.basename(p))[0] in ("__init__", "index")


def imports_target(p, n, raw, lines, spec, target, stem):
    """Whether the import that starts at line n of p reaches the target. A statement may run over several lines, and a
    relative import of a package names the package by no word, so the module tree or the specifier is read instead."""
    if p.endswith(".py"):
        try:
            tree = ast.parse(raw)
        except (SyntaxError, ValueError):
            return False
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)) and node.lineno == n:
                text = ast.unparse(node)
                return text == spec and (bool(re.search(rf"\b{re.escape(stem)}\b", text))
                                         or (getattr(node, "level", 0) > 0 and is_package_file(target)))
        return False
    line = lines[n - 1]
    if not IMPORT_WORD.search(line):
        return False
    return bool(re.search(rf"\b{re.escape(stem)}\b", line)) or (is_package_file(target) and bool(RELATIVE_SPEC.search(line)))


inp = read_input()
facts, raw = inp["facts"], inp["inputs"]
target = posixpath.normpath(raw["path"])
depth = raw.get("depth", 2)
if not isinstance(facts, dict):
    fail("the blast map isn't an object")
if facts.get("path") != target or facts.get("depth") != depth:
    fail(f"the map is for {facts.get('path')!r} at depth {facts.get('depth')}; the request was {target!r} at depth {depth}")
if not os.path.isfile(target):
    fail(f"{target} isn't a file in the worktree")
direct, deps, counts, skipped = (facts.get(k) for k in ("direct", "dependents", "counts", "skipped"))
if not isinstance(direct, list) or not isinstance(deps, list) or not isinstance(skipped, list) \
        or not isinstance(counts, dict):
    fail("the map lacks its direct, dependents, counts or skipped fields")

for s in skipped:
    if not isinstance(s, str) or not os.path.isfile(s):
        fail(f"skipped entry {s!r:.120} isn't a file")

level = {}
for d in deps:
    p, k = (d.get(x) if isinstance(d, dict) else None for x in ("path", "depth"))
    if not isinstance(p, str) or not isinstance(k, int) or isinstance(k, bool) or not 1 <= k <= depth:
        fail(f"dependent {d!r:.120} lacks a path or a depth from 1 to {depth}")
    if p in level or p == target or not os.path.isfile(p):
        fail(f"{p!r} is repeated, is the target, or isn't a file in the worktree")
    level[p] = k

stem = stem_of(target)
direct_files = set()
for e in direct:
    p, n = (e.get(k) if isinstance(e, dict) else None for k in ("path", "line"))
    if not isinstance(p, str) or not isinstance(n, int) or isinstance(n, bool) or not os.path.isfile(p):
        fail(f"direct entry {e!r:.120} lacks a file or a line")
    with open(p, encoding="utf-8", errors="replace") as fh:
        raw = fh.read()
    lines = raw.splitlines()
    if not 1 <= n <= len(lines):
        fail(f"{p} has no line {n}")
    if level.get(p) != 1:
        fail(f"{p} imports {target} at line {n} but isn't listed at depth 1")
    if not imports_target(p, n, raw, lines, e.get("import"), target, stem):
        fail(f"{p}:{n} isn't an import of {stem}: {lines[n - 1].strip()[:80]!r}")
    direct_files.add(p)
if {p for p, k in level.items() if k == 1} != direct_files:
    fail("the depth-1 dependents aren't exactly the files that import the target directly")

texts = {}


def text_of(p):
    if p not in texts:
        with open(p, encoding="utf-8", errors="replace") as fh:
            texts[p] = fh.read()
    return texts[p]


for p, k in level.items():
    if k < 2:
        continue
    above_files = [q for q, j in level.items() if j == k - 1]
    if any(is_package_file(q) for q in above_files):
        continue  # a relative import of a package names it by no word
    above = [stem_of(q) for q in above_files]
    if not any(re.search(rf"\b{re.escape(s)}\b", text_of(p)) for s in above):
        fail(f"{p} is listed at depth {k} but imports nothing at depth {k - 1}")

if counts.get("total") != len(level):
    fail(f"the total says {counts.get('total')} dependents; the list has {len(level)}")
by = counts.get("by_depth")
if not isinstance(by, dict):
    fail("the counts lack by_depth")
for k in range(1, depth + 1):
    have = sum(1 for j in level.values() if j == k)
    if by.get(str(k)) != have:
        fail(f"depth {k} is said to hold {by.get(str(k))} dependents; the list has {have}")
