---
id: T-5053
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T23:03:56Z
updated: 2026-11-26T01:50:13Z
batched_in: T-6665
---
# panel kinds treemap, radar, dtree, bloom (slice of T-3737)
## Raw request
> panel kinds treemap, radar, dtree, bloom (slice of T-3737)
## Interpretation
Reading 1 (chosen): four new kinds in the static SVG panel kit (plugin/cards/_lib/panelkit.py @kind registry), each from a typed spec with schema and sample, dark and light, three styles, each a panel-KIND calling card: treemap (size by area, churn as heat), radar (health checks as blips on a sweep beam, one angle), dtree, bloom. Reading 2 (ruled out): animated canvas panels in board.js, because the criteria name a typed spec, calling card and test_panels. Slice of T-3737; the other four kinds are T-5052 and T-5053 must not touch their functions.
## Assumptions (confidence)
## Acceptance criteria
- [ ] four kinds treemap, radar, dtree, bloom render dark and light in three styles from a typed spec, are calling cards, pass check_spec and works check — verify with `python3 plugin/tests/run.py test_panels`
## Non-goals
## Approach (options → choice → why)
1) use what exists: add four @kind entries with helpers rect, path, circ, pill, fit, rng; write a squarified-layout helper for treemap and a pack helper for bloom. likely outcome: about 70 lines per kind; fails if: layout overflows at MIN size. 2) one kind per task: smaller reviews; fails if: they collide on test edits. 3) canvas in board.js: fails if: it skips the typed spec, cards and test_panels. Choice 1 (85%): registry does all but drawing; seeded rng keeps output deterministic.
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
- 2026-11-18T23:03:56Z created
- 2026-11-18T23:04:25Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_panels`
- 2026-11-26T01:50:13Z batched into T-6665
## Follow-ups captured
