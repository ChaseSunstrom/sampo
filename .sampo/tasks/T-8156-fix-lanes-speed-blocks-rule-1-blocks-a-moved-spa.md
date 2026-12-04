---
id: T-8156
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T18:38:04Z
updated: 2026-12-02T03:14:17Z
asked: derived
builder_model: local
builder_local: jarvis
base: 0c25c68626b0d788ec8a0546ba40a1aaed4f4f4f
base_tree: 434cf800bd164b5037cb4c0f4633b11f1b234310
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-29T18:48:28Z
plan0_scope: [plugin/lib/sampo/lanes.py]
builder_returned: 2026-11-29T18:52:22Z
returned_tip: b7442c762732b447dd1d010e86b045509df05887
pilot_for: 2026-11-29T18:52:22Z
review_tree: 9c2de1775748
deferred_to: T-8181
deferred_tree: 9c2de1775748
reviewed_tip: 8e6e15bdb2b1f69ca79187394290917288419255
ptier: small
ptier_why: claimed S
accepted_tip: 8e6e15bdb2b1f69ca79187394290917288419255
accepted_at: 1795978679.1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T18:52:22Z
pilot_done_tip: a9fbff4efcb50bae13c1048181028ba816bcdeb2
pilot_done_at: 2026-11-29T18:58:00Z
lane_stop: merged 2026-11-29T20:49:08Z
verified: strong
unproven: [meaning]
---
# FIX: lanes.speed_blocks rule 1 blocks a moved spawn: it counts added child-process lines…
## Raw request
> FIX: lanes.speed_blocks rule 1 blocks a moved spawn: it counts added child-process lines in a hook or guard file without netting the removed ones, so a refactor that moves an existing subprocess.Popen to a new function (T-8120: from _lane_start_first into _lane_start_spawn in hooks.py) can never pass accept and there is no waiver. Net per file: added spawn lines minus removed spawn lines; a moved or replaced spawn (net 0 or less) becomes a note, a net new spawn still blocks. Tests in test_lanes next to the speed gate tests.
## Interpretation
Reading 1 (chosen): lanes.speed_blocks (lanes.py ~4411) rule 1 blocks any added child-process line in a hook or guard file, counting added lines only, so a refactor that moves an existing spawn into a new function (T-8120 moved subprocess.Popen from hooks._lane_start_first into _lane_start_spawn) blocks accept forever with no waiver. Reading 2 (ruled out): add a waiver flag; ruled out because rule 1 must never pass on the builder's words, and netting is computed from the diff itself.
## Assumptions (confidence)
## Acceptance criteria
- [x] a diff that moves a subprocess.Popen within a hook file gives a note, not a block; a diff that adds a net new spawn in a hook file still blocks; a spawn removed from one file and added in another still blocks — verify with `python3 plugin/tests/run.py test_lanes -k Speed`
## Non-goals
## Approach (options → choice → why)
1) Net per file: count spawn lines added and removed in each hook or guard file; a net new spawn (added > removed) still blocks, a moved or replaced spawn (added <= removed) becomes a note naming it; likely outcome: T-8120 passes, a new spawn still blocks. 2) A --speed-waiver flag on accept; fails if: rule 1 then passes on words. 3) do less: match removed and added lines by exact text only; fails if: a moved spawn whose line changed indentation or arguments still blocks. 4) use what exists: speed_blocks already parses the diff per file; extend its counter. Choice 1+4 (85%): diff-derived, no waiver.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in test_lanes next to the existing speed gate tests: moved spawn in one file (note), net new spawn (block), cross-file move (block)
2. [x] lanes.speed_blocks rule 1: count added and removed spawn lines per file, block only on a net increase, note the moved ones; run test_lanes -k Speed and test_train -k Accept
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 67 tests in 37.5s (37 jobs, 16 at a time; slowest: SpeedGetattr.test_a_spawn_attribute_of_a_spawning_module_refuses 4s, SpeedMovedSpawn 3s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s; cpu 38.5 s; waited 35 s of 37 s wall for a slot (92%), 435 s summed over jobs; left free slots to others: a priority run 3 s of 37 s wall) / OK [ran] [tree 36bd9a9dcd2e] [world c30dcdb9a4] (2026-11-29T18:50:08Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 67 tests in 37.5s (37 jobs, 16 at a time; slowest: SpeedGetattr.test_a_spawn_attribute_of_a_spawning_module_refuses 4s, SpeedMovedSpawn 3s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s; cpu 38.5 s; waited 35 s of 37 s wall for a slot (92%), 435 s summed over jobs; left free slots to others: a priority run 3 s of 37 s wall) / OK [ran] [tree 36bd9a9dcd2e] [world c30dcdb9a4] (2026-11-29T18:50:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 67 tests in 16.8s (37 jobs, 16 at a time; slowest: SpeedGetattr.test_a_spawn_attribute_of_a_spawning_module_refuses 4s, SpeedMovedSpawn 3s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s; cpu 37.6 s; waited 13 s of 17 s wall for a slot (80%), 129 s summed over jobs) / OK [ran] [tree ba171c9e92f9] [world c30dcdb9a4] (2026-11-29T18:52:01Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 67 tests in 16.8s (37 jobs, 16 at a time; slowest: SpeedGetattr.test_a_spawn_attribute_of_a_spawning_module_refuses 4s, SpeedMovedSpawn 3s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s; cpu 37.6 s; waited 13 s of 17 s wall for a slot (80%), 129 s summed over jobs) / OK [ran] [tree ba171c9e92f9] [world c30dcdb9a4] (2026-11-29T18:52:01Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 67 tests in 80.5s (37 jobs, 16 at a time; slowest: SpeedGetattr.test_a_spawn_attribute_of_a_spawning_module_refuses 5s, SpeedMovedSpawn 4s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 3s; cpu 39.1 s; waited 77 s of 80 s wall for a slot (96%), 940 s summed over jobs; left free slots to others: a priority run 10 s of 80 s wall) / OK [ran] [tree ba171c9e92f9b8a3e1f251ce066a8f4559a58eb5] [world c30dcdb9a4] (2026-11-29T18:53:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ba171c9e92f9] (2026-11-29T18:55:38Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9c2de1775748] (2026-11-29T18:57:43Z)
- (audit adversary) `fm audit run (findings deferred to T-8181)` → ok [tree 9c2de1775748] (2026-11-29T18:57:44Z)
- (audit edge) `fm audit run (findings deferred to T-8181)` → ok [tree 9c2de1775748] (2026-11-29T18:57:45Z)
- `python3 plugin/tests/run.py test_lanes -k Speed` → ✗ exit 1 · not run class: test_lanes.SpeedStandingAccept.test_a_child_process_in_a_lane_module_function_is_a_note_not_a_block / not run class: test_lanes.SpeedBrief (start tree + this task's tests) [ran] [tree fce5fd5747e6] [world c30dcdb9a4] (2026-12-02T02:03:54Z)
- `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 70 tests in 160.2s (38 jobs, 14 at a time; slowest: SpeedMovedSpawn 5s, SpeedGetattr.test_a_spawn_attribute_of_a_spawning_module_refuses 4s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 3s; cpu 42.0 s; waited 158 s of 160 s wall for a slot (99%), 1754 s summed over jobs; left free slots to others: a priority run 1 s of 160 s wall) / OK · lane ~/.claude/foreman/.claude/worktrees/agent-a4b0692642abcb764 not used (its branch is merged here or not checked out there): ran in ~/.claude/foreman [ran] [tree fce5fd5747e6] [world c30dcdb9a4] (2026-12-02T02:03:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 70 tests in 219.6s (38 jobs, 14 at a time; slowest: SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 5s, SpeedGetattr.test_a_spawn_attribute_of_a_spawning_module_refuses 5s, SpeedMovedSpawn 4s; cpu 44.9 s; waited 216 s of 220 s wall for a slot (98%), 1844 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:53:43Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:53:43Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8e6e15bdb2)` → as recorded before the merge, after lane tip 8e6e15bdb2 [tree 5c9610a6468b] (2026-12-02T02:53:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8e6e15bdb2)` → as recorded before the merge, after lane tip 8e6e15bdb2 [tree 5c9610a6468b] (2026-12-02T02:53:43Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8e6e15bdb2)` → as recorded before the merge, after lane tip 8e6e15bdb2 [tree 5c9610a6468b] (2026-12-02T02:53:43Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8e6e15bdb2)` → as recorded before the merge, after lane tip 8e6e15bdb2 [tree 5c9610a6468b] (2026-12-02T02:53:43Z)
## Log
- 2026-11-29T18:38:04Z created
- 2026-11-29T18:41:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8156.builder.md
- 2026-11-29T18:48:28Z focused
- 2026-11-29T18:48:28Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-29T18:48:45Z focused
- 2026-11-29T18:57:54Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: ann = {id(sub) for n in ast.walk(tree) if isinstance(n, ast.AnnAssign) for sub … (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T20:49:08Z merged worktree-agent-a4b0692642abcb764 in merge train
- 2026-11-30T00:13:29Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✗ fm doctor → ✗ exit 1 · FAIL steer checks 2026-11-27 Supersedes the Parallel Missions 5-8 rows: an L no longer stays in the main thr…: no check (sampo decide … --cit … user steer …" --check CMD --revisited WORDS); 2026-11-27 a builder's first R…
- 2026-11-30T04:10:05Z land: close refused: T-8156 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-8156 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-8156 --run "<test cmd>", both times), or say why there is none (sampo task set T-8156 --section "Regression test" --text "none: <why>"); e.g.: sam… @ 4b44024e7e80 8e6e15bdb2 fd809d640609
- 2026-11-30T04:55:50Z land: close refused: T-8156 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-8156 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-8156 --run "<test cmd>", both times), or say why there is none (sampo task set T-8156 --section "Regression test" --text "none: <why>"); e.g.: sam… @ 4b44024e7e80 8e6e15bdb2 dbca4e7591f9
- 2026-11-30T09:05:38Z land: close refused: T-8156 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-8156 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-8156 --run "<test cmd>", both times), or say why there is none (sampo task set T-8156 --section "Regression test" --text "none: <why>"); e.g.: sam… @ 4b44024e7e80 8e6e15bdb2 dc9d5f23504d
- 2026-11-30T12:34:34Z land: close refused: T-8156 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-8156 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-8156 --run "<test cmd>", both times), or say why there is none (sampo task set T-8156 --section "Regression test" --text "none: <why>"); e.g.: sam… @ 4b44024e7e80 8e6e15bdb2 7f951eb9579e
- 2026-11-30T15:01:46Z land: close refused: T-8156 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-8156 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-8156 --run "<test cmd>", both times), or say why there is none (sampo task set T-8156 --section "Regression test" --text "none: <why>"); e.g.: sam… @ 4b44024e7e80 8e6e15bdb2 1c1947eba9b3
- 2026-11-30T19:21:34Z land: close refused: T-8156 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-8156 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-8156 --run "<test cmd>", both times), or say why there is none (sampo task set T-8156 --section "Regression test" --text "none: <why>"); e.g.: sam… @ 4b44024e7e80 8e6e15bdb2 af6d45fbf09f
- 2026-12-01T04:14:24Z land: close refused: T-8156 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-8156 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-8156 --run "<test cmd>", both times), or say why there is none (sampo task set T-8156 --section "Regression test" --text "none: <why>"); e.g.: sam… @ 4b44024e7e80 8e6e15bdb2 40c5d76fc4e5
- 2026-12-01T10:42:45Z land: close refused: T-8156 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-8156 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-8156 --run "<test cmd>", both times), or say why there is none (sampo task set T-8156 --section "Regression test" --text "none: <why>"); e.g.: sam… @ 4b44024e7e80 8e6e15bdb2 a1ba3b28737f
- 2026-12-01T20:52:01Z land: close refused: T-8156 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-8156 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-8156 --run "<test cmd>", both times), or say why there is none (sampo task set T-8156 --section "Regression test" --text "none: <why>"); e.g.: sam… @ 4b44024e7e80 8e6e15bdb2 ba69aeffdeea
- 2026-12-02T02:54:05Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T02:54:16Z done
- 2026-12-02T02:54:16Z land: close commit pending
- 2026-12-02T03:14:09Z committed 905de0c0ab (1 file)
- 2026-12-02T03:14:15Z land: close committed
- 2026-12-02T03:14:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4b0692642abcb764
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5730 [FIX M, blocked, 3 steps] PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at…
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- T-6716 [FIX M, active, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane…
- decision 2026-11-27: T-7377: the speed gate's rule (1) blocks only a spawn in a hook/guard file or at a hook-reach module's top level; others become notes, with the land…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/lanes.py
