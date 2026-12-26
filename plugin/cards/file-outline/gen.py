"""File sizes, a bounded outline or a pointer to the Python outline card."""
import json
import os

from cardkit import emit, fail, read_input
from outlinekit import MAX_LINES, MAX_ROWS, MAX_SOURCE, ROW_BYTES, brace_outline, json_keys, line_count, md_outline, split_lines

KINDS = {".md": "md", ".rs": "rs", ".sh": "sh", ".js": "js", ".json": "json", ".py": "py"}


def read(rel):
    with open(rel, "rb") as f:
        data = f.read()
    kind = KINDS.get(os.path.splitext(rel)[1].lower(), "other")
    return dict(path=rel, kind=kind, lines=line_count(data), bytes=len(data)), data


def outline(rel, data, kind):
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        fail(f"{rel} isn't UTF-8 text")
    if kind == "json":
        try:
            json.loads(text)
            return json_keys(text)
        except (ValueError, RecursionError) as e:
            fail(f"{rel} isn't valid JSON: {e}")
    lines = split_lines(text)
    return md_outline(lines) if kind == "md" else brace_outline(lines, kind)


inp = read_input()
pat, files = inp["inputs"]["path"], inp["files"]
if not files:
    fail(f"{pat} matches no file here, a folder is listed as {pat.rstrip('/')}/*")
if len(files) != 1 or pat != files[0]:
    if len(files) > MAX_ROWS:
        fail(f"more than {MAX_ROWS} files. Use a narrower pattern")
    entries = [read(rel)[0] for rel in files]
    if len(json.dumps(entries)) > ROW_BYTES:
        fail("listing too large. Use a narrower pattern")
    emit(dict(path=pat, kind="dir", lines=sum(e["lines"] for e in entries),
              bytes=sum(e["bytes"] for e in entries), files=entries))
else:
    facts, data = read(pat)
    kind = facts["kind"]
    if kind == "py":
        facts["delegate"] = {"card": "py-outline", "inputs": {"path": pat}}
    elif kind != "other":
        if len(data) > MAX_SOURCE or facts["lines"] > MAX_LINES:
            fail(f"{pat} exceeds the outline limit of {MAX_SOURCE} bytes or {MAX_LINES} lines. Read ranges instead")
        rows, used = [], 2
        for row in outline(pat, data, kind):
            used += len(json.dumps(row)) + (2 if rows else 0)
            if len(rows) == MAX_ROWS or used > ROW_BYTES:
                facts["truncated"] = True
                break
            rows.append(row)
        facts["symbols"] = rows
    emit(facts)
