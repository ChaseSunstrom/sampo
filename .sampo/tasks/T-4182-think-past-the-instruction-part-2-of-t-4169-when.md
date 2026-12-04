---
id: T-4182
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T05:40:08Z
updated: 2026-11-26T01:50:26Z
inferred_deps: [T-4169]
inferred_why: T-4169: named in its request
batched_in: T-6688
---
# Think past the instruction (part 2 of T-4169): when a user message arrives, a local…
## Raw request
> FEATURE: think past the instruction (part 2 of T-4169): when a user message arrives, a local model reads it against the recent messages, the standing profile and the open work, off the hook's latency path, and the agent gets at its first tool call a note of at most 60 words: what the message implies beyond its words, what it overrides, and the user's likely next message; kept only if the steer meter's rates for 'message read alone' and 'carry on after a redirect' fall. The existing steer-expand and next-request prediction move to the local model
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
- 2026-11-11T05:40:08Z created
- 2026-11-26T01:50:26Z batched into T-6688
## Follow-ups captured
