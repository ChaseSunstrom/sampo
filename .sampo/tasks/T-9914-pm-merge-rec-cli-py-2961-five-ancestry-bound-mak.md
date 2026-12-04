---
id: T-9914
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T05:30:33Z
updated: 2026-12-03T18:04:58Z
asked: derived
---
# _pm_merge_rec (cli.py:2961): five-ancestry bound makes a missed merge return None;…
## Raw request
> _pm_merge_rec (cli.py:2961): five-ancestry bound makes a missed merge return None; document the bound or count only containing records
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
- 2026-12-02T05:30:33Z created
- 2026-12-03T18:04:58Z dropped: done on trunk: the five-record bound is documented in cli.py _pm_merge_rec (comment at line ~3004: only the newest PM_LOOK in-window records are checked, each an ancestry git read; PM_LOOK=5 at cli.py:2937) and pinned by test_land_settle.py:229-246 (anc.call_count == PM_LOOK)
## Follow-ups captured
