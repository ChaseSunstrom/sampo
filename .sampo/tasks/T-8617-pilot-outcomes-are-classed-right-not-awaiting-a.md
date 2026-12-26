---
id: T-8617
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: [T-8332]
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-11-30T06:40:23Z
asked: verbatim
batched_in: T-8670
---
# Pilot outcomes are classed right: "not awaiting a merge" and "changes needed after N…
## Raw request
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
- 2026-11-30T05:46:34Z created
- 2026-11-30T05:48:35Z set depends_on=['T-8332']
- 2026-11-30T05:48:56Z overlaps T-8332 (batch host of T-6883, T-7191) and T-6220 (batched in T-6843): build the outcome taxonomy on top of them; depends_on T-8332 set because batching was refused (T-8332 is a host, T-6220 already batched)
- 2026-11-30T06:05:20Z data: 1,623 of 1,859 pilot reviews end in an exception outcome; builder not returned 261, not awaiting 106 (mine 2026-11-30)
- 2026-11-30T06:40:23Z batched into T-8670
## Follow-ups captured
