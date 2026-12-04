---
id: T-9639
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/auditrun.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit_prep.py]
depends_on: []
source: discovered
created: 2026-12-01T18:48:43Z
updated: 2026-12-01T18:51:46Z
asked: derived
builder: 2026-12-01T18:51:46Z
builder_model: local
builder_local: jarvis
inferred_deps: [T-9204]
inferred_why: T-9204: named in its request
---
# fm audit prep on a lane the lane pilot already reviewed and accepted (pilot_outcome…
## Raw request
> fm audit prep on a lane the lane pilot already reviewed and accepted (pilot_outcome accepted, accepted_tip = lane tip) still prints the one-reviewer brief, so a returning Agent builder gets a second, duplicate review (T-9204 on 2026-12-01: pilot reviewed, fixed and accepted 12:47; the lead's prep later spawned another Sonnet reviewer, ~60k tokens). audit prep should say 'already accepted by the pilot at <tip>; its deferred findings are in T-N' and print no reviewer launch, unless --again
## Interpretation
Reading 1 (chosen): fm audit prep must not launch a second reviewer for a lane the lane pilot already reviewed and accepted at its current tip; it says so and points at the deferred-findings task. Reading 2 (ruled out): stop the pilot reviewing Agent-built lanes; the pilot's review is the automated path and the one to keep.
## Assumptions (confidence)
## Acceptance criteria
- [ ] audit prep on a lane the pilot accepted at its tip prints the accepted line and no reviewer launch; --again prints the brief as today — verify with `python3 plugin/tests/run.py test_audit_prep -k PilotAccepted`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: in audit prep, read the task's accepted_tip and pilot_outcome; when pilot_outcome is accepted and accepted_tip equals the lane tip, print 'already accepted by the lane pilot at <tip>' plus the deferred_from task that names it, and no reviewer launch line; --again keeps today's output. 2. Do less: only add a warning line; fails if: the lead still follows the launch line and pays for the duplicate review. 3. Refuse audit prep outright; fails if: a lead that wants a second look (security lens) has no way in. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing test PilotAccepted in test_audit_prep: a task with pilot_outcome accepted and accepted_tip equal to the lane tip; audit prep prints the accepted line, no 'Run one sampo:fm-reviewer' line; with --again it prints the brief; a tip past accepted_tip still prints the brief  <- CURRENT
2. [ ] In audit prep (auditrun.py or cli.py, where Run one sampo:fm-reviewer is printed), check pilot_outcome/accepted_tip against the lane tip before writing the brief; name the deferred findings task (a task whose deferred_from is this id) when one exists; add --again
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_audit_prep -k PilotAccepted` → ✗ exit 1 · run.py: no test matches test_audit_prep with -k PilotAccepted [ran] [world c30dcdb9a4] (2026-12-01T18:51:31Z)
## Log
- 2026-12-01T18:48:43Z created
- 2026-12-01T18:49:23Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_audit_prep.py']
- 2026-12-01T18:51:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9639.builder.md
## Follow-ups captured
