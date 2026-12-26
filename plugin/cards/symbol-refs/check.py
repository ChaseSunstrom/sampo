"""Independently recount literal hits and reconstruct the exact expected rows from the checker's snapshot."""
import json
import re
from collections import Counter

from cardkit import fail, read_input, utf8_text
from site_rules import EMPTY, GROUPS, declaration, enclosing, group_of_path, limit

inp = read_input()
args, facts = inp["inputs"], inp["facts"]
mode = args.get("mode", "refs")
cap = args.get("cap", 30)
if not isinstance(facts, dict) or not isinstance(facts.get("terms"), dict):
    fail("expected an object with term counts")

patterns = {}
for name in args["terms"]:
    literal = re.escape(name)
    patterns[name] = re.compile(rf"(?<!\w){literal}(?!\w)" if args.get("whole_word", True) else literal)
counts, listed = Counter(), Counter()
blocks = {}
skipped = [] if inp["files"] else [EMPTY]

for path in sorted(set(inp["files"])):
    source = utf8_text(path)
    if source is None:
        skipped.append(f"{path}: not UTF-8 text")
        continue
    matches = [(t, rx) for t, rx in patterns.items() if t in source]
    if not matches:
        continue
    kind = group_of_path(path)
    file_counts, examples, labels = Counter(), {}, []
    lines = source.split("\n")
    for n, line in enumerate(lines, 1):
        for name, rx in matches:
            if name not in line:
                continue
            hits = sum(1 for _ in rx.finditer(line))
            if not hits:
                continue
            parts = {kind: hits}
            if kind == "code":
                parts = {"calls": hits}
                if name == declaration(line):
                    parts["definitions"] = 1
                    parts["calls"] -= 1
            for group, size in parts.items():
                if size == 0:
                    continue
                counts[name, group] += size
                file_counts[group] += size
                if mode == "refs" and listed[group] < cap:
                    preview = line.strip()[:200]
                    for _ in range(min(cap - listed[group], size)):
                        site = {"file": path, "line": n, "term": name, "code": preview, "in": ""}
                        examples.setdefault(group, []).append(site)
                        listed[group] += 1
                        if kind == "code":
                            labels.append(site)
    enclosing(path, source, lines, labels)
    for group, count in file_counts.items():
        block = blocks.setdefault(group, {"count": 0, "files": []})
        row = {"file": path, "count": count}
        if mode == "refs":
            row["sites"] = examples.get(group, [])
        block["files"].append(row)
        block["count"] += count

terms = {}
for name in patterns:
    terms[name] = {g: counts[name, g] for g in GROUPS}
    total = sum(terms[name].values())
    terms[name]["total"] = total
    got = facts["terms"].get(name)
    if not isinstance(got, dict) or got.get("total") != total:
        fail(f"wrong count for {name!r}, the scanned files hold {total}")

expected = dict(mode=mode, terms=terms, groups=blocks, scanned=len(set(inp["files"])), skipped=skipped, cut={})
limit(expected)
# Compare typed JSON, so True and 1.0 cannot stand in for a count of 1.
if json.dumps(facts, sort_keys=True) != json.dumps(expected, sort_keys=True):
    fail("the groups, file counts, listed sites, cuts or scan metadata disagree with the requested source scan")
