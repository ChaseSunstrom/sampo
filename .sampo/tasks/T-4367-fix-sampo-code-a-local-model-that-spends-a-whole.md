---
id: T-4367
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T19:05:40Z
updated: 2026-11-28T03:06:15Z
done_in: T-6698
---
# FIX: sampo code: a local model that spends a whole reply reasoning although the call was…
## Raw request
> FIX: sampo code: a local model that spends a whole reply reasoning although the call was sent with thinking off ends the run ('model: reasoning used the whole budget: no text in 8192 tokens'): smith.complete_retrying retries an all-reasoning reply only when thinking was on (T-4210), so with think already False the ModelError is raised and the run is over. Seen 2026-11-11 exam s8-048 goal-rust-ea4f63, an ordinary action turn at step 2 of 8 under --reason off (1 of about 75 runs today). An all-reasoning reply with thinking off is a bad draw, not a state: ask once more (same messages, thinking off, a note 'no text although thinking was off: asked again'), and only a second one in a row ends the run; count it in the journal so the rate per model is known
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
- 2026-11-11T19:05:40Z created
- 2026-11-26T01:50:31Z batched into T-6698
- 2026-11-28T03:06:15Z done in T-6698 (batch)
## Follow-ups captured
