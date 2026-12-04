---
id: T-9455
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: trunk-red
created: 2026-12-01T14:54:13Z
updated: 2026-12-03T18:06:13Z
asked: derived
trigger: trunk-red
trigger_key: 04c2cb6a9fdac9d0
---
# Trunk red: test_cloned_config.ClonedConfig, test_code_loop_break.ForcedEdit,…
## Raw request
> Trunk red: test_cloned_config.ClonedConfig, test_code_loop_break.ForcedEdit, test_context_tax.ContextTax, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed, 8 left out
> 
> The full suite fails these classes on trunk before 080cc1102 (the verify of T-5498 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-01T14:54:13Z created
- 2026-12-03T18:06:13Z dropped: stale: test_cloned_config, test_code_loop_break, test_context_tax, test_design_lint, test_docexamples, test_docs, test_kalevala_landed all green on trunk foreman/build (run.py, OK, 248 tests)
## Follow-ups captured
