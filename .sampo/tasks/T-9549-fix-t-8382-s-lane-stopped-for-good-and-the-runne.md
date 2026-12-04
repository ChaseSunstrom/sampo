---
id: T-9549
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:47Z
updated: 2026-12-03T17:40:49Z
asked: derived
trigger: lane-stuck
trigger_key: 7dc9c15432a276fc
inferred_deps: [T-8382]
inferred_why: T-8382: named in its request
---
# FIX: T-8382's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8382's lane stopped for good, and the runner won't resume it
> lane stuck: T-8382
> CONTEXT: lane ~/.claude/foreman.lanes/T-8382 at ff86b92f2ec2 holds its work. Its last reasons: - 2026-11-30T07:11:45Z blocked: Close gates red on pre-existing tests, identical on base ff86b92f2e: test_core.LazyPatterns; test_builder.Contract.test_lane_rm_ignores_tool_caches; test_hooks.StopOnlyWaits (2 tests). Reds tracked as T-8691 and T-6147 follow-up. Fixes in the worktree, uncommitted: escalable() gate in plugin/lib/sampo/fixes.py plus 2 tests in test_fixes.py (22/22 green). Six taught…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8382: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:47Z created
- 2026-12-03T17:40:49Z dropped: stale: T-8397 lane removed and task unblocked (status planned) 2026-12-03
## Follow-ups captured
