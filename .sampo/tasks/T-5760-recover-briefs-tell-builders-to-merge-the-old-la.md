---
id: T-5760
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:14:58Z
updated: 2026-11-26T01:49:35Z
inferred_deps: [T-3857, T-5007]
inferred_why: T-3857: named in its request; T-5007: named in its request
batched_in: T-6613
---
# Recover briefs tell builders to merge the old lane branch and foreman/build in their…
## Raw request
> Recover briefs tell builders to merge the old lane branch and foreman/build in their Resume section, but the builder contract forbids merging another branch, so builders re-author from scratch (T-3857 and T-5007 said so on 2026-11-21); and 30 parallel recovery builders refuse each other's file leases (they share the main session id), so most stop blocked on an andon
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
- 2026-11-22T08:14:58Z created
- 2026-11-26T01:49:35Z batched into T-6613
## Follow-ups captured
