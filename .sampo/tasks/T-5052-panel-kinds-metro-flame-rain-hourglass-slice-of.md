---
id: T-5052
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T23:03:53Z
updated: 2026-11-26T01:50:13Z
batched_in: T-6665
---
# panel kinds metro, flame, rain, hourglass (slice of T-3737)
## Raw request
> panel kinds metro, flame, rain, hourglass (slice of T-3737)
## Interpretation
Reading 1 (chosen): four new kinds in the static SVG panel kit (plugin/cards/_lib/panelkit.py @kind registry, KINDS at line 241), each from a typed spec with schema and sample, dark and light, three styles, each a panel-KIND calling card. Reading 2 (ruled out): animated canvas panels in plugin/web/live/board.js, because the criteria name a typed spec, calling card and test_panels; motion words (rain, hourglass) are drawn as one still frame. Slice of T-3737; the other four kinds are T-5053 and T-5052 must not touch their functions.
## Assumptions (confidence)
## Acceptance criteria
- [ ] four kinds metro, flame, rain, hourglass render dark and light in three styles from a typed spec, are calling cards, pass check_spec and works check — verify with `python3 plugin/tests/run.py test_panels`
## Non-goals
## Approach (options → choice → why)
1) use what exists: add four @kind entries with the helpers rect, path, circ, pill, fit, rng; card_json, check_spec, panel_svg, sheet_svg and callcards.cards pick them up unchanged. likely outcome: about 60 lines per kind, green fast; fails if: a kind needs layout the helpers lack. 2) one kind per task: smaller reviews. likely outcome: more merges; fails if: kinds share test edits and collide. 3) canvas panels in board.js: real motion; fails if: it skips the typed spec, cards and test_panels the criteria require. Choice 1 (85%): the registry does everything but drawing and seeded rng keeps output byte-identical.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests for the four kinds  <- CURRENT
2. [ ] four @kind entries in plugin/cards/_lib/panelkit.py and plugin/cards/panel-KIND cards
3. [ ] contact sheet QA
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-18T23:03:53Z created
- 2026-11-18T23:04:23Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_panels`
- 2026-11-26T01:50:13Z batched into T-6665
## Follow-ups captured
