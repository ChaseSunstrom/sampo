"""imports-unused-any's checker: every name the report calls unused is looked for again in the file's code (strings and
comments left out, a JS template counted as code), and each count of comment-only uses is recounted. It checks that
the report's unused names are really unused; it does not re-find every import, so a used import the report missed
would pass here (the repo check compares the full list by hand)."""
import os
import re

from cardkit import fail, read_input

CHAR = re.compile(r"'(?:\\.|[^\\'])'")
IMPORTISH = re.compile(r"\s*(?:import\s|using\s+(?:static\s+)?[\w.]+\s*(?:=\s*[\w.<>]+\s*)?;|use\s|pub\s+use\s|"
                       r"extern\s+crate\s|package\s|#\s*include\b|(?:const|let|var)\s+\w+\s*=\s*require\()")


def split_code(text, lang):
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


def without_imports(lines, lang):
    """The lines with every import statement blanked: a superset of the lines gen.py leaves out."""
    kept, state = [], None
    for line in lines:
        if state == "js":
            kept.append("")
            state = None if re.search(r"from\s+['\"]", line) else state
            continue
        if state == "rust":
            kept.append("")
            state = None if ";" in line else state
            continue
        if state == "go":
            kept.append("")
            state = None if line.strip() == ")" else state
            continue
        if lang == "js" and re.match(r"\s*import\b", line) and not re.search(r"from\s+['\"]|import\s+['\"]", line):
            state = "js"
            kept.append("")
            continue
        if lang == "go" and re.match(r"import\s*\(", line):
            state = "go"
            kept.append("")
            continue
        if lang == "rust" and re.match(r"\s*(?:pub(?:\([^)]*\))?\s+)?use\s", line):
            state = None if ";" in line else "rust"
            kept.append("")
            continue
        kept.append("" if IMPORTISH.match(line) else line)
    return kept


inp = read_input()
facts, path = inp["facts"], inp["inputs"]["path"]
ext = os.path.splitext(path)[1].lower()
lang = {".java": "java", ".kt": "kotlin", ".kts": "kotlin", ".go": "go", ".rs": "rust", ".cs": "cs"}.get(ext, "js")
with open(path, "rb") as fh:
    text = fh.read().decode("utf-8")
lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
code, comments = split_code("\n".join(without_imports(lines, lang)), lang)
if not isinstance(facts, dict):
    fail("the report isn't an object")
for u in facts.get("unused") or []:
    name = str(u.get("name"))
    rx = re.compile(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])")
    if rx.search(code):
        fail(f"{name!r} is said to be unused at line {u.get('line')} of {path}, but the code uses it")
    if u.get("only_in_comments") != len(rx.findall(comments)):
        fail(f"{name!r} says {u.get('only_in_comments')} comment uses; {path} has {len(rx.findall(comments))}")
    if not (isinstance(u.get("line"), int) and 1 <= u["line"] <= len(lines)):
        fail(f"{name!r} is at line {u.get('line')}, which {path} doesn't have")
