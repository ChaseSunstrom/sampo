---
id: T-5251
type: FEATURE
tier: S
status: planned
priority: normal
scope: [docs/placement.md, plugin/tests/test_placed_at_capture.py]
depends_on: [T-5248, T-5250, T-5011, T-5021, T-4246]
source: user
created: 2026-11-19T06:13:02Z
updated: 2026-11-26T01:51:09Z
parent: T-4324
big_key: whole
big_sig: 40046bea
harness_plan: big
batched_in: T-6771
---
# Placed at capture end to end, documented
## Raw request
> Child whole of T-4324 (Placed at capture): Placed at capture end to end, documented
## Interpretation
T-4324's Design, the interfaces this child touches:
- none names its files: read T-4324's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] on one planted project five captures land as new, join, merge (with --anyway), duplicate and child, each with type, tier, backend, probability and reason on reply, brief and event; with a stub backend made live by placebench.adopt the model answers and its name shows; with the backend down the rule answers; docs/placement.md names every verdict, every record field and how a use goes live — verify with `python3 plugin/tests/run.py test_placed_at_capture`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/tests/test_placed_at_capture.py: the five placements, a live and a down backend, the docs check  <- CURRENT
2. [ ] docs/placement.md: the verdicts, the placement record, the live rule, how to move a placement
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:02Z created
- 2026-11-19T06:19:41Z set depends_on=['T-5248', 'T-5250', 'T-5011', 'T-5021', 'T-4246']
- 2026-11-26T01:51:09Z batched into T-6771
## Follow-ups captured
