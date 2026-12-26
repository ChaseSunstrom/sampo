"""jsonl-tally: read a .json or .jsonl state file in one call. group_by counts the rows by a dotted field (a count table);
otherwise tail prints the last N rows and limit the first N (20 by default), and fields projects each printed row to the
dotted fields asked. where=dotted.field=value keeps the rows whose field equals the value. A bad JSON line is counted
and skipped; a missing field reads (missing); the output is capped."""
import json

from cardkit import emit, fail, read_input, source

MISSING = object()  # a field the row doesn't hold (JSON null is None, a real value)
MISSING_TEXT = "(missing)"
MAX_GROUPS = 50  # table rows printed
MAX_ROWS = 60  # rows printed
MAX_CELL = 500  # ASCII JSON bytes per printed row or label, including escapes
BAD_SHOWN = 10  # bad line numbers listed
DEFAULT_LIMIT = 20

inp = read_input()["inputs"]
path = inp["path"]
group_by, where, fields = inp.get("group_by"), inp.get("where"), inp.get("fields")
tail, limit = inp.get("tail"), inp.get("limit")

if group_by is not None and (tail is not None or limit is not None or fields is not None):
    fail("group_by counts rows and tail, fields or limit print them: choose one")
if tail is not None and limit is not None:
    fail("tail takes the last N rows and limit the first N: choose one")
if where is not None and (not where.partition("=")[1] or not where.partition("=")[0].strip()):
    fail(f"where is dotted.field=value, e.g. status=ok (got {where!r})")
names = None
if fields is not None:
    names = [n.strip() for n in fields.split(",")]
    if any(not n or any(not part for part in n.split(".")) for n in names):
        fail(f"fields {fields!r} has an empty name: give comma-separated dotted fields, e.g. id,user.name")

fmt = "jsonl" if path.endswith(".jsonl") else "json"


def reject_constant(token):
    raise ValueError(f"{token} is not a JSON number")


decoder = json.JSONDecoder(parse_constant=reject_constant)
text = source(path)
rows, bad = [], []
if fmt == "jsonl":
    for n, line in enumerate(text.split("\n"), 1):
        if line.strip():
            try:
                rows.append(decoder.decode(line))
            except ValueError:
                bad.append(n)
else:
    try:
        doc = decoder.decode(text)
    except ValueError as e:
        fail(f"{path} isn't valid JSON ({e}): a .json file is one document; JSON lines go in a .jsonl file")
    rows = doc if isinstance(doc, list) else [doc]


def get(row, dotted):
    node = row
    for part in dotted.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, list) and part.isdigit() and int(part) < len(node):
            node = node[int(part)]
        else:
            return MISSING
    return node


def text_of(v):
    return v if isinstance(v, str) else json.dumps(v, sort_keys=True, ensure_ascii=False)


def keep(row):
    if where is None:
        return True
    key, _, val = where.partition("=")
    v = get(row, key.strip())
    return v is not MISSING and text_of(v) == val


def cell(row):
    value = row
    if names is not None:
        value = {n: (MISSING_TEXT if get(row, n) is MISSING else get(row, n)) for n in names}
    return value


def display(value):
    # emit escapes Unicode. Bound that representation, keeping both ends of long IDs.
    if len(json.dumps(value)) <= MAX_CELL:
        return value, 0
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    width = 240
    while True:
        sample = text[:width] + "..." + text[-width:]
        if len(json.dumps(sample)) <= MAX_CELL:
            return sample, 1
        width //= 2  # even 15 code points per end at 12 bytes per code point fit


matched = [r for r in rows if keep(r)]
facts = {"path": path, "format": fmt, "where": where, "rows": len(rows), "matched": len(matched),
         "bad_count": len(bad), "bad_lines": bad[:BAD_SHOWN]}
clipped = 0
if group_by is not None:
    counts = {}
    for r in matched:
        v = get(r, group_by)
        k = MISSING_TEXT if v is MISSING else text_of(v)
        counts[k] = counts.get(k, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    table = []
    for label, count in ranked[:MAX_GROUPS]:
        preview, shortened = display(label)
        clipped += shortened
        table.append({"value": preview, "count": count})
    facts.update(mode="tally", by=group_by, groups=len(counts), table=table,
                 other=sum(c for _, c in ranked[MAX_GROUPS:]))
else:
    start = "tail" if tail is not None else "start"
    picked = matched[-tail:] if tail is not None else matched[:limit or DEFAULT_LIMIT]
    shown = picked[-MAX_ROWS:] if start == "tail" else picked[:MAX_ROWS]
    output = []
    for row in shown:
        preview, shortened = display(cell(row))
        clipped += shortened
        output.append(preview)
    facts.update(mode="rows", **{"from": start}, shown=len(shown), truncated=len(shown) < len(picked),
                 rows_out=output)
if clipped:
    facts["clipped"] = clipped
emit(facts)
