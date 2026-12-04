---
id: T-4962
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T07:57:30Z
updated: 2026-12-02T06:08:21Z
done_in: T-6764
---
# Lanes pile up unlanded: 49 lanes 5-12 days old hold commits nobody accepted, so they…
## Raw request
> Lanes pile up unlanded: 49 lanes 5-12 days old hold commits nobody accepted, so they never get a check and sampo next's land line never names them; and today's lane checks end 'cut off' (T-4921: --affected picked 1017 classes for a hub file, 80 ran in its fixed 1200 s deadline at load 27 on 8 cores), so a cut-off lane is held out of every train. Fix: next/selfcheck name orphaned lanes (commits not in trunk, no accept, older than a day) with a rebase-or-drop sweep; a check's deadline scales with its selection and the load, or checks queue one at a time when the box is loaded; builders are held while more than N lanes wait to land (finishing beats starting)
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
- 2026-11-18T07:57:30Z created
- 2026-11-26T01:51:05Z batched into T-6764
- 2026-12-02T06:08:21Z done in T-6764 (batch)
## Follow-ups captured
