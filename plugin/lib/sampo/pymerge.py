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
CLOSERS = tuple(_CLOSE.values())  # the closing brackets, in the openers' order; this file stands alone, so it names them here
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

    def walrus(node):  # T-8056 review: a `name := value` binds in the enclosing scope, a lambda's own scope aside
        stack = [node]
        while stack:
            n = stack.pop()
            if isinstance(n, ast.Lambda):  # its body is its own scope, but its defaults run here
                stack.extend([*n.args.defaults, *(d for d in n.args.kw_defaults if d is not None)])
                continue
            if isinstance(n, ast.NamedExpr):
                target(n.target)
            stack.extend(ast.iter_child_nodes(n))

    def pattern(pat):  # T-8056 review: the names a `match` case pattern captures (`as`, `*rest`, `**rest`)
        for n in ast.walk(pat):
            if isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
                got.append(n.name)
            elif isinstance(n, ast.MatchMapping) and n.rest:
                got.append(n.rest)

    def walk(stmts):
        for s in stmts:
            for f, v in ast.iter_fields(s):  # the expressions a statement holds (its own, not its nested blocks')
                if f not in ("body", "orelse", "finalbody", "handlers", "cases"):
                    for x in (v if isinstance(v, list) else [v]):
                        if isinstance(x, ast.AST):
                            walrus(x)
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                got.append(s.name)
            elif isinstance(s, ast.Assign):
                for t in s.targets:
                    target(t)
            elif isinstance(s, ast.AnnAssign):
                target(s.target)
            elif isinstance(s, getattr(ast, "TypeAlias", ())):  # T-8449: Python 3.12 `type X = ...` binds X
                target(s.name)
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
                    if h.type is not None:  # T-8449 review: `except (E := make())` binds in the enclosing scope
                        walrus(h.type)
                    if h.name:
                        got.append(h.name)
                    walk(h.body)
                walk(s.orelse)
                walk(s.finalbody)
            elif isinstance(s, getattr(ast, "Match", ())):  # T-8056 review: a match binds its captures and its case bodies
                for case in s.cases:
                    pattern(case.pattern)
                    if case.guard is not None:
                        walrus(case.guard)
                    walk(case.body)
    walk(body)
    return got


def _indent(line):
    """Width of a line's leading whitespace, a tab counting to the next multiple of 8."""
    s = line.expandtabs()
    return len(s) - len(s.lstrip())


def _block(lines):
    """(indent, names bound, names defined) of an inserted block (byte lines): the smallest indent of its non-blank lines (None
    for a blank block), the names its statements bind once it is dedented, and those of them that no import binds (T-5937:
    `import a.b` beside `import a.c` both bind `a` and are one package). None when it is not utf-8 or does not
    parse on its own."""
    try:
        text = b"".join(lines).decode("utf-8")
    except UnicodeDecodeError:
        return None
    rows = [x for x in text.splitlines() if x.strip()]
    low = min((_indent(x) for x in rows), default=None)
    tree = _parse(textwrap.dedent(text))
    return None if tree is None else (low, _bound_stmts(tree.body), _bound_stmts(tree.body, imports=False))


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
    """Where python `text` (whole lines, a prefix of a file) leaves off: (opener, boundary, (row, col), at_opener) when the
    innermost bracket still open is a literal table, else None. `opener` is its character, `boundary` is true when the last
    token before the end is that opener or a comma (an entry ends there), (row, col) is where the opener stands, and
    `at_opener` (T-14013) is true when the last token is the opener itself: nothing of the table is written yet. A call's
    or a subscript's brackets (`f(`, `x[`, `)(`), a bracket inside an f-string and text that does not tokenize are no table."""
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
                                              or (last.type == tokenize.OP and last.string in CLOSERS))
                stack.append((tok, fdepth == 0 and (tok.string == "{" or not value)))
            elif tok.type == tokenize.OP and tok.string in CLOSERS:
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
    return (opener.string, last is opener or (last.type == tokenize.OP and last.string == ","), opener.start,
            last is opener)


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
            elif tok.type == tokenize.OP and tok.string in CLOSERS:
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


def _tuple_lines(lines):
    """T-14013: whether str `lines`, written inside parentheses as they are, already make a tuple (a comma is in them)."""
    try:
        body = ast.parse("(\n" + "".join(lines) + ")\n").body
    except (SyntaxError, ValueError, RecursionError):
        return False
    return len(body) == 1 and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Tuple)


def _table_hunk(op, boundary, mine, old, other, at_opener=False):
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
        if op == "(" and at_opener and not (_tuple_lines(a) and _tuple_lines(b)):
            return None  # T-14013: a side's lone `"x"` is a string, not a tuple: a doubt is a conflict, not a comma added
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

_TAIL = re.compile(rb"\s*(?:#|$)")


def _squash(ln):
    """A line as _lost compares it: its indent and inner text kept (Python reads both), its line end left out, and a comma
    at its end (before a comment) left out too: a table's last entry may get one, and a comma-only change on any line
    is not counted as a loss. T-14013: only a comma outside a string literal counts, so the text of `"a,#b"` is kept.
    A string that runs past the line is read as open to its end. Linear: one pass over the line."""
    text = ln.rstrip(b"\r\n")
    cut, quote, i = [], None, 0
    while i < len(text):
        ch = text[i:i + 1]
        if quote:
            if ch == b"\\":
                i += 2
            elif text.startswith(quote, i):
                i, quote = i + len(quote), None
            else:
                i += 1
        elif ch == b"#":
            break
        elif ch in (b'"', b"'"):
            quote = text[i:i + 3] if text[i:i + 3] in (b'"""', b"'''") else ch
            i += len(quote)
        else:
            if ch == b"," and _TAIL.match(text, i + 1):
                cut.append(i)
            i += 1
    out, prev = [], 0
    for j in cut:
        out.append(text[prev:j])
        prev = j + 1
    out.append(text[prev:])
    return b"".join(out).rstrip()


def _lost(merged, sides, common=()):
    """T-12088: the side lines (byte lines, both sides of each conflict hunk) that `merged` does not hold. `common` are the
    lines git kept unchanged outside every hunk: the result's copies of them are no side's, so they are taken out before
    each line is counted (an unchanged `    pass` elsewhere does not cover a side's dropped `    pass`). [] when none is lost."""
    kept = collections.Counter(_squash(ln) for ln in merged.splitlines(keepends=True))
    kept.subtract(collections.Counter(_squash(ln) for ln in common))
    got, used = [], collections.Counter()
    for ln in sides:
        key = _squash(ln)  # a blank side line counts too: a blank trunk line dropped is still a loss
        used[key] += 1
        if used[key] > kept[key]:
            got.append(ln)
    return got


_SCOPES = {ast.ListComp: "listcomp", ast.SetComp: "setcomp", ast.DictComp: "dictcomp", ast.GeneratorExp: "genexpr",
           ast.Lambda: "lambda"}


def unbound(src):
    """T-0698: "line name" for each name read that no builtin is and nothing binds where it is read (stdlib ast and
    symtable, no pyflakes); a star import skips the file. T-6927: scopes are modelled. A name a function reads as a
    global must be bound at the module (or by a `global` statement), not only somewhere: smap, imported inside other
    functions of cli.py and read bare in _symbol_names, raised NameError in every affected(dependent=...) call."""
    import builtins
    import symtable
    tree = ast.parse(src)
    if any(isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names) for n in ast.walk(tree)):
        return []
    tables, todo = [], [symtable.symtable(src, "<src>", "exec")]
    while todo:
        tables.append(todo.pop())
        todo += tables[-1].get_children()
    known = set(dir(builtins)) | {"__file__", "__builtins__"}
    known |= {s.get_name() for t in tables for s in t.get_symbols()
              if (t is tables[0] or s.is_declared_global()) and (s.is_assigned() or s.is_imported() or s.is_namespace())}
    nodes = {("top", 0): tree}
    for n in ast.walk(tree):
        name = n.name if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else _SCOPES.get(type(n))
        if name:
            nodes.setdefault((name, n.lineno), n)
    found = set()
    for t in tables:
        for s in t.get_symbols():
            # read as a global, bound nowhere global; not is_global(): symtable takes any table named "top" for the
            # module, so a function top()'s own locals would read as globals
            if s.is_referenced() and not s.is_free() and (t is tables[0] or not s.is_local()) and s.get_name() not in known:
                where = nodes.get((t.get_name(), t.get_lineno()), tree)  # an annotation scope: the whole module
                found |= {(n.lineno, n.id) for n in ast.walk(where)
                          if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == s.get_name()}
    return [f"{line} {name}" for line, name in sorted(found)]


def still_read(before, after, moved=(), removed=None):
    """T-14972: an undo takes a merge's lines out of a file that later work built on: 109c7febb took `import errno` out of
    smith.py while a later task's errno.EFBIG stayed. (text, broken): `after` (python text, `before` with one merge undone)
    with each top-level import of `before` put back whose name `after` still reads, and what stays broken: "line name" per
    name `before` had and nothing in the text binds now, or that it no longer compiles. An import from a module in `moved`
    (the stems of the files the undo changes) is not put back: what it named may be gone. A file that was broken before
    (or that is not readable as python there) is judged by its new faults only. T-15159: when requested, add the
    missing exports to the caller's set, excluding any imports restored in this pass."""
    was, now = _parse(before), _parse(after)
    if now is None:
        return after, [] if was is None else ["does not compile"]
    names = lambda text: {x.split(" ", 1)[1] for x in unbound(text)}  # noqa: E731
    try:
        lost = names(after) - (names(before) if was else set())
        back = []
        if removed is not None and was:
            removed.update(set(_bound_stmts(was.body)) - set(_bound_stmts(now.body)))
        for stmt in was.body if was and lost else []:
            if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                for a in stmt.names:
                    name = a.asname or a.name.split(".")[0]
                    source = a.name if isinstance(stmt, ast.Import) else stmt.module or ""
                    if name in lost and not {source.rsplit(".", 1)[-1], a.name.rsplit(".", 1)[-1]} & set(moved):
                        lost.discard(name)
                        if removed is not None:
                            removed.discard(name)
                        back.append(ast.unparse(ast.Import([a]) if isinstance(stmt, ast.Import)
                                                else ast.ImportFrom(stmt.module, [a], stmt.level)))
        if back:
            at = 0  # below the docstring and the first run of imports
            for n, stmt in enumerate(now.body):
                if not (isinstance(stmt, (ast.Import, ast.ImportFrom)) or n == 0 and ast.get_docstring(now) is not None):
                    break
                at = stmt.end_lineno
            lines = after.split("\n")
            after = "\n".join(lines[:at] + back + lines[at:])
        return after, [x for x in unbound(after) if x.split(" ", 1)[1] not in (names(before) if was else set())]
    except (SyntaxError, ValueError, RecursionError):  # symtable refuses what ast reads (a `return` outside a def)
        return after, ["does not compile"]


def _module(path):
    """Python module name under the usual source roots. A package's __init__ binds names on the package."""
    for prefix in ("plugin/lib/", "plugin/tests/", "src/", "lib/"):
        if path.startswith(prefix):
            path = path[len(prefix):]
            break
    return path.removesuffix(".py").removesuffix("/__init__").replace("/", ".")


def lost_modules(paths, removed):
    """T-15159: map the importable names of each changed file to the bindings it loses (None for a deleted file).
    Also accept a dotted suffix when only one source can supply it. Keep unrelated packages distinct."""
    lost = {_module(p): names for p, names in removed.items()}
    possible = {m[i + 1:] for m in lost for i, ch in enumerate(m) if ch == "."}
    candidates = {}
    for path in set(paths) | set(removed):
        module = _module(path)
        # A package can still import a child module even if its explicit re-export is gone.
        parent, _, child = module.rpartition(".")
        if path in paths and child in (lost.get(parent) or ()):
            lost[parent] = lost[parent] - {child}
        suffix = module
        while suffix:
            if suffix in possible:
                candidates[suffix] = module if suffix not in candidates else None
            suffix = suffix.partition(".")[2]
    lost.update({key: lost[m] for key, m in candidates.items() if key not in lost and m in lost})
    return lost


def lost_reads(path, source, lost):
    """T-15159: direct imports and module attributes left in this candidate blob that lost their definitions.
    The check misses names supplied as text, such as the attribute name in getattr(module, "name"); lazy("module", "name") is read.
    Do not import any code. Resolve relative names from the consumer and keep local aliases inside their scope."""
    tree = _parse(source)
    if tree is None:
        return []  # a changed file that no longer parses is caught in still_read
    package = _module(path).split(".")
    if not path.endswith("/__init__.py"):
        package.pop()
    found = set()

    class Reads(ast.NodeVisitor):
        def __init__(self):
            self.aliases = {}

        def check(self, name, line):
            parent, _, child = name.rpartition(".")
            if lost.get(name, ()) is None or child in (lost.get(parent) or ()):
                found.add((line, name))

        def visit_Import(self, node):
            for a in node.names:
                self.check(a.name, node.lineno)
                key = a.name.split(".")[0]
                self.aliases[a.asname or key] = a.name if a.asname else key

        def visit_ImportFrom(self, node):
            mod = node.module or ""
            if node.level > len(package):
                return  # the import already climbs above its package
            if node.level:
                mod = ".".join([*package[:len(package) + 1 - node.level], mod]).rstrip(".")
            self.check(mod, node.lineno)
            for a in node.names:
                target = f"{mod}.{a.name}".lstrip(".")
                self.check(target, a.lineno)
                self.aliases[a.asname or a.name] = target

        def visit_Attribute(self, node):
            chain, base = [], node
            while isinstance(base, ast.Attribute):
                chain.append(base.attr)
                base = base.value
            if isinstance(base, ast.Name) and base.id in self.aliases and isinstance(node.ctx, ast.Load):
                self.check(".".join([self.aliases[base.id], *reversed(chain)]), node.lineno)
            self.generic_visit(node)

        def visit_Call(self, node):
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
            words = [a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            if name == "lazy" and len(words) == len(node.args) == 2:  # cli.lazy(module, function): an import at the first call
                self.check(".".join(words), node.lineno)
            self.generic_visit(node)

        def visit_Assign(self, node):
            self.visit(node.value)
            for target in node.targets:
                self.visit(target)

        def visit_Name(self, node):
            if isinstance(node.ctx, (ast.Store, ast.Del)):
                self.aliases.pop(node.id, None)

        def visit_FunctionDef(self, node):
            outer, self.aliases = self.aliases, self.aliases.copy()
            if hasattr(node, "args"):
                for arg in ast.walk(node.args):
                    if isinstance(arg, ast.arg):
                        self.aliases.pop(arg.arg, None)
            self.generic_visit(node)
            self.aliases = outer

        visit_AsyncFunctionDef = visit_ClassDef = visit_Lambda = visit_FunctionDef

    reads = Reads()
    # A function can use an import below its definition, once module initialization is complete.
    for stmt in tree.body:
        if isinstance(stmt, (ast.Import, ast.ImportFrom)):
            reads.visit(stmt)
    reads.visit(tree)
    return [f"{line} {name}" for line, name in sorted(found)]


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
    each entry on its own line with the commas between them, and the table may hold no key or entry twice. T-12088: a
    result that lost a line either side added (counted by occurrence, commas and whitespace aside) is a conflict too."""
    if any(_MARK_LINE.match(ln.rstrip(b"\r\n")) for t in (ours, base, theirs) for ln in t.splitlines()):
        return None
    try:
        with tempfile.TemporaryDirectory(prefix="sampo-union-") as d:
            paths = []
            for n, t in (("ours", ours), ("base", base), ("theirs", theirs)):
                tmp = os.path.join(d, n)  # a file in this call's own temp folder `d`, removed with it
                paths.append(tmp)
                with open(tmp, "wb") as fh:
                    fh.write(t)
            r = subprocess.run(["git", "merge-file", "-p", "--diff3", "-L", "ours", "-L", "base", "-L", "theirs", *paths],
                               capture_output=True, timeout=60)
    except (subprocess.TimeoutExpired, OSError):
        return None
    if r.returncode < 1 or r.returncode > 127:
        return None
    out, state, mine, old, other, hunks, added, nested = [], 0, [], [], [], 0, [], []
    swap = []  # T-5945: the same file with theirs before ours: what the other landing order would have made
    sides, common = [], []  # T-12088: every side line a hunk added, and the unchanged lines outside every hunk (_lost)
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
                got = _table_hunk(ctx[0], ctx[1], mine, old, other, ctx[3])
                if got is None:
                    return None
                out += got[0]
                swap += got[0]
                sides += mine[len(old):] + other[len(old):]  # the base lines both sides hold are one line in `out`
                tables.append(ctx[2])
                need_close = got[1]
                state, hunks = 0, hunks + 1
                continue
            if old:
                return None  # a base line sits in this hunk: someone changed it
            kept = _without_repeated_imports(mine, other)
            cut = collections.Counter(other)  # T-12088: the dedupe may drop only a line `mine` holds too
            cut.subtract(collections.Counter(kept))
            held = collections.Counter(mine)
            # T-14013: `mine` keeps one copy of each import it holds, so every copy the dedupe drops, repeats included, is
            # held by `mine` already and is not a loss; only a line `mine` lacks is refused.
            if any(held[ln] == 0 for ln, n in cut.items() if n > 0):
                return None
            other = kept
            m1, m2 = _block(mine), _block(other)
            if m1 is None or m2 is None or set(m1[1]) & set(m2[1]):
                return None
            added += m1[2] + m2[2]  # T-5937: each name an inserted def, class or assignment binds
            nested += m1[1] + m2[1]  # adversary review: imports too, for the nested check (an import into a body rebinds)
            if m1[0] is not None and m2[0] is not None:
                before = next((_indent(x.decode("utf-8", "replace")) for x in reversed(out) if x.strip()), None)
                if m1[0] != m2[0] or (before is not None and m1[0] > before):
                    return None
            out += mine + other
            swap += other + mine
            sides += mine + other
            state, hunks = 0, hunks + 1
        elif state == 0:
            if need_close and bare.strip() and not bare.lstrip().startswith(b"#"):
                if bare.lstrip()[:1] not in (b")", b"]", b"}"):
                    return None  # an entry without its comma, and another entry after it: they would join
                need_close = False
            out.append(ln)
            swap.append(ln)
            common.append(ln)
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
        compile(b"".join(swap), "<union>", "exec", dont_inherit=True)  # T-5945: one order alone compiling is a conflict too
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
    if _lost(merged, sides, common):  # T-12088: a line a side added that the result lost: a doubt is a conflict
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
        state_path = os.path.join(common_dir, LEDGER)  # inside .git: this clone's own state, never tracked, never synced
        fd = os.open(state_path, os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o644)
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
        r = subprocess.run(["git", "merge-file", "-p", "--diff3", f"--marker-size={size}", "-L", "ours", "-L", "base",
                            "-L", "theirs", a, o, b], capture_output=True, timeout=60)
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
