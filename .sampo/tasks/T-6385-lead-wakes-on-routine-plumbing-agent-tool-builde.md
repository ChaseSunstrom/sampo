---
id: T-6385
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T11:03:43Z
updated: 2026-11-26T01:51:30Z
asked: derived
batched_in: T-6810
---
# Lead wakes on routine plumbing: Agent-tool builder returns, bus lease notes and review…
## Raw request
> Lead wakes on routine plumbing: Agent-tool builder returns, bus lease notes and review pings each start an Opus lead turn (~150k context) though the pilot handles the lane. Launch Claude builders headless (like lane local) so returns go to the pilot, route lease notes to the lease's lane not the lead, and batch what must reach the lead into one digest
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
- 2026-11-25T11:03:43Z created
- 2026-11-25T12:31:14Z steer (user 2026-11-25: 'why is it not automated'): the headless Claude builder launcher is built in T-6387 (recover uses it first); this task keeps lease-note routing and the digest
- 2026-11-26T01:51:30Z batched into T-6810
## Follow-ups captured
