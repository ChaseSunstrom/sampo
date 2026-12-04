---
id: T-5585
type: PERFORMANCE
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T06:03:10Z
updated: 2026-11-29T23:25:20Z
inferred_deps: [T-1231, T-5584]
inferred_why: T-1231: named in its request; T-5584: named in its request
batched_in: T-8291
---
# Sampo costs far less than plain Claude Code per solved task, not about 2x (the user,…
## Raw request
> Sampo costs far less than plain Claude Code per solved task, not about 2x (the user, 2026-11-22: 'we want sampo to not just match the cost of plain Claude code but beat it massively'; exam s8-049: Sampo $1.83 vs plain $0.93). Measured offline only, with no Claude benchmark runs (T-5584): from session logs, the fixed context per session and the context injected each turn (rules, SessionStart, hook notes, the UserPromptSubmit Next list), lead tokens per closed task, the share of steps done by haiku or local models, and retries per task. Baseline this week, then a ratchet: each lever lands with its measured cut. Target: lead tokens per closed task at most a third of this week's, injected context per turn under 1 KB. Revives T-1231's cost half
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Cost ratchet at merge (the user 2026-11-22: 'making sure that new features dont destroy the performance and cost'): extend the self-change gate's lean ratchet (T-2352/T-2358: hook p95, injected context, footprint) with the per-session fixed context Sampo adds: rules files, agent files, builder brief size, skill listing and SessionStart text; a lane that grows any of them past its bar must cut as much elsewhere or carry a recorded reason  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T06:03:10Z created
- 2026-11-29T23:25:20Z batched into T-8291
## Follow-ups captured
