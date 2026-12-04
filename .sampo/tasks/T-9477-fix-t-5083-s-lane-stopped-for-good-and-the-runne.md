---
id: T-9477
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:43:35Z
updated: 2026-12-03T17:39:24Z
asked: derived
trigger: lane-stuck
trigger_key: 3f0061ec5a95ea15
inferred_deps: [T-5083]
inferred_why: T-5083: named in its request
---
# FIX: T-5083's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5083's lane stopped for good, and the runner won't resume it
> lane stuck: T-5083
> CONTEXT: lane ~/.claude/foreman.lanes/T-5083 at 1d6ed92556de holds its work. Its last reasons: the lane pilot gave up resolving its park; open findings: (intent): HIGH plugin/lib/sampo/lanes.py:7581 Nothing in the change computes the checks the front skipped or passes them to pm_record, so no merge ever gets a `behind` li / (intent): MEDIUM plugin/lib/sampo/lanes.py:8466 Acceptance criterion 2 says a red behind check marks the merge red and reverts it, but when the same check is already re…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5083: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:43:35Z created
- 2026-12-03T17:39:24Z dropped: stale: T-5083 is planned again (updated 2026-12-03T13:40), unblocked and back in the queue
## Follow-ups captured
