"""imports-list-any's checker: the rows are read again from the file: Python by its own ast nodes, other languages line by
line with the same import forms, and compared with the report."""
import ast
import os
import re

from cardkit import fail, read_input

ROWS = 300  # the same bound as gen.py
LABEL = {".py": "Python", ".pyi": "Python", ".js": "JavaScript or TypeScript", ".jsx": "JavaScript or TypeScript",
         ".mjs": "JavaScript or TypeScript", ".cjs": "JavaScript or TypeScript", ".ts": "JavaScript or TypeScript",
         ".tsx": "JavaScript or TypeScript", ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin",
         ".kts": "Kotlin", ".c": "C-family", ".h": "C-family", ".cc": "C-family", ".cpp": "C-family",
         ".cxx": "C-family", ".hpp": "C-family", ".hh": "C-family", ".cs": "C#", ".rb": "Ruby", ".php": "PHP",
         ".swift": "Swift"}
inp = read_input()
facts, path = inp["facts"], inp["inputs"]["path"]
ext = os.path.splitext(path)[1].lower()
with open(path, "rb") as fh:
    text = fh.read().decode("utf-8")
want = []
if ext in (".py", ".pyi"):
    for node in ast.walk(ast.parse(text, filename=path)):
        if isinstance(node, ast.Import):
            want += [(node.lineno, "import", a.name) for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            want.append((node.lineno, "from", "." * (node.level or 0) + (node.module or "")))
    want.sort()
else:
    if ext not in LABEL:
        fail(f"the report covers a file this checker doesn't read: {path}")
    lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
    pats = {
        ".js": [(r"\s*import\s+(?:type\s+)?(?:[\w*{}\s,$]+?\s+from\s+)?['\"]([^'\"]+)['\"]", "import"),
                (r"\s*\}\s*from\s+['\"]([^'\"]+)['\"]", "import"),
                (r"\s*export\s+(?:\*|\{[^}]*\})\s*from\s+['\"]([^'\"]+)['\"]", "re-export")],
        ".rs": [(r"\s*(?:pub(?:\([^)]*\))?\s+)?use\s+([^;]+);", "use")],
        ".java": [(r"\s*import\s+(static\s+)?([\w.]+(?:\.\*)?)(?:\s+as\s+\w+)?\s*;?\s*$", "import")],
        ".kt": [(r"\s*import\s+([\w.]+(?:\.\*)?)(?:\s+as\s+\w+)?\s*$", "import")],
        ".cs": [(r"\s*using\s+(\w+)\s*=\s*([\w.<>]+)\s*;", "using alias"),
                (r"\s*using\s+(static\s+)?([\w.]+)\s*;", "using")],
        ".rb": [(r"\s*(require|require_relative)\s*\(?\s*['\"]([^'\"]+)['\"]", None)],
        ".php": [(r"\s*use\s+([\w\\]+)(?:\s+as\s+\w+)?\s*;", "use"),
                 (r"\s*(?:require|include)(?:_once)?\s*\(?\s*['\"]([^'\"]+)['\"]", "include")],
        ".swift": [(r"\s*(?:@testable\s+)?import\s+(?:(?:class|struct|func|var|let|enum|protocol|typealias)\s+)?"
                    r"([\w.]+)", "import")],
    }
    if ext in (".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh"):
        pats = {ext: [(r"\s*#\s*include\s*[<\"]([^>\"]+)[>\"]", "include")]}
    if ext == ".go":
        pats = {ext: [(r"import\s+(?:[\w.]+\s+)?\"([^\"]+)\"", "import")]}
    key = ".js" if ext in (".jsx", ".mjs", ".cjs", ".ts", ".tsx") else ext
    compiled = [(re.compile(p), form) for p, form in pats.get(key, [])]
    in_go = False
    for i, line in enumerate(lines, 1):
        if ext == ".go":
            if in_go:
                if line.strip() == ")":
                    in_go = False
                    continue
                m = re.match(r"\s*(?:[\w.]+\s+)?\"([^\"]+)\"", line)
                if m:
                    want.append((i, "import", m.group(1)))
                continue
            if re.match(r"import\s*\(", line):
                in_go = True
                continue
        for rx, form in compiled:
            m = rx.match(line)
            if m:
                if ext == ".java":
                    want.append((i, "import static" if m.group(1) else "import", m.group(2)))
                elif ext == ".cs" and form == "using":
                    want.append((i, "using static" if m.group(1) else "using", m.group(2)))
                elif ext == ".rb":
                    want.append((i, m.group(1), m.group(2)))
                elif ext == ".rs":
                    want.append((i, form, " ".join(m.group(1).split())))
                elif ext == ".php" and form == "use":
                    want.append((i, form, m.group(1)))
                else:
                    want.append((i, form, m.group(m.lastindex)))
                break
        if ext in (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"):
            want += [(i, "require", m.group(1)) for m in re.finditer(r"\brequire\(\s*['\"]([^'\"]+)['\"]\s*\)", line)]
        if ext == ".rs":
            m = re.match(r"\s*extern\s+crate\s+(\w+)", line)
            if m:
                want.append((i, "extern crate", m.group(1)))
if not isinstance(facts, dict):
    fail("the report isn't an object")
rows = [{"line": ln, "form": f, "module": m} for ln, f, m in want]
if facts.get("total") != len(rows) or facts.get("language") != LABEL[ext] or \
        facts.get("imports") != rows[:ROWS] or facts.get("omitted") != max(0, len(rows) - ROWS):
    got = facts.get("imports") or []
    where = next((i for i, (a, b) in enumerate(zip(got, rows)) if a != b), min(len(got), len(rows)))
    fail(f"the imports differ from {path} at row {where + 1}: the file gives "
         f"{rows[where] if where < len(rows) else 'no row'}; the report says {facts.get('total')} rows")
