---
id: T-10138
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:18:43Z
updated: 2026-12-03T17:48:31Z
asked: derived
trigger: lane-stuck
trigger_key: 44dc4ba6d0b40cbf
inferred_deps: [T-9085]
inferred_why: T-9085: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-9085's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-9085's lane stopped for good, and the runner won't resume it
> lane stuck: T-9085
> CONTEXT: lane ~/.claude/foreman.lanes/T-9085 at f179b3782914 holds its work. Its last reasons: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-9085 review findings I could not read (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at f179b3782914, chan…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-9085: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:18:43Z created
- 2026-12-03T17:48:31Z dropped: stale: T-9085 is active again (updated 2026-12-03T14:25Z), no longer stuck
## Follow-ups captured
