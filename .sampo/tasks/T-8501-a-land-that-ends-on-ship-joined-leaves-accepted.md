---
id: T-8501
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T02:03:15Z
updated: 2026-12-03T18:38:05Z
asked: derived
---
# A land that ends on 'ship joined' leaves accepted lanes unlanded until someone starts…
## Raw request
> FIX: a land that ends on 'ship joined' leaves accepted lanes unlanded until someone starts another land: 16:41-18:14 on 2026-11-29 nothing landed though lanes waited. When the ship finishes (or when the land exits with accepted lanes left), start the next live land in the background, once, under the land lock
## Interpretation
Reading 1 (chosen): a land that ends (its last train done, its last ship asked for or joined) while a lane was accepted after the land began and still awaits a merge starts one detached successor land, once per accepted lane, so accepted lanes never sit until someone starts a land. Reading 2 (ruled out): make a land wait for the ship and keep scanning until it ends, because T-6858 removed exactly that wait (a land sat 30 min on a joined ship) and a waiting land holds the land lock for the ship's whole run.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a land that ends with a lane accepted after it began and still awaiting merge starts one detached successor land (and none when no such lane waits, when FOREMAN_NO_BACKGROUND is set, when the land restarts on new code, or for a --merged or --first run) — verify with `python3 plugin/tests/run.py test_land_successor`
- [ ] the existing ship-join tests stay green — verify with `python3 plugin/tests/run.py test_train -k ShipNoWait`
## Non-goals
## Approach (options → choice → why)
Option 1: in cmd_land, after the `with _land_lock` block closes and the report is built, read lanes.awaiting_merge(p, briefs, fresh=True) for lanes whose accepted_at is at or after this land's start time and call spawn_land once (it refuses itself when a land holds the lock, FOREMAN_NO_BACKGROUND, or a pause). likely outcome: the gap between a land's last scan and its lock release (where accept sees landing() true and starts nothing) is closed, and the successor's own start time stops a loop. Option 2: use-what-exists: lean on watchdog.overnight, which starts a land when finished lanes wait and none runs; likely outcome: it only runs while the user is away (away_now) and on its own tick, so a 90-minute gap in the day stays; it stays as the backstop. Option 3: do-less: make lane accept queue the lane (first_ids) and rely on the next land; fails if: no next land starts, which is the defect. Option 4: hold the land lock and loop inside the same process until no accepted lane remains after the ship step; fails if: the land lock is then held across the ship request and a late accept still races the final read, and a hand land would never end. Choice 1 (75%): smallest change at the one seam where the lock drops, bounded by the accepted_at stamp, reuses spawn_land and its refusals.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red test plugin/tests/test_land_successor.py: a land ends on 'ship joined' with a lane accepted after its start still awaiting merge; assert spawn_land is called once, and not called for no late lane, no-background, restart or --merged/--first  <- CURRENT
2. [ ] In train.cmd_land, after the land lock block returns, add a helper that reads awaiting_merge(fresh=True) filtered to accepted_at >= t_land and calls spawn_land once, printing one 'successor land started' line to stderr; never raises into the land
3. [ ] Run test_land_successor, test_train ShipNoWait, test_land_back_to_back and sampo check --affected; add the one-line note to docs/map/files-lib-6.md next to the ship-joined text
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_successor` → ✗ exit 1 · run.py: no test matches test_land_successor [ran] [world c30dcdb9a4] (2026-12-03T18:38:05Z)
## Log
- 2026-11-30T02:03:15Z created
## Follow-ups captured
