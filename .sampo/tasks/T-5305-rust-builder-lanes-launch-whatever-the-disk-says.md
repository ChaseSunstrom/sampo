---
id: T-5305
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
# Rust builder lanes launch whatever the disk says: on 2026-11-18 kith ran 10 at once with…
## Raw request
> Rust builder lanes launch whatever the disk says: on 2026-11-18 kith ran 10 at once with / at 20 GB free (98%) - 88 GB in cache/cargo-lanes, every folder used in the last hour so the 40 GB cap could prune none, plus ~19 GB of ./target second copies. lane brief/new should hold a new Rust lane when disk_level is warn and the cargo folders are over their cap with nothing prunable, naming what frees space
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
