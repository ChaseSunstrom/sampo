---
id: T-8218
type: SECURITY
tier: M
status: captured
priority: normal
scope: [plugin/lib/fmguard.py]
depends_on: []
source: discovered
created: 2026-11-29T20:56:27Z
updated: 2026-11-29T23:25:47Z
asked: derived
batched_in: T-8314
---
# SECURITY: an absolute cd with a .. step (cd /x/link/.. && bash s.sh, after a symlink) is…
## Raw request
> SECURITY: an absolute cd with a .. step (cd /x/link/.. && bash s.sh, after a symlink) is joined lexically, so the state guard reads the wrong folder; present before T-8155 (20d40050e8), which asks for the relative form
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
- 2026-11-29T20:56:27Z created
- 2026-11-29T23:25:47Z batched into T-8314
## Follow-ups captured
