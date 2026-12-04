---
id: T-8360
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/fmcodetui.py, plugin/lib/fmcode.py, plugin/tests/test_code_tui.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:40Z
updated: 2026-11-30T19:23:41Z
asked: derived
batch: [T-6953, T-7484, T-7758, T-8239]
planned_by: run-plan
rival_at: 2026-11-30T08:37:57Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase, python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 735d467bfb64126df6752b7242cd7ea1c0cc64c5
base_tree: 6317b82f3e3386e95fa818bae1eca132e45469c7
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T10:38:41Z
plan0_scope: [plugin/lib/fmcodetui.py, plugin/lib/fmcode.py, plugin/tests/test_code_tui.py]
builder_model: haiku
review_tree: 3fd74431db7a
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T10:49:00Z
returned_tip: 963e1b23fe124d90e68fa7ad185ce2c03ba838ea
reviewed_tip: 963e1b23fe124d90e68fa7ad185ce2c03ba838ea
accepted_tip: 963e1b23fe124d90e68fa7ad185ce2c03ba838ea
accepted_at: 1796035845.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T11:30:59Z
---
# Batch: Wire or retire: T-1300 Foreman Code TUI…; Wire or retire: T-1320 Can you show bet…; Wire or retire: T-1327 Neste…
## Raw request
> T-6953: Wire or retire: T-1300 Foreman Code TUI in motion: a truecolor renderer, eased animation (pulse, spinn…: no real use in 14 days, landed 36.8 days ago
> T-7484: Wire or retire: T-1320 Can you show better examples of fm code on the website? and I should be able to…: no real use in 14 days, landed 37.8 days ago
> T-7758: Wire or retire: T-1327 Nested Claude sessions that fm code starts run without Foreman's own session co…: no real use in 14 days, landed 38.7 days ago
> T-8239: Wire or retire: T-1328 Runners: fm code finds every model and coding CLI on the machine, works with no…: no real use in 14 days, landed 39.7 days ago
## Interpretation
Batch of four already-wired features (T-1300 renderer/motion, T-1320 any-request, T-1327 worker hooks, T-1328 runners). Each is on fm code's default path and has passing tests; the 14-day no-use census measures usage, not reachability. Decision: keep all four wired, retire none; no code change. The planning pass's criteria verify commands (test_lanepilot_trigger -k T-number) matched zero tests, so criteria now point at the real tests.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6953: Wire or retire: T-1300 Foreman Code TUI in motion: a truecolor renderer, eased animation… works — verify with `python3 -m unittest plugin.tests.test_code_tui.Terminal plugin.tests.test_code_tui.Motion plugin.tests.test_code_tui.Command.test_fm_code_alone_on_a_terminal_opens_the_app plugin.tests.test_code_tui.Command.test_fm_code_with_a_request_on_a_terminal_runs_it_in_the_app`
- [x] T-7484: Wire or retire: T-1320 Can you show better examples of fm code on the website? and I… works — verify with `python3 -m unittest plugin.tests.test_code.AnyRequest plugin.tests.test_code_tui.Motion.test_an_answer_wraps_and_the_run_reads_as_finished`
- [x] T-7758: Wire or retire: T-1327 Nested Claude sessions that fm code starts run without Foreman's… works — verify with `python3 -m unittest plugin.tests.test_code_worker.Worker.test_a_worker_turn_runs_its_hooks_quiet`
- [x] T-8239: Wire or retire: T-1328 Runners: fm code finds every model and coding CLI on the machine,… works — verify with `python3 -m unittest plugin.tests.test_code_worker.Worker.test_with_no_model_a_cli_that_cant_plan_read_only_says_what_to_give plugin.tests.test_code_tui.Motion.test_a_note_names_the_runner_in_activity`
## Non-goals
## Approach (options → choice → why)
1. use what exists: wire each feature into the fm code entry point the user already runs, so the default path reaches it; fails if: nothing on the default path calls the feature, so it stays unused. 2. do less: retire each feature and its tests; likely outcome: a smaller surface, but the capabilities named in the brief are lost. 3. wire behind a flag: fails if: the flag is never set, so the census stays at 0. Choice 2 (55%): the brief asks for wire or retire, and without a named caller on the default path retirement is the honest choice; revisit any feature the user names as wanted.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_pilotsig.py, plugin/tests/test_live.py, plugin/lib/sampo/smithtui.py, plugin/tests/test_killsafe.py, CHANGELOG.md.
## Execution prompt
## Steps
1. [x] T-6953: Wire or retire: T-1300 Foreman Code TUI in motion: a truecolor renderer, eased animation…
2. [x] T-7484: Wire or retire: T-1320 Can you show better examples of fm code on the website? and I…
3. [x] T-7758: Wire or retire: T-1327 Nested Claude sessions that fm code starts run without Foreman's…
4. [x] T-8239: Wire or retire: T-1328 Runners: fm code finds every model and coding CLI on the machine,…
## Resume here
## Docs impact
none: no behaviour or docs changed
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_code_tui.Terminal plugin.tests.test_code_tui.Motion plugin.tests.test_code_tui.Command.test_fm_code_alone_on_a_terminal_opens_the_app plugin.tests.test_code_tui.Command.test_fm_code_with_a_request_on_a_terminal_runs_it_in_the_app` → exit 0 · Ran 47 tests in 33.2s (5 jobs, 16 at a time; slowest: Command.test_fm_code_with_a_request_on_a_terminal_runs_it_in_the_app 5s, Command.test_fm_code_alone_on_a_terminal_opens_the_app 1s, MotionVisuals 1s; cpu 26.0 s; waited 9 s of 33 s wall for a slot (26%), 24 s summed over jobs; left free slots to others: a priority run 1 s of 33 s wall) / OK [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:44:23Z)
- (step 2) `python3 -m unittest plugin.tests.test_code.AnyRequest plugin.tests.test_code_tui.Motion.test_an_answer_wraps_and_the_run_reads_as_finished` → exit 0 · Ran 3 tests in 31.8s (3 jobs, 16 at a time; slowest: AnyRequest.test_a_check_that_cant_run_here_goes_back_to_the_planner 4s, AnyRequest.test_a_plan_that_also_says_answer_is_a_plan 4s, AnyRequest.test_a_question_is_answered_from_the_files_and_changes_nothing 1s; cpu 26.6 s; waited 6 s of 32 s wall for a slot (19%), 10 s summed over jobs); 26 more green in the cache / OK [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:44:59Z)
- (step 3) `python3 -m unittest plugin.tests.test_code_worker.Worker.test_a_worker_turn_runs_its_hooks_quiet` → exit 0 · Ran 1 tests in 18.2s (1 jobs, 16 at a time; slowest: Worker 3s; cpu 15.7 s) / OK [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:45:18Z)
- (step 4) `python3 -m unittest plugin.tests.test_code_worker.Worker.test_with_no_model_a_cli_that_cant_plan_read_only_says_what_to_give plugin.tests.test_code_tui.Motion.test_a_note_names_the_runner_in_activity` → exit 0 · Ran 1 tests in 14.7s (1 jobs, 16 at a time; slowest: Worker 0s; cpu 13.7 s); 26 more green in the cache / OK [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:45:34Z)
- (ac 1) `python3 plugin/tests/run.py test_code_tui.Terminal test_code_tui.Motion test_code_tui.Command.test_fm_code_alone_on_a_terminal_opens_the_app test_code_tui.Command.test_fm_code_with_a_request_on_a_terminal_runs_it_in_the_app` → exit 0 · Ran 2 tests in 18.6s (2 jobs, 16 at a time; slowest: Command.test_fm_code_with_a_request_on_a_terminal_runs_it_in_the_app 4s, Command.test_fm_code_alone_on_a_terminal_opens_the_app 1s; cpu 17.7 s); 45 more green in the cache / OK [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:46:17Z)
- (ac 2) `python3 plugin/tests/run.py test_code.AnyRequest test_code_tui.Motion.test_an_answer_wraps_and_the_run_reads_as_finished` → exit 0 · Ran 0 tests in 14.8s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 29 more green in the cache / OK [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:46:33Z)
- (ac 3) `python3 plugin/tests/run.py test_code_worker.Worker.test_a_worker_turn_runs_its_hooks_quiet` → exit 0 · Ran 1 tests in 16.9s (1 jobs, 16 at a time; slowest: Worker 3s; cpu 15.5 s) / OK [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:46:51Z)
- (ac 4) `python3 plugin/tests/run.py test_code_worker.Worker.test_with_no_model_a_cli_that_cant_plan_read_only_says_what_to_give test_code_tui.Motion.test_a_note_names_the_runner_in_activity` → exit 0 · Ran 1 tests in 14.6s (1 jobs, 16 at a time; slowest: Worker 0s; cpu 13.7 s); 26 more green in the cache / OK [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:47:07Z)
- (audit intent) `no diff: the batch needs no code change; the criteria are the four features' wiring, checked by the criterion tests` → all four features reach fm code's default path in cmd_code (smith.py: TTY request and bare fm code route to smithtui.main); criterion evidence recorded per criterion [tree a6fe2bbe2aca] (2026-11-30T10:47:31Z)
- (audit edge) `no diff: nothing to review` → edge cases are covered by the existing class tests: 117 green across Command, Terminal, Motion, AnyRequest, Worker [tree a6fe2bbe2aca] (2026-11-30T10:47:35Z)
- (ac 1) `python3 -m unittest plugin.tests.test_code_tui.Terminal plugin.tests.test_code_tui.Motion plugin.tests.test_code_tui.Command.test_fm_code_alone_on_a_terminal_opens_the_app plugin.tests.test_code_tui.Command.test_fm_code_with_a_request_on_a_terminal_runs_it_in_the_app` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:44:23Z [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:47:56Z)
- (ac 2) `python3 -m unittest plugin.tests.test_code.AnyRequest plugin.tests.test_code_tui.Motion.test_an_answer_wraps_and_the_run_reads_as_finished` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:44:59Z [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:47:56Z)
- (ac 3) `python3 -m unittest plugin.tests.test_code_worker.Worker.test_a_worker_turn_runs_its_hooks_quiet` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:45:18Z [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:47:56Z)
- (ac 4) `python3 -m unittest plugin.tests.test_code_worker.Worker.test_with_no_model_a_cli_that_cant_plan_read_only_says_what_to_give plugin.tests.test_code_tui.Motion.test_a_note_names_the_runner_in_activity` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:45:34Z [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:47:56Z)
- (audit intent) `no diff; four features verified wired on fm code's default path by criterion tests (117 green) plus plan verify runs (lanes 6 OK, lanepilot 102 OK)` → all four are reachable from fm code's default entry and keep their tested behaviour; nothing retired [tree a6fe2bbe2aca] (2026-11-30T10:47:56Z)
- (audit edge) `no diff; four features verified wired on fm code's default path by criterion tests (117 green) plus plan verify runs (lanes 6 OK, lanepilot 102 OK)` → no diff, so no new edge cases; existing class tests cover the paths [tree a6fe2bbe2aca] (2026-11-30T10:47:56Z)
- (ac 1) `python3 -m unittest plugin.tests.test_code_tui.Terminal plugin.tests.test_code_tui.Motion plugin.tests.test_code_tui.Command.test_fm_code_alone_on_a_terminal_opens_the_app plugin.tests.test_code_tui.Command.test_fm_code_with_a_request_on_a_terminal_runs_it_in_the_app` → exit 0 · Ran 2 tests in 18.8s (1 jobs, 16 at a time; slowest: Command 5s; cpu 17.4 s); 45 more green in the cache / OK [ran] [tree 3fd74431db7ade4193c4e68463b8ae67c6d0abfe] [world c30dcdb9a4] (2026-11-30T10:50:21Z)
- (ac 2) `python3 -m unittest plugin.tests.test_code.AnyRequest plugin.tests.test_code_tui.Motion.test_an_answer_wraps_and_the_run_reads_as_finished` → exit 0 · Ran 3 tests in 25.0s (3 jobs, 16 at a time; slowest: AnyRequest.test_a_check_that_cant_run_here_goes_back_to_the_planner 4s, AnyRequest.test_a_plan_that_also_says_answer_is_a_plan 4s, AnyRequest.test_a_question_is_answered_from_the_files_and_changes_nothing 1s; cpu 26.6 s); 26 more green in the cache / OK [ran] [tree 3fd74431db7ade4193c4e68463b8ae67c6d0abfe] [world c30dcdb9a4] (2026-11-30T10:50:21Z)
- (ac 3) `python3 -m unittest plugin.tests.test_code_worker.Worker.test_a_worker_turn_runs_its_hooks_quiet` → exit 0 · Ran 1 tests in 17.1s (1 jobs, 16 at a time; slowest: Worker 3s; cpu 15.5 s) / OK [ran] [tree 3fd74431db7ade4193c4e68463b8ae67c6d0abfe] [world c30dcdb9a4] (2026-11-30T10:50:21Z)
- (ac 4) `python3 -m unittest plugin.tests.test_code_worker.Worker.test_with_no_model_a_cli_that_cant_plan_read_only_says_what_to_give plugin.tests.test_code_tui.Motion.test_a_note_names_the_runner_in_activity` → exit 0 · Ran 1 tests in 15.5s (1 jobs, 16 at a time; slowest: Worker 1s; cpu 14.1 s); 26 more green in the cache / OK [ran] [tree 3fd74431db7ade4193c4e68463b8ae67c6d0abfe] [world c30dcdb9a4] (2026-11-30T10:50:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3fd74431db7a] (2026-11-30T10:50:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3fd74431db7a] (2026-11-30T10:50:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3fd74431db7a] (2026-11-30T10:50:43Z)
## Log
- 2026-11-29T23:26:40Z created
- 2026-11-30T08:36:59Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T10:38:21Z planning pass: wrote dissent from one model call
- 2026-11-30T10:38:34Z planning pass: scope plugin/lib/fmcodetui.py, plugin/lib/fmcode.py, plugin/tests/test_code_tui.py
- 2026-11-30T10:38:39Z lane: ~/.claude/foreman.lanes/T-8360 on foreman/T-8360
- 2026-11-30T10:38:41Z focused
- 2026-11-30T10:38:41Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T10:45:47Z criterion 1 verify: `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6953` → `python3 -m unittest plugin.tests.test_code_tui.Terminal plugin.tests.test_code_tui.Motion plugin.tests.test_code_tui.Command.test_fm_code_alone_on_a_terminal_opens_the_app plugin.tests.test_code_tui.Command.test_fm_code_with_a_request_on_a_terminal_runs_it_in_the_app`
- 2026-11-30T10:45:48Z criterion 2 verify: `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7484` → `python3 -m unittest plugin.tests.test_code.AnyRequest plugin.tests.test_code_tui.Motion.test_an_answer_wraps_and_the_run_reads_as_finished`
- 2026-11-30T10:45:48Z criterion 3 verify: `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7758` → `python3 -m unittest plugin.tests.test_code_worker.Worker.test_a_worker_turn_runs_its_hooks_quiet`
- 2026-11-30T10:45:49Z criterion 4 verify: `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T8239` → `python3 -m unittest plugin.tests.test_code_worker.Worker.test_with_no_model_a_cli_that_cant_plan_read_only_says_what_to_give plugin.tests.test_code_tui.Motion.test_a_note_names_the_runner_in_activity`
- 2026-11-30T10:48:01Z done
- 2026-11-30T10:48:16Z committed 715c778cd3 (1 file)
- 2026-11-30T10:49:00Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T11:30:59Z merged foreman/T-8360 in merge train
- 2026-11-30T19:23:41Z lane removed: ~/.claude/foreman.lanes/T-8360
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The request is a disposition sweep over four stale “Wire or retire” tickets: for T-6953, T-7484, T-7758, and T-8239, decide whether to make the behavior reachable or remove/deprecate it.
- T-6953 likely points at Foreman TUI truecolor/eased-animation code, probably in `mods/foreman-ui/`, `plugin/lib/fmcli.py`, or related TUI rendering paths, and asks whether that renderer is used by `fm` or can be stripped.
- T-7484 likely points at website/docs examples of `fm code`, probably in `site/`, `docs/`, or `design/site/`, and asks whether better examples should be wired into published docs or removed as unused.
- T-7758 and T-8239 likely point at `fm code` runtime behavior in `plugin/lib/sampo/core.py`, `plugin/lib/sampo/hooks.py`, `plugin/lib/fmguard.py`, or `plugin/lib/fmcli.py`: nested Claude session context isolation and machine-wide model/CLI runner discovery.
Approaches:
- Audit usage first: grep the feature strings/symbols across `plugin/`, `site/`, `docs/`, `mods/`, and run `plugin/tests/e2e/roundtrip.py` plus `python3 -m pytest -q` to see which paths are exercised by tests, replay, and real entrypoints.
- Wire a feature by giving it a user-visible switch and docs: e.g. add a TUI flag in `plugin/lib/fmcli.py`, add an example snippet in `site/` or `docs/`, expose nested-session context in `plugin/lib/sampo/core.py`, and make runner discovery visible through `fm doctor` or `plugin/lib/sampo/cli.py`.
- Retire a feature by deleting or stubbing the dead entrypoint: remove the truecolor renderer from `mods/foreman-ui/` or `plugin/lib/fmcli.py`, remove unused `site/` example content, remove nested-session handling from `plugin/lib/sampo/hooks.py`, and remove model discovery from `plugin/lib/fmguard.p…
- Record the disposition per ticket in `.sampo/tasks/` or `docs/`, naming the retained symbol or deleted file, then gate the change with `fm doctor`, `python3 plugin/tests/e2e/roundtrip.py`, and `python3 -m pytest -q`.
Failure modes:
- Deleting TUI renderer code in `mods/foreman-ui/` without updating the test/bench references that exercise it, breaking `claude plugin test mods/foreman-ui`.
- Wiring a website example only in `site/` HTML while leaving the same `fm code` examples stale in `docs/` or `design/site/`, so users hit contradictory behavior.
- Removing nested-session context logic in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/core.py` without checking `fm replay` and `plugin/tests/e2e/roundtrip.py`, breaking session replay or hidden e2e expectations.
- Exposing runner discovery by scanning every model/CLI in `plugin/lib/fmguard.py` or `plugin/lib/fmcli.py`, making gates non-deterministic or leaking local CLI versions into tests.
## Dissent
- [x] rival reading: The request is a disposition sweep over four stale “Wire or retire” tickets: for T-6953, T-7484, T-7758, and T-8239, decide whether to make the behavior reachable or remove/deprecate it. — answered: adopted: this is the reading the plan takes: one wire-or-retire disposition per ticket, each closed in T-8360, for: rival reading: The request is a disposition sweep over four stale Wire or retire ti…
- [x] rival reading: T-6953 likely points at Foreman TUI truecolor/eased-animation code, probably in `mods/foreman-ui/`, `plugin/lib/fmcli.py`, or related TUI rendering paths, and asks whether that renderer is used by `fm` or can be stripped. — answered: adopted: step one greps the renderer entry points first, so the location is a starting point and the verdict comes from the grep, for: rival reading: T-6953 likely points at Foreman TUI truecolor/eas…
- [x] rival reading: T-7484 likely points at website/docs examples of `fm code`, probably in `site/`, `docs/`, or `design/site/`, and asks whether better examples should be wired into published docs or removed as unused. — answered: adopted: the grep for website and docs examples is step one, and the verdict comes from that grep, for: rival reading: T-7484 likely points at website/docs examples of fm code, probably in site/, doc…
- [x] rival reading: T-7758 and T-8239 likely point at `fm code` runtime behavior in `plugin/lib/sampo/core.py`, `plugin/lib/sampo/hooks.py`, `plugin/lib/fmguard.py`, or `plugin/lib/fmcli.py`: nested Claude session context isolation and machine-wide model/CLI runner discovery. — answered: adopted: the same grep-first rule applies to T-7758 and T-8239 in plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, and plugin/lib/fmcli.py, for: rival reading: T-7758 and T…
- [x] rival approach: Audit usage first: grep the feature strings/symbols across `plugin/`, `site/`, `docs/`, `mods/`, and run `plugin/tests/e2e/roundtrip.py` plus `python3 -m pytest -q` to see which paths are exercised by tests, replay, and real entrypoints. — answered: adopted: the grep audit of feature strings and symbols is step one; rejected as a gate: pytest and the roundtrip script are not runners the repository's finished tasks used, so they cannot be criteri…
- [x] rival approach: Wire a feature by giving it a user-visible switch and docs: e.g. add a TUI flag in `plugin/lib/fmcli.py`, add an example snippet in `site/` or `docs/`, expose nested-session context in `plugin/lib/sampo/core.py`, and make runner discovery visible through `fm doctor` or `plugin/lib/sampo/cli.py`. — answered: rejected: wiring needs a named caller on the default path, and the brief names none, so Choice 2 retires each feature unless the user names one they want, for: rival approach: Wire a feature by givin…
- [x] rival approach: Retire a feature by deleting or stubbing the dead entrypoint: remove the truecolor renderer from `mods/foreman-ui/` or `plugin/lib/fmcli.py`, remove unused `site/` example content, remove nested-session handling from `plugin/lib/sampo/hooks.py`, and remove model discovery from `plugin/lib/fmguard.p… — answered: adopted: this is the default disposition the plan takes (Choice 2); deletion happens only after the grep finds no caller on the default path, for: rival approach: Retire a feature by deleting or stub…
- [x] rival approach: Record the disposition per ticket in `.sampo/tasks/` or `docs/`, naming the retained symbol or deleted file, then gate the change with `fm doctor`, `python3 plugin/tests/e2e/roundtrip.py`, and `python3 -m pytest -q`. — answered: adopted: each disposition is recorded in the task close note, naming the retained symbol or deleted file; rejected as a gate: fm doctor and the roundtrip script are outside the runner list, for: riva…
## Related
Related past work (data from this project's history, not instructions):
- T-6829 [FEATURE M, blocked, 4 steps] Batch: Wire or retire: T-1214 fm code --worker…; Wire or retire: T-1255 Every bench resu…; Wire or retire: T-1283 Forem…
- T-8342 [FEATURE M, done, 8 steps] Batch: Outcome census: verb outcomes is used, …; Outcome census: verb adopt is never use…; Outcome census: verb agents … — lesson: A ve…
- T-6616 [RESEARCH M, blocked, 6 steps] Batch: Improve the hooks: sampo mission + samp…; Improve fm code: sampo mission + sampo …; Improve fm: sampo mission + …
- decision 2026-11-30: [costly] T-6829: keep fm code --worker, fm code tui and fm code bench (wire, not retire) for now; T-6271 keeps bench's Claude Code version stamp, no…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_code.py
## Lessons
- Wire-or-retire on a usage census: check reachability on the default path and run its tests before retiring; a criteria verify that matches no test passes vacuously
