---
id: T-7113
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T03:56:50Z
updated: 2026-11-27T04:02:12Z
asked: derived
base: 231040301a5fd6e1ce95175f0901b10742050a8b
base_tree: 746b533cba6a62046dc90cc6597905a6a54cc425
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-27T03:56:52Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# Bring the T-7051 and T-7060 shape fixes into T-7061 and clear its repo-shape red
## Raw request
> Bring the T-7051 and T-7060 shape fixes into T-7061 and clear its repo-shape red
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the repo-shape classes pass in the T-7061 lane — verify with `python3 plugin/tests/run.py test_docs test_rename_aliases test_run -k PluginFiles -k MasterShape -k RenameAliases -k EnvClassified`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] merge foreman/T-7051 and foreman/T-7060 into the T-7061 lane, fix any shape red left, run the four classes, commit
## Resume here
<!-- auto -->
- 2026-11-27T03:58:51Z step 1/1: merge foreman/T-7051 and foreman/T-7060 into the T-7061 lane, fix any shape red left, run the four classes, commit
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: ../foreman.lanes/T-7061/MASTER.md
## Docs impact
## Verification evidence
- (step 1) `bash -c 'cd ~/.claude/foreman.lanes/T-7061 && python3 plugin/tests/run.py test_docs test_rename_aliases test_run test_map test_map_room test_sentinel -k PluginFiles -k MasterShape -k RenameAliases -k EnvClassified -k Map -k MapRoom -k Service -k Remedy'` → exit 0 · Ran 65 tests in 14.4s (26 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, Map 3s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s; cpu 19.8 s) / OK [ran] [tree 746b533cba6a] [world c30dcdb9a4] (2026-11-27T04:01:36Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_rename_aliases test_run -k PluginFiles -k MasterShape -k RenameAliases -k EnvClassified` → exit 0 · Ran 23 tests in 15.1s (13 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_an_old_import_path_is_the_same_module_object 1s; cpu 15.4 s) / OK [ran] [tree 746b533cba6a] [world c30dcdb9a4] (2026-11-27T04:02:02Z)
- (audit edge) `self: merged foreman/T-7051 and foreman/T-7060 into the T-7061 lane, folded the duplicate fmsentinel bullet into one, moved its full entry to files-lib-8 and cut the MASTER line to 150 chars; PluginFiles, MasterShape, RenameAliases, EnvClassified, MapRoom, Service and Remedy pass in the lane; merge-tree against foreman/build is clean` → the shard gained the full line, MASTER only the index line; nothing lost [tree 746b533cba6a] (2026-11-27T04:02:02Z)
- (audit self) `self: merged foreman/T-7051 and foreman/T-7060 into the T-7061 lane, folded the duplicate fmsentinel bullet into one, moved its full entry to files-lib-8 and cut the MASTER line to 150 chars; PluginFiles, MasterShape, RenameAliases, EnvClassified, MapRoom, Service and Remedy pass in the lane; merge-tree against foreman/build is clean` → no findings [tree 746b533cba6a] (2026-11-27T04:02:02Z)
## Log
- 2026-11-27T03:56:50Z created
- 2026-11-27T03:56:52Z focused
- 2026-11-27T03:56:52Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-27T04:02:12Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5853 [PERFORMANCE M, done, 3 steps] Live train's repo-shape cull runs only the red classes on each subset tree, one full run on the kept build — lesson: A search that …
- T-5935 [PERFORMANCE M, done, 1 steps] Slim the live front gate: the hook timing bench runs only when a lane in the train changes a file the hooks load, and the repo-shap…
- T-5805 [FIX S, done, 1 steps] A live train is refused for repo-shape classes already red on trunk: _live_shape (T-5590) judges the merged tree alone, so one shape red on…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Regression test
none: a merge of two fixed branches into another task's lane plus one index-line cut; the four repo-shape classes and MapRoom are the check (65 tests OK in the lane)
