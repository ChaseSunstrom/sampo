---
id: T-10133
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:17:36Z
updated: 2026-12-03T17:48:22Z
asked: derived
trigger: lane-stuck
trigger_key: c37ce8ea6562d406
inferred_deps: [T-8403]
inferred_why: T-8403: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-8403's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8403's lane stopped for good, and the runner won't resume it
> lane stuck: T-8403
> CONTEXT: lane ~/.claude/foreman.lanes/T-8403 at 8daf71013000 holds its work. Its last reasons: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-8403 fix round 1, two serve.py edits blocked by a lease (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8403: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:17:36Z created
- 2026-12-03T17:48:22Z dropped: stale: T-8403 is active again (updated 2026-12-03T14:21Z), no longer stuck
## Follow-ups captured
