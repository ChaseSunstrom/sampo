"""md-append-bullet's checker: the only change is the bullet (and at most one blank line before it, for an empty section),
and the bullet sits under the named heading, before the next heading of any level."""
import difflib
import re
import sys

from cardkit import fail, orig, read_input, source

HEADING = re.compile(r"(#{1,6})[ \t]+(.*?)[ \t]*#*[ \t]*$")


def headings(lines, target):
    out, bullets, fence = [], set(), None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith(("```", "~~~")):
            mark = s[:3]
            fence = None if fence == mark else (fence or mark)
            continue
        m = None if fence else HEADING.match(ln)
        if m:
            out.append((i, m.group(2).strip()))
        elif not fence and ln.rstrip() == target:
            bullets.add(i)
    return out, bullets


inp = read_input()
args = inp["inputs"]
path, want, bullet = args["path"], args["heading"].strip(), "- " + args["text"].strip()
if not args["text"].strip():
    fail("the bullet needs text")
lines = source(path).splitlines()
heads, bullets = headings(lines, bullet)
section = [i for i, title in heads if title == want]
if len(section) != 1:
    fail(f"{path} should have one heading {want!r}, not {len(section)}")
start = section[0]
end = next((i for i, _ in heads if i > start), len(lines))
matches = [i for i in bullets if start < i < end]
if not inp["changed"] and not inp["created"]:
    if not matches:
        fail(f"nothing changed and {bullet!r} is absent from {want!r}")
    sys.exit(0)
if inp["changed"] != [path] or inp["created"]:
    fail(f"the card changed {inp['changed'] + inp['created']}, not just {path}")
old = orig(inp, path).splitlines()
new = lines
ops = [op for op in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if op[0] != "equal"]
if len(ops) != 1 or ops[0][0] != "insert":
    fail(f"{path} should gain lines only, but changed: " +
         "; ".join(f"{t} {i2 - i1} line(s) -> {j2 - j1} line(s)" for t, i1, i2, j1, j2 in ops)[:300])
_, _, _, j1, j2 = ops[0]
added = new[j1:j2]
filled = [k for k, x in enumerate(added) if x.strip()]
if len(added) > 2 or [added[k] for k in filled] != [bullet]:
    fail(f"the new lines should be the bullet {bullet!r} (and a blank line beside it), not {added[:3]!r}")
at = j1 + filled[0]
if not start < at:
    fail(f"the bullet at line {at + 1} is not under the heading {want!r} at line {start + 1}")
if at >= end:
    fail(f"the bullet at line {at + 1} is past the next heading of the section, not in {want!r}")
if at not in matches or len(matches) != 1:
    fail(f"the added bullet must appear once in {want!r} outside a code fence")
