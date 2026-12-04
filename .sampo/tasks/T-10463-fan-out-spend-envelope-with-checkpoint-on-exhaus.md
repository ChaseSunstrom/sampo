---
id: T-10463
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:51Z
updated: 2026-12-03T16:58:52Z
asked: derived
---
# Fan-out spend envelope with checkpoint-on-exhaustion for Workflow flows
## Raw request
> Fan-out spend envelope with checkpoint-on-exhaustion for Workflow flows
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A flow over its envelope refuses to start; a flow past 1.2x of its estimate stops and writes a checkpoint; a rerun skips completed stages whose inputs are unchanged — verify with `python3 plugin/tests/run.py test_budget -k FanoutEnvelope`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add budget.envelope(feature, estimates) summing stage caps, a check before each stage that refuses over the envelope and stops at 1.2x, and a checkpoint keyed on a hash of the stage inputs plus boot id in state; fix the stale comment at budget.py:635 against hooks.py:5137  <- CURRENT
2. [ ] Wire review.js and ideas.js stages to check the envelope before each stage and skip completed stages whose inputs are unchanged on rerun
3. [ ] Add FanoutEnvelope tests to plugin/tests/test_budget.py (red first): refuse over envelope, stop and checkpoint at 1.2x, rerun skips unchanged stages
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:58:51Z created
## Follow-ups captured
