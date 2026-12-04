---
id: T-7749
type: PERFORMANCE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-28T20:07:03Z
updated: 2026-11-28T21:37:10Z
asked: derived
base: 49d6a50c66bf153e961e67957c058487a7553e5f
base_tree: deff0bf7e3b6aac486d084f158b5ecacff73d694
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-28T20:07:05Z
plan0_scope: []
---
# Cap the lead session's scope at half the machine's CPU (user ask)
## Raw request
> Cap the lead session's scope at half the machine's CPU (user ask)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the session scope's cpu.max reads 480000 100000 (30% of 16 CPUs) — verify with `cat /sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/tmux-spawn-089d0faa-06f9-495e-a6be-bc0dec436148.scope/cpu.max`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] set CPUQuota=800% on the scope
## Resume here
<!-- auto -->
- 2026-11-28T21:34:13Z steps 1/1 done
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: ~/.cache/claude-ops/scripts/uncap_pipeline.sh
## Docs impact
## Verification evidence
- (step 1) `cat /sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/tmux-spawn-089d0faa-06f9-495e-a6be-bc0dec436148.scope/cpu.max` → exit 0 · 800000 100000 [ran] [tree deff0bf7e3b6] [world c30dcdb9a4] (2026-11-28T20:07:55Z)
- (step 1) `cat /sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/tmux-spawn-089d0faa-06f9-495e-a6be-bc0dec436148.scope/cpu.max` → exit 0 · 480000 100000 [ran] [tree deff0bf7e3b6] [world c30dcdb9a4] (2026-11-28T20:24:36Z)
## Log
- 2026-11-28T20:07:03Z created
- 2026-11-28T20:07:05Z focused
- 2026-11-28T20:07:05Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-28T20:07:27Z guard authorization added: system
- 2026-11-28T20:24:30Z criterion 1 text: the session scope's cpu.max reads 800000 100000 → the session scope's cpu.max reads 480000 100000 (30% of 16 CPUs)
- 2026-11-28T20:24:35Z steer: cap at 30% (CPUQuota=480%, 4.8 of 16 CPUs), lowered from 50%
- 2026-11-28T21:33:55Z guard authorization added: system
- 2026-11-28T21:37:00Z steer: user asked to remove the CPU cap on this session (2026-11-28 15:37); CPUQuota cleared, cpu.max reads 'max 100000'. Land, ship and verify had been moved to sampo-pipeline.scope (CPUWeight 20, no quota) after they were found running capped.
- 2026-11-28T21:37:10Z dropped: superseded: the user asked to remove the cap (15:37); the quota is cleared (cpu.max 'max 100000', CPUQuotaPerSecUSec=infinity). Background lands/ships/verifies inherit the starting session's cgroup quota: captured separately
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3993 [PERFORMANCE S, done, 1 steps] Cap this Claude Code session's CPU at 25% of the machine (user 2026-11-08: 'can you cap this sessions CPU usage % to 25') — lesson:…
- T-4011 [CLEAN S, done, 1 steps] Cap this Claude Code session's CPU at 25% of the machine again (CPUQuota=400% on its scope, runtime only) — lesson: The CPU cap is a runt…
- T-6342 [PERFORMANCE M, blocked, 3 steps] Lead context cuts, part 2 of T-6310: lower the skill_body budget to 2600 bytes by splitting the nine bodies over it (design-extr…
- decision 2026-11-25: [costly] Lead compaction window back to Sampo's own 200k at 70% (was the user's 400k at 75%, set on purpose 2026-10-30 as 1M): the lead re-read 193k…
