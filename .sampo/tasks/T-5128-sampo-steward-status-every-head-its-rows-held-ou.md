---
id: T-5128
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/steward_status.py, plugin/lib/fmsteward_status.py, plugin/tests/test_steward_status.py]
depends_on: [T-5124, T-5126, T-5012, T-5015]
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-11-26T01:50:24Z
parent: T-4315
big_key: status
big_sig: 082a7a92
harness_plan: big
batched_in: T-6684
---
# sampo steward status: every head, its rows, held-out score, live or shadow, median ms
## Raw request
> Child status of T-4315 (The steward): sampo steward status: every head, its rows, held-out score, live or shadow, median ms
## Interpretation
T-4315's Design, the interfaces this child touches:
- none names its files: read T-4315's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo steward status lists type, tier, dedupe, triage, gate and stall with rows trained, held-out score against the rule, live or shadow (models.live of steward-USE), last train and p50 ms, also as --json, and says priors only on a project with no history — verify with `python3 plugin/tests/run.py test_steward_status`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/steward_status.py: run(p, args) reads the weights files, the last steward_exam and steward_train events and models.live per steward-USE  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-19T06:18:19Z set depends_on=['T-5124', 'T-5126', 'T-5012', 'T-5015']
- 2026-11-26T01:50:24Z batched into T-6684
## Follow-ups captured
