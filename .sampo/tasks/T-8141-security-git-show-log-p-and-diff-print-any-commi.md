---
id: T-8141
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T18:15:49Z
updated: 2026-11-29T18:15:49Z
asked: derived
inferred_deps: [T-6161]
inferred_why: T-6161: named in its request
---
# SECURITY: git show, log -p and diff print any committed file's content, including a…
## Raw request
> SECURITY: git show, log -p and diff print any committed file's content, including a credential file's from history, and the builder and agent read paths judge only the working tree (_GIT_READS admits them with no credential check); a reviewer's git now judges its path words (T-6161 review)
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
- 2026-11-29T18:15:49Z created
## Follow-ups captured
