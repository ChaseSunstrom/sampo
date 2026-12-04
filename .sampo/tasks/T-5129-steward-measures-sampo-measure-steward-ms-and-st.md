---
id: T-5129
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_steward_measure.py]
depends_on: [T-5126, T-5005, T-5204]
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-11-26T01:51:12Z
parent: T-4315
big_key: measure
big_sig: bd12457a
harness_plan: big
batched_in: T-6777
---
# Steward measures: sampo measure steward-ms and steward-heldout
## Raw request
> Child measure of T-4315 (The steward): Steward measures: sampo measure steward-ms and steward-heldout
## Interpretation
T-4315's Design, the interfaces this child touches:
- relies on: T-5005 (in flight, lane, slice of T-4307) sampo measure: plugin/lib/sampo/measure.py, MEASURES registry of (events, since) -> values; today read() asks the ledger for land_train and ship_done only and cmd_measure prints minutes with --max and --min in minutes
- relies on: T-4314 (this milestone's depends_on) its child c3 gives measures their own unit in plugin/lib/sampo/measure.py; the measure child reuses that unit field when it has landed and adds it when not, plus the event kinds each measure reads
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo measure steward-ms --max 5 exits 1 on planted steward_exam events whose slowest head p50 is 8 ms and 0 at 2 ms, printing ms not minutes; steward-heldout --min reads the lowest head held-out score the same way; both are in MEASURES and accept-to-live still prints minutes — verify with `python3 plugin/tests/run.py test_steward_measure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/measure.py: each MEASURES entry names the ledger kinds it reads and its unit (the unit field T-4314 c3 adds, or added here if it has not landed); read() asks the ledger for those kinds; cmd_measure prints and bounds in the entry unit; two functions over steward_exam events  <- CURRENT
2. [ ] plugin/tests/test_steward_measure.py: planted events over and under each bound, an empty window, the minute measures unchanged
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-19T06:18:19Z set depends_on=['T-5126', 'T-5005', 'T-5204']
- 2026-11-26T01:51:12Z batched into T-6777
## Follow-ups captured
