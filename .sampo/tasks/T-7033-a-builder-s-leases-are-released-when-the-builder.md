---
id: T-7033
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/session.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/claims.py, plugin/tests/test_session.py, plugin/tests/test_lane_stale_lock.py]
depends_on: []
source: discovered
created: 2026-11-27T00:25:28Z
updated: 2026-12-03T17:08:55Z
asked: derived
plan_verify: [python3 -m pytest -q plugin/tests/test_session.py, python3 -m pytest -q plugin/tests/test_lane_stale_lock.py, python3 -m pytest -q plugin/tests/test_claims.py]
lane: ~/.claude/foreman.lanes/T-7033
lane_branch: foreman/T-7033
base: d4312c4c5a1a3e0128db6cc88dad9e9e254345bf
base_tree: c7d1eb19ba16fe921fcf4360f2f613d851ca6a56
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-28T12:14:20Z
plan0_scope: [plugin/lib/sampo/session.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/claims.py, plugin/tests/test_session.py, plugin/tests/test_lane_stale_lock.py]
lane_started: 2026-11-28T12:14:23Z
builder_model: haiku
paused_tree: 70ab88612b2c05e4e8ca73d08488ccd393b923f0
run_kept: ~/.claude/foreman.lanes/T-7033
parked_tip: d4312c4c5a1a3e0128db6cc88dad9e9e254345bf
parked_for: T-9525
---
# A builder's leases are released when the builder stops, not when the lead's session ends
## Raw request
> A builder's leases are released when the builder stops, not when the lead's session ends
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] after a builder's SubagentStop, its task's leases held under the lead session are released, so the task's pilot fix round can edit — verify with `python3 plugin/tests/run.py test_lease -k BuilderStop`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing test, then release the stopped builder's task leases in the SubagentStop hook  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T00:25:28Z created
- 2026-11-27T12:29:20Z planning pass: scope plugin/lib/sampo/session.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/claims.py, plugin/tests/test_session.py, plugin/tests/test_lane_stale_lock.py
- 2026-11-28T12:14:18Z lane: ~/.claude/foreman.lanes/T-7033 on foreman/T-7033
- 2026-11-28T12:14:20Z focused
- 2026-11-28T12:14:20Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-28T12:14:29Z focused
- 2026-11-28T12:17:59Z blocked: Not fixed: the defect is not reproduced on the real path. On current code, a builder's SubagentStop releases its task's builder-tagged leases held under the lead session (bus.release_return via hooks._mark_builder), in both probes: the brief lane is the builder's agent-<id> worktree, and a focused edit then the stop. A pilot in that lane is not refused by them either. The one path that keeps them is a brief whose lane is another folder: _mark_builder's mine() matches by agent-<id> basename, so no brief matches, the builder is not marked returned, and the leases (f scope, g edit under sess-a) survive. Nothing in code drops a lead session's leases at its end (leases lapse at LEASE_S=20 min). Untested guess only, not a repro of the reported bug: the report's exact state (leases, lane, session ids) is needed to choose the fix. Left uncommitted in the lane: plugin/tests/test_lease.py (BuilderStop, 2 tests, both pass on current code; they pin the stop release, not a red). Scope in the brief (session.py, claims.py) is not where the leases live; bus.py is.
- 2026-12-03T17:08:55Z dropped: done on trunk: SubagentStop releases the builder's leases via hooks.py:10643 -> bus.release_return (bus.py:822), pinned by plugin/tests/test_bus.py:104-189; the builder could not reproduce the reported defect (blocked 2026-11-28)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6238 [FEATURE M, done, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself… — lesson: A lease rule that exempts one session nee…
- T-3371 [FIX M, done, 1 steps] Sampo lease drop run in a lane worktree dropped leases it never claimed (claims.py,… — lesson: A release verb's default scope is the caller…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_claims.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/t…
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
