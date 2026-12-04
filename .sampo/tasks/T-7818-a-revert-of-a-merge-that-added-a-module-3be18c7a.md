---
id: T-7818
type: FEATURE
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T02:15:48Z
updated: 2026-11-29T02:15:48Z
asked: derived
---
# A revert of a merge that added a module (3be18c7a17, T-3330) leaves the MASTER.md and…
## Raw request
> A revert of a merge that added a module (3be18c7a17, T-3330) leaves the MASTER.md and docs/map bullets a later fix added (T-5469), so trunk goes red in test_docs.PluginFiles and every land stops on merges wait; the revert pass should drop a reverted module's map bullets in the same commit and run test_docs.PluginFiles on the result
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
- 2026-11-29T02:15:48Z created
## Follow-ups captured
