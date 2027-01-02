"""tests-without-asserts: the test functions in a folder or glob whose body holds no assertion-like call. Python is read by
ast: a test is a def or async def named test, test_... or testX, and its body is every node under it. JS/TS, Go, Rust and
Java are read after a copy of each file whose comments and string or char literal contents are blanked, so an assert in a
string or a comment counts for nothing: Go, Rust and Java take the test's brace block, JS/TS the whole it(...) or test(...)
call, with its name the first string argument."""
import ast
import glob
import os
import re

from cardkit import emit, fail, read_input, utf8_text

ROWS = 300  # rows the facts keep (the rest are counted in omitted)
NOTE = ("Python follows calls to same-file helpers; JS/TS, Go, Rust and Java read only the test's own body, so an "
        "assert kept in a helper there counts as none")
LANG ={".py": "py", ".pyi": "py", ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js", ".ts": "js", ".tsx": "js",
        ".go": "go", ".rs": "rs", ".java": "java"}
QUOTES = {"js": "\"'`", "go": "\"`", "rs": "\"", "java": "\""}  # the string quotes of each language
PY_TEST = re.compile(r"test(?:_|[A-Z0-9]|$)")
PY_ASSERT_CALLS = {"raises", "warns", "fail", "expect", "should"}
JS_CALL = re.compile(r"(?<![\w$.])(?:it|test|specify)(?:\.only)?\s*\(")
JS_NAME = re.compile(r"""\s*(['"`])((?:\\.|(?!\1)[^\\\n])*)\1""")
GO_TEST = re.compile(r"^func\s+(Test(?![a-z])\w*)\s*\(\s*\w+\s+\*testing\.T\s*\)\s*\{", re.M)
RUST_TEST = re.compile(r"#\[(?:[\w:]*::)?test\b[^\]]*\]\s*(?:#\[[^\]]*\]\s*)*(?:pub(?:\([^)]*\))?\s+)?"
                       r"(?:async\s+)?(?:unsafe\s+)?fn\s+(\w+)[^{;]*\{")
JAVA_TEST = re.compile(r"@(?:Parameterized|Repeated)?Test\b(?:\([^)]*\))?(?:\s*@\w+(?:\([^)]*\))?)*\s*"
                       r"(?:(?:public|private|protected|static|final|synchronized)\s+)*void\s+(\w+)\s*\([^)]*\)"
                       r"\s*(?:throws\s+[\w.,\s]+?)?\s*\{")
RAW = re.compile(r'r(#*)"')  # a Rust raw string opener: r" or r#" ...
CHAR = re.compile(r"'(?:\\[^'\n]{1,12}|[^\\'\n])'")  # a char literal; a Rust lifetime ('a) is none
ASSERT = {
    "js": re.compile(r"\bexpect\s*\(|\bassert\w*\s*[.(]|\.should\b|\bt\.(?:ok|equal|strictEqual|deepEqual|throws|fail|error|match)\s*\("),
    "go": re.compile(r"\b[tb]\.(?:Error|Errorf|Fatal|Fatalf|Fail|FailNow)\s*\(|\b(?:assert|require)\.[A-Z]\w*\s*\("),
    "rs": re.compile(r"\b\w*assert\w*!"),
    "java": re.compile(r"\bassert\w*\s*\(|\bassert\s+[^\s(]|\bAssert\.\w+\s*\(|\bfail\s*\("),
}


def mask(text, lang):
    """text with comments and string or char literal contents blanked to spaces; newlines and the length are kept."""
    out = list(text)
    n = len(text)

    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    i = 0
    while i < n:
        ch = text[i]
        if text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            blank(i, j)
            i = j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            blank(i, j)
            i = j
        elif lang == "java" and text.startswith('"""', i):
            j = text.find('"""', i + 3)
            j = n if j < 0 else j + 3
            blank(i + 3, j - 3)
            i = j
        elif lang == "rs" and ch == "r" and RAW.match(text, i) and not (i and (text[i - 1].isalnum() or text[i - 1] == "_")):
            hashes = RAW.match(text, i).group(1)
            start, close = i + len(hashes) + 2, '"' + hashes
            j = text.find(close, start)
            j = n if j < 0 else j
            blank(start, j)
            i = j + len(close)
        elif lang != "js" and ch == "'":
            m = CHAR.match(text, i)
            if m:
                blank(i + 1, m.end() - 1)
                i = m.end()
            else:
                i += 1
        elif ch in QUOTES[lang]:
            j = i + 1
            while j < n and text[j] != ch:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == "\n" and ch != "`" and lang != "rs":
                    break  # an unterminated string ends at its line
                j += 1
            blank(i + 1, j)
            i = j + 1
        else:
            i += 1
    return "".join(out)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def block_end(masked, at, open_ch, close_ch):
    """The index just past the bracket pair that opens at masked[at]."""
    depth = 0
    for k in range(at, len(masked)):
        if masked[k] == open_ch:
            depth += 1
        elif masked[k] == close_ch:
            depth -= 1
            if depth == 0:
                return k + 1
    return len(masked)


def py_calls(fn):
    """(the simple names fn calls, whether fn asserts itself)."""
    names, direct = set(), False
    for node in ast.walk(fn):
        if isinstance(node, ast.Assert):
            direct = True
        elif isinstance(node, ast.Call):
            # every name in the callee: (self.assertIn if ok else self.assertNotIn)(...) calls an assert too
            heads = {n.attr if isinstance(n, ast.Attribute) else n.id for n in ast.walk(node.func)
                     if isinstance(n, (ast.Attribute, ast.Name))}
            names |= heads
            if any(h.lstrip("_").startswith("assert") or h in PY_ASSERT_CALLS for h in heads):
                direct = True
    return names, direct


def py_tests(text):
    """(line, qualified name, has an assertion) for each test function of a Python file; SyntaxError when it won't parse.
    A test that calls a function or method defined in the same file is checked through it, to a fixed point, so an
    assertion kept in a helper counts. A helper in another file is not followed: its test is listed."""
    tree = ast.parse(text.lstrip("\ufeff"))
    defs = []  # (node, qualified name)

    def collect(node, prefix):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, ast.ClassDef):
                collect(ch, prefix + ch.name + ".")
            elif isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                defs.append((ch, prefix + ch.name))
                collect(ch, prefix)
            else:
                collect(ch, prefix)

    collect(tree, "")
    calls = {id(fn): py_calls(fn) for fn, _ in defs}
    asserting = {fn.name for fn, _ in defs if calls[id(fn)][1]}
    changed = True
    while changed:
        changed = False
        for fn, _ in defs:
            if fn.name not in asserting and calls[id(fn)][0] & asserting:
                asserting.add(fn.name)
                changed = True
    return [(fn.lineno, qual, fn.name in asserting) for fn, qual in defs if PY_TEST.match(fn.name)]


def js_tests(text, masked):
    out = []
    for m in JS_CALL.finditer(masked):
        nm = JS_NAME.match(text, m.end())  # the name is read from the text, the call from the masked copy
        if nm:
            out.append((line_of(text, m.start()), nm.group(2), masked[m.start():block_end(masked, m.end() - 1, "(", ")")]))
    return out


def go_tests(text, masked):
    return [(line_of(text, m.start()), m.group(1), masked[m.start():block_end(masked, m.end() - 1, "{", "}")])
            for m in GO_TEST.finditer(masked)]


def rs_tests(text, masked):
    return [(line_of(text, m.start(1)), m.group(1), masked[m.end() - 1:block_end(masked, m.end() - 1, "{", "}")])
            for m in RUST_TEST.finditer(masked)]


def java_tests(text, masked):
    return [(line_of(text, m.start(1)), m.group(1), masked[m.end() - 1:block_end(masked, m.end() - 1, "{", "}")])
            for m in JAVA_TEST.finditer(masked)]


FIND = {"js": js_tests, "go": go_tests, "rs": rs_tests, "java": java_tests}


def tests_of(name, text):
    """(line, name, has an assertion) for each test of one file."""
    lang = LANG[os.path.splitext(name)[1].lower()]
    if lang == "py":
        return py_tests(text)
    masked = mask(text, lang)
    return [(ln, nm, bool(ASSERT[lang].search(body))) for ln, nm, body in FIND[lang](text, masked)]


inp = read_input()["inputs"]
root = inp["root"]
names = sorted(p for p in glob.glob("**/*", recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))
if not names:
    fail(f"no file in the worktree matches {root!r}")
rows, unparsed, scanned, tests = [], [], 0, 0
for name in names:
    if os.path.splitext(name)[1].lower() not in LANG:
        continue
    text = utf8_text(name)
    if text is None:
        unparsed.append({"file": name, "error": "not UTF-8 text"})
        continue
    scanned += 1
    try:
        found = tests_of(name, text)
    except SyntaxError as e:
        unparsed.append({"file": name, "error": f"syntax error at line {e.lineno}"})
        continue
    tests += len(found)
    rows += [{"file": name, "line": ln, "name": nm} for ln, nm, ok in found if not ok]
emit({"root": root, "files": scanned, "tests": tests, "without_asserts": len(rows), "rows": rows[:ROWS],
      "omitted": max(0, len(rows) - ROWS), "unparsed": unparsed, "note": NOTE})
