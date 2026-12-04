---
id: T-10354
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-03T12:54:11Z
updated: 2026-12-03T12:54:11Z
asked: derived
---
# T-10249 follow-up (LOW maintainer): plugin/tests/test_private_sink_inventory.py:290 and…
## Raw request
> T-10249 follow-up (LOW maintainer): plugin/tests/test_private_sink_inventory.py:290 and :306 STATE_HELPERS lists sv.unit_dir for sentinel.py, matching only while sentinel.py imports serve as sv; renaming the alias fails the test loudly, not silently. The state=() defaults take a tuple although callers pass sets, and dotted in local_fns can only match a bare name. Cosmetic.
> (a follow-up captured on T-10249)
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
- 2026-12-03T12:54:11Z created
## Follow-ups captured
