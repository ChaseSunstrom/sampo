---
id: T-4067
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_cli.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T10:14:47Z
updated: 2026-11-09T16:43:37Z
base: d94739fbc7e77328aec2fe2fcd22c9c5cbefcb6d
base_tree: 5492514d14d9967ef95cbfcb157c76d0566ec188
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-09T10:19:29Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_cli.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T16:41:20Z
lane_verified: afc6581d45f31166d5c7b50df7a918bad7dac777
---
# FIX: sampo task step ID list added a step named 'list' (2026-11-09, T-4058): a lone word…
## Raw request
> FIX: sampo task step ID list added a step named 'list' (2026-11-09, T-4058): a lone word equal to a verb another task subcommand has (list, show, check) should be refused with the step verbs, not filed as step text
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo task step ID list (a lone word that is a verb of another task subcommand) is refused with the step verbs and adds no step; a lone word nothing resembles still adds — verify with `python3 plugin/tests/run.py test_cli.CaptureAndIntake test_task_ergonomics`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: test_cli's lone-word test: step ID list is refused and adds nothing
2. [x] fix: _task_shape reads a lone lowercase word that is any task verb as a verb, for step as for ac
## Resume here
## Docs impact
none: the help names the step verbs
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cli.CaptureAndIntake test_task_ergonomics` → exit 0 · Ran 16 tests in 3.1s (16 jobs, 16 at a time; slowest: TaskErgonomics.test_a_small_tasks_steps_close_on_its_passing_criteria 1s, TaskErgonomics.test_the_adversary_refusal_comes_before_any_check_runs 0s [ran] [tree 6492a842c47a] [world 3c28630d6b] (2026-11-09T10:23:17Z)
- (step 2) `python3 plugin/tests/run.py test_cli.CaptureAndIntake test_task_ergonomics` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 51 more green in the cache / OK [ran] [tree 6492a842c47a] [world 3c28630d6b] (2026-11-09T10:23:19Z)
- (ac 1) `python3 plugin/tests/run.py test_cli.CaptureAndIntake test_task_ergonomics` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 51 more green in the cache / OK [ran] [tree 6492a842c47a] [world 3c28630d6b] (2026-11-09T10:23:20Z)
- `python3 plugin/tests/run.py test_cli.CaptureAndIntake test_task_ergonomics` → ✗ exit 1 · Ran 51 tests in 7.9s (5 jobs, 16 at a time; slowest: CaptureAndIntake 3s, TaskErgonomics 3s, ExpectFail 1s; cpu 11.3 s) / FAILED (1 classes: test_cli.CaptureAndIntake) (start tree + this task's tests) [ran] [tree 6492a842c47a] [world 3c28630d6b] (2026-11-09T10:23:34Z)
- `python3 plugin/tests/run.py test_cli.CaptureAndIntake test_task_ergonomics` → exit 0 · Ran 16 tests in 5.5s (1 jobs, 16 at a time; slowest: TaskErgonomics 3s; cpu 5.3 s); 35 more green in the cache / OK [ran] [tree 6492a842c47a] [world 3c28630d6b] (2026-11-09T10:23:34Z)
- (ac 1) `python3 plugin/tests/run.py test_cli.CaptureAndIntake test_task_ergonomics` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T10:23:34Z [ran] [tree 6492a842c47a] [world 3c28630d6b] (2026-11-09T10:23:37Z)
- (audit edge) `self: read the diff: _task_shape's verbish now holds for step as for ac when the lone lowercase word is a task subcommand or any task subcommand's action (list, show, check, verify, ...); argparse then refuses it naming the step verbs; ran 'sampo task step T-4067 list': refused, nothing filed` → a lone word nothing resembles (CHANGELOG) still adds; two bare words stay unquoted text, refused as before (T-2540); `ac ID list` still lists (T-3372); a capitalised verb (List) isn't [a-z]+ and adds as text [tree 6492a842c47a] (2026-11-09T10:23:37Z)
- (audit self) `self: read the diff: _task_shape's verbish now holds for step as for ac when the lone lowercase word is a task subcommand or any task subcommand's action (list, show, check, verify, ...); argparse then refuses it naming the step verbs; ran 'sampo task step T-4067 list': refused, nothing filed` → no findings [tree 6492a842c47a] (2026-11-09T10:23:37Z)
## Log
- 2026-11-09T10:14:47Z created
- 2026-11-09T10:19:15Z criterion 1 verify: `python3 plugin/tests/run.py test_cli.TaskShape test_task_ergonomics` → `python3 plugin/tests/run.py test_cli.CaptureAndIntake test_task_ergonomics`
- 2026-11-09T10:19:16Z planned: it has criteria and steps
- 2026-11-09T10:19:16Z set status=planned, scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_cli.py', 'CHANGELOG.md']
- 2026-11-09T10:19:19Z lane: ~/.claude/foreman.lanes/T-4067 on foreman/T-4067
- 2026-11-09T10:19:29Z focused
- 2026-11-09T10:19:29Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-09T10:33:36Z done
- 2026-11-09T10:33:44Z committed 70d5746a6 (1 file)
- 2026-11-09T16:41:20Z merged foreman/T-4067 in merge train
- 2026-11-09T16:41:26Z lane removed: ~/.claude/foreman.lanes/T-4067
- 2026-11-09T16:43:37Z verified: the full suite is green on afc6581d4, which contains afc6581d4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3372 [FIX M, done, 1 steps] Sampo task ac ID list silently adds a criterion named 'list' (T-3266 builder); unknown… — lesson: none: a reviewed builder lane; its lesson…
- T-2756 [FIX S, done, 1 steps] fm doctor's steer-check hint says 'fm decide … --check CMD --revisited WORDS', but a row… — lesson: Key a dedupe on the stable identifier (…
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- decision 2026-11-03: [revisited: The rename's guard step comes first] [check: python3 plugin/tests/run.py test_guard_sampo] The rename's guard step comes first: Ward ref…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_sca…
## Close fields
CHANGELOG: `sampo task step ID list` (or show, check: any task verb) is refused with the step verbs instead of filing a step named after the verb (T-4067)
TITLE: a task verb is never a step's text (T-4067)
LESSON: a shorthand that turns a stray word into data needs the same verb guard everywhere it applies
NUMBERS: one stray step filed on T-4058 (2026-11-09) by `task step T-4058 list`
DOCS: none: the help names the step verbs
## Measurements
one stray step filed on T-4058 (2026-11-09) by `task step T-4058 list
## Why not caught
T-3372's verb guard was written for ac alone and its test only tried ac; the step half of the same shorthand was never given a verb
## Lessons
- a shorthand that turns a stray word into data needs the same verb guard everywhere it applies
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_cli.py
