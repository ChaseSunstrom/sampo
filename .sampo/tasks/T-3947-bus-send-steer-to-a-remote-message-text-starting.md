---
id: T-3947
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T17:06:38Z
updated: 2026-12-03T07:20:47Z
---
# Bus send/steer to a remote: message text starting with '-' is parsed as an option by the…
## Raw request
> bus send/steer to a remote: message text starting with '-' is parsed as an option by the remote's argparse and the message is lost (T-3932's builder); pass the text after '--' in the remote command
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
- 2026-11-08T17:06:38Z created
- 2026-12-03T07:20:47Z dropped: done on trunk: T-3955 (Merge a6d556a1f3) bus.py:1496 and 1520 pass dash-led text after --
## Follow-ups captured
