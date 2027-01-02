"""outline-any-language's checker: the rows are derived again from the file's text (Python by its own ast walk, other
languages by the same declaration patterns and a brace count), then compared with the report row by row."""
import ast
import os
import re

from cardkit import fail, read_input

ROWS, SIG = 300, 160  # the same bounds as gen.py
KW = {"if", "for", "while", "switch", "catch", "with", "return", "new", "throw", "else", "case", "yield", "await",
      "goto", "import", "package", "do", "try", "synchronized", "using", "lock", "foreach", "fixed"}
LANG = {".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js", ".tsx": "js", ".java": "clike",
        ".cs": "clike", ".kt": "kotlin", ".kts": "kotlin", ".go": "go", ".rs": "rust", ".swift": "swift"}
PATS = {
    "js": [("class", r"\s*(?:export\s+)?(?:default\s+)?(?:abstract\s+)?class\s+(\w+)"),
           ("interface", r"\s*(?:export\s+)?(?:declare\s+)?interface\s+(\w+)"),
           ("enum", r"\s*(?:export\s+)?(?:declare\s+)?(?:const\s+)?enum\s+(\w+)"),
           ("type", r"\s*(?:export\s+)?(?:declare\s+)?type\s+(\w+)\s*(?:<[^>]*>)?\s*="),
           ("function", r"\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\b\s*\*?\s*(\w+)"),
           ("function", r"\s*(?:export\s+)?(?:const|let|var)\s+(\w+)\s*(?::[^=]+)?=\s*(?:async\s+)?"
                        r"(?:function\b|\([^)]*\)\s*(?::[^=]+)?=>|\w+\s*=>)"),
           ("method", r"\s*(?:(?:public|private|protected|static|async|get|set|override|readonly|abstract)\s+)*\*?\s*"
                      r"(\w+)\s*(?:<[^>]*>)?\s*\([^)]*\)\s*(?::\s*[^{;]+)?\{")],
    "clike": [("class", r"\s*(?:(?:public|private|protected|internal|abstract|final|static|sealed|partial|readonly|"
                        r"unsafe)\s+)*class\s+(\w+)"),
              ("interface", r"\s*(?:(?:public|private|protected|internal|abstract|sealed|partial|static|unsafe)\s+)*"
                            r"interface\s+(\w+)"),
              ("enum", r"\s*(?:(?:public|private|protected|internal|static)\s+)*enum\s+(\w+)"),
              ("record", r"\s*(?:(?:public|private|protected|internal|abstract|sealed|static|partial|readonly)\s+)*"
                         r"record\s+(?:struct\s+|class\s+)?(\w+)"),
              ("struct", r"\s*(?:(?:public|private|protected|internal|readonly|ref|partial|unsafe)\s+)*struct\s+(\w+)"),
              ("constructor", r"\s*(?:(?:public|private|protected|internal)\s+)+(\w+)\s*\("),
              ("method", r"\s*(?:(?:public|private|protected|internal|static|final|abstract|virtual|override|async|"
                         r"sealed|synchronized|native|default|extern|unsafe|new|partial|readonly)\s+)*(?:<[^>]+>\s+)?"
                         r"[\w<>\[\],.?]+(?:\[\])?\s+(\w+)\s*\(")],
    "kotlin": [("class", r"\s*(?:(?:public|private|protected|internal|abstract|open|sealed|data|enum|inner|annotation|"
                         r"value|companion)\s+)*class\s+(\w+)"),
               ("interface", r"\s*(?:(?:public|private|protected|internal|sealed|fun)\s+)*interface\s+(\w+)"),
               ("object", r"\s*(?:(?:public|private|protected|internal|data|companion)\s+)*object\s+(\w+)"),
               ("function", r"\s*(?:(?:public|private|protected|internal|open|override|abstract|suspend|inline|"
                            r"operator|infix|tailrec|external|const|actual|expect)\s+)*fun\s+(?:<[^>]+>\s+)?"
                            r"(?:[\w.]+\.)?(\w+)\s*\(")],
    "go": [("method", r"func\s+\(\s*\w*\s*\*?\s*\w+(?:\[[^\]]*\])?\s*\)\s*(\w+)\s*(?:\[[^\]]*\]\s*)?\("),
           ("function", r"func\s+(\w+)\s*(?:\[[^\]]*\]\s*)?\("),
           ("struct", r"type\s+(\w+)\s+struct\b"), ("interface", r"type\s+(\w+)\s+interface\b"),
           ("type", r"type\s+(\w+)\s+\S"), ("var", r"var\s+(\w+)"), ("const", r"const\s+(\w+)")],
    "rust": [("function", r"\s*(?:pub(?:\([^)]*\))?\s+)?(?:default\s+)?(?:const\s+)?(?:async\s+)?(?:unsafe\s+)?"
                          r"(?:extern\s+\"[^\"]*\"\s+)?fn\s+(\w+)"),
             ("struct", r"\s*(?:pub(?:\([^)]*\))?\s+)?struct\s+(\w+)"),
             ("enum", r"\s*(?:pub(?:\([^)]*\))?\s+)?enum\s+(\w+)"),
             ("trait", r"\s*(?:pub(?:\([^)]*\))?\s+)?(?:unsafe\s+)?trait\s+(\w+)"),
             ("mod", r"\s*(?:pub(?:\([^)]*\))?\s+)?mod\s+(\w+)"),
             ("type", r"\s*(?:pub(?:\([^)]*\))?\s+)?type\s+(\w+)"),
             ("const", r"\s*(?:pub(?:\([^)]*\))?\s+)?(?:const|static)\s+(?:mut\s+)?(\w+)\s*:"),
             ("impl", r"\s*impl\b(?:<[^>]*>)?\s+(?:[\w:]+(?:<[^>]*>)?\s+for\s+)?(\w+)")],
    "swift": [("function", r"\s*(?:(?:public|open|private|fileprivate|internal|final|static|class|override|required|"
                           r"convenience|mutating|nonmutating|dynamic|@\w+)\s+)*func\s+(\w+)"),
              ("init", r"\s*(?:(?:public|open|private|fileprivate|internal|required|convenience|override)\s+)*(init)\b"),
              ("class", r"\s*(?:(?:public|open|private|fileprivate|internal|final)\s+)*class\s+(\w+)"),
              ("struct", r"\s*(?:(?:public|private|fileprivate|internal)\s+)*struct\s+(\w+)"),
              ("enum", r"\s*(?:(?:public|private|fileprivate|internal|indirect)\s+)*enum\s+(\w+)"),
              ("protocol", r"\s*(?:(?:public|private|fileprivate|internal)\s+)*protocol\s+(\w+)"),
              ("extension", r"\s*(?:(?:public|private|fileprivate|internal)\s+)*extension\s+([\w.]+)"),
              ("actor", r"\s*(?:(?:public|private|fileprivate|internal)\s+)*actor\s+(\w+)")],
}
PATS = {k: [(kind, re.compile(p)) for kind, p in v] for k, v in PATS.items()}
CHAR = re.compile(r"'(?:\\.|[^\\'])'")


def decl(table, line):
    for kind, rx in table:
        m = rx.match(line)
        if m and m.group(1) not in KW:
            return kind, m.group(1)
    return None


def code_of(line, lang, state):
    out, i, n = [], 0, len(line)
    while i < n:
        if state[0]:
            j = line.find("*/", i)
            if j < 0:
                break
            state[0], i = False, j + 2
            continue
        if line.startswith("//", i):
            break
        if line.startswith("/*", i):
            state[0], i = True, i + 2
            continue
        c = line[i]
        quotes = {'"', "'", "`"} if lang == "js" else ({'"', "`"} if lang == "go" else {'"'})
        if c in quotes and (c != "'" or lang == "js"):
            j = i + 1
            while j < n and line[j] != c:
                j += 2 if line[j] == "\\" and c != "`" else 1
            i = j + 1
            continue
        if c == "'" and lang != "js":
            m = CHAR.match(line, i)
            if m:
                i = m.end()
                continue
        out.append(c)
        i += 1
    return "".join(out)


def index_of(lines, lang):
    """One pass: each line's code, and where each { closes."""
    state, codes, shuts, opens = [False], [], {}, []
    for k, line in enumerate(lines):
        codes.append(code_of(line, lang, state))
        for j, ch in enumerate(codes[k]):
            if ch == "{":
                opens.append((k, j))
            elif ch == "}" and opens:
                shuts[opens.pop()] = (k, j)
    return codes, shuts


def block_end(lines, i, table, codes, shuts):
    """Recounted here: a block's braces, or a block-less declaration's own ';' outside brackets, with the same stops."""
    par, opened, k, j = 0, False, i, 0
    while k < len(lines):
        if k > i and not opened:
            if par == 0 and (decl(table, lines[k]) or not lines[k].strip()):
                return k
            if k - i >= 500:
                return i + 1
        while j < len(codes[k]):
            ch = codes[k][j]
            if ch == "{":
                if (k, j) not in shuts:
                    return len(lines)
                k, j = shuts[k, j]
                opened = True
            elif ch == "}":
                return max(k, i + 1)
            elif ch in "([":
                par += 1
            elif ch in ")]":
                par -= 1
            elif ch == ";" and par == 0:
                return k + 1
            j += 1
        if opened:
            return k + 1
        k, j = k + 1, 0
    return len(lines)


def sig_of(line):
    s = line.strip().split("{")[0].rstrip(": ")
    return s if len(s) <= SIG else s[:SIG - 3] + "..."


inp = read_input()
facts, path = inp["facts"], inp["inputs"]["path"]
ext = os.path.splitext(path)[1].lower()
with open(path, "rb") as fh:
    text = fh.read().decode("utf-8")
if ext in (".py", ".pyi"):
    tree = ast.parse(text, filename=path)
    lines_py = text.split("\n")
    want, lang = [], "Python"
    parent_of = {}
    for node in ast.walk(tree):
        for ch in ast.iter_child_nodes(node):
            parent_of[id(ch)] = node
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            par = parent_of.get(id(node))
            while par is not None and not isinstance(par, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef,
                                                           ast.Module)):
                par = parent_of.get(id(par))  # an if or try between a method and its class is still the class's
            kind = "class" if isinstance(node, ast.ClassDef) else (
                "method" if isinstance(par, ast.ClassDef) else "function")
            want.append({"kind": kind, "name": node.name, "line": node.lineno, "end_line": node.end_lineno,
                         "signature": sig_of(lines_py[node.lineno - 1])})
else:
    if ext not in LANG:
        fail(f"the report covers a file this checker doesn't read: {path}")
    lang = {"js": "JavaScript or TypeScript", "clike": "Java or C#", "kotlin": "Kotlin", "go": "Go", "rust": "Rust",
            "swift": "Swift"}[LANG[ext]]
    lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
    want = []
    codes, shuts = index_of(lines, LANG[ext])
    for i, line in enumerate(lines):
        hit = decl(PATS[LANG[ext]], line)
        if hit:
            want.append({"kind": hit[0], "name": hit[1], "line": i + 1,
                         "end_line": block_end(lines, i, PATS[LANG[ext]], codes, shuts),
                         "signature": sig_of(line)})
want.sort(key=lambda r: r["line"])  # source order, as gen.py gives it
for r in want[:ROWS]:
    r["level"] = sum(1 for s in want if s is not r and s["line"] < r["line"] <= s["end_line"])
if not isinstance(facts, dict):
    fail("the report isn't an object")
if facts.get("language") != lang or facts.get("total") != len(want):
    fail(f"the report says {facts.get('language')} with {facts.get('total')} rows; {path} gives {lang} with "
         f"{len(want)}")
keys = ("kind", "name", "line", "end_line", "level", "signature")
expect = [{k: r[k] for k in keys} for r in want[:ROWS]]
if facts.get("rows") != expect or facts.get("omitted") != max(0, len(want) - ROWS):
    got = facts.get("rows") or []
    where = next((i for i, (a, b) in enumerate(zip(got, expect)) if a != b), min(len(got), len(expect)))
    fail(f"the rows differ from {path} at row {where + 1}: the file gives "
         f"{str(expect[where]) if where < len(expect) else 'no row'}"[:400])
