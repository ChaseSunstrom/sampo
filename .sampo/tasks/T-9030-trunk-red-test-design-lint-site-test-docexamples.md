---
id: T-9030
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: trunk-red
created: 2026-11-30T19:42:13Z
updated: 2026-12-03T17:52:54Z
asked: derived
trigger: trunk-red
trigger_key: 2c5df42f5b63b0b2
---
# Trunk red: test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles,…
## Raw request
> Trunk red: test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_fmpy.RegexPrograms, test_guard_overrefusal.HeredocFilterTail, test_guard_overrefusal.InterpreterText, test_guard_pipes.AnyDownload, 23 left out
> 
> The full suite fails these classes on trunk before a24ffcc2a (the verify of T-3923 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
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
- 2026-11-30T19:42:13Z created
- 2026-12-03T17:52:54Z dropped: stale: the named classes (test_design_lint, test_docexamples, test_docs, test_fmpy, test_guard_overrefusal, test_guard_pipes) run green on foreman/build now (301 tests OK); the red predates later trunk-red fixes (T-10249, T-10254)
## Follow-ups captured
