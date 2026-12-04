---
id: T-5330
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_generation.py, plugin/tests/test_kalevala.py]
depends_on: [T-5329, T-5037, T-3843]
source: user
created: 2026-11-19T06:13:55Z
updated: 2026-11-26T01:51:22Z
parent: T-4337
big_key: c6
big_sig: 6e852218
harness_plan: big
batched_in: T-6796
---
# The landed floor holds select, and a round selects the generation once nothing more can land
## Raw request
> Child c6 of T-4337 (A generation is a GIANT task): The landed floor holds select, and a round selects the generation once nothing more can land
## Interpretation
T-4337's Design, the interfaces this child touches:
- decision: LANDED_FLOOR 0.6 in kalevala.py: select N refuses (ValueError naming the share and the milestones that can still land) while the share is under it and a milestone can still land (open and not blocked: its tower neither paused nor stalled); gen N+1 already waits for select N (kalevala.py gen, the not selected yet refusal), so a generation never opens past one under the floor while any of its milestones can still land; a gen judged under the floor keeps its share on the record and generation-landed-share --min 0.6 shows it
- note: external dependencies per child: c1 T-5014; c5 T-5014, T-3843; c2 T-5014; c3 T-5014, T-5025, T-5037; c6 T-5037, T-3843; c4 T-5005, T-4336. T-5037 and T-3843 (lanes) rewrite kalevala.select, kalevala.step and plugin/tests/test_kalevala.py; c6 updates the existing select tests there, which select right after gen and would meet the floor
## Assumptions (confidence)
## Acceptance criteria
- [ ] select under LANDED_FLOOR with a milestone that can still land refuses, naming the share and those milestones, and writes nothing; it judges once they are blocked by a pause or a stall; a step round runs select N once no milestone can still land and logs a refusal on the round without failing it; the existing gen and select tests in test_kalevala still pass — verify with `nice -n 10 python3 plugin/tests/run.py test_kalevala_generation test_kalevala`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests first in plugin/tests/test_kalevala_generation.py  <- CURRENT
2. [ ] LANDED_FLOOR and the refusal in kalevala.select; kalevala.step runs select N for the newest unjudged gen once none of its milestones can still land
3. [ ] the select tests in plugin/tests/test_kalevala.py grade their towers after gen (or step a round first), so the floor sees their milestones land
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:55Z created
- 2026-11-19T06:20:22Z set depends_on=['T-5329', 'T-5037', 'T-3843']
- 2026-11-26T01:51:22Z batched into T-6796
## Follow-ups captured
