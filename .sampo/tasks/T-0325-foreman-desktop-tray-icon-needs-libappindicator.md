---
id: T-0325
type: FEATURE
tier: S
status: blocked
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-10-06T01:47:17Z
updated: 2026-11-17T22:27:20Z
revisit: installed xdotool
---
# Foreman Desktop tray icon: needs libappindicator-gtk3 on Arch (sudo pacman -S li
## Raw request
> Foreman Desktop tray icon: needs libappindicator-gtk3 on Arch (sudo pacman -S libappindicator-gtk3 xdotool), then the tray-icon feature with show/hide, running-session count, quit
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] done when unblocked — verify with `true`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] do it  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-10-06T01:47:17Z created
- 2026-10-06T03:10:36Z planned from capture
- 2026-10-06T03:10:36Z blocked: needs sudo pacman -S libappindicator-gtk3 on this machine (the user's password)
- 2026-11-17T22:27:20Z unblocked
- 2026-11-17T22:27:20Z blocked: needs the user's root install of libappindicator-gtk3 and xdotool (decided 2026-11-17: user-only, raised once in the report) (revisit installed xdotool)
## Follow-ups captured
