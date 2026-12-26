"""T-10328: lexical rules and the file-outline generator. Lines are 1-based."""
import bisect
import json
import re
from collections import deque

from cardkit import fail


UNKNOWN_SCOPE_LABEL = "scope not resolved (the file's blocks are unpaired)"


class ScopeUnknown(ValueError):
    """A file's blocks cannot be paired. Only a call by line range can still print its lines, without their scopes."""


def unknown_scope(msg):
    raise ScopeUnknown(msg)

MAX_ROWS = 300
ROW_BYTES = 55_000  # leave room for path and metadata inside the runner's 64 KiB stdout limit
MAX_SOURCE = 2 << 20
MAX_LINES = 100_000
MD_HEAD = re.compile(r"^ {0,3}(#{1,6})(?=[ \t]|$)")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CHAR_LIT = re.compile(r"'(?:\\[^']*|[^\\'])'")  # a Rust char literal; a lifetime ('a) is none
RS_DEF = re.compile(r"\s*(?:pub(?:\([^)]*\))?\s+)?(?:default\s+)?(?:(?:async|const|unsafe)\s+|extern\s+(?:\"[^\"]*\"\s+)?)*"
                    r"(fn|struct|enum|trait|mod|impl|union|type)\b\s*(?:<[^>]*>\s*)?([A-Za-z_][A-Za-z0-9_]*)?")
SH_DEF = re.compile(r"\s*(?:function\s+([A-Za-z_][\w.:-]*)(?:\s*\(\s*\))?|([A-Za-z_][\w.:-]*)\s*\(\s*\))\s*(?:\{.*)?$")
JS_DEF = re.compile(r"\s*(?:export\s+)?(?:default\s+)?(?:(?:async\s+)?function\b\s*\*?\s*([A-Za-z_$][\w$]*)"
                    r"|(?:abstract\s+)?class\s+([A-Za-z_$][\w$]*)"
                    r"|(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s+)?"
                    r"(?:function\b|\([^)]*\)\s*=>|[A-Za-z_$][\w$]*\s*=>))")
LANG_DEF = {"rs": RS_DEF, "sh": SH_DEF, "js": JS_DEF}


def line_count(data):
    """wc -l, plus one for a last line with no newline: the count the card reports for a file's bytes."""
    return data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)


def split_lines(text):
    """The file's lines (no line ends, a CRLF's CR dropped), as many as line_count gives its bytes."""
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()
    return [x[:-1] if x.endswith("\r") else x for x in lines]


def front_matter_end(lines):
    """The count of leading lines a YAML front matter block takes (--- ... ---), or 0 when there is none."""
    if lines and lines[0].rstrip() == "---":
        for k in range(1, len(lines)):
            if lines[k].rstrip() == "---":
                return k + 1
    return 0


def md_headings(lines):
    """[(level, text, line)] of the ATX headings, outside a front matter block and fenced code blocks."""
    out, fence = [], None
    skip = front_matter_end(lines)
    for n, s in enumerate(lines, 1):
        if n <= skip:
            continue
        f = FENCE.match(s)
        if fence:
            if f and f[1].startswith(fence) and not s[f.end():].strip(" \t"):
                fence = None
            continue
        if f and (f[1][0] == "~" or "`" not in s[f.end():]):
            fence = f[1]
            continue
        m = MD_HEAD.match(s)
        if m:
            title = s[m.end():].rstrip(" \t")
            stripped = title.rstrip("#")
            if stripped.endswith((" ", "\t")):
                title = stripped
            out.append((len(m[1]), title.strip(" \t"), n))
    return out


def last_text_line(lines, start, end):
    """end, moved up past blank lines, but never above start."""
    while end > start and not lines[end - 1].strip():
        end -= 1
    return end


def md_outline(lines):
    """[{name, kind, level, line, end_line}]: each heading's section runs to the line before the next heading of its
    level or higher (its subsections included), without its trailing blank lines."""
    heads, out = md_headings(lines), []
    for k, (level, text, start) in enumerate(heads[:MAX_ROWS + 1]):
        stop = next((heads[j][2] for j in range(k + 1, len(heads)) if heads[j][0] <= level), len(lines) + 1)
        out.append({"name": text, "kind": "heading", "level": level, "line": start,
                    "end_line": last_text_line(lines, start, stop - 1)})
    return out


# Ordinary shell here-documents, including <<- (tab stripping) and quoted delimiters.
SH_DOC = re.compile(r"""(?<!<)<<(-?)[ \t]*(?:'([^']*)'|"([^"]*)"|\\?([\w.-]+))(?=$|[ \t;&|()<>])""")
JS_REGEX = re.compile(r"/(?:\\.|[^/\\[]|\[(?:\\.|[^\\\]])*\])+/[a-z]*")
JS_EXPR = re.compile(r"(?:^|[=(,:!?;{}&|>\[]|\b(?:return|throw|case))\s*$")


def code_lines(lines, lang, refuse=fail, *, js_open=None):
    """Mask quoted text and comments, including across lines. Preserve columns and delimiters. An unfinished
    backtick, block comment or here-document is refused through `refuse`."""
    quote, comment, params = None, 0, 0
    documents, arithmetic = deque(), 0
    for index, line in enumerate(lines):
        if documents:
            strip_tabs, delimiter = documents[0]
            if (line.lstrip("\t") if strip_tabs else line) == delimiter:
                documents.popleft()
            yield ""
            continue
        out, i = [" "] * len(line), 0
        while i < len(line):
            c = line[i]
            if comment:
                if line.startswith("*/", i):
                    comment -= 1
                    i += 2
                elif lang == "rs" and line.startswith("/*", i):
                    comment += 1
                    i += 2
                else:
                    i += 1
                continue
            if quote:
                if c == "\\" and not (lang == "sh" and quote == "'"):
                    i += 2
                    continue
                if c == quote:
                    quote = None
            elif lang == "sh" and c == "\\":
                i += 2  # outside quotes, the next character is literal too
                continue
            elif lang == "sh" and c == "(" and (arithmetic or line.startswith("((", i)):
                arithmetic += 1  # ignore shifts in shell arithmetic
            elif lang == "sh" and c == ")" and arithmetic:
                arithmetic -= 1
            elif lang == "sh" and c == "<" and not arithmetic and (doc := SH_DOC.match(line, i)):
                documents.append((doc[1], next(d for d in doc.groups()[1:] if d is not None)))
                i = doc.end()
                continue
            elif lang != "sh" and line.startswith("//", i):
                break
            elif lang != "sh" and line.startswith("/*", i):
                comment = 1
                i += 2
                continue
            elif lang == "js" and c == "/" and JS_EXPR.search(line[max(0, i - 48):i]) and (rx := JS_REGEX.match(line, i)):
                out[i] = "_"
                i = rx.end()
                continue
            elif lang == "sh" and c == "#" and (not i or line[i - 1] in " \t;|&("):
                break
            elif c in '"`' or (c == "'" and (lang != "rs" or CHAR_LIT.match(line, i))):
                quote = c
                if lang == "js":
                    out[i] = "_"  # keep an expression after => distinct from an empty body
            else:
                out[i] = c
            i += 1
        if lang == "js" and quote in ('"', "'") and i <= len(line):
            quote = None  # JSX text may hold an apostrophe: a ' or " string ends with its line
        if lang == "js" and quote and js_open is not None:
            js_open.add(index)
        code = "".join(out).rstrip()
        header = JS_DEF.match(code) if lang == "js" else None
        if params or header:
            # A destructured parameter is inside the signature. The wrapper in
            # (() => { ... })() surrounds the body, not the parameters.
            arrow = header.end() if header and header[0].endswith("=>") else None
            for i, ch in enumerate(code[:arrow]):
                if ch == "(":
                    params += 1
                elif ch == ")" and params:
                    params -= 1
                    if not params:
                        break
                elif ch in "{}":
                    if not params:
                        break
                    out[i] = " "
            if arrow is not None:
                params = 0
            code = "".join(out).rstrip()
        yield code
    if documents or quote or comment:
        refuse("unterminated here-document, quote or block comment. Read a line range instead.")


SLICE_JS_DEF = re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?P<kw>function\*?|class)\s+(?P<name>[A-Za-z_$][\w$]*)")
JS_METHOD = re.compile(r"^\s*(?:(?:public|private|protected|static|override|abstract|readonly|async|get|set)\s+)*"
                       r"(?!(?:if|for|while|switch|catch|with|return|function)\b)(?P<name>[A-Za-z_$][\w$]*)\s*"
                       r"(?:<[^>]*>)?\([^)]*\)\s*(?::[^{;]*)?\{")  # a class or object method: name(args): type {
JS_ARROW = re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+(?P<name>[A-Za-z_$][\w$]*)\s*=\s*(?:async\s+)?"
                      r"(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*(?::[^=]*)?=>")  # const f = (args): type => ...
HEADER = {  # the def-like lines per language: (pattern, the kind used when it names none), kw (what it is) and name
    "rs": [(re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:(?:async|unsafe|const|extern)\s+)*(?P<kw>fn|struct|enum|trait|impl|mod)\s+(?P<name>[A-Za-z_][\w:]*)"), "function")],
    "js": [(SLICE_JS_DEF, "function"), (JS_METHOD, "method"), (JS_ARROW, "function")],
    "go": [(re.compile(r"^\s*(?P<kw>func)\s+(?:\([^)]*\)\s*)?(?P<name>[A-Za-z_]\w*)"), "function")],
    "sh": [(re.compile(r"^\s*(?:(?P<kw>function)\s+(?P<name>[A-Za-z_][\w.-]*)|(?P<name2>[A-Za-z_][\w.-]*)\s*\(\s*\))"), "function")],
}
SLICE_LANG = {"rs": "rs", "js": "js", "jsx": "js", "ts": "js", "tsx": "js", "mjs": "js", "cjs": "js", "go": "go",
        "sh": "sh", "bash": "sh"}


def slice_tokens(lines, lang, refuse=fail):
    """One masked line, optional definition label and whether an arrow has a same-line expression body.
    Only the lexical rules are shared. The two card passes determine enclosing ranges separately."""
    for line in code_lines(lines, lang, refuse):
        label, expression = None, False
        for pattern, kind in HEADER[lang]:
            if m := pattern.match(line):
                fields = m.groupdict()
                name = fields.get("name") or fields.get("name2")
                label = f"in {fields.get('kw') or kind} {name}"
                rest = line[m.end():].lstrip()
                expression = pattern is JS_ARROW and bool(rest) and not rest.startswith("{")
                break
        yield line, label, expression


# Only literal text between matching tags on one line. Embedded JS in braces
# and ordinary expression punctuation must still take part in delimiter checks.
_JSX_TEXT = re.compile(r"(<([A-Za-z][\w.:-]*)\s*>)([^<>{}]+)(?=</\2\s*>)")


def outline_code(lines, lang):
    """Return masked lines and JS line breaks that cannot end an arrow expression."""
    quotes = set()
    code = list(code_lines(lines, lang, js_open=quotes))
    more = set(quotes)
    if lang == "js":
        # Look ahead once across comments and blank lines. A masked literal ending on
        # this line still counts as an operand, even if its closing quote is all we saw.
        leading_operator = False
        for i in reversed(range(len(code))):
            if "</" in code[i]:
                code[i] = _JSX_TEXT.sub(lambda m: m[1] + " " * len(m[3]), code[i])
            text = code[i].strip()
            if not text and i - 1 not in quotes:
                more.add(i)
                continue
            # A JSX tag or a type argument can finish the expression without a
            # semicolon. Only treat an unambiguous spaced comparison as open.
            comparison = text.endswith((" >", "\t>")) and "<" not in text
            if not text.endswith((";", ",", "++", "--")) and (
                    leading_operator or comparison or text and text[-1] in ".+-*/%?=:&|^<"):
                more.add(i)
            leading_operator = bool(text) and text[0] in ".?:([*/%&|^<>+-" and not text.startswith(("++", "--"))
    return code, more


def arrow_expression(code, start, match):
    """Locate the first token after => in masked JS. A leading brace belongs to the block scanner."""
    if not match[3] or not match[0].endswith("=>"):
        return None
    for i in range(start, min(start + 41, len(code))):
        body = (code[i][match.end():] if i == start else code[i]).lstrip()
        if body:
            return None if body.startswith("{") else (i, body)
    fail("no arrow body within 40 lines. Read a line range instead.")


def brace_outline(lines, lang):
    """Index the first opening brace on each line once. Avoid rescanning every enclosing block."""
    code, more = outline_code(lines, lang)
    closes, stack = {}, []
    for n, line in enumerate(code, 1):
        first = True
        for ch in line:
            if ch == "{":
                stack.append(n if first else None)
                first = False
            elif ch == "}" and stack:
                opened = stack.pop()
                if opened is not None:
                    closes[opened] = n
    out, scans = [], 0
    for n, line in enumerate(code, 1):
        m = LANG_DEF[lang].match(line)
        if not m:
            continue
        if lang == "rs":
            kind, name = m.groups()
            if kind == "impl":
                name = " ".join(line[m.end(1):].partition("{")[0].split())
            if not name:
                continue
        else:
            name = next(x for x in m.groups() if x)
            kind = "class" if lang == "js" and m[2] else "function"
        end = n
        expr = arrow_expression(code, n - 1, m) if lang == "js" else None
        if expr:
            start, body = expr
            depth = 0
            for j in range(start, len(code)):
                part = body if j == start else code[j]
                scans += len(part) + 1
                if scans > MAX_SOURCE * 8:
                    fail("too many overlapping arrow expressions")
                terminated = False
                for ch in part:
                    if not depth and ch in ";,)]}":
                        terminated = True
                        break
                    if ch in "([{":
                        depth += 1
                    elif ch in ")]}":
                        depth -= 1
                if not depth and (terminated or j not in more):
                    end = j + 1
                    break
            else:
                fail("unterminated arrow expression. Read a line range instead.")
        else:
            for k in range(n, min(n + 41, len(code) + 1)):
                if "{" in code[k - 1]:
                    end = closes.get(k, len(code))
                    break
                if code[k - 1].endswith(";"):
                    end = k
                    break
        out.append(dict(name=name, kind=kind, line=n, end_line=end))
        if len(out) > MAX_ROWS:
            break
    return out


def json_keys(text):
    """[{name, kind, line, end_line}] of a JSON object's top-level keys: each runs from its key to the line before the
    next key (its value's last line); [] when the root is not an object."""
    if text.lstrip()[:1] != "{":
        return []
    starts = [0] + [m.end() for m in re.finditer("\n", text)]  # offsets where lines start

    def line_of(pos):
        return bisect.bisect_right(starts, pos)
    keys, depth, i, n = [], 0, 0, len(text)
    while i < n:
        c = text[i]
        if c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            k = j + 1
            while k < n and text[k] in " \t\r\n":
                k += 1
            if depth == 1 and k < n and text[k] == ":":
                keys.append((json.loads(text[i:j + 1]), i))
                if len(keys) > MAX_ROWS + 1:
                    break
            i = j + 1
            continue
        if c in "{[":
            depth += 1
        elif c in "}]":
            depth -= 1
        i += 1
    stop_all = text.rstrip().rfind("}")
    out = []
    for idx, (name, off) in enumerate(keys[:MAX_ROWS + 1]):
        stop = keys[idx + 1][1] if idx + 1 < len(keys) else stop_all
        body = text[off:stop].rstrip(" \t\r\n,")
        out.append({"name": name, "kind": "key", "line": line_of(off), "end_line": line_of(off + len(body) - 1)})
    return out
