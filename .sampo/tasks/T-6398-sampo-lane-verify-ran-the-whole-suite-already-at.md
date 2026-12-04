---
id: T-6398
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T12:55:41Z
updated: 2026-11-26T01:50:14Z
asked: derived
batched_in: T-6667
---
# Sampo lane verify ran the whole suite already at nice 10 for 30+ min on 2026-11-25 (347…
## Raw request
> PERF: sampo lane verify ran the whole suite already at nice 10 for 30+ min on 2026-11-25 (347 unverified merges): load 30-35 on 16 cores, the suite's own sampo/hook/forkcli children 11 cores, so the desktop and live sessions crawled and the user asked why the CPU is pegged. Verify runs at nice 19 and idle IO, sizes its workers to free cores (the load gate) rather than to the core count, and per batch of merges runs only the tests the merged files reach (the full suite once a night).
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
- 2026-11-25T12:55:41Z created
- 2026-11-26T01:50:14Z batched into T-6667
## Follow-ups captured
