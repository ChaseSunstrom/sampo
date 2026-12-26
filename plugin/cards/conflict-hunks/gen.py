"""conflict-hunks: every merge-conflict hunk of the scanned files, numbered, with both sides' labels and line spans."""
import glob
import hashlib
import os

from cardkit import emit, fail, read_input

OURS, BASE, MID, THEIRS = "<", "|", "=", ">"


def marker(line):
    """(kind, label) for a marker at column 0 (seven of one character, then a space or the end; ======= alone), else None."""
    if line.rstrip() == MID * 7:
        return "mid", ""
    for kind, ch in (("ours", OURS), ("base", BASE), ("theirs", THEIRS)):
        if line.startswith(ch * 7) and (len(line) == 7 or line[7] in " \t"):
            return kind, line[7:].strip()
    return None


def enclosing(lines, name, h):
    """The nearest Python def or class above the hunk whose indent is less than the hunk's first code line's."""
    if not name.endswith(".py"):
        return None
    body = [x for x in lines[h["start"]:h["end"] - 1] if x.strip() and marker(x) is None]
    ref = body[0] if body else next((x for x in lines[h["end"]:] if x.strip()), None)
    if ref is None:
        return None
    depth = len(ref) - len(ref.lstrip())
    for j in range(h["start"] - 1, 0, -1):
        s = lines[j - 1]
        stripped = s.lstrip()
        for kw in ("def ", "class ", "async def "):
            if stripped.startswith(kw) and len(s) - len(stripped) < depth:
                return stripped[len(kw):].split("(")[0].split(":")[0].split("[")[0].strip()
    return None


def scan(name, text):
    """(hunks, unpaired) of one file: a state machine over its column-0 markers."""
    lines = [x.rstrip("\r") for x in text.split("\n")]
    hunks, unpaired, st, cur = [], [], None, {}

    def drop(line_no, mk):
        unpaired.append({"file": name, "line": line_no, "marker": mk})

    def abandon():
        """The open hunk never closed: each of its markers is unpaired."""
        drop(cur["start"], "<<<<<<<")
        if cur["base"]:
            drop(cur["base"], "|||||||")
        if cur["mid"]:
            drop(cur["mid"], "=======")

    for i, line in enumerate(lines, 1):
        m = marker(line)
        if m is None:
            continue
        kind, label = m
        if kind == "ours":
            if st is not None:
                abandon()
            st, cur = "ours", {"start": i, "ours_label": label, "base": None, "base_label": None, "mid": None}
        elif kind == "base":
            if st == "ours":
                st, cur["base"], cur["base_label"] = "base", i, label
            else:
                drop(i, "|||||||")
        elif kind == "mid":
            if st in ("ours", "base"):
                st, cur["mid"] = "theirs", i
            else:
                drop(i, "=======")
        elif st == "theirs":
            cur.update(end=i, theirs_label=label)
            hunks.append(cur)
            st = None
        else:
            drop(i, ">>>>>>>")
            if st is not None:
                abandon()
                st = None
    if st is not None:
        abandon()
    out = []
    for file_n, h in enumerate(hunks, 1):
        stop = h["base"] or h["mid"]
        out.append({"file": name, "start": h["start"], "end": h["end"], "mid": h["mid"],
                    "ours": {"label": h["ours_label"], "from": h["start"] + 1, "to": stop - 1},
                    "base": ({"label": h["base_label"], "from": h["base"] + 1, "to": h["mid"] - 1}
                             if h["base"] else None),
                    "theirs": {"label": h["theirs_label"], "from": h["mid"] + 1, "to": h["end"] - 1},
                    "def": enclosing(lines, name, h), "file_n": file_n})
    return out, unpaired


inp = read_input()["inputs"]
pattern = inp.get("path") or "**/*"
names = sorted(p for p in glob.glob(pattern, recursive=True, include_hidden=True)
               if os.path.isfile(p) and ".git" not in p.split(os.sep))
if not names:
    fail(f"no file in the worktree matches {pattern!r}")
hunks, unpaired, scanned, versions = [], [], 0, {}
for name in names:
    try:
        with open(name, encoding="utf-8", newline="") as f:
            text = f.read()
    except (UnicodeDecodeError, OSError):
        continue  # binary or unreadable: no text markers to count
    scanned += 1
    h, u = scan(name, text)
    if h:
        versions[name] = hashlib.sha256(os.fsencode(os.path.normpath(name)) + b"\0" + text.encode("utf-8")).hexdigest()
    hunks += h
    unpaired += u
for n, h in enumerate(hunks, 1):
    h["n"] = n
emit({"pattern": pattern, "scanned": scanned, "hunks": hunks, "unpaired": unpaired, "versions": versions})
