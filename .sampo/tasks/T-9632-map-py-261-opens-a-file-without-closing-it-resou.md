---
id: T-9632
type: CLEAN
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/map.py]
depends_on: []
source: discovered
created: 2026-12-01T18:28:59Z
updated: 2026-12-01T23:20:05Z
asked: derived
builder_model: haiku
builder_local: jarvis
base: d3e0002913fac47d3a977dc29e3cb44d8f7311c2
base_tree: a99c5676c4185144f8e69f1618c00bdd5551cb46
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T22:00:06Z
plan0_scope: [plugin/lib/sampo/map.py]
recoveries: [run_unfinished@2026-12-01T22:03:21Z]
run_kept: ~/.claude/foreman.lanes/T-9632
pilot_for: tip:0136bfe9c3ba0f205936258f9a600a384b8ae67f
review_tree: 7da0d3972357
reviewed_tip: 0136bfe9c3ba0f205936258f9a600a384b8ae67f
ptier: small
ptier_why: claimed S
accepted_tip: 0136bfe9c3ba0f205936258f9a600a384b8ae67f
accepted_at: 1796165805.2
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:0136bfe9c3ba0f205936258f9a600a384b8ae67f
pilot_done_tip: 0136bfe9c3ba0f205936258f9a600a384b8ae67f
pilot_done_at: 2026-12-01T22:56:47Z
lane_stop: merged 2026-12-01T23:10:38Z
verified: strong
---
# map.py:261 opens a file without closing it (ResourceWarning under tests)
## Raw request
> map.py:261 opens a file without closing it (ResourceWarning under tests)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] no ResourceWarning from map.py — verify with `python3 -W error::ResourceWarning plugin/tests/run.py test_map`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Use a with block at map.py:261
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_map test_map_fragments test_map_duplicate_path` → exit 0 · Ran 7 tests in 24.1s (7 jobs, 14 at a time; slowest: Train.test_map_union_follow_up 5s, Train.test_map_and_code_conflict_is_left_out 3s, Train.test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so 2s; cpu 21.8 s; waited 8 s of 24 s wall for a slot (32%), 34 s summed over jobs; left free slots to others: a priority run 3 s of 24 s wall); 50 more green in the cache / OK [ran] [tree 70678451d6ab] [world c30dcdb9a4] (2026-12-01T22:02:58Z)
- (ac 1) `python3 -W error::ResourceWarning plugin/tests/run.py test_map` → exit 0 · Exception ignored while finalizing file <_io.FileIO name='/tmp/fmfork-738104-x9oghoz1/.runlock' mode='wb' closefd=True>: / ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-738104-x9oghoz1/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 7da0d3972357] [world c30dcdb9a4] (2026-12-01T22:04:39Z)
- (step 1) `python3 -W error::ResourceWarning plugin/tests/run.py test_map` → exit 0 · Exception ignored while finalizing file <_io.FileIO name='/tmp/fmfork-765830-t_zbn8fk/.runlock' mode='wb' closefd=True>: / ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-765830-t_zbn8fk/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 7da0d3972357] [world c30dcdb9a4] (2026-12-01T22:05:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7da0d3972357] (2026-12-01T22:56:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7da0d3972357] (2026-12-01T22:56:35Z)
- (ac 1) `python3 -W error::ResourceWarning plugin/tests/run.py test_map` → exit 0 · Exception ignored while finalizing file <_io.FileIO name='/tmp/fmfork-76575-8q8eqb2h/.runlock' mode='wb' closefd=True>: / ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-76575-8q8eqb2h/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 915defda0c63] [world c30dcdb9a4] (2026-12-01T23:11:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0136bfe9c3)` → as recorded before the merge, after lane tip 0136bfe9c3 [tree 915defda0c63] (2026-12-01T23:11:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0136bfe9c3)` → as recorded before the merge, after lane tip 0136bfe9c3 [tree 915defda0c63] (2026-12-01T23:11:11Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0136bfe9c3)` → as recorded before the merge, after lane tip 0136bfe9c3 [tree 915defda0c63] (2026-12-01T23:11:11Z)
## Log
- 2026-12-01T18:28:59Z created
- 2026-12-01T18:37:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9632.builder.md
- 2026-12-01T22:00:03Z lane: ~/.claude/foreman.lanes/T-9632 on foreman/T-9632
- 2026-12-01T22:00:06Z focused
- 2026-12-01T22:00:06Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T22:00:23Z focused
- 2026-12-01T22:05:02Z scope: same class at map.py:47 (json.load(open(package.json))) also closed with a with block; the runner's own .runlock warning (tests/helpers.py:41) is intentional and not map.py
- 2026-12-01T23:10:38Z merged foreman/T-9632 in merge train
- 2026-12-01T23:11:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T23:11:23Z done
- 2026-12-01T23:11:23Z land: close commit pending
- 2026-12-01T23:20:04Z committed 330b42a8f3 (1 file)
- 2026-12-01T23:20:04Z land: close committed
- 2026-12-01T23:20:05Z lane removed: ~/.claude/foreman.lanes/T-9632
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4852 [CLEAN S, done, 1 steps] callcards._apply (~line 805) and test_left_out.py:19 open files without closing them, so… — lesson: A bare open().read() in a hot loop st…
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- T-8293 [CLEAN M, done, 3 steps] Batch: CLEAN: docs/map keeps near-copies of on…; CLEAN: same-key module bullets in other…; CLEAN: audit prep diffs roun… — lesson: A lane…
- decision 2026-12-01: [check: python3 plugin/tests/run.py test_disk_pressure] [revisit: when plugin/lib/sampo/doctor.py changes @247ccb12fbfb] T-9302: the doctor disk lin…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_changelog.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_subprocess.py, plugin/tests/test_affected_symbols.py, …
## Files touched
- plugin/lib/sampo/map.py
