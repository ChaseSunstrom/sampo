---
id: T-7035
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-27T00:35:34Z
updated: 2026-11-30T10:56:37Z
asked: derived
steer_method_rate: 0.218
done_in: T-8323
---
# Choose the execution architecture to optimize three goals together: lowest model cost,…
## Raw request
> we still want to use as cheap of models as possible, and do it as quickly as possible, and with the highest quality, so idk the best architecture to do that with for this
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Choose the execution architecture to optimize three goals together: lowest model cost, shortest wall-clock time and highest quality. Quality is a fixed bar every result must pass; cost and speed are minimized without lowering it. The user is unsure of the best design, so decide it, record the recom…
- Route each step to the cheapest model that can reliably pass that step's check. Use deterministic code or tools instead of a model wherever they can do the job.
- Escalate to a stronger model only on evidence, such as a failed check, repeated failure or demonstrated difficulty. Reserve strong models up front for steps where measurements show cheaper ones fail or where an error would be costly and hard to detect, such as planning, ambiguous design or final ju…
- Split work into small, well-specified tasks with only the context they need and a checkable acceptance criterion, so cheap models can succeed.
- Run independent tasks in parallel and serialize only real dependencies. Cut redundant calls and repeated context, and reuse or cache results.
- Verify every output with tests and other objective checks first, then with model review proportionate to risk. Nothing counts as finished until it passes.
- Prove the architecture by measurement: compare candidate model mixes and workflows on representative tasks from this work, recording pass rate, cost (including retries and escalations) and elapsed time. Adopt the cheapest, fastest option that meets the quality bar.
- Apply this to planning, implementation, testing, review and documentation, keep the routing rules and measurements documented, and revisit them when evidence or available models change.
- Ask for the user's grant before any spend beyond the authorized budget, or any outward, destructive or irreversible action.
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
- 2026-11-27T00:35:34Z created
- 2026-11-29T23:25:57Z batched into T-8323
- 2026-11-30T10:56:37Z done in T-8323 (batch)
## Follow-ups captured
