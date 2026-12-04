---
id: T-10502
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T19:02:49Z
updated: 2026-12-03T19:03:36Z
asked: derived
---
# sampo limits: every limit in force with when, why and who set it; a steer-set one is flagged for re-check after a day (T-4131 part 3)
## Raw request
> sampo limits: every limit in force with when, why and who set it; a steer-set one is flagged for re-check after a day (T-4131 part 3)
## Interpretation
Reading 1 (chosen): a read-only verb sampo limits collects every limit in force from its real sources (pace_drops meta, budget caps, lane max, triggers allowance, economy text, installed plugins) with value, when, why and who set it, and flags one set by a steer once it has held a day. Reading 2 (ruled out): a registry every setter writes to: a bigger change across setters; a follow-up if a source has no when or who.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo limits lists economy text, pace drops, lane max, budget caps, trigger allowance and plugins with when, why and who set each, flags a steer-set one held a day, has --json, and changes nothing — verify with `python3 plugin/tests/run.py test_limits_registry`
## Non-goals
## Approach (options → choice → why)
Option 1: a collector module plus the verb, with set events read from the ledger; likely outcome: one honest list in one call, no setter changed. Option 2: use-what-exists: sampo budget and sampo status already show some caps; likely outcome: no when, why or who, and no re-check flag. Option 3: do-less: only the re-check flag for pace drops; fails if other limits keep holding the session unseen, the user's complaint. Option 4: a setter-written registry; fails if a setter is missed, then the list lies. Choice 1 (65%): read-only and general first.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first (red today): the verb is unknown; a fixture project with a pace drop set by a steer is flagged after a day  <- CURRENT
2. [ ] Read-only collector over the real sources with set events from the ledger for when and who; register the verb and its help
3. [ ] Run test_limits_registry, then sampo check; docs line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:02:49Z created
## Follow-ups captured
