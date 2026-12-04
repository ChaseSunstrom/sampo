---
id: T-5069
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/armpick.py, plugin/tests/test_armpick.py]
depends_on: []
source: user
created: 2026-11-19T05:02:09Z
updated: 2026-11-27T00:54:17Z
parent: T-4313
big_key: c1
big_sig: 5e160a14
harness_plan: big
builder_model: haiku
big_base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-19T05:02:45Z
plan0_scope: [plugin/lib/sampo/armpick.py, plugin/tests/test_armpick.py]
builder_returned: 2026-11-19T12:41:19Z
lane_stop_tip: 10e0b7c5097c69700d5a679a12df08d8f916d2b9
recoveries: [red_after_merge@2026-11-21T21:35:15Z, uncommitted@2026-11-22T04:01:54Z]
base: d590945f5837807253ce5c9905137112cd9aa3ff
base_tree: 6bd785f3625b817559c8af737d0c6a225ff439b5
pilot_for: 2026-11-19T12:41:19Z
review_tree: 89f5850d5efb
deferred_to: T-7020
deferred_tree: 89f5850d5efb
reviewed_tip: 82373fcfd15b07905150f208da632c4f192cb049
ptier: small
ptier_why: claimed S
accepted_tip: 82373fcfd15b07905150f208da632c4f192cb049
accepted_at: 1795737272.1
pilot_outcome: accepted
pilot_done_for: 2026-11-19T12:41:19Z
pilot_done_tip: c3119121f40cdefbaa7ba33e7490729f51f0b656
pilot_done_at: 2026-11-26T23:54:33Z
lane_stop: merged 2026-11-27T00:52:54Z
verified: strong
unproven: [docs]
---
# Pick the thinking arm from the local-runs A/B rows
## Raw request
> Child c1 of T-4313 (The reasoning layer is the default and it works): Pick the thinking arm from the local-runs A/B rows
## Interpretation
T-4313's Design, the interfaces this child touches:
- interface: armpick.pick_arm(rows, model) -> "native" | "off" | "" in plugin/lib/sampo/armpick.py; pure, reads no file and calls no model; rows are local-runs dicts (task, model as name+arm, criteria, commits, calls, stop, passed, ts)
## Assumptions (confidence)
## Acceptance criteria
- [x] pick_arm chooses the arm with more finished tasks, needs 2 measured tasks per arm, and returns empty on a tie or too few rows — verify with `python3 plugin/tests/run.py test_armpick`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write test_armpick with stub rows (native wins, off wins, tie, too few, bad row), then armpick.pick_arm
## Resume here
## Docs impact
MASTER.md (fmarmpick bullet), docs/map/files-lib-4.md (fmarmpick line)
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_armpick` → exit 0 · Ran 15 tests in 9.8s (1 jobs, 8 at a time; slowest: PickArm 0s; cpu 6.9 s) / OK [ran] [tree 775bf3dd86b6] [world c30dcdb9a4] (2026-11-19T05:04:21Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_armpick` → exit 0 · Ran 15 tests in 9.8s (1 jobs, 8 at a time; slowest: PickArm 0s; cpu 6.9 s) / OK [ran] [tree 775bf3dd86b6] [world c30dcdb9a4] (2026-11-19T05:04:21Z)
- (step 1) `python3 plugin/tests/run.py test_armpick` → exit 0 · Ran 15 tests in 7.0s (1 jobs, 8 at a time; slowest: PickArm 0s; cpu 4.7 s) / OK [ran] [tree 8a468f12dec3] [world c30dcdb9a4] (2026-11-19T05:20:18Z)
- (ac 1) `python3 plugin/tests/run.py test_armpick` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 15 more green in the cache / OK [ran] [tree 8a468f12dec3] [world c30dcdb9a4] (2026-11-19T05:20:29Z)
- (audit intent) `main thread read armpick.py and its tests` → met after the fix: a paired pick, at least 2 shared tasks, ties to criteria then none [tree fe2cc68c08e1] (2026-11-19T05:22:45Z)
- (audit adversary) `rows of any shape` → bad rows are skipped, never raise; a string, dict or non-iterable gives no pick [tree fe2cc68c08e1] (2026-11-19T05:22:46Z)
- (audit edge) `volume bias, duplicate rows, non-finite ts` → fixed: volume no longer wins (paired); newest row per task; nan ts sorts first [tree fe2cc68c08e1] (2026-11-19T05:22:46Z)
- (audit operator) `new pure module` → reads no file, calls no model; the caller (T-5071) reads local-runs.jsonl [tree fe2cc68c08e1] (2026-11-19T05:22:47Z)
- (audit maintainer) `main thread` → follows the module shape (shim, MASTER bullet, map line); the real row shape is left for T-5071 to check [tree fe2cc68c08e1] (2026-11-19T05:22:47Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_armpick test_away test_bench_hooks test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cloned_config test_close_fields_tail test_close_gates test_code test_code_hardening test_context_tax test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_find test_finish_refusal_round test_firewall test_fits test_followups test_foresight test_gatemap test_genesis test_goal test_hand_close_covered test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_map_room test_mcp test_models test_moons_scale test_parallel test_pause_both test_pause_owner test_profile test_prompt_lock test_proof test_prove test_racemetrics test_readme test_recover test_redefinitions test_relate test_release test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run test_run_cache test_runtime test_sampo_spelling test_scaffold test_scout test_second test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_survey test_snapshots test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_ui_signals test_unattended test_visibility test_wants_hardening && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 1 · test_docexamples.DocExamples · not run class: test_stale_git_lock.StaleGitLock / not run class: test_round_g.RoundG [ran] [tree fe2cc68c08e1] [world c30dcdb9a4] (2026-11-19T06:49:22Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree 3731754743e7] (2026-11-19T12:42:00Z)
- (audit edge) `train 7 left-out repair: trunk merged, the train's failing classes rerun in the lane` → met: the builder merged trunk (5343963a4) and reported test_docexamples test_armpick test_map_room test_docs 79 tests OK and doctor's self docs clean [tree 3731754743e7] (2026-11-19T12:42:00Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → met: the lane's diff adds armpick.pick_arm and its doc lines; the repair only drops the sampo. prefix from two backticked function names [tree 3731754743e7] (2026-11-19T12:42:00Z)
- (ac 1) `python3 plugin/tests/run.py test_armpick` → exit 0 · Ran 16 tests in 17.1s (1 jobs, 16 at a time; slowest: PickArm 1s; cpu 9.7 s) / OK [ran] [tree c69fa2ebb229] [world c30dcdb9a4] (2026-11-21T21:37:29Z)
- (step 2) `python3 plugin/tests/run.py test_armpick` → ✗ exit 1 · Ran 21 tests in 12.4s (1 jobs, 16 at a time; slowest: PickArm 0s; cpu 2.9 s; waited 5 s of 12 s wall for a slot (44%), 5 s summed over jobs) / FAILED (1 classes: test_armpick.PickArm) [ran] [tree ecc53f890ba2] [world c30dcdb9a4] (2026-11-21T21:39:49Z)
- (step 3) `python3 plugin/tests/run.py test_armpick` → exit 0 · Ran 21 tests in 32.8s (1 jobs, 16 at a time; slowest: PickArm 1s; cpu 6.3 s; waited 20 s of 33 s wall for a slot (61%), 20 s summed over jobs) / OK [ran] [tree 5b69d3522e2a] [world c30dcdb9a4] (2026-11-21T21:40:46Z)
- (ac 1) `python3 plugin/tests/run.py test_armpick` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 16 at a time; slowest: ; cpu 2.5 s); 21 more green in the cache / OK [ran] [tree 5b69d3522e2a] [world c30dcdb9a4] (2026-11-21T21:40:56Z)
- (ac 1) `python3 plugin/tests/run.py test_armpick 2>&1 | tail -30` → exit 0 · Ran 21 tests in 24.3s (1 jobs, 16 at a time; slowest: PickArm 0s; cpu 21.2 s) / OK [ran] [tree 8647c94af051] [world c30dcdb9a4] (2026-11-25T15:20:52Z)
- (ac 1) `python3 plugin/tests/run.py test_armpick` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 21 more green in the cache / OK [ran] [tree 8647c94af051] [world c30dcdb9a4] (2026-11-25T15:22:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8647c94af051] (2026-11-26T23:52:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 89f5850d5efb] (2026-11-26T23:54:20Z)
- (audit intent) `fm audit run (findings deferred to T-7020)` → ok [tree 89f5850d5efb] (2026-11-26T23:54:21Z)
- (ac 1) `python3 plugin/tests/run.py test_armpick` → exit 0 · Ran 19 tests in 10.8s (1 jobs, 16 at a time; slowest: PickArm 0s; cpu 10.4 s) / OK [ran] [tree 04999f4aadc9] [world c30dcdb9a4] (2026-11-27T00:54:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 82373fcfd)` → as recorded before the merge, after lane tip 82373fcfd [tree 04999f4aadc9] (2026-11-27T00:54:00Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 82373fcfd)` → as recorded before the merge, after lane tip 82373fcfd [tree 04999f4aadc9] (2026-11-27T00:54:00Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 82373fcfd)` → as recorded before the merge, after lane tip 82373fcfd [tree 04999f4aadc9] (2026-11-27T00:54:00Z)
## Log
- 2026-11-19T05:02:09Z created
- 2026-11-19T05:02:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5069.builder.md
- 2026-11-19T05:02:45Z focused
- 2026-11-19T05:02:45Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-19T05:20:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T05:22:44Z review: the first cut compared absolute finished counts, so an arm that ran 10 tasks and finished 5 beat one that ran 3 and finished 3; the pick is now paired on the shared tasks (c00ca453b, test_only_tasks_both_arms_ran_count_so_volume_does_not_win)
- 2026-11-19T05:22:52Z check started on c00ca453b (pid 1429442, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5069.log)
- 2026-11-19T05:37:28Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T06:49:23Z check started on c00ca453b (pid 993364, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5069.log)
- 2026-11-19T06:49:23Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T11:05:50Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 599 affected test module(s), failing test_docexamples.DocExamples, test_night.KalevalaNight; blamed: bisection, 5 probe(s) of only test_docexamples.DocExamples, test_night.KalevalaNight
    + []
    - ['MASTER.md:261: `sampo.armpick.pick_arm(rows, model)` -> invalid choice '
    -  'model)']
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.156s
    
    FAILED (failures=1)
    
      failed class: test_night.KalevalaNight
      failed class: test_docexamples.DocExamples
    
    Ran 7006 tests in 2236.5s (3473 jobs, 8 at a time; slowest: KeptArmSameArm 66s, Rendered 65s, KeptArmPick 59s; cpu 4644.8 s; waited 2213 s of 2237 s wall for a slot (99%), 12088 s summed over jobs; left free slots to others: fair share 36 s of 2237 s wall); 5679 more green in the cache
    
    FAILED (2 classes: test_night.KalevalaNight, test_docexamples.DocExamples)
- 2026-11-19T12:41:19Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-19T12:42:01Z check started on 10e0b7c50 (pid 942077, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5069.log)
- 2026-11-19T12:56:50Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:34Z land: parked: takes docs/map/files-lib-4.md (90394 bytes) over its 90000-byte cap with the lanes merged before it: move its map line to a docs/map file with room (sampo selfcheck names them)
- 2026-11-21T21:35:15Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a9e544467d9dc6ee3 removed, work kept on worktree-agent-a9e544467d9dc6ee3 — recovery 1 of 2: red after merge
- 2026-11-21T21:35:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5069.builder.md
- 2026-11-21T21:36:55Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a42f96e4c0aa8de91: its start point is now this checkout's (was fdf50b3b0); work done in the other is not in this diff
- 2026-11-21T21:36:55Z focused
- 2026-11-22T04:01:54Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a42f96e4c0aa8de91 removed, work kept on worktree-agent-a42f96e4c0aa8de91 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T04:01:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5069.builder.md
- 2026-11-25T15:19:32Z lane: ~/.claude/foreman.lanes/T-5069 on foreman/T-5069
- 2026-11-25T15:19:42Z focused
- 2026-11-25T15:19:48Z focused
- 2026-11-25T15:57:06Z lane pilot: its builder has not returned
- 2026-11-27T00:52:54Z merged foreman/T-5069 in merge train
- 2026-11-27T00:54:02Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T00:54:09Z done
- 2026-11-27T00:54:09Z land: close commit pending
- 2026-11-27T00:54:16Z committed 1e4539dbe (1 file)
- 2026-11-27T00:54:17Z land: close committed
- 2026-11-27T00:54:17Z lane removed: ~/.claude/foreman.lanes/T-5069
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5071 [FEATURE M, planned, 1 steps] A local model's default arm falls back to the A/B pick
- research T-4297-review: Verdict:** approve with nits. No HIGH or CRITICAL findings. Two MEDIUM findings concern the kept-arm record and are worth fixing before relying o…
- T-4297 [FEATURE M, done, 4 steps] FEATURE: sampo code's default thinking arm for a local profile is off, after T-4290 and… — lesson: A kept decision needs its evidence's…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: armpick.pick_arm picks a local model's thinking arm from the local-runs A/B rows, paired on the tasks both arms ran: the arm that finished more of them, at least 2 shared, a tie going to more criteria passed, else no pick (T-5069)
TITLE: armpick.pick_arm: a local model's thinking arm from paired local-runs rows (T-5069)
LESSON: An A/B pick counts only the items both arms ran; absolute counts let the arm that ran more win by volume.
NUMBERS: none: a new pure function; 16 tests pass
DOCS: MASTER.md (fmarmpick bullet), docs/map/files-lib-4.md (fmarmpick line)
## Measurements
none: a new pure function; 16 tests pass
## Lessons
- An A/B pick counts only the items both arms ran; absolute counts let the arm that ran more win by volume.
## Files touched
- MASTER.md
- docs/map/files-lib-4.md
- plugin/lib/fmarmpick.py
- plugin/lib/sampo/armpick.py
- plugin/tests/test_armpick.py
