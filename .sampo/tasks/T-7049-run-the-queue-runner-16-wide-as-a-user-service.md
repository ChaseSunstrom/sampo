---
id: T-7049
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T01:16:35Z
updated: 2026-11-27T01:22:04Z
asked: derived
base: daa6ece18c130ddbd16bfdd47d392cc459e715b9
base_tree: 9358ac276a94a8c680e881c318e14ad33077ec37
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-27T01:16:38Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# Run the queue runner 16 wide as a user service
## Raw request
> Run the queue runner 16 wide as a user service
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a sampo run pool with parallel 16 is running and opening lanes — verify with `systemctl --user is-active sampo-run-foreman`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] start sampo run -p foreman --parallel 16 under systemd-run --user
## Resume here
<!-- auto -->
- 2026-11-27T01:17:02Z step 1/1: start sampo run -p foreman --parallel 16 under systemd-run --user
- git: foreman/build; 0 uncommitted
## Docs impact
## Verification evidence
- (step 1) `systemctl --user is-active sampo-run-foreman` → exit 0 · active [ran] [tree 98f4f7010270] [world c30dcdb9a4] (2026-11-27T01:21:53Z)
- (ac 1) `systemctl --user is-active sampo-run-foreman` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T01:21:53Z [ran] [tree 98f4f7010270] [world c30dcdb9a4] (2026-11-27T01:22:00Z)
- (audit edge) `self: the unit runs sampo run -p foreman-4a056f --parallel 16 --wait 24 (journal: running 5 at once on haiku-first routes); width is limited by 255 planned tasks with no scope (T-7054) and by the M plan-gate mismatch that blocked T-7045/7047/7048 (T-7053), both captured` → transient unit, lost on reboot -> T-7051 [tree 98f4f7010270] (2026-11-27T01:22:00Z)
- (audit operator) `self: the unit runs sampo run -p foreman-4a056f --parallel 16 --wait 24 (journal: running 5 at once on haiku-first routes); width is limited by 255 planned tasks with no scope (T-7054) and by the M plan-gate mismatch that blocked T-7045/7047/7048 (T-7053), both captured` → a restart kills live headless sessions; kept lanes resume [tree 98f4f7010270] (2026-11-27T01:22:00Z)
- (audit self) `self: the unit runs sampo run -p foreman-4a056f --parallel 16 --wait 24 (journal: running 5 at once on haiku-first routes); width is limited by 255 planned tasks with no scope (T-7054) and by the M plan-gate mismatch that blocked T-7045/7047/7048 (T-7053), both captured` → no findings [tree 98f4f7010270] (2026-11-27T01:22:00Z)
## Log
- 2026-11-27T01:16:35Z created
- 2026-11-27T01:16:38Z focused
- 2026-11-27T01:16:38Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-27T01:16:48Z guard authorization added: system
- 2026-11-27T01:22:04Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6441 [FIX S, done, 1 steps] A headless runner worker (FOREMAN_DRIVE_TASK) in a lane never runs the wide check: sampo run's merge already runs the gates
- playbook Observability: signals worth having (fm playbooks show ops/observability)
- T-5485 [PERFORMANCE L, planned, 4 steps] One test budget for the machine: every automatic runner (the behind verify, a land's…
- decision 2026-11-05: [check: python3 plugin/tests/run.py test_models] A setting the user gives once is checked from every context Sampo runs in (login shell, hook, night…
- the similar finished task took 1 steps
- start here (files T-6441 touched): plugin/tests/test_builder_wide_check.py, plugin/lib/sampo/hooks.py
