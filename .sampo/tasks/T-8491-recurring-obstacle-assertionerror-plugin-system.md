---
id: T-8491
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T01:19:26Z
updated: 2026-12-03T17:33:06Z
asked: derived
---
# Recurring obstacle: assertionerror: 'plugin' != 'system' (met 3 times, no known fix):…
## Raw request
> Recurring obstacle: assertionerror: 'plugin' != 'system' (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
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
- 2026-11-30T01:19:26Z created
- 2026-12-03T17:33:06Z dropped: stale: the 'plugin' != 'system' assertion is test_guard test_plugin_mcp_and_config_changes_need_the_users_yes (same as dropped T-8476); passes alone on trunk now
## Follow-ups captured
