---
id: T-4089
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T15:55:35Z
updated: 2026-11-09T15:56:01Z
---
# Catch it earlier (T-4074): recover's tests never broke the repo itself, only journals,…
## Raw request
> T-4074 (FIX: sampo recover restarted the land on a repo with lost objects (the 2026-11-09 reboot, T-4073): check the repo's connectivity first and hold every restart until it is whole; and set T-3727's core.fsync on Sampo's repo, which existing installs only got from sampo setup) wasn't caught before it shipped: recover's tests never broke the repo itself, only journals, locks and leases; T-3727's fsync was wired into setup alone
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
- 2026-11-09T15:55:35Z created
- 2026-11-09T15:56:01Z dropped: duplicate: the auto-captured catch-it-earlier note for T-4074; its test now breaks the repo itself
## Follow-ups captured
