---
id: T-4038
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T05:50:24Z
updated: 2026-11-26T01:50:06Z
inferred_deps: [T-4034]
inferred_why: T-4034: named in its request
batched_in: T-6652
---
# Catch it earlier (T-3274): the builder's tests passed; only doctor's MASTER.md byte cap,…
## Raw request
> T-3274 (Moon C-010030: sampo move OLD NEW renames a sampo module and rewrites every import and reference, then proves it by importing every module) wasn't caught before it shipped: the builder's tests passed; only doctor's MASTER.md byte cap, run at land, saw the long map line (T-4034 adds a line-length check the builder runs)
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
- 2026-11-09T05:50:24Z created
- 2026-11-09T05:52:28Z again: Catch it earlier (T-3281): the builder's tests passed; only doctor's MASTER.md byte cap,…
- 2026-11-26T01:50:06Z batched into T-6652
## Follow-ups captured
