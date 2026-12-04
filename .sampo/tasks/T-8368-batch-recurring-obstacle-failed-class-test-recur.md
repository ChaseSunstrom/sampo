---
id: T-8368
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_defect_classes.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:52Z
updated: 2026-12-03T17:12:20Z
asked: derived
batch: [T-6995, T-7066, T-7067, T-7084, T-7089, T-7103, T-7338, T-7867]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane]
base: bd3f3c2a07769a0b8a2f02a35a1690ad0486fdbf
base_tree: d274528be06d552b0573a4c4060aed61664df888
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T07:41:42Z
plan0_scope: [plugin/tests/test_defect_classes.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
builder_model: haiku
paused_tree: d274528be06d552b0573a4c4060aed61664df888
run_kept: ~/.claude/foreman.lanes/T-8368
parked_tip: bd3f3c2a07769a0b8a2f02a35a1690ad0486fdbf
---
# Batch: Recurring obstacle: failed class: test_…; Recurring obstacle: failed class: test_…; Recurring obstacle: failed c…
## Raw request
> T-6995: Recurring obstacle: failed class: test_guard_sampo.headlesswatchdog (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7066: Recurring obstacle: failed class: test_lanes.headlessbuilder (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7067: Recurring obstacle: failed class: test_guard_sampo.sameasfm (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7084: Recurring obstacle: failed class: test_lanepilot.headlessbuilder (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7089: Recurring obstacle: failed class: test_lane_land.handcloseselfunits (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7103: Recurring obstacle: failed class: test_ambient.ambient (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7338: Recurring obstacle: failed class: test_repeats.outsidescripts (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7867: Recurring obstacle: failed class: test_lanes.lanerm (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
## Interpretation
The batch's eight criteria came from lowercased failure signatures, so they cannot match real class names (run.py -k is case-sensitive). Five members (headlesswatchdog, headlessbuilder x2, handcloseselfunits, outsidescripts) name classes that exist in no test module: nothing to reproduce. Three (SameAsFm, Ambient, LaneRm) exist under their real case and pass. Re-planned: pin that in one new test class, close the three under real names, drop the five stale members with that evidence. No change to run.py or the signature code.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the three real classes (test_guard_sampo.SameAsFm, test_ambient.Ambient, test_lanes.LaneRm) exist under their exact-case names, and no test module defines a class whose name folded to lowercase is headlesswatchdog, headlessbuilder, handcloseselfunits or outsidescripts — verify with `python3 plugin/tests/run.py test_defect_classes -k RecurringObstacleMembers`
- [ ] SameAsFm passes under its real name — verify with `python3 plugin/tests/run.py test_guard_sampo -k SameAsFm`
- [ ] Ambient passes under its real name — verify with `python3 plugin/tests/run.py test_ambient -k Ambient`
- [ ] LaneRm passes under its real name — verify with `python3 plugin/tests/run.py test_lanes -k LaneRm`
## Non-goals
## Approach (options → choice → why)
1. Make run.py -k case-insensitive (classes() and the child unittest -k): wide change to the gate runner for classes that do not exist. 2. Keep the real case in recurring-obstacle titles: the signature is lowercased on purpose to match across runs. 3. Do less and make the batch honest: a test pins the real and the absent classes, the three real classes run green, the five stale members are dropped. Choice 3 (75%): finishes here in minutes, touches no shared runner code; 1 and 2 are captured as follow-ups.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [ ] Test-first: add class RecurringObstacleMembers to plugin/tests/test_defect_classes.py (stdlib only): one test imports test_guard_sampo, test_ambient and test_lanes and asserts SameAsFm, Ambient and LaneRm are TestCase classes; another walks plugin/tests/test_*.py with ast and asserts no class name folded to lowercase is headlesswatchdog, headlessbuilder, handcloseselfunits or outsidescripts. Run python3 plugin/tests/run.py test_defect_classes -k RecurringObstacleMembers (it pins current facts; if it fails the facts changed: re-read first).  <- CURRENT
2. [ ] Run the three real classes by exact name: run.py test_guard_sampo -k SameAsFm, run.py test_ambient -k Ambient, run.py test_lanes -k LaneRm; record each with sampo task evidence.
3. [x] T-7067: Recurring obstacle: failed class: test_guard_sampo.sameasfm (met 3 times, no known fix):…
4. [ ] Capture two follow-ups (sampo capture --source discovered): run.py -k case-insensitive including the child unittest call; recurring-obstacle capture keeping the class's real case in its criteria.
5. [ ] Run sampo check --affected, then sampo task finish T-8368 with the audit that five members were dropped with evidence and three closed under real names.
6. [x] T-7103: Recurring obstacle: failed class: test_ambient.ambient (met 3 times, no known fix):…
7. [ ] Prove each stale member: run.py -k headlesswatchdog / headlessbuilder / handcloseselfunits / outsidescripts answers no test matches; then sampo task drop T-6995, T-7066, T-7084, T-7089 and T-7338 each on its own (class named in no module). T-7067, T-7103 and T-7867 close with criteria 2 to 4.
8. [x] T-7867: Recurring obstacle: failed class: test_lanes.lanerm (met 3 times, no known fix): remove…
## Resume here
## Docs impact
## Verification evidence
- (step 3) `python3 plugin/tests/run.py test_guard_sampo -k SameAsFm` → exit 0 · Ran 10 tests in 16.4s (1 jobs, 16 at a time; slowest: SameAsFm 15s; cpu 15.3 s) / OK [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:49:55Z)
- (step 6) `python3 plugin/tests/run.py test_ambient -k ambient` → exit 0 · Ran 28 tests in 31.6s (1 jobs, 16 at a time; slowest: Ambient 30s; cpu 16.2 s) / OK [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:50:28Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k LaneRm` → exit 0 · Ran 26 tests in 39.1s (22 jobs, 16 at a time; slowest: LaneRmDry 2s, UnmergedLaneRm 1s, LaneRm.test_a_non_bytecode_file_in_an_untracked_pycache_is_kept 1s; cpu 13.8 s; waited 37 s of 39 s wall for a slot (94%), 309 s summed over jobs; left free slots to others: a priority run 4 s of 39 s wall) / OK [ran] [tree d274528be06d] [world c30dcdb9a4] (2026-11-30T07:51:08Z)
## Log
- 2026-11-29T23:26:52Z created
- 2026-11-30T05:35:22Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:35:48Z planning pass: scope plugin/tests/test_defect_classes.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- 2026-11-30T07:41:40Z lane: ~/.claude/foreman.lanes/T-8368 on foreman/T-8368
- 2026-11-30T07:41:42Z focused
- 2026-11-30T07:41:42Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T07:51:18Z blocked: Cannot be finished on this base: criteria 1 (test_guard_sampo -k headlesswatchdog), 2 (test_lanes -k headlessbuilder), 4 (test_lanepilot -k headlessbuilder), 5 (test_lane_land -k handcloseselfunits) and 7 (test_repeats -k outsidescripts) name test classes that exist in no test module on this tree (run.py: 'no test matches', exit 1), so there is no failure to reproduce or fix. Criteria 3 (-k sameasfm) and 8 (-k lanerm) are lowercase ids that never match (run.py -k is case-sensitive): SameAsFm and LaneRm pass under their real names (evidence recorded, exit 0). Criterion 6 (test_ambient -k ambient) passes (exit 0). Plan verify commands both pass: python3 -m unittest plugin.tests.test_lanepilot_trigger (exit 0) and run.py test_lanepilot_trigger -k BriefInLane (OK). Same blocker as T-8372. Fix needed first: the obstacle titles lowercase class names (fixes.py _escalate via recall.failure_signature), so their criteria can't match; decide which absent classes are stale.
- 2026-12-03T17:10:53Z unblocked
- 2026-12-03T17:11:34Z criterion 1 verify: `python3 plugin/tests/run.py test_guard_sampo -k headlesswatchdog` → `python3 plugin/tests/run.py test_defect_classes -k RecurringObstacleMembers`
- 2026-12-03T17:11:34Z criterion 1 text: T-6995: Recurring obstacle: failed class: test_guard_sampo.headlesswatchdog (met 3 times, no… works → the three real classes (test_guard_sampo.SameAsFm, test_ambient.Ambient, test_lanes.LaneRm) exist under their exact-case names, and no test module defines a class whose name folded to lowercase is headlesswatchdog, headlessbuilder, handcloseselfunits or outsidescripts
- 2026-12-03T17:11:39Z criterion 2 verify: `python3 plugin/tests/run.py test_lanes -k headlessbuilder` → `python3 plugin/tests/run.py test_guard_sampo -k SameAsFm`
- 2026-12-03T17:11:39Z criterion 2 text: T-7066: Recurring obstacle: failed class: test_lanes.headlessbuilder (met 3 times, no known… works → SameAsFm passes under its real name
- 2026-12-03T17:11:42Z criterion 3 verify: `python3 plugin/tests/run.py test_guard_sampo -k sameasfm` → `python3 plugin/tests/run.py test_ambient -k Ambient`
- 2026-12-03T17:11:42Z criterion 3 text: T-7067: Recurring obstacle: failed class: test_guard_sampo.sameasfm (met 3 times, no known fix):… works → Ambient passes under its real name
- 2026-12-03T17:11:44Z criterion 4 verify: `python3 plugin/tests/run.py test_lanepilot -k headlessbuilder` → `python3 plugin/tests/run.py test_lanes -k LaneRm`
- 2026-12-03T17:11:44Z criterion 4 text: T-7084: Recurring obstacle: failed class: test_lanepilot.headlessbuilder (met 3 times, no known… works → LaneRm passes under its real name
- 2026-12-03T17:11:46Z criterion 8 removed: T-7867: Recurring obstacle: failed class: test_lanes.lanerm (met 3 times, no known fix): remove… works — verify with `python3 plugin/tests/run.py test_lanes -k lanerm`
- 2026-12-03T17:11:48Z criterion 7 removed: T-7338: Recurring obstacle: failed class: test_repeats.outsidescripts (met 3 times, no known… works — verify with `python3 plugin/tests/run.py test_repeats -k outsidescripts`
- 2026-12-03T17:11:49Z criterion 6 removed: T-7103: Recurring obstacle: failed class: test_ambient.ambient (met 3 times, no known fix):… works — verify with `python3 plugin/tests/run.py test_ambient -k ambient`
- 2026-12-03T17:11:51Z criterion 5 removed: T-7089: Recurring obstacle: failed class: test_lane_land.handcloseselfunits (met 3 times, no… works — verify with `python3 plugin/tests/run.py test_lane_land -k handcloseselfunits`
- 2026-12-03T17:11:54Z step 1 text: T-6995: Recurring obstacle: failed class: test_guard_sampo.headlesswatchdog (met 3 times, no… → Test-first: add class RecurringObstacleMembers to plugin/tests/test_defect_classes.py (stdlib only): one test imports test_guard_sampo, test_ambient and test_lanes and asserts SameAsFm, Ambient and LaneRm are TestCase classes; another walks plugin/tests/test_*.py with ast and asserts no class name folded to lowercase is headlesswatchdog, headlessbuilder, handcloseselfunits or outsidescripts. Run python3 plugin/tests/run.py test_defect_classes -k RecurringObstacleMembers (it pins current facts; if it fails the facts changed: re-read first).
- 2026-12-03T17:11:55Z step 2 text: T-7066: Recurring obstacle: failed class: test_lanes.headlessbuilder (met 3 times, no known… → Run the three real classes by exact name: run.py test_guard_sampo -k SameAsFm, run.py test_ambient -k Ambient, run.py test_lanes -k LaneRm; record each with sampo task evidence.
- 2026-12-03T17:11:57Z step 4 text: T-7084: Recurring obstacle: failed class: test_lanepilot.headlessbuilder (met 3 times, no known… → Capture two follow-ups (sampo capture --source discovered): run.py -k case-insensitive including the child unittest call; recurring-obstacle capture keeping the class's real case in its criteria.
- 2026-12-03T17:11:58Z step 5 text: T-7089: Recurring obstacle: failed class: test_lane_land.handcloseselfunits (met 3 times, no… → Run sampo check --affected, then sampo task finish T-8368 with the audit that five members were dropped with evidence and three closed under real names.
- 2026-12-03T17:12:06Z step 7 text: T-7338: Recurring obstacle: failed class: test_repeats.outsidescripts (met 3 times, no known… → Prove each stale member: run.py -k headlesswatchdog / headlessbuilder / handcloseselfunits / outsidescripts answers no test matches; then sampo task drop T-6995, T-7066, T-7084, T-7089 and T-7338 each on its own (class named in no module). T-7067, T-7103 and T-7867 close with criteria 2 to 4.
- 2026-12-03T17:12:20Z lane removed: ~/.claude/foreman.lanes/T-8368
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8372 [FIX M, blocked, 8 steps] Batch: Recurring obstacle: failed class: test_…; Recurring obstacle: failed class: test_…; Recurring obstacle: failed c…
- T-6647 [FIX M, planned, 8 steps] Batch: Recurring obstacle: 0 (met 3 times, no …; Recurring obstacle: ls: cannot access '…; Recurring obstacle: head: ca…
- T-8454 [FIX M, planned, 2 steps] Batch: Recurring obstacle: stderr:sampo: refus…; Recurring obstacle: json.decoder.jsonde…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
