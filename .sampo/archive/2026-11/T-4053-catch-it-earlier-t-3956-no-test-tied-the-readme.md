---
id: T-4053
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T07:32:42Z
updated: 2026-11-09T09:03:39Z
---
# Catch it earlier (T-3956): no test tied the README's tested-on version or the cast title…
## Raw request
> T-3956 (README review fixes (T-3245 part 3): stale Foreman titles, tested-on version tied to the recording, plain model names, hooks chart visible, hook-time claim matches its chart, --refresh named errors, data window ends yesterday, figures command documented, dead params) wasn't caught before it shipped: no test tied the README's tested-on version or the cast title to the recording, and the refresh had no failure tests; test_readme and test_readme_figures now do; the red after merge was ReadmeShape on a review fix that unfolded a paragraph after the builder's README checks ran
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
- 2026-11-09T07:32:42Z created
- 2026-11-09T09:03:39Z dropped: covered: its own text says test_readme and test_readme_figures now tie the tested-on version and cast title to the recording and test --refresh failures
## Follow-ups captured
