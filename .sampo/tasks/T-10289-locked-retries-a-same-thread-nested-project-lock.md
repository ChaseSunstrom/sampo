---
id: T-10289
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T03:17:28Z
updated: 2026-12-03T03:17:28Z
asked: derived
---
# _locked retries a same-thread nested project-lock take for the whole budget (60 s)…
## Raw request
> _locked retries a same-thread nested project-lock take for the whole budget (60 s) before skipping; a caller that already holds the lock (lanes.py ~8478) waits a minute for nothing. Check whether any such caller exists and fail the nested take at once.
> (a follow-up captured on T-6808)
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
- 2026-12-03T03:17:28Z created
## Follow-ups captured
