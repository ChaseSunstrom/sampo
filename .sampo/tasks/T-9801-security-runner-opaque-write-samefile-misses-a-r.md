---
id: T-9801
type: SECURITY
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:42:53Z
updated: 2026-12-02T00:42:53Z
asked: derived
---
# SECURITY: _runner_opaque_write samefile misses a runner link to /proc/self/cwd when the…
## Raw request
> SECURITY: _runner_opaque_write samefile misses a runner link to /proc/self/cwd when the link and run are split across commands: samefile resolves the hook's cwd, not the shell's (review lead on T-7852, fmguard.py:9085)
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
- 2026-12-02T00:42:53Z created
## Follow-ups captured
