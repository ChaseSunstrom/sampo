---
id: T-10564
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/knobs/cat_spend.py, plugin/tests/test_knobs_cat_spend.py]
depends_on: [T-10562]
source: user
created: 2026-12-03T19:07:50Z
updated: 2026-12-03T19:07:50Z
asked: derived
parent: T-10493
big_key: k3
big_sig: 6d30023e
harness_plan: big
---
# Catalogue: spend, autonomy, drive and pause
## Raw request
> Child k3 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): Catalogue: spend, autonomy, drive and pause
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- none names its files: read T-10493's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] budget.day, budget.run, budget.stop_percent, budget.horizon, autonomy.level, drive.on and the risk budget are registered with defaults equal to the code's own, and set then read through each adapter changes the same file the existing verb changes — verify with `python3 plugin/tests/run.py test_knobs_cat_spend`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: every key present with help and changes, default equals budget.DEFAULTS and budget.STOP_PERCENT, adapter write is seen by budget.py and profile.standing_autonomy  <- CURRENT
2. [ ] read budget.py, profile.py and the drive and risk code with sampo outline; write cat_spend.py with one adapter per store, read-only where no setter exists
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:50Z created
## Follow-ups captured
