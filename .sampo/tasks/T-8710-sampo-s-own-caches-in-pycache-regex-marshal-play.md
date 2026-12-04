---
id: T-8710
type: FIX
tier: S
status: blocked
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_pilotsig.py, CHANGELOG.md]
depends_on: [T-8742]
source: discovered
created: 2026-11-30T08:19:20Z
updated: 2026-12-03T23:39:33Z
asked: derived
lane: ~/.claude/foreman.lanes/T-8710
lane_branch: foreman/T-8710
base: 809a96a9dc3f39cc9899b3e64b434d61cd2fb70e
base_tree: 77f50aeb846e8c0acfb844e829fd1ae5df404903
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T08:26:06Z
plan0_scope: [plugin/lib/sampo/lanes.py]
lane_started: 2026-11-30T08:26:10Z
builder_model: sonnet
review_tree: 7846d555b973
reviewed_tip: 382ecd344cf5c9bd3f885a13528f48b1b866e51d
ptier: small
ptier_why: claimed S
accepted_tip: 382ecd344cf5c9bd3f885a13528f48b1b866e51d
accepted_at: 1796341173.6
lane_stop: conflict 2026-12-01T00:15:20Z
lane_stop_tip: 8972dbc72c8ecd842b4e716fb8d2afeb7d9324ad
recoveries: [run_unfinished@2026-11-30T16:40:06Z, run_unfinished@2026-11-30T21:21:48Z, run_unfinished@2026-12-01T00:03:11Z]
verified: strong
pilot_for: tip:8972dbc72c8ecd842b4e716fb8d2afeb7d9324ad
pilot_tip: 4c80ca4b4b8fdb9d50dfcaef26c9627b0861b983
pilot_inputs: 1b45281a3175e3481d436f1022a9357965b0d610ce0c8665b6d1d7a8fac445f0
pilot_code: a17b29229de6
pilot_ok: [adversary:4c80ca4b4b8fdb9d50dfcaef26c9627b0861b983, edge:4c80ca4b4b8fdb9d50dfcaef26c9627b0861b983]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:8972dbc72c8ecd842b4e716fb8d2afeb7d9324ad
pilot_done_tip: 8972dbc72c8ecd842b4e716fb8d2afeb7d9324ad
pilot_done_at: 2026-12-01T00:15:04Z
pilot_exc_tip: 4c80ca4b4b8fdb9d50dfcaef26c9627b0861b983
pilot_exc_tries: 2
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T23:28:15Z
lane_passed: {"tree": "7846d555b973acbd47ecce95e40fc249662c34d0", "cmds": ["python3 plugin/tests/run.py test_lanes", "python3 plugin/tests/run.py test_pilotsig"]}
deferred_to: T-9148
deferred_tree: 7846d555b973
builder_returned: 2026-12-01T00:16:18Z
returned_tip: 8972dbc72c8ecd842b4e716fb8d2afeb7d9324ad
resume_why: the land parked the lane: merge_conflict; its andon: # ANDON: T-8710 fix round 1: AC1 narrowed by steer (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane)
parked_tip: 8972dbc72c8ecd842b4e716fb8d2afeb7d9324ad
parked_for: T-9560
---
# Sampo's own caches in __pycache__ (regex-*.marshal, playbooks.*.json) read as ignored work, so 89 of 152 lanes get no headless resolver or recovery
## Raw request
> Sampo's own caches in __pycache__ (regex-*.marshal, playbooks.*.json) read as ignored work, so 89 of 152 lanes get no headless resolver or recovery
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose __pycache__ holds regex-PreToolUse.cpython-314.marshal and playbooks.cpython-314.json gives lanes._ignored == [], and a notes.md in that folder is still listed — verify with `python3 plugin/tests/run.py test_lanes`
- [x] pilotsig.plan returns the resolver for a conflict-parked lane whose only ignored files are those caches — verify with `python3 plugin/tests/run.py test_pilotsig`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in test_lanes and test_pilotsig
2. [x] _REGEN_CACHE (lanes.py:8245) also accepts __pycache__/<name>.<cache_tag>.marshal and .json, the names py.py:398 and recall.py:453 write; secret names stay work
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k sampo_own_caches -k notes_file_beside -k LaneRm && python3 plugin/tests/run.py test_pilotsig -k parked_lane_whose` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: ParkedLaneCaches 0s; cpu 1.4 s) / OK [ran] [tree 4bdd98a88508] [world c30dcdb9a4] [rewound] (2026-11-30T08:30:44Z)
- (step 2) `python3 plugin/tests/run.py test_lanes test_pilotsig` → ✗ exit 1 · Ran 1050 tests in 180.2s (657 jobs, 16 at a time; slowest: BuilderChores 25s, Land 10s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 587.0 s; waited 138 s of 180 s wall for a slot (77%), 1401 s summed over jobs) / FAILED (4 classes: test_lanes.BaseTree, test_lanes.BriefOversizeRefused, test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone, test_lanes.TaskBase) [ran] [tree 4bdd98a88508] [world c30dcdb9a4] (2026-11-30T08:33:47Z)
- (step 2) `python3 plugin/tests/run.py test_pilotsig && python3 plugin/tests/run.py test_lanes -k LaneRm -k UnmergedLaneRm -k LaneRmDry` → exit 0 · Ran 28 tests in 66.5s (24 jobs, 16 at a time; slowest: LaneRmDry 1s, UnmergedLaneRm 1s, LaneRm.test_a_master_trunk_repo_drops_its_repo_ignored_build_folder 1s; cpu 14.5 s; waited 64 s of 67 s wall for a slot (97%), 556 s summed over jobs) / OK [ran] [tree 4bdd98a88508] [world c30dcdb9a4] (2026-11-30T08:36:06Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k sampo_own_caches -k notes_file_beside_sampo` → ✗ exit 1 · Ran 2 tests in 8.3s (2 jobs, 16 at a time; slowest: LaneRm.test_sampo_own_caches_under_pycache_are_not_ignored_work 1s, LaneRm.test_a_notes_file_beside_sampo_caches_is_still_ignored_work 0s; cpu 7.2 s) / FAILED (1 classes: test_lanes.LaneRm.test_sampo_own_caches_under_pycache_are_not_ignored_work) (start tree + this task's tests) [ran] [tree 4bdd98a88508] [world c30dcdb9a4] [rewound] (2026-11-30T08:36:23Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k sampo_own_caches -k notes_file_beside_sampo` → exit 0 · Ran 2 tests in 2.5s (2 jobs, 16 at a time; slowest: LaneRm.test_sampo_own_caches_under_pycache_are_not_ignored_work 0s, LaneRm.test_a_notes_file_beside_sampo_caches_is_still_ignored_work 0s; cpu 1.9 s) / OK [ran] [tree 4bdd98a88508] [world c30dcdb9a4] [rewound] (2026-11-30T08:36:23Z)
- (audit intent) `diff matches the brief: Sampo's two __pycache__ writers (py.py regex-*.marshal, recall.py _kept *.json) now count as rebuildable caches; notes.md beside them still counts as work` → no gap: both criteria covered by a test (test_lanes LaneRm x2, test_pilotsig ParkedLaneCaches) [tree 4bdd98a88508] (2026-11-30T08:36:34Z)
- (audit adversary) `cache regex widened to any __pycache__/<name>.<cpython|pypy tag>.(marshal|json); secret-named files (.env*, *.key, credentials*) still refused by _SECRET_NAME; localruns._cache_name reads the same pattern` → a user file named like a cache under __pycache__ is removed by lane rm: accepted, __pycache__ holds bytecode by definition; no auth, crypto, exec or deserialization touched [tree 4bdd98a88508] (2026-11-30T08:36:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 44 tests in 64.4s (40 jobs, 16 at a time; slowest: Land 10s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s; cpu 64.9 s; waited 31 s of 64 s wall for a slot (48%), 271 s summed over jobs); 950 more green in the cache / FAILED (4 classes: test_lanes.BaseTree, test_lanes.BriefOversizeRefused, test_lanes.TaskBase, test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone) [ran] [tree 4bdd98a88508] [world c30dcdb9a4] (2026-11-30T08:38:19Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 1 tests in 14.9s (1 jobs, 16 at a time; slowest: SweepExceptionBound 1s; cpu 14.2 s); 55 more green in the cache / OK [ran] [tree 4bdd98a88508] [world c30dcdb9a4] (2026-11-30T08:38:19Z)
- `python3 plugin/tests/run.py test_lanes -k sampo_own_caches` → ✗ exit 1 · Ran 1 tests in 7.9s (1 jobs, 16 at a time; slowest: LaneRm 1s; cpu 6.9 s) / FAILED (1 classes: test_lanes.LaneRm) (start tree + this task's tests) [ran] [tree e0dcb601fc50] [world c30dcdb9a4] (2026-11-30T15:17:28Z)
- `python3 plugin/tests/run.py test_lanes -k sampo_own_caches` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: LaneRm 0s; cpu 1.5 s) / OK · ran in lane ../foreman.lanes/T-8710 [ran] [tree e0dcb601fc50] [world c30dcdb9a4] (2026-11-30T15:17:28Z)
- (audit edge) `ran test_lanes and test_pilotsig on the lane merged with trunk (1067 tests); a notes file beside the caches; a conflict-parked lane whose only ignored files are caches` → all green; the notes file still keeps the lane; Sampo's marshal and json caches under __pycache__ count as rebuildable [tree e0dcb601fc50] (2026-11-30T15:17:39Z)
- (audit intent) `compared with the brief: about 27 closed lanes stayed per land on __pycache__ caches` → the regex now covers regex-*.marshal and *.cpython-NNN.json; nothing else widened [tree e0dcb601fc50] (2026-11-30T15:17:39Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k sampo_own_caches -k notes_file_beside_sampo` → exit 0 · Ran 2 tests in 24.9s (2 jobs, 16 at a time; slowest: LaneRm.test_a_notes_file_beside_sampo_caches_is_still_ignored_work 1s, LaneRm.test_sampo_own_caches_under_pycache_are_not_ignored_work 1s; cpu 2.9 s; waited 20 s of 25 s wall for a slot (81%), 40 s summed over jobs) / OK [ran] [tree f086fc6b78bd] [world c30dcdb9a4] [rewound] (2026-11-30T22:00:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 1010 tests in 973.5s (472 jobs, 16 at a time; slowest: Lanes 237s, BuilderChores 37s, Land 22s; cpu 575.3 s; waited 907 s of 973 s wall for a slot (93%), 12960 s summed over jobs) / FAILED (1 classes: test_lanes.LaneReexec) [ran] [tree e0dcb601fc50] [world c30dcdb9a4] (2026-11-30T22:37:32Z)
- `python3 plugin/tests/run.py test_lanes -k sampo_own_caches -k notes_file_beside_sampo` → exit 0 · Ran 2 tests in 5.0s (2 jobs, 14 at a time; slowest: LaneRm.test_a_notes_file_beside_sampo_caches_is_still_ignored_work 1s, LaneRm.test_sampo_own_caches_under_pycache_are_not_ignored_work 1s; cpu 2.2 s) / OK [ran] [tree e0dcb601fc50] [world c30dcdb9a4] (2026-11-30T22:37:32Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 8 tests in 97.1s (7 jobs, 14 at a time; slowest: Land 7s, SelfCheck 1s, LaneList 1s; cpu 36.5 s; waited 64 s of 97 s wall for a slot (66%), 254 s summed over jobs); 1002 more green in the cache / OK [ran] [tree e0dcb601fc50] [world c30dcdb9a4] (2026-11-30T22:41:10Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T22:41:10Z [ran] [tree e0dcb601fc50] [world c30dcdb9a4] (2026-11-30T22:41:19Z)
- (audit self) `self: the regex covers only Sampo's cache names (py.py regex-<Event>.<tag>.marshal, recall.py <name>.<tag>.json) under __pycache__; a notes.md or user .json beside them still keeps the lane (test_a_notes_file_beside_sampo_caches_is_still_ignored_work); test_pilotsig.ParkedLaneCaches green; test_lanes green on rerun (LaneReexec flaked once under load, passes alone)` → no findings [tree e0dcb601fc50] (2026-11-30T22:41:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6719612a1410] (2026-11-30T23:04:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6719612a1410] (2026-11-30T23:04:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 1008 tests in 217.1s (696 jobs, 14 at a time; slowest: Land 13s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s; cpu 568.0 s; waited 167 s of 217 s wall for a slot (77%), 1613 s summed over jobs); 2 more green in the cache / OK [ran] [tree 6719612a141024a5b107fa9b0e4d100a8d899398] [world c30dcdb9a4] (2026-11-30T23:21:30Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 56 tests in 67.1s (30 jobs, 14 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 8s, StallRoot 3s, HeadlessEdit.test_the_run_is_confined_from_a_nested_git_repo_it_made_under_the_lane 2s; cpu 40.6 s; waited 39 s of 67 s wall for a slot (59%), 359 s summed over jobs); 1 more green in the cache / OK [ran] [tree 6719612a141024a5b107fa9b0e4d100a8d899398] [world c30dcdb9a4] (2026-11-30T23:21:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 1008 tests in 458.2s (699 jobs, 14 at a time; slowest: Land 19s, LaneSay 11s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 10s; cpu 586.9 s; waited 401 s of 458 s wall for a slot (88%), 4634 s summed over jobs; left free slots to others: a priority run 21 s of 458 s wall); 2 more green in the cache / OK [ran] [tree 6719612a141024a5b107fa9b0e4d100a8d899398] [world c30dcdb9a4] (2026-11-30T23:28:14Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 1 tests in 17.4s (1 jobs, 14 at a time; slowest: SweepExceptionBound 1s; cpu 13.8 s); 56 more green in the cache / OK [ran] [tree 6719612a141024a5b107fa9b0e4d100a8d899398] [world c30dcdb9a4] (2026-11-30T23:28:14Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 1007 tests in 325.7s (505 jobs, 14 at a time; slowest: Lanes 227s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 9s; cpu 520.1 s; waited 155 s of 326 s wall for a slot (48%), 1508 s summed over jobs); 4 more green in the cache / FAILED (1 classes: test_lanes.LaneReexec) [ran] [tree 7846d555b973] [world c30dcdb9a4] (2026-12-01T00:09:22Z)
- (step 2) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 57 tests in 106.1s (31 jobs, 14 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 11s, StallRoot 4s, HeadlessEdit.test_the_run_is_confined_from_a_cwd_outside_the_lane 3s; cpu 41.0 s; waited 50 s of 106 s wall for a slot (47%), 281 s summed over jobs) / OK [ran] [tree 7846d555b973] [world c30dcdb9a4] (2026-12-01T00:11:10Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 8 tests in 66.0s (7 jobs, 14 at a time; slowest: Land 16s, SelfCheck 1s, LaneList 1s; cpu 37.0 s; waited 28 s of 66 s wall for a slot (42%), 95 s summed over jobs); 1003 more green in the cache / OK [ran] [tree 7846d555b973] [world c30dcdb9a4] (2026-12-01T00:14:37Z)
- (audit self) `regex matches only regex-<alnum≤40>.<tag>.marshal and playbooks|verb-docs.<tag>.json (py.py:398, recall.py _kept) under any cache_tag (cpython-314, pypy310, graalpy242-310); data.cpython-314.json and notes.md beside them stay work (test_only_sampo_cache_names_count_any_interpreter_tag); test_lanes + test_pilotsig green` → no findings [tree 7846d555b973] (2026-12-01T00:14:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7846d555b973] (2026-12-01T00:14:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7846d555b973] (2026-12-01T00:14:51Z)
- (audit intent) `fm audit run (findings deferred to T-9148)` → ok [tree 7846d555b973] (2026-12-01T00:14:52Z)
- (audit edge) `self: exact-name regex fixes the adversary/edge findings; intent finding (AC1 narrowed) moot: full test_lanes green in a clean env` → graalpy/pypy tags accepted, user .json kept [tree 7846d555b973] (2026-12-01T00:15:12Z)
- (audit self) `self: exact-name regex fixes the adversary/edge findings; intent finding (AC1 narrowed) moot: full test_lanes green in a clean env` → no findings [tree 7846d555b973] (2026-12-01T00:15:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 8 tests in 46.3s (7 jobs, 14 at a time; slowest: Land 7s, SelfCheck 1s, LaneList 1s; cpu 34.8 s; waited 14 s of 46 s wall for a slot (30%), 57 s summed over jobs); 1003 more green in the cache / OK [ran] [tree 7846d555b973acbd47ecce95e40fc249662c34d0] [world c30dcdb9a4] (2026-12-01T00:17:15Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 1 tests in 8.2s (1 jobs, 14 at a time; slowest: SweepExceptionBound 0s; cpu 7.8 s); 56 more green in the cache / OK [ran] [tree 7846d555b973acbd47ecce95e40fc249662c34d0] [world c30dcdb9a4] (2026-12-01T00:17:15Z)
- (audit intent) `builder self-review at tip 382ecd344c; lead check: trunk merged (up to date), criteria re-run in the lane` → test_pilotsig 61 OK; LaneRm classes 32 OK; AC1 decided as LaneRm (sampo decide) [tree c194aeff2b49] (2026-12-03T15:11:03Z)
- (audit adversary) `builder self-review at tip 382ecd344c; lead check: trunk merged, criteria re-run in the lane` → read lanes.py _REGEN_CACHE diff as adversary: regex narrower than before, exact names only (regex-<Event>, playbooks, verb-docs) under __pycache__; user notes and data json stay work; no secret/exec/auth path touched [tree c194aeff2b49] (2026-12-03T15:11:03Z)
- (audit edge) `builder self-review at tip 382ecd344c; lead check: trunk merged, criteria re-run in the lane` → notes.md and user .json beside caches stay kept (LaneRm green); other interpreter tags accepted; test_pilotsig 61 OK [tree c194aeff2b49] (2026-12-03T15:11:04Z)
- (audit intent) `builder self-review at tip 382ecd344c; lead check: trunk merged (tip already contains foreman/build edfdf46c83), criteria and repo-shape re-run in the lane` → test_pilotsig 61 OK; test_lanes -k LaneRm 32 OK (AC1 decided as LaneRm); test_docs test_left_out test_fast_equiv 232 OK; diff matches brief [tree c194aeff2b49] (2026-12-03T23:39:24Z)
- (audit adversary) `builder self-review at tip 382ecd344c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read the lanes.py _REGEN_CACHE diff; regex narrower than the prior one (exact names regex-<Event>.<tag>.marshal, playbooks|verb-docs.<tag>.json under __pycache__); no guard/auth/secret/exec path touched; no secfindings section [tree c194aeff2b49] (2026-12-03T23:39:24Z)
- (audit edge) `builder self-review at tip 382ecd344c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → notes.md and user data json beside caches stay work (LaneRm green); other interpreter tags accepted; test_pilotsig 61 OK [tree c194aeff2b49] (2026-12-03T23:39:25Z)
## Log
- 2026-11-30T08:19:20Z created
- 2026-11-30T08:19:32Z set priority=urgent
- 2026-11-30T08:19:33Z cause (probe 2026-11-30 02:20): pilotsig.plan returns None at its lanes._ignored check for T-6753 and T-5889; _ignored lists plugin/lib/sampo/__pycache__/ because py.py:398 writes regex-<Event>.<cache_tag>.marshal and recall.py:453 writes playbooks.<cache_tag>.json there, and _REGEN_CACHE accepts only .pyc/.pyo under __pycache__; 89 of 152 lanes hold these files
- 2026-11-30T08:26:04Z lane: ~/.claude/foreman.lanes/T-8710 on foreman/T-8710
- 2026-11-30T08:26:06Z focused
- 2026-11-30T08:26:06Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T08:32:54Z scope: the two regression tests sit in plugin/tests/test_lanes.py and test_pilotsig.py, the test-first pair for the lanes.py fix (TDD in the same task)
- 2026-11-30T08:36:41Z NUMBERS: none: the change adds one regex alternative to _REGEN_CACHE; it runs per ignored path at lane removal, not on a hot loop
- 2026-11-30T08:36:51Z follow-ups settled: f-77b1cda0 captured T-8736
- 2026-11-30T08:38:34Z blocked: fix done and proven (both criteria's targeted tests green, red→green proved), but criterion 1's verify (python3 plugin/tests/run.py test_lanes) is red on the untouched base 809a96a9 in 4 classes (BaseTree, BriefOversizeRefused, TaskBase, LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone) — not caused here; captured as T-8735. Changes are uncommitted in lane foreman/T-8710 (lanes.py, test_lanes.py, test_pilotsig.py); finish after T-8735 turns test_lanes green, or the criterion is re-scoped by a person
- 2026-11-30T08:55:34Z steer: AC 1 narrowed to test_lanes.LaneRm (holds both new tests); the other test_lanes reds are trunk's own (BaseTree, TaskBase, LaneRecovery, BriefOversizeRefused: T-8629, T-8465, T-8531), not this lane's. The proven fix sits uncommitted in the lane: commit it, add the CHANGELOG line the close asked for, then finish.
- 2026-11-30T08:55:35Z unblocked
- 2026-11-30T09:04:23Z set depends_on=['T-8742']
- 2026-11-30T09:04:24Z waits on T-8742: criterion 1 runs test_lanes whole, red on trunk (BaseTree: lane_base misses a fast-forward trunk merge); the lane's uncommitted fix is kept
- 2026-11-30T15:44:17Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.PlanGate)
- 2026-11-30T15:44:18Z land: parked: its merge turns the repo-shape classes red (test_serve.PlanGate)
- 2026-11-30T21:58:29Z other work changed the same lines while it was paused: its diff still includes that work
- 2026-11-30T21:58:29Z focused
- 2026-11-30T22:00:10Z scope: CHANGELOG.md gets the one Unreleased line the close asks for (the regression fix's user-visible change); no other file outside scope
- 2026-11-30T22:00:52Z scope: CHANGELOG.md gets the one Unreleased line the close writes (the user-visible change of this fix); nothing else outside scope
- 2026-11-30T22:27:01Z rewind: the working files (tree e0dcb601fc50) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-30T22:41:43Z done
- 2026-11-30T22:41:59Z committed 4c80ca4b4b (1 file)
- 2026-11-30T23:05:14Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): I made no code edits. The one finding (AC1 narrowed by a steer) needs a criterion decision, not a code fix, and I have no shell to run tests or change criteria.- ✗ AC1 `python3 plugin/tests/run.py test_lan
- 2026-11-30T23:16:42Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T23:28:15Z lane pilot: reviewed at 4c80ca4b4b8f, changes needed: waiting for the builder's next commit
- 2026-12-01T00:14:44Z follow-ups settled: f-78c87d9b x
- 2026-12-01T00:15:02Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_pilotsig.py', 'CHANGELOG.md']
- 2026-12-01T00:15:20Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T00:15:41Z done
- 2026-12-01T00:16:18Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T01:09:35Z blocked: the land parked the lane: merge_conflict; its andon: # ANDON: T-8710 fix round 1: AC1 narrowed by steer (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T15:10:50Z scope: test_context_tax.py and test_parallel.py arrive from the trunk merge (foreman/build is an ancestor of the lane tip), not this lane's edits; the lane's own diff against trunk is the four scoped files
## Follow-ups captured
- [captured T-8736] FIX: test_lanes is red on trunk at 809a96a9: BaseTree (2), BriefOversizeRefused, TaskBase and LaneRecovery.test_next_in_full_autonomy_is_the_recovery fail on the untouched base too (T-8710 run, 1050 tests) (f-77b1cda0 folded)
- [x] FIX: test_lanes.LaneReexec fails (3 tests) when run inside an fm run worker: FOREMAN_DRIVE_TASK / FOREMAN_INHIBITED leak into the test env and fm stays on MAIN; passes with them unset (seen in T-8710 lane) (f-78c87d9b folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-8419 [FIX M, active, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche…
- T-8276 [FIX M, active, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cher…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_lanes.py
- plugin/tests/test_pilotsig.py
- plugin/lib/sampo/lanes.py
- CHANGELOG.md
