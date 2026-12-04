---
id: T-8252
type: CLEAN
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/core.py]
depends_on: []
source: discovered
created: 2026-11-29T22:32:34Z
updated: 2026-12-01T00:26:13Z
asked: derived
---
# CLEAN: two exception types for 'git could not answer': core.GitError (RuntimeError)…
## Raw request
> CLEAN: two exception types for 'git could not answer': core.GitError (RuntimeError) beside lanes.GitFault and release._git's UsageError; and git_checked is a third fail-on-error wrapper. Unify on one helper and one error type.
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
- 2026-11-29T22:32:34Z created
## Follow-ups captured
- [ ] CLEAN: CLEAN: core.py ~9743 merged_open uses time.time() where core.clock() is the seam; lanes.py ~7587 'main thread' message wording. (f-48ca62af discovered)
