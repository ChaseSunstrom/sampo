"""def-body's checker: each match is at its real lines. Its body is exactly those lines (capped), the name's last part
appears inside its span, a Python block ends before the next line indented no deeper than its header, and a brace
block ends on a line that closes it or a declaration ends on its ';'."""
import re

from cardkit import fail, indent_of, read_input, source

inp = read_input()
facts, path, name, cap = inp["facts"], inp["inputs"]["path"], inp["inputs"]["name"], inp["inputs"].get("cap", 200)
MAX_CHARS = 400  # T-13943: the characters kept of one body line (gen.py's MAX_CHARS)
if not isinstance(facts, dict) or not isinstance(facts.get("matches"), list) or facts.get("path") != path:
    fail(f"the definition isn't an object for {path} with a matches list")
text = source(path).replace("\r\n", "\n").replace("\r", "\n")  # the same line ending gen.py reads with
lines = text.split("\n")  # the lines gen.py counts: \n alone, not U+2028 or \f
if lines and lines[-1] == "":
    lines.pop()
py = path.endswith((".py", ".pyi"))
if facts.get("ambiguous") != (len(facts["matches"]) > 1) or facts.get("count", len(facts["matches"])) < len(facts["matches"]):
    fail(f"the match count says {facts.get('count')} with ambiguous {facts.get('ambiguous')}, but {len(facts['matches'])} "
         "matches are listed")
for m in facts["matches"]:
    line, end, body = m.get("line"), m.get("end_line"), m.get("body")
    if not (isinstance(line, int) and isinstance(end, int) and 1 <= line <= end <= len(lines)):
        fail(f"{m.get('name')!r} is said to span lines {line}-{end}; {path} has {len(lines)} lines")
    span = lines[line - 1:end]
    kept = [x[:MAX_CHARS] for x in span[:cap]]  # T-13943: the same character cap as gen.py
    if m.get("lines") != end - line + 1 or m.get("truncated") != (len(span) > cap or kept != span[:cap]):
        fail(f"{m.get('name')!r} at line {line} says {m.get('lines')} lines, truncated {m.get('truncated')}; the span "
             f"holds {len(span)}")
    if body != "\n".join(kept):
        fail(f"{m.get('name')!r} body isn't lines {line}-{line + min(len(span), cap) - 1} of {path}")
    last = m.get("name", "").split(".")[-1]
    if not re.search(r"(?<![\w])" + re.escape(last) + r"(?![\w])", "\n".join(span)):
        fail(f"{m.get('name')!r} is said to span lines {line}-{end}, where its name doesn't appear")
    if py and m.get("kind") != "const":
        head = next((x for x in span if not x.lstrip().startswith("@")), span[0])
        after = next((x for x in lines[end:] if x.strip() and not x.strip().startswith("#")), None)
        if after is not None and len(indent_of(after)) > len(indent_of(head)):
            fail(f"{m.get('name')!r} ends at line {end}, but line {end + 1} is still in its block: {after.strip()[:80]!r}")
    elif not py and len(span) > 1 and end < len(lines) and not ("}" in span[-1] or ";" in span[-1]):
        fail(f"{m.get('name')!r} ends at line {end} with {span[-1].strip()[:80]!r}, which doesn't close a block")
