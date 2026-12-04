---
id: T-9550
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:49Z
updated: 2026-12-03T17:41:30Z
asked: derived
trigger: lane-stuck
trigger_key: 7b9d3864d9082e6b
inferred_deps: [T-8397]
inferred_why: T-8397: named in its request
---
# FIX: T-8397's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8397's lane stopped for good, and the runner won't resume it
> lane stuck: T-8397
> CONTEXT: lane ~/.claude/foreman.lanes/T-8397 at ff86b92f2ec2 holds its work. Its last reasons: - 2026-11-30T06:41:02Z blocked: Both batched items are fixed and their step tests pass (T-7180: mkstemp+fdopen write detected, target = mkstemp dir; T-7183: fm new scaffold writes repo-bound by repo_root and listed in REVIEWED_UNROUTED). The class gates stay red at HEAD and are not caused by this change: test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed fails on custo…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8397: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:49Z created
- 2026-12-03T17:41:30Z dropped: stale: T-8397 lane removed and task unblocked (status planned) 2026-12-03
## Follow-ups captured
