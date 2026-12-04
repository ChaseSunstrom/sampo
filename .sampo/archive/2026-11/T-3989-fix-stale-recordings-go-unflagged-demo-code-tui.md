---
id: T-3989
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-08T19:09:33Z
updated: 2026-11-09T03:58:01Z
base: afbe9beafb221f7fbfaa7fde819392fc2684ac0b
base_tree: 946b8d1a88a331784fd2f677f7129e5ab590ff7b
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-08T20:48:59Z
plan0_scope: []
verified: strong
unproven: [data, docs, tui-unshot]
lane_stop: merged 2026-11-09T03:46:11Z
lane_verified: bb77d167e6cc523de09c801709068adc32e38384
---
# FIX: stale recordings go unflagged: demo/code-tui.mp4 (2026-10-20) and code-tui-tour.svg…
## Raw request
> FIX: stale recordings go unflagged: demo/code-tui.mp4 (2026-10-20) and code-tui-tour.svg (10-23) still show 'fm code tui' from before the 11-03 Sampo rename, and demo/demo.mp4, demo.cast and demo.svg (10-15) show 'fm demo' while site/build.py still publishes demo.svg; user 2026-11-08: 'why was the README and CC demo/sampo code demo never rerecorded'. Re-record the Sampo Code (smith tui) demo and demo.svg with demo/record.py, and add the missing check: loop.lag learns co-change from history and recordings never co-change with code, so add a doctor and next check that reads every recording's text (cast, jsonl, svg) for verbs and product names that no longer exist and flags a recording older than its depicted module's recent changes
## Interpretation
Reading 1: re-record the stale demos once. Reading 2: re-record them AND add the tripwire, since nothing flagged them for three weeks: the demo's own text still prints fm and guard, so a plain re-record would bake the old names in again. Taking reading 2, as the request says.
## Assumptions (confidence)
## Acceptance criteria
- [x] check_recordings flags a recording showing a retired name (fm, Foreman, a renamed verb), one older than STALE_DAYS whose module changed since, and one with no depicted module; passes a fresh one — verify with `python3 plugin/tests/run.py test_recordings`
- [x] sampo demo prints sampo commands and names, never fm or guard — verify with `python3 plugin/tests/run.py test_demo`
- [x] every recording in this repo is free of retired names, and demo.svg, demo.cast, demo.mp4, code-tui.mp4 and code-tui-tour.svg are re-recorded from today's code — verify with `python3 plugin/tests/run.py test_recordings`
## Non-goals
## Approach (options → choice → why)
1) A test that greps demo/ for fm and Foreman; fails if: a verb is renamed later (code to smith) or a recording only ages, since a test can't read the calendar without going red on a lane that didn't cause it. 2) use what exists: a doctor check (check_recordings) that reads every recording's text against the rename record cli.RENAMES plus the fm and Foreman names, and flags a recording older than STALE_DAYS whose depicted module changed since; scout's doctor probe already turns a doctor FAIL into an inbox item that sampo next then works; plus a repo test for the text half only (deterministic per tree); fails if: a new recording has no depicted module (handled: unmapped is flagged). 3) do less: delete the stale recordings nothing links; fails if: the user asked for them re-recorded, and the site still copies demo.svg. Choice 2 (85%): the doctor and next path exist, the text half gates every lane, the age half reaches the queue.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test_recordings: retired names, age, unmapped, and this repo's recordings (red first)
2. [x] doctor.check_recordings wired into sampo doctor
3. [x] demo.py prints sampo names; code-tui.jsonl's Ward line
4. [x] re-record demo.* (record.py, now sampo demo) and code-tui.mp4, code-tui-tour.svg
## Resume here
## Docs impact
README.md: the doctor recordings line; CHANGELOG.md: Everything else
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_recordings` → ✗ exit 1 · Ran 9 tests in 2.3s (2 jobs, 16 at a time; slowest: Recordings 0s, ThisRepo 0s; cpu 2.2 s) / FAILED (2 classes: test_recordings.Recordings, test_recordings.ThisRepo) [ran] [tree d48706b5833a] [world 3c28630d6b] (2026-11-08T20:51:36Z)
- (step 2) `python3 plugin/tests/run.py test_recordings.Recordings` → exit 0 · Ran 8 tests in 2.2s (1 jobs, 16 at a time; slowest: Recordings 0s; cpu 2.0 s) / OK [ran] [tree 8509b428110c] [world 3c28630d6b] (2026-11-08T20:52:46Z)
- (step 3) `python3 plugin/tests/run.py test_demo` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.9 s); 9 more green in the cache / OK [ran] [tree 75638bc04d24] [world 3c28630d6b] (2026-11-08T20:53:29Z)
- (step 4) `python3 plugin/tests/run.py test_recordings test_code_tui test_demo test_board_verbs` → exit 0 · Ran 49 tests in 7.6s (32 jobs, 16 at a time; slowest: Demo.test_pace_and_colour_for_a_recording 5s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 4s, Events 4s; cpu 34.5 s); 2 [ran] [tree 68d1b77445e6] [world 3c28630d6b] (2026-11-08T21:10:05Z)
- `python3 plugin/tests/run.py test_recordings` → ✗ exit 1 · Ran 9 tests in 2.9s (2 jobs, 16 at a time; slowest: Recordings 0s, ThisRepo 0s; cpu 2.7 s) / FAILED (2 classes: test_recordings.Recordings, test_recordings.ThisRepo) (start tree + this task's tests) [ran] [tree 9df73f804adb] [world 3c28630d6b] (2026-11-08T21:53:43Z)
- `python3 plugin/tests/run.py test_recordings` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: ThisRepo 0s; cpu 2.0 s); 8 more green in the cache / OK [ran] [tree 9df73f804adb] [world 3c28630d6b] (2026-11-08T21:53:43Z)
- (step 4) `python3 plugin/tests/run.py test_recordings test_scout test_doctor test_demo test_code_tui test_board_verbs` → exit 0 · Ran 218 tests in 15.2s (89 jobs, 16 at a time; slowest: Scout.test_dry_writes_nothing_and_never_refreshes_sources 11s, ViewsRepair 7s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary [ran] [tree a7362e764620] [world 3c28630d6b] (2026-11-08T21:54:20Z)
- (ac 1) `python3 plugin/tests/run.py test_recordings` → exit 0 · Ran 8 tests in 2.2s (1 jobs, 16 at a time; slowest: Recordings 0s; cpu 2.0 s); 1 more green in the cache / OK [ran] [tree a7362e764620] [world 3c28630d6b] (2026-11-08T21:54:36Z)
- (ac 2) `python3 plugin/tests/run.py test_demo` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Privacy 0s; cpu 1.4 s); 6 more green in the cache / OK [ran] [tree a7362e764620] [world 3c28630d6b] (2026-11-08T21:54:36Z)
- (ac 3) `python3 plugin/tests/run.py test_recordings` → exit 0 · Ran 8 tests in 2.2s (1 jobs, 16 at a time; slowest: Recordings 0s; cpu 2.0 s); 1 more green in the cache / OK [ran] [tree a7362e764620] [world 3c28630d6b] (2026-11-08T21:54:36Z)
- (audit intent) `self-review of the lane diff in the main thread (budget gate refuses subagents): doctor.recording_problems, check_recordings, scout.WORK_WARNS, the sampo names in demo.py and smithtui.py, the re-recorded demo and Smith TUI` → the README demo and the Smith TUI demo now type sampo commands; the doctor names any recording that still shows fm, the old product name or a renamed verb, and scout files it, so the next rename cannot leave a demo behind; the Claude Code recording maps to mods/foreman-ui and its re-record after T-3701 is T-4008 [tree a7362e764620] (2026-11-08T21:54:36Z)
- (audit edge) `self-review of the lane diff in the main thread (budget gate refuses subagents): doctor.recording_problems, check_recordings, scout.WORK_WARNS, the sampo names in demo.py and smithtui.py, the re-recorded demo and Smith TUI` → an uncommitted re-record is skipped for age; SVG words split across text elements still read; a staged binary no longer crashes check_git_hygiene; outside a Sampo checkout it passes; 32 ms per doctor run [tree a7362e764620] (2026-11-08T21:54:36Z)
- (audit operator) `self-review of the lane diff in the main thread (budget gate refuses subagents): doctor.recording_problems, check_recordings, scout.WORK_WARNS, the sampo names in demo.py and smithtui.py, the re-recorded demo and Smith TUI` → age only WARNs, so sampo check never goes red with the calendar; the WARN detail is a fixed date, so scout files one inbox item, not one a day; every line names its remake command [tree a7362e764620] (2026-11-08T21:54:36Z)
- (audit adversary) `self-review of the lane diff in the main thread (budget gate refuses subagents): doctor.recording_problems, check_recordings, scout.WORK_WARNS, the sampo names in demo.py and smithtui.py, the re-recorded demo and Smith TUI` → reads only git-tracked files under demo and docs/assets/screens, runs git with argument lists, no shell and no network [tree a7362e764620] (2026-11-08T21:54:36Z)
- (audit self) `self-review in the main thread, recorded on the close` → no findings: tests and the full gate green [tree a7362e764620] (2026-11-08T22:00:28Z)
## Log
- 2026-11-08T19:09:33Z created
- 2026-11-08T19:09:40Z set priority=urgent
- 2026-11-08T20:48:51Z planned: it has criteria and steps
- 2026-11-08T20:48:53Z lane: ~/.claude/foreman.lanes/T-3989 on foreman/T-3989
- 2026-11-08T20:48:59Z focused
- 2026-11-08T20:48:59Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-08T21:53:43Z scope: smithtui.py, demo.py, record.py, scout.py and their tests print or file the recordings; check_git_hygiene crashed on the staged mp4 re-record
- 2026-11-08T22:00:04Z done
- 2026-11-08T22:00:09Z committed 5d4abd365 (19 files)
- 2026-11-08T22:00:33Z includes T-4009: Catch it earlier: nothing read the recordings: the rename sweep grepped source files,…
- 2026-11-08T23:35:16Z land: parked: conflicts with foreman/build: plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py
- 2026-11-09T03:46:11Z merged foreman/T-3989 in merge train
- 2026-11-09T03:46:14Z lane removed: ~/.claude/foreman.lanes/T-3989
- 2026-11-09T03:58:01Z verified: the full suite is green on 980336296, which contains bb77d167e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-2845 [FEATURE M, done, 2 steps] Every parser that reads typed commands or goals accepts sampo as well as fm (cost, repeats, friction, bench, long, smithtui, smith, man…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Why not caught
nothing read the recordings: the rename sweep grepped source files, and casts, SVGs and event logs were never scanned; doctor.check_recordings now does
## Lessons
- A recording is code that never runs: anything that prints a name needs a check that reads its recordings, or a rename leaves every demo behind
## Plan gaps
- failed first: step 1 test_recordings: retired names, age, unmapped, and this repo's recordings (red first)
## Files touched
- CHANGELOG.md
- README.md
- demo/code-tui-tour.svg
- demo/code-tui.jsonl
- demo/code-tui.mp4
- demo/demo.cast
- demo/demo.mp4
- demo/demo.svg
- demo/record.py
- plugin/lib/sampo/demo.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/scout.py
- plugin/lib/sampo/smithtui.py
- plugin/tests/test_board_verbs.py
- plugin/tests/test_code_tui.py
- plugin/tests/test_demo.py
- plugin/tests/test_doctor.py
- plugin/tests/test_recordings.py
- plugin/tests/test_scout.py
## Close fields
CHANGELOG: `sampo doctor` now checks the recordings in `demo/` and `docs/assets/screens/`. It fails when one shows a retired name (`fm`, Foreman, a renamed verb such as `sampo code`), warns when one is over 21 days old with its code changed since, and names the command that remakes it; Sampo's scout files either as work. `sampo demo` now prints `sampo` commands, and its recording, the Sampo Code video and the tour SVG are re-recorded from today's code (T-3989).
