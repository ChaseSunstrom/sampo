"""def-body: the whole definition a name picks out, with its exact lines. Python is read by ast (decorators included, and
module-level constants too). Rust, JavaScript/TypeScript and shell are read by a header regex and a brace match over a
copy of the file whose strings, chars, template literals and comments are blanked, so a brace in any of them is no
brace; the line count never changes."""
import ast
import difflib
import os
import re

from cardkit import defs, emit, fail, parse, read_input, source

MAX_MATCHES = 20
MAX_CHARS = 400  # T-13943: the characters kept of one body line; a longer one sets the match's truncated flag
LANG = {".py": "py", ".pyi": "py", ".rs": "rust", ".js": "js", ".mjs": "js", ".cjs": "js", ".jsx": "js",
        ".ts": "js", ".tsx": "js", ".sh": "sh", ".bash": "sh"}
HEAD = {
    "rust": re.compile(r"^[ \t]*(?:pub(?:\([^)\n]*\))?[ \t]+)?(?:(?:default|const|async|unsafe|extern)[ \t]+"
                       r"(?:\"[^\"\n]*\"[ \t]+)?)*(fn|struct|enum|union|trait|impl|mod)\b([^\n;{]*)", re.M),
    # group 1 and 2: a function or class; group 3 (T-13943): a const, let or var bound to a function or an arrow
    "js": re.compile(r"^[ \t]*(?:export[ \t]+(?:default[ \t]+)?)?(?:async[ \t]+)?(function\*?|class)[ \t]+"
                     r"([A-Za-z_$][\w$]*)"
                     r"|^[ \t]*(?:export[ \t]+)?(?:const|let|var)[ \t]+([A-Za-z_$][\w$]*)[ \t]*(?::[^=\n]*)?=[ \t]*"
                     r"(?:async[ \t]+)?(?:function\b|(?:\([^()\n]*\)|[A-Za-z_$][\w$]*)[ \t]*(?::[^=\n]*)?=>)", re.M),
    "sh": re.compile(r"^[ \t]*(?:function[ \t]+([A-Za-z_][\w.:-]*)(?:[ \t]*\([ \t]*\))?|"
                     r"([A-Za-z_][\w.:-]*)[ \t]*\([ \t]*\))", re.M),
}
METHOD = re.compile(r"^[ \t]*(?:(?:static|async|get|set)[ \t]+)*([A-Za-z_$][\w$]*)[ \t]*"
                    r"\((?:[^()\n]|\([^()\n]*\))*\)[ \t]*(?::[^{;\n]*)?\{", re.M)
# a sh here-document operator: <<WORD, <<-WORD, <<'WORD' or <<"WORD"; group 3 or 4 is the word
HEREDOC = re.compile(r"<<(-?)[ \t]*(?:(['\"])([A-Za-z_]\w*)\2|([A-Za-z_]\w*))")  # T-11611: a space before a bare word too
ATTR = re.compile(r"^[ \t]*(#\[|///|//!)")
RUST_KIND = {"fn": "function", "struct": "struct", "enum": "enum", "union": "union", "trait": "trait",
             "impl": "impl", "mod": "module"}


def in_arith(text, i):
    """True when a `((` or `$((` opened earlier on this line is still open at i: the `<<` there is a shift, not a here-doc."""
    line = text[text.rfind("\n", 0, i) + 1:i]
    return line.rfind("((") > line.rfind("))")


def _js_regex_end(text, i):
    """The index just past the JavaScript regex literal that opens at the slash at i, or None when that slash divides.
    A slash starts a regex unless a value ends just before it (an identifier that is not a keyword, a number, a closing
    bracket). ponytail: a regex must close on its own line; a `}` before a slash is read as a block end."""
    j = i - 1
    while j >= 0 and text[j] in " \t\r\n":
        j -= 1
    if j >= 0 and (text[j] in ")]" or text[j].isalnum() or text[j] in "_$") and not re.search(
            r"\b(return|typeof|case|do|else|in|of|void|yield|await|throw|new|delete)$", text[max(0, j - 12):j + 1]):
        return None
    n, k, in_class = len(text), i + 1, False
    while k < n and text[k] != "\n":
        c = text[k]
        if c == "\\":
            k += 2
            continue
        if c == "[":
            in_class = True
        elif c == "]":
            in_class = False
        elif c == "/" and not in_class:
            k += 1
            while k < n and (text[k].isalnum() or text[k] == "_"):  # flags
                k += 1
            return k
        k += 1
    return None


def mask(text, lang):
    """text with every comment, string, char and template literal blanked (newlines kept), same length."""
    out = list(text)
    n = len(text)

    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    def quoted(i, q):
        """The index just past the string that opens at i: a backslash skips the next char; a Rust or shell string may
        span lines, a JavaScript one that reaches a newline is unterminated and ends there."""
        j = i + 1
        while j < n and text[j] != q:
            if text[j] == "\\":
                j += 2
                continue
            if text[j] == "\n" and lang == "js":
                return j
            j += 1
        return j + 1

    i = 0
    pending = []  # sh here-documents whose body starts on the next line: (word, strip tabs)
    while i < n:
        ch, nxt = text[i], text[i + 1] if i + 1 < n else ""
        if lang in ("rust", "js") and ch == "/" and nxt == "/":
            j = text.find("\n", i)
            j = n if j < 0 else j
            blank(i, j)
            i = j
        elif lang in ("rust", "js") and ch == "/" and nxt == "*":
            depth, j = 0, i
            while j < n:
                if text.startswith("/*", j):
                    depth, j = depth + 1, j + 2
                elif text.startswith("*/", j):
                    depth, j = depth - 1, j + 2
                    if depth == 0:
                        break
                else:
                    j += 1
                    continue
            blank(i, j)
            i = j
        elif lang == "sh" and ch == "#" and (i == 0 or text[i - 1] in " \t\n;|&("):
            j = text.find("\n", i)
            j = n if j < 0 else j
            blank(i, j)
            i = j
        elif lang == "sh" and ch == "<" and nxt == "<" and (i == 0 or text[i - 1] != "<") \
                and not text.startswith("<<<", i) and not in_arith(text, i) and (m := HEREDOC.match(text, i)):
            pending.append((m.group(3) or m.group(4), m.group(1) == "-"))
            i = m.end()
        elif lang == "sh" and ch == "\n" and pending:
            # the body runs from the next line to the line that is exactly the word (tabs stripped for <<-): blank it
            j = i + 1
            for word, strip in pending:
                while j < n:
                    e = text.find("\n", j)
                    e = n if e < 0 else e
                    line = text[j:e]
                    blank(j, e)
                    j = e + 1
                    if (line.lstrip("\t") if strip else line) == word:
                        break
            pending = []
            i = min(j, n)
        elif lang == "sh" and ch == "\\":
            blank(i + 1, min(i + 2, n))  # T-13943: the escaped character is blanked too, so a \{ is no brace
            i += 2
        elif lang == "sh" and ch == "'":
            j = text.find("'", i + 1)
            j = n if j < 0 else j + 1
            blank(i, j)
            i = j
        elif lang == "rust" and ch == "r" and (i == 0 or not (text[i - 1].isalnum() or text[i - 1] == "_")) \
                and re.match(r"#*\"", text[i + 1:i + 40]):
            hashes = len(re.match(r"#*", text[i + 1:]).group(0))
            close = "\"" + "#" * hashes
            j = text.find(close, i + 2 + hashes)
            j = n if j < 0 else j + len(close)
            blank(i, j)
            i = j
        elif lang == "rust" and ch == "'":
            if nxt == "\\":
                j = text.find("'", i + 2)
                j = n if j < 0 else j + 1
                blank(i, j)
                i = j
            elif i + 2 < n and text[i + 2] == "'":
                blank(i, i + 3)
                i += 3
            else:
                i += 1  # a lifetime, not a char
        elif lang == "js" and ch == "/" and (end := _js_regex_end(text, i)):
            blank(i, end)
            i = end
        elif ch == "\"" or (lang == "js" and ch in "'`"):
            j = quoted(i, ch) if ch != "`" else _template_end(text, i)
            blank(i, j)
            i = j
        else:
            i += 1
    return "".join(out)


def _template_end(text, i):
    """The index just past the template literal that opens at the backtick at i. T-13943: a `${ }` in it holds code, whose
    own templates and strings may hold a backtick or a brace, so the literal ends only outside every `${ }`."""
    j = i + 1
    while j < len(text) and text[j] != "`":
        if text.startswith("${", j):
            j, depth = j + 2, 1
            while j < len(text) and depth:
                c = text[j]
                if c == "`":
                    j = _template_end(text, j)
                    continue
                if c in "'\"":
                    j += 1
                    while j < len(text) and text[j] not in (c, "\n"):
                        j += 2 if text[j] == "\\" else 1
                depth += (c == "{") - (c == "}")
                j += 1
        else:
            j += 2 if text[j] == "\\" else 1
    return j + 1


def line_of(text, idx):
    return text.count("\n", 0, idx) + 1


def text_lines(text):
    """The file's lines split on \\n alone, as line_of counts them (text is read with \\r\\n and \\r already made \\n):
    str.splitlines also breaks on U+2028 and \\f, which would shift every line after such a character."""
    lines = text.split("\n")
    return lines[:-1] if lines and lines[-1] == "" else lines


def span_end(code, start):
    """The index of the brace that closes the first block (or the ';' of a declaration) from start, skipping parens."""
    depth, k = 0, start
    while k < len(code):
        ch = code[k]
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        elif depth <= 0 and ch == "{":
            break
        elif depth <= 0 and ch == ";":
            return k
        k += 1
    else:
        return len(code) - 1
    depth = 0
    for j in range(k, len(code)):
        if code[j] == "{":
            depth += 1
        elif code[j] == "}":
            depth -= 1
            if depth == 0:
                return j
    return len(code) - 1


def rust_name(kw, rest):
    if kw == "impl":
        rest = rest.strip()
        if " for " in rest:
            rest = rest.split(" for ", 1)[1]
        rest = rest.strip()
        if rest.startswith("<"):  # the generics of the impl itself
            depth = 0
            for k, c in enumerate(rest):
                depth += (c == "<") - (c == ">")
                if depth == 0:
                    rest = rest[k + 1:]
                    break
        m = re.match(r"\s*&?\s*(?:[A-Za-z_]\w*::)*([A-Za-z_]\w*)", rest)
    else:
        m = re.match(r"\s*([A-Za-z_]\w*)", rest)
    return m.group(1) if m else None


def brace_defs(text, lang):
    """[dict] for every header the language's regex finds, with its span and the index it opens at."""
    code = mask(text, lang)
    lines = text_lines(text)
    found = []
    for m in HEAD[lang].finditer(code):
        if lang == "rust":
            kw, rest = m.group(1), m.group(2)
            name, kind = rust_name(kw, rest), RUST_KIND[kw]
        elif lang == "js":
            kind = "class" if m.group(1) == "class" else "function"
            name = m.group(2) or m.group(3)
        else:
            name, kind = m.group(1) or m.group(2), "function"
        if not name:
            continue
        open_at = span_end(code, m.start())
        first = line_of(code, m.start())
        if lang == "rust":
            while first > 1 and ATTR.match(lines[first - 2]):
                first -= 1
        found.append({"name": name, "kind": kind, "line": first, "end_line": line_of(code, open_at),
                      "at": m.start(), "close": open_at, "code": code})
    if lang == "js":  # methods: a direct member of a class body
        for cls in [f for f in found if f["kind"] == "class"]:
            for m in METHOD.finditer(code, cls["at"], cls["close"]):
                if code.count("{", cls["at"], m.start()) - code.count("}", cls["at"], m.start()) != 1:
                    continue
                if m.group(1) in ("if", "for", "while", "switch", "catch", "with", "return", "function"):
                    continue
                found.append({"name": m.group(1), "kind": "method", "line": line_of(code, m.start()),
                              "end_line": line_of(code, span_end(code, m.start())), "at": m.start(),
                              "close": span_end(code, m.start()), "code": code, "parent": cls})
    return found


def qualify(found):
    """Each definition's dotted name: the innermost definition that holds it (Class.method, Type.fn, mod.fn)."""
    for d in found:
        holders = [h for h in found if h is not d and h["at"] < d["at"] < h["close"]]
        holder = max(holders, key=lambda h: h["at"], default=None)
        d["qual"] = f"{holder['qual']}.{d['name']}" if holder else d["name"]
        if holder and holder["kind"] in ("impl", "trait", "class") and d["kind"] == "function" \
                and holder["code"].count("{", holder["at"], d["at"]) - holder["code"].count("}", holder["at"], d["at"]) == 1:
            d["kind"] = "method"
    return found


def py_defs(text):
    tree = parse(text, path)
    out = []
    for q, node, parent in defs(tree):
        kind = "class" if isinstance(node, ast.ClassDef) else "method" if isinstance(parent, ast.ClassDef) else "function"
        start = min([node.lineno] + [d.lineno for d in node.decorator_list])
        out.append({"name": q, "kind": kind, "line": start, "end_line": node.end_lineno})
    for st in tree.body:  # module-level constants: the statement that binds the name
        targets = st.targets if isinstance(st, ast.Assign) else [st.target] if isinstance(st, ast.AnnAssign) else []
        for t in targets:
            if isinstance(t, ast.Name):
                out.append({"name": t.id, "kind": "const", "line": st.lineno, "end_line": st.end_lineno})
    return out


inp = read_input()["inputs"]
path, name, cap = inp["path"], inp["name"].replace("::", "."), inp.get("cap", 200)  # T-13943: a Rust path, Type::fn
ext = os.path.splitext(path)[1].lower()
if ext not in LANG:
    fail(f"{path}: def-body reads .py, .pyi, .rs, .js, .mjs, .cjs, .jsx, .ts, .tsx, .sh and .bash files")
text = source(path).replace("\r\n", "\n").replace("\r", "\n")  # one line ending, the one ast and line_of count
lang = LANG[ext]
if lang == "py":
    found = py_defs(text)
else:
    found = qualify(sorted(brace_defs(text, lang), key=lambda d: d["at"]))
    for d in found:
        d["name"] = d["qual"]
        d.pop("code", None)
hits = sorted([d for d in found if d["name"] == name or d["name"].endswith("." + name)],
              key=lambda d: (d["line"], d["end_line"]))
if not hits:
    names = sorted({d["name"] for d in found})
    near = difflib.get_close_matches(name, names, n=1, cutoff=0.0)
    fail(f"{path} has no definition named {name!r}" + (f": did you mean {near[0]!r}?" if near else " (it has none)"))
lines = text_lines(text)


def match(d):
    shown = lines[d["line"] - 1:d["end_line"]]
    kept = [ln[:MAX_CHARS] for ln in shown[:cap]]  # T-13943: a very long line is cut to MAX_CHARS characters
    return {"name": d["name"], "kind": d["kind"], "line": d["line"], "end_line": d["end_line"],
            "lines": d["end_line"] - d["line"] + 1, "truncated": len(shown) > cap or kept != shown[:cap],
            "body": "\n".join(kept)}


emit({"path": path, "ambiguous": len(hits) > 1, "count": len(hits), "omitted": max(0, len(hits) - MAX_MATCHES),
      "matches": [match(d) for d in hits[:MAX_MATCHES]]})
