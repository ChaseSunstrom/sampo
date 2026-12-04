---
id: T-10065
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-12-02T15:17:04Z
updated: 2026-12-02T15:17:04Z
asked: derived
---
# Speed note dropped on a clean diff: audit prep appends speed_note to pre_text, and the…
## Raw request
> Speed note dropped on a clean diff: audit prep appends speed_note to pre_text, and the pre part exists only with a mechanical finding (cli.py cmd_audit); same bug the T-8295 close check had. Carry it in the audit head, with a test on a docs-only hot-path diff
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
- 2026-12-02T15:17:04Z created
## Follow-ups captured
