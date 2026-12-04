---
id: T-4307
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-5066, T-5067, T-5068]
source: user
created: 2026-11-11T16:55:57Z
updated: 2026-11-26T01:50:47Z
parent: T-4232
batched_in: T-6729
---
# The land never waits for a ship
## Raw request
> Milestone m1 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): The land never waits for a ship. Outcome: trains run back to back with one coalesced ship behind them; every land line carries its time; sampo measure exists and reports accept-to-live and accept-to-pushed (first child: T-4239)
## Interpretation
trains run back to back with one coalesced ship behind them; every land line carries its time; sampo measure exists and reports accept-to-live and accept-to-pushed (first child: T-4239)
This milestone is part of T-4232's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4307.
## Assumptions (confidence)
## Acceptance criteria
- [ ] accept-to-live median is under 15 minutes over a day of landings, from the ledger — verify with `sampo status --json`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4307, then sampo big check T-4307  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:57Z created
- 2026-11-18T20:59:24Z slice: T-5004 live vs pushed split + lane_live event
- 2026-11-18T20:59:26Z slice: T-5005 sampo measure verb
- 2026-11-19T04:59:24Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T05:01:26Z big expand: c1=T-5066, c2=T-5067, c3=T-5068
- 2026-11-19T05:01:36Z expanded into T-5066..T-5068 (big check passed, 3 waves); T-5066 waits on T-5005's lane (measure.py, cli.py) and T-5068 on T-5004's (train.py land lines) so they branch from a base that has them
- 2026-11-26T01:50:47Z batched into T-6729
## Follow-ups captured
## Design
note: Done = trains run back to back with one coalesced ship behind them; every land line carries its time; sampo measure reports accept-to-live and accept-to-pushed; sampo status --json carries the day median.
note: existing: T-4239 (done) the land never waits for a ship: detached ship with marker, coalesced again-request, ship pins the sha it tested, land lines carry times, ship_done and land_train ledger events (train.py _ship_request, _ship_end, land_line)
note: existing: T-5004 (active, lane) land_train lines split live from pushed; each merged lane writes a lane_live event; last_land reports live and pushed
note: existing: T-5005 (active, lane) sampo measure NAME [--max|--min] [--window DAYS] in plugin/lib/sampo/measure.py, reads land_train, lane_live and ship_done
note: existing: T-5023 (active) express lane; T-5058 (planned) a covered ship keeps the grant; T-5050 (active) the gate is not starved by builder runs. They feed the 15 minute median and are not repeated here.
interface: measure.windowed(p, name, days) -> {"name", "n", "median_s", "max_s"} in lib/sampo/measure.py (T-5005); names accept-to-live and accept-to-pushed
interface: sampo status --json key "land": {"window_h": 24, "n": int, "accept_to_live_median_s": float or null, "accept_to_pushed_median_s": float or null}, built from measure.windowed
decision: the status key reads the ledger only; no new event types beyond lane_live and ship_done
decision: null, not 0, when the window holds no landing, so a quiet day never reads as fast
## Breakdown
[c1] Status JSON carries the day's land medians
type: FEATURE
tier: S
files: plugin/lib/sampo/cli.py, plugin/tests/test_status_land_json.py
covers: 1
criterion: sampo status --json has a land key with accept_to_live_median_s and accept_to_pushed_median_s over 24 h, null when empty :: python3 plugin/tests/run.py test_status_land_json
step: failing test over a seeded ledger of lane_live and ship_done events, then add the key beside unproven_kinds in cmd_status using measure.windowed

[c2] A second land starts while the first ship runs
type: FEATURE
tier: M
files: plugin/tests/test_land_back_to_back.py
after: c1
covers: 1
criterion: two lands run back to back while one slow ship runs: the second train merges before that ship ends, one more ship follows, not two :: python3 plugin/tests/run.py test_land_back_to_back
step: build the two-land fixture with a slow fake ship and assert merge times precede ship_done and the ship_done count

[c3] Every land summary line names its train's time
type: FEATURE
tier: S
files: plugin/lib/sampo/train.py, plugin/tests/test_land_train_times.py
after: c2
covers: 1
criterion: the land output has one line per train with gate minutes, wait minutes and accept-to-live, and a park or refusal line carries its time of day :: python3 plugin/tests/run.py test_land_train_times
step: failing test over a two-train land, then format each train line and park line through the land's one time formatter
## Integration
criterion: two trains back to back leave one coalesced ship and every land_train line timed, and measure reads both medians from the same ledger (the whole of T-4239, T-5004, T-5005 and the status key) :: python3 plugin/tests/run.py test_land_ship test_measure test_land_live_pushed test_status_land_json test_land_back_to_back
covers: 1
## Children
c1 → T-5066  Status JSON carries the day's land medians  (block 9371dc16)
c2 → T-5067  A second land starts while the first ship runs  (block 302ff1cc)
c3 → T-5068  Every land summary line names its train's time  (block c69581f6)
