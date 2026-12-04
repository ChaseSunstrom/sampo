---
id: T-8217
type: SECURITY
tier: M
status: captured
priority: normal
scope: [plugin/lib/fmguard.py]
depends_on: []
source: discovered
created: 2026-11-29T20:56:25Z
updated: 2026-11-29T23:25:47Z
asked: derived
batched_in: T-8314
---
# SECURITY: the state guard reads no script whose path is spelled with ~ or $HOME (bash…
## Raw request
> SECURITY: the state guard reads no script whose path is spelled with ~ or $HOME (bash ~/s.sh, bash $HOME/s.sh) and no script piped in (cat s.sh | bash); found in T-8155 review, present before its change (20d40050e8)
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
- 2026-11-29T20:56:25Z created
- 2026-11-29T23:25:47Z batched into T-8314
## Follow-ups captured
