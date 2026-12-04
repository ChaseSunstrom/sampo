---
id: T-10483
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T18:39:15Z
updated: 2026-12-03T18:39:21Z
asked: derived
---
# Batch host's builder returns with members unstarted and no andon: the runner resumes it, no lead turn
## Raw request
> Batch host's builder returns with members unstarted and no andon: the runner resumes it, no lead turn
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A returned batch-host builder with open steps, no andon and no accept gives lanes.resume_cause a take-back reason naming the unstarted members; a finished or andon'd or accepted host gives none — verify with `python3 plugin/tests/run.py test_serve -k BatchUnstarted`
- [ ] The fm-builder brief for a batch host tells it to stop only with every member done or an ANDON.md naming the blocker — verify with `python3 plugin/tests/run.py test_batch -k UnstartedMembers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests: resume_cause on a batch host with builder_returned and open steps (cause, names members), andon present, all steps done, accepted (no cause)  <- CURRENT
2. [ ] Add the branch in plugin/lib/sampo/lanes.py resume_cause, listing the unstarted member ids from the host's open steps
3. [ ] Add the finish-every-member line to the batch host brief and run the focused tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T18:39:15Z created
- 2026-12-03T18:39:21Z dropped: filed in error: T-9076 is the existing task for this
## Follow-ups captured
