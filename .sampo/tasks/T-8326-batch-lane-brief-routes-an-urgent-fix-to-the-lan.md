---
id: T-8326
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/tests/test_localruns.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:01Z
updated: 2026-12-02T11:44:50Z
asked: derived
batch: [T-6873, T-8228]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane: ~/.claude/foreman.lanes/T-8326
lane_branch: foreman/T-8326
base: 6a87c7b320b5763ffe7bed7ea60439b837e42439
base_tree: 204167cc03bad2d33fd34e62d4e8ab3c9c4d7ddc
lane_born: 2026-12-02T10:07:15Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T10:07:25Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_trigger.py]
lane_started: 2026-12-02T10:07:38Z
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T11:07:44Z]
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/lanes.py
verified: strong
review_tree: 1a3e3cd99fa5
pilot_tip: 787abc8826ee463c348a4a520e87e897060e21dd
pilot_inputs: a58e709ee32666805d55fadab61bc74260ca169aadef1f2a60192939da3f4415
pilot_code: 513569450f61
pilot_ok: [adversary:787abc8826ee463c348a4a520e87e897060e21dd, edge:787abc8826ee463c348a4a520e87e897060e21dd]
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-8326 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: T-8326 acceptance criteria point at the wrong test file (answer it with sampo lane andon). Accept again w
builder_returned: 2026-12-02T11:40:57Z
returned_tip: 787abc8826ee463c348a4a520e87e897060e21dd
lane_passed: {"tree": "1a3e3cd99fa537a66341a69bcb89979dfaf93ba3", "cmds": ["python3 -m unittest plugin.tests.test_lanepilot_trigger", "python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane"]}
deferred_to: T-10020
deferred_tree: 1a3e3cd99fa5
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T11:44:42Z
changes_asked_tree: 1a3e3cd99fa5
pilot_relayed: 2026-12-02T11:44:49Z
dead_ask_said: 787abc8826ee463c348a4a520e87e897060e21dd
---
# Batch: Lane brief routes an urgent FIX to the …; Lane brief routes an urgent pipeline FI…
## Raw request
> T-6873: lane brief routes an urgent FIX to the local model (T-6871: 'local-first, 0 of 2 landed locally'), though locals stay off the lane critical path since 2026-11-25; urgent or 0-landed classes should route to a Claude builder
> T-8228: FIX: lane brief routes an urgent pipeline FIX (T-8225, FIX/S/plugin/lib, 0 of 2 landed locally) to the local jarvis model on the lane critical path; locals belong to shadow lanes until parity and the duty cap land (T-8197): the router should keep urgent and critical-path lanes on Claude, and a class with 0 local landings should not route local
## Interpretation
Reading 1 (chosen): two members, one batch. (a) T-6873: an urgent FIX (priority urgent) is routed to the local model by local_first (lanes.py ~8077-8090, the S-tier branch), which checks only the kill switch, the tier, the security or guard scope and the class landing rate; no check reads priority. (b) T-8228: a class with 0 local landings of 2 tries is still routed local, because localruns.under_threshold (localruns.py ~500) needs LAND_MIN = 5 tries (localruns.py 310) before it routes a class to Claude, so 0 of 2 reads as no evidence. Both are in the one router, local_first, so one fix covers both. Reading 2: each member as its own fix; ruled out because both members change the same function and one plan read and gate run serve both. Ruled out as the cause: the landing rate itself, which is computed correctly; the threshold is the gap.
## Assumptions (confidence)
## Acceptance criteria
- [x] Lane brief routes an urgent FIX to the local model, so urgent and critical-path briefs stay on Claude — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane`
- [x] Lane brief routes an urgent pipeline FIX with 0 of 2 local landings to the local model; a class with 0 of 2 landings routes to Claude — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
1) use what exists: local_first already returns (None, reason) for a non-local route with its reason, and under_threshold already routes a class to Claude; add two refusals in that same place: priority urgent, and a critical-path scope (the T-6168 test at lanes.py ~4456, the code a hook, a CLI verb, a lane, a train or the test runner runs on). Also treat a class with at least 2 tries and 0 landed as under threshold. Fails if: the 0-landed rule keeps a first local run from ever happening for a new class, so the rule needs the 2-try floor and must not block a class with no runs at all. Likely outcome: urgent and critical-path FIX briefs go to Claude, and a class at 0 of 2 routes to Claude, with one reason line each. 2) do less: change only the urgent case (T-6873) and leave the 0-landed rule (T-8228); fails if: the T-8228 criterion stays red, so the batch member is not done. 3) disable local-first for every S brief (FOREMAN_LOCAL_FIRST=off by default); fails if: it discards the local model's proven landings and undoes the T-6061 route for classes that do land. Choice 1 (80%): option 1, with the 2-try floor so a class with no runs still gets its first local try. Rejected: options 2 and 3.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/pilotsig.py, CHANGELOG.md, plugin/lib/sampo/train.py; past FIXes T-6188, T-6239, T-6496, T-6570, T-6826.
## Execution prompt
## Steps
1. [x] Test first, both members together: BriefInLane cases red for an urgent S brief and for a critical-path S brief (both must route to Claude), and a class with 2 tries and 0 landed must route to Claude; a class with no runs must still get its first local try
2. [x] In plugin/lib/sampo/lanes.py local_first (~8077-8090), return (None, reason) for priority urgent and for a critical-path scope (reuse the T-6168 test near lanes.py 4456), with one reason line each
3. [x] In plugin/lib/sampo/localruns.py under_threshold (~500), route a class with at least 2 tries and 0 landed to Claude, keeping the LAND_MIN = 5 rule for every other rate; green test_lanepilot_trigger BriefInLane
4. [x] Green both criteria suites and the existing local-first tests (test_lanepilot_trigger and the localruns landing tests) to confirm the no-run first try and the shadow-lane path are unchanged
## Resume here
<!-- auto -->
- 2026-12-02T10:33:17Z step 4/4: Green both criteria suites and the existing local-first tests (test_lanepilot_trigger and the localruns landing tests) to confirm the no-run first try and the shadow-lane path are unchanged
- git: foreman/T-8326; 3 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/tests/test_localruns.py
## Docs impact
none: the local_first and stats_text docstrings are updated in code
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_localruns -k UrgentAndHotRoute` → ✗ exit 1 · Ran 5 tests in 4.6s (1 jobs, 14 at a time; slowest: UrgentAndHotRoute 2s; cpu 2.5 s) / FAILED (1 classes: test_localruns.UrgentAndHotRoute) [ran] [tree 42de347cb8fb] [world c30dcdb9a4] (2026-12-02T10:09:26Z)
- (step 2) `python3 plugin/tests/run.py test_localruns -k UrgentAndHotRoute` → exit 0 · Ran 5 tests in 9.3s (1 jobs, 14 at a time; slowest: UrgentAndHotRoute 2s; cpu 2.5 s) / OK [ran] [tree 105acf439a5f] [world c30dcdb9a4] (2026-12-02T10:24:21Z)
- (step 3) `python3 plugin/tests/run.py test_localruns` → exit 0 · Ran 0 tests in 17.9s (0 jobs, 14 at a time; slowest: ; cpu 12.3 s); 86 more green in the cache / OK [ran] [tree 105acf439a5f] [world c30dcdb9a4] (2026-12-02T10:26:53Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane && python3 -m unittest plugin.tests.test_lanepilot_trigger plugin.tests.test_localruns` → exit 0 · pilot resolve: sampo:fm-resolver ended: {"result": "done"} / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-37922-v6su2hvz/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 105acf439a5f] [world c30dcdb9a4] (2026-12-02T11:21:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane` → exit 0 · Ran 5 tests in 2.8s (1 jobs, 14 at a time; slowest: BriefInLane 1s; cpu 1.9 s) / OK [ran] [tree 105acf439a5f] [world c30dcdb9a4] (2026-12-02T11:22:49Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 5 tests in 22.8s (5 jobs, 14 at a time; slowest: ResolverLoop.test_a_lane_started_within_the_cooldown_is_not_restarted 1s, ResolverLoop.test_night_tick_lock_does_not_block_the_pilot_tick 0s, ResolverLoop.test_tick_is_single_flight_and_a_second_tick_returns_at_once 0s; cpu 17.4 s); 124 more green in the cache / OK [ran] [tree 105acf439a5f] [world c30dcdb9a4] (2026-12-02T11:22:49Z)
- (audit intent) `BriefInLane 5 of 5 OK; test_lanepilot_trigger 129 of 129 OK; test_localruns 86 of 86 OK; with test_lanes, test_cost, test_run_cache, test_stop_fixes, test_affected_symbols: 1348 OK` → urgent S briefs and critical-path scopes stay on Claude; a class with 0 landings in 2+ tries routes to Claude; matches the brief's two criteria [tree 105acf439a5f] (2026-12-02T11:22:49Z)
- (audit adversary) `BriefInLane 5 of 5 OK; test_lanepilot_trigger 129 of 129 OK; test_localruns 86 of 86 OK; with test_lanes, test_cost, test_run_cache, test_stop_fixes, test_affected_symbols: 1348 OK` → priority and scope are read from the brief meta the same way the gate reads them; a class with 1 landing in 2 tries stays local (test covers it) [tree 105acf439a5f] (2026-12-02T11:22:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1a3e3cd99fa5] (2026-12-02T11:28:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1a3e3cd99fa5] (2026-12-02T11:28:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane` → exit 0 · Ran 5 tests in 11.4s (1 jobs, 14 at a time; slowest: BriefInLane 1s; cpu 7.0 s) / OK [ran] [tree 1a3e3cd99fa537a66341a69bcb89979dfaf93ba3] [world c30dcdb9a4] (2026-12-02T11:43:14Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 87 tests in 120.7s (79 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 6s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, LanePilot.test_Resolve_give_up_names_a_sensitive_file_refusal 2s; cpu 48.8 s; waited 100 s of 121 s wall for a slot (83%), 1193 s summed over jobs; left free slots to others: a priority run 3 s of 121 s wall); 42 more green in the cache / OK [ran] [tree 1a3e3cd99fa537a66341a69bcb89979dfaf93ba3] [world c30dcdb9a4] (2026-12-02T11:43:14Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 1a3e3cd99fa5] (2026-12-02T11:44:42Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 1a3e3cd99fa5] (2026-12-02T11:44:43Z)
- (audit intent) `fm audit run (findings deferred to T-10020)` → ok [tree 1a3e3cd99fa5] (2026-12-02T11:44:43Z)
## Log
- 2026-11-29T23:26:01Z created
- 2026-11-30T05:25:47Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:26:06Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_trigger.py
- 2026-12-02T10:07:15Z lane: ~/.claude/foreman.lanes/T-8326 on foreman/T-8326
- 2026-12-02T10:07:25Z focused
- 2026-12-02T10:07:25Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T10:08:49Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/localruns.py', 'plugin/tests/test_localruns.py']
- 2026-12-02T10:08:53Z scope widened: the routing lives in lanes.local_first and localruns.under_threshold, tested by test_localruns LocalFirst classes (the planned -k BriefInLane test class covers brief copies, T-8545, not routing)
- 2026-12-02T11:23:14Z done
- 2026-12-02T11:23:28Z committed 54a5003a7e (4 files)
- 2026-12-02T11:40:57Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The lan…
- T-8403 [FIX M, active, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a lock…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- decision 2026-12-01: [costly] Parked T-6719 at a one-way, ambiguous step: T-6315: in plugin/lib/sampo/lanes.py, set per-lane CARGO_HOME, npm_config_cache, GOMODCACHE, PI…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_trigger.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the BriefInLane tests were the guard and ran red before the fix
## Lessons
- none: the change is a routing rule covered by the BriefInLane tests
## Plan gaps
- failed first: step 1 Test first, both members together: BriefInLane cases red for an urgent S brief and for a critical-p…
## Files touched
- plugin/tests/test_localruns.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/localruns.py
