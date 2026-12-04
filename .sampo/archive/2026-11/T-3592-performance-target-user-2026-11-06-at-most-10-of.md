---
id: T-3592
type: FEATURE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, MASTER.md, docs/map/files-lib-1.md, plugin/lib/fmcpu.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_cpu.py, plugin/tests/test_guard_cpu.py]
depends_on: []
source: user
created: 2026-11-07T03:30:39Z
updated: 2026-11-08T19:00:25Z
base: ea92b87d0370bacdf229376327995c54815e5946
base_tree: 37d6607cd993d1465815e73a1f144bb26d38ee2d
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T03:33:44Z
plan0_scope: []
lane_stop: merged 2026-11-07T09:19:06Z
lane_verified: 157c10de924839c1689a9afcdadfcdf44058af62
verified: strong
unproven: [docs, meaning]
---
# PERFORMANCE target (user 2026-11-06): at most 10% of the machine's CPU across ~100…
## Raw request
> PERFORMANCE target (user 2026-11-06): at most 10% of the machine's CPU across ~100 active subagents plus the merge queue; the PC must stay usable and never sit at 100%. Make it measurable: sampo cpu reads this session's cgroup cpu.stat (exact, short-lived processes included) and splits it by kind (tests, hooks, fm ui, git, builders' commands, Claude itself) from process sampling; a self-check warns when a 10-minute average passes the budget (default 10% of cores) and names the top consumer; a sampo verb sets and keeps a CPUQuota on the session scope (the T-3258 mechanism) so the ceiling holds while the efficiency work lands
## Interpretation
Reading 1 (chosen): measure and bound the session's CPU — sampo cpu reads the session scope's cgroup cpu.stat (exact, short-lived processes included) over a window as cores and % of the machine, with a best-effort split by kind from /proc sampling and the scope's cpu.max; a self-check warns when the 10-minute average passes the budget (default 10% of cores, sampo cpu budget PCT per project) naming the top consumer; sampo cpu cap PCT|off sets CPUQuota on the session scope (systemctl --user set-property --runtime), guarded as the system category, recorded so sampo cpu shows it. Reading 2 (ruled out): make the subagents and merge queue themselves use less CPU here — that is the efficiency work this meter measures; it lands as follow-up tasks once the meter names the top consumers.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo cpu reads a fake cgroup's cpu.stat over a window as cores and % of the machine, splits sampled processes by kind with the remainder unsampled, and shows cpu.max and the recorded cap — verify with `nice -n 10 python3 plugin/tests/run.py test_cpu`
- [x] the self-check reports how far over the 10-minute goal (default 10% of cores, project setting) the session is, naming the top consumer, as information only; quiet under it or with under 10 minutes of samples — verify with `nice -n 10 python3 plugin/tests/run.py test_cpu test_selfcheck`
- [x] sampo cpu cap PCT/off (optional, off by default) calls systemctl --user set-property --runtime on the session scope (fake systemctl), records it, refuses off-systemd; the guard files sampo cpu cap under system — verify with `nice -n 10 python3 plugin/tests/run.py test_cpu test_guard_cpu`
## Non-goals
Cutting the merge queue's or subagents' own CPU (the follow-up efficiency work this meter guides). 'The PC must stay usable and never sit at 100%': held by sampo cpu cap on the session scope, not proven by a test here. Reapplying a cap on a new session's scope (a later task if wanted).
## Approach (options → choice → why)
1) use what exists: the hand-run systemctl set-property (T-3258) and ps/top — likely outcome: a cap holds but nothing measures the session or warns; fails if the user must read top. 2) do less: only sampo cpu cap — fails if: no number shows whether the 10% target is met. 3) per-process accounting alone (sample /proc) — fails if: short-lived hooks and tests, the bulk, are missed. 4) cgroup cpu.stat for the exact total + /proc sampling of the scope's pids for the split, remainder shown as unsampled — likely outcome: exact total, honest split, no daemon. 5) a background sampler daemon — fails if: it is a new always-on CPU cost, against the goal. Choice 4 (85%): exact and cheap; new module sampo/cpu.py; the self-check appends (ts, usage_usec) to a small rolling file per scope and compares with the sample at least 10 min old, scanning processes only when over budget. The guard flags sampo cpu cap like sampo serve (category system), so the verb runs only on the normal grant; the guard's systemctl rules stay as they are.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmexam.py; past FIXes T-1817, T-1828, T-1839, T-1865, T-1886.
## Execution prompt
## Steps
1. [x] failing tests: meter, self-check, cap with fake cgroup and fake systemctl, guard row
2. [x] sampo/cpu.py meter + split + cap + budget, cli verb, selfcheck CHECKS += line, guard row
3. [x] docs: MASTER.md + files-lib map bullet; real reading on this machine
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_cpu test_guard_cpu` → ✗ exit 1 · Ran 2 tests in 40.2s (3 jobs, 16 at a time; slowest: CpuCap 0s, Checks 0s, loader._FailedTest 0s) / FAILED (2 classes: unittest.loader._FailedTest, test_guard_cpu.CpuCap) [ran] [tree 1fd5c898f7be] [world 2f1906870a] (2026-11-07T03:39:47Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_cpu test_guard_cpu test_selfcheck test_guard_sampo` → exit 0 · Ran 23 tests in 2.3s (6 jobs, 16 at a time; slowest: SameAsFm 2s, SelfCheck 1s, Meter 0s) / OK [ran] [tree 85019fb2e37d] [world 2f1906870a] (2026-11-07T03:43:40Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_doctor test_help test_which` → exit 0 · Ran 163 tests in 7.4s (73 jobs, 16 at a time; slowest: ViewsRepair 7s, Shelves 5s, LockProbe 5s) / OK [ran] [tree 85019fb2e37d] [world 2f1906870a] (2026-11-07T03:43:48Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_cpu test_guard_cpu` → exit 0 · Ran 7 tests in 0.8s (4 jobs, 16 at a time; slowest: Meter 0s, Cap 0s, CpuCap 0s) / OK [ran] [tree 85019fb2e37d] [world 2f1906870a] (2026-11-07T03:43:56Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_cpu test_guard_cpu test_selfcheck test_guard_sampo` → exit 0 · Ran 24 tests in 15.4s (6 jobs, 16 at a time; slowest: SameAsFm 3s, SelfCheck 2s, Meter 1s) / OK [ran] [tree decd461dd38b] [world 2f1906870a] (2026-11-07T03:48:34Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree aaca2e4fe96c] (2026-11-07T15:35:24Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 7 tests in 0.8s (3 jobs, 16 at a time; slowest: Meter 0s, Cap 0s, Checks 0s) / OK [ran] [tree aaca2e4fe96c] [world 2f1906870a] (2026-11-07T15:35:31Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_cpu test_selfcheck` → exit 0 · Ran 15 tests in 1.4s (4 jobs, 16 at a time; slowest: SelfCheck 1s, Meter 0s, Cap 0s) / OK [ran] [tree aaca2e4fe96c] [world 2f1906870a] (2026-11-07T15:35:31Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py test_cpu test_guard_cpu` → exit 0 · Ran 8 tests in 0.8s (4 jobs, 16 at a time; slowest: Meter 0s, Cap 0s, CpuCap 0s) / OK [ran] [tree aaca2e4fe96c] [world 2f1906870a] (2026-11-07T15:35:31Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree aaca2e4fe96c] (2026-11-07T15:35:31Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree aaca2e4fe96c] (2026-11-07T15:35:31Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree aaca2e4fe96c] (2026-11-07T15:35:31Z)
## Log
- 2026-11-07T03:30:39Z created
- 2026-11-07T03:33:04Z planned: it has criteria and steps
- 2026-11-07T03:33:21Z lane: ~/.claude/foreman.lanes/T-3592 on foreman/T-3592
- 2026-11-07T03:33:43Z focused
- 2026-11-07T03:33:44Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T03:36:25Z steer (user 21:40): 10% of the machine is the goal efficiency work is measured against, not a limit; the self-check reports how far over the goal the 10-min average is and names the top consumer, never throttles; sampo cpu cap stays optional, off by default (only for a user who asks for a ceiling).
- 2026-11-07T03:37:28Z criterion 2 text: the self-check warns past the 10-minute budget (default 10% of cores, project setting) naming the top consumer, and stays quiet under it or with under 10 minutes of samples → the self-check reports how far over the 10-minute goal (default 10% of cores, project setting) the session is, naming the top consumer, as information only; quiet under it or with under 10 minutes of samples
- 2026-11-07T03:37:29Z criterion 3 text: sampo cpu cap PCT/off calls systemctl --user set-property --runtime on the session scope (fake systemctl), records it, refuses off-systemd; the guard files sampo cpu cap under system → sampo cpu cap PCT/off (optional, off by default) calls systemctl --user set-property --runtime on the session scope (fake systemctl), records it, refuses off-systemd; the guard files sampo cpu cap under system
- 2026-11-07T06:30:41Z focused
- 2026-11-07T08:40:13Z focused
- 2026-11-07T09:19:06Z merged foreman/T-3592 in merge train
- 2026-11-07T09:38:35Z verified: the full suite is green on 157c10de9
- 2026-11-07T15:35:23Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'MASTER.md', 'docs/map/files-lib-1.md', 'plugin/lib/fmcpu.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/tests/test_cpu.py', 'plugin/tests/test_guard_cpu.py']
- 2026-11-07T15:35:23Z scope: widened at merge to the reviewed lane's own diff (157c10de9), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T15:35:49Z done
- 2026-11-07T15:35:52Z committed 2ebe760c3 (1 file)
- 2026-11-07T15:35:53Z lane removed: ~/.claude/foreman.lanes/T-3592; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3591 [PERFORMANCE S, done, 1 steps] Cap this session's CPU at 25% now (user 2026-11-06: max 10% target, PC unusable at 100%); lower toward 10% as the efficiency fixes …
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
- similar finished tasks took 1–4 steps
## Measurements
session CPU (10 s window): 2.51 cores = 15.7% of 16 cores, no cap (Claude itself 1.08, tests 0.88, fm ui 0.19, short-lived under Claude 0.13, hooks 0.10, unsampled 0.07)
## Lessons
- When the guard checks a verb's argument that must match a whole word, refuse that word anywhere after the verb, plus any word the shell fills in, instead of copying the argument parser.
## Plan gaps
- failed first: step 1 failing tests: meter, self-check, cap with fake cgroup and fake systemctl, guard row
## Files touched
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-1.md
- plugin/lib/fmcpu.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/cpu.py
- plugin/lib/sampo/selfcheck.py
- plugin/tests/test_cpu.py
- plugin/tests/test_guard_cpu.py
## Outcome
verb:cpu

Read it: sampo outcomes --silent
