"""module-boundary: the line ranges of named top-level definitions, the names they need from the rest of the file, and the lines outside them that use the moved names."""
import ast
import difflib
import re

from cardkit import emit, fail, read_input, source

IDENT = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*")
NUMBER = re.compile(r"[0-9][A-Za-z0-9_.]*")
REGEX_AFTER = {"return", "typeof", "case", "do", "else", "in", "of", "new", "delete", "void", "throw", "yield",
               "await", "instanceof"}


def regex_can_start(prev):
    if prev is None:
        return True
    kind, value = prev
    if kind == "p":
        return value not in (")", "]", "}")
    return kind == "id" and value in REGEX_AFTER


def js_scan(text):
    """Code tokens of a JavaScript file as (kind, value, line, depth). Kind is 'id', 'prop' (after a dot) or 'p'
    (punctuation). Strings, comments, template text and regex literals are skipped; depth is the bracket depth
    before the token."""
    toks, stack, prev = [], [], None
    i, n, line = 0, len(text), 1
    while i < n:
        c = text[i]
        if c == "\n":
            line += 1
            i += 1
        elif c.isspace():
            i += 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            line += text.count("\n", i, j)
            i = j
        elif c in "'\"":
            j = i + 1
            while j < n and text[j] not in (c, "\n"):
                j += 2 if text[j] == "\\" else 1
            i = min(j + 1, n)
            prev = ("lit", "")
        elif c == "`" or (c == "}" and stack and stack[-1] == "T"):
            if c == "}":
                stack.pop()
            i += 1
            while i < n and text[i] != "`" and not text.startswith("${", i):
                if text[i] == "\\":
                    i += 1
                elif text[i] == "\n":
                    line += 1
                i += 1
            if i < n and text[i] == "`":
                i += 1
            elif i < n:
                stack.append("T")
                i += 2
            prev = ("lit", "")
        elif c == "/" and regex_can_start(prev):
            j, in_class = i + 1, False
            while j < n and text[j] != "\n":
                ch = text[j]
                if ch == "\\":
                    j += 2
                    continue
                if ch == "[":
                    in_class = True
                elif ch == "]":
                    in_class = False
                elif ch == "/" and not in_class:
                    break
                j += 1
            i = j + 1 if j < n and text[j] == "/" else j
            while i < n and (text[i].isalnum() or text[i] == "_"):
                i += 1
            prev = ("lit", "")
        else:
            ident = IDENT.match(text, i)
            num = None if ident else NUMBER.match(text, i)
            if ident:
                dot = prev == ("p", ".") and not (len(toks) > 1 and toks[-2][:2] == ("p", "."))
                kind, value = ("prop" if dot else "id"), ident.group(0)
                toks.append((kind, value, line, len(stack)))
                prev = (kind, value)
                i = ident.end()
            elif num:
                prev = ("lit", "")
                i = num.end()
            else:
                toks.append(("p", c, line, len(stack)))
                if c in "([{":
                    stack.append(c)
                elif c in ")]}" and stack:
                    stack.pop()
                prev = ("p", c)
                i += 1
    return toks


def js_is_start(toks, k):
    """Whether token k begins a top-level statement."""
    kind, value, line, depth = toks[k]
    if kind != "id" or depth != 0 or value in ("from", "as", "default"):
        return False
    if k == 0:
        return True
    pkind, pvalue, pline, _ = toks[k - 1]
    if pkind == "p":
        return pvalue in (";", "}", ")", "]")
    return pline < line


def js_bound(toks, s, e):
    """The names the top-level statement toks[s:e] binds."""
    i = s
    while i < e and toks[i][0] == "id" and toks[i][1] in ("export", "default", "async"):
        i += 1
    if i >= e or toks[i][0] != "id":
        return []
    word = toks[i][1]
    if word in ("function", "class"):
        j = i + 1
        if j < e and toks[j][1] == "*":
            j += 1
        return [toks[j][1]] if j < e and toks[j][0] == "id" else []
    if word in ("const", "let", "var"):
        names, want, depth0 = [], True, toks[i][3]
        for kind, value, _, depth in toks[i + 1:e]:
            if depth == depth0 and kind == "p" and value in ("{", "["):
                want = False
            elif depth == depth0 and value == ",":
                want = True
            elif want and depth == depth0 and kind == "id":
                names.append(value)
                want = False
        return names
    if word == "import":
        bound, j = [], i + 1
        while j < e and not (toks[j][0] == "id" and toks[j][1] == "from"):
            kind, value = toks[j][0], toks[j][1]
            if kind == "id" and value == "as" and j + 1 < e:
                bound.append(toks[j + 1][1])
                j += 2
                continue
            if kind == "id" and value not in ("import", "type") and not (j + 1 < e and toks[j + 1][:2] == ("id", "as")):
                bound.append(value)
            j += 1
        return bound
    return []


def js_statements(text):
    toks = js_scan(text)
    starts = [k for k in range(len(toks)) if js_is_start(toks, k)]
    defs = []
    for idx, s in enumerate(starts):
        e = starts[idx + 1] if idx + 1 < len(starts) else len(toks)
        bound = js_bound(toks, s, e)
        if bound:
            defs.append({"bound": bound, "start": toks[s][2], "end": toks[e - 1][2]})
    ids = [(value, line) for kind, value, line, _ in toks if kind == "id"]
    return defs, ids


def py_statements(text, path):
    try:
        tree = ast.parse(text, path)
    except SyntaxError as err:
        fail(f"{path} doesn't parse as Python: line {err.lineno}: {err.msg}")
    defs = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound = [node.name]
        elif isinstance(node, ast.Assign):
            bound = [t.id for target in node.targets for t in ast.walk(target)
                     if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store)]  # not the base of `t.x = 1`
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            bound = [node.target.id]
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            bound = [a.asname or a.name.split(".")[0] for a in node.names if a.name != "*"]
        else:
            continue
        if not bound:
            continue
        start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
        defs.append({"bound": bound, "start": start, "end": node.end_lineno})
    ids = [(n.id, n.lineno) for n in ast.walk(tree) if isinstance(n, ast.Name)]
    return defs, ids


inp = read_input()["inputs"]
path = inp["path"]
names = []
for part in inp["names"].split(","):
    if part.strip() and part.strip() not in names:
        names.append(part.strip())
if not names:
    fail("names lists no names; give a comma-separated list of top-level names")
if not path.endswith((".py", ".js", ".mjs", ".cjs")):
    fail(f"{path} isn't a Python or JavaScript file")
text = source(path)
if path.endswith(".py"):
    defs, ids = py_statements(text, path)
    language = "python"
else:
    defs, ids = js_statements(text)
    language = "javascript"

known = sorted({b for d in defs for b in d["bound"]})
for n in names:
    if not any(n in d["bound"] for d in defs):
        near = difflib.get_close_matches(n, known, n=1)
        hint = (f"; did you mean {near[0]!r}?" if near
                else f"; the top-level names are {', '.join(known[:30]) or 'none'}")
        fail(f"no top-level definition named {n!r} in {path}{hint}")

wanted = set(names)
moved_idx = {i for i, d in enumerate(defs) if wanted & set(d["bound"])}
spans = [(defs[i]["start"], defs[i]["end"]) for i in sorted(moved_idx)]


def inside(line):
    return any(s <= line <= e for s, e in spans)


candidates = {}
for i, d in enumerate(defs):
    if i not in moved_idx:
        for b in d["bound"]:
            candidates.setdefault(b, (d["start"], d["end"]))
needs = sorted({(n, *candidates[n]) for n, line in ids if inside(line) and n in candidates and n not in wanted},
               key=lambda x: (x[1], x[0]))
used = sorted({(n, line) for n, line in ids if n in wanted and not inside(line)}, key=lambda x: (x[1], x[0]))
definitions = sorted(({"name": n, "line": d["start"], "end_line": d["end"]}
                      for n in names for d in defs if n in d["bound"]),
                     key=lambda x: (x["line"], x["name"]))
emit({"path": path, "language": language, "lines": len(text.splitlines()), "definitions": definitions,
      "needs": [{"name": n, "defined_at": at, "defined_end": end} for n, at, end in needs],
      "used_outside": [{"name": n, "line": line} for n, line in used]})
