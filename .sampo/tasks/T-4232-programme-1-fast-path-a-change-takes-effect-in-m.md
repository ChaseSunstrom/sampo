---
id: T-4232
type: FEATURE
tier: GIANT
status: planned
priority: normal
scope: []
depends_on: [T-4307, T-4308, T-4309, T-4310, T-4311, T-4312]
source: user
created: 2026-11-11T10:28:05Z
updated: 2026-11-26T01:50:47Z
big_branch: big/T-4232
big_cut: ce7825e6ef0e45d0ac7f477992906fa5c9797beb
batched_in: T-6729
---
# PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU
## Raw request
> PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU
## Interpretation
Reading 1 (taken): the user's 'not have to wait forever for things to take effect and land' is the time from an accepted change to it being live on this machine and pushed; the programme moves that clock by removing waits and repeated test work, with nothing less proved. Reading 2 (ruled out): skip gates to be fast; ruled out because origin must only ever receive a head the full suite passed.
## Assumptions (confidence)
## Acceptance criteria
- [ ] accept-to-live median is under 15 minutes over a day of landings, from the ledger — verify with `sampo status --json`
## Non-goals
## Approach (options → choice → why)
1) The six milestones above in order M1, M2, M3 (M4 to M6 beside them); fails if: optimistic merges put a red tree live, so M2 ships with the fallback and the auto-revert first, and the hook smoke is part of every merge.
2) A Rust rewrite of the whole tool; fails if: months of no feature work, and the measured cost is process fan-out and repeated suites, not the interpreter.
3) use what exists: train.py, release.ship, the hash cache, the affected map, the CPU gate; likely outcome: choice 1.
4) do less: only M1; fails if: trains still take 9 to 20 minutes each.
Choice: 1 on 3 (80%).
## Risks and rollback
A change live before the full gate can be red: it is live only on the local build branch, the gate behind reverts it by code, and the hooks fall back to the last green tree. A detached ship can push stale: it is pinned to the sha it tested. Each milestone lands as its own merges and is reverted the same way; a measure that moves the wrong way for two days running stops the programme at that milestone (sampo measure, exit 1) until the cause is named in its brief.
## Execution prompt
## Steps
1. [ ] M1 the land never waits for a ship; land lines carry times  <- CURRENT
2. [ ] M2 live at once, proved behind, auto-revert, last-known-good fallback
3. [ ] M3 tests cost what changed (hash cache everywhere, finer impact, read the first failure)
4. [ ] M4 other machines within a minute
5. [ ] M5 CPU goal: budgets per verb, hook path, runner fan-out, Rust only where measured
6. [ ] M6 express lane for perf and safety fixes by rule
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T10:28:05Z created
- 2026-11-11T16:55:31Z set tier=GIANT
- 2026-11-11T16:55:57Z big expand: made m1=T-4307, m2=T-4308, m3=T-4309, m6=T-4310, m4=T-4311, m5=T-4312
- 2026-11-26T01:50:47Z batched into T-6729
## Follow-ups captured
## Design
decision: every measure below is a number from the ledger, read by one verb: sampo measure NAME [--max N | --min N] [--window DAYS], exit 1 when the number misses; a milestone that adds a measure registers it there
decision: a milestone is a big task with its own full plan, written when it starts; open inbox and queue items are adopted as its children (sampo big adopt), never copied
decision: built means used: a milestone lands only when its capability has a caller on the default path
decision: nothing is less proved than today: origin only ever receives a head the full suite passed; 'live at once' is the local build branch
interface: train.py owns trains, release.ship owns pushes; a ship runs behind the trains on its own tree at the sha it tested (T-4239)
interface: ledger events land_train (lanes, seconds), ship_done (sha, seconds, exit), lane_live (task, seconds since accept): the clock every milestone moves
decision: a red head found behind is traced from the recorded per-lane results (no re-run) and that merge is reverted by code; the hooks fall back to the last green tree when the live one fails its import smoke
decision: Rust only for a measured hot path Python cannot reach, decided per path with its number; no rewrite
decision: performance and safety fixes ride the first train by rule
## Breakdown
[m1] The land never waits for a ship
tier: XL
outcome: trains run back to back with one coalesced ship behind them; every land line carries its time; sampo measure exists and reports accept-to-live and accept-to-pushed (first child: T-4239)
covers: 1

[m2] Live at once, proved behind
tier: HUGE
outcome: a lane whose own affected tests and the hook smoke pass is on the build branch within minutes; the full gate runs behind on the merged head; a red head is reverted automatically and the hooks can never be bricked by a bad tree
after: m1

[m3] Tests cost what changed
tier: HUGE
outcome: results are cached by content hash across lanes, trains and ship; a change to one function of a hub file selects the tests that reach it; a failure's name and traceback are read from the first run everywhere a second run exists today
after: m1

[m4] Other machines within a minute
tier: XL
outcome: a landed change reaches the other sessions and boxes within a minute of the merge, and a running session picks up new hook code without a restart where the harness allows
after: m2

[m5] Ten percent CPU at a hundred agents
tier: HUGE
outcome: per-verb CPU budgets are gated at merge, the hook path and the test runner's process fan-out are cut to the measured goal, and each Rust decision is recorded with its number
after: m3

[m6] The express lane
tier: XL
outcome: a performance or safety fix takes the first train by rule and is live before the batch it was found in closes
after: m1
## Integration
criterion: over a day of landings the median time from accept to live is under 15 minutes :: sampo measure accept-to-live --max 15 --window 1
covers: 1
## Build vs reuse
Reuse: train.py, release.ship, run.py's cache and slots, cli.affected, the ledger. Build: sampo measure, the clock events, joined runs, the run record (T-4266). No outside CI system: the gates must run where the lanes are.
## Children
m1 → T-4307  The land never waits for a ship  (block 16a116ad)
m2 → T-4308  Live at once, proved behind  (block 57596cd8)
m3 → T-4309  Tests cost what changed  (block 5fd3154e)
m6 → T-4310  The express lane  (block f2fde18b)
m4 → T-4311  Other machines within a minute  (block d355c498)
m5 → T-4312  Ten percent CPU at a hundred agents  (block 167bc8b1)
