---
id: T-7409
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T17:26:43Z
updated: 2026-11-27T18:49:50Z
asked: derived
base: ec1608f76b1c9e41e6d33b64f3cc7105b6d787ae
base_tree: 96c64e9dd6ed46f9cdb2fbbe56f50b5a93ee1d3a
predict_minutes: 27
predict_attempts: 1
plan0_at: 2026-11-27T17:26:47Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
unproven: [perf-typed]
---
# Runner 32 wide, restarted onto T-7386's code
## Raw request
> Runner 32 wide, restarted onto T-7386's code
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the runner unit runs with --parallel 32 — verify with `grep -q -- '--parallel 32' /run/user/1000/systemd/transient/sampo-run-foreman.service`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] when 91443c561 is on foreman/build, stop the 16-wide unit and start it again under systemd-run --user with --parallel 32
## Resume here
<!-- auto -->
- 2026-11-27T18:45:46Z step 1/1: when 91443c561 is on foreman/build, stop the 16-wide unit and start it again under systemd-run --user with --parallel 32
- git: foreman/build; 0 uncommitted
## Docs impact
## Verification evidence
- (step 1) `systemctl --user show sampo-run-foreman -p ExecStart -p ActiveEnterTimestamp --no-pager` → exit 0 · ActiveEnterTimestamp=Fri 2026-11-27 12:46:35 CST / ExecStart={ path=~/.local/bin/sampo ; argv[]=~/.local/bin/sampo run -p foreman-4a056f --parallel 32 --wait 24 ; ignore_errors=no ; start_time=[Fri 2026-11-27 12:46:35 CST] ; stop_time=[n/a] ; pid=1609292 ; code=(null) ; status=0/0 } [ran] [tree 202a059864ea] [world c30dcdb9a4] (2026-11-27T18:49:21Z)
- (ac 1) `grep -q -- '--parallel 32' /run/user/1000/systemd/transient/sampo-run-foreman.service` → exit 0 · (no output) [ran] [tree 202a059864ea] [world c30dcdb9a4] (2026-11-27T18:49:46Z)
- (audit edge) `intent: the runner unit restarted at 12:46:35 after 91443c561 reached foreman/build, ExecStart shows --parallel 32` → no builder lost; the restart job waited for the merge before stopping the old unit [tree 202a059864ea] (2026-11-27T18:49:46Z)
- (audit self) `intent: the runner unit restarted at 12:46:35 after 91443c561 reached foreman/build, ExecStart shows --parallel 32` → no findings [tree 202a059864ea] (2026-11-27T18:49:46Z)
## Log
- 2026-11-27T17:26:43Z created
- 2026-11-27T17:26:47Z focused
- 2026-11-27T17:26:47Z predicted from its closes: 27 min, 1 attempt(s)
- 2026-11-27T17:26:53Z guard authorization added: system
- 2026-11-27T17:27:02Z criterion 1 verify: `systemctl --user show sampo-run-foreman.service -p ExecStart | grep -q -- '--parallel 32'` → `grep -q -- '--parallel 32' /run/user/1000/systemd/transient/sampo-run-foreman.service`
- 2026-11-27T18:49:50Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5199 [FEATURE S, done, 2 steps] The mail monitor runs new code without a restart
- T-7061 [FEATURE S, done, 3 steps] Sentinel service and remedies: sampo sentinel --service on|off|status installs an enabled user unit (Restart=always, survives reboot) r…
- T-6441 [FIX S, done, 1 steps] A headless runner worker (FOREMAN_DRIVE_TASK) in a lane never runs the wide check: sampo run's merge already runs the gates
- decision 2026-11-27: [confidence: 80%] T-3935: the seeded verb proposals (run_land, train_after_land, switch_train, sync_jarvis, restart_ops) are not a product-wide tabl…
- similar finished tasks took 1–3 steps
- start here (files T-5199 touched): plugin/tests/test_bus_watch_reexec.py, plugin/lib/sampo/bus.py
## Measurements
runner width: 16 → 32 builder slots (systemctl show ExecStart)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
