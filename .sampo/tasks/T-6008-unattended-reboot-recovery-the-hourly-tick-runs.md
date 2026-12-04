---
id: T-6008
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T22:26:35Z
updated: 2026-11-26T01:50:28Z
asked: verbatim
inferred_deps: [T-0798]
inferred_why: T-0798: named in its request
batched_in: T-6691
---
# Unattended reboot recovery: the hourly tick runs the safe subset of sampo recover itself…
## Raw request
> FEATURE: Unattended reboot recovery: the hourly tick runs the safe subset of sampo recover itself after a reboot, so a land and lanes the reboot killed come back with no session open
> CONTEXT: From brainstorm-catalogue-20261122 cluster R1 (grounding partial, value 4, effort M, risk med). Built: recover.py journals running jobs and detects a new boot id (T-3928), hooks.py:1171 calls recover.note only at SessionStart, restart-safe land and durable close (T-5873, T-5932), resume brief (T-5684). Gap: T-3928's own non-goal is 'no automatic job restart without a session', and night.py tick (line 450, the only unattended trigger, run by the hourly timer unit) never calls recover, so after a reboot with no session open the land and the lanes stay down. Related and deferred: T-0798 (blackstart, waited on an incident; two reboots killed a land and builders in one day). Duplicate search over open, done and archived task titles found no unattended-recovery task.
> MUST: restart only idempotent journalled jobs (a land, a train); never relaunch a builder or touch the user's own processes; respect sampo pause and drive off; at most one recovery per boot id; log what ran so a later sampo recover reports it.
> DONE-WHEN: a test with a fake boot id and a journal holding an interrupted land shows the tick restarting it once, a second tick doing nothing, and sampo pause blocking it :: python3 plugin/tests/run.py test_recover test_night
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
- 2026-11-22T22:26:35Z created
- 2026-11-25T12:31:15Z steer (user 2026-11-25): builders relaunch too, headless, via T-6387; this task's tick calls that recovery
- 2026-11-26T01:50:28Z batched into T-6691
## Follow-ups captured
