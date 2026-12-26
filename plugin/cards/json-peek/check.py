"""json-peek's checker: every path it reports re-walks in the file to the value it shows, and the structure, the matches
or the value are the file's whole answer cut to the cap, not some other part of it."""
import json

from cardkit import fail, jpath_get, jpath_parse, jpath_text, jscan, jsize, jstructure, jtype, read_input, source

inp = read_input()
facts, path = inp["facts"], inp["inputs"]["path"]
args = inp["inputs"]
cap = args.get("max_chars", 4000)
if not isinstance(facts, dict) or facts.get("path") != path:
    fail(f"the facts don't name {path}")
doc = json.loads(source(path))
at = jpath_parse(args.get("at", ""))
ok, node = jpath_get(doc, at)
if not ok:
    fail(f"{jpath_text(at) or 'the top level'} isn't in {path}")
if facts.get("at") != jpath_text(at):
    fail(f"the facts say they read {facts.get('at')!r}, the inputs say {jpath_text(at)!r}")
find = args.get("find")
expect = "find" if find is not None else "structure" if jtype(node) in ("object", "array") else "value"
if facts.get("mode") != expect:
    fail(f"the facts say mode {facts.get('mode')!r}, the inputs make it {expect!r}")


def rewalk(entry, want_text):
    """One shown entry: its path re-walks to a value of the type, size (or text) it shows."""
    p = entry.get("path") if isinstance(entry, dict) else None
    if not isinstance(p, str):
        fail(f"an entry {str(entry)[:120]} has no path")
    toks = jpath_parse(p)
    if jpath_text(toks) != p:
        fail(f"{p!r} is not how a path is written; it is {jpath_text(toks)!r}")
    ok, v = jpath_get(doc, toks)
    if not ok:
        fail(f"{p} isn't in {path}")
    if entry.get("type") != jtype(v):
        fail(f"{p} is shown as {entry.get('type')}, and in {path} it is a {jtype(v)}")
    if want_text:
        if entry.get("text") != json.dumps(v, ensure_ascii=False)[:200]:
            fail(f"{p} is shown with text {entry.get('text')!r}, and in {path} it is {json.dumps(v)[:200]!r}")
    elif "size" in entry and entry["size"] != jsize(v):
        fail(f"{p} is shown with size {entry['size']}, and in {path} it has {jsize(v)}")


def same_prefix(got, want, what):
    if not isinstance(got, list):
        fail(f"the facts' {what} isn't a list")
    for i, g in enumerate(got):
        w = want[i] if i < len(want) else None
        if w is None or g != w:
            fail(f"{what} entry {i} is {json.dumps(g)[:200]}, but {path} gives {json.dumps(w)[:200]} there")


if expect == "find":
    where = args.get("search_in", "key")
    full = jscan(doc, at, find, where)
    if facts.get("found") != len(full):
        fail(f"{path} has {len(full)} matches for {find!r}; the facts say {facts.get('found')}")
    if facts.get("search_in") != where or facts.get("find") != find:
        fail("the facts don't say the search they ran")
    shown = facts.get("matches")
    same_prefix(shown, full, "matches")
    if facts.get("cut") != len(full) - len(shown):
        fail(f"the facts cut {facts.get('cut')} matches; {len(full) - len(shown)} are left out")
    for m in shown:
        rewalk(m, m.get("match") == "value")
elif expect == "structure":
    depth = args.get("depth", 1)
    if facts.get("depth") != depth:
        fail(f"the facts say depth {facts.get('depth')}, the inputs ask for {depth}")
    full = jstructure(doc, at, depth)
    if facts.get("entries_total") != len(full):
        fail(f"{path} has {len(full)} entries to depth {depth}; the facts say {facts.get('entries_total')}")
    shown = facts.get("entries")
    same_prefix(shown, full, "entries")
    if facts.get("cut") != len(full) - len(shown):
        fail(f"the facts cut {facts.get('cut')} entries; {len(full) - len(shown)} are left out")
    for e in shown:
        rewalk(e, False)
else:
    body = json.dumps(node, ensure_ascii=False)
    text = facts.get("text")
    if facts.get("type") != jtype(node) or facts.get("chars") != len(body):
        fail(f"the facts say {facts.get('type')} of {facts.get('chars')} characters; {path} has {jtype(node)} of {len(body)}")
    if not isinstance(text, str) or body[:cap] != text:
        fail(f"the facts' text {str(text)[:120]!r} isn't the start of the value {body[:120]!r}")
    if facts.get("cut") is not (len(body) > cap):
        fail(f"the facts say cut {facts.get('cut')}; a {len(body)}-character value with a {cap}-character cap is cut "
             f"{len(body) > cap}")
