---
id: T-9500
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:35Z
updated: 2026-12-03T17:39:37Z
asked: derived
trigger: lane-stuck
trigger_key: 80f69819f0c00b9d
inferred_deps: [T-6646]
inferred_why: T-6646: named in its request
---
# FIX: T-6646's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6646's lane stopped for good, and the runner won't resume it
> lane stuck: T-6646
> CONTEXT: lane ~/.claude/foreman.lanes/T-6646 at c05af81ee72b holds its work. Its last reasons: - 2026-11-30T00:52:14Z blocked: Blocked on criterion 1 (T-3408): fm outcomes --questions --none --since 2026-11-04T00:02:00Z counts 1 AskUserQuestion from 2026-11-06 (T-3163), an append-only event; it can't pass without rewriting history or moving the window, which I won't do. Steps 2-8 are green (evidence recorded: test_exam, test_genesis, test_ship 80 tests, test_setup, test_find). The T-3408 n…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6646: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:35Z created
- 2026-12-03T17:39:37Z dropped: stale: T-6646 lane removed and task unblocked 2026-12-03T08:29 (planned again); the stuck condition is gone
## Follow-ups captured
