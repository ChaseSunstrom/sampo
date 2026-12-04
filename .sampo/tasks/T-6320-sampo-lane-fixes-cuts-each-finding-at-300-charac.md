---
id: T-6320
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T08:31:28Z
updated: 2026-11-29T05:04:59Z
asked: derived
done_in: T-6332
---
# sampo lane fixes cuts each finding at 300 characters and fixes_for keeps only the newest 20 (FIXES_MAX), while the resume brief (T-6297) sends overflow to sampo lane fixes: print each finding in full there and count the dropped ones, so nothing a fix needs is lost
## Raw request
> sampo lane fixes cuts each finding at 300 characters and fixes_for keeps only the newest 20 (FIXES_MAX), while the resume brief (T-6297) sends overflow to sampo lane fixes: print each finding in full there and count the dropped ones, so nothing a fix needs is lost
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane with 25 long findings: sampo lane fixes prints each in full and names how many older ones exist — verify with `python3 plugin/tests/run.py test_lanes -k FixesInFull`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: FixesInFull red on trunk  <- CURRENT
2. [ ] fixes() prints full text; fixes_for returns the dropped count; the resume brief's overflow line names it
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T08:31:28Z created
- 2026-11-25T08:44:48Z batched into T-6332
- 2026-11-29T05:04:59Z done in T-6332 (batch)
## Follow-ups captured
