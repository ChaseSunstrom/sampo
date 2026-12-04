---
id: T-9903
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T05:06:23Z
updated: 2026-12-02T05:06:23Z
asked: derived
inferred_deps: [T-6673]
inferred_why: T-6673: named in its request
---
# Sampo pipewatch --land-pid reads the land's start ticks when the sentinel is built, so a…
## Raw request
> sampo pipewatch --land-pid reads the land's start ticks when the sentinel is built, so a pid reused before that reads as the land; pass the land's ticks with the pid (as train.py's land marker does) (found in T-6184 review, adversary MEDIUM; the T-7060 deferred LOW)
> (a follow-up captured on T-6673)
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
- 2026-12-02T05:06:23Z created
## Follow-ups captured
