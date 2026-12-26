"""Report bounded examples and complete per-name, per-file counts over Sampo's read-only snapshot."""
import re

from cardkit import emit, read_input, utf8_text
from site_rules import EMPTY, GROUPS, declaration, enclosing, group_of_path, limit

inp = read_input()
args = inp["inputs"]
terms = list(dict.fromkeys(args["terms"]))
whole = args.get("whole_word", True)
mode = args.get("mode", "refs")
cap = args.get("cap", 30) if mode == "refs" else 0
patterns = {t: re.compile(rf"\b{re.escape(t)}\b") for t in terms}
totals = {t: dict.fromkeys(GROUPS, 0) for t in terms}
rows = {g: {} for g in GROUPS}
room = dict.fromkeys(GROUPS, cap)
skipped = [] if inp["files"] else [EMPTY]

for rel in inp["files"]:
    text = utf8_text(rel)
    if text is None:
        skipped.append(f"{rel}: not UTF-8 text")
        continue
    candidates = [t for t in terms if t in text]
    if not candidates:
        continue
    lines = text.split("\n")  # grep -n counts LF only
    kind = group_of_path(rel)
    labels = []
    for n, line in enumerate(lines, 1):
        for t in candidates:
            if t not in line:
                continue
            count = len(patterns[t].findall(line)) if whole else line.count(t)
            if not count:
                continue
            defined = int(kind == "code" and declaration(line) == t)
            uses = "calls" if kind == "code" else kind
            for group, hits in (("definitions", defined), (uses, count - defined)):
                if not hits:
                    continue
                totals[t][group] += hits
                if rel not in rows[group]:
                    rows[group][rel] = {"file": rel, "count": 0}
                    if cap:
                        rows[group][rel]["sites"] = []
                row = rows[group][rel]
                row["count"] += hits
                shown = min(room[group], hits)
                if shown:
                    site = {"file": rel, "line": n, "term": t, "in": "", "code": line.strip()[:200]}
                    row["sites"].extend([site] * shown)
                    room[group] -= shown
                    if kind == "code":
                        labels.append(site)
    enclosing(rel, text, lines, labels)

for stats in totals.values():
    stats["total"] = sum(stats.values())
groups = {g: {"count": sum(row["count"] for row in block.values()), "files": list(block.values())}
          for g, block in rows.items() if block}
# The normal CLI shows only the first 3500 bytes. Keep omissions ahead of individual sites.
out = {"mode": mode, "scanned": len(inp["files"]), "cut": {}, "terms": totals, "skipped": skipped, "groups": groups}
limit(out)
emit(out)
