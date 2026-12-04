---
id: T-5767
type: PERFORMANCE
tier: L
status: blocked
priority: urgent
scope: []
depends_on: [T-5715]
source: user
created: 2026-11-22T08:17:47Z
updated: 2026-12-03T12:48:40Z
inferred_deps: [T-5719]
inferred_why: T-5719: named in its request
batched_in: T-6695
---
# Risk-scaled review depth. `sampo audit prep` and the lane pilot pick the lenses and…
## Raw request
> PERF!: Risk-scaled review depth. `sampo audit prep` and the lane pilot pick the lenses and model from core.process_tier (core.py:9379, T-5713). Low risk gets one intent+adversary pass on Haiku, and a clean result accepts. Medium gets three lenses on Sonnet. High risk, or any diff touching the guard, hooks, secrets or security paths, gets all five lenses. Each lane's review tokens are recorded, and `sampo measure` shows the saving per day.
> CONTEXT: the user 2026-11-22 02:15: "I want everything to be super super cheap, fast, efficient, smarter, etc. you can do brainstorms for all of these, and then implement as much as possible within the next 10 hours, without getting stuck in analysis paralysis and micro optimizations instead of genuine useful things and the rest of the queue and cards and skills and moons". At 02:20: "I genuinely want to be shocked and surprised when I wake up with how much better everything is". Brainstorm research/brainstorm-20261122-005149 (T-5719, 259 ideas). The strongest clusters are: take the lead out of the chore loop; risk-scaled ceremony; one spawn chokepoint; a compact lead context; local models first; a no-lead drill. Measured: the lead's turns cap throughput near 125 lanes a day, and each lane costs ~256 core-minutes.
## Interpretation
Reading 1: review depth follows the change's measured risk rather than its tier. core.process_tier (T-5713) already scores a change from its type, files, diff and linked tests. Audit prep and the pilot use that score to pick how many lenses run and on which model, with security paths always getting all five. Reading 2: only a cheaper model for small tasks, with the same five lenses. Chosen: Reading 1. Lens count drives cost as much as the model does, and a typo fix doesn't need five reviewers.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Audit prep and the pilot pick 2, 3 or 5 lenses and the model from process_tier, a protected path always gets 5, and the close gate requires the same set — verify with `python3 plugin/tests/run.py test_audit -k risk_depth`
- [ ] Review tokens per lane are recorded and `sampo measure review-cost` sums them per day — verify with `python3 plugin/tests/run.py test_measure -k review_cost`
- [ ] SAMPO_REVIEW_DEPTH=full restores five lenses everywhere — verify with `python3 plugin/tests/run.py test_audit -k risk_depth_full`
## Non-goals
## Approach (options → choice → why)
1) use what exists: tier alone (S picks haiku, M picks sonnet in T-5706's pilot). Outcome: no code. Fails because tier is set at intake and misjudges big diffs filed as S and trivial ones filed as M. 2) do less: drop to three lenses everywhere. Outcome: about 40% cheaper. Fails because high-risk diffs lose the edge and maintainer lenses that catch real findings. 3) risk-mapped depth. Low (process_tier low, no protected path) gets one intent+adversary pass on Haiku. Medium gets intent, adversary and edge on Sonnet. High, or any path under the guard, hooks, secrets, auth, exec or the land, gets all five. The close gate's required audits follow the same map, so a clean low-risk lane closes with its two lenses. Each lane's review tokens go to the ledger, and `sampo measure review-cost` sums them per day. Outcome: most S lanes cost one Haiku call. Fails if process_tier under-scores a risky change; the protected-path list is the backstop, and a later finding on a low-risk lane raises that file's floor (recorded). 4) a model judges depth per diff. Outcome: adaptive. Fails because it adds a call per lane to save calls, and it's nondeterministic. Choice 3 (80%): deterministic, with a protected-path floor and a self-raising floor. Risks and rollback: SAMPO_REVIEW_DEPTH=full restores five lenses everywhere at once. The close gate and audit prep read one map, so they can't disagree.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write red tests for the depth map, the protected-path floor, the close gate agreeing, and the full override  <- CURRENT
2. [ ] Add the one depth map in lanes.py, used by audit prep, the pilot and the close gate
3. [ ] Record review tokens per lane and add the measure
4. [ ] Raise a file's floor after a finding on a low-risk lane, and add docs/map, MASTER.md and numbers
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T08:17:47Z created
- 2026-11-22T08:19:36Z steer (the user 2026-11-22 02:30): "everything shouldn't be specific to Claude code but all of sampo". The headless agent is a models.py profile (the Claude CLI, or sampo code with a local model), not a hard-coded claude -p, so it works in every Sampo harness.
- 2026-11-22T08:20:06Z self-critique: the risk is weaker review on a misjudged low-risk lane; backstops are the protected-path floor, the self-raising floor after a finding, SAMPO_REVIEW_DEPTH=full, and security-tagged tasks always 5 lenses.
- 2026-11-22T08:20:06Z set approved=True
- 2026-11-22T08:20:53Z set depends_on=['T-5715']
- 2026-11-22T08:20:53Z scope: T-5715 (planned) already maps required audits to the process tier for close, accept and audit prep. This task builds on it and does not redo it: the pilot and auditrun pick the model per tier (haiku for trivial and small), review tokens per lane plus sampo measure review-cost, the self-raising floor after a finding on a low-tier lane, and SAMPO_REVIEW_DEPTH=full. Use T-5715's required_audits as the one map.
- 2026-11-22T11:58:50Z split into T-5841, T-5842, T-5843 (M children); closes when they land. Deviation: T-5715's required_audits asks the close gate for fewer groups than depth runs, so the gate's set must be covered by the lenses that ran, not equal to them
- 2026-11-26T01:50:30Z batched into T-6695
- 2026-11-30T06:05:22Z data: five-lens runs 628 of 1,051 review runs; 381 five-lens re-reviews in the waiting bucket cost USD 322.82 (mine 2026-11-30)
- 2026-12-03T12:48:40Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
