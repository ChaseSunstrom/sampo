---
id: T-5199
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/tests/test_bus_watch_reexec.py]
depends_on: [T-5197]
source: user
created: 2026-11-19T06:11:46Z
updated: 2026-11-26T08:45:01Z
parent: T-4311
big_key: c3
big_sig: 9d5776ff
harness_plan: big
lane_branch: foreman/T-5199
base: 36505a8120010df16ecf45e4d5b9ee06b0f3cde2
base_tree: 0a3a3fb165cb4540ee7c075bf8dad2f168cf3b67
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-25T23:41:04Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/tests/test_bus_watch_reexec.py]
review_tree: 3f946ae15a88
changes_asked: a6621495d19f7c09e
changes_asked_at: 2026-11-25T23:49:17Z
changes_asked_tree: 60b5d5ca1d4a
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-25T23:54:29Z
reviewed_tip: 23ea449fa2d81be924312666761128f3b48fe42b
accepted_tip: 23ea449fa2d81be924312666761128f3b48fe42b
accepted_at: 1795650994.6
pilot_outcome: accepted
lane_stop: refused 2026-11-26T00:01:57Z
lane_stop_tip: 23ea449fa2d81be924312666761128f3b48fe42b
---
# The mail monitor runs new code without a restart
## Raw request
> Child c3 of T-4311 (Other machines within a minute): The mail monitor runs new code without a restart
## Interpretation
T-4311's Design, the interfaces this child touches:
- note: existing, done: boxes are registered by sampo conductor remote add (name, ssh target, fm path, default REMOTE_FM at plugin/lib/sampo/bus.py:814) and reached over the user ssh (bus.py:833 remotes, bus.py:843 _ssh, BatchMode, ConnectTimeout 5); the list is machine-wide, not per project
## Assumptions (confidence)
## Acceptance criteria
- [x] bus.watch, given a code id that moves between polls, stops at the poll boundary asking for a re-exec with its mail cursor, and a watch started from that cursor prints each later line once and no earlier one — verify with `python3 plugin/tests/run.py test_bus_watch_reexec`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests with a patched reach.code_id and a fixture mail file
2. [x] the code-id check at most every 30 s at the poll boundary, the cursor read from the environment the exec set, and os.execv of the same argv (off under FOREMAN_NO_BACKGROUND)
## Resume here
<!-- auto -->
- 2026-11-25T23:47:57Z steps 2/2 done
- git: foreman/T-5199; 2 uncommitted: plugin/lib/sampo/bus.py, plugin/tests/test_bus_watch_reexec.py
- touched since last checkpoint: plugin/tests/test_bus_watch_reexec.py, plugin/lib/sampo/bus.py
- failures met: failed class: test_bus_watch_reexec.watchreexec
## Docs impact
none: no new verb, flag or file layout; the watch docstring describes the re-exec
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_bus_watch_reexec test_bus test_reach_needs` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-5199 / ✓ exit 0 (50.2 s) · OK [ran] [tree 60b5d5ca1d4a] [world c30dcdb9a4] (2026-11-25T23:44:08Z)
- (step 1) `python3 plugin/tests/run.py test_bus_watch_reexec test_bus test_reach_needs` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-5199 / ✓ exit 0 (50.2 s) · OK [ran] [tree 60b5d5ca1d4a] [world c30dcdb9a4] (2026-11-25T23:44:08Z)
- (step 1) `python3 plugin/tests/run.py test_bus_watch_reexec` → exit 0 · Ran 0 tests in 12.3s (0 jobs, 16 at a time; slowest: ; cpu 11.5 s); 11 more green in the cache / OK [ran] [tree 60b5d5ca1d4a] [world c30dcdb9a4] (2026-11-25T23:44:24Z)
- (step 2) `python3 plugin/tests/run.py test_bus_watch_reexec test_bus` → exit 0 · Ran 6 tests in 29.9s (3 jobs, 16 at a time; slowest: Approvals 4s, Busy 1s, OpenAIShape 0s; cpu 25.5 s); 65 more green in the cache / OK [ran] [tree 60b5d5ca1d4a] [world c30dcdb9a4] (2026-11-25T23:44:55Z)
- (ac 1) `python3 plugin/tests/run.py test_bus_watch_reexec` → exit 0 · Ran 0 tests in 12.5s (0 jobs, 16 at a time; slowest: ; cpu 11.4 s); 13 more green in the cache / OK [ran] [tree bb8842d34c8e] [world c30dcdb9a4] (2026-11-25T23:51:48Z)
- `python3 plugin/tests/run.py test_bus_watch_reexec test_bus test_reach_needs` → exit 0 · Ran 6 tests in 30.4s (3 jobs, 16 at a time; slowest: Approvals 4s, Busy 1s, OpenAIShape 0s; cpu 25.8 s); 74 more green in the cache / OK [ran] [tree bb8842d34c8e] [world c30dcdb9a4] (2026-11-25T23:51:48Z)
- (audit intent) `self checklist plus one fm-reviewer pass over the diff; its MEDIUM finding fixed test-first` → reviewer found the exec could end the monitor on code that does not import; fixed with an import check and 2 tests; the criterion is met [tree bb8842d34c8e] (2026-11-25T23:51:48Z)
- (audit adversary) `self checklist plus one fm-reviewer pass over the diff; its MEDIUM finding fixed test-first` → exec reuses own argv; import check runs fixed argv with -I; cursor env parsed, rejects nan/inf/non-positive; heartbeat removal stays inside the bus dir; no finding [tree bb8842d34c8e] (2026-11-25T23:51:48Z)
- (audit self) `self checklist plus one fm-reviewer pass over the diff; its MEDIUM finding fixed test-first` → pass: 13 new tests, test_bus and test_reach_needs green after the last change [tree bb8842d34c8e] (2026-11-25T23:51:48Z)
- `python3 plugin/tests/run.py test_bus_watch_reexec test_bus test_reach_needs` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T23:51:48Z [ran] [tree bb8842d34c8e] [world c30dcdb9a4] (2026-11-25T23:52:07Z)
- (audit intent) `self checklist plus one fm-reviewer pass over the diff; its MEDIUM finding fixed test-first` → reviewer found the exec could end the monitor on code that does not import; fixed with an import check and 2 tests; the criterion is met [tree bb8842d34c8e] (2026-11-25T23:52:07Z)
- (audit adversary) `self checklist plus one fm-reviewer pass over the diff; its MEDIUM finding fixed test-first` → exec reuses own argv; import check runs fixed argv with -I; cursor env parsed, rejects nan/inf/non-positive; heartbeat removal stays inside the bus dir; no finding [tree bb8842d34c8e] (2026-11-25T23:52:07Z)
- (audit self) `self checklist plus one fm-reviewer pass over the diff; its MEDIUM finding fixed test-first` → pass: 13 new tests, test_bus and test_reach_needs green after the last change [tree bb8842d34c8e] (2026-11-25T23:52:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5d8d39dfd286] (2026-11-25T23:55:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3f946ae15a88] (2026-11-25T23:56:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3f946ae15a88] (2026-11-25T23:56:33Z)
## Log
- 2026-11-19T06:11:46Z created
- 2026-11-25T23:40:56Z lane: ~/.claude/foreman.lanes/T-5199 on foreman/T-5199
- 2026-11-25T23:41:04Z focused
- 2026-11-25T23:41:04Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-25T23:41:08Z focused
- 2026-11-25T23:44:11Z hypothesis: the re-exec design is right if test_bus_watch_reexec, test_bus and test_reach_needs pass; result: all pass (the repeated edits were one planned change, not a debugging loop)
- 2026-11-25T23:52:12Z affected tests waived: sampo run worker: the affected set is 182 test files and this lane may not run it (T-6441); sampo run runs the full gates at merge; test_bus_watch_reexec, test_bus and test_reach_needs ran green after
- 2026-11-25T23:52:16Z done
- 2026-11-25T23:52:23Z committed b09a94ce2 (3 files)
- 2026-11-25T23:54:29Z fm run: its session returned; the lane pilot reviews it
- 2026-11-26T00:01:56Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-26T00:01:59Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-26T08:45:01Z lane removed: ~/.claude/foreman.lanes/T-5199 (branch foreman/T-5199 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5197 [FEATURE S, done, 2 steps] What a change needs from a running session — lesson: keep the path-to-action table as data in one module; first matching prefix wins, a…
- T-5198 [FEATURE M, planned, 2 steps] A merge tells the live sessions here within a minute
- T-5200 [FEATURE S, planned, 2 steps] A box takes a head this machine pushed
- decision 2026-10-09: Added JARVIS (<host>) as a fm conductor remote so the Foreman pane shows its sessions as tiles: the user's own host over their own …
- the similar finished task took 2 steps
- start here (files T-5197 touched): MASTER.md, docs/map/files-lib-6.md, plugin/lib/fmreach.py, plugin/lib/sampo/reach.py, plugin/tests/test_reach_needs.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bus.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/bus.py; re-ground the plan against them before editing
## Outcome
verb:bus

Read it: sampo outcomes --silent
## Files touched
- plugin/tests/test_bus_watch_reexec.py
- plugin/lib/sampo/bus.py
