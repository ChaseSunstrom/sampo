---
id: T-9725
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:57:36Z
updated: 2026-12-03T17:41:36Z
asked: derived
trigger: lane-stuck
trigger_key: dd4514722f224144
inferred_deps: [T-5960]
inferred_why: T-5960: named in its request
---
# FIX: T-5960's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5960's lane stopped for good, and the runner won't resume it
> lane stuck: T-5960
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-a8449a4a4bf635ebb at 8da39222edc7 holds its work. Its last reasons: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (intent): MEDIUM plugin/lib/fmguard.py:9230 Criterion 7 says a headless run's plain runner command passes the state-env guard 'in a lane of any clone', but _shipped_copy / (intent): MEDIUM plugin/lib/sampo/lanes.py:8828 Criterion 8 says a planted config.worktree or attributes driver refuses 'before a…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5960: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T22:57:36Z created
- 2026-12-03T17:41:36Z dropped: stale: T-5960 is active again, moved to a fresh lane and focused 2026-12-03; the stuck lane is gone
## Follow-ups captured
