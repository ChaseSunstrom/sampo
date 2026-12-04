---
id: T-10125
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:12:44Z
updated: 2026-12-02T17:12:44Z
asked: derived
trigger: lane-stuck
trigger_key: b2c16b3ff602ed21
inferred_deps: [T-9091]
inferred_why: T-9091: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-9091's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-9091's lane stopped for good, and the runner won't resume it
> lane stuck: T-9091
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-ac289e32b5ec82281 at 9054279c84ba holds its work. Its last reasons: - 2026-12-02T01:28:25Z blocked: Criterion 6 (whole-tree records shrink; hit rate before 19% and after) is not met: the fixes for the largest cause families are in (9054279c84: harmless -c values, the hit-rate line after a whole-suite run), but the after number needs about 150 suite runs, and the in-repo ls-files/status/diff/log reads still record the whole tree by design. Criteria 1-5 pass: test_…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-9091: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:12:44Z created
## Follow-ups captured
