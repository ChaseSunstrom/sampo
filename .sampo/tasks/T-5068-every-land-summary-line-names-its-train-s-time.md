---
id: T-5068
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_land_train_times.py]
depends_on: [T-5067, T-5004]
source: user
created: 2026-11-19T05:01:26Z
updated: 2026-12-02T05:50:01Z
parent: T-4307
big_key: c3
big_sig: c69581f6
harness_plan: big
batched_in: T-6729
---
# Every land summary line names its train's time
## Raw request
> Child c3 of T-4307 (The land never waits for a ship): Every land summary line names its train's time
## Interpretation
T-4307's Design, the interfaces this child touches:
- note: existing: T-4239 (done) the land never waits for a ship: detached ship with marker, coalesced again-request, ship pins the sha it tested, land lines carry times, ship_done and land_train ledger events (train.py _ship_request, _ship_end, land_line)
## Assumptions (confidence)
## Acceptance criteria
- [ ] the land output has one line per train with gate minutes, wait minutes and accept-to-live, and a park or refusal line carries its time of day — verify with `python3 plugin/tests/run.py test_land_train_times`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test over a two-train land, then format each train line and park line through the land's one time formatter  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T05:01:26Z created
- 2026-11-19T05:01:35Z set depends_on=['T-5067', 'T-5004']
- 2026-11-26T01:50:47Z batched into T-6729
## Follow-ups captured
- [ ] FEATURE: Triage the repo-wide rebound lint hits (T-5989's plugin/lib/sampo/rebound.py) in train.py and cli.py: real closure-reads-before-rebind bugs vs nested helpers; then wire the lint as a gate (f-6c8284df discovered)
- [ ] FEATURE: Split the hot giant modules lanes.py, core.py, cli.py, hooks.py and train.py into smaller per-concern modules once the unlanded backlog drains, so parallel lanes stop conflicting on the same files (f-ae44d1b9 discovered)
- [ ] FEATURE: ExcuseSitesKnownRed fails on the base: train.py _adopt_land_handoff and _land_report excuse a red without asking the lane's own tests (pre-existing, not from T-5859) (f-a5ac702b discovered)
- [ ] CLEAN: CLEAN: the 'Trunk red: ' key formula is copied three times (lanes.py ~9993, ~10181; train.py ~1948); one eco.trunk_red_key helper. (f-5cfb827b discovered)
- [ ] FEATURE: Test the rerun-marker race in train.py: a land that moves pilot code after a sweep's Popen but before the sweep takes its lock can have its marker removed by _start_pilot_sweep (train.py ~5008), so the sweep may have imported pre-move code (f-bf0a35b0 discovered)
