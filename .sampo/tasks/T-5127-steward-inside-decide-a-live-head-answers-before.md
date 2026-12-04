---
id: T-5127
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/models.py, plugin/tests/test_steward_decide.py]
depends_on: [T-5120, T-5122, T-5123, T-5126, T-5012, T-5019]
source: user
created: 2026-11-19T06:10:47Z
updated: 2026-11-27T03:50:33Z
parent: T-4315
big_key: decide
big_sig: 43de34ac
harness_plan: big
batched_in: T-6684
---
# Steward inside decide: a live head answers before any model, shadow rows carry its guess
## Raw request
> Child decide of T-4315 (The steward): Steward inside decide: a live head answers before any model, shadow rows carry its guess
## Interpretation
T-4315's Design, the interfaces this child touches:
- none names its files: read T-4315's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] for intake-type, intake-tier, dedupe and lead-triage, models.decide asks the steward head first when models.live(p, steward-KIND) holds and answers with backend steward and no model call when it clears the bar; a head in shadow, under the bar or with broken weights falls through to the rule and backends unchanged; a backend adoption of intake-type alone never makes the steward answer; every models.shadow row carries the steward choice, p and ms — verify with `python3 plugin/tests/run.py test_steward_decide`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/models.py: a steward step in decide (dedupe answered by the steward_dup cosine on the pair) and a steward field in shadow, both failure-safe  <- CURRENT
2. [ ] plugin/tests/test_steward_decide.py: live head answers, shadow head falls through, live intake-type for a backend only falls through, broken weights fall through, ms recorded
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:47Z created
- 2026-11-19T06:18:19Z set depends_on=['T-5120', 'T-5122', 'T-5123', 'T-5126', 'T-5012', 'T-5019']
- 2026-11-26T01:50:24Z batched into T-6684
## Follow-ups captured
- [ ] FIX: a live intake-type or intake-tier answer from capclass is booked without the shadow row's id as ref, so the nightly shadow pass asks the same row again; models.shadow must return the row id for decide's ref (models.py is T-4315's) (f-4e272e4d discovered)
- [ ] FEATURE: models._send retries each take the full timeout and 5xx sleeps are not capped, so one answer can run ~180-270 s past a 90 s room and overrun a train's model budget (models.py:1240; budget note, T-5859 review) (f-0d0f3c67 discovered)
