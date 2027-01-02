"""imports-list-any: every import, include, require, use or using line of one source file, with its line, form and module."""
import ast
import os
import re

from cardkit import emit, fail, parse, read_input, source

ROWS = 300  # rows the facts keep (the rest are counted in omitted)
LABEL = {".py": "Python", ".pyi": "Python", ".js": "JavaScript or TypeScript", ".jsx": "JavaScript or TypeScript",
         ".mjs": "JavaScript or TypeScript", ".cjs": "JavaScript or TypeScript", ".ts": "JavaScript or TypeScript",
         ".tsx": "JavaScript or TypeScript", ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin",
         ".kts": "Kotlin", ".c": "C-family", ".h": "C-family", ".cc": "C-family", ".cpp": "C-family",
         ".cxx": "C-family", ".hpp": "C-family", ".hh": "C-family", ".cs": "C#", ".rb": "Ruby", ".php": "PHP",
         ".swift": "Swift"}
JS_IMPORT = re.compile(r"\s*import\s+(?:type\s+)?(?:[\w*{}\s,$]+?\s+from\s+)?['\"]([^'\"]+)['\"]")
JS_MULTI_END = re.compile(r"\s*\}\s*from\s+['\"]([^'\"]+)['\"]")  # the close of a multi-line import
JS_REEXPORT = re.compile(r"\s*export\s+(?:\*|\{[^}]*\})\s*from\s+['\"]([^'\"]+)['\"]")
JS_REQUIRE = re.compile(r"\brequire\(\s*['\"]([^'\"]+)['\"]\s*\)")
GO_BLOCK_ITEM = re.compile(r"\s*(?:[\w.]+\s+)?\"([^\"]+)\"")
GO_IMPORT = re.compile(r"import\s+(?:[\w.]+\s+)?\"([^\"]+)\"")
RUST_USE = re.compile(r"\s*(?:pub(?:\([^)]*\))?\s+)?use\s+([^;]+);")
RUST_CRATE = re.compile(r"\s*extern\s+crate\s+(\w+)")
JAVA_IMPORT = re.compile(r"\s*import\s+(static\s+)?([\w.]+(?:\.\*)?)(?:\s+as\s+\w+)?\s*;?\s*$")
KOTLIN_IMPORT = re.compile(r"\s*import\s+([\w.]+(?:\.\*)?)(?:\s+as\s+\w+)?\s*$")
INCLUDE = re.compile(r"\s*#\s*include\s*[<\"]([^>\"]+)[>\"]")
CS_USING = re.compile(r"\s*using\s+(static\s+)?([\w.]+)\s*;")
CS_ALIAS = re.compile(r"\s*using\s+(\w+)\s*=\s*([\w.<>]+)\s*;")
RUBY_REQUIRE = re.compile(r"\s*(require|require_relative)\s*\(?\s*['\"]([^'\"]+)['\"]")
PHP_USE = re.compile(r"\s*use\s+([\w\\]+)(?:\s+as\s+\w+)?\s*;")
PHP_INCLUDE = re.compile(r"\s*(?:require|include)(?:_once)?\s*\(?\s*['\"]([^'\"]+)['\"]")
SWIFT_IMPORT = re.compile(r"\s*(?:@testable\s+)?import\s+(?:(?:class|struct|func|var|let|enum|protocol|typealias)\s+)?"
                          r"([\w.]+)")


def python_rows(text, path):
    out = []
    for node in ast.walk(parse(text, path)):
        if isinstance(node, ast.Import):
            out += [(node.lineno, "import", a.name) for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            out.append((node.lineno, "from", "." * (node.level or 0) + (node.module or "")))
    return sorted(out)


def brace_rows(lines, ext):
    out, in_go_block = [], False
    for i, line in enumerate(lines, 1):
        if ext == ".go":
            if in_go_block:
                if line.strip() == ")":
                    in_go_block = False
                else:
                    m = GO_BLOCK_ITEM.match(line)
                    if m:
                        out.append((i, "import", m.group(1)))
                continue
            if re.match(r"import\s*\(", line):
                in_go_block = True
                continue
            m = GO_IMPORT.match(line)
            if m:
                out.append((i, "import", m.group(1)))
        elif ext in (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"):
            for rx, form in ((JS_IMPORT, "import"), (JS_MULTI_END, "import"), (JS_REEXPORT, "re-export")):
                m = rx.match(line)
                if m:
                    out.append((i, form, m.group(1)))
                    break
            out += [(i, "require", m.group(1)) for m in JS_REQUIRE.finditer(line)]
        elif ext == ".rs":
            m = RUST_USE.match(line)
            if m:
                out.append((i, "use", " ".join(m.group(1).split())))
            m = RUST_CRATE.match(line)
            if m:
                out.append((i, "extern crate", m.group(1)))
        elif ext in (".java", ".kt", ".kts"):
            rx = JAVA_IMPORT if ext == ".java" else KOTLIN_IMPORT
            m = rx.match(line)
            if m:
                static = bool(m.group(1)) if ext == ".java" else False
                out.append((i, "import static" if static else "import", m.group(2 if ext == ".java" else 1)))
        elif ext in (".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh"):
            m = INCLUDE.match(line)
            if m:
                out.append((i, "include", m.group(1)))
        elif ext == ".cs":
            m = CS_ALIAS.match(line)
            if m:
                out.append((i, "using alias", m.group(2)))
                continue
            m = CS_USING.match(line)
            if m:
                out.append((i, "using static" if m.group(1) else "using", m.group(2)))
        elif ext == ".rb":
            m = RUBY_REQUIRE.match(line)
            if m:
                out.append((i, m.group(1), m.group(2)))
        elif ext == ".php":
            m = PHP_USE.match(line)
            if m:
                out.append((i, "use", m.group(1)))
            m = PHP_INCLUDE.match(line)
            if m:
                out.append((i, "include", m.group(1)))
        elif ext == ".swift":
            m = SWIFT_IMPORT.match(line)
            if m:
                out.append((i, "import", m.group(1)))
    return out


inp = read_input()
path = inp["inputs"]["path"]
ext = os.path.splitext(path)[1].lower()
if ext not in LABEL:
    fail(f"{path}: no import rule for {ext or 'a file with no extension'}; imports-list-any reads Python, JS/TS, Go, "
         "Rust, Java, Kotlin, C-family, C#, Ruby, PHP and Swift files")
text = source(path)
if ext in (".py", ".pyi"):
    found = python_rows(text, path)
else:
    found = brace_rows([x[:-1] if x.endswith("\r") else x for x in text.split("\n")], ext)
rows = [{"line": ln, "form": form, "module": mod} for ln, form, mod in found]
emit({"path": path, "language": LABEL[ext], "total": len(rows), "imports": rows[:ROWS],
      "omitted": max(0, len(rows) - ROWS)})
