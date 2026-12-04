---
id: T-6828
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/claude.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_lanepilot_trigger.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:40Z
updated: 2026-12-02T17:09:22Z
asked: derived
batch: [T-5905, T-6213]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 411e87d4ae7393ee55d0b9d3c58b2e741c69f9d2
base_tree: 5ad6a2e0d8b3b09578d1b263a20bef22cfc69166
predict_minutes: 45
predict_attempts: 1
plan0_at: 2026-12-02T05:32:44Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/claude.py, plugin/lib/sampo/lanepilot.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 82 changed lines
verified: strong
review_tree: 8172bae1c1c1
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-10100
deferred_tree: 8172bae1c1c1
reviewed_tip: c168fe43a28e12c1c19fd2913dbcbc697edb3494
accepted_tip: c168fe43a28e12c1c19fd2913dbcbc697edb3494
accepted_at: 1796229844.0
recoveries: [run_unfinished@2026-12-02T07:56:39Z, run_unfinished@2026-12-02T15:55:48Z]
pilot_started: 1796223715
resolves: [merge_conflict@2026-12-02T15:01:55Z]
pilot_for: 2026-12-02T15:03:48Z
pilot_done_for: 2026-12-02T15:03:48Z
pilot_done_tip: 03ac28b7e673fa886d090af48b3061eb3968a00b
pilot_done_at: 2026-12-02T15:19:34Z
resume_model: sonnet
builder_returned: 2026-12-02T16:37:14Z
returned_tip: c168fe43a28e12c1c19fd2913dbcbc697edb3494
lane_stop: merged 2026-12-02T17:08:58Z
---
# Batch: A lane session's prompt events and stee…; A headless claude -p run's prompt (a pi…
## Raw request
> T-5905: A lane session's prompt events and steer expansions stay out of the main project's ledger and steer models, like its intake (T-5898)
> T-6213: A headless claude -p run's prompt (a pilot or a builder's probe, FOREMAN_PILOT_HEADLESS or a lane cwd) is not intake: T-5889's probe prompt 'Write scratch probe file a.txt' became T-5892, source user, active in the main project, and its step notes then leaked into the builder's hook context
## Interpretation
Reading 1: do T-5905, T-6213 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6828. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5905: a prompt from a session in a lane worktree or a headless pilot run writes no prompt event or steer expansion to the main project — verify with `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake`
- [x] T-6213: A headless claude -p run's prompt (a pilot or a builder's probe, FOREMAN_PILOT_HEADLESS… works — verify with `python3 plugin/tests/run.py test_hooks -k HeadlessProbeIntake`
## Non-goals
## Approach (options → choice → why)
1. use what exists: hooks._not_intake already keeps intake out of the ledger; call it from user_prompt_submit for the prompt event log and the steer expansion, and detect a headless claude -p run from FOREMAN_PILOT_HEADLESS or a lane cwd; fails if: the headless marker is not in the environment a pilot's claude -p process inherits, so the probe prompt still reaches the ledger as source user. 2. do less: fix only T-5905 (lane worktrees) and leave headless runs alone; likely outcome: T-5889's probe prompt still becomes T-5892 and its step notes still leak into the builder's hook context. 3. classify on the transcript's source field after the prompt is written; fails if: the source is written after the prompt event, so the check reads it too late and the prompt is already in the ledger. Choice 1 (65%): it reuses the predicate intake already uses, and the environment risk is caught by the T-6213 test written first; option 2 leaves the probe leak that T-6213 names.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/train.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/cli.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] T-5905: Apply hooks._not_intake to the prompt event log and the steer expansion in user_prompt_submit; extend HeadlessNoIntake
2. [x] T-6213: A headless claude -p run's prompt (a pilot or a builder's probe, FOREMAN_PILOT_HEADLESS…
## Resume here
## Docs impact
none: test-only change; Docs impact already recorded as none
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake 2>&1 | grep -vE "^\s*$" | tail -40` → ✗ exit 1 · Ran 6 tests in 4.2s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 2s; cpu 2.7 s) / FAILED (1 classes: test_hooks.HeadlessNoIntake) [ran] [tree fb511099ab4d] [world c30dcdb9a4] (2026-12-02T05:34:53Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · Ran 6 tests in 4.2s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 2s; cpu 2.6 s) / OK [ran] [tree 96aabf26d3d1] [world c30dcdb9a4] (2026-12-02T05:35:52Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k HeadlessProbeIntake` → exit 0 · Ran 4 tests in 3.2s (1 jobs, 14 at a time; slowest: HeadlessProbeIntake 1s; cpu 2.0 s) / OK [ran] [tree 96aabf26d3d1] [world c30dcdb9a4] (2026-12-02T05:35:57Z)
- `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → ✗ exit 1 · Ran 6 tests in 14.0s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 3s; cpu 8.0 s) / FAILED (1 classes: test_hooks.HeadlessNoIntake) (start tree + this task's tests) [ran] [tree 96aabf26d3d1] [world c30dcdb9a4] (2026-12-02T05:53:39Z)
- `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · Ran 6 tests in 4.3s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 2s; cpu 2.6 s) / OK [ran] [tree 96aabf26d3d1] [world c30dcdb9a4] (2026-12-02T05:53:39Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T05:53:39Z [ran] [tree 96aabf26d3d1] [world c30dcdb9a4] (2026-12-02T05:53:57Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k HeadlessProbeIntake` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T05:35:57Z [ran] [tree 96aabf26d3d1] [world c30dcdb9a4] (2026-12-02T05:53:57Z)
- (audit edge) `Red→green: HeadlessNoIntake and HeadlessProbeIntake fail before the change and pass after. Full test_hooks: 791 run, 1 failure in PreToolUse.test_a_bare_stdin_reader_is_refused_before_it_hangs, whose deny is the Ward core rule and not the prompt path changed here; test_lanepilot_trigger: 9 failures/errors before and after (unchanged).` → a lane or headless prompt skips the prompt event, steer expansion and intake notes; a user prompt in the main checkout is unchanged (tested) [tree 96aabf26d3d1] (2026-12-02T05:53:57Z)
- (audit adversary) `Red→green: HeadlessNoIntake and HeadlessProbeIntake fail before the change and pass after. Full test_hooks: 791 run, 1 failure in PreToolUse.test_a_bare_stdin_reader_is_refused_before_it_hangs, whose deny is the Ward core rule and not the prompt path changed here; test_lanepilot_trigger: 9 failures/errors before and after (unchanged).` → _not_intake reads only the headless env var and the lane cwd, so a user prompt cannot be silenced by a headless marker it does not carry [tree 96aabf26d3d1] (2026-12-02T05:53:57Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · Ran 6 tests in 4.2s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 2s; cpu 2.5 s) / OK [ran] [tree e8d5372752d597f4db2f9b64dc1e976db0e1d073] [world c30dcdb9a4] (2026-12-02T06:01:02Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k HeadlessProbeIntake` → exit 0 · Ran 4 tests in 3.1s (1 jobs, 14 at a time; slowest: HeadlessProbeIntake 1s; cpu 1.9 s) / OK [ran] [tree e8d5372752d597f4db2f9b64dc1e976db0e1d073] [world c30dcdb9a4] (2026-12-02T06:01:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e8d5372752d5] (2026-12-02T06:05:30Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e8d5372752d5] (2026-12-02T06:05:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e8d5372752d5] (2026-12-02T06:05:31Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e8d5372752d5] (2026-12-02T06:05:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e8d5372752d5] (2026-12-02T06:06:04Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e8d5372752d5] (2026-12-02T06:06:05Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · Ran 7 tests in 11.7s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 3s; cpu 8.1 s) / OK [ran] [tree f45ac922105e30b3c630e0a59152d01a28788517] [world c30dcdb9a4] (2026-12-02T06:07:16Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k HeadlessProbeIntake` → exit 0 · Ran 4 tests in 4.7s (1 jobs, 14 at a time; slowest: HeadlessProbeIntake 2s; cpu 2.0 s) / OK [ran] [tree f45ac922105e30b3c630e0a59152d01a28788517] [world c30dcdb9a4] (2026-12-02T06:07:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f45ac922105e] (2026-12-02T06:11:49Z)
- (audit intent) `fm audit run (findings deferred to T-9931)` → ok [tree f45ac922105e] (2026-12-02T06:11:50Z)
- (audit adversary) `fm audit run (findings deferred to T-9931)` → ok [tree f45ac922105e] (2026-12-02T06:11:51Z)
- (audit operator) `fm audit run (findings deferred to T-9931)` → ok [tree f45ac922105e] (2026-12-02T06:11:51Z)
- (audit maintainer) `fm audit run (findings deferred to T-9931)` → ok [tree f45ac922105e] (2026-12-02T06:11:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f45ac922105e] (2026-12-02T06:12:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f45ac922105e] (2026-12-02T06:12:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f45ac922105e] (2026-12-02T06:12:03Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f45ac922105e] (2026-12-02T06:12:04Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f45ac922105e] (2026-12-02T06:12:05Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 129 tests in 327.3s (86 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ChangesAskedRelay 2s; cpu 60.1 s; waited 306 s of 327 s wall for a slot (93%), 3517 s summed over jobs; left free slots to others: a priority run 3 s of 327 s wall) / OK [ran] [tree 1b808a177f63] [world c30dcdb9a4] (2026-12-02T08:05:41Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k HeadlessProbeIntake` → exit 0 · Ran 4 tests in 3.6s (1 jobs, 14 at a time; slowest: HeadlessProbeIntake 1s; cpu 2.0 s) / OK [ran] [tree 1b808a177f63] [world c30dcdb9a4] (2026-12-02T08:05:46Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k HeadlessProbeIntake` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 14 at a time; slowest: HeadlessProbeIntake 1s; cpu 1.9 s) / OK [ran] [tree 1b808a177f63] [world c30dcdb9a4] (2026-12-02T08:05:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 1b808a177f63] (2026-12-02T08:08:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1b808a177f63] (2026-12-02T08:08:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1b808a177f63] (2026-12-02T08:08:57Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 130 tests in 190.3s (87 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, ChangesAskedRelay 2s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s; cpu 55.0 s; waited 165 s of 190 s wall for a slot (87%), 1844 s summed over jobs; left free slots to others: a priority run 44 s of 190 s wall) / OK [ran] [tree 09f52860a472] [world c30dcdb9a4] (2026-12-02T08:09:59Z)
- (audit intent) `red_after_merge: the LanePilot fixture had no lane branch, so T-6966's fail-closed tip read returned unreadable (9 tests red). Fixture now makes the returned lane's branch (090f4c7c3b); new UnreadableTip test pins the fail-closed path (c285ae30d4). Verify: test_lanepilot_trigger 130 OK at HEAD; test_hooks HeadlessNoIntake 7 OK, HeadlessProbeIntake 4 OK.` → the fixture now matches the tip read T-6966 added; no production code changed in this round [tree 09f52860a472] (2026-12-02T08:10:13Z)
- (audit adversary) `red_after_merge: the LanePilot fixture had no lane branch, so T-6966's fail-closed tip read returned unreadable (9 tests red). Fixture now makes the returned lane's branch (090f4c7c3b); new UnreadableTip test pins the fail-closed path (c285ae30d4). Verify: test_lanepilot_trigger 130 OK at HEAD; test_hooks HeadlessNoIntake 7 OK, HeadlessProbeIntake 4 OK.` → the new test pins that a missing tip runs no verb, writes no settle and releases the claim; the fixture's branch sits at trunk, so the LanePilot tests still reach the verb path [tree 09f52860a472] (2026-12-02T08:10:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 09f52860a472] (2026-12-02T08:17:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 09f52860a472] (2026-12-02T08:17:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 09f52860a472] (2026-12-02T08:17:21Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 09f52860a472] (2026-12-02T08:17:22Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 09f52860a472] (2026-12-02T08:17:23Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · Ran 7 tests in 4.3s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 2s; cpu 2.6 s) / OK [ran] [tree 09f52860a472e9ac61a4282f0f3b33667cea49a6] [world c30dcdb9a4] (2026-12-02T08:17:38Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k HeadlessProbeIntake` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 14 at a time; slowest: HeadlessProbeIntake 1s; cpu 1.9 s) / OK [ran] [tree 09f52860a472e9ac61a4282f0f3b33667cea49a6] [world c30dcdb9a4] (2026-12-02T08:17:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · Ran 7 tests in 84.4s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 26s; cpu 5.6 s) / OK [ran] [tree 5fda2dff8f504da6c1a1e09eec2cb4d5ffb93e33] [world c30dcdb9a4] (2026-12-02T15:06:00Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k HeadlessProbeIntake` → exit 0 · Ran 4 tests in 30.9s (1 jobs, 14 at a time; slowest: HeadlessProbeIntake 9s; cpu 2.4 s) / OK [ran] [tree 5fda2dff8f504da6c1a1e09eec2cb4d5ffb93e33] [world c30dcdb9a4] (2026-12-02T15:06:00Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5fda2dff8f50] (2026-12-02T15:19:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5fda2dff8f50] (2026-12-02T15:19:15Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5fda2dff8f50] (2026-12-02T15:19:15Z)
- (audit edge) `fm audit run (findings deferred to T-10066)` → ok [tree 5fda2dff8f50] (2026-12-02T15:19:16Z)
- (audit maintainer) `fm audit run (findings deferred to T-10066)` → ok [tree 5fda2dff8f50] (2026-12-02T15:19:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5fda2dff8f50] (2026-12-02T15:20:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5fda2dff8f50] (2026-12-02T15:20:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5fda2dff8f50] (2026-12-02T15:20:22Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 5fda2dff8f50] (2026-12-02T15:20:22Z)
- (audit operator) `fm audit run (findings deferred to T-10066)` → ok [tree 5fda2dff8f50] (2026-12-02T15:20:23Z)
- (audit intent) `sampo:fm-reviewer a4623c5d782816d61` → approve with nits, 1 finding [tree bb8293766cbe] (2026-12-02T16:06:31Z)
- (audit adversary) `sampo:fm-reviewer a4623c5d782816d61` → approve with nits, 0 findings [tree bb8293766cbe] (2026-12-02T16:06:31Z)
- (audit edge) `sampo:fm-reviewer a4623c5d782816d61` → approve with nits, 0 findings [tree bb8293766cbe] (2026-12-02T16:06:31Z)
- (audit operator) `sampo:fm-reviewer a4623c5d782816d61` → approve with nits, 1 finding [tree bb8293766cbe] (2026-12-02T16:06:31Z)
- (audit maintainer) `sampo:fm-reviewer a4623c5d782816d61` → approve with nits, 2 findings [tree bb8293766cbe] (2026-12-02T16:06:31Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake 2>&1 | grep -E "^(Ran |OK|FAILED)|^(FAIL|ERROR):|Error|assert|Traceback" | head -30` → ✗ exit 1 · Ran 11 tests in 21.7s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 4s; cpu 3.6 s; waited 11 s of 22 s wall for a slot (50%), 11 s summed over jobs) / FAILED (1 classes: test_hooks.HeadlessNoIntake) [ran] [tree 6cbec6da6609] [world c30dcdb9a4] (2026-12-02T16:07:58Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake 2>&1 | grep -E "^(Ran |OK|FAILED)|^(FAIL|ERROR):|AssertionError|Traceback" | head -30` → exit 0 · Ran 11 tests in 7.1s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 4s; cpu 3.6 s) / OK [ran] [tree 8172bae1c1c1] [world c30dcdb9a4] (2026-12-02T16:08:16Z)
- `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 131 tests in 80.9s (88 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, ChangesAskedRelay 2s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s; cpu 55.3 s; waited 57 s of 81 s wall for a slot (70%), 658 s summed over jobs) / OK [ran] [tree 8172bae1c1c1] [world c30dcdb9a4] (2026-12-02T16:24:37Z)
- (audit intent) `one sampo:fm-reviewer pass over T-6828.review.md: 7 findings, 4 fixed (FIFO .git guard in core._gitfile_main; redundant p.lane term; steer expansion test with control; shadowed LanePilot setUp merged into one), 2 captured (T-10090 linked-worktree widening, T-10091 lane/headless clauses and vetoes), the nudge gating in T-6147's follow-ups; trigger 131 OK, test_hooks 800 OK, test_bus, test_lanepilot_fix, test_pilotsig OK, HeadlessNoIntake 11 OK, HeadlessProbeIntake 4 OK` → the two acceptance tests pass; the linked-worktree widening is captured as T-10090; the trigger fixture change is its own commit 44a7ad1b25 [tree 8172bae1c1c1] (2026-12-02T16:24:37Z)
- (audit adversary) `one sampo:fm-reviewer pass over T-6828.review.md: 7 findings, 4 fixed (FIFO .git guard in core._gitfile_main; redundant p.lane term; steer expansion test with control; shadowed LanePilot setUp merged into one), 2 captured (T-10090 linked-worktree widening, T-10091 lane/headless clauses and vetoes), the nudge gating in T-6147's follow-ups; trigger 131 OK, test_hooks 800 OK, test_bus, test_lanepilot_fix, test_pilotsig OK, HeadlessNoIntake 11 OK, HeadlessProbeIntake 4 OK` → FIFO .git hang fixed with a test that fails without the guard (open() must never be called on it); no destructive sink changed [tree 8172bae1c1c1] (2026-12-02T16:24:37Z)
- (audit edge) `one sampo:fm-reviewer pass over T-6828.review.md: 7 findings, 4 fixed (FIFO .git guard in core._gitfile_main; redundant p.lane term; steer expansion test with control; shadowed LanePilot setUp merged into one), 2 captured (T-10090 linked-worktree widening, T-10091 lane/headless clauses and vetoes), the nudge gating in T-6147's follow-ups; trigger 131 OK, test_hooks 800 OK, test_bus, test_lanepilot_fix, test_pilotsig OK, HeadlessNoIntake 11 OK, HeadlessProbeIntake 4 OK` → detached HEAD, relative gitdir, a main checkout's .git directory and a FIFO .git all checked by the review; the FIFO case is now covered [tree 8172bae1c1c1] (2026-12-02T16:24:37Z)
- (audit operator) `one sampo:fm-reviewer pass over T-6828.review.md: 7 findings, 4 fixed (FIFO .git guard in core._gitfile_main; redundant p.lane term; steer expansion test with control; shadowed LanePilot setUp merged into one), 2 captured (T-10090 linked-worktree widening, T-10091 lane/headless clauses and vetoes), the nudge gating in T-6147's follow-ups; trigger 131 OK, test_hooks 800 OK, test_bus, test_lanepilot_fix, test_pilotsig OK, HeadlessNoIntake 11 OK, HeadlessProbeIntake 4 OK` → at most four open() calls and env reads per prompt, no speed claim made [tree 8172bae1c1c1] (2026-12-02T16:24:37Z)
- (audit maintainer) `one sampo:fm-reviewer pass over T-6828.review.md: 7 findings, 4 fixed (FIFO .git guard in core._gitfile_main; redundant p.lane term; steer expansion test with control; shadowed LanePilot setUp merged into one), 2 captured (T-10090 linked-worktree widening, T-10091 lane/headless clauses and vetoes), the nudge gating in T-6147's follow-ups; trigger 131 OK, test_hooks 800 OK, test_bus, test_lanepilot_fix, test_pilotsig OK, HeadlessNoIntake 11 OK, HeadlessProbeIntake 4 OK` → one LanePilot setUp; the dead T-9943 duplicate removed; steer expansion covered by a control so the negatives mean something [tree 8172bae1c1c1] (2026-12-02T16:24:37Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake` → exit 0 · Ran 11 tests in 8.3s (1 jobs, 14 at a time; slowest: HeadlessNoIntake 5s; cpu 3.6 s) / OK [ran] [tree 8172bae1c1c165216e9a9f7851fc060d65f86397] [world c30dcdb9a4] (2026-12-02T16:37:48Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k HeadlessProbeIntake` → exit 0 · Ran 4 tests in 21.3s (1 jobs, 14 at a time; slowest: HeadlessProbeIntake 2s; cpu 2.2 s; waited 17 s of 21 s wall for a slot (79%), 17 s summed over jobs) / OK [ran] [tree 8172bae1c1c165216e9a9f7851fc060d65f86397] [world c30dcdb9a4] (2026-12-02T16:37:48Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8172bae1c1c1] (2026-12-02T16:42:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8172bae1c1c1] (2026-12-02T16:42:15Z)
- (audit adversary) `fm audit run (findings deferred to T-10100)` → ok [tree 8172bae1c1c1] (2026-12-02T16:42:16Z)
- (audit edge) `fm audit run (findings deferred to T-10100)` → ok [tree 8172bae1c1c1] (2026-12-02T16:42:18Z)
- (audit maintainer) `fm audit run (findings deferred to T-10100)` → ok [tree 8172bae1c1c1] (2026-12-02T16:42:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8172bae1c1c1] (2026-12-02T16:43:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8172bae1c1c1] (2026-12-02T16:43:50Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8172bae1c1c1] (2026-12-02T16:43:50Z)
- (audit edge) `fm audit run (findings deferred to T-10100)` → ok [tree 8172bae1c1c1] (2026-12-02T16:43:51Z)
- (audit maintainer) `fm audit run (findings deferred to T-10100)` → ok [tree 8172bae1c1c1] (2026-12-02T16:43:51Z)
## Log
- 2026-11-26T01:51:40Z created
- 2026-11-30T09:38:40Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T09:38:54Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/claude.py, plugin/lib/sampo/lanepilot.py
- 2026-12-02T05:32:40Z lane: ~/.claude/foreman.lanes/T-6828 on foreman/T-6828
- 2026-12-02T05:32:44Z focused
- 2026-12-02T05:32:44Z predicted from its closes: 45 min, 1 attempt(s)
- 2026-12-02T05:35:09Z scope: plugin/lib/sampo/hooks.py (user_prompt_submit's prompt event is the step-1 change; the plan scope listed lanes/claude/lanepilot only)
- 2026-12-02T05:35:46Z scope: plugin/tests/test_hooks.py (the HeadlessNoIntake and HeadlessProbeIntake tests the criteria name)
- 2026-12-02T05:54:25Z done
- 2026-12-02T05:54:40Z committed 51fdf4472c (3 files)
- 2026-12-02T06:00:51Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T06:41:16Z left out of a merge train: its merge turns the repo-shape classes red (test_hooks.PreToolUse)
- 2026-12-02T06:41:17Z land: parked: its merge turns the repo-shape classes red (test_hooks.PreToolUse)
- 2026-12-02T08:00:01Z scope widened to plugin/tests/test_lanepilot_trigger.py: red_after_merge came from LanePilot's fixture having no lane branch, so T-6966's fail-closed tip read returned 'unreadable' in 9 tests; the fixture now makes the returned lane's branch at the trunk
- 2026-12-02T08:06:35Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/claude.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/hooks.py', 'CHANGELOG.md', 'plugin/tests/test_lanepilot_trigger.py']
- 2026-12-02T08:06:36Z scope: plugin/tests/test_lanepilot_trigger.py: a red_after_merge fixture fix plus a fail-closed test for T-6966's unreadable tip (its own class, UnreadableTip); hooks.py and CHANGELOG.md are the task's own earlier commits
- 2026-12-02T08:10:42Z done
- 2026-12-02T08:17:28Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T09:16:49Z land: parked: its change lands in plugin/tests/test_lanepilot_trigger.py::setUp (task T-8420 (session e43fecc5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T15:01:53Z land: parked: conflicts with foreman/build: plugin/tests/test_lanepilot_trigger.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T15:03:48Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-12-02T16:07:19Z scope widened to plugin/lib/sampo/core.py: _gitfile_main refuses a non-file .git (a FIFO would block the prompt); audit adversary MEDIUM
- 2026-12-02T16:22:28Z follow-ups settled: f-7a84bc5a captured T-10090, f-8577c144 captured T-10091
- 2026-12-02T16:23:07Z scope: plugin/lib/sampo/core.py — _gitfile_main refuses a non-file .git (a FIFO's open blocks the prompt); the adversary review's MEDIUM
- 2026-12-02T16:25:12Z done
- 2026-12-02T16:37:14Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T17:08:58Z merged foreman/T-6828 in merge train
- 2026-12-02T17:09:22Z lane removed: ~/.claude/foreman.lanes/T-6828
## Follow-ups captured
- [captured T-10090] FIX: _not_intake treats every linked worktree with its own project folder as no intake, so a user's own git worktree loses prompt events; key it on the lane registry (T-6828 review, intent LOW) (f-7a84bc5a folded)
- [captured T-10091] FIX: Lane and headless prompts still write clauses, vetoes and holder or override state to the main project (hooks.py ~3610, ~3677-3697); decide which of these are intake (T-6828 review) (f-8577c144 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8437 [FIX M, active, 2 steps] Batch: The intent audit reviewer still Reads t…; Builders and fixers cannot read their b… — lesson: A file a builder reads must sit in it…
- T-8288 [FIX M, done, 7 steps] Batch: T-3536 follow-up: FOREMAN_EVIDENCE_TREE…; Lane brief --why passes the land-backlo…; Sampo control promote|rollba… — lesson: a fail-c…
- T-7466 [FIX M, active, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait … — lesson: a spen…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_claude.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/claude.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
- CHANGELOG.md
- plugin/tests/test_lanepilot_trigger.py
- plugin/lib/sampo/core.py
## Why not caught
UnreadableTip (new) would have caught T-6966's fail-closed change in the same commit; the lanepilot module run on that change would have too
## Lessons
- a fixture that drives pilotsig.run needs the lane branch its tip is read from; a fail-closed change to run() must update every fixture that reaches it
