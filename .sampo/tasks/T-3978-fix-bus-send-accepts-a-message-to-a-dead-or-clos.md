---
id: T-3978
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T18:39:29Z
updated: 2026-11-28T03:13:40Z
done_in: T-6706
---
# FIX: bus.send accepts a message to a dead or closed session with no signal to the…
## Raw request
> FIX: bus.send accepts a message to a dead or closed session with no signal to the sender, so it is never read (plugin/lib/sampo/bus.py ~53): say to the sender when the target hasn't been seen alive (its last hook beat) and where the note went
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
- 2026-11-08T18:39:29Z created
- 2026-11-26T01:50:35Z batched into T-6706
- 2026-11-28T03:13:40Z done in T-6706 (batch)
## Follow-ups captured
