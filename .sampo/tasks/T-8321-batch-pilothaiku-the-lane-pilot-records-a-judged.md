---
id: T-8321
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:55Z
updated: 2026-12-02T12:57:52Z
asked: derived
batch: [T-6860, T-6863]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 68afbf197d0ce51104027daf35bc0223a152ee3b
base_tree: 1c11b8a14e0f25ff70229cbe8d4cc219a9515de3
lane_born: 2026-12-02T10:08:08Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T10:08:12Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 88 changed lines
verified: strong
review_tree: bd47aa9d502f
pilot_tip: 99e7f98f719971ba107fa35758521603155abe46
pilot_inputs: 1b9fb7d3e6b5fbc97def4d0607fad249679eaaaf4a79432d55af234d5061d3c0
pilot_code: 513569450f61
pilot_ok: [adversary:99e7f98f719971ba107fa35758521603155abe46, edge:99e7f98f719971ba107fa35758521603155abe46]
changes_asked: a354b7ea59ec0ba9f
changes_asked_at: 2026-12-02T11:19:39Z
changes_asked_tree: 9a8461cbd1e4
pilot_relayed: 2026-12-02T10:50:07Z
pilot_outcome: accepted
pilot_reason: 
recoveries: [run_unfinished@2026-12-02T10:55:35Z]
builder_returned: 2026-12-02T11:31:09Z
returned_tip: 2b40d7ef9b25091db95adadd50d21f95f38fce56
deferred_to: T-10018
deferred_tree: bd47aa9d502f
reviewed_tip: 2b40d7ef9b25091db95adadd50d21f95f38fce56
accepted_tip: 2b40d7ef9b25091db95adadd50d21f95f38fce56
accepted_at: 1796211661.1
lane_stop: merged 2026-12-02T12:57:41Z
---
# Batch: PilotHaiku:…; The lane pilot records a judged lens's …
## Raw request
> T-6860: PilotHaiku: test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run and test_a_busy_lock_costs_no_wait_between_two_paid_runs fail on base a186b5b2e too: the T-6322 rule clears ok audits when a pilot_lens line is unlogged, the tests expect accept to succeed
> T-6863: The lane pilot records a judged lens's ok audit inside one _busy loop: a LockTimeout mid-loop leaves a partial set of ok audits (tree-bound, harmless today); take one lock for all lenses (lanepilot.pilot)
## Interpretation
Reading 1: do T-6860, T-6863 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8321. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6860: PilotHaiku:… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
- [x] T-6863: The lane pilot records a judged lens's ok audit inside one _busy loop: a LockTimeout… works — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k OneLockAcrossLenses`
## Non-goals
## Approach (options → choice → why)
1. use what exists: take one _busy lock around the whole judged-lens loop in lanepilot.pilot so the ok audits are written together, and read the T-6322 unlogged-lens rule against the two T-6860 tests before editing either; fails if: the rule is right and the tests are wrong, so the fix must change the tests, which a reviewer may read as weakening them. 2. do less: take the lock once and leave the T-6860 tests red as known; likely outcome: the batch fails its own gate on the T-6860 members. 3. batched audit append: write all ok audits in one append; fails if: another reader expects one line per lens. Choice 1 (65%): one lock is the smallest change to the loop, and the rule-versus-test question is settled by reading the T-6322 decision before any edit.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py; past FIXes T-5899, T-6188, T-6239, T-6496, T-6570.
## Execution prompt
## Steps
1. [x] T-6860: PilotHaiku:…
2. [x] T-6863: The lane pilot records a judged lens's ok audit inside one _busy loop: a LockTimeout…
## Resume here
## Docs impact
CHANGELOG.md: the Everything-else entry for the lane pilot now names the judge's audit wait (T-6322, T-6860) with T-6863.
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 116 tests in 53.8s (7 jobs, 14 at a time; slowest: LanePilot 29s, ChangesAskedRelay 2s, ClosedUnmerged 2s; cpu 33.0 s; waited 12 s of 54 s wall for a slot (21%), 30 s summed over jobs); 13 more green in the cache / OK [ran] [tree 66406ce29acd] [world c30dcdb9a4] (2026-12-02T10:31:25Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k OneLockAcrossLenses` → exit 0 · Ran 2 tests in 14.3s (1 jobs, 14 at a time; slowest: OneLockAcrossLenses 1s; cpu 2.0 s; waited 10 s of 14 s wall for a slot (68%), 10 s summed over jobs) / OK [ran] [tree 66406ce29acd] [world c30dcdb9a4] (2026-12-02T10:31:43Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T10:31:25Z [ran] [tree 66406ce29acd] [world c30dcdb9a4] (2026-12-02T10:41:44Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k OneLockAcrossLenses` → ✗ exit 1 · run.py: no test matches test_lanes with -k OneLockAcrossLenses [ran] [tree 66406ce29acd] [world c30dcdb9a4] (2026-12-02T10:41:44Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix -k OneLockAcrossLenses` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T10:31:43Z [ran] [tree 66406ce29acd] [world c30dcdb9a4] (2026-12-02T10:41:57Z)
- (audit edge) `python3 -m unittest plugin.tests.test_lanepilot_trigger: 116 OK; test_lanepilot_fix full module: 130 OK (Round6 flaky once, green on rerun); OneLockAcrossLenses: 2 OK; named T-6860 busy-lock tests (test_lanepilot a_busy): 13 OK` → judged set empty guarded by if stuck; mutate given event None logs no duplicate; lock counts take only the project dir (views lock is regen's own); a busy take writes none of the set [tree 66406ce29acd] (2026-12-02T10:41:57Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 16.7s (0 jobs, 14 at a time; slowest: ; cpu 12.3 s); 129 more green in the cache / OK [ran] [tree 9e7c9e75aa645425516020207e36f7d0cea29e51] [world c30dcdb9a4] (2026-12-02T10:44:08Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix -k OneLockAcrossLenses` → exit 0 · Ran 2 tests in 23.2s (1 jobs, 14 at a time; slowest: OneLockAcrossLenses 1s; cpu 2.0 s; waited 20 s of 23 s wall for a slot (87%), 20 s summed over jobs) / OK [ran] [tree 9e7c9e75aa645425516020207e36f7d0cea29e51] [world c30dcdb9a4] (2026-12-02T10:44:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9e7c9e75aa64] (2026-12-02T10:47:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ba9011971c84] (2026-12-02T10:50:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ba9011971c84] (2026-12-02T10:50:06Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 37 tests in 58.2s (6 jobs, 14 at a time; slowest: ChangesAskedRelay 3s, ClosedUnmerged 3s, BriefInLane 2s; cpu 26.6 s; waited 20 s of 58 s wall for a slot (35%), 105 s summed over jobs); 92 more green in the cache / OK [ran] [tree ba9011971c84013e65f4101a8a06529c6487ab6e] [world c30dcdb9a4] (2026-12-02T10:52:42Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix -k OneLockAcrossLenses` → exit 0 · Ran 2 tests in 26.8s (1 jobs, 14 at a time; slowest: OneLockAcrossLenses 3s; cpu 2.1 s; waited 20 s of 27 s wall for a slot (75%), 20 s summed over jobs) / OK [ran] [tree ba9011971c84013e65f4101a8a06529c6487ab6e] [world c30dcdb9a4] (2026-12-02T10:52:42Z)
- (audit intent) `test_lanepilot_trigger 129 OK; test_lanepilot_fix full 189 OK (before the log reorder); after it: test_lanepilot_fix -k Declined 8 OK, -k Judged 1 OK, -k OneLock 2 OK; test_lanepilot PilotHaiku busy_ledger_on and busy_lock_costs 1 OK each` → changes needed, fixed: pilot_judge now logs the judge's own verdict before the T-6322 withholding; the T-6860 tests pass at base and HEAD and run directly; the withholding follows the review path's round-wide rule and stays in this change; CHANGELOG kept as the user-facing line [tree 8b1182966d9f] (2026-12-02T11:30:13Z)
- (audit adversary) `test_lanepilot_trigger 129 OK; test_lanepilot_fix full 189 OK (before the log reorder); after it: test_lanepilot_fix -k Declined 8 OK, -k Judged 1 OK, -k OneLock 2 OK; test_lanepilot PilotHaiku busy_ledger_on and busy_lock_costs 1 OK each` → ok, no verified findings; the destructive sinks are outside this diff [tree 8b1182966d9f] (2026-12-02T11:30:13Z)
- (audit edge) `test_lanepilot_trigger 129 OK; test_lanepilot_fix full 189 OK (before the log reorder); after it: test_lanepilot_fix -k Declined 8 OK, -k Judged 1 OK, -k OneLock 2 OK; test_lanepilot PilotHaiku busy_ledger_on and busy_lock_costs 1 OK each` → ok, no verified findings; a busy lock gets three tries then a hand-back [tree 8b1182966d9f] (2026-12-02T11:30:13Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 83 tests in 268.9s (80 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 2s; cpu 52.2 s; waited 247 s of 269 s wall for a slot (92%), 2630 s summed over jobs; left free slots to others: a priority run 30 s of 269 s wall); 45 more green in the cache; joined 1 class from a run beside this one (test_lanepilot_trigger.RemovalCopies: 1 of this run's tests) / OK [ran] [tree bd47aa9d502f046cff95ff65581fb94c331732f6] [world c30dcdb9a4] (2026-12-02T11:35:45Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix -k OneLockAcrossLenses` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 14 at a time; slowest: OneLockAcrossLenses 1s; cpu 1.9 s) / OK [ran] [tree bd47aa9d502f046cff95ff65581fb94c331732f6] [world c30dcdb9a4] (2026-12-02T11:35:45Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 79 tests in 324.2s (80 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 6s, LanePilot.test_Resolve_give_up_names_a_sensitive_file_refusal 3s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 3s; cpu 53.9 s; waited 300 s of 324 s wall for a slot (92%), 3081 s summed over jobs; left free slots to others: a priority run 30 s of 324 s wall); 45 more green in the cache; joined 1 class from a run beside this one (test_lanepilot_trigger.BriefInLane: 5 of this run's tests) / OK [ran] [tree bd47aa9d502f046cff95ff65581fb94c331732f6] [world c30dcdb9a4] (2026-12-02T11:37:26Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix -k OneLockAcrossLenses` → exit 0 · Ran 2 tests in 3.6s (1 jobs, 14 at a time; slowest: OneLockAcrossLenses 2s; cpu 1.9 s) / OK [ran] [tree bd47aa9d502f046cff95ff65581fb94c331732f6] [world c30dcdb9a4] (2026-12-02T11:37:26Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree bd47aa9d502f] (2026-12-02T11:40:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bd47aa9d502f] (2026-12-02T11:40:28Z)
- (audit intent) `fm audit run (findings deferred to T-10018)` → ok [tree bd47aa9d502f] (2026-12-02T11:40:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bd47aa9d502f] (2026-12-02T11:40:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bd47aa9d502f] (2026-12-02T11:40:48Z)
- (audit intent) `fm audit run (findings deferred to T-10018)` → ok [tree bd47aa9d502f] (2026-12-02T11:40:48Z)
## Log
- 2026-11-29T23:25:55Z created
- 2026-11-30T08:35:03Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:35:20Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py
- 2026-12-02T10:08:08Z lane: ~/.claude/foreman.lanes/T-8321 on foreman/T-8321
- 2026-12-02T10:08:12Z focused
- 2026-12-02T10:08:12Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T10:14:31Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_lanepilot_fix.py']
- 2026-12-02T10:14:34Z scope widened to plugin/tests/test_lanepilot_fix.py: the T-6863 test (OneLockAcrossLenses) sits beside the judge-path tests (DeclinedAll) that use its FixCase lane fixture; the brief's named test_lanes -k target has no judged-lens fixture
- 2026-12-02T10:41:49Z criterion 2 verify: `python3 plugin/tests/run.py test_lanes -k OneLockAcrossLenses` → `python3 plugin/tests/run.py test_lanepilot_fix -k OneLockAcrossLenses`
- 2026-12-02T10:41:50Z criterion 2 verify moved from test_lanes -k OneLockAcrossLenses (no such test there) to test_lanepilot_fix -k OneLockAcrossLenses, where the T-6863 test sits beside the judge-path FixCase fixture
- 2026-12-02T10:42:21Z done
- 2026-12-02T10:42:42Z committed bcd0d40ca1 (3 files)
- 2026-12-02T10:43:23Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T10:59:23Z steer: T-6860's two named tests pass at base 6a87c7b320 and at HEAD (checked in a temp worktree); the trigger suite is green (129 tests); the judge path now honours the T-6322 unlogged-verdict rule; _record_judged saves the brief before its ledger lines
- 2026-12-02T11:16:36Z scope: CHANGELOG.md is the user-facing changelog entry for this change (the one line naming the judge's audit wait); it was in the round-1 fix commit and the judge-guard wording needs it
- 2026-12-02T11:30:36Z done
- 2026-12-02T11:30:48Z committed 2b40d7ef9b (3 files)
- 2026-12-02T11:31:09Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T12:57:41Z merged foreman/T-8321 in merge train
- 2026-12-02T12:57:52Z lane removed: ~/.claude/foreman.lanes/T-8321
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7466 [FIX M, active, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait … — lesson: a spen…
- T-6846 [FIX M, active, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merge…
- T-6712 [FEATURE S, done, 2 steps] Batch: Catch it earlier (T-3929): no test ran …; Catch it earlier (T-4445): the survey, …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py; re-ground the plan against them before editing
## Files touched
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_lanepilot_fix.py
- CHANGELOG.md
## Lessons
- A test named in a batch can pass on base already: check its status at base before writing code for it (T-6860 passed at base 6a87c7b320)
