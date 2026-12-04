---
id: T-9545
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:33Z
updated: 2026-12-03T17:40:28Z
asked: derived
trigger: lane-stuck
trigger_key: e45b8e719ef982df
inferred_deps: [T-8339, T-8486, T-8628, T-8631]
inferred_why: T-8339: named in its request; T-8486: named in its request; T-8628: named in its request; T-8631: named in its request
---
# FIX: T-8339's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8339's lane stopped for good, and the runner won't resume it
> lane stuck: T-8339
> CONTEXT: lane ~/.claude/foreman.lanes/T-8339 at ea8e463860a9 holds its work. Its last reasons: - 2026-11-30T06:06:02Z blocked: Batch done in the lane, but test_hooks and test_lanes are red on the base commit ea8e463860 too: test_hooks PluginPins/StopOnlyWaits (3 tests) and test_lanes BaseTree, TaskBase, LaneRecovery, BriefOversizeRefused (T-8486 covers the last). Verified by swapping base hooks.py in: same failures. Filed as T-8628..T-8631 (red classes and two gate follow-ups). Steps 1, 2,…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8339: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:33Z created
- 2026-12-03T17:40:28Z dropped: stale: T-8339 lane removed and task unblocked (status planned) 2026-12-03, so the stuck-lane condition is gone
## Follow-ups captured
