---
id: T-9514
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:10Z
updated: 2026-12-03T17:40:17Z
asked: derived
trigger: lane-stuck
trigger_key: cfdaa3811d2c62a2
inferred_deps: [T-6799, T-8486]
inferred_why: T-6799: named in its request; T-8486: named in its request
---
# FIX: T-6799's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6799's lane stopped for good, and the runner won't resume it
> lane stuck: T-6799
> CONTEXT: lane ~/.claude/foreman.lanes/T-6799 at 02125930595c holds its work. Its last reasons: - 2026-11-30T03:34:33Z blocked: Steps 1-5 green (fresh evidence). Steps 6-8 not closable here: (a) test_lanes (criteria for T-5783/5784) red on 2 tests, BriefOversizeRefused (same class as open T-8486) and LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone, not proven pre-existing; (b) T-5785 checks test_hooks.StopOnlyWaits (2 tests) red, which …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6799: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:10Z created
- 2026-12-03T17:40:17Z dropped: stale: T-6799 lane removed and task unblocked 2026-12-03T13:41 (planned again); the stuck condition is gone
## Follow-ups captured
