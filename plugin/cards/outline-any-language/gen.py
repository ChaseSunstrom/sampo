"""outline-any-language: the types, methods and functions of one source file in Python, JS/TS, Java, C#, Kotlin, Go, Rust
or Swift, each with its kind, name, line span, nesting level and signature."""
import ast
import os
import re

from cardkit import defs, emit, fail, parse, read_input, source

ROWS = 300  # rows the facts keep (the rest are counted in omitted)
SIG = 160  # characters of a row's signature
KW = {"if", "for", "while", "switch", "catch", "with", "return", "new", "throw", "else", "case", "yield", "await",
      "goto", "import", "package", "do", "try", "synchronized", "using", "lock", "foreach", "fixed"}
LANG = {".py": "python", ".pyi": "python", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js",
        ".tsx": "js", ".java": "clike", ".cs": "clike", ".kt": "kotlin", ".kts": "kotlin", ".go": "go",
        ".rs": "rust", ".swift": "swift"}
TABLES = {
    "js": [
        ("class", r"\s*(?:export\s+)?(?:default\s+)?(?:abstract\s+)?class\s+(\w+)"),
        ("interface", r"\s*(?:export\s+)?(?:declare\s+)?interface\s+(\w+)"),
        ("enum", r"\s*(?:export\s+)?(?:declare\s+)?(?:const\s+)?enum\s+(\w+)"),
        ("type", r"\s*(?:export\s+)?(?:declare\s+)?type\s+(\w+)\s*(?:<[^>]*>)?\s*="),
        ("function", r"\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\b\s*\*?\s*(\w+)"),
        ("function", r"\s*(?:export\s+)?(?:const|let|var)\s+(\w+)\s*(?::[^=]+)?=\s*(?:async\s+)?"
                     r"(?:function\b|\([^)]*\)\s*(?::[^=]+)?=>|\w+\s*=>)"),
        ("method", r"\s*(?:(?:public|private|protected|static|async|get|set|override|readonly|abstract)\s+)*\*?\s*"
                   r"(\w+)\s*(?:<[^>]*>)?\s*\([^)]*\)\s*(?::\s*[^{;]+)?\{"),
    ],
    "clike": [
        ("class", r"\s*(?:(?:public|private|protected|internal|abstract|final|static|sealed|partial|readonly|unsafe)"
                  r"\s+)*class\s+(\w+)"),
        ("interface", r"\s*(?:(?:public|private|protected|internal|abstract|sealed|partial|static|unsafe)\s+)*"
                      r"interface\s+(\w+)"),
        ("enum", r"\s*(?:(?:public|private|protected|internal|static)\s+)*enum\s+(\w+)"),
        ("record", r"\s*(?:(?:public|private|protected|internal|abstract|sealed|static|partial|readonly)\s+)*"
                   r"record\s+(?:struct\s+|class\s+)?(\w+)"),
        ("struct", r"\s*(?:(?:public|private|protected|internal|readonly|ref|partial|unsafe)\s+)*struct\s+(\w+)"),
        ("constructor", r"\s*(?:(?:public|private|protected|internal)\s+)+(\w+)\s*\("),
        ("method", r"\s*(?:(?:public|private|protected|internal|static|final|abstract|virtual|override|async|sealed|"
                   r"synchronized|native|default|extern|unsafe|new|partial|readonly)\s+)*(?:<[^>]+>\s+)?"
                   r"[\w<>\[\],.?]+(?:\[\])?\s+(\w+)\s*\("),
    ],
    "kotlin": [
        ("class", r"\s*(?:(?:public|private|protected|internal|abstract|open|sealed|data|enum|inner|annotation|value|"
                  r"companion)\s+)*class\s+(\w+)"),
        ("interface", r"\s*(?:(?:public|private|protected|internal|sealed|fun)\s+)*interface\s+(\w+)"),
        ("object", r"\s*(?:(?:public|private|protected|internal|data|companion)\s+)*object\s+(\w+)"),
        ("function", r"\s*(?:(?:public|private|protected|internal|open|override|abstract|suspend|inline|operator|"
                     r"infix|tailrec|external|const|actual|expect)\s+)*fun\s+(?:<[^>]+>\s+)?(?:[\w.]+\.)?(\w+)\s*\("),
    ],
    "go": [  # Go declarations sit at column 0, so these patterns are anchored there
        ("method", r"func\s+\(\s*\w*\s*\*?\s*\w+(?:\[[^\]]*\])?\s*\)\s*(\w+)\s*(?:\[[^\]]*\]\s*)?\("),
        ("function", r"func\s+(\w+)\s*(?:\[[^\]]*\]\s*)?\("),
        ("struct", r"type\s+(\w+)\s+struct\b"),
        ("interface", r"type\s+(\w+)\s+interface\b"),
        ("type", r"type\s+(\w+)\s+\S"),
        ("var", r"var\s+(\w+)"),
        ("const", r"const\s+(\w+)"),
    ],
    "rust": [
        ("function", r"\s*(?:pub(?:\([^)]*\))?\s+)?(?:default\s+)?(?:const\s+)?(?:async\s+)?(?:unsafe\s+)?"
                     r"(?:extern\s+\"[^\"]*\"\s+)?fn\s+(\w+)"),
        ("struct", r"\s*(?:pub(?:\([^)]*\))?\s+)?struct\s+(\w+)"),
        ("enum", r"\s*(?:pub(?:\([^)]*\))?\s+)?enum\s+(\w+)"),
        ("trait", r"\s*(?:pub(?:\([^)]*\))?\s+)?(?:unsafe\s+)?trait\s+(\w+)"),
        ("mod", r"\s*(?:pub(?:\([^)]*\))?\s+)?mod\s+(\w+)"),
        ("type", r"\s*(?:pub(?:\([^)]*\))?\s+)?type\s+(\w+)"),
        ("const", r"\s*(?:pub(?:\([^)]*\))?\s+)?(?:const|static)\s+(?:mut\s+)?(\w+)\s*:"),
        ("impl", r"\s*impl\b(?:<[^>]*>)?\s+(?:[\w:]+(?:<[^>]*>)?\s+for\s+)?(\w+)"),
    ],
    "swift": [
        ("function", r"\s*(?:(?:public|open|private|fileprivate|internal|final|static|class|override|required|"
                     r"convenience|mutating|nonmutating|dynamic|@\w+)\s+)*func\s+(\w+)"),
        ("init", r"\s*(?:(?:public|open|private|fileprivate|internal|required|convenience|override)\s+)*(init)\b"),
        ("class", r"\s*(?:(?:public|open|private|fileprivate|internal|final)\s+)*class\s+(\w+)"),
        ("struct", r"\s*(?:(?:public|private|fileprivate|internal)\s+)*struct\s+(\w+)"),
        ("enum", r"\s*(?:(?:public|private|fileprivate|internal|indirect)\s+)*enum\s+(\w+)"),
        ("protocol", r"\s*(?:(?:public|private|fileprivate|internal)\s+)*protocol\s+(\w+)"),
        ("extension", r"\s*(?:(?:public|private|fileprivate|internal)\s+)*extension\s+([\w.]+)"),
        ("actor", r"\s*(?:(?:public|private|fileprivate|internal)\s+)*actor\s+(\w+)"),
    ],
}
TABLES = {k: [(kind, re.compile(p)) for kind, p in v] for k, v in TABLES.items()}
LABEL = {"python": "Python", "js": "JavaScript or TypeScript", "clike": "Java or C#", "kotlin": "Kotlin", "go": "Go",
         "rust": "Rust", "swift": "Swift"}
CHAR = re.compile(r"'(?:\\.|[^\\'])'")  # a char literal; a lifetime such as 'a is code


def decl(table, line):
    """(kind, name) when the line starts a declaration of the table, else None."""
    for kind, rx in table:
        m = rx.match(line)
        if m and m.group(1) not in KW:
            return kind, m.group(1)
    return None


def code_of(line, lang, state):
    """The characters of a line outside strings and comments; state[0] is True inside a block comment."""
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
    """One pass over the file: each line's code, and where each { closes, so no declaration reads what another did."""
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
    """The 1-based last line of the declaration whose header is line index i: where its braces close; for one with no
    block, the ';' that ends it outside brackets, a blank line or the next declaration (the line before it); or the
    line before the enclosing block's close. A header still open after 500 lines ends on its own line."""
    par, opened, k, j = 0, False, i, 0
    while k < len(lines):
        if k > i and not opened:
            if par == 0 and (decl(table, lines[k]) or not lines[k].strip()):
                return k  # 1-based number of the line before k
            if k - i >= 500:
                return i + 1
        while j < len(codes[k]):
            ch = codes[k][j]
            if ch == "{":
                if (k, j) not in shuts:
                    return len(lines)
                k, j = shuts[k, j]  # on to its closing brace: what lies between is inside the block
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


def python_rows(text, path):
    tree = parse(text, path)
    rows = []
    for q, node, parent in defs(tree):
        kind = "class" if isinstance(node, ast.ClassDef) else ("method" if isinstance(parent, ast.ClassDef)
                                                               else "function")
        rows.append({"kind": kind, "name": node.name, "line": node.lineno, "end_line": node.end_lineno,
                     "sig": text.split("\n")[node.lineno - 1].strip()})
    return rows


def other_rows(lines, lang):
    table, rows = TABLES[lang], []
    codes, shuts = index_of(lines, lang)
    for i, line in enumerate(lines):
        hit = decl(table, line)
        if hit:
            kind, name = hit
            rows.append({"kind": kind, "name": name, "line": i + 1, "end_line": block_end(lines, i, table, codes, shuts),
                         "sig": line.strip()})
    return rows


inp = read_input()
path = inp["inputs"]["path"]
ext = os.path.splitext(path)[1].lower()
if ext not in LANG:
    fail(f"{path}: no outline for {ext or 'a file with no extension'}; outline-any-language reads Python, JS/TS, "
         "Java, C#, Kotlin, Go, Rust and Swift files")
lang = LANG[ext]
text = source(path)
if lang == "python":
    raw = python_rows(text, path)
else:
    lines = [x[:-1] if x.endswith("\r") else x for x in text.split("\n")]
    raw = other_rows(lines, lang)
raw.sort(key=lambda r: r["line"])  # source order, whichever walk found each declaration
for r in raw[:ROWS]:  # the level is counted for the rows kept: all rows can be many on a big file
    r["level"] = sum(1 for s in raw if s is not r and s["line"] < r["line"] <= s["end_line"])
    r["signature"] = r.pop("sig").split("{")[0].rstrip(": ")
    if len(r["signature"]) > SIG:
        r["signature"] = r["signature"][:SIG - 3] + "..."
rows = [{k: r[k] for k in ("kind", "name", "line", "end_line", "level", "signature")} for r in raw[:ROWS]]
emit({"path": path, "language": LABEL[lang], "total": len(rows), "rows": rows[:ROWS],
      "omitted": max(0, len(rows) - ROWS)})
