"""imports-unused-any: the imported names of one JS/TS, Java, Kotlin, Go, Rust or C# file that its code never uses again."""
import os
import re

from cardkit import emit, fail, read_input, source

ROWS = 300  # rows each list keeps (the rest are counted in omitted)
LABEL = {".js": "JavaScript or TypeScript", ".jsx": "JavaScript or TypeScript", ".mjs": "JavaScript or TypeScript",
         ".cjs": "JavaScript or TypeScript", ".ts": "JavaScript or TypeScript", ".tsx": "JavaScript or TypeScript",
         ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin", ".go": "Go", ".rs": "Rust", ".cs": "C#"}
CHAR = re.compile(r"'(?:\\.|[^\\'])'")  # a char literal (a lifetime such as 'a is code)
IDENT = re.compile(r"\w+$")


def split_code(text, lang):
    """(code, comments): the text outside strings and comments, and the comments. A JS template literal is code, so a
    name inside its ${...} counts as a use (the conservative side: an unused name must truly be unused)."""
    code, com, i, n = [], [], 0, len(text)
    while i < n:
        two = text[i:i + 2]
        if two == "//":
            j = text.find("\n", i)
            j = n if j < 0 else j
            com.append(text[i:j])
            i = j
            continue
        if two == "/*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            com.append(text[i:j])
            i = j
            continue
        c = text[i]
        if c == '"' or (c == "'" and lang == "js") or (c == "`" and lang == "go"):
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            i = j + 1
            code.append(" ")
            continue
        if c == "'" and CHAR.match(text, i):
            i = CHAR.match(text, i).end()
            code.append(" ")
            continue
        code.append(c)
        i += 1
    return "".join(code), "\n".join(com)


def last_segment(path):
    return re.split(r"[./:]", path.rstrip("/"))[-1] if path else ""


def js_entries(lines):
    """[(first line, last line, module, [names], reason)]: reason says why a statement names nothing to judge."""
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"\s*import\s+['\"]([^'\"]+)['\"]", line)
        if m:
            out.append((i + 1, i + 1, m.group(1), [], "side-effect import: it binds no name"))
            i += 1
            continue
        m = re.match(r"\s*(?:const|let|var)\s+(\w+)\s*=\s*require\(\s*['\"]([^'\"]+)['\"]\s*\)", line)
        if m:
            out.append((i + 1, i + 1, m.group(2), [m.group(1)], None))
            i += 1
            continue
        m = re.match(r"\s*import\s+(\w+)\s*=\s*require\(\s*['\"]([^'\"]+)['\"]\s*\)", line)
        if m:
            out.append((i + 1, i + 1, m.group(2), [m.group(1)], None))
            i += 1
            continue
        if re.match(r"\s*import\b", line):
            j, stmt = i, line
            while not re.search(r"from\s+['\"][^'\"]+['\"]", stmt) and j + 1 < len(lines) and j - i < 40:
                j += 1
                stmt += " " + lines[j]
            m = re.match(r"\s*import\s+(?:type\s+)?(.*?)\s+from\s+['\"]([^'\"]+)['\"]", stmt, re.S)
            if m:
                names, reason = parse_clause(m.group(1))
                out.append((i + 1, j + 1, m.group(2), names, reason))
            i = j + 1
            continue
        i += 1
    return out


def parse_clause(clause):
    """(names, reason) of an import clause: a default, * as ns, { a, b as c, type d }, or a mix."""
    clause = " ".join(clause.split())
    if clause.startswith("* as "):
        return [clause[5:].strip()], None
    names = []
    brace = re.search(r"\{([^}]*)\}", clause)
    head = clause[:brace.start()] if brace else clause
    head = head.strip().rstrip(",").strip()
    if head:
        names.append(head)
    if brace:
        for part in brace.group(1).split(","):
            part = part.strip()
            if not part:
                continue
            part = re.sub(r"^type\s+", "", part)
            names.append(part.split(" as ")[-1].strip())
    return [x for x in names if IDENT.match(x)], None


def java_kotlin_entries(lines, lang):
    out = []
    for i, line in enumerate(lines, 1):
        if lang == "java":
            m = re.match(r"\s*import\s+(static\s+)?([\w.]+)(\.\*)?\s*;", line)
            if not m:
                continue
            if m.group(3):
                out.append((i, i, m.group(2), [], "wildcard import: the names it brings are not in this file"))
            else:
                out.append((i, i, m.group(2), [last_segment(m.group(2))], None))
        else:
            m = re.match(r"\s*import\s+([\w.]+)(\.\*)?(?:\s+as\s+(\w+))?\s*$", line)
            if not m:
                continue
            if m.group(2):
                out.append((i, i, m.group(1), [], "wildcard import: the names it brings are not in this file"))
            else:
                out.append((i, i, m.group(1), [m.group(3) or last_segment(m.group(1))], None))
    return out


def go_entries(lines):
    out, in_block, start = [], False, 0
    for i, line in enumerate(lines, 1):
        if in_block:
            if line.strip() == ")":
                in_block = False
                continue
            m = re.match(r"\s*(?:(\S+)\s+)?\"([^\"]+)\"", line)
            if m:
                out.append(go_item(i, m.group(1), m.group(2)))
            continue
        if re.match(r"import\s*\(", line):
            in_block = True
            continue
        m = re.match(r"import\s+(?:(\S+)\s+)?\"([^\"]+)\"", line)
        if m:
            out.append(go_item(i, m.group(1), m.group(2)))
    return out


def go_item(i, alias, path):
    if alias == "_":
        return (i, i, path, [], "blank import: it is used for its side effects")
    if alias == ".":
        return (i, i, path, [], "dot import: the names it brings are not in this file")
    name = alias or last_segment(path)
    if not re.fullmatch(r"[A-Za-z_]\w*", name):
        return (i, i, path, [], "the package name may differ from its path: not judged")
    return (i, i, path, [name], None)


def rust_entries(lines):
    out, i = [], 0
    while i < len(lines):
        m = re.match(r"\s*(?:pub(?:\([^)]*\))?\s+)?use\s", lines[i])
        if not m:
            i += 1
            continue
        j, stmt = i, lines[i]
        while ";" not in stmt and j + 1 < len(lines) and j - i < 40:
            j += 1
            stmt += " " + lines[j]
        body = stmt[stmt.index("use") + 3:].split(";")[0].strip()
        for name, module, reason in rust_names(body):
            out.append((i + 1, j + 1, module, [name] if name else [], reason))
        i = j + 1
    return out


def rust_names(body):
    """(name, module, reason) for each item of a use: a path's last segment, an alias, or self; globs are not judged."""
    body = " ".join(body.split())
    if "{" not in body:
        if body.endswith("*"):
            return [(None, body, "glob import: the names it brings are not in this file")]
        m = re.match(r"(.*?)(?:\s+as\s+(\w+))?$", body)
        path = m.group(1)
        return [(m.group(2) or last_segment(path.replace("::", "/")), path, None)]
    prefix, inner = body.split("{", 1)
    prefix = prefix.rstrip(":")
    res = []
    for part in inner.rsplit("}", 1)[0].split(","):
        part = part.strip()
        if not part:
            continue
        if part == "*":
            res.append((None, prefix, "glob import: the names it brings are not in this file"))
            continue
        m = re.match(r"(.*?)(?:\s+as\s+(\w+))?$", part)
        path = m.group(1).strip()
        if path == "self":
            name = m.group(2) or last_segment(prefix.replace("::", "/"))
            res.append((name, prefix, None))
        else:
            name = m.group(2) or path.split("::")[-1]
            res.append((name, prefix + "::" + path, None))
    return res


def cs_entries(lines):
    out = []
    for i, line in enumerate(lines, 1):
        m = re.match(r"\s*using\s+(\w+)\s*=\s*([\w.<>]+)\s*;", line)
        if m:
            out.append((i, i, m.group(2), [m.group(1)], None))
            continue
        m = re.match(r"\s*using\s+(static\s+)?([\w.]+)\s*;", line)
        if m:
            why = ("using static: its members are not judged from this file" if m.group(1)
                   else "namespace: a namespace is used through its types, which this file doesn't name")
            out.append((i, i, m.group(2), [], why))
    return out


inp = read_input()
path = inp["inputs"]["path"]
ext = os.path.splitext(path)[1].lower()
if ext not in LABEL:
    fail(f"{path}: no unused-import rule for {ext or 'a file with no extension'}; imports-unused-any reads JS/TS, Java, "
         "Kotlin, Go, Rust and C# files")
lang = {".java": "java", ".kt": "kotlin", ".kts": "kotlin", ".go": "go", ".rs": "rust", ".cs": "cs"}.get(ext, "js")
text = source(path)
lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
if lang == "js":
    entries = js_entries(lines)
elif lang in ("java", "kotlin"):
    entries = java_kotlin_entries(lines, lang)
elif lang == "go":
    entries = go_entries(lines)
elif lang == "rust":
    entries = rust_entries(lines)
else:
    entries = cs_entries(lines)
import_lines = set()
for first, last, _, _, _ in entries:
    import_lines.update(range(first, last + 1))
body = "\n".join(x for k, x in enumerate(lines, 1) if k not in import_lines)
code, comments = split_code(body, lang)
unused, used, not_judged = [], 0, []
for first, last, module, names, reason in entries:
    if reason is not None:
        not_judged.append({"line": first, "module": module, "why": reason})
        continue
    for name in names:
        rx = re.compile(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])")
        if rx.search(code):
            used += 1
        else:
            unused.append({"line": first, "name": name, "module": module,
                           "only_in_comments": len(rx.findall(comments))})
emit({"path": path, "language": LABEL[ext], "judged": used + len(unused), "used": used,
      "unused": unused[:ROWS], "omitted_unused": max(0, len(unused) - ROWS),
      "not_judged": not_judged[:ROWS], "omitted_not_judged": max(0, len(not_judged) - ROWS)})
