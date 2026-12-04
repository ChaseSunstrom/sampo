---
id: T-6325
type: SECURITY
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/trials.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/lane_preview.py]
depends_on: []
source: user
created: 2026-11-25T08:38:10Z
updated: 2026-11-29T23:25:39Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_trials.py -q, python3 -m pytest plugin/tests/test_train.py -q, python3 -m pytest plugin/tests/test_lanes.py -q]
batched_in: T-8307
---
# Trial merges run from the main checkout still execute the repo's merge drivers (a .gitattributes merge= attribute): train.py:664, lanes.py:7046, selfgate.py:89 and lane_preview.py:40. Route each through the driver-emptying path T-6303 uses (_g / core._DRIVEN_READS); and check the lane-side merge-tree callers (lanes.py ~6382, ~6730), where an emptied driver must report a conflict, never resolve it silently
## Raw request
> Trial merges run from the main checkout still execute the repo's merge drivers (a .gitattributes merge= attribute): train.py:664, lanes.py:7046, selfgate.py:89 and lane_preview.py:40. Route each through the driver-emptying path T-6303 uses (_g / core._DRIVEN_READS); and check the lane-side merge-tree callers (lanes.py ~6382, ~6730), where an emptied driver must report a conflict, never resolve it silently
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] no trial merge or merge-tree in train, lanes, selfgate or lane_preview runs a repo merge driver, and a driver-attributed conflict is still reported as a conflict — verify with `python3 plugin/tests/run.py test_train test_lanes -k NoMergeDrivers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: NoMergeDrivers red on trunk (a driver writing a marker file runs)  <- CURRENT
2. [ ] route the four main-checkout callers through the driver-emptying path; check the lane-side merge-tree conflict detection with an emptied driver
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T08:38:10Z created
- 2026-11-27T12:25:27Z planning pass: scope plugin/lib/sampo/trials.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/lane_preview.py
- 2026-11-29T23:25:39Z batched into T-8307
## Follow-ups captured
