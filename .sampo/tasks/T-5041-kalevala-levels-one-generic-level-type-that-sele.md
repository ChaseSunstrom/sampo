---
id: T-5041
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_levels.py, plugin/lib/sampo/levels.py, plugin/tests/test_levels.py, plugin/lib/fmlevels.py, MASTER.md, docs/map/files-lib-2.md]
depends_on: []
source: user
created: 2026-11-18T21:00:50Z
updated: 2026-12-03T22:35:03Z
builder_model: haiku
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T22:07:47Z
plan0_scope: []
reviewed_tip: a977a6c2819dfa6dff5ea30895eb65c2204fa49a
plan_verify: [python3 -m pytest -q plugin/tests/test_kalevala_levels.py, python3 -m pytest -q plugin/tests/test_kalevala.py]
lane_branch: foreman/T-5041
base: 68fb611b2c5c1818898ed84da365ada65be770c3
base_tree: 36a7b85b667be2bebe416b900e689021752ff808
review_tree: 36a7b85b667b
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T19:06:16Z
changes_asked_tree: 36a7b85b667b
run_kept: ~/.claude/foreman.lanes/T-5041
pilot_tip: 68fb611b2c5c1818898ed84da365ada65be770c3
pilot_code: c6d3dc977504
pilot_ok: [intent:68fb611b2c5c1818898ed84da365ada65be770c3, adversary:68fb611b2c5c1818898ed84da365ada65be770c3, edge:68fb611b2c5c1818898ed84da365ada65be770c3]
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-5041 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_levels.py, plugin/lib/sampo/levels.p
pilot_for: tip:ff800e5481a791aa040c5f39f9af14384e2cc29b
pilot_done_at: 2026-11-29T05:03:22Z
pilot_exc_tip: ff800e5481a791aa040c5f39f9af14384e2cc29b
pilot_exc_tries: 3
pilot_inputs: 1fcdf1121ce19a13196ee60ded961ccfb130ed7dbb78efd52d3fb11f206dfb34
pilot_exc_code: 4daa2c3614ed
pilot_exc_at: 2026-11-29T05:03:22Z
pilot_done_for: tip:ff800e5481a791aa040c5f39f9af14384e2cc29b
pilot_done_tip: ff800e5481a791aa040c5f39f9af14384e2cc29b
pilot_outcome: exception
deferred_to: T-9667
deferred_tree: 36a7b85b667b
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/setup.py, 7 left out; hook, guard, schema or migration path: plugin/hooks/compact, plugin/lib/fmguard.py, plugin/tests/fixtures/harness_guard.py, 9 left out
accepted_tip: a977a6c2819dfa6dff5ea30895eb65c2204fa49a
accepted_at: 1796337303.7
parked_tip: 68fb611b2c5c1818898ed84da365ada65be770c3
parked_for: T-9476
dead_ask_said: 68fb611b2c5c1818898ed84da365ada65be770c3
pilot_gate_key: 68fb611b2c5c1818898ed84da365ada65be770c3|14c94b96a7b881dc09ce5f92fb55984b923274c7d104949ed335956d959cdfda
lane: ~/.claude/foreman.lanes/T-5041
lane_born: 2026-12-03T05:37:14Z
builder: 2026-12-03T05:37:42Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane_started: 2026-12-03T05:38:04Z
---
# Kalevala levels: one generic level type that selects among the setups below it, behind a signal floor (slice of T-4339)
## Raw request
> Kalevala levels: one generic level type that selects among the setups below it, behind a signal floor (slice of T-4339)
## Interpretation
Reading 1 (chosen): a pure new module levels.py holding the generic level (select with a signal floor, stack of N levels); wiring to the CLI is a later slice. Reading 2 (ruled out): editing kalevala.py select/gen directly, because that mixes with other slices and gen/select judge tower generations, not setups.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a level in plugin/lib/sampo/levels.py takes units (setup ids with per-scenario graded results), selects the best by closed scenarios, and returns 'not enough signal' instead of choosing when fewer than the floor of samples exist; depth N is N stacked levels from one function, no per-depth code — verify with `python3 plugin/tests/run.py test_levels`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend kalevala.select (kalevala.py:545) with a depth parameter; likely outcome: tangles tower-generation judging with setup selection. 2) do less: only the floor function; fails if depth N has no generic level. 3) new pure module levels.py reusing the exam-score idea of _tower_scores (kalevala.py:451) as injected data; fails if injected results shape mismatches later wiring. Choice 3 (85%): isolated, testable, no edits in shared functions.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_kalevala.py, CHANGELOG.md, plugin/tests/test_kalevala_giant.py, plugin/lib/sampo/cli.py, plugin/tests/test_kalevala_depth.py.
## Execution prompt
## Steps
1. [x] write plugin/tests/test_levels.py first, then plugin/lib/sampo/levels.py (Level, select, signal floor, stack(depth))
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_levels` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 19.4s (1 jobs, 8 at a time; slowest: loader._FailedTest 0s; cpu 6.3 s); 3 more green in the cache / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 148d5c3fa1b2] [world c30dcdb9a4] (2026-11-18T22:10:24Z)
- (ac 1) `python3 plugin/tests/run.py test_levels` → ✗ exit 1 · Ran 18 tests in 18.9s (2 jobs, 8 at a time; slowest: Select 0s, Stack 0s; cpu 6.5 s); 3 more green in the cache / FAILED (1 classes: test_levels.Stack) [ran] [tree 730617e2ba9d] [world c30dcdb9a4] (2026-11-18T22:11:10Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 0 tests in 8.5s (0 jobs, 8 at a time; slowest: ; cpu 3.3 s); 21 more green in the cache / OK [ran] [tree 67026f4c3ee9] [world c30dcdb9a4] [rewound] (2026-11-18T22:49:08Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_4fdc5a64-dd4-23 && python3 plugin/tests/run.py test_levels 2>&1 | tail -8` → ✗ exit 1 · Ran 19 tests in 45.6s (2 jobs, 8 at a time; slowest: Select 0s, Stack 0s; cpu 6.1 s; waited 34 s of 46 s wall for a slot (75%), 54 s summed over jobs); 3 more green in the cache / FAILED (1 classes: test_levels.Stack) [ran] [tree a2b4c92d9c4a] [world c30dcdb9a4] (2026-11-18T22:52:57Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 8 at a time; slowest: ; cpu 3.2 s); 22 more green in the cache / OK [ran] [tree 6942718fa654] [world c30dcdb9a4] [rewound] (2026-11-18T22:53:55Z)
- (audit intent) `Read the criterion against levels.py: select scores units on common closed scenarios, returns not enough signal below the floor; stack/depth run N levels from one recursive function; read depth n=1..6 and floor tests` → ok: all criteria met by the code as read; kalevala._tower_scores returns int counts so wiring needs an adapter, declared as a later slice [tree 5594a56bf914] (2026-11-18T22:54:35Z)
- (audit adversary) `Traced bool floors, non-bool results, empty ids, non-dict units, self-containing levels, MAX_DEPTH, and a shared diamond sub-level built 30 deep` → found one medium (exponential walk of shared sub-levels); fixed with id(level) memo in _run and depth plus a test that hung before the fix and passes now; low finding (one thin-overlap unit empties the common set) documented as known behaviour [tree 5594a56bf914] (2026-11-18T22:54:36Z)
- (audit edge) `Ties, floor equal to sample count, units under floor, disjoint scenarios, empty and nested empty levels, ragged and mixed levels, sibling depth` → ok: edges behave as the tests assert; ragged levels raise; low: one low-overlap unit zeroes the common set, noted [tree 5594a56bf914] (2026-11-18T22:54:36Z)
- (audit operator) `Read MASTER.md and docs/map/files-lib-2.md hunks against levels.py; compared fmlevels.py shim with fmkalevala.py` → ok: docs match code, additive edits, shim follows convention, no import-time work, CHANGELOG left for train time [tree 5594a56bf914] (2026-11-18T22:54:36Z)
- (audit maintainer) `Read test_levels.py against behaviours; each branch has a test that would fail if removed` → ok: shared sub-level gap now covered by the new test; T-5013 overlap unverified [tree 5594a56bf914] (2026-11-18T22:54:37Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the criterion against levels.py and walked each test in test_levels.py by hand (select, floor, depth 1..6 through one recursive _run, ragged, self-holding, shared diamond) against the code.` → The code meets the criterion and each test's expectation traces correctly, but the recorded `run.py test_levels` result for the criterion's own command is a failure (22:52:57, test_levels.Stack) with no passing run of that exact command on the final tree, so I could not confirm green. [tree a8894be39af3] (2026-11-19T17:05:35Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced empty and nested-empty levels, floor equal to the sample count, ties, disjoint scenarios, bool/non-bool results, non-dict units, a cycle, a 30-deep shared diamond and MAX_DEPTH.` → Edges are handled (ValueError or 'not enough signal'; the id(level) memo stops the exponential walk), apart from one low gap: select() skips the MAX_DEPTH check on a memo hit, so only stack()/depth() enforce the height of a shared sub-level met again lower down. [tree a8894be39af3] (2026-11-19T17:05:35Z)
- (audit adversary) `fm-reviewer 2026-11-19: Checked the module for I/O, shell, eval or string interpolation into commands, and for what hostile unit ids, scenario names or floors can do.` → The module is pure and does nothing with the guard, hooks, secrets or shell; hostile floors and results are refused by name, and error text only echoes the caller's own input. [tree a8894be39af3] (2026-11-19T17:05:35Z)
- (audit operator) `fm-reviewer 2026-11-19: Looked at import-time work, call sites and hot paths, and multiplied the cost out: nothing calls the module yet, and a call is O(units x scenarios) per level with each shared level walked once.` → No hot path, no hook and no per-session cost today; the one real defect is the doc edit (a duplicate fmkalevala map entry), found by diffing the lane's files-lib-2.md against trunk's. [tree a8894be39af3] (2026-11-19T17:05:35Z)
- (audit maintainer) `fm-reviewer 2026-11-19: read the lane's docs/map diff after the trunk merge and scanned every lane for a module bullet added beside trunk's own (mapdups.py over 181 lane trees); read the reviewers' notes on the new module's map entry` → met after e1f102c1a: the stale fmkalevala copy the merge left is gone, the lane adds only its own module's bullet; shim, map entry and tests follow the layout of the sibling kalevala modules [tree a8894be39af3] (2026-11-19T17:05:35Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_hooks test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cardauthor test_cloned_config test_close_fields_tail test_close_gates test_code test_code_hardening test_context_tax test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_find test_finish_refusal_round test_firewall test_fits test_followups test_foresight test_funcreview test_gatemap test_genesis test_goal test_hand_close_covered test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_levels test_library test_macros test_map_room test_mcp test_models test_moons_scale test_parallel test_pause_both test_pause_owner test_profile test_prompt_lock test_proof test_racemetrics test_readme test_recover test_redefinitions test_relate test_release test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run_cache test_sampo_spelling test_scaffold test_scout test_second test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_survey test_snapshots test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_ui_signals test_unattended test_visibility test_wants_hardening && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm measure, wired · ✗ exit 1 · test_docexamples.DocExamples · Ran 2457 tests in 1473.5s (1405 jobs, 4 at a time; slowest: Rendered 56s, LeanKindGateHookDelay 33s, ExamGen.test_exists_parts_and_trigger_scenarios_render_check_and_grade 32s; cpu 1885.9 s; waited 1458 s of 1473 s wall for a slot (99%), 3720 s summed over jobs; left free slots to others: a priority run 2 s of 1473 s wall); 2639 more green in the cache / FAILED (1 classes: test_docexamples.DocExamples) [ran] [tree a8894be39af3] [world c30dcdb9a4] (2026-11-21T17:57:30Z)
- (ac 1) `python3 plugin/tests/run.py test_levels` → ✗ exit 1 · Ran 1 tests in 63.5s (2 jobs, 16 at a time; slowest: DoctorThresholds 1s, loader._FailedTest 0s; cpu 8.3 s; waited 40 s of 63 s wall for a slot (63%), 60 s summed over jobs) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 9f2fe13b8125] [world c30dcdb9a4] (2026-11-21T21:40:02Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 20 tests in 32.8s (3 jobs, 16 at a time; slowest: DoctorThresholds 1s, Select 0s, Stack 0s; cpu 8.0 s; waited 20 s of 33 s wall for a slot (61%), 35 s summed over jobs) / OK [ran] [tree bdb0bc50b533] [world c30dcdb9a4] [rewound] (2026-11-21T21:41:07Z)
- (ac 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 1 tests in 9.5s (1 jobs, 16 at a time; slowest: DoctorThresholds 0s; cpu 4.1 s); 19 more green in the cache / OK [ran] [tree bdb0bc50b533] [world c30dcdb9a4] (2026-11-21T21:41:21Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → ✗ exit 1 · Ran 1 tests in 10.5s (2 jobs, 16 at a time; slowest: DoctorThresholds 0s, loader._FailedTest 0s; cpu 9.2 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 01368bd028a5] [world c30dcdb9a4] (2026-11-27T21:30:48Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 21 tests in 9.7s (4 jobs, 16 at a time; slowest: DoctorThresholds 0s, Select 0s, Stack 0s; cpu 8.7 s) / OK [ran] [tree ad16fe8e4f63] [world c30dcdb9a4] (2026-11-27T21:31:11Z)
- (step 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 118 tests in 32.7s (50 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsImpactResolve 3s, Site 2s; cpu 45.3 s; waited 10 s of 33 s wall for a slot (31%), 111 s summed over jobs); 36 more green in the cache / OK [ran] [tree fbb33cb185df] [world c30dcdb9a4] (2026-11-27T21:31:53Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 21 tests in 8.9s (4 jobs, 16 at a time; slowest: DoctorThresholds 0s, Units 0s, Select 0s; cpu 6.5 s) / OK [ran] [tree aa31149c465a] [world c30dcdb9a4] (2026-11-27T21:32:12Z)
- (ac 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: DoctorThresholds 0s; cpu 2.9 s); 20 more green in the cache / OK [ran] [tree aa31149c465a] [world c30dcdb9a4] (2026-11-27T21:32:20Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → ✗ exit 1 · Ran 26 tests in 9.5s (4 jobs, 16 at a time; slowest: DoctorThresholds 0s, Stack 0s, Select 0s; cpu 8.5 s) / FAILED (2 classes: test_levels.Stack, test_levels.Units) [ran] [tree 222ea891c9c0] [world c30dcdb9a4] (2026-11-27T21:35:24Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 26 tests in 9.2s (4 jobs, 16 at a time; slowest: DoctorThresholds 0s, Units 0s, Select 0s; cpu 8.5 s) / OK [ran] [tree 3f26039e22ea] [world c30dcdb9a4] (2026-11-27T21:35:43Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 30 tests in 9.5s (4 jobs, 16 at a time; slowest: DoctorThresholds 0s, Units 0s, Stack 0s; cpu 8.6 s) / OK [ran] [tree 57a66f877768] [world c30dcdb9a4] (2026-11-27T21:39:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 57a66f877768] (2026-11-27T22:10:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 57a66f877768] (2026-11-27T22:10:48Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree b5f3666efb64] (2026-11-27T22:28:59Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree b5f3666efb64] (2026-11-27T22:28:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b5f3666efb64] (2026-11-28T01:34:59Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b5f3666efb64] (2026-11-28T09:16:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b5f3666efb64] (2026-11-28T12:05:21Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree b5f3666efb64] (2026-11-28T17:35:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b5f3666efb64] (2026-11-28T17:35:01Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree b5f3666efb64] (2026-11-28T22:04:50Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree b5f3666efb64] (2026-11-28T22:04:50Z)
- (audit intent) `fm audit run (findings deferred to T-7868)` → ok [tree b5f3666efb64] (2026-11-29T05:32:54Z)
- (audit adversary) `fm audit run (findings deferred to T-7868)` → ok [tree b5f3666efb64] (2026-11-29T05:32:54Z)
- (audit edge) `fm audit run (findings deferred to T-7868)` → ok [tree b5f3666efb64] (2026-11-29T05:32:54Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 1 tests in 16.4s (1 jobs, 14 at a time; slowest: DoctorThresholds 0s; cpu 6.2 s; waited 8 s of 16 s wall for a slot (49%), 8 s summed over jobs); 29 more green in the cache / OK [ran] [tree 36a7b85b667b] [world c30dcdb9a4] (2026-12-01T18:32:17Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_levels test_kalevala` → exit 0 · Ran 1 tests in 30.5s (1 jobs, 14 at a time; slowest: CloseWithoutKalevala 2s; cpu 20.4 s); 172 more green in the cache / OK [ran] [tree 36a7b85b667b] [world c30dcdb9a4] (2026-12-01T18:34:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 36a7b85b667b] (2026-12-01T19:09:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 36a7b85b667b] (2026-12-01T19:09:05Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 36a7b85b667b] (2026-12-01T19:09:05Z)
- (audit intent) `fm audit run (findings deferred to T-9667)` → ok [tree 36a7b85b667b] (2026-12-01T20:39:40Z)
- (audit adversary) `fm audit run (findings deferred to T-9667)` → ok [tree 36a7b85b667b] (2026-12-01T20:39:41Z)
- (audit edge) `fm audit run (findings deferred to T-9667)` → ok [tree 36a7b85b667b] (2026-12-01T20:39:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 36a7b85b667b] (2026-12-01T20:53:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 36a7b85b667b] (2026-12-01T20:53:45Z)
- (audit intent) `fm audit run (findings deferred to T-9667)` → ok [tree 36a7b85b667b] (2026-12-01T20:53:45Z)
- (step 1) `python3 plugin/tests/run.py test_levels` → exit 0 · Ran 1 tests in 16.5s (1 jobs, 14 at a time; slowest: DoctorThresholds 1s; cpu 5.7 s); 29 more green in the cache / OK [ran] [tree 36a7b85b667b] [world c30dcdb9a4] (2026-12-02T00:33:16Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-5041 && python3 plugin/tests/run.py test_levels 2>&1 | tail -8` → exit 0 · Ran 30 tests in 33.5s (4 jobs, 16 at a time; slowest: DoctorThresholds 0s, Stack 0s, Units 0s; cpu 17.2 s; waited 6 s of 34 s wall for a slot (17%), 12 s summed over jobs) / OK [ran] [tree 51368c2c710f] [world c30dcdb9a4] (2026-12-03T12:45:36Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-5041 && nice -n 15 python3 plugin/tests/run.py test_levels 2>&1 | tail -8` → exit 0 · Ran 1 tests in 9.7s (1 jobs, 16 at a time; slowest: DoctorThresholds 0s; cpu 6.7 s); 29 more green in the cache / OK [ran] [tree f96066efea56] [world c30dcdb9a4] (2026-12-03T13:10:49Z)
- (audit intent) `builder self-review at tip 36ac883005; lead check: trunk merged, criteria and repo-shape re-run in the lane` → python3 plugin/tests/run.py test_levels in the lane: OK (select/floor/stack depth N via one nested loop, no per-depth code; matches the criterion) [tree f96066efea56] (2026-12-03T13:11:23Z)
- (audit adversary) `builder self-review at tip 36ac883005; lead check: trunk merged, criteria and repo-shape re-run in the lane` → pure module, no I/O/exec/secrets/guard code; read bool/nan/inf/overflow floors and results, MAX_DEPTH bound, name uniqueness across subtrees: refused by name, no hole [tree f96066efea56] (2026-12-03T13:11:24Z)
- (audit edge) `builder self-review at tip 36ac883005; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_levels OK; ties (contested, exact Fraction means), floor equal to count, lone setup, empty and ragged levels, open scenarios behave as tests assert [tree f96066efea56] (2026-12-03T13:11:24Z)
- (audit intent) `builder self-review at tip a977a6c281; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_levels 29 ok in lane; criterion met: select by closed scenarios, floor gives not enough signal, one stack function for depth N [tree 474ac6df1aef] (2026-12-03T22:34:53Z)
- (audit adversary) `builder self-review at tip a977a6c281; lead check: trunk merged, criteria and repo-shape re-run in the lane` → levels.py imports only dataclasses, math, collections.abc, fractions: no I/O, exec, shell, secrets or guard code; diff vs trunk touches no guard files; no secfindings for T-5041 [tree 474ac6df1aef] (2026-12-03T22:34:53Z)
- (audit edge) `builder self-review at tip a977a6c281; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_levels 29 ok; test_kalevala_levels+test_kalevala 130 pass; test_docs test_left_out test_fast_equiv 196 ok; ties, floor equal to count, lone setup, empty and ragged levels covered [tree 474ac6df1aef] (2026-12-03T22:34:54Z)
## Log
- 2026-11-18T21:00:50Z created
- 2026-11-18T21:01:38Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_levels`
- 2026-11-18T21:37:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5041.builder.md
- 2026-11-18T22:07:47Z focused
- 2026-11-18T22:07:47Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T22:49:29Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T17:05:34Z review nit (LOW) wf_4fdc5a64-dd4-23/plugin/lib/sampo/levels.py:132: A memo hit in `_run` returns before the MAX_DEPTH check. A level first reached shallow and again deep through another sibling can sit deeper than MAX_DEPTH in a direct `select()` call. `depth()` and `stack()` do catch it. Recursion is still bounded because the memo prevents re-walking. Fix: Either document that `select` leaves the shared-level height check to `depth`/`stack`, or store each level's height in the memo and check `len(path) + height <= MAX_DEPTH` on a hit.
- 2026-11-19T17:05:36Z check started on e1f102c1a (pid 1495754, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5041.log)
- 2026-11-19T17:05:36Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T20:53:49Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T17:57:30Z its lane's check is red: test_docexamples.DocExamples (tip e1f102c1a; no retry until the tip moves)
- 2026-11-21T19:33:27Z land: parked: conflicts with foreman/build: MASTER.md
- 2026-11-21T21:35:04Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_4fdc5a64-dd4-23 removed, work kept on worktree-wf_4fdc5a64-dd4-23 — recovery 1 of 2: merge conflict
- 2026-11-21T21:35:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5041.builder.md
- 2026-11-21T21:36:27Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a6cda045a08b1eb09: its start point is now this checkout's (was cae11e48d); work done in the other is not in this diff
- 2026-11-21T21:36:27Z focused
- 2026-11-22T01:20:29Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a6cda045a08b1eb09 removed, work kept on worktree-agent-a6cda045a08b1eb09 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T08:32:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5041.builder.md
- 2026-11-27T11:52:51Z planning pass: scope plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala_levels.py
- 2026-11-27T21:28:42Z lane: ~/.claude/foreman.lanes/T-5041 on foreman/T-5041
- 2026-11-27T21:28:44Z focused
- 2026-11-27T21:28:52Z rewind: the working files (tree 8b76f5109e56) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-27T21:29:49Z set scope=['plugin/lib/sampo/kalevala_levels.py', 'plugin/lib/sampo/kalevala.py', 'plugin/tests/test_kalevala_levels.py', 'plugin/lib/sampo/levels.py', 'plugin/tests/test_levels.py', 'plugin/lib/fmlevels.py', 'MASTER.md', 'docs/map/files-lib-2.md']
- 2026-11-27T21:29:50Z scope widened: levels.py, test_levels.py, fmlevels.py shim, MASTER.md bullet, docs/map line: the criterion names levels.py and test_levels; kalevala_levels.py has no stack and no per-scenario units, so it stays as is (T-5013)
- 2026-11-27T22:29:00Z lane pilot: changes needed: intent with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/sampo/levels.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T22:47:44Z blocked: its builder stopped with nothing running in its lane for 0.6 h and never returned (its andon: # ANDON: T-5041 exact tie for best (fix round 1)); its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T23:31:04Z lane pilot: reviewed at ff800e5481a7, changes needed: waiting for the builder's next commit
- 2026-11-28T00:33:39Z lane pilot: reviewed at ff800e5481a7, changes needed: waiting for the builder's next commit
- 2026-11-28T22:07:40Z lane pilot: reviewed at ff800e5481a7, changes needed: waiting for the builder's next commit
- 2026-11-28T22:52:48Z lane pilot: reviewed at ff800e5481a7, changes needed: waiting for the builder's next commit
- 2026-11-29T03:18:20Z lane pilot: reviewed at ff800e5481a7, changes needed: waiting for the builder's next commit
- 2026-11-29T04:18:21Z lane pilot: reviewed at ff800e5481a7, changes needed: waiting for the builder's next commit
- 2026-11-29T05:03:22Z lane pilot: reviewed at ff800e5481a7, changes needed: waiting for the builder's next commit
- 2026-11-29T05:55:06Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-29T05:55:07Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-29T05:57:13Z follow-ups settled: f-dc5a3df2 dropped
- 2026-12-01T18:02:49Z unblocked: its builder process died, not a code failure: retry
- 2026-12-01T18:31:44Z focused
- 2026-12-01T20:50:02Z andon: an exact tie for best stays 'not enough signal' (choosing between equal means is arbitrary and breaks 'selects the best'); the builder's assumption is adopted
- 2026-12-01T20:50:03Z scope: plugin/tests/test_context_tax.py is in the edit log only; the lane's diff against foreman/build is 5 files (MASTER.md, docs/map/files-lib-2.md, fmlevels.py, levels.py, test_levels.py), all in scope, so no change of it lands
- 2026-12-01T22:03:44Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-01T22:07:20Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-02T11:11:57Z blocked: T-5041 stopped a third time (red after merge) after 2 recoveries: attempt 1 at 2026-12-01T18:28:12Z (?); attempt 2 at 2026-12-02T00:30:41Z (?)
- 2026-12-03T05:31:55Z lane removed: ~/.claude/foreman.lanes/T-5041 (branch foreman/T-5041 kept: not merged)
- 2026-12-03T05:33:44Z unblocked
- 2026-12-03T05:37:14Z lane: ~/.claude/foreman.lanes/T-5041 on foreman/T-5041
- 2026-12-03T05:37:21Z focused
- 2026-12-03T05:37:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5041.builder.md
- 2026-12-03T05:51:56Z fm run: resumed lane; no uncommitted work to keep (tree 36a7b85b66 clean, HEAD 68fb611b2c). test_levels 30 OK, test_kalevala_levels 20 OK, test_kalevala 110 OK on HEAD. Close refused in lane (builder task): main thread to sampo lane rm then task finish with the audit, lens, docs and lesson fields.
- 2026-12-03T13:11:26Z speed note: 2 child process line(s) moved or replaced within their file (net 0 or less there, not blocked): plugin/lib/sampo/hooks.py: proc = subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "sta…; plugin/lib/sampo/hooks.py: proc.wait(timeout=LANE_START_S)
- 2026-12-03T13:11:26Z speed note: 51 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bus.py: out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", …; plugin/lib/sampo/bus.py: has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{bran…; plugin/lib/sampo/bus.py: return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T22:34:55Z speed note: 2 child process line(s) moved or replaced within their file (net 0 or less there, not blocked): plugin/lib/sampo/hooks.py: proc = subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "sta…; plugin/lib/sampo/hooks.py: proc.wait(timeout=LANE_START_S)
- 2026-12-03T22:34:55Z speed note: 51 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bus.py: out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", …; plugin/lib/sampo/bus.py: has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{bran…; plugin/lib/sampo/bus.py: return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [dropped: filed as its own task T-7882; a pipeline defect, not T-5041 work] PERFORMANCE: trains are slow and small: one-lane train T-5041 took 22 min (live gate extra modules ran to the 900 s wall). Size trains up and cut the per-train fixed cost; target 20+ lanes an hour. (f-dc5a3df2 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5013 [FEATURE M, active, 3 steps] Generic Kalevala level: units, signal-floor select, geometric budget share and wall-clock cap (slice of T-3312)
- T-5043 [FEATURE M, active, 1 steps] Kalevala result cache and geometric level budget (slice of T-4339)
- T-5014 [FEATURE M, planned, 1 steps] kalevala gen writes a GIANT task for the generation (slice of T-4337)
- decision 2026-11-02: [costly] [reverses: queued and starts automatically once gen-0's DONE-WHEN holds] [cites: user steer 2026-11-02: Honestly integrate MOOMSHOT into ea…
## Close fields
CHANGELOG: Kalevala levels: one generic level selects the best of its units by closed scenarios, answers "not enough signal" below a floor, and stacks N levels through one function (T-5041).
TITLE: Kalevala generic level with signal floor and stacked depth (T-5041)
LESSON: A comparison across units that graded different scenarios must score on the scenarios all of them graded, or the unit with the easiest set wins.
NUMBERS: none: a new pure module, no measured metric changed.
DOCS: MASTER.md bullet and docs/map/files-lib-2.md line for fmlevels.
## Preflight
Changed in scope since this was planned (2026-11-18): MASTER.md, docs/map/files-lib-2.md, plugin/lib/fmlevels.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/levels.py, plugin/tests/test_kalevala_levels.py, plugin…; re-ground the plan against them before editing
