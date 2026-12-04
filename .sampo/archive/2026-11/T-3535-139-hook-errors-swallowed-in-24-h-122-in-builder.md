---
id: T-3535
type: FIX
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, docs/map/files-1.md, docs/map/ops-3.md, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py, plugin/tests/test_doctor.py, plugin/tests/test_hooks.py]
depends_on: []
source: self
created: 2026-11-06T21:55:00Z
updated: 2026-11-07T12:55:41Z
group: hook lock contention and error logging
base: 3c4c98c8b01e50ee57859c2d94e095b7c57e40aa
base_tree: 861a4f7ef03ceef00600c9ad5d4a7e99a05ce73d
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-07T00:38:26Z
plan0_scope: []
lane_stop: merged 2026-11-07T07:08:37Z
lane_verified: be24bc9b5aca2f0e4bbb7f497a1b50fa1f636b43
verified: strong
unproven: [docs]
---
# 139 hook errors swallowed in 24 h (122 in builders), the latest a LockTimeout on the…
## Raw request
> FIX: 139 hook errors swallowed in 24 h (122 in builders), the latest a LockTimeout on the project dir: hooks give up after 1, 3 or 5 s on the project lock every mutate shares (hooks.py:732-734, core.py:1267-1279); find who holds it long, count a busy lock as one rolled-up line, and retry the Stop and heartbeat writes once
## Interpretation
Reading 1 (chosen): all 139 swallowed hook errors in 24 h are LockTimeouts on the project lock (builder mark 122, PostToolUse auto-evidence 8, SessionStart 6, PreCompact 3); find the long holders, shrink the one that holds across slow work, roll busy-lock skips into one counted friction line (no traceback, no breaker strike), and retry the Stop counters and SessionStart heartbeat lock once. Reading 2 (ruled out): a gate run or lane merge holds the project lock for minutes; ruled out by reading the code: sampo check holds gate.lock, lane merge and train lock postmerge/ and train/, never the project lock.
## Assumptions (confidence)
## Acceptance criteria
- [x] a busy lock in a hook is one rolled-up count (no hooks.log traceback, no breaker strike) and friction shows it as one line; the builder mark takes no lock when no lane matches — verify with `nice -n 10 python3 plugin/tests/run.py -k LockBusy test_hooks`
- [x] Stop counters and SessionStart heartbeat retry the lock once and still save after one busy wait — verify with `nice -n 10 python3 plugin/tests/run.py -k LockRetry test_hooks`
- [x] builder marks still work (T-3145) — verify with `nice -n 10 python3 plugin/tests/run.py -k builders_own_stop test_lanes`
## Non-goals
## Approach (options → choice → why)
Holders found: the busiest is _mark_builder itself: every fm-builder SubagentStart/Stop (365 in one hour) takes the project lock and re-reads all 2,345 briefs under it, usually to match nothing; next, every CLI mutate holds it across regen_views (0.3 s idle, 0.3-1.3 s sampled from /proc/locks under builder load). 1) raise every hook wait: likely outcome fewer errors; fails if: the holder keeps growing with the brief count, hides it. 2) use what exists: move regen_views out of mutate's lock under its own lock: fails if: sync off's mirror removal (sync.py, under the project lock) races an export, and view writes reorder; captured as a follow-up. 3) do less at the holder: _mark_builder scans unlocked and locks only on a match for one read+save; async hooks (SubagentStart/Stop, PostToolUse) wait LOCK_SLOW; log_error rolls a LockTimeout into logs/lock-busy.json (one friction line); run() gives it no breaker strike; Stop and SessionStart retry the lock once. Likely outcome: the 122 builder-mark errors go, the rest become one counted line; fails if: a write still loses after two waits (then it is counted, not silent). Choice 3 (80%): smallest change at the top holder and in the hooks.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing tests: LockBusy roll-up and LockRetry in test_hooks
2. [x] Fix: log_error roll-up, run() no breaker on LockTimeout, _mark_builder unlocked scan, async waits, Stop/SessionStart retry, friction line
3. [x] Targeted suites green (test_hooks, test_lanes builder mark)
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py -k Lock test_hooks` → ✗ exit 1 · Ran 5 tests in 70.2s (2 jobs, 16 at a time; slowest: LockBusy 3s, LockRetry 1s) / FAILED (2 classes: test_hooks.LockBusy, test_hooks.LockRetry) [ran] [tree f1d8cbba62c0] [world 2f1906870a] (2026-11-07T00:40:37Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py -k Lock test_hooks` → exit 0 · Ran 6 tests in 4.6s (2 jobs, 16 at a time; slowest: LockBusy 2s, LockRetry 1s) / OK [ran] [tree 306d1d71e454] [world 2f1906870a] (2026-11-07T00:44:47Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py -k LockBusy test_hooks` → exit 0 · Ran 4 tests in 11.7s (1 jobs, 16 at a time; slowest: LockBusy 3s) / OK [ran] [tree 306d1d71e454] [world 2f1906870a] (2026-11-07T00:46:24Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py -k LockRetry test_hooks` → exit 0 · Ran 2 tests in 5.6s (1 jobs, 16 at a time; slowest: LockRetry 2s) / OK [ran] [tree 306d1d71e454] [world 2f1906870a] (2026-11-07T00:46:31Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_hooks test_breaker test_friction test_core test_exit_next test_reliability_tools test_inbox_more test_lanes test_live` → exit 0 · Ran 823 tests in 135.7s (412 jobs, 16 at a time; slowest: Lanes 58s, LaneRecovery 39s, Page.test_the_charts_are_drawn_from_one_kit_labelled_and_readable_in_both_schemes 30s) / OK [ran] [tree 306d1d71e454] [world 2f1906870a] (2026-11-07T00:47:07Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py -k builders_own_stop test_lanes` → exit 0 · Ran 1 tests in 36.8s (1 jobs, 16 at a time; slowest: Lanes 1s) / OK [ran] [tree 306d1d71e454] [world 2f1906870a] (2026-11-07T00:47:09Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_hooks test_doctor test_breaker test_friction test_core test_exit_next test_reliability_tools test_inbox_more test_lanes test_live` → exit 0 · Ran 941 tests in 74.8s (642 jobs, 16 at a time; slowest: Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths 30s, Page.test_the_charts_are_drawn_from_one_kit_labelle [ran] [tree 543b598f97b3] [world 2f1906870a] (2026-11-07T01:01:48Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py -k LockBusy test_hooks` → exit 0 · Ran 5 tests in 1.5s (1 jobs, 16 at a time; slowest: LockBusy 1s) / OK [ran] [tree 543b598f97b3] [world 2f1906870a] (2026-11-07T01:01:58Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py -k LockRetry test_hooks` → exit 0 · Ran 2 tests in 0.6s (1 jobs, 16 at a time; slowest: LockRetry 0s) / OK [ran] [tree 543b598f97b3] [world 2f1906870a] (2026-11-07T01:01:59Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 6532b21f206e] (2026-11-07T12:54:43Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py -k LockBusy test_hooks` → exit 0 · Ran 5 tests in 5.6s (1 jobs, 16 at a time; slowest: LockBusy 5s) / OK [ran] [tree 6532b21f206e] [world 2f1906870a] (2026-11-07T12:55:10Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py -k LockRetry test_hooks` → exit 0 · Ran 2 tests in 6.5s (1 jobs, 16 at a time; slowest: LockRetry 1s) / OK [ran] [tree 6532b21f206e] [world 2f1906870a] (2026-11-07T12:55:10Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py -k builders_own_stop test_lanes` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Lanes 1s) / OK [ran] [tree 6532b21f206e] [world 2f1906870a] (2026-11-07T12:55:10Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 6532b21f206e] (2026-11-07T12:55:10Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 6532b21f206e] (2026-11-07T12:55:10Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 6532b21f206e] (2026-11-07T12:55:10Z)
## Log
- 2026-11-06T21:55:00Z created
- 2026-11-07T00:32:13Z recon: hooks.log shows 139 LockTimeouts in 24h: builder mark 122, PostToolUse auto evidence 8, SessionStart 6, PreCompact 3
- 2026-11-07T00:35:20Z recon: sampling /proc/locks: plain sampo task set/ac/step hold the project lock 0.3-1.3 s under builder load
- 2026-11-07T00:38:04Z planned: it has criteria and steps
- 2026-11-07T00:38:08Z lane: ~/.claude/foreman.lanes/T-3535 on foreman/T-3535
- 2026-11-07T00:38:24Z focused
- 2026-11-07T00:38:26Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T00:39:16Z steer: recon (friction pass) — the LockTimeout at core.py:1277-1278 records only the path; also record the holder's pid, command and age so the 122 builder timeouts are diagnosable
- 2026-11-07T00:39:44Z steer: LockTimeout names the holder: pid, command and how long it has held the lock (written into the .lock file on acquire)
- 2026-11-07T00:43:29Z focused
- 2026-11-07T00:47:57Z found: holders sampled from /proc/locks for 30 min while 8+ lanes ran: sampo focus 12 holds avg 2.8 s max 7.3 s (git snapshots, load_briefs, recall and regen_views under the lock); task evidence 32 holds avg 0.5 s; plain mutates 0.3-1.3 s, mostly regen_views (state_dict: rune.health ledger read 0.4 s + load_briefs of 2,345 briefs). sampo check holds gate.lock and lane merge/train postmerge/ and train/, never the project lock. _mark_builder took the lock on each of 365 builder start/stops an hour and read every brief under it; now it scans unlocked. Follow-ups T-3556 (mutate regen out of the lock), T-3557 (SessionStart keeps its context on a busy lock), T-3558 (focus's slow work under the lock).
- 2026-11-07T01:00:33Z steer: review (MERGE) asks: redact_local on holder text, 'last known holder' wording, poll backoff 20→100 ms after 200 ms, doctor warns on a hold over 60 s or 50+ skips in 24 h naming the holder, a test for the _mark_builder scan/save race
- 2026-11-07T07:08:37Z merged foreman/T-3535 in merge train
- 2026-11-07T07:30:45Z verified: the full suite is green on be24bc9b5
- 2026-11-07T12:54:42Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'docs/map/files-1.md', 'docs/map/ops-3.md', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/friction.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_hooks.py']
- 2026-11-07T12:54:42Z scope: widened at merge to the reviewed lane's own diff (be24bc9b5), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T12:55:35Z done
- 2026-11-07T12:55:38Z committed d12ea52d3 (1 file)
- 2026-11-07T12:55:41Z lane removed: ~/.claude/foreman.lanes/T-3535; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2763 [CLEAN S, done, 2 steps] fm friction's slow-gates line names machine load instead of reporting it as a regression: check_run records the load per core, a gate slo…
- T-3350 [FIX S, active, 1 steps] State writes give up after 5 s with 'lock busy' (core.py:1181 timeout, cli.py:8782-8786…
- T-1453 [FIX S, done, 2 steps] Stop hook still judges the turn when the project lock is busy
- decision 2026-10-31: Narrow the code freeze during the long-tier runs: lanes off the session path (T-2294 builder doc, T-2156 ci-watch, T-2279 doctor, T-2296 friction di…
- similar finished tasks took 2–2 steps
- start here (files T-2763 touched): plugin/tests/test_friction.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/cli.py
## Measurements
hook tracebacks from a busy lock: 139 in 24 h → 0, now counted as one friction line (unit tests); builder-mark lock holds: one full 2,345-brief read under the lock per builder start/stop → none when no lane matches (by test)
## Why not caught
the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Lessons
- Before raising a lock timeout, find who holds the lock; here the top lock taker was the failing hook itself, holding the lock across a full brief scan.
## Plan gaps
- failed first: step 1 Failing tests: LockBusy roll-up and LockRetry in test_hooks
## Files touched
- CHANGELOG.md
- docs/map/files-1.md
- docs/map/ops-3.md
- plugin/lib/sampo/core.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/friction.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_doctor.py
- plugin/tests/test_hooks.py
