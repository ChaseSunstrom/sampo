---
id: T-10449
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:45Z
updated: 2026-12-03T16:57:47Z
asked: derived
---
# Per-train stage breakdown in flowreport plus one JSON of the mined metrics, each pinned to its ledger event kind
## Raw request
> Per-train stage breakdown in flowreport plus one JSON of the mined metrics, each pinned to its ledger event kind
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A fixture ledger gives flowreport a per-train breakdown keyed on the train list of lane_merge events (wait, gate, land seconds), and outcomes writes one JSON of the mined metrics (exception rate, gated share, review tips, trunk-red age, lead spend share), each carrying the ledger event kind it reads; the two lead-time definitions (board part_train builder launch to merge vs flowreport stage sums) are named in the output — verify with `python3 plugin/tests/run.py test_outcomes -k MinedMetrics`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write red MinedMetrics tests in plugin/tests/test_outcomes.py on a fixture ledger: per-train rows, JSON keys with source event kinds, both lead-time names  <- CURRENT
2. [ ] Add flowreport per-train breakdown (lane_merge train list, lane_train_* events) in plugin/lib/sampo/flowreport.py
3. [ ] Add outcomes mined-metrics JSON writer (daily, reusing gate_report and the eco trunk-red age) and run the tests green
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:57:45Z created
## Follow-ups captured
