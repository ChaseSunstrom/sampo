---
id: T-4539
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T00:49:31Z
updated: 2026-11-30T01:31:35Z
done_in: T-6718
---
# FIX: a third-party plugin auto-update turns sampo doctor's supply-chain check red, and…
## Raw request
> FIX: a third-party plugin auto-update turns sampo doctor's supply-chain check red, and every train then refuses ('the base is red') with the reason only in the train's own output: on 2026-11-12 a nine-lane train spent 27 minutes re-running criteria before saying so, and the land loop would have refused every cycle silently. The train checks the base (doctor) before any criteria re-run; a base refusal goes to land.log and the session's Next line; the supply-chain message names what changed against the accepted baseline (here: one added matcher running an already accepted command) so the review is minutes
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
- 2026-11-13T00:49:31Z created
- 2026-11-26T01:50:41Z batched into T-6718
- 2026-11-30T01:31:35Z done in T-6718 (batch)
## Follow-ups captured
