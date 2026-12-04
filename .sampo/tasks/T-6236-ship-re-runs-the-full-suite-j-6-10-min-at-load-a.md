---
id: T-6236
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T07:04:53Z
updated: 2026-11-27T04:24:50Z
asked: derived
inferred_deps: [T-6184]
inferred_why: T-6184: named in its request
batched_in: T-6714
verified: weak
unproven: [meaning]
---
# Ship re-runs the full suite (-j 6, ~10 min at load) after every land while the baseline…
## Raw request
> Ship re-runs the full suite (-j 6, ~10 min at load) after every land while the baseline is known red (refused 00:23, 01:04 on the same 25 classes, 'baseline already open as T-6184'): with an open baseline task, the ship first runs only the last refusal's red classes on the new tip (seconds) and stops there if any is still red; the full suite runs only once they pass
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
none: no doc names the ship's full-suite rerun; the change is in release.py's ship path and its test
## Verification evidence
- (audit intent) `the batch's one fm-reviewer pass (intent, adversary, edge), before the fixes; no finding named the ship change, and the batch was not re-reviewed after the fixes` → ok: no finding named the ship's red-first rerun [tree 719cc5dd6b77] (2026-11-27T04:24:48Z)
- (audit edge) `the batch's one fm-reviewer pass (intent, adversary, edge), before the fixes; no finding named the ship change, and the batch was not re-reviewed after the fixes` → ok: the open-baseline test covers a fresh red record and the suite waiting on the red classes [tree 719cc5dd6b77] (2026-11-27T04:24:48Z)
## Log
- 2026-11-23T07:04:53Z created
- 2026-11-26T01:50:39Z batched into T-6714
- 2026-11-27T04:24:50Z done
## Follow-ups captured
## Lessons
- A baseline that is known red needs its own red classes run first; the full suite is the slow path and waits for them
