---
id: T-10011
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T10:51:34Z
updated: 2026-12-02T10:51:34Z
asked: derived
inferred_deps: [T-6619, T-9977]
inferred_why: T-6619: named in its request; T-9977: named in its request
---
# triggers._status reads a dropped_as=folded brief as folded (neither done nor noise): the…
## Raw request
> FIX: triggers._status reads a dropped_as=folded brief as folded (neither done nor noise): the trunk-red trigger's folded drops (T-9977 fold) count against its precision and can mute it (plugin/lib/sampo/triggers.py _status, stats). triggers.py was leased by T-6619 when T-9977 closed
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
- 2026-12-02T10:51:34Z created
## Follow-ups captured
