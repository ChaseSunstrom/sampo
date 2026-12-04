---
id: T-3764
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T23:22:22Z
updated: 2026-11-26T01:49:29Z
steer_method_rate: 0.218
batched_in: T-6606
---
# Build quality in on the first pass. Every change runs its proactive checks (tests, type…
## Raw request
> how come you never did that either? also, what about in addition to the classifier model too? and other things that we could do with AI and pipelining, etc. and quality output without needing failures/feedback first, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Build quality in on the first pass. Every change runs its proactive checks (tests, type and lint, build, and a review of the diff against the stated goal) before it is called done. A failure or user feedback should not be what first exposes a gap.
- When the user points out something that was never done, find the cause, say plainly why it was missed, and add it now. Don't stop at explaining.
- Where an AI classifier or judge model fits (routing, triage, grading outputs, flagging off-spec or unsafe results), add it alongside the existing deterministic checks, not in place of them. Validate it on labeled examples and report its measured accuracy and false-positive rate.
- Run the work as a gated pipeline: plan, implement, independent verification (a separate model pass or agent), fix, finish. Each stage's output is checked before the next stage uses it.
- Use AI-assisted prevention up front: generate tests and edge cases before implementing, review your own output adversarially, compare the result to the spec, and check consistency across code, tests, docs, config and metrics.
- Cover every surface. Wire each new check or stage into all entry points, tests, docs and CI so it runs by default, with concrete pass/fail criteria.
- Keep only what demonstrably helps. Measure before and after (defects caught, false positives, latency, cost) and drop additions that don't improve quality.
- Order checks by cost: cheap deterministic checks first, then model-based ones. Parallelize independent stages and cache repeat work within the USD budget.
- Implement rather than only advise. When there are options, give one recommendation.
- Do local, reversible work freely. Anything outward-facing, destructive or irreversible still needs the user's explicit grant. That includes sending data to external services, spending beyond the budget, deleting or overwriting, and publishing.
- Report faithfully: which checks ran, what they caught, and what failed or was skipped.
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
- 2026-11-07T23:22:22Z created
- 2026-11-26T01:49:29Z batched into T-6606
## Follow-ups captured
