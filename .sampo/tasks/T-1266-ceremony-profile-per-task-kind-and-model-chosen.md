---
id: T-1266
type: FEATURE
tier: M
status: deferred
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-10-20T14:01:28Z
updated: 2026-11-20T19:32:30Z
revisit: 2026-11-24
---
# Ceremony profile per task kind and model, chosen from duel data (brainstorm-20261020 C14)
## Raw request
> Ceremony profile per task kind and model, chosen from duel data (brainstorm-20261020 C14)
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
- 2026-10-20T14:01:28Z created
- 2026-10-23T13:30:18Z grounded: published duels (2026-10-16) show Foreman's cost on small tasks at +4% (quality, sonnet), +13% (hard, sonnet) and level on haiku (/usr/bin/bash.01 each), about 1 cent a task; long sessions cost more but Foreman passed the marathon bare Claude failed. A lean profile's value has to be shown by a paid duel (hard suite, lean vs full vs none)
- 2026-10-23T13:30:18Z deferred: waits for a paid duel: overhead measured at 1 cent a task on small specified tasks; build the lean S profile only if a hard-suite duel shows it closes the +13% without losing passes; weekly usage is ahead of pace (83% at 32% of the week) (revisit 2026-10-28)
- 2026-10-28T09:56:23Z deferred: revisited 2026-10-28: still waits on a paid hard-suite duel (none run since); fm cost and the T-1796 measurements cover overhead meanwhile (revisit 2026-11-11)
- 2026-11-17T15:11:53Z deferred: weekly usage at 71% against the 75% floor, with kith sharing the half; the in-flight lands, closes and ship come first (revisit 2026-11-24)
- 2026-11-20T19:32:30Z steer (user 2026-11-20): kith takes forever on a bunch of small tasks; an S task should get an S task's ceremony
## Follow-ups captured
