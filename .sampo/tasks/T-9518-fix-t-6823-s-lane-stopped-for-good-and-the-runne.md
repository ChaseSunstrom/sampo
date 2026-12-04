---
id: T-9518
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:20Z
updated: 2026-12-03T17:40:25Z
asked: derived
trigger: lane-stuck
trigger_key: b9aa0beead277c5f
inferred_deps: [T-6823]
inferred_why: T-6823: named in its request
---
# FIX: T-6823's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6823's lane stopped for good, and the runner won't resume it
> lane stuck: T-6823
> CONTEXT: lane ~/.claude/foreman.lanes/T-6823 at f94dccc57a23 holds its work. Its last reasons: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; open findings: +19 more findings (sampo task show T-6823); its andon: - 2026-12-01T12:28:55Z blocked: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; open findings: +19 more findings (sampo task sh…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6823: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:20Z created
- 2026-12-03T17:40:25Z dropped: stale: T-6823 unblocked 2026-12-03T05:11 and active again in a new lane; the stuck condition is gone
## Follow-ups captured
