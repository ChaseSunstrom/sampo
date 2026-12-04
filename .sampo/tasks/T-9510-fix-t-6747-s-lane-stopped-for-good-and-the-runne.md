---
id: T-9510
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:00Z
updated: 2026-12-03T17:40:05Z
asked: derived
trigger: lane-stuck
trigger_key: aee6057afd218597
inferred_deps: [T-6747]
inferred_why: T-6747: named in its request
---
# FIX: T-6747's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6747's lane stopped for good, and the runner won't resume it
> lane stuck: T-6747
> CONTEXT: lane ~/.claude/foreman.lanes/T-6747 at 32c1da36af21 holds its work. Its last reasons: its builder stopped with nothing running in its lane for 0.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it - 2026-11-28T07:06:53Z blocked: close refused: the affected set is 637 of 752 test files (94% of recorded time), so the close needs a full gate run; the run-worker may not run sampo check, and I did not waive it with --skip-a…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6747: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:00Z created
- 2026-12-03T17:40:05Z dropped: stale: T-6747 lane removed and task unblocked 2026-12-03T06:17 (planned again); the stuck condition is gone
## Follow-ups captured
