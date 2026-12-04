---
id: T-6009
type: FEATURE
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T22:26:35Z
updated: 2026-11-27T22:51:13Z
asked: verbatim
inferred_deps: [T-3257, T-5900]
inferred_why: T-3257: named in its request; T-5900: named in its request
batched_in: T-6691
---
# Memory protection for the user's session: processes Sampo launches (lanes, test and…
## Raw request
> FEATURE: Memory protection for the user's session: processes Sampo launches (lanes, test and check workers) get a memory.high ceiling and a raised oom_score_adj, so a runaway test or a hundred agents is reclaimed or killed before the user's desktop
> CONTEXT: From brainstorm-catalogue-20261122 cluster S1 (grounding partial, value 3, effort M, risk med). Built: cgroup CPU measurement and idle priority for the session scope (cpu.py, T-3592, T-4988, T-4989), launch hold under 512 MB available memory (core.py host_strain at 1568, checked at launch only), kill-safety (killsafe.py, T-5900). Gap: a search of plugin, MASTER.md and docs/map finds no memory.high, MemoryHigh, MemoryMax or oom_score_adj; second way: the user session scope lists the memory controller and has writable memory.high and memory.max files, and the io controller is not delegated, so nice and ionice only for I/O. T-5447 recorded 63 queued check workers holding 2.6 GB. Duplicate search (memory, oom, ceiling, cgroup titles over open, done and archived) found only the CPU cap tasks (T-3257, captured, CPU only) and the launch-time hold.
> MUST: apply to Sampo-launched process groups only, never the user's own session or desktop; degrade to a no-op where cgroup v2 or the memory controller is not writable; settings configurable and shown in sampo doctor.
> DONE-WHEN: a test with a fake cgroup tree shows memory.high and oom_score_adj set for a launched lane and left alone when the controller is missing :: python3 plugin/tests/run.py test_cpu test_host_strain test_memory_guard
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a test with a fake cgroup tree shows memory.high and oom_score_adj set for a launched lane and left alone when the controller is missing — verify with `python3 plugin/tests/run.py test_memory test_run_memcap test_host_strain`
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
- 2026-11-26T01:50:28Z batched into T-6691
- 2026-11-26T15:33:48Z steer: 2026-11-25 22:34 a python3 grew to 39.6 GB anon RSS; the global OOM kill marked the session's tmux scope failed (oom-kill) and systemd stopped the whole scope: the lead session, a running land (train 2), the runner and a builder died, nothing resumed for 11 h. Same at 14:31 (kith, rustc). Scope widened: Sampo's long jobs (land --bg, run, ship) run in their own systemd --user service with MemoryMax and OOMPolicy=continue, outside the session scope; test workers get RLIMIT_AS and a raised oom_score_adj so a runaway test dies alone and its record names it
- 2026-11-26T15:33:48Z set priority=urgent, tier=M
- 2026-11-26T17:16:13Z split: the run.py per-class memory cap criterion moved to T-6926 (RLIMIT_DATA SAMPO_TEST_MEM_MB, oom_score_adj 500, no cores); sleep-mock sweep: 6 sites patch time.sleep with a bare mock beside a poll, all bounded by a counter or deadline except ShipNoWait's (fixed in T-6896)
- 2026-11-27T08:59:40Z scope: the test-worker memory cap is T-6926 (landed); this task keeps the session-scope memory.high and oom_score_adj only (brainstorm-catalogue-20261122 S1, reviewed 2026-11-27)
- 2026-11-27T19:00:56Z criterion 2 removed: a test worker over its memory cap dies alone: run.py sets RLIMIT_AS (configurable, default 6 GB) and oom_score_adj 500 in each worker, and the run record names the class and its peak RSS — verify with `python3 plugin/tests/run.py test_run_py -k MemoryCap`
- 2026-11-27T19:00:56Z criterion 1 removed: a land --bg, sampo run and a detached ship start in their own systemd --user unit (MemoryMax, OOMPolicy=continue) when systemd-run --user works, else today's setsid; the unit name is logged and sampo status shows it — verify with `python3 plugin/tests/run.py test_train test_run -k Detach`
- 2026-11-27T19:01:03Z criterion 1 verify: `python3 plugin/tests/run.py test_cpu test_host_strain test_memory_guard` → `python3 plugin/tests/run.py test_memory test_run_memcap test_host_strain`
- 2026-11-27T22:51:13Z DONE-WHEN verify superseded: the Raw request's test list named test_memory_guard, which does not exist; the criterion's verify (test_memory test_run_memcap test_host_strain) is the one to run
## Follow-ups captured
