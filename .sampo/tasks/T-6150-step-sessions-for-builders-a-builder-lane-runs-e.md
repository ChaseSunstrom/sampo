---
id: T-6150
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:43:10Z
updated: 2026-11-26T01:51:30Z
asked: verbatim
inferred_deps: [T-6149]
inferred_why: T-6149: named in its request
batched_in: T-6810
---
# Step sessions for builders. A builder lane runs each plan step in a fresh session that…
## Raw request
> FEATURE: Step sessions for builders. A builder lane runs each plan step in a fresh session that starts from a compact handoff of at most 3k tokens, not one long session. The handoff holds the brief, the working-set note, the diff so far, the step's evidence, and what the last session learned in its LESSON and NOTE lines. Context per turn stops growing across steps, so cache reads go from O(turns²) toward O(turns). The handoff is built mechanically from lane state (git diff stat plus the ranges touched, the step's evidence rows), not written by the model. Measure context per turn, turns, first-pass rate and rounds against single-session lanes of the same class over 20 lanes, and turn it off per class when the first-pass rate falls more than 5 points.
> CONTEXT: the slate from the 2026-11-22 token brainstorm, run on the local model: research/brainstorm-20261122-213324, 54 ideas, four lenses. These are the ideas that go past T-6122..T-6128 and T-6149, grounded in the 48 h measurement in that pack. Haiku builders take 185 turns at 56k median context (88k p90), so cache reads grow with turns × context. One lane, T-6102's builder, used 150 tool calls in 22 minutes.
> DONE-WHEN: a stub two-step lane runs step 2 in a new session whose first prompt is the mechanical handoff (≤3k tokens) with step 1's diff and evidence; the per-class record and auto-off work :: python3 plugin/tests/run.py test_lanes -k StepSessions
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
- 2026-11-26T01:51:30Z batched into T-6810
## Follow-ups captured
