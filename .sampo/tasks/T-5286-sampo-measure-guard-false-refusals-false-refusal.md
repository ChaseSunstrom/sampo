---
id: T-5286
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/cli.py, plugin/tests/test_measure_refusals.py]
depends_on: [T-5005, T-5279]
source: user
created: 2026-11-19T06:13:29Z
updated: 2026-11-26T01:51:19Z
parent: T-4332
big_key: gauge
big_sig: 0842b753
harness_plan: big
batched_in: T-6791
---
# sampo measure guard-false-refusals: false refusals a day
## Raw request
> Child gauge of T-4332 (The mined guard batch): sampo measure guard-false-refusals: false refusals a day
## Interpretation
T-4332's Design, the interfaces this child touches:
- interface: measure.MEASURES in plugin/lib/sampo/measure.py (T-5005) gains a per-day count entry; guard-false-refusals is the count in the window divided by its days, summed over every project, -p narrows it to one project, exit 1 above --max; the help for the name and for --max lives in the measure parser in plugin/lib/sampo/cli.py, so the gauge owns that file too
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo measure guard-false-refusals prints the false refusals a day over --window summed from every registered project ledger (with -p one project), counts a month tidy rolled into archive, reads 0 with none, and exits 1 above --max while accept-to-live keeps its output — verify with `python3 plugin/tests/run.py test_measure_refusals`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] a MEASURES entry names its unit and its ledger kinds (the shape a sibling milestone landed first, if one did); the per-day count reads guard_false_refusal events with c.ledger_events over c.all_projects, or the -p project only  <- CURRENT
2. [ ] the unknown-name error and the measure parser help in cli.py name the new measure and give --max in that measure unit; the median-minutes measures are unchanged
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:29Z created
- 2026-11-19T06:19:58Z set depends_on=['T-5005', 'T-5279']
- 2026-11-26T01:51:19Z batched into T-6791
## Follow-ups captured
