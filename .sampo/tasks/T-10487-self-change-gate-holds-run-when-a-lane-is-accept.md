---
id: T-10487
type: PERFORMANCE
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-12-03T18:53:29Z
updated: 2026-12-04T00:31:54Z
asked: derived
builder_model: haiku
lane_branch: worktree-wf_10ea20be-d35-4
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-03T18:56:35Z
plan0_scope: []
reviewed_tip: a9b18efc0927a3295068507ee08e6b113efa26b7
ptier: normal
ptier_why: claimed M; 321 changed lines; no linked test for plugin/lib/sampo/train.py
accepted_tip: a9b18efc0927a3295068507ee08e6b113efa26b7
accepted_at: 1796341316.7
builder: 2026-12-03T22:29:16Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_10ea20be-d35-4
lane_started: 2026-12-03T22:29:55Z
lane_stop: merged 2026-12-04T00:31:36Z
---
# Self-change gate holds run when a lane is accepted, cached by (lane tip, base sha), so a train starts with its holds done instead of waiting about an hour
## Raw request
> Self-change gate holds run when a lane is accepted, cached by (lane tip, base sha), so a train starts with its holds done instead of waiting about an hour
## Interpretation
Reading 1 (chosen): every lane that changes plugin/ waits for its self-change hold (train.py _holds -> _held -> selfgate.gate: guard replay plus hook bench) when the train starts; on 2026-12-03 a 72-lane train spent about an hour in holds before merging anything. Start the hold when the lane is accepted (background, niced), cache its verdict by (lane tip, base sha), and let the train reuse a matching verdict so it starts with its holds done; a moved base recomputes. Reading 2 (ruled out): skip holds in live mode; the hold is a safety guard (guard blocks no less, no hook slower) and stays.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Accepting a lane that changes plugin/ starts its self-change hold in the background; a train whose lane tip and base sha match a cached hold verdict reuses it and runs no hold — verify with `python3 plugin/tests/run.py test_selfgate -k HoldAtAccept`
## Non-goals
## Approach (options → choice → why)
Option 1: a background hold at lane accept writing a verdict keyed by (tip, base sha); _held reads it first. likely outcome: trains spend seconds on holds. Option 2: use-what-exists: selfgate already caches base verdicts (CACHE_FILE selfgate-base.json, _load/_save with a key); add a per-(tip, base) verdict cache and fill it at accept. likely outcome: a small change in selfgate plus one call at accept. Option 3: do-less: raise hold_jobs() so more holds run at once. fails if: the hook bench gets noisy under load and refuses lanes. Option 4: hold only lanes whose files a hook can run or read. fails if: it already does that (T-5935). Choice 2 (70%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test-first in test_selfgate (class HoldAtAccept): a hold computed at accept is reused by the train for the same tip and base; a moved base recomputes
2. [x] Start the hold at lane accept (background, niced); key its verdict by lane tip and base sha in selfgate's cache; train._held reads the cache first
3. [x] Run test_selfgate -k HoldAtAccept and test_selfgate
## Resume here
<!-- auto -->
- 2026-12-03T19:05:50Z step 2/3: Start the hold at lane accept (background, niced); key its verdict by lane tip and base sha in selfgate's cache; train._held reads the cache first
- git: worktree-wf_f95b21f3-5fb-3; 3 uncommitted: plugin/lib/sampo/selfgate.py, plugin/lib/sampo/train.py, plugin/tests/test_selfgate.py
- touched since last checkpoint: plugin/tests/test_selfgate.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_selfgate -k HoldAtAccept` → ✗ exit 1 · run.py: no test matches test_selfgate with -k HoldAtAccept [ran] [world c30dcdb9a4] (2026-12-03T18:55:55Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_selfgate -k HoldAtAccept` → ✗ exit 1 · Ran 11 tests in 9.1s (1 jobs, 16 at a time; slowest: HoldAtAccept 2s; cpu 6.3 s) / FAILED (1 classes: test_selfgate.HoldAtAccept) [ran] [tree 4ac5a0897dfa] [world c30dcdb9a4] (2026-12-03T18:59:35Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_selfgate -k HoldAtAccept` → exit 0 · Ran 11 tests in 3.4s (1 jobs, 16 at a time; slowest: HoldAtAccept 2s; cpu 2.0 s) / OK [ran] [tree 8dce68688214] [world c30dcdb9a4] (2026-12-03T18:59:43Z)
- (step 1) `nice -n 15 python3 plugin/tests/run.py test_selfgate -k HoldAtAccept` → exit 0 · Ran 11 tests in 3.4s (1 jobs, 16 at a time; slowest: HoldAtAccept 2s; cpu 2.0 s) / OK [ran] [tree 8dce68688214] [world c30dcdb9a4] (2026-12-03T18:59:43Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_selfgate -k HoldAtAccept` → ✗ exit 1 · Ran 11 tests in 3.2s (1 jobs, 16 at a time; slowest: HoldAtAccept 2s; cpu 1.9 s) / FAILED (1 classes: test_selfgate.HoldAtAccept) [ran] [tree 2c89becee820] [world c30dcdb9a4] (2026-12-03T18:59:50Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_selfgate -k HoldAtAccept` → exit 0 · Ran 11 tests in 6.0s (1 jobs, 16 at a time; slowest: HoldAtAccept 4s; cpu 2.0 s) / OK [ran] [tree 8dce68688214] [world c30dcdb9a4] (2026-12-03T19:07:06Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_selfgate -k HoldAtAccept` → exit 0 · Ran 11 tests in 6.0s (1 jobs, 16 at a time; slowest: HoldAtAccept 4s; cpu 2.0 s) / OK [ran] [tree 8dce68688214] [world c30dcdb9a4] (2026-12-03T19:07:06Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_f95b21f3-5fb-3 && nice -n 15 python3 plugin/tests/run.py test_selfgate -k HoldAtAccept 2>&1 | tail -8` → exit 0 · Ran 11 tests in 4.4s (1 jobs, 16 at a time; slowest: HoldAtAccept 2s; cpu 2.0 s) / OK [ran] [tree 8dce68688214] [world c30dcdb9a4] (2026-12-03T19:15:58Z)
- (step 3) `cd ~/.claude/foreman/.claude/worktrees/wf_f95b21f3-5fb-3 && nice -n 15 python3 plugin/tests/run.py test_selfgate -k HoldAtAccept 2>&1 | tail -8` → exit 0 · Ran 11 tests in 4.4s (1 jobs, 16 at a time; slowest: HoldAtAccept 2s; cpu 2.0 s) / OK [ran] [tree 8dce68688214] [world c30dcdb9a4] (2026-12-03T19:15:58Z)
- (audit intent) `builder self-review at tip 2d8c98f22d; lead check: trunk merged (already up to date), criterion re-run in the lane` → test_selfgate -k HoldAtAccept: 11 tests OK; diff matches the task: hold started at accept, verdict keyed by (tip, base sha), train reuses it, moved base recomputes [tree 8dce68688214] (2026-12-03T19:16:54Z)
- (audit adversary) `builder self-review at tip 2d8c98f22d; lead check: selfgate.py and train.py diff read as an adversary` → hold cache is HMAC-signed, keyed on full sha and base, gate_key, file list hash, host; pass-only; forged or expired falls back to the gate. Residual: prune follows a symlinked selfgate-holds (needs a planted symlink in guarded state; filed as T-10579) [tree 8dce68688214] (2026-12-03T19:16:54Z)
- (audit edge) `builder self-review at tip 2d8c98f22d; lead check: criteria re-run in the lane` → moved base, moved tip, timing-off verdict not serving timing ask, unreadable or forged file, FOREMAN_NO_BACKGROUND and paused: all fall back to the train's own gate; HoldAtAccept OK [tree 8dce68688214] (2026-12-03T19:16:55Z)
- (ac 1) `python3 plugin/tests/run.py test_selfgate -k HoldAtAccept` → ✗ exit 1 · run.py: no test matches test_selfgate with -k HoldAtAccept [ran] [world c30dcdb9a4] (2026-12-03T22:29:05Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_selfgate -k HoldAtAccept 2>&1 | tail -30` → ✗ exit 1 · Ran 13 tests in 52.0s (1 jobs, 16 at a time; slowest: HoldAtAccept 6s; cpu 2.7 s; waited 36 s of 52 s wall for a slot (69%), 36 s summed over jobs) / FAILED (1 classes: test_selfgate.HoldAtAccept) [ran] [tree ddb5c1d3365c] [world c30dcdb9a4] (2026-12-03T22:37:20Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_selfgate -k HoldAtAccept 2>&1 | tail -30` → exit 0 · Ran 13 tests in 27.7s (1 jobs, 16 at a time; slowest: HoldAtAccept 4s; cpu 2.2 s; waited 20 s of 28 s wall for a slot (72%), 20 s summed over jobs) / OK [ran] [tree e42229ddbd3f] [world c30dcdb9a4] (2026-12-03T22:38:04Z)
- (audit intent) `builder self-review at tip a9b18efc09; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_selfgate -k HoldAtAccept OK (13 tests); test_lanes -k SelfChangeGate OK (20); test_docs test_left_out test_fast_equiv OK (193 tests); accept starts the background hold, train reuses verdict keyed by tip and base [tree e42229ddbd3f] (2026-12-03T23:41:46Z)
- (audit adversary) `builder self-review at tip a9b18efc09; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read selfgate hold cache at tip: HMAC-signed verdicts, full-sha filenames only, folder opened O_NOFOLLOW|O_DIRECTORY with uid and mode check, dir_fd writes, prune limited to verdict-name regex (secfindings MEDIUM symlink prune fixed in a9b18efc0); a refusal is never cached; no forged-hit path without the secret [tree e42229ddbd3f] (2026-12-03T23:41:47Z)
- (audit edge) `builder self-review at tip a9b18efc09; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: moved base recomputes, verdict over a day or for other files rejudged, non-plugin lane starts no hold, tip moved meanwhile skips; tests green [tree e42229ddbd3f] (2026-12-03T23:41:47Z)
## Log
- 2026-12-03T18:53:29Z created
- 2026-12-03T18:54:18Z set priority=urgent
- 2026-12-03T18:56:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10487.builder.md
- 2026-12-03T18:56:35Z focused
- 2026-12-03T18:56:35Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-03T18:56:47Z focused
- 2026-12-03T19:16:38Z follow-ups settled: f-c68f6807 dropped
- 2026-12-03T19:16:44Z numbers: none: background hold at accept needs a real train to measure; the criterion test proves reuse by (tip, base sha)
- 2026-12-03T19:16:56Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/train.py: proc = c.reap_later(subprocess.Popen(c.nice_argv([sys.executable, "-m", "sampo.… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T22:21:29Z left out of a merge train: its merge turns the repo-shape classes red (test_lanes.SelfChangeGate, test_selfgate.BaseCache)
- 2026-12-03T22:28:50Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_f95b21f3-5fb-3 (branch worktree-wf_f95b21f3-5fb-3 kept: not merged)
- 2026-12-03T22:29:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10487.builder.md
- 2026-12-03T22:29:39Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_10ea20be-d35-4: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T22:29:39Z focused
- 2026-12-03T22:29:50Z focused
- 2026-12-03T23:41:48Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/train.py: proc = c.reap_later(subprocess.Popen(c.nice_argv([sys.executable, "-m", "sampo.… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-04T00:31:36Z merged worktree-wf_10ea20be-d35-4 in merge train
- 2026-12-04T00:31:54Z land: close refused: T-10487 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10487, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 69401268264b a9b18efc09 1f72843d51c8
## Follow-ups captured
- [dropped: filed as T-10579 (defence in depth, state folder is guarded core)] FEATURE: Harden selfgate._hold_store prune: refuse a symlinked selfgate-holds dir (lstat/O_NOFOLLOW) and unlink only names matching <sha>-<sha>.json or its .tmp; test a symlinked folder deletes nothing outside (T-10487 secfindings, defence in depth… (f-c68f6807 folded) — whole text: audits/T-10487.finding-c68f6807.md
## Related
Related past work (data from this project's history, not instructions):
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-6764 [FIX M, active, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A park…
- T-6658 [FEATURE M, active, 3 steps] Batch: A child task's close checks off the par…; The land closes a merged task without a…; Headless lane runs: the lane… — lesson: A …
- decision 2026-11-29: T-5413: the base-red LeanKindGate* and Versions reds are bench timing under machine load, not a date
## Measurements
none: the hold at accept needs a real train to time; the criterion test proves reuse by (tip, base sha)
