---
id: T-5002
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-5001]
source: user
created: 2026-11-18T20:14:57Z
updated: 2026-11-26T01:50:13Z
inferred_deps: [T-3740]
inferred_why: T-3740: named in its request
batched_in: T-6665
---
# Custom panels on the live Board: snapshot field and cadence refresh (slice of T-3740)
## Raw request
> Custom panels on the live Board: snapshot field and cadence refresh (slice of T-3740)
## Interpretation
Reading 1 (chosen): live.board(p) adds a "custom" list (id, title, svg, at) from custompanels.collect(p), which T-5001 provides and which caches each panel per its cadence; the snapshot cache plus the existing background refresh (_stale) re-run it, no new thread. Reading 2 (ruled out): a separate /custom endpoint polled by board.js, because the criteria name snapshot.board.custom and board.js is held by another lane.
## Assumptions (confidence)
## Acceptance criteria
- [ ] snapshot.board.custom carries each custom panel's svg at its cadence and the live server refreshes it — verify with `python3 plugin/tests/run.py test_live`
## Non-goals
## Approach (options → choice → why)
1) use what exists: live.board() wraps b.collect(p) and adds custom=custompanels.collect(p) in try/except (empty list on failure); cadence lives in custompanels cache so a snapshot rebuild only redraws due panels; likely outcome: ~25 lines in live.py plus a test with custompanels.collect mocked. 2) do less: add the field only, no refresh test, fails if the criteria need cadence refresh proven. 3) refresh via a new server thread, fails if it duplicates _stale and costs idle CPU. Choice 1 (90%): smallest change reusing the snapshot cache.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test in plugin/tests/test_live.py  <- CURRENT
2. [ ] live.py board() adds custom via custompanels
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-18T20:14:57Z created
- 2026-11-18T20:15:07Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_live`
- 2026-11-18T20:15:17Z set depends_on=['T-5001']
- 2026-11-26T01:50:13Z batched into T-6665
## Follow-ups captured
