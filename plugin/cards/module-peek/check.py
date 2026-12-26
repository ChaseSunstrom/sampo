"""module-peek's checker: its own walk of the file's names (not gen's), so a match gen drops or invents is caught; each
definition's span holds that definition and ends where its block ends; each constant is the node the file's own parse
holds at that line, its literal value is what ast.literal_eval reads, and its source text is what the file says."""
import ast
import re

from cardkit import fail, indent_of, parse, read_input, source

VALUE_CAP = 2000  # gen's cap on a constant's shown value
inp = read_input()
facts, path, name = inp["facts"], inp["inputs"]["path"], inp["inputs"]["name"]
if not isinstance(facts, dict) or not isinstance(facts.get("names"), list):
    fail("the peek isn't an object with a names list")
text = source(path)
lines = text[:-1].split("\n") if text.endswith("\n") else text.split("\n")  # newline only, as ast counts lines
if facts.get("path") != path or facts.get("lines") != len(lines):
    fail(f"the peek says {facts.get('path')!r} has {facts.get('lines')} lines; {path} has {len(lines)}")
tree = parse(text, path)
LIT_ERRORS = (ValueError, TypeError, SyntaxError, MemoryError, RecursionError)


def walk(body, prefix="", in_class=False):
    out = []
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            q = prefix + node.name
            out.append((q, node))
            if isinstance(node, ast.ClassDef):
                out += walk(node.body, q + ".", True)
        elif isinstance(node, ast.Assign):
            out += [(prefix + t.id, node) for t in node.targets if isinstance(t, ast.Name)]
        elif isinstance(node, ast.AnnAssign) and node.value is not None and isinstance(node.target, ast.Name):
            out.append((prefix + node.target.id, node))
    return out


def named(q):
    return q == name or ("." not in name and q.rsplit(".", 1)[-1] == name)


def same_literal(shown, lit):
    """The shown text is the value's repr, or reads back as the same value (a set's repr order varies by process)."""
    if shown == repr(lit):
        return True
    try:
        back = ast.literal_eval(shown)
    except LIT_ERRORS:
        return False
    return type(back) is type(lit) and back == lit


sites = {(node.lineno, q): node for q, node in walk(tree.body)}
want = {(node.lineno, q) for q, node in walk(tree.body) if named(q)}
if not want:
    fail(f"{path} has no name {name!r}, yet the peek lists names")
seen = set()
for f in facts["names"]:
    q = f.get("name") if isinstance(f, dict) else None
    line, end = (f.get(k) if isinstance(f, dict) else None for k in ("line", "end_line"))
    kind = f.get("kind") if isinstance(f, dict) else None
    if not isinstance(q, str) or not all(isinstance(x, int) and not isinstance(x, bool) for x in (line, end)) \
            or not 1 <= line <= end <= len(lines):
        fail(f"name {f!r:.200} has no name or no line range inside the file's {len(lines)} lines")
    if kind not in ("class", "method", "function", "constant"):
        fail(f"{q} has the kind {kind!r}, which is none of class, method, function, constant")
    short = q.rsplit(".", 1)[-1]
    if kind == "constant":
        stmt = sites.get((line, q))  # the node in the file's own parse, wherever its line starts
        if stmt is None:
            fail(f"{q} has no assignment at line {line}")
        value, shown, truncated = stmt.value, f.get("value"), f.get("value_truncated") is True
        if not isinstance(shown, str):
            fail(f"{q} has no value text")
        if f.get("value_kind") == "literal":
            try:
                lit = ast.literal_eval(value)
            except LIT_ERRORS:
                fail(f"{q} is said to be a literal, which ast.literal_eval refuses")
            if truncated:
                if len(shown) != VALUE_CAP or not repr(lit).startswith(shown) or len(repr(lit)) <= VALUE_CAP:
                    fail(f"{q}'s value is said to be cut at {len(shown)} characters, which its repr does not match")
            elif not same_literal(shown, lit):
                fail(f"{q} is said to be {shown!r}; its source reads {repr(lit)}")
        elif f.get("value_kind") == "source":
            seg = ast.get_source_segment(text, value) or ""
            if truncated:
                if len(shown) != VALUE_CAP or not seg.startswith(shown) or len(seg) <= VALUE_CAP:
                    fail(f"{q}'s value is said to be cut, which its source text does not match")
            elif shown != seg:
                fail(f"{q}'s value is said to be {shown!r}, which is not its source text")
            try:
                ast.literal_eval(value)
                fail(f"{q} is said to be source text, but ast.literal_eval reads it as a literal")
            except LIT_ERRORS:
                pass
        else:
            fail(f"{q} has the value kind {f.get('value_kind')!r}, which is neither literal nor source")
    else:
        if not re.search(rf"\b(def|class)\s+{re.escape(short)}\b", lines[line - 1]):
            fail(f"{q} is said to start at line {line}, which reads {lines[line - 1].strip()[:80]!r}")
        nxt = next((x for x in lines[end:] if x.strip() and not x.strip().startswith("#")), None)
        if nxt is not None and len(indent_of(nxt).expandtabs()) > len(indent_of(lines[line - 1]).expandtabs()):
            fail(f"{q} is said to end at line {end}, but its block goes on: {nxt.strip()[:80]!r}")
        if not isinstance(f.get("signature"), str) or not isinstance(f.get("decorators"), list):
            fail(f"{q} has no signature or decorators list")
    seen.add((line, q))

for n, q in sorted(want - seen):
    fail(f"the peek lacks {q}, defined at line {n}")
for n, q in sorted(seen - want):
    fail(f"the peek lists {q} at line {n}, where the file defines no such name")
