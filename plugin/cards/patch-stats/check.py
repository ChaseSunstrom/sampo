"""patch-stats' checker: the totals come from a second reading of the diff. Each @@ header's counts say where its hunk ends
(context and removed lines make the old count, context and added make the new), so the hunks, added and removed lines
must match the totals, the file count must match the git file headers, and each row must add up with the totals."""
import re

from cardkit import fail, read_input, utf8_text

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
inp = read_input()
facts, path = inp["facts"], inp["inputs"]["patch"]
text = utf8_text(path)
if text is None:
    fail(f"{path} isn't UTF-8 text")
if not isinstance(facts, dict) or facts.get("patch") != path or not isinstance(facts.get("total"), dict) \
        or not isinstance(facts.get("files"), list) or not isinstance(facts.get("omitted"), int):
    fail(f"the diff summary isn't an object for {path} with a total, files and omitted")
lines = text.replace("\r\n", "\n").split("\n")
hunks = added = removed = 0
i = 0
while i < len(lines):
    if not lines[i].startswith("@@"):
        i += 1
        continue
    m = HUNK.match(lines[i])
    if not m:
        fail(f"{path} line {i + 1}: {lines[i][:60]!r} is not a hunk header")
    old_left = int(m.group(2)) if m.group(2) is not None else 1
    new_left = int(m.group(4)) if m.group(4) is not None else 1
    hunks += 1
    i += 1
    while old_left > 0 or new_left > 0:
        if i >= len(lines):
            fail(f"{path}: a hunk ends before its counts are met")
        c = lines[i][:1]
        if c == "+":
            added += 1
            new_left -= 1
        elif c == "-":
            removed += 1
            old_left -= 1
        elif c != "\\":
            old_left -= 1
            new_left -= 1
        i += 1
total = facts["total"]
if (total.get("hunks"), total.get("added"), total.get("removed")) != (hunks, added, removed):
    fail(f"the totals say {total.get('hunks')} hunks, {total.get('added')} added, {total.get('removed')} removed; "
         f"the diff holds {hunks}, {added} and {removed}")
git_files = sum(1 for x in lines if x.startswith("diff --git "))
if git_files and total.get("files") != git_files:
    fail(f"the totals say {total.get('files')} files; the diff has {git_files} diff --git headers")
if total.get("files") != len(facts["files"]) + facts["omitted"]:
    fail("the file rows and omitted don't add up to the total file count")
if facts["omitted"] == 0:
    sums = [sum(r.get(k, 0) for r in facts["files"]) for k in ("hunks", "added", "removed")]
    if sums != [hunks, added, removed]:
        fail(f"the file rows add to {sums}; the totals are {[hunks, added, removed]}")
for r in facts["files"]:
    name = r.get("file")
    if name != "(unnamed)" and (not isinstance(name, str) or name not in text):
        fail(f"a row names {name!r}, which the diff never mentions")
    if r.get("status") not in ("modified", "added", "deleted", "renamed", "binary"):
        fail(f"{name!r} has the unknown status {r.get('status')!r}")
