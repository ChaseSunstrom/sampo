---
id: T-9852
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T02:32:15Z
updated: 2026-12-02T02:36:04Z
asked: derived
---
# FIX: test_every_ledger_cmd_is_written_through_cmd_for_log is red on trunk:…
## Raw request
> FIX: test_every_ledger_cmd_is_written_through_cmd_for_log is red on trunk: custompanels.py:496 shlex.split(args.cmd) writes a ledger cmd outside cmd_for_log (T-8444 left it alone; file untouched)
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
- 2026-12-02T02:32:15Z created
- 2026-12-02T02:36:04Z dropped: resolved in T-8444: custompanels _def_from added to the scan's raw_on_purpose (its argv runs raw)
## Follow-ups captured
