---
id: T-6135
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:33:57Z
updated: 2026-11-23T03:33:58Z
asked: derived
batched_in: T-6136
---
# The local-review parity record scores local verdicts against Claude's as ground truth,…
## Raw request
> the local-review parity record scores local verdicts against Claude's as ground truth, which conflicts with the learning rule that models learn only from outcomes, the user's words and test verdicts; score parity against outcomes instead (a merged lane later reverted, a follow-up filed on its diff, a red verify) and keep Claude agreement as a secondary signal. DONE-WHEN: the parity record carries an outcome-based recall per lens and class :: python3 plugin/tests/run.py test_lanepilot -k ParityOutcomes
> (a follow-up captured on T-5093)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T03:33:57Z created
- 2026-11-23T03:33:58Z batched into T-6136
## Follow-ups captured
