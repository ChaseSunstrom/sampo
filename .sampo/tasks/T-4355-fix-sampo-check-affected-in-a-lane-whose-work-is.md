---
id: T-4355
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T18:09:17Z
updated: 2026-11-26T01:50:54Z
batched_in: T-6743
---
# FIX: sampo check --affected in a lane whose work is merge commits says 'No tests linked…
## Raw request
> FIX: sampo check --affected in a lane whose work is merge commits says 'No tests linked to the 0 changed file(s)' and exits 0 in two seconds (T-4353, 2026-11-11: a lane that merged three branches, 1,700 changed lines against main). A lane check that ran nothing reads as a green lane check: accept recorded it and the land took the lane. The changed files of a lane are its diff against the build head (git diff BASE...tip), whatever kind of commit brought them; and a check that selected nothing in a lane with a non-empty diff must say so and not exit 0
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
- 2026-11-11T18:09:17Z created
- 2026-11-26T01:50:54Z batched into T-6743
## Follow-ups captured
