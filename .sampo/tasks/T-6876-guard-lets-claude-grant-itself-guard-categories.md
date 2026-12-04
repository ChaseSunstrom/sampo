---
id: T-6876
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T03:05:31Z
updated: 2026-11-26T03:05:31Z
asked: derived
---
# Guard lets Claude grant itself guard categories and approval via Bash: 'sampo task set…
## Raw request
> Guard lets Claude grant itself guard categories and approval via Bash: 'sampo task set ID --allow <category>' and 'approved=true' are not denied by fmguard (USER_ONLY covers only core/remote/plugin/confirm, fmguard.py:~10539; cli.py:~5294); also check 'task set --file PATH' reading secret paths into a brief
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
- 2026-11-26T03:05:31Z created
## Follow-ups captured
