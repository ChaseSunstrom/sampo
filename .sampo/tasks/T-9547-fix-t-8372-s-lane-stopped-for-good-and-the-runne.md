---
id: T-9547
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:40Z
updated: 2026-12-01T15:46:40Z
asked: derived
trigger: lane-stuck
trigger_key: b39b45e9f3fa0776
inferred_deps: [T-6343, T-8372]
inferred_why: T-6343: named in its request; T-8372: named in its request
---
# FIX: T-8372's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8372's lane stopped for good, and the runner won't resume it
> lane stuck: T-8372
> CONTEXT: lane ~/.claude/foreman.lanes/T-8372 at ff86b92f2ec2 holds its work. Its last reasons: - 2026-11-30T07:14:05Z blocked: Cannot be finished on this base: criterion 3 (test_setup -k agenttools) and criterion 5 (test_security -k every_c_spawn) have no test to run. The agenttools test is absent from plugin/tests (grep: 0 matches). every_c_spawn exists only on the unmerged T-6343 branch (commit 6588c764c9 on worktree-agent-a63421468a355fa1b), and its -I invariant is owned by T-6343. Crit…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8372: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:40Z created
## Follow-ups captured
