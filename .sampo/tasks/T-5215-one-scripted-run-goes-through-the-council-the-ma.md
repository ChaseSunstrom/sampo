---
id: T-5215
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/tests/test_council_e2e.py]
depends_on: [T-5212, T-5213, T-5214]
source: user
created: 2026-11-19T06:12:03Z
updated: 2026-11-26T01:51:09Z
parent: T-4317
big_key: c8
big_sig: d68ef3d0
harness_plan: big
batched_in: T-6772
---
# One scripted run goes through the council, the mail and a hand-off end to end
## Raw request
> Child c8 of T-4317 (The council): One scripted run goes through the council, the mail and a hand-off end to end
## Interpretation
T-4317's Design, the interfaces this child touches:
- none names its files: read T-4317's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] one scripted two-model sampo code run is checked at its plan, its done and one risky step; sampo council --json then lists those three checks; a note sent to its task id is in its next turn and its receipt turns read only then; a task handed to run is picked first by sampo run's picker and its giver gets one note when it closes — verify with `python3 plugin/tests/run.py test_council_e2e`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] one test module over the real modules with the scripted fake model and stub sessions in a temp state dir; it fails if any child's piece is left out  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:03Z created
- 2026-11-26T01:51:09Z batched into T-6772
## Follow-ups captured
