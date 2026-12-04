---
id: T-6972
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-26T22:41:58Z
updated: 2026-11-30T10:56:37Z
asked: derived
steer_method_rate: 0.218
done_in: T-8323
---
# Default to the cheapest model that can do the work correctly, for every delegated or…
## Raw request
> I mean, use the cheapest model you can, but of opus gets it done quicker, use that for now, until shit can just go
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Default to the cheapest model that can do the work correctly, for every delegated or spawned task (planning, building, proving, review).
- For now, use Opus wherever it would finish the work noticeably quicker than a cheaper model. Speed to a correct, finished result wins over per-call price during this period.
- Where Opus offers no real speed gain, such as small, mechanical or routine tasks, stay on the cheapest capable model.
- Treat the Opus preference as temporary: it lasts until the work "can just go", meaning it runs smoothly to completion without being held up. Once that is true, return to cheapest-capable by default.
- When choosing Opus, judge by total time to a proven finish, including retries and rework from a weaker model.
- Record which model was chosen and, for Opus, the speed reason, so the choice can be checked. When ending the temporary preference, say so and state what showed that things now run smoothly.
- Model choice never lowers the bar for tests or proof, and grants no extra spend or permission beyond what the user has already allowed.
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
- 2026-11-26T22:41:58Z created
- 2026-11-29T23:25:57Z batched into T-8323
- 2026-11-30T10:56:37Z done in T-8323 (batch)
## Follow-ups captured
