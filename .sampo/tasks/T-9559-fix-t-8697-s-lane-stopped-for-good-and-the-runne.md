---
id: T-9559
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:47:14Z
updated: 2026-12-01T15:47:14Z
asked: derived
trigger: lane-stuck
trigger_key: 9fbd7e979c13a621
inferred_deps: [T-8697]
inferred_why: T-8697: named in its request
---
# FIX: T-8697's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8697's lane stopped for good, and the runner won't resume it
> lane stuck: T-8697
> CONTEXT: lane ~/.claude/foreman.lanes/T-8697 at aae9d816aa3d holds its work. Its last reasons: the land parked the lane: merge_conflict; the pilot's findings: reviewed at b051e7a205a3, changes needed: waiting for the builder's next commit; conflict shape: same-line - 2026-12-01T00:03:08Z blocked: the land parked the lane: merge_conflict; the pilot's findings: reviewed at b051e7a205a3, changes needed: waiting for the builder's next commit; conflict shape: same-line (resumed 3 times by the q…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8697: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:47:14Z created
## Follow-ups captured
