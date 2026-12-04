---
id: T-5116
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure_cpu.py]
depends_on: [T-5113, T-5005, T-5202]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-26T01:51:11Z
parent: T-4312
big_key: measure
big_sig: f1bddf1e
harness_plan: big
batched_in: T-6775
---
# sampo measure cpu-at-100
## Raw request
> Child measure of T-4312 (Ten percent CPU at a hundred agents): sampo measure cpu-at-100
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: relied on, in a lane: T-5028 hot read verbs (status, task list, queue) in PROMISES; T-5030 plugin/native/DECISIONS.json and test_native_decisions, the Rust decision ledger; T-4137 the live hook bench's runner flake (a runner factor); T-5000 hook caches skip fsync (write_atomic durable=False); T-4988 agents' scopes yield the CPU (cpu.idle, sampo cpu idle); T-5005 plugin/lib/sampo/measure.py and its MEASURES registry
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo measure cpu-at-100 prints the forecast's % of the machine at 100 agents over the window and exits 1 above --max or with no rows, and T-5005's two measures keep their ledger reader, minutes and verdicts — verify with `python3 plugin/tests/run.py test_measure_cpu test_measure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_measure_cpu with fixture rows, then a reader and a unit on each MEASURES row and the cpu-at-100 row reading cpuforecast.forecast  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-19T06:18:11Z set depends_on=['T-5113', 'T-5005', 'T-5202']
- 2026-11-26T01:51:11Z batched into T-6775
## Follow-ups captured
- [ ] FIX: FIX: measure returns 0 for a read that stopped short of its window with no bound, though its verdict says the read is not a verdict (measure.py cmd_measure; predates T-5323, shared with accept-to-live; T-5323 review) (f-552296ce discovered)
