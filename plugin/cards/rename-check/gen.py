"""rename-check: before or after a rename, how often the old and the new name occur in each file, in each form, and every
leftover of the old name with its line and enclosing def. Read only. Forms: bare (fetch_user), upper (FETCH_USER),
snake (fetch_user from FetchUser), kebab (fetch-user). A match is bounded by letters and digits only, so FETCH_USER_URL
and fetch_user_cache count as the old name's spelling; a file name counts when it contains the old name in any form."""
import os
import re

from cardkit import emit, fail, read_input

LIMIT = 50  # leftover lines listed; the counts stay exact past it, and truncated says the list was cut
FORMS = ("bare", "upper", "snake", "kebab")
DEF = re.compile(r"^\s*(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)")
req = read_input()
inp = req["inputs"]
old, new = inp["old"], inp["new"]
if old == new:
    fail(f"the new name is the old name ({old!r}): give the name it becomes, or there is nothing to rename")


def snake(name):
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name).lower()


def forms(name, chosen=FORMS):
    """{form: text} for the forms asked, each text once (a name already snake_case has no separate snake form)."""
    made = {"bare": name, "upper": name.upper(), "snake": snake(name), "kebab": snake(name).replace("_", "-")}
    out = {}
    for k in FORMS:
        if k in chosen and made[k] not in out.values():
            out[k] = made[k]
    return out


def pattern(text):
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(text) + r"(?![A-Za-z0-9])")


chosen = tuple(inp.get("forms") or FORMS)
old_forms, new_forms = forms(old, chosen), forms(new, chosen)
old_res = [pattern(t) for t in old_forms.values()]
new_res = [pattern(t) for t in new_forms.values()]

table, leftovers, file_names, collisions = [], [], [], []
totals = {"old": 0, "new": 0}
leftover_count = lines_total = skipped = 0


def enclosing(lines, n, defs):
    """The def and class names around line n, outermost first, found by the indentation of the def lines above it."""
    def indent(i):
        return len(lines[i - 1]) - len(lines[i - 1].lstrip())
    scope, cur = [], indent(n)
    if n in defs:
        scope.append(defs[n])
    for ln in range(n - 1, 0, -1):
        if cur == 0:
            break
        if ln in defs and indent(ln) < cur:
            scope.insert(0, defs[ln])
            cur = indent(ln)
    return ".".join(scope) or "<module>"


for rel in sorted(req["files"]):
    if ".git" in rel.split(os.sep):
        continue
    try:
        with open(rel, encoding="utf-8", newline="") as f:
            text = f.read()
    except (UnicodeDecodeError, OSError):  # a binary or unreadable file: counted as skipped, never a crash
        skipped += 1
        continue
    lines = text.splitlines()
    defs = {}
    if rel.endswith((".py", ".pyi")):
        defs = {i: m.group(1) for i, line in enumerate(lines, 1) if (m := DEF.match(line))}
    o = sum(len(r.findall(text)) for r in old_res)
    n_new = sum(len(r.findall(text)) for r in new_res)
    if o or n_new:
        table.append({"file": rel, "old": o, "new": n_new})
        totals["old"] += o
        totals["new"] += n_new
    if n_new and o:
        collisions.append(rel)
    if o:
        leftover_count += o
        for i, line in enumerate(lines, 1):
            if any(r.search(line) for r in old_res):
                lines_total += 1
                if len(leftovers) < LIMIT:
                    leftovers.append({"file": rel, "line": i, "in": enclosing(lines, i, defs) if defs else "",
                                      "code": line.strip()[:200]})
    base = os.path.basename(rel)
    if any(t in base for t in old_forms.values()):
        file_names.append(rel)

left = leftover_count + len(file_names)
facts = {"old": old, "new": new, "old_forms": list(old_forms.values()), "files": table, "totals": totals,
         "leftovers": leftovers, "leftover_count": leftover_count, "truncated": lines_total > len(leftovers),
         "file_names": file_names, "collisions": collisions, "skipped": skipped,
         "verdict": "clean" if left == 0 else f"{left} left"}
emit(facts)
