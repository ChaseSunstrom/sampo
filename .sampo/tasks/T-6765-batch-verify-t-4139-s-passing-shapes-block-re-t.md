---
id: T-6765
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py]
depends_on: [T-5960]
source: followup
created: 2026-11-26T01:51:06Z
updated: 2026-11-26T01:51:06Z
asked: derived
batch: [T-4843, T-6355]
---
# Batch: Verify T-4139's passing-shapes block re…; T-5960 review follow-ups: headless_run'…
## Raw request
> T-4843: verify T-4139's passing-shapes block reaches a real worktree builder: after T-4139 lands, the next isolation-worktree fm-builder's transcript carries the PASSING_SHAPES text in its SubagentStart context; if not, the SubagentStart payload's cwd is the parent's and _worktree_agent must identify the worktree another way (agent_id plus the lane's builder record)
> T-6355: T-5960 review follow-ups: headless_run's LockTimeout paths, a refused headless launch keeps its lane, and the opt-in Stop kick
## Interpretation
Reading 1: do T-4843, T-6355 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6765. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4843: Verify T-4139's passing-shapes block reaches a real worktree builder: after T-4139… works
- [ ] T-6355: a headless run whose project lock stays busy past _busy_mutate's tries ends with a park line and a digest line (no LockTimeout escapes), the paused and refused branches unmark through _busy_mutate, and a headless brief whose launch is refused removes the lane it made — verify with `python3 plugin/tests/run.py test_lanes -k HeadlessLockBusy`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4843: Verify T-4139's passing-shapes block reaches a real worktree builder: after T-4139…  <- CURRENT
2. [ ] T-6355: test-first: HeadlessLockBusy red on trunk
3. [ ] T-6355: fix: post-run writes (lanes.py ~7298-7315, evidence ~7185) inside the handler with a park line; _headless_unmark via _busy_mutate; paused gate unmarks (7080); builder_brief's lane is removed when headless_launch's gate refuses (6103-6105); Stop kick spawns nothing when no planned S/M task is ready (hooks.py ~7259); one spelling of brief --ready N; fm-headless-builder.md names no state-writing verb; map row for fm-headless-builder.md; one filecmp helper in fmguard (8718); ship auto guard only when the pilot vars point at a real lane
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:06Z created
## Follow-ups captured
