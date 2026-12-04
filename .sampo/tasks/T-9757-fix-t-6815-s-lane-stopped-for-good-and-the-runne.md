---
id: T-9757
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:28:53Z
updated: 2026-12-03T17:46:50Z
asked: derived
trigger: lane-stuck
trigger_key: ac1fd99f64026f06
inferred_deps: [T-6815]
inferred_why: T-6815: named in its request
---
# FIX: T-6815's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6815's lane stopped for good, and the runner won't resume it
> lane stuck: T-6815
> CONTEXT: lane ~/.claude/foreman.lanes/T-6815 at 9b074bd257d8 holds its work. Its last reasons: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its andon: # ANDON: scope of the idempotence check (callcards.py:257, :2544) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at 9b074bd257d8, changes needed: waiting for the builder's next commit the lane pilot left it at 'changes nee…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6815: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:28:53Z created
- 2026-12-03T17:46:50Z dropped: stale: T-6815 was unblocked 2026-12-03T13:42:31Z (status planned, lane removed)
## Follow-ups captured
