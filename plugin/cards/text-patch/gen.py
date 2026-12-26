"""text-patch: exact text edits across several existing files, all or nothing. A replace asserts how many times its old text
matches (count, default one; all takes every match and needs at least one); an insert-after anchors on one exact match and
puts its lines below that match's line; an append adds lines at the end. Each edit sees the text the earlier ones left, and
every edit is checked before any file is written: one failure refuses the whole call. Prints one diffstat line per changed
file, naming the def (Python) each change falls in."""
import ast
import difflib
import os
import re

from cardkit import defs, fail, read_input, save, source

inp = read_input()["inputs"]
files = [os.path.normpath(f) for f in inp["files"]]
edits = inp["edits"]
if len(set(files)) != len(files):
    fail("files names one file twice: nothing written")
KEYS = {"replace": {"file", "old", "new", "count", "all"}, "insert": {"file", "after", "insert"}, "append": {"file", "append"}}


def kind_of(i, e):
    kinds = [k for k, name in (("replace", "old"), ("insert", "after"), ("append", "append")) if name in e]
    if len(kinds) != 1:
        fail(f"edit {i + 1}: give exactly one of old (a replace), after (an insert-after) or append, not "
             f"{kinds or 'none'}: nothing written")
    kind = kinds[0]
    extra = sorted(set(e) - KEYS[kind])
    if extra:
        fail(f"edit {i + 1}: {kind} takes {', '.join(sorted(KEYS[kind] - {'file'}))}, not {', '.join(extra)}: nothing written")
    if os.path.normpath(e["file"]) not in files:
        fail(f"edit {i + 1}: {e['file']} isn't one of files: nothing written")
    if kind == "replace":
        if "new" not in e:
            fail(f"edit {i + 1}: a replace needs new (empty deletes old): nothing written")
        if not e["old"]:
            fail(f"edit {i + 1}: old is empty: nothing written")
        if e["old"] == e["new"]:
            fail(f"edit {i + 1}: old and new are the same: nothing written")
        if "count" in e and "all" in e:
            fail(f"edit {i + 1}: give count or all, not both: nothing written")
        if "count" in e and (type(e["count"]) is not int or not 1 <= e["count"] <= 1000):
            fail(f"edit {i + 1}: count is a whole number from 1 to 1000, not {e['count']!r}: nothing written")
        if "all" in e and type(e["all"]) is not bool:
            fail(f"edit {i + 1}: all is true or false: nothing written")
    elif kind == "insert":
        if not e.get("insert") or not e["after"]:
            fail(f"edit {i + 1}: an insert-after needs after (the anchor) and insert (the lines): nothing written")
    elif not e["append"]:
        fail(f"edit {i + 1}: append is empty: nothing written")
    return kind


def norm(s, nl):
    """The text in the file's line ending: a model's \\n becomes \\r\\n in a CRLF file, and an existing \\r\\n is one break."""
    s = s.replace("\r\n", "\n")
    return s.replace("\n", nl) if nl == "\r\n" else s


def times(n):
    return f"{n} time" + ("" if n == 1 else "s")


def apply(i, e, kind, text, nl):
    where = f"edit {i + 1} ({e['file']})"
    if kind == "replace":
        old, new = norm(e["old"], nl), norm(e["new"], nl)
        n = text.count(old)
        if e.get("all"):
            if n == 0:
                fail(f"{where}: old matches 0 times, and all needs at least one: nothing written")
        elif n != e.get("count", 1):
            fail(f"{where}: old matches {times(n)}, count says {e.get('count', 1)}: nothing written")
        return text.replace(old, new)
    if kind == "insert":
        anchor, lines = norm(e["after"], nl), norm(e["insert"], nl)
        n = text.count(anchor)
        if n != 1:
            fail(f"{where}: after matches {times(n)}, and an insert-after needs exactly one: nothing written")
        end = text.index(anchor) + len(anchor)
        cut = end - 1 if anchor.endswith("\n") else text.find("\n", end)  # an anchor that ends in a break ends its own line
        if cut < 0:  # the anchor's line is the file's last, with no break: give it one
            text += nl
            cut = len(text) - 1
        if not lines.endswith("\n"):
            lines += nl
        return text[:cut + 1] + lines + text[cut + 1:]
    add = norm(e["append"], nl)
    if not add.endswith("\n"):
        add += nl
    if text and not text.endswith("\n"):
        text += nl
    return text + add


def spots_def(path, new, lines):
    """The enclosing def of each changed line (Python only): its qualname, or 'module level'; [] when there is none to name."""
    if not path.endswith(".py"):
        return []
    try:
        tree = ast.parse(new)
    except (SyntaxError, ValueError):  # ValueError: a NUL byte, before Python 3.12
        return []
    # T-13944: a definition's span starts at its first decorator, so a change to a decorator names the def it belongs to
    spans = [(min([node.lineno] + [d.lineno for d in node.decorator_list]), node.end_lineno, q) for q, node, _ in defs(tree)]
    names = []
    for line in lines:
        inside = [s for s in spans if s[0] <= line <= s[1]]
        name = min(inside, key=lambda s: s[1] - s[0])[2] if inside else "module level"
        if name not in names:
            names.append(name)
    return names


def lines_of(s):
    """The lines of s with their breaks, counted as ast counts them: \\n, \\r\\n or \\r. str.splitlines also breaks on
    form feeds and other separators, which would shift the line numbers the defs are matched by."""
    return re.findall(r"[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+", s)


def stat(path, old, new):
    """'PATH: +A -D in defs' for one changed file: the lines added and removed, and the def each change falls in."""
    a, b = lines_of(old), lines_of(new)
    added = removed = 0
    lines = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        removed += i2 - i1
        added += j2 - j1
        lines.append(min(j1, max(len(b) - 1, 0)) + 1)  # 1-based, in the new text
    names = spots_def(path, new, lines)
    return f"{path}: +{added} -{removed}" + (f" in {', '.join(names)}" if names else "")


texts = {}
kinds = []
for i, e in enumerate(edits):
    kinds.append(kind_of(i, e))
    texts.setdefault(os.path.normpath(e["file"]), source(os.path.normpath(e["file"])))
out = dict(texts)
for i, e in enumerate(edits):
    rel = os.path.normpath(e["file"])
    out[rel] = apply(i, e, kinds[i], out[rel], "\r\n" if "\r\n" in texts[rel] else "\n")
changed = sorted(rel for rel in texts if out[rel] != texts[rel])
for rel in changed:
    save(rel, out[rel])
for rel in changed:
    print(stat(rel, texts[rel], out[rel]))
