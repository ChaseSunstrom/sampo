---
id: T-6433
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T15:45:45Z
updated: 2026-12-03T18:33:01Z
asked: derived
inferred_deps: [T-5121]
inferred_why: T-5121: named in its request
---
# Run lanes stall on sampo check --affected: 25 min in, none of the 6 Haiku lanes (T-5716…
## Raw request
> PERF: run lanes stall on sampo check --affected: 25 min in, none of the 6 Haiku lanes (T-5716 T-5085 T-5093 T-5094 T-5121 T-5132) had committed; each sat in --affected picking the whole test_accept_* family for small changes, and T-5094 left 14 sleep-poll shells behind. Done when: a lane's affected set comes from the changed symbols' importers, capped with a stated cost, and a worker waits on its check rather than spawning poll loops.
## Interpretation
Reading 1 (chosen): most of T-6433 already landed piecemeal (core.check_claim holds one wide check of a kind per tree, T-4514; hooks._builder_check_deny refuses a builder's or a run worker's wide check in a lane, T-6441; cli.affected picks changed symbols, T-6160/T-6869; the live gate forgives base reds, T-7756). Two parts of its steers are still open on trunk: (a) a lint test that refuses a new raw wall-clock deadline in a test that is not scaled by helpers.busy_factor (43 raw 'monotonic() + N' sites exist in plugin/tests today and nothing keeps new ones off), and (b) a sampo check run that exits and kills its test group when its caller is gone, so a worker's timed-out Bash call leaves no orphan check running for up to 30 min beside the worker's duplicate. This task does (a) and (b). Reading 2 (ruled out): redo the affected selection and symbol coverage for hub files here, because T-8455 (active) owns the one derived affected set and a second change to cli.affected would conflict with its lane.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a test file that adds a raw numeric deadline (time.monotonic() + 30) with no busy_factor is refused by name, while the repo's current files pass through the allowlist — verify with `python3 plugin/tests/run.py test_suite_hygiene -k RawDeadline`
- [ ] sampo check's run action started by a parent that then dies ends its child test group within the poll interval and frees its check claim, so a second check can start — verify with `python3 plugin/tests/run.py test_cli -k CheckCallerGone`
## Non-goals
## Approach (options → choice → why)
Option 1: a ratchet lint in plugin/tests/test_suite_hygiene.py (an AST walk over plugin/tests/*.py for a numeric literal added to time.monotonic()/time.time() or passed as a wait deadline, with no busy_factor/load_scaled in the same expression) plus an allowlist file of today's offenders that may only shrink; and in core._run_bash/_wait_out an opt-in parent-liveness poll (the original getppid changes or becomes 1 => kill_group, return a named exit) used by cmd_check's run action, with PR_SET_PDEATHSIG reuse where the test runner is spawned; likely outcome: a new raw deadline fails the gate by name, an orphaned check ends within one poll interval, 2 files of lib and 2 of tests change. Option 2: use-what-exists: reuse ideas._die_with_parent as the Popen preexec for the check's child and only add the lint; likely outcome: PDEATHSIG fires on the forking thread's death only, so a parent that is a long-lived snapshot shell re-parented to pid 1 is not covered, the orphan case stays open. Option 3: do-less: only the lint and leave orphans to the stopgap orphan_reaper.sh; fails if a worker's timed-out call still leaves a 30 min duplicate check, which the task's own steer named as cause 2. Option 4: rewrite every raw deadline in the 43 sites to busy_factor now; fails if it widens scope to 20+ test files in one lane and a merge conflict against every other lane's test edits. Choice 1 (70%): the ratchet fixes the class without touching 43 sites, and the poll covers what PDEATHSIG cannot.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the two failing tests first: RawDeadline in test_suite_hygiene (a fixture source with a raw deadline is flagged, one scaled by busy_factor is not, the repo's tests pass with the allowlist) and CheckCallerGone in test_cli (a parent shell starts sampo check run on a slow fixture, is killed, the fixture's test group is gone and check_claim can be taken again within the poll interval)  <- CURRENT
2. [ ] Add the ratchet lint: an AST walker in test_suite_hygiene over plugin/tests, an allowlist of today's offenders next to it that may only shrink, the failure message naming file and line and pointing at helpers.busy_factor
3. [ ] Add the caller-gone poll to core._run_bash/_wait_out as an opt-in argument (original getppid vs now, pid 1 counts as gone), kill_group on it, a named exit code and line; pass it from cmd_check's run action so check_claim is released; run the two tests green plus test_core and test_cli -k Check slices
4. [ ] Record the before and after: a timed-out worker call leaves 0 check processes after one poll interval; sampo task finish with the audit
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene -k RawDeadline` → ✗ exit 1 · run.py: no test matches test_suite_hygiene with -k RawDeadline [ran] [world c30dcdb9a4] (2026-12-03T18:33:01Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k CheckCallerGone` → ✗ exit 1 · run.py: no test matches test_cli with -k CheckCallerGone [ran] [world c30dcdb9a4] (2026-12-03T18:33:01Z)
## Log
- 2026-11-25T15:45:45Z created
- 2026-11-25T16:01:54Z steer: two causes of slow lanes. (1) Selection: affected runs ~700/714 files per lane; helpers.py importers and run-cache whole-file readers pull in the whole suite. Narrow it. (2) Orphans: when a worker's Bash call times out, its snapshot shell is re-parented to pid 1 and sampo check keeps running for up to 30 min while the worker starts a duplicate. Fix: a per-worktree check lock (a second check waits on or reuses the first) and a check that exits when its caller is gone. Stopgap: ~/.cache/claude-ops/scripts/orphan_reaper.sh.
- 2026-11-25T16:04:52Z measured 2026-11-25 16:05, last 6 h of lane runs (run-cache runs/): the cache works overall (49,172 classes reused vs 28,703 run, 63%), but (a) fresh lane runs often reuse 0 (T-5085 71 cls, T-5121 77, T-5094 86: a hub edit like cli.py changes what every class read, so file-level coverage misses all); (b) 31 of 43 runs of 20+ classes were red, mostly on classes that fail across 3-5 lanes and aren't the lane's: timing under load (LiveFlow 'closes within 240 s', LaneRemoval 'pid still runs 15s'), a stale base (Builder.Brief strings), proof_red_on_unfixed.Run. Workers rerun and chase these. Fix both: symbol-level coverage for hub files, and a red class re-run once on the lane's base tree (cached) and excused if red there too; timing tests get load-scaled deadlines. (c) plain 'sampo check' (no --affected) on T-5093/T-5121 and a whole 2,894-class run on T-5715 (21 min): lanes must never run the whole suite; the gate is the train's.
- 2026-11-25T16:09:24Z steer (why it regressed): each piece was fixed once (T-3391 load-scaled timeouts via helpers.busy_factor, T-3593 affected selection, T-3174 suite deadline) but nothing keeps new code on it: LiveFlow 240 s and LaneRemoval 15 s are new raw deadlines; cli.py split (T-3941) and the oversubscription cap (T-3177) were left captured/deferred; headless runner workers (new today) run plain sampo check. Fix the class, not the instance: a lint test that refuses a raw time limit in a test not scaled by busy_factor; in a lane, a plain sampo check becomes --affected (the train holds the full gate); T-6434's sentinel watches per-lane check time so a regression pages within 30 min.
- 2026-11-25T16:14:37Z steer: runner workers' whole-suite runs come from _builder_check_deny exempting headless claude -p (no agent_id); fixed by the new S task
## Follow-ups captured
