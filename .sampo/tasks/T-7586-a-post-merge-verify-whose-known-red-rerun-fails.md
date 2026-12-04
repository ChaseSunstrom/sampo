---
id: T-7586
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-28T05:27:09Z
updated: 2026-11-29T23:28:05Z
asked: derived
inferred_deps: [T-6831]
inferred_why: T-6831: named in its request
batched_in: T-8430
---
# A post-merge verify whose known-red rerun fails holds sha pending with no full run and…
## Raw request
> a post-merge verify whose known-red rerun fails holds sha pending with no full run and no clearing path until trunk's reds go green; tell trunk's red from sha's (or run the rerun on trunk's tree) so a fix on trunk can clear the hold (from T-6831 audit edge, lanes.py:9579)
> (a follow-up captured on T-6831)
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
- 2026-11-28T05:27:09Z created
- 2026-11-29T23:28:05Z batched into T-8430
## Follow-ups captured
