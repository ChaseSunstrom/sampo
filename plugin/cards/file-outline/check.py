"""Independently enumerate required rows, including the exact point where the output budget runs out."""
import json
from collections import defaultdict, deque
from pathlib import Path

from cardkit import fail, read_input
from outlinekit import LANG_DEF, MAX_LINES, MAX_ROWS, MAX_SOURCE, ROW_BYTES, arrow_expression, outline_code


def markdown(lines):
    """Close enclosing sections on the next heading at their level, tracking the last nonblank line."""
    top = 0
    if lines and lines[0].rstrip() == "---":
        top = next((n for n, s in enumerate(lines[1:], 2) if s.rstrip() == "---"), 0)
    fence, rows, stack, last = "", [], [], 0
    for n, raw in enumerate(lines, 1):
        if n <= top:
            continue
        line = raw.lstrip(" ")
        if len(raw) - len(line) <= 3 and line.startswith(("#", "```", "~~~")):
            rest = line.lstrip(line[0])
            width = len(line) - len(rest)
            if fence:
                if line.startswith(fence) and not rest.strip(" \t"):
                    fence = ""
            elif line[0] != "#":
                if line[0] == "~" or "`" not in rest:
                    fence = line[:width]
            elif width <= 6 and (not rest or rest[0] in " \t"):
                title = rest.rstrip(" \t")
                cut = len(title)
                while cut and title[cut - 1] == "#":
                    cut -= 1
                if cut and title[cut - 1] in " \t":
                    title = title[:cut]
                while stack and stack[-1]["level"] >= width:
                    stack.pop()["end_line"] = last
                if len(rows) <= MAX_ROWS:
                    row = dict(name=title.strip(" \t"), kind="heading", level=width, line=n)
                    rows.append(row)
                    stack.append(row)
        if raw.strip():
            last = n
    for row in stack:
        row["end_line"] = last
    return rows


def object_rows(text):
    """Use the JSON decoder's consumed value offsets, including for keys on the same line."""
    if not isinstance(json.loads(text), dict):
        return
    decoder = json.JSONDecoder()
    pos = text.index("{") + 1
    line = 1
    for _ in range(MAX_ROWS + 1):
        key = pos
        while text[key] in " \t\r\n,":
            key += 1
        if text[key] == "}":
            return
        line += text.count("\n", pos, key)
        name, after = decoder.raw_decode(text, key)
        value = text.index(":", after) + 1
        while text[value] in " \t\r\n":
            value += 1
        _, pos = decoder.raw_decode(text, value)
        end = line + text.count("\n", key, pos)
        yield dict(name=name, kind="key", line=line, end_line=end)
        line = end


def blocks(lines, lang):
    """Share lexical rules only. Walk declarations forward to their own matching closing brace."""
    code, more = outline_code(lines, lang)
    scans = 0
    for i, line in enumerate(code):
        match = LANG_DEF[lang].match(line)
        if not match:
            continue
        if lang == "rs":
            kind = match[1]
            name = " ".join(line[match.end(1):].split("{", 1)[0].split()) if kind == "impl" else match[2]
            if not name:
                continue
        elif lang == "sh":
            kind, name = "function", match[1] or match[2]
        else:
            kind = "class" if match[2] else "function"
            name = match[1] or match[2] or match[3]
        end = i + 1
        expr = arrow_expression(code, i, match) if lang == "js" else None
        if expr:
            # Check the actual delimiter pairs independently of the generator's nesting count.
            j, part = expr
            pairs = {"(": ")", "[": "]", "{": "}"}
            expected = []
            while True:
                scans += len(part) + 1
                if scans > MAX_SOURCE * 8:
                    fail("too many overlapping blocks to check")
                terminated = False
                for char in part:
                    if not expected and char in ";,)]}":
                        terminated = True
                        break
                    if char in pairs:
                        expected.append(pairs[char])
                    elif char in ")]}" and char != expected.pop():
                        fail("mismatched delimiters in arrow expression")
                if not expected and (terminated or j not in more):
                    end = j + 1
                    break
                j += 1
                if j == len(code):
                    fail("unterminated arrow expression")
                part = code[j]
        else:
            depth = 0
            for j in range(i, len(code)):
                if not depth and j > i + 40:
                    break
                scans += len(code[j]) + 1
                if scans > MAX_SOURCE * 8:
                    fail("too many overlapping blocks to check")
                closed = False
                for char in code[j]:
                    if char == "{":
                        depth += 1
                    elif char == "}" and depth:
                        depth -= 1
                        if not depth:
                            closed = True
                            break
                if closed or (not depth and code[j].endswith(";")):
                    end = j + 1
                    break
                if depth:
                    end = len(code)
        yield dict(name=name, kind=kind, line=i + 1, end_line=end)


def inspect(rel):
    raw = Path(rel).read_bytes()
    ext = Path(rel).suffix[1:].lower()
    kind = ext if ext in ("rs", "sh", "js", "json", "md", "py") else "other"
    count = raw.count(b"\n") + int(bool(raw) and raw[-1] != 10)
    return dict(path=rel, kind=kind, lines=count, bytes=len(raw)), raw


def check_symbols(expected, data, facts):
    if expected["bytes"] > MAX_SOURCE or expected["lines"] > MAX_LINES:
        fail("file exceeds the outline bounds")
    text = data.decode("utf-8-sig")
    lines = [s.removesuffix("\r") for s in text.split("\n")[:expected["lines"]]]
    kind = expected["kind"]
    if kind == "md":
        source = markdown(lines)
    elif kind == "json":
        source = object_rows(text)
    else:
        source = blocks(lines, kind)
    rows, used = [], 0
    for row in source:
        used += len(json.dumps(row)) + 2
        if len(rows) >= MAX_ROWS or used > ROW_BYTES:
            expected["truncated"] = True
            break
        rows.append(row)
    expected["symbols"] = rows
    got = facts.get("symbols")
    if not isinstance(got, list) or len(got) > MAX_ROWS:
        fail("expected a bounded symbols list")
    # Repeated JSON keys can start on the same line and end on different lines.
    ends = defaultdict(deque)
    for row in rows:
        ends[row["line"], row["name"]].append(row["end_line"])
    for row in got:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str):
            fail("expected a named symbol")
        name, start, end = row["name"], row.get("line"), row.get("end_line")
        if type(start) is not int or type(end) is not int or not 1 <= start <= end <= expected["lines"]:
            fail(f"{name} has no line span inside the file")
        if remaining := ends.get((start, name)):
            want = remaining.popleft()
            if end != want:
                fail(f"{name} is said to end at line {end}, but ends at line {want}")


inp = read_input()
actual, files, path = inp["facts"], inp["files"], inp["inputs"]["path"]
if not isinstance(actual, dict) or not files or len(files) > MAX_ROWS:
    fail("expected an outline or a bounded listing")
if files != [path]:
    entries = [inspect(rel)[0] for rel in files]
    if len(json.dumps(entries)) > ROW_BYTES:
        fail("listing exceeds the output limit")
    expected = dict(path=path, kind="dir", files=entries, bytes=sum(r["bytes"] for r in entries),
                    lines=sum(r["lines"] for r in entries))
else:
    expected, data = inspect(path)
    if expected["kind"] == "py":
        expected["delegate"] = {"card": "py-outline", "inputs": {"path": path}}
    elif expected["kind"] != "other":
        try:
            check_symbols(expected, data, actual)
        except (ValueError, RecursionError):
            fail("could not verify the source text or JSON")
if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
    fail("the file counts, ordered symbols, spans or listing differ from the request")
