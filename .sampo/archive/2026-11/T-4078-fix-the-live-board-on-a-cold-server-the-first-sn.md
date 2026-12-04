---
id: T-4078
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/web/live/board.js, plugin/web/live/live.css, plugin/tests/test_board.py, CHANGELOG.md]
depends_on: [T-4076]
source: discovered
created: 2026-11-09T15:02:18Z
updated: 2026-11-09T17:10:05Z
base: 31273e29cd1d741baa6eb505c1a769e6fcde517a
base_tree: 1d0670b902fb1d408e17cd2ca46b5c8aaae5e87b
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-09T16:44:14Z
plan0_scope: [plugin/web/live/board.js, plugin/web/live/live.css, plugin/tests/test_board.py, CHANGELOG.md]
verified: strong
unproven: [ui-unshot]
lane_stop: merged 2026-11-09T17:06:04Z
lane_verified: c303d6d0bcacaac93509cf0bbf5fc5555455c382
---
# FIX: the Board's loop panel says 'no task in focus' before the first snapshot arrives; the live page's light green #0E8A5F near-duplicates the Board's #0A8656
## Raw request
> FIX: the live Board on a cold server: the first snapshot can arrive after ~1-2 s under load (sampo shot's 1.25 s window caught 'waiting for the first snapshot' at 1600 light, 2026-11-09), and meanwhile the loop panel says 'no task in focus' though nothing was read yet; the page should fetch /api/state at once and say waiting in every panel until it lands; also merge the near-duplicate greens #0A8656/#0E8A5F that sampo critique found
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] before any snapshot the loop panel draws 'waiting for the first snapshot', after one with no focus 'no task in focus'; live.css's green is the Board's #0a8656 — verify with `python3 plugin/tests/run.py test_board`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in test_board for the loop panel before and after the first update
2. [x] board.js draws waiting until the first update; live.css green merged
## Resume here
## Docs impact
none: the panel's own text
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_board -k waits_until_the_first_snapshot` → ✗ exit 1 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Model 0s; cpu 0.5 s) / FAILED (1 classes: test_board.Model) [ran] [tree cf6850d54fca] [world 3c28630d6b] (2026-11-09T16:44:33Z)
- (step 1) `python3 plugin/tests/run.py test_board -k waits_until_the_first_snapshot` → exit 0 · Ran 1 tests in 119.7s (1 jobs, 16 at a time; slowest: Model 0s; cpu 0.8 s) / OK [ran] [tree f15639a2d14b] [world 3c28630d6b] (2026-11-09T16:47:15Z)
- (step 2) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 19 tests in 65.9s (10 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 5s, BoardVerbs.test_round_close_tags_head_and_lists_the_tasks_closed_since [ran] [tree f15639a2d14b] [world 3c28630d6b] (2026-11-09T16:48:21Z)
- (ac 1) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 7 tests in 3.7s (1 jobs, 16 at a time; slowest: BoardSurfaces 1s; cpu 3.5 s); 45 more green in the cache / OK [ran] [tree f15639a2d14b] [world 3c28630d6b] (2026-11-09T16:48:25Z)
- `python3 plugin/tests/run.py test_board -k waits_until_the_first_snapshot` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Model 0s; cpu 2.0 s) / FAILED (1 classes: test_board.Model) (start tree + this task's tests) [ran] [tree f15639a2d14b] [world 3c28630d6b] (2026-11-09T16:48:29Z)
- `python3 plugin/tests/run.py test_board -k waits_until_the_first_snapshot` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Model 0s; cpu 0.5 s) / OK [ran] [tree f15639a2d14b] [world 3c28630d6b] (2026-11-09T16:48:29Z)
- (ac 1) `python3 plugin/tests/run.py test_board` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T16:48:25Z [ran] [tree f15639a2d14b] [world 3c28630d6b] (2026-11-09T16:48:31Z)
- (audit intent) `self: read the diff: board.js's idle(dk) picks the loop panel's empty text from the panel's data key, '' before any update and the JSON of the data after (null is 'null'), and the paint path uses it in place of the fixed 'no task in focus'; idle is exported beside boardModel for the node test; live.css's --green is #0a8656, the Board token's value; test_board is green (41)` → the request's three parts: the loop panel waits until the first snapshot (done), the page fetches /api/state at once (it already does: live.js load() fetches it before opening the stream), the greens merged (done); 'waiting in every panel' holds already, as the other panels draw nothing until their data lands [tree f15639a2d14b] (2026-11-09T16:48:31Z)
- (audit edge) `self: read the diff: board.js's idle(dk) picks the loop panel's empty text from the panel's data key, '' before any update and the JSON of the data after (null is 'null'), and the paint path uses it in place of the fixed 'no task in focus'; idle is exported beside boardModel for the node test; live.css's --green is #0a8656, the Board token's value; test_board is green (41)` → a snapshot whose loop data is null after a non-null one: dk 'null', 'no task in focus'; the All-projects mode carries loop data, never ''; the dark theme's green is unchanged (live.css sets it for light only) [tree f15639a2d14b] (2026-11-09T16:48:31Z)
- (audit design) `self: read the diff: board.js's idle(dk) picks the loop panel's empty text from the panel's data key, '' before any update and the JSON of the data after (null is 'null'), and the paint path uses it in place of the fixed 'no task in focus'; idle is exported beside boardModel for the node test; live.css's --green is #0a8656, the Board token's value; test_board is green (41)` → one shade of green across the live page and the Board now, so a state reads the same in both [tree f15639a2d14b] (2026-11-09T16:48:31Z)
- (audit self) `self: read the diff: board.js's idle(dk) picks the loop panel's empty text from the panel's data key, '' before any update and the JSON of the data after (null is 'null'), and the paint path uses it in place of the fixed 'no task in focus'; idle is exported beside boardModel for the node test; live.css's --green is #0a8656, the Board token's value; test_board is green (41)` → no findings [tree f15639a2d14b] (2026-11-09T16:48:31Z)
## Log
- 2026-11-09T15:02:18Z created
- 2026-11-09T15:26:25Z planned from capture
- 2026-11-09T15:26:43Z set depends_on=['T-4076']
- 2026-11-09T16:44:06Z lane: ~/.claude/foreman.lanes/T-4078 on foreman/T-4078
- 2026-11-09T16:44:14Z focused
- 2026-11-09T16:44:14Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-09T16:51:19Z done
- 2026-11-09T16:51:24Z committed a08d2d793 (1 file)
- 2026-11-09T17:06:04Z merged foreman/T-4078 in merge train
- 2026-11-09T17:06:05Z lane removed: ~/.claude/foreman.lanes/T-4078
- 2026-11-09T17:10:05Z verified: the full suite is green on c303d6d0b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4076 [FIX S, done, 3 steps] FIX: Board QA round 1 (T-3659 step 7, 2026-11-09 shots at 1600/900/390 light and dark): the lanes panel says 75 lanes but draws 16 with no …
- T-4077 [FEATURE S, dropped, 0 steps] Catch it earlier (T-4071): test_live's projects hold no cards or moons, so the slow…
- T-4071 [FIX S, done, 2 steps] FIX: the live page's first snapshot blocks on the slow moon and card stats (12.8 s profiled; moonscale.status reads 569k rows), and concurr…
- decision 2026-10-31: Genesis gen 1's tower step waits on Mission 3's critique (T-2221, blocked: the cold read doesn't converge on it after 18 puts; proposal T-2246 goes …
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_board.py, plugin/tests/test_cli.py, plugin/tests/test_design_surfaces.py, plugin/tests/test_design_tokens.py, plugin/tests/test_docs.py, p…
## Preflight
Changed in scope since this was planned (2026-11-09): CHANGELOG.md; re-ground the plan against them before editing
## Close fields
CHANGELOG: the live Board's loop panel says 'waiting for the first snapshot' until the page's first update and 'no task in focus' only after a snapshot with nothing in focus; the live page's green is the Board's #0a8656, merging the near-duplicate #0E8A5F (T-4078)
TITLE: the Board's loop panel waits for the first snapshot (T-4078)
LESSON: an empty state must tell 'nothing read yet' from 'read, and nothing there'; a panel that draws before data arrives otherwise states a fact it hasn't read
NUMBERS: one panel, one colour token
DOCS: none: the panel's own text
## Measurements
one panel, one colour token
## Why not caught
the Board's tests drew panels from snapshots only; nothing drew a panel before its first update
## Lessons
- an empty state must tell 'nothing read yet' from 'read, and nothing there'; a panel that draws before data arrives otherwise states a fact it hasn't read
## Plan gaps
- failed first: step 1 red test in test_board for the loop panel before and after the first update
## Files touched
- plugin/tests/test_board.py
- plugin/web/live/board.js
- plugin/web/live/live.css
