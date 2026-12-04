---
id: T-8149
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T18:27:07Z
updated: 2026-11-29T18:27:07Z
asked: derived
inferred_deps: [T-7026]
inferred_why: T-7026: named in its request
---
# shadow.throwaway() makes a linked worktree that shares .git/config and hooks with the…
## Raw request
> SECURITY: shadow.throwaway() makes a linked worktree that shares .git/config and hooks with the lane repo, so a model command in the shadow tree can write repo-wide git config; use git clone --no-hardlinks (T-7026 builder, adversary LOW)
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
- 2026-11-29T18:27:07Z created
## Follow-ups captured
