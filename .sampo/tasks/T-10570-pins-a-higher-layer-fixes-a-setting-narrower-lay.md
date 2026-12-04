---
id: T-10570
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/knobs/pins.py, plugin/lib/sampo/knobs/layers.py, plugin/tests/test_knobs_pins.py]
depends_on: [T-10563, T-10568]
source: user
created: 2026-12-03T19:07:51Z
updated: 2026-12-03T19:07:51Z
asked: derived
parent: T-10493
big_key: k7
big_sig: 735afa60
harness_plan: big
---
# Pins: a higher layer fixes a setting, narrower layers may only tighten
## Raw request
> Child k7 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): Pins: a higher layer fixes a setting, narrower layers may only tighten
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- none names its files: read T-10493's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] an org pin on budget.day lower than a project value clamps nothing silently: the write that loosens is refused with who pinned it and why, a tighter value is accepted, a key with tighten none is fixed exactly, and explain shows the pin — verify with `python3 plugin/tests/run.py test_knobs_pins`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: pin lower and higher keys, choice order for autonomy.level, fixed key, unpin, explain output  <- CURRENT
2. [ ] write pins.py (state/config/pins.json, check(layer, key, value)) and call it from layers.set; add the pin subcommands to cli.COMMANDS
3. [ ] run the tests and test_knobs_layers
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:51Z created
## Follow-ups captured
