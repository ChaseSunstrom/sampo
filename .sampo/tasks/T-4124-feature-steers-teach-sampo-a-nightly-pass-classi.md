---
id: T-4124
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-10T14:40:22Z
updated: 2026-12-01T07:16:50Z
inferred_deps: [T-4109, T-4115]
inferred_why: T-4109: named in its request; T-4115: named in its request
done_in: T-6713
---
# FEATURE: steers teach Sampo: a nightly pass classifies the day's user messages (steer or…
## Raw request
> FEATURE: steers teach Sampo: a nightly pass classifies the day's user messages (steer or not, which root) with the local model or the T-4109 head, files one general detector per new cluster, and counts a repeat of a 'fixed' steer as that fix failing; replaces the 17 regexes in selfaware.py, whose sweep is never scheduled CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; root R10: fixes are fitted to the one steer that caused them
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
- 2026-11-10T14:40:22Z created
- 2026-11-10T14:43:50Z steer (user 2026-11-10): "why does everything have to be nightly, what if the user only has sessions open during the day" -> no clock schedules: cheap work runs at its event, retraining after enough new examples, heavy work in the next idle stretch with a deadline (see the need-and-idle task)
- 2026-11-26T01:50:39Z batched into T-6713
- 2026-12-01T07:16:50Z done in T-6713 (batch)
## Follow-ups captured
