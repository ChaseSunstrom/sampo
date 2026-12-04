---
id: T-9827
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T01:15:28Z
updated: 2026-12-02T01:15:34Z
asked: derived
---
# FIX: steer pass failed count is per pass, not per steer row, so two rows of one repeat steer count once per row (T-6713 review, operator)
## Raw request
> FIX: steer pass failed count is per pass, not per steer row, so two rows of one repeat steer count once per row (T-6713 review, operator)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a repeat steer row counts as one failed fix — verify with `python3 plugin/tests/run.py test_steer_audit -k steer_fix`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T01:15:28Z created
- 2026-12-02T01:15:34Z dropped: the daily re-count is fixed in this lane (steer pass counts only the day's rows); a per-row count is intended
## Follow-ups captured
