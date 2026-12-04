---
id: T-7909
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/recover.py, plugin/lib/sampo/lanes.py, plugin/tests/test_recover.py, plugin/tests/test_recover_cause.py]
depends_on: []
source: discovered
created: 2026-11-29T07:44:57Z
updated: 2026-12-03T06:32:24Z
asked: derived
plan_verify: [python3 plugin/tests/test_recover.py, python3 plugin/tests/test_recover_cause.py, python3 plugin/tests/test_lanes.py]
lane_branch: foreman/T-7909
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T22:30:11Z
plan0_scope: [plugin/lib/sampo/recover.py, plugin/lib/sampo/lanes.py, plugin/tests/test_recover.py, plugin/tests/test_recover_cause.py]
builder_model: haiku
review_tree: 0117a60ce25b
changes_asked: a8893f80ff342b488
changes_asked_at: 2026-11-29T22:48:22Z
changes_asked_tree: 0117a60ce25b
paused_tree: 0a90d225532298f4fb90bf38e4bb501f0f0e9312
run_kept: ~/.claude/foreman.lanes/T-7909
parked_tip: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
parked_for: T-9533
builder: 2026-12-03T06:32:24Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# fm lane recover refuses every stuck lane (25 of 25 at 01:30 2026-11-29: no builder to…
## Raw request
> FIX: fm lane recover refuses every stuck lane (25 of 25 at 01:30 2026-11-29: no builder to recover / no lane to recover (blocked) / ended with a commit and no report): a parked lane with no builder needs one verb that starts its fix session, not a refusal
## Interpretation
Reading 1: fm lane recover should give every stopped lane a way forward: a parked or conflict lane with no live builder gets its fix session started (as fm lane brief does), instead of the refusals seen on 25 of 25 lanes at 01:30 2026-11-29 ('no builder to recover', 'no lane to recover (blocked)', 'ended with a commit and no report'). Reading 2: recover is only for crashed builders, and the refusal should name the verb that does help. Reading 1 is chosen: the user asked for no hand work overnight, and naming a verb still needs someone to run it.
## Assumptions (confidence)
## Acceptance criteria
- [x] recover on a parked lane with no builder starts its fix session or prints the one Agent call, never a bare refusal — verify with `python3 plugin/tests/run.py test_recover`
- [x] recover on a lane the runner holds a lease for starts nothing and says who holds it — verify with `python3 plugin/tests/run.py test_recover`
- [ ] lane tests stay green — verify with `python3 plugin/tests/run.py test_lanes test_recover`
## Non-goals
## Approach (options → choice → why)
1) do less: improve the refusal text to name fm lane brief. Likely outcome: clearer; fails because a sleeping lead still runs nothing. 2) use what exists: recover falls through to the same path fm lane brief and the runner's pilot fix session use (a fix brief that merges trunk first), for parked, conflict and commit-without-report lanes; blocked tasks unblock only when the block came from the lane's park. Likely outcome: every stuck lane gets one session; fails if it starts a duplicate session for a lane the runner already works, so it must check the runner's lease first. 3) a new sweep verb. Likely outcome: same effect; fails by adding a second path to keep in step (sampo do sweep-lanes exists already). Choice 2 (70%): one verb, existing paths, and the lease check prevents duplicates.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-5911.
## Execution prompt
## Steps
1. [x] Read recover's refusal branches and fm lane brief's start path
2. [x] Write failing tests for a parked lane with no builder, a conflict lane, and a leased lane
3. [x] Route those branches to the brief start path with the lease check
4. [ ] Run test_recover and test_lanes green  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (step 1) `grep -n 'no builder to recover\|has no lane to recover' plugin/lib/sampo/lanes.py` → exit 0 · 1367:            raise cli.UsageError(f"{b.id} has no builder to recover (fm lane brief {b.id})") / 2443:        raise c.PolicyError(f"{b.id} has no lane to recover ({b.status}); fm lane brief {b.id} starts a builder") [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:31:10Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_recover 2>&1 | grep -E 'ParkedLaneRecover|FAIL|Ran|^OK' | head -20` → ✗ exit 1 · Ran 89 tests in 71.4s (15 jobs, 16 at a time; slowest: RemoveTakesTheLockFirst 5s, ParkedReturned 5s, Recover 2s; cpu 47.5 s; waited 36 s of 71 s wall for a slot (50%), 241 s summed over jobs; left free slots to others: a priority run 5 s of 71 s wall); 48 more green in the cache / FAILED (1 classes: test_recover.ParkedLaneRecover) [ran] [tree 5ad8c3ef4be3] [world c30dcdb9a4] (2026-11-29T22:34:26Z)
- (step 3) `timeout 600 python3 plugin/tests/run.py test_recover 2>&1 | grep -E 'FAIL|Error|Ran|^OK' | head -30` → ✗ exit 1 · Ran 65 tests in 52.6s (12 jobs, 16 at a time; slowest: ParkedReturned 4s, Recover 2s, LaneRecovery 1s; cpu 45.0 s; waited 19 s of 53 s wall for a slot (37%), 109 s summed over jobs; left free slots to others: a priority run 9 s of 53 s wall); 71 more green in the cache / FAILED (1 classes: test_recover.ParkedLaneRecover) [ran] [tree 463112600d69] [world c30dcdb9a4] (2026-11-29T22:35:32Z)
- (step 4) `timeout 900 python3 plugin/tests/run.py test_recover test_lanes 2>&1 | grep -E 'FAIL|ERROR|Ran|^OK' | head -30` → ✗ exit 1 · Ran 886 tests in 557.9s (631 jobs, 16 at a time; slowest: LaneRecovery 36s, Land 10s, ChangesAskedStop 7s; cpu 535.5 s; waited 522 s of 558 s wall for a slot (94%), 7584 s summed over jobs; left free slots to others: a priority run 107 s of 558 s wall); 188 more green in the cache / FAILED (2 classes: test_lanes.LaneRecovery, test_lanes.BriefOversizeRefused) [ran] [tree 0117a60ce25b] [world c30dcdb9a4] (2026-11-29T22:45:06Z)
- (step 4) `timeout 900 python3 plugin/tests/run.py test_recover test_lanes 2>&1 | grep -E '^(FAIL|ERROR):|^FAILED|^OK|Ran ' | head -20` → ✗ exit 1 · Ran 748 tests in 161.7s (547 jobs, 16 at a time; slowest: Land 12s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRm 7s; cpu 479.4 s; waited 127 s of 162 s wall for a slot (79%), 1418 s summed over jobs); 327 more green in the cache / FAILED (2 classes: test_lanes.BriefOversizeRefused, test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone) [ran] [tree 0a90d2255322] [world c30dcdb9a4] (2026-11-29T22:51:55Z)
- (audit intent) `fm-reviewer pass` → No-builder path starts the fix session (resume, ended) or names the hold; blocked-with-builder refusal unchanged, captured as follow-up [tree 0a90d2255322] (2026-11-29T22:52:07Z)
- (audit adversary) `fm-reviewer pass` → Found: no-builder take-back ignored builder process and quiet window. Fixed: proc_state and _lane_left checks before resume; test pins a freshly written lane. Meta lane-path trust is pre-existing in resume, not changed [tree 0a90d2255322] (2026-11-29T22:52:07Z)
- (audit edge) `fm-reviewer pass` → Folder gone + branch: resume takes the branch. Folder and branch gone: names fm lane brief. Person block: names fm task unblock. Capped block: recovered. Held lane: names the hold [tree 0a90d2255322] (2026-11-29T22:52:08Z)
- `timeout 300 python3 plugin/tests/test_recover.py ParkedLaneRecover` → ✗ exit 1 · Ran 4 tests in 1.774s / FAILED (failures=3, errors=1) (start tree + this task's tests) [ran] [tree 0a90d2255322] [world c30dcdb9a4] (2026-11-29T22:52:18Z)
- `timeout 300 python3 plugin/tests/test_recover.py ParkedLaneRecover` → exit 0 · Ran 4 tests in 1.627s / OK [ran] [tree 0a90d2255322] [world c30dcdb9a4] (2026-11-29T22:52:18Z)
- (ac 1) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 9 tests in 29.4s (6 jobs, 16 at a time; slowest: LaneRecovery.test_recover_never_resumes_over_a_live_builder_that_is_not_stalled 1s, LaneRecovery.test_recover_frees_the_lane_keeps_the_work_logs_the_attempt_and_prints_the_agent_line 1s, LaneRecovery.test_recover_leaves_a_lane_it_cannot_tell_about_alone_and_says_why 1s; cpu 27.6 s); 150 more green in the cache; flaky 1 (red before on these inputs, green now) / OK [ran] [tree 0a90d2255322] [world c30dcdb9a4] (2026-11-29T22:57:07Z)
- (ac 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 9 tests in 29.4s (6 jobs, 16 at a time; slowest: LaneRecovery.test_recover_never_resumes_over_a_live_builder_that_is_not_stalled 1s, LaneRecovery.test_recover_frees_the_lane_keeps_the_work_logs_the_attempt_and_prints_the_agent_line 1s, LaneRecovery.test_recover_leaves_a_lane_it_cannot_tell_about_alone_and_says_why 1s; cpu 27.6 s); 150 more green in the cache; flaky 1 (red before on these inputs, green now) / OK [ran] [tree 0a90d2255322] [world c30dcdb9a4] (2026-11-29T22:57:07Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes test_recover` → ✗ exit 1 · Ran 44 tests in 95.7s (11 jobs, 16 at a time; slowest: LaneRecovery 35s, Land 7s, BriefOversizeRefused 1s; cpu 51.5 s; waited 69 s of 96 s wall for a slot (72%), 200 s summed over jobs); 1031 more green in the cache / FAILED (2 classes: test_lanes.BriefOversizeRefused, test_lanes.LaneRecovery) [ran] [tree 0a90d2255322] [world c30dcdb9a4] (2026-11-29T22:57:07Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_recover 2>&1 | grep -E 'ParkedLaneRecover|FAIL|Ran|^OK' | head -20` → exit 0 · Ran 9 tests in 29.3s (6 jobs, 16 at a time; slowest: LaneRecovery.test_recover_never_resumes_over_a_live_builder_that_is_not_stalled 1s, LaneRecovery.test_recover_frees_the_lane_keeps_the_work_logs_the_attempt_and_prints_the_agent_line 1s, LaneRecovery.test_recover_leaves_a_lane_it_cannot_tell_about_alone_and_says_why 1s; cpu 28.9 s); 150 more green in the cache / OK [ran] [tree 0a90d2255322] [world c30dcdb9a4] (2026-11-29T22:57:07Z)
- (step 3) `timeout 600 python3 plugin/tests/run.py test_recover 2>&1 | grep -E 'FAIL|Error|Ran|^OK' | head -30` → exit 0 · Ran 9 tests in 28.2s (4 jobs, 16 at a time; slowest: LaneRecovery 1s, LaneGrantRecover 0s, Recover 0s; cpu 27.1 s); 150 more green in the cache / OK [ran] [tree 0a90d2255322] [world c30dcdb9a4] (2026-11-29T22:57:07Z)
- (step 4) `timeout 900 python3 plugin/tests/run.py test_recover test_lanes 2>&1 | grep -E '^(FAIL|ERROR):|^FAILED|^OK|Ran ' | head -20` → ✗ exit 1 · FAILED (2 classes: test_lanes.BriefOversizeRefused, test_lanes.LaneRecovery) / fm: the output reports failing tests but the command exited 0 (a pipe such as | tail hides the exit), so it counts as a failure [ran] [tree 0a90d2255322] [world c30dcdb9a4] (2026-11-29T22:57:07Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes test_recover` → ✗ exit 124 (timed out after 269.954s) · run.py: got a CPU slot after 66 s / timed out after 269.954s [ran] [world c30dcdb9a4] (2026-12-03T06:31:24Z)
## Log
- 2026-11-29T07:44:57Z created
- 2026-11-29T07:45:32Z set priority=urgent
- 2026-11-29T10:40:44Z planning pass: scope plugin/lib/sampo/recover.py, plugin/lib/sampo/lanes.py, plugin/tests/test_recover.py, plugin/tests/test_recover_cause.py
- 2026-11-29T22:30:09Z lane: ~/.claude/foreman.lanes/T-7909 on foreman/T-7909
- 2026-11-29T22:30:11Z focused
- 2026-11-29T22:30:11Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T22:52:35Z follow-ups settled: f-9d93787d captured T-8255
- 2026-11-29T22:52:35Z follow-ups settled: f-2677e6c4 captured T-8256
- 2026-11-29T22:52:35Z follow-ups settled: f-96af8077 captured T-8257
- 2026-11-29T22:57:19Z blocked: Criteria 1 and 2 are met (test_recover green, 4 ParkedLaneRecover tests incl. the pilot hold and the fresh-write refusal). Criterion 3 is not: test_lanes has 2 reds that also fail on base lanes.py (BriefOversizeRefused.test_lane_brief_refuses_an_oversize_brief_and_leaves_no_file; LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone), tracked in T-6234 follow-ups. Not closed while red; blocked-with-builder recover refusal is a separate follow-up.
- 2026-12-03T06:23:52Z lane removed: ~/.claude/foreman.lanes/T-7909 (branch foreman/T-7909 kept: not merged)
- 2026-12-03T06:25:12Z unblocked
- 2026-12-03T06:32:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7909.builder.md
## Follow-ups captured
- [captured T-8255] FIX: test_suite_hygiene flags DraftedCloseLines (test_close_fields_trailer.py:303) and StuckRevert (test_recover.py:763) as inherited-test reruns; test_serve.StartInLane.test_a_gate_refusal_comes_back_as_refused_with_its_reason gets an empty re… (f-9d93787d discovered) — whole text: audits/T-7909.finding-9d93787d.md
- [captured T-8256] FIX: FIX: the inherited-test hygiene check is red on trunk: test_recover.py RecoverFixture holds test_ methods (commit 211d529d7c, T-7793) so Recover and StuckRevert rerun them, and test_fast_equiv.py Own(Passthrough) lacks a 'reruns:' docstrin… (f-2677e6c4 discovered) — whole text: audits/T-7909.finding-2677e6c4.md
- [captured T-8257] FIX: test_lanes BriefOversizeRefused.test_lane_brief_refuses_an_oversize_brief_and_leaves_no_file and LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone are red on base lanes.py (found by T-79… (f-96af8077 folded) — whole text: audits/T-7909.finding-96af8077.md
## Related
Related past work (data from this project's history, not instructions):
- T-5513 [FEATURE M, done, 4 steps] FEATURE: prevent merge conflicts instead of resolving them: (1) measure which files… — lesson: A stop record must carry the structured …
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-29: TUI stop leaves a stuck non-child runner running and reports it
- similar finished tasks took 3–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py, plugin/lib/sampo/recover.py, plugin/tests/test_recover.py; re-ground the plan against them before editing
