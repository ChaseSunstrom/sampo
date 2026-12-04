---
id: T-3820
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T03:58:57Z
updated: 2026-11-08T17:52:06Z
base: 1c74379ca66e8f0ce23ec99efc855d26cbffbf6a
base_tree: 51740874556099898cd8f6a1d774fd753acc9cba
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-11-08T04:15:59Z
plan0_scope: []
lane_stop: merged 2026-11-08T05:25:55Z
lane_verified: 6d0b08310aac601fb92206d074f5ae4faae60b6e
verified: ok
unproven: [perf-typed]
---
# SessionStart's crash heal (T-3727) runs once per boot, not every session start: it lists and stats every tracked file each time, and SessionStart's CPU p95 rose ~1.5-1.8x since this morning (A/B bench, same load), which also turned the merge train's hook bench gate red
## Raw request
> SessionStart's crash heal (T-3727) runs once per boot, not every session start: it lists and stats every tracked file each time, and SessionStart's CPU p95 rose ~1.5-1.8x since this morning (A/B bench, same load), which also turned the merge train's hook bench gate red
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a second SessionStart in the same boot runs no heal; a new boot id runs it once — verify with `nice -n 10 python3 plugin/tests/run.py test_hooks -k heal_once_per_boot`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] boot-id marker around _heal_note's heal; test; A/B bench
## Resume here
## Docs impact
none: a hook internal
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_hooks.LockRetry` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: LockRetry 0s) / OK [ran] [tree 8005e5788dec] [world 3c28630d6b] (2026-11-08T04:17:40Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_hooks -k heal_once_per_boot` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: LockRetry 0s) / OK [ran] [tree 8005e5788dec] [world 3c28630d6b] (2026-11-08T04:17:41Z)
- (audit self) `diff read whole: the boot id is the kernel's, a reboot (the only thing T-3727 heals after) changes it; a heal with an unreadable HEAD copy writes no mark so it retries next session as before; no boot id file (non-Linux) heals every session as before; the mark lives in the isolated state dir in tests (checked no stray mark); two sessions starting together both heal, harmless` → no issues [tree 8005e5788dec] (2026-11-08T04:17:52Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_hooks -k heal_once_per_boot` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: LockRetry 0s) / OK [ran] [tree e8e8154ea2cd] [world 3c28630d6b] (2026-11-08T05:27:32Z)
- (audit self) `probe of the land's close (lane tip 95013075f)` → as recorded before the merge, after lane tip 95013075f [tree e8e8154ea2cd] (2026-11-08T05:27:32Z)
## Log
- 2026-11-08T03:58:57Z created
- 2026-11-08T04:15:53Z lane: ~/.claude/foreman.lanes/T-3820 on foreman/T-3820
- 2026-11-08T04:15:59Z focused
- 2026-11-08T04:15:59Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-11-08T05:25:55Z merged foreman/T-3820 in merge train
- 2026-11-08T05:27:28Z verified: the full suite is green on e40817720, which contains 6d0b08310
- 2026-11-08T05:27:36Z done
- 2026-11-08T05:28:20Z closed by hand without --commit at 05:3x (probing the land's hand-close failures while train 4 ran); its CHANGELOG line was taken back out so no train sees a dirty tree; after the land: sampo task finish T-3820 --commit with its title
- 2026-11-08T17:52:06Z lane removed: ~/.claude/foreman.lanes/T-3820
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-3814 [FIX S, active, 1 steps] fm doctor times hooks only on a calm machine (load under 0.5 per CPU, the SLO row's bar), so a merge train's doctor gate stops failing on…
- T-3727 [FIX M, active, 4 steps] Crash recovery. A reboot at 14:48 right after a merge train left 37 files the train had…
- decision 2026-11-05: merge speed order: T-3118 (bench only the hook path) first, the biggest cut; then T-3109 (closes yield to a waiting merge), T-3120 (closes reuse a g…
## Close fields
CHANGELOG: SessionStart restores crash-emptied files once per boot instead of listing and statting every tracked file at each session start, so a session start costs ~40% less (T-3820)
TITLE: SessionStart heals Sampo's checkout once per boot (T-3820)
LESSON: A recovery step for a rare event (a reboot) belongs behind a cheap key for that event (the boot id), not on every start.
NUMBERS: SessionStart p50 112 → 68 ms, 111 → 67 ms (bench_hooks --runs 10, main vs lane alternating, load 0.6 per core); p95 unchanged at the boot's first start, which still heals
DOCS: none: a hook internal
## Measurements
SessionStart p50 112 → 68 ms, 111 → 67 ms (bench_hooks --runs 10, main vs lane alternating, load 0.6 per core); p95 unchanged at the boot's first start, which still heals
## Lessons
- A recovery step for a rare event (a reboot) belongs behind a cheap key for that event (the boot id), not on every start.
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
