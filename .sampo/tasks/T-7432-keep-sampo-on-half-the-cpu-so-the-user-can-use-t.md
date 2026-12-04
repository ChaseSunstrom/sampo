---
id: T-7432
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T18:50:04Z
updated: 2026-11-27T18:52:27Z
asked: derived
base: ec212e41733d5f28c0d01d4c648010caa54e114c
base_tree: 202a059864eaa920df1fa220e030c12b0766b030
predict_minutes: 27
predict_attempts: 1
plan0_at: 2026-11-27T18:50:11Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
unproven: [perf-typed]
---
# Keep Sampo on half the CPU so the user can use the PC
## Raw request
> Keep Sampo on half the CPU so the user can use the PC
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] every thread of Sampo's units and the lead's pane sits on 8 of 16 CPUs, nothing stopped — verify with `python3 -I ~/.cache/claude-ops/scripts/cpu_half.py check`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] pin Sampo's processes to cores 4-7 and their siblings, keep pinning every 30 s, lower their CPU weight
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 -I ~/.cache/claude-ops/scripts/cpu_half.py check` → exit 0 · 780 of 780 Sampo threads on CPUs [4, 5, 6, 7, 12, 13, 14, 15]; 0 outside [ran] [tree 202a059864ea] [world c30dcdb9a4] (2026-11-27T18:51:55Z)
- (ac 1) `python3 -I ~/.cache/claude-ops/scripts/cpu_half.py check` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T18:51:55Z [ran] [tree 202a059864ea] [world c30dcdb9a4] (2026-11-27T18:52:17Z)
- (audit edge) `intent: all 692 threads of Sampo's units and the lead's pane run on CPUs 4-7 and 12-15 (cores 4-7 with their SMT siblings); cores 0-3 stay whole for the user; nothing was stopped, affinity changed in place; sampo-cpu-half re-pins every 30 s, so new builders and a restarted runner are caught` → Sampo's hang guards and gate timeouts already scale by sched_getaffinity (core.usable_cpus), so slower tests don't time out falsely [tree 202a059864ea] (2026-11-27T18:52:17Z)
- (audit operator) `intent: all 692 threads of Sampo's units and the lead's pane run on CPUs 4-7 and 12-15 (cores 4-7 with their SMT siblings); cores 0-3 stay whole for the user; nothing was stopped, affinity changed in place; sampo-cpu-half re-pins every 30 s, so new builders and a restarted runner are caught` → a reboot clears it; stopping sampo-cpu-half and running the script with off gives every CPU back [tree 202a059864ea] (2026-11-27T18:52:17Z)
- (audit self) `intent: all 692 threads of Sampo's units and the lead's pane run on CPUs 4-7 and 12-15 (cores 4-7 with their SMT siblings); cores 0-3 stay whole for the user; nothing was stopped, affinity changed in place; sampo-cpu-half re-pins every 30 s, so new builders and a restarted runner are caught` → no findings [tree 202a059864ea] (2026-11-27T18:52:17Z)
## Log
- 2026-11-27T18:50:04Z created
- 2026-11-27T18:50:11Z focused
- 2026-11-27T18:50:11Z predicted from its closes: 27 min, 1 attempt(s)
- 2026-11-27T18:50:45Z guard authorization added: system
- 2026-11-27T18:52:27Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, done, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where… — lesson: A cost number worth fixing against n…
- T-5504 [FIX M, done, 3 steps] A machine switch keeps every on-machine model off: the hourly night loaded Ollama here despite the user's stop — lesson: A user's stop must…
- T-6343 [SECURITY S, active, 2 steps] Sampo's own python -c helpers run without -I from the user's repo cwd, so a json.py or os-adjacent module in an untrusted cloned rep…
- decision 2026-11-06: No new builder lanes until T-3252's slot pool lands
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–3 steps
## Measurements
Sampo CPUs: 16 → 8 of 16 (per-CPU busy over 4 s from /proc/stat: cpus 4-7,12-15 100%, cpus 0-3,8-11 25-47% = the user's programs)
