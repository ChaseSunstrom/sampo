---
id: T-4155
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T05:01:49Z
updated: 2026-11-16T08:37:51Z
batch: [T-4140, T-4148, T-4149, T-4150]
builder_model: haiku
base: b8afc9c45938c020b8343370e54f8e72f6742a50
base_tree: d5aa0cdc81f53df7002e1e3171d54a753aafcd1c
predict_minutes: 76
predict_attempts: 1
plan0_at: 2026-11-15T21:13:07Z
plan0_scope: []
builder_returned: 2026-11-16T00:28:47Z
lane_stop: merged 2026-11-16T01:23:34Z
verified: strong
unproven: [docs, meaning]
lane_verified: ad45309d4c0d3fd410ddca48f31a368224a77ad2
---
# FIX: sampo check and the docs gates misfire in other projects: an unrelated project gate on every check, deleted tests …
## Raw request
> T-4140: PERF: sampo check ran a project-level gate unrelated to the change on every check (make console-live: 59 runs, ~94 s each, 25 red); skip or cache a gate no changed file maps to CONTEXT: from mining the JARVIS session's logs 2026-11-10 (T-4134; data ~/.cache/claude-ops/jarvis-data); not yet checked against current code: prove it first
> T-4148: FIX: doc-drift and docs-impact false positives: a backticked file.py::test id read as a missing path; docs/verification.md 'doesn't exist' 11 times though it does CONTEXT: from mining the JARVIS session's logs 2026-11-10 (T-4134; data ~/.cache/claude-ops/jarvis-data); not yet checked against current code: prove it first
> T-4149: FIX: check --affected lists test files the diff deleted or renamed, so pytest exits 4 and the affected run can never pass CONTEXT: from mining the JARVIS session's logs 2026-11-10 (T-4134; data ~/.cache/claude-ops/jarvis-data); not yet checked against current code: prove it first
> T-4150: FIX: 'linked tests couldn't run here: a module is missing' ignores the project's .venv (12 refusals) CONTEXT: from mining the JARVIS session's logs 2026-11-10 (T-4134; data ~/.cache/claude-ops/jarvis-data); not yet checked against current code: prove it first
## Interpretation
Four misfires of sampo check and the docs gates seen in another project's session logs on 2026-11-10 (T-4140, T-4148, T-4149, T-4150), never checked against today's code. Wanted: prove each first on today's trunk with a small fixture project (a failing test named as in the criteria: gate_skip, test_id, deleted, venv); one that no longer reproduces is recorded as already fixed and its test kept as a pin. Then: (1) check --affected skips a project-level gate that no changed file maps to, printing the gate and the reason, and the close still runs it (the log showed one such gate run 59 times at about 94 s each, 25 red); (2) a backticked pytest id (file.py::test) and a doc path that exists are not reported as missing paths by doc-drift or docs-impact; (3) --affected never lists a test file the diff deleted and follows a renamed one to its new path; (4) linked tests run with the project's own interpreter when it has a .venv, so 'a module is missing' is not reported for a module that environment has. Reading two (ruled out): never run project gates in check; the close needs them. Reading three (ruled out): fix from the 2026-11-10 descriptions without proof; several are likely stale.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4140: PERF: sampo check ran a project-level gate unrelated to the change on every check (make… works — verify with `python3 plugin/tests/run.py test_check_paths -k gate_skip`
- [x] T-4148: FIX: doc-drift and docs-impact false positives: a backticked file.py::test id read as a… works — verify with `python3 plugin/tests/run.py test_docsdrift -k test_id`
- [x] T-4149: FIX: check --affected lists test files the diff deleted or renamed, so pytest exits 4… works — verify with `python3 plugin/tests/run.py test_affected_rules -k deleted`
- [x] T-4150: FIX: 'linked tests couldn't run here: a module is missing' ignores the project's .venv… works — verify with `python3 plugin/tests/run.py test_affected_rules -k venv`
- [x] --affected never names a deleted test and follows a rename — verify with `python3 plugin/tests/run.py test_affected_rules -k deleted`
- [x] linked tests run with the project's own interpreter — verify with `python3 plugin/tests/run.py test_affected_rules -k venv`
- [x] a pytest id or an existing doc is not a missing path — verify with `python3 plugin/tests/run.py test_docsdrift -k test_id`
- [x] a project gate no changed file maps to is skipped by --affected with its reason, and still runs at close — verify with `python3 plugin/tests/run.py test_check_paths -k gate_skip`
- [x] the check and docs suites stay green — verify with `python3 plugin/tests/run.py test_affected_rules test_affected_symbols test_check_paths test_docsdrift test_docs`
## Non-goals
No gate is skipped at close or at ship; no change to this repo's own gates; no new config format if an existing mapping can carry the paths.
## Approach (options → choice → why)
Option A: use what exists: the check path's gate list and the affected-rules mapping (plugin/tests/test_affected_rules.py, test_check_paths.py show the entry points), docsdrift's path reader, the interpreter choice that sampo prove and the test runner already make for a project with its own environment (grep for .venv in plugin/lib/sampo). Per item a failing test on a temp fixture project, then the smallest change. For the gate skip: a gate is skipped only when the project's own mapping says which paths it covers and none changed; a gate with no mapping keeps running (say so in the output) so nothing is silently unverified. Likely outcome: 80 to 160 lines across check, docsdrift and affected code plus tests; one or two already fixed. fails if: a project gate declares no paths (then offer the mapping in the output line and leave it running). Option B: cache a gate's result by tree id instead of skipping. Likely outcome: also saves the reruns. fails if: the gate reads things outside the tree. Option C: do less: only items 2 to 4. fails if: the 94 s gate keeps running on every check. Choice A (80%); B's tree-id reuse is used where check already has it.
## Risks and rollback
Risk: a skipped gate hides a break until close (the close and the train still run every gate; the skip line names the gate each time). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, docs/map/ops-1.md, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py.
## Execution prompt
## Steps
1. [x] T-4140: PERF: sampo check ran a project-level gate unrelated to the change on every check (make…
2. [x] T-4148: FIX: doc-drift and docs-impact false positives: a backticked file.py::test id read as a…
3. [x] T-4149: FIX: check --affected lists test files the diff deleted or renamed, so pytest exits 4…
4. [x] T-4150: FIX: 'linked tests couldn't run here: a module is missing' ignores the project's .venv…
5. [x] red tests per member in temp projects (test_affected_rules, test_check_paths, test_docsdrift)
6. [x] T-4149 deleted/renamed tests; T-4150 the project's interpreter
7. [x] T-4148 ::test ids and root-relative doc paths
8. [x] T-4140 gate path mapping, skip with a reason, tree-keyed reuse; suites green
9. [x] prove the four on trunk with fixture projects (failing tests or pins); fix each red one; check, docsdrift and affected modules green; seconds saved by the gate skip on the fixture
## Resume here
<!-- auto -->
- 2026-11-16T00:25:22Z steps 9/9 done
- git: worktree-agent-a2254eefdf9e85209; 0 uncommitted
## Docs impact
docs/map/ops-1.md
## Verification evidence
- (ac 3) `python3 plugin/tests/run.py test_affected_rules -k deleted` → ✗ exit 1 · Ran 5 tests in 10.4s (1 jobs, 8 at a time; slowest: AffectedDeletedTests 2s; cpu 4.8 s) / FAILED (1 classes: test_affected_rules.AffectedDeletedTests) [ran] [tree acda65ccc996] [world c30dcdb9a4] (2026-11-15T21:19:15Z)
- (ac 5) `python3 plugin/tests/run.py test_affected_rules -k deleted` → ✗ exit 1 · Ran 5 tests in 10.4s (1 jobs, 8 at a time; slowest: AffectedDeletedTests 2s; cpu 4.8 s) / FAILED (1 classes: test_affected_rules.AffectedDeletedTests) [ran] [tree acda65ccc996] [world c30dcdb9a4] (2026-11-15T21:19:15Z)
- (ac 4) `python3 plugin/tests/run.py test_affected_rules -k venv` → ✗ exit 1 · Ran 4 tests in 4.3s (1 jobs, 8 at a time; slowest: AffectedVenv 2s; cpu 1.9 s) / FAILED (1 classes: test_affected_rules.AffectedVenv) [ran] [tree acda65ccc996] [world c30dcdb9a4] (2026-11-15T21:19:22Z)
- (ac 6) `python3 plugin/tests/run.py test_affected_rules -k venv` → ✗ exit 1 · Ran 4 tests in 4.3s (1 jobs, 8 at a time; slowest: AffectedVenv 2s; cpu 1.9 s) / FAILED (1 classes: test_affected_rules.AffectedVenv) [ran] [tree acda65ccc996] [world c30dcdb9a4] (2026-11-15T21:19:22Z)
- (ac 3) `python3 plugin/tests/run.py test_affected_rules -k deleted` → exit 0 · Ran 5 tests in 4.6s (1 jobs, 8 at a time; slowest: AffectedDeletedTests 3s; cpu 2.5 s) / OK [ran] [tree 9d662bb24ae1] [world c30dcdb9a4] (2026-11-15T21:19:54Z)
- (ac 5) `python3 plugin/tests/run.py test_affected_rules -k deleted` → exit 0 · Ran 5 tests in 4.6s (1 jobs, 8 at a time; slowest: AffectedDeletedTests 3s; cpu 2.5 s) / OK [ran] [tree 9d662bb24ae1] [world c30dcdb9a4] (2026-11-15T21:19:54Z)
- (step 1) `python3 plugin/tests/run.py test_affected_rules -k deleted` → exit 0 · Ran 5 tests in 4.6s (1 jobs, 8 at a time; slowest: AffectedDeletedTests 3s; cpu 2.5 s) / OK [ran] [tree 9d662bb24ae1] [world c30dcdb9a4] (2026-11-15T21:19:54Z)
- (ac 4) `python3 plugin/tests/run.py test_affected_rules -k venv` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 8 at a time; slowest: AffectedVenv 1s; cpu 1.8 s) / OK [ran] [tree 9d662bb24ae1] [world c30dcdb9a4] (2026-11-15T21:19:56Z)
- (ac 6) `python3 plugin/tests/run.py test_affected_rules -k venv` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 8 at a time; slowest: AffectedVenv 1s; cpu 1.8 s) / OK [ran] [tree 9d662bb24ae1] [world c30dcdb9a4] (2026-11-15T21:19:56Z)
- (step 2) `python3 plugin/tests/run.py test_affected_rules -k venv` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 8 at a time; slowest: AffectedVenv 1s; cpu 1.8 s) / OK [ran] [tree 9d662bb24ae1] [world c30dcdb9a4] (2026-11-15T21:19:56Z)
- (ac 2) `python3 plugin/tests/run.py test_docsdrift -k test_id` → ✗ exit 1 · Ran 3 tests in 1.6s (1 jobs, 8 at a time; slowest: TaskDocsDrift 0s; cpu 0.8 s) / FAILED (1 classes: test_docsdrift.TaskDocsDrift) [ran] [tree 24b56aea32dc] [world c30dcdb9a4] (2026-11-15T21:20:47Z)
- (ac 7) `python3 plugin/tests/run.py test_docsdrift -k test_id` → ✗ exit 1 · Ran 3 tests in 1.6s (1 jobs, 8 at a time; slowest: TaskDocsDrift 0s; cpu 0.8 s) / FAILED (1 classes: test_docsdrift.TaskDocsDrift) [ran] [tree 24b56aea32dc] [world c30dcdb9a4] (2026-11-15T21:20:47Z)
- (ac 1) `python3 plugin/tests/run.py test_check_paths -k gate_skip 2>&1 | tail -30` → exit 0 · Ran 3 tests in 2.6s (1 jobs, 8 at a time; slowest: GateSkip 1s; cpu 2.0 s) / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:22:46Z)
- (ac 8) `python3 plugin/tests/run.py test_check_paths -k gate_skip 2>&1 | tail -30` → exit 0 · Ran 3 tests in 2.6s (1 jobs, 8 at a time; slowest: GateSkip 1s; cpu 2.0 s) / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:22:46Z)
- (step 3) `python3 plugin/tests/run.py test_check_paths -k gate_skip 2>&1 | tail -30` → exit 0 · Ran 3 tests in 2.6s (1 jobs, 8 at a time; slowest: GateSkip 1s; cpu 2.0 s) / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:22:46Z)
- (step 1) `python3 plugin/tests/run.py test_check_paths -k gate_skip` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 8 at a time; slowest: GateSkip 1s; cpu 1.8 s) / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:22:53Z)
- (step 2) `python3 plugin/tests/run.py test_docsdrift -k test_id` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 8 at a time; slowest: TaskDocsDrift 0s; cpu 0.9 s) / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:22:55Z)
- (step 3) `python3 plugin/tests/run.py test_affected_rules -k deleted` → exit 0 · Ran 5 tests in 2.6s (1 jobs, 8 at a time; slowest: AffectedDeletedTests 2s; cpu 2.1 s) / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:22:58Z)
- (step 4) `python3 plugin/tests/run.py test_affected_rules -k venv` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 8 at a time; slowest: AffectedVenv 1s; cpu 1.8 s) / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:23:01Z)
- (ac 9) `python3 plugin/tests/run.py test_affected_rules test_affected_symbols test_check_paths test_docsdrift test_docs` → exit 0 · Ran 141 tests in 32.2s (60 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, CheckSkip 8s, SelfDocsAffected 4s; cpu 51.1 s; waited 24 s of 32 s wall for a slot (76%), 137 s summed over jobs); 36 more green in the cache / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:23:36Z)
- (step 5) `python3 plugin/tests/run.py test_affected_rules test_affected_symbols test_check_paths test_docsdrift test_docs` → exit 0 · Ran 141 tests in 32.2s (60 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, CheckSkip 8s, SelfDocsAffected 4s; cpu 51.1 s; waited 24 s of 32 s wall for a slot (76%), 137 s summed over jobs); 36 more green in the cache / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:23:36Z)
- (step 5) `python3 plugin/tests/run.py test_affected_rules test_check_paths test_docsdrift -k gate_skip` → ✗ exit 1 · run.py: no test matches test_affected_rules, test_docsdrift with -k gate_skip [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:23:39Z)
- (step 8) `python3 plugin/tests/run.py test_affected_rules test_affected_symbols test_check_paths test_docsdrift test_docs` → exit 0 · Ran 54 tests in 14.8s (11 jobs, 8 at a time; slowest: DocsProof 2s, Site 2s, AffectedDeletedTests 2s; cpu 13.2 s; waited 8 s of 15 s wall for a slot (55%), 27 s summed over jobs); 123 more green in the cache / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:23:54Z)
- (step 5) `python3 plugin/tests/run.py test_affected_rules test_check_paths test_docsdrift` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 8 at a time; slowest: ; cpu 2.7 s); 46 more green in the cache / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:24:01Z)
- (step 6) `python3 plugin/tests/run.py test_affected_rules` → exit 0 · Ran 4 tests in 6.7s (1 jobs, 8 at a time; slowest: AffectedVenv 1s; cpu 5.5 s); 13 more green in the cache / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:24:09Z)
- (step 7) `python3 plugin/tests/run.py test_docsdrift test_docs` → exit 0 · Ran 55 tests in 12.7s (11 jobs, 8 at a time; slowest: DocsProof 3s, Site 2s, TaskLifecycle 1s; cpu 12.3 s; waited 5 s of 13 s wall for a slot (40%), 21 s summed over jobs); 63 more green in the cache / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:24:22Z)
- (step 9) `python3 plugin/tests/run.py test_check_paths -k gate_skip` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 8 at a time; slowest: GateSkip 1s; cpu 1.4 s) / OK [ran] [tree 207df65e0cb5] [world c30dcdb9a4] (2026-11-15T21:24:24Z)
- (ac 1) `python3 plugin/tests/run.py test_check_paths -k gate_skip` → exit 0 · Ran 6 tests in 4.9s (1 jobs, 8 at a time; slowest: GateSkip 3s; cpu 3.1 s) / OK [ran] [tree 4a49e8a84fb8] [world c30dcdb9a4] (2026-11-15T21:40:19Z)
- (ac 8) `python3 plugin/tests/run.py test_check_paths -k gate_skip` → exit 0 · Ran 6 tests in 4.9s (1 jobs, 8 at a time; slowest: GateSkip 3s; cpu 3.1 s) / OK [ran] [tree 4a49e8a84fb8] [world c30dcdb9a4] (2026-11-15T21:40:19Z)
- (step 9) `python3 plugin/tests/run.py test_check_paths -k gate_skip` → exit 0 · Ran 6 tests in 5.2s (1 jobs, 8 at a time; slowest: GateSkip 4s; cpu 3.0 s) / OK [ran] [tree 2608cf6ea158] [world c30dcdb9a4] (2026-11-15T21:43:00Z)
- (step 9) `python3 plugin/tests/run.py test_affected_rules -k venv -k deleted -k lock_counts -k sampo_trees` → exit 0 · Ran 14 tests in 6.8s (2 jobs, 8 at a time; slowest: AffectedDeletedTests 3s, AffectedVenv 3s; cpu 5.0 s) / OK [ran] [tree 2608cf6ea158] [world c30dcdb9a4] (2026-11-15T21:43:09Z)
- (step 9) `python3 plugin/tests/run.py test_docsdrift -k test_id` → exit 0 · Ran 6 tests in 1.9s (1 jobs, 8 at a time; slowest: TaskDocsDrift 0s; cpu 1.1 s) / OK [ran] [tree 2608cf6ea158] [world c30dcdb9a4] (2026-11-15T21:43:12Z)
- (step 10) `python3 plugin/tests/run.py test_affected_rules test_check_paths test_docsdrift test_docs` → exit 0 · Ran 132 tests in 318.5s (39 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, CheckSkip 8s, AffectedVenv 3s; cpu 44.0 s; waited 309 s of 319 s wall for a slot (97%), 1339 s summed over jobs); 29 more green in the cache; joined 1 (1 tests green in a run beside this one) / OK [ran] [tree 2608cf6ea158] [world c30dcdb9a4] (2026-11-15T21:45:51Z)
- (audit intent) `one reviewer pass (research T-4155-review) and two builder rounds` → four mined misfires proved on trunk first: two red and fixed (deleted tests in the affected list, the project's .venv), two partly fixed already and pinned; gate lines say what the full check will do [tree be8c846e66be] (2026-11-15T21:48:04Z)
- (audit adversary) `reviewer asked whether a break can go unverified or untrusted code newly runs` → a lane borrowing the main checkout's .venv puts its own root first on PYTHONPATH; a bare doc name must be a changed file on disk; left: a planted .venv python in a lane is a residual risk, as the tree's tests already run [tree be8c846e66be] (2026-11-15T21:48:04Z)
- (audit edge) `close, ship, train probe and ambient paths` → one helper at every call site with a close-path test; Windows Scripts unsupported; the src-layout test simulates the editable install [tree be8c846e66be] (2026-11-15T21:48:05Z)
- `python3 plugin/tests/run.py test_accept_check test_finish_refusal_round test_docsdrift` → ✗ exit 1 · Ran 24 tests in 15.8s (7 jobs, 8 at a time; slowest: FinishRefusal.test_the_close_notes_are_not_asked_again_for_each_finish 3s, FinishRefusal.test_a_second_round_gets_the_refusal_again_and_a_later_finish_can_close 3s, FinishRefusal.test_the_refusal_text_goes_to_the_worker_and_the_next_finish_closes 3s; cpu 19.9 s; waited 5 s of 16 s wall for a slot (34%), 15 s summed over jobs); 57 more green in the cache / FAILED (1 classes: test_docsdrift.TaskDocsDrift) (start tree + this task's tests) [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:26:48Z)
- `python3 plugin/tests/run.py test_accept_check test_finish_refusal_round test_docsdrift` → exit 0 · Ran 7 tests in 7.7s (2 jobs, 8 at a time; slowest: Result 1s, Running 1s; cpu 7.3 s); 74 more green in the cache / OK [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:26:48Z)
- (ac 1) `python3 plugin/tests/run.py test_check_paths -k gate_skip` → exit 0 · Ran 6 tests in 2.9s (1 jobs, 8 at a time; slowest: GateSkip 2s; cpu 2.5 s) / OK [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:28:30Z)
- (ac 2) `python3 plugin/tests/run.py test_docsdrift -k test_id` → exit 0 · Ran 6 tests in 1.2s (1 jobs, 8 at a time; slowest: TaskDocsDrift 0s; cpu 0.9 s) / OK [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:28:30Z)
- (ac 3) `python3 plugin/tests/run.py test_affected_rules -k deleted` → exit 0 · Ran 6 tests in 3.1s (1 jobs, 8 at a time; slowest: AffectedDeletedTests 2s; cpu 2.5 s) / OK [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:28:30Z)
- (ac 4) `python3 plugin/tests/run.py test_affected_rules -k venv` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 8 at a time; slowest: AffectedVenv 2s; cpu 2.7 s) / OK [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:28:30Z)
- (ac 5) `python3 plugin/tests/run.py test_affected_rules -k deleted` → exit 0 · Ran 6 tests in 3.1s (1 jobs, 8 at a time; slowest: AffectedDeletedTests 2s; cpu 2.5 s) / OK [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:28:30Z)
- (ac 6) `python3 plugin/tests/run.py test_affected_rules -k venv` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 8 at a time; slowest: AffectedVenv 2s; cpu 2.7 s) / OK [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:28:30Z)
- (ac 7) `python3 plugin/tests/run.py test_docsdrift -k test_id` → exit 0 · Ran 6 tests in 1.2s (1 jobs, 8 at a time; slowest: TaskDocsDrift 0s; cpu 0.9 s) / OK [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:28:30Z)
- (ac 8) `python3 plugin/tests/run.py test_check_paths -k gate_skip` → exit 0 · Ran 6 tests in 2.9s (1 jobs, 8 at a time; slowest: GateSkip 2s; cpu 2.5 s) / OK [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:28:30Z)
- (ac 9) `python3 plugin/tests/run.py test_affected_rules test_affected_symbols test_check_paths test_docsdrift test_docs` → exit 0 · Ran 76 tests in 77.2s (49 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, AffectedVenv 2s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 1s; cpu 29.5 s; waited 70 s of 77 s wall for a slot (91%), 370 s summed over jobs); 165 more green in the cache / OK [ran] [tree 04f011c03622] [world c30dcdb9a4] (2026-11-16T01:28:30Z)
- (audit intent) `self: one reviewer pass and the builder's round on it, then train 1115k's two reds (a never-created test file dropped from the affected command; a gone test id rewritten to its file), fixed and re-read; train 1115l's gate passed with it merged` → check --affected, the close, ship, the train probe and the ambient run use the project's own venv python; gate lines say what the full check will do; a bare doc name needs a changed file on disk; a deleted test file is named, not run [tree 04f011c03622] (2026-11-16T01:28:30Z)
- (audit adversary) `self: one reviewer pass and the builder's round on it, then train 1115k's two reds (a never-created test file dropped from the affected command; a gone test id rewritten to its file), fixed and re-read; train 1115l's gate passed with it merged` → a missing test file is left out only when git had it at the base, so a new or mistyped test stays in the command and fails loudly rather than being dropped silently [tree 04f011c03622] (2026-11-16T01:28:30Z)
- (audit edge) `self: one reviewer pass and the builder's round on it, then train 1115k's two reds (a never-created test file dropped from the affected command; a gone test id rewritten to its file), fixed and re-read; train 1115l's gate passed with it merged` → a test added in the lane, committed, then deleted there is neither at the base nor on disk: it stays in the command and fails; the ls-tree call is bounded at 30 s [tree 04f011c03622] (2026-11-16T01:28:30Z)
## Log
- 2026-11-11T05:01:49Z created
- 2026-11-15T21:01:32Z criterion 1 verify: `` → `python3 plugin/tests/run.py test_check_paths -k gate_skip`
- 2026-11-15T21:01:33Z criterion 2 verify: `` → `python3 plugin/tests/run.py test_docsdrift -k test_id`
- 2026-11-15T21:01:33Z criterion 3 verify: `` → `python3 plugin/tests/run.py test_affected_rules -k deleted`
- 2026-11-15T21:01:34Z criterion 4 verify: `` → `python3 plugin/tests/run.py test_affected_rules -k venv`
- 2026-11-15T21:01:37Z planned 2026-11-15; not launched: both builder lanes are busy (T-4743, T-4154); launch when one frees
- 2026-11-15T21:12:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4155.builder.md
- 2026-11-15T21:13:07Z focused
- 2026-11-15T21:13:07Z predicted from its closes: 76 min, 1 attempt(s)
- 2026-11-15T21:31:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T21:47:55Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T00:04:51Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 526 affected test module(s), failing test_accept_check.RepoShape, test_finish_refusal_round.TestIdPath; blamed: bisection, 1 probe(s) of only test_accept_check.RepoShape, test_finish_refusal_round.TestIdPath
        self.assertIn("test_zz_shape", cmd)
        ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 'test_zz_shape' not found in 'python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified'
    
    ----------------------------------------------------------------------
    Ran 5 tests in 1.112s
    
    FAILED (failures=1)
    
      failed class: test_finish_refusal_round.TestIdPath
      failed class: test_accept_check.RepoShape
    
    Ran 8766 tests in 1206.1s (4003 jobs, 8 at a time; slowest: Compare 112s, Worker 108s, KeptArmPairs 83s; cpu 5831.8 s; waited 1178 s of 1206 s wall for a slot (98%), 2423 s summed over jobs); 1852 more green in the cache
    
    FAILED (2 classes: test_finish_refusal_round.TestIdPath, test_accept_check.RepoShape)
- 2026-11-16T00:28:47Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T01:23:34Z merged worktree-agent-a2254eefdf9e85209 in merge train
- 2026-11-16T01:28:48Z done
- 2026-11-16T02:13:16Z verified: the full suite is green on 90d072117, which contains ad45309d4
- 2026-11-16T08:37:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2254eefdf9e85209
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4154 [FIX M, active, 10 steps] FIX: guard false positives from the JARVIS logs: data piped to python, words in text read as commands, visible variable…
- T-4141 [FIX S, done, 3 steps] FIX: failure signatures collapse to '0' (16 rows, 6 fixes.md entries keyed 0), so… — lesson: A normalizer that replaces every number needs …
- T-4152 [FIX M, deferred, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-11-02: Recommendation: M-02 is viable at the kill stage (3 of 3 spec-suite modules rebuilt blind passed every test) and moves to its slice: regenerate one …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: `sampo check --affected` no longer lists deleted or renamed test files, runs linked tests with the project's `.venv` python, and names each project gate with why the full check skips or runs it; docs impact takes a bare doc name one tracked doc has and reads `file.py::test` ids by their file (T-4155).
TITLE: Affected-run and docs-gate misfires: deleted tests, venv, gate reasons, doc names (T-4155)
LESSON: Mined-log bug reports go stale: reproduce each on a fixture first, and keep the already-passing ones as pins instead of re-fixing them.
NUMBERS: none: the gate skip existed already and `--affected` runs no gates, so the fixture shows only run counts (mapped gate 1 run, 0 on skip), not seconds.
DOCS: docs/map/ops-1.md (new bullet on gates, deleted tests, venv and doc names in `check --affected`)
WHY-NOT-CAUGHT: none: `--affected` was never tested against deleted or renamed test paths, a project venv, or bare doc names; these tests now are.
## Measurements
none: correctness; 505 tests green in the lane, the train's gate 434 modules green
## Why not caught
none: `--affected` was never tested against deleted or renamed test paths, a project venv, or bare doc names; these tests now are.
## Lessons
- a filter that drops what is missing must say what makes a missing thing deleted; before reporting a change to a shared function, run the tests of its callers
## Files touched
- plugin/tests/test_affected_rules.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_docsdrift.py
- plugin/lib/sampo/docs.py
- plugin/tests/test_check_paths.py
- docs/map/ops-1.md
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/ambient.py
