---
id: T-3686
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T18:07:54Z
updated: 2026-11-30T04:36:50Z
done_in: T-8274
---
# Ward reads a double-quoted interpreter program (node -e "…", python3 -c "…") as shell…
## Raw request
> Ward reads a double-quoted interpreter program (node -e "…", python3 -c "…") as shell when it holds a $( ) or backticks, so any word in the program text (at, batch, rm in a JS string) can trip a rule; only the substitutions inside double quotes are shell: check those as commands and the rest as data, keeping every real-command block (root cause behind T-3684)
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
- 2026-11-07T18:07:54Z created
- 2026-11-29T23:25:01Z batched into T-8274
- 2026-11-30T04:36:50Z done in T-8274 (batch)
## Follow-ups captured
