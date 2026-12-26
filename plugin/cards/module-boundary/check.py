"""module-boundary's checker: each range starts on a definition of its name, each needed name is defined outside the
moved lines and used inside them, and each outside use is a line outside the moved lines that holds the name."""
import re

from cardkit import fail, read_input, source

inp = read_input()
facts, inputs = inp["facts"], inp["inputs"]
path = inputs["path"]
names = [p.strip() for p in inputs["names"].split(",") if p.strip()]
if not isinstance(facts, dict) or not all(isinstance(facts.get(k), list)
                                          for k in ("definitions", "needs", "used_outside")):
    fail("the boundary isn't an object with definitions, needs and used_outside lists")
text = source(path)
lines = text.splitlines()
if facts.get("path") != path or facts.get("lines") != len(lines):
    fail(f"the boundary says {facts.get('path')!r} has {facts.get('lines')} lines; {path} has {len(lines)}")


def word(s, w):
    return re.search(rf"(?<![A-Za-z0-9_$]){re.escape(w)}(?![A-Za-z0-9_$])", s) is not None


def defines(block, w):
    e = re.escape(w)
    pats = [rf"\b(def|class|function|const|let|var)\s+(\*\s*)?{e}(?![A-Za-z0-9_$])",
            rf"^\s*{e}\s*(:|=)",
            rf",\s*{e}\s*=",
            rf"^\s*[(\[]?\s*{e}\s*,[^=\n]*=",
            rf"=\s*{e}\s*=(?!=)",  # X = Y = 1
            rf"\bimport\b[^;]*(?<![A-Za-z0-9_$]){e}(?![A-Za-z0-9_$])"]
    return any(re.search(p, block, re.M) for p in pats)


def is_line(x):
    return isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= len(lines)


spans, found = [], set()
for d in facts["definitions"]:
    if not isinstance(d, dict) or d.get("name") not in names or not is_line(d.get("line")) \
            or not is_line(d.get("end_line")) or d["end_line"] < d["line"]:
        fail(f"definition {d!r:.160} isn't one of the names, with a line range inside the file")
    name, start, end = d["name"], d["line"], d["end_line"]
    first = lines[start - 1]
    if not (defines(first, name) or first.lstrip().startswith(("@", "export", "async"))):
        fail(f"{name} is said to start at line {start}, which reads {first.strip()[:80]!r}")
    if not defines("\n".join(lines[start - 1:end]), name):
        fail(f"{name} is said to span lines {start}-{end}, which never define it")
    spans.append((start, end))
    found.add(name)
for n in names:
    if n not in found:
        fail(f"the boundary lacks a definition of {n}")


def inside(line):
    return any(s <= line <= e for s, e in spans)


moved_text = "\n".join("\n".join(lines[s - 1:e]) for s, e in spans)
rest_text = "\n".join(ln for i, ln in enumerate(lines, 1) if not inside(i))
for x in facts["needs"]:
    if not isinstance(x, dict) or not isinstance(x.get("name"), str) or x["name"] in names \
            or not is_line(x.get("defined_at")) or not is_line(x.get("defined_end")) \
            or x["defined_end"] < x["defined_at"]:
        fail(f"need {x!r:.160} isn't a name outside the list, with a line range in the file")
    n, at = x["name"], x["defined_at"]
    if not word(moved_text, n):
        fail(f"{n} is said to be needed by the moved lines, which never mention it")
    if not word("\n".join(lines[at - 1:x["defined_end"]]), n):  # the whole defining statement, however long
        fail(f"{n} is said to be defined at line {at}, which doesn't mention it")
    if not defines(rest_text, n):
        fail(f"{n} is said to be needed from outside, but the rest of the file never defines it")
for u in facts["used_outside"]:
    if not isinstance(u, dict) or u.get("name") not in names or not is_line(u.get("line")):
        fail(f"use {u!r:.160} isn't one of the names, at a line in the file")
    n, at = u["name"], u["line"]
    if inside(at):
        fail(f"{n} is said to be used at line {at}, inside the moved lines")
    if not word(lines[at - 1], n):
        fail(f"{n} is said to be used at line {at}, which reads {lines[at - 1].strip()[:80]!r}")
