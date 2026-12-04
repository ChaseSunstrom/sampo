---
id: T-5191
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/tests/test_moons_at_scale.py]
depends_on: [T-5181, T-5186, T-5189, T-5190, T-5005, T-5014]
source: user
created: 2026-11-19T06:11:37Z
updated: 2026-11-26T01:50:50Z
parent: T-4338
big_key: k13
big_sig: 7ca07211
harness_plan: big
batched_in: T-6734
---
# End to end: kept, grounded, exported, drawn and measured
## Raw request
> Child k13 of T-4338 (Moons at scale): End to end: kept, grounded, exported, drawn and measured
## Interpretation
T-4338's Design, the interfaces this child touches:
- none names its files: read T-4338's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] on a temp project with faked models a keep run fills a small target, ground grades every kept moon, export writes them all with grid and grounding, a Kalevala gen draws from them while a keep run holds the store, and sampo measure moons-kept passes at that target and fails one above it — verify with `python3 plugin/tests/run.py test_moons_at_scale`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] one test class driving the verbs through the CLI on a temp project, on T-5005's measure and T-5014's GIANT task  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:37Z created
- 2026-11-19T06:19:00Z set depends_on=['T-5181', 'T-5186', 'T-5189', 'T-5190', 'T-5005', 'T-5014']
- 2026-11-26T01:50:50Z batched into T-6734
## Follow-ups captured
