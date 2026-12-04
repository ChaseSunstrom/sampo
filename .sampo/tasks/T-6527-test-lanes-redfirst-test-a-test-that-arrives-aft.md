---
id: T-6527
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T20:25:19Z
updated: 2026-11-29T17:05:54Z
asked: derived
group: trunk red, full-suite class failures
done_in: T-6659
---
# test_lanes RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on base…
## Raw request
> FIX: test_lanes RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on base 32c967bb6 too (status ready, not late)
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
- 2026-11-25T20:25:19Z created
- 2026-11-25T20:28:38Z folded in from a discovered capture: RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails in test_lanes (ready != late): the lane_redfirst briefs count the late check reads (f-19eaa88a)
- 2026-11-26T01:50:10Z batched into T-6659
- 2026-11-27T07:01:31Z folded in from a discovered capture: test_lanes RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on HEAD (job status ready, not late): red before T-6357, found while checking this lane (f-26e7c0b1)
- 2026-11-29T17:05:54Z done in T-6659 (batch)
## Follow-ups captured
