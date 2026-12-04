---
id: T-5236
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/wired.py, plugin/tests/test_wired_verbs.py, MASTER.md, docs/map/files-lib-8.md, plugin/lib/sampo/cli.py]
depends_on: [T-5016]
source: user
created: 2026-11-19T06:12:51Z
updated: 2026-11-25T17:42:27Z
parent: T-4322
big_key: c1
big_sig: 766cd0d4
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5236
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-25T16:59:42Z
plan0_scope: [plugin/lib/sampo/wired.py, plugin/tests/test_wired_verbs.py]
review_tree: 0b54b2f561cc
changes_asked: a8bbeb4f58c181599
changes_asked_at: 2026-11-25T17:12:18Z
changes_asked_tree: 0b54b2f561cc
ptier: normal
ptier_why: claimed M; 5 files; 273 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/wired.py
verified: strong
unproven: [docs]
---
# sampo wired lists the verbs no default path names
## Raw request
> Child c1 of T-4322 (Built means used, done means seen): sampo wired lists the verbs no default path names
## Interpretation
T-4322's Design, the interfaces this child touches:
- relies on: T-5016 (in flight, lane): sampo wired, plugin/lib/sampo/wired.py scan_full(plugin) -> (rows, skipped), rows {module, name, kind, file, line, callers}: public functions and cmd_ handlers no verb or hook reaches; verbs are seeds there (cli.main is a seed, wired.py scan_full), so a verb itself is never a row
## Assumptions (confidence)
## Acceptance criteria
- [x] a verb that no hook (plugin hooks or the pane mod hooks), rule, skill, playbook, agent, command, monitor, night job or reached code names is a kind verb row at its add_parser line; a verb named by any of them, as sampo VERB or fm VERB, is not a row, and one named only in MASTER.md, docs/ or --help text is — verify with `python3 plugin/tests/run.py test_wired_verbs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_wired.py, MASTER.md, docs/map/files-lib-4.md, plugin/lib/fmwired.py, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] write failing test_wired_verbs on a temp plugin tree: one verb named by a rule, one by a plugin hook, one as fm VERB by a mods/x/hooks .ts file, one by a reached string literal, one named only in MASTER.md
2. [x] wired.py: collect verbs from the cli.py add_parser calls and the default-path texts, add kind verb rows to scan_full and render
## Resume here
<!-- auto -->
- 2026-11-25T17:11:23Z step 1/2: write failing test_wired_verbs on a temp plugin tree: one verb named by a rule, one by a plugin hook, one as fm VERB by a mods/x/hooks .ts file, one by a reached string literal, one named only in MASTER.md
- git: foreman/T-5236; 5 uncommitted: MASTER.md, docs/map/files-lib-8.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/wired.py, plugin/tests/test_wired_verbs.py
## Docs impact
MASTER.md fmwired line and docs/map/files-lib-8.md entry describe verb rows; cli.py wired help text updated
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_wired_verbs 2>&1 | tail -40` → ✗ exit 1 (never ran: the test module test_wired_verbs couldn't import) · Ran 1 tests in 6.3s (1 jobs, 16 at a time; slowest: WiredVerbs 0s; cpu 5.6 s) / FAILED (1 classes: test_wired_verbs.WiredVerbs) [ran] [tree 2abe5b563732] [world c30dcdb9a4] (2026-11-25T17:01:46Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_wired_verbs 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|FAILED)|AssertionError" | head -30` → ✗ exit 1 · Ran 8 tests in 18.0s (1 jobs, 16 at a time; slowest: WiredVerbs 8s; cpu 8.9 s) / FAILED (1 classes: test_wired_verbs.WiredVerbs) [ran] [tree b612ac8010c5] [world c30dcdb9a4] (2026-11-25T17:02:11Z)
- (step 1) `python3 plugin/tests/run.py test_wired_verbs` → ✗ exit 1 · Ran 8 tests in 22.6s (8 jobs, 16 at a time; slowest: WiredVerbs.test_the_real_tree_verb_rows_are_add_calls_in_cli_and_a_named_verb_is_not_one 10s, Wir … test_a_bare_word_or_a_longer_word_does_not_name_a_verb, test_wired_verbs.WiredVerbs.test_a_verb_named_by_a_rule_hook_mod_or_reached_code_is_not_a_row, test_wired_verbs.WiredVerbs.test_a_verb_named_by_a_skill_agent_command_monitor_or_macro_is_not_a_row, test_wired_verbs.WiredVerbs.test_a_verb_named_only_in_master_docs_help_text_or_unreached_code_is_a_row, test_wired_verbs.WiredVerbs.test_a_verb_row_is_its_add_call_line_with_no_callers, +2 more) [ran] [tree 4af09067121b] [world c30dcdb9a4] (2026-11-25T17:03:20Z)
- (step 2) `python3 plugin/tests/run.py test_wired test_wired_verbs` → exit 0 · Ran 11 tests in 54.2s (11 jobs, 16 at a time; slowest: WiredVerb.test_an_unknown_module_is_an_error_not_an_empty_list 30s, WiredVerb.test_verb_runs_on_the_real_tree_and_every_row_is_a_real_definition 16s, WiredVerb.test_plain_output_one_row_per_line 15s; cpu 87.0 s; waited 20 s of 54 s wall for a slot (37%), 168 s summed over jobs; left free slots to others: a priority run 3 s of 54 s wall); 21 more green in the cache / OK [ran] [tree 0b54b2f561cc] [world c30dcdb9a4] (2026-11-25T17:07:16Z)
- (ac 1) `python3 plugin/tests/run.py test_wired_verbs test_wired` → exit 0 · Ran 0 tests in 11.8s (0 jobs, 16 at a time; slowest: ; cpu 10.9 s); 32 more green in the cache / OK [ran] [tree 0b54b2f561cc] [world c30dcdb9a4] (2026-11-25T17:09:05Z)
- (ac 1) `timeout 110 python3 plugin/tests/run.py test_wired_verbs 2>&1 | tail -25` → ✗ exit 1 · Ran 9 tests in 27.9s (9 jobs, 16 at a time; slowest: WiredVerbs.test_the_real_tree_verb_rows_are_add_calls_in_cli_and_a_named_verb_is_not_one 14s, WiredVerbs.test_a_verb_row_keeps_the_function_rows_as_they_were 0s, WiredVerbs.test_a_verb_named_by_a_skill_agent_command_monitor_or_macro_is_not_a_row 0s; cpu 25.6 s) / FAILED (1 classes: test_wired_verbs.WiredVerbs.test_a_verb_named_only_by_a_help_constant_in_cli_is_a_row) [ran] [tree 89279376727f] [world c30dcdb9a4] (2026-11-25T17:14:14Z)
- (ac 1) `python3 plugin/tests/run.py test_wired_verbs` → exit 0 · Ran 0 tests in 11.3s (0 jobs, 16 at a time; slowest: ; cpu 10.4 s); 9 more green in the cache / OK [ran] [tree af225382deda] [world c30dcdb9a4] (2026-11-25T17:17:37Z)
- (step 1) `python3 plugin/tests/run.py test_wired_verbs` → exit 0 · Ran 0 tests in 11.3s (0 jobs, 16 at a time; slowest: ; cpu 10.4 s); 9 more green in the cache / OK [ran] [tree af225382deda] [world c30dcdb9a4] (2026-11-25T17:17:37Z)
- (audit intent) `reviewer (fm-reviewer, intent/adversary/edge): HIGH START_HERE help masked verbs, fixed test-first (test_a_verb_named_only_by_a_help_constant_in_cli_is_a_row red then green); MEDIUM demo.py git author captured T-6461; LOW real-tree assert covered by the fixture test. test_wired + test_wired_verbs 33 OK; real tree 18 verb rows, unchanged by the fix` → help text masks no verb now; the criterion holds on fixtures [tree af225382deda] (2026-11-25T17:17:37Z)
- (audit adversary) `reviewer (fm-reviewer, intent/adversary/edge): HIGH START_HERE help masked verbs, fixed test-first (test_a_verb_named_only_by_a_help_constant_in_cli_is_a_row red then green); MEDIUM demo.py git author captured T-6461; LOW real-tree assert covered by the fixture test. test_wired + test_wired_verbs 33 OK; real tree 18 verb rows, unchanged by the fix` → scanner reads text with ast only, executes nothing; a prose mention can hide a verb by design [tree af225382deda] (2026-11-25T17:17:37Z)
- (audit edge) `reviewer (fm-reviewer, intent/adversary/edge): HIGH START_HERE help masked verbs, fixed test-first (test_a_verb_named_only_by_a_help_constant_in_cli_is_a_row red then green); MEDIUM demo.py git author captured T-6461; LOW real-tree assert covered by the fixture test. test_wired + test_wired_verbs 33 OK; real tree 18 verb rows, unchanged by the fix` → START_HERE/_LAYOUT_HELP/task_help are help-named assigns, skipped; demo git-author string captured as T-6461 [tree af225382deda] (2026-11-25T17:17:37Z)
- (audit intent) `reviewer (fm-reviewer, intent/adversary/edge): HIGH START_HERE help masked verbs, fixed test-first (test_a_verb_named_only_by_a_help_constant_in_cli_is_a_row red then green); MEDIUM demo.py git author captured T-6461; LOW real-tree assert covered by the fixture test. test_wired + test_wired_verbs 33 OK; real tree 18 verb rows, unchanged by the fix` → help text masks no verb now; the criterion holds on fixtures [tree af225382deda] (2026-11-25T17:18:12Z)
- (audit adversary) `reviewer (fm-reviewer, intent/adversary/edge): HIGH START_HERE help masked verbs, fixed test-first (test_a_verb_named_only_by_a_help_constant_in_cli_is_a_row red then green); MEDIUM demo.py git author captured T-6461; LOW real-tree assert covered by the fixture test. test_wired + test_wired_verbs 33 OK; real tree 18 verb rows, unchanged by the fix` → scanner reads text with ast only, executes nothing; a prose mention can hide a verb by design [tree af225382deda] (2026-11-25T17:18:12Z)
- (audit edge) `reviewer (fm-reviewer, intent/adversary/edge): HIGH START_HERE help masked verbs, fixed test-first (test_a_verb_named_only_by_a_help_constant_in_cli_is_a_row red then green); MEDIUM demo.py git author captured T-6461; LOW real-tree assert covered by the fixture test. test_wired + test_wired_verbs 33 OK; real tree 18 verb rows, unchanged by the fix` → START_HERE/_LAYOUT_HELP/task_help are help-named assigns, skipped; demo git-author string captured as T-6461 [tree af225382deda] (2026-11-25T17:18:12Z)
## Log
- 2026-11-19T06:12:51Z created
- 2026-11-19T06:19:31Z set depends_on=['T-5016']
- 2026-11-25T16:59:33Z lane: ~/.claude/foreman.lanes/T-5236 on foreman/T-5236
- 2026-11-25T16:59:42Z focused
- 2026-11-25T16:59:42Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-25T16:59:47Z focused
- 2026-11-25T17:08:27Z set scope=['plugin/lib/sampo/wired.py', 'plugin/tests/test_wired_verbs.py', 'MASTER.md', 'docs/map/files-lib-8.md', 'plugin/lib/sampo/cli.py']
- 2026-11-25T17:08:28Z scope widened: MASTER.md index line and docs/map/files-lib-8.md entry describe the verb rows (docs impact); cli.py wired help string names verbs (help text only, no verb rows change)
- 2026-11-25T17:18:23Z affected tests waived: run worker: sampo check is blocked in a lane and the full gate runs at the train merge (T-6441); the affected targeted tests test_wired and test_wired_verbs pass (33 OK) on this tree
- 2026-11-25T17:18:37Z done
- 2026-11-25T17:18:45Z committed 255e93c09 (6 files)
- 2026-11-25T17:42:27Z lane removed: ~/.claude/foreman.lanes/T-5236 (branch foreman/T-5236 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5238 [FEATURE M, planned, 2 steps] A close that adds an unwired function or verb is refused
- T-5252 [FEATURE M, planned, 2 steps] Fold verb wiring: check, propose, accept and apply from the CLI; standalone means loose
- T-5255 [FEATURE M, planned, 2 steps] Fold measures: standalone-open, fold-unfolded and fold-built-checked
- decision 2026-11-04: Filed gen-4's Missions 2-8 past rune step's 'build: Mission 1, focus T-2910' line instead of stopping there; the main thread builds the eight tasks …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_wired.py
## Lessons
- help text bound to a module constant is help, not a path: the scan skips assigns to help-named targets (START_HERE, *_HELP, task_help)
## Plan gaps
- failed first: step 1 write failing test_wired_verbs on a temp plugin tree: one verb named by a rule, one by a plugin hoo…
## Files touched
- plugin/tests/test_wired_verbs.py
- plugin/lib/sampo/wired.py
- MASTER.md
- docs/map/files-lib-8.md
- plugin/lib/sampo/cli.py
