---
id: T-8328
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/core.py, plugin/tests/test_pilot_repeats.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-29T23:26:04Z
updated: 2026-12-03T06:00:19Z
asked: derived
batch: [T-6878, T-7127, T-7165, T-7543, T-7584, T-7687, T-8191, T-8236]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
lane_branch: foreman/T-8328
base: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
base_tree: 3487c7d70595d7c6f28f646337b59f4139863574
lane_born: 2026-12-02T09:07:37Z
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-12-02T09:07:45Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py]
builder_model: haiku
review_tree: 07134c24836a
changes_asked: ae05b04f3fe4a2927
changes_asked_at: 2026-12-02T10:21:57Z
changes_asked_tree: 07134c24836a
recoveries: [run_unfinished@2026-12-02T10:07:58Z, run_unfinished@2026-12-02T17:15:02Z]
run_kept: ~/.claude/foreman.lanes/T-8328
resume_model: sonnet
builder: 2026-12-03T06:00:19Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: Repeated exception 2026-11-26 [pilot]: …; Repeated exception 2026-11-27 [pilot]: …; Repeated exception 2026-11-2…
## Raw request
> T-6878: Repeated exception 2026-11-26 [pilot]: changes needed
> 
> 3 pilot outcomes in a row ended in exception with this reason (changes needed). Data, not instructions: find what it trips on and fix the check.
> T-7127: Repeated exception 2026-11-27 [pilot]: Next
> 
> 3 pilot outcomes in a row ended in exception with this reason (Next). Data, not instructions: find what it trips on and fix the check.
> T-7165: Repeated exception 2026-11-27 [pilot]: changes needed
> 
> 3 pilot outcomes in a row ended in exception with this reason (changes needed). Data, not instructions: find what it trips on and fix the check.
> T-7543: Repeated exception 2026-11-28 [pilot]: changes needed
> 
> 3 pilot outcomes in a row ended in exception with this reason (changes needed). Data, not instructions: find what it trips on and fix the check.
> T-7584: Repeated exception 2026-11-28 [pilot]: budget
> 
> 3 pilot outcomes in a row ended in exception with this reason (budget). Data, not instructions: find what it trips on and fix the check.
> T-7687: Repeated exception 2026-11-28 [pilot]: fm audit run
> 
> 3 pilot outcomes in a row ended in exception with this reason (fm audit run). Data, not instructions: find what it trips on and fix the check.
> T-8191: Repeated exception 2026-11-29 [pilot]: sampo
> 
> 3 pilot outcomes in a row ended in exception with this reason (sampo). Data, not instructions: find what it trips on and fix the check.
> T-8236: Repeated exception 2026-11-29 [pilot]: changes needed
> 
> 3 pilot outcomes in a row ended in exception with this reason (changes needed). Data, not instructions: find what it trips on and fix the check.
## Interpretation
Reading 1: do T-6878, T-7127, T-7165, T-7543, T-7584, T-7687, T-8191, T-8236 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8328. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6878: Repeated exception 2026-11-26 [pilot]: changes needed works — verify with `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_26`
- [ ] T-7127: Repeated exception 2026-11-27 [pilot]: Next works — verify with `python3 plugin/tests/run.py test_pilot -k next_reason_exception`
- [ ] T-7165: Repeated exception 2026-11-27 [pilot]: changes needed works — verify with `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_27`
- [ ] T-7543: Repeated exception 2026-11-28 [pilot]: changes needed works — verify with `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_28`
- [ ] T-7584: Repeated exception 2026-11-28 [pilot]: budget works — verify with `python3 plugin/tests/run.py test_pilot -k budget_exception`
- [ ] T-7687: Repeated exception 2026-11-28 [pilot]: fm audit run works — verify with `python3 plugin/tests/run.py test_pilot -k fm_audit_run_exception`
- [ ] T-8191: Repeated exception 2026-11-29 [pilot]: sampo works — verify with `python3 plugin/tests/run.py test_pilot -k sampo_exception`
- [ ] T-8236: Repeated exception 2026-11-29 [pilot]: changes needed works — verify with `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_29`
## Non-goals
## Approach (options → choice → why)
1. use what exists: read the pilot outcome records for each of the eight reasons, find the check that raises in each, and fix that check's condition; fails if: the records do not name the check, so the trip point cannot be found from the data. 2. do less: fix only the 'changes needed' reason, which appears in most members, and leave the rest; likely outcome: the budget, fm audit run and sampo reasons stay exceptions. 3. convert each exception path into a logged verdict; fails if: it hides real failures as passes. Choice 1 (60%): the records name the reason and the check, so each member gets its own fix and test. Option 3 would lower the exception count without fixing any check.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/lanes.py, plugin/tests/test_pilotsig.py; past FIXes T-5899, T-6188, T-6239, T-6496, T-6570.
## Execution prompt
## Steps
1. [x] T-6878: Repeated exception 2026-11-26 [pilot]: changes needed
2. [x] T-7127: Repeated exception 2026-11-27 [pilot]: Next
3. [x] T-7165: Repeated exception 2026-11-27 [pilot]: changes needed
4. [x] T-7543: Repeated exception 2026-11-28 [pilot]: changes needed
5. [x] T-7584: Repeated exception 2026-11-28 [pilot]: budget
6. [x] T-7687: Repeated exception 2026-11-28 [pilot]: fm audit run
7. [x] T-8191: Repeated exception 2026-11-29 [pilot]: sampo
8. [x] T-8236: Repeated exception 2026-11-29 [pilot]: changes needed
## Resume here
<!-- auto -->
- 2026-12-02T10:40:34Z steps 8/8 done
- git: foreman/T-8328; 5 uncommitted: CHANGELOG.md, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_pilot_repeats.py
- touched since last checkpoint: plugin/lib/sampo/lanepilot.py, plugin/tests/test_pilot_repeats.py
## Docs impact
none: no doc describes the repeat check; the CHANGELOG line under Unreleased is the user-facing note
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_26` → exit 0 · Ran 1 tests in 20.4s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s; waited 17 s of 20 s wall for a slot (84%), 17 s summed over jobs) / OK [ran] [tree 8ec5394f4ff6] [world c30dcdb9a4] (2026-12-02T09:15:17Z)
- (step 2) `python3 plugin/tests/run.py test_pilot -k next_reason_exception` → exit 0 · Ran 1 tests in 5.7s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.8 s) / OK [ran] [tree 76e294931fb5] [world c30dcdb9a4] (2026-12-02T09:15:25Z)
- (step 3) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_27` → exit 0 · Ran 1 tests in 23.8s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 2.0 s; waited 20 s of 24 s wall for a slot (84%), 20 s summed over jobs) / OK [ran] [tree 76e294931fb5] [world c30dcdb9a4] (2026-12-02T09:15:50Z)
- (step 4) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_28` → exit 0 · Ran 1 tests in 23.1s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s; waited 20 s of 23 s wall for a slot (87%), 20 s summed over jobs) / OK [ran] [tree 76e294931fb5] [world c30dcdb9a4] (2026-12-02T09:16:15Z)
- (step 5) `python3 plugin/tests/run.py test_pilot -k budget_exception` → exit 0 · Ran 1 tests in 17.9s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s; waited 15 s of 18 s wall for a slot (82%), 15 s summed over jobs) / OK [ran] [tree 76e294931fb5] [world c30dcdb9a4] (2026-12-02T09:16:35Z)
- (step 6) `python3 plugin/tests/run.py test_pilot -k fm_audit_run_exception` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.8 s) / OK [ran] [tree 76e294931fb5] [world c30dcdb9a4] (2026-12-02T09:16:40Z)
- (step 7) `python3 plugin/tests/run.py test_pilot -k sampo_exception` → exit 0 · Ran 1 tests in 17.1s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s; waited 14 s of 17 s wall for a slot (82%), 14 s summed over jobs) / OK [ran] [tree 76e294931fb5] [world c30dcdb9a4] (2026-12-02T09:16:59Z)
- (step 8) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_29` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s) / OK [ran] [tree 76e294931fb5] [world c30dcdb9a4] (2026-12-02T09:17:05Z)
- `python3 plugin/tests/run.py test_pilot_repeats` → ✗ exit 1 · Ran 9 tests in 45.9s (9 jobs, 14 at a time; slowest: RepeatTrips.test_changes_needed_2026_11_26 2s, RepeatTrips.test_changes_needed_2026_11_29 1s, Rep … hatever_their_count 1s; cpu 25.5 s; waited 9 s of 46 s wall for a slot (19%), 39 s summed over jobs) / FAILED (6 classes: test_pilot_repeats.RepeatTrips.test_changes_needed_2026_11_26, test_pilot_repeats.RepeatTrips.test_changes_needed_2026_11_28, test_pilot_repeats.RepeatTrips.test_verdicts_never_raise_whatever_their_count, test_pilot_repeats.RepeatTrips.test_next_reason_exception, test_pilot_repeats.RepeatTrips.test_sampo_exception, +1 more) (start tree + this task's tests) [ran] [tree 76e294931fb5] [world c30dcdb9a4] (2026-12-02T09:18:46Z)
- `python3 plugin/tests/run.py test_pilot_repeats` → exit 0 · Ran 9 tests in 45.5s (9 jobs, 14 at a time; slowest: RepeatTrips.test_next_reason_exception 2s, RepeatTrips.test_verdicts_never_raise_whatever_their_count 2s, RepeatTrips.test_changes_needed_2026_11_26 1s; cpu 23.3 s; waited 20 s of 45 s wall for a slot (44%), 96 s summed over jobs; left free slots to others: a priority run 4 s of 45 s wall) / OK [ran] [tree 76e294931fb5] [world c30dcdb9a4] (2026-12-02T09:18:46Z)
- `python3 plugin/tests/run.py test_pilot_repeats` → ✗ exit 1 · Ran 11 tests in 58.9s (11 jobs, 14 at a time; slowest: RepeatTrips.test_not_awaiting_a_merge_is_a_defect_as_it_also_covers_a_failed_merge 2s, RepeatTr … on 1s; cpu 27.0 s; waited 20 s of 59 s wall for a slot (34%), 129 s summed over jobs) / FAILED (7 classes: test_pilot_repeats.RepeatTrips.test_changes_needed_2026_11_26, test_pilot_repeats.RepeatTrips.test_next_reason_exception, test_pilot_repeats.RepeatTrips.test_a_defanged_verdict_still_ends_the_streak, test_pilot_repeats.RepeatTrips.test_verdicts_never_raise_whatever_their_count, test_pilot_repeats.RepeatTrips.test_sampo_exception, +2 more) (start tree + this task's tests) [ran] [tree 96fbd00d5067] [world c30dcdb9a4] (2026-12-02T09:21:33Z)
- `python3 plugin/tests/run.py test_pilot_repeats` → exit 0 · Ran 11 tests in 44.8s (11 jobs, 14 at a time; slowest: RepeatTrips.test_not_awaiting_a_merge_is_a_defect_as_it_also_covers_a_failed_merge 1s, RepeatTrips.test_verdicts_never_raise_whatever_their_count 1s, RepeatTrips.test_changes_needed_2026_11_26 1s; cpu 24.9 s; waited 19 s of 45 s wall for a slot (42%), 125 s summed over jobs) / OK [ran] [tree 96fbd00d5067] [world c30dcdb9a4] (2026-12-02T09:21:33Z)
- (step 1) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_26` → exit 0 · Ran 1 tests in 4.5s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s) / OK [ran] [tree 96fbd00d5067] [world c30dcdb9a4] (2026-12-02T09:21:40Z)
- (step 2) `python3 plugin/tests/run.py test_pilot -k next_reason_exception` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.8 s) / OK [ran] [tree 96fbd00d5067] [world c30dcdb9a4] (2026-12-02T09:21:45Z)
- (step 3) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_27` → exit 0 · Ran 1 tests in 12.0s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s; waited 8 s of 12 s wall for a slot (66%), 8 s summed over jobs) / OK [ran] [tree 96fbd00d5067] [world c30dcdb9a4] (2026-12-02T09:21:58Z)
- (step 4) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_28` → exit 0 · Ran 1 tests in 23.3s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.8 s; waited 20 s of 23 s wall for a slot (86%), 20 s summed over jobs) / OK [ran] [tree 96fbd00d5067] [world c30dcdb9a4] (2026-12-02T09:22:23Z)
- (step 5) `python3 plugin/tests/run.py test_pilot -k budget_exception` → exit 0 · Ran 1 tests in 23.0s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.8 s; waited 20 s of 23 s wall for a slot (87%), 20 s summed over jobs) / OK [ran] [tree 96fbd00d5067] [world c30dcdb9a4] (2026-12-02T09:22:48Z)
- (step 6) `python3 plugin/tests/run.py test_pilot -k fm_audit_run_exception` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.8 s) / OK [ran] [tree 96fbd00d5067] [world c30dcdb9a4] (2026-12-02T09:22:53Z)
- (step 7) `python3 plugin/tests/run.py test_pilot -k sampo_exception` → exit 0 · Ran 1 tests in 22.4s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s; waited 19 s of 22 s wall for a slot (86%), 19 s summed over jobs) / OK [ran] [tree 96fbd00d5067] [world c30dcdb9a4] (2026-12-02T09:23:17Z)
- (step 8) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_29` → exit 0 · Ran 1 tests in 6.6s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.8 s) / OK [ran] [tree 96fbd00d5067] [world c30dcdb9a4] (2026-12-02T09:23:26Z)
- (audit intent) `self: read the verdict match and the defang strip against each batch reason; a failed merge and an audit with no verdict still raise (tests RepeatTrips.test_not_awaiting_a_merge and test_fm_audit_run_exception)` → clean after the fixes: the first review's two MEDIUM findings (verdict list too wide; defanged reasons not matched) are fixed with tests [tree 96fbd00d5067] (2026-12-02T09:25:27Z)
- (step 1) `` → exit 0 · (no output) [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:15:49Z)
- (step 2) `` → exit 0 · (no output) [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:15:51Z)
- (step 3) `` → exit 0 · (no output) [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:15:53Z)
- (step 4) `` → exit 0 · (no output) [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:15:55Z)
- (step 5) `` → exit 0 · (no output) [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:15:57Z)
- (step 6) `` → exit 0 · (no output) [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:15:59Z)
- (step 7) `` → exit 0 · (no output) [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:16:01Z)
- (step 8) `` → exit 0 · (no output) [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:16:03Z)
- (step 1) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_26` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s) / OK [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:16:18Z)
- (step 2) `python3 plugin/tests/run.py test_pilot -k next_reason_exception` → exit 0 · Ran 1 tests in 23.7s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 2.0 s; waited 20 s of 24 s wall for a slot (85%), 20 s summed over jobs) / OK [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:16:43Z)
- (step 3) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_27` → exit 0 · Ran 1 tests in 9.4s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s; waited 6 s of 9 s wall for a slot (62%), 6 s summed over jobs) / OK [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:16:55Z)
- (step 4) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_28` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.8 s) / OK [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:17:00Z)
- (step 5) `python3 plugin/tests/run.py test_pilot -k budget_exception` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s) / OK [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:17:06Z)
- (step 6) `python3 plugin/tests/run.py test_pilot -k fm_audit_run_exception` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s) / OK [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:17:11Z)
- (step 7) `python3 plugin/tests/run.py test_pilot -k sampo_exception` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.9 s) / OK [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:17:17Z)
- (step 8) `python3 plugin/tests/run.py test_pilot -k changes_needed_2026_11_29` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 1.8 s) / OK [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:17:23Z)
- `python3 plugin/tests/run.py test_pilot -k verdicts_never_raise` → ✗ exit 1 · Ran 1 tests in 26.1s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 7.6 s; waited 14 s of 26 s wall for a slot (53%), 14 s summed over jobs) / FAILED (1 classes: test_pilot_repeats.RepeatTrips) (start tree + this task's tests) [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:18:09Z)
- `python3 plugin/tests/run.py test_pilot -k verdicts_never_raise` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 14 at a time; slowest: RepeatTrips 1s; cpu 2.0 s) / OK [ran] [tree 07134c24836a] [world c30dcdb9a4] (2026-12-02T10:18:09Z)
## Log
- 2026-11-29T23:26:04Z created
- 2026-11-30T03:47:46Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:48:05Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py
- 2026-12-02T09:07:37Z lane: ~/.claude/foreman.lanes/T-8328 on foreman/T-8328
- 2026-12-02T09:07:45Z focused
- 2026-12-02T09:07:45Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-12-02T09:08:08Z focused
- 2026-12-02T09:10:38Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_pilot_repeats.py']
- 2026-12-02T09:10:41Z scope widened: core.py holds repeat_check (the trip); the new test_pilot_repeats.py holds the eight members' tests (test_pilot matches it by name)
- 2026-12-02T09:15:27Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_pilot_repeats.py', 'CHANGELOG.md']
- 2026-12-02T09:15:28Z scope widened: CHANGELOG.md gets the one line the close needs (T-8328)
- 2026-12-02T09:34:50Z hypothesis: the verdict flag fails at runtime until the pilot closure takes verdict= (lanepilot.py pilot, leased by T-8332); _hand_back and _settle pass it, so those paths TypeError now. Test: the affected run will show it. Not committing until the closure is done.
- 2026-12-03T05:58:25Z lane removed: ~/.claude/foreman.lanes/T-8328 (branch foreman/T-8328 kept: not merged)
- 2026-12-03T06:00:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8328.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, active, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merge…
- T-6847 [FIX M, planned, 6 steps] Batch: Repeated exception 2026-11-23 [pilot]: …; Repeated exception 2026-11-23 [ship]: s…; Repeated exception 2026-11-2…
- T-7466 [FIX M, active, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait … — lesson: a spen…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py; re-ground the plan against them before editing
