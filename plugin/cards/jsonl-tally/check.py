"""jsonl-tally's checker: the card's facts against the file itself. The rows, the bad lines, the matching rows and the table
or the printed rows are recounted from the source lines here, not with gen.py's functions."""
import json

from cardkit import fail, read_input, source

MAX_GROUPS, MAX_ROWS, MAX_CELL, BAD_SHOWN = 50, 60, 500, 10

inp = read_input()
facts, args = inp["facts"], inp["inputs"]
if not isinstance(facts, dict):
    fail("the output isn't a JSON object of facts")
path = args["path"]


def reject_constant(token):
    raise ValueError(f"{token} is not a JSON number")


decoder = json.JSONDecoder(parse_constant=reject_constant)
text = source(path)
bad = []
if path.endswith(".jsonl"):
    parsed = []
    for n, line in enumerate(text.split("\n"), 1):
        if not line.strip():
            continue
        try:
            parsed.append(decoder.decode(line))
        except ValueError:
            bad.append(n)
else:
    try:
        doc = decoder.decode(text)
    except ValueError as exc:
        fail(f"{path} isn't valid JSON ({exc})")
    parsed = doc if isinstance(doc, list) else [doc]


def value_at(row, dotted):
    cur = row
    for part in dotted.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            return ("missing",)
    return ("value", cur)


def as_text(v):
    return v if isinstance(v, str) else json.dumps(v, sort_keys=True, ensure_ascii=False)


def preview(value):
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    for width in (240, 120, 60, 30, 15):
        sample = text[:width] + "..." + text[-width:]
        if len(json.dumps(sample)) <= MAX_CELL:
            return sample
    fail("cannot fit a preview in one cell")


# Determine the entire query from the request, including the direction of a capped page.
where, by = args.get("where"), args.get("group_by")
tail, limit = args.get("tail"), args.get("limit")
if by is not None and any(key in args for key in ("fields", "tail", "limit")):
    fail("row options cannot be combined with group_by")
if tail is not None and limit is not None:
    fail("tail and limit select opposite ends of the file")
matching = parsed
if where is not None:
    key, sep, want = where.partition("=")
    if not sep or not key.strip():
        fail("where requires dotted.field=value")
    matching = []
    for row in parsed:
        got = value_at(row, key.strip())
        if got[0] == "value" and as_text(got[1]) == want:
            matching.append(row)
expected = {"path": path, "format": "jsonl" if path.endswith(".jsonl") else "json",
            "where": where, "rows": len(parsed), "matched": len(matching),
            "bad_count": len(bad), "bad_lines": bad[:BAD_SHOWN]}
if by is not None:
    counts = {}
    for row in matching:
        got = value_at(row, by)
        k = "(missing)" if got[0] == "missing" else as_text(got[1])
        counts[k] = counts.get(k, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    table = [{"value": k, "count": c} for k, c in ranked[:MAX_GROUPS]]
    expected.update(mode="tally", by=by, groups=len(counts), table=table,
                    other=len(matching) - sum(entry["count"] for entry in table))
else:
    if tail is None:
        picked = matching[:limit or 20]
        shown = picked[:MAX_ROWS]
    else:
        picked = matching[-tail:]
        shown = picked[-MAX_ROWS:]
    names = [n.strip() for n in args["fields"].split(",")] if "fields" in args else None
    if names and any("" in name.split(".") for name in names):
        fail("empty field in projection")
    want_rows = []
    for row in shown:
        value = row
        if names:
            value = {}
            for name in names:
                got = value_at(row, name)
                value[name] = "(missing)" if got[0] == "missing" else got[1]
        want_rows.append(value)
    expected["from"] = "tail" if tail is not None else "start"
    expected.update(mode="rows", shown=len(shown), truncated=len(shown) < len(picked), rows_out=want_rows)

# Apply the display limit after computing complete counts and selecting rows.
clipped = 0
if by is not None:
    for entry in table:
        if len(json.dumps(entry["value"])) > MAX_CELL:
            entry["value"] = preview(entry["value"])
            clipped += 1
else:
    for i, row in enumerate(want_rows):
        if len(json.dumps(row)) > MAX_CELL:
            want_rows[i] = preview(row)
            clipped += 1
if clipped:
    expected["clipped"] = clipped

# Plain Python equality would accept true in place of 1, including in nested cells.
for key, value in expected.items():
    wanted = json.dumps(value, sort_keys=True)
    if key not in facts or json.dumps(facts[key], sort_keys=True) != wanted:
        fail(f"incorrect {key} for {path}, expected {wanted[:120]}")
if facts.keys() != expected.keys():
    fail("unexpected output fields for this query")
