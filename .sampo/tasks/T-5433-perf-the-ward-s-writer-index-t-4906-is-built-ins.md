---
id: T-5433
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-21T15:27:54Z
updated: 2026-11-26T01:51:24Z
batched_in: T-6800
---
# PERF: the Ward's writer index (T-4906) is built inside the PreToolUse hook on a cold…
## Raw request
> PERF: the Ward's writer index (T-4906) is built inside the PreToolUse hook on a cold cache: 4.3 s CPU idle, 6.8 s under load, paid by the first interpreter command naming Sampo after any change under plugin/lib/sampo (each lane commit is a new stamp). Build it off the hook path (prebuilt at commit/land/session start, or per-module stamps so one changed file re-reads one module) and gate the hook-path cost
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
- 2026-11-21T15:27:54Z created
- 2026-11-26T01:51:24Z batched into T-6800
## Follow-ups captured
