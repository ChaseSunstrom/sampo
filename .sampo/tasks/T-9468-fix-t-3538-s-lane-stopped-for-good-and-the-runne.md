---
id: T-9468
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:43:10Z
updated: 2026-12-01T15:43:10Z
asked: derived
trigger: lane-stuck
trigger_key: 1d4fbde593998194
inferred_deps: [T-3538]
inferred_why: T-3538: named in its request
---
# FIX: T-3538's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-3538's lane stopped for good, and the runner won't resume it
> lane stuck: T-3538
> CONTEXT: lane ~/.claude/foreman.lanes/T-3538 at 63a268021db5 holds its work. Its last reasons: the land parked the lane: merge_conflict; its andon: - 2026-11-30T19:11:44Z blocked: the land parked the lane: merge_conflict; its andon: # ANDON: plugin/lib/fmguard.py is leased by T-4151 (session e43fecc5) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at ca835e8e164b, changes needed: waiting for the builder's ne…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-3538: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:43:10Z created
## Follow-ups captured
