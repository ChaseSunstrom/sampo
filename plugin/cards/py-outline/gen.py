"""py-outline: a Python file's imports and definitions as facts."""
import ast
import json

from cardkit import defs, emit, fail, find, parse, read_input, signature, source

BUDGET = 24_000  # T-11374: bytes of outline a call returns whole; bigger ones lose their signatures, then their tail
request = read_input()
inp = request["inputs"]
path, symbol = inp["path"], inp.get("symbol")
# Python counts physical newlines, never form feeds or Unicode separators in a string.
text = source(path).removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
tree = parse(text, path)
if symbol:
    find(tree, symbol, path)  # fails naming the nearest name


def doc(node):
    d = ast.get_docstring(node)
    return d.strip().splitlines()[0] if d and d.strip() else ""


def size(facts):
    return len(json.dumps(facts).encode("utf-8"))


def fit(facts):
    """The outline within BUDGET: whole; else without signatures and docs; else cut at a line, with truncated saying where
    it stops (the checker takes its word for the lines after it)."""
    if size(facts) <= BUDGET:
        return facts
    facts["doc"] = ""
    for s in facts["symbols"]:
        s.pop("signature", None)
        s.pop("doc", None)
    if size(facts) <= BUDGET:
        return facts
    # One physical line can contain the entire import list or a decorator argument
    # larger than the response. Prefer checked definition ranges to those details.
    if size(facts["imports"]) > BUDGET // 2:
        facts["omitted_imports"] = len(facts["imports"])
        facts["imports"] = []
    if size(facts) > BUDGET:
        for s in facts["symbols"]:
            if s["decorators"]:
                s["decorator_count"] = len(s.pop("decorators"))
    if size(facts) <= BUDGET:
        return facts
    lines = sorted({s["line"] for s in facts["symbols"]} | {i["line"] for i in facts["imports"]})
    if not lines:
        fail("the path does not fit the outline budget")

    def cut(line):
        return {**facts, "symbols": [s for s in facts["symbols"] if s["line"] <= line],
                "imports": [i for i in facts["imports"] if i["line"] <= line],
                "truncated": {"through_line": line, "of_lines": facts["lines"],
                              "note": "the outline stops here: name a symbol (symbol=) for the rest"}}

    best, lo, hi = None, 0, len(lines)
    while lo < hi:
        mid = (lo + hi) // 2
        if size(cut(lines[mid])) <= BUDGET:
            best, lo = cut(lines[mid]), mid + 1
        else:
            hi = mid
    if best is None:
        fail("the first definition does not fit the outline budget")
    return best


line_count = text.count("\n") + int(bool(text) and not text.endswith("\n"))
if request.get("outline_read") is True:
    # T-13602: whole-file Read consumes only checked ranges. Skip rendering details the caller
    # discards. A partial list cannot replace the generic outline, so report the entire omission.
    ranges = [[node.lineno, node.end_lineno, name] for name, node, _ in defs(tree)]
    facts = {"path": path, "lines": line_count, "ranges": ranges}
    if size(facts) > BUDGET:
        facts = {**facts, "ranges": [], "truncated": {"omitted": len(ranges)}}
        if size(facts) > BUDGET:
            fail("the path does not fit the outline budget")
    emit(facts)
    raise SystemExit(0)


symbols = []
for q, node, parent in defs(tree):
    if symbol and q != symbol and not q.startswith(symbol + "."):
        continue
    kind = "class" if isinstance(node, ast.ClassDef) else "method" if isinstance(parent, ast.ClassDef) else "function"
    symbols.append({"name": q, "kind": kind, "line": node.lineno, "end_line": node.end_lineno,
                    "signature": signature(node), "decorators": [ast.unparse(d) for d in node.decorator_list],
                    "doc": doc(node)})
imports = sorted(({"line": n.lineno, "text": ast.unparse(n)} for n in ast.walk(tree)
                  if isinstance(n, (ast.Import, ast.ImportFrom))), key=lambda x: x["line"])
emit(fit({"path": path, "lines": line_count, "doc": doc(tree), "imports": [] if symbol else imports,
          "symbols": symbols}))
