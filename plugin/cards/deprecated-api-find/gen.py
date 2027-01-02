"""deprecated-api-find: the hits of each old-to-new rule in the source files of a scope. A rule line is pattern=replacement:
the pattern is a Python regular expression up to its first '=', the replacement is what the hit becomes (\\1 for a group).
Blank lines and lines starting with '#' are skipped; the rules file is never searched. Each regex runs over one file
under a time limit, so a slow pattern is refused rather than left to hang."""
import re
import signal
import time

from cardkit import emit, fail, read_input, source

RULES_MAX = 50  # rules a call may carry
HITS = 200  # hits the facts keep (the counts are exact)
TIME_S = 3  # seconds one rule may run over one file before the call is refused
SCAN_S = 40  # seconds the whole search may take before the call is refused
TEXT = 120  # characters of a hit's text the facts keep


class Slow(Exception):
    pass


def _alarm(signum, frame):
    raise Slow()


signal.signal(signal.SIGALRM, _alarm)


def lines_of(data):
    """The lines of a UTF-8 text file without their line breaks (a CRLF's \\r too); None for a binary or non-UTF-8 one."""
    if b"\x00" in data:
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    parts = text.split("\n")
    if parts[-1] == "":
        parts.pop()
    return [p[:-1] if p.endswith("\r") else p for p in parts]


inp = read_input()
rules_rel, root, files = inp["inputs"]["rules"], inp["inputs"]["root"], inp["files"]
rules = []  # (number, pattern text, replacement text, compiled)
for n, raw in enumerate(source(rules_rel).split("\n"), 1):
    line = raw.rstrip("\r")
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    if "=" not in line:
        fail(f"{rules_rel} line {n} has no '=' between its pattern and its replacement")
    pat, repl = (s.strip() for s in line.split("=", 1))
    try:
        rules.append((len(rules) + 1, pat, repl, re.compile(pat)))
    except re.error as e:
        fail(f"{rules_rel} line {n}: {pat!r} isn't a valid regular expression: {e.msg}")
    if len(rules) > RULES_MAX:
        fail(f"{rules_rel} has more than {RULES_MAX} rules; split it")
if not rules:
    fail(f"{rules_rel} has no rule: each line is pattern=replacement")
scope = sorted(f for f in files if f != rules_rel)
if not scope:
    fail(f"root {root!r} matches no file here: name a folder such as src, a glob such as src/*.py, or * for the tree")
by_rule = [{"rule": k, "pattern": p, "replacement": r, "hits": 0, "files": 0} for k, p, r, _ in rules]
hits, total, scanned, skipped = [], 0, 0, 0
started = time.monotonic()
for rel in scope:
    if time.monotonic() - started > SCAN_S:
        fail(f"the search passed {SCAN_S} s before {rel}; name fewer files")
    with open(rel, "rb") as f:
        lines = lines_of(f.read())
    if lines is None:
        skipped += 1
        continue
    scanned += 1
    for (k, pat, repl, rx), row in zip(rules, by_rule):
        signal.setitimer(signal.ITIMER_REAL, TIME_S)
        found = []
        try:
            for n, line in enumerate(lines, 1):
                for m in rx.finditer(line):
                    try:
                        new = m.expand(repl)
                    except re.error as e:
                        fail(f"replacement {repl!r} of rule {k} doesn't fit {pat!r}: {e}")
                    found.append((n, m.group(0), new))
        except Slow:
            fail(f"rule {k} ({pat!r}) ran past {TIME_S} s on {rel}: its regular expression is too slow")
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
        if found:
            row["files"] += 1
            row["hits"] += len(found)
            total += len(found)
            for n, text, new in found:
                if len(hits) < HITS:
                    hits.append({"file": rel, "line": n, "rule": k, "found": text[:TEXT], "replace_with": new[:TEXT]})
emit({
    "rules_file": rules_rel, "rules": len(rules), "root": root, "scanned": scanned, "skipped_non_text": skipped,
    "total_hits": total, "by_rule": by_rule, "hits": hits, "omitted_hits": total - len(hits),
})
