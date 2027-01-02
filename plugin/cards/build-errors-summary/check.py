"""build-errors-summary's checker: the log is read again from the snapshot, every error line is found again with the same
patterns, and the facts must match: the error total, the file count, and each group's count, first line and message."""
import re

from cardkit import fail, read_input, utf8_text

ROWS = 300
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
GCC = re.compile(r"^([^\"'`]+?):(\d+)(?::\d+)?: (?:fatal )?error: (.+)$")
GO = re.compile(r"^([^\s\"'`]+\.go):(\d+)(?::\d+)?: (.+)$")
TSC = re.compile(r"^([^\"'`]+?)\((\d+),(\d+)\): error (TS\d+): (.+)$")
RUST = re.compile(r"^error(?:\[(E\d{4})\])?: (.+)$")
RUST_AT = re.compile(r"^\s*--> (.+?):\d+:\d+\s*$")
RUST_SUMMARY = re.compile(r"^(aborting due to|could not compile)")
CODE = re.compile(r"\s*\[([^\[\]]+)\]$")


def errors_of(lines):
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


inp = read_input()
facts, path = inp["facts"], inp["inputs"]["path"]
if not isinstance(facts, dict) or not isinstance(facts.get("groups"), list):
    fail("the summary isn't an object with a groups list")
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
if facts.get("errors") != len(found) or facts.get("files") != len({r["file"] for r in rows}):
    fail(f"the log holds {len(found)} errors in {len({r['file'] for r in rows})} files; the facts say "
         f"{facts.get('errors')} in {facts.get('files')}")
if facts["groups"] != rows[:ROWS] or facts.get("omitted") != max(0, len(rows) - ROWS):
    fail(f"the groups differ from a fresh count: first fresh {rows[:1]}, facts {facts['groups'][:1]}")
