---
id: T-8529
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: trunk-red
created: 2026-11-30T02:52:28Z
updated: 2026-12-03T17:54:13Z
asked: derived
trigger: trunk-red
trigger_key: f1df2ba7c153a94c
---
# Trunk red: test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles,…
## Raw request
> Trunk red: test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_guard.DataPythonAfter, test_guard.DataTools, test_guard.FrictionFalseBlocks, test_guard.InterpreterCd, 28 left out
> 
> The full suite fails these classes on trunk before 726b7e521 (the verify of T-5023 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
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
- 2026-11-30T02:52:28Z created
- 2026-12-03T17:54:13Z dropped: stale: the named classes (test_design_lint, test_docexamples, test_docs, test_guard) all pass on trunk edfdf46c83 (135 and 378 passed)
## Follow-ups captured
