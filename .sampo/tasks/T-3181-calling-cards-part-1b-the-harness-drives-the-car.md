---
id: T-3181
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-05T08:37:54Z
updated: 2026-11-25T15:20:25Z
builder_model: haiku
base: 6d6084fffef12015fde69607cdced54cdfe414dc
base_tree: 281b9f00f686f147f55b9b5686c3a7921a29d74c
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-05T20:57:44Z
plan0_scope: []
recoveries: [uncommitted@2026-11-06T03:46:39Z]
builder_returned: 2026-11-06T07:36:59Z
lane_stop: merged 2026-11-08T04:44:07Z
lane_verified: dc198871b4e81fb8e6704637a5f5e69d929a2a6f
verified: ok
unproven: [data, docs, infra, meaning, typed, ui-unshot]
---
# Calling cards part 1b: the harness drives the cards, not the model: before the first turn Sampo runs the read cards a task needs (failing frame, outline, callers) and puts their facts in the prompt; a failure signature picks a fix card Sampo applies with the model filling only its open slot; and done is refused while verify is red with no edit (T-3157, after the T-3160 pilot)
## Raw request
> Calling cards part 1b: the harness drives the cards, not the model: before the first turn Sampo runs the read cards a task needs (failing frame, outline, callers) and puts their facts in the prompt; a failure signature picks a fix card Sampo applies with the model filling only its open slot; and done is refused while verify is red with no edit (T-3157, after the T-3160 pilot)
## Interpretation
Reading 1 (chosen): the T-3160 pilot showed the 27B rarely calls a card (1 of 10) and often stops early (1/10 passes either way); so Sampo, not the model, decides when a card runs: read cards from the plan's targets and the failing test, fix cards from the failure signature, the model answering one narrow structured question per card. Reading 2: better card descriptions so the model calls them; rejected: the pilot's runs mostly never reached a choice.
## Assumptions (confidence)
## Acceptance criteria
- [x] Before Smith's first turn on a task with a failing check, Sampo runs the failing-frame and outline cards on the files the frame names and puts their facts in the prompt; a failure whose signature matches a fix card is applied by Sampo with the model filling only the card's open slot under a JSON schema — verify with `python3 plugin/tests/run.py test_smith_cards`
- [x] research/callcards/slice.md gains a paired 10-scenario pilot of harness-driven cards against plain fm code on the same local model; 'proven' only when cards win by the sign test over 40 pairs, else 'not proven' with what failed — verify with `test -s research/callcards/slice.md`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: T-3160's runner, cards and bench (merged first), Smith's plan step and turn loop, and T-3180's refusal of early done; likely outcome: facts in the prompt and applied fixes without the model choosing. fails if: the plan's targets are wrong (then read cards on the failing test's frame only). 2) Do less: only the early-done refusal (T-3180); fails if: the model still can't find the code. 3) A bigger model per step; fails if: it gives up on the small-model goal. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests: read cards run before turn 1; a matched fix card is applied with one model slot
2. [x] the harness-driven card step in Smith
3. [x] the paired pilot, then 40 pairs if it shows a gain
## Resume here
<!-- auto -->
- 2026-11-06T07:11:47Z steps 3/3 done
- git: worktree-agent-a58c52b8f814ca4ca; 0 uncommitted
## Docs impact
research/callcards/slice.md gains the part 1b pilot and verdict; rows in research/callcards/t3181-pilot.jsonl.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_smith_cards 2>&1 | tail -60` → ✗ exit 1 · Ran 12 tests in 16.6s (8 jobs, 16 at a time; slowest: Harness 15s, Cards.test_a_native_card_call_changes_the_file_and_the_model_reads_its_diff 8s, Cards.test_the_json_action_path_calls_a_read_card 7s) (ran] (tree 670d4a50435a] (world 2f1906870a] (2026-11-05T21:02:03Z)
- (step 1) `python3 plugin/tests/run.py test_smith_cards` → ✗ exit 1 · Ran 12 tests in 3.4s (12 jobs, 16 at a time; slowest: Cards.test_a_native_card_call_changes_the_file_and_the_model_reads_its_diff 3s, Cards.test_the_json_action_path_calls_a_read_card 2s, Cards.test_a (ran] (tree 670d4a50435a] (world 2f1906870a] (2026-11-05T21:02:09Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_cards 2>&1 | tail -80` → ✗ exit 1 · Ran 73 tests in 4.1s (12 jobs, 16 at a time; slowest: Cards.test_a_native_card_call_changes_the_file_and_the_model_reads_its_diff 3s, Cards.test_the_json_action_path_calls_a_read_card 3s, Cards.test_a (ran] (tree 410b4f5c9ec0] (world 2f1906870a] (2026-11-05T21:03:48Z)
- (step 2) `python3 plugin/tests/run.py test_smith_cards` → exit 0 · Ran 12 tests in 4.2s (12 jobs, 16 at a time; slowest: Harness.test_a_matched_fix_card_is_applied_and_the_model_fills_one_schema_slot 4s, Cards.test_a_native_card_call_changes_the_file_and_the_model_re (ran] (tree e6830635125d] (world 2f1906870a] (2026-11-05T21:05:46Z)
- (step 1) `nice python3 plugin/tests/run.py test_smith_cards` → exit 0 · Ran 12 tests in 10.1s (12 jobs, 16 at a time; slowest: Cards.test_a_native_card_call_changes_the_file_and_the_model_reads_its_diff 9s, Harness.test_a_matched_fix_card_is_applied_and_the_model_fills_on (ran] (tree 020488b5f35e] (world 2f1906870a] (2026-11-05T23:59:33Z)
- (step 2) `nice python3 plugin/tests/run.py test_callcards` → exit 0 · Ran 51 tests in 11.5s (9 jobs, 16 at a time; slowest: Apply 10s, Confinement 10s, Calls 8s) / OK (ran] (tree 020488b5f35e] (world 2f1906870a] (2026-11-05T23:59:47Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_audit test_board_surfaces test_brainstorm_skill test_budget test_callcards test_clean_helpers test_cli test_code_close_scaffold test_code_hardening test_code_worker test_cognition test_core test_docs test_doctor test_ecosystem test_find test_goal test_hooks test_ideas test_ideation test_kalevala test_knowledge test_lake test_learning2 test_left_out test_loop test_mcp test_models test_moons_scale test_night test_outcomes test_outside test_page test_panic test_portability test_proof test_recall test_reliability_tools test_rename_scan test_research test_research_rigor test_roles test_safety test_scout test_second test_site test_site_sections test_smith_cards test_sync test_tidy test_trust test_ui test_verbs_nopipe test_verifier && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2172 tests in 262.7s (723 jobs, 16 at a time; slowest: Recall 91s, TaskLifecycle 82s, Survival 79s) / FAILED (1 classes: test_ui.UiView) (ran] (tree d1bc55d37085] (world 2f1906870a] (2026-11-06T00:04:14Z)
- (step 2) `nice python3 plugin/tests/run.py test_ui` → exit 0 · Ran 58 tests in 9.7s (35 jobs, 16 at a time; slowest: UiView.test_today_done_counts_tasks_closed_today 8s, UiView.test_unproven_count_and_top_kind_ride_in_the_view_model 7s, UiView.test_closed_tasks_a (ran] (tree b9665f71c866] (world 2f1906870a] (2026-11-06T00:06:38Z)
- (step 3) `test -s research/callcards/slice.md` → exit 0 · (no output) (ran] (tree e7cc39615aff] (world 2f1906870a] (2026-11-06T05:59:01Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_audit test_board_surfaces test_brainstorm_skill test_budget test_callcards test_clean_helpers test_cli test_code_close_scaffold test_code_hardening test_code_worker test_cognition test_core test_docs test_doctor test_ecosystem test_find test_goal test_hooks test_ideas test_ideation test_kalevala test_knowledge test_lake test_learning2 test_left_out test_loop test_mcp test_models test_moons_scale test_night test_outcomes test_outside test_page test_panic test_portability test_proof test_recall test_reliability_tools test_rename_scan test_research test_research_rigor test_roles test_safety test_scout test_second test_site test_site_sections test_smith_cards test_sync test_tidy test_trust test_ui test_verbs_nopipe test_verifier && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2196 tests in 1697.6s (700 jobs, 2 at a time; slowest: TaskLifecycle 227s, Proof 180s, Harness.test_a_matched_fix_card_is_applied_and_the_model_fills_one_schema_slot 98s) / FAILED (1 classes: test (ran] (tree e7cc39615aff] (world 2f1906870a] (2026-11-06T06:32:14Z)
- (step 2) `python3 plugin/tests/run.py test_smith_cards` → exit 0 · Ran 20 tests in 7.6s (19 jobs, 16 at a time; slowest: Harness.test_a_method_is_fixed_by_its_dotted_name_not_a_same_named_module_function 7s, Harness.test_a_matched_fix_card_is_applied_and_the_model_fi [ran] [tree 91de11b184f6] [world 2f1906870a] (2026-11-06T07:20:58Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_audit test_board_surfaces test_brainstorm_skill test_budget test_callcards test_clean_helpers test_cli test_code_close_scaffold test_code_hardening test_code_worker test_cognition test_core test_docs test_doctor test_ecosystem test_find test_goal test_hooks test_ideas test_ideation test_kalevala test_knowledge test_lake test_learning2 test_left_out test_loop test_mcp test_models test_moons_scale test_night test_outcomes test_outside test_page test_panic test_portability test_proof test_recall test_reliability_tools test_rename_scan test_research test_research_rigor test_roles test_safety test_scout test_second test_site test_site_sections test_smith_cards test_sync test_tidy test_trust test_ui test_verbs_nopipe test_verifier && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2204 tests in 760.0s (1285 jobs, 2 at a time; slowest: FindRenders 33s, KalevalaStep 20s, Scout.test_dry_writes_nothing_and_never_refreshes_sources 16s) / FAILED (1 classes: test_doctor.Checks) [ran] [tree 91de11b184f6] [world 2f1906870a] (2026-11-06T07:33:41Z)
- (audit intent) `read git diff dc198871b^1 dc198871b (smith.py harness/harness_call/harness_fix/harness_revert, callcards.harness_enabled, py-none-guard card, test_smith_cards +147, slice.md part 1b, t3181-pilot.jsonl): pre-turn read cards and matched-fix application exist; the 30-pair pilot verdict is recorded honestly as not proven (cards on 4 vs off 3), so the harness is opt-in via SAMPO_CARDS=on` → verified: criteria met, verdict honest [tree 5c36e2e359fd] (2026-11-08T17:57:50Z)
- (audit edge) `checked smith.harness: no failing check means no-op, read-only run gets read cards only, model or OSError mid-step reverts (harness_revert) and keeps nothing half-done; a fix is kept only when strictly fewer criteria fail; _off_limits blocks test files and the verify target; _enclosing handles unparsable or >2 MiB files returning (None,None)` → clean: no wrong-result path found; known ceiling noted in code (only the card's input path is saved for undo) [tree 5c36e2e359fd] (2026-11-08T17:57:50Z)
- (audit adversary) `tried a failing frame naming a test file, a verify-run file, and an oversize/non-Python file against harness_fix/_off_limits/_enclosing: all refused before any edit; the edit goes through the card Session guard, model output only fills one slot under a schema, no shell or network added` → clean: held [tree 5c36e2e359fd] (2026-11-08T17:57:51Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_cards` → exit 0 · Ran 20 tests in 7.8s (14 jobs, 16 at a time; slowest: Cards 6s, Harness.test_a_matched_fix_card_is_applied_and_the_model_fills_one_schema_slot 2s, Harness.test_a_method_is_fixed_by_its_dotted_name_not [ran] [tree 277cafd61173] [world 3c28630d6b] (2026-11-08T20:14:58Z)
- (ac 2) `test -s research/callcards/slice.md` → exit 0 · (no output) [ran] [tree 277cafd61173] [world 3c28630d6b] (2026-11-08T20:14:58Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 277cafd61173] [world 3c28630d6b] (2026-11-08T20:14:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b4f25e038)` → as recorded before the merge, after lane tip b4f25e038 [tree 277cafd61173] (2026-11-08T20:14:58Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b4f25e038)` → as recorded before the merge, after lane tip b4f25e038 [tree 277cafd61173] (2026-11-08T20:14:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b4f25e038)` → as recorded before the merge, after lane tip b4f25e038 [tree 277cafd61173] (2026-11-08T20:14:58Z)
## Log
- 2026-11-05T08:37:54Z created
- 2026-11-05T08:37:56Z blocked: after T-3160's slice merges (review running) and T-3180 (early done refused)
- 2026-11-05T17:52:08Z unblocked
- 2026-11-05T20:57:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3181.builder.md
- 2026-11-05T20:57:43Z focused
- 2026-11-05T20:57:44Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-05T23:57:05Z focused
- 2026-11-06T03:46:39Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a615cb8d3c1e381e4 removed, work kept on worktree-agent-a615cb8d3c1e381e4 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-06T03:46:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3181.builder.md
- 2026-11-06T03:47:04Z focused
- 2026-11-06T07:12:46Z focused
- 2026-11-08T04:44:07Z merged worktree-agent-a58c52b8f814ca4ca in merge train
- 2026-11-08T04:45:18Z verified: the full suite is green on dc198871b, which contains dc198871b
- 2026-11-08T17:57:51Z close-prep: fresh intent, edge, adversary audits; evidence per step and close fields already present
- 2026-11-08T20:19:09Z done
- 2026-11-08T20:19:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a58c52b8f814ca4ca
- 2026-11-25T15:20:24Z set priority=urgent
- 2026-11-25T15:20:25Z steer (user 2026-11-25, 'are they even being used yet?'): measured: 123 calling cards, 32 calls ever, all on 2026-11-22, none since, none by a builder; stack cards 4 of 1227 used. Done when calls.jsonl shows via=builder rows on most lanes and a builder's turns/tokens drop vs the lanes before.
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3160 [FEATURE M, done, 6 steps] Calling cards part 1, the thin slice: a card runner (template and py generators, checkers) confined to the target worktree with no netw…
- T-3180 [FIX S, done, 2 steps] Smith refuses done while the plan's verify is red and no edit was made: the model gets the failing check back and keeps going; early-done s…
- T-2936 [FEATURE M, done, 5 steps] Small-model plan scaffold: for a local profile Smith asks the plan one field at a time… — lesson: A small model answers a one-word ques…
- decision 2026-10-16: Foreman Code (T-1207) is built as fm code: Foreman's own loop where the harness runs the stations and models fill small JSON slots, over one stdlib …
## Close fields
CHANGELOG: Smith's harness now runs the failing-frame and outline cards before the first turn and applies a matching fix card with the model filling only its open slot, so a local model no longer has to choose to call a card (T-3181).
TITLE: Harness-driven calling cards: pre-turn read cards and fix-card application (T-3181)
LESSON: When a model rarely uses a tool (1 run in 10), move the decision into the harness and then measure it paired; the pilot here showed no proven win, which is a result worth recording.
NUMBERS: paired pilot on jarvis-nothink, 30 scenarios: cards off passed 3, cards on passed 4 (2 wins, 1 loss, sign test p = 1.0), so 'not proven'; the diff is +492/-9 lines over 6 files.
DOCS: research/callcards/slice.md gains the part 1b pilot and verdict; rows in research/callcards/t3181-pilot.jsonl.
## Measurements
paired pilot on jarvis-nothink, 30 scenarios: cards off passed 3, cards on passed 4 (2 wins, 1 loss, sign test p = 1.0), so 'not proven'; the diff is +492/-9 lines over 6 files.
## Lessons
- When a model rarely uses a tool (1 run in 10), move the decision into the harness and then measure it paired; the pilot here showed no proven win, which is a result worth recording.
## Files touched
- plugin/tests/test_smith_cards.py
- plugin/cards/py-none-guard/card.json
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/callcards.py
- research/callcards/t3181-pilot.jsonl
- .fm-scratch/dedupe.py
- .fm-scratch/bench.sh
- .fm-scratch/bench2.sh
- .fm-scratch/tab.py
- research/callcards/slice.md
- .claude-plugin/marketplace.json
- .github/workflows/test.yml
- .gitignore
- BUILD_PROMPT.md
- INSTALL.md
- demo/record_live.py
- design/site/12-forge-illustrated/_src/page.html
- design/site/12-forge-illustrated/index.html
- docs/board.md
- docs/map/ops-3.md
- mods/foreman-ui/.claude-plugin/plugin.json
- mods/foreman-ui/README.md
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/hooks/rows.tsx
- mods/foreman-ui/tests/fixtures/golden.ts
- mods/foreman-ui/tests/foreman-ui.test.tsx
- mods/foreman-ui/tests/pane-hostile.test.tsx
- mods/foreman-ui/tests/pane-sweep.test.tsx
- mods/foreman-ui/tests/replay.test.tsx
- mods/foreman-ui/tools/shot.py
