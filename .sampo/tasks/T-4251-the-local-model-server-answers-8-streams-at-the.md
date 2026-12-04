---
id: T-4251
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T11:22:05Z
updated: 2026-11-26T01:50:50Z
batched_in: T-6735
---
# The local model server answers 8 streams at the speed of one (qwen3.8-27b: 250 tokens in…
## Raw request
> the local model server answers 8 streams at the speed of one (qwen3.8-27b: 250 tokens in 4.9 s alone and for each of 8 at once; refused with HTTP 429 at 24), but every local run, exam and bulk pass in Sampo uses one stream: probe a profile's parallel capacity once (kept on the profile, re-probed on a 429), and let sampo code lanes, sampo exam, the fold and moons use it; local work then runs about 8 times faster for free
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
- 2026-11-11T11:22:05Z created
- 2026-11-26T01:50:50Z batched into T-6735
## Follow-ups captured
