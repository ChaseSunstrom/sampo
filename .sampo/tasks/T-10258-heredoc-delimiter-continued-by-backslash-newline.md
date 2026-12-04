---
id: T-10258
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T23:55:14Z
updated: 2026-12-02T23:55:14Z
asked: derived
group: fmguard shell and heredoc parsing
---
# Heredoc delimiter continued by backslash-newline (cat <<E\ then OF) is read as E; bash…
## Raw request
> FIX: heredoc delimiter continued by backslash-newline (cat <<E\ then OF) is read as E; bash joins the lines first, so commands after its real end are hidden (predates T-3564; _heredoc_split does not join continuations)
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
- 2026-12-02T23:55:14Z created
## Follow-ups captured
