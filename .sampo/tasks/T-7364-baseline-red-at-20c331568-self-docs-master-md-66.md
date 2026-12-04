---
id: T-7364
type: FIX
tier: M
status: done
priority: urgent
scope: [MASTER.md, plugin/lib/sampo/doctor.py, plugin/lib/sampo/docs.py, release.py, plugin/tests/test_doctor.py]
depends_on: [T-7368]
source: discovered
created: 2026-11-27T13:51:54Z
updated: 2026-11-30T15:23:53Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_doctor.py, python3 -m unittest discover -s plugin/tests -p test_docsdrift.py, python3 release.py check]
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-28T01:46:56Z
plan0_scope: [MASTER.md, plugin/lib/sampo/doctor.py, plugin/lib/sampo/docs.py, release.py, plugin/tests/test_doctor.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-7364
pilot_for: 2026-11-30T04:25:22Z
review_tree: 3bc88563adbe
pilot_tip: 761aab1fb3ff3aa98201589cb835baa7c4d19e62
pilot_code: a7a5d43c8df2
pilot_ok: [adversary:761aab1fb3ff3aa98201589cb835baa7c4d19e62]
changes_asked: lane-pilot
changes_asked_at: 2026-11-28T02:58:54Z
changes_asked_tree: 5ea6c879ae0c
pilot_reason: 
pilot_done_at: 2026-11-30T04:30:27Z
pilot_exc_tip: 761aab1fb3ff3aa98201589cb835baa7c4d19e62
pilot_exc_tries: 3
pilot_done_for: 2026-11-30T04:25:22Z
pilot_done_tip: 69a837b795f35cd5ec7a06c6a50a0af459254d70
pilot_outcome: accepted
deferred_to: T-8573
deferred_tree: 3bc88563adbe
reviewed_tip: 58b536efd00b01358098d5733e23022928dd8315
ptier: trivial
ptier_why: docs only
accepted_tip: 58b536efd00b01358098d5733e23022928dd8315
accepted_at: 1796013024.2
recoveries: [run_unfinished@2026-11-30T04:19:32Z]
pilot_started: 1796012627
resolves: [merge_conflict@2026-11-30T04:23:48Z]
builder_returned: 2026-11-30T04:25:22Z
returned_tip: 69a837b795f35cd5ec7a06c6a50a0af459254d70
lane_stop: merged 2026-11-30T05:22:49Z
verified: strong
unproven: [docs]
---
# Baseline red at 20c331568, self-docs: MASTER.md:669 names sampo run --service (not on trunk), doctor self-docs FAIL, file-map index lines over 160 chars, release check doctor exit 1
## Raw request
> Baseline red at 20c331568, self-docs: MASTER.md:669 names sampo run --service (not on trunk), doctor self-docs FAIL, file-map index lines over 160 chars, release check doctor exit 1
## Interpretation
Reading 1: the self-docs are wrong. MASTER.md:669 names 'sampo run --service', a command that does not exist on trunk, so the doc line should be corrected, and the doctor FAIL, the over-160-character file-map index lines and the release doctor exit 1 follow from that and the long lines. Reading 2: the code is wrong. The command was removed or never merged, and the doc is right to name it, so the command should be restored. Reading 1 holds: the brief says the command is 'not on trunk', so the doc names something that never shipped, and the other doctor items are line-length and index problems that can be fixed in the docs.
## Assumptions (confidence)
## Acceptance criteria
- [x] the docs and doctor classes pass on trunk — verify with `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run the listed classes alone, fix the MASTER.md:669 line to the command that exists on trunk, then shorten the index lines and rerun doctor. Likely outcome: doctor passes and release exit goes to 0 with only doc edits. 2. do less: change the test expectations to accept the current docs. Fails if: the doctor check exists to catch stale commands, so this hides the defect. 3. do more: restore sampo run --service in code. Fails if: the command was removed on purpose, which the brief does not show. Choice 1 (75%): fix the doc, then the long lines, then confirm doctor, since the brief indicates the command never shipped and the rest are mechanical doc fixes.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-8.md, docs/map/files-lib-2.md, CHANGELOG.md; past FIXes T-5470, T-5472, T-5845, T-6449, T-6756.
## Execution prompt
## Steps
1. [x] run the classes alone on trunk; for each red name the culprit commit and whether code or pin is wrong
2. [x] fix each (code first; a pin only when the culprit deliberately changed the rule, with its reason), one commit per culprit
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom` → ✗ exit 1 · Ran 3 tests in 25.8s (1 jobs, 16 at a time; slowest: DocExamples 1s; cpu 24.6 s); 61 more green in the cache / FAILED (1 classes: test_docexamples.DocExamples) [ran] [tree 5ea6c879ae0c] [world c30dcdb9a4] (2026-11-28T01:50:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5ea6c879ae0c] (2026-11-28T02:59:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5ea6c879ae0c] (2026-11-28T10:15:48Z)
- (audit intent) `fm audit run (findings deferred to T-7659)` → ok [tree 5ea6c879ae0c] (2026-11-28T10:15:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree eb305c42b166] (2026-11-30T04:27:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree eb305c42b166] (2026-11-30T04:27:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3bc88563adbe] (2026-11-30T04:30:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3bc88563adbe] (2026-11-30T04:30:10Z)
- (audit intent) `fm audit run (findings deferred to T-8573)` → ok [tree 3bc88563adbe] (2026-11-30T04:30:13Z)
- (ac 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom` → ✗ exit 1 · Ran 19 tests in 62.7s (10 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 9s, SelfDocsAffected 7s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_the_last_round 3s; cpu 50.0 s; waited 7 s of 63 s wall for a slot (11%), 34 s summed over jobs; left free slots to others: fair share 3 s of 63 s wall); 45 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 7b16c702f0d4] [world c30dcdb9a4] (2026-11-30T09:05:25Z)
- (step 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom` → ✗ exit 1 · Ran 19 tests in 62.7s (10 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 9s, SelfDocsAffected 7s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_the_last_round 3s; cpu 50.0 s; waited 7 s of 63 s wall for a slot (11%), 34 s summed over jobs; left free slots to others: fair share 3 s of 63 s wall); 45 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 7b16c702f0d4] [world c30dcdb9a4] (2026-11-30T09:05:25Z)
- (step 2) `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom` → ✗ exit 1 · Ran 19 tests in 62.7s (10 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 9s, SelfDocsAffected 7s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_the_last_round 3s; cpu 50.0 s; waited 7 s of 63 s wall for a slot (11%), 34 s summed over jobs; left free slots to others: fair share 3 s of 63 s wall); 45 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 7b16c702f0d4] [world c30dcdb9a4] (2026-11-30T09:05:25Z)
- (ac 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom` → ✗ exit 1 · Ran 61 tests in 138.7s (12 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 8s, SelfDocsAffected 6s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_the_last_round 3s; cpu 53.8 s; waited 94 s of 139 s wall for a slot (68%), 482 s summed over jobs); 3 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree b1b152c35d85] [world c30dcdb9a4] (2026-11-30T12:36:04Z)
- (step 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom` → ✗ exit 1 · Ran 61 tests in 138.7s (12 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 8s, SelfDocsAffected 6s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_the_last_round 3s; cpu 53.8 s; waited 94 s of 139 s wall for a slot (68%), 482 s summed over jobs); 3 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree b1b152c35d85] [world c30dcdb9a4] (2026-11-30T12:36:04Z)
- (step 2) `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom` → ✗ exit 1 · Ran 61 tests in 138.7s (12 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 8s, SelfDocsAffected 6s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_the_last_round 3s; cpu 53.8 s; waited 94 s of 139 s wall for a slot (68%), 482 s summed over jobs); 3 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree b1b152c35d85] [world c30dcdb9a4] (2026-11-30T12:36:04Z)
- (ac 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom` → exit 0 · Ran 57 tests in 66.8s (12 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 7s, SelfDocsAffected 5s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_the_last_round 2s; cpu 51.0 s; waited 24 s of 67 s wall for a slot (36%), 214 s summed over jobs); 7 more green in the cache / OK [ran] [tree c8313dcc42e3] [world c30dcdb9a4] (2026-11-30T15:02:10Z)
- (step 1) `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom` → exit 0 · Ran 57 tests in 66.8s (12 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 7s, SelfDocsAffected 5s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_the_last_round 2s; cpu 51.0 s; waited 24 s of 67 s wall for a slot (36%), 214 s summed over jobs); 7 more green in the cache / OK [ran] [tree c8313dcc42e3] [world c30dcdb9a4] (2026-11-30T15:02:10Z)
- (step 2) `python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom` → exit 0 · Ran 57 tests in 66.8s (12 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 7s, SelfDocsAffected 5s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since_the_last_round 2s; cpu 51.0 s; waited 24 s of 67 s wall for a slot (36%), 214 s summed over jobs); 7 more green in the cache / OK [ran] [tree c8313dcc42e3] [world c30dcdb9a4] (2026-11-30T15:02:10Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 58b536efd0)` → as recorded before the merge, after lane tip 58b536efd0 [tree c8313dcc42e3] (2026-11-30T15:02:10Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 58b536efd0)` → as recorded before the merge, after lane tip 58b536efd0 [tree c8313dcc42e3] (2026-11-30T15:02:10Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 58b536efd0)` → as recorded before the merge, after lane tip 58b536efd0 [tree c8313dcc42e3] (2026-11-30T15:02:10Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 58b536efd0)` → as recorded before the merge, after lane tip 58b536efd0 [tree c8313dcc42e3] (2026-11-30T15:02:10Z)
## Log
- 2026-11-27T13:51:54Z created
- 2026-11-27T13:52:09Z set priority=urgent
- 2026-11-27T14:00:29Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:00:47Z planning pass: scope MASTER.md, plugin/lib/sampo/doctor.py, plugin/lib/sampo/docs.py, release.py, plugin/tests/test_doctor.py
- 2026-11-27T14:04:58Z steer: the MASTER.md:669 run --service red is a code loss, not a doc error: T-7368 restores it; the skills mention and the three index lines are fixed by the lead after the land
- 2026-11-28T01:46:55Z lane: ~/.claude/foreman.lanes/T-7364 on foreman/T-7364
- 2026-11-28T01:46:56Z focused
- 2026-11-28T01:46:56Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-28T01:50:54Z set depends_on=['T-7368']
- 2026-11-28T01:51:03Z step 1 culprits: test_docexamples MASTER.md:673 run --service: 5cd9b8847 (T-7061 review fix) deleted cmd_run_service, the run --service parser arg and its test_serve tests: code wrong, restored by T-7368 (now a dependency). test_map_room index lines (11 over 160 chars, 1242 bytes) and room (8838 < 10000): index lines grew in later tasks (e.g. fmpulse, fmrecover, fmmeasure): doc wrong, fixed by cutting each to <=160 with its shard link (shards hold the rest)
- 2026-11-28T01:51:15Z blocked: Blocked on T-7368: test_docexamples' MASTER.md:673 run --service red is the code loss from 5cd9b8847 (T-7061 review fix), which T-7368 restores; the criterion's class stays red until it lands. Done here: the file-map index lines are cut to 160 characters with their shard links and MASTER.md room is 10149 bytes (WIP commit on foreman/T-7364). Not done: release-check passes, but fm doctor still exits 1 on the steer checks FAIL (captured as T-7548). plan_verify's 'python3 release.py check' is malformed (release.py takes a VERSION); the gate is fm release-check, exit 0.
- 2026-11-28T03:00:48Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): I made no edits. The edit hook refused both attempts: "no active task in lane ~/.claude/foreman.lanes/T-7364" (branch foreman/T-7364). I have no shell to run `sampo focus`, so I stopped rather th
- 2026-11-28T03:48:29Z lane pilot: reviewed at 761aab1fb3ff, changes needed: waiting for the builder's next commit
- 2026-11-28T04:38:46Z lane pilot: reviewed at 761aab1fb3ff, changes needed: waiting for the builder's next commit
- 2026-11-28T10:31:36Z land: parked: conflicts with an earlier lane in the train: MASTER.md
- 2026-11-30T04:00:34Z reopened: MASTER.md changed since it was blocked
- 2026-11-30T04:23:51Z focused
- 2026-11-30T04:25:22Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-30T05:22:49Z merged foreman/T-7364 in merge train
- 2026-11-30T09:04:05Z steps settled (land): step 2 took criterion 1's run (python3 plugin/tests/run.py test_docexamples.DocExamples te…)
- 2026-11-30T09:05:25Z land: close refused: T-7364 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom → ✗ exit 1 · Ran 19 tests in 62.7s (10 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 9s, SelfDocsAffected 7s,… @ b4a1d8a8b063 58b536efd0 dc9d5f23504d
- 2026-11-30T12:36:05Z land: close refused: T-7364 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_docexamples.DocExamples test_doctor.Checks test_doctor.CodeTreeDocs test_affected_rules.SelfDocsAffected test_board_verbs.BoardVerbs test_map_room.MapRoom → ✗ exit 1 · Ran 61 tests in 138.7s (12 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 8s, SelfDocsAffected 6s… @ 655369291220 58b536efd0 7f951eb9579e
- 2026-11-30T15:02:15Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T15:02:21Z done
- 2026-11-30T15:02:21Z land: close commit pending
- 2026-11-30T15:23:51Z committed 3883a1140e (1 file)
- 2026-11-30T15:23:52Z land: close committed
- 2026-11-30T15:23:53Z lane removed: ~/.claude/foreman.lanes/T-7364
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7366 [FIX M, done, 2 steps] Baseline red at 20c331568, misc: local_shadow rollup key case (S/feature vs S/FEATURE) breaks Record and site ProvingData, watchdog Ticks N…
- T-3339 [FEATURE M, blocked, 2 steps] Landscape scan: weekly, four fixed tracks (what users want or miss; models, APIs and MCP servers; Codex/Cursor/Gemini CLI/opencode/A…
- T-5553 [FIX M, done, 4 steps] Trunk red in four more places: test_core.LazyPatterns (hooks.py:7514 _REVIEW_BRIEF compiled at import, from T-5516), test_map_room (MASTER.…
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_docs.py, plugin/tests/test_doctor.py, plugin/tests/test_release.py, plugin/tests/test_scratch_root.py
## Preflight
Changed in scope since this was planned (2026-11-27): MASTER.md; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- MASTER.md
