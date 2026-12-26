"""Check source rows, scopes and coverage independently of the code-slice generator."""
import ast
import bisect
import re
import signal

from cardkit import defs, fail, read_input, source
from outlinekit import SLICE_LANG, UNKNOWN_SCOPE_LABEL, ScopeUnknown, slice_tokens, unknown_scope

# Confined calls run in their own process. Bound total search and parsing CPU even on expensive regular expressions.
signal.signal(signal.SIGPROF, lambda *_: fail("the search took too long. Try a simpler pattern or a line range."))
signal.setitimer(signal.ITIMER_PROF, 4)

inp = read_input()
args = inp["inputs"]
path, out = args["path"], inp["facts"]
if not isinstance(out, str):
    fail("the output isn't the numbered text")
lines = source(path).split("\n")
if lines and lines[-1] == "":
    lines.pop()
lines = [ln.removesuffix("\r") for ln in lines]
n = len(lines)
hit_limit, line_limit = args.get("max_hits", 20), args.get("max_lines", 100)


def compiled(p):
    try:
        return re.compile(p)
    except (re.error, OverflowError):
        return re.compile(re.escape(p))


def expected():
    """Sweep coverage boundaries rather than trusting the reported slice sizes or footer."""
    edges = {}

    def cover(lo, hi):
        edges[lo] = edges.get(lo, 0) + 1
        edges[hi + 1] = edges.get(hi + 1, 0) - 1

    for span in args.get("ranges", []):
        lo, hi = span["start"], min(n, span["end"])
        if not 1 <= lo <= hi:
            fail("the given range is empty or starts outside the source")
        cover(lo, hi)
    patterns = [compiled(p) for p in args.get("patterns", [])]
    missing = set(patterns)
    count, stars = 0, set()
    if patterns:
        for i, text in enumerate(lines, 1):
            hit = False
            for pat in patterns:
                if (not hit or pat in missing) and pat.search(text):
                    hit = True
                    missing.discard(pat)
            if hit:
                count += 1
                if count <= hit_limit:
                    stars.add(i)
                    cover(max(1, i - args.get("before", 2)), min(n, i + args.get("after", 2)))
    if missing or not edges:
        fail("a requested pattern was absent or there were no requested lines")
    depth = size = slices = 0
    shown = []
    for i in sorted(edges):
        if not depth:
            start = i
        depth += edges[i]
        if not depth:
            slices += 1
            if size < line_limit:
                shown.append((start, min(i - 1, start + line_limit - size - 1)))
            size += i - start
    footers = []
    if count > hit_limit:
        footers.append(f"... {count - hit_limit} more matching line(s) not shown (max_hits {hit_limit})")
    if size > line_limit:
        footers.append(f"... cut at max_lines {line_limit}: {size - line_limit} line(s) not shown")
    return slices, shown, count, stars, footers


def python_scopes(numbers):
    """Assign the innermost parsed definition to each relevant line. A broken file has lexical headers only."""
    if not path.endswith((".py", ".pyi")):
        return None
    try:
        parsed = ast.parse("\n".join(lines).removeprefix("\ufeff").replace("\r", " "))
        definitions = defs(parsed)
    except (SyntaxError, ValueError, RecursionError):
        return None
    labels = dict.fromkeys(numbers, "at top level")
    for name, node, _ in definitions:
        start = node.decorator_list[0].lineno if node.decorator_list else node.lineno
        end = node.end_lineno
        kind = {ast.FunctionDef: "def", ast.AsyncFunctionDef: "async def", ast.ClassDef: "class"}[type(node)]
        for i in numbers[bisect.bisect_left(numbers, start):bisect.bisect_right(numbers, end)]:
            labels[i] = f"in {kind} {name} (lines {start}-{end})"
    return labels


def brace_scopes(numbers, lang):
    """Pair closing braces backwards, independently of the generator's forward definition stack."""
    relevant = [(i, code, label, expression)
                for i, (code, label, expression) in enumerate(slice_tokens(lines, lang, unknown_scope), 1)
                if label or "{" in code or "}" in code or code.endswith(";")]
    labels, closes, boundary = {}, [], None
    for start, code, label, expression in reversed(relevant):
        if code.endswith(";"):
            boundary = start
        for char in reversed(code):
            if char == "}":
                closes.append(start)
            elif char == "{":
                boundary = closes.pop() if closes else 0
        if label:
            end = start if expression or boundary is None else boundary
            if not end:
                unknown_scope("unterminated definition body")
            for i in numbers[bisect.bisect_left(numbers, start):bisect.bisect_right(numbers, end)]:
                # Nested declarations have already claimed their own lines.
                labels.setdefault(i, f"{label} (lines {start}-{end})")
            boundary = None
    return {i: labels.get(i, "at top level") for i in numbers}


def markdown_scopes(numbers):
    """Track the nearest open heading at each displayed line, resolving its end on the next peer or ancestor."""
    pending, answer, fenced = {}, dict.fromkeys(numbers, "at top level"), ""

    def finish(depth, end):
        start, title, covered = pending.pop(depth)
        for k in covered:
            answer[k] = f"under heading {title!r} (lines {start}-{end})"

    for i, line in enumerate(lines, 1):
        s = line.lstrip(" ")
        if len(line) - len(s) <= 3:
            if fenced:
                if s.startswith(fenced) and not s.rstrip().strip(fenced[0]):
                    fenced = ""
            elif s.startswith(("```", "~~~")):
                info = s.lstrip(s[0])
                if s[0] == "~" or "`" not in info:
                    fenced = s[:len(s) - len(info)]
            elif s.startswith("#"):
                rest = s.lstrip("#")
                depth = len(s) - len(rest)
                if depth <= 6 and (not rest or rest.startswith((" ", "\t"))):
                    for d in list(pending):
                        if d >= depth:
                            finish(d, i - 1)
                    title = re.sub(r"[ \t]#+$", "", rest.rstrip()).strip()
                    pending[depth] = (i, title, [])
        if i in answer and pending:
            pending[max(pending)][2].append(i)
    for d in list(pending):
        finish(d, n)
    return answer


rows = out.rstrip("\n").split("\n")
head = re.fullmatch(r"code-slice (.+): (\d{1,9}) slice\(s\) of (\d{1,9}) lines, (\d{1,9}) matching line\(s\)", rows[0])
if not head or head[1] != path or int(head[3]) != n:
    fail("the head line does not name the source and its length")
spans, stars, footers, labels = [], set(), [], {}
section = None
for row in rows[1:]:
    if row.startswith("... "):
        footers.append(row)
        continue
    if not row:
        continue
    if footers:
        fail("a source row follows a footer")
    h = re.fullmatch(r"(?:== \[(\d{1,3})\]|--) lines (\d{1,9})-(\d{1,9}) \| (.+)", row)
    if h:
        first, last = int(h[2]), int(h[3])
        if not 1 <= first <= last <= n or last - first >= line_limit or (section and cursor <= stop):
            fail("an invalid or incomplete source section")
        if h[1]:
            if int(h[1]) != len(spans) + 1:
                fail("slices are not in order")
            spans.append((first, last))
        elif not spans or first != spans[-1][1] + 1:
            fail("a section does not continue its slice")
        else:
            spans[-1] = (spans[-1][0], last)
        section, cursor, stop, anchored = h[4], first, last, False
        continue
    item = re.fullmatch(r" *(\d{1,9})([ *]) (.*)", row)
    if not item or not section or int(item[1]) != cursor or cursor > stop:
        fail("a missing, extra or out-of-order source row")
    if item[3] != lines[cursor - 1]:
        fail(f"line {cursor} prints {item[3][:100]!r}, which differs from the file")
    if item[2] == "*":
        stars.add(cursor)
    if item[3].strip() or item[2] == "*" or (cursor == stop and not anchored):
        labels[cursor] = section
        anchored = True
    cursor += 1
if not section or cursor <= stop:
    fail("a source section is missing or incomplete")

lang = SLICE_LANG.get(path.rsplit(".", 1)[-1].lower())
if lang:
    try:
        scopes = brace_scopes(sorted(labels), lang)
    except ScopeUnknown as e:
        if args.get("patterns"):
            fail(str(e))
        scopes = dict.fromkeys(labels, UNKNOWN_SCOPE_LABEL)  # the generator's range-only fallback
else:
    scopes = markdown_scopes(labels) if path.endswith(".md") else python_scopes(sorted(labels))
for k, label in labels.items():
    if label not in ("at top level", UNKNOWN_SCOPE_LABEL):
        where = re.fullmatch(r"(.+) \(lines (\d{1,9})-(\d{1,9})\)", label)
        if not where or not 1 <= int(where[2]) <= k <= int(where[3]) <= n:
            fail(f"a section's heading doesn't hold its line {k}")
        if scopes is None:
            declaration = lines[int(where[2]) - 1]
            if not where[1].startswith("in ") or where[1].split()[-1] not in declaration:
                fail(f"the declaration above line {k} is not in the source")
    if scopes is not None and label != scopes[k]:
        fail(f"wrong enclosing definition or heading for line {k}")

slices, shown, total, hits, expected_footers = expected()
visible = {k for a, z in shown for k in range(a, z + 1)}
if stars != hits & visible:
    fail("the starred rows do not match the selected hits, the rest are missing or extra")
if int(head[2]) != slices or int(head[4]) != total or shown != spans or footers != expected_footers:
    fail("the slice boundaries, counts or cut notices differ from the request")
