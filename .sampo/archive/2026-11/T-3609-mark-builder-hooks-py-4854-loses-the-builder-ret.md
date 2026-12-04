---
id: T-3609
type: FIX
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/hooks.py, plugin/tests/test_builder_mark.py]
depends_on: []
source: self
created: 2026-11-07T04:29:59Z
updated: 2026-11-07T13:55:30Z
base: 05789586736ae7ea22d1724ba53efdec61331fd1
base_tree: 4f6024cba7f44e6cdc88d6f237ac67a5620df3e9
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-07T04:32:53Z
plan0_scope: []
lane_stop: merged 2026-11-07T11:11:21Z
verified: strong
---
# _mark_builder (hooks.py ~4854) loses the builder-return mark when the project lock is…
## Raw request
> FIX: _mark_builder (hooks.py ~4854) loses the builder-return mark when the project lock is busy: it takes the lock with LOCK_QUICK (1 s) and parses every brief under it; ~120 LockTimeout tracebacks in hooks.log, and a lost mark leaves builder_returned unset, so the builder cap and lane wait (lanes.py ~404, ~1737, live.py ~155) count a returned builder as live. Find the brief outside the lock, lock only to re-read and save that one brief, retry on timeout, log a one-line counted note instead of a traceback (self-improvement pass)
## Interpretation
Reading 1 (chosen): the mark must survive lock contention, so the lock covers only one brief's re-read and save, retried on a timeout; contention is a one-line counted note. Reading 2 (ruled out): only silence the traceback (catch LockTimeout, log a line): the mark would still be lost, and the lost mark is the defect (builder cap and lane wait count a returned builder as live).
## Assumptions (confidence)
## Acceptance criteria
- [x] a mark arriving while another process holds the project lock still lands, retries on timeout, and logs one counted line instead of a traceback — verify with `nice -n 10 python3 plugin/tests/run.py test_builder_mark`
- [x] the existing builder start/stop mark behaviour still holds — verify with `nice -n 10 python3 plugin/tests/run.py test_lanes.Lanes.test_a_builders_own_stop_frees_its_slot_while_the_launcher_lives`
## Non-goals
## Approach (options → choice → why)
1) do less: raise the lock wait from LOCK_QUICK to LOCK_SLOW. Fails if: every brief is still parsed under the lock, so it holds it longer for everyone and still times out under 8 lanes. 2) inline lock + find_brief + save with a retry loop. Likely outcome: works, but duplicates the read-modify-write T-3558 already wrapped. 3) use what exists: find the brief outside the lock, then cli.mutate (T-3558's lock-only-for-the-write helper: re-read one brief, apply, save, log, views after the lock) with 3 tries of its 5 s wait (15 s at most, in an async hook). Likely outcome: the lock holds for one brief; a no-op mark takes no lock. Choice 3 (85%): reuses the helper, shortest correct diff, contention becomes one counted hooks.log line.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: lock held by another process when the mark arrives
2. [x] find the brief outside the lock, mark it via cli.mutate with retries and a one-line note
3. [x] run the targeted tests and the existing builder-mark test
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_builder_mark` → ✗ exit 1 · Ran 3 tests in 25.2s (1 jobs, 16 at a time; slowest: BuilderMark 3s) / FAILED (1 classes: test_builder_mark.BuilderMark) [ran] [tree ac047184b909] [world 2f1906870a] (2026-11-07T04:33:46Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_builder_mark` → exit 0 · Ran 3 tests in 14.0s (1 jobs, 16 at a time; slowest: BuilderMark 3s) / OK [ran] [tree 9899ddb6c9c7] [world 2f1906870a] (2026-11-07T04:34:53Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_builder_mark test_lanes.Lanes.test_a_builders_own_stop_frees_its_slot_while_the_launcher_lives` → exit 0 · Ran 4 tests in 136.7s (2 jobs, 16 at a time; slowest: Lanes 3s, BuilderMark 3s) / OK [ran] [tree 9899ddb6c9c7] [world 2f1906870a] (2026-11-07T04:42:34Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 0e100b6ddf8e] (2026-11-07T13:54:59Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_builder_mark` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: BuilderMark 2s) / OK [ran] [tree 0e100b6ddf8e] [world 2f1906870a] (2026-11-07T13:55:09Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_lanes.Lanes.test_a_builders_own_stop_frees_its_slot_while_the_launcher_lives` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: Lanes 0s) / OK [ran] [tree 0e100b6ddf8e] [world 2f1906870a] (2026-11-07T13:55:09Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 0e100b6ddf8e] (2026-11-07T13:55:09Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 0e100b6ddf8e] (2026-11-07T13:55:09Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 0e100b6ddf8e] (2026-11-07T13:55:09Z)
## Log
- 2026-11-07T04:29:59Z created
- 2026-11-07T04:32:35Z planned: it has criteria and steps
- 2026-11-07T04:32:38Z lane: ~/.claude/foreman.lanes/T-3609 on foreman/T-3609
- 2026-11-07T04:32:53Z focused
- 2026-11-07T04:32:53Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T09:45:47Z focused
- 2026-11-07T11:11:21Z merged foreman/T-3609 in merge train
- 2026-11-07T13:54:59Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_builder_mark.py']
- 2026-11-07T13:54:59Z scope: widened at merge to the reviewed lane's own diff (509223c5a), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T13:55:26Z done
- 2026-11-07T13:55:29Z committed c8c293d60 (1 file)
- 2026-11-07T13:55:30Z lane removed: ~/.claude/foreman.lanes/T-3609; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3535 [FIX M, active, 3 steps] 139 hook errors swallowed in 24 h (122 in builders), the latest a LockTimeout on the…
- T-1453 [FIX S, done, 2 steps] Stop hook still judges the turn when the project lock is busy
- T-2797 [FIX M, done, 3 steps] Gates under machine load wait or stretch instead of failing: fm lane brief holds a new lane past 1.5 load per core, and fm task finish, fm …
- decision 2026-11-06: Sync is off until its export is cheap: every state write re-exported all ~3,300 briefs under the project lock (sync.export inside regen_views), so c…
- similar finished tasks took 2–3 steps
- start here (files T-1453 touched): plugin/lib/fmhooks.py, plugin/tests/test_hooks.py, CHANGELOG.md
## Measurements
project-lock hold per builder mark: 0.070 s -> 0.007 s median (old vs new code, 2,408 real briefs copied to a temp project, 6 runs each); marks lost to a busy lock: ~120 tracebacks in hooks.log -> retried
## Why not caught
the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Lessons
- Hook bookkeeping that parses every brief must do it before the lock and lock only for one brief's re-read and save, retrying on timeout, or a busy lock silently drops state that other code depends on.
## Plan gaps
- failed first: step 1 failing test: lock held by another process when the mark arrives
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/hooks.py
- plugin/tests/test_builder_mark.py
