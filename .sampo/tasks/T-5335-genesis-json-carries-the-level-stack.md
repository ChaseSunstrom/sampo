---
id: T-5335
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/rune.py, plugin/tests/test_genesis_levels.py]
depends_on: [T-5332, T-5188]
source: user
created: 2026-11-19T06:14:02Z
updated: 2026-11-26T01:51:14Z
parent: T-4339
big_key: export
big_sig: 6aa9b942
harness_plan: big
batched_in: T-6781
---
# genesis.json carries the level stack
## Raw request
> Child export of T-4339 (Depth): genesis.json carries the level stack
## Interpretation
T-4339's Design, the interfaces this child touches:
- decision: the live knobs are read where the process uses them: step takes k when --k is not given, share(p) gives its fraction of the day cap (share() with no argument stays as today for rune._kalevala, rune.py:1263), the capabilities writer takes caps_max (kalevala.py:499), and the exam run command a blocked stage names carries --model with the stage model; with no live setup each is as today
## Assumptions (confidence)
## Acceptance criteria
- [ ] the kalevala block of genesis.json carries levels from the journal (level, round, last choice or not enough signal, spent of its share, sessions, compactions), absent below depth 3, and a damaged or torn journal never breaks the export — verify with `python3 plugin/tests/run.py test_genesis_levels`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first; rune._kalevala (rune.py:1227) adds the levels block from kalevala_journal.rows and across  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:14:02Z created
- 2026-11-19T06:20:24Z set depends_on=['T-5332', 'T-5188']
- 2026-11-26T01:51:14Z batched into T-6781
## Follow-ups captured
