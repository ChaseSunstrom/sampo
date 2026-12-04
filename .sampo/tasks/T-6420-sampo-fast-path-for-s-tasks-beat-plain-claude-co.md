---
id: T-6420
type: FEATURE
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-25T15:10:26Z
updated: 2026-11-26T01:51:36Z
asked: verbatim
batched_in: T-6821
---
# Sampo fast path for S tasks: beat plain Claude Code on cost and speed on small obvious…
## Raw request
> FEATURE: Sampo fast path for S tasks: beat plain Claude Code on cost and speed on small obvious tasks (plain Opus medium did T-6323 for $0.26 in 142 s; Sampo spent 990k tokens). One session, guards on, no brief expansion/audit/per-step gates, one targeted test run before land; full Sampo only for M/L or a red test. Measure against the plain figures in ~/.cache/claude-ops/native.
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
- 2026-11-25T15:10:26Z created
- 2026-11-25T15:11:47Z steer (user 2026-11-25): cheapest capable model at every step (local/Haiku first, escalate only on a red test); aim for one-shot lanes: spend on the brief up front (exact files, test to write, done-when), no reviewer rounds by default; a review only for security/schema/API or a red after the builder's own test run
- 2026-11-25T15:12:38Z target (plain Opus 5.5 medium, safe-mode, 2026-11-25): T-6323 $0.26/142 s pass; T-6322 $1.51/971 s FAIL (hidden lanepilot, lanes); T-6299 $1.21/1219 s FAIL (hidden core, hooks). Total $2.97, 1 of 3 correct = $2.97 per solved task. Raw: ~/.cache/claude-ops/native
- 2026-11-25T15:14:43Z steer (user 2026-11-25): prevent logic errors without review rounds: tests from the acceptance criteria first and proved red->green; brief names callers/invariants (sampo graph blast); builder runs the touched modules' AND their importers' existing tests before returning (plain CC's 2 fails were exactly neighbour tests: lanepilot, lanes, core, hooks); escalate model on red, not another review. No local models on the lane critical path: they are slow here; locals only as parity shadows + offline chores.
- 2026-11-26T01:51:36Z batched into T-6821
## Follow-ups captured
