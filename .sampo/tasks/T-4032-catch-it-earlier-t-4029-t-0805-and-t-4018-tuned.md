---
id: T-4032
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T05:06:16Z
updated: 2026-11-30T02:25:27Z
done_in: T-6710
---
# Catch it earlier (T-4029): T-0805 and T-4018 tuned the load signal; nothing measured how…
## Raw request
> T-4029 (FIX: the land stopped 6 times today on 'the base is red: bench_hooks.py --runs 20'…) wasn't caught before it shipped: T-0805 and T-4018 tuned the load signal; nothing measured how far the load average lags the contention it stands for, and the stop line dropped the bench's rows, so each red base looked unexplained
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
- 2026-11-09T05:06:16Z created
- 2026-11-26T01:50:37Z batched into T-6710
- 2026-11-30T02:25:27Z done in T-6710 (batch)
## Follow-ups captured
