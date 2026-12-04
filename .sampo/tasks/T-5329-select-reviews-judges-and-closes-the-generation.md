---
id: T-5329
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_generation.py]
depends_on: [T-5326, T-5328, T-5014, T-5025, T-5037]
source: user
created: 2026-11-19T06:13:55Z
updated: 2026-11-26T01:51:22Z
parent: T-4337
big_key: c3
big_sig: ff1798ea
harness_plan: big
batched_in: T-6796
---
# Select reviews, judges and closes the generation's GIANT
## Raw request
> Child c3 of T-4337 (A generation is a GIANT task): Select reviews, judges and closes the generation's GIANT
## Interpretation
T-4337's Design, the interfaces this child touches:
- decision: expand at gen, right after the GIANT is made (c1); run by kalevala step rounds (c5); review at select N (c2); judge and close at select N (c3); the landed floor and the automatic select (c6); the Landed rows are T-5025's (in flight, plugin/lib/sampo/kalevala_landed.py landed, render, lineage_lines)
- decision: LANDED_FLOOR 0.6 in kalevala.py: select N refuses (ValueError naming the share and the milestones that can still land) while the share is under it and a milestone can still land (open and not blocked: its tower neither paused nor stalled); gen N+1 already waits for select N (kalevala.py gen, the not selected yet refusal), so a generation never opens past one under the floor while any of its milestones can still land; a gen judged under the floor keeps its share on the record and generation-landed-share --min 0.6 shows it
- note: external dependencies per child: c1 T-5014; c5 T-5014, T-3843; c2 T-5014; c3 T-5014, T-5025, T-5037; c6 T-5037, T-3843; c4 T-5005, T-4336. T-5037 and T-3843 (lanes) rewrite kalevala.select, kalevala.step and plugin/tests/test_kalevala.py; c6 updates the existing select tests there, which select right after gen and would meet the floor
## Assumptions (confidence)
## Acceptance criteria
- [ ] end to end on a temp project: gen, step rounds with a fake runner and graded exam lines, then select N writes the review, records the landed share on the gen record, one kalevala_landed event and the GIANT's Landed section, drops the open milestones with why and closes the GIANT; a select whose close was cut off finishes it on the next call; a gen with no giant closes nothing — verify with `python3 plugin/tests/run.py test_kalevala_generation`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests first in plugin/tests/test_kalevala_generation.py  <- CURRENT
2. [ ] close(p, n, res) in kalevala_landed.py; select calls kalevala_review.write before its own lock and close after it, both with no project lock held, and runs the close again for a judged gen whose GIANT is still open
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:55Z created
- 2026-11-19T06:20:22Z set depends_on=['T-5326', 'T-5328', 'T-5014', 'T-5025', 'T-5037']
- 2026-11-26T01:51:22Z batched into T-6796
## Follow-ups captured
