---
id: T-9605
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T17:21:00Z
updated: 2026-12-03T18:00:42Z
asked: derived
inferred_deps: [T-4978]
inferred_why: T-4978: named in its request
---
# The FrictionRetryRule pytest→npm test edit and the T-8705 threading assertion…
## Raw request
> the FrictionRetryRule pytest→npm test edit and the T-8705 threading assertion (test_friction.py:779-787) look outside this task's scope; confirm they are in the diff
> (noticed by an agent; research T-4978-review)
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
- 2026-12-01T17:21:00Z created
- 2026-12-03T18:00:42Z dropped: stale: foreman/T-4978 diff vs trunk (5 files, test_friction.py +66) has no 'npm test' or threading hunk; the out-of-scope edits the review saw are not in the branch
## Follow-ups captured
