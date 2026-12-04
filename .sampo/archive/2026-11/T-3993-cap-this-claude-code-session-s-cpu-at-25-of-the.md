---
id: T-3993
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T19:20:35Z
updated: 2026-11-08T19:21:19Z
base: 16fb5f3a3ce3c588094b6ce924932ca46014ba38
base_tree: 1d71620f15b1295f9f56f38f4c4cb0ffa2a31795
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-08T19:20:36Z
plan0_scope: []
verified: strong
unproven: [perf-typed]
---
# Cap this Claude Code session's CPU at 25% of the machine (user 2026-11-08: 'can you cap this sessions CPU usage % to 25')
## Raw request
> Cap this Claude Code session's CPU at 25% of the machine (user 2026-11-08: 'can you cap this sessions CPU usage % to 25')
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the session scope's CPU quota is 25% of the machine — verify with `sampo cpu show`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] sampo cpu cap 25 on the session's scope and confirm the quota
## Resume here
## Docs impact
none: a runtime setting
## Verification evidence
- (step 1) `systemctl --user show kitty-3423-0.scope -p CPUQuotaPerSecUSec` → exit 0 · CPUQuotaPerSecUSec=4s [ran] [tree 1d71620f15b1] [world 3c28630d6b] (2026-11-08T19:20:58Z)
- (ac 1) `sampo cpu show` → exit 0 · other                     0.02 cores / hooks                     0.01 cores [ran] [tree 1d71620f15b1] [world 3c28630d6b] (2026-11-08T19:21:17Z)
- (audit operator) `ran sampo cpu cap 25 at the user's request; read the scope's CPUQuotaPerSecUSec back` → the quota is on this terminal's scope, so the land, builders and their test runs share 4 of 16 cores; it lasts until the session ends; sampo cpu cap with a higher value lifts it [tree 1d71620f15b1] (2026-11-08T19:21:17Z)
- (audit self) `ran sampo cpu cap 25 at the user's request; read the scope's CPUQuotaPerSecUSec back` → no findings [tree 1d71620f15b1] (2026-11-08T19:21:17Z)
## Log
- 2026-11-08T19:20:35Z created
- 2026-11-08T19:20:36Z focused
- 2026-11-08T19:20:36Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-08T19:20:43Z guard authorization added: system
- 2026-11-08T19:21:19Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3592 [FEATURE M, done, 3 steps] PERFORMANCE target (user 2026-11-06): at most 10% of the machine's CPU across ~100… — lesson: When the guard checks a verb's argument t…
- research direction: Built 2026-11-08 (T-3839) from every message the user has typed on this machine (496, 2026-10-04 to 2026-11-08; about
- decision 2026-10-31: [cites: user steer 2026-10-31: (3) Don't stop or skip work for budget, pace or "optional work dropped": wait out real usage limits and resume where …
- similar past tasks were L: consider --tier L
## Measurements
session CPU quota: none (13.9 cores averaged over 10 min earlier) → 4 cores, CPUQuotaPerSecUSec=4s (systemctl --user show)
## Lessons
- A user CPU cap goes on the session scope, where every child it starts is counted
