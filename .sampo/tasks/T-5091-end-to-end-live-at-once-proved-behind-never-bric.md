---
id: T-5091
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_live_at_once.py, docs/live-at-once.md]
depends_on: [T-5087, T-5089, T-5090, T-5040, T-5042, T-5005, T-5007]
source: user
created: 2026-11-19T06:10:16Z
updated: 2026-11-26T01:51:09Z
parent: T-4308
big_key: c10
big_sig: 0b6832b3
harness_plan: big
batched_in: T-6772
---
# End to end: live at once, proved behind, never bricked
## Raw request
> Child c10 of T-4308 (Live at once, proved behind): End to end: live at once, proved behind, never bricked
## Interpretation
T-4308's Design, the interfaces this child touches:
- none names its files: read T-4308's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] in a fixture project a check-green lane that breaks a test outside its reach lands live through the front gate, the behind run goes red and reverts exactly its merge, ship _verified offers no pass for the red head, and a broken library on the live tree leaves the hook answering from the green ref; the docs page names the modes, the ref and the load order the code uses — verify with `python3 plugin/tests/run.py test_live_at_once`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] build the fixture from the train and post-merge test helpers with fake check commands; run the train, pm_run and the hook in order  <- CURRENT
2. [ ] write docs/live-at-once.md: front, behind, revert, green ref, load order, switches
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:16Z created
- 2026-11-19T06:18:02Z set depends_on=['T-5087', 'T-5089', 'T-5090', 'T-5040', 'T-5042', 'T-5005', 'T-5007']
- 2026-11-26T01:51:09Z batched into T-6772
## Follow-ups captured
