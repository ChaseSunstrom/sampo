---
id: T-9904
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T05:06:23Z
updated: 2026-12-02T05:06:23Z
asked: derived
inferred_deps: [T-6673]
inferred_why: T-6673: named in its request
---
# Hand-close leftovers from the T-7329 review (LOW): (1) train.py _close_record skips…
## Raw request
> hand-close leftovers from the T-7329 review (LOW): (1) train.py _close_record skips subject-derived CHANGELOG lines whenever the Log says 'close lines not stored', so such lanes stay hand closes; derive them and only refuse when no subject qualifies; (2) the brief Log keeps close refusals a later land cleared; (3) the drafted --run may repeat the finish's own test run; (4) lanes._subject_text matches 'T-NNNN:' anywhere in a subject, not only as its prefix
> (a follow-up captured on T-6673)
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
- 2026-12-02T05:06:23Z created
## Follow-ups captured
