---
id: T-4503
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-12T17:36:32Z
updated: 2026-11-12T17:37:16Z
base: 13ab82f10824271d2f1880f8267b95dbeddb41b7
base_tree: a97a04bb636f992c293c5ac3dec066d81ee65fdc
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-12T17:36:35Z
plan0_scope: []
verified: ok
---
# user 2026-11-12: cap this session's usage at 50% so the kith session has 50% as well
## Raw request
> user 2026-11-12: cap this session's usage at 50% so the kith session has 50% as well
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] this session's CPU quota is 50% of the machine — verify with `sampo cpu`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] sampo cpu cap 50
## Resume here
## Docs impact
none: a setting, no code
## Verification evidence
- (step 1) `sampo cpu show` → exit 0 · git                       0.07 cores / fm ui                     0.00 cores [ran] [tree a97a04bb636f] [world c30dcdb9a4] (2026-11-12T17:36:56Z)
- (step 1) `sampo cpu cap 50` → cap: 50% of the machine (CPUQuota=800% on the session's scope, until the session ends) [tree a97a04bb636f] (2026-11-12T17:37:05Z)
- (ac 1) `sampo cpu` → exit 0 · hooks                     0.12 cores / git                       0.07 cores [ran] [tree a97a04bb636f] [world c30dcdb9a4] (2026-11-12T17:37:10Z)
- (audit intent) `ran sampo cpu cap 50; sampo cpu show names the quota` → this session's scope holds a CPU quota of 800% of 1600%, half the machine [tree a97a04bb636f] (2026-11-12T17:37:10Z)
- (audit edge) `ran sampo cpu cap 50; sampo cpu show names the quota` → the cap lasts until the session ends and covers what this session starts; work started outside it (the other sessions) is not capped by it [tree a97a04bb636f] (2026-11-12T17:37:10Z)
- (audit self) `ran sampo cpu cap 50; sampo cpu show names the quota` → no findings [tree a97a04bb636f] (2026-11-12T17:37:10Z)
## Log
- 2026-11-12T17:36:32Z created
- 2026-11-12T17:36:35Z focused
- 2026-11-12T17:36:35Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-12T17:36:39Z guard authorization added: system
- 2026-11-12T17:37:16Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-3993 [PERFORMANCE S, done, 1 steps] Cap this Claude Code session's CPU at 25% of the machine (user 2026-11-08: 'can you cap this sessions CPU usage % to 25') — lesson:…
- T-3048 [FEATURE S, dropped, 0 steps] For this project only, drop the rule that holds work back or pauses/throttles it once…
- decision 2026-11-01: [cites: user steer 2026-10-31: don't stop or skip work for budget, pace or optional work dropped; wait out real usage limits and resume] [check: pyt…
- the similar finished task took 1 steps
## Lessons
- none: one existing verb
