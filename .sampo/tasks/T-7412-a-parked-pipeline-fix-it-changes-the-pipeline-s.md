---
id: T-7412
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T17:27:21Z
updated: 2026-12-01T22:30:38Z
asked: derived
inferred_deps: [T-6149, T-6311]
inferred_why: T-6149: named in its request; T-6311: named in its request
done_in: T-8403
---
# A parked pipeline fix (it changes the pipeline's own modules) waits for the lead's sampo…
## Raw request
> FIX: a parked pipeline fix (it changes the pipeline's own modules) waits for the lead's sampo lane recover (T-6149 red after merge, T-6311 merge conflict, in sampo next for days): the land or the runner recovers it itself and gives it the next builder slot first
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
- 2026-11-27T17:27:21Z created
- 2026-11-29T23:27:35Z batched into T-8403
- 2026-12-01T22:30:38Z done in T-8403 (batch)
## Follow-ups captured
