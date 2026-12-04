---
id: T-8667
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:38:47Z
updated: 2026-11-30T06:55:26Z
asked: verbatim
batched_in: T-8672
---
# Builder reports carry the edge cases checked and the siblings swept, against a class…
## Raw request
> FEATURE: Builder reports carry the edge cases checked and the siblings swept, against a class line in the brief
>   17,344 round-2+ findings over 280 tasks: edge 3,301, unswept siblings and callers 921, untested claims 740; about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case.
>   Cause: a brief names the instance, not the class; the builder report has no place for the edges it tried or the siblings it checked, so reviewers find them one round at a time.
>   Fix: a FIX or SECURITY brief carries a class: line (the predicate every sibling satisfies, e.g. every caller of X that passes a path); the builder report returns "edge: case -> test" and "sibling: path:line -> fixed | not affected" lines; the pilot refuses a FIX report without them and hands them to round 1 so it reviews the sweep, not only the diff.
>   Overlaps: T-8636 (fix rounds sweep the class), T-5618 (in T-6814), T-4250 (in T-6722).
>   DONE-WHEN: a FIX report without edge and sibling lines is refused at the builder's return :: python3 plugin/tests/run.py test_lanepilot
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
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
- 2026-11-30T06:38:47Z created
- 2026-11-30T06:40:26Z batched into T-8672
- 2026-11-30T06:55:26Z overlap: T-8683 (claims cite test nodes) and T-8684 (boundary rows per touched signature) in T-8690 extend the edge and sibling lines; land in the same train (brainstorm T-8623)
## Follow-ups captured
