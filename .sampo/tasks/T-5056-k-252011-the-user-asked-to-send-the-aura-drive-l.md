---
id: T-5056
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-19T03:34:35Z
updated: 2026-11-19T07:41:16Z
---
# K-252011: the user asked to send the AURA drive log to the Jarvis session to fix…
## Raw request
> K-252011: the user asked to send the AURA drive log to the Jarvis session to fix (disconnects during the drive, false wake-word triggers, waking to other people's voices, listening without its name, the broken car-screen map). Sent: JARVIS T-1572 (active), T-1573, T-1574. Follow them to done on JARVIS and tell the user what shipped; check with bash ~/.cache/claude-ops/scripts/jarvis_tasks.sh and sampo task show on the box.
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
- 2026-11-19T03:34:35Z created
- 2026-11-19T04:25:29Z JARVIS check 22:25: T-1572 done, T-1573 done, T-1574 active
- 2026-11-19T07:41:07Z JARVIS check 01:45: its T-1572 (car projection disconnects: Bluetooth state logged, owner told to turn the car's Media audio off), T-1573 (a wake the speaker gate would refuse opens no turn; each wake logged), T-1574 (car map shows signs, signals, paths, trees, place icons, construction) done and committed on the box; T-1575 (car Wi-Fi rate) dropped there
- 2026-11-19T07:41:16Z dropped: done in the JARVIS session (its T-1572, T-1573, T-1574, committed on the box); nothing of it is Sampo's code
## Follow-ups captured
