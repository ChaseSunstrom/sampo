---
id: T-4058
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/tests/test_run_cache.py, plugin/tests/probe.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T09:26:13Z
updated: 2026-11-11T08:56:33Z
base: e9ba490f5045de1bdd10a307ddd8b72b80a4f745
verified: strong
---
# FIX: macOS CI (experimental) red on two classes since at least f3428d8:…
## Raw request
> FIX: macOS CI (experimental) red on two classes since at least f3428d8: test_bench_hooks.HotPathImports (PostToolUse loads subprocess/threading via bus._proc running ps where there is no /proc, bus.py:165<178, plus shutil via runcover._which) and test_run_cache.Recorder (probe.py exits non-zero on macOS)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a tool call's seen marker reuses the claude pid the marker already names and, without /proc, never walks the process chain (no ps, no subprocess import on PostToolUse); SessionStart writes the marker with the pid — verify with `python3 plugin/tests/run.py test_hooks.PostToolUse test_hooks.OtherSessionMarkers test_bench_hooks.HotPathImports`
- [x] test_run_cache.Recorder's probe failures carry the probe's stderr, so the macOS run names its cause; the fix is captured (T-4066) — verify with `python3 plugin/tests/run.py test_run_cache`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: _touch_seen reuses the marker's pid; without /proc a new marker gets 0 without walking
2. [x] fix: hooks._seen_pid; session_start writes the marker with walk=True
3. [x] Recorder: read probe.py's macOS failure and fix or capture it
## Resume here
## Docs impact
none: hooks._seen_pid's docstring
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks.PostToolUse test_hooks.OtherSessionMarkers test_bench_hooks.HotPathImports` → exit 0 · Ran 10 tests in 4.1s (2 jobs, 16 at a time; slowest: HotPathImports 2s, OtherSessionMarkers 1s; cpu 4.4 s); 7 more green in the cache / OK [ran] [tree 9b7976f0de4e] [world 3c28630d6b] (2026-11-09T10:15:06Z)
- (step 2) `python3 plugin/tests/run.py test_hooks.PostToolUse test_hooks.OtherSessionMarkers test_bench_hooks.HotPathImports` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 17 more green in the cache / OK [ran] [tree 9b7976f0de4e] [world 3c28630d6b] (2026-11-09T10:15:07Z)
- (step 3) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 20 tests in 3.5s (2 jobs, 16 at a time; slowest: EndToEnd 1s, Main 0s; cpu 3.9 s); 51 more green in the cache / OK [ran] [tree 9b7976f0de4e] [world 3c28630d6b] (2026-11-09T10:15:11Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.PostToolUse test_hooks.OtherSessionMarkers test_bench_hooks.HotPathImports` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 17 more green in the cache / OK [ran] [tree 9b7976f0de4e] [world 3c28630d6b] (2026-11-09T10:15:12Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 0 tests in 1.2s (0 jobs, 16 at a time; slowest: ; cpu 1.0 s); 71 more green in the cache / OK [ran] [tree 9b7976f0de4e] [world 3c28630d6b] (2026-11-09T10:15:14Z)
- `python3 plugin/tests/run.py test_hooks.PostToolUse test_hooks.OtherSessionMarkers test_bench_hooks.HotPathImports` → exit 0 · Ran 15 tests in 4.5s (2 jobs, 16 at a time; slowest: PostToolUse 1s, OtherSessionMarkers 1s; cpu 4.6 s); 2 more green in the cache / OK (start tree + this task's tests) [ran] [tree 9b7976f0de4e] [world 3c28630d6b] (2026-11-09T10:15:23Z)
- `python3 plugin/tests/run.py test_hooks.PostToolUse test_hooks.OtherSessionMarkers test_bench_hooks.HotPathImports` → exit 0 · Ran 10 tests in 4.2s (2 jobs, 16 at a time; slowest: HotPathImports 2s, OtherSessionMarkers 1s; cpu 4.6 s); 7 more green in the cache / OK [ran] [tree 9b7976f0de4e] [world 3c28630d6b] (2026-11-09T10:15:23Z)
- `python3 plugin/tests/run.py test_hooks.OtherSessionMarkers` → ✗ exit 1 · Ran 8 tests in 1.3s (1 jobs, 16 at a time; slowest: OtherSessionMarkers 1s; cpu 1.2 s) / FAILED (1 classes: test_hooks.OtherSessionMarkers) [ran] [tree 11033edc546f] [world 3c28630d6b] (2026-11-09T10:15:42Z)
- `python3 plugin/tests/run.py test_hooks.OtherSessionMarkers` → exit 0 · Ran 8 tests in 2.3s (1 jobs, 16 at a time; slowest: OtherSessionMarkers 1s; cpu 2.1 s) / OK [ran] [tree 9b7976f0de4e] [world 3c28630d6b] (2026-11-09T10:15:44Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.PostToolUse test_hooks.OtherSessionMarkers test_bench_hooks.HotPathImports` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T10:15:23Z [ran] [tree 9b7976f0de4e] [world 3c28630d6b] (2026-11-09T10:15:56Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T10:15:14Z [ran] [tree 9b7976f0de4e] [world 3c28630d6b] (2026-11-09T10:15:56Z)
- (audit intent) `self: read the diff: hooks._seen_pid returns the marker's own nonzero pid, else walks the chain when walk (SessionStart) or /proc exists, else 0; session_start calls _touch_seen(walk=True) after the one-off return, right after it removed the session's old files, so a new process or /clear never keeps a stale pid; ran the PostToolUse hook in-process with /proc hidden: no heavy module imported; test_run_cache.record asserts the probe's exit with its stderr` → macOS CI's HotPathImports names no heavy module for PostToolUse (the no-procfs simulation imports none), Linux keeps the walked pid on a marker's first write, and the Recorder failure now explains itself (fix captured as T-4066) [tree 9b7976f0de4e] (2026-11-09T10:15:56Z)
- (audit adversary) `self: read the diff: hooks._seen_pid returns the marker's own nonzero pid, else walks the chain when walk (SessionStart) or /proc exists, else 0; session_start calls _touch_seen(walk=True) after the one-off return, right after it removed the session's old files, so a new process or /clear never keeps a stale pid; ran the PostToolUse hook in-process with /proc hidden: no heavy module imported; test_run_cache.record asserts the probe's exit with its stderr` → a marker is '<pid> <slug>' in the user's own state dir; a garbled or hostile one (text, negative, huge) reads as no pid and is recomputed or written 0; a pid kept from an old process can't outlive a SessionStart, which removes the marker first; readers still compare pids only to tell a resume from another session, never to signal or kill [tree 9b7976f0de4e] (2026-11-09T10:15:56Z)
- (audit edge) `self: read the diff: hooks._seen_pid returns the marker's own nonzero pid, else walks the chain when walk (SessionStart) or /proc exists, else 0; session_start calls _touch_seen(walk=True) after the one-off return, right after it removed the session's old files, so a new process or /clear never keeps a stale pid; ran the PostToolUse hook in-process with /proc hidden: no heavy module imported; test_run_cache.record asserts the probe's exit with its stderr` → worker and lane-runner sessions still write no marker (the early return is before the walk); a one-off session's start writes none; a clock set back still reads the marker as stale [tree 9b7976f0de4e] (2026-11-09T10:15:56Z)
## Log
- 2026-11-09T09:26:13Z created
- 2026-11-09T10:12:24Z planned: it has criteria and steps
- 2026-11-09T10:12:24Z set status=planned, scope=['plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_run_cache.py', 'plugin/tests/probe.py', 'CHANGELOG.md']
- 2026-11-09T10:12:33Z criterion 1 verify: `python3 plugin/tests/run.py test_hooks.PostToolUse test_hooks.SessionMarkers test_bench_hooks.HotPathImports` → `python3 plugin/tests/run.py test_hooks.PostToolUse test_hooks.OtherSessionMarkers test_bench_hooks.HotPathImports`
- 2026-11-09T10:12:46Z lane: ~/.claude/foreman.lanes/T-4058 on foreman/T-4058
- 2026-11-09T10:14:34Z criterion 2 text: test_run_cache.Recorder's macOS failure is diagnosed: fixed, or captured with its cause → test_run_cache.Recorder's probe failures carry the probe's stderr, so the macOS run names its cause; the fix is captured (T-4066)
- 2026-11-09T10:14:40Z step 4 removed: list
- 2026-11-09T10:15:06Z start point recorded late (no focus had kept one): its diff starts at e9ba490
- 2026-11-09T10:16:00Z done
- 2026-11-09T10:16:03Z committed b5c2e1d08 (1 file)
- 2026-11-11T08:56:33Z lane removed: ~/.claude/foreman.lanes/T-4058
## Follow-ups captured
## Close fields
CHANGELOG: a tool call no longer walks the process chain for the session marker's Claude pid: it reuses the pid the marker holds (SessionStart writes it), and without /proc (macOS) it never spawns ps on the hot path (T-4058)
TITLE: the session marker's pid is found once, at SessionStart (T-4058)
LESSON: a fallback that is cheap on Linux (/proc reads) can be a process spawn per call elsewhere; hot paths need the no-procfs case simulated, not assumed
NUMBERS: a PostToolUse refresh without /proc ran up to 12 ps calls and imported subprocess, threading, signal, contextlib; after, none (simulated with /proc hidden in-process)
DOCS: none: hooks._seen_pid's docstring
## Measurements
a PostToolUse refresh without /proc ran up to 12 ps calls and imported subprocess, threading, signal, contextlib; after, none (simulated with /proc hidden in-process)
## Why not caught
HotPathImports runs on Linux CI, where /proc makes the walk import nothing; only the experimental macOS job had no procfs, and its red was read as noise
## Lessons
- a fallback that is cheap on Linux (/proc reads) can be a process spawn per call elsewhere; hot paths need the no-procfs case simulated, not assumed
