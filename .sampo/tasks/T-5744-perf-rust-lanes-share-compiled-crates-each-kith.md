---
id: T-5744
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:14:54Z
updated: 2026-11-26T01:51:24Z
batched_in: T-6800
---
# PERF: Rust lanes share compiled crates: each kith lane builds the whole workspace and…
## Raw request
> PERF: Rust lanes share compiled crates: each kith lane builds the whole workspace and its registry crates cold in its own target folder (24 rustc builds queued at once on 2026-11-21, load 61 on 16 cores, no sccache installed); a shared compile cache (sccache, chained after a project's own RUSTC_WRAPPER) or a shared dependency build, measured cold vs warm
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
- 2026-11-22T08:14:54Z created
- 2026-11-26T01:51:24Z batched into T-6800
## Follow-ups captured
