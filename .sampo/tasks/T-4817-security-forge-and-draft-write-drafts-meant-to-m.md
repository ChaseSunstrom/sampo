---
id: T-4817
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T16:38:48Z
updated: 2026-11-16T18:36:21Z
done_in: T-4804
---
# SECURITY: forge and draft write drafts meant to move into the repository but redact them…
## Raw request
> SECURITY: forge and draft write drafts meant to move into the repository but redact them only with c.redact, not the user's private terms (found by T-4804's builder; not yet verified): check whether a private term can reach a committed file through them, and if so route them through the strict private-term reader T-4804 adds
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
- 2026-11-16T16:38:48Z created
- 2026-11-16T16:40:25Z steer: folded into T-4804's lane round 3 (its reviewer confirmed both writers use c.redact only; not a leak today: state-folder draft and a local draft/ahead-* branch, the push scan as backstop); closes with T-4804
- 2026-11-16T18:36:21Z done in T-4804
## Follow-ups captured
