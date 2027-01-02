"""deprecated-api-find's checker: the rules are read again from the rules file, every rule is run over the scanned files
again, and the hit counts and listed hits must match."""
import re

from cardkit import fail, read_input, source

inp = read_input()
facts, rules_rel, root, files = inp["facts"], inp["inputs"]["rules"], inp["inputs"]["root"], inp["files"]
if not isinstance(facts, dict):
    fail("the report isn't an object")
rules = []
for raw in source(rules_rel).split("\n"):
    line = raw.rstrip("\r")
    if not line.strip() or line.lstrip().startswith("#") or "=" not in line:
        continue
    pat, repl = (s.strip() for s in line.split("=", 1))
    rules.append((len(rules) + 1, pat, repl, re.compile(pat)))
scope = sorted(f for f in files if f != rules_rel)
by_rule = [{"rule": k, "pattern": p, "replacement": r, "hits": 0, "files": 0} for k, p, r, _ in rules]
hits, total, scanned, skipped = [], 0, 0, 0
for rel in scope:
    raw = open(rel, "rb").read()
    if b"\x00" in raw:
        skipped += 1
        continue
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        skipped += 1
        continue
    scanned += 1
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lines = [x[:-1] if x.endswith("\r") else x for x in lines]
    for (k, pat, repl, rx), row in zip(rules, by_rule):
        found = []
        for n, line in enumerate(lines, 1):
            for m in rx.finditer(line):
                found.append((n, m.group(0), m.expand(repl)))
        if found:
            row["files"] += 1
            row["hits"] += len(found)
            total += len(found)
            for n, t, new in found:
                if len(hits) < 200:
                    hits.append({"file": rel, "line": n, "rule": k, "found": t[:120], "replace_with": new[:120]})
want = {"rules_file": rules_rel, "rules": len(rules), "root": root, "scanned": scanned,
        "skipped_non_text": skipped, "total_hits": total, "by_rule": by_rule, "hits": hits,
        "omitted_hits": total - len(hits)}
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the report differs from the sources in {', '.join(bad)}; the files give "
         f"{str({k: want[k] for k in bad})[:400]}")
