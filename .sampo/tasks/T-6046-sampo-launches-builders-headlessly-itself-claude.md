---
id: T-6046
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: [T-5707]
source: user
created: 2026-11-23T00:36:33Z
updated: 2026-11-26T01:51:30Z
asked: verbatim
batched_in: T-6810
---
# Sampo launches builders headlessly itself (claude -p with the fm-builder agent in a…
## Raw request
> FEATURE: Sampo launches builders headlessly itself (claude -p with the fm-builder agent in a Sampo-made worktree, under a live cap and $ and turn caps), and the pilot takes each return through review, the T-5707 fix round, re-review and accept with no lead turn; the lead gets one digest line per batch and a turn only for exceptions #T-5707
> CONTEXT: re-architecture brainstorm T-6036 (research brainstorm-2026-11-22-rearch); baseline per landed lane: lead 465k, builder 778k, reviewer 293k tokens; 1.64 review rounds; lead 4,686 turns/24 h at 180k cache read
> CONTEXT: every feature works in Claude Code and in headless/local-model runs; safety guards never weakened
> DONE-WHEN: sampo lane run ID builds, reviews, fixes and accepts a lane end to end with zero lead turns in a test with stub children; caps stop a loop; the lead is woken only by an exception outcome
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
- 2026-11-23T00:36:33Z created
- 2026-11-23T00:36:45Z set tier=L
- 2026-11-23T00:36:57Z set depends_on=['T-5707']
- 2026-11-23T01:12:05Z steer: T-6061's local-first escalation writes the Claude builder's launch line into the detached local log only; the lead learns of it only from the task Log. When Sampo launches builders itself (this task), launch the escalated Claude brief directly, and until then the escalation should reach the lead's band
- 2026-11-26T01:51:30Z batched into T-6810
## Follow-ups captured
