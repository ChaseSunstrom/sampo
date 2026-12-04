---
id: T-6979
type: SECURITY
tier: S
status: dropped
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-26T22:50:57Z
updated: 2026-11-26T22:53:32Z
asked: derived
---
# SECURITY: T-5881's guard fast path trusts the active index while the tasks folder is…
## Raw request
> SECURITY: T-5881's guard fast path trusts the active index while the tasks folder is settled, so an in-place narrowing rewrite of an active brief keeps its stale wider scope authorising edits until the next rename (fail-open). Stat the ~100 active entries' file keys on the fast path (_indexed(e, key)), fall back to _active_walk on any mismatch; test: a settled folder, an in-place narrowing edit, the next guard call sees the narrow scope. Cost stays a few ms vs 41.5 ms before.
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
- 2026-11-26T22:50:57Z created
- 2026-11-26T22:53:32Z dropped: duplicate: T-5881's resumed round carries this fix as its steer
## Follow-ups captured
