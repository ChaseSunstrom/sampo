---
id: T-4093
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T16:19:49Z
updated: 2026-11-09T16:20:00Z
---
# Catch it earlier (T-3852): nothing tied a long-running server to the code it serves;…
## Raw request
> T-3852 (The live page server (sampo-live.service) serves the code it started with: merged live-page work (T-3659, T-3662) stayed invisible for hours until a hand restart on 2026-11-08; it re-execs itself when the main checkout's plugin code changes, between requests, keeping its port) wasn't caught before it shipped: nothing tied a long-running server to the code it serves; only the land re-execed on new code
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
- 2026-11-09T16:19:49Z created
- 2026-11-09T16:20:00Z dropped: duplicate: the auto-captured catch-it-earlier note for T-3852; the server now reloads itself
## Follow-ups captured
