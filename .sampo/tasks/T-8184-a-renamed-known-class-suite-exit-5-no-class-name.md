---
id: T-8184
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T19:10:51Z
updated: 2026-12-01T01:29:19Z
asked: derived
---
# A renamed known class (suite exit 5, no class named) reruns the full suite, and the…
## Raw request
> FIX: a renamed known class (suite exit 5, no class named) reruns the full suite, and the other known classes stay unjudged; the existing test test_a_known_class_rerun_that_names_no_red_class_does_not_hold_the_sweep documents it as intentional (review of T-6831)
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
- 2026-11-29T19:10:51Z created
- 2026-11-29T23:28:17Z batched into T-8440
- 2026-11-30T18:23:26Z dropped: off trunk: the code and test it names exist only on foreman/T-6831 (435542a19f); refiled as a follow-up of T-6831
- 2026-12-01T01:29:19Z left out of T-8440's close: it was dropped first
## Follow-ups captured
