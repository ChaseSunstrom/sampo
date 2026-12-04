---
id: T-3273
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/modmutate.py, plugin/tests/test_modmutate.py, plugin/lib/sampo/replay.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/sampo/mutate.py, plugin/lib/fmmodmutate.py, MASTER.md, docs/map/files-lib-3.md, docs/map/ops-2.md]
depends_on: []
source: user
created: 2026-11-06T02:27:42Z
updated: 2026-11-09T15:29:03Z
builder_model: haiku
base: 765a22b77b22af18a892211fd3de9d0406e32331
base_tree: 071ce7ade6d7c67455589e1ccf1849a17065d3fa
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T02:28:30Z
plan0_scope: [plugin/lib/sampo/modmutate.py, plugin/tests/test_modmutate.py, plugin/lib/sampo/replay.py, plugin/lib/sampo/cli.py, CHANGELOG.md]
builder_returned: 2026-11-06T03:59:42Z
lane_stop: merged 2026-11-08T05:08:32Z
lane_verified: 1c74379ca66e8f0ce23ec99efc855d26cbffbf6a
verified: strong
unproven: [docs]
---
# Moon C-001202 (partial): mutation-test any Sampo module: bench guard --mutate --module X --flip --func F flips comparisons/constants in any function, runs only the tests importing X at idle priority, lists survivors
## Raw request
> Moon C-001202 (partial): mutation-test any Sampo module: bench guard --mutate --module X --flip --func F flips comparisons/constants in any function, runs only the tests importing X at idle priority, lists survivors
## Interpretation
Reading 1 (chosen): the moon's 'file's own tests evolve so it never goes lazy' becomes a survivor report for a Sampo module: mutate one comparison or constant at a time, run only that module's tests, list the lines no test notices. Reading 2 (ruled out): auto-generating new tests that evolve over time, because it needs a model loop and the survivor list is the part that makes a change safer now. Partial: sampo/mutate.py:run and 'bench guard --mutate' (replay.py:255) already mutate, but only fmguard rule sites and flips only inside check* functions (mutate.py:89), with the guard's tests.
## Assumptions (confidence)
## Acceptance criteria
- [x] modmutate.mutants(src, func=None) returns ast-made compare/constant/boolop flips for every function (not only check*), each parseable and distinct from the source — verify with `python3 plugin/tests/run.py test_modmutate`
- [x] modmutate.tests_for(module) returns the test files that import that module, and run() reports a planted untested comparison as a survivor and a tested one as killed in a tmp fixture — verify with `python3 plugin/tests/run.py test_modmutate`
- [x] sampo bench guard --mutate --module <non-guard file> --flip --func NAME uses them (default tests = tests_for, niced, capped by --max/--timeout) and exits 1 on survivors — verify with `python3 plugin/tests/run.py test_modmutate`
## Non-goals
## Approach (options → choice → why)
1. New module modmutate.py (mutants for any function via ast, tests_for by import scan) reusing mutate._sh and sample, wired into the existing bench guard --mutate --module path. Likely outcome: small diff, survivors for any module, one more flag.
2. Generalise mutate.flips with a function-name regex argument. Likely outcome: fewer files but edits a module the guard work depends on, and its text-replace flips can hit strings.
3. A new top-level sampo verb. fails if: cli.py is a hot file and parallel lanes collide on registration.
4. Do less: only pass --tests by hand to the existing command. Likely outcome: still no flips outside check*, and the user must know which tests apply.

Choice 1 (85%): ast-based mutants are exact and new code lives in a new file; registration reuses the existing command. Captured: none.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py; past FIXes T-1303, T-1468, T-1473, T-1485, T-1521.
## Execution prompt
## Steps
1. [x] Failing tests first: fixture module with one tested and one untested comparison; mutants/tests_for/run assertions
2. [x] Write plugin/lib/sampo/modmutate.py (ast NodeTransformer-free: ast.walk compare op swaps, int/bool constant flips, and/or swap; reuse mutate._sh, sample)
3. [x] Wire into replay.cmd_mutate when --module is not fmguard and --flip; add --func arg in cli.py; nice the test command
4. [x] CHANGELOG line; run test_modmutate and test_replay
## Resume here
<!-- auto -->
- 2026-11-06T02:43:40Z step 1/4: Failing tests first: fixture module with one tested and one untested comparison; mutants/tests_for/run assertions
- git: worktree-agent-a69ac4d481749d9c2; 9 uncommitted: MASTER.md, docs/map/files-lib-3.md, docs/map/ops-2.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/mutate.py, plugin/lib/sampo/replay.py, plugin/lib/fmmodmutate.py, plugin/lib/sampo/modmutate.py, plugin/tests/test_modmutate.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/fmmodmutate.py, MASTER.md, docs/map/files-lib-3.md, docs/map/ops-2.md, plugin/lib/sampo/modmutate.py, plugin/lib/sampo/replay.py, plugin/tests/test_modmutate.py
## Docs impact
MASTER.md, docs/map/files-lib-3.md, docs/map/ops-2.md
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_modmutate` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 0.4s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 59fd94c000df] [world 2f1906870a] (2026-11-06T02:31:26Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_modmutate -k Flips -k Importers` → exit 0 · Ran 7 tests in 4.1s (2 jobs, 16 at a time; slowest: Importers 3s, Flips 0s) / OK [ran] [tree ef867eaa5b5f] [world 2f1906870a] (2026-11-06T02:33:52Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_modmutate test_replay` → exit 0 · Ran 21 tests in 27.1s (17 jobs, 16 at a time; slowest: Replay.test_replay_reports_changed_verdicts_until_accepted 16s, Importers.test_run_reports_an_untested_comparison_as_a_survivor_and_a_tested_one_ [ran] [tree 7ad6dd3364df] [world 2f1906870a] (2026-11-06T02:35:43Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_modmutate test_replay` → exit 0 · Ran 22 tests in 30.2s (18 jobs, 16 at a time; slowest: Importers.test_run_reports_an_untested_comparison_as_a_survivor_and_a_tested_one_as_killed 18s, Bench.test_flip_module_runs_the_importing_tests_a [ran] [tree dc7c23cfbe4a] [world 2f1906870a] (2026-11-06T02:39:11Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_design_works test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_modmutate test_moons_scale test_parallel test_proof test_rename_scan test_replay test_scaffold test_self_aware test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2201 tests in 3667.9s (718 jobs, 16 at a time; slowest: GoalReview 485s, LouhiModels 485s, TaskLifecycle 484s) / FAILED (43 classes: test_cli.TaskLifecycle, test_proof.Proof, test_design_works.Sta [ran] [tree dc7c23cfbe4a] [world 2f1906870a] (2026-11-06T03:40:37Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_modmutate` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 16 at a time; slowest: ; cpu 2.1 s); 12 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:57:44Z)
- (audit intent) `read modmutate.py, replay._cmd_flip_module, mutate.run_each refactor, cli --func arg and test_modmutate: flips for every function or one by name, tests_for importers, niced run, exit 1 on survivors all match the three criteria` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:00Z)
- (audit edge) `typo in --func raises ValueError rather than passing with no mutant; a module outside lib/ is refused; no importing test gives a UsageError naming --tests; undecodable files in tests_for skipped; a failing baseline raises; a hung mutant counts killed; real tree never written (mutants run in a temp copy)` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:01Z)
- (ac 1) `python3 plugin/tests/run.py test_modmutate` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 12 more green in the cache / OK [ran] [tree 42a36aa8e31a] [world 3c28630d6b] (2026-11-09T15:24:33Z)
- (ac 2) `python3 plugin/tests/run.py test_modmutate` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 12 more green in the cache / OK [ran] [tree 42a36aa8e31a] [world 3c28630d6b] (2026-11-09T15:24:33Z)
- (ac 3) `python3 plugin/tests/run.py test_modmutate` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 12 more green in the cache / OK [ran] [tree 42a36aa8e31a] [world 3c28630d6b] (2026-11-09T15:24:33Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 42a36aa8e31a] [world 3c28630d6b] (2026-11-09T15:24:33Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cebc8eb8f)` → as recorded before the merge, after lane tip cebc8eb8f [tree 42a36aa8e31a] (2026-11-09T15:24:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cebc8eb8f)` → as recorded before the merge, after lane tip cebc8eb8f [tree 42a36aa8e31a] (2026-11-09T15:24:33Z)
## Log
- 2026-11-06T02:27:42Z created
- 2026-11-06T02:27:48Z set scope=['plugin/lib/sampo/modmutate.py', 'plugin/tests/test_modmutate.py', 'plugin/lib/sampo/replay.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md']
- 2026-11-06T02:27:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3273.builder.md
- 2026-11-06T02:28:30Z focused
- 2026-11-06T02:28:30Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T16:36:18Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py, failing test_rename_aliases.RenameAliases; blamed: bisection, 2 probe(s) of the whole red gate
    
    - ['fmmodmutate', 'fmobjections']
    + [] : not exactly the shim
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.027s
    
    FAILED (failures=1)
    
      failed class: test_rename_aliases.RenameAliases.test_an_old_import_path_is_the_same_module_object
      failed class: test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one
    
    Ran 7619 tests in 298.0s (3314 jobs, 16 at a time; slowest: Rendered 103s, LeanKindGateHookDelay 50s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s)
    
    FAILED (2 classes: test_rename_aliases.RenameAliases.test_an_old_import_path_is_the_same_module_object, test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one)
- 2026-11-08T05:08:32Z merged worktree-agent-a69ac4d481749d9c2 in merge train
- 2026-11-08T05:09:50Z verified: the full suite is green on 1c74379ca, which contains 1c74379ca
- 2026-11-08T17:58:01Z close-prep: Close fields, Docs impact, step 1 evidence, intent+edge audits
- 2026-11-08T20:19:35Z land: close refused: T-3273 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: .github/workflows/test.yml, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json, innerHTML, sha1(); record it in this close: --lens "adversary: <what you… @ 890ddb544bf1 cebc8eb8f
- 2026-11-09T02:56:22Z land: close refused: T-3273 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: .github/workflows/test.yml, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json, innerHTML, sha1(); record it in this close: --lens "adversary: <what you… @ 890ddb544bf1 cebc8eb8f
- 2026-11-09T09:08:53Z land: close refused: T-3273 not finished, nothing ran:; edited outside scope [plugin/lib/sampo/modmutate.py, plugin/tests/test_modmutate.py, plugin/lib/sampo/replay.py, plugin/lib/sampo/cli.py, CHANGELOG.md]: plugin/lib/sampo/mutate.py, plugin/lib/fmmodmutate.py, MASTER.md, docs/map/files-lib-3.md, docs/map/ops-2.md; widen it (sampo task set T-3273 scope=…) or say why after your last edit of docs/map/ops-2.md (sampo … @ 890ddb544bf1 cebc8eb8f
- 2026-11-09T09:36:57Z set scope=['plugin/lib/sampo/modmutate.py', 'plugin/tests/test_modmutate.py', 'plugin/lib/sampo/replay.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md', 'plugin/lib/sampo/mutate.py', 'plugin/lib/fmmodmutate.py', 'MASTER.md', 'docs/map/files-lib-3.md', 'docs/map/ops-2.md']
- 2026-11-09T09:36:57Z scope: a new module's companions: its fm-name alias shim, its MASTER.md index line and docs/map entries, and the shared mutate helper it reuses
- 2026-11-09T15:14:33Z set scope=['plugin/lib/sampo/modmutate.py', 'plugin/tests/test_modmutate.py', 'plugin/lib/sampo/replay.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md', 'plugin/lib/sampo/mutate.py', 'plugin/lib/fmmodmutate.py', 'MASTER.md', 'docs/map/files-lib-3.md', 'docs/map/ops-2.md']
- 2026-11-09T15:14:33Z scope: companions the new module is owed (its fm alias, its MASTER.md line, its docs/map page; sampo shape lists them), added with it; mutate.py: run_each extracted from run so modmutate reuses mutate's runner instead of a copy
- 2026-11-09T15:28:45Z done
- 2026-11-09T15:28:53Z committed 5db3025c3 (1 file)
- 2026-11-09T15:29:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a69ac4d481749d9c2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2748 [CLEAN M, done, 4 steps] Internals become Sampo (T-2742 step 4): plugin/lib/fmX.py moves to the package plugin/lib/sampo/ under the decided map, each old fmX.py s…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_replay.py, plugin/tests/test_verify_alias.py
## Close fields
CHANGELOG: sampo bench guard --mutate --module X --flip [--func F] now mutation-tests any Sampo module: it flips comparisons, booleans and constants, runs only the tests that import X at idle priority, and lists the survivors no test notices (T-3273).
TITLE: Mutation-test any Sampo module: bench guard --mutate --module X --flip (T-3273)
LESSON: A mutation harness built for one file (the guard) generalises by finding the tests that import the target, not by listing them.
DOCS: MASTER.md, docs/map/files-lib-3.md, docs/map/ops-2.md
## Lessons
- A mutation harness built for one file (the guard) generalises by finding the tests that import the target, not by listing them.
## Files touched
- plugin/tests/test_modmutate.py
- plugin/lib/sampo/modmutate.py
- plugin/lib/sampo/mutate.py
- plugin/lib/sampo/replay.py
- plugin/lib/sampo/cli.py
- plugin/lib/fmmodmutate.py
- MASTER.md
- docs/map/files-lib-3.md
- docs/map/ops-2.md
