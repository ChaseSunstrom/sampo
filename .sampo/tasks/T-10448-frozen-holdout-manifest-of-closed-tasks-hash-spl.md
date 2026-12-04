---
id: T-10448
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:45Z
updated: 2026-12-03T16:57:46Z
asked: derived
---
# Frozen holdout manifest of closed tasks, hash-split and kept out of briefs and recall
## Raw request
> Frozen holdout manifest of closed tasks, hash-split and kept out of briefs and recall
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] The holdout manifest of closed task ids is stable under reruns (same ids, same split) and recall plus the brief-time Related section never return a holdout task — verify with `python3 plugin/tests/run.py test_recall -k HoldoutManifest`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red tests in test_recall.HoldoutManifest: manifest stable across reruns and sorted, a done holdout id never in recall.recall hits or render, a train id still is  <- CURRENT
2. [ ] bench.holdout_manifest(p): closed task ids with bench.split_of == holdout, written atomically to state (holdout.json), merged append-only so a split never flips; cost.py eval_case/closure refreshes it
3. [ ] recall._brief_doc (and nearest_done) skip manifest ids, so focus-time Related never injects them; run test_recall and test_bench
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:57:45Z created
## Follow-ups captured
