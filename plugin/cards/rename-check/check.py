"""rename-check's checker: recounts each form of both names in each file by a plain substring scan (its own snake and
kebab, its own boundary test) and holds the facts to it: the table, the totals, the leftover lines, the file names,
the collisions, and the verdict that follows from them."""
import os

from cardkit import fail, read_input

req = read_input()
facts, files = req["facts"], sorted(req["files"])
old, new = req["inputs"]["old"], req["inputs"]["new"]
if not isinstance(facts, dict):
    fail("the result isn't an object")
for k in ("files", "leftovers", "file_names", "collisions", "totals", "verdict", "leftover_count", "truncated"):
    if k not in facts:
        fail(f"the result has no {k!r}")


def snake(s):
    out = ""
    for i, c in enumerate(s):
        if c.isupper() and i and (s[i - 1].islower() or s[i - 1].isdigit()):
            out += "_"
        out += c.lower()
    return out


def forms(s):
    seen = []
    for t in (s, s.upper(), snake(s), snake(s).replace("_", "-")):
        if t not in seen:
            seen.append(t)
    return seen


def occurrences(text, word):
    """[line numbers] of each whole-run occurrence of word: no letter or digit on either side."""
    hits, at = [], text.find(word)
    while at != -1:
        before = text[at - 1] if at else " "
        after = text[at + len(word)] if at + len(word) < len(text) else " "
        if not (before.isalnum() and before.isascii()) and not (after.isalnum() and after.isascii()):
            hits.append(text.count("\n", 0, at) + 1)
        at = text.find(word, at + 1)
    return hits


old_forms, new_forms = forms(old), forms(new)
want_table, want_lines, want_names, want_both = [], {}, [], []
total_old = total_new = 0
for rel in files:
    if ".git" in rel.split(os.sep):
        continue
    try:
        with open(rel, encoding="utf-8", newline="") as f:
            text = f.read()
    except (UnicodeDecodeError, OSError):  # a binary or unreadable file: gen.py skips it too
        continue
    o_lines = sorted({n for w in old_forms for n in occurrences(text, w)})
    o = sum(len(occurrences(text, w)) for w in old_forms)
    n_ = sum(len(occurrences(text, w)) for w in new_forms)
    if o or n_:
        want_table.append({"file": rel, "old": o, "new": n_})
    total_old += o
    total_new += n_
    if o and n_:
        want_both.append(rel)
    if o:
        want_lines[rel] = o_lines
    if any(w in os.path.basename(rel) for w in old_forms):
        want_names.append(rel)

if facts["files"] != want_table:
    fail(f"the file table is {facts['files'][:3]}, a recount gives {want_table[:3]}")
if facts["totals"] != {"old": total_old, "new": total_new}:
    fail(f"the totals are {facts['totals']}, a recount gives {total_old} old and {total_new} new")
if facts["leftover_count"] != total_old:
    fail(f"leftover_count is {facts['leftover_count']}, a recount finds {total_old} old occurrences")
if sorted(facts["file_names"]) != sorted(want_names):
    fail(f"file_names is {facts['file_names']}, a recount gives {want_names}")
if sorted(facts["collisions"]) != sorted(want_both):
    fail(f"collisions is {facts['collisions']}, a recount gives {want_both}")
lines_total = sum(len(v) for v in want_lines.values())
listed = facts["leftovers"]
for site in listed:
    rel, n = site.get("file") if isinstance(site, dict) else None, site.get("line") if isinstance(site, dict) else None
    if rel not in want_lines or not isinstance(n, int) or n not in want_lines[rel]:
        fail(f"the leftover {site!r:.160} is no line of the old name in the worktree")
if facts["truncated"] != (lines_total > len(listed)):
    fail(f"truncated is {facts['truncated']}, but {lines_total} lines hold the old name and {len(listed)} are listed")
left = total_old + len(want_names)
want_verdict = "clean" if left == 0 else f"{left} left"
if facts["verdict"] != want_verdict:
    fail(f"the verdict is {facts['verdict']!r}, the counts give {want_verdict!r}")
