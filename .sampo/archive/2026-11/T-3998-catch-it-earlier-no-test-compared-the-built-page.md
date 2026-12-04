---
id: T-3998
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-08T20:14:02Z
updated: 2026-11-08T20:37:47Z
---
# Catch it earlier: no test compared the built pages' headers or fonts to the landing's;…
## Raw request
> T-3996 (Sampo site: clean up the navbar; the features page cleaner, matching the home page and…) wasn't caught before it shipped: no test compared the built pages' headers or fonts to the landing's; test_site_shell does now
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
- 2026-11-08T20:14:02Z created
- 2026-11-08T20:37:47Z dropped: covered: T-3996 added test_site_shell, which compares every built page's header and fonts to the landing's and fails on a README feature with no page
## Follow-ups captured
