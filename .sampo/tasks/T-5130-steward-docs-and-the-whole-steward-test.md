---
id: T-5130
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/steward.md, plugin/tests/test_steward_whole.py]
depends_on: [T-5122, T-5125, T-5127, T-5128, T-5129, T-5012, T-5015, T-5019, T-5005]
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-11-26T01:51:09Z
parent: T-4315
big_key: whole
big_sig: 929b815f
harness_plan: big
batched_in: T-6771
---
# Steward docs and the whole-steward test
## Raw request
> Child whole of T-4315 (The steward): Steward docs and the whole-steward test
## Interpretation
T-4315's Design, the interfaces this child touches:
- none names its files: read T-4315's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] docs/steward.md names every steward sub, head and measure (checked against steward.subs(), HEADS and MEASURES), and on a planted project train, exam, decide, audit prep, find --rank and status work end to end with each head under its ms bound — verify with `python3 plugin/tests/run.py test_steward_whole`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] docs/steward.md: what each head decides, its labels, how it trains, cold start, how a head goes live, the verbs and measures  <- CURRENT
2. [ ] plugin/tests/test_steward_whole.py: one planted project through every head and the docs inventory check
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-19T06:18:20Z set depends_on=['T-5122', 'T-5125', 'T-5127', 'T-5128', 'T-5129', 'T-5012', 'T-5015', 'T-5019', 'T-5005']
- 2026-11-26T01:51:09Z batched into T-6771
## Follow-ups captured
