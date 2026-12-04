---
id: T-4123
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-10T14:40:21Z
updated: 2026-12-01T07:16:50Z
inferred_deps: [T-2996, T-3005, T-3007, T-3123, T-4115]
inferred_why: T-2996: named in its request; T-3005: named in its request; T-3007: named in its request; T-3123: named in its request; T-4115: named in its request
done_in: T-6713
---
# FEATURE: stale blocks are re-checked hourly: every blocked task's blocker is re-tested…
## Raw request
> FEATURE: stale blocks are re-checked hourly: every blocked task's blocker is re-tested (its task done? the GPU free? the slot open?) and unblocked or re-dated; T-2996, T-3005, T-3007 and T-3123 (the umbrella for this audit) sat blocked from 11-05 with nothing re-checking CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; root R8: 7 steers, 5 repeats; T-3303 is the planned partial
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
- 2026-11-10T14:40:21Z created
- 2026-11-26T01:50:39Z batched into T-6713
- 2026-11-30T06:40:58Z data: 102 reasonless blocked intervals (2,435 h); T-8666 (in T-8671) back-fills their reasons or hands them to this hourly re-check (brainstorm T-8623)
- 2026-12-01T07:16:50Z done in T-6713 (batch)
## Follow-ups captured
