---
id: T-10480
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T18:28:15Z
updated: 2026-12-03T18:28:20Z
asked: derived
dropped_as: mistake
---
# capture_once's key dedup never matches when the key is not a line of the text: trunk-red capture filed 12 duplicates
## Raw request
> capture_once's key dedup never matches when the key is not a line of the text: trunk-red capture filed 12 duplicates
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] capture_once with a key finds an earlier capture by a stored key hash (meta), so a repeat whose text does not hold the key as a line (classes written unsorted) joins it and files no second task — verify with `python3 plugin/tests/run.py test_trunk_red_capture -k KeyHash`
- [ ] trunk_red_file stamps meta trunk_red = the sorted class set on the task it files or joins, so lanes._pm_trunk_red's owner check and train._fix_open find it — verify with `python3 plugin/tests/run.py test_trunk_red_capture -k OwnerMeta`
- [ ] Existing key-line dedup, capture_once and trunk-red capture tests still pass — verify with `python3 plugin/tests/run.py test_trunk_red_capture && python3 plugin/tests/run.py test_triggers && python3 plugin/tests/run.py test_recovery_ladder`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing KeyHash and OwnerMeta tests in plugin/tests/test_trunk_red_capture.py first (unsorted classes called twice, with text that lacks the key line; a pre-change brief with only the key line still matches)  <- CURRENT
2. [ ] In eco.capture_once stamp meta capture_key (a hash of the key, set for every source) and match on it as well as the line; in eco.trunk_red_file set meta trunk_red to the sorted classes on the filed or joined task
3. [ ] Run test_trunk_red_capture, test_triggers, test_recovery_ladder, test_lane_train and the gates once at close
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T18:28:15Z created
- 2026-12-03T18:28:20Z dropped: filed by mistake: T-7746 is the existing task for this
## Follow-ups captured
