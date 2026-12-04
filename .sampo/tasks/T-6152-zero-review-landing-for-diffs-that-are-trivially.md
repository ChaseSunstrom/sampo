---
id: T-6152
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:43:10Z
updated: 2026-11-26T01:50:43Z
asked: verbatim
inferred_deps: [T-6149]
inferred_why: T-6149: named in its request
batched_in: T-6721
---
# Zero-review landing for diffs that are trivially safe. A diff that only adds or edits…
## Raw request
> FEATURE: Zero-review landing for diffs that are trivially safe. A diff that only adds or edits docs, comments or tests, or only regenerates a generated file from its source, with green checks, no protected path and no guard-relevant file, lands with no reviewer call. The pilot records why it qualified, and a 1-in-10 sample still gets a review for parity. Measure follow-ups filed on such diffs, and stop for a class whose follow-up rate rises above that of reviewed lanes.
> CONTEXT: the slate from the 2026-11-22 token brainstorm, run on the local model: research/brainstorm-20261122-213324, 54 ideas, four lenses. These are the ideas that go past T-6122..T-6128 and T-6149, grounded in the 48 h measurement in that pack. Haiku builders take 185 turns at 56k median context (88k p90), so cache reads grow with turns × context. One lane, T-6102's builder, used 150 tool calls in 22 minutes.
> DONE-WHEN: a docs-only and a test-only stub diff are accepted with zero reviewer calls and a recorded reason; a diff touching plugin/lib is not; the 1-in-10 sample and the follow-up readout work :: python3 plugin/tests/run.py test_lanepilot -k ZeroReview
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
- 2026-11-23T03:43:10Z created
- 2026-11-26T01:50:43Z batched into T-6721
## Follow-ups captured
