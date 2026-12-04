---
id: T-10147
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T17:45:26Z
updated: 2026-12-02T17:45:26Z
asked: derived
inferred_deps: [T-6720]
inferred_why: T-6720: named in its request
group: fmguard shell and heredoc parsing
---
# The python reader still skips a heredoc behind an env assignment (HOME=/tmp/h; python3 -…
## Raw request
> the python reader still skips a heredoc behind an env assignment (HOME=/tmp/h; python3 - <<EOF): T-4179 asks for the reader to see it; T-6720 only pinned the text-scan verdict in test_heredoc_after_env_assignment (T-4179)
> (a follow-up captured on T-6720)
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
- 2026-12-02T17:45:26Z created
## Follow-ups captured
