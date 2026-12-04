---
id: T-6949
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T20:25:04Z
updated: 2026-11-30T05:18:31Z
asked: derived
done_in: T-8359
---
# A command name split across a substitution passes the guard: $(echo r)m -rf ~, $(echo…
## Raw request
> SECURITY: a command name split across a substitution passes the guard: $(echo r)m -rf ~, $(echo tm)ux kill-server, $(echo pki)ll -f claude, $(echo tmux kill)-server all pass. Read a substitution's literal echo/printf output glued to the words it touches as the command, or refuse an unreadable command word whose glued readings name a dangerous command (found closing T-6925)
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
- 2026-11-26T20:25:04Z created
- 2026-11-29T23:26:39Z batched into T-8359
- 2026-11-30T05:18:31Z done in T-8359 (batch)
## Follow-ups captured
