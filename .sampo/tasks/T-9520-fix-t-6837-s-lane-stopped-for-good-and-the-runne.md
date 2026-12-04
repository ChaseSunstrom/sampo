---
id: T-9520
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:25Z
updated: 2026-12-03T17:40:42Z
asked: derived
trigger: lane-stuck
trigger_key: aa6d53b1b8ca2415
inferred_deps: [T-5410, T-6837]
inferred_why: T-5410: named in its request; T-6837: named in its request
---
# FIX: T-6837's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6837's lane stopped for good, and the runner won't resume it
> lane stuck: T-6837
> CONTEXT: lane ~/.claude/foreman.lanes/T-6837 at 9357b03c286a holds its work. Its last reasons: - 2026-11-29T16:08:32Z blocked: Batch measurements and the review are done, but the close cannot pass: the T-6073 'ship' criterion is unmet. The lane commits (HEAD 9357b03c) are not on origin/main (bf42f7f2); the running ship pid 1835722 (T-5410, started 09:43) carries them and had not pushed at 10:08. A ship from this lane needs a publish grant. Also needed at close: --changelog. Per-class origi…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6837: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:25Z created
- 2026-12-03T17:40:42Z dropped: stale: T-6837 lane removed and task unblocked 2026-12-03T06:10 (planned again); the stuck condition is gone
## Follow-ups captured
