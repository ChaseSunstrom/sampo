---
id: T-8354
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/run.py, plugin/tests/test_run_memcap.py, plugin/tests/test_suite_hygiene.py, plugin/tests/test_affected_rules.py, plugin/tests/test_serve.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanepilot.py, plugin/tests/test_roles.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/cli.py, plugin/tests/test_affected_symbols.py, plugin/agents/fm-builder.md, plugin/lib/sampo/core.py]
depends_on: []
source: followup
created: 2026-11-29T23:26:34Z
updated: 2026-12-03T15:02:27Z
asked: derived
batch: [T-6937, T-6938, T-6941, T-6942, T-7280, T-7416, T-8078]
inferred_deps: [T-6869]
inferred_why: T-6869: named in its request
lane_branch: foreman/T-8354
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-03T04:59:21Z
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-03T04:59:30Z
plan0_scope: [plugin/tests/run.py, plugin/tests/test_run_memcap.py, plugin/tests/test_suite_hygiene.py, plugin/tests/test_affected_rules.py, plugin/tests/test_serve.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanepilot.py, plugin/tests/test_roles.py, plugin/tests/test_lanepilot_fix.py]
builder_model: haiku
---
# Batch: Catch it earlier (T-6927): no lint caug…; Catch it earlier (T-6926): no cap exist…; Catch it earlier (T-6894): T…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6937 and T-6938: an unbound global inside a try is flagged by UndefinedNames, and a runaway test worker dies under the memory cap alone — verify with `python3 plugin/tests/run.py test_suite_hygiene.UndefinedNames test_run_memcap`
- [ ] T-6941 and T-6942: a class beside a culprit is rerun on the same lane, and LazyPatterns and HotPathImports run on a lane that touches fmguard.py or hooks.py — verify with `python3 plugin/tests/run.py test_suite_hygiene test_affected_rules test_core.LazyPatterns test_bench_hooks.HotPathImports`
- [ ] T-7280 and T-7416: the runner starts a kept lane itself before its session, and a task closed in its lane before landing is still landed — verify with `python3 plugin/tests/run.py test_serve test_lanepilot`
## Non-goals
## Approach (options → choice → why)
1. use what exists: write each catch as a test in the module that owns its area (test_suite_hygiene, test_run_memcap, test_affected_rules, test_serve, test_lanepilot, test_roles) with the existing fixtures; fails if: an owning module has no fixture for the scenario, then build one in that module. 2. do less: one smoke test per member that passes only under the bug's exact conditions; likely outcome: each test misses the variants that shipped. 3. do more: one generic harness that replays every shipped regression; likely outcome: it outgrows this batch and needs a rewrite of the test runner. Choice 1 (80%): a test per catch in the owning module reproduces the shipped condition and stays cheap; the variants are named in each step.
## Risks and rollback
Tests that spawn a runaway allocation (T-6938) can exhaust the box; the cap test must use a small limit. A runner-level test under load (T-7280) is timing-sensitive; assert on the child's launch, not on wall time.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanepilot.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py; past FIXes T-6188, T-6239, T-6399, T-6409, T-6412.
## Execution prompt
## Steps
1. [x] T-6937 and T-6938 red-first: add the unbound-global-in-try case to plugin/tests/test_suite_hygiene.py UndefinedNames and a small-cap runaway case to plugin/tests/test_run_memcap.py; make them pass with the smallest change in plugin/tests/run.py.
2. [ ] T-6941 and T-6942 red-first: a rerun-neighbour case in plugin/tests/test_suite_hygiene.py and an affected-rules case in plugin/tests/test_affected_rules.py for fmguard.py and hooks.py.  <- CURRENT
3. [ ] T-7280 and T-7416 red-first: a lane-start case in plugin/tests/test_serve.py through the real pool path, and a close-before-land case in plugin/tests/test_lanepilot.py; fix plugin/lib/sampo/serve.py only if the case is red.
5. [ ] Run each new case by name per step; the full gates run once at close.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_suite_hygiene.UndefinedNames test_run_memcap 2>&1 | tail -25` → exit 0 · Ran 8 tests in 51.2s (1 jobs, 14 at a time; slowest: MemCap 11s; cpu 18.1 s); 2 more green in the cache / OK [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T05:01:44Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_suite_hygiene.UndefinedNames test_run_memcap 2>&1 | tail -25` → exit 0 · Ran 8 tests in 51.2s (1 jobs, 14 at a time; slowest: MemCap 11s; cpu 18.1 s); 2 more green in the cache / OK [ran] [tree 9381bab070d3] [world c30dcdb9a4] (2026-12-03T05:01:44Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_suite_hygiene.UndefinedNames test_run_memcap 2>&1 | tail -30` → exit 0 · Ran 11 tests in 38.8s (11 jobs, 14 at a time; slowest: UndefinedNames 30s, MemCap.test_a_loop_that_grows_without_end_is_stopped_by_the_cap_alone 4s, MemCap.test_0_turns_the_cap_off 3s; cpu 17.1 s) / OK [ran] [tree d373c25522ad] [world c30dcdb9a4] (2026-12-03T05:02:44Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_suite_hygiene.UndefinedNames test_run_memcap 2>&1 | tail -30` → exit 0 · Ran 11 tests in 38.8s (11 jobs, 14 at a time; slowest: UndefinedNames 30s, MemCap.test_a_loop_that_grows_without_end_is_stopped_by_the_cap_alone 4s, MemCap.test_0_turns_the_cap_off 3s; cpu 17.1 s) / OK [ran] [tree d373c25522ad] [world c30dcdb9a4] (2026-12-03T05:02:44Z)
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene.UndefinedNames test_run_memcap` → exit 0 · Ran 11 tests in 44.9s (11 jobs, 14 at a time; slowest: UndefinedNames 24s, MemCap.test_the_cap_and_the_oom_score_reach_the_class_and_its_children 3s, MemCap.test_0_turns_the_cap_off 3s; cpu 25.1 s) / OK [ran] [tree d373c25522ad] [world c30dcdb9a4] (2026-12-03T05:03:33Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_suite_hygiene test_affected_rules test_core.LazyPatterns test_bench_hooks.HotPathImports test_affected_symbols` → ✗ exit 1 · Ran 91 tests in 1039.9s (89 jobs, 14 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 36s, DeadFunctions 25s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 25s; cpu 142.3 s; waited 1007 s of 1040 s wall for a slot (97%), 10787 s summed over jobs; left free slots to others: a priority run 25 s of 1040 s wall) / FAILED (1 classes: test_suite_hygiene.ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child) [ran] [tree c0328455acff] [world c30dcdb9a4] (2026-12-03T06:16:06Z)
## Log
- 2026-11-29T23:26:34Z created
- 2026-12-01T03:44:53Z set scope=['plugin/tests/run.py', 'plugin/tests/test_run_memcap.py', 'plugin/tests/test_suite_hygiene.py', 'plugin/tests/test_affected_rules.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_roles.py']
- 2026-12-01T03:45:00Z set scope=['plugin/tests/run.py', 'plugin/tests/test_run_memcap.py', 'plugin/tests/test_suite_hygiene.py', 'plugin/tests/test_affected_rules.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_roles.py', 'plugin/tests/test_lanepilot_fix.py']
- 2026-12-03T04:59:21Z lane: ~/.claude/foreman.lanes/T-8354 on foreman/T-8354
- 2026-12-03T04:59:30Z focused
- 2026-12-03T04:59:30Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-03T05:00:06Z focused
- 2026-12-03T05:07:32Z set scope=['plugin/tests/run.py', 'plugin/tests/test_run_memcap.py', 'plugin/tests/test_suite_hygiene.py', 'plugin/tests/test_affected_rules.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_roles.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_affected_symbols.py']
- 2026-12-03T05:07:36Z widen scope: cli.py (HOOK_GUARDS: fmguard.py/hooks.py runs LazyPatterns and HotPathImports, T-6942) and test_affected_symbols.py (the once-broke class neighbour, T-6941; the hygiene file has no class-narrowing fixture)
- 2026-12-03T05:13:41Z set scope=['plugin/tests/run.py', 'plugin/tests/test_run_memcap.py', 'plugin/tests/test_suite_hygiene.py', 'plugin/tests/test_affected_rules.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_roles.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_affected_symbols.py', 'plugin/agents/fm-builder.md']
- 2026-12-03T05:13:45Z widen scope: plugin/agents/fm-builder.md, the builder's CHANGELOG contract line (T-8078: its test is red until the line states the user-facing effect)
- 2026-12-03T05:34:55Z set scope=['plugin/tests/run.py', 'plugin/tests/test_run_memcap.py', 'plugin/tests/test_suite_hygiene.py', 'plugin/tests/test_affected_rules.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_roles.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_affected_symbols.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/core.py']
- 2026-12-03T05:34:57Z scope: core.py SQUASH_LANDING compiled at import (core.py:2212) is the LazyPatterns red (test_core.LazyPatterns on trunk too); made lazy like its neighbours
- 2026-12-03T15:02:27Z lane removed: ~/.claude/foreman.lanes/T-8354 (branch foreman/T-8354 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6708 [FEATURE M, done, 5 steps] Batch: Catch it earlier: nothing watched the b…; Catch it earlier: no land test closed a…; Catch it earlier (T-3133): t… — lesson: A ca…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6710 [FEATURE M, blocked, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A…
- decision 2026-11-30: [costly] Keep lane trust for the test runner (a worktree directly in <repo>.lanes/ or <repo>/.claude/worktrees/ with a byte-identical run.py); close…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_check_progress.py, plugin/tests/test_serve.py, plugin/tests/test_train_cut_gate.py, plugin/tests/test_trai…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/serve.py, plugin/tests/run.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
