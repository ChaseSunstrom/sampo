---
id: T-3892
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T07:24:23Z
updated: 2026-11-28T06:55:30Z
done_in: T-6686
---
# fm doctor's git hygiene judges a staged file whole: any staged edit of hooks.py, core.py…
## Raw request
> fm doctor's git hygiene judges a staged file whole: any staged edit of hooks.py, core.py or the files map reads as 'secret-like content staged', because lines already in HEAD redact (a docstring naming a secret note); judge only the lines the staged diff adds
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
- 2026-11-08T07:24:23Z created
- 2026-11-26T01:50:25Z batched into T-6686
- 2026-11-28T06:55:30Z done in T-6686 (batch)
## Follow-ups captured
