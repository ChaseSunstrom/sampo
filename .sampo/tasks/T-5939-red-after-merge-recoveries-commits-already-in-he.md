---
id: T-5939
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T19:08:12Z
updated: 2026-11-27T04:24:41Z
asked: derived
batched_in: T-6714
verified: weak
unproven: [meaning]
---
# red_after_merge recoveries (commits already in HEAD) meet the land backlog bar again…
## Raw request
> red_after_merge recoveries (commits already in HEAD) meet the land backlog bar again after T-5933: key the exemption on the stop cause so they can finish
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
none: one queue line in builder_brief and its test; no doc names the backlog exemption
## Verification evidence
- (audit intent) `the batch's one fm-reviewer pass (intent, adversary, edge), before the fixes; the fix to its test was made, not re-reviewed` → ok: the red_after_merge recovery with its commits in HEAD now meets the backlog bar [tree 719cc5dd6b77] (2026-11-27T04:24:40Z)
- (audit edge) `the batch's one fm-reviewer pass (intent, adversary, edge), before the fixes; the fix to its test was made, not re-reviewed` → changes needed, fixed: the test's assertion sat inside a try/except, so a PolicyError could pass unseen; now a bare call [tree 719cc5dd6b77] (2026-11-27T04:24:40Z)
## Log
- 2026-11-22T19:08:12Z created
- 2026-11-26T01:50:39Z batched into T-6714
- 2026-11-27T04:24:41Z done
## Follow-ups captured
## Lessons
- A test that expects no error must call the code bare: a try/except around the assertion hides the failure it means to catch
