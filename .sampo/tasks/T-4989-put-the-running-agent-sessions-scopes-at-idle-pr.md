---
id: T-4989
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T17:26:25Z
updated: 2026-11-18T17:31:13Z
base: 63e4ad8b3f7c173ee17f00d40e8228122b37f760
base_tree: 5f7e2d8a0db7106352790f8f944ec247eb991096
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-18T17:26:27Z
plan0_scope: []
verified: strong
unproven: [perf-typed]
---
# Put the running agent sessions' scopes at idle priority through systemd and measure a user program's share
## Raw request
> Put the running agent sessions' scopes at idle priority through systemd and measure a user program's share
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a plain user program in its own scope gets 90%+ of the CPU it asks for under agent load — verify with `systemd-run --user --scope -q python3 /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/cpuprobe.py 16 5`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] systemctl set-property CPUWeight=idle on the live Claude scopes, then the probe
## Resume here
## Docs impact
## Verification evidence
- (step 1) `systemd-run --user --scope -q python3 /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/cpuprobe.py 16 5` → exit 0 · 16 procs x 5s: got 74.1 of 80.0 cpu-s = 93%; load 26.7 [ran] [tree 5f7e2d8a0db7] [world c30dcdb9a4] (2026-11-18T17:26:58Z)
- (ac 1) `systemd-run --user --scope -q python3 /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/cpuprobe.py 16 5` → exit 0 · reused: the same command passed on this tree and world at 2026-11-18T17:26:58Z [ran] [tree 5f7e2d8a0db7] [world c30dcdb9a4] (2026-11-18T17:31:08Z)
- (audit edge) `self: read systemctl show CPUWeight=idle back on each of the three live tmux Claude scopes; the probe ran in its own transient scope under app.slice, a sibling of those scopes, so it measures what the user's apps get` → the change is --runtime only, gone when each scope ends; new sessions get it from T-4988's session start [tree 5f7e2d8a0db7] (2026-11-18T17:31:08Z)
- (audit self) `self: read systemctl show CPUWeight=idle back on each of the three live tmux Claude scopes; the probe ran in its own transient scope under app.slice, a sibling of those scopes, so it measures what the user's apps get` → no findings [tree 5f7e2d8a0db7] (2026-11-18T17:31:08Z)
## Log
- 2026-11-18T17:26:25Z created
- 2026-11-18T17:26:27Z focused
- 2026-11-18T17:26:27Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-18T17:26:32Z guard authorization added: system
- 2026-11-18T17:26:32Z split from T-4988 (lane-held): the guard reads this session's main-checkout task for Bash grants, so the live systemd changes and the probe run under this one
- 2026-11-18T17:26:41Z criterion 1 verify: `python3 -c 'print(1)'` → `systemd-run --user --scope -q python3 /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/cpuprobe.py 16 5`
- 2026-11-18T17:31:13Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4988 [PERFORMANCE M, active, 2 steps] Agents' tests and builds yield the CPU to the user's own programs (user: limit the tests so everything else is usable): Claude se…
- T-4789 [PERFORMANCE M, done, 1 steps] PERF: fair test slots (T-4688) cut the runs that gate everything to a crawl when several… — lesson: before reporting a scheduler ch…
- T-3614 [PERFORMANCE M, done, 4 steps] PERFORMANCE (merge latency, user 2026-11-06: why is merging so slow): the merge train's… — lesson: A shared pool with no waiting or…
- decision 2026-10-21: T-1298: refusals for programs the guard couldn't read drop the --allow system route instead of keeping it
- similar past tasks were M: consider --tier M
## Measurements
a plain user program's CPU share beside the agents' tests: 55% → 93% (16 procs x 5 s in a systemd-run --user --scope, load 19.5 before, 26.7 after)
