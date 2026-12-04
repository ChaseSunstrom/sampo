---
id: T-5278
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/visuals.py, plugin/tests/test_visuals_place.py]
depends_on: [T-5276]
source: user
created: 2026-11-19T06:13:24Z
updated: 2026-11-26T01:51:19Z
parent: T-4330
big_key: place
big_sig: 20c43bdc
harness_plan: big
batched_in: T-6791
---
# README snippets between the sampo-figures markers
## Raw request
> Child place of T-4330 (Skills for any project): README snippets between the sampo-figures markers
## Interpretation
T-4330's Design, the interfaces this child touches:
- interface: sampo visuals [make|check] [ROOT] [--cmd C | --url U] [--no-shots] [--into README.md] [--force] [--json], in plugin/lib/sampo/visuals.py with its shim plugin/lib/fmvisuals.py; make is the default action, read from one words positional (a first word that is not make or check is ROOT), since two optional positionals would read sampo visuals ROOT as an unknown action
## Assumptions (confidence)
## Acceptance criteria
- [ ] visuals.place(readme, snippets) writes the snippets between two sampo-figures marker comments, product first then how it works, adds the markers after the first heading when the README has none, leaves every byte outside them as it was, leaves the file untouched when nothing changed, and refuses a README with one marker or a marker inside a code fence, saying why — verify with `python3 plugin/tests/run.py test_visuals_place`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test_visuals_place.py, then place() in visuals.py  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:24Z created
- 2026-11-26T01:51:19Z batched into T-6791
## Follow-ups captured
