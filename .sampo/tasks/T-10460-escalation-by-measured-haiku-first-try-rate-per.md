---
id: T-10460
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:42Z
updated: 2026-12-03T16:58:43Z
asked: derived
---
# Escalation by measured Haiku first-try rate per class, read-only rate first then gating the escalation
## Raw request
> Escalation by measured Haiku first-try rate per class, read-only rate first then gating the escalation
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A fixture with a low Haiku first-pass class escalates, a high-rate class stays on Haiku, a class under 5 samples keeps the old 2-round rule, CRITICAL still escalates — verify with `python3 plugin/tests/run.py test_lanes -k EscalationByRate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing EscalationByRate tests in test_lanes: low-rate class escalates, high-rate stays haiku, under 5 samples uses ESCALATE_ROUNDS, CRITICAL escalates, L/XL keep the path open  <- CURRENT
2. [ ] Add a pure first_try_rates(rows) in lanes.py: per class Haiku first-pass rate and sample count, read-only, rows built from landed lanes with builder_model and round counts (no gating yet)
3. [ ] Gate escalation(): below the band with 5+ samples escalates, at or above stays haiku, under 5 samples falls back to the old rule; run the test and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:58:42Z created
## Follow-ups captured
