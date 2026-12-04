---
id: T-10107
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:08:52Z
updated: 2026-12-03T17:50:07Z
asked: derived
trigger: lane-stuck
trigger_key: 30edb88981f491ef
inferred_deps: [T-10009]
inferred_why: T-10009: named in its request
---
# FIX: T-10009's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-10009's lane stopped for good, and the runner won't resume it
> lane stuck: T-10009
> CONTEXT: lane ~/.claude/foreman.lanes/T-10009 at ab949f7b213f holds its work. Its last reasons: - 2026-12-02T11:58:56Z blocked: Kept patch is commit ab949f7b21 on foreman/T-10009, green on T-9691's accepted tip c8a7ce379a. Step 1 says to compare it against trunk after T-9691 lands, and T-9691 is not on trunk yet (its close commit 088b01f556 is not in foreman/build). Landing now would carry T-9691's unlanded commits through this lane. Unblock: land T-9691, rebase foreman/T-10009 onto trunk, …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-10009: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:08:52Z created
- 2026-12-03T17:50:07Z dropped: stale: T-10009 landed on trunk (308517be43 Merge T-10009) and its saved patch is superseded by that lane's code; the T-9691 blocker no longer holds
## Follow-ups captured
