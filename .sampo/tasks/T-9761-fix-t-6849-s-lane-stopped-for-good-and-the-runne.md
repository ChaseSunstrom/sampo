---
id: T-9761
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:29:04Z
updated: 2026-12-02T00:29:04Z
asked: derived
trigger: lane-stuck
trigger_key: 8d42a22fd8ade292
inferred_deps: [T-6849]
inferred_why: T-6849: named in its request
---
# FIX: T-6849's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6849's lane stopped for good, and the runner won't resume it
> lane stuck: T-6849
> CONTEXT: lane ~/.claude/foreman.lanes/T-6849 at 907f269ff1e0 holds its work. Its last reasons: - 2026-11-30T21:51:45Z blocked: all eight batch classes pass on the merged tree (907f269ff1) and the close gates are met except one: the capability miss keyed on a previous session's 7-file 'python3 -m pytest' command. pytest is present (uv tool) and that command ran 664 passed, 2 failed: test_guard.PluginChanges ('fm run --service=$S' → plugin, test wants system) and test_guard.DataPythonAfter (…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6849: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:29:04Z created
## Follow-ups captured
