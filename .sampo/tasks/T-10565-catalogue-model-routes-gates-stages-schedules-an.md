---
id: T-10565
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/knobs/cat_flow.py, plugin/tests/test_knobs_cat_flow.py]
depends_on: [T-10562]
source: user
created: 2026-12-03T19:07:51Z
updated: 2026-12-03T19:07:51Z
asked: derived
parent: T-10493
big_key: k5
big_sig: 4fc5b103
harness_plan: big
---
# Catalogue: model routes, gates, stages, schedules and standing orders
## Raw request
> Child k5 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): Catalogue: model routes, gates, stages, schedules and standing orders
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- none names its files: read T-10493's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] route.* (the model per role from models.json), gate.* (which gates sampo gates names and their on or off), trigger.* budgets (triggers rows), orders.* (standing orders period and on or off), night.* schedule keys are registered with their real defaults and set through each existing setter, and a read-only one refuses a write — verify with `python3 plugin/tests/run.py test_knobs_cat_flow`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: key list per area against the stores in a scratch home, adapter round trips, read-only refusal  <- CURRENT
2. [ ] read models.py resolve, triggers.set_row, orders.load, night.py and sampo gates output; write cat_flow.py
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:51Z created
## Follow-ups captured
