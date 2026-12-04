---
id: T-8868
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: trunk-red
created: 2026-11-30T15:23:42Z
updated: 2026-12-03T17:50:19Z
asked: derived
trigger: trunk-red
trigger_key: 9ee707d7cd6667fa
---
# Trunk red: test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles,…
## Raw request
> Trunk red: test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_fmpy.RegexPrograms, test_guard.DataPythonAfter, test_guard.DataTools, test_guard.FrictionFalseBlocks, 32 left out
> 
> The full suite fails these classes on trunk before 1b85cdaf8 (the verify of T-4191 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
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
- 2026-11-30T15:23:42Z created
- 2026-12-03T17:50:19Z dropped: stale: test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles/Skills, test_fmpy.RegexPrograms, test_guard.DataPythonAfter/DataTools/FrictionFalseBlocks green alone on trunk edfdf46c83 (44 tests OK)
## Follow-ups captured
