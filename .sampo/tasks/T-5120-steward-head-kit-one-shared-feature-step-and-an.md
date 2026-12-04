---
id: T-5120
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/steward_head.py, plugin/lib/fmsteward_head.py, plugin/tests/test_steward_head.py]
depends_on: [T-5012]
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-11-26T01:51:09Z
parent: T-4315
big_key: head
big_sig: 4d479c11
harness_plan: big
batched_in: T-6771
---
# Steward head kit: one shared feature step and an abstaining head for any decision
## Raw request
> Child head of T-4315 (The steward): Steward head kit: one shared feature step and an abstaining head for any decision
## Interpretation
T-4315's Design, the interfaces this child touches:
- none names its files: read T-4315's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a head trained on planted text and label rows beats the majority rule on held-out rows, abstains under its bar, round-trips its weights, and answers under 5 ms p50 scaled by cpu_scale — verify with `python3 plugin/tests/run.py test_steward_head`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/steward_head.py: train(rows, classes), predict(model, text, bar), evaluate(rows) time split against the majority rule, save and load under research/models/steward/USE.json, the HEADS registry, run(p, args) listing HEADS; features and the smoothed naive Bayes come from steward.features and steward._bayes  <- CURRENT
2. [ ] plugin/tests/test_steward_head.py: planted rows, abstain bar, weight round trip, empty rows, millisecond bound
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-19T06:18:17Z set depends_on=['T-5012']
- 2026-11-26T01:51:09Z batched into T-6771
## Follow-ups captured
