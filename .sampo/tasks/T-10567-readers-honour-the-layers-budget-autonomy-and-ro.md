---
id: T-10567
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/knobs/consume.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/profile.py, plugin/lib/sampo/models.py, plugin/lib/sampo/core.py, plugin/tests/test_knobs_consume.py]
depends_on: [T-10563, T-10564, T-10565]
source: user
created: 2026-12-03T19:07:51Z
updated: 2026-12-03T19:07:51Z
asked: derived
parent: T-10493
big_key: k9
big_sig: 67188b9e
harness_plan: big
---
# Readers honour the layers: budget, autonomy and routes
## Raw request
> Child k9 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): Readers honour the layers: budget, autonomy and routes
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- note: existing, reused and not copied: settings.py and settingsserve.py (T-1496, T-1659: schema checks, history and undo pattern, share codes, the loopback page with one-time token, cookie, Host and Origin checks: the page subclasses its Handler), budget.py (set_caps, set_stop_percent, set_horizon), profile.py (standing_autonomy, set_standing_autonomy), triggers.py (set_row), orders.py (load, run), grants.py, models.py (resolve), core.py (effective_autonomy), ledger.py (change events). Overlaps: T-10494 (stage modes) and T-10492 (connectors) and T-10491 (non-code kinds) register keys here and do not build a second settings store; T-6407 supplies organizations (T-10508) and the API (T-10507); T-6403 and T-4311 own cross-machine and pooled-account state, so the machine layer here is this machine only.
## Assumptions (confidence)
## Acceptance criteria
- [ ] with no layer set budget caps, standing autonomy and model resolution return exactly today's values, and with a task-layer value set for one task id that task's run sees it and another task does not — verify with `python3 plugin/tests/run.py test_knobs_consume`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: a before and after table of today's values per reader, then task-layer overrides read through SAMPO_TASK  <- CURRENT
2. [ ] write consume.py (effective(key, p) using SAMPO_TASK and the project) and change each reader in one small hunk with the old read as fallback
3. [ ] run the tests plus test_budget, test_profile_autonomy and the model tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:51Z created
## Follow-ups captured
