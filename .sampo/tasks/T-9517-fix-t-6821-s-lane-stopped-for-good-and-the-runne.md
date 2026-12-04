---
id: T-9517
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:17Z
updated: 2026-12-03T17:40:21Z
asked: derived
trigger: lane-stuck
trigger_key: 7bd38ae09c60eba0
inferred_deps: [T-6821]
inferred_why: T-6821: named in its request
---
# FIX: T-6821's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6821's lane stopped for good, and the runner won't resume it
> lane stuck: T-6821
> CONTEXT: lane ~/.claude/foreman.lanes/T-6821 at ea8e463860a9 holds its work. Its last reasons: - 2026-11-30T06:02:01Z blocked: Steps 1-6 are built and evidenced. Steps 7 (T-6414 bench replay) and 8 (T-6420 S-task fast path) are not built: they need new session paths, and their measured targets need live Claude runs, which the no-Claude-bench rule bars without the user's call (decisions recorded). Also red: test_lanepilot ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero prin…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6821: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:17Z created
- 2026-12-03T17:40:21Z dropped: stale: T-6821 lane removed and task unblocked 2026-12-03T13:42 (planned again); the stuck condition is gone
## Follow-ups captured
