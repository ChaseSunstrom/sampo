---
id: T-10132
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:17:24Z
updated: 2026-12-03T17:48:19Z
asked: derived
trigger: lane-stuck
trigger_key: f4b95d21a2c0d5a5
inferred_deps: [T-8374, T-9029]
inferred_why: T-8374: named in its request; T-9029: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-8374's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8374's lane stopped for good, and the runner won't resume it
> lane stuck: T-8374
> CONTEXT: lane ~/.claude/foreman.lanes/T-8374 at 06a9e57269f0 holds its work. Its last reasons: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-9029 review finding (intent, lanes.py _stale_stamp): restore the land-based expiry? (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pi…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8374: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:17:24Z created
- 2026-12-03T17:48:19Z dropped: stale: T-8374 is active (2026-12-03T14:22Z) and T-9029 is planned (2026-12-03T15:04Z), no longer stuck
## Follow-ups captured
