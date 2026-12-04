"""fm codemod (T-1554): mechanical rewrites across a repository's tracked text files, previewed as a diff before any
file is written.

    fm codemod rename OLD NEW [PATH…] [--apply] [--check CMD]  a Python file: OLD where the source names it (a def or
                                                               class, a name, an attribute, an argument, a from-import);
                                                               other text files: OLD as a whole word
    fm codemod sub PATTERN REPL [PATH…] [--apply]              a Python regular expression, REPL with \\1 groups

Only files git tracks under the paths (default: the whole repo) are read, text files of at most MAX_BYTES; without
--apply nothing is written. With it each changed file is replaced whole (fmcore.write_atomic), then the check runs: --check
CMD, else the project's affected tests for the changed files (T-5625). A red check restores every file it wrote, byte for
byte. A Python file that does not parse, or whose names do not all check against the source, is left alone and named.
The rename is scope-blind: a same-named local is renamed with the symbol. The deprecation playbook (clean/deprecation.md)
says when a rename is safe to run this way. Stdlib only."""
import ast
import difflib
import os
import re
import shlex
import subprocess

from sampo import core as c

MAX_BYTES = 1 << 20  # a source file, not a data dump
SHOWN = 40  # diff lines in all: a large rename costs one capped read (T-5625)
CHECK_TIMEOUT = 900  # seconds the check may run before it counts as red


def files(root, paths=()):
    """The tracked text files under paths (relative to root), at most MAX_BYTES each, in git's order."""
    out = []
    for rel in c._git(root, "ls-files", "-z", "--", *(paths or ["."]), timeout=30).split("\0"):
        path = os.path.join(root, rel)
        if not rel or os.path.islink(path) or not os.path.isfile(path) or os.path.getsize(path) > MAX_BYTES:
            continue
        with open(path, "rb") as f:
            head = f.read(8192)
        if b"\0" not in head:
            out.append(rel)
    return out


def _py_spans(tree, lines, name):
    """(line, start, end) byte spans of each token that names `name` in a parsed Python file: a Name, an attribute's
    attr, a def or class name, a parameter, a keyword argument, and the name (and alias) of a from-import. None when a
    span does not check against the source (the line numbering or a column disagrees): the file is left alone."""
    nb = name.encode()
    spans = set()
    ok = [True]

    def at(line, col):  # a token that starts at (line, col): its bytes must be the name
        if lines[line - 1][col:col + len(nb)] == nb:
            spans.add((line, col, col + len(nb)))
        else:
            ok[0] = False

    def after(line, col, word):  # the name after `word` (def, class, as) from col on the line
        m = re.compile(rb"\b" + word + rb"\s+(" + re.escape(nb) + rb")\b").search(lines[line - 1], col)
        if m:
            spans.add((line, m.start(1), m.end(1)))
        else:
            ok[0] = False

    for node in ast.walk(tree):
        if any(getattr(tp, "name", None) == name for tp in getattr(node, "type_params", None) or ()):
            ok[0] = False  # T-6814 review: a 3.12 type parameter `def f[old]` binds the name with no position we place
        if isinstance(node, (ast.MatchAs, ast.MatchStar)) and node.name == name:
            ok[0] = False  # a match capture (`case old:`, `case [*old]`) binds the name: no position of its own here
        elif isinstance(node, ast.MatchMapping) and node.rest == name:
            ok[0] = False  # `case {**old}` binds the name as the rest of the mapping
        elif isinstance(node, ast.Name) and node.id == name:
            at(node.lineno, node.col_offset)
        elif isinstance(node, ast.Attribute) and node.attr == name:
            at(node.end_lineno, node.end_col_offset - len(nb))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == name:
            after(node.lineno, node.col_offset, rb"(?:def|class)")
        elif isinstance(node, ast.arg) and node.arg == name:
            at(node.lineno, node.col_offset)
        elif isinstance(node, ast.keyword) and node.arg == name:
            at(node.lineno, node.col_offset)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name == name:
                    at(alias.lineno, alias.col_offset)
                if alias.asname == name:
                    after(alias.lineno, alias.col_offset, rb"as")
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.asname == name:
                    after(alias.lineno, alias.col_offset, rb"as")
                elif alias.asname is None and alias.name.split(".")[0] == name:
                    ok[0] = False  # `import old` or `import old.sub` binds the name as a module: refused, not guessed
        elif isinstance(node, (ast.Global, ast.Nonlocal)) and name in node.names:
            ok[0] = False  # a `global` names the variable with no position of its own: refused, not half-renamed
        elif isinstance(node, ast.ExceptHandler) and node.name == name:
            after(node.lineno, node.col_offset, rb"as")
    return spans if ok[0] else None


def rename_python(text, old, new):
    """(new text, replacements) for a Python source with `old` renamed to `new` at every place the source names it, or
    None when it does not parse or a place does not check (T-5625: strings and comments are never touched)."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return None
    raw = text.encode("utf-8")
    lines = re.split(rb"(?<=\n)", raw)  # the line numbers ast counts, a newline ending each line
    spans = _py_spans(tree, lines, old)
    if spans is None:
        return None
    nb = new.encode()
    for line, start, end in sorted(spans, reverse=True):  # last first, so the columns above stay true
        lines[line - 1] = lines[line - 1][:start] + nb + lines[line - 1][end:]
    return b"".join(lines).decode("utf-8"), len(spans)


def rewrite(root, pattern, repl, paths=(), rename=None):
    """(changes, refused): changes is [(rel, old text, new text, replacements)] for each file the rewrite changes;
    refused names the Python files a rename could not check and so left alone. rename=(old, new): a Python file is
    renamed by its names, every other text file by the whole-word pattern."""
    rx = re.compile(pattern)
    out, refused = [], []
    for rel in files(root, paths):
        try:
            with open(os.path.join(root, rel), encoding="utf-8", newline="") as f:  # newline="": CRLF kept as it is
                text = f.read()
        except UnicodeDecodeError:  # not UTF-8 text: left alone, never rewritten with a guessed encoding
            continue
        if rename and rel.endswith(".py"):
            got = rename_python(text, *rename)
            if got is None:
                if re.search(rf"(?<![\w]){re.escape(rename[0])}(?![\w])", text):
                    refused.append(rel)
                continue
            new, n = got
        else:
            new, n = rx.subn(repl, text)
        if n and new != text:
            out.append((rel, text, new, n))
    return out, refused


def preview(changes):
    """A unified diff of the changes, at most SHOWN lines in all, then one line counting what was left out."""
    lines, left = [], 0
    for rel, old, new, _ in changes:
        diff = list(difflib.unified_diff(old.splitlines(), new.splitlines(), f"a/{rel}", f"b/{rel}", lineterm="", n=1))
        room = max(SHOWN - len(lines), 0)
        lines += diff[:room]
        left += len(diff) - min(room, len(diff))
    if left:
        lines.append(f"… {left} more diff line(s) in {len(changes)} file(s) not shown")
    return "\n".join(lines)


def _check_cmd(args, root, rels):
    """The command a rename's --apply runs after the write: --check CMD as given, else the project's affected tests for
    the changed files (what fm check --affected runs); None when there is neither (the apply is then unchecked, said so)."""
    given = (getattr(args, "check", None) or "").strip()
    if given:
        return given
    from sampo import cli
    try:
        p = cli.resolve(args, create=False)
        cmd, _, _ = cli.affected(p, only=set(rels))
    except cli.UsageError:
        return None
    return cmd or None


def _run_check(cmd, root):
    """(exit code, output tail) of the check, run without a shell: a missing tool or a timeout is a red check."""
    try:  # its own session, so a timeout kills what the check started too, not only the check
        p = subprocess.Popen(shlex.split(cmd), cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             start_new_session=True)
    except (OSError, ValueError) as e:
        return 1, c.fit(str(e), 200)
    try:
        stdout, stderr = p.communicate(timeout=CHECK_TIMEOUT)
    except subprocess.TimeoutExpired as e:
        c.kill_group(p)
        try:
            p.communicate(timeout=30)  # the group is gone, so the pipes close; bounded in case something left the group
        except subprocess.TimeoutExpired:
            pass
        return 1, c.fit(str(e), 200)
    out = ((stdout or "") + (stderr or "")).strip().splitlines()
    return p.returncode, c.fit(out[-1] if out else "", 200)


def cmd_codemod(args):
    from sampo import cli
    words = list(args.words or [])
    if len(words) < 3 or words[0] not in ("rename", "sub"):
        raise cli.UsageError("fm codemod rename OLD NEW [PATH…] [--apply] [--check CMD] · fm codemod sub PATTERN REPL "
                             "[PATH…] [--apply]: a preview first; --apply writes it")
    kind, a, b, paths = words[0], words[1], words[2], words[3:]
    root = c.git_root(os.getcwd())
    if not root:
        raise cli.UsageError("fm codemod rewrites a git repository's tracked files: run it inside one")
    rename = None
    if kind == "rename":
        if not re.fullmatch(r"[A-Za-z_]\w*", a) or not re.fullmatch(r"[A-Za-z_]\w*", b):
            raise cli.UsageError("rename takes two identifiers (letters, digits, _); fm codemod sub for anything else")
        pattern, repl, rename = rf"(?<![\w]){a}(?![\w])", b, (a, b)
    else:
        pattern, repl = a, b
    try:
        changes, refused = rewrite(root, pattern, repl, [os.path.relpath(os.path.abspath(x), root) for x in paths],
                                   rename=rename)
    except re.error as e:
        raise cli.UsageError(f"fm codemod sub: {pattern!r} isn't a regular expression: {e}")
    total = sum(n for *_, n in changes)
    applied, check, restored = False, None, []
    if getattr(args, "apply", False) and changes:
        cmd = _check_cmd(args, root, [r for r, _, _, _ in changes])
        originals = {rel: old for rel, old, _, _ in changes}
        for rel, _, new, _ in changes:
            c.write_atomic(os.path.join(root, rel), new)
        applied = True
        if cmd:
            code, tail = _run_check(cmd, root)
            check = {"cmd": c.cmd_for_log(cmd, 200), "exit": code, "tail": tail}
            if code:  # a red check restores every file this apply wrote
                for rel, old in originals.items():
                    c.write_atomic(os.path.join(root, rel), old)
                restored, applied = list(originals), False
    if restored:
        summary = (f"{total} replacement(s) in {len(changes)} file(s): the check failed (exit {check['exit']}), so "
                   f"{len(restored)} file(s) restored; nothing kept. check: {check['cmd']}")
        code = 1
    elif not changes:  # T-6814 review: edge LOW: there is nothing for --apply to write, so do not say it would
        summary = "0 replacement(s) in 0 file(s): nothing to change"
        code = 0
    else:
        summary = (f"{total} replacement(s) in {len(changes)} file(s)" + (
            ": written" if applied else ": nothing written; --apply writes them") + (
            f"; check passed: {check['cmd']}" if check else
            ("; no affected tests to run, applied unchecked (--check CMD runs one)" if applied else "")))
        code = 0
    if refused:
        summary += f"\n! left alone, the Python does not parse or a name does not check: {c.joinmore(refused, 5)}"
    cli.out(args, {"files": [{"path": r, "replacements": n} for r, _, _, n in changes], "replacements": total,
                   "applied": applied, "check": check, "restored": restored, "refused": refused},
            (preview(changes) + "\n" if changes and not getattr(args, "apply", False) else "") + summary)
    return code
