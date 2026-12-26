"""json-peek: a JSON file's shape, one value, or a key or value search, read only and size-capped; the paths it gives re-walk."""
import difflib
import json

from cardkit import emit, fail, jpath_get, jpath_parse, jpath_text, jscan, jstructure, jtype, read_input, source

inp = read_input()["inputs"]
path, find = inp["path"], inp.get("find")
where, depth, cap = inp.get("search_in", "key"), inp.get("depth", 1), inp.get("max_chars", 4000)
try:
    at = jpath_parse(inp.get("at", ""))
except ValueError as e:
    fail(str(e))
text = source(path)
try:
    doc = json.loads(text)
except json.JSONDecodeError as e:
    fail(f"{path} isn't valid JSON: {e.msg} at line {e.lineno}, column {e.colno}")
except RecursionError:
    fail(f"{path} is nested too deep to read")

node, k = doc, 0  # walk as far as the path goes, so a miss can name the nearest keys
while k < len(at):
    ok, nxt = jpath_get(node, at[k:k + 1])
    if not ok:
        break
    node, k = nxt, k + 1
if k < len(at):
    prefix, shown = jpath_text(at[:k]) or "the top level", jpath_text(at)
    msg = f"{shown} isn't in {path}"
    if isinstance(node, dict):
        names = [str(x) for x in node]
        near = difflib.get_close_matches(str(at[k]), names, n=1)
        if near:
            msg += f"; did you mean {jpath_text(at[:k] + near)!r}?"
        elif names:
            msg += f"; {prefix} has the keys {', '.join(names[:12])}" + (", ..." if len(names) > 12 else "")
        else:
            msg += f"; {prefix} is an empty object"
    elif isinstance(node, list):
        msg += f"; {prefix} is a list of {len(node)} entries" + (f", [0] to [{len(node) - 1}]" if node else "")
    else:
        msg += f"; {prefix} is a {jtype(node)}, not a container"
    fail(msg)


def take(items):
    """The items that fit the cap, in order, and how many did not."""
    out, size = [], 0
    for x in items:
        size += len(json.dumps(x, ensure_ascii=False)) + 2
        if size > cap:
            break
        out.append(x)
    return out, len(items) - len(out)


if find is not None:
    matches = jscan(doc, at, find, where)
    shown, cut = take(matches)
    facts = {"path": path, "mode": "find", "at": jpath_text(at), "find": find, "search_in": where,
             "found": len(matches), "matches": shown, "cut": cut}
elif jtype(node) in ("object", "array"):
    entries = jstructure(doc, at, depth)
    shown, cut = take(entries)
    facts = {"path": path, "mode": "structure", "at": jpath_text(at), "depth": depth, "entries": shown,
             "entries_total": len(entries), "cut": cut}
else:
    body = json.dumps(node, ensure_ascii=False)
    facts = {"path": path, "mode": "value", "at": jpath_text(at), "type": jtype(node), "text": body[:cap],
             "chars": len(body), "cut": len(body) > cap}
emit(facts)
