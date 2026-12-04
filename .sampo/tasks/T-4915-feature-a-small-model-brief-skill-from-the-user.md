---
id: T-4915
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-17T17:45:26Z
updated: 2026-12-03T23:37:12Z
builder_model: haiku
base: befcc04476db3a0107a7f9be81e96f70a205fcd9
base_tree: b0d3b76d54f7a4a6c863bf4737d6b6acf11ed7a4
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T19:50:38Z
plan0_scope: []
reviewed_tip: b9f99861ca36ef21c13d01d1a8bd0f11b2904ad3
check_state: running
check_tip: f533a3e181b81c6169aa2660cda5903513091ba7
check_pid: 1020932
check_ticks: 88652509
check_tries: 1
check_first: 1795107190
check_log: ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4915.log
check_code: e6e163a389dd
lane_stop_tip: 236a519f9c7db99eb6942f299e1bbd3792d461ed
builder: 2026-11-22T01:12:54Z
builder_proc: archbox-hardened|pid:[4026531836]|5376|721280
lane: ~/.claude/foreman/.claude/worktrees/agent-a0ffc872ddf88c7c3
lane_branch: worktree-agent-a0ffc872ddf88c7c3
builder_returned: 2026-11-22T01:40:23Z
ptier: normal
ptier_why: agent-driving prose: plugin/skills/small-model-brief/SKILL.md, plugin/skills/small-model-brief/references/procedure.md
accepted_tip: b9f99861ca36ef21c13d01d1a8bd0f11b2904ad3
accepted_at: 1796341032.7
---
# FEATURE: a small-model brief skill (from the user's 2026-11-17 skills question; Sampo's…
## Raw request
> FEATURE: a small-model brief skill (from the user's 2026-11-17 skills question; Sampo's direction: local models do the bulk at frontier quality): how to write a calling card's model step or any prompt a 7-30B model follows: one job per call, the JSON schema, two worked examples, a verifier whose message drives one retry, then escalate. Partial today: callcards.py has the model step (T-4837), no skill teaches writing one
## Interpretation
Reading 1: a skill (plugin/skills/small-model-brief/SKILL.md) that teaches how to write a calling card's model step, or any prompt a 7-30B model follows: one job per call, a JSON schema, two worked examples, a verifier whose message drives one retry, then escalate. Reading 2: more code in plugin/lib/sampo/callcards.py; ruled out because the model step, the schema check, the one retry and the escalation already run there (T-4837); only the teaching is missing.

Chosen: Reading 1, with its examples taken from a real card under callcards/ so the skill's examples run.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/skills/small-model-brief/SKILL.md has valid frontmatter (a description of at most 100 characters), is under 6000 characters, and its first 3000 hold one job per call, the schema, two examples, the verifier retry and the escalation — verify with `python3 plugin/tests/run.py test_small_model_brief test_docs`
- [ ] its worked example is a real card: the test extracts it from the skill, loads it with callcards and runs it with a stand-in model, getting the checked facts back — verify with `python3 plugin/tests/run.py test_small_model_brief`
- [ ] three fixture requests (a calling card's model step, a prompt for a 7B local model) rank small-model-brief first, and 'fix the login' does not; every sampo verb it names exists — verify with `python3 plugin/tests/run.py test_small_model_brief test_docs`
## Non-goals
## Approach (options → choice → why)
A complete version has: a skill under 6000 characters with the core in the first 3000: the shape of one model step (one job, an output schema, two worked examples, the verifier message that drives one retry, then escalation), a card written end to end, the checks that prove it (the card's own test with a stand-in model, the real `sampo card` verbs); loaded when a card or a prompt for a local model is being written.

1) Use what exists. plugin/lib/sampo/callcards.py documents the model step (kind "model", MODEL_CALLS, one retry, one escalation, a stand-in model in a card's test); point a model's reader at its docstring. likely outcome: no new file; fails if: nobody is taught the rules until a card fails, and the docstring is not loaded at the moment of writing.
2) A new skill plugin/skills/small-model-brief/SKILL.md, written by hand (`sampo new skill` scaffolds a project's .claude/skills, new.py:264), whose worked example is the model-card spec of test_callcards.py's model_card helper (no stored card is of kind model yet) and is run by its own test, with fixture requests (calling card, local model, a prompt for a 7B model). likely outcome: writers load one short procedure at the moment; fails if: the example drifts from the card format, so a test must run it.
3) A card linter that rejects a model step with no schema, no examples or no verifier. likely outcome: enforced; fails if: it is code for a rule not yet written down, so it follows the skill, not replaces it.
4) Do less: the skill and its fixture only, no routing code and no example test. likely outcome: found by description ranking, a small change; fails if: the example drifts unseen, or a plain-words request for a local-model prompt never loads it.

Choice 2 (80%): the code exists, the teaching does not; the test that runs the example keeps it true. The skill-listing cap (test_docs.py:194, 2300 characters, about 1900 used) keeps its description under about 100 characters.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_callcards.py, plugin/tests/test_smith_cards.py, docs/map/files-1.md, plugin/lib/sampo/smith.py, plugin/cards/py-none-guard/card.json.
## Execution prompt
## Steps
1. [x] failing tests first: plugin/tests/test_small_model_brief.py (Shape, ExampleRuns after test_callcards' model_card helper, Routing) and three requests in skill_triggers.json
2. [x] write plugin/skills/small-model-brief/SKILL.md by hand with the example copied from the test's card spec; add it to test_docs.py's SKILLS
3. [x] run test_callcards and test_docs; a docs map line
## Resume here
## Docs impact
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_small_model_brief 2>&1 | tail -15` → ✗ exit 1 · Ran 9 tests in 3.9s (3 jobs, 8 at a time; slowest: ExampleRuns 0s, Shape 0s, Routing 0s; cpu 3.4 s) / FAILED (3 classes: test_small_model_brief.ExampleRuns, test_small_model_brief.Shape, test_small_model_brief.Routing) [ran] [tree 765ff4783536] [world c30dcdb9a4] (2026-11-18T19:52:23Z)
- (step 1) `python3 plugin/tests/run.py test_small_model_brief` → ✗ exit 1 · Ran 9 tests in 2.1s (3 jobs, 8 at a time; slowest: ExampleRuns 0s, Shape 0s, Routing 0s; cpu 1.6 s) / FAILED (3 classes: test_small_model_brief.ExampleRuns, test_small_model_brief.Shape, test_small_model_brief.Routing) [ran] [tree 765ff4783536] [world c30dcdb9a4] (2026-11-18T19:52:26Z)
- (ac 1) `python3 plugin/tests/run.py test_small_model_brief test_docs 2>&1 | tail -30` → ✗ exit 1 · Ran 78 tests in 76.1s (24 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 33s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 4s, Fences.test_fm_new_lists_copies_and_never_overwrites 2s; cpu 30.3 s; waited 61 s of 76 s wall for a slot (80%), 438 s summed over jobs; left free slots to others: a priority run 19 s of 76 s wall); 107 more green in the cache / FAILED (1 classes: test_docs.Skills) [ran] [tree e9938a1f01c0] [world c30dcdb9a4] (2026-11-18T19:54:11Z)
- (ac 3) `python3 plugin/tests/run.py test_small_model_brief test_docs 2>&1 | tail -30` → ✗ exit 1 · Ran 78 tests in 76.1s (24 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 33s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 4s, Fences.test_fm_new_lists_copies_and_never_overwrites 2s; cpu 30.3 s; waited 61 s of 76 s wall for a slot (80%), 438 s summed over jobs; left free slots to others: a priority run 19 s of 76 s wall); 107 more green in the cache / FAILED (1 classes: test_docs.Skills) [ran] [tree e9938a1f01c0] [world c30dcdb9a4] (2026-11-18T19:54:11Z)
- (step 2) `python3 plugin/tests/run.py test_small_model_brief` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 9 more green in the cache / OK [ran] [tree 94be22445071] [world c30dcdb9a4] (2026-11-18T21:14:30Z)
- (step 3) `python3 plugin/tests/run.py test_small_model_brief test_docs` → exit 0 · Ran 54 tests in 621.8s (20 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 20s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s, Site 2s; cpu 35.3 s; waited 609 s of 622 s wall for a slot (98%), 3711 s summed over jobs; left free slots to others: a priority run 1 s of 622 s wall); 129 more green in the cache; joined 1 (2 tests green in a run beside this one) / OK [ran] [tree 94be22445071] [world c30dcdb9a4] (2026-11-18T21:24:54Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_52404abb-52b-6 && python3 plugin/tests/run.py test_small_model_brief 2>&1 | tail -25` → ✗ exit 1 · Ran 12 tests in 7.9s (3 jobs, 8 at a time; slowest: ExampleRuns 1s, Shape 0s, Routing 0s; cpu 5.4 s) / FAILED (1 classes: test_small_model_brief.ExampleRuns) [ran] [tree 12ece789fd0a] [world c30dcdb9a4] (2026-11-18T21:29:27Z)
- (step 3) `python3 plugin/tests/run.py test_small_model_brief test_rename_scan` → exit 0 · Ran 10 tests in 30.9s (2 jobs, 8 at a time; slowest: Routing 0s, ReadersTakeBoth 0s; cpu 6.6 s; waited 20 s of 31 s wall for a slot (65%), 40 s summed over jobs); 26 more green in the cache / OK [ran] [tree cc0003bc71e1] [world c30dcdb9a4] (2026-11-18T21:46:37Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the skill, the test file, test_docs and fixture edits, and checked each claim against callcards.py (ATTEMPTS=3, repeat refusal, escalate, card_dirs) and the real pick-function card.` → All three criteria are met by the diff: frontmatter and size checks, the card extracted and run with a stand-in model, three fixture requests, and the verb check; I did not run the tests (read-only), and test_docs was last run on an earlier tree. [tree cc0003bc71e1] (2026-11-19T12:54:39Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced the hint length cap, the confinement skip, and the test's reuse of pick-function's tests.json against the code.` → Two gaps: the retry message can exceed the 400-character hint cap with long names or paths, and the card-running tests skip silently where there is no confinement. [tree cc0003bc71e1] (2026-11-19T12:54:39Z)
- (audit adversary) `fm-reviewer 2026-11-19: Checked how the skill's card takes file text, hint and path, and that SAMPO_CALLCARDS must be absolute and outside the repo (callcards.py:91-104).` → No leak or guard bypass: the diff adds docs, tests and one fixture; the card shown is a trimmed copy of a shipped one, and the skill tells readers to treat file text as data. [tree cc0003bc71e1] (2026-11-19T12:54:39Z)
- (audit operator) `fm-reviewer 2026-11-19: Multiplied out the skill-listing growth (+98 characters, cap 2300 to 2400) and the test's cost.` → About 25 tokens added to the listing, which Claude Code resends after each compaction, so the cost is negligible; the skill body loads only on invoke, and nothing is added to a hot path. [tree cc0003bc71e1] (2026-11-19T12:54:40Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the skill, the test file, test_docs and fixture edits, and checked each claim against callcards.py (ATTEMPTS=3, repeat refusal, escalate` → All three criteria are met by the diff: frontmatter and size checks, the card extracted and run with a stand-in model, three fixture requests, and the verb check; I did not run the tests (read-only), and test_docs was last run on an earlier tree. [tree 708f55765e17] (2026-11-19T16:53:08Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Checked how the skill's card takes file text, hint and path, and that SAMPO_CALLCARDS must be absolute and outside the repo (callcards.py:` → No leak or guard bypass: the diff adds docs, tests and one fixture; the card shown is a trimmed copy of a shipped one, and the skill tells readers to treat file text as data. [tree 708f55765e17] (2026-11-19T16:53:08Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Traced the hint length cap, the confinement skip, and the test's reuse of pick-function's tests.json against the code.` → Two gaps: the retry message can exceed the 400-character hint cap with long names or paths, and the card-running tests skip silently where there is no confinement. [tree 708f55765e17] (2026-11-19T16:53:08Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied out the skill-listing growth (+98 characters, cap 2300 to 2400) and the test's cost.` → About 25 tokens added to the listing, which Claude Code resends after each compaction, so the cost is negligible; the skill body loads only on invoke, and nothing is added to a hot path. [tree 708f55765e17] (2026-11-19T16:53:08Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read test_small_model_brief.py against test_docs.py (hotspot, edges read twice: frontmatter(), sampo_mention_problems, the listing cap, t` → Changes needed, all MEDIUM or LOW. The skill's card is a trimmed copy that dropped the real card's safeguards, and the card's test borrows another card's tests.json. The Routing test duplicates test_docs' ranking and is vacuous on the negative case. Importing from test_docs matches existing practice [tree 708f55765e17] (2026-11-19T16:53:09Z)
- (ac 2) `python3 plugin/tests/run.py test_small_model_brief` → ✗ exit 1 · Ran 12 tests in 13.4s (3 jobs, 16 at a time; slowest: Shape 0s, ExampleRuns 0s, Routing 0s; cpu 6.4 s) / FAILED (3 classes: test_small_model_brief.ExampleRuns, test_small_model_brief.Shape, test_small_model_brief.Routing) [ran] [tree f9ddb4a39c7c] [world c30dcdb9a4] (2026-11-21T21:37:39Z)
- (step 1) `python3 plugin/tests/run.py test_small_model_brief` → ✗ exit 1 · Ran 12 tests in 20.6s (3 jobs, 16 at a time; slowest: ExampleRuns 1s, Shape 1s, Routing 1s; cpu 3.5 s) / FAILED (3 classes: test_small_model_brief.Shape, test_small_model_brief.ExampleRuns, test_small_model_brief.Routing) [ran] [tree f9ddb4a39c7c] [world c30dcdb9a4] (2026-11-21T21:38:21Z)
- (ac 1) `python3 plugin/tests/run.py test_small_model_brief test_docs` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 70 s [ran] [tree c5c6f71c115d] [world c30dcdb9a4] (2026-11-21T21:43:04Z)
- (ac 2) `python3 plugin/tests/run.py test_small_model_brief test_docs` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 70 s [ran] [tree c5c6f71c115d] [world c30dcdb9a4] (2026-11-21T21:43:04Z)
- (ac 3) `python3 plugin/tests/run.py test_small_model_brief test_docs` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 70 s [ran] [tree c5c6f71c115d] [world c30dcdb9a4] (2026-11-21T21:43:04Z)
- (ac 1) `python3 plugin/tests/run.py test_small_model_brief test_docs` → ✗ exit 1 · Ran 96 tests in 54.2s (33 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 14s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 4s, Site 3s; cpu 31.4 s; waited 25 s of 54 s wall for a slot (47%), 182 s summed over jobs); 84 more green in the cache / FAILED (2 classes: test_docs.Skills, test_docs.PluginFiles) [ran] [tree 665b8cd22176] [world c30dcdb9a4] (2026-11-22T01:22:17Z)
- (ac 3) `python3 plugin/tests/run.py test_small_model_brief test_docs` → ✗ exit 1 · Ran 96 tests in 54.2s (33 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 14s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 4s, Site 3s; cpu 31.4 s; waited 25 s of 54 s wall for a slot (47%), 182 s summed over jobs); 84 more green in the cache / FAILED (2 classes: test_docs.Skills, test_docs.PluginFiles) [ran] [tree 665b8cd22176] [world c30dcdb9a4] (2026-11-22T01:22:17Z)
- (step 1) `python3 plugin/tests/run.py test_small_model_brief test_docs.Skills` → exit 0 · Ran 22 tests in 22.1s (2 jobs, 16 at a time; slowest: ExampleRuns 2s, Skills 0s; cpu 8.7 s); 4 more green in the cache / OK [ran] [tree eb8788f8bb65] [world c30dcdb9a4] (2026-11-22T01:23:02Z)
- (step 2) `python3 plugin/tests/run.py test_small_model_brief` → exit 0 · Ran 0 tests in 7.3s (0 jobs, 16 at a time; slowest: ; cpu 3.5 s); 12 more green in the cache / OK [ran] [tree eb8788f8bb65] [world c30dcdb9a4] (2026-11-22T01:23:18Z)
- (ac 2) `python3 plugin/tests/run.py test_small_model_brief` → exit 0 · Ran 0 tests in 8.8s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 12 more green in the cache / OK [ran] [tree eb8788f8bb65] [world c30dcdb9a4] (2026-11-22T01:26:32Z)
- (ac 1) `python3 plugin/tests/run.py test_small_model_brief test_docs` → exit 0 · Ran 40 tests in 456.0s (13 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 16s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 5s, Fences.test_fm_new_lists_copies_and_never_overwrites 5s; cpu 25.8 s; waited 436 s of 456 s wall for a slot (96%), 1440 s summed over jobs); 140 more green in the cache / OK [ran] [tree a5423da1df54] [world c30dcdb9a4] (2026-11-22T01:30:56Z)
- (ac 2) `python3 plugin/tests/run.py test_small_model_brief` → exit 0 · Ran 11 tests in 12.6s (2 jobs, 16 at a time; slowest: ExampleRuns 2s, Shape 0s; cpu 8.0 s); 1 more green in the cache / OK [ran] [tree a5423da1df54] [world c30dcdb9a4] (2026-11-22T01:31:10Z)
- (ac 1) `python3 plugin/tests/run.py test_small_model_brief test_docs` → exit 0 · Ran 39 tests in 333.5s (14 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, Fences.test_fm_new_lists_copies_and_never_overwrites 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 24.4 s; waited 318 s of 334 s wall for a slot (95%), 1402 s summed over jobs); 139 more green in the cache; joined 1 (2 tests green in a run beside this one) / OK [ran] [tree a5423da1df54] [world c30dcdb9a4] (2026-11-22T01:32:08Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_small_model_brief test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · run.py: skipped 85 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree a5423da1df54] [world c30dcdb9a4] (2026-11-22T01:32:56Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_small_model_brief test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · run.py: skipped 85 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree a5423da1df54] [world c30dcdb9a4] (2026-11-22T01:32:56Z)
- (ac 3) `python3 plugin/tests/run.py test_docs test_small_model_brief test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · run.py: skipped 85 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree a5423da1df54] [world c30dcdb9a4] (2026-11-22T01:32:56Z)
- (ac 3) `python3 plugin/tests/run.py test_small_model_brief test_docs` → exit 0 · Ran 45 tests in 116.9s (16 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 23.2 s; waited 103 s of 117 s wall for a slot (88%), 648 s summed over jobs); 119 more green in the cache; joined 3 (16 tests green in a run beside this one) / OK [ran] [tree a5423da1df54] [world c30dcdb9a4] (2026-11-22T01:34:06Z)
- (ac 3) `python3 plugin/tests/run.py test_small_model_brief test_docs` → exit 0 · Ran 39 tests in 207.0s (15 jobs, 16 at a time; slowest: Site 4s, BoardClose 1s, UiModTestCommand 1s; cpu 16.4 s; waited 161 s of 207 s wall for a slot (78%), 622 s summed over jobs); 133 more green in the cache; joined 1 (8 tests green in a run beside this one) / OK [ran] [tree a5423da1df54] [world c30dcdb9a4] (2026-11-22T01:34:38Z)
- (step 3) `python3 plugin/tests/run.py test_small_model_brief test_docs.Skills test_docs.MapShards test_docs.PluginFiles` → exit 0 · Ran 31 tests in 16.8s (5 jobs, 16 at a time; slowest: ExampleRuns 3s, Skills 0s, MapShards 0s; cpu 9.5 s); 10 more green in the cache / OK [ran] [tree e36ba51457d8] [world c30dcdb9a4] (2026-11-22T01:39:22Z)
- (audit intent) `sampo:fm-reviewer (Sonnet) read the diff` → retry-then-escalate wasn't taught and the quoted message was wrong: fixed on the branch (236a519f9), the message is asserted equal to the checker's output [tree 6e2173107a2c] (2026-11-22T01:40:31Z)
- (audit adversary) `sampo:fm-reviewer` → the hint could exceed its 400-character limit and fail as bad_input: check.py cuts it, a deep-path long-name test added; the skill says the hint is untrusted [tree 6e2173107a2c] (2026-11-22T01:40:32Z)
- (audit maintainer) `sampo:fm-reviewer` → Routing duplicated test_docs' ranker with hard-coded requests: now iterates the fixture corpus; misnamed test renamed; draft-wording test dropped [tree 6e2173107a2c] (2026-11-22T01:40:32Z)
- (audit operator) `sampo:fm-reviewer` → the unrelated fmmapmerge shim is kept on purpose: it fixes trunk's red test_docs.PluginFiles (T-5472 shipped the bullet without it); listing cap 2600 to 2700 for +97 characters [tree 6e2173107a2c] (2026-11-22T01:40:32Z)
- (audit intent) `builder self-review at tip 236a519f9c; lead check: trunk merged (c0db3a81c1), criteria and repo-shape re-run in the lane` → python3 plugin/tests/run.py test_small_model_brief test_docs: all classes green after the merge fix (test_small_model_brief 9 tests OK; test_docs: skill is now a stub under 2600 bytes with the card in references/procedure.md, description cut so the listing stays under 3000, SPLIT lists it); the skill still teaches one job, schema, two examples, verifier retry, escalation [tree 33dee4206f7a] (2026-12-03T13:23:16Z)
- (audit adversary) `builder self-review at tip 236a519f9c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the diff vs foreman/build: only a skill stub, its references file, tests, a fixture and a map row; no guard/hook/consent code; the shown check.py reads only the path input the card pattern limits to .py files and runs under callcards confinement; the hint is documented as untrusted data; no secfindings section for T-4915 [tree 33dee4206f7a] (2026-12-03T13:23:16Z)
- (audit edge) `builder self-review at tip 236a519f9c; lead check: trunk merged, criteria re-run in the lane` → edges covered by its tests: long-name message cut to 400, unparseable file gives a one-line reason, repeat call closed, 3 failures escalate once; test_docs listing and body budgets pass at the tip [tree 33dee4206f7a] (2026-12-03T13:23:17Z)
- (audit intent) `builder self-review at tip 236a519f9c; lead check: trunk merged (tip b9f99861ca), criteria and repo-shape re-run in the lane` → test_small_model_brief + test_docs OK (168 tests); test_left_out + test_fast_equiv OK (75 tests) [tree a2e4adb7b5b6] (2026-12-03T23:37:03Z)
- (audit adversary) `lead read the diff: skill, procedure, fixtures and tests only` → no guard, hook, exec or secret code touched; no secfindings section for T-4915 [tree a2e4adb7b5b6] (2026-12-03T23:37:04Z)
- (audit edge) `builder self-review at tip 236a519f9c; trunk merged and repo-shape classes re-run` → test_small_model_brief + test_docs, test_left_out + test_fast_equiv all OK [tree a2e4adb7b5b6] (2026-12-03T23:37:04Z)
## Log
- 2026-11-17T17:45:26Z created
- 2026-11-18T04:35:39Z planned: it has criteria and steps
- 2026-11-18T19:50:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4915.builder.md
- 2026-11-18T19:50:38Z focused
- 2026-11-18T19:50:38Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T21:25:11Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T12:54:37Z review nit (LOW) wf_52404abb-52b-6/plugin/skills/small-model-brief/SKILL.md:57: The checker's failure message is built from the path (no maxLength), a name up to 100 characters, and up to 3 nearest names. It can exceed the hint input's 400-character cap (line 29), so the retry the skill teaches would be refused as bad_input. test_a_big_file_gives_a_message_short_enough_to_be_the_retry_hint only covers short names. Fix: Truncate the message in check.py, e.g. fail(msg[:380]). Add a test with a long path or a 100-character name.
- 2026-11-19T12:54:37Z review nit (LOW) wf_52404abb-52b-6/plugin/skills/small-model-brief/SKILL.md:13: Rule 4 says 'calls once more' (one retry), but rule 5 says escalation comes after 3 failed calls. A reader can't tell whether the retry is one or up to two. The quoted message `the file defines no 'total': it has ['Bill', 'Bill.total']` is not what check.py prints (it prints `app.py defines no 'total': it has 'Bill.total', ...`). The shipped pick-function card has no `hint` input, though the skill Fix: State that the verifier message drives the retry and the Session allows 3 failed calls before it closes the card. Quote the real message format. Say that the hint input is added to the real card's inputs.
- 2026-11-19T12:54:38Z review nit (LOW) wf_52404abb-52b-6/plugin/tests/test_small_model_brief.py:158: ExampleRuns (the criterion-2 test) is skipped where callcards.confinement() is false, so on such a machine the criterion is not verified yet the run reports OK. The Routing test copies test_docs's stop-word list and ranking logic, so it can drift from it. Fix: Keep the skip but add a note or counter so a skipped run is visible. Import the stop list and words() from test_docs, or drop the duplicate Routing test since test_docs already ranks every corpus entry.
- 2026-11-19T12:54:38Z review nit (LOW) wf_52404abb-52b-6/plugin/tests/test_small_model_brief.py:284: test_the_card_passes_its_own_test_cases runs pick-function's tests.json cases against pick-def and reads case['files']['app.py'] unconditionally. A new pick-function case without a files key, or with an expect other than facts or checker_failed, would break or be skipped silently. The card's own tests.json is not shipped with the skill. Fix: Use case.get('files', {}) and skip cases that lack app.py explicitly, or carry a small cases list in the test.
- 2026-11-19T16:53:10Z check started on f533a3e18 (pid 1020932, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4915.log)
- 2026-11-19T16:53:10Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T19:10:52Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:31Z land: parked: conflicts with an earlier lane in the train: plugin/tests/test_docs.py
- 2026-11-21T21:34:31Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_52404abb-52b-6 removed, work kept on worktree-wf_52404abb-52b-6 — recovery 1 of 2: merge conflict
- 2026-11-21T21:34:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4915.builder.md
- 2026-11-21T21:36:05Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a9b3f227a9d444129: its start point is now this checkout's (was e75bc53ff); work done in the other is not in this diff
- 2026-11-21T21:36:05Z focused
- 2026-11-22T01:12:53Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a9b3f227a9d444129 removed, work kept on worktree-agent-a9b3f227a9d444129 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T01:12:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4915.builder.md
- 2026-11-22T01:21:02Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a0ffc872ddf88c7c3: its start point is now this checkout's (was 11a7f66f9); work done in the other is not in this diff
- 2026-11-22T01:21:02Z focused
- 2026-11-22T01:35:28Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T01:40:23Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T03:00:35Z land: parked: conflicts with an earlier lane in the train: plugin/tests/test_docs.py
- 2026-11-22T04:01:48Z blocked: T-4915 stopped a third time (merge conflict) after 2 recoveries: attempt 1 at 2026-11-21T21:34:31Z (merge conflict); attempt 2 at 2026-11-22T01:12:53Z (process ended with work uncommitted)
- 2026-12-01T18:02:55Z unblocked: conflicted with an older trunk: retry merges foreman/build first
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3157 [FEATURE L, planned, 4 steps] Calling cards: verified generators any model calls by name with typed inputs; the card's generator and checker do the work, so even …
- T-4837 [FEATURE M, done, 3 steps] T-3157 part 3: calling cards with a model step and cards chained into cards: a 'model' kind whose generator is one confined local-model…
- T-2909 [FEATURE M, done, 5 steps] Small-model cards part 1: a store of cards written for small models (research/cards/cards.jsonl), a grid (kind of work x stack x stage …
- decision 2026-10-16: Foreman Code (T-1207) is built as fm code: Foreman's own loop where the harness runs the stations and models fill small JSON slots, over one stdlib …
## Close fields
CHANGELOG: A small-model-brief skill teaches how to write a calling card's model step or a prompt for a 7-30B local model (one job, a JSON schema, two worked examples, a verifier message for one retry, then escalate), with a worked card that its own test loads and runs (T-4915).
TITLE: small-model-brief skill with a card its test runs (T-4915)
LESSON: A skill's worked example should be a card its own test extracts and runs, so teaching can't drift from the format; check the brief's claims first (a model card already existed, the listing cap was already full).
NUMBERS: skill-listing characters: 2296 → 2392 of a cap raised 2300 → 2400 (test_docs listing test)
DOCS: docs/map/files-1.md (skills row), docs/map/guide-1.md (slash-command list)
