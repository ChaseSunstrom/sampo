---
id: T-8670
type: FIX
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-8332]
source: user
created: 2026-11-30T06:40:23Z
updated: 2026-12-03T12:52:07Z
asked: derived
batch: [T-8611, T-8604, T-8617, T-8633]
inferred_deps: [T-6149, T-6187, T-6353, T-6576, T-6722]
inferred_why: T-6149: named in its request; T-6187: named in its request; T-6353: named in its request; T-6576: named in its request; T-6722: named in its request
---
# Batch: review and close judged by tree, paid only when it can change the outcome
## Raw request
## Interpretation
Reading 1: do T-8611, T-8604, T-8617, T-8633 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8670. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8611: a lane whose only new commit is a trunk merge keeps its audits, and a land closes it with drafted fields — verify with `python3 plugin/tests/run.py test_train test_close_gates`
- [ ] T-8604: a LOW-only lens files no task and asks for no changes, and the 320 briefs are triaged — verify with `python3 plugin/tests/run.py test_lanepilot test_audit_run`
- [ ] T-8617: a lane that is still running is not retried as an exception — verify with `python3 plugin/tests/run.py test_lanepilot`
- [ ] T-8633: a pilot whose lane is not awaiting, or whose tip moves between lens batches, spends nothing more and writes pilot_aborted with its USD; a killed run still leaves an outcome row — verify with `python3 plugin/tests/run.py test_lanepilot test_pilotsig`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-8611: Closes stop failing on paperwork: audits judged by tree, close fields and the CHANGELOG…  <- CURRENT
2. [ ] T-8604: Review severity contract: LOW findings never become tasks, the verdict follows blocking…
3. [ ] T-8617: Pilot outcomes are classed right: "not awaiting a merge" and "changes needed after N…
4. [ ] T-8633: Zero-cost review pre-flight: a pilot pays for no review it could have skipped, pins the…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T06:40:23Z created
- 2026-12-03T12:52:07Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
