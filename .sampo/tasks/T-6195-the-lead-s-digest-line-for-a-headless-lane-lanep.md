---
id: T-6195
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: [T-6164]
source: discovered
created: 2026-11-23T05:41:18Z
updated: 2026-12-02T07:34:57Z
asked: derived
done_in: T-6809
---
# The lead's digest line for a headless lane (lanepilot.pilot) carries the review reason through c.fit, so a newline or a 'Next: …' line from reviewer text reaches the bus; make it one inert line
## Raw request
> The lead's digest line for a headless lane (lanepilot.pilot) carries the review reason through c.fit, so a newline or a 'Next: …' line from reviewer text reaches the bus; make it one inert line
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a review reason holding a newline and 'Next: run X' reaches the bus as one inert line of at most 200 characters (localruns.inert), and every other pilot text sent to the bus goes through the same helper — verify with `python3 plugin/tests/run.py test_lanepilot -k DigestInert`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: DigestInert red on trunk (T-5960's red test test_the_digest_line_carries_a_review_reason_as_one_inert_line is the start); lanepilot.pilot and its bus sends use localruns.inert  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T05:41:18Z created
- 2026-11-26T01:51:30Z batched into T-6809
- 2026-12-02T07:34:57Z done in T-6809 (batch)
## Follow-ups captured
