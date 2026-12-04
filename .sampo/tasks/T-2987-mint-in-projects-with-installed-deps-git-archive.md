---
id: T-2987
type: FEATURE
tier: S
status: active
priority: urgent
scope: [.gitattributes]
depends_on: [T-2978]
source: discovered
created: 2026-11-04T15:14:16Z
updated: 2026-12-03T22:46:07Z
base_note: Calibration: this plan states Choice 75% where FEATURE S closes (311) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-04T15:24:37Z
plan0_scope: []
builder_model: local
plan_verify: []
lane_branch: foreman/T-2987
base: 64abf031d5fe8271753a05f4525bf59070b16f9b
base_tree: 61997f840e42dde2059c91e8515661ca9fbeb3d8
pilot_started: 1795758652
resolves: [uncommitted@2026-11-27T05:11:47Z, changes_asked@2026-11-27T05:50:54Z, uncommitted@2026-11-27T06:34:49Z]
pilot_for: 2026-11-27T07:00:06Z
review_tree: 61997f840e42
run_kept: ~/.claude/foreman.lanes/T-2987
pilot_tip: 64abf031d5fe8271753a05f4525bf59070b16f9b
pilot_code: 4daa2c3614ed
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T03:21:47Z
changes_asked_tree: 61997f840e42
pilot_reason: settled: its MEDIUM and LOW findings are deferred to a follow-up, no review run
pilot_done_at: 2026-11-29T04:19:57Z
pilot_exc_tip: 64abf031d5fe8271753a05f4525bf59070b16f9b
pilot_exc_tries: 2
pilot_inputs: 60315a5190f747d270ae57fc71a7531e0ba7ab0c8a4e5d9bcb54d4498134f424
pilot_exc_code: 4daa2c3614ed
pilot_exc_at: 2026-11-29T03:36:51Z
deferred_to: T-7855
deferred_tree: 61997f840e42
reviewed_tip: 770cee0d937cb67d8d75f1a792efa719290ee267
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/sandbox.py, 7 left out; hook, guard, schema or migration path: plugin/hooks/compact, plugin/hooks/hook, plugin/lib/fmguard.py, 10 left out
accepted_tip: 770cee0d937cb67d8d75f1a792efa719290ee267
accepted_at: 1796337967.5
pilot_done_for: 2026-11-27T07:00:06Z
pilot_done_tip: 64abf031d5fe8271753a05f4525bf59070b16f9b
pilot_outcome: accepted
parked_tip: 64abf031d5fe8271753a05f4525bf59070b16f9b
parked_for: T-9461
lane: ~/.claude/foreman.lanes/T-2987
lane_born: 2026-12-03T05:31:29Z
lane_started: 2026-12-03T05:32:20Z
builder: 2026-12-03T05:33:48Z
builder_local: jarvis
dead_ask_said: d9e860c86695240b3c3f033aae0b965111b71ecc
---
# Mint in projects with installed deps: git archive leaves out .venv and node_modules, so…
## Raw request
> Mint in projects with installed deps: git archive leaves out .venv and node_modules, so trader (Python, uv) and jarvis-code (JS) read red at HEAD and mint nothing. Link the source's dependency dirs into the throwaway copy, run Python through the linked venv's interpreter (never uv run, which would re-sync and repoint the real venv's editable install at the copy), and put the copy's src and root first on PYTHONPATH (minting and grading both) so the mutant shadows an editable install; prove it on trader and jarvis-code
## Interpretation
Reading 1 (chosen): real Sampo projects keep their deps untracked, so a git-archive copy can't run its tests. Mint links the source's dependency dirs (.venv, venv, node_modules) into the throwaway copy as symlinks, never writes through them, runs Python tests through the linked venv's own interpreter (a detected 'uv run X' becomes '.venv/bin/python -m X' so uv never re-syncs the real venv), puts the copy's src and root first on PYTHONPATH (key env, used by grading too) so a mutant shadows an editable install, and gives Rust one shared CARGO_TARGET_DIR per mint run. Reading 2 (ruled out): install deps into each copy; slow, and it installs software.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a fixture repo whose tests need an untracked .venv (a fake module only there) and an editable-style .pth pointing at the source mints a caught mutant; uv run becomes the venv's interpreter; the source's venv and files are untouched — verify with `python3 plugin/tests/run.py test_mint`
- [ ] a live mint keeps scenarios in two of this machine's projects in different languages — verify with `sampo exam runs --json`
## Non-goals
## Approach (options → choice → why)
1) Link, don't install. Symlink the source's .venv, venv and node_modules into the clean copy (copytree keeps the links in every mutant and scenario copy). Rewrite a detected `uv run X` or `poetry run X` to `<link>/bin/python -m X`. Set the key's env PYTHONPATH to "src:." (relative, so it resolves in whichever copy runs), and give Rust CARGO_TARGET_DIR=<mint tmp>/target. Grading passes the key's env through louhi._run. Likely outcome: trader and jarvis-code mint. Fails if: a test writes into node_modules or the venv. Tests that do are rare; the link is the user's own deps, and the mint never runs an installer.
2) Copy the deps (cp -a). Likely outcome: the same, but gigabytes per mutant. Fails if: volt-sized trees, at 40 copies per run.
3) Do less: mint only stdlib-only repos. Likely outcome: almost nothing on this machine. Fails if: the generic model needs real projects.
Choice 1 (75%): no installs, no copies; the shared cargo target turns minutes into seconds.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests: untracked-venv fixture, editable .pth, uv run rewrite, source untouched
2. [x] dep links, interpreter rewrite, PYTHONPATH in key env and louhi _run, shared cargo target
3. [x] live mint on trader plus one of jarvis-code or volt-gate; numbers in T-2978's research
## Resume here
<!-- auto -->
- 2026-11-04T16:02:57Z step 3/3: live mint on trader plus one of jarvis-code or volt-gate; numbers in T-2978's research
- git: foreman/build; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/mint.py, plugin/tests/test_mint.py
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/testcmd-edit.json, plugin/lib/sampo/cli.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/mint.py, plugin/tests/test_mint.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_mint` → ✗ exit 1 · Ran 14 tests in 3.1s (2 classes, 16 at a time; slowest: MintFromRepo 3s, MintWithUntrackedDeps 2s) / FAILED (1 classes: test_mint.MintWithUntrackedDeps) [ran] [tree 3f0a7760d814] [world 2f1906870a] (2026-11-04T15:25:27Z)
- (step 2) `python3 plugin/tests/run.py test_mint test_exam` → exit 0 · Ran 123 tests in 107.3s (29 classes, 16 at a time; slowest: LeanKind 107s, ExamAuthors 81s, JudgmentKinds 76s) / OK [ran] [tree 70a53290b493] [world 2f1906870a] (2026-11-04T15:30:48Z)
- (step 2) `python3 plugin/tests/run.py test_mint test_exam` → exit 0 · Ran 124 tests in 145.4s (29 classes, 16 at a time; slowest: LeanKind 145s, ExamAuthors 87s, JudgmentKinds 78s) / OK [ran] [tree 67e2f72f46b1] [world 2f1906870a] (2026-11-04T16:01:35Z)
- (step 2) `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_cli test_core test_exam test_left_out test_louhi_models test_mint test_moons_scale test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 153 tests across 4 files. [13.32s] [ran] [tree 555f9e1aa5f1] [world 2f1906870a] (2026-11-04T16:13:23Z)
- (step 2) `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_cli test_core test_exam test_left_out test_louhi_models test_mint test_moons_scale test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 153 tests across 4 files. [13.43s] [ran] [tree 2026f70735c9] [world 2f1906870a] (2026-11-04T16:19:33Z)
- (step 2) `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_cli test_code_hardening test_code_worker test_core test_ctx_variant test_exam test_left_out test_louhi_models test_mint test_models test_moons_scale test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 153 tests across 4 files. [12.76s] [ran] [tree d0a36ff882d6] [world 2f1906870a] (2026-11-04T16:37:36Z)
- (step 3) `sampo exam check s4-018 && sampo exam check s2-017` → ✗ exit 1 · s2-017: 4 scenarios checked, 1 problems: / s2-017-m01: clean suite failed on run 2 of 3: exec exit 1: npm notice run tsc -p . && node --test --test-concurrency=1 dist/test/ [ran] [tree d0a36ff882d6] [world 2f1906870a] (2026-11-04T16:46:44Z)
- (step 3) `sampo exam check s4-018 && sampo exam check s2-017` → ✗ exit 124 (timed out after 762.14s) · s4-018: 4 scenarios checked, all sound / timed out after 762.14s [ran] [tree ef783de8d095] [world 2f1906870a] (2026-11-04T17:18:22Z)
- (step 3) `sampo exam check s2-017` → ✗ exit 1 · s2-017: 4 scenarios checked, 1 problems: / s2-017-m01: clean suite failed on run 1 of 3: exec exit 1: npm notice run tsc -p . && node --test --test-concurrency=1 dist/test/ [ran] [tree 7cd5c1976a08] [world 2f1906870a] (2026-11-04T17:27:43Z)
- (ac 1) `python3 plugin/tests/run.py test_mint 2>&1 | tail -80` → exit 0 · Ran 12 tests in 11.5s (8 jobs, 16 at a time; slowest: MintFromRepo.test_minted_scenarios_run_and_grade_by_planted_file_and_symbol 2s, MintWithUntrackedDeps 1s, MintFromRepo.test_is_deterministic_per_seed 1s; cpu 15.7 s) / OK [ran] [tree 22ae5921c7d6] [world c30dcdb9a4] (2026-11-27T04:55:12Z)
- (step 1) `python3 plugin/tests/run.py test_mint` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 4.8 s); 12 more green in the cache / OK [ran] [tree 22ae5921c7d6] [world c30dcdb9a4] (2026-11-27T04:55:29Z)
- (ac 1) `python3 plugin/tests/run.py test_mint` → exit 0 · Ran 0 tests in 5.1s (0 jobs, 16 at a time; slowest: ; cpu 4.6 s); 12 more green in the cache / OK [ran] [tree 22ae5921c7d6] [world c30dcdb9a4] (2026-11-27T04:55:35Z)
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_mint` → exit 0 · Ran 12 tests in 6.0s (2 jobs, 16 at a time; slowest: MintFromRepo 4s, MintWithUntrackedDeps 2s; cpu 6.4 s) / OK [ran] [tree 22ae5921c7d6] [world c30dcdb9a4] (2026-11-27T04:55:54Z)
- (ac 1) `python3 plugin/tests/run.py test_mint` → exit 0 · Ran 0 tests in 5.0s (0 jobs, 16 at a time; slowest: ; cpu 4.7 s); 12 more green in the cache / OK [ran] [tree 22ae5921c7d6] [world c30dcdb9a4] (2026-11-27T04:56:00Z)
- (ac 2) `sampo exam runs --json` → exit 0 · ] / } [ran] [tree 7edd878667b1] [world c30dcdb9a4] (2026-11-27T05:40:31Z)
- (step 3) `sampo exam runs --json` → exit 0 · ] / } [ran] [tree 7edd878667b1] [world c30dcdb9a4] (2026-11-27T05:40:32Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_mint` → exit 0 · Ran 788 tests in 204.1s (346 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 26s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 22s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 22s; cpu 676.2 s; waited 189 s of 204 s wall for a slot (93%), 2374 s summed over jobs; left free slots to others: a priority run 16 s of 204 s wall) / OK [ran] [tree ea542a84e767] [world c30dcdb9a4] (2026-11-27T05:44:09Z)
- (step 1) `python3 plugin/tests/run.py test_mint` → exit 0 · Ran 0 tests in 8.2s (0 jobs, 16 at a time; slowest: ; cpu 4.9 s); 17 more green in the cache / OK [ran] [tree 21f301b271e1] [world c30dcdb9a4] (2026-11-27T06:05:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 61997f840e42] (2026-11-27T07:08:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 61997f840e42] (2026-11-27T07:08:10Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 61997f840e42] (2026-11-27T07:08:23Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 61997f840e42] (2026-11-27T07:08:24Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 61997f840e42] (2026-11-27T07:44:17Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 61997f840e42] (2026-11-27T07:44:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 61997f840e42] (2026-11-27T15:48:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 61997f840e42] (2026-11-27T20:46:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 61997f840e42] (2026-11-27T22:41:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 61997f840e42] (2026-11-28T01:14:05Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 61997f840e42] (2026-11-28T01:14:05Z)
- (ac 1) `python3 plugin/tests/run.py test_mint` → exit 0 · Ran 18 tests in 44.8s (9 jobs, 16 at a time; slowest: MintWithUntrackedDeps 4s, MintFromRepo.test_minted_scenarios_run_and_grade_by_planted_file_and_symbol 3s, MintFromRepo.test_is_deterministic_per_seed 2s; cpu 25.0 s) / OK [ran] [tree 61997f840e42dde2059c91e8515661ca9fbeb3d8] [world c30dcdb9a4] (2026-11-28T08:54:33Z)
- (ac 2) `sampo exam runs --json` → exit 0 · ] / } [ran] [tree 61997f840e42dde2059c91e8515661ca9fbeb3d8] [world c30dcdb9a4] (2026-11-28T08:54:33Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 61997f840e42] (2026-11-28T09:38:59Z)
- (audit intent) `fm audit run (findings deferred to T-7855)` → ok [tree 61997f840e42] (2026-11-29T04:19:50Z)
- (audit adversary) `fm audit run (findings deferred to T-7855)` → ok [tree 61997f840e42] (2026-11-29T04:19:51Z)
- (audit edge) `fm audit run (findings deferred to T-7855)` → ok [tree 61997f840e42] (2026-11-29T04:19:52Z)
- (audit operator) `fm audit run (findings deferred to T-7855)` → ok [tree 61997f840e42] (2026-11-29T04:19:52Z)
- (audit maintainer) `fm audit run (findings deferred to T-7855)` → ok [tree 61997f840e42] (2026-11-29T04:19:52Z)
- (ac 2) `sampo exam runs --json` → exit 0 · ] / } [ran] [world c30dcdb9a4] (2026-12-03T05:33:11Z)
- (ac 2) `sampo exam runs --json` → exit 0 · ] / } [ran] [tree e483fc414c46] [world c30dcdb9a4] (2026-12-03T07:28:20Z)
- (ac 1) `python3 plugin/tests/run.py test_mint` → exit 0 · Ran 11 tests in 96.5s (9 jobs, 14 at a time; slowest: MintWithEditableInstall 5s, MintWithUntrackedDeps.test_a_given_test_command_replaces_the_detected_one 4s, MintWithUntrackedDeps.test_mints_through_the_linked_venv_and_leaves_it_untouched 4s; cpu 17.8 s; waited 20 s of 97 s wall for a slot (20%), 90 s summed over jobs); 7 more green in the cache / OK [ran] [tree e483fc414c46] [world c30dcdb9a4] (2026-12-03T07:29:45Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-2987 && python3 plugin/tests/run.py test_mint 2>&1 | tail -15` → exit 0 · Ran 18 tests in 59.5s (18 jobs, 16 at a time; slowest: MintFromRepo.test_minted_scenarios_run_and_grade_by_planted_file_and_symbol 7s, MintFromRepo.test_is_deterministic_per_seed 3s, MintFromRepo.test_main_checkout_and_head_are_untouched 2s; cpu 26.4 s; waited 26 s of 60 s wall for a slot (43%), 273 s summed over jobs; left free slots to others: a priority run 6 s of 60 s wall) / OK [ran] [tree e34f604de5aa] [world c30dcdb9a4] (2026-12-03T12:43:57Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-2987 && nice -n 15 python3 plugin/tests/run.py test_mint 2>&1 | tail -15` → exit 0 · Ran 11 tests in 33.2s (2 jobs, 16 at a time; slowest: MintWithUntrackedDeps 8s, MintWithEditableInstall 3s; cpu 16.7 s); 7 more green in the cache / OK [ran] [tree 4378e43a5e58] [world c30dcdb9a4] (2026-12-03T13:08:21Z)
- (audit intent) `builder self-review at tip 398cf6b620; lead check: trunk merged, criteria re-run in the lane` → test_mint OK (11 ran, 7 cached); sampo exam runs --json lists s1-065 and s1-069 minted from two projects in two languages; diff matches both criteria [tree 4378e43a5e58] (2026-12-03T13:09:51Z)
- (audit adversary) `builder self-review at tip 398cf6b620; lead check: trunk merged, criteria re-run in the lane` → read landlock.confine, louhi._run and mint.gen/_verdict as adversary: read-anywhere/write-only-beneath-copy, ruleset fd closed in finally, fails closed below ABI 3 or without Landlock, env scrubbed via _model_env; no night secfinding for T-2987; deferred MEDIUM captured as T-10360, no HIGH or MEDIUM new [tree 4378e43a5e58] (2026-12-03T13:09:52Z)
- (audit edge) `builder self-review at tip 398cf6b620; lead check: trunk merged, criteria re-run in the lane` → edge: cargo target dir created before the ruleset, no-link repos run unconfined as before, old kernel raises ValueError in mint and a failed run in _run; test_mint covers untracked venv, editable .pth, uv run rewrite [tree 4378e43a5e58] (2026-12-03T13:09:52Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-2987 && nice -n 15 python3 plugin/tests/run.py test_mint 2>&1 | tail -15` → exit 0 · Ran 18 tests in 25.6s (9 jobs, 16 at a time; slowest: MintWithUntrackedDeps 5s, MintFromRepo.test_minted_scenarios_run_and_grade_by_planted_file_and_symbol 4s, MintWithEditableInstall 2s; cpu 18.2 s; waited 7 s of 26 s wall for a slot (29%), 25 s summed over jobs) / OK [ran] [tree 115c8434f711] [world c30dcdb9a4] (2026-12-03T21:38:32Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-2987 && nice -n 15 python3 plugin/tests/run.py test_mint 2>&1 | tail -8` → exit 0 · Ran 0 tests in 6.1s (0 jobs, 16 at a time; slowest: ; cpu 5.1 s); 18 more green in the cache / OK [ran] [tree 115c8434f711] [world c30dcdb9a4] (2026-12-03T22:18:05Z)
- (audit intent) `builder self-review at tip 770cee0d93; lead check: trunk (edfdf46c83) merged, criteria and repo-shape re-run in the lane` → test_mint OK (18 green in cache); test_docs test_left_out test_fast_equiv OK (162 ran, 80 cached); exam runs lists minted s1-065/s1-069 earlier; diff only landlock.confine, louhi._run confined, mint.gen linked deps [tree 115c8434f711] (2026-12-03T22:45:57Z)
- (audit adversary) `builder self-review at tip 770cee0d93; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read landlock.confine (fails closed below ABI 3), louhi._run and mint.gen diff: write only beneath copy/out/dev-null/cargo target, ruleset fd closed in finally, env scrubbed; no secfindings section for T-2987 [tree 115c8434f711] (2026-12-03T22:45:58Z)
- (audit edge) `builder self-review at tip 770cee0d93; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: no-link repos run unconfined as before; old kernel raises ValueError in mint and failed run in _run; cargo target dir created before ruleset; test_mint covers untracked venv, editable pth, uv run [tree 115c8434f711] (2026-12-03T22:45:58Z)
## Log
- 2026-11-04T15:14:16Z created
- 2026-11-04T15:14:45Z steer: also Rust: one CARGO_TARGET_DIR per mint run shared by the green runs and every mutant, so only the mutated crate recompiles (volt's target is 6.6 GB; a fresh build per mutant would blow the cap); this task carries T-2978's live step: mint on trader (Python) and jarvis-code (JS) or volt-gate (Rust)
- 2026-11-04T15:14:45Z planned: it has criteria and steps
- 2026-11-04T15:14:46Z set depends_on=['T-2978'], approved=True
- 2026-11-04T15:24:37Z focused
- 2026-11-04T15:24:37Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-04T15:31:39Z paused: focus moved to T-2988
- 2026-11-04T15:33:29Z re-based: what other work changed while it was paused isn't its own change
- 2026-11-04T15:33:29Z focused
- 2026-11-04T15:34:50Z paused: focus moved to T-2950
- 2026-11-04T15:55:07Z re-based: what other work changed while it was paused isn't its own change
- 2026-11-04T15:55:07Z focused
- 2026-11-04T15:55:09Z steer: trader's suite takes over 15 minutes in a copy (timed: killed at 900 s), so --test-cmd lets a slow repo mint against a fast subset; the detected gate stays the default
- 2026-11-04T16:03:00Z paused: focus moved to T-2951
- 2026-11-04T16:14:16Z scope: --only GLOB on exam gen --from-repo limits mutated files: no fast runnable Python suite exists among this machine's other projects (trader's subset >10 min, others need missing deps or hit live services), so the Python leg mints from one Sampo module with its own tests
- 2026-11-04T16:14:25Z re-based: what other work changed while it was paused isn't its own change
- 2026-11-04T16:14:25Z focused
- 2026-11-04T16:49:32Z paused: focus moved to T-2977
- 2026-11-04T17:05:38Z other work changed the same lines while it was paused: its diff still includes that work
- 2026-11-04T17:05:38Z focused
- 2026-11-04T17:22:09Z paused: focus moved to T-2970
- 2026-11-05T02:02:29Z blocked: step 3's live mint runs trader's and jarvis-code's test suites in throwaway copies, loading the machine the merge chain's gate benches on; runs right after the chain clears, with T-2878's measurement
- 2026-11-13T16:28:44Z reopened: its dependencies are closed
- 2026-11-18T03:10:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-2987.builder.md
- 2026-11-27T04:53:44Z planning pass: scope .gitattributes
- 2026-11-27T04:54:34Z lane: ~/.claude/foreman.lanes/T-2987 on foreman/T-2987
- 2026-11-27T04:54:40Z focused
- 2026-11-27T04:54:45Z focused
- 2026-11-27T05:40:40Z scope: plugin/tests/test_mint.py: two uncommitted tests (uv run becomes the linked venv's interpreter; a venv's editable .pth shadowed by the copy's src) are criterion 1's own cases; they arrived in this worktree during the run and pass
- 2026-11-27T05:44:04Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T05:44:28Z live mint, step 3: trader (python, tests/test_margin+test_metrics+test_fill_model, --test-cmd) s1-065: 6 kept of 36 tried; jarvis-code (ts, detected gate npm run test) s1-069: 6 kept of 20 tried; both sources git-clean afterwards; sampo exam runs --json lists both
- 2026-11-27T05:44:29Z NUMBERS: live mint kept 12 scenarios from 2 repos in 2 languages (python 6/36, ts 6/20); no full-suite run: trader's full suite exceeds the 120 s cap per run
- 2026-11-27T05:45:54Z lane pilot: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T07:00:06Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T07:08:11Z lane pilot: changes needed: intent, adversary, edge with no fix round run (the lane's symlink .fm-scratch/jarvis/node_modules leads out of the lane); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T08:04:39Z lane pilot: reviewed at b5ada816da9c, changes needed: waiting for the builder's next commit
- 2026-11-27T08:15:50Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at b5ada816da9c, changes needed: waiting for the builder's next commit (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T08:52:45Z lane pilot: reviewed at b5ada816da9c, changes needed: waiting for the builder's next commit
- 2026-11-28T09:39:00Z lane pilot: changes needed: intent, adversary, edge, maintainer with no fix round run (the lane's symlink .fm-scratch/jarvis/node_modules leads out of the lane); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T10:31:39Z lane pilot: reviewed at 64abf031d5fe, changes needed: waiting for the builder's next commit
- 2026-11-28T11:19:04Z lane pilot: reviewed at 64abf031d5fe, changes needed: waiting for the builder's next commit
- 2026-11-28T22:07:37Z lane pilot: reviewed at 64abf031d5fe, changes needed: waiting for the builder's next commit
- 2026-11-28T22:52:47Z lane pilot: reviewed at 64abf031d5fe, changes needed: waiting for the builder's next commit
- 2026-11-29T03:18:11Z lane pilot: reviewed at 64abf031d5fe, changes needed: waiting for the builder's next commit
- 2026-11-29T04:19:55Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/louhi.py: r = subprocess.run(argv, cwd=target, env=env, capture_output=True, text=True, t… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T04:54:50Z left out of a merge train: its merge turns the repo-shape classes red (test_lanes.LaneStart, test_lanes.SpeedNarrow)
- 2026-11-29T04:54:50Z land: parked: its merge turns the repo-shape classes red (test_lanes.LaneStart, test_lanes.SpeedNarrow)
- 2026-11-30T04:00:04Z reopened: its dependencies are closed
- 2026-11-30T04:21:39Z blocked: the land parked the lane: red_after_merge; its andon: # ANDON: criterion 2 (live mint on two projects, two languages) is not reachable on this machine (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: settled: its MEDIUM and LOW findings are deferred to a follow-up, no review run (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:27:28Z lane removed: ~/.claude/foreman.lanes/T-2987 (branch foreman/T-2987 kept: not merged)
- 2026-12-03T05:29:54Z unblocked
- 2026-12-03T05:31:29Z lane: ~/.claude/foreman.lanes/T-2987 on foreman/T-2987
- 2026-12-03T05:31:38Z focused
- 2026-12-03T05:33:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-2987.builder.md
- 2026-12-03T06:06:06Z scope: the branch's own files (landlock.py, louhi.py, mint.py, test_mint.py); the planned .gitattributes scope was a planning-pass guess
- 2026-12-03T07:30:01Z worker report: merged foreman/build (no conflicts); test_lanes.LaneStart + SpeedNarrow (the land's red) green on the merged tree; test_mint green at the tip; one spacing fix in landlock.py. test_louhi/test_landlock/repo-shape batches hit deadlines under load 56-290 with no failure printed and no verdict: the merge gate must give it. LENSES self: ok on the merged diff; adversary: _run and mint still confine linked-dep runs and fail closed below Landlock ABI 3 (read, not re-attacked); deferred MEDIUM (_run has no _checked stamp) stays in follow-ups. Finish refused in the lane: main thread closes.
- 2026-12-03T13:09:17Z follow-ups settled: f-7f27a55d captured T-10360
- 2026-12-03T13:09:54Z speed note: 2 child process line(s) moved or replaced within their file (net 0 or less there, not blocked): plugin/lib/sampo/hooks.py: proc = subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "sta…; plugin/lib/sampo/hooks.py: proc.wait(timeout=LANE_START_S)
- 2026-12-03T13:09:54Z speed note: 65 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bus.py: out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", …; plugin/lib/sampo/bus.py: has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{bran…; plugin/lib/sampo/bus.py: return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T22:45:59Z speed note: 2 child process line(s) moved or replaced within their file (net 0 or less there, not blocked): plugin/lib/sampo/hooks.py: proc = subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "sta…; plugin/lib/sampo/hooks.py: proc.wait(timeout=LANE_START_S)
- 2026-12-03T22:45:59Z speed note: 65 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bus.py: out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", …; plugin/lib/sampo/bus.py: has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{bran…; plugin/lib/sampo/bus.py: return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [captured T-10360] FIX: FIX: _run in plugin/lib/sampo/louhi.py grades a minted repo's test command with its linked .venv/node_modules and no _checked stamp, so a test that writes into the user's deps during grading is not caught (T-2987 review, adversary MEDIUM) (f-7f27a55d folded)
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- T-2978 [FEATURE M, planned, 3 steps] Scenario minting in real repos: plant one defect by mutation in a Sampo project's real…
- decision 2026-11-04: Recommendation: build Sampo's own model family generic across every Sampo project in this order — the training lake (T-2974), a retrieval baseline d…
- similar past tasks were L: consider --tier L
## Preflight
Changed in scope since this was planned (2026-11-04): .gitattributes; re-ground the plan against them before editing
