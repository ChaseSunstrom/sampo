---
id: T-7853
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/shadow.py, plugin/tests/test_local_shadow.py]
depends_on: [T-7834]
source: discovered
created: 2026-11-29T03:54:36Z
updated: 2026-11-29T14:16:43Z
asked: derived
plan_verify: [python -m pytest plugin/tests/test_local_shadow.py -q, python -m pytest plugin/tests/test_localruns.py -q, python -m pytest plugin/tests/test_local_builder_resume.py -q]
base: 0fca19b1fcbe1f99225a92a5f60d242f394c767e
base_tree: 046abe56f4c00a8f4d9b122cbd84228103ebc7ca
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T12:55:30Z
plan0_scope: [plugin/lib/sampo/shadow.py, plugin/tests/test_local_shadow.py]
builder_model: haiku
review_tree: 61712da08652
changes_asked: a89bffb743fc37423
changes_asked_at: 2026-11-29T13:06:00Z
changes_asked_tree: 105e420f3f12
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-29T13:28:03Z
returned_tip: f1137ac616d4c044504f837b7425a03ea3af1b79
reviewed_tip: f1137ac616d4c044504f837b7425a03ea3af1b79
accepted_tip: f1137ac616d4c044504f837b7425a03ea3af1b79
accepted_at: 1795958951.5
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-29T14:15:53Z
---
# shadow.run leaks its temp HOME and worktree on a non-OSError exception, and test_local_shadow's mocked-Popen tests leave shadow-home-* folders in the temp dir (a tmpfs: RAM)
## Raw request
> shadow.run leaks its temp HOME and worktree on a non-OSError exception, and test_local_shadow's mocked-Popen tests leave shadow-home-* folders in the temp dir (a tmpfs: RAM)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] an exception other than OSError raised inside shadow.run still drops the temp home and the worktree, and a test_local_shadow run leaves no shadow-home-* folder behind — verify with `python3 plugin/tests/run.py test_local_shadow`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: shadow.run with a child that raises RuntimeError leaves no temp home; then a finally that drops the home and worktree, and the mocked tests clean their homes
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 60 tests in 19.8s (10 jobs, 16 at a time; slowest: Launch 0s, GradeTrust 0s, ShadowReview 0s; cpu 19.7 s) / OK [ran] [tree 3c6ab67d4d59] [world c30dcdb9a4] (2026-11-29T12:57:34Z)
- `sampo task prove --hunks: python3 plugin/tests/run.py test_local_shadow` → 4/6 hunks proven; unproven: plugin/lib/sampo/shadow.py @@ -269 +278,2 @@ def _drop(lane_dir, wt, home=None):; plugin/lib/sampo/shadow.py @@ -271,4 +281,6 @@ def _drop(lane_dir, wt, home=None): [inconclusive] [ran] [tree 3c6ab67d4d59] [world c30dcdb9a4] (2026-11-29T12:59:10Z)
- `sampo task prove --hunks: python3 plugin/tests/run.py test_local_shadow` → 5/6 hunks proven; unproven: plugin/lib/sampo/shadow.py @@ -269 +278,2 @@ def _drop(lane_dir, wt, home=None): [inconclusive] [ran] [tree 50b80e1afe79] [world c30dcdb9a4] (2026-11-29T13:01:23Z)
- `sampo task prove --hunks: python3 plugin/tests/run.py test_local_shadow` → exit 0 · 5/5 hunks proven [ran] [tree 105e420f3f12] [world c30dcdb9a4] (2026-11-29T13:03:13Z)
- (step 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 0 tests in 11.6s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 61 more green in the cache / OK [ran] [tree 105e420f3f12] [world c30dcdb9a4] (2026-11-29T13:03:31Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 61 tests in 2.2s (10 jobs, 16 at a time; slowest: ShadowRun 0s, GradeTrust 0s, ShadowReview 0s; cpu 2.5 s) / OK [ran] [tree 105e420f3f12] [world c30dcdb9a4] (2026-11-29T13:03:38Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 62 tests in 3.1s (10 jobs, 16 at a time; slowest: ShadowRun 0s, ShadowReview 0s, Launch 0s; cpu 2.7 s) / OK [ran] [tree ae951fa2b7c5] [world c30dcdb9a4] (2026-11-29T13:06:22Z)
- `sampo task prove --hunks: python3 plugin/tests/run.py test_local_shadow` → exit 0 · 5/5 hunks proven [ran] [tree ae951fa2b7c5] [world c30dcdb9a4] (2026-11-29T13:08:25Z)
- (audit self) `re-read the diff and both tests after the last edit; no scope or behaviour change beyond the leak fix` → ok [tree ae951fa2b7c5] (2026-11-29T13:08:34Z)
- (audit intent) `sampo:fm-reviewer intent lens; its MEDIUM (home step outside the guard) fixed with a red-green test` → ok after fix [tree ae951fa2b7c5] (2026-11-29T13:08:35Z)
- (audit adversary) `sampo:fm-reviewer adversary lens: destructive sinks and kill paths checked` → ok [tree ae951fa2b7c5] (2026-11-29T13:08:35Z)
- `python3 plugin/tests/run.py test_local_shadow` → ✗ exit 1 · Ran 21 tests in 23.0s (2 jobs, 16 at a time; slowest: ShadowRun 0s, WatchProbe 0s; cpu 22.3 s); 41 more green in the cache / FAILED (1 classes: test_local_shadow.ShadowRun) (start tree + this task's tests) [ran] [tree ae951fa2b7c5] [world c30dcdb9a4] (2026-11-29T13:09:25Z)
- `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 16 at a time; slowest: ; cpu 11.6 s); 62 more green in the cache / OK [ran] [tree ae951fa2b7c5] [world c30dcdb9a4] (2026-11-29T13:09:25Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T13:09:25Z [ran] [tree ae951fa2b7c5] [world c30dcdb9a4] (2026-11-29T13:09:35Z)
- (audit self) `self, intent, adversary (sampo:fm-reviewer): intent MEDIUM (home step outside the guard) fixed with a red-green test; 62 tests green uncached; module leaves 0 new shadow temp folders; red-green proof fails on start tree, passes with change` → no findings [tree ae951fa2b7c5] (2026-11-29T13:09:35Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 11.9 s); 62 more green in the cache / OK [ran] [tree 61712da086524ddd1ef8e9c2b01d60145854aac4] [world c30dcdb9a4] (2026-11-29T13:28:17Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 61712da08652] (2026-11-29T13:29:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 61712da08652] (2026-11-29T13:29:09Z)
## Log
- 2026-11-29T03:54:36Z created
- 2026-11-29T10:58:29Z planning pass: scope plugin/lib/sampo/shadow.py, plugin/tests/test_local_shadow.py
- 2026-11-29T12:55:28Z lane: ~/.claude/foreman.lanes/T-7853 on foreman/T-7853
- 2026-11-29T12:55:30Z focused
- 2026-11-29T12:55:30Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T13:09:46Z done
- 2026-11-29T13:09:54Z committed f235e7aa94 (3 files)
- 2026-11-29T13:28:03Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T13:29:10Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/shadow.py: proc = subprocess.Popen(argv(tid, sys.executable, c.PLUGIN_ROOT), cwd=wt, env=e… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T14:15:53Z merged foreman/T-7853 in merge train
- 2026-11-29T14:16:43Z lane removed: ~/.claude/foreman.lanes/T-7853
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6095 [FEATURE S, active, 2 steps] pilotsig._verb (~259) and _run_headless (~899) call _kill_group on whatever Popen… — lesson: A kill helper must check that the pid na…
- T-7834 [SECURITY M, done, 2 steps] Lane removal deletes untracked build trees; shadow build child sees the real HOME — lesson: none: not stated by the builder
- T-6350 [CLEAN S, done, 2 steps] Headless pilot runs leave fm-pilot-* transcript folders in the user's Claude projects folder (7 on 2026-11-25, 2.7 MB); the pilot removes…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/shadow.py, plugin/tests/test_local_shadow.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_local_shadow.py
- plugin/lib/sampo/shadow.py
