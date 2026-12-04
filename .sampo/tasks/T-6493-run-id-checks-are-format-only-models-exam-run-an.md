---
id: T-6493
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T18:39:17Z
updated: 2026-11-26T01:50:10Z
asked: derived
group: run id and adopt checks trust caller data
batched_in: T-6660
---
# Run id checks are format-only: models.EXAM_RUN and placebench RUN accept any id in the…
## Raw request
> FIX: run id checks are format-only: models.EXAM_RUN and placebench RUN accept any id in the right shape, so a made-up exam id can cite a live use; verify the id against a recorded exam run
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
- 2026-11-25T18:39:17Z created
- 2026-11-26T01:50:10Z batched into T-6660
## Follow-ups captured
