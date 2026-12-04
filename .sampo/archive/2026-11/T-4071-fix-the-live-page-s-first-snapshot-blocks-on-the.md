---
id: T-4071
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/live.py, plugin/tests/test_live.py]
depends_on: []
source: user
created: 2026-11-09T10:30:41Z
updated: 2026-11-09T16:25:51Z
base: 5db3025c361a0416a142edeb0f1cb5ceca33c92c
base_tree: 158353ff858e6f0b08279a83b2717a75c1b9f448
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-09T10:34:39Z
plan0_scope: [plugin/lib/sampo/live.py, plugin/tests/test_live.py]
verified: strong
lane_stop: merged 2026-11-09T16:19:14Z
lane_verified: d94739fbc7e77328aec2fe2fcd22c9c5cbefcb6d
---
# FIX: the live page's first snapshot blocks on the slow moon and card stats (12.8 s profiled; moonscale.status reads 569k rows), and concurrent clients each recompute it (live._cached has no single flight), so under load /api/state passed 120 s and the Board sat on 'waiting for the first snapshot' (T-3659 QA, 2026-11-09)
## Raw request
> FIX: the live page's first snapshot blocks on the slow moon and card stats (12.8 s profiled; moonscale.status reads 569k rows), and concurrent clients each recompute it (live._cached has no single flight), so under load /api/state passed 120 s and the Board sat on 'waiting for the first snapshot' (T-3659 QA, 2026-11-09)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a snapshot with a cold stats cache answers without waiting for the slow stats (they fill in on a later snapshot), and two concurrent cold snapshots compute the slow stats once — verify with `python3 plugin/tests/run.py test_live`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: test_live: a slow stats function never blocks the first snapshot and runs once for two concurrent callers
2. [x] fix: live.stats refreshes the slow part in one background thread and serves the last value (empty at first)
## Resume here
## Docs impact
none: live.stats and live._stale docstrings
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_live` → exit 0 · Ran 34 tests in 31.5s (34 jobs, 16 at a time; slowest: Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 26s, [ran] [tree 019083fbce8c] [world 3c28630d6b] (2026-11-09T14:47:48Z)
- (step 2) `python3 plugin/tests/run.py test_live` → exit 0 · Ran 34 tests in 31.5s (34 jobs, 16 at a time; slowest: Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 27s, [ran] [tree 019083fbce8c] [world 3c28630d6b] (2026-11-09T14:48:20Z)
- (ac 1) `python3 plugin/tests/run.py test_live` → exit 0 · Ran 34 tests in 31.5s (34 jobs, 16 at a time; slowest: Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 26s, [ran] [tree 019083fbce8c] [world 3c28630d6b] (2026-11-09T14:48:52Z)
- `python3 plugin/tests/run.py test_live` → ✗ exit 1 · Ran 96 tests in 34.1s (41 jobs, 16 at a time; slowest: Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 29s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 28s, (start tree + this task's tests) [ran] [tree 019083fbce8c] [world 3c28630d6b] (2026-11-09T14:50:00Z)
- `python3 plugin/tests/run.py test_live` → exit 0 · Ran 35 tests in 32.5s (35 jobs, 16 at a time; slowest: Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 26s, [ran] [tree 019083fbce8c] [world 3c28630d6b] (2026-11-09T14:50:00Z)
- (ac 1) `python3 plugin/tests/run.py test_live` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T14:50:00Z [ran] [tree 019083fbce8c] [world 3c28630d6b] (2026-11-09T14:50:02Z)
- (audit edge) `self: read the diff: live._stale serves the cached value (empty before the first) and starts one daemon thread per key when it is older than ttl and none is running; the thread stores the value, or keeps the old one when the fill raises, and leaves the busy map under the same lock; stats(p, wait=True) stays blocking for sampo ui's board cache and the tests; only the live snapshot's collector passes wait=False` → the first snapshot's stats hold closed_today and gap only, and the page's stats panel already renders an empty stats (EMPTY['stats'] is {}); a fill that raises keeps the last value and retries after SLOW_S; _CACHE.clear() in tests leaves a running refresh in the busy map until it ends, which only delays the next fill [tree 019083fbce8c] (2026-11-09T14:50:02Z)
- (audit adversary) `self: read the diff: live._stale serves the cached value (empty before the first) and starts one daemon thread per key when it is older than ttl and none is running; the thread stores the value, or keeps the old one when the fill raises, and leaves the busy map under the same lock; stats(p, wait=True) stays blocking for sampo ui's board cache and the tests; only the live snapshot's collector passes wait=False` → no input reaches the thread: the key is the project dir and fn is the module's own closure [tree 019083fbce8c] (2026-11-09T14:50:02Z)
- (audit self) `self: read the diff: live._stale serves the cached value (empty before the first) and starts one daemon thread per key when it is older than ttl and none is running; the thread stores the value, or keeps the old one when the fill raises, and leaves the busy map under the same lock; stats(p, wait=True) stays blocking for sampo ui's board cache and the tests; only the live snapshot's collector passes wait=False` → no findings [tree 019083fbce8c] (2026-11-09T14:50:02Z)
## Log
- 2026-11-09T10:30:41Z created
- 2026-11-09T10:32:55Z set status=planned, scope=['plugin/lib/sampo/live.py', 'plugin/tests/test_live.py']
- 2026-11-09T10:34:22Z lane: ~/.claude/foreman.lanes/T-4071 on foreman/T-4071
- 2026-11-09T10:34:39Z focused
- 2026-11-09T10:34:39Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-09T14:57:12Z done
- 2026-11-09T14:57:23Z committed 9243c567b (1 file)
- 2026-11-09T16:19:14Z merged foreman/T-4071 in merge train
- 2026-11-09T16:19:17Z lane removed: ~/.claude/foreman.lanes/T-4071
- 2026-11-09T16:25:51Z verified: the full suite is green on d94739fbc, which contains d94739fbc
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-3811-live-cpu-profile: Measured with plugin/tests/live_profile.py on foreman-4a056f (2,724 brief files in tasks/), niced, process CPU.
- research live-schema: Server: `sampo live [--port N]`
- research T-3811-review: Verdict: changes needed.** The fixes are small, but several cached collectors miss an input, and some now run on a longer TTL than before.
- decision 2026-11-05: standing (T-3054 miss): the merge queue puts the lanes the user is waiting to see first (the live page before internals), and while a merge waits fo…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_live.py
## Close fields
CHANGELOG: the live page (sampo watch --web) no longer waits on the card and moon totals: a snapshot serves the last ones and one background thread refreshes them, so a cold /api/state answers in under a second instead of 13 s, and clients arriving together no longer each read every moon (T-4071)
TITLE: the live page never waits on the slow stats (T-4071)
LESSON: a cache without single flight multiplies a slow fill by its concurrent readers; a page's optional slow field is served stale and refreshed once in the background
NUMBERS: cold snapshot 12.8 s to 0.67 s on this project (moonscale.status 6.95 s, smallcards.coverage 2.27 s, moonscale.pace 2.09 s moved off the request); /api/state had passed 120 s under load
DOCS: none: live.stats and live._stale docstrings
## Measurements
cold snapshot 12.8 s to 0.67 s on this project (moonscale.status 6.95 s, smallcards.coverage 2.27 s, moonscale.pace 2.09 s moved off the request); /api/state had passed 120 s under load
## Why not caught
test_live's projects hold no cards or moons, so the slow stats were instant there; nothing timed a snapshot on a real project until T-3659's screenshots came out empty
## Lessons
- a cache without single flight multiplies a slow fill by its concurrent readers; a page's optional slow field is served stale and refreshed once in the background
## Files touched
- plugin/lib/sampo/live.py
- plugin/tests/test_live.py
