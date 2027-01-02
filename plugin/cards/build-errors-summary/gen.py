"""build-errors-summary: the compiler and type-checker errors of a saved build log, grouped by file and error code. Read:
gcc, clang, javac and mypy 'file:line[:col]: error: message' (the code is a trailing [bracket] of the message, if any);
go build 'file.go:line:col: message' (no code); tsc 'file(line,col): error TS1234: message'; rustc 'error[E0308]: message'
with its '--> file:line:col' line a few lines below (no file when none follows). Warnings and rustc's summary lines are
not errors. ANSI colour codes are removed first. Each group: its count, the log line of its first error and its message."""
import re

from cardkit import emit, fail, read_input, utf8_text

ROWS = 300  # group rows the facts keep (the rest are counted in omitted)
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
# a file name holds no quote: a line of Python source that quotes a compiler error ("x.c:3: error: ...") is no error
GCC = re.compile(r"^([^\"'`]+?):(\d+)(?::\d+)?: (?:fatal )?error: (.+)$")
GO = re.compile(r"^([^\s\"'`]+\.go):(\d+)(?::\d+)?: (.+)$")
TSC = re.compile(r"^([^\"'`]+?)\((\d+),(\d+)\): error (TS\d+): (.+)$")
RUST = re.compile(r"^error(?:\[(E\d{4})\])?: (.+)$")
RUST_AT = re.compile(r"^\s*--> (.+?):\d+:\d+\s*$")
RUST_SUMMARY = re.compile(r"^(aborting due to|could not compile)")
CODE = re.compile(r"\s*\[([^\[\]]+)\]$")


def errors_of(lines):
    """(line number, file, code, message) for each error line of the log, in log order."""
    out = []
    for i, raw in enumerate(lines):
        line = ANSI.sub("", raw)
        m = GCC.match(line)
        if m:
            msg = m.group(3).strip()
            code = CODE.search(msg)
            out.append((i + 1, m.group(1), code.group(1) if code else "", CODE.sub("", msg).strip()))
            continue
        m = TSC.match(line)
        if m:
            out.append((i + 1, m.group(1), m.group(4), m.group(5).strip()))
            continue
        m = RUST.match(line)
        if m and not RUST_SUMMARY.match(m.group(2)):
            where = next((RUST_AT.match(ANSI.sub("", x)).group(1) for x in lines[i + 1:i + 6]
                          if RUST_AT.match(ANSI.sub("", x))), "")
            out.append((i + 1, where, m.group(1) or "", m.group(2).strip()))
            continue
        m = GO.match(line)
        if m:
            out.append((i + 1, m.group(1), "", m.group(3).strip()))
    return out


inp = read_input()["inputs"]
path = inp["path"]
text = utf8_text(path)
if text is None:
    fail(f"{path} isn't UTF-8 text")
found = errors_of(text.replace("\r\n", "\n").split("\n"))
groups = {}
for ln, name, code, msg in found:
    g = groups.setdefault((name, code), {"count": 0, "first_line": ln, "message": msg[:300]})
    g["count"] += 1
rows = [{"file": f, "code": c, "count": g["count"], "first_line": g["first_line"], "message": g["message"]}
        for (f, c), g in sorted(groups.items())]
emit({"path": path, "errors": len(found), "files": len({r["file"] for r in rows}), "groups": rows[:ROWS],
      "omitted": max(0, len(rows) - ROWS)})
