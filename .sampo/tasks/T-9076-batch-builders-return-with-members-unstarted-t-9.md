---
id: T-9076
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T21:15:19Z
updated: 2026-12-03T18:39:58Z
asked: derived
inferred_deps: [T-9032]
inferred_why: T-9032: named in its request
---
# Batch builders return with members unstarted: T-9032's builder stopped after 2 of 6…
## Raw request
> FIX: batch builders return with members unstarted: T-9032's builder stopped after 2 of 6 remaining members (12 min, no blocker) and needed a lead turn to continue. The batch brief says finish every member or write an andon naming the blocker; the pilot treats a return with unstarted members and no andon as 'continue' and resumes the builder itself, not the lead.
## Interpretation
Reading 1 (chosen): a batch host's builder that returns with open steps (members not started), no ANDON.md and no accept is a continue case: lanes.resume_cause gives the queue runner a take-back reason naming the unstarted members, so the builder is resumed by the runner and no lead turn is needed. Reading 2 (ruled out): make the builder never stop early by tightening its prompt alone, because the brief already says finish every member or write an andon and the builder still stopped after 2 of 6, so a prompt line cannot be the only guard; it is added as a cheap second layer only.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A returned batch-host builder with open steps, no andon and no accept gives lanes.resume_cause a take-back reason naming the unstarted members; a host with all steps done, an andon, or an accept gives none — verify with `python3 plugin/tests/run.py test_serve -k BatchUnstarted`
- [ ] The batch host's brief tells its builder to stop only with every member done or an ANDON.md naming the blocker — verify with `python3 plugin/tests/run.py test_batch -k UnstartedMembers`
## Non-goals
## Approach (options → choice → why)
Option 1: add a resume_cause branch for a returned batch host with open steps, no andon, not accepted or reviewed, naming the unstarted member ids from the host's open steps; likely outcome: the runner resumes the builder on its next pass with a precise reason, no lead turn. Option 2: use-what-exists: lean on the existing orphan or asked-changes causes; likely outcome: neither fires, since a returned builder is no orphan and the pilot has asked for no changes, so the lane sits until a lead acts (the observed bug). Option 3: do-less: only add a line to the batch host brief; fails if: the builder ignores it again, as T-9032's did. Option 4: stamp unstarted members at the return in hooks.py builder_mark like verify_gaps; fails if: the stamp goes stale when a step is closed later, and it adds a git or file read to a hot hook path. Choice 1 (70%): reads live step state at the sweep, reuses the resume machinery and its RESUME_CAP, no new hook cost; with Option 3 as a small second layer.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first: resume_cause on a batch host with builder_returned and open steps (a cause naming the members), with an andon, with all steps done, and accepted (no cause)  <- CURRENT
2. [ ] Add the branch in plugin/lib/sampo/lanes.py resume_cause, listing the unstarted member ids from the host's open steps, bounded by the existing resume cap
3. [ ] Add the finish-every-member line to the batch host Interpretation in plugin/lib/sampo/cli.py _fill_host and run the focused tests
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k BatchUnstarted` → ✗ exit 1 · run.py: no test matches test_serve with -k BatchUnstarted [ran] [world c30dcdb9a4] (2026-12-03T18:39:58Z)
- (ac 2) `python3 plugin/tests/run.py test_batch -k UnstartedMembers` → ✗ exit 1 · run.py: no test matches test_batch with -k UnstartedMembers [ran] [world c30dcdb9a4] (2026-12-03T18:39:58Z)
## Log
- 2026-11-30T21:15:19Z created
- 2026-11-30T21:29:42Z evidence 2026-11-30: capture --new --source discovered of a split-lanes.py idea was still folded into T-5099's follow-ups ('it names a file in its scope'); --new is not honoured on that path
## Follow-ups captured
