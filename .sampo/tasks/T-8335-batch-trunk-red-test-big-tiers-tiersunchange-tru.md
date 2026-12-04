---
id: T-8335
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/big.py, plugin/tests/test_big_tiers.py, plugin/lib/sampo/bigview.py]
depends_on: []
source: trunk-red
created: 2026-11-29T23:26:12Z
updated: 2026-12-01T08:20:36Z
asked: derived
batch: [T-6889, T-6951, T-7120, T-7283, T-7336, T-7417, T-7703, T-7715]
inferred_deps: [T-3971]
inferred_why: T-3971: named in its request
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_draft_verify]
base: e312e1fdbf9a98e74528dd290c4a87f81cff22f4
base_tree: d1802e428936e9dfba52c57ad7aa9ece9ccc6e15
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-01T05:53:25Z
plan0_scope: [plugin/lib/sampo/big.py, plugin/tests/test_big_tiers.py, plugin/lib/sampo/bigview.py]
builder_model: haiku
review_tree: 968704cb8ed2
changes_asked: ad76524c4cd2628f8
changes_asked_at: 2026-12-01T06:19:17Z
changes_asked_tree: e4a1bb39fc6a
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/_plant_t8335.py
verified: strong
pilot_tip: 86c3cd9a6a9f50bd6a164e2c97d441f5032e4ab6
pilot_inputs: 71b9c4b2dab6e937ba088e1e55eb09a5b6d57bf8524d41f3ee365900505c667f
pilot_code: 9bd9ddc77bdd
pilot_ok: [adversary:86c3cd9a6a9f50bd6a164e2c97d441f5032e4ab6, edge:86c3cd9a6a9f50bd6a164e2c97d441f5032e4ab6]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: exception
pilot_reason: sampo: refused: T-8335 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: T-8335 fix round 1 — no edits made (answer it with sampo lane andon). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens) and the lines it
pilot_for: 2026-12-01T06:31:30Z
pilot_done_for: 2026-12-01T06:31:30Z
pilot_done_tip: 86c3cd9a6a9f50bd6a164e2c97d441f5032e4ab6
pilot_done_at: 2026-12-01T06:46:58Z
pilot_exc_tip: 86c3cd9a6a9f50bd6a164e2c97d441f5032e4ab6
pilot_exc_tries: 1
pilot_exc_code: 9bd9ddc77bdd
pilot_exc_at: 2026-12-01T06:46:58Z
recoveries: [run_unfinished@2026-12-01T06:50:36Z]
builder_returned: 2026-12-01T07:41:52Z
returned_tip: 880fe9a0fa491657c1e7129af820c64a88b91837
lane_stop: merged 2026-12-01T08:20:24Z
---
# Batch: Trunk red: test_big_tiers.TiersUnchange…; Trunk red: test_big_tiers.TiersUnchange…; Trunk red: test_big_tiers.Ti…
## Raw request
> T-6889: Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_night.KalevalaNight, 7 left out
> 
> The full suite fails these classes on trunk before 44418235f (the verify of T-3959 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-6951: Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_night.KalevalaNight, 7 left out
> 
> The full suite fails these classes on trunk before 51220b14b (the verify of T-3971 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-7120: Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, 9 left out
> 
> The full suite fails these classes on trunk before 2808efe0a (the verify of T-4209 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-7283: Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, 9 left out
> 
> The full suite fails these classes on trunk before 0829a765c (the verify of T-4301 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-7336: Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_kalevala_landed.Landed, test_map_room.MapRoom, test_night.KalevalaNight, 8 left out
> 
> The full suite fails these classes on trunk before 41b4738bc (the verify of T-4983 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-7417: Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_core.LazyPatterns, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, 10 left out
> 
> The full suite fails these classes on trunk before c46fb91df (the verify of T-3843 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-7703: Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_core.LazyPatterns, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, 10 left out
> 
> The full suite fails these classes on trunk before 498c1dc51 (the verify of T-4988 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-7715: Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_core.LazyPatterns, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, 10 left out
> 
> The full suite fails these classes on trunk before a21d010cf (the verify of T-3268 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
## Interpretation
Eight trunk-red batch members (T-6889, T-6951, T-7120, T-7283, T-7336, T-7417, T-7703, T-7715) each name a full-suite red on trunk before their merge commit, with the classes listed in the brief (test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_night.KalevalaNight, test_core.LazyPatterns, test_design_lint.Site, and more). Reading 1 (chosen): one batch, one cause search, one gate run. The classes share their red, so one cause is likely. Reading 2 (ruled out): each member alone; the same red classes would be diagnosed eight times.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6889 each class named in the brief is green on the current trunk, with the commit that turned it red recorded in the task log — verify with `python3 plugin/tests/run.py test_big_tiers test_cli test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night`
- [x] T-6951 test_big_tiers.TiersUnchanged passes, and a planted bare S, M, L tier literal in plugin/lib/sampo still fails it — verify with `python3 plugin/tests/run.py test_big_tiers`
- [x] T-7120 test_core.LazyPatterns and test_design_lint.Site pass on trunk — verify with `python3 plugin/tests/run.py test_core test_design_lint`
- [x] T-7283 test_docs.PluginFiles passes with every plugin file the docs name present — verify with `python3 plugin/tests/run.py test_docs`
- [x] T-7336 test_kalevala_landed.Landed and test_night.KalevalaNight pass on trunk — verify with `python3 plugin/tests/run.py test_kalevala_landed test_night`
- [x] T-7417 test_cli.HelpRegistrations passes with every registered verb in the help text — verify with `python3 plugin/tests/run.py test_cli`
- [x] T-7703 test_guard.KnownVars passes with every env var the guard reads listed — verify with `python3 plugin/tests/run.py test_guard`
- [x] T-7715 test_map_room.MapRoom passes on trunk — verify with `python3 plugin/tests/run.py test_map_room`
- [x] T-8335 no class named in the eight briefs is red on trunk after the batch, and no merge was reverted for them — verify with `python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night`
## Non-goals
## Approach (options → choice → why)
Scope: the shared red. The classes that fail include source-shape tests (TiersUnchanged scans plugin/lib/sampo for bare S, M, L tier literals; PluginFiles, LazyPatterns, KnownVars and HelpRegistrations read the code, the docs or the help text), so one recent change to a shared module probably turned them red. The fix is found from the commit, not guessed.  Options: 1. Find the commit that turned each class red (the first parent of each member's merge commit, then the first failing commit), read its assertion, and fix the code or the test that is wrong, one cause at a time. Fails if: the classes turned red in different commits with different causes, so each needs its own fix. 2. Do less: fix only the classes that fail alone (the shape tests that name a source literal) and log the rest. Likely outcome: most classes stay red and the trunk stays red. 3. Revert the change that caused the red. Fails if: the change is a merged feature that other tasks need (the brief forbids reverting a merge for these). 4. Use what exists: the lane train already bisects a red verify (train red-class records and sampo lane verify --reset); the red classes come from those records instead of a new run. Fails if: the records are missing for the first parent of these members. Likely outcome: the cause list comes from records, and only the culprit commit is read. 5. Do nothing: leave trunk red and file each member as a follow-up. Fails if: every later merge is judged against a red trunk.  Choice 4 (60%): option 4 reads the stored red-class records first, so the batch starts from the commit that changed each class, and option 1 fixes that cause. Option 3 is ruled out by the brief.
## Risks and rollback
Affected: the full suite (every merge is judged against it), the guard and help text the lane reads, and the docs file map. A wrong fix that loosens a shape test hides a real regression (for example, a bare tier literal). Rollback: revert the fix commit for one culprit; no merge is reverted.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_big_plan.py, plugin/tests/test_lane_brief.py, plugin/tests/test_big_close.py, plugin/tests/test_lanes.py; past FIXes T-6950.
## Execution prompt
## Steps
1. [x] Read the red-class records for each member's first parent (sampo lane verify, train run-cache). Write, for each class, the commit that turned it red. Close a class that a passing run already covers with that evidence.
2. [x] Group the classes by culprit commit. For each culprit, read the one assertion that fails and fix the code or the test that is wrong, test-first where a test is new.
3. [x] Run each class's -k subset only, then the full gates and one review at close. Do not revert a merge for these classes.
## Resume here
## Docs impact
none: test fixture only
## Verification evidence
- (ac 9) `timeout 600 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | tail -150` → ✗ exit 1 · Ran 1299 tests in 479.7s (529 jobs, 14 at a time; slowest: ScriptReadSpeed 30s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 25s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 24s; cpu 656.5 s; waited 425 s of 480 s wall for a slot (89%), 5010 s summed over jobs; left free slots to others: a priority run 69 s, fair share 1 s of 480 s wall); 447 more green in the cache / FAILED (1 classes: test_cli.NewSkipsScopeFold) [ran] [tree e482c42ae474] [world c30dcdb9a4] (2026-12-01T06:01:56Z)
- (ac 9) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED|run.py: .*(failed|class))|failed class" | head -60` → ✗ exit 1 · Ran 1721 tests in 415.4s (633 jobs, 14 at a time; slowest: OptionInventory 31s, ScriptReadSpeed 30s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 24s; cpu 637.8 s; waited 411 s of 415 s wall for a slot (99%), 4878 s summed over jobs; left free slots to others: a priority run 37 s of 415 s wall) / FAILED (1 classes: test_cli.NewSkipsScopeFold) [ran] [tree e482c42ae474] [world c30dcdb9a4] (2026-12-01T06:08:56Z)
- (ac 6) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_cli 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)|failed class" | head -20` → exit 0 · Ran 220 tests in 167.1s (158 jobs, 14 at a time; slowest: ForkServer 6s, DecisionsResearchSelf 5s, StateViews 5s; cpu 93.2 s; waited 164 s of 167 s wall for a slot (98%), 2014 s summed over jobs; left free slots to others: a priority run 29 s of 167 s wall) / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:12:51Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_cli 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)|failed class" | head -20` → exit 0 · Ran 220 tests in 167.1s (158 jobs, 14 at a time; slowest: ForkServer 6s, DecisionsResearchSelf 5s, StateViews 5s; cpu 93.2 s; waited 164 s of 167 s wall for a slot (98%), 2014 s summed over jobs; left free slots to others: a priority run 29 s of 167 s wall) / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:12:51Z)
- (step 1) `python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night` → exit 0 · Ran 497 tests in 182.8s (237 jobs, 14 at a time; slowest: OptionInventory 27s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 23s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 21s; cpu 273.4 s; waited 146 s of 183 s wall for a slot (80%), 1731 s summed over jobs; left free slots to others: a priority run 13 s of 183 s wall); 1249 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:15:59Z)
- (step 2) `python3 plugin/tests/run.py test_big_tiers` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 14 at a time; slowest: ; cpu 5.7 s); 15 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:17:59Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 128 tests in 39.0s (86 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, ChangesAskedRelay 1s, ClosedUnmerged 1s; cpu 50.0 s; waited 18 s of 39 s wall for a slot (47%), 179 s summed over jobs) / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:20:04Z)
- (audit intent) `fm-reviewer read the diff and the batch; the eight named classes run uncached on base dd48616: all green except test_cli.NewSkipsScopeFold` → ok: one-hunk test fix; the test's premise was the T-6991 title-share rule (adf54dc58c); reviewer's ask to split it into its own task declined: the verify commands run test_cli [tree e4a1bb39fc6a] (2026-12-01T06:20:08Z)
- (audit adversary) `fm-reviewer: test-only string change, no shell, path, env or network surface` → ok: none [tree e4a1bb39fc6a] (2026-12-01T06:20:09Z)
- (ac 1) `python3 plugin/tests/run.py test_big_tiers test_cli test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night` → exit 0 · Ran 65 tests in 116.9s (34 jobs, 14 at a time; slowest: Hook 5s, DocsProof 4s, Journey 3s; cpu 43.5 s; waited 76 s of 117 s wall for a slot (65%), 346 s summed over jobs); 1416 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:27:42Z)
- (ac 2) `python3 plugin/tests/run.py test_big_tiers` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T06:17:59Z [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:27:42Z)
- (ac 3) `python3 plugin/tests/run.py test_core test_design_lint` → exit 0 · Ran 9 tests in 62.1s (9 jobs, 14 at a time; slowest: Migrate 4s, Landing 2s, Built 2s; cpu 34.2 s; waited 26 s of 62 s wall for a slot (41%), 108 s summed over jobs; left free slots to others: a priority run 7 s of 62 s wall); 290 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:27:42Z)
- (ac 4) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 25 tests in 27.5s (6 jobs, 14 at a time; slowest: DocsProof 4s, BuilderChores 1s, BoardClose 1s; cpu 20.4 s; waited 7 s of 27 s wall for a slot (25%), 25 s summed over jobs); 184 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:27:42Z)
- (ac 5) `python3 plugin/tests/run.py test_kalevala_landed test_night` → exit 0 · Ran 5 tests in 21.0s (5 jobs, 14 at a time; slowest: Draft 1s, CliTest 0s, Route 0s; cpu 15.9 s); 112 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:27:42Z)
- (ac 6) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 15 tests in 72.9s (13 jobs, 14 at a time; slowest: Journey 3s, Sample 2s, GenesisStep 1s; cpu 33.5 s; waited 37 s of 73 s wall for a slot (51%), 231 s summed over jobs; left free slots to others: a priority run 5 s of 73 s wall); 209 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:27:42Z)
- (ac 7) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 20 tests in 111.6s (10 jobs, 14 at a time; slowest: Hook 3s, Collect 1s, RuleIds 0s; cpu 32.0 s; waited 77 s of 112 s wall for a slot (69%), 290 s summed over jobs; left free slots to others: a priority run 6 s of 112 s wall); 936 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:27:42Z)
- (ac 8) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 14 at a time; slowest: ; cpu 4.6 s); 7 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:27:42Z)
- (ac 9) `python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T06:15:59Z [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:27:42Z)
- (ac 1) `python3 plugin/tests/run.py test_big_tiers test_cli test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night` → exit 0 · Ran 356 tests in 118.5s (152 jobs, 14 at a time; slowest: TaskLifecycle 19s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 10s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 9s; cpu 178.8 s; waited 74 s of 118 s wall for a slot (63%), 573 s summed over jobs); 1125 more green in the cache / OK [ran] [tree e4a1bb39fc6aff562352d4fc0405a609df633a38] [world c30dcdb9a4] (2026-12-01T06:37:09Z)
- (ac 2) `python3 plugin/tests/run.py test_big_tiers` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 14 at a time; slowest: ; cpu 5.3 s); 15 more green in the cache / OK [ran] [tree e4a1bb39fc6aff562352d4fc0405a609df633a38] [world c30dcdb9a4] (2026-12-01T06:37:09Z)
- (ac 3) `python3 plugin/tests/run.py test_core test_design_lint` → exit 0 · Ran 62 tests in 40.7s (29 jobs, 14 at a time; slowest: Migrate 3s, Landing 1s, Built 1s; cpu 47.7 s; waited 6 s of 41 s wall for a slot (15%), 50 s summed over jobs); 237 more green in the cache / OK [ran] [tree e4a1bb39fc6aff562352d4fc0405a609df633a38] [world c30dcdb9a4] (2026-12-01T06:37:09Z)
- (ac 4) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 25 tests in 20.8s (6 jobs, 14 at a time; slowest: DocsProof 4s, BuilderChores 1s, BoardClose 1s; cpu 19.7 s); 184 more green in the cache / OK [ran] [tree e4a1bb39fc6aff562352d4fc0405a609df633a38] [world c30dcdb9a4] (2026-12-01T06:37:09Z)
- (ac 5) `python3 plugin/tests/run.py test_kalevala_landed test_night` → exit 0 · Ran 5 tests in 17.8s (5 jobs, 14 at a time; slowest: Draft 0s, CliTest 0s, Route 0s; cpu 15.6 s); 112 more green in the cache / OK [ran] [tree e4a1bb39fc6aff562352d4fc0405a609df633a38] [world c30dcdb9a4] (2026-12-01T06:37:09Z)
- (ac 6) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 15 tests in 36.3s (13 jobs, 14 at a time; slowest: Journey 2s, Sample 2s, GenesisStep 1s; cpu 32.6 s); 209 more green in the cache / OK [ran] [tree e4a1bb39fc6aff562352d4fc0405a609df633a38] [world c30dcdb9a4] (2026-12-01T06:37:09Z)
- (ac 7) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 20 tests in 30.2s (10 jobs, 14 at a time; slowest: Hook 3s, Collect 1s, RuleIds 0s; cpu 29.4 s); 936 more green in the cache / OK [ran] [tree e4a1bb39fc6aff562352d4fc0405a609df633a38] [world c30dcdb9a4] (2026-12-01T06:37:09Z)
- (ac 8) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 14 at a time; slowest: ; cpu 3.0 s); 7 more green in the cache / OK [ran] [tree e4a1bb39fc6aff562352d4fc0405a609df633a38] [world c30dcdb9a4] (2026-12-01T06:37:09Z)
- (ac 9) `python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night` → exit 0 · Ran 84 tests in 48.6s (46 jobs, 14 at a time; slowest: Migrate 3s, DocsProof 3s, Hook 3s; cpu 52.8 s; waited 15 s of 49 s wall for a slot (32%), 152 s summed over jobs); 1666 more green in the cache / OK [ran] [tree e4a1bb39fc6aff562352d4fc0405a609df633a38] [world c30dcdb9a4] (2026-12-01T06:37:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e4a1bb39fc6a] (2026-12-01T06:37:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e4a1bb39fc6a] (2026-12-01T06:37:50Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | tail -150` → exit 0 · Ran 411 tests in 163.2s (180 jobs, 14 at a time; slowest: TaskLifecycle 24s, CaptureAndIntake 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 205.1 s; waited 101 s of 163 s wall for a slot (62%), 1125 s summed over jobs; left free slots to others: a priority run 6 s of 163 s wall); 1442 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:53:49Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | tail -150` → exit 0 · Ran 411 tests in 163.2s (180 jobs, 14 at a time; slowest: TaskLifecycle 24s, CaptureAndIntake 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 205.1 s; waited 101 s of 163 s wall for a slot (62%), 1125 s summed over jobs; left free slots to others: a priority run 6 s of 163 s wall); 1442 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:53:49Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | tail -150` → exit 0 · Ran 411 tests in 163.2s (180 jobs, 14 at a time; slowest: TaskLifecycle 24s, CaptureAndIntake 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 205.1 s; waited 101 s of 163 s wall for a slot (62%), 1125 s summed over jobs; left free slots to others: a priority run 6 s of 163 s wall); 1442 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:53:49Z)
- (ac 4) `timeout 600 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | tail -150` → exit 0 · Ran 411 tests in 163.2s (180 jobs, 14 at a time; slowest: TaskLifecycle 24s, CaptureAndIntake 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 205.1 s; waited 101 s of 163 s wall for a slot (62%), 1125 s summed over jobs; left free slots to others: a priority run 6 s of 163 s wall); 1442 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:53:49Z)
- (ac 5) `timeout 600 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | tail -150` → exit 0 · Ran 411 tests in 163.2s (180 jobs, 14 at a time; slowest: TaskLifecycle 24s, CaptureAndIntake 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 205.1 s; waited 101 s of 163 s wall for a slot (62%), 1125 s summed over jobs; left free slots to others: a priority run 6 s of 163 s wall); 1442 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:53:49Z)
- (ac 6) `timeout 600 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | tail -150` → exit 0 · Ran 411 tests in 163.2s (180 jobs, 14 at a time; slowest: TaskLifecycle 24s, CaptureAndIntake 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 205.1 s; waited 101 s of 163 s wall for a slot (62%), 1125 s summed over jobs; left free slots to others: a priority run 6 s of 163 s wall); 1442 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:53:49Z)
- (ac 7) `timeout 600 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | tail -150` → exit 0 · Ran 411 tests in 163.2s (180 jobs, 14 at a time; slowest: TaskLifecycle 24s, CaptureAndIntake 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 205.1 s; waited 101 s of 163 s wall for a slot (62%), 1125 s summed over jobs; left free slots to others: a priority run 6 s of 163 s wall); 1442 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:53:49Z)
- (ac 8) `timeout 600 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | tail -150` → exit 0 · Ran 411 tests in 163.2s (180 jobs, 14 at a time; slowest: TaskLifecycle 24s, CaptureAndIntake 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 205.1 s; waited 101 s of 163 s wall for a slot (62%), 1125 s summed over jobs; left free slots to others: a priority run 6 s of 163 s wall); 1442 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:53:49Z)
- (ac 9) `timeout 600 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night 2>&1 | tail -150` → exit 0 · Ran 411 tests in 163.2s (180 jobs, 14 at a time; slowest: TaskLifecycle 24s, CaptureAndIntake 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 205.1 s; waited 101 s of 163 s wall for a slot (62%), 1125 s summed over jobs; left free slots to others: a priority run 6 s of 163 s wall); 1442 more green in the cache / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T06:53:49Z)
- `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night` → exit 0 · Ran 1721 tests in 390.2s (620 jobs, 14 at a time; slowest: OptionInventory 32s, ScriptReadSpeed 27s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 21s; cpu 598.1 s; waited 388 s of 390 s wall for a slot (99%), 3906 s summed over jobs; left free slots to others: a priority run 61 s of 390 s wall) / OK [ran] [tree e4a1bb39fc6a] [world c30dcdb9a4] (2026-12-01T07:32:05Z)
- (ac 1) `python3 plugin/tests/run.py test_big_tiers test_cli test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night` → exit 0 · Ran 459 tests in 101.5s (157 jobs, 14 at a time; slowest: OptionInventory 29s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 24s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 23s; cpu 270.3 s; waited 51 s of 101 s wall for a slot (50%), 372 s summed over jobs; left free slots to others: a priority run 7 s of 101 s wall); 1111 more green in the cache / OK [ran] [tree 968704cb8ed2c7b93d860035162b8220f5bbe115] [world c30dcdb9a4] (2026-12-01T07:47:19Z)
- (ac 2) `python3 plugin/tests/run.py test_big_tiers` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 14 at a time; slowest: ; cpu 5.6 s); 15 more green in the cache / OK [ran] [tree 968704cb8ed2c7b93d860035162b8220f5bbe115] [world c30dcdb9a4] (2026-12-01T07:47:19Z)
- (ac 3) `python3 plugin/tests/run.py test_core test_design_lint` → exit 0 · Ran 64 tests in 31.1s (14 jobs, 14 at a time; slowest: ConfidenceRoutes 5s, Landing 2s, RoundFirst 1s; cpu 35.6 s); 246 more green in the cache / OK [ran] [tree 968704cb8ed2c7b93d860035162b8220f5bbe115] [world c30dcdb9a4] (2026-12-01T07:47:19Z)
- (ac 4) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 31 tests in 21.6s (9 jobs, 14 at a time; slowest: DocsProof 3s, BuilderChores 1s, DocTrace 1s; cpu 23.0 s); 175 more green in the cache / OK [ran] [tree 968704cb8ed2c7b93d860035162b8220f5bbe115] [world c30dcdb9a4] (2026-12-01T07:47:19Z)
- (ac 5) `python3 plugin/tests/run.py test_kalevala_landed test_night` → exit 0 · Ran 2 tests in 16.0s (2 jobs, 14 at a time; slowest: Draft 0s, ScoutDrive 0s; cpu 13.7 s); 132 more green in the cache / OK [ran] [tree 968704cb8ed2c7b93d860035162b8220f5bbe115] [world c30dcdb9a4] (2026-12-01T07:47:19Z)
- (ac 6) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 10 tests in 37.8s (8 jobs, 14 at a time; slowest: Journey 3s, Sample 2s, GenesisStep 1s; cpu 31.1 s; left free slots to others: a priority run 3 s of 38 s wall); 282 more green in the cache / OK [ran] [tree 968704cb8ed2c7b93d860035162b8220f5bbe115] [world c30dcdb9a4] (2026-12-01T07:47:19Z)
- (ac 7) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 19 tests in 46.1s (9 jobs, 14 at a time; slowest: Hook 4s, Collect 1s, RuleIds 1s; cpu 38.5 s); 944 more green in the cache / OK [ran] [tree 968704cb8ed2c7b93d860035162b8220f5bbe115] [world c30dcdb9a4] (2026-12-01T07:47:19Z)
- (ac 8) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 7.3s (0 jobs, 14 at a time; slowest: ; cpu 5.0 s); 7 more green in the cache / OK [ran] [tree 968704cb8ed2c7b93d860035162b8220f5bbe115] [world c30dcdb9a4] (2026-12-01T07:47:19Z)
- (ac 9) `python3 plugin/tests/run.py test_big_tiers test_cli test_core test_design_lint test_docexamples test_docs test_guard test_kalevala_landed test_map_room test_night` → exit 0 · Ran 183 tests in 50.4s (49 jobs, 14 at a time; slowest: BriefIndex 3s, DocsProof 3s, Hook 3s; cpu 54.6 s; waited 12 s of 50 s wall for a slot (25%), 121 s summed over jobs); 1667 more green in the cache / OK [ran] [tree 968704cb8ed2c7b93d860035162b8220f5bbe115] [world c30dcdb9a4] (2026-12-01T07:47:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 968704cb8ed2] (2026-12-01T07:48:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 968704cb8ed2] (2026-12-01T07:48:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 968704cb8ed2] (2026-12-01T07:48:30Z)
## Log
- 2026-11-29T23:26:12Z created
- 2026-12-01T03:34:02Z planning pass: scope plugin/lib/sampo/big.py, plugin/tests/test_big_tiers.py, plugin/lib/sampo/bigview.py
- 2026-12-01T05:53:16Z lane: ~/.claude/foreman.lanes/T-8335 on foreman/T-8335
- 2026-12-01T05:53:25Z focused
- 2026-12-01T05:53:25Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-01T06:16:04Z step 2: on dd48616 the eleven classes run uncached: all green except test_cli.NewSkipsScopeFold (T-8305's review round adf54dc58c added the T-6991 title-share rule to triggers._place; its test's capture shared no word with the host title, so the fold never ran). Fixed the test's capture text to share 'train report' with the host's title; test_cli green uncached (220 tests). Earlier trunk reds of the other classes are not in the run-cache; they are green now, so no culprit to revert.
- 2026-12-01T06:16:24Z criterion 2: planted bare tier tuple in plugin/lib/sampo/_plant_t8335.py made TiersUnchanged fail (_plant_t8335.py:2), then removed
- 2026-12-01T06:18:08Z scope: plugin/tests/test_cli.py is the one red's test (NewSkipsScopeFold, culprit adf54dc58c); its capture text now shares 'train report' with the host title, which the T-6991 rule needs
- 2026-12-01T06:27:54Z done
- 2026-12-01T06:28:06Z committed 74e0c8a682 (1 file)
- 2026-12-01T06:31:30Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T06:46:59Z lane pilot: reviewed at 86c3cd9a6a9f, changes needed: waiting for the builder's next commit
- 2026-12-01T07:33:05Z done
- 2026-12-01T07:33:16Z committed 880fe9a0fa (1 file)
- 2026-12-01T07:41:52Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T08:20:24Z merged foreman/T-8335 in merge train
- 2026-12-01T08:20:36Z lane removed: ~/.claude/foreman.lanes/T-8335
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6849 [FIX M, blocked, 8 steps] Batch: Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegi… — lesson: MASTE…
- T-6838 [FIX M, done, 8 steps] Batch: Trunk red: test_docs.PluginFiles, test_…; Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegi… — lesson: a map fi…
- T-6826 [FIX M, planned, 6 steps] Batch: Trunk red: test_docs.PluginFiles, test_…; Trunk red: test_docs.PluginFiles, test_…; Trunk red: test_run.EnvClass…
- decision 2026-11-30: T-5007: a big child's train lands on big/<PARENT> with the affected tests only; trunk's full gate and FOREMAN_FULL_GATE are not theirs
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala_landed.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/big.py, plugin/lib/sampo/bigview.py; re-ground the plan against them before editing
## Regression test
none: fixture-only change. Before the edit, test_cli.NewSkipsScopeFold failed on this code (the fixture's capture shared no title word with its host, so the T-6991 rule did not fold it); after the edit it passes uncached (test_cli 220 OK).
## Why not caught
none: the T-8305 review round changed the fold rule and no gate ran test_cli before its merge
## Lessons
- a fold rule that needs a shared title word breaks a fixture whose capture shares only a file name: name the shared word in the fixture
## Files touched
- plugin/tests/test_cli.py
- plugin/lib/sampo/_plant_t8335.py
