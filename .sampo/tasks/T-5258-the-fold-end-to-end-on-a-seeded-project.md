---
id: T-5258
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/tests/test_fold_whole.py]
depends_on: [T-5255, T-5256, T-5257, T-5020, T-5022, T-4246, T-5005, T-5019]
source: user
created: 2026-11-19T06:13:07Z
updated: 2026-11-26T01:51:13Z
parent: T-4325
big_key: f7
big_sig: b44355c7
harness_plan: big
batched_in: T-6779
---
# The fold end to end on a seeded project
## Raw request
> Child f7 of T-4325 (The fold): The fold end to end on a seeded project
## Interpretation
T-4325's Design, the interfaces this child touches:
- none names its files: read T-4325's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] on a seeded project a reader file and the rule propose, accept sets the verdicts, check marks a sample of built, apply moves the items, the page lists every item with its verdict or as placed, fold-unfolded is 0 and standalone-open passes its bound — verify with `python3 plugin/tests/run.py test_fold_whole`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] one test module driving the CLI through propose, accept, check, apply, page and measure on a temp project, asserting the shared ledger and proposals schema end to end  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:07Z created
- 2026-11-19T06:19:43Z set depends_on=['T-5255', 'T-5256', 'T-5257', 'T-5020', 'T-5022', 'T-4246', 'T-5005', 'T-5019']
- 2026-11-26T01:51:13Z batched into T-6779
## Follow-ups captured
