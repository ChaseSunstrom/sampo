---
id: T-9433
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/shape.py, plugin/tests/test_shape.py, plugin/tests/test_accept_shape.py]
depends_on: []
source: user
created: 2026-12-01T12:18:22Z
updated: 2026-12-01T12:24:00Z
asked: derived
lane_branch: worktree-agent-acb01892ac95b1878
base: f1bd0c590d83eb1ea9441f150a57b76c68a6326c
base_tree: 99b6044bc7ba5099c209e332ae58f84a9e425bad
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-01T12:18:27Z
plan0_scope: []
plan_verify: [python3 -m unittest plugin.tests.test_shape, python3 -m unittest plugin.tests.test_accept_shape]
builder_returned: 2026-12-01T12:21:21Z
returned_tip: 4f6baeb23fc9cfb0b56c531024d8b1e5bd270e00
---
# T-8341: old-path shim for sampo.liveline fails repo-shape RenameAliases
## Raw request
> T-8341: old-path shim for sampo.liveline fails repo-shape RenameAliases
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] RenameAliases passes — verify with `python3 plugin/tests/run.py test_rename_aliases -k RenameAliases`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] add plugin/lib/fmliveline.py shim
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_rename_aliases -k RenameAliases 2>&1 | tail -4` → exit 0 · Ran 10 tests in 16.5s (10 jobs, 14 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_sampo_prints_its_own_name_not_fm 1s; cpu 14.7 s; waited 15 s of 17 s wall for a slot (89%), 68 s summed over jobs; left free slots to others: a priority run 5 s of 17 s wall) / OK [ran] [tree 14d632548ca1] [world c30dcdb9a4] (2026-12-01T12:19:09Z)
- (step 1) `python3 plugin/tests/run.py test_rename_aliases -k RenameAliases 2>&1 | tail -4` → exit 0 · Ran 10 tests in 16.5s (10 jobs, 14 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_sampo_prints_its_own_name_not_fm 1s; cpu 14.7 s; waited 15 s of 17 s wall for a slot (89%), 68 s summed over jobs; left free slots to others: a priority run 5 s of 17 s wall) / OK [ran] [tree 14d632548ca1] [world c30dcdb9a4] (2026-12-01T12:19:09Z)
- (step 1) `python3 plugin/tests/run.py test_rename_aliases -k RenameAliases` → exit 0 · Ran 10 tests in 12.4s (10 jobs, 14 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 10s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_an_old_import_path_is_the_same_module_object 1s; cpu 13.3 s; left free slots to others: a priority run 1 s of 12 s wall) / OK [ran] [tree 14d632548ca1] [world c30dcdb9a4] (2026-12-01T12:19:26Z)
- `python3 plugin/tests/run.py test_rename_aliases -k RenameAliases` → ✗ exit 1 · Ran 10 tests in 21.5s (10 jobs, 14 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 14s, RenameAliases.test_an_old_import_path_is_the_same_module_object 1s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s; cpu 21.3 s; waited 9 s of 22 s wall for a slot (44%), 24 s summed over jobs) / FAILED (1 classes: test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one) (start tree + this task's tests) [ran] [tree 14d632548ca1] [world c30dcdb9a4] (2026-12-01T12:20:10Z)
- `python3 plugin/tests/run.py test_rename_aliases -k RenameAliases` → exit 0 · Ran 10 tests in 17.1s (10 jobs, 14 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 15s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_sampo_prints_its_own_name_not_fm 1s; cpu 16.6 s; waited 9 s of 17 s wall for a slot (50%), 30 s summed over jobs) / OK [ran] [tree 14d632548ca1] [world c30dcdb9a4] (2026-12-01T12:20:10Z)
## Log
- 2026-12-01T12:18:22Z created
- 2026-12-01T12:18:27Z focused
- 2026-12-01T12:18:27Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-01T12:18:33Z planning pass: scope plugin/lib/sampo/shape.py, plugin/tests/test_shape.py, plugin/tests/test_accept_shape.py
- 2026-12-01T12:18:36Z focused
- 2026-12-01T12:23:33Z dropped: the fixer's vehicle for T-8341's park fix: its one commit 4f6baeb23f is now T-8341's lane tip, accepted and queued in the running land; nothing of its own left to land
- 2026-12-01T12:24:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-acb01892ac95b1878 (branch worktree-agent-acb01892ac95b1878 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3330 [FEATURE M, done, 2 steps] Fleet: starting a task takes its claim; hooks refuse edits once the claim is lost, naming the holder's machine — lesson: A new sampo mo…
- T-5796 [FIX S, active, 1 steps] Trunk shape reds after the night trains: alias shims (fmpulse, fmtargets, fmdeadfeatures, fmpilotsig), unclassified env names (LANE_PILOT…
- playbook Deprecation: announce, shim, remove (fm playbooks show clean/deprecation)
- decision 2026-11-27: fmshadow kept as an old-path shim plus its MASTER bullet
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
