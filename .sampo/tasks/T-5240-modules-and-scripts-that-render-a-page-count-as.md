---
id: T-5240
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_seen_render.py]
depends_on: [T-5237, T-5026]
source: user
created: 2026-11-19T06:12:51Z
updated: 2026-11-25T19:44:22Z
parent: T-4322
big_key: c5
big_sig: d4e8276f
harness_plan: big
builder_model: haiku
base: 3b1e97d245cbc7ca6921f4351b3d4768c7aee7b8
base_tree: 815f8db1b0a9654ea6ef6bc3ad999a0b1c104925
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T18:58:44Z
plan0_scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_seen_render.py]
review_tree: 1dae5194b597
ptier: small
ptier_why: claimed S
verified: ok
builder_returned: 2026-11-25T19:28:14Z
reviewed_tip: d3065f323cdd70e33958be11f1cc9f5ef36cff86
accepted_tip: d3065f323cdd70e33958be11f1cc9f5ef36cff86
accepted_at: 1795634978.8
pilot_outcome: accepted
lane_stop: merged 2026-11-25T19:34:30Z
---
# Modules and scripts that render a page count as what the user looks at
## Raw request
> Child c5 of T-4322 (Built means used, done means seen): Modules and scripts that render a page count as what the user looks at
## Interpretation
T-4322's Design, the interfaces this child touches:
- note: c3 and c6 share outcomes.py, night.py and doctor.py with lanes T-3951 (outcomes.py +84), T-3265 (night.py +49 -12) and T-5039 (doctor.py +49): additive edits, not rewrites; T-4319 children touch cli.py, not concerns.py
## Assumptions (confidence)
## Acceptance criteria
- [x] a task whose edits touch a page builder in the renderer table, a page script (plugin/web/**/*.js, site/*.js) or a meta surface_paths glob needs a SURFACE_CMDS run after its last edit to close, and a module outside the table is not gated — verify with `python3 plugin/tests/run.py test_seen_render`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write failing test_seen_render: a board.py edit with unit runs only is refused, curl after the edit closes it, a plugin/web/live/live.js edit is gated, a core.py edit is not gated, a surface_paths glob is gated
2. [x] concerns.py: the renderer table, the page-script globs and meta surface_paths join user_facing
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_seen_render 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 24.7s (1 jobs, 16 at a time; slowest: Render 1s; cpu 6.9 s) / FAILED (1 classes: test_seen_render.Render) [ran] [tree 343320fad211] [world c30dcdb9a4] (2026-11-25T19:00:25Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_seen_render 2>&1 | tail -25` → exit 0 · Ran 8 tests in 27.3s (1 jobs, 16 at a time; slowest: Render 2s; cpu 18.8 s) / OK [ran] [tree e3880e4c3884] [world c30dcdb9a4] (2026-11-25T19:01:22Z)
- (step 2) `timeout 300 python3 plugin/tests/run.py test_seen_render 2>&1 | tail -25` → exit 0 · Ran 8 tests in 27.3s (1 jobs, 16 at a time; slowest: Render 2s; cpu 18.8 s) / OK [ran] [tree e3880e4c3884] [world c30dcdb9a4] (2026-11-25T19:01:22Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_concerns test_concerns_seen test_concerns_repeat test_concerns_hold test_concerns_order test_seen_render test_ahead 2>&1 | tail -30` → exit 0 · Ran 280 tests in 143.0s (32 jobs, 16 at a time; slowest: Verbs 7s, SurfaceEvidence 5s, ActHook 5s; cpu 59.6 s; waited 120 s of 143 s wall for a slot (84%), 597 s summed over jobs); 8 more green in the cache / OK [ran] [tree e3880e4c3884] [world c30dcdb9a4] (2026-11-25T19:03:50Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_concerns test_concerns_seen test_concerns_repeat test_concerns_hold test_concerns_order test_seen_render test_ahead 2>&1 | tail -30` → exit 0 · Ran 280 tests in 143.0s (32 jobs, 16 at a time; slowest: Verbs 7s, SurfaceEvidence 5s, ActHook 5s; cpu 59.6 s; waited 120 s of 143 s wall for a slot (84%), 597 s summed over jobs); 8 more green in the cache / OK [ran] [tree e3880e4c3884] [world c30dcdb9a4] (2026-11-25T19:03:50Z)
- (step 1) `python3 plugin/tests/run.py test_seen_render` → exit 0 · Ran 0 tests in 13.5s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 8 more green in the cache / OK [ran] [tree e3880e4c3884] [world c30dcdb9a4] (2026-11-25T19:04:08Z)
- (step 2) `python3 plugin/tests/run.py test_concerns test_concerns_seen test_concerns_repeat test_concerns_hold test_concerns_order test_seen_render test_ahead` → exit 0 · Ran 4 tests in 16.9s (2 jobs, 16 at a time; slowest: AheadCommand 1s, Check 0s; cpu 13.8 s); 284 more green in the cache / OK [ran] [tree e3880e4c3884] [world c30dcdb9a4] (2026-11-25T19:04:26Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_suite_hygiene test_seen_render 2>&1 | tail -8` → exit 0 · Ran 12 tests in 95.5s (12 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 13s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s, DeadFunctions 7s; cpu 58.1 s; waited 61 s of 96 s wall for a slot (63%), 234 s summed over jobs); 8 more green in the cache / OK [ran] [tree e3880e4c3884] [world c30dcdb9a4] (2026-11-25T19:06:29Z)
- (ac 1) `python3 plugin/tests/run.py test_seen_render` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T19:04:08Z [ran] [tree e3880e4c3884] [world c30dcdb9a4] (2026-11-25T19:07:11Z)
- `python3 plugin/tests/run.py test_seen_render test_concerns test_concerns_seen test_concerns_repeat test_concerns_hold test_concerns_order test_ahead test_suite_hygiene` → exit 0 · Ran 4 tests in 17.2s (2 jobs, 16 at a time; slowest: AheadCommand 1s, Check 0s; cpu 13.7 s); 296 more green in the cache / OK [ran] [tree e3880e4c3884] [world c30dcdb9a4] (2026-11-25T19:07:11Z)
- (audit self) `self: diff read against the criterion; page builders, page scripts and meta surface_paths gate, core.py and cli.py do not; glob matcher checked for ** and one-level *; a meta read failure fails open; no scope edits beyond the two files` → no findings [tree e3880e4c3884] (2026-11-25T19:07:11Z)
- `python3 plugin/tests/run.py test_seen_render test_concerns test_concerns_seen test_concerns_repeat test_concerns_hold test_concerns_order test_ahead test_suite_hygiene` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T19:07:11Z [ran] [tree e3880e4c3884] [world c30dcdb9a4] (2026-11-25T19:23:20Z)
- (audit self) `self: diff read against the criterion; page builders, page scripts and meta surface_paths gate, core.py and cli.py do not; glob matcher checked for ** and one-level *; a meta read failure fails open; no scope edits beyond the two files. Also ran test_asked_first test_drive_plan_left test_steermeter test_steer_recur test_train test_guard and the renderer-file tests: green except test_guard.LaneAutoFocus (4, red with the base concerns.py too) and test_private_terms friction.py (untouched file)` → no findings [tree e3880e4c3884] (2026-11-25T19:23:20Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 1dae5194b597] (2026-11-25T19:29:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1dae5194b597] (2026-11-25T19:29:08Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 1dae5194b597] (2026-11-25T19:29:35Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 1dae5194b597] (2026-11-25T19:29:35Z)
## Log
- 2026-11-19T06:12:51Z created
- 2026-11-19T06:19:33Z set depends_on=['T-5237', 'T-5026']
- 2026-11-25T18:58:27Z lane: ~/.claude/foreman.lanes/T-5240 on foreman/T-5240
- 2026-11-25T18:58:44Z focused
- 2026-11-25T18:58:44Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T18:58:50Z focused
- 2026-11-25T19:23:25Z affected tests waived: the affected set is 224 of 715 test files; the ones that import concerns or name a renderer file ran green (above); the rest runs in the land train's full gate before this merges
- 2026-11-25T19:23:28Z done
- 2026-11-25T19:23:35Z committed d3065f323 (3 files)
- 2026-11-25T19:28:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-25T19:34:30Z merged foreman/T-5240 in merge train
- 2026-11-25T19:44:22Z lane removed: ~/.claude/foreman.lanes/T-5240
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5237 [FEATURE M, done, 2 steps] Terminal surfaces close only with a render run — lesson: a gate's tests must call the close path, not only the helper: the CLI close te…
- T-5241 [FEATURE S, planned, 2 steps] Doctor warns when the unwired count grew
- T-5239 [FEATURE M, planned, 2 steps] The census holds the unwired list and runs each night
- decision 2026-11-05: T-3082 merges with night wired and drive left for a follow-up
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
- start here (files T-5237 touched): plugin/tests/test_seen_terminal.py, plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_seen.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_concerns.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/concerns.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_seen_render.py
- plugin/lib/sampo/concerns.py
