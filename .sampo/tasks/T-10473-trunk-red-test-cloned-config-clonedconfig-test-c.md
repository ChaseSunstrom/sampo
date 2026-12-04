---
id: T-10473
type: FIX
tier: M
status: planned
priority: low
scope: [plugin/tests/test_cloned_config.py, plugin/tests/test_code_loop_break.py, plugin/tests/test_context_tax.py, plugin/tests/test_design_lint.py, plugin/tests/test_docexamples.py, plugin/tests/test_docs.py, plugin/lib/fmdocs.py, plugin/lib/sampo/docs.py, plugin/tests/test_kalevala_landed.py, plugin/lib/fmkalevala_landed.py, plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/big.py, plugin/tests/test_map_room.py, plugin/tests/test_panels_term.py, plugin/tests/test_readme_claims.py, plugin/tests/test_release.py, plugin/lib/fmrelease.py, plugin/lib/sampo/release.py, release.py, plugin/tests/test_site_sampo.py, plugin/tests/test_state_write_inventory.py, plugin/tests/test_suite_hygiene.py]
depends_on: []
source: trunk-red
created: 2026-12-03T17:05:05Z
updated: 2026-12-03T22:12:40Z
asked: derived
trigger: trunk-red
trigger_key: 04c2cb6a9fdac9d0
trunk_red_classes: [test_cloned_config.ClonedConfig, test_code_loop_break.ForcedEdit, test_context_tax.ContextTax, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_release.PushHold, test_site_sampo.Tokens, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene]
harness_plan: trunk-red
---
# Trunk red: test_cloned_config.ClonedConfig, test_code_loop_break.ForcedEdit,…
## Raw request
> Trunk red: test_cloned_config.ClonedConfig, test_code_loop_break.ForcedEdit, test_context_tax.ContextTax, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed, 8 left out
> 
> The full suite fails these classes on trunk before b6e5249e9 (the verify of T-5517 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> (Filed at low priority: trigger trunk-red has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
## Interpretation
Trunk red: test_cloned_config.ClonedConfig, test_code_loop_break.ForcedEdit, test_context_tax.ContextTax, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed, 8 left out  The full suite fails these classes on trunk before b6e5249e9 (the verify of T-5517 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_cloned_config.ClonedConfig passes — verify with `python3 plugin/tests/run.py test_cloned_config -k test_cloned_config.ClonedConfig`
- [ ] test_code_loop_break.ForcedEdit passes — verify with `python3 plugin/tests/run.py test_code_loop_break -k test_code_loop_break.ForcedEdit`
- [ ] test_context_tax.ContextTax passes — verify with `python3 plugin/tests/run.py test_context_tax -k test_context_tax.ContextTax`
- [ ] test_design_lint.Site passes — verify with `python3 plugin/tests/run.py test_design_lint -k test_design_lint.Site`
- [ ] test_docexamples.DocExamples passes — verify with `python3 plugin/tests/run.py test_docexamples -k test_docexamples.DocExamples`
- [ ] test_docs.PluginFiles passes — verify with `python3 plugin/tests/run.py test_docs -k test_docs.PluginFiles`
- [ ] test_docs.Skills passes — verify with `python3 plugin/tests/run.py test_docs -k test_docs.Skills`
- [ ] test_kalevala_landed.Landed passes — verify with `python3 plugin/tests/run.py test_kalevala_landed -k test_kalevala_landed.Landed`
- [ ] test_map_room.MapRoom passes — verify with `python3 plugin/tests/run.py test_map_room -k test_map_room.MapRoom`
- [ ] test_panels_term.Look passes — verify with `python3 plugin/tests/run.py test_panels_term -k test_panels_term.Look`
- [ ] test_panels_term.Width passes — verify with `python3 plugin/tests/run.py test_panels_term -k test_panels_term.Width`
- [ ] test_readme_claims.ReadmeClaims passes — verify with `python3 plugin/tests/run.py test_readme_claims -k test_readme_claims.ReadmeClaims`
- [ ] test_release.PushHold passes — verify with `python3 plugin/tests/run.py test_release -k test_release.PushHold`
- [ ] test_site_sampo.Tokens passes — verify with `python3 plugin/tests/run.py test_site_sampo -k test_site_sampo.Tokens`
- [ ] test_state_write_inventory.StateWriteInventory passes — verify with `python3 plugin/tests/run.py test_state_write_inventory -k test_state_write_inventory.StateWriteInventory`
- [ ] test_suite_hygiene.SuiteHygiene passes — verify with `python3 plugin/tests/run.py test_suite_hygiene -k test_suite_hygiene.SuiteHygiene`
## Non-goals
## Approach (options → choice → why)
Run each criterion's verify alone and fix what it names, test first. The class is red on trunk, so no merge is reverted for it.
## Risks and rollback
A fix that only silences the test is refused at review: the class must pass on its code.
## Execution prompt
## Steps
1. [ ] Run each criterion's verify on trunk and fix the red class  <- CURRENT
2. [ ] Run the full suite on trunk once every class passes
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T17:05:05Z created
- 2026-12-03T19:39:26Z fired again (muted (fm triggers set trunk-red --route inbox unmutes it)): Trunk red: test_docs.PluginFiles, test_kalevala_landed.Landed, test_release.PushHold
- 2026-12-03T22:12:40Z fired again (muted (fm triggers set trunk-red --route inbox unmutes it)): Trunk red: test_cardauthor.Grow, test_code_planner.VerifyDoor, test_code_worker.Worker, test_core.LazyPatterns, test_ju…
## Follow-ups captured
