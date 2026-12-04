---
id: T-4052
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T07:29:20Z
updated: 2026-11-09T09:03:38Z
---
# Catch it earlier (T-4045): the cache test wrote sources and read the cache in one…
## Raw request
> T-4045 (FIX: recall._kept (verb-docs cache, T-3667) can be poisoned for good: a process that…) wasn't caught before it shipped: the cache test wrote sources and read the cache in one process whose code never changed; nothing modelled code loaded before a source edit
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
- 2026-11-09T07:29:20Z created
- 2026-11-09T09:03:38Z dropped: covered: T-4045's KeptVerbDocs section models a source newer than the process's load (LOADED_NS) and checks it is never kept
## Follow-ups captured
