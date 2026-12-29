"""Frozen parser for the blind transfer evaluation. Keep isolated from future changes.

Copied from bench/smith_native.py at be56edfcd5d59d8908dccd5b7769718445651ce2,
from _FILE through read_patch. The rest of that module imports other benchmark datasets.
Only use this in-memory reader on disposable benchmark inputs.
"""
import re

_FILE = re.compile(r"^(?:\*\*\* (?:Update|Add|Write) File: |@@ file |\+\+\+ (?:b/)?)([A-Za-z_]\w*/[A-Za-z_]\w*\.py)(?:[ \t]*\*\*\*)?[ \t]*$")
_NOISE = re.compile(r"^(?:\*\*\* (?:Begin|End)\b.*|@@ end|```\w*|--- .*|diff --git .*|index [0-9a-f]+\.\..*)[ \t]*$")


class PatchError(ValueError):
    """What the model is told when its answer cannot be applied."""


def _hunks(lines):
    """[(lines it expects, lines it leaves)] of a file's section. A line with no marker counts as unchanged."""
    out, before, after = [], [], []

    def close():
        if before != after:
            out.append((list(before), list(after)))
        before.clear()
        after.clear()
    for line in lines:
        if line.startswith("@@"):
            close()
            continue
        mark, body = (line[0], line[1:]) if line[:1] in ("+", "-", " ") else (" ", line)
        if mark != "+":
            before.append(body)
        if mark != "-":
            after.append(body)
    close()
    return out


def _shared(before, after):
    """How many lines the two begin and end with in common: the context a loose match may do without."""
    head = 0
    while head < min(len(before), len(after)) and before[head] == after[head]:
        head += 1
    tail = 0
    while tail < min(len(before), len(after)) - head and before[-1 - tail] == after[-1 - tail]:
        tail += 1
    return head, tail


def _place(source, before, after, start):
    """(index, lines matched, replacement) for one hunk, or None. Exact lines first, then lines that differ in their
    outer blanks, then the same with context dropped from the ends. A place must be the only one of its kind."""
    head, tail = _shared(before, after)
    for drop in range(max(head, tail) + 1):
        a, b = min(drop, head), min(drop, tail)
        old, new = before[a:len(before) - b], after[a:len(after) - b]
        if not any(x.strip() for x in old):
            continue
        for same in (lambda x: x, str.strip):
            want = [same(x) for x in old]
            at = [i for i in range(len(source) - len(old) + 1) if [same(x) for x in source[i:i + len(old)]] == want]
            later = [i for i in at if i >= start]
            if len(at) > 1 and len(later) == 1:
                at = later
            if len(at) != 1:
                continue
            i = at[0]
            shift = next((len(s) - len(s.lstrip()) - (len(x) - len(x.lstrip()))
                          for s, x in zip(source[i:], old) if x.strip()), 0)
            return i, len(old), _fitted(source[i:i + len(old)], old, new, shift)
    lines = [i for i, s in enumerate(source) if s.strip()]  # last: the same lines with other blank lines between them
    want = [x.strip() for x in before if x.strip()]
    at = [k for k in range(len(lines) - len(want) + 1) if want and [source[i].strip() for i in lines[k:k + len(want)]] == want]
    if len(at) != 1:
        return None
    i, last = lines[at[0]], lines[at[0] + len(want) - 1]
    first = next(x for x in before if x.strip())
    shift = len(source[i]) - len(source[i].lstrip()) - (len(first) - len(first.lstrip()))
    fixed = _fitted(source[i:last + 1], before, _trim(after), shift)
    return i, last + 1 - i, [x for n, x in enumerate(fixed) if x.strip() or n < 2 or fixed[n - 1].strip() or fixed[n - 2].strip()]


def _fitted(place, old, new, shift):
    """The new lines at the file's own indentation: an unchanged line as the file has it, another moved by shift."""
    out = []
    for x in new:
        hit = x if x in place else next((s for s in place if s.strip() == x.strip()), None) if x.strip() and x in old else None
        if hit is not None and x in old:
            out.append(hit)
        elif shift > 0:
            out.append(" " * shift + x if x.strip() else x)
        else:
            out.append(x[min(-shift, len(x) - len(x.lstrip())):])
    return out


def _sections(reply):
    text = re.sub(r"(?s)<think>.*?</think>", "", reply.replace("\r\n", "\n"))
    out, path = [], None
    for line in text.split("\n"):
        if m := _FILE.match(line):
            path = m[1]
            out.append((path, []))
        elif _NOISE.match(line):
            continue
        elif path:
            out[-1][1].append(line)
    return [(p, _trim(b)) for p, b in out]


def _trim(lines):
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    while lines and not lines[0].strip():
        lines = lines[1:]
    return lines


def read_patch(source, reply):
    """The package after the answer. PatchError names what could not be placed; nothing is applied in part."""
    package, = {p.split("/")[0] for p in source}
    result, sections = dict(source), _sections(reply)
    if not sections:
        raise PatchError("The answer names no file. Begin each file's part with *** Update File: package/module.py")
    for path, body in sections:
        if not path.startswith(package + "/"):
            raise PatchError(f"{path} is not a module of the {package} package")
        if not body:
            raise PatchError(f"{path}: its part of the patch is empty")
        old = result.get(path)
        if old is None:
            if any(x.startswith("-") for x in body):
                raise PatchError(f"{path} does not exist, so no line can be removed from it")
            added = [x for x in body if not x.startswith("@@")]
            plus = all(x[:1] == "+" or not x.strip() for x in added)
            result[path] = "\n".join(x[1:] if plus else x for x in added) + "\n"
            continue
        if not any(x[:1] in ("+", "-") or x.startswith("@@") for x in body):
            result[path] = "\n".join(body) + "\n"  # the whole file
            continue
        lines, cursor = old.rstrip("\n").split("\n"), 0
        hunks = _hunks(body)
        # a line with no marker at all that the file does not have can only be meant as new; one marked unchanged is misquoted
        bare = {x for x in body if x[:1] not in ("", "+", "-", " ", "@")} - {x[1:] for x in body if x[:1] == "-"}
        if not hunks:
            raise PatchError(f"{path}: the patch changes nothing")
        for n, (before, after) in enumerate(hunks, 1):
            if not any(x.strip() for x in before):
                raise PatchError(f"{path}, change {n}: it gives no unchanged or removed line, so its place is unknown")
            here = {x.strip() for x in lines}
            known = [x for x in before if not (x.strip() and x in bare and x.strip() not in here)]
            spot = _place(lines, known, after, cursor) if any(x.strip() for x in known) else None
            if spot is None and known != before:
                spot = _place(lines, before, after, cursor)
            if spot is None:
                missing = next((x for x in before if x.strip() and x.strip() not in here), None)
                raise PatchError(f"{path}, change {n}: " + (
                    f"this line is not in the current file: {missing.strip()!r}" if missing else
                    "its unchanged and removed lines are in the file, but not together, or in more than one place: copy more lines around it"))
            i, size, new = spot
            lines[i:i + size] = new
            cursor = i + len(new)
        result[path] = "\n".join(lines) + "\n"
    if result == source:
        raise PatchError("The patch leaves every file as it was")
    if len(result) > 32 or sum(len(s.encode()) for s in result.values()) > 64_000:
        raise PatchError("The package has grown too large")
    for path, text in result.items():
        try:
            compile(text, path, "exec", dont_inherit=True)
        except (SyntaxError, ValueError) as e:
            raise PatchError(f"{path} would not parse after the patch: line {getattr(e, 'lineno', '?')}: {getattr(e, 'msg', e)}") from None
    return result
