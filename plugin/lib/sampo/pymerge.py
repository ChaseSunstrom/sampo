"""T-10732: a merge driver for additive Python edits in plugin/lib and plugin/tests (merge=sampo-py in .gitattributes).

Two lanes that each add an entry to one table (a dict, set, list or tuple literal), or each add a whole function, class
or statement at one place, conflicted in git (a hunk of two insertions, or two entries that both put a comma on the shared
last line). This keeps both, ours first, when every hunk git left is such an addition; anything else stays a conflict:
  - a changed line (a hunk that holds a base line, but the one comma both sides added to the last entry);
  - one key, name or entry twice, a block that does not stand alone, a union that changes what a line means or does not
    compile (the T-5824, T-5937, T-7832 rules, moved here from train._insertion_union);
  - a path outside plugin/lib and plugin/tests (the driver is only named there, and checks it again).
The lane train (train._union_files) calls union() for the .py conflicts git left, as before.

Run by git as `python3 -I pymerge.py %O %A %B %P %L` (the standard library only, no sampo import). A union it made is
appended to a ledger in the git common dir (path and sha256 of the bytes written): git calls a driver for every
file both sides changed and a union leaves no conflict behind, so train._merge_in reads the ledger to know which merged
files it must prove with the tests that reach them (T-5824). When the ledger cannot be written the union is not made."""
import ast
import collections
import fcntl
import hashlib
import io
import keyword
import os
import re
import shlex
import subprocess
import sys
import tempfile
import textwrap
import tokenize

NAME = "sampo-py"
LEDGER = "sampo-py-unions"  # in the git common dir: "<sha256 hex> <path>\n" per union the driver wrote
LEDGER_LINES = 512  # a record that finds twice this many lines keeps the newest LEDGER_LINES
_LEDGER_READ = 1 << 21  # bytes read from the end of the ledger
_ROOTS = (("plugin", "lib"), ("plugin", "tests"))
_MARK_LINE = re.compile(rb"(?:<{7}|\|{7}|={7}|>{7})(?: |$)")  # a conflict marker line (after its newline is cut)
_CLOSE = {"(": ")", "[": "]", "{": "}"}
_TRIVIA = {tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER}
_FSTART = getattr(tokenize, "FSTRING_START", -1)
_FEND = getattr(tokenize, "FSTRING_END", -1)
MAX_HUNKS = 200


def _bound(source, imports=True):
    """The names the top-level statements of python `source` (text) bind, one entry per binding: a def, a class, an
    assignment target (also annotated), an imported name (the `as` name, else the first dotted part; none when
    `imports` is false). A statement under a top-level if, try, with, for or while binds the same names (T-5937 review),
    never one inside a def or class body. None when it does not parse."""
    tree = _parse(source)
    return None if tree is None else _bound_stmts(tree.body, imports)


def _parse(source):
    """The parsed module of python `source` (text), or None when it does not parse."""
    try:
        return ast.parse(source)
    except (SyntaxError, ValueError, RecursionError):
        return None


def _overload(stmt):
    """T-7832: a `@overload` stub: a def that binds its name on purpose more than once. Not a duplicate."""
    if not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return False
    return any((isinstance(d, ast.Name) and d.id == "overload") or (isinstance(d, ast.Attribute) and d.attr == "overload")
               for d in stmt.decorator_list)


def _accessor(stmt):
    """T-7832: the key of a property accessor def (`@x.setter`, `@x.getter`, `@x.deleter`): "x.setter" and so on, else None.
    Each accessor is counted under its own key, so a second `@x.setter` (which would replace the first) is a repeat."""
    if not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return None
    for d in stmt.decorator_list:
        if isinstance(d, ast.Attribute) and d.attr in ("setter", "getter", "deleter") and isinstance(d.value, ast.Name):
            return f"{d.value.id}.{d.attr}"
    return None


def _class_bound(source):
    """T-7832: how often each class body (and each function body) binds each name: a Counter keyed (the scope's dotted
    path, name), for every class and def at any depth. A method repeated in its class shadows the first one without a
    word, and so does a def repeated in its function. None when `source` does not parse."""
    tree = _parse(source)
    return None if tree is None else _class_bound_tree(tree)


def _class_bound_tree(tree):
    """_class_bound for a parsed module. None when it is nested too deep to walk."""
    got = collections.Counter()

    def visit(node, scope):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                key = f"{scope}{child.name}" + ("" if isinstance(child, ast.ClassDef) else "()")
                body = [s for s in child.body if not _overload(s)]
                got.update((key, n) for n in _bound_stmts([s for s in body if _accessor(s) is None]))
                got.update((key, _accessor(s)) for s in body if _accessor(s) is not None)
                # T-8297: an `@overload` stub after its implementation shadows it, so it counts as a repeat (two)
                plain = set()
                for s in child.body:
                    if _overload(s):
                        if s.name in plain:
                            got[(key, s.name)] += 2
                    elif isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)) and _accessor(s) is None:
                        plain.add(s.name)
                visit(child, key + ".")
            else:
                visit(child, scope)
    try:
        visit(tree, "")
    except RecursionError:  # an expression nested too deep for the walk: no count, so no union
        return None
    return got


def _bound_stmts(body, imports=True):
    """_bound for a parsed statement list (a module body or a class body)."""
    got = []

    def target(t):
        if isinstance(t, ast.Name):
            got.append(t.id)
        elif isinstance(t, (ast.Tuple, ast.List)):
            for e in t.elts:
                target(e)
        elif isinstance(t, ast.Starred):
            target(t.value)
    def walk(stmts):
        for s in stmts:
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                got.append(s.name)
            elif isinstance(s, ast.Assign):
                for t in s.targets:
                    target(t)
            elif isinstance(s, ast.AnnAssign):
                target(s.target)
            elif imports and isinstance(s, (ast.Import, ast.ImportFrom)):
                got.extend(a.asname or a.name.split(".")[0] for a in s.names if a.name != "*")
            elif isinstance(s, (ast.If, ast.While)):  # T-5937 review: a block under a top-level if, try, with or for binds too
                walk(s.body)
                walk(s.orelse)
            elif isinstance(s, (ast.For, ast.AsyncFor)):
                target(s.target)
                walk(s.body)
                walk(s.orelse)
            elif isinstance(s, (ast.With, ast.AsyncWith)):
                for it in s.items:
                    if it.optional_vars is not None:
                        target(it.optional_vars)
                walk(s.body)
            elif isinstance(s, (ast.Try, getattr(ast, "TryStar", ast.Try))):
                walk(s.body)
                for h in s.handlers:
                    if h.name:
                        got.append(h.name)
                    walk(h.body)
                walk(s.orelse)
                walk(s.finalbody)
    walk(body)
    return got


def _defined(lines):
    """T-5937: the names an inserted block (byte lines) defines outside imports: a def, a class, an assignment target.
    Imports are left to the T-6014 rule (an import both sides add is kept once; `import a.b` beside `import a.c` both
    bind `a` and are one package). Empty when the block is not utf-8."""
    try:
        text = b"".join(lines).decode("utf-8")
    except UnicodeDecodeError:
        return []
    return _bound(textwrap.dedent(text), imports=False) or []


def _indent(line):
    """Width of a line's leading whitespace, a tab counting to the next multiple of 8."""
    s = line.expandtabs()
    return len(s) - len(s.lstrip())


def _block(lines):
    """(indent, names bound) of an inserted block (list of byte lines): the smallest indent of its non-blank lines (None
    for a blank block) and the names its statements bind once it is dedented. None when it is not utf-8 or does not
    parse on its own."""
    try:
        text = b"".join(lines).decode("utf-8")
    except UnicodeDecodeError:
        return None
    rows = [x for x in text.splitlines() if x.strip()]
    low = min((_indent(x) for x in rows), default=None)
    names = _bound(textwrap.dedent(text)) if rows else []
    return None if names is None else (low, names)


def _top_imports(lines):
    """{index: line without its newline} of the lines of `lines` (byte lines) that are one whole top-level one-line import
    statement (`import x`, `from m import y`, no `;`), by the parse: an import-looking line in a string, an indented
    import, a parenthesised or backslashed one are not. Empty when the lines are not utf-8 or do not parse on their own."""
    try:
        text = b"".join(lines).decode("utf-8")
        body = ast.parse(text).body
    except (UnicodeDecodeError, SyntaxError, ValueError):
        return {}
    rows = text.splitlines()
    got = {}
    for s in body:
        if isinstance(s, (ast.Import, ast.ImportFrom)) and s.col_offset == 0 and s.lineno == s.end_lineno \
                and s.lineno <= len(rows) and ";" not in rows[s.lineno - 1] and len(rows) == len(lines):
            got[s.lineno - 1] = lines[s.lineno - 1].rstrip(b"\r\n")
    return got


def _without_repeated_imports(mine, other):
    """T-6014: `other` (byte lines of one conflict hunk) less its top-level one-line imports that `mine` holds too, word for
    word: two lanes that each add `import tempfile` beside a different import of their own are one import and a union, not
    a shared name (T-5736, T-5859). A different import of the same name stays: the overlap check refuses it."""
    have = set(_top_imports(mine).values())
    if not have:
        return other
    drop = {i for i, ln in _top_imports(other).items() if ln in have}
    return [ln for i, ln in enumerate(other) if i not in drop] if drop else other


# --- T-10732: entries of one table -------------------------------------------------------------------------------------

def _table_context(text):
    """Where python `text` (whole lines, a prefix of a file) leaves off: (opener, boundary, (row, col)) when the innermost
    bracket still open is a literal table, else None. `opener` is its character, `boundary` is true when the last token
    before the end is that opener or a comma (an entry ends there), and (row, col) is where the opener stands. A call's or
    a subscript's brackets (`f(`, `x[`, `)(`), a bracket inside an f-string and text that does not tokenize are no table."""
    stack, last, fdepth = [], None, 0
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == _FSTART:
                fdepth += 1
            elif tok.type == _FEND:
                fdepth -= 1
            if tok.type in _TRIVIA:
                continue
            if tok.type == tokenize.OP and tok.string in _CLOSE:
                value = last is not None and ((last.type == tokenize.NAME and not keyword.iskeyword(last.string))
                                              or last.type in (tokenize.STRING, tokenize.NUMBER)
                                              or (last.type == tokenize.OP and last.string in (")", "]", "}")))
                stack.append((tok, fdepth == 0 and (tok.string == "{" or not value)))
            elif tok.type == tokenize.OP and tok.string in (")", "]", "}"):
                if not stack or _CLOSE[stack.pop()[0].string] != tok.string:
                    return None
            last = tok
    except tokenize.TokenError:
        pass  # the end of a prefix inside open brackets: the stack is what is wanted
    except (SyntaxError, ValueError, RecursionError):
        return None
    if not stack or not stack[-1][1] or last is None:
        return None
    opener = stack[-1][0]
    return opener.string, last is opener or (last.type == tokenize.OP and last.string == ","), opener.start


def _fixed(lines, op):
    """(lines, added): `lines` (str lines, each ending in a newline) are whole entries of a table opened by `op`; they come
    back with a comma after the last entry (before a comment on its line), `added` telling whether one was put there. None
    when they are not that: they do not stand between a bracket and its match, or they are not a dict, set, list or tuple's
    entries (a comprehension is not)."""
    close = _CLOSE[op]
    if not lines or any(not ln.endswith("\n") for ln in lines):
        return None
    text = op + "\n" + "".join(lines) + close + "\n"
    sig, depth, closed = [], 0, None
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type in _TRIVIA:
                continue
            if tok.type == tokenize.OP and tok.string in _CLOSE:
                depth += 1
            elif tok.type == tokenize.OP and tok.string in (")", "]", "}"):
                depth -= 1
                if depth == 0 and closed is None:
                    closed = len(sig)
            sig.append(tok)
    except (tokenize.TokenError, SyntaxError, ValueError, RecursionError):
        return None
    if len(sig) < 3 or closed != len(sig) - 1 or depth != 0 or sig[-1].string != close:
        return None
    prev, out, added = sig[-2], list(lines), False
    if not (prev.type == tokenize.OP and prev.string == ","):
        if prev is sig[0]:
            return None
        row, col = prev.end
        if not 2 <= row <= len(lines) + 1:
            return None
        out[row - 2] = out[row - 2][:col] + "," + out[row - 2][col:]
        added = True
    try:
        body = ast.parse(op + "\n" + "".join(out) + close + "\n").body
    except (SyntaxError, ValueError, RecursionError):
        return None
    want = {"(": (ast.Tuple,), "[": (ast.List,), "{": (ast.Dict, ast.Set)}[op]
    if len(body) != 1 or not isinstance(body[0], ast.Expr) or not isinstance(body[0].value, want):
        return None
    return out, added


def _table_hunk(op, boundary, mine, old, other):
    """The byte lines one conflict hunk inside a table's brackets becomes, and whether they end on an entry with no comma
    (so only the table's closing bracket may follow), or None for a disagreement. Two shapes:
      old empty    both sides added whole entries at one place: mine (a comma after its last entry), then other;
      old a line   both sides put the comma after the table's last entry (the base had none) and went on: that line once,
                   then what each added after it. A side that added nothing but the comma adds nothing more."""
    if not boundary:
        return None
    try:
        a, b, o = ([x.decode("utf-8") for x in part] for part in (mine, other, old))
    except UnicodeDecodeError:
        return None
    if not o:
        if not a or not b:
            return None
        fa, fb = _fixed(a, op), _fixed(b, op)
        if fa is None or fb is None:
            return None
        lines, tail = fa[0] + b, b
    else:
        head = _fixed(o, op)
        if head is None or not head[1] or a[:len(o)] != head[0] or b[:len(o)] != head[0]:
            return None
        a, b = a[len(o):], b[len(o):]
        if not a and not b:
            return None
        fa, fb = (_fixed(x, op) if x else ([], False) for x in (a, b))
        if fa is None or fb is None:
            return None
        lines = list(head[0]) + (fa[0] if b else a) + b
        tail = b or a
    bare = _fixed(tail, op)
    return [x.encode("utf-8") for x in lines], bare is not None and bare[1]


def _display_at(tree, row, col, text):
    """The dict, set, list or tuple display of the parsed module `tree` that opens at (row, col) of `text` (col counts
    characters, as the tokenizer does), or None."""
    rows = text.split("\n")
    if not 1 <= row <= len(rows):
        return None
    byte_col = len(rows[row - 1][:col].encode("utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Dict, ast.Set, ast.List, ast.Tuple)) and node.lineno == row and node.col_offset == byte_col:
            return node
    return None


def _repeats(node):
    """How many of a display's keys (a dict) or entries (a set, list or tuple) repeat another, `**x` and `*x` left out."""
    if isinstance(node, ast.Dict):
        items = [_key(k) for k in node.keys if k is not None]
    else:
        items = [_key(e) for e in node.elts if not isinstance(e, ast.Starred)]
    return len(items) - len(set(items))


def _key(e):
    """A display entry as Python compares it: a literal by its value (adversary review: 1, True and 1.0 are one dict
    key, so `{1: "a", True: "b"}` silently keeps one), anything else by its tree."""
    try:
        v = ast.literal_eval(e)
        hash(v)
        return ("v", v)
    except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
        return ("t", ast.dump(e))


# --- the union of two additive edits -----------------------------------------------------------------------------------

def union(ours, base, theirs):
    """T-5824: the three versions (bytes) of one file merged with `git merge-file --diff3`; a conflict hunk whose base part
    is empty (both sides only added lines at that spot) becomes ours then theirs. The merged bytes, or None to leave the
    merge as it was: a hunk that held a base line (a changed line is a disagreement; T-10732: but the one comma two sides
    put after a table's last entry, see _table_hunk), a clean run (git's own merge saw a
    conflict this did not), a marker line already in an input, a merge-file that timed out, or a union that could change
    what a line means or shadow a name: the two inserted blocks start at different indents (a method added to the last
    class beside a class would join that class), or one starts deeper than the line before the hunk, or one does not
    parse on its own, or both bind one name (a def, a class, an assignment target, an imported name; T-6014: an import
    line both inserted word for word is kept once, not a shared name), or the result
    does not parse, binds a top-level name more times than either side does, or (T-7832) binds a name a second time in
    one class or function body (a method repeated in its class shadows the first without a word). T-10732: a hunk inside
    a table's brackets (a dict, set, list or tuple literal, not a call's arguments) is a run of entries: it keeps both,
    each entry on its own line with the commas between them, and the table may hold no key or entry twice."""
    if any(_MARK_LINE.match(ln.rstrip(b"\r\n")) for t in (ours, base, theirs) for ln in t.splitlines()):
        return None
    try:
        with tempfile.TemporaryDirectory(prefix="sampo-union-") as d:
            paths = []
            for n, t in (("ours", ours), ("base", base), ("theirs", theirs)):
                paths.append(os.path.join(d, n))
                with open(paths[-1], "wb") as fh:
                    fh.write(t)
            r = subprocess.run(["git", "merge-file", "-p", "--diff3", "-L", "ours", "-L", "base", "-L", "theirs", *paths],
                               capture_output=True, timeout=60)
    except (subprocess.TimeoutExpired, OSError):
        return None
    if r.returncode < 1 or r.returncode > 127:
        return None
    out, state, mine, old, other, hunks, added, nested = [], 0, [], [], [], 0, [], []
    tables, need_close = [], False  # T-10732: where each table hunk's brackets open; an entry with no comma waits for its closer
    for ln in r.stdout.splitlines(keepends=True):
        bare = ln.rstrip(b"\r\n")
        if state == 0 and bare.startswith(b"<<<<<<< "):
            if need_close or hunks >= MAX_HUNKS:
                return None
            state, mine, old, other = 1, [], [], []
        elif state == 1 and bare.startswith(b"||||||| "):
            state = 2
        elif state == 2 and bare == b"=======":
            state = 3
        elif state == 3 and bare.startswith(b">>>>>>> "):
            try:
                ctx = _table_context(b"".join(out).decode("utf-8"))
            except UnicodeDecodeError:
                return None
            if ctx is not None:
                got = _table_hunk(ctx[0], ctx[1], mine, old, other)
                if got is None:
                    return None
                out += got[0]
                tables.append(ctx[2])
                need_close = got[1]
                state, hunks = 0, hunks + 1
                continue
            if old:
                return None  # a base line sits in this hunk: someone changed it
            other = _without_repeated_imports(mine, other)
            m1, m2 = _block(mine), _block(other)
            if m1 is None or m2 is None or set(m1[1]) & set(m2[1]):
                return None
            added += _defined(mine) + _defined(other)  # T-5937: each name an inserted def, class or assignment binds
            nested += m1[1] + m2[1]  # adversary review: imports too, for the nested check (an import into a body rebinds)
            if m1[0] is not None and m2[0] is not None:
                before = next((_indent(x.decode("utf-8", "replace")) for x in reversed(out) if x.strip()), None)
                if m1[0] != m2[0] or (before is not None and m1[0] > before):
                    return None
            out += mine + other
            state, hunks = 0, hunks + 1
        elif state == 0:
            if need_close and bare.strip() and not bare.lstrip().startswith(b"#"):
                if bare.lstrip()[:1] not in (b")", b"]", b"}"):
                    return None  # an entry without its comma, and another entry after it: they would join
                need_close = False
            out.append(ln)
        elif state == 1:
            mine.append(ln)
        elif state == 2:
            old.append(ln)
        else:
            other.append(ln)
    if state or not hunks or need_close:
        return None
    merged = b"".join(out)
    try:
        text = merged.decode("utf-8")
        tree = _parse(text)  # T-7832: one parse of the merged file serves both counts below
        have = None if tree is None else _bound_stmts(tree.body)
        a, z = (_bound(t.decode("utf-8")) for t in (ours, theirs))
        inside = None if tree is None else _class_bound_tree(tree)
    except UnicodeDecodeError:
        return None
    if have is None or a is None or z is None or inside is None:
        return None
    try:  # T-5937: a full compile, not the parse alone: `x = 1` then `global x` in one body parses but does not compile
        compile(merged, "<union>", "exec", dont_inherit=True)
    except (SyntaxError, ValueError, RecursionError):
        return None
    if any(have.count(n) > max(a.count(n), z.count(n)) for n in set(have)):
        return None
    if any(have.count(n) > 1 for n in added):  # T-5937: the union must not bind a name it inserted a second time
        return None
    names = set(added) | {n.split(".")[0] for n in nested}
    if any(n.split(".")[0] in names for (_, n), k in inside.items() if k > 1):  # T-7832: nor a method already in its class
        # (adversary review: an import inserted into a body that rebinds a name there, too)
        return None
    try:
        for row, col in tables:  # T-10732: each table the union added entries to is a table still, with no key or entry twice
            node = _display_at(tree, row, col, text)
            if node is None or _repeats(node):
                return None
    except RecursionError:
        return None
    return merged


# --- the ledger ---------------------------------------------------------------------------------------------------------

def record(common_dir, path, data):
    """Append "<sha256 of data> <path>" to the ledger in `common_dir`, keeping the newest LEDGER_LINES lines once it holds
    twice that. True when it is written; False for a path that would break the line or a ledger that cannot be written."""
    if not path or any(ch in path for ch in "\n\r\0"):
        return False
    try:
        line = f"{hashlib.sha256(data).hexdigest()} {path}\n".encode("utf-8")
        fd = os.open(os.path.join(common_dir, LEDGER), os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o644)
        with os.fdopen(fd, "r+b") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            rows = f.read(_LEDGER_READ * 4).splitlines(keepends=True)
            if len(rows) >= LEDGER_LINES * 2:
                f.truncate(0)
                f.write(b"".join(rows[-(LEDGER_LINES - 1):]))
            f.write(line)
            f.flush()
        return True
    except (OSError, UnicodeError, ValueError):
        return False


def recorded(common_dir):
    """The {(path, sha256 hex)} the ledger in `common_dir` holds: empty when it is missing or unreadable, a garbled line
    skipped. Reads the newest 2 MB."""
    try:
        with open(os.path.join(common_dir, LEDGER), "rb") as f:
            size = f.seek(0, 2)
            f.seek(max(0, size - _LEDGER_READ))
            raw = f.read(_LEDGER_READ)
            cut = size > _LEDGER_READ
    except OSError:
        return set()
    got = set()
    for i, row in enumerate(raw.split(b"\n")):
        if cut and i == 0:
            continue  # the first line of a tail read is cut
        m = re.fullmatch(rb"([0-9a-f]{64}) (.+)", row.rstrip(b"\r"))
        if m:
            try:
                got.add((m.group(2).decode("utf-8"), m.group(1).decode("ascii")))
            except UnicodeDecodeError:
                continue
    return got


# --- the driver ---------------------------------------------------------------------------------------------------------

def in_scope(path):
    """True for a `.py` path git names, relative and plain, under plugin/lib or plugin/tests."""
    parts = path.split("/") if isinstance(path, str) else []
    return len(parts) >= 3 and path.endswith(".py") and tuple(parts[:2]) in _ROOTS \
        and all(p not in ("", ".", "..") for p in parts) and not any(ch in path for ch in "\n\r\0")


def command():
    """The driver line git runs (it quotes each %-path itself)."""
    return f"python3 -I {shlex.quote(os.path.abspath(__file__))} %O %A %B %P %L"


def ensure(repo):
    """Write the sampo-py driver into `repo`'s git config when it is missing or names another command (a moved
    install): True when it wrote. Unset, git merges merge=sampo-py files as plain text, a conflict per clash."""
    cmd, key = command(), f"merge.{NAME}.driver"
    try:
        got = subprocess.run(["git", "-C", repo, "config", "--get", key], capture_output=True, text=True, timeout=30)
        if got.returncode == 0 and got.stdout.strip() == cmd:
            return False
        subprocess.run(["git", "-C", repo, "config", f"merge.{NAME}.name",
                        "Sampo python merge: both sides' added table entries and functions (T-10732)"],
                       capture_output=True, timeout=30)
        return subprocess.run(["git", "-C", repo, "config", key, cmd], capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _read(path):
    with open(path, "rb") as f:
        return f.read()


def _common_dir(near):
    """The git common dir of the repository the file `near` sits in (git runs a driver on a temp file in the worktree)."""
    got = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                         cwd=os.path.dirname(os.path.abspath(near)), capture_output=True, text=True, timeout=30)
    return got.stdout.strip() if got.returncode == 0 and got.stdout.strip() else None


def main(argv):
    """git's call: %O %A %B [%P [%L]]; the result goes to %A. Exit 0 clean (a union included), 1 with conflict markers
    left, 2 when it could not run (%A untouched, so git reports the conflict itself)."""
    try:
        o, a, b = argv[1:4]
        path = argv[4] if len(argv) > 4 else ""
        size = int(argv[5]) if len(argv) > 5 and argv[5].isdigit() and 2 <= int(argv[5]) <= 64 else 7
        ours, base, theirs = _read(a), _read(o), _read(b)
        r = subprocess.run(["git", "merge-file", "-p", f"--marker-size={size}", "-L", "ours", "-L", "base", "-L", "theirs",
                            a, o, b], capture_output=True, timeout=60)
        if r.returncode < 0 or r.returncode > 127:
            raise RuntimeError(f"git merge-file failed: {r.stderr.decode('utf-8', 'replace').strip()[:200]}")
        result, code = r.stdout, 0 if r.returncode == 0 else 1
        if code and in_scope(path):
            got = union(ours, base, theirs)
            common = _common_dir(a) if got is not None else None
            if got is not None and common and record(common, path, got):
                result, code = got, 0
        with open(a, "wb") as f:
            f.write(result)
    except Exception as e:  # noqa: BLE001 — any failure leaves git's own conflict, never a half-written file
        print(f"{NAME}: {e}", file=sys.stderr)
        return 2
    if code:
        print(f"{NAME}: {path}: not an addition on both sides, left with conflict markers", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
