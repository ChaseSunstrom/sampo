---
id: T-5181
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure_moons.py]
depends_on: [T-5005, T-5327]
source: user
created: 2026-11-19T06:11:36Z
updated: 2026-11-26T01:51:15Z
parent: T-4338
big_key: k5
big_sig: b29ad7bc
harness_plan: big
batched_in: T-6784
---
# Measures of the moons in sampo measure
## Raw request
> Child k5 of T-4338 (Moons at scale): Measures of the moons in sampo measure
## Interpretation
T-4338's Design, the interfaces this child touches:
- note: in flight (lanes): T-3051 misses into prompts and a miss rate per generation; T-3130 the live Moons tile sparkline; T-4868 the site's daily stats and genesis export refresh; T-5005 sampo measure and its MEASURES registry (plugin/lib/sampo/measure.py); T-5014 kalevala gen writes a GIANT task (plugin/lib/sampo/kalevala_giant.py); T-5025 kalevala select records what landed; T-3265 night's Kalevala rounds get a wall-clock cap (night.jobs and _kalevala_rounds); T-3971 an Uplift stage on the tower page (32 lines of site/genesis/genesis.js). T-3042 step 4 (the fill to 10,000) is what this milestone's unattended fill completes.
## Assumptions (confidence)
## Acceptance criteria
- [ ] each measure names its ledger kinds, unit and aggregate; sampo measure moons-kept, moons-kept-per-day, moons-grounded-share, moons-held and moons-drawn read synthetic moons_grow, moons_funnel, moons_ground, moons_held and moons_drawn events in the window, print the value in its unit (not minutes), exit 1 when it misses --min or --max or when no event is in the window with a bound given; accept-to-live and accept-to-pushed print and judge as before — verify with `python3 plugin/tests/run.py test_measure_moons test_measure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] on T-5005's registry once it is merged  <- CURRENT
2. [ ] tests first with synthetic ledger events in and out of the window
3. [ ] per-measure kinds, unit and aggregate in MEASURES; read asks the ledger for the measure's kinds; one function per moons measure
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:36Z created
- 2026-11-19T06:18:58Z set depends_on=['T-5005', 'T-5327']
- 2026-11-26T01:51:15Z batched into T-6784
## Follow-ups captured
