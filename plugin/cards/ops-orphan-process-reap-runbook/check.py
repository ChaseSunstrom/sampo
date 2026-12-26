"""The runbook cards' checker: the one file written has a title, no unfilled placeholder, the sections Dry run, Steps,
Verify and Rollback in that order, and names every text input it was given."""
import re

from cardkit import fail, read_input, source

inp = read_input()
args = inp["inputs"]
if inp["changed"] or len(inp["created"]) != 1:
    fail(f"the card should write one runbook file and change nothing, but it changed {inp['changed'] + inp['created']}")
path = inp["created"][0]
text = source(path)
given = " ".join(str(v) for v in args.values())  # a value may hold $HOME or a price: only leftovers are placeholders
left = next((m for m in re.finditer(r"\$\{?\w+\}?", text) if m.group(0) not in given), None)
if left:
    fail(f"{path} still holds a placeholder {left.group(0)!r}")
if not text.startswith("# "):
    fail(f"{path} doesn't open with a title line")
heads = [ln.strip() for ln in text.splitlines() if ln.startswith("## ")]
order = ["## Dry run", "## Steps", "## Verify", "## Rollback"]
for h in order:
    if h not in heads:
        fail(f"{path} lacks the section {h!r}")
pos = [heads.index(h) for h in order]
if pos != sorted(pos):
    fail(f"{path} has its sections out of order: {heads}")
for k, v in args.items():
    if k != "out" and isinstance(v, str) and v and v not in text:
        fail(f"input {k}={v!r} isn't in {path}")
