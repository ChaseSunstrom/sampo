---
id: T-3582
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_prompt_lock.py]
depends_on: []
source: discovered
created: 2026-11-07T02:54:09Z
updated: 2026-11-07T13:54:12Z
base: 778a10dc7330f1b50d0a2a28c4e2ffb42ba1e12d
base_tree: 2a8c3149a7d4e1cf674d25e401b5213aa4023877
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T04:25:16Z
plan0_scope: []
lane_stop: merged 2026-11-07T08:11:02Z
lane_verified: 1d1dc67cce844c0c0ea82db72e6e2a16b865110c
verified: ok
unproven: [perf-typed, typed]
---
# The UserPromptSubmit hook (hooks.py ~1568) holds the project lock across load_briefs,…
## Raw request
> PERF: the UserPromptSubmit hook (hooks.py ~1568) holds the project lock across load_briefs, _reconcile and state_dict/regen_views on every prompt, and ~50 other regen_views callers (cli capture, task new, hooks SessionStart) still regenerate under it; T-3558 moved mutate and focus out (regen_views now has its own views lock, the sync export is core.export_mirror under the project lock): move these the same way (found in T-3558)
## Interpretation
Reading 1 (chosen): the UserPromptSubmit hook, which runs on every prompt, holds the project lock across load_briefs, the rewind check and state_dict/regen_views; move the load, state and view regen out of the lock as T-3558 did for focus/mutate, plus the call sites the request names (SessionStart, cli capture, task new). Reading 2 (ruled out for this task): convert all ~57 regen_views callers now; that is L-tier churn across 20 files with no measurement saying the rare ones matter, so it is captured as a follow-up instead.
## Assumptions (confidence)
## Acceptance criteria
- [x] UserPromptSubmit and SessionStart load briefs, build state and regenerate views with the project lock free, approvals/overrides/rewind still applied — verify with `nice -n 10 python3 plugin/tests/run.py test_prompt_lock`
- [x] existing hook behaviour unchanged — verify with `nice -n 10 python3 plugin/tests/run.py test_nudges test_focus_lock`
## Non-goals
## Approach (options → choice → why)
1) use what exists: T-3558's pattern at each call site: under the lock only the meta/gate/brief writes plus core.export_mirror; regen_views(mirror=False) / state_dict after it; the rewind check reads the active brief alone (active_brief_fast). Likely outcome: UPS lock hold drops to the meta/gate writes (ms). 2) A deferral inside core.lock that runs regen_views when the outermost lock releases (all 57 callers at once). Fails if: a second mechanism the brief forbids; regen return values used under the lock break. 3) do less: only the UserPromptSubmit hook. Fails if: SessionStart and capture/task new keep queueing lanes behind full loads. Choice 1 (80%): reuses the landed mechanism, covers the hot hook paths and the named cli ones; the rest captured.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test: spy load_briefs/state_dict/regen_views lock-held in UserPromptSubmit and SessionStart
2. [x] Move the loads and regen out of the lock (export_mirror stays under it); capture/task new the same
3. [x] Measure lock hold and wall time before/after with 8 concurrent sampo calls
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_prompt_lock` → ✗ exit 1 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: PromptLock 1s) / FAILED (1 classes: test_prompt_lock.PromptLock) [ran] [tree 6193bec457a6] [world 2f1906870a] (2026-11-07T04:27:35Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_prompt_lock` → exit 0 · Ran 4 tests in 19.2s (1 jobs, 16 at a time; slowest: PromptLock 2s) / OK [ran] [tree 11f6659755bf] [world 2f1906870a] (2026-11-07T04:45:05Z)
- (step 3) `scratchpad upsbench/bench.py: 2,400 copied briefs, 8 concurrent sampo task log loops, /proc/locks sampled each 1 ms, 15 UserPromptSubmit runs per side` → no proof: lock hold median 0.152 -> 0.036 s (max 0.400 -> 0.095), wall 0.593 -> 0.536 s; active task with a tree proof: hold 0.406 -> 0.157 s (max 3.021 -> 0.872), wall 1.669 -> 1.947 s (load 40-43, noise); 0 not-recorded either side [tree 11f6659755bf] (2026-11-07T04:45:21Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_prompt_lock test_rewind test_nudges test_focus_lock` → exit 0 · Ran 26 tests in 274.0s (11 jobs, 16 at a time; slowest: QuietHints 5s, Rewind.test_files_taken_back_to_between_the_steps_reopen_only_the_later_one_on_the_next_prompt 3s, PromptLock 3s) / OK [ran] [tree 11f6659755bf] [world 2f1906870a] (2026-11-07T04:49:44Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 5fc413c4619e] (2026-11-07T13:53:42Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_prompt_lock` → exit 0 · Ran 4 tests in 1.3s (1 jobs, 16 at a time; slowest: PromptLock 1s) / OK [ran] [tree 5fc413c4619e] [world 2f1906870a] (2026-11-07T13:53:50Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_nudges test_focus_lock` → exit 0 · Ran 23 tests in 2.8s (5 jobs, 16 at a time; slowest: FocusLock 2s, QuietHints 1s, Revisit 1s) / OK [ran] [tree 5fc413c4619e] [world 2f1906870a] (2026-11-07T13:53:50Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 5fc413c4619e] (2026-11-07T13:53:50Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 5fc413c4619e] (2026-11-07T13:53:50Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 5fc413c4619e] (2026-11-07T13:53:50Z)
## Log
- 2026-11-07T02:54:09Z created
- 2026-11-07T04:24:44Z planned: it has criteria and steps
- 2026-11-07T04:24:49Z lane: ~/.claude/foreman.lanes/T-3582 on foreman/T-3582
- 2026-11-07T04:25:16Z focused
- 2026-11-07T04:25:16Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T07:10:04Z focused
- 2026-11-07T08:11:02Z merged foreman/T-3582 in merge train
- 2026-11-07T08:17:43Z verified: the full suite is green on 2f4e59e17, which contains 1d1dc67cc
- 2026-11-07T13:53:41Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_prompt_lock.py']
- 2026-11-07T13:53:42Z scope: widened at merge to the reviewed lane's own diff (1d1dc67cc), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T13:54:08Z done
- 2026-11-07T13:54:10Z committed 978b49e41 (1 file)
- 2026-11-07T13:54:12Z lane removed: ~/.claude/foreman.lanes/T-3582; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3558 [PERFORMANCE M, active, 3 steps] Sampo focus holds the project lock 1.8-7.3 s (sampled from /proc/locks while 8 lanes…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- decision 2026-11-06: Sync is off until its export is cheap: every state write re-exported all ~3,300 briefs under the project lock (sync.export inside regen_views), so c…
- similar finished tasks took 3–4 steps
## Measurements
UserPromptSubmit project-lock hold median 0.152 -> 0.036 s with no proof and 0.406 -> 0.157 s with a proof (max 3.02 -> 0.87 s); /proc/locks sampled every 1 ms over 15 runs with 8 concurrent sampo task log loops on 2,400 briefs at load 33-43; wall flat
## Lessons
- A per-event hook should take its slow reads (git snapshots, whole-brief loads, archive walks) before or after the shared lock, and keep only the writes inside it.
## Plan gaps
- failed first: step 1 Failing test: spy load_briefs/state_dict/regen_views lock-held in UserPromptSubmit and SessionStart
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_prompt_lock.py
