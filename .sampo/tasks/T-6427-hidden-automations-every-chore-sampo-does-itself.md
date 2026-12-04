---
id: T-6427
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-25T15:25:50Z
updated: 2026-11-30T04:44:07Z
asked: verbatim
inferred_deps: [T-5084, T-5121, T-5378, T-5501]
inferred_why: T-5084: named in its request; T-5121: named in its request; T-5378: named in its request; T-5501: named in its request
done_in: T-8299
---
# Hidden automations: every chore Sampo does itself, outside any agent's context; an agent…
## Raw request
> Hidden automations: every chore Sampo does itself, outside any agent's context; an agent sees at most one line.
> User 2026-11-25: "making as many automations as possible that are either hidden from agents or super small in their context, for the improvements".
> Children (each S/M, a runner/daemon job, no model unless named):
> 1. lane recover: the runner recovers every "process ended with work uncommitted" lane itself (today the lead is told each turn: T-5084, T-5121, T-5378, T-5501).
> 2. land: finished lanes go into a train automatically when the train lock is free; no lead turn.
> 3. verify: landed merges unverified 30+ min (348 now) get their suite run by the runner at a quiet slot; a red reverts.
> 4. close fields: CHANGELOG line, MASTER/map lines, audit line written at close from the diff (Haiku, one call), never by the builder.
> 5. evidence: sampo task evidence runs from the step's verify command when the builder commits; no builder call.
> 6. context diet: the per-turn hook text (Next:/status) capped at ~300 chars for agents, full text on demand; builders get no Sampo rules beyond their brief.
> 7. cards pre-run (T-3181) and planning pool (T-6426) are the read side of this.
> Done when: lead turns per landed lane < 0.3 and builder input tokens per lane drop vs the 2026-11-22..25 baseline (sampo lane stats, sampo cost).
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
- 2026-11-25T15:25:50Z created
- 2026-11-29T23:25:29Z batched into T-8299
- 2026-11-30T04:44:07Z done in T-8299 (batch)
## Follow-ups captured
