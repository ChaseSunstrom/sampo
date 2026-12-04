---
id: T-10572
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/config.py, plugin/tests/test_factory_config.py]
depends_on: [T-10563, T-10570, T-10507, T-10508]
source: user
created: 2026-12-03T19:07:51Z
updated: 2026-12-03T19:07:55Z
asked: derived
parent: T-10493
big_key: k11
big_sig: 2f6961a3
harness_plan: big
---
# Organization layer from the Factory, and its API route (waits on T-10507, T-10508: set after expand)
## Raw request
> Child k11 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): Organization layer from the Factory, and its API route (waits on T-10507, T-10508: set after expand)
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- none names its files: read T-10493's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] with the Factory's store installed as layers.org_provider, an org owner sets and pins a key through GET and PUT /api/v1/orgs/{org}/config, a viewer can read and not write, a member of another org sees nothing, and every write is in the audit chain and the event stream — verify with `python3 plugin/tests/run.py test_factory_config`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests over a real socket against a fake store following the Factory route-table interface in T-6407's Design  <- CURRENT
2. [ ] write factory/config.py (routes(), the Store-backed org_provider, scope config:read and config:write)
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:51Z created
- 2026-12-03T19:07:55Z set depends_on=['T-10563', 'T-10570', 'T-10507', 'T-10508']
## Follow-ups captured
