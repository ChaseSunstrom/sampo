---
id: T-9522
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:30Z
updated: 2026-12-01T15:45:30Z
asked: derived
trigger: lane-stuck
trigger_key: dde90bad8b4b329f
inferred_deps: [T-6852]
inferred_why: T-6852: named in its request
---
# FIX: T-6852's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6852's lane stopped for good, and the runner won't resume it
> lane stuck: T-6852
> CONTEXT: lane ~/.claude/foreman.lanes/T-6852 at e8af6d6206d3 holds its work. Its last reasons: - 2026-11-28T05:12:53Z blocked: T-6456 can't be finished as written: _replay_rows does not exist in plugin/, there is no test_rune module and no ReplayReadsTowerNamedExams test; rune.py:49-50 is root()/home() and the tower exam readers already use home(p). T-6455 is green with no code change: two regression tests (ReplayCapKeepsNewest, uncommitted in plugin/tests/test_yardstick.py) pass on the ba…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6852: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:30Z created
## Follow-ups captured
