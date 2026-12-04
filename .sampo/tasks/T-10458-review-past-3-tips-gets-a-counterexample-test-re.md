---
id: T-10458
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:36Z
updated: 2026-12-03T16:59:03Z
asked: derived
---
# Review past 3 tips gets a counterexample test (red on the base, checked in a sandbox) as its evidence instead of a free opinion round
## Raw request
> Review past 3 tips gets a counterexample test (red on the base, checked in a sandbox) as its evidence instead of a free opinion round
## Interpretation
Reading 1 (chosen): when a lane's review has not converged past 3 tips, the pilot builds a failing test for the tip with the failing-frame card, runs it in a sandbox copy, and hands the test plus its output to the next review as the only allowed evidence; no buildable test keeps today's opinion round. Reading 2 (ruled out): run failing-frame on every review from tip 1, because that spends a sandbox run on lanes that converge and the card only runs existing tests (it generates no new test), so the new step must wrap it, not replace the review.
## Assumptions (confidence)
## Acceptance criteria
- [ ] On a fixture lane whose review has not converged past 3 tips, the next review prompt carries a failing test and its output, and with no test buildable the old review path runs unchanged — verify with `python3 plugin/tests/run.py test_lanepilot -k CounterexampleEvidence`
## Non-goals
## Approach (options → choice → why)
Option 1: a counterexample step in lanepilot.py before review_escalated that counts non-converged tips, calls the failing-frame card on the tip, validates the red result in a sandbox copy and also on the base, and passes the test and output through auditrun's prompt as an evidence block; likely outcome: matches the spec, small diff, reuses the card. Option 2: use-what-exists: only add the card's existing output (first failing frame) to the review prompt; likely outcome: cheap but gives no new test, so a defect no existing test catches stays an opinion. Option 3: do-less: lower the tip count and let the reviewer ask for a test in words; fails if the reviewer still loops on opinion, which is the cost being cut. Option 4: a headless builder writes the counterexample test file for every changes round; fails if it costs a model session per tip and can write a test that is red for the wrong reason. Choice 1 (65%): it keeps the old path as the fallback and only turns on after 3 tips, so cost and risk stay on the rare lanes.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests first: CounterexampleEvidence in plugin/tests/test_lanepilot.py covering tip count past 3 triggers evidence, a built test reaches the review prompt, and no test falls back to the old round  <- CURRENT
2. [ ] Add the counterexample step in plugin/lib/sampo/lanepilot.py: count non-converged tips, call failing-frame on the tip, confirm the red result in a sandbox copy and against the base, keep only a test red for the right reason
3. [ ] Pass the test and its output to the next review through plugin/lib/sampo/auditrun.py as the evidence block, fall back to the old round when nothing builds, run the gates
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k CounterexampleEvidence` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k CounterexampleEvidence [ran] [world c30dcdb9a4] (2026-12-03T16:59:03Z)
## Log
- 2026-12-03T16:58:36Z created
## Follow-ups captured
