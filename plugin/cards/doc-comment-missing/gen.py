"""doc-comment-missing: public declarations with no doc comment directly above them, per language.
Python (.py): top-level public functions and classes, and the public methods of public classes, documented by a docstring
as the first statement of the body (read by ast). JS and TS: exported functions, classes, consts, lets, vars, types,
interfaces and enums, documented by a /** */ block on the line above (decorators may sit between). Go: exported funcs
and types, documented by // lines directly above. Rust: pub fn, struct, enum, trait, type, mod, const, static and
union, documented by /// or a /** */ block directly above (attribute lines may sit between). Java: public types and
public methods, documented by a /** */ block directly above (annotations may sit between). Constructors and other
languages are not read: other files are counted, not listed."""
import ast
import re

from cardkit import emit, fail, read_input

LIST_CAP = 200  # undocumented declarations the facts keep (the counts are exact)
PARSE_CAP = 20  # files that failed to parse the facts name
LANG = {".py": "python", ".js": "js", ".mjs": "js", ".cjs": "js", ".jsx": "js", ".ts": "js", ".tsx": "js",
        ".go": "go", ".rs": "rust", ".java": "java"}
NAMES = {"python": "Python", "js": "JavaScript/TypeScript", "go": "Go", "rust": "Rust", "java": "Java"}
JS_DECL = re.compile(r"^export\s+(?:default\s+)?(?:declare\s+)?(?:abstract\s+)?(?:async\s+)?"
                     r"(function\*?|class|const|let|var|interface|type|enum)\s+([A-Za-z_$][\w$]*)")
GO_FUNC = re.compile(r"^func\s+(?:\([^)]*\)\s*)?([A-Z]\w*)\s*[\[(]")
GO_TYPE = re.compile(r"^type\s+([A-Z]\w*)\b")
RS_DECL = re.compile(r"^\s*pub\s+(?:async\s+|unsafe\s+|const\s+|extern\s+(?:\"[^\"]*\"\s+)?)*"
                     r"(fn|struct|enum|trait|type|mod|const|static|union)\s+([A-Za-z_]\w*)")
JAVA_TYPE = re.compile(r"^\s*public\s+(?:(?:static|final|abstract|sealed|strictfp)\s+)*"
                       r"(class|interface|enum|record|@interface)\s+([A-Za-z_]\w*)")
JAVA_METHOD = re.compile(r"^\s*public\s+(?:(?:static|final|abstract|synchronized|native|default)\s+)*"
                         r"(?:<[^>]+>\s+)?[A-Za-z_][\w<>\[\],.? ]*?\s+([A-Za-z_]\w*)\s*\(")


def block_doc(lines, i, skip, javadoc=True):
    """True when the comment just above line i is a block that opens with /** (or any /* block when javadoc is False)."""
    j = i - 1
    while j >= 0 and skip(lines[j]):
        j -= 1
    if j < 0 or not lines[j].rstrip().endswith("*/"):
        return False
    while j >= 0 and "/*" not in lines[j]:
        j -= 1
    if j < 0:
        return False
    return lines[j].lstrip().startswith("/**") if javadoc else True


def js_doc(lines, i):
    return block_doc(lines, i, lambda s: s.lstrip().startswith("@"))


def go_doc(lines, i):
    if i < 1:
        return False
    above = lines[i - 1]
    return above.lstrip().startswith("//") or above.rstrip().endswith("*/")


def rust_doc(lines, i):
    j = i - 1
    while j >= 0 and re.match(r"^\s*#!?\[", lines[j]):
        j -= 1
    if j < 0:
        return False
    if lines[j].lstrip().startswith("///"):
        return True
    return block_doc(lines, j + 1, lambda s: False)


def java_doc(lines, i):
    return block_doc(lines, i, lambda s: s.lstrip().startswith("@"))


def decls_of(lang, rel, text):
    """[(line, kind, name, documented)] of the public declarations of one file; a Python SyntaxError is raised."""
    lines = text.split("\n")
    out = []
    if lang == "python":
        tree = ast.parse(text, filename=rel)
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                kind = "class" if isinstance(node, ast.ClassDef) else "function"
                out.append((node.lineno, kind, node.name, ast.get_docstring(node) is not None))
                if isinstance(node, ast.ClassDef):
                    for sub in node.body:
                        if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and not sub.name.startswith("_"):
                            out.append((sub.lineno, "method", f"{node.name}.{sub.name}",
                                        ast.get_docstring(sub) is not None))
        return out
    for i, line in enumerate(lines):
        if lang == "js":
            m = JS_DECL.match(line)
            if m:
                out.append((i + 1, m.group(1), m.group(2), js_doc(lines, i)))
        elif lang == "go":
            m = GO_FUNC.match(line) or GO_TYPE.match(line)
            if m:
                kind = "func" if GO_FUNC.match(line) else "type"
                out.append((i + 1, kind, m.group(1), go_doc(lines, i)))
        elif lang == "rust":
            m = RS_DECL.match(line)
            if m:
                out.append((i + 1, m.group(1), m.group(2), rust_doc(lines, i)))
        elif lang == "java":
            m = JAVA_TYPE.match(line)
            if m:
                out.append((i + 1, m.group(1), m.group(2), java_doc(lines, i)))
            else:
                m = JAVA_METHOD.match(line)
                if m:
                    out.append((i + 1, "method", m.group(1), java_doc(lines, i)))
    return out


inp = read_input()
root, files = inp["inputs"]["root"], sorted(inp["files"])
if not files:
    fail(f"root {root!r} matches no file here: name a folder such as src, a glob such as src/*.py, or * for the tree")
by_lang = {k: {"declarations": 0, "undocumented": 0} for k in NAMES}
missing, undoc_total, unparsed, other, read, skipped = [], 0, [], 0, 0, 0
for rel in files:
    dot = rel.rfind(".")
    ext = rel[dot:].lower() if dot > rel.rfind("/") else ""
    lang = LANG.get(ext)
    if lang is None:
        other += 1
        continue
    with open(rel, "rb") as f:
        data = f.read()
    if b"\x00" in data:
        skipped += 1
        continue
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        skipped += 1
        continue
    read += 1
    try:
        found = decls_of(lang, rel, text)
    except SyntaxError:
        if len(unparsed) < PARSE_CAP:
            unparsed.append(rel)
        continue
    for line, kind, name, doc in found:
        by_lang[lang]["declarations"] += 1
        if not doc:
            by_lang[lang]["undocumented"] += 1
            undoc_total += 1
            if len(missing) < LIST_CAP:
                missing.append({"file": rel, "line": line, "lang": lang, "kind": kind, "name": name})
if read == 0:
    fail(f"root {root!r} holds no source file in Python, JavaScript/TypeScript, Go, Rust or Java ({other} other files)")
emit({
    "root": root, "files_read": read, "skipped_non_text": skipped, "other_files": other,
    "by_language": {NAMES[k]: v for k, v in by_lang.items()},
    "undocumented": missing, "undocumented_total": undoc_total, "omitted_undocumented": undoc_total - len(missing),
    "unparsed_python": unparsed,
})
