---
id: T-4011
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T23:09:38Z
updated: 2026-11-08T23:09:56Z
base: 3ea1d1592969744e5f531229af6e950eef3b2ed4
base_tree: d35440978ebc64dc4f67580bbe4ebd4ecb1cae94
predict_minutes: 1
predict_attempts: 1
plan0_at: 2026-11-08T23:09:39Z
plan0_scope: []
verified: ok
---
# Cap this Claude Code session's CPU at 25% of the machine again (CPUQuota=400% on its scope, runtime only)
## Raw request
> Cap this Claude Code session's CPU at 25% of the machine again (CPUQuota=400% on its scope, runtime only)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the session scope's CPUQuotaPerSecUSec is 4s — verify with `systemctl --user show kitty-3423-0.scope -p CPUQuotaPerSecUSec | grep -q =4s`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] set CPUQuota=400% on the session scope with --runtime
## Resume here
## Docs impact
none: a runtime setting on this machine, no repo change
## Verification evidence
- (ac 1) `systemctl --user show kitty-3423-0.scope -p CPUQuotaPerSecUSec | grep -q =4s` → exit 0 · (no output) [ran] [tree d35440978ebc] [world 3c28630d6b] (2026-11-08T23:09:52Z)
- (step 1) `systemctl --user show kitty-3423-0.scope -p CPUQuotaPerSecUSec` → exit 0 · CPUQuotaPerSecUSec=4s [ran] [tree d35440978ebc] [world 3c28630d6b] (2026-11-08T23:09:52Z)
- (audit self) `self: one runtime property on this session's own scope; resets when the scope ends or the machine reboots` → no findings [tree d35440978ebc] (2026-11-08T23:09:52Z)
## Log
- 2026-11-08T23:09:38Z created
- 2026-11-08T23:09:39Z focused
- 2026-11-08T23:09:39Z predicted from its closes: 1 min, 1 attempt(s)
- 2026-11-08T23:09:44Z guard authorization added: system
- 2026-11-08T23:09:56Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3592 [FEATURE M, done, 3 steps] PERFORMANCE target (user 2026-11-06): at most 10% of the machine's CPU across ~100… — lesson: When the guard checks a verb's argument t…
- T-3258 [FEATURE S, done, 1 steps] Cap Sampo's CPU at 50%: this session's scope (Claude, builders, tests, generators) limited to 8 of 16 CPUs now; a sampo verb that sets …
- T-3993 [PERFORMANCE S, done, 1 steps] Cap this Claude Code session's CPU at 25% of the machine (user 2026-11-08: 'can you cap this sessions CPU usage % to 25') — lesson:…
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
## Lessons
- The CPU cap is a runtime property of the session scope (kitty-NNNN-0.scope): CPUQuota=400% is 25% of 16 cores, set with --runtime so a reboot clears it
