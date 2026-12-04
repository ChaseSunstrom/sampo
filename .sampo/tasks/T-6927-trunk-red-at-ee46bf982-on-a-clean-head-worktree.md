---
id: T-6927
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-26T16:35:31Z
updated: 2026-11-26T18:31:48Z
asked: derived
base: f3ab7b6451dc434219a58048a4de420887d51cd5
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
---
# Trunk red at ee46bf982 on a clean HEAD worktree: 12 classes fail — test_train…
## Raw request
> FIX: trunk red at ee46bf982 on a clean HEAD worktree: 12 classes fail — test_train BehindAffected (shape 'full' where 'part' is expected: the affected selection falls back to the whole suite), BehindKnownRed (same), StandingShip (find_ship_verb takes 'and can you make sure to keep pushing to main?'; ship_auto on with a verbatim quote gives ''), test_train_worktree_gone SideTrees.test_the_gate_names_only_the_affected_modules_and_the_rule_tests (affected list ['']). Repro: python3 plugin/tests/run.py test_train test_train_worktree_gone -k BehindAffected -k BehindKnownRed -k StandingShip -k SideTrees
## Interpretation
Reading 1 (chosen): the 12 trunk-red classes share one cause, a NameError in cli._symbol_names that sends every affected() selection to the full suite, plus stale StandingShip tests and a killsafe regression. Reading 2 (ruled out): each class is its own bug; the diagnosis run showed one NameError behind BehindAffected, BehindKnownRed and SideTrees.
## Assumptions (confidence)
## Acceptance criteria
- [x] The behind verify and the train gate select the affected classes again (cli._symbol_names binds smap): BehindAffected, BehindKnownRed, SideTrees green — verify with `python3 plugin/tests/run.py test_train test_train_worktree_gone -k BehindAffected -k BehindKnownRed -k SideTrees`
- [x] An unbound global name in plugin/lib fails the suite (scope-aware symtable lint) — verify with `python3 plugin/tests/run.py test_suite_hygiene`
- [x] StandingShip green (find_ship_verb and ship_auto keep the user's verbatim words) — verify with `python3 plugin/tests/run.py test_train -k StandingShip`
- [x] Lane removal, tidy and the SessionStart sweep end leftover processes and orphan helpers again (killsafe kill_other/killpg_other on the checked record, T-6095 regression); the other trunk-red classes green — verify with `python3 plugin/tests/run.py test_leftover_procs test_reaper test_parallel test_pm_reopen test_lanepilot_fix test_map_room test_ecosystem`
## Non-goals
## Approach (options → choice → why)
Options: (1) import sampo.map inside _symbol_names, fails if: another unbound global hides elsewhere; (2) a module-level import, fails if: it brings back the import cycle the lazy import avoided; (3) (1) plus a scope-aware symtable lint over plugin/lib that fails on any unbound global, fails if: the lint misses names bound by exec or globals(). Choice: (3), the lint makes the class impossible, not one instance fixed.
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
none: internal fix, no user-facing behaviour or verb changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train test_train_worktree_gone -k BehindAffected -k BehindKnownRed -k SideTrees` → exit 0 · Ran 44 tests in 5.7s (40 jobs, 16 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 3s, SideTrees.test_two_ambiguous_culprits_go_from_one_red_run 3s, SideTrees.test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run 3s; cpu 47.6 s) / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:28:42Z)
- (ac 2) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.5 s); 12 more green in the cache / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:28:44Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k StandingShip` → exit 0 · Ran 21 tests in 2.1s (1 jobs, 16 at a time; slowest: StandingShip 1s; cpu 1.8 s) / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:28:47Z)
- (ac 4) `python3 plugin/tests/run.py test_leftover_procs test_reaper test_parallel test_pm_reopen test_lanepilot_fix test_map_room test_ecosystem` → exit 0 · Ran 216 tests in 36.0s (121 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 15s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 9s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 9s; cpu 195.4 s; waited 17 s of 36 s wall for a slot (46%), 34 s summed over jobs); 147 more green in the cache / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:29:24Z)
- `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 0 tests in 4.9s (0 jobs, 16 at a time; slowest: ; cpu 4.3 s); 12 more green in the cache / OK (start tree + this task's tests) [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:31:36Z)
- `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 2 tests in 8.9s (2 jobs, 16 at a time; slowest: UndefinedNames 4s, DeadFunctions 3s; cpu 11.7 s); 10 more green in the cache / OK [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:31:36Z)
- (ac 1) `python3 plugin/tests/run.py test_train test_train_worktree_gone -k BehindAffected -k BehindKnownRed -k SideTrees` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T18:28:42Z [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:31:46Z)
- (ac 2) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T18:31:36Z [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:31:46Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k StandingShip` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T18:28:47Z [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:31:46Z)
- (ac 4) `python3 plugin/tests/run.py test_leftover_procs test_reaper test_parallel test_pm_reopen test_lanepilot_fix test_map_room test_ecosystem` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T18:29:24Z [ran] [tree 60ed007c901e] [world c30dcdb9a4] (2026-11-26T18:31:46Z)
- (audit intent) `self: fixed in f3ab7b645 (T-6896's close): _symbol_names imports sampo.map locally, test_suite_hygiene's symtable lint fails on any unbound global in plugin/lib, StandingShip tests follow T-6359, lanes.end_procs/ideas.sweep_orphans use killsafe. All 4 criteria re-run green on that tree (44, 12 cached, 21, 216 tests)` → the gates select affected classes again (behind verify and train gate), which was the cost leak: every gate ran the whole suite since 2026-11-25 21:58 [tree 60ed007c901e] (2026-11-26T18:31:46Z)
- (audit edge) `self: fixed in f3ab7b645 (T-6896's close): _symbol_names imports sampo.map locally, test_suite_hygiene's symtable lint fails on any unbound global in plugin/lib, StandingShip tests follow T-6359, lanes.end_procs/ideas.sweep_orphans use killsafe. All 4 criteria re-run green on that tree (44, 12 cached, 21, 216 tests)` → the lint walks nested scopes and comprehensions via symtable, so a local import in a function binds only there [tree 60ed007c901e] (2026-11-26T18:31:46Z)
- (audit adversary) `self: fixed in f3ab7b645 (T-6896's close): _symbol_names imports sampo.map locally, test_suite_hygiene's symtable lint fails on any unbound global in plugin/lib, StandingShip tests follow T-6359, lanes.end_procs/ideas.sweep_orphans use killsafe. All 4 criteria re-run green on that tree (44, 12 cached, 21, 216 tests)` → killsafe refuses the caller's own pgid and ancestors, so a sweep cannot end the lead [tree 60ed007c901e] (2026-11-26T18:31:46Z)
## Log
- 2026-11-26T16:35:31Z created
- 2026-11-26T16:46:57Z diagnosis: cli._symbol_names (a101c9fa8, T-6869) calls smap.changed_symbols but smap is only a local import inside affected(): NameError on every affected() call with dependent= (train gate, behind verify). Both fall back to the whole suite since 2026-11-25 21:58: BehindAffected/BehindKnownRed (full for part) and SideTrees (gate args '' = whole suite). Fix: import sampo.map inside _symbol_names. StandingShip: tests stale vs T-6359 (8884e709c), polite ask counts.
- 2026-11-26T17:18:30Z set tier=M
- 2026-11-26T18:28:42Z start point recorded late (no focus had kept one): its diff starts at f3ab7b6
- 2026-11-26T18:31:48Z done
## Follow-ups captured
## Regression test
none at this task's start tree: the fix and its guard (test_suite_hygiene UndefinedNames, a symtable lint over plugin/lib) landed in f3ab7b645 before this task was focused, so prove's start tree is already green; that lint is the regression test for the whole class
## Why not caught
no lint caught an unbound global: the NameError sat inside a try that fell back to the full suite, so every gate stayed green and only slower; UndefinedNames now fails on it
## Lessons
- A lazy import inside one function does not bind the name for its sibling functions: a symtable lint over the package catches every unbound global before a gate silently falls back to the full suite
