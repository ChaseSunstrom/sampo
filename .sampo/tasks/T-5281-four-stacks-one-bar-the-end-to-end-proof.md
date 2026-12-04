---
id: T-5281
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/tests/test_visuals_stacks.py]
depends_on: [T-5279, T-3733, T-4327]
source: user
created: 2026-11-19T06:13:24Z
updated: 2026-11-26T01:51:13Z
parent: T-4330
big_key: stacks
big_sig: 139adc87
harness_plan: big
batched_in: T-6779
---
# Four stacks, one bar: the end-to-end proof
## Raw request
> Child stacks of T-4330 (Skills for any project): Four stacks, one bar: the end-to-end proof
## Interpretation
T-4330's Design, the interfaces this child touches:
- none names its files: read T-4330's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] in a fresh copy of each stackrepos fixture (no Sampo files in it) sampo visuals makes a diagram pair, panel pairs and README snippets, every figure passes visuals.check, the webapp with its own DESIGN.md is drawn in its colours and the others in the board style, and no figure or snippet names Sampo, a task id or a private path — verify with `python3 plugin/tests/run.py test_visuals_stacks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] the four-stack test over visuals.make with a stub shooter; a fault it finds is fixed in the owning file with a logged scope widening, or captured  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:24Z created
- 2026-11-19T06:19:57Z set depends_on=['T-5279', 'T-3733', 'T-4327']
- 2026-11-26T01:51:13Z batched into T-6779
## Follow-ups captured
