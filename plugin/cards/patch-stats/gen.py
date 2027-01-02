"""patch-stats: what a unified diff file changes, read without applying it: each file with its status, hunks and the lines it
adds and removes, then the totals. Each @@ header's counts say where its hunk ends, so a content line that starts with
--- or +++ is counted as content, not taken for a file header."""
import re

from cardkit import emit, fail, read_input, utf8_text

ROWS = 300  # file rows the facts keep (the rest are counted in omitted)
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def section(file=""):
    return {"file": file, "old": None, "status": "modified", "hunks": 0, "added": 0, "removed": 0, "hunked": False}


def strip(name):
    """A header's path without its tab-separated date and its a/ or b/ prefix; None for /dev/null."""
    name = name.split("\t")[0].strip()
    if name == "/dev/null":
        return None
    return name[2:] if name[:2] in ("a/", "b/") else name


def parse(lines, path):
    files, cur, i = [], None, 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("diff --git "):
            m = re.match(r"diff --git a/(.*) b/(.*)$", ln)
            cur = section(m.group(2) if m else ln[11:])
            cur["old"] = m.group(1) if m else None
            files.append(cur)
        elif ln.startswith("--- ") and i + 1 < len(lines) and lines[i + 1].startswith("+++ "):
            if cur is None or cur["hunked"]:  # a plain diff's file, or a git section's own names after its header
                cur = section()
                files.append(cur)
            old, new = strip(ln[4:]), strip(lines[i + 1][4:])
            if old is None:
                cur["status"] = "added"
            if new is None:
                cur["status"] = "deleted"
            cur["file"] = new or old or cur["file"]
            i += 2
            continue
        elif cur is not None and ln.startswith("new file mode"):
            cur["status"] = "added"
        elif cur is not None and ln.startswith("deleted file mode"):
            cur["status"] = "deleted"
        elif cur is not None and ln.startswith("rename from "):
            cur["status"], cur["old"] = "renamed", ln[12:]
        elif cur is not None and ln.startswith("rename to "):
            cur["file"] = ln[10:]
        elif cur is not None and (ln.startswith("Binary files ") or ln.startswith("GIT binary patch")):
            cur["status"] = "binary"
        elif (m := HUNK.match(ln)):
            if cur is None:  # a hunk with no file header
                cur = section()
                files.append(cur)
            old_left = int(m.group(2)) if m.group(2) is not None else 1
            new_left = int(m.group(4)) if m.group(4) is not None else 1
            cur["hunks"] += 1
            cur["hunked"] = True
            start, i = i + 1, i + 1
            while old_left > 0 or new_left > 0:
                if i >= len(lines):
                    fail(f"{path} line {start}: the hunk {ln[:40]!r} is short of its line counts (the file ends first)")
                body = lines[i]
                if body.startswith("+"):
                    cur["added"] += 1
                    new_left -= 1
                elif body.startswith("-"):
                    cur["removed"] += 1
                    old_left -= 1
                elif not body.startswith("\\"):  # a context line; "\ No newline at end of file" counts nothing
                    old_left -= 1
                    new_left -= 1
                i += 1
            continue
        i += 1
    return files


inp = read_input()["inputs"]
path = inp["patch"]
text = utf8_text(path)
if text is None:
    fail(f"{path} isn't UTF-8 text")
files = parse(text.replace("\r\n", "\n").split("\n"), path)
if not files:
    fail(f"{path} holds no unified diff: no file header and no hunk line")
rows = []
for f in files:
    row = {"file": f["file"] or "(unnamed)", "status": f["status"], "hunks": f["hunks"], "added": f["added"],
           "removed": f["removed"]}
    if f["status"] == "renamed":
        row["from"] = f["old"]
    rows.append(row)
total = {"files": len(files), "hunks": sum(f["hunks"] for f in files), "added": sum(f["added"] for f in files),
         "removed": sum(f["removed"] for f in files)}
emit({"patch": path, "total": total, "files": rows[:ROWS], "omitted": max(0, len(rows) - ROWS)})
