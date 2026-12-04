---
id: T-9470
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:43:15Z
updated: 2026-12-03T17:39:07Z
asked: derived
trigger: lane-stuck
trigger_key: 0338978b2cc64fa5
inferred_deps: [T-3969]
inferred_why: T-3969: named in its request
---
# FIX: T-3969's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-3969's lane stopped for good, and the runner won't resume it
> lane stuck: T-3969
> CONTEXT: lane ~/.claude/foreman.lanes/T-3969 at 7f27706bf859 holds its work. Its last reasons: the land parked the lane: merge_conflict; its andon: - 2026-11-30T04:21:42Z blocked: the land parked the lane: merge_conflict; its andon: # ANDON: T-3969 merge of foreman/build conflicts in plugin/lib/sampo/train.py (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary (not accepted; its clean len…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-3969: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:43:15Z created
- 2026-12-03T17:39:07Z dropped: stale: T-3969 is active now (updated 2026-12-03), no longer stopped for good
## Follow-ups captured
