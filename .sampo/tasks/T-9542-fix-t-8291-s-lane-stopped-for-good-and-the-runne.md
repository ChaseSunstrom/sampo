---
id: T-9542
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:22Z
updated: 2026-12-01T15:46:22Z
asked: derived
trigger: lane-stuck
trigger_key: c296e25054e7e841
inferred_deps: [T-8291]
inferred_why: T-8291: named in its request
---
# FIX: T-8291's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8291's lane stopped for good, and the runner won't resume it
> lane stuck: T-8291
> CONTEXT: lane ~/.claude/foreman.lanes/T-8291 at af66d4fc4c13 holds its work. Its last reasons: - 2026-11-30T11:11:42Z blocked: T-5585 is not done: its lead-token target (at most a third of the 1.6M median per lane, 7 days, n=291) is unmet and no lever is chosen; the always-loaded bytes are about 20 KB (5-6k tokens per call), a small share of the 8.1M cache read. T-7399 (always-loaded bars in lead-context-budget.json, gated by fm doctor) is done in this lane. Step 1's ratchet fields (rules,…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8291: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:22Z created
## Follow-ups captured
