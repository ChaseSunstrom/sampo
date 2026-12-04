---
id: T-3997
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T19:59:32Z
updated: 2026-11-08T19:59:53Z
base: 5498b806bdcfd9aa9d7b962af305ed84ec201f01
base_tree: 277cafd61173dd05401c233efe35f65d178b31a5
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-08T19:59:34Z
plan0_scope: []
verified: strong
unproven: [perf-typed]
---
# Lift this session's CPU cap back to 100% (user 2026-11-08: 'you can have this console use 100% of the CPU again')
## Raw request
> Lift this session's CPU cap back to 100% (user 2026-11-08: 'you can have this console use 100% of the CPU again')
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the session scope has no CPU quota — verify with `systemctl --user show kitty-3423-0.scope -p CPUQuotaPerSecUSec`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] lift the cap and read the quota back
## Resume here
## Docs impact
none: a runtime setting
## Verification evidence
- (step 1) `systemctl --user show kitty-3423-0.scope -p CPUQuotaPerSecUSec` → exit 0 · CPUQuotaPerSecUSec=infinity [ran] [tree 277cafd61173] [world 3c28630d6b] (2026-11-08T19:59:45Z)
- (ac 1) `systemctl --user show kitty-3423-0.scope -p CPUQuotaPerSecUSec` → exit 0 · CPUQuotaPerSecUSec=infinity [ran] [tree 277cafd61173] [world 3c28630d6b] (2026-11-08T19:59:46Z)
- (ac 1) `systemctl --user show kitty-3423-0.scope -p CPUQuotaPerSecUSec` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T19:59:46Z [ran] [tree 277cafd61173] [world 3c28630d6b] (2026-11-08T19:59:51Z)
- (audit operator) `ran sampo cpu cap off at the user's request and read the scope's CPUQuotaPerSecUSec back as infinity` → the land, builders and their test runs get all 16 cores again; the 10 percent per 100 agents goal is unchanged [tree 277cafd61173] (2026-11-08T19:59:51Z)
- (audit self) `ran sampo cpu cap off at the user's request and read the scope's CPUQuotaPerSecUSec back as infinity` → no findings [tree 277cafd61173] (2026-11-08T19:59:51Z)
## Log
- 2026-11-08T19:59:32Z created
- 2026-11-08T19:59:34Z focused
- 2026-11-08T19:59:34Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-08T19:59:39Z guard authorization added: system
- 2026-11-08T19:59:53Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3595 [PERFORMANCE S, done, 1 steps] Lift this session's CPU ceiling again (user 2026-11-06 21:40: max out the CPU for now; 10% stays the goal of the efficiency work, n…
- T-3993 [PERFORMANCE S, done, 1 steps] Cap this Claude Code session's CPU at 25% of the machine (user 2026-11-08: 'can you cap this sessions CPU usage % to 25') — lesson:…
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- decision 2026-10-31: [cites: T-2132 review (edge MEDIUM)] fm find --rank's proof lift is up to 1.25x, capped at 0.98x the lowest unproven score of any more severe kind i…
- similar finished tasks took 1–1 steps
## Measurements
session CPU quota: 4 cores (CPUQuotaPerSecUSec=4s, T-3993) to none (CPUQuotaPerSecUSec=infinity), read back with systemctl --user show
