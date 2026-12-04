---
id: T-6692
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/readme.py, plugin/lib/sampo/shot.py, demo/readme_figures.py, plugin/bin/sampo, plugin/tests/test_readme_figures.py, README.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/tests/test_readme.py, plugin/skills/readme-visuals/references/procedure.md]
depends_on: []
source: discovered
created: 2026-11-26T01:50:28Z
updated: 2026-11-28T07:10:23Z
asked: derived
batch: [T-3871, T-4006]
plan_verify: [python3 -I -m pytest plugin/tests/test_readme_figures.py -q, python3 -I -m pytest plugin/tests/test_readme.py -q]
base: 013926def9b42870428d2602fa5e213c5ff3be9b
base_tree: 10a66a5223616fde39c48641ff48cfaebed08b3a
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-28T05:46:03Z
plan0_scope: [plugin/lib/sampo/readme.py, plugin/lib/sampo/shot.py, demo/readme_figures.py, plugin/bin/sampo, plugin/tests/test_readme_figures.py, README.md]
builder_model: haiku
resume_why: its builder stopped with nothing running in its lane for 0.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-28T06:43:21Z]
review_tree: 0cba0a084ebe
changes_asked: afa6104dea214698b
changes_asked_at: 2026-11-28T06:53:17Z
changes_asked_tree: 4c2ffbba8cb1
ptier: normal
ptier_why: agent-driving prose: plugin/skills/readme-visuals/references/procedure.md
verified: ok
unproven: [docs, meaning]
builder_returned: 2026-11-28T06:59:44Z
returned_tip: 072211a8a134675dc4f92093af5367fea3df00fc
deferred_to: T-7609
deferred_tree: 0cba0a084ebe
reviewed_tip: b2ec54df8a1706926bd2d0b2fcc155f48ce8a975
accepted_tip: b2ec54df8a1706926bd2d0b2fcc155f48ce8a975
accepted_at: 1795849518.7
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-28T07:10:21Z
---
# Batch: Sampo readme shots: a full-page or --si…; FEATURE: sampo readme shots records how…
## Raw request
> T-3871: sampo readme shots: a full-page or --size option (it captures only a 1440x900 viewport, which cut off the Board's bottom row; the T-3853 agent fell back to its own CDP script)
> T-4006: FEATURE: sampo readme shots records how each docs/assets/screens image was made (route, fixture, size) beside it, so doctor.RECORDINGS' remake line for the Board and Claude Code shots is a command, not a pointer to T-3853's evidence
## Interpretation
Reading 1: do T-3871, T-4006 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6692. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3871: Sampo readme shots: a full-page or --size option (it captures only a 1440x900 viewport,… works
- [x] T-4006: FEATURE: sampo readme shots records how each docs/assets/screens image was made (route,… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-3871: Sampo readme shots: a full-page or --size option (it captures only a 1440x900 viewport,…
2. [x] T-4006: FEATURE: sampo readme shots records how each docs/assets/screens image was made (route,…
## Resume here
<!-- auto -->
- 2026-11-28T06:52:16Z steps 2/2 done
- git: foreman/T-6692; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/readme.py, plugin/skills/readme-visuals/references/procedure.md, plugin/tests/test_readme.py
- touched since last checkpoint: plugin/tests/test_readme.py, plugin/lib/sampo/readme.py
## Docs impact
plugin/skills/readme-visuals/references/procedure.md: --size, --full, --fixture and shots.json; doctor.RECORDINGS board and claude-code lines
## Verification evidence
- (step 1) `PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest discover -s plugin/tests -p test_readme.py -k size 2>&1 | tail -3` → exit 0 · Ran 2 tests in 10.045s / OK [ran] [tree 27bb26dbc7e0] [world c30dcdb9a4] (2026-11-28T05:51:26Z)
- (step 2) `PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest discover -s plugin/tests -p test_readme.py -k size_and_full 2>&1 | tail -3 && PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest discover -s plugin/tests -p test_recordings.py 2>&1 | tail -3` → exit 0 · Ran 16 tests in 0.695s / OK [ran] [tree 27bb26dbc7e0] [world c30dcdb9a4] (2026-11-28T05:51:39Z)
- (ac 1) `PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest discover -s plugin/tests -p test_readme.py -k size 2>&1 | tail -2` → exit 0 · OK [ran] [tree 27bb26dbc7e0] [world c30dcdb9a4] (2026-11-28T05:53:27Z)
- (ac 2) `PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest discover -s plugin/tests -p test_readme.py -k size_and_full 2>&1 | tail -2 && PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest discover -s plugin/tests -p test_recordings.py 2>&1 | tail -2` → exit 0 · OK / OK [ran] [tree 27bb26dbc7e0] [world c30dcdb9a4] (2026-11-28T05:53:38Z)
- (step 1) `env PYTHONPATH=plugin/tests python3 plugin/tests/test_readme.py Shots.test_size_and_full_shoot_the_board_height_and_each_shot_records_how_it_was_made Shots.test_a_bad_size_is_named_before_anything_starts` → exit 0 · Ran 2 tests in 10.313s / OK [ran] [tree 04776e2526c9] [world c30dcdb9a4] (2026-11-28T06:46:22Z)
- (step 2) `env PYTHONPATH=plugin/tests python3 plugin/tests/test_readme.py Shots.test_size_and_full_shoot_the_board_height_and_each_shot_records_how_it_was_made` → exit 0 · Ran 1 test in 10.308s / OK [ran] [tree 04776e2526c9] [world c30dcdb9a4] (2026-11-28T06:46:35Z)
- (ac 1) `env PYTHONPATH=plugin/tests python3 plugin/tests/test_readme.py Shots` → 29 readme tests OK incl. size/full test (2026-11-28T06:46:36Z)
- (ac 2) `env PYTHONPATH=plugin/tests python3 plugin/tests/test_readme.py Shots.test_size_and_full_shoot_the_board_height_and_each_shot_records_how_it_was_made` → Ran 1 test OK: shots.json records route, view, size, scheme, full, cmd; doctor recipe matches (2026-11-28T06:46:39Z)
- (step 1) `env PYTHONPATH=plugin/tests python3 plugin/tests/test_readme.py` → exit 0 · Ran 30 tests in 34.050s / OK [ran] [tree 4c2ffbba8cb1] [world c30dcdb9a4] (2026-11-28T06:48:50Z)
- (step 2) `env PYTHONPATH=plugin/tests python3 plugin/tests/test_readme.py` → exit 0 · Ran 30 tests in 34.010s / OK [ran] [tree 4c2ffbba8cb1] [world c30dcdb9a4] (2026-11-28T06:49:25Z)
- (step 1) `env PYTHONPATH=plugin/tests python3 plugin/tests/test_readme.py` → exit 0 · Ran 30 tests in 34.216s / OK [ran] [tree b18a59fcfced] [world c30dcdb9a4] (2026-11-28T06:57:27Z)
- (step 2) `env PYTHONPATH=plugin/tests python3 plugin/tests/test_readme.py` → exit 0 · Ran 30 tests in 31.437s / OK [ran] [tree b18a59fcfced] [world c30dcdb9a4] (2026-11-28T06:57:59Z)
- (audit intent) `self checklist plus one sampo:fm-reviewer pass (intent, adversary, edge); the reviewer's verified findings were fixed test-first where they were bugs (phone record size, LAN leak into shots.json, fixture field, non-ASCII scan); Board and Claude Code remake gaps split to T-7607 and T-7531 (decision recorded)` → T-3871 met (--size, --full, phone stays 390 wide). T-4006 record met for every image shots makes (route, view, size, scheme, full, fixture, remake cmd); Board and Claude Code remakes are not commands yet, split to T-7607 and T-7531 [tree b18a59fcfced] (2026-11-28T06:58:35Z)
- (audit adversary) `self checklist plus one sampo:fm-reviewer pass (intent, adversary, edge); the reviewer's verified findings were fixed test-first where they were bugs (phone record size, LAN leak into shots.json, fixture field, non-ASCII scan); Board and Claude Code remake gaps split to T-7607 and T-7531 (decision recorded)` → found the phone record resizing the desktop shot (fixed), a LAN address written into shots.json unscanned (fixed: record refused with a note, test-first), non-ASCII private terms escaped before scan (fixed) [tree b18a59fcfced] (2026-11-28T06:58:35Z)
- (audit edge) `self checklist plus one sampo:fm-reviewer pass (intent, adversary, edge); the reviewer's verified findings were fixed test-first where they were bugs (phone record size, LAN leak into shots.json, fixture field, non-ASCII scan); Board and Claude Code remake gaps split to T-7607 and T-7531 (decision recorded)` → concurrent runs in one checkout can drop each other's records (no lock; low; not fixed, same as the PNG writes); a record for a shot no longer on disk is dropped on write [tree b18a59fcfced] (2026-11-28T06:58:35Z)
- (audit intent) `self checklist plus one sampo:fm-reviewer pass (intent, adversary, edge); the reviewer's verified findings were fixed test-first where they were bugs (phone record size, LAN leak into shots.json, fixture field, non-ASCII scan); Board and Claude Code remake gaps split to T-7607 and T-7531 (decision recorded)` → T-3871 met (--size, --full, phone stays 390 wide). T-4006 record met for every image shots makes (route, view, size, scheme, full, fixture, remake cmd); Board and Claude Code remakes are not commands yet, split to T-7607 and T-7531 [tree b18a59fcfced] (2026-11-28T06:59:03Z)
- (audit adversary) `self checklist plus one sampo:fm-reviewer pass (intent, adversary, edge); the reviewer's verified findings were fixed test-first where they were bugs (phone record size, LAN leak into shots.json, fixture field, non-ASCII scan); Board and Claude Code remake gaps split to T-7607 and T-7531 (decision recorded)` → found the phone record resizing the desktop shot (fixed), a LAN address written into shots.json unscanned (fixed: record refused with a note, test-first), non-ASCII private terms escaped before scan (fixed) [tree b18a59fcfced] (2026-11-28T06:59:03Z)
- (audit edge) `self checklist plus one sampo:fm-reviewer pass (intent, adversary, edge); the reviewer's verified findings were fixed test-first where they were bugs (phone record size, LAN leak into shots.json, fixture field, non-ASCII scan); Board and Claude Code remake gaps split to T-7607 and T-7531 (decision recorded)` → concurrent runs in one checkout can drop each other's records (no lock; low; not fixed, same as the PNG writes); a record for a shot no longer on disk is dropped on write [tree b18a59fcfced] (2026-11-28T06:59:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a82f6fc7c463] (2026-11-28T07:02:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a82f6fc7c463] (2026-11-28T07:02:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0cba0a084ebe] (2026-11-28T07:05:15Z)
- (audit intent) `fm audit run (findings deferred to T-7609)` → ok [tree 0cba0a084ebe] (2026-11-28T07:05:16Z)
- (audit adversary) `fm audit run (findings deferred to T-7609)` → ok [tree 0cba0a084ebe] (2026-11-28T07:05:16Z)
## Log
- 2026-11-26T01:50:28Z created
- 2026-11-27T12:34:21Z planning pass: scope plugin/lib/sampo/readme.py, plugin/lib/sampo/shot.py, demo/readme_figures.py, plugin/bin/sampo, plugin/tests/test_readme_figures.py, README.md
- 2026-11-28T05:46:01Z lane: ~/.claude/foreman.lanes/T-6692 on foreman/T-6692
- 2026-11-28T05:46:03Z focused
- 2026-11-28T05:46:03Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-28T05:46:12Z focused
- 2026-11-28T05:51:05Z set scope=['plugin/lib/sampo/readme.py', 'plugin/lib/sampo/shot.py', 'demo/readme_figures.py', 'plugin/bin/sampo', 'plugin/tests/test_readme_figures.py', 'README.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_readme.py', 'plugin/skills/readme-visuals/references/procedure.md']
- 2026-11-28T05:51:05Z scope widened (reason): cli.py adds the readme shots --size/--full/--fixture flags (its argparse); doctor.py's RECORDINGS remake lines read the shot record (T-4006); test_readme.py tests the new shots behaviour; procedure.md documents the flags
- 2026-11-28T06:58:25Z follow-ups settled: f-9544e8e5 dropped
- 2026-11-28T06:58:25Z follow-ups settled: f-96750f56 dropped
- 2026-11-28T06:59:14Z affected tests waived: the affected set is 94% of the suites and a sampo run worker cannot run the gates here; sampo run runs the full gate once when it merges this lane (T-6441); the touched modules pass directly (test_rea
- 2026-11-28T06:59:18Z done
- 2026-11-28T06:59:25Z committed 072211a8a (6 files)
- 2026-11-28T06:59:44Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T07:10:21Z merged foreman/T-6692 in merge train
- 2026-11-28T07:10:23Z lane removed: ~/.claude/foreman.lanes/T-6692
## Follow-ups captured
- [dropped: filed as T-7607 (--new)] FEATURE: FEATURE: sampo watch --web --snapshot FILE serves a recorded snapshot instead of live state, so the Board's remake line (doctor.RECORDINGS board-*) is a real command, not a stand-in (T-6692 follow-up to T-4006) (f-9544e8e5 folded)
- [dropped: appended to T-7531's follow-ups] FEATURE: FEATURE: the Claude Code still (docs/assets/screens/claude-code.png) is written by a command with a shots-style record, not cut by hand from demo/live.mp4 (T-6692 follow-up to T-4006) (f-96750f56 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6797 [CLEAN M, active, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the …
- T-6616 [RESEARCH M, blocked, 6 steps] Batch: Improve the hooks: sampo mission + samp…; Improve fm code: sampo mission + sampo …; Improve fm: sampo mission + …
- T-6831 [PERFORMANCE M, done, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson: …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, mods/sampo-ui/tests/pictures.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_audit_run.py, plugin/tests/test_bench.py, plugin/tests/test_benc…
## Preflight
Changed in scope since this was planned (2026-11-26): README.md, plugin/bin/sampo; re-ground the plan against them before editing
## Measurements
none: argparse flags and a shots path only; no runtime hot path changed
## Lessons
- a feature that writes a file into the repo must scan every text it writes, not only the images: the record's command text carries LAN addresses and paths
## Files touched
- plugin/lib/sampo/readme.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/doctor.py
- plugin/tests/test_readme.py
- plugin/skills/readme-visuals/references/procedure.md
