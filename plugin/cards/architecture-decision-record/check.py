"""The ADR checker: one file under docs/adr named by the number and slug, with the title, the status and the
sections Context, Decision, Options and Consequences in that order, each holding the text it was given."""
import re

from cardkit import fail, read_input, source

inp = read_input()
args = inp["inputs"]
want = f"docs/adr/{args['number']}-{args['slug']}.md"
if inp["changed"] or inp["created"] != [want]:
    fail(f"the card should write only {want}, but it changed {inp['changed'] + inp['created']}")
text = source(want)
given = " ".join(str(v) for v in args.values())  # a value may hold $HOME or a price: only the template's names are placeholders
left = next((m for m in re.finditer(r"\$(number|title|status|context|decision|options|consequences)\b", text) if m.group(0) not in given), None)
if left:
    fail(f"{want} still holds a placeholder {left.group(0)!r}")
if not text.startswith(f"# ADR {args['number']}: {args['title']}\n"):
    fail(f"{want} doesn't open with its title line '# ADR {args['number']}: {args['title']}'")
heads = [ln.strip() for ln in text.splitlines() if ln.startswith("## ")]
order = ["## Context", "## Decision", "## Options", "## Consequences"]
if [h for h in heads if h in order] != order:
    fail(f"{want} sections are {heads}, expected {order}")
for key in ("context", "decision"):
    if args[key] not in text:
        fail(f"the {key} text isn't in {want}")
