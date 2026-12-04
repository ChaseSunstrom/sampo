---
id: T-9538
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:10Z
updated: 2026-12-03T17:40:48Z
asked: derived
trigger: lane-stuck
trigger_key: 2e1beb4969bb3881
inferred_deps: [T-8155]
inferred_why: T-8155: named in its request
---
# FIX: T-8155's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8155's lane stopped for good, and the runner won't resume it
> lane stuck: T-8155
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-a94fe157e96dcc442 at a096b67914a8 holds its work. Its last reasons: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (intent): MEDIUM plugin/tests/test_guard.py:3891 No StateEnvCd test uses a relative static cd (every cd is the absolute self.scripts), so the new relative-cd branch in _c / (intent): LOW plugin/lib/fmguard.py:8817 Beyond the requested fix, the diff adds unasked verdict changes, for example any `..` i…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8155: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:10Z created
- 2026-12-03T17:40:48Z dropped: stale: T-8155 is active again (2026-12-03T14:25Z), not blocked
## Follow-ups captured
