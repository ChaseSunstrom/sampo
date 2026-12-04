---
id: T-5197
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/reach.py, plugin/lib/fmreach.py, plugin/tests/test_reach_needs.py, docs/map/files-lib-6.md, MASTER.md]
depends_on: []
source: user
created: 2026-11-19T06:11:46Z
updated: 2026-11-25T20:53:00Z
parent: T-4311
big_key: c1
big_sig: da910180
harness_plan: big
builder_model: haiku
big_base: ce7825e6ef0e45d0ac7f477992906fa5c9797beb
base: 09e1a3e9c7c9ab16433069912dd575379bdc40a6
base_tree: 74673db90bfe0afb589139642f0d9690d17d664e
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T18:47:46Z
plan0_scope: [plugin/lib/sampo/reach.py, plugin/lib/fmreach.py, plugin/tests/test_reach_needs.py, docs/map/files-lib-6.md, MASTER.md]
resolves: [uncommitted@2026-11-25T18:48:04Z, uncommitted@2026-11-25T18:50:25Z]
builder_returned: 2026-11-25T18:54:15Z
pilot_for: 2026-11-25T18:54:15Z
resolve_reported: cap
recoveries: [run_unfinished@2026-11-25T19:02:28Z]
run_kept: ~/.claude/foreman.lanes/T-5197
review_tree: b23b5173fdc9
pilot_tip: e240c38c5ef5378feddc29c096f3a22af06dba63
pilot_code: 5ea48960523c
pilot_ok: [adversary:e240c38c5ef5378feddc29c096f3a22af06dba63, edge:e240c38c5ef5378feddc29c096f3a22af06dba63]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T19:04:17Z
changes_asked_tree: 58100a25f5b0
pilot_done_for: 2026-11-25T18:54:15Z
pilot_done_tip: fca4ae891f3a4de3e61cb9d651c8ad5793530a42
pilot_outcome: accepted
reviewed_tip: 4d58168fa1eccf3c478333cae1b38f815ae31ef2
ptier: risky
ptier_why: sensitive: sha1(
accepted_tip: 4d58168fa1eccf3c478333cae1b38f815ae31ef2
accepted_at: 1795639544.7
lane_stop: merged 2026-11-25T20:52:08Z
verified: strong
unproven: [docs]
---
# What a change needs from a running session
## Raw request
> Child c1 of T-4311 (Other machines within a minute): What a change needs from a running session
## Interpretation
T-4311's Design, the interfaces this child touches:
- note: companions: c1 adds plugin/lib/fmreach.py (test_rename_aliases wants an old-path shim per module), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry; T-3516 (parked, triaged REWORK) rewrites every MASTER.md bullet on the trunk it lands on, so c1 does not wait on it
- interface: reach.needs(root, a, b) -> {"now": [paths], "reload": [paths], "restart": [paths], "read": [paths]} in plugin/lib/sampo/reach.py: what a running session must do for the change between commits a and b; one path-pattern table kept as data in the module
## Assumptions (confidence)
## Acceptance criteria
- [x] reach.needs sorts a two-commit diff into now, reload, restart and read (hooks.json reload, monitors.json restart, rules read, plugin/lib now, tests and docs in no bucket) and reach.code_id moves only on a committed plugin change — verify with `python3 plugin/tests/run.py test_reach_needs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests over a fixture repo with one commit per bucket and one docs-only commit
2. [x] plugin/lib/sampo/reach.py with the path-pattern table, needs() and code_id(); its plugin/lib/fmreach.py shim, its entry in docs/map/files-lib-6.md and one bullet in MASTER.md
## Resume here
## Docs impact
MASTER.md one bullet (fmreach), docs/map/files-lib-6.md entry, plugin/lib/fmreach.py shim
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_reach_needs` → exit 0 · Ran 0 tests in 12.9s (0 jobs, 16 at a time; slowest: ; cpu 11.0 s); 6 more green in the cache / OK · ran in lane ../foreman.lanes/T-5197 [ran] [tree d2c3a9afef7b] (2026-11-25T18:53:54Z)
- (step 1) `python3 plugin/tests/run.py test_reach_needs` → exit 0 · Ran 0 tests in 11.9s (0 jobs, 16 at a time; slowest: ; cpu 10.8 s); 6 more green in the cache / OK [ran] [tree d2c3a9afef7b] [world c30dcdb9a4] (2026-11-25T18:56:18Z)
- (step 2) `python3 plugin/tests/run.py test_reach_needs test_docs test_rename_aliases` → exit 0 · Ran 96 tests in 167.6s (32 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 13s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 5s; cpu 59.1 s; waited 143 s of 168 s wall for a slot (85%), 1231 s summed over jobs); 69 more green in the cache / OK [ran] [tree d2c3a9afef7b] [world c30dcdb9a4] (2026-11-25T18:59:07Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rename_aliases test_docsdrift test_docexamples test_doctor test_left_out test_rename_scan test_redefinitions test_suite_hygiene test_models` → exit 0 · Ran 114 tests in 127.3s (83 jobs, 16 at a time; slowest: RenameScan.test_no_fm_only_command_regex 11s, ViewsRepair 10s, RenameScan.test_no_library_code_hardcodes_the_old_mirror_name 7s; cpu 101.9 s; waited 93 s of 127 s wall for a slot (73%), 1139 s summed over jobs); 405 more green in the cache / OK [ran] [tree d2c3a9afef7b] [world c30dcdb9a4] (2026-11-25T19:01:15Z)
- (ac 1) `python3 plugin/tests/run.py test_reach_needs` → exit 0 · Ran 0 tests in 12.9s (0 jobs, 16 at a time; slowest: ; cpu 11.4 s); 6 more green in the cache / OK [ran] [tree d2c3a9afef7b] [world c30dcdb9a4] (2026-11-25T19:01:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 58100a25f5b0] (2026-11-25T19:07:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 58100a25f5b0] (2026-11-25T19:07:00Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_reach_needs` → exit 0 · Ran 7 tests in 1.8s (2 jobs, 16 at a time; slowest: CodeId 0s, NeedsBuckets 0s; cpu 1.4 s) / OK [ran] [tree c58579c8d0dc] [world c30dcdb9a4] (2026-11-25T19:10:04Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c58579c8d0dc] (2026-11-25T20:41:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c58579c8d0dc] (2026-11-25T20:41:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c58579c8d0dc] (2026-11-25T20:41:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b23b5173fdc9] (2026-11-25T20:45:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b23b5173fdc9] (2026-11-25T20:45:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b23b5173fdc9] (2026-11-25T20:45:40Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b23b5173fdc9] (2026-11-25T20:45:41Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b23b5173fdc9] (2026-11-25T20:45:42Z)
- (ac 1) `python3 plugin/tests/run.py test_reach_needs` → exit 0 · Ran 7 tests in 15.8s (2 jobs, 16 at a time; slowest: NeedsBuckets 0s, CodeId 0s; cpu 15.2 s) / OK [ran] [tree fb85c6ad0082] [world c30dcdb9a4] (2026-11-25T20:52:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d58168fa)` → as recorded before the merge, after lane tip 4d58168fa [tree fb85c6ad0082] (2026-11-25T20:52:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d58168fa)` → as recorded before the merge, after lane tip 4d58168fa [tree fb85c6ad0082] (2026-11-25T20:52:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d58168fa)` → as recorded before the merge, after lane tip 4d58168fa [tree fb85c6ad0082] (2026-11-25T20:52:36Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d58168fa)` → as recorded before the merge, after lane tip 4d58168fa [tree fb85c6ad0082] (2026-11-25T20:52:36Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d58168fa)` → as recorded before the merge, after lane tip 4d58168fa [tree fb85c6ad0082] (2026-11-25T20:52:36Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4d58168fa)` → as recorded before the merge, after lane tip 4d58168fa [tree fb85c6ad0082] (2026-11-25T20:52:36Z)
## Log
- 2026-11-19T06:11:46Z created
- 2026-11-22T08:33:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5197.builder.md
- 2026-11-25T18:47:37Z lane: ~/.claude/foreman.lanes/T-5197 on foreman/T-5197
- 2026-11-25T18:47:46Z focused
- 2026-11-25T18:47:46Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T18:47:50Z focused
- 2026-11-25T18:54:15Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-25T18:54:19Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T18:56:45Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-25T19:15:37Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T20:52:08Z merged foreman/T-5197 in merge train
- 2026-11-25T20:52:43Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T20:52:48Z done
- 2026-11-25T20:52:48Z land: close commit pending
- 2026-11-25T20:52:58Z committed 6ab38995e (1 file)
- 2026-11-25T20:52:59Z land: close committed
- 2026-11-25T20:53:00Z lane removed: ~/.claude/foreman.lanes/T-5197
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5201 [FEATURE M, planned, 2 steps] A merge brings every registered box to its head
- T-5198 [FEATURE M, planned, 2 steps] A merge tells the live sessions here within a minute
- T-5263 [FEATURE M, planned, 3 steps] The tick revives deferred work when its condition comes
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Preflight
Changed in scope since this was planned (2026-11-19): MASTER.md, docs/map/files-lib-6.md; re-ground the plan against them before editing
## Measurements
none: a fixture-repo test, no measured metric
## Lessons
- keep the path-to-action table as data in one module; first matching prefix wins, and an unknown plugin/ file restarts rather than leaving stale code running
## Files touched
- MASTER.md
- docs/map/files-lib-6.md
- plugin/lib/fmreach.py
- plugin/lib/sampo/reach.py
- plugin/tests/test_reach_needs.py
