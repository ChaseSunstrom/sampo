---
id: T-4920
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-17T19:17:46Z
updated: 2026-11-19T15:31:40Z
builder_model: haiku
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 64
predict_attempts: 1
plan0_at: 2026-11-17T19:18:50Z
plan0_scope: []
builder_returned: 2026-11-17T19:50:26Z
inferred_deps: [T-4838]
inferred_why: T-4838: named in its request
group: calling-card authoring loop
lane_stop: merged 2026-11-18T17:20:05Z
lane_verified: 251a6489331613461056c421a1019e5bf83850e5
verified: strong
unproven: [docs]
---
# T-4838 part B: cardmine turns pick misses, failed bench scenarios, repeated fixes and repeated tool-call sequences into card requests
## Raw request
> T-4838 part B: cardmine turns pick misses, failed bench scenarios, repeated fixes and repeated tool-call sequences into card requests
## Interpretation
Reading 1 (chosen): mine Sampo's own records for work that repeats, so each repeat becomes a request a card writer can take, carrying counts and shapes only. Reading 2 (ruled out): mine transcripts for prompts and code to copy into requests: requests must hold aggregates only (no transcript text, file contents or secrets), so the raw words never leave their records.
## Assumptions (confidence)
## Acceptance criteria
- [x] a new cardmine.py reads Sampo's own records (requests.jsonl misses, bench rows that failed, closed FIX tasks whose fixes repeat, tool-call sequences that repeat across sessions in the ledger) and writes card requests {source, title, why, count, examples-as-aggregates}: never transcript or prompt text, file contents or secrets, only counts, verbs, tool names and file kinds — verify with `python3 plugin/tests/run.py test_cardmine`
- [x] requests are deduplicated against existing cards (rank above LEXICAL_FLOOR means covered) and against open requests (same normalized title or a near-identical token set), so a second mine run adds nothing new — verify with `python3 plugin/tests/run.py test_cardmine -k dedupe`
## Non-goals
## Approach (options → choice → why)
1) use what exists: one reader per source (callcards.requests_path misses, callcards.bench_rows failures, closed FIX briefs grouped by normalized title tokens, the ledger's tool events grouped into repeated n-grams of tool names) feeding one writer to requests.jsonl with a source field, dedupe by callcards.rank against cards and by token-set overlap against open requests — likely outcome: a pure mine() with fixtures per source. 2) do less: misses only — fails if: the AC names four sources and misses alone never see repeated fixes or sequences. 3) a local model clusters the records into requests — fails if: the first version needs determinism and aggregates-only proofs; a model step can name clusters later. Choice 1 (85%): deterministic, testable per source, cheap.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in test_cardmine: each source yields a request from a fixture, aggregates only (a planted secret and prompt text never reach a request), dedupe against cards and open requests, a second run adds none
2. [x] cardmine.py: mine(p) with one reader per source and one writer to state/callcards/requests.jsonl (a source field); docs/map line
## Resume here
<!-- auto -->
- 2026-11-17T19:23:25Z step 2/2: cardmine.py: mine(p) with one reader per source and one writer to state/callcards/requests.jsonl (a source field); docs/map line
- git: worktree-agent-a84341f1d34347ca5; 2 uncommitted: plugin/lib/sampo/cardmine.py, plugin/tests/test_cardmine.py
- touched since last checkpoint: plugin/tests/test_cardmine.py, plugin/lib/sampo/cardmine.py
## Docs impact
MASTER.md bullet and docs/map/files-lib-4.md line for fmcardmine
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cardmine` → ✗ exit 1 · File "~/.claude/foreman/.claude/worktrees/agent-a84341f1d34347ca5/plugin/tests/test_cardmine.py", line 85, in mine / return cardmine.mine [ran] [tree b3745a73da4a] [world c30dcdb9a4] (2026-11-17T19:24:19Z)
- (ac 1) `python3 plugin/tests/run.py test_cardmine 2>&1 | head -120` → ✗ exit 1 · Ran 23 tests in 3.0s (3 jobs, 8 at a time; slowest: Dedupe 0s, Sources 0s, Aggregates 0s; cpu 2.1 s) / FAILED (3 classes: test_cardmine.Sources, test_cardmine.Dedupe, test_cardmine.Aggregates) [ran] [tree 149af7d1d045] [world c30dcdb9a4] (2026-11-17T19:24:28Z)
- (ac 1) `python3 plugin/tests/run.py test_cardmine 2>&1 | head -80` → ✗ exit 1 · Ran 23 tests in 9.4s (3 jobs, 8 at a time; slowest: Dedupe 1s, Sources 0s, Aggregates 0s; cpu 5.0 s) / FAILED (1 classes: test_cardmine.Dedupe) [ran] [tree 981b7d9fc32b] [world c30dcdb9a4] (2026-11-17T19:25:29Z)
- (ac 1) `python3 plugin/tests/run.py test_cardmine 2>&1 | tail -20` → ✗ exit 1 · Ran 9 tests in 2.2s (1 jobs, 8 at a time; slowest: Dedupe 0s; cpu 1.7 s); 14 more green in the cache / FAILED (1 classes: test_cardmine.Dedupe) [ran] [tree 8b0cf71c8c41] [world c30dcdb9a4] (2026-11-17T19:25:40Z)
- (ac 1) `python3 plugin/tests/run.py test_cardmine 2>&1 | tail -8` → exit 0 · Ran 9 tests in 4.9s (1 jobs, 8 at a time; slowest: Dedupe 0s; cpu 3.6 s); 14 more green in the cache / OK [ran] [tree 1da45da2417e] [world c30dcdb9a4] (2026-11-17T19:25:47Z)
- (step 2) `python3 plugin/tests/run.py test_cardmine 2>&1 | tail -8` → exit 0 · Ran 9 tests in 4.9s (1 jobs, 8 at a time; slowest: Dedupe 0s; cpu 3.6 s); 14 more green in the cache / OK [ran] [tree 1da45da2417e] [world c30dcdb9a4] (2026-11-17T19:25:47Z)
- (step 1) `python3 plugin/tests/run.py test_cardmine -k Sources` → exit 0 · Ran 10 tests in 0.9s (1 jobs, 8 at a time; slowest: Sources 0s; cpu 0.8 s) / OK [ran] [tree c0ebbfa20794] [world c30dcdb9a4] (2026-11-17T19:26:23Z)
- (step 2) `python3 plugin/tests/run.py test_cardmine -k dedupe` → exit 0 · Ran 9 tests in 0.9s (1 jobs, 8 at a time; slowest: Dedupe 0s; cpu 0.7 s) / OK [ran] [tree c0ebbfa20794] [world c30dcdb9a4] (2026-11-17T19:26:24Z)
- (ac 1) `python3 plugin/tests/run.py test_cardmine 2>&1 | tail -50` → exit 0 · Ran 30 tests in 5.4s (3 jobs, 8 at a time; slowest: Dedupe 0s, Aggregates 0s, Sources 0s; cpu 4.2 s) / OK [ran] [tree 932bf8cdad60] [world c30dcdb9a4] (2026-11-17T19:41:57Z)
- (step 2) `python3 plugin/tests/run.py test_cardmine` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 30 more green in the cache / OK [ran] [tree 7bb72b771bc7] [world c30dcdb9a4] (2026-11-17T19:45:29Z)
- (audit intent) `read the diff against part B of the T-4838 split` → four sources mined as aggregates, keyed dedupe, cards and open requests checked, bounded reads [tree 7bb72b771bc7] (2026-11-17T19:51:14Z)
- (audit adversary) `fm-reviewer pass on planted bench and request rows` → failure class and kind allowlisted against louhi's sets (planted values become unknown, tested); only the cards-on arm counts [tree 7bb72b771bc7] (2026-11-17T19:51:14Z)
- (audit edge) `two fix clusters with one verb and kind, keyless old rows, a busy lock` → both clusters filed by key; keyless rows match by title; LockTimeout returns added [] with a reason, tested [tree 7bb72b771bc7] (2026-11-17T19:51:14Z)
- (audit maintainer) `one key per source, coverage at the same floor as pick` → tests pin card_dirs to their own cards so shipped cards don't shift results [tree 7bb72b771bc7] (2026-11-17T19:51:14Z)
- (audit operator) `file growth and read cost` → requests.jsonl read by bounded tail, events streamed; TOP 10 candidates per source per run [tree 7bb72b771bc7] (2026-11-17T19:51:14Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_hooks test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cardmine test_cloned_config test_close_fields_tail test_close_gates test_code test_code_hardening test_context_tax test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_fast_equiv test_find test_finish_refusal_round test_firewall test_followups test_foresight test_gatemap test_genesis test_goal test_hand_close_covered test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_map_room test_mcp test_models test_moons_scale test_parallel test_pause_both test_pause_owner test_profile test_prompt_lock test_proof test_prove test_racemetrics test_readme test_recover test_redefinitions test_relate test_release test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run test_run_cache test_runtime test_sampo_spelling test_scaffold test_scout test_second test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_survey test_snapshots test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_ui_signals test_unattended test_visibility test_wants_hardening && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_lanes.PostMergeVerify / run.py: stopped at its deadline [ran] [tree 7bb72b771bc7] [world c30dcdb9a4] (2026-11-17T20:18:45Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_family test_bench_hooks test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cardmine test_cloned_config test_close_fields_tail test_close_gates test_code test_code_bytecode test_code_carry test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_restart test_code_skills test_code_tui test_code_window test_code_worker test_code_write_hygiene test_context_tax test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_find test_finish_refusal_round test_firewall test_followups test_foresight test_foresight_drop_field test_gatemap test_genesis test_goal test_hand_close_covered test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_map_room test_mcp test_models test_moons_scale test_parallel test_pause_both test_pause_owner test_profile test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_racemetrics test_readme test_recover test_redefinitions test_relate test_release test_release_py test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run test_run_cache test_runtime test_sampo_spelling test_scaffold test_scout test_second test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_survey test_snapshots test_spar test_stale test_stale_git_lock test_suite_hygiene test_sync test_tidy test_tool_taint test_ui_signals test_unattended test_visibility test_wants_hardening && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 (timed out after 1509.92s) · FM-COST golden pane=7.3 band=2.7 tall=6.7 / timed out after 1509.92s [ran] [tree 7bb72b771bc7] [world c30dcdb9a4] (2026-11-17T20:44:04Z)
- (ac 1) `python3 plugin/tests/run.py test_cardmine` → exit 0 · Ran 18 tests in 4.3s (2 jobs, 8 at a time; slowest: Dedupe 0s, Aggregates 0s; cpu 3.7 s); 12 more green in the cache / OK [ran] [tree 8a9e723f08df] [world c30dcdb9a4] (2026-11-18T18:23:05Z)
- (ac 2) `python3 plugin/tests/run.py test_cardmine -k dedupe` → exit 0 · Ran 13 tests in 1.1s (1 jobs, 8 at a time; slowest: Dedupe 0s; cpu 0.8 s) / OK [ran] [tree 8a9e723f08df] [world c30dcdb9a4] (2026-11-18T18:23:05Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 8a9e723f08df] [world c30dcdb9a4] (2026-11-18T18:23:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 30eaba672)` → as recorded before the merge, after lane tip 30eaba672 [tree 8a9e723f08df] (2026-11-18T18:23:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 30eaba672)` → as recorded before the merge, after lane tip 30eaba672 [tree 8a9e723f08df] (2026-11-18T18:23:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 30eaba672)` → as recorded before the merge, after lane tip 30eaba672 [tree 8a9e723f08df] (2026-11-18T18:23:05Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 30eaba672)` → as recorded before the merge, after lane tip 30eaba672 [tree 8a9e723f08df] (2026-11-18T18:23:05Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 30eaba672)` → as recorded before the merge, after lane tip 30eaba672 [tree 8a9e723f08df] (2026-11-18T18:23:05Z)
## Log
- 2026-11-17T19:17:46Z created
- 2026-11-17T19:18:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4920.builder.md
- 2026-11-17T19:18:50Z focused
- 2026-11-17T19:18:50Z predicted from its closes: 64 min, 1 attempt(s)
- 2026-11-17T19:30:29Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-17T19:50:27Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-17T19:51:15Z check started on 30eaba672 (pid 3027040, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4920.log)
- 2026-11-17T19:55:12Z repo-shape modules green on 30eaba672: the check runs the rest without the classes
- 2026-11-17T19:55:12Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-17T20:18:46Z check started on 30eaba672 (pid 4087987, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4920.log)
- 2026-11-17T20:44:05Z check cut off 2x on 30eaba672: stopped at its deadline (1509.92 s): 389 of 389 classes ran; rerun with a larger one: sampo check --affected --timeout 1200 --hold --evidence T-4920 (its output: ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4920.log)
- 2026-11-18T17:20:05Z merged worktree-agent-a84341f1d34347ca5 in merge train
- 2026-11-18T17:46:20Z verified: the full suite is green on 63e4ad8b3, which contains 251a64893
- 2026-11-18T18:23:21Z done
- 2026-11-18T18:23:25Z committed dd99987ca (1 file)
- 2026-11-19T15:31:40Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a84341f1d34347ca5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4838 [FEATURE L, planned, 5 steps] T-3157 part 4: the calling-card authoring loop: card requests (pick misses, failed bench scenarios, repeated fixes and tool-call seq…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-10-30: The Genesis line and the exam_scorecard MCP tool show the held-out scorecard to sessions: aggregate N/M pass on the shared line, per-capability coun…
## Close fields
CHANGELOG: Card requests are now mined from Sampo's own records (pick misses, failed bench rows on the cards-on arm, repeated closed FIX tasks, tool sequences repeated across sessions) as aggregates only, deduplicated by a stable key, by cards and by open requests, so a second run adds nothing (T-4920).
TITLE: cardmine: card requests from Sampo's own records (T-4920)
LESSON: Give a dedupe a stable identity key stored on the row. Normalizing a title can erase the part that tells two items apart, so they look identical and the second is dropped.
NUMBERS: none: a new library module, no metric measured
DOCS: MASTER.md bullet and docs/map/files-lib-4.md line for fmcardmine
WHY-NOT-CAUGHT: none: the first test set had only two fix clusters with different verbs and kinds, so the shared-title collision was never exercised.
## Measurements
none: a new library module, no metric measured
## Why not caught
none: the first test set had only two fix clusters with different verbs and kinds, so the shared-title collision was never exercised.
## Lessons
- Give a dedupe a stable identity key stored on the row. Normalizing a title can erase the part that tells two items apart, so they look identical and the second is dropped.
## Files touched
- plugin/tests/test_cardmine.py
- plugin/lib/sampo/cardmine.py
- .fm-scratch/dbg.py
- plugin/lib/fmcardmine.py
- MASTER.md
- docs/map/files-lib-4.md
