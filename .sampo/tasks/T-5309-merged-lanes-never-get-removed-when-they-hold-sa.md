---
id: T-5309
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:13:44Z
updated: 2026-11-26T01:49:35Z
batched_in: T-6613
---
# Merged lanes never get removed when they hold Sampo's own built fast binary:…
## Raw request
> Merged lanes never get removed when they hold Sampo's own built fast binary: lanes._is_cache doesn't count plugin/native/sampo-fast, .sha256, .src and .sampo-fast-* (gitignored build output) as a cache, so land --merged keeps each merged lane ('its lane stays: has ignored files'); 100 such lines in land.log, 51 lanes holding 7.3 GB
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
- 2026-11-19T06:13:44Z created
- 2026-11-26T01:49:35Z batched into T-6613
## Follow-ups captured
