"""doc-comment-missing's checker: the public declarations are found again in each source file and every count and
undocumented entry must match the report."""
import ast
import re

from cardkit import fail, read_input

LANG = {".py": "python", ".js": "js", ".mjs": "js", ".cjs": "js", ".jsx": "js", ".ts": "js", ".tsx": "js",
        ".go": "go", ".rs": "rust", ".java": "java"}
NAMES = {"python": "Python", "js": "JavaScript/TypeScript", "go": "Go", "rust": "Rust", "java": "Java"}
PATS = {
    "js": re.compile(r"^export\s+(?:default\s+)?(?:declare\s+)?(?:abstract\s+)?(?:async\s+)?"
                     r"(function\*?|class|const|let|var|interface|type|enum)\s+([A-Za-z_$][\w$]*)"),
    "go": re.compile(r"^func\s+(?:\([^)]*\)\s*)?([A-Z]\w*)\s*[\[(]|^type\s+([A-Z]\w*)\b"),
    "rust": re.compile(r"^\s*pub\s+(?:async\s+|unsafe\s+|const\s+|extern\s+(?:\"[^\"]*\"\s+)?)*"
                       r"(fn|struct|enum|trait|type|mod|const|static|union)\s+([A-Za-z_]\w*)"),
    "java": re.compile(r"^\s*public\s+(?:(?:static|final|abstract|sealed|strictfp)\s+)*"
                       r"(class|interface|enum|record|@interface)\s+([A-Za-z_]\w*)"),
}
JAVA_M = re.compile(r"^\s*public\s+(?:(?:static|final|abstract|synchronized|native|default)\s+)*"
                    r"(?:<[^>]+>\s+)?[A-Za-z_][\w<>\[\],.? ]*?\s+([A-Za-z_]\w*)\s*\(")


def documented(lang, lines, i):
    """Whether the line index i has its doc comment directly above it, by the language's rule."""
    if lang == "go":
        return i >= 1 and (lines[i - 1].lstrip().startswith("//") or lines[i - 1].rstrip().endswith("*/"))
    j = i - 1
    if lang == "rust":
        while j >= 0 and re.match(r"^\s*#!?\[", lines[j]):
            j -= 1
        if j >= 0 and lines[j].lstrip().startswith("///"):
            return True
    else:
        while j >= 0 and lines[j].lstrip().startswith("@"):
            j -= 1
    if j < 0 or not lines[j].rstrip().endswith("*/"):
        return False
    while j >= 0 and "/*" not in lines[j]:
        j -= 1
    return j >= 0 and lines[j].lstrip().startswith("/**")


inp = read_input()
facts, root, files = inp["facts"], inp["inputs"]["root"], sorted(inp["files"])
if not isinstance(facts, dict):
    fail("the report isn't an object")
by_lang = {k: {"declarations": 0, "undocumented": 0} for k in NAMES}
missing, undoc_total, unparsed, other, read, skipped = [], 0, [], 0, 0, 0
for rel in files:
    dot = rel.rfind(".")
    lang = LANG.get(rel[dot:].lower()) if dot > rel.rfind("/") else None
    if lang is None:
        other += 1
        continue
    raw = open(rel, "rb").read()
    try:
        if b"\x00" in raw:
            raise ValueError
        text = raw.decode("utf-8")
    except ValueError:
        skipped += 1
        continue
    read += 1
    lines = text.split("\n")
    found = []
    if lang == "python":
        try:
            tree = ast.parse(text)
        except SyntaxError:
            unparsed.append(rel)
            continue
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name[0] != "_":
                found.append((node.lineno, "class" if isinstance(node, ast.ClassDef) else "function", node.name,
                              ast.get_docstring(node) is not None))
                if isinstance(node, ast.ClassDef):
                    for sub in node.body:
                        if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and sub.name[0] != "_":
                            found.append((sub.lineno, "method", f"{node.name}.{sub.name}",
                                          ast.get_docstring(sub) is not None))
    else:
        for i, line in enumerate(lines):
            m = PATS[lang].match(line) if lang in PATS else None
            if lang == "go" and m:
                kind, name = ("func", m.group(1)) if m.group(1) else ("type", m.group(2))
                found.append((i + 1, kind, name, documented(lang, lines, i)))
            elif lang == "js" and m:
                found.append((i + 1, m.group(1), m.group(2), documented(lang, lines, i)))
            elif lang == "rust" and m:
                found.append((i + 1, m.group(1), m.group(2), documented(lang, lines, i)))
            elif lang == "java" and m:
                found.append((i + 1, m.group(1), m.group(2), documented(lang, lines, i)))
            elif lang == "java" and JAVA_M.match(line):
                found.append((i + 1, "method", JAVA_M.match(line).group(1), documented(lang, lines, i)))
    for line_no, kind, name, doc in found:
        by_lang[lang]["declarations"] += 1
        if not doc:
            by_lang[lang]["undocumented"] += 1
            undoc_total += 1
            if len(missing) < 200:
                missing.append({"file": rel, "line": line_no, "lang": lang, "kind": kind, "name": name})
if read == 0:
    fail(f"root {root!r} holds no source file in Python, JavaScript/TypeScript, Go, Rust or Java ({other} other files)")
want = {
    "root": root, "files_read": read, "skipped_non_text": skipped, "other_files": other,
    "by_language": {NAMES[k]: v for k, v in by_lang.items()}, "undocumented": missing,
    "undocumented_total": undoc_total, "omitted_undocumented": undoc_total - len(missing),
    "unparsed_python": unparsed[:20],
}
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the report differs from the sources in {', '.join(bad)}; the files give "
         f"{str({k: want[k] for k in bad})[:400]}")
