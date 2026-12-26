"""Shared lexical rules and wire limits for symbol-refs. Inputs come only from the runner's snapshot."""
import ast
import json
import os
import re

from cardkit import fail

EMPTY = "no file matches the globs: the scan read nothing (check the glob paths)"
GROUPS = ("definitions", "calls", "tests", "docs", "other")
CODE_EXT = {".py", ".pyi", ".rs", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".go", ".sh", ".bash", ".zsh", ".rb",
            ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".java", ".kt", ".kts", ".swift", ".php", ".cs", ".scala",
            ".lua", ".pl", ".ex", ".exs", ".hs", ".ml", ".clj", ".dart", ".zig", ".nim", ".vue", ".svelte", ".r", ".jl"}
DOC_EXT = {".md", ".markdown", ".rst", ".txt", ".adoc", ".asciidoc", ".org"}
DOC_DIRS = {"docs", "doc"}
TEST_DIRS = {"test", "tests", "__tests__", "spec", "specs"}
TEST_NAME = re.compile(r"^test_|_test\.|\.test\.|\.spec\.|_spec\.|^tests?\.")

# One declaration at the start of the line. A second use of the same name is a reference.
# Keep header matching bounded, even on generated or minified sources.
DECL = re.compile(
    r"(?:(?:export|default|pub|public|protected|private|static|async|final|override|unsafe)\s+){0,8}"
    r"(?:def|fn|func|function|sub|fun|class|struct|enum|trait|interface|type|impl|mod|module|const|let|var|"
    r"val|object|protocol|void|int|long|bool|char|double|float|string)\s+"
    r"(?:\([^)]*\)\s*)?(?:mut\s+)?(?:[\w:.]+[.:])?(\w+)"
    r"|(?!(?:if|for|while|switch|catch|elif|else|return|with|match|unless|foreach|do)\b)"
    r"(?:[\w*&<>\[\],.:?]+\s+){0,8}(\w+)\s*\([^(){};]*\)\s*\{")


def declaration(line):
    match = DECL.match(line.lstrip()[:1024])
    return (match[1] or match[2]) if match else None


def group_of_path(rel):
    parts = rel.split("/")
    base, ext = parts[-1], os.path.splitext(parts[-1])[1].lower()
    if any(p in TEST_DIRS for p in parts[:-1]) or TEST_NAME.search(base):
        return "tests"
    if ext in DOC_EXT or any(p in DOC_DIRS for p in parts[:-1]):
        return "docs"
    return "code" if ext in CODE_EXT else "other"


def enclosing(rel, text, lines, sites):
    """Resolve labels only for the displayed code lines. No AST work in counts mode or on nonmatching files."""
    if not sites:
        return
    targets = sorted({s["line"] for s in sites})
    names = {}
    if rel.endswith((".py", ".pyi")):
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError):
            return  # retain the lexical results with an empty label
        spans = sorted((x.lineno, x.end_lineno, x.name) for x in ast.walk(tree)
                       if isinstance(x, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)))
        active, i = [], 0
        for n in targets:
            while i < len(spans) and spans[i][0] < n:
                start, end, name = spans[i]
                while active and active[-1][0] < start:
                    active.pop()
                active.append((end, name))
                i += 1
            while active and active[-1][0] < n:
                active.pop()
            names[n] = ".".join(x[1] for x in active) or "<module>"
    else:
        # Scan once, keeping one prior line per enclosing indent. Avoid walking back to the file start per hit.
        stack, i = [], 0
        for n in targets:
            while i < n:
                line = lines[i]
                i += 1
                stripped = line.lstrip()
                if not stripped:
                    continue
                width = len(line) - len(stripped)
                while stack and stack[-1][0] >= width:
                    stack.pop()
                if i == n:
                    names[n] = next((label for _, label in reversed(stack) if label), "")
                stack.append((width, declaration(stripped) if "(" in stripped else None))
    for site in sites:
        site["in"] = names[site["line"]][:160]


def limit(result):
    """Reserve space for all metadata before listing sites. cardkit emits ASCII JSON and a final newline."""
    cut, pending = {}, []
    if result["mode"] == "refs":
        for group in GROUPS:
            if group in result["groups"]:
                block = result["groups"][group]
                cut[group] = block["count"]
                for row in block["files"]:
                    pending.append((group, row, row["sites"]))
                    row["sites"] = []
    if cut:
        result["cut"] = cut
    left = (64 << 10) - 1 - len(json.dumps(result))
    if left < 0:
        fail("symbol-refs per-file counts exceed 64 KiB. Narrow the globs or terms.")
    for group, row, sites in pending:
        for site in sites:
            size = len(json.dumps(site)) + (2 if row["sites"] else 0)
            if size > left:
                left = 0
                break
            row["sites"].append(site)
            cut[group] -= 1
            left -= size
    if any(cut.values()):
        result["cut"] = {g: n for g, n in cut.items() if n}
    else:
        result.pop("cut", None)
