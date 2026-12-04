---
id: T-5169
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/boardspecs/deck.py, plugin/tests/test_boardspecs_deck.py]
depends_on: [T-5164]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:50:48Z
parent: T-4328
big_key: deck
big_sig: 0ccc9700
harness_plan: big
batched_in: T-6732
---
# GPU, Closed today, Benchmarks and Moons funnel as kit pictures
## Raw request
> Child deck of T-4328 (The live page and the Board): GPU, Closed today, Benchmarks and Moons funnel as kit pictures
## Interpretation
T-4328's Design, the interfaces this child touches:
- none names its files: read T-4328's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] GPU (tanks), Closed today (river), Benchmarks (tanks) and Moons funnel (funnel) pass panelkit.check_data from empty, typical and oversized snapshots and carry the figures the old deck, counters and charts showed — verify with `python3 plugin/tests/run.py test_boardspecs_deck`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] specs over the snapshot gpu, closed_today, bench rows and moons funnel stats  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-26T01:50:48Z batched into T-6732
## Follow-ups captured
