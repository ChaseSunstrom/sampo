---
id: T-9634
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T18:36:29Z
updated: 2026-12-01T18:36:29Z
asked: derived
inferred_deps: [T-7026]
inferred_why: T-7026: named in its request
---
# The shadow build's child (T-7026) reads the user's real home: HOME/XDG are only env…
## Raw request
> SECURITY: the shadow build's child (T-7026) reads the user's real home: HOME/XDG are only env redirects, so model-written code can open ~/.config/sampo/secrets.env via an absolute path or pwd; writes are Landlock-confined by fm code but reads are not. Jail the child's reads (landlock.prepare_jail or bwrap) to the throwaway tree, its temp home and the interpreter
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
- 2026-12-01T18:36:29Z created
## Follow-ups captured
