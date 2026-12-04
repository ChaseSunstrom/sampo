---
id: T-3640
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T10:03:59Z
updated: 2026-12-01T04:17:15Z
done_in: T-6649
---
# Lanes that add a new plugin/lib/sampo/X.py keep missing the plugin/lib/fmX.py alias shim…
## Raw request
> FIX: lanes that add a new plugin/lib/sampo/X.py keep missing the plugin/lib/fmX.py alias shim (T-3592 cpu, T-3499 fits, 2026-11-07), found only at merge by test_docs/test_rename_aliases; make the affected map pull test_docs and test_rename_aliases for any added file under plugin/lib/sampo (or have a doctor --repair write the 4-line shim), so a builder's own affected run catches it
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
- 2026-11-07T10:03:59Z created
- 2026-11-26T01:50:04Z batched into T-6649
- 2026-12-01T04:17:15Z done in T-6649 (batch)
## Follow-ups captured
