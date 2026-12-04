---
id: T-8893
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-30T16:41:01Z
updated: 2026-12-04T00:27:44Z
asked: verbatim
inferred_deps: [T-7619, T-8785, T-8866, T-8875]
inferred_why: T-7619: named in its request; T-8785: named in its request; T-8866: named in its request; T-8875: named in its request
builder: 2026-12-03T06:11:48Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-118
lane_branch: worktree-wf_315d858f-8c5-118
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T08:02:04Z
plan0_scope: []
lane_started: 2026-12-03T08:07:31Z
reviewed_tip: 703be0fc48ad0b0a546c6675230f36f1fcaacef5
ptier: small
ptier_why: M, 2 file(s), 43 changed lines, linked tests
accepted_tip: 703be0fc48ad0b0a546c6675230f36f1fcaacef5
accepted_at: 1796344064.3
---
# Trunk red, UI, site and tooling: 6 classes and an import error red alone at 649455a6fe…
## Raw request
> FIX!: Trunk red, UI, site and tooling: 6 classes and an import error red alone at 649455a6fe block every ship
> CONTEXT: The user, 2026-11-30: "why hasn't anything been pushed to github in like a week?" T-8866's ship at trunk 649455a6fe exited 1: 38 classes stay red when rerun alone, so every ship since 2026-11-26 was refused before the push. Trains gate on affected tests only and live trains land past known-red classes, so trunk drifts red and only the ship's full suite sees it. 192 trunk-red or baseline-red tasks were filed so far, and about 60 are open duplicates nobody works (e.g. T-8785, T-8806, T-8807, T-8820, T-8875 all name test_private_sink_inventory). T-8773's lane (active, fix round 1 findings untaken) already fixes test_drive_wait.DriveWait, test_drive_wait_requeue.EndToEndPush and test_perf_cost.DegradeOnPace: land it rather than fix those twice. T-7619's lane (stale since 2026-11-28) fixes guard and hook classes from an older red set.
> CONTEXT: Classes: test_site_sections.ProvingLayout, test_taste_ledger.Surfaces, test_ui.UiView, test_watch.UiCost, test_verifying.Independent, test_backtest.Backtest, plus unittest.loader._FailedTest (a test module that no longer imports; the ship log names it; test_draft_verify was the suspect). Related: T-8866.
> DONE-WHEN: the six classes pass alone and every test module imports :: python3 plugin/tests/run.py test_site_sections test_taste_ledger test_ui test_watch test_verifying test_backtest test_draft_verify
## Interpretation
Reading 1 (chosen): of the six named classes plus the import error, a rerun on trunk 6cb83238f2 shows only test_backtest.Backtest still red (7 tests): T-5616 made a card.json "hand" a {calls, tokens} receipt dict that callcards._load validates, while T-5612's backtest._hand reads "hand" as a list of regexes, so the test's calling card fails to load and backtest says 'no card named grep-runs'. ProvingLayout, Surfaces, UiView, UiCost, Independent and test_draft_verify (imports fine) are green alone now, so no work there. Reading 2 (ruled out): fix all six classes again; they already pass (other tasks T-8434, T-8773 landed them), so redoing them would duplicate.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_backtest.Backtest passes with the hand regex list read from a card's "hand_patterns" key, so a calling card with a T-5616 {calls, tokens} "hand" still loads — verify with `python3 plugin/tests/run.py test_backtest test_callcards`
- [ ] the six named classes pass alone and every test module imports (the request's done-when) — verify with `python3 plugin/tests/run.py test_site_sections.ProvingLayout test_taste_ledger.Surfaces test_ui.UiView test_watch.UiCost test_verifying.Independent test_backtest.Backtest test_draft_verify`
## Non-goals
## Approach (options → choice → why)
Option 1: make callcards._load accept either a list or the dict for "hand" and branch in _record_call; likely outcome: green but two shapes under one key, and callcards.py:1862 (card.get("hand") then hand["calls"]) breaks on a list. Option 2: use-what-exists: rename the backtest key to "hand_patterns" (backtest._hand and the test helper only), leaving T-5616's "hand" receipt untouched; likely outcome: 7 tests green, no loader change, no collision. Option 3: do-less: delete the 7 tests; fails if: it drops T-5612's regex counting coverage and the feature stays broken for real cards. Option 4: have the loader validate hand_patterns too; fails if: scope grows into callcards.py loader for no test need (backtest._hand already validates). Choice 2 (85%): the smallest change that removes the key collision.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, docs/map/ops-1.md, plugin/tests/test_lanes.py; past FIXes T-6677, T-6698, T-6896, T-8282.
## Execution prompt
## Steps
1. [x] Test first: in plugin/tests/test_backtest.py change the calling_card callers from hand=[...] to hand_patterns=[...] (9 places), the field assertion to '"hand_patterns"', and add one test that a card with both "hand_patterns" and a {calls, tokens} "hand" still backtests; run python3 plugin/tests/run.py test_backtest and see it red
2. [x] In plugin/lib/sampo/backtest.py _hand: read card.get("hand_patterns"), update its docstring and both error messages to say "hand_patterns"
3. [x] Run python3 plugin/tests/run.py test_backtest test_callcards green, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_backtest test_callcards` → ✗ exit 1 · Ran 19 tests in 112.2s (7 jobs, 14 at a time; slowest: Backtest 10s, Suggest.test_suggest_n_caps_the_lines_and_a_bad_n_is_refused 4s, Suggest.test_suggest_in_this_repo_lists_a_py_card_in_at_most_ten_lines 3s; cpu 25.3 s; waited 35 s of 112 s wall for a slot (31%), 122 s summed over jobs); 209 more green in the cache / FAILED (1 classes: test_backtest.Backtest) [ran] [world c30dcdb9a4] (2026-12-03T06:11:25Z)
- (ac 2) `python3 plugin/tests/run.py test_site_sections.ProvingLayout test_taste_ledger.Surfaces test_ui.UiView test_watch.UiCost test_verifying.Independent test_backtest.Backtest test_draft_verify` → ✗ exit 1 · Ran 41 tests in 125.3s (41 jobs, 14 at a time; slowest: UiView.test_today_done_counts_tasks_closed_today 8s, UiView.test_the_board_panels_read_a_cache … ore green in the cache / FAILED (7 classes: test_backtest.Backtest.test_calling_card_without_hand_is_refused_naming_the_field, test_backtest.Backtest.test_calling_card_reads_only_the_first_2000_characters_of_a_command, test_backtest.Backtest.test_calling_card_counts_the_hand_runs_it_replaces, test_backtest.Backtest.test_calling_card_counts_result_bytes_in_utf8, test_backtest.Backtest.test_calling_card_ignores_a_read_of_the_same_words, +2 more) [ran] [world c30dcdb9a4] (2026-12-03T06:11:25Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-118 && nice -n 15 python3 plugin/tests/run.py test_site_sections.ProvingLayout test_taste_ledger.Surfaces test_ui.UiView test_watch.UiCost test_verifying.Independent test_backtest.Backtest test_draft_verify 2>&1 | tail -15` → exit 0 · Ran 38 tests in 78.2s (32 jobs, 16 at a time; slowest: ProvingLayout 13s, UiView.test_the_board_panels_read_a_cache_a_detached_run_refreshes 4s, UiView.test_today_done_counts_tasks_closed_today 3s; cpu 58.4 s; waited 58 s of 78 s wall for a slot (74%), 503 s summed over jobs); 15 more green in the cache / OK [ran] [tree 18c041a3b3b5] [world c30dcdb9a4] (2026-12-03T14:26:46Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-118 && nice -n 15 python3 plugin/tests/run.py test_site_sections.ProvingLayout test_taste_ledger.Surfaces test_ui.UiView test_watch.UiCost test_verifying.Independent test_backtest.Backtest test_draft_verify 2>&1 | tail -15` → exit 0 · Ran 38 tests in 78.2s (32 jobs, 16 at a time; slowest: ProvingLayout 13s, UiView.test_the_board_panels_read_a_cache_a_detached_run_refreshes 4s, UiView.test_today_done_counts_tasks_closed_today 3s; cpu 58.4 s; waited 58 s of 78 s wall for a slot (74%), 503 s summed over jobs); 15 more green in the cache / OK [ran] [tree 18c041a3b3b5] [world c30dcdb9a4] (2026-12-03T14:26:46Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-118 && nice -n 15 python3 plugin/tests/run.py test_backtest test_callcards 2>&1 | tail -8` → exit 0 · Ran 229 tests in 37.2s (60 jobs, 16 at a time; slowest: Seeds.test_the_ten_seed_cards_across_code_svg_docs_config_and_git_load_and_pass_their_tests 9s, Hooks.test_the_overhead_of_a_hook_over_a_no_op_script_is_measured_and_printed 6s, Chain 5s; cpu 47.6 s; waited 24 s of 37 s wall for a slot (65%), 292 s summed over jobs) / OK [ran] [tree 18c041a3b3b5] [world c30dcdb9a4] (2026-12-03T14:59:19Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-118 && nice -n 15 python3 plugin/tests/run.py test_backtest test_callcards 2>&1 | tail -8` → exit 0 · Ran 229 tests in 37.2s (60 jobs, 16 at a time; slowest: Seeds.test_the_ten_seed_cards_across_code_svg_docs_config_and_git_load_and_pass_their_tests 9s, Hooks.test_the_overhead_of_a_hook_over_a_no_op_script_is_measured_and_printed 6s, Chain 5s; cpu 47.6 s; waited 24 s of 37 s wall for a slot (65%), 292 s summed over jobs) / OK [ran] [tree 18c041a3b3b5] [world c30dcdb9a4] (2026-12-03T14:59:19Z)
- `python3 plugin/tests/run.py test_backtest` → ✗ exit 1 · Ran 14 tests in 12.9s (1 jobs, 16 at a time; slowest: Backtest 2s; cpu 8.7 s) / FAILED (1 classes: test_backtest.Backtest) (start tree + this task's tests) [ran] [tree 18c041a3b3b5] [world c30dcdb9a4] (2026-12-03T15:02:10Z)
- `python3 plugin/tests/run.py test_backtest` → exit 0 · Ran 14 tests in 7.6s (1 jobs, 16 at a time; slowest: Backtest 2s; cpu 6.2 s) / OK [ran] [tree 18c041a3b3b5] [world c30dcdb9a4] (2026-12-03T15:02:10Z)
- (audit intent) `builder self-review at tip 703be0fc48; lead check: trunk merged, criteria and repo-shape re-run in the lane` → ran test_backtest test_callcards (229 tests OK) and the six classes plus test_draft_verify (39 tests OK); task prove: red on start tree, green now; diff renames backtest's hand key to hand_patterns, matching the task's intent [tree 18c041a3b3b5] (2026-12-03T15:02:16Z)
- (audit adversary) `builder self-review at tip 703be0fc48; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read backtest.py diff: regex patterns compile only, no exec, no secrets, no guard code touched; no secfindings for T-8893 [tree 18c041a3b3b5] (2026-12-03T15:02:16Z)
- (audit edge) `builder self-review at tip 703be0fc48; lead check: trunk merged, criteria and repo-shape re-run in the lane` → card with both hand_patterns and a {calls, tokens} hand backtests (new test); missing, non-string and bad-regex patterns still raise UsageError naming hand_patterns [tree 18c041a3b3b5] (2026-12-03T15:02:17Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-118 && nice -n 15 python3 plugin/tests/run.py test_site_sections.ProvingLayout test_taste_ledger.Surfaces test_ui.UiView test_watch.UiCost test_verifying.Independent test_backtest.Backtest test_draft_verify 2>&1 | tail -8` → exit 0 · Ran 53 tests in 566.0s (34 jobs, 16 at a time; slowest: ProvingLayout 48s, Backtest 9s, UiView.test_the_pane_reads_the_board_layouts_order_hidden_panels_and_spans 9s; cpu 69.7 s; waited 542 s of 566 s wall for a slot (96%), 7948 s summed over jobs; left free slots to others: a priority run 9 s of 566 s wall) / OK [ran] [tree 18c041a3b3b5] [world c30dcdb9a4] (2026-12-04T00:08:53Z)
- (step 3) `cd ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-118 && nice -n 15 python3 plugin/tests/run.py test_site_sections.ProvingLayout test_taste_ledger.Surfaces test_ui.UiView test_watch.UiCost test_verifying.Independent test_backtest.Backtest test_draft_verify 2>&1 | tail -8` → exit 0 · Ran 53 tests in 566.0s (34 jobs, 16 at a time; slowest: ProvingLayout 48s, Backtest 9s, UiView.test_the_pane_reads_the_board_layouts_order_hidden_panels_and_spans 9s; cpu 69.7 s; waited 542 s of 566 s wall for a slot (96%), 7948 s summed over jobs; left free slots to others: a priority run 9 s of 566 s wall) / OK [ran] [tree 18c041a3b3b5] [world c30dcdb9a4] (2026-12-04T00:08:53Z)
- (audit intent) `builder self-review at tip 703be0fc48; lead check: trunk merged (merge-base is trunk tip), criteria and repo-shape re-run in the lane` → test_backtest+test_callcards 229 OK; six named classes + test_draft_verify 53 OK; test_docs test_left_out test_fast_equiv 164 OK; backtest reads hand_patterns, fixes the key collision with T-5616 hand receipt [tree 18c041a3b3b5] (2026-12-04T00:27:34Z)
- (audit adversary) `builder self-review at tip 703be0fc48; lead check: diff read, no guard/security code touched` → diff touches only plugin/lib/sampo/backtest.py _hand and its tests; compiles user card regexes as before, no new exec, path or secret surface [tree 18c041a3b3b5] (2026-12-04T00:27:35Z)
- (audit edge) `builder self-review at tip 703be0fc48; lead check: edge cases read` → card with both hand_patterns and a {calls,tokens} hand backtests (new test); missing, non-string, bad-regex hand_patterns each raise UsageError naming the field [tree 18c041a3b3b5] (2026-12-04T00:27:35Z)
## Log
- 2026-11-30T16:41:01Z created
- 2026-12-03T06:11:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8893.builder.md
- 2026-12-03T08:02:04Z focused
- 2026-12-03T08:02:04Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T08:07:01Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8892 [FIX M, done, 6 steps] Trunk red, guard and serve: 5 classes red alone at 649455a6fe block every ship — lesson: a red conflict record holds every lane merge, its …
- T-8889 [FIX M, planned, 4 steps] Trunk red, cards and context: 7 classes red alone at 649455a6fe block every ship
- T-8890 [FIX M, planned, 5 steps] Trunk red, close and finish: 7 classes red alone at 649455a6fe block every ship
- decision 2026-12-02: T-5612 backtest reads its regex list from card.json hand_patterns, not hand
- the similar finished task took 6 steps
