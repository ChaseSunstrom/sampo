---
id: T-10563
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/knobs/layers.py, plugin/tests/test_knobs_layers.py]
depends_on: [T-10562]
source: user
created: 2026-12-03T19:07:50Z
updated: 2026-12-03T19:07:50Z
asked: derived
parent: T-10493
big_key: k2
big_sig: be1ae36d
harness_plan: big
---
# Layers: machine, organization, project, task; resolve and explain
## Raw request
> Child k2 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): Layers: machine, organization, project, task; resolve and explain
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- none names its files: read T-10493's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] the narrowest layer wins, unset falls back one layer, explain lists every layer's value with the default, a bad value is refused before any write, layer files hold only set keys, and a key with an adapter reads and writes through it — verify with `python3 plugin/tests/run.py test_knobs_layers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests over a scratch home: four layers, precedence, unset, chain order, adapter read and write, bad value, org_provider swapped for a fake  <- CURRENT
2. [ ] write layers.py (Resolved, resolve, set, unset, Refused, the file layers under state/config/, the org_provider interface, one log line per change)
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:50Z created
## Follow-ups captured
