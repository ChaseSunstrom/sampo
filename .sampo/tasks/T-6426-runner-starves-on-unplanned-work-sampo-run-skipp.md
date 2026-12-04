---
id: T-6426
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-25T15:20:25Z
updated: 2026-11-26T03:26:51Z
asked: verbatim
group: runner planning and pool scheduling
done_in: T-6851
---
# Runner starves on unplanned work: sampo run skipped 30 queued tasks in one pass ('needs…
## Raw request
> Runner starves on unplanned work: sampo run skipped 30 queued tasks in one pass ('needs S/M, planned, a scope') while 5 of 6 slots sat idle. A planning pool (Haiku, one call per task: tier, scope from sampo graph blast, steps, done-when) keeps a buffer of lane-ready tasks ahead of the build pool; an L task is split into S/M children. Done when: the run log shows no idle slot while queued work exists, and plan cost per task is measured.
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
- 2026-11-25T15:20:25Z created
- 2026-11-25T15:36:48Z steer: user asked about large/XL/giant tasks. 106 open L tasks; the runner never takes any and no split verb exists. Scope: one split call turns L into a dependency graph of S/M children, each with its own file scope and done-when, and the parent keeps the integration criteria. XL is split twice: landable milestones behind a flag, then S/M. Start with the thinnest end-to-end slice. Children with separate scopes run in parallel. The parent's criteria run once after the last child lands, and a red result files a fix child. Schema, API or security plans get one Sonnet plan plus an adversary pass on the plan, not the code. Mechanical sweeps use sampo rewrite; module splits use sampo seams.
- 2026-11-26T01:51:52Z batched into T-6851
- 2026-11-26T03:26:51Z done in T-6851 (batch)
## Follow-ups captured
