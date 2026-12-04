---
id: T-5554
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_wait_deadline.py]
depends_on: []
source: followup
created: 2026-11-22T04:31:55Z
updated: 2026-12-01T04:52:09Z
base: 09b975139186c7c55d14483e01b680d3779a738f
base_tree: 9f811157ed2d4332a9519f2184c35e26d4f625b2
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-12-01T03:53:00Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_wait_deadline.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning, perf-typed]
builder_returned: 2026-12-01T04:00:34Z
returned_tip: ab02bbb4c3f79fb4a5a6eb9ac931d2489b305e0e
review_tree: b314c8323d3c
reviewed_tip: 786af9b846234a26ac1246b953328e6aa7ef0c0c
accepted_tip: 786af9b846234a26ac1246b953328e6aa7ef0c0c
accepted_at: 1796097909.7
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T04:38:06Z
---
# Sampo wait's until check rescans the task folder every 0.5 s per waiting process (T-5380…
## Raw request
> sampo wait's until check rescans the task folder every 0.5 s per waiting process (T-5380 operator MEDIUM): N waiters cost N folder scans per half second; key it on the folder mtime or one shared watcher
## Interpretation
- Reading 1 (chosen): sampo wait's until check rescans the task folder with os.listdir every 0.5 s per waiting process (cli.py task_wait ~4676-4697). Key the scan on the folder mtime, so an unchanged folder costs one stat. - Reading 2 (ruled out): lengthen the sleep. Ruled out: it adds latency to every wait.
## Assumptions (confidence)
## Acceptance criteria
- [x] a waiting process does not rescan an unchanged folder — verify with `python3 plugin/tests/run.py test_wait_deadline`
- [x] a task that changes state is seen within one poll — verify with `python3 plugin/tests/run.py test_wait_deadline`
## Non-goals
## Approach (options → choice → why)
- Option A (chosen, 85%): stat the folder each loop and rescan only when its mtime changed, with a full scan every 5 s as a backstop. - Option B: one shared watcher process. Rejected: a new daemon for one loop. - Option C: inotify. Rejected: a new dependency. - use-what-exists: the wait loop and the deadline test in test_wait_deadline.py. - do-less: sleep longer when no waiter is busy. Rejected: adds latency.
## Risks and rollback
A change inside the same mtime tick can be missed; the 5 s backstop covers it. Rollback: restore the per-loop scan.
## Execution prompt
## Steps
1. [x] Red first: in plugin/tests/test_wait_deadline.py add a test that counts folder scans over unchanged polls; it fails now because every poll scans.
2. [x] In plugin/lib/sampo/cli.py key the task_wait scan on the folder mtime with the 5 s backstop.
3. [x] Run test_wait_deadline and check a changed task is seen on the next poll.
4. [x] Close with `sampo task finish` and the lens 'edge: two waiters on one folder both see the change'.
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_wait_deadline` → ✗ exit 1 · Ran 2 tests in 27.5s (1 jobs, 14 at a time; slowest: TaskWaitScan 4s; cpu 13.0 s); 24 more green in the cache / FAILED (1 classes: test_wait_deadline.TaskWaitScan) [ran] [tree 77274bea4b79] [world c30dcdb9a4] (2026-12-01T03:55:40Z)
- (step 2) `python3 plugin/tests/run.py test_wait_deadline test_evidence_background` → exit 0 · Ran 6 tests in 44.2s (1 jobs, 14 at a time; slowest: Background 6s; cpu 18.1 s; waited 17 s of 44 s wall for a slot (39%), 17 s summed over jobs); 26 more green in the cache / OK [ran] [tree 1759b64c5f49] [world c30dcdb9a4] (2026-12-01T03:58:56Z)
- (step 3) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · Ran 0 tests in 15.3s (0 jobs, 14 at a time; slowest: ; cpu 12.4 s); 26 more green in the cache / OK [ran] [tree 1759b64c5f49] [world c30dcdb9a4] (2026-12-01T03:59:15Z)
- (ac 1) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:59:15Z [ran] [tree 1759b64c5f49] [world c30dcdb9a4] (2026-12-01T03:59:45Z)
- (ac 2) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:59:15Z [ran] [tree 1759b64c5f49] [world c30dcdb9a4] (2026-12-01T03:59:45Z)
- (step 4) `python3 plugin/tests/run.py test_wait_deadline test_evidence_background` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:58:56Z [ran] [tree 1759b64c5f49] [world c30dcdb9a4] (2026-12-01T03:59:45Z)
- (audit edge) `self: diff re-read; the stat per poll is not a listing; the claim rename and a new run both change the folder mtime, so each waiter relists; a dead run with no .exit is still caught by the per-poll pid check` → two waiters on one folder: a claim by one changes the mtime, so the other relists and sees it; a run ended within the mtime tick is caught by the RACY_NS relist, and the 5 s backstop bounds any miss [tree 1759b64c5f49] (2026-12-01T03:59:45Z)
- (audit self) `self: diff re-read; the stat per poll is not a listing; the claim rename and a new run both change the folder mtime, so each waiter relists; a dead run with no .exit is still caught by the per-poll pid check` → pass [tree 1759b64c5f49] (2026-12-01T03:59:45Z)
- (ac 1) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · Ran 3 tests in 31.7s (2 jobs, 14 at a time; slowest: TaskWaitScan 4s, DriveWrites 1s; cpu 17.5 s; waited 6 s of 32 s wall for a slot (20%), 6 s summed over jobs); 23 more green in the cache / OK [ran] [tree 4c1fab7aaef17113b0c78a821e06801735c0f80c] [world c30dcdb9a4] (2026-12-01T04:01:25Z)
- (ac 2) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · Ran 0 tests in 15.4s (0 jobs, 14 at a time; slowest: ; cpu 11.9 s); 26 more green in the cache / OK [ran] [tree 4c1fab7aaef17113b0c78a821e06801735c0f80c] [world c30dcdb9a4] (2026-12-01T04:01:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4c1fab7aaef1] (2026-12-01T04:03:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4c1fab7aaef1] (2026-12-01T04:03:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b314c8323d3c] (2026-12-01T04:05:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b314c8323d3c] (2026-12-01T04:05:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b314c8323d3c] (2026-12-01T04:05:05Z)
## Log
- 2026-11-22T04:31:55Z created
- 2026-12-01T03:51:38Z set scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_wait_deadline.py']
- 2026-12-01T03:52:56Z lane: ~/.claude/foreman.lanes/T-5554 on foreman/T-5554
- 2026-12-01T03:53:00Z focused
- 2026-12-01T03:53:00Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-12-01T03:53:28Z focused
- 2026-12-01T04:00:04Z done
- 2026-12-01T04:00:16Z committed 3f84488688 (3 files)
- 2026-12-01T04:00:34Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T04:38:06Z merged foreman/T-5554 in merge train
- 2026-12-01T04:52:09Z lane removed: ~/.claude/foreman.lanes/T-5554
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6740 [PERFORMANCE M, blocked, 6 steps] Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
- T-7060 [FEATURE M, planned, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the…
- T-5098 [PERFORMANCE M, active, 1 steps] One verb flags reach only the classes that parsed that verb
- decision 2026-11-30: T-6694 (batch T-3891 + T-3898): built the T-3891 obligation ledger core as plugin/lib/sampo/genledger.py (gen-0 atomised into G0 IDs with typed anch…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/cli.py, plugin/tests/test_wait_deadline.py; re-ground the plan against them before editing
## Measurements
folder listings per waiter on an unchanged folder: 5 in 2.0 s (0.5 s poll) → 1 per 5 s backstop (test_wait_deadline TaskWaitScan, measured by counting os.listdir on the run folder)
## Plan gaps
- failed first: step 1 Red first: in plugin/tests/test_wait_deadline.py add a test that counts folder scans over unchanged…
## Files touched
- plugin/tests/test_wait_deadline.py
- plugin/lib/sampo/cli.py
