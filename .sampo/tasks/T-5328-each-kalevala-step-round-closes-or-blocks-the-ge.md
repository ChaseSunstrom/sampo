---
id: T-5328
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala_giant.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_giant_run.py]
depends_on: [T-5325, T-5014, T-3843]
source: user
created: 2026-11-19T06:13:55Z
updated: 2026-11-26T01:51:22Z
parent: T-4337
big_key: c5
big_sig: 7aadaae8
harness_plan: big
batched_in: T-6796
---
# Each kalevala step round closes or blocks the generation's milestones
## Raw request
> Child c5 of T-4337 (A generation is a GIANT task): Each kalevala step round closes or blocks the generation's milestones
## Interpretation
T-4337's Design, the interfaces this child touches:
- decision: plan and check at gen: T-5014 (in flight) writes the GIANT with Design, one XL milestone per tower and Integration (sampo kalevala select N), passing big check; the id goes on the gen record as giant (plugin/lib/sampo/kalevala_giant.py giant_task, kalevala._giant_for)
- decision: LANDED_FLOOR 0.6 in kalevala.py: select N refuses (ValueError naming the share and the milestones that can still land) while the share is under it and a milestone can still land (open and not blocked: its tower neither paused nor stalled); gen N+1 already waits for select N (kalevala.py gen, the not selected yet refusal), so a generation never opens past one under the floor while any of its milestones can still land; a gen judged under the floor keeps its share on the record and generation-landed-share --min 0.6 shows it
- note: external dependencies per child: c1 T-5014; c5 T-5014, T-3843; c2 T-5014; c3 T-5014, T-5025, T-5037; c6 T-5037, T-3843; c4 T-5005, T-4336. T-5037 and T-3843 (lanes) rewrite kalevala.select, kalevala.step and plugin/tests/test_kalevala.py; c6 updates the existing select tests there, which select right after gen and would meet the floor
## Assumptions (confidence)
## Acceptance criteria
- [ ] a step round with a fake runner closes the milestone whose tower graded a new exam run (a Log line naming the run and its closed count, a kalevala_milestone event, no task_done event), leaves one whose tower did not, blocks one whose tower is paused or stalled with the reason and returns it to planned once the tower runs again, retries expand for a GIANT with no milestones, and a dry run changes nothing — verify with `python3 plugin/tests/run.py test_kalevala_giant_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests first in plugin/tests/test_kalevala_giant_run.py  <- CURRENT
2. [ ] advance(p, rows) in kalevala_giant.py; kalevala.step calls it at the end of a round that is not a dry run and returns what it changed
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:55Z created
- 2026-11-19T06:20:22Z set depends_on=['T-5325', 'T-5014', 'T-3843']
- 2026-11-26T01:51:22Z batched into T-6796
## Follow-ups captured
