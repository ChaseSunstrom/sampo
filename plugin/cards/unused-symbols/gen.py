"""unused-symbols: the top-level functions, classes and exports of a scope whose name appears nowhere else in it, as dead-code
candidates. Python by ast; Go, Rust, JS/TS, Java, Ruby and PHP by declaration patterns at column 0 (an indented definition
is a member or a nested one, not listed). Every text file of the scope counts for a use, so a comment or a string that
names the symbol keeps it: a listed name is a candidate, not proof that nothing uses it."""
import ast
import os
import re
from collections import Counter

from cardkit import emit, fail, read_input

ROWS = 300  # rows the facts keep (the rest are counted in omitted)
TEXT = 120  # characters of a definition's line that the facts keep
WORD = re.compile(r"[A-Za-z_$][\w$]*")
LANG = {".py": "py", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js", ".tsx": "js",
        ".go": "go", ".rs": "rust", ".java": "java", ".rb": "ruby", ".php": "php"}
JS_DECL = re.compile(r"^(export\s+(?:default\s+)?)?(?:declare\s+)?(?:abstract\s+)?(?:async\s+)?"
                     r"(function\*?|class|interface|enum|type|const|let|var)\s+([A-Za-z_$][\w$]*)")
JS_LIST = re.compile(r"^export\s*(?:type\s+)?\{([^}]*)\}")
# (regex, kind, or None to read the kind from group 1); the name is the regex's last group
PATTERNS = {
    "go": [(re.compile(r"^func\s+([A-Za-z_]\w*)\s*[\[(]"), "function"),
           (re.compile(r"^type\s+([A-Za-z_]\w*)\b"), "type")],
    "rust": [(re.compile(r"^(?:pub(?:\([^)]*\))?\s+)?(?:(?:async|unsafe|const|extern(?:\s+\"[^\"]*\")?)\s+)*"
                         r"fn\s+([A-Za-z_]\w*)"), "function"),
             (re.compile(r"^(?:pub(?:\([^)]*\))?\s+)?(struct|enum|trait|union|type)\s+([A-Za-z_]\w*)"), None)],
    "java": [(re.compile(r"^(?:(?:public|private|protected|abstract|final|static|sealed|non-sealed|strictfp)\s+)*"
                         r"(class|interface|enum|record)\s+([A-Za-z_]\w*)"), None)],
    "ruby": [(re.compile(r"^def\s+(?:self\.)?([A-Za-z_]\w*[?!=]?)"), "function"),
             (re.compile(r"^(class|module)\s+([A-Z]\w*)"), None)],
    "php": [(re.compile(r"^function\s+&?([A-Za-z_]\w*)\s*\("), "function"),
            (re.compile(r"^(?:(?:abstract|final|readonly)\s+)*(class|interface|trait|enum)\s+([A-Za-z_]\w*)"), None)],
}
SKIP = {"main", "init"}  # entry points by convention, never a dead-code candidate


def decls(lang, line):
    """[(kind, name)] of the definitions a non-Python line opens at column 0 (JS/TS: exported or a top-level function or class)."""
    if lang == "js":
        m = JS_DECL.match(line)
        if m:
            kind = {"function*": "function", "function": "function", "class": "class"}.get(m.group(2), m.group(2))
            if m.group(1) or kind in ("function", "class"):
                return [(kind, m.group(3))]
            return []
        m = JS_LIST.match(line)
        if m:
            return [("export", part.split(" as ")[-1].strip()) for part in m.group(1).split(",") if part.strip()]
        return []
    out = []
    for rx, kind in PATTERNS[lang]:
        m = rx.match(line)
        if m:
            out.append((kind or m.group(m.lastindex - 1), m.group(m.lastindex)))
            break
    return out


def dunder(name):
    return name.startswith("__") and name.endswith("__")


inp = read_input()
root, files = inp["inputs"]["root"], inp["files"]
if not files:
    fail(f"root {root!r} matches no file here: name a folder such as src, a glob such as src/*.py, or * for the whole tree")
texts, total, found, unparsed, scanned, skipped = {}, Counter(), [], [], 0, 0
for rel in files:
    with open(rel, "rb") as fh:
        data = fh.read()
    try:
        text = None if b"\x00" in data else data.decode("utf-8")
    except UnicodeDecodeError:
        text = None
    if text is None:
        skipped += 1
        continue
    scanned += 1
    lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
    texts[rel] = lines
    for x in lines:
        total.update(WORD.findall(x))
    lang = LANG.get(os.path.splitext(rel)[1].lower())
    if lang == "py":
        try:
            tree = ast.parse(text, filename=rel)
        except (SyntaxError, ValueError):
            unparsed.append(rel)
            continue
        for st in tree.body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                found.append((rel, st.lineno, "class" if isinstance(st, ast.ClassDef) else "function", st.name))
    elif lang is not None:
        for i, x in enumerate(lines, 1):
            found += [(rel, i, kind, name) for kind, name in decls(lang, x)]

# a definition's own line holds its name once; a name whose every occurrence is such a line is unused
kept = [d for d in found if not dunder(d[3]) and d[3] not in SKIP]
own = Counter()
for rel, ln, _, name in kept:
    own[name] += WORD.findall(texts[rel][ln - 1]).count(name)
rows = [{"file": rel, "line": ln, "kind": kind, "name": name, "text": texts[rel][ln - 1].strip()[:TEXT]}
        for rel, ln, kind, name in sorted(kept, key=lambda d: (d[0], d[1])) if total[name] == own[name]]
emit({"root": root, "scanned": scanned, "skipped": skipped, "unparsed": unparsed[:20], "definitions": len(kept),
      "unused": rows[:ROWS], "omitted": max(0, len(rows) - ROWS)})
