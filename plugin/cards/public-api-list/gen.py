"""public-api-list: the public declarations of each source file in a scope, by language, with file, line, kind, name and
signature."""
import ast
import os
import re

from cardkit import emit, fail, parse, read_input

ROWS = 300  # declarations the facts keep (the rest are counted in omitted)
SIG = 160  # characters of a signature
LANG = {".py": "python", ".pyi": "python", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js",
        ".tsx": "js", ".go": "go", ".rs": "rust", ".java": "clike", ".cs": "clike", ".kt": "kotlin", ".kts": "kotlin",
        ".swift": "swift"}
JS_DECL = re.compile(r"export\s+(?:declare\s+)?(?:default\s+)?(?:abstract\s+)?(?:async\s+)?"
                     r"(class|interface|enum|type|function\*?|const|let|var)\s+(\w+)")
JS_LIST = re.compile(r"export\s*(?:type\s+)?\{([^}]*)\}")
JS_DEFAULT = re.compile(r"export\s+default\s+(?!class\b|function\b|async\b|abstract\b|interface\b|enum\b)")
GO_FUNC = re.compile(r"func\s+(?:\([^)]*\)\s*)?([A-Z]\w*)\s*[\[(]")
GO_TYPE = re.compile(r"type\s+([A-Z]\w*)\s+(struct|interface)?")
GO_VAR = re.compile(r"(var|const)\s+([A-Z]\w*)\b")
GO_BLOCK = re.compile(r"(var|const|type)\s*\(\s*$")
RS_ITEM = re.compile(r"\s*pub\s+(?:unsafe\s+|async\s+|const\s+|extern\s+\"[^\"]*\"\s+)*"
                     r"(fn|struct|enum|trait|type|const|static|mod|union)\s+(\w+)")
RS_USE = re.compile(r"\s*pub\s+use\s+(.+?)\s*;")
CL_CLASS = re.compile(r"\s*public\s+(?:(?:static|final|abstract|sealed|partial|readonly|unsafe|new)\s+)*"
                      r"(class|interface|enum|record|struct)\s+(\w+)")
CL_CTOR = re.compile(r"\s*public\s+(\w+)\s*\(")
CL_MEMBER = re.compile(r"\s*public\s+(?:(?:static|final|abstract|virtual|override|sealed|async|readonly|const|extern|"
                       r"unsafe|new|partial|volatile|transient|synchronized|default)\s+)*(?:<[^>]+>\s+)?"
                       r"[\w<>\[\],.?]+(?:\[\])?\s+(\w+)\s*([(=;])")
KT_DECL = re.compile(r"(\s*)((?:[\w]+\s+)*?)(class|interface|object|fun|val|var|typealias)\s+(?:<[^>]+>\s+)?"
                     r"(?:[\w.]+\.)?(\w+)")
KT_HIDDEN = re.compile(r"\b(private|internal|protected)\b")
SW_DECL = re.compile(r"\s*((?:(?:public|open|private|fileprivate|internal|final|static|class|override|required|"
                     r"convenience|mutating|nonmutating|dynamic|@\w+)\s+)*)(func|class|struct|enum|protocol|var|let|"
                     r"typealias|init|actor|extension)\b\s*([\w.]*)")


def sig(line):
    s = line.strip().split("{")[0].rstrip(": ")
    return s if len(s) <= SIG else s[:SIG - 3] + "..."


def module_stmts(body):
    """The statements at module level, those under an if, for, while, with or try included, never inside a def or class."""
    for st in body:
        yield st
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for field in ("body", "orelse", "finalbody"):
            yield from module_stmts(getattr(st, field, None) or [])
        for h in getattr(st, "handlers", None) or []:
            yield from module_stmts(h.body)


def target_names(t):
    """The names an assignment target binds: a name, or each name of a tuple, list or starred target."""
    if isinstance(t, ast.Name):
        return [t.id]
    if isinstance(t, (ast.Tuple, ast.List)):
        return [n for e in t.elts for n in target_names(e)]
    if isinstance(t, ast.Starred):
        return target_names(t.value)
    return []


def python_rows(text, path, lines):
    out = []
    for st in module_stmts(parse(text, path).body):
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not st.name.startswith("_"):
            kind = "class" if isinstance(st, ast.ClassDef) else "function"
            out.append((st.lineno, kind, st.name))
        elif isinstance(st, ast.Assign):
            out += [(st.lineno, "variable", n) for t in st.targets for n in target_names(t) if not n.startswith("_")]
        elif isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name) and not st.target.id.startswith("_"):
            out.append((st.lineno, "variable", st.target.id))
    return [(ln, kind, name, sig(lines[ln - 1])) for ln, kind, name in out]


def js_rows(lines):
    out = []
    for i, line in enumerate(lines, 1):
        m = JS_DECL.search(line) if line.lstrip().startswith("export") else None
        if m:
            kind = {"class": "class", "interface": "interface", "enum": "enum", "type": "type"}.get(
                m.group(1), "function" if m.group(1).startswith("function") else "variable")
            out.append((i, kind, m.group(2), sig(line)))
            continue
        if JS_DEFAULT.match(line.lstrip()) and line.lstrip().startswith("export"):
            out.append((i, "default", "default", sig(line)))
            continue
        m = JS_LIST.search(line) if line.lstrip().startswith("export") else None
        if m:
            for part in m.group(1).split(","):
                part = re.sub(r"^\s*type\s+", "", part.strip())
                if part:
                    out.append((i, "export", part.split(" as ")[-1].strip(), line.strip()[:SIG]))  # its braces are the list
    return out


def go_rows(lines):
    out, block = [], None
    for i, line in enumerate(lines, 1):
        if block:
            if line.startswith(")"):
                block = None
                continue
            m = re.match(r"\t([A-Z]\w*)", line)
            if m:
                kind = {"var": "variable", "const": "constant", "type": "type"}[block]
                out.append((i, kind, m.group(1), sig(line)))
            continue
        m = GO_BLOCK.match(line)
        if m:
            block = m.group(1)
            continue
        m = GO_FUNC.match(line)
        if m:
            out.append((i, "method" if line.startswith("func (") else "function", m.group(1), sig(line)))
            continue
        m = GO_TYPE.match(line)
        if m:
            out.append((i, m.group(2) or "type", m.group(1), sig(line)))
            continue
        m = GO_VAR.match(line)
        if m:
            out.append((i, "variable" if m.group(1) == "var" else "constant", m.group(2), sig(line)))
    return out


def rust_rows(lines):
    out = []
    for i, line in enumerate(lines, 1):
        m = RS_ITEM.match(line)
        if m:
            kind = {"fn": "function", "const": "constant", "mod": "module"}.get(m.group(1), m.group(1))
            out.append((i, kind, m.group(2), sig(line)))
            continue
        m = RS_USE.match(line)
        if m:
            path = m.group(1)
            alias = re.search(r"\s+as\s+(\w+)$", path)
            name = alias.group(1) if alias else path.split("::")[-1].strip("{} ")
            if name and name != "*":
                out.append((i, "use", name, sig(line)))
    return out


def clike_rows(lines):
    out = []
    for i, line in enumerate(lines, 1):
        m = CL_CLASS.match(line)
        if m:
            out.append((i, m.group(1), m.group(2), sig(line)))
            continue
        m = CL_CTOR.match(line)
        if m:
            out.append((i, "constructor", m.group(1), sig(line)))
            continue
        m = CL_MEMBER.match(line)
        if m:
            out.append((i, "method" if m.group(2) == "(" else "field", m.group(1), sig(line)))
    return out


def kotlin_rows(lines):
    out = []
    for i, line in enumerate(lines, 1):
        m = KT_DECL.match(line)
        if not m or len(m.group(1)) > 4 or KT_HIDDEN.search(m.group(2)):
            continue
        kind = {"fun": "function", "val": "variable", "var": "variable", "typealias": "type"}.get(m.group(3),
                                                                                                m.group(3))
        out.append((i, kind, m.group(4), sig(line)))
    return out


def swift_rows(lines):
    out = []
    for i, line in enumerate(lines, 1):
        m = SW_DECL.match(line)
        if not m or not re.search(r"\b(public|open)\b", m.group(1)):
            continue
        name = "init" if m.group(2) == "init" else m.group(3)
        out.append((i, m.group(2), name, sig(line)))
    return out


ROWS_BY = {"js": js_rows, "go": go_rows, "rust": rust_rows, "clike": clike_rows, "kotlin": kotlin_rows,
           "swift": swift_rows}
inp = read_input()
root, files = inp["inputs"]["root"], inp["files"]
if not files:
    fail(f"root {root!r} matches no file here: name a folder such as src, a glob such as src/*.py, or * for the tree")
decls, scanned, skipped = [], 0, 0
for rel in files:
    lang = LANG.get(os.path.splitext(rel)[1].lower())
    if lang is None:
        skipped += 1
        continue
    with open(rel, "rb") as fh:
        data = fh.read()
    if b"\x00" in data:
        skipped += 1
        continue
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        skipped += 1
        continue
    scanned += 1
    lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
    if lang == "python":
        found = python_rows(text, rel, lines)
    else:
        found = ROWS_BY[lang](lines)
    for ln, kind, name, signature in sorted(found, key=lambda r: r[0]):
        decls.append({"file": rel, "line": ln, "kind": kind, "name": name, "signature": signature})
emit({"root": root, "scanned": scanned, "skipped": skipped, "declarations": decls[:ROWS],
      "omitted": max(0, len(decls) - ROWS)})
