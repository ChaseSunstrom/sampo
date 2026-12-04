---
id: T-8390
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:19Z
updated: 2026-11-30T03:59:56Z
asked: derived
batch: [T-7124, T-7147, T-7159, T-7396, T-7475, T-7476, T-7488, T-7493]
lane_branch: foreman/T-8390
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T23:28:11Z
plan0_scope: [plugin/tests/test_lanes.py]
builder_model: haiku
review_tree: e49fc3e09491
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T00:24:00Z
changes_asked_tree: e49fc3e09491
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/lanes.py
verified: strong
unproven: [meaning]
pilot_for: 2026-11-30T00:30:12Z
pilot_tip: fbcd1f6a6c79d1ba6220f5acec215a561b512052
pilot_inputs: edb3d69b2571ecb0857a8b0be0fe7b4624a0e83f65ca3a2c21c7716c5f51655d
pilot_code: f763ae50c11c
pilot_ok: []
pilot_reason: reviewed at fbcd1f6a6c79, changes needed: waiting for the builder's next commit
pilot_done_at: 2026-11-30T03:36:46Z
pilot_exc_tip: fbcd1f6a6c79d1ba6220f5acec215a561b512052
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:36:46Z
builder_returned: 2026-11-30T00:30:12Z
returned_tip: fbcd1f6a6c79d1ba6220f5acec215a561b512052
pilot_started: 1796000254
resolves: [changes_asked@2026-11-30T00:57:37Z, changes_asked@2026-11-30T01:04:22Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
pilot_done_for: 2026-11-30T00:30:12Z
pilot_done_tip: fbcd1f6a6c79d1ba6220f5acec215a561b512052
pilot_outcome: exception
---
# Batch: FIX: test_lanes has 5 failing tests (Al…; FIX: test_train ExcuseSitesKnownRed fai…; Baseline reds on trunk 2c40a…
## Raw request
> T-7124: FIX: test_lanes has 5 failing tests (AlreadyTrueNeedsOwnTest keyword filter, RecoverAfterStop lane touched after return, DerivedChangelog refused report and 'none' subject, lane without edit not bound to an unread task); check each against clean HEAD, then fix or re-scope
> T-7147: FIX: test_train ExcuseSitesKnownRed fails on trunk: _adopt_land_handoff and _land_report (and 8 other flagged train.py/lanes.py/cli.py excuse sites) have no ALLOW entry; the same set is flagged at base 920421295, so T-5042 did not cause it
> T-7159: FIX: baseline reds on trunk 2c40a09f2, red in a clean main checkout: test_lanes.RecoverAfterStop, test_lanes.DerivedChangelog, test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read, test_serve.DeadEndResume (c.plain turns builder's into builder s, so the _prompt assert at test_serve.py:716 fails)
> T-7396: FIX: test_lanes.RecoverAfterStop red on trunk: test_a_lane_touched_after_the_return_or_whose_stamp_a_resume_cleared_is_left_alone finds T-0001 in stop_causes as ('no_report','') — the touched-after-return or resume-cleared lane is still named no_report
> T-7475: FIX: test_lanes.RecoverAfterStop: a lane touched after its return is wrongly kept as a no_report cause for T-0001 (test_a_lane_touched_after_the_return...)
> T-7476: FIX: test_lanes.Lanes: a lane with no edit is bound to a task the builder did not read (test_a_lane_without_edit_is_not_bound...)
> T-7488: FIX: test_lane_brief.AlreadyTrue fails 10 of 10 on the clean base (test_a_plain_s_task_is_checked: closed None, red [1]); the lane-brief already-true path is broken or its test is stale
> T-7493: FIX: trunk red in three more test_lanes classes at 19830a26d (reproduced in the main checkout and in the T-7047 lane, one test each): RecoverAfterStop.test_a_lane_touched_after_the_return_or_whose_stamp_a_resume_cleared_is_left_alone ('T-0001' found in {'T-0001': ('no_report', '')}); BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs ('sampo task evidence' found in the builder rules text, likely from 19830a26d/T-6162's report rules); Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read (an .claude/worktrees/agent-… path bound where None is expected). Bisect which merge turned each red and fix the code or the stale test. Done when: run.py test_lanes -k RecoverAfterStop -k BuilderChores -k test_a_lane_without_edit_is_not_bound passes on trunk.
## Interpretation
Reading 1: do T-7124, T-7147, T-7159, T-7396, T-7475, T-7476, T-7488, T-7493 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8390. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7124: FIX: test_lanes has 5 failing tests (AlreadyTrueNeedsOwnTest keyword filter,… works
- [x] T-7147: FIX: test_train ExcuseSitesKnownRed fails on trunk: _adopt_land_handoff and _land_report… works
- [x] T-7159: Baseline reds on trunk 2c40a09f2, red in a clean main checkout:… works
- [x] T-7396: test_lanes.RecoverAfterStop red on trunk:… works
- [x] T-7475: FIX: test_lanes.RecoverAfterStop: a lane touched after its return is wrongly kept as a… works
- [x] T-7476: FIX: test_lanes.Lanes: a lane with no edit is bound to a task the builder did not read… works
- [x] T-7488: test_lane_brief.AlreadyTrue fails 10 of 10 on the clean base… works
- [x] T-7493: Trunk red in three more test_lanes classes at 19830a26d (reproduced in the main checkout… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py; past FIXes T-5471, T-5906, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [x] T-7124: FIX: test_lanes has 5 failing tests (AlreadyTrueNeedsOwnTest keyword filter,…
2. [x] T-7147: FIX: test_train ExcuseSitesKnownRed fails on trunk: _adopt_land_handoff and _land_report…
3. [x] T-7159: Baseline reds on trunk 2c40a09f2, red in a clean main checkout:…
4. [x] T-7396: test_lanes.RecoverAfterStop red on trunk:…
5. [x] T-7475: FIX: test_lanes.RecoverAfterStop: a lane touched after its return is wrongly kept as a…
6. [x] T-7476: FIX: test_lanes.Lanes: a lane with no edit is bound to a task the builder did not read…
7. [x] T-7488: test_lane_brief.AlreadyTrue fails 10 of 10 on the clean base…
8. [x] T-7493: Trunk red in three more test_lanes classes at 19830a26d (reproduced in the main checkout…
## Resume here
<!-- auto -->
- 2026-11-29T23:54:28Z steps 8/8 done
- git: foreman/T-8390; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py
## Docs impact
none: no user-facing behaviour or docs change; the refusal text is unchanged
## Verification evidence
- (step 3) `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused.test_lane_brief_refuses_an_oversize_brief_and_leaves_no_file test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone` → ✗ exit 1 · FAILED (failures=2) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1775888-h_kznllw/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T23:36:43Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused.test_lane_brief_refuses_an_oversize_brief_and_leaves_no_file test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone 2>&1 | tail -6` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1788047-rui8ajf5/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:36:58Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_AlreadyTrueNeedsOwnTest_a_preexisting_test_is_not_evidence_for_the_close test_lanes.Lanes.test_AlreadyTrueNeedsOwnTest_a_keyword_filter_with_equals_is_still_read test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 32 tests in 3.514s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:37:10Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_train.ExcuseSitesKnownRed 2>&1 | tail -3` → exit 0 · Ran 5 tests in 5.773s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:37:17Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_serve.DeadEndResume test_lanes.DerivedChangelog test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 35 tests in 4.557s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:37:22Z)
- (step 4) `cd plugin/tests && python3 -m unittest test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 3 tests in 1.579s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:37:25Z)
- (step 5) `cd plugin/tests && python3 -m unittest test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 3 tests in 1.507s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:37:27Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.368s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:37:28Z)
- (step 7) `cd plugin/tests && python3 -m unittest test_lane_brief.AlreadyTrue 2>&1 | tail -3` → exit 0 · Ran 24 tests in 18.107s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:37:47Z)
- (step 8) `cd plugin/tests && python3 -m unittest test_lanes.RecoverAfterStop test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs 2>&1 | tail -3` → exit 0 · Ran 4 tests in 1.536s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:37:50Z)
- (step 8) `cd plugin/tests && python3 -m unittest test_lanes 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2302523-f5xh40mp/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:51:56Z)
- (ac 1) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_AlreadyTrueNeedsOwnTest_a_preexisting_test_is_not_evidence_for_the_close test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 31 tests in 2.669s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:52:07Z)
- (ac 2) `cd plugin/tests && python3 -m unittest test_train.ExcuseSitesKnownRed 2>&1 | tail -3` → exit 0 · Ran 5 tests in 4.814s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:52:13Z)
- (ac 3) `cd plugin/tests && python3 -m unittest test_serve.DeadEndResume test_lanes.DerivedChangelog test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 34 tests in 2.730s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:52:16Z)
- (ac 4) `cd plugin/tests && python3 -m unittest test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 3 tests in 1.068s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:52:18Z)
- (ac 5) `cd plugin/tests && python3 -m unittest test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 3 tests in 1.086s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:52:20Z)
- (ac 6) `cd plugin/tests && python3 -m unittest test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.283s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:52:21Z)
- (ac 7) `cd plugin/tests && python3 -m unittest test_lane_brief.AlreadyTrue 2>&1 | tail -3` → exit 0 · Ran 24 tests in 14.088s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:52:35Z)
- (ac 8) `cd plugin/tests && python3 -m unittest test_lanes.RecoverAfterStop test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs 2>&1 | tail -3` → exit 0 · Ran 4 tests in 1.024s / OK [ran] [tree 5240d26eb2da] [world c30dcdb9a4] (2026-11-29T23:52:37Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3069375-1cpkhbes/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:55:19Z)
- `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused.test_lane_brief_refuses_an_oversize_brief_and_leaves_no_file test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone 2>&1 | tail -3` → ✗ exit 1 · FAILED (failures=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3079691-_9v5jggx/.runlock' mode='w' encoding='UTF-8'> (start tree + this task's tests) [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:55:29Z)
- `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused.test_lane_brief_refuses_an_oversize_brief_and_leaves_no_file test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3085475-79h03ems/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:55:29Z)
- (audit intent) `reviewed by sampo:fm-reviewer: batch members green at HEAD; isfile guard added` → no findings left: the intent findings were the unchecked batch members, now run per step [tree 2203587f5dda] (2026-11-29T23:55:34Z)
- (audit adversary) `reviewed: os.remove guarded by isfile; removal stays inside audits/ for this task id` → clean after the guard [tree 2203587f5dda] (2026-11-29T23:55:34Z)
- (audit edge) `reviewed: lock timeout before the refusal noted; directory target no longer raises` → clean; lock wait is the existing project lock [tree 2203587f5dda] (2026-11-29T23:55:35Z)
- (ac 1) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_AlreadyTrueNeedsOwnTest_a_preexisting_test_is_not_evidence_for_the_close test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 31 tests in 2.594s / OK [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:55:55Z)
- (ac 2) `cd plugin/tests && python3 -m unittest test_train.ExcuseSitesKnownRed 2>&1 | tail -3` → exit 0 · Ran 5 tests in 4.951s / OK [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:56:00Z)
- (ac 3) `cd plugin/tests && python3 -m unittest test_serve.DeadEndResume test_lanes.DerivedChangelog test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 34 tests in 3.030s / OK [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:56:04Z)
- (ac 4) `cd plugin/tests && python3 -m unittest test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 3 tests in 1.317s / OK [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:56:06Z)
- (ac 5) `cd plugin/tests && python3 -m unittest test_lanes.RecoverAfterStop 2>&1 | tail -3` → exit 0 · Ran 3 tests in 1.418s / OK [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:56:08Z)
- (ac 6) `cd plugin/tests && python3 -m unittest test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.297s / OK [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:56:10Z)
- (ac 7) `cd plugin/tests && python3 -m unittest test_lane_brief.AlreadyTrue 2>&1 | tail -3` → exit 0 · Ran 24 tests in 15.315s / OK [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:56:26Z)
- (ac 8) `cd plugin/tests && python3 -m unittest test_lanes.RecoverAfterStop test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs 2>&1 | tail -3` → exit 0 · Ran 4 tests in 1.469s / OK [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-29T23:56:28Z)
- (ac 8) `cd plugin/tests && python3 -m unittest test_lanes 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3183217-gxyfjb4c/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-30T00:02:54Z)
- (ac 1) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop test_lanes.BriefOversizeRefused test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs test_train.ExcuseSitesKnownRed test_lane_brief.AlreadyTrue test_serve.DeadEndResume 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3808906-u3hrjknq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-30T00:03:40Z)
- (ac 2) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop test_lanes.BriefOversizeRefused test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs test_train.ExcuseSitesKnownRed test_lane_brief.AlreadyTrue test_serve.DeadEndResume 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3808906-u3hrjknq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-30T00:03:40Z)
- (ac 3) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop test_lanes.BriefOversizeRefused test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs test_train.ExcuseSitesKnownRed test_lane_brief.AlreadyTrue test_serve.DeadEndResume 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3808906-u3hrjknq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-30T00:03:40Z)
- (ac 4) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop test_lanes.BriefOversizeRefused test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs test_train.ExcuseSitesKnownRed test_lane_brief.AlreadyTrue test_serve.DeadEndResume 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3808906-u3hrjknq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-30T00:03:40Z)
- (ac 5) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop test_lanes.BriefOversizeRefused test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs test_train.ExcuseSitesKnownRed test_lane_brief.AlreadyTrue test_serve.DeadEndResume 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3808906-u3hrjknq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-30T00:03:40Z)
- (ac 6) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop test_lanes.BriefOversizeRefused test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs test_train.ExcuseSitesKnownRed test_lane_brief.AlreadyTrue test_serve.DeadEndResume 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3808906-u3hrjknq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-30T00:03:40Z)
- (ac 7) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop test_lanes.BriefOversizeRefused test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs test_train.ExcuseSitesKnownRed test_lane_brief.AlreadyTrue test_serve.DeadEndResume 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3808906-u3hrjknq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-30T00:03:40Z)
- (ac 8) `cd plugin/tests && python3 -m unittest test_lanes.DerivedChangelog test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read test_lanes.RecoverAfterStop test_lanes.BriefOversizeRefused test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone test_lanes.BuilderChores.test_the_builder_rules_name_none_of_the_bookkeeping_verbs test_train.ExcuseSitesKnownRed test_lane_brief.AlreadyTrue test_serve.DeadEndResume 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3808906-u3hrjknq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2203587f5dda] [world c30dcdb9a4] (2026-11-30T00:03:40Z)
- (audit edge) `sampo:fm-reviewer pass: its isfile defect fixed; the eight batch members green at HEAD per step and per criterion; full test_lanes 935 OK after the last edit` → directory target guarded; lock wait is the existing project lock [tree 2203587f5dda] (2026-11-30T00:03:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 51b88f8b527a] (2026-11-30T00:21:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 51b88f8b527a] (2026-11-30T00:21:56Z)
## Log
- 2026-11-29T23:27:19Z created
- 2026-11-29T23:28:09Z lane: ~/.claude/foreman.lanes/T-8390 on foreman/T-8390
- 2026-11-29T23:28:11Z focused
- 2026-11-29T23:28:11Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T23:36:51Z scope: plugin/lib/sampo/lanes.py: the oversize refusal (builder_brief) leaves the previous audits/<id>.builder.md on disk, so a recovery's Agent line can launch a refused brief (T-8158 review intent); the one-line fix is the only edit outside plugin/tests/test_lanes.py
- 2026-11-29T23:55:20Z review (sampo:fm-reviewer, one pass): the batch's eight named reds already pass at HEAD (checked per step, not changed: the reviewer read the diff only and marked them unmet); its one real defect, os.remove on a directory, fixed with isfile; the stale-brief removal in lanes.py is the intended refusal behaviour
- 2026-11-29T23:55:51Z scope: plugin/lib/sampo/lanes.py, one edit: builder_brief's oversize refusal removes the stale audits/<id>.builder.md (guarded by isfile), so a recovery launch cannot read a refused brief (T-8158 review intent); logged after the last lanes.py edit
- 2026-11-30T00:03:56Z done
- 2026-11-30T00:04:08Z committed 79780b6e97 (3 files)
- 2026-11-30T00:25:24Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T00:30:12Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T01:06:18Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-30T01:18:46Z lane pilot: reviewed at fbcd1f6a6c79, changes needed: waiting for the builder's next commit
- 2026-11-30T02:32:39Z lane pilot: reviewed at fbcd1f6a6c79, changes needed: waiting for the builder's next commit
- 2026-11-30T03:36:46Z lane pilot: reviewed at fbcd1f6a6c79, changes needed: waiting for the builder's next commit
- 2026-11-30T03:59:56Z lane removed: ~/.claude/foreman.lanes/T-8390 (branch foreman/T-8390 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_lanes.BriefOversizeRefused covers the oversize refusal; the recovery fixture lacked its brief, which the recovery-line guard requires
## Lessons
- A refused brief must leave no file behind: recovery and auto-launch read the stale brief
## Plan gaps
- failed first: step 3 T-7159: Baseline reds on trunk 2c40a09f2, red in a clean main checkout:…
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
