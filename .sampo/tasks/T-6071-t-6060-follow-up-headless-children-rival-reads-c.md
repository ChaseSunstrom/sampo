---
id: T-6071
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T01:08:21Z
updated: 2026-11-29T23:25:18Z
asked: derived
batched_in: T-8289
---
# T-6060 follow-up: headless children (rival reads, calling cards, pilot reviewers via…
## Raw request
> T-6060 follow-up: headless children (rival reads, calling cards, pilot reviewers via claude -p, fixers) record no per-lane tokens, so sampo cost --vs-native undercounts those roles; log each headless child's usage with its task and role so every role is priced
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
- 2026-11-23T01:08:21Z created
- 2026-11-27T23:52:16Z steer: widen — the runner's own headless builder sessions (transcripts in ~/.claude/projects/*lanes-T-*) are not counted either: 37 of 78 lanes landed 2026-11-27 show builder $0 in --vs-native while their lane transcripts hold ~$1 each of Haiku (167 lanes, $258 over 7 days). Count by message.id: Claude Code logs one line per content block with the same usage, so summing lines double-counts (~1.5x).
- 2026-11-29T23:25:18Z batched into T-8289
## Follow-ups captured
