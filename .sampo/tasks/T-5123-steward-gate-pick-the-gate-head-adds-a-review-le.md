---
id: T-5123
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/steward_gate.py, plugin/lib/fmsteward_gate.py, plugin/lib/sampo/cli.py, plugin/tests/test_steward_gate.py]
depends_on: [T-5120, T-5121, T-5012, T-5206]
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-12-02T13:52:33Z
parent: T-4315
big_key: gate
big_sig: a9ac758b
harness_plan: big
batched_in: T-6775
---
# Steward gate pick: the gate head adds a review lens the rules miss, never removes one
## Raw request
> Child gate of T-4315 (The steward): Steward gate pick: the gate head adds a review lens the rules miss, never removes one
## Interpretation
T-4315's Design, the interfaces this child touches:
- reuses, not rebuilt: T-2970 (done) plugin/lib/sampo/jeffexport.py tier_of maps a file count to S, M or L and _rows_of labels intake-type from the user tag; steward_labels.py applies tier_of to the changed count task_done logs (cli.py task done: changed and planned), the scope count when no close row has it, the tag last
- interface: steward_gate.pick(p, brief, files, diff) -> lenses to add, with the why; audit prep in cli.py calls it
- boundary: T-4105 (captured, urgent) wires capture type, tier and placement through models.decide; no capture calls decide for intake-type or intake-tier today (cli.py _shadow_intake only writes shadow rows), so a live steward head reaches captures through T-4105, while this milestone proves the decide step itself in test_steward_decide
## Assumptions (confidence)
## Acceptance criteria
- [ ] with a planted audit history where adversary kept finding fixes on S tasks in one module, a live gate head makes sampo audit prep for a new S task there list adversary with its why; in shadow it only records the pick; a lens the floor requires is never removed; with no history the lens list equals the rules — verify with `python3 plugin/tests/run.py test_steward_gate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/steward_gate.py: one audit-LENS head per lens over task text, type, tier and changed paths; pick(p, brief, files, diff) -> lenses to add with the why, live per lens through models.live(p, steward-audit-LENS); run(p, args) shows the pick for a task id  <- CURRENT
2. [ ] plugin/lib/sampo/cli.py: audit prep (the lenses line beside c.sensitive and c.ui_paths) unions the live pick in, after the rules, never removing one
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-19T06:18:18Z set depends_on=['T-5120', 'T-5121', 'T-5012', 'T-5206']
- 2026-11-26T01:51:11Z batched into T-6775
## Follow-ups captured
- [ ] FEATURE: T-8116 remainder: the design-lens reviewer never gets smoke's boxes: smoke writes <shot>.boxes.json under the state dir (smoke.py ~235), which the design branch (cli.py ~10722) skips as a dot path and reads only task-named PNGs; the prompt… (f-d5875fd3 discovered) — whole text: audits/T-5123.finding-d5875fd3.md
