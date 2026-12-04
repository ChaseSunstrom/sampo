---
id: T-10453
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:21Z
updated: 2026-12-03T16:58:22Z
asked: derived
---
# Trunk-red auto-bisect by default with a probe budget, filing the culprit lane as a FIX
## Raw request
> Trunk-red auto-bisect by default with a probe budget, filing the culprit lane as a FIX
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A red post-merge on a fixture repo with three merged lanes names the first bad lane in a FIX within the probe cap; over the cap it files the red with the reason 'probe budget' — verify with `python3 plugin/tests/run.py test_lanes -k TrunkRedBisect`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add failing test_lanes.TrunkRedBisect: fixture repo, three merged lanes, one bad; _pm_trunk_red files a FIX naming the first bad lane; a cap of 0 files the red noting 'probe budget'  <- CURRENT
2. [ ] In _pm_trunk_red call cli.first_bad (via a shared helper from cli._bisect) between the last green and sha under a probe-count cap, filing the Regression FIX naming the lane; over the cap keep the plain trunk-red file with the reason
3. [ ] Run test_lanes and test_train affected classes; sampo check --affected
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:58:21Z created
## Follow-ups captured
