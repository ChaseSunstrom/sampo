---
id: T-9174
type: FIX
tier: M
status: planned
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-01T00:45:19Z
updated: 2026-12-03T18:44:46Z
asked: derived
rival_at: 2026-12-03T18:29:45Z
rival_split: true
---
# A ship's full suite counts CPU-slot waits against its 7200 s cap, so beside a 32-worker…
## Raw request
> FIX: a ship's full suite counts CPU-slot waits against its 7200 s cap, so beside a 32-worker runner it times out (ship of faf1db2b2: 7432 s, exit -15) and is refused as 'no failing class named'; the ship should hold top-priority slots or stop the cap clock while it waits, and a timeout should say 'timed out', not 'failed'
## Interpretation
Reading 1 (chosen): the land's ship cap (suite phase, FOREMAN_SHIP_TIMEOUT_S 7200 s, train._ship_run) counts the suite's wait for CPU slots, so beside a 32-worker runner a healthy suite is SIGTERMed at the cap (ship of faf1db2b2: 7432 s, exit -15); the ship then refuses with 'the test failed in the scratch tree: no failing class named (exit -15)' (release._full_refusal), which reads as a test failure. Fix both: time spent waiting for slots does not run the suite's cap clock (bounded credit), and a run ended by the cap says it ran out of time, with the classes left. Reading 2 (ruled out): only give the ship higher slot priority; it already takes SLOT_PRIORITY 1 and RANK_SHIP for the suite lock, and a priority cannot beat a runner that holds every slot, so the cap would still fire. Reading 3 (ruled out): raise the 7200 s cap; the wait is unbounded by load. Overlaps captured T-8543 (flat wall, 'ran out of time' wording) and T-9705 (timeout names classes): this plan covers both wordings; close them as duplicates at finish if the tests prove it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a fixture ship whose suite phase outlasts the cap only by the slot-wait time it reports is not ended, and one that outlasts cap plus the bounded credit is ended with a line naming the phase and the credit — verify with `python3 plugin/tests/run.py test_land_ship -k SlotCredit`
- [ ] a ship whose suite run was ended by the cap (exit -15 or 124, classes not run) refuses with 'ran out of time' naming the unrun classes and never the words 'no failing class named' or 'failed', while a real red still says failing and its class — verify with `python3 plugin/tests/run.py test_ship_refusal_names -k TimedOut`
- [ ] the existing ship phase and refusal tests stay green — verify with `python3 plugin/tests/run.py test_land_ship test_ship_refusal_names test_ship_waits_for_ship`
## Non-goals
## Approach (options → choice → why)
Option 1: tests/run.py appends its cumulative wall wait for slots (wall_wait of its spans, already computed for waited_note) to a file named by an env var the ship sets; train._ship_run reads it each poll and moves the suite deadline out by that credit, capped at one more suite cap; release._run_test, when the land's SIGTERM ended the run (its `ended` list) or the exit is -15/124/143 with unrun classes, hands _full_refusal a 'timed out' reading so it says 'the suite ran out of time (N classes not run: a, b; waited W s for slots); nothing was pushed', never 'failed'. likely outcome: a loaded-host ship finishes or, if it still runs out, says why; moderate change across three files. Option 2: use-what-exists: scale the suite cap by c.load_scaled (as cli._gate_deadline, T-3174) and rely on RANK_SHIP priority; likely outcome: smaller change, but load at start is a poor proxy for a wait that grows later, so a ship started on a quiet host still dies. Option 3: do-less: only fix the wording (refusal says timed out); fails if: the ship still never pushes beside a heavy runner, which is the real cost (nothing pushed for days). Option 4: raise the top slot priority for the ship's classes above every other run; fails if: the runner's 32 workers already hold the slots and a priority only changes who takes freed ones, and it starves the train gate. Choice 1 (65%): it is the only option that addresses the cause and the message; the credit is bounded so a hung suite is still ended, and Option 3's wording fix is its second half.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first (SlotCredit in plugin/tests/test_land_ship.py using the run_ship fixture; TimedOut in plugin/tests/test_ship_refusal_names.py); read plugin/lib/sampo/train.py _ship_run (~4256-4345), release.py ship_caps/_run_test/_full_refusal/_phase and tests/run.py wall_wait/waited_note first  <- CURRENT
2. [ ] tests/run.py: when an env var names a file (set only by the ship, like release.PHASE_ENV, never forgeable from suite output), write the run's cumulative wall wait for slots to it at the poll or each wait end (O_NOFOLLOW, best effort: a report, never a condition); release.py sets that env for the suite run and train._ship_run reads it and extends the suite phase deadline by the credit, capped at one more suite cap, and logs the credit in its timed-out line
3. [ ] release._run_test/_full_refusal: a run ended by the land's SIGTERM or deadline (exit -15, 124, 143 with 'not run class' lines, via _cut_only/_NOT_RUN) is refused as 'the suite ran out of time (N classes not run: ...; waited W s for slots); nothing was pushed', separate from a red; run the three criteria, then sampo check --affected, then close T-8543 and T-9705 as covered if their sentences are met
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_ship -k SlotCredit` → ✗ exit 1 · run.py: no test matches test_land_ship with -k SlotCredit [ran] [world c30dcdb9a4] (2026-12-03T18:35:16Z)
- (ac 2) `python3 plugin/tests/run.py test_ship_refusal_names -k TimedOut` → ✗ exit 1 · run.py: no test matches test_ship_refusal_names with -k TimedOut [ran] [world c30dcdb9a4] (2026-12-03T18:35:16Z)
- (ac 3) `python3 plugin/tests/run.py test_land_ship test_ship_refusal_names test_ship_waits_for_ship` → ✗ exit 1 · not run class: test_land_ship.Died.test_died_a_running_ship_is_never_reaped / not run class: test_land_ship.ShipPhases.test_phase_the_caps_are_one_per_phase_and_the_wait_ends_itself_first [ran] [world c30dcdb9a4] (2026-12-03T18:35:16Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship -k SlotCredit` → ✗ exit 1 · run.py: no test matches test_land_ship with -k SlotCredit [ran] [world c30dcdb9a4] (2026-12-03T18:44:46Z)
- (ac 2) `python3 plugin/tests/run.py test_ship_refusal_names -k TimedOut` → ✗ exit 1 · run.py: no test matches test_ship_refusal_names with -k TimedOut [ran] [world c30dcdb9a4] (2026-12-03T18:44:46Z)
- (ac 3) `python3 plugin/tests/run.py test_land_ship test_ship_refusal_names test_ship_waits_for_ship` → ✗ exit 1 · not run (deadline): 1 / not run class: test_ship_waits_for_ship.ShipWaits.test_two_real_ships_the_second_waits_for_the_first_then_tests_the_moved_main [ran] [world c30dcdb9a4] (2026-12-03T18:44:46Z)
## Log
- 2026-12-01T00:45:19Z created
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: Sampo’s lane scheduler treats a ship’s 7200 s cap as wall-clock time from ship start, so `plugin/lib/sampo/lanes.py` lets a full-suite ship expire while queued for CPU slots; beside a 32-worker runner it waits 7432 s, gets SIGTERM (`-15`), and `plugin/lib/sampo/hooks.py` / `plugin/lib/sa…
- The cap is probably meant to bound CPU execution, not slot wait, but the deadline is anchored to `start_at` / admission rather than first slot acquisition, so `plugin/lib/sampo/lanes.py` and `plugin/lib/sampo/core.py` count queue delay as elapsed time.
- “Full suite” ships may need scheduling treatment, not just timing treatment: `plugin/lib/sampo/lanes.py` currently queues them behind the 32-worker runner instead of holding top-priority slots or a priority lane for them.
- The “no failing class named” refusal is likely a classifier behavior in `plugin/lib/sampo/train.py` or `plugin/lib/fmguard.py`: a `-15` kill produces no test-class output, and the code treats that as a missing failing class instead of a timeout.
Approaches:
- Stop the cap clock during slot waits: in `plugin/lib/sampo/lanes.py`, record `slot_wait` or `running_at` when the ship first acquires a CPU slot and compute the 7200 s deadline from that point, not from ship start.
- Hold top-priority slots: in `plugin/lib/sampo/lanes.py`, mark full-suite ships as top-priority and reserve/preempt a bounded number of CPU slots so they do not queue behind the 32-worker runner.
- Split timeout from failure: in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/core.py`, make the deadline path emit status/message `timed out` and map `exit -15` to timeout rather than failed.
- Add an explicit ship-level cap mode: give full-suite ships a behavior like `cap_clock=active` or `hold_top_priority` in `plugin/lib/sampo/lanes.py` / `plugin/lib/sampo/core.py`, so full-suite ships either exclude wait time or hold priority slots, while ordinary ships keep the current cap.
Failure modes:
- If `plugin/lib/sampo/lanes.py` still checks queued ships against the original `start_at` deadline while also rebasing to slot acquisition, the ship can still be killed before it runs.
- If `slot_wait` is captured once and the ship is descheduled, requeued, or preempted, `plugin/lib/sampo/lanes.py` can subtract too much time or produce negative elapsed time, bypassing the 7200 s cap.
- If top-priority slot holding in `plugin/lib/sampo/lanes.py` has no bound or priority rule, the 32-worker runner or other lanes starve, replacing one timeout with a broader stall.
- If `plugin/lib/sampo/hooks.py` says `timed out` but `plugin/lib/sampo/train.py` or `plugin/lib/fmguard.py` still maps `-15` to failed or requires a failing class from output, the ship remains refused as “no failing class named.”
## Dissent
- [x] rival reading: The cap is probably meant to bound CPU execution, not slot wait, but the deadline is anchored to `start_at` / admission rather than first slot acquisition, so `plugin/lib/sampo/lanes.py` and `plugin/lib/sampo/core.py` count queue delay as elapsed time. — answered: rejected: the cap clock is the land's ship run in train._ship_run (phase file, suite phase), not lanes.py; the suite phase already starts at its own phase mark, so the fix is a reported slot-wait cre…
- [x] rival reading: “Full suite” ships may need scheduling treatment, not just timing treatment: `plugin/lib/sampo/lanes.py` currently queues them behind the 32-worker runner instead of holding top-priority slots or a priority lane for them. — answered: rejected: the ship already sets SLOT_PRIORITY=1 (release.py) and holds RANK_SHIP for the suite lock (tests/run.py suite_rank); priority only orders freed slots and cannot beat a runner holding all of…
- [x] rival reading: The “no failing class named” refusal is likely a classifier behavior in `plugin/lib/sampo/train.py` or `plugin/lib/fmguard.py`: a `-15` kill produces no test-class output, and the code treats that as a missing failing class instead of a timeout. — answered: adopted: the refusal text comes from release._full_refusal (exit -15 gives no class names); step 3 makes a cap-ended run say it ran out of time with the classes not run
- [x] rival approach: Stop the cap clock during slot waits: in `plugin/lib/sampo/lanes.py`, record `slot_wait` or `running_at` when the ship first acquires a CPU slot and compute the 7200 s deadline from that point, not from ship start. — answered: adopted in changed form: the run reports its cumulative slot wait through a ship-owned file and train._ship_run extends the suite deadline by it (bounded), instead of anchoring at first slot acquisit…
- [x] rival approach: Split timeout from failure: in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/core.py`, make the deadline path emit status/message `timed out` and map `exit -15` to timeout rather than failed. — answered: adopted: step 3 splits a timeout from a failure in release._full_refusal/_run_test (SIGTERM ended or exit -15/124 with classes not run reads as ran out of time)
- [x] rival approach: Add an explicit ship-level cap mode: give full-suite ships a behavior like `cap_clock=active` or `hold_top_priority` in `plugin/lib/sampo/lanes.py` / `plugin/lib/sampo/core.py`, so full-suite ships either exclude wait time or hold priority slots, while ordinary ships keep the current cap. — answered: rejected: a cap_clock mode switch only for full-suite ships adds a setting nobody needs: the credit applies to the ship's suite phase only already, and ordinary phases keep their bounds
