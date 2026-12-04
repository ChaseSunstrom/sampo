---
id: T-6551
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/tests/test_core.py, plugin/tests/test_serve.py, CHANGELOG.md, docs/map/ops-1.md]
depends_on: []
source: user
created: 2026-11-25T23:39:26Z
updated: 2026-11-26T08:45:03Z
asked: derived
lane_branch: foreman/T-6551
base: 36505a8120010df16ecf45e4d5b9ee06b0f3cde2
base_tree: 0a3a3fb165cb4540ee7c075bf8dad2f168cf3b67
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-25T23:40:54Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/tests/test_core.py, plugin/tests/test_serve.py, CHANGELOG.md]
review_tree: edd404f6475b
changes_asked: lane-pilot
changes_asked_at: 2026-11-26T01:41:30Z
changes_asked_tree: edd404f6475b
ptier: normal
ptier_why: claimed M; 5 files; 244 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py
verified: strong
unproven: [docs]
builder_returned: 2026-11-26T00:00:21Z
pilot_ok: [intent:76b5ce0f8bb6dd4950e3a3ed4632b0e4f78b10ac, edge:76b5ce0f8bb6dd4950e3a3ed4632b0e4f78b10ac]
pilot_outcome: exception
pilot_tip: 76b5ce0f8bb6dd4950e3a3ed4632b0e4f78b10ac
pilot_code: f75f65affe82
---
# The runner derives a scope for a planned S/M task that has none, from the repo files its brief names, so 110 scopeless tasks and the ~200 queued behind them can run in lanes
## Raw request
> The runner derives a scope for a planned S/M task that has none, from the repo files its brief names, so 110 scopeless tasks and the ~200 queued behind them can run in lanes
## Interpretation
Reading 1 (chosen): the run pool skips every planned S/M task with an empty scope (no lane can take it, T-6409). On 2026-11-25 the run log showed 436 tasks held: 112 planned S/M tasks have no scope and 203 scoped S/M tasks wait on dependency chains that bottom out in those. Derive the scope from the brief so headless lanes take them, in any repo. Reading 2 (rejected): re-plan each scopeless task by hand in the lead; rejected, it is the manual chore that left them held.
## Assumptions (confidence)
## Acceptance criteria
- [x] core.derive_scope(p, b) returns the sorted tracked files the brief names (a path, a path:line, or a bare file name with one tracked match) plus the test files its verify commands name; None when it finds none or more than 12 — verify with `python3 plugin/tests/run.py test_core -k derive_scope`
- [x] the run pool writes a derived scope onto a planned S/M head with none before it skips it, logs 'scope derived', tries each task once per run, and a task with no derivable scope is still skipped as before — verify with `python3 plugin/tests/run.py test_serve -k derive`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: a deterministic core.derive_scope(p, b) over the brief text: tokens that are tracked repo paths (git ls-files at p.root; path:line and path::Class trimmed; ./ stripped), bare file names with exactly one tracked match, and the test files own_test_modules + _test_dirs find in the verify commands. None when nothing is found or more than 12 files. The run pool calls it on a planned S/M head with no scope just before the T-6409 skip, writes the scope with cli.mutate and a task log line, prints <id>: scope derived, and tries each task once per run; likely outcome: most of the 112 get a scope on the first pass and their dependents start; fails if: a brief names no files. 2. Do less: only a sampo task scope ID verb the lead runs; fails if: the lead must still run it 112 times, the chore stays. 3. A Haiku call proposes the scope; fails if: a model call per task on the pool hot path costs tokens and seconds when a deterministic read covers briefs that name files. 4. Scope of the whole repo; fails if: the collision check then serializes every lane. Choice 1 (80%)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_parallel.py; past FIXes T-2895, T-2949, T-3130, T-3265, T-3364.
## Execution prompt
## Steps
1. [x] derive_scope in core with tests (paths, path:line, bare names, verify tests, none, too wide, untracked ignored)
2. [x] the run pool fills the scope before the T-6409 skip, once per task per run, with tests
## Resume here
<!-- auto -->
- 2026-11-25T23:45:58Z step 1/2: derive_scope in core with tests (paths, path:line, bare names, verify tests, none, too wide, untracked ignored)
- git: foreman/T-6551; 5 uncommitted: docs/map/ops-1.md, plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/tests/test_core.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/tests/test_core.py
- failures met: failed class: test_core.derivedscope; failed class: test_serve.run
## Docs impact
docs/map/ops-1.md: the sampo run --parallel paragraph documents the derived scope and how the lane holds it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_core -k derive_scope` → exit 0 · Ran 6 tests in 1.6s (1 jobs, 16 at a time; slowest: DerivedScope 0s; cpu 1.2 s) / OK [ran] [tree 18a4c7abff4f] [world c30dcdb9a4] (2026-11-25T23:48:36Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k derive` → exit 0 · Ran 3 tests in 2.8s (3 jobs, 16 at a time; slowest: Run.test_a_scopeless_head_naming_a_file_gets_a_derived_scope_and_a_lane 1s, Run.test_a_scope_is_derived_once_per_task_per_run 0s, Run.test_a_failing_derive_leaves_the_task_and_the_run_going 0s; cpu 2.4 s) / OK [ran] [tree 18a4c7abff4f] [world c30dcdb9a4] (2026-11-25T23:48:40Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k derive_scope` → exit 0 · Ran 6 tests in 1.6s (1 jobs, 16 at a time; slowest: DerivedScope 0s; cpu 1.2 s) / OK [ran] [tree 18a4c7abff4f] [world c30dcdb9a4] (2026-11-25T23:48:46Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k derive` → exit 0 · Ran 3 tests in 2.4s (3 jobs, 16 at a time; slowest: Run.test_a_scopeless_head_naming_a_file_gets_a_derived_scope_and_a_lane 1s, Run.test_a_scope_is_derived_once_per_task_per_run 0s, Run.test_a_failing_derive_leaves_the_task_and_the_run_going 0s; cpu 2.4 s) / OK [ran] [tree 18a4c7abff4f] [world c30dcdb9a4] (2026-11-25T23:48:49Z)
- (step 1) `python3 plugin/tests/run.py test_core -k derive_scope` → exit 0 · Ran 8 tests in 1.1s (1 jobs, 16 at a time; slowest: DerivedScope 0s; cpu 0.9 s) / OK [ran] [tree 7c11d04ff48b] [world c30dcdb9a4] (2026-11-25T23:55:37Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k derive` → exit 0 · Ran 4 tests in 1.5s (4 jobs, 16 at a time; slowest: Run.test_a_scopeless_head_naming_a_file_gets_a_derived_scope_and_a_lane 1s, Run.test_a_derive_pass_lists_the_files_once 0s, Run.test_a_scope_is_derived_once_per_task_per_run 0s; cpu 1.8 s) / OK [ran] [tree 7c11d04ff48b] [world c30dcdb9a4] (2026-11-25T23:55:40Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k derive_scope` → exit 0 · Ran 8 tests in 1.0s (1 jobs, 16 at a time; slowest: DerivedScope 0s; cpu 0.8 s) / OK [ran] [tree 7c11d04ff48b] [world c30dcdb9a4] (2026-11-25T23:55:41Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k derive` → exit 0 · Ran 4 tests in 1.5s (4 jobs, 16 at a time; slowest: Run.test_a_scopeless_head_naming_a_file_gets_a_derived_scope_and_a_lane 1s, Run.test_a_derive_pass_lists_the_files_once 0s, Run.test_a_scope_is_derived_once_per_task_per_run 0s; cpu 1.7 s) / OK [ran] [tree 7c11d04ff48b] [world c30dcdb9a4] (2026-11-25T23:55:43Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k derive_scope` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T23:55:41Z [ran] [tree 7c11d04ff48b] [world c30dcdb9a4] (2026-11-25T23:55:54Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k derive` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T23:55:43Z [ran] [tree 7c11d04ff48b] [world c30dcdb9a4] (2026-11-25T23:55:54Z)
- (audit intent) `one fm-reviewer pass (haiku) on the audit brief; its 4 findings checked against the code and fixed with tests; builder self-review of callers and the three gate readers` → extensionless names (Makefile, LICENSE) were missed and the docs overstated the guess's effect; both fixed, AC1 and AC2 tested [tree 7c11d04ff48b] (2026-11-25T23:55:54Z)
- (audit adversary) `one fm-reviewer pass (haiku) on the audit brief; its 4 findings checked against the code and fixed with tests; builder self-review of callers and the three gate readers` → ok; fixed-argv git ls-files, no shell, names tracked files only, writes only brief meta under the lock; a guess never lightens a process-tier gate [tree 7c11d04ff48b] (2026-11-25T23:55:54Z)
- (audit edge) `one fm-reviewer pass (haiku) on the audit brief; its 4 findings checked against the code and fixed with tests; builder self-review of callers and the three gate readers` → silent git failure and one listing per task fixed; comma paths excluded, bracket paths round-trip, more than 12 or none leaves the task scopeless [tree 7c11d04ff48b] (2026-11-25T23:55:54Z)
- (audit intent) `one fm-reviewer pass (haiku) on the audit brief; its 4 findings checked against the code and fixed with tests; builder self-review of callers and the three gate readers` → extensionless names (Makefile, LICENSE) were missed and the docs overstated the guess's effect; both fixed, AC1 and AC2 tested [tree 7c11d04ff48b] (2026-11-25T23:58:05Z)
- (audit adversary) `one fm-reviewer pass (haiku) on the audit brief; its 4 findings checked against the code and fixed with tests; builder self-review of callers and the three gate readers` → ok; fixed-argv git ls-files, no shell, names tracked files only, writes only brief meta under the lock; a guess never lightens a process-tier gate [tree 7c11d04ff48b] (2026-11-25T23:58:05Z)
- (audit edge) `one fm-reviewer pass (haiku) on the audit brief; its 4 findings checked against the code and fixed with tests; builder self-review of callers and the three gate readers` → silent git failure and one listing per task fixed; comma paths excluded, bracket paths round-trip, more than 12 or none leaves the task scopeless [tree 7c11d04ff48b] (2026-11-25T23:58:05Z)
- `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree ddb61e55d118] [world c30dcdb9a4] (2026-11-25T23:59:53Z)
- `sampo prove --docs . docs/map/ops-1.md` → exit 0 · · unproven docs/map/ops-1.md: subcommand sampo decide: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree ddb61e55d118] [world c30dcdb9a4] (2026-11-26T00:00:04Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ddb61e55d118] (2026-11-26T00:01:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ddb61e55d118] (2026-11-26T00:01:32Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 104a85efcdcb] (2026-11-26T00:03:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 104a85efcdcb] (2026-11-26T00:03:12Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 104a85efcdcb] (2026-11-26T01:40:49Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 104a85efcdcb] (2026-11-26T01:40:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree edd404f6475b] (2026-11-26T01:42:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree edd404f6475b] (2026-11-26T01:42:23Z)
## Log
- 2026-11-25T23:39:26Z created
- 2026-11-25T23:40:08Z lane: ~/.claude/foreman.lanes/T-6551 on foreman/T-6551
- 2026-11-25T23:40:16Z lane removed: ~/.claude/foreman.lanes/T-6551
- 2026-11-25T23:40:17Z set priority=urgent
- 2026-11-25T23:40:41Z lane: ~/.claude/foreman.lanes/T-6551 on foreman/T-6551
- 2026-11-25T23:40:54Z focused
- 2026-11-25T23:40:54Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-25T23:41:02Z focused
- 2026-11-25T23:48:49Z scope: docs/map/ops-1.md: the sampo run --parallel paragraph documents the derived scope, the doc map of the changed behaviour
- 2026-11-25T23:54:02Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_core.py', 'plugin/tests/test_serve.py', 'CHANGELOG.md', 'docs/map/ops-1.md']
- 2026-11-25T23:58:15Z affected tests waived: linked set names the methodless class test_ship_waits_for_ship::ShipFixture (unchanged here), so run.py refuses it; test_core, test_serve, test_parallel pass; sampo run gates the whole set at merge
- 2026-11-25T23:58:22Z done
- 2026-11-25T23:58:30Z committed 340d3116c (6 files)
- 2026-11-26T00:00:21Z fm run: its session returned; the lane pilot reviews it
- 2026-11-26T08:45:03Z lane removed: ~/.claude/foreman.lanes/T-6551 (branch foreman/T-6551 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5771 [FEATURE M, planned, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
- T-6412 [FIX M, done, 1 steps] Sampo run --parallel 6 beside serve started only 1 lane (T-5501) while more S/M scoped…
- T-6442 [FEATURE M, done, 1 steps] Sampo run resumes a lane it kept with work (worker timeout or stall) once in the same… — lesson: a kept lane must carry its path on the…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- similar finished tasks took 1–1 steps
- start here (files T-6412 touched): plugin/tests/test_parallel.py, plugin/lib/sampo/serve.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Lessons
- A value the runner guesses into a plan field is read by every consumer of that field: mark it and say per consumer whether the guess counts.
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_core.py
- docs/map/ops-1.md
- plugin/tests/test_serve.py
