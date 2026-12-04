---
id: T-3852
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/live.py, plugin/tests/test_live.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-08T05:52:09Z
updated: 2026-11-09T16:51:17Z
inferred_deps: [T-3659]
inferred_why: T-3659: named in its request
group: running processes keep stale code
base: afc6581d45f31166d5c7b50df7a918bad7dac777
base_tree: d4cce073ace1ef5190eb86495ce45215852becdd
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-09T15:56:31Z
plan0_scope: [plugin/lib/sampo/live.py, plugin/tests/test_live.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T16:49:56Z
lane_verified: a2dbb306ca09857fa3ba1ed5b8eead02677c448a
---
# The live page server (sampo-live.service) serves the code it started with: merged live-page work (T-3659, T-3662) stayed invisible for hours until a hand restart on 2026-11-08; it re-execs itself when the main checkout's plugin code changes, between requests, keeping its port
## Raw request
> The live page server (sampo-live.service) serves the code it started with: merged live-page work (T-3659, T-3662) stayed invisible for hours until a hand restart on 2026-11-08; it re-execs itself when the main checkout's plugin code changes, between requests, keeping its port
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a running sampo watch --web whose plugin tree changed re-execs within a minute and answers on the same port with the new code — verify with `nice -n 10 python3 plugin/tests/run.py test_live -k reloads_when_its_code_changes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] watch the plugin tree's git HEAD (or the code tree id) on the server's idle tick; on change, os.execv the same argv
## Resume here
## Docs impact
none: serve's docstring
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_live -k reloads_when_its_code_changes` → ✗ exit 1 · Ran 1 tests in 99.6s (1 jobs, 16 at a time; slowest: Reload 0s; cpu 0.9 s) / FAILED (1 classes: test_live.Reload) [ran] [tree dd4684a587fe] [world 3c28630d6b] (2026-11-09T15:58:33Z)
- (step 1) `python3 plugin/tests/run.py test_live -k reloads_when_its_code_changes` → exit 0 · Ran 1 tests in 15.2s (1 jobs, 16 at a time; slowest: Reload 1s; cpu 0.7 s) / OK [ran] [tree ed7af0c29ce1] [world 3c28630d6b] (2026-11-09T16:05:12Z)
- (ac 1) `python3 plugin/tests/run.py test_live -k reloads_when_its_code_changes` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: Reload 1s; cpu 0.7 s) / OK [ran] [tree ed7af0c29ce1] [world 3c28630d6b] (2026-11-09T16:05:16Z)
- `python3 plugin/tests/run.py test_live -k reloads_when_its_code_changes` → ✗ exit 1 · Ran 1 tests in 35.3s (1 jobs, 16 at a time; slowest: Reload 0s; cpu 3.3 s) / FAILED (1 classes: test_live.Reload) (start tree + this task's tests) [ran] [tree ed7af0c29ce1] [world 3c28630d6b] (2026-11-09T16:06:06Z)
- `python3 plugin/tests/run.py test_live -k reloads_when_its_code_changes` → exit 0 · Ran 1 tests in 13.9s (1 jobs, 16 at a time; slowest: Reload 1s; cpu 0.8 s) / OK [ran] [tree ed7af0c29ce1] [world 3c28630d6b] (2026-11-09T16:06:06Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_live -k reloads_when_its_code_changes` → exit 0 · Ran 1 tests in 54.8s (1 jobs, 16 at a time; slowest: Reload 1s; cpu 0.8 s) / OK [ran] [tree ed7af0c29ce1] [world 3c28630d6b] (2026-11-09T16:07:06Z)
- (audit edge) `self: read the diff: serve reads the plugin tree id (git rev-parse HEAD:./ at PLUGIN_ROOT) at start and every RELOAD_S between requests; a different non-empty id sets server.reload and leaves the loop through its finally (streams end, socket closed); cmd_live then removes live.url and execs the same argv pinned to the served port; FOREMAN_NO_BACKGROUND skips the exec; test_live is green` → git missing or the tree not a checkout: '' at start, never reloads; a git hiccup later ('') is not a change; an uncommitted edit in the main checkout: no reload until it is committed; port 0 at start: the re-exec pins the port it got, so the URL's port stays; a land merging several trains: one reload per changed tree, at most every 30 s [tree ed7af0c29ce1] (2026-11-09T16:07:06Z)
- (audit operator) `self: read the diff: serve reads the plugin tree id (git rev-parse HEAD:./ at PLUGIN_ROOT) at start and every RELOAD_S between requests; a different non-empty id sets server.reload and leaves the loop through its finally (streams end, socket closed); cmd_live then removes live.url and execs the same argv pinned to the served port; FOREMAN_NO_BACKGROUND skips the exec; test_live is green` → the systemd unit keeps its pid (execv), so Restart=on-failure is untouched; the log says 'new code: restarting'; an open tab's stream ends and its EventSource reconnects to the same port with its cookie [tree ed7af0c29ce1] (2026-11-09T16:07:06Z)
- (audit self) `self: read the diff: serve reads the plugin tree id (git rev-parse HEAD:./ at PLUGIN_ROOT) at start and every RELOAD_S between requests; a different non-empty id sets server.reload and leaves the loop through its finally (streams end, socket closed); cmd_live then removes live.url and execs the same argv pinned to the served port; FOREMAN_NO_BACKGROUND skips the exec; test_live is green` → no findings [tree ed7af0c29ce1] (2026-11-09T16:07:06Z)
## Log
- 2026-11-08T05:52:09Z created
- 2026-11-09T15:56:15Z set scope=['plugin/lib/sampo/live.py', 'plugin/tests/test_live.py', 'CHANGELOG.md']
- 2026-11-09T15:56:19Z lane: ~/.claude/foreman.lanes/T-3852 on foreman/T-3852
- 2026-11-09T15:56:31Z focused
- 2026-11-09T15:56:31Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-09T16:19:44Z done
- 2026-11-09T16:19:51Z committed ef4c2690b (1 file)
- 2026-11-09T16:49:56Z merged foreman/T-3852 in merge train
- 2026-11-09T16:49:58Z lane removed: ~/.claude/foreman.lanes/T-3852
- 2026-11-09T16:51:17Z verified: the full suite is green on a2dbb306c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3973 [FIX M, done, 3 steps] sampo lane land restarts itself on new code at a train boundary: a land outlives the trains that merge changes to Sampo's own modules (trai…
- T-4073 [FIX S, done, 1 steps] FIX: after the 2026-11-09 reboot, 11 loose git objects are empty (among them T-4071's fix commit 5205a5b47), so every git command here fail…
- T-3970 [FIX S, done, 3 steps] FIX: the land closes tasks with its own in-memory code (train._sampo calls cli.main in… — lesson: A long-lived process that judges the code…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_live.py
## Preflight
Changed in scope since this was planned (2026-11-08): CHANGELOG.md, plugin/lib/sampo/live.py, plugin/tests/test_live.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo watch --web (the live page server, sampo-live.service) looks at its committed plugin tree every 30 s and, once a merge changed it, re-execs itself in the same process on the same port, so landed live-page work shows without a hand restart; an open tab reconnects with the cookie it has (T-3852)
TITLE: the live page server reloads on new code (T-3852)
LESSON: a long-running server is a running process keeping stale code; it needs the land's own re-exec on a code change, not a person who notices
NUMBERS: one git rev-parse every 30 s; T-3659/T-3662 stayed invisible for hours on 2026-11-08
DOCS: none: serve's docstring
## Measurements
one git rev-parse every 30 s; T-3659/T-3662 stayed invisible for hours on 2026-11-08
## Why not caught
nothing tied a long-running server to the code it serves; only the land re-execed on new code
## Lessons
- a long-running server is a running process keeping stale code; it needs the land's own re-exec on a code change, not a person who notices
## Plan gaps
- failed first: step 1 watch the plugin tree's git HEAD (or the code tree id) on the server's idle tick; on change, os.exe…
## Files touched
- plugin/lib/sampo/live.py
- plugin/tests/test_live.py
