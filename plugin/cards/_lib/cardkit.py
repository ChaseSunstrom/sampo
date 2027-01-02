"""T-3160: what Sampo's calling cards share. A card's gen.py and check.py read one JSON object on stdin ({inputs,
files, ...}; the checker also gets changed, created, orig and facts), run in the scratch copy (the cwd), and exit 1
with one precise line on stderr when the call can't be done: that line is what the model reads next."""
import ast
import difflib
import io
import json
import os
import signal
import sys
import tempfile
import tokenize


def read_input():
    return json.load(sys.stdin)


def fail(msg):
    sys.stderr.write(str(msg).rstrip() + "\n")
    sys.exit(1)


def emit(facts):
    sys.stdout.write(json.dumps(facts) + "\n")


def time_limit(seconds, msg):
    """Fail with msg once the card has run `seconds` more: the bound on a scan that has no other one."""
    def over(signum, frame):
        fail(msg)
    signal.signal(signal.SIGALRM, over)
    signal.setitimer(signal.ITIMER_REAL, seconds)


def has_dtd(data):
    """Whether these XML bytes declare a DTD, as the parser reads them: a <!DOCTYPE quoted in CDATA or a comment is text.
    False for bytes it can't read; the caller's own parse reports those."""
    from xml.parsers import expat

    class Stop(Exception):
        pass
    found = []

    def doctype(*_):
        found.append(True)
        raise Stop

    def root(*_):
        raise Stop  # a DTD can't come after the root element
    parser = expat.ParserCreate()
    parser.StartDoctypeDeclHandler, parser.StartElementHandler = doctype, root
    try:
        parser.Parse(data, True)
    except Stop:
        pass
    except (expat.ExpatError, LookupError, ValueError):  # ValueError: an encoding of several bytes, which expat lacks
        return False
    return bool(found)


def source(path):
    """A text file as written (its line endings kept)."""
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return f.read()
    except UnicodeDecodeError:
        fail(f"{path} isn't UTF-8 text")
    except OSError as e:
        fail(f"{path} can't be read: {e.strerror}")


def utf8_text(path):
    """A text file as written, or None when it isn't UTF-8 (a card skips such a file and goes on)."""
    try:
        with open(path, "rb") as f:
            return f.read().decode("utf-8")
    except UnicodeDecodeError:
        return None
    except OSError as e:
        fail(f"{path} can't be read: {e.strerror}")


def save(path, text):
    """Written whole or not at all (T-11728): a temp file in the target's folder, the mode kept, then os.replace, so a
    crash or a failed write leaves the old file, never a truncated one. A symlink is followed, as open('w') followed it."""
    target = os.path.realpath(path)
    try:
        mode = os.stat(target).st_mode & 0o7777
    except OSError:
        mode = 0o644
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(target), prefix=".save-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.chmod(tmp, mode)
        os.replace(tmp, target)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def eol(text):
    """The line ending most lines use (T-11728): one stray CRLF in an LF file keeps LF, and a tie is LF."""
    crlf = text.count("\r\n")
    return "\r\n" if crlf > text.count("\n") - crlf else "\n"


def parse(text, path, when="before the card"):
    try:
        return ast.parse(text, filename=path)
    except SyntaxError as e:
        fail(f"{path} line {e.lineno}: {e.msg} ({when})")


DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def defs(tree):
    """[(qualname, node, parent node or None)] for every class and function, nested ones dotted (Class.method), in
    source order; a name defined twice (a property's setter, an if/else pair) is listed twice."""
    out = []

    def walk(node, prefix, parent):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, DEFS):
                out.append((prefix + ch.name, ch, parent))
                walk(ch, prefix + ch.name + ".", ch)
            elif not isinstance(ch, ast.expr):
                walk(ch, prefix, parent)  # defs under if, try, with and loops keep their parent's prefix
    walk(tree, "", None)
    return out


def find(tree, qualname, path, kinds=DEFS):
    """The first def or class named qualname, or fail naming the nearest one."""
    found = {}
    for q, n, _ in defs(tree):
        if isinstance(n, kinds):
            found.setdefault(q, n)
    if qualname in found:
        return found[qualname]
    near = difflib.get_close_matches(qualname, list(found), n=1, cutoff=0.0)
    what = "function" if ast.ClassDef not in kinds else "function or class"
    fail(f"{path} has no {what} {qualname!r}" + (f": did you mean {near[0]!r}?" if near else f" (it has none)"))


def signature(node):
    if isinstance(node, ast.ClassDef):
        bases = [ast.unparse(b) for b in node.bases] + [ast.unparse(k) for k in node.keywords]
        return f"class {node.name}" + (f"({', '.join(bases)})" if bases else "")
    head = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
    ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
    return f"{head} {node.name}({ast.unparse(node.args)}){ret}"


def params(node):
    a = node.args
    names = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
    return names + [x.arg for x in (a.vararg, a.kwarg) if x]


def body_start(node):
    """The index (0-based line) where node's first statement after its docstring starts, and that statement."""
    body = node.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    return body[0] if body else None


def indent_of(line):
    return line[:len(line) - len(line.lstrip(" \t"))]


def def_lines(text):
    """[(line, name)] of every def and class statement, found by tokens (not the ast), for checkers."""
    out, prev = [], None
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, SyntaxError) as e:
        fail(f"the file doesn't tokenize: {e}")
    for i, t in enumerate(toks):
        if t.type == tokenize.NAME and t.string in ("def", "class") and i + 1 < len(toks) \
                and toks[i + 1].type == tokenize.NAME:
            if prev is None or prev.type in (tokenize.NEWLINE, tokenize.NL, tokenize.INDENT, tokenize.DEDENT) \
                    or (prev.type == tokenize.NAME and prev.string == "async") \
                    or (prev.type == tokenize.OP and prev.string == ":"):
                out.append((t.start[0], toks[i + 1].string))
        if t.type not in (tokenize.COMMENT,):
            prev = t
    return out


def edits(old, new):
    """[(tag, old lines, new lines)] of what changed, line by line."""
    a, b = old.splitlines(keepends=True), new.splitlines(keepends=True)
    return [(tag, a[i1:i2], b[j1:j2]) for tag, i1, i2, j1, j2 in
            difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if tag != "equal"]


def orig(inp, rel):
    """The text rel had before the generator ran (the checker's view)."""
    return source(os.path.join(inp["orig"], rel))


def jpath_parse(s):
    """T-10433: a JSON path as tokens: dotted keys, [n] for a list index, ["a.b"] for a key that holds '.', '[' or ']'
    or is empty. ValueError naming the form when the text isn't one."""
    out, i, n = [], 0, len(s)
    while i < n:
        if s[i] == "[":
            if s.startswith('["', i):
                try:
                    val, j = json.JSONDecoder().raw_decode(s, i + 1)
                except ValueError:
                    val, j = None, -1
                if not isinstance(val, str) or s[j:j + 1] != "]":
                    raise ValueError(f"{s!r}: a quoted key is [\"...\"]")
                out.append(val)
                i = j + 1
            else:
                j = s.find("]", i)
                digits = s[i + 1:j] if j > 0 else ""
                if not (digits.isascii() and digits.isdigit()):
                    raise ValueError(f"{s!r}: a list index is [n], a whole number")
                out.append(int(digits))
                i = j + 1
        else:
            j = i
            while j < n and s[j] not in ".[":
                j += 1
            if j == i:
                raise ValueError(f"{s!r}: an empty key")
            out.append(s[i:j])
            i = j
        if i < n:
            if s[i] == ".":
                i += 1
                if i >= n or s[i] == "[":
                    raise ValueError(f"{s!r}: a dot is followed by a key")
            elif s[i] != "[":
                raise ValueError(f"{s!r}: a key or index is followed by '.' or '['")
    return out


def jpath_text(tokens):
    """The path text of tokens (jpath_parse's inverse): '' for the top level."""
    out = ""
    for t in tokens:
        if isinstance(t, int):
            out += f"[{t}]"
        elif t == "" or any(ch in t for ch in ".[]"):
            out += "[" + json.dumps(t, ensure_ascii=False) + "]"
        else:
            out += ("." if out else "") + t
    return out


def jpath_get(doc, tokens):
    """(found, value) at tokens in a parsed JSON document; found is False where a step is missing."""
    node = doc
    for t in tokens:
        if isinstance(t, int) and isinstance(node, list) and t < len(node):
            node = node[t]
        elif isinstance(t, str) and isinstance(node, dict) and t in node:
            node = node[t]
        else:
            return False, None
    return True, node


def jtype(v):
    if isinstance(v, bool):
        return "boolean"
    return {dict: "object", list: "array", str: "string", type(None): "null"}.get(type(v), "number")


def jsize(v):
    """A container's key or entry count, a string's length, and None for a scalar."""
    return len(v) if isinstance(v, (dict, list, str)) else None


def jstructure(doc, tokens, depth):
    """Every node from the value at tokens down depth levels (the value itself first), as {path, type, size}."""
    ok, root = jpath_get(doc, tokens)
    out = []

    def walk(node, toks, level):
        out.append({"path": jpath_text(toks), "type": jtype(node), "size": jsize(node)})
        if level < depth and isinstance(node, (dict, list)):
            for k, child in (node.items() if isinstance(node, dict) else enumerate(node)):
                walk(child, toks + [k], level + 1)

    if ok:
        walk(root, list(tokens), 0)
    return out


def jscan(doc, tokens, needle, where):
    """Every key (where 'key' or 'both') whose name holds needle, and every scalar (where 'value' or 'both') whose
    text does, under the value at tokens, in document order. Case-insensitive. Each is {path, match, type, size|text}."""
    ok, root = jpath_get(doc, tokens)
    out = []
    needle = needle.lower()

    def walk(node, toks):
        if isinstance(node, dict):
            for k, child in node.items():
                if where in ("key", "both") and needle in k.lower():
                    out.append({"path": jpath_text(toks + [k]), "match": "key", "type": jtype(child),
                                "size": jsize(child)})
                walk(child, toks + [k])
        elif isinstance(node, list):
            for i, child in enumerate(node):
                walk(child, toks + [i])
        elif where in ("value", "both"):
            text = node if isinstance(node, str) else json.dumps(node, ensure_ascii=False)
            if needle in text.lower():
                out.append({"path": jpath_text(toks), "match": "value", "type": jtype(node),
                            "text": json.dumps(node, ensure_ascii=False)[:200]})

    if ok:
        walk(root, list(tokens))
    return out
