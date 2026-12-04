---
id: T-7004
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-26T23:29:03Z
updated: 2026-12-02T14:51:49Z
asked: derived
inferred_deps: [T-6966]
inferred_why: T-6966: named in its request
done_in: T-8304
---
# T-6966 review round 2 leftovers (accepted after 2 rounds): (1) MEDIUM the changes_asked…
## Raw request
> T-6966 review round 2 leftovers (accepted after 2 rounds): (1) MEDIUM the changes_asked relay in cli.py _changes_relay (~10127) still re-asks on a pilot exception, T-6966 did not cover it; (2) LOW pilotsig.py:360 falls back to a tip read taken after the verb ran; (3) LOW EXCEPTION_TRIES=3 and the 45 min cooldown are not stated in docs or the pilot's message; (4) an unreadable lane tip exception has no re-ask cap
> (a follow-up captured on T-6966)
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
- 2026-11-26T23:29:03Z created
- 2026-11-29T23:25:35Z batched into T-8304
- 2026-12-02T14:51:49Z done in T-8304 (batch)
## Follow-ups captured
