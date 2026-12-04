---
id: T-9255
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-01T05:06:29Z
updated: 2026-12-03T07:22:56Z
asked: derived
base: 19453a848f6861516e90900535c28d570c1d16f9
base_tree: 658de3878e4f48426b79ef941b35d241e43aad1f
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T05:06:33Z
plan0_scope: []
pilot_for: tip:c316fd39feb474d4b6204f742a646c41a73dd1c7
review_tree: 16c246a3dd04
pilot_outcome: exception
pilot_reason: tip moved during review (lane was at c316fd39feb4, now c316fd39feb4); nothing accepted, rerun the pilot
pilot_done_for: tip:c316fd39feb474d4b6204f742a646c41a73dd1c7
pilot_done_tip: c316fd39feb474d4b6204f742a646c41a73dd1c7
pilot_done_at: 2026-12-01T06:56:55Z
pilot_exc_tip: c316fd39feb474d4b6204f742a646c41a73dd1c7
pilot_exc_tries: 1
pilot_exc_code: 9bd9ddc77bdd
pilot_exc_at: 2026-12-01T06:56:55Z
---
# FIX: T-3330 review findings: fleet claim refusals, cache lock, name hygiene
## Raw request
> FIX: T-3330 review findings: fleet claim refusals, cache lock, name hygiene
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] fleet, claims and hooks tests pass — verify with `python3 plugin/tests/run.py test_claims_remote test_hooks test_fleet_focus`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] fix each review finding in fleet.py, claims.py, cli.py and hooks.py, with tests  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 16c246a3dd04] (2026-12-01T06:56:54Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 16c246a3dd04] (2026-12-01T06:56:54Z)
## Log
- 2026-12-01T05:06:29Z created
- 2026-12-01T05:06:33Z focused
- 2026-12-01T05:06:33Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T05:06:49Z focused
- 2026-12-01T06:56:55Z lane pilot: tip moved during review (lane was at c316fd39feb4, now c316fd39feb4); nothing accepted, rerun the pilot
- 2026-12-03T07:22:56Z lane removed: ~/.claude/foreman.lanes/T-3330
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3330 [FEATURE M, done, 2 steps] Fleet: starting a task takes its claim; hooks refuse edits once the claim is lost, naming the holder's machine — lesson: A new sampo mo…
- T-8367 [FIX M, planned, 8 steps] Batch: Review findings left on T-5865 after it…; Review findings left on T-6982 after it…; Review findings left on T-59…
- T-8691 [FIX M, done, 5 steps] FIX: test_builder.Contract.test_lane_rm_ignores_tool_caches and test_hooks.StopOnlyWaits… — lesson: A cache rule has to match the names Sam…
- decision 2026-11-29: [costly] T-7702: pilot's 2026-11-28 findings (hooks.py fleet refusal, serve.py hunk, cmd_audit) are stale: none apply to HEAD 5deaa00dda; closed on …
- similar past tasks were M: consider --tier M
