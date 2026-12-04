---
id: T-5812
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: [T-5584]
source: user
created: 2026-11-22T10:23:16Z
updated: 2026-11-22T20:30:21Z
builder_model: sonnet
big_base: 357b39f69315ca8a17268b7f4e8bc28d778353f3
base: 763373c9f54561e8674001fc9ec30fa9d1bc6578
base_tree: b59f4ab324c7c2bf916f5c6a1e78a7a1ddb174fd
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-22T12:20:59Z
plan0_scope: []
pilot_for: 2026-11-22T12:44:31Z
review_tree: 39bdf6b3bb9b
changes_asked: a8218a292983a4cfa
changes_asked_at: 2026-11-22T12:37:20Z
changes_asked_tree: 39bdf6b3bb9b
builder_returned: 2026-11-22T12:44:31Z
reviewed_tip: 4da82a04459d708c377078d262b7af863a19770d
accepted_at: 1795351491.5
lane_stop: merged 2026-11-22T13:20:26Z
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py
verified: strong
unproven: [docs]
---
# A user-owned way to declare a custom code worker non-Claude and to pass the claude-bench switch to the bench child
## Raw request
> A user-owned way to declare a custom code worker non-Claude and to pass the claude-bench switch to the bench child
## Interpretation
Reading 1: the user, and only the user, can name a custom code worker command as non-Claude (a new `sampo claude-bench worker NAME` form under the same claude-bench guard category the on switch uses, stored in the project meta as non_claude_workers), and claude_worker() in smith.py treats a declared name as non-Claude instead of failing closed; a bench child gets the parent's real claude_bench and non_claude_workers copied into the seed project's meta when the parent creates the seed home, so the child neither refuses a run the user allowed nor can widen it. Reading 2: an env var (SAMPO_NON_CLAUDE_WORKER) names the worker. Chosen: Reading 1, because an env var or a CLI flag is agent-settable and the criterion forbids that; the guard category is the existing user-only grant.
## Assumptions (confidence)
## Acceptance criteria
- [x] a custom --worker declared non-Claude only through a user-owned setting runs while claude-bench is off, and the bench child inherits the user's switch without an agent-settable env or flag — verify with `python3 plugin/tests/run.py test_claude_gate -k user_declared`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the claude-bench guard category and project meta (update_meta) hold the declaration, and the bench parent mirrors both keys into the seed meta. Outcome: one store, user-only by the guard. Fails if the guard does not match the new argv form (tested in step 1). 2) a file under ~/.config/sampo listing workers. Outcome: user-owned by convention. Fails because an agent can write that file; the guard protects verbs, not that path. 3) an env var or --non-claude flag. Outcome: simplest. Fails the criterion: agents set env and flags. 4) do less: add each custom worker to NON_CLAUDE_WORKERS in code. Outcome: no new surface. Fails because every user worker then needs a Sampo code change and a merge. Choice 1 (85%): it reuses the one user-only grant Sampo already has and keeps the store in meta the switch already uses.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-1.md; past FIXes T-3707, T-5339, T-5470, T-5472.
## Execution prompt
## Steps
1. [x] Red tests in test_claude_gate: a declared worker runs with the switch off; an undeclared one is refused; the declaration verb is a claude-bench guard argv; the bench child sees the parent's switch and declarations and cannot set them by env
2. [x] Add the worker/--rm form to cmd_claude_bench, storing non_claude_workers in meta with an event
3. [x] claude_worker() reads the declared names before failing closed
4. [x] smithbench copies claude_bench and non_claude_workers into the seed project's meta at setup
5. [x] Docs: the claude-bench help and MASTER.md line name the declaration
## Resume here
<!-- auto -->
- 2026-11-22T12:38:45Z steps 5/5 done
- git: worktree-agent-adc32a0f0564f1446; 2 uncommitted: plugin/lib/sampo/models.py, plugin/lib/sampo/smithbench.py
- touched since last checkpoint: plugin/tests/test_claude_gate.py, plugin/lib/sampo/cli.py, plugin/lib/fmguard.py, plugin/lib/sampo/smith.py, docs/map/ops-2.md, README.md, .fm-scratch/sb.json, plugin/lib/sampo/smithbench.py, plugin/lib/sampo/models.py, .fm-scratch/sm.json
## Docs impact
README.md claude-bench paragraph, docs/map/ops-2.md Claude gate line, claude-bench --help
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_claude_gate -k user_declared 2>&1 | tail -15` → ✗ exit 1 · Ran 11 tests in 9.3s (1 jobs, 16 at a time; slowest: UserDeclaredWorker 1s; cpu 5.1 s) / FAILED (1 classes: test_claude_gate.UserDeclaredWorker) [ran] [tree bf2187716a7d] [world c30dcdb9a4] (2026-11-22T12:23:28Z)
- (step 1) `python3 plugin/tests/run.py test_claude_gate -k user_declared_verb_is_a_claude_bench_guard_argv` → ✗ exit 1 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: UserDeclaredWorker 0s; cpu 1.2 s) / FAILED (1 classes: test_claude_gate.UserDeclaredWorker) [ran] [tree bf2187716a7d] [world c30dcdb9a4] (2026-11-22T12:23:33Z)
- (step 1) `python3 plugin/tests/run.py test_claude_gate -k user_declared` → exit 0 · Ran 11 tests in 4.4s (1 jobs, 16 at a time; slowest: UserDeclaredWorker 2s; cpu 2.2 s) / OK [ran] [tree 39bdf6b3bb9b] [world c30dcdb9a4] (2026-11-22T12:30:47Z)
- (ac 1) `python3 plugin/tests/run.py test_claude_gate -k user_declared` → exit 0 · Ran 11 tests in 5.5s (1 jobs, 16 at a time; slowest: UserDeclaredWorker 2s; cpu 2.3 s) / OK [ran] [tree 39bdf6b3bb9b] [world c30dcdb9a4] (2026-11-22T12:30:55Z)
- (step 2) `python3 plugin/tests/run.py test_claude_gate -k user_declared_worker` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 16 at a time; slowest: UserDeclaredWorker 1s; cpu 1.4 s) / OK [ran] [tree 39bdf6b3bb9b] [world c30dcdb9a4] (2026-11-22T12:31:08Z)
- (step 3) `python3 plugin/tests/run.py test_claude_gate` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 6.6 s); 33 more green in the cache / OK [ran] [tree 39bdf6b3bb9b] [world c30dcdb9a4] (2026-11-22T12:31:23Z)
- (step 4) `python3 plugin/tests/run.py test_claude_gate -k bench_child` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: UserDeclaredWorker 0s; cpu 1.4 s) / OK [ran] [tree 39bdf6b3bb9b] [world c30dcdb9a4] (2026-11-22T12:31:30Z)
- (step 5) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 84 tests in 98.3s (22 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, DocsProof 4s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 36.7 s; waited 73 s of 98 s wall for a slot (75%), 759 s summed over jobs); 40 more green in the cache / OK [ran] [tree 39bdf6b3bb9b] [world c30dcdb9a4] (2026-11-22T12:33:11Z)
- (ac 1) `python3 plugin/tests/run.py test_claude_gate -k user_declared 2>&1 | tail -60` → exit 0 · Ran 19 tests in 5.5s (1 jobs, 16 at a time; slowest: UserDeclaredWorker 4s; cpu 3.3 s) / OK [ran] [tree d981cbe437e4] [world c30dcdb9a4] (2026-11-22T12:41:15Z)
- (ac 1) `python3 plugin/tests/run.py test_claude_gate -k user_declared` → exit 0 · Ran 19 tests in 2.7s (19 jobs, 16 at a time; slowest: UserDeclaredWorker.test_user_declared_bench_with_p_seeds_that_projects_meta_not_the_cwds 1s, UserDeclaredWorker.test_user_declared_script_replaced_by_a_symlink_to_another_file_is_refused 1s, UserDeclaredWorker.test_user_declared_path_shim_with_the_declared_name_is_refused 1s; cpu 6.8 s) / OK [ran] [tree 6313e1011527] [world c30dcdb9a4] (2026-11-22T12:44:12Z)
- (audit intent) `test_claude_gate -k user_declared 19 OK; 204 tests across test_claude_gate test_code_bench test_bench_family test_left_out test_docs OK` → pass: the user declares a custom --worker non-Claude through a user-only claude-bench word; the bench child gets the switch through its seed meta, never env or flag [tree 6313e1011527] (2026-11-22T12:44:49Z)
- (audit adversary) `review traced the CLI word, worker-process refusal, meta write, env, seed meta and crafted names (all closed) and found name-only trust; fix round pins each declaration to realpath + sha256` → pass: an edited script, a symlink swap or a PATH shim with the declared name is judged as Claude and refused (tested); residual check-then-exec race noted on T-5849 [tree 6313e1011527] (2026-11-22T12:44:49Z)
- (audit edge) `checked a whitespace spec without {prompt}, -p B from cwd A, corrupt meta, old name-only meta` → pass: unpinnable spec refused at declaration; child seeds from the -p project; corrupt meta keeps the gate closed; old entries declare nothing [tree 6313e1011527] (2026-11-22T12:44:49Z)
- (audit operator) `checked hashing cost` → pass: one sha256 per worker start, capped at 256 MB [tree 6313e1011527] (2026-11-22T12:44:50Z)
- (audit maintainer) `read worker_pin, declared_state, claude_worker and cmd_claude_bench` → pass: docstring says a declaration is trust in one pinned file; README and ops-2 updated [tree 6313e1011527] (2026-11-22T12:44:50Z)
- (ac 1) `python3 plugin/tests/run.py test_claude_gate -k user_declared` → exit 0 · Ran 19 tests in 3.5s (1 jobs, 16 at a time; slowest: UserDeclaredWorker 2s; cpu 2.9 s) / OK [ran] [tree 126b103cc2cc] [world c30dcdb9a4] (2026-11-22T19:23:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4da82a044)` → as recorded before the merge, after lane tip 4da82a044 [tree 126b103cc2cc] (2026-11-22T19:23:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4da82a044)` → as recorded before the merge, after lane tip 4da82a044 [tree 126b103cc2cc] (2026-11-22T19:23:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4da82a044)` → as recorded before the merge, after lane tip 4da82a044 [tree 126b103cc2cc] (2026-11-22T19:23:05Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4da82a044)` → as recorded before the merge, after lane tip 4da82a044 [tree 126b103cc2cc] (2026-11-22T19:23:05Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4da82a044)` → as recorded before the merge, after lane tip 4da82a044 [tree 126b103cc2cc] (2026-11-22T19:23:05Z)
## Log
- 2026-11-22T10:23:16Z created
- 2026-11-22T10:23:21Z set depends_on=['T-5584']
- 2026-11-22T12:20:32Z set priority=urgent
- 2026-11-22T12:20:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5812.builder.md
- 2026-11-22T12:20:59Z focused
- 2026-11-22T12:20:59Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-22T12:33:36Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T12:44:32Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T13:20:26Z merged worktree-agent-adc32a0f0564f1446 in merge train
- 2026-11-22T19:23:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:23:34Z done
- 2026-11-22T19:23:34Z land: close commit pending
- 2026-11-22T20:30:19Z committed ecb776333 (1 file)
- 2026-11-22T20:30:20Z land: close committed
- 2026-11-22T20:30:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adc32a0f0564f1446
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- decision 2026-11-22: T-5584 andon: a custom non-Claude --worker name stays refused while claude-bench is off (fail closed), and the bench child stays gated even with the…
- T-5584 [FEATURE M, active, 5 steps] **Claude gate:** Run no benchmark, eval, or comparison that calls a Claude model until…
- research T-4758-review3: Verdict: approve with one change recommended.** I could only read the code, not run it.
- T-5372 [SECURITY L, planned, 4 steps] SECURITY: audit every consent, trust or allowlist file read through c.state_dir()…
## Close fields
CHANGELOG: sampo claude-bench worker NAME (user-only) declares a custom --worker command non-Claude so it runs while claude-bench is off, and a smith bench child gets the parent's switch and declarations through its seed meta, not an env var or flag (T-5812).
TITLE: User-declared non-Claude workers, switch passed to the bench child (T-5812)
LESSON: a consent a child process must honour travels in the child's own state, written by the parent from the user's stored value, never in an env var or flag the child's agent could set.
NUMBERS: none: a new user-only declaration, no metric moves
DOCS: README.md claude-bench paragraph, docs/map/ops-2.md Claude gate line, claude-bench --help
## Measurements
none: a new user-only declaration, no metric moves
## Lessons
- a consent a child process must honour travels in the child's own state, written by the parent from the user's stored value, never in an env var or flag the child's agent could set.
## Plan gaps
- failed first: step 1 Red tests in test_claude_gate: a declared worker runs with the switch off; an undeclared one is ref…
## Files touched
- plugin/tests/test_claude_gate.py
- plugin/lib/sampo/cli.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/smithbench.py
- docs/map/ops-2.md
- README.md
- .fm-scratch/sb.json
- .fm-scratch/sm.json
- .fm-scratch/m2.json
- .fm-scratch/t.json
- .fm-scratch/d.json
- plugin/lib/sampo/bench.py
- plugin/lib/sampo/bench_swe.py
- plugin/lib/sampo/benchtb.py
- plugin/lib/sampo/long.py
- plugin/lib/sampo/night.py
- plugin/tests/test_bench.py
- plugin/tests/test_bench_family.py
- plugin/tests/test_code.py
- plugin/tests/test_code_bench.py
- plugin/tests/test_code_hardening.py
- plugin/tests/test_code_tui.py
- plugin/tests/test_code_worker.py
- plugin/tests/test_exam.py
- plugin/tests/test_exam_gap.py
- plugin/tests/test_guard_exec_vectors.py
- plugin/tests/test_long.py
