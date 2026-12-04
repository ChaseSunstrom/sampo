---
id: T-6202
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-23T05:59:43Z
updated: 2026-11-26T01:50:12Z
asked: derived
batched_in: T-6663
---
# Leases die with their session: a headless pilot fix session that ended (T-6164's, last…
## Raw request
> Leases die with their session: a headless pilot fix session that ended (T-6164's, last edit 23:34) held lanepilot.py::pilot for its full 20 min, and T-6194's builder sat blocked on it; release a session's leases when its process ends (the pilot's fix/resolver sessions on exit, others when the lease check finds no live process for the holder)
> (a follow-up captured on T-6164)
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
- 2026-11-23T05:59:43Z created
- 2026-11-26T01:50:12Z batched into T-6663
## Follow-ups captured
