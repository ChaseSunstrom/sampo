---
id: T-5370
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: [T-3330]
source: followup
created: 2026-11-19T14:20:25Z
updated: 2026-11-19T14:22:19Z
---
# FIX: fleet claims (T-3330) are released only on task finish: the other close paths…
## Raw request
> FIX: fleet claims (T-3330) are released only on task finish: the other close paths (cli.py close near 1106, rune.py near 4181, train and lane landing, eco.py near 473) leave the remote claim up until its 35-minute lease lapses, and an offline release keeps a cache entry no later release reads. Release the claim from the shared close path and retry a kept entry on the next fleet call.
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
- 2026-11-19T14:20:25Z created
- 2026-11-19T14:20:57Z set depends_on=['T-3330']
- 2026-11-19T14:22:19Z dropped: folded into T-3388 (claims renewed and released on finish), as its criterion 1
## Follow-ups captured
