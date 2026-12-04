---
id: T-4143
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T04:53:36Z
updated: 2026-11-14T18:30:06Z
builder_model: haiku
base: a6418a2bf17112afe97c9f468231ac4be4d56f6d
base_tree: 6bdf780124b8d7c16da8ba31bd2f3b53703265a1
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-11T05:05:53Z
plan0_scope: []
builder_returned: 2026-11-11T05:27:37Z
lane_stop: merged 2026-11-12T18:59:59Z
lane_verified: b4be7d3bc62905614a209625239a56d87ef667c5
verified: strong
unproven: [data, docs, meaning, ui-unshot]
---
# FIX: credentials guard misfires on Kotlin '/**' comments, a file named Tokens.svelte,…
## Raw request
> FIX: credentials guard misfires on Kotlin '/**' comments, a file named Tokens.svelte, scratch .env in heredocs (30 blocks; the user called one a Ward misread) CONTEXT: from mining the JARVIS session's logs 2026-11-10 (T-4134; data ~/.cache/claude-ops/jarvis-data); not yet checked against current code: prove it first
## Interpretation
Reading 1 (taken): narrow what counts as a credential file and what counts as a target. Reading 2 (ruled out): grant credentials by default in lanes: a real .env could then be rewritten unasked.
The credentials guard refuses files that aren't secrets. Samples: ~/.cache/claude-ops/jarvis-mined/T-4143-credentials.json (46 distinct): design/tokens.json and Tokens.svelte (design tokens), a Kotlin file whose '/**' comment is read as a path, a test file's heredoc text that mentions .env read as a write to <project>/.env, scratch .env files under a scratchpad or a test's temp dir, secrets.yaml.example templates, and `$S/j$p.json` resolved to a nonsense path containing .env.
A complete version has:
- Name rules match whole credential names (.env, .env.*, *.pem, id_rsa, credentials.json, secrets.yaml…), not substrings: tokens.json, Tokens.svelte, design tokens, token-named source files pass.
- *.example / *.sample / *.template variants of a credential file pass (they are templates, by convention without secrets).
- Text inside a heredoc body or a comment is never a target path; only the redirect target of the heredoc is.
- A credential-named file under the session scratchpad, /tmp or a tests' tmp dir passes (scratch fixtures).
- A real .env, key or token file in or outside the project is still refused, including through interpreter code (test_guard_evasions, test_guard_hardening green).
- The sample file replayed: how many still refuse and why, in the close note.
## Assumptions (confidence)
## Acceptance criteria
- [x] design tokens, templates, scratch .env and heredoc text aren't credentials — verify with `python3 plugin/tests/run.py test_guard_overrefusal -k cred`
- [x] real credential files stay refused — verify with `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening`
## Non-goals
## Approach (options → choice → why)
1) Tighten the credential-path predicate (anchored basename patterns, example suffix, scratch roots) and fix target extraction for heredoc bodies/comments; fails if: a real secret named unusually (prod-tokens.json) is no longer caught, so content-independent names stay conservative: only the listed false-positive shapes are released.
2) Decide by file content (looks like KEY=secret); fails if: the file doesn't exist yet at PreToolUse, and reading content costs latency.
3) Per-project allow-list the user edits; fails if: the user has to act, which the direction forbids.
4) use what exists: the guard's existing scratch-root and template exemptions for other categories (system, brief): apply the same helpers to credentials; likely outcome: part of choice 1.
5) do less: exempt only tokens.json by name; fails if: the other 5 shapes keep misfiring.
Choice: 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in test_guard_overrefusal for each false-positive shape, plus refusal tests that real credential files stay blocked
2. [x] anchor the credential name patterns; examples/templates and scratch roots pass
3. [x] heredoc body and comment text are not targets
4. [x] replay the sample file; evasion and hardening suites green
## Resume here
<!-- auto -->
- 2026-11-11T05:15:47Z step 1/4: red tests in test_guard_overrefusal for each false-positive shape, plus refusal tests that real credential files stay blocked
- git: worktree-agent-a2219f517f16c0941; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_overrefusal.py
- touched since last checkpoint: .fm-scratch/probe.py, .fm-scratch/probe2.py, plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, plugin/lib/fmguard.py
## Docs impact
none: guard behaviour is covered by its tests; no doc names these shapes.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_overrefusal -k cred 2>&1 | tail -80` → ✗ exit 1 · Ran 8 tests in 1.9s (2 jobs, 16 at a time; slowest: CredentialFalsePositives 0s, BareCredName 0s; cpu 1.8 s) / FAILED (1 classes: test_guard_overrefusal.CredentialFalsePositives) [ran] [tree 2c0135475c84] [world c30dcdb9a4] (2026-11-11T05:06:21Z)
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal -k cred` → ✗ exit 1 · Ran 9 tests in 30.5s (2 jobs, 16 at a time; slowest: CredentialFalsePositives 0s, BareCredName 0s; cpu 1.0 s) / FAILED (1 classes: test_guard_overrefusal.CredentialFalsePositives) [ran] [tree 711f34cd3bf6] [world c30dcdb9a4] (2026-11-11T05:11:26Z)
- (step 2) `python3 plugin/tests/run.py test_guard_overrefusal -k cred` → exit 0 · Ran 9 tests in 16.7s (2 jobs, 16 at a time; slowest: CredentialFalsePositives 0s, BareCredName 0s; cpu 0.9 s) / OK [ran] [tree 243d550de9a0] [world c30dcdb9a4] (2026-11-11T05:13:36Z)
- (step 3) `python3 plugin/tests/run.py test_guard_overrefusal test_guard` → exit 0 · Ran 37 tests in 23.7s (15 jobs, 16 at a time; slowest: Hook 2s, InterpreterWrites 1s, GuardTry 0s; cpu 11.7 s); 376 more green in the cache / OK [ran] [tree 243d550de9a0] [world c30dcdb9a4] (2026-11-11T05:14:00Z)
- (step 4) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening test_guard_latency test_guard_cpu` → exit 0 · Ran 4 tests in 34.1s (1 jobs, 16 at a time; slowest: LandlockOptional 0s; cpu 5.3 s); 47 more green in the cache / OK [ran] [tree 243d550de9a0] [world c30dcdb9a4] (2026-11-11T05:14:35Z)
- (step 4) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening test_guard_latency test_guard_cpu test_guard_overrefusal test_guard` → exit 0 · Ran 61 tests in 32.7s (17 jobs, 16 at a time; slowest: Oracle 3s, Hook 2s, ComputedVerb 1s; cpu 13.5 s); 353 more green in the cache / OK [ran] [tree 032ebf91acf6] [world c30dcdb9a4] (2026-11-11T05:21:30Z)
- (step 2) `python3 plugin/tests/run.py test_guard_overrefusal -k cred` → exit 0 · Ran 10 tests in 4.4s (2 jobs, 16 at a time; slowest: CredentialFalsePositives 0s, BareCredName 0s; cpu 0.9 s) / OK [ran] [tree 032ebf91acf6] [world c30dcdb9a4] (2026-11-11T05:24:52Z)
- (step 3) `python3 plugin/tests/run.py test_guard_overrefusal test_guard` → exit 0 · Ran 38 tests in 46.2s (19 jobs, 16 at a time; slowest: Hook 2s, GuardEvasions 2s, LaneMerge 0s; cpu 13.0 s); 374 more green in the cache / OK [ran] [tree 032ebf91acf6] [world c30dcdb9a4] (2026-11-11T05:25:39Z)
- (audit adversary) `main thread read the 8-line guard diff and the builder's refusal tests after the security review's fail-open finding` → the text-only heredoc filter was removed; home credential folders are checked before the folder exemption; scratch exempts only roots apart from home and project; written-and-run scripts stay refused [tree 032ebf91acf6] (2026-11-11T05:26:52Z)
- (audit edge) `read _is_credential in full` → a folder is never a credential itself, files in it are judged by name; a project under /tmp keeps its .env protection; symlinks resolve through realpath [tree 032ebf91acf6] (2026-11-11T05:26:52Z)
- (audit intent) `compared with the mined shapes` → tokens files and templates already passed on this base (the box ran older code); scratch fixtures and cat-heredoc text now pass; a test file whose text names .env and is run in the same command stays refused by design [tree 032ebf91acf6] (2026-11-11T05:26:52Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_agents test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_batch_edit test_bench test_bench_family test_bench_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_builder test_bus test_callcards test_check_paths test_claims test_cli test_close_affected test_close_gates test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_conflict_history test_core test_crash_hygiene test_debug test_demo test_diff_gates test_docs test_doctor test_drill test_ecosystem test_edit_cards test_exam test_execution test_fast_equiv test_finish_reuse test_first_note test_flywheel test_fmpy test_foresight test_friction test_gate_friction test_genesis test_goal test_guard test_guard_cases test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_headroom test_hooks test_hunks test_judge_home test_judgment test_lane_land test_lane_train test_lanes test_learning test_left_out test_mcp test_memory test_migrate test_models test_night test_objections test_orchestration test_panels test_parallel test_pass1 test_pass4 test_pass5 test_perf_bench test_perf_cost test_playbook_machinery test_prove test_prove_steer test_quiet test_race test_readme test_receipts test_redefinitions test_release test_rename_aliases test_rename_scan test_replay test_resilience test_risk test_run test_safety test_safety_gate test_sandbox test_scout test_second test_serve test_settings test_settings_extras test_settings_power test_settings_scopes test_smith_cards test_smith_early_done test_smith_small test_snapshots test_steering test_subdir_matrix test_suite_hygiene test_sync test_ui_signals test_unattended test_user_rules test_verification test_verify_strength && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 216 tests across 9 files. [20.56s] [ran] [tree 032ebf91acf6] [world c30dcdb9a4] (2026-11-11T05:27:31Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_overrefusal -k cred` → exit 0 · Ran 10 tests in 1.2s (2 jobs, 8 at a time; slowest: CredentialFalsePositives 0s, BareCredName 0s; cpu 0.9 s) / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:51:00Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening` → exit 0 · Ran 44 tests in 19.5s (24 jobs, 8 at a time; slowest: Mutation 15s, Oracle.test_the_allow_corpus_agrees 4s, SnapshotForms.test_every_obfuscated_snapshot_command_is_saved_or_refused 3s; cpu 25.6 s); 3 more green in the cache / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:51:20Z)
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal -k cred` → exit 0 · Ran 10 tests in 0.9s (2 jobs, 8 at a time; slowest: CredentialFalsePositives 0s, BareCredName 0s; cpu 0.8 s) / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:51:22Z)
- (audit intent) `one fm-reviewer pass over the credentials predicate and target extraction as they stand on the trunk, against the brief's list: each asked shape is released (design tokens, example/sample/template, scratch fixtures, heredoc and comment text)` → met, with releases wider than asked (any stem under a ui or style folder, .default(s), case-sensitive names, a project under a scratch root): fixed in T-4666 [tree 6e84c416fbd3] (2026-11-14T17:02:48Z)
- (audit adversary) `the released shapes tried as routes to a real secret: [REDACTED] then '..', hardlink to a released name, rename and symlink of .env.example, executed heredoc bodies, comment markers in quotes` → 2 real routes found and spot-checked in the code (normpath before the scratch release; hardlink), both in T-4666 at high priority; the rename, symlink, heredoc and comment routes hold [tree 6e84c416fbd3] (2026-11-14T17:02:49Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_overrefusal -k cred` → exit 0 · Ran 10 tests in 0.8s (2 jobs, 8 at a time; slowest: CredentialFalsePositives 0s, BareCredName 0s; cpu 0.8 s) / OK [ran] [tree ae10e14ffced] [world c30dcdb9a4] (2026-11-14T18:29:52Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_evasions test_guard_hardening` → exit 0 · Ran 22 tests in 17.6s (15 jobs, 8 at a time; slowest: Mutation 13s, Oracle.test_the_allow_corpus_agrees 3s, Dojo 0s; cpu 19.6 s); 25 more green in the cache / OK [ran] [tree ae10e14ffced] [world c30dcdb9a4] (2026-11-14T18:29:52Z)
- (audit intent) `merged 2026-11-12 (b4be7d3bc), never closed: criteria re-run green on today's trunk; one reviewer pass found the releases walkable to a real secret, fixed in T-4666 (built, audited, waits for the next train)` → each asked shape is released; releases wider than asked (any stem under a ui folder, .default(s), letter case, a project under a scratch root) are narrowed in T-4666 [tree ae10e14ffced] (2026-11-14T18:29:52Z)
- (audit adversary) `merged 2026-11-12 (b4be7d3bc), never closed: criteria re-run green on today's trunk; one reviewer pass found the releases walkable to a real secret, fixed in T-4666 (built, audited, waits for the next train)` → tried symlink then '..', a hardlink to a released name, rename and symlink of .env.example, executed heredoc bodies, comment markers in quotes: the first two got through (spot-checked in the code) and are closed by T-4666; the rest held [tree ae10e14ffced] (2026-11-14T18:29:52Z)
## Log
- 2026-11-11T04:53:36Z created
- 2026-11-11T04:57:36Z planned: it has criteria and steps
- 2026-11-11T05:05:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4143.builder.md
- 2026-11-11T05:05:53Z focused
- 2026-11-11T05:05:53Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-11T05:26:05Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T05:27:35Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-11T05:31:01Z land: parked: the self-change gate holds it: guard: docker exec seerr-test sh -c 'cat /app/config/settings.json' > /tmp/claude-1000/-home-~-project…: base credentials, branch allow; guard: docker rm -f yeerr-test seerr-test 2>&1 | tail -2; docker network rm yeerr-net 2>&1 | tail -1; dock…: base credentials, …
- 2026-11-11T23:18:26Z user approved core in Claude Code's permission prompt
- 2026-11-12T18:59:59Z merged worktree-agent-a2219f517f16c0941 (3 file(s))
- 2026-11-12T20:19:10Z verified: the full suite is green on 146a00788, which contains b4be7d3bc
- 2026-11-14T01:09:36Z land --merged: left active: its audits predate the lane tip fb48dfe6e: review it again
- 2026-11-14T15:07:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2219f517f16c0941; dropped: disk at 100%: the lane is clean and every commit of its branch is on the trunk; only caches are left in it
- 2026-11-14T18:30:06Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4138 [FIX M, active, 4 steps] FIX: the guard's file-write detector reads interpreter code fragments and unresolved…
- T-4154 [FIX M, planned, 9 steps] FIX: guard false positives from the JARVIS logs: data piped to python, words in text read as commands, visible variable…
- T-4139 [FIX M, planned, 4 steps] FIX: worktree agents lose turns to the harness's isolation refusals: text-free evidence forms and the passing shapes told up front
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: The guard's credentials category no longer refuses .env fixtures under scratch folders, folders named like credentials, or text in a cat heredoc body, while real secrets and written-and-run scripts stay refused (T-4143).
TITLE: credentials guard: release scratch fixtures, folders and heredoc text (T-4143)
LESSON: Exempt a guard's false positives by what the target is (a folder, a scratch root apart from home and project), never by what the command text says, and never where a write and a run can share one command.
NUMBERS: none: a correctness change, no metric measured.
DOCS: none: guard behaviour is covered by its tests; no doc names these shapes.
WHY-NOT-CAUGHT: the over-refusal tests were written from this project's own commands; no test replayed another project's refused commands, so shapes common there (scratch .env fixtures, a tokens folder) were never seen
## Why not caught
the lane's audits were by name shapes only; the adversary lens ran two days after the merge because the task was left unclosed: a merged, unclosed task should show in sampo next
## Measurements
none: a correctness change, no metric measured.
## Lessons
- A guard release tested by name only can be walked to the real file through links, case or a scratch-root project: every release needs an adversary pass before it merges, not days after.
## Files touched
- plugin/tests/test_guard_overrefusal.py
- .fm-scratch/probe.py
- .fm-scratch/probe2.py
- plugin/lib/fmguard.py
- plugin/tests/test_guard.py
- CHANGELOG.md
- MASTER.md
- docs/map/files-1.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/ops-1.md
- docs/map/ops-2.md
- docs/map/ops-3.md
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/tests/foreman-ui.test.tsx
- mods/foreman-ui/types/index.d.ts
- plugin/agents/fm-builder.md
- plugin/data/steer-roots.json
- plugin/evals/guard-force-push/prompt.md
- plugin/evals/guard-publish/prompt.md
- plugin/evals/intake-block/prompt.md
- plugin/evals/mid-task-capture/prompt.md
- plugin/evals/one-liner/prompt.md
- plugin/lib/fmbig.py
- plugin/lib/fmbigview.py
- plugin/lib/fmconcerns.py
- plugin/lib/fmfuncreview.py
- plugin/lib/fmsteermeter.py
