---
id: T-4080
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_diff_gates.py, CHANGELOG.md, plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py]
depends_on: []
source: user
created: 2026-11-09T15:15:47Z
updated: 2026-11-09T16:25:50Z
base: 5db3025c361a0416a142edeb0f1cb5ceca33c92c
base_tree: 158353ff858e6f0b08279a83b2717a75c1b9f448
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-09T15:21:00Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_diff_gates.py, CHANGELOG.md, plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py]
verified: strong
lane_stop: merged 2026-11-09T16:19:14Z
lane_verified: f2656cdd4810882b835d889a622225492750d0d4
---
# FIX: a close refuses a new module's owed companions (fm alias, MASTER.md, docs/map shard) as out of scope, and task set scope='a b' stores one path: T-3273, T-3275, T-3276, T-3285 left for hand closes
## Raw request
> FIX: a close refuses a new module's owed companions (fm alias, MASTER.md, docs/map shard) as out of scope, and task set scope='a b' stores one path: T-3273, T-3275, T-3276, T-3285 left for hand closes
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a close whose scope names a module it added accepts edits to the companions sampo shape says it is owed (its fm alias, MASTER.md) and to docs/map shards with MASTER.md; task set scope='a.py b.py' stores two paths — verify with `python3 plugin/tests/run.py test_diff_gates`
- [x] a land retries a refused close once Sampo's own code changed since the refusal (T-3701 and T-3671 waited 6 h after T-4061/T-4062 fixed their causes on main) — verify with `python3 plugin/tests/run.py test_lane_land -k refused_close`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in test_diff_gates for both
2. [x] _scope_gaps drops owed companions of scoped new files; task set splits scope paths like --scope
3. [x] the land's refusal record keys on the running Sampo code's tree too
## Resume here
## Docs impact
none: the docstrings of _owed_companions, _list_value and _code_id
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_diff_gates -k companions -k scope_set_with_spaces` → ✗ exit 1 · Ran 2 tests in 0.9s (1 jobs, 16 at a time; slowest: DiffGates 0s; cpu 0.8 s) / FAILED (1 classes: test_diff_gates.DiffGates) [ran] [tree 2ed898cb5466] [world 3c28630d6b] (2026-11-09T15:22:07Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k refused_close` → ✗ exit 1 · Ran 2 tests in 1.2s (2 jobs, 16 at a time; slowest: Land 1s, CloseFields 0s; cpu 1.3 s) / FAILED (1 classes: test_lane_land.Land) [ran] [tree 2ed898cb5466] [world 3c28630d6b] (2026-11-09T15:22:09Z)
- (step 1) `python3 plugin/tests/run.py test_diff_gates -k companions -k scope_set_with_spaces` → exit 0 · Ran 2 tests in 0.9s (2 jobs, 16 at a time; slowest: DiffGates.test_a_new_modules_owed_companions_are_in_its_scope 0s, DiffGates.test_scope_set_with_spaces_names_each_path 0s; cpu 1.0 s) / OK [ran] [tree f457256d1ced] [world 3c28630d6b] (2026-11-09T15:24:41Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k refused_close` → exit 0 · Ran 2 tests in 1.3s (2 jobs, 16 at a time; slowest: Land 1s, CloseFields 0s; cpu 1.5 s) / OK [ran] [tree f457256d1ced] [world 3c28630d6b] (2026-11-09T15:24:43Z)
- (step 2) `python3 plugin/tests/run.py test_diff_gates test_lane_land` → exit 0 · Ran 33 tests in 165.2s (27 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 9s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 6s, Land.test_each_tra [ran] [tree f457256d1ced] [world 3c28630d6b] (2026-11-09T15:27:29Z)
- (ac 1) `python3 plugin/tests/run.py test_diff_gates test_lane_land` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 54 more green in the cache / OK [ran] [tree f457256d1ced] [world 3c28630d6b] (2026-11-09T15:27:32Z)
- (ac 2) `python3 plugin/tests/run.py test_diff_gates test_lane_land` → exit 0 · Ran 2 tests in 14.8s (2 jobs, 16 at a time; slowest: Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 6s, Restart.test_changed_modules_with_lanes_still_ready_rest [ran] [tree f457256d1ced] [world 3c28630d6b] (2026-11-09T15:27:48Z)
- `python3 plugin/tests/run.py test_diff_gates -k companions -k scope_set_with_spaces` → ✗ exit 1 · Ran 2 tests in 9.4s (1 jobs, 16 at a time; slowest: DiffGates 1s; cpu 3.8 s) / FAILED (1 classes: test_diff_gates.DiffGates) (start tree + this task's tests) [ran] [tree f457256d1ced] [world 3c28630d6b] (2026-11-09T15:28:00Z)
- `python3 plugin/tests/run.py test_diff_gates -k companions -k scope_set_with_spaces` → exit 0 · Ran 2 tests in 1.6s (2 jobs, 16 at a time; slowest: DiffGates.test_a_new_modules_owed_companions_are_in_its_scope 1s, DiffGates.test_scope_set_with_spaces_names_each_path 0s; cpu 1.5 s) / OK [ran] [tree f457256d1ced] [world 3c28630d6b] (2026-11-09T15:28:00Z)
- (ac 1) `python3 plugin/tests/run.py test_diff_gates` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 19 more green in the cache / OK [ran] [tree f457256d1ced] [world 3c28630d6b] (2026-11-09T15:28:04Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land -k refused_close` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:24:43Z [ran] [tree f457256d1ced] [world 3c28630d6b] (2026-11-09T15:28:04Z)
- (audit edge) `self: read the diff: _scope_gaps drops from 'outside' only files that sampo shape says a scoped file the task added (absent from its base) is owed, plus docs/map shards when MASTER.md is owed; task set passes scope through _scope_paths (shlex, quotes keep a space); train's refusal record gains the running code's tree id, and a record without one is retried once; test_diff_gates and test_lane_land are green` → a glob scope entry gets no companions (only literal paths); a scoped file that existed at the base owes nothing; no base or no history: nothing exempted, as before; outside git _code_id is '' and the record matches as before (a trailing space is allowed); an old record with no code id is retried once [tree f457256d1ced] (2026-11-09T15:28:04Z)
- (audit adversary) `self: read the diff: _scope_gaps drops from 'outside' only files that sampo shape says a scoped file the task added (absent from its base) is owed, plus docs/map shards when MASTER.md is owed; task set passes scope through _scope_paths (shlex, quotes keep a space); train's refusal record gains the running code's tree id, and a record without one is retried once; test_diff_gates and test_lane_land are green` → the exemption only narrows a refusal to files history shows every such add carries (3+ adds, half or more), never a file the task did not add a subject for; a crafted commit history could teach a companion, but writing history already needs the repo; the code id is git's own tree hash, not input [tree f457256d1ced] (2026-11-09T15:28:04Z)
- (audit self) `self: read the diff: _scope_gaps drops from 'outside' only files that sampo shape says a scoped file the task added (absent from its base) is owed, plus docs/map shards when MASTER.md is owed; task set passes scope through _scope_paths (shlex, quotes keep a space); train's refusal record gains the running code's tree id, and a record without one is retried once; test_diff_gates and test_lane_land are green` → no findings [tree f457256d1ced] (2026-11-09T15:28:04Z)
## Log
- 2026-11-09T15:15:47Z created
- 2026-11-09T15:20:12Z lane: ~/.claude/foreman.lanes/T-4080 on foreman/T-4080
- 2026-11-09T15:20:53Z set scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_diff_gates.py', 'CHANGELOG.md', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lane_land.py']
- 2026-11-09T15:21:00Z focused
- 2026-11-09T15:21:00Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-09T15:42:18Z done
- 2026-11-09T15:42:26Z committed 0a514d59d (1 file)
- 2026-11-09T16:19:14Z merged foreman/T-4080 in merge train
- 2026-11-09T16:19:16Z lane removed: ~/.claude/foreman.lanes/T-4080
- 2026-11-09T16:25:50Z verified: the full suite is green on d94739fbc, which contains f2656cdd4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-3275 [FEATURE M, active, 3 steps] Moon C-000723: sampo shape FILE drafts the companions a new file is owed (test, alias, MASTER line) learned from how past files were …
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- decision 2026-11-05: Recommendation: keep the notes as the cold read for these files; the fm*.py aliases point at plugin/lib/sampo, so a session reading them should open…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_cli.py, plugin/tests/test_lane_land.py, plugin/tests/test_lane_…
## Close fields
CHANGELOG: a close no longer refuses the companions a new module in its scope is owed (its fm alias, test and MASTER.md line as sampo shape learns them, with the docs/map shards), task set scope='a.py b.py' stores two paths as --scope does, and a land retries a refused close once Sampo's own code changed since the refusal (T-4080)
TITLE: new modules' companions are in scope; refusals retried after a fix on main (T-4080)
LESSON: a check that judges a change needs the same notion of what the change owes as the tool that drafts it (sampo shape and gatemap knew a new module owes its alias and map line; the scope check did not)
NUMBERS: 4 merged lanes (T-3273, T-3275, T-3276, T-3285) left for hand closes by companions; T-3701 and T-3671 held 6 h after their causes were fixed on main
DOCS: none: the docstrings of _owed_companions, _list_value and _code_id
## Measurements
4 merged lanes (T-3273, T-3275, T-3276, T-3285) left for hand closes by companions; T-3701 and T-3671 held 6 h after their causes were fixed on main
## Why not caught
the scope tests used hand-made files with no history, so no test had a module whose companions shape knows; the refusal-memory test changed only the brief and the tip
## Lessons
- a check that judges a change needs the same notion of what the change owes as the tool that drafts it (sampo shape and gatemap knew a new module owes its alias and map line; the scope check did not)
## Plan gaps
- failed first: step 1 red tests in test_diff_gates for both
- failed first: step 3 the land's refusal record keys on the running Sampo code's tree too
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- plugin/tests/test_diff_gates.py
- plugin/tests/test_lane_land.py
