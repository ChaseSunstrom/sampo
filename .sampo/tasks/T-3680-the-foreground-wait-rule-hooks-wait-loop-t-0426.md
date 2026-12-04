---
id: T-3680
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T17:47:04Z
updated: 2026-11-26T01:50:13Z
batched_in: T-6664
---
# The foreground-wait rule (hooks._wait_loop, T-0426) refused a Monitor tool call whose…
## Raw request
> The foreground-wait rule (hooks._wait_loop, T-0426) refused a Monitor tool call whose script had a while/sleep loop ('PreToolUse:Monitor hook error … run it as a Monitor'): a Monitor is already backgrounded, so the rule must apply to Bash only; find which hook entry routes Monitor to it (hooks.json matchers don't name Monitor)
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
- 2026-11-07T17:47:04Z created
- 2026-11-26T01:50:13Z batched into T-6664
## Follow-ups captured
