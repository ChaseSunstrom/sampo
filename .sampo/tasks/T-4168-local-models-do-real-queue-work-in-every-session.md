---
id: T-4168
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-11T05:19:36Z
updated: 2026-11-29T11:27:08Z
done_in: T-7026
---
# Local models do real queue work in every session and are measured against Claude: each…
## Raw request
> FEATURE!: local models do real queue work in every session and are measured against Claude: each planned S/M task can be built by a local model in a lane (sampo code --task); every run records model, task type and tier, first-pass verify, fix rounds, wall time, review findings and whether it landed, next to the same numbers for Claude builders; each local failure is read for its cause and becomes a Sampo improvement (scaffold, brief shape, check, tool), re-run to prove the gain; a standing scoreboard shows the gap to Claude per task type closing; the same in parlor and JARVIS through the sync. User 2026-11-10: 'use local models like you are going to, and measure their performance and keep improving sampo massively so it allows them to reach your capability and intelligence, do that for all sessions as well'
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
- 2026-11-11T05:19:36Z created
- 2026-11-11T05:30:44Z steer (user 2026-11-10): 'you can use haiku/sonnet models to fix issues/tasks that are around the local models being bad, but I would like most things to be done by the local models'; 'you can run local models on this machine too, feel free to have as many builder lanes or whatever as you want with the local models, and test their orchestration'. Scope adds: local models as orchestrators (planner, queue runner), this machine's GPU (16 GB, ollama) beside the box's; rows in ~/.cache/claude-ops/local-runs.jsonl; first row T-4132 on qwen3.8-27b: 40 turns, 0 edits -> T-4177
- 2026-11-26T01:49:32Z batched into T-6610
- 2026-11-27T00:06:16Z unbatched: T-6610 was dropped
- 2026-11-27T00:06:17Z batched into T-7026
- 2026-11-29T11:27:08Z done in T-7026 (batch)
## Follow-ups captured
