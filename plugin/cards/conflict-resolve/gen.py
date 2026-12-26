"""conflict-resolve: resolve the conflict hunks of one file, each named hunk to its own side or replacement text (take sets a
side for the rest), and refuse unpaired markers, a replacement that holds a marker, or a file with no hunk before anything
is written. A marker is a column-0 line; git's diff3 base section (|||||||) is dropped, not offered as a side."""
import re

from cardkit import eol, fail, read_input, save, source

RX = re.compile(r"(<{7}|\|{7}|={7}|>{7})(?=[ \t\r]|$)")
KIND = {"<": "open", "|": "base", "=": "mid", ">": "close"}
SIDES = ("ours", "theirs", "both", "both_reversed")


def marker(line):
    """'open', 'base', 'mid', 'close' for a conflict marker line (its line ending aside), else None."""
    m = RX.match(line.rstrip("\r\n"))
    return KIND[m.group(1)[0]] if m else None


def hunks(lines, path):
    """(start, end, ours, theirs) per conflict hunk: start at its <<<<<<< line, end after its >>>>>>> line. A marker that
    doesn't pair with the one before it is refused, naming its line. A ======= with no hunk open is ordinary text (a
    Markdown underline), as git reads it."""
    out, state, start, ours, theirs = [], None, 0, [], []
    allowed = {None: ("open",), "ours": ("base", "mid"), "base": ("mid",), "theirs": ("close",)}
    for i, ln in enumerate(lines):
        m = marker(ln)
        if state is None and m in ("base", "mid"):
            m = None
        if m and m not in allowed[state]:
            fail(f"{path} line {i + 1}: an unpaired {m} marker (after {state or 'no open hunk'}): nothing written")
        if m == "open":
            state, start, ours, theirs = "ours", i, [], []
        elif m == "base":
            state = "base"
        elif m == "mid":
            state = "theirs"
        elif m == "close":
            out.append((start, i + 1, ours, theirs))
            state = None
        elif state == "ours":
            ours.append(ln)
        elif state == "theirs":
            theirs.append(ln)
    if state:
        fail(f"{path} line {start + 1}: a <<<<<<< marker with no >>>>>>> after it: unpaired markers, nothing written")
    return out


def replacement(text, nl):
    """The lines of a replacement text, in the file's line ending; an empty text is no lines (the hunk is deleted)."""
    if not text:
        return []
    t = text.replace("\r\n", "\n")
    if t.endswith("\n"):
        t = t[:-1]
    lines = t.split("\n")
    if any(marker(x) in ("open", "base", "close") for x in lines):  # a bare ======= is a setext underline, which is text
        fail("a replacement holds a conflict marker line: a resolution must leave none")
    return [x + nl for x in lines]


def body(take, ours, theirs, text, nl):
    if take == "ours":
        return ours
    if take == "theirs":
        return theirs
    if take == "both":
        return ours + theirs
    if take == "both_reversed":
        return theirs + ours
    if take == "replacement":
        return replacement(text, nl)
    fail(f"take {take!r} isn't a side or replacement: nothing written")


inp = read_input()["inputs"]
path, take, named = inp["path"], inp.get("take"), inp.get("hunks") or []
if take is not None and take not in SIDES:
    fail(f"take {take!r} isn't a side (ours, theirs, both, both_reversed): nothing written")
text = source(path)
nl = eol(text)
lines = re.findall(r"[^\n]*\n|[^\n]+", text)  # split on \n only, as git and check.py do: not \x0c, \x85 or
found = hunks(lines, path)
if not found:
    fail(f"{path} has no conflict hunk (no column-0 <<<<<<< marker)")
plan = {}
for h in named:
    n = h["n"]
    if h["take"] not in SIDES + ("replacement",):
        fail(f"hunk {n}: take {h['take']!r} isn't a side or replacement: nothing written")
    if type(n) is not int:  # 2.5 or true would name no hunk, or hunk 1, and be ignored
        fail(f"hunk number {n!r} isn't an integer: nothing written")
    if h["take"] == "replacement" and not isinstance(h.get("text"), str):  # only "" deletes a hunk; null must not
        fail(f"hunk {n}: replacement text must be a string (empty deletes the hunk): nothing written")
    if not 1 <= n <= len(found):
        fail(f"{path} has {len(found)} conflict hunk(s): hunk {n} isn't one")
    if n in plan:
        fail(f"hunk {n} is named twice")
    if (h["take"] == "replacement") != ("text" in h):
        fail("text is for take replacement only, and replacement needs text")
    plan[n] = (h["take"], h.get("text"))
if not plan and not take:
    fail("name take (one side for every hunk) or hunks (one per hunk) to resolve")
out, pos, resolved = [], 0, 0
for k, (start, end, ours, theirs) in enumerate(found, 1):
    choice, t = plan.get(k, (take, None))
    out.extend(lines[pos:start])
    pos = end
    if choice is None:
        out.extend(lines[start:end])
        continue
    resolved += 1
    out.extend(body(choice, ours, theirs, t, nl))
out.extend(lines[pos:])
if not resolved:
    fail(f"no hunk of {path} was resolved: take or hunks must name a side for at least one")
save(path, "".join(out))
