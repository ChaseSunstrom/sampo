---
id: T-8392
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_measure.py, plugin/tests/test_suite_hygiene.py, plugin/tests/test_docs.py, plugin/tests/test_run.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:21Z
updated: 2026-12-01T03:24:48Z
asked: derived
batch: [T-7167, T-7754, T-7810, T-7897, T-7975, T-8016, T-8073, T-8209]
inferred_deps: [T-3105]
inferred_why: T-3105: named in its request
---
# Batch: test_suite_hygiene ConfigDir fails on f…; Trunk red: test_docs.PluginFiles, test_…; Trunk red: test_big_tiers.Ti…
## Raw request
> T-7167: FIX: test_suite_hygiene ConfigDir fails on foreman/build: test_measure.py line 647 sets CLAUDE_CONFIG_DIR without self.safe_config_dir() and is not in CONFIG_DIR_NEVER_LAUNCHES (found by T-4968's merge run)
> T-7754: Trunk red: test_docs.PluginFiles, test_run.EnvClassified
> 
> The full suite fails these classes on trunk before 8d8331208 (the verify of T-3330 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-7810: Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_design_lint.Site, test_docs.PluginFiles, test_kalevala_landed.Landed, test_night.KalevalaNight, test_panels_term.Look, test_panels_term.Width, 6 left out
> 
> The full suite fails these classes on trunk before b59b90631 (the verify of T-5511 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-7897: Trunk red: test_design_lint.Site, test_docs.PluginFiles, test_guard.DataPythonAfter, test_kalevala_landed.Landed, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_site_sampo.Tokens, 2 left out
> 
> The full suite fails these classes on trunk before 0aa5e6250 (the verify of T-5499 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-7975: Trunk red: test_design_lint.Site, test_docs.PluginFiles, test_kalevala_landed.Landed, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_site_sampo.Tokens, test_state_write_inventory.StateWriteInventory, 1 left out
> 
> The full suite fails these classes on trunk before 3ecfc6752 (the verify of T-3105 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-8016: Trunk red: test_design_lint.Site, test_docs.PluginFiles, test_kalevala_landed.Landed, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_site_sampo.Tokens, test_state_write_inventory.StateWriteInventory, 1 left out
> 
> The full suite fails these classes on trunk before e3ec911ac (the verify of T-3290 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-8073: Trunk red: test_design_lint.Site, test_docs.PluginFiles, test_docs.Skills, test_fmpy.RegexPrograms, test_guard.DataPythonAfter, test_guard.DataTools, test_guard.FrictionFalseBlocks, test_guard.InterpreterCd, 30 left out
> 
> The full suite fails these classes on trunk before e4b6436b1 (the verify of T-5010 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-8209: Trunk red: test_design_lint.Site, test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 4 left out
> 
> The full suite fails these classes on trunk before 6fe936842 (the verify of T-5019 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
## Interpretation
Reading 1: do T-7167, T-7754, T-7810, T-7897, T-7975, T-8016, T-8073, T-8209 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8392. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7167: test_suite_hygiene ConfigDir passes on foreman/build with test_measure.py using the safe config dir — verify with `python3 plugin/tests/run.py test_suite_hygiene`
- [ ] T-7754: test_docs.PluginFiles and test_run.EnvClassified pass on trunk — verify with `python3 plugin/tests/run.py test_docs -k PluginFiles`
- [ ] T-7810: test_big_tiers.TiersUnchanged passes on trunk — verify with `python3 plugin/tests/run.py test_big_tiers -k TiersUnchanged`
- [ ] T-7897: test_design_lint.Site passes on trunk — verify with `python3 plugin/tests/run.py test_design_lint -k Site`
- [ ] T-7975: test_kalevala_landed.Landed passes on trunk — verify with `python3 plugin/tests/run.py test_kalevala_landed -k Landed`
- [ ] T-8016: test_state_write_inventory.StateWriteInventory passes on trunk — verify with `python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory`
- [ ] T-8073: test_guard.DataPythonAfter passes on trunk — verify with `python3 plugin/tests/run.py test_guard -k DataPythonAfter`
- [ ] T-8209: test_map_room.MapRoom passes on trunk — verify with `python3 plugin/tests/run.py test_map_room -k MapRoom`
## Non-goals
## Approach (options → choice → why)
1. Fix each red class at its root, one failing run per class first: T-7167 by making test_measure.py line 647 use self.safe_config_dir() (or listing the test in CONFIG_DIR_NEVER_LAUNCHES at plugin/tests/test_suite_hygiene.py:247 only if no headless child starts from it), and for the other seven members reproduce each named class with `python3 plugin/tests/run.py MODULE -k CLASS`, find what turned it red on trunk (git log on the named commit, the test's own assertion) and fix that cause. Fails if: a class passes alone but fails in the full suite, which means the cause is shared state between tests, not the class. Likely outcome: a few classes share one cause (test_design_lint.Site, test_docs.PluginFiles, test_panels_term) and one fix clears several. 2. Reuse the existing helpers: safe_config_dir and the CONFIG_DIR_NEVER_LAUNCHES list already guard the config-dir tests, so each red class gets the same guard as its siblings. Fails if: the classes do not share the config-dir cause, which is likely for test_docs and test_design_lint. 3. Do less: fix only T-7167 (the config-dir test) and T-7754 (test_docs.PluginFiles and test_run.EnvClassified), then capture the other six members as follow-ups with the class name and the commit they went red on. Fails if: the trunk stays red for the other classes, so the full gate keeps refusing every ship. Likely outcome: the gate still refuses, and the six stay open. Choice 1 (60%): fix each class at its cause, grouping classes with one shared cause, because the batch is meant to clear trunk and option 3 leaves the gate red.
## Risks and rollback
Touches test files and the guard and config-dir helpers they use. A change to a shared helper (safe_config_dir or the design lint check) could turn green tests red elsewhere, so the full suite runs once at close. Rollback: revert the batch merge commit; each class fix is a separate hunk.
## Execution prompt
## Steps
1. [ ] T-7167: reproduce the ConfigDir failure in test_suite_hygiene, then set the config dir through safe_config_dir in test_measure.py line 647  <- CURRENT
2. [ ] T-7754: reproduce test_docs.PluginFiles and test_run.EnvClassified alone, then fix each cause
3. [ ] T-7810: reproduce test_big_tiers.TiersUnchanged and fix its cause
4. [ ] T-7897: reproduce test_design_lint.Site and fix its cause
5. [ ] T-7975: reproduce test_kalevala_landed.Landed and fix its cause
6. [ ] T-8016: reproduce test_state_write_inventory.StateWriteInventory and fix its cause
7. [ ] T-8073: reproduce test_guard.DataPythonAfter and fix its cause
8. [ ] T-8209: reproduce test_map_room.MapRoom and fix its cause
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:21Z created
- 2026-12-01T03:24:48Z set scope=['plugin/tests/test_measure.py', 'plugin/tests/test_suite_hygiene.py', 'plugin/tests/test_docs.py', 'plugin/tests/test_run.py']
## Follow-ups captured
