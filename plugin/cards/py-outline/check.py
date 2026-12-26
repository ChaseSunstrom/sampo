"""py-outline's checker, from the file's tokens rather than its ast: every def and class is listed at its real line,
nothing else is, each block ends where it says, and each import sits on its line."""
import io
import json
import tokenize
import unicodedata

from cardkit import fail, read_input, source

inp = read_input()
facts, path, symbol = inp["facts"], inp["inputs"]["path"], inp["inputs"].get("symbol")
ranges_only = inp.get("outline_read") is True
if not isinstance(facts, dict) or (not ranges_only and not all(isinstance(facts.get(k), list) for k in ("symbols", "imports"))):
    fail("the outline isn't an object with symbols and imports lists")
# Python counts physical newlines, never form feeds or Unicode separators in a string.
text = source(path).removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
lines = text.split("\n")
if not lines[-1]:
    lines.pop()
if facts.get("path") != path or facts.get("lines") != len(lines):
    fail(f"the outline says {facts.get('path')!r} has {facts.get('lines')} lines; {path} has {len(lines)}")


def source_positions():
    """Map each (line, qualified name) to its last code line, independent of the AST.
    NEWLINE ends a logical statement. NL inside a continued header or expression does not.
    A peer statement closes any definitions at the same or a deeper indentation level.
    """
    ends, stack, head = {}, [], []
    imports, from_line = [], None
    depth = last = 0
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type in (tokenize.COMMENT, tokenize.NL):
            continue
        if token.type == tokenize.INDENT:
            depth += 1
        elif token.type == tokenize.DEDENT:
            depth -= 1
        elif token.type == tokenize.NEWLINE:
            head, from_line = [], None
        else:
            if not ranges_only:
                # One import keyword per statement, regardless of aliases or continuations.
                # A yield/raise from earlier in the line cannot own a subsequent import.
                if token.string in (";", ":"):
                    from_line = None
                elif token.type == tokenize.NAME and token.string == "from":
                    from_line = token.start[0]
                elif token.type == tokenize.NAME and token.string == "import":
                    imports.append(from_line or token.start[0])
                    from_line = None
            if not head or token.type == tokenize.ENDMARKER:
                while stack and stack[-1][0] >= depth:
                    _, start, name = stack.pop()
                    ends[start, name] = last
            if len(head) < 3:
                head.append(token)
                # def NAME, class NAME or async def NAME, possibly on separate lines.
                words = head[1:] if head[0].string == "async" else head
                if len(words) == 2 and words[0].string in ("def", "class") and token.type == tokenize.NAME:
                    parent = stack[-1][2] + "." if stack else ""
                    name = parent + unicodedata.normalize("NFKC", token.string)
                    stack.append((depth, head[0].start[0], name))
            # An explicit continuation can put the final semicolon on its own physical line.
            last = token.end[0]
    return ends, imports


try:
    ends, import_lines = source_positions()
except (tokenize.TokenError, SyntaxError) as e:
    fail(f"the file doesn't tokenize: {e}")

if ranges_only:
    # Independently reconstruct the whole reply from the token stream. Only a genuinely oversized
    # outline can omit ranges. Comparing JSON also distinguishes true or 1.0 from the line number 1.
    ranges = [[line, end, name] for (line, name), end in sorted(ends.items())]
    expected = {"path": path, "lines": len(lines), "ranges": ranges}
    if len(json.dumps(expected)) > 24_000:  # ASCII JSON, one byte per character
        expected = {**expected, "ranges": [], "truncated": {"omitted": len(ends)}}
    if symbol or json.dumps(facts, sort_keys=True) != json.dumps(expected, sort_keys=True):
        fail("whole-file ranges or omission count disagree with the source")
    raise SystemExit(0)


seen = set()
for s in facts["symbols"]:
    name, line, end = (s.get(k) if isinstance(s, dict) else None for k in ("name", "line", "end_line"))
    if not isinstance(name, str) or not all(isinstance(x, int) and not isinstance(x, bool) for x in (line, end)) \
            or not 1 <= line <= end <= len(lines):
        fail(f"symbol {s!r:.200} has no name or no line range inside the file's {len(lines)} lines")
    key = (line, name)
    if key not in ends:
        fail(f"{name} is said to start at line {line}, which reads {lines[line - 1].strip()[:80]!r}")
    if end != ends[key]:
        fail(f"{name} is said to end at line {end}, but its block ends at line {ends[key]}")
    if key in seen:
        fail(f"the outline repeats {name} at line {line}")
    seen.add(key)

want = set(ends)
reach = len(lines)
if isinstance(facts.get("truncated"), dict):  # T-11374: a cut outline lists every def up to its line, and no more
    reach = facts["truncated"].get("through_line")
    if not isinstance(reach, int) or not 1 <= reach <= len(lines):
        fail(f"the outline's cut at {reach!r} isn't a line of the file")
    want = {(n, w) for n, w in want if n <= reach}
if symbol:
    if not any(w == symbol for _, w in seen):
        fail(f"the outline lacks {symbol} itself")
    want = {(n, w) for n, w in want if w == symbol or w.startswith(symbol + ".")}
for n, w in sorted(want - seen):
    fail(f"the outline lacks {w}, defined at line {n}")
for n, w in sorted(seen - want):
    fail(f"the outline lists {w} at line {n}, where the file defines nothing")
if "omitted_imports" in facts:
    # Whole-list omission happens before any later line cut, so includes imports beyond it.
    count = facts["omitted_imports"]
    if type(count) is not int or count <= 0 or count != len(import_lines) or symbol or facts["imports"]:
        fail("omitted_imports must count every import statement in the file")
else:
    listed = [imp.get("line") if isinstance(imp, dict) else None for imp in facts["imports"]]
    expected = [] if symbol else [n for n in import_lines if n <= reach]
    if any(type(n) is not int for n in listed) or listed != expected:
        fail("the import lines disagree with the source")
