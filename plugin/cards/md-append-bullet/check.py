"""md-append-bullet's checker: the only change is the bullet (and at most one blank line before it, for an empty section),
and the bullet sits under the named heading, before the next heading of the same or a higher level."""
import difflib
import re

from cardkit import fail, orig, read_input, source

HEADING = re.compile(r"(#{1,6})[ \t]+(.*?)[ \t]*#*[ \t]*$")


def headings(lines):
    out, fence = [], None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith(("```", "~~~")):
            mark = s[:3]
            fence = None if fence == mark else (fence or mark)
            continue
        m = None if fence else HEADING.match(ln)
        if m:
            out.append((i, len(m.group(1)), m.group(2).strip()))
    return out


inp = read_input()
args = inp["inputs"]
path, want, bullet = args["path"], args["heading"].strip(), "- " + args["text"].strip()
if inp["changed"] != [path] or inp["created"]:
    fail(f"the card changed {inp['changed'] + inp['created']}, not just {path}")
old = orig(inp, path).splitlines()
new = source(path).splitlines()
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
heads = headings(new)
section = [h for h in heads if h[2] == want]
if len(section) != 1:
    fail(f"{path} should have one heading {want!r}, not {len(section)}")
start, level, _ = section[0]
if not start < at:
    fail(f"the bullet at line {at + 1} is not under the heading {want!r} at line {start + 1}")
if any(lvl <= level for i, lvl, _ in heads if start < i < at):
    fail(f"the bullet at line {at + 1} is past the next heading of the section, not in {want!r}")
