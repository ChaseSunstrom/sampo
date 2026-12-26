"""Check Python sites by file, physical line and multiplicity. One token pass finds declarations,
calls and imports. Resolve remaining name tokens against Python syntax only when needed."""
import ast
from bisect import bisect_left
from collections import Counter
import io
import tokenize

from cardkit import fail, read_input, source

inp = read_input()
facts, files, name = inp["facts"], set(inp["files"]), inp["inputs"]["name"]
if not isinstance(facts, dict):
    fail("the result isn't an object")
kinds = ("definitions", "calls", "imports", "references")
LIMIT = 200  # Independently enforce the generator's per-kind limit.
for k in kinds:
    if not isinstance(facts.get(k), list):
        fail(f"the result has no {k} list")
    if len(facts[k]) > LIMIT:
        fail(f"{k} exceeds the {LIMIT}-site limit")
truncated = facts.get("truncated")
if type(truncated) is not bool or (truncated and not any(len(facts[k]) == LIMIT for k in kinds)):
    fail("invalid truncation flag")
skipped = {str(s).split(" line ", 1)[0] for s in facts.get("skipped") or []}
texts, lines_by_file = {}, {}


def contents(rel):
    """Share each file between site checks and the independent token scan."""
    if rel not in texts:
        texts[rel] = source(rel).replace("\r\n", "\n").replace("\r", "\n")
    return texts[rel]


for rel in skipped:
    try:
        compile(contents(rel) if rel in files else "", rel, "exec", dont_inherit=True)
    except SyntaxError:
        continue
    fail(f"the result skips {rel!r} as unparseable, but it parses")
for k in kinds:
    for site in facts[k]:
        rel, n, code = (site.get(x) if isinstance(site, dict) else None for x in ("file", "line", "code"))
        if rel not in files:
            fail(f"{k} site {site!r:.160} names {rel!r}, which isn't a Python file of the worktree")
        if rel not in lines_by_file:
            lines_by_file[rel] = contents(rel).split("\n")
        lines = lines_by_file[rel]
        if type(n) is not int or not 1 <= n <= len(lines):
            fail(f"{rel} has no line {n!r} ({len(lines)} lines)")
        line = lines[n - 1]
        if line.strip()[:200] != str(code).strip():
            fail(f"{rel} line {n} reads {line.strip()[:100]!r}, not {str(code)[:100]!r}")
        if name not in line:
            # Only a declaration prefix can defer its name to the next physical line.
            # The token scan still requires the exact name at this declaration's start.
            if k == "definitions" and line.endswith("\\") and line[:-1].split(None, 2) in (
                    ["def"], ["class"], ["async"], ["async", "def"]):
                continue
            fail(f"{rel} line {n} doesn't hold {name!r}, so it isn't a {k[:-1]} of it")


def import_site(tokens):
    """Consume one import list. Prefer a matching alias to its dotted name, first matching item only."""
    first = match = None
    alias = False
    for t in tokens:
        if t.type == tokenize.NAME:
            if t.string == "as":
                alias = True
            elif not alias or t.string == name:
                # Each dotted component supersedes the previous one.
                match = t.start[0] if t.string == name else None
        elif t.type == tokenize.NEWLINE or (t.type == tokenize.OP and t.string in (",", ";")):
            first = first or match
            if t.string != ",":
                break
            match, alias = None, False
    return first


def uses(text, candidates):
    """A remaining token may be a keyword argument, parameter, pattern capture or actual reference.
    Match callees by their actual parent, including parenthesized calls and class patterns.
    Keep the check independent of the generator's scope traversal. At most one parse per such file within the card limits (2 MiB/file, 32 MiB total).
    """
    todo = [(ast.parse(text), False)]
    while todo:
        node, called = todo.pop()
        # Tokens arrive in line order. Skip statements outside all candidate lines,
        # except decorated declarations, whose AST range starts after their decorators.
        if isinstance(node, ast.stmt) and not getattr(node, "decorator_list", None):
            i = bisect_left(candidates, node.lineno)
            if i == len(candidates) or candidates[i] > node.end_lineno:
                continue
        if (isinstance(node, ast.Name) and node.id == name) or (isinstance(node, ast.Attribute) and node.attr == name):
            yield ("calls" if called else "references"), node.end_lineno
        # Only def and class headers omit type parameters. Type aliases are ordinary
        # expressions in the generator, including their parameter bounds.
        skip = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.type_params
        func = node.func if isinstance(node, ast.Call) else None
        todo.extend((child, child is func) for child in ast.iter_child_nodes(node)
                    if not skip or not isinstance(child, ast.type_param))


def scan(text):
    candidates = []
    syntax = False
    before = previous = pending = None
    tokens = tokenize.generate_tokens(io.StringIO(text).readline)
    for t in tokens:
        if t.type in (tokenize.NL, tokenize.COMMENT):
            continue
        if pending is not None:
            candidates.append(pending)
            if t.string != "(":
                syntax = True
            pending = None
        if t.string == "case" or (t.string == "[" and before and before.string in ("def", "class")):
            syntax = True
        if t.type == tokenize.NAME:
            if t.string == "import":
                line = import_site(tokens)
                if line:
                    yield "imports", line
            elif t.string == name:
                if previous and previous.type == tokenize.NAME and previous.string in ("def", "class"):
                    first = before if previous.string == "def" and before and before.string == "async" else previous
                    yield "definitions", first.start[0]
                else:
                    pending = t.start[0]
        before, previous = previous, t
    if candidates and syntax:
        yield from uses(text, candidates)
    else:
        for line in candidates:
            yield "calls", line


# Count only the claimed sites (at most LIMIT per kind). Consume each once, even on a shared line.
remaining = {k: Counter((s["file"], s["line"]) for s in facts[k]) for k in kinds}
for rel in sorted(files - skipped):
    for k, n in scan(contents(rel)):
        if remaining[k][rel, n]:
            remaining[k][rel, n] -= 1
        elif not (truncated and len(facts[k]) == LIMIT):
            fail(f"{k} misses {rel}:{n}")
for k in kinds:
    for (rel, n), count in remaining[k].items():
        if count:
            fail(f"{k} lists {rel}:{n}, which holds no {k[:-1]} of {name!r}")
parsed = len(files - skipped)  # T-5672: the scope the result claims is the files that were read and parse
if type(facts.get("scanned")) is not int or facts["scanned"] != parsed:
    fail(f"scanned is {facts.get('scanned')!r}, but {parsed} file(s) were read and parse")
