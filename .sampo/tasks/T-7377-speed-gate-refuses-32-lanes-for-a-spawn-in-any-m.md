---
id: T-7377
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T14:39:28Z
updated: 2026-11-27T15:23:33Z
asked: derived
base: b3cd7a9599bb76ac8a5af5c1f6f35d477785043a
base_tree: 8d95e588b9bd481e0f5dd4d231247c8bf10fd6fa
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-27T14:49:27Z
plan0_scope: []
review_tree: 411cd9c40dd5
changes_asked: a2df81f0c9d9c33dc
changes_asked_at: 2026-11-27T15:00:27Z
changes_asked_tree: 411cd9c40dd5
reviewed_tip: 6c0c90b7194801d49034dde27e7675c18bd03e15
ptier: normal
ptier_why: claimed M; 8 files; 324 changed lines; no linked test for plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, 1 left out
accepted_tip: 6c0c90b7194801d49034dde27e7675c18bd03e15
accepted_at: 1795792698.5
lane_stop: merged 2026-11-27T15:22:46Z
verified: strong
---
# Speed gate refuses 32 lanes for a spawn in any module a hook can lazily import (190 of 240), and the pilot shows only 'Next: sampo next'; run lanes never stamp returned_tip; blocked lanes hold files from 123 queued tasks
## Raw request
> Speed gate refuses 32 lanes for a spawn in any module a hook can lazily import (190 of 240), and the pilot shows only 'Next: sampo next'; run lanes never stamp returned_tip; blocked lanes hold files from 123 queued tasks
## Interpretation
Reading 1 (chosen): the pipeline jams because the accept gate over-reaches (a spawn in any function of 190 hook-reach modules, or any child in lanes/lanepilot, refuses), the pilot hides the refusal behind its Next: footer, the runner's return leaves no returned_tip and keeps stale stamps, and blocked lanes hold their files against queued tasks; fix all four at their cause. Reading 2 (ruled out): loosen the gate by an allowlist of modules: it keeps the over-reach for every new module and hides real hook-path spawns.
## Assumptions (confidence)
## Acceptance criteria
- [x] rule (1) blocks a spawn only in a hook or guard file or at module level of a hook-reach module; a spawn in a function elsewhere is a note (the land's hook bench is the measured backstop); a spawn in lanes/lanepilot no longer stalls, a sleep still does — verify with `python3 plugin/tests/run.py test_lanes -k Speed`
- [x] the pilot's accept line skips the Next: footer and names the refusal — verify with `python3 plugin/tests/run.py test_lanepilot -k AcceptLine`
- [x] a run lane's return stamps returned_tip; a blocked lane's files hold no queued task — verify with `python3 plugin/tests/run.py test_serve -k ViaPilotReturn -k UnlandedBlocked`
## Non-goals
## Approach (options → choice → why)
1) Narrow rule (1) to hook/guard files plus module-level lines of reached modules; a spawn in a function there and a child in lanes/lanepilot become a note; the land's hook bench is the measured backstop. likely outcome: the 32 refused lanes accept, a real hook spawn still blocks. 2) use what exists: let the land's train._live_timing hook bench be the only speed gate (drop rule 1 for reach modules). fails if: a spawn in a hook file lands and slows every call until the bench catches it a train later. 3) do less: only fix the pilot's refusal line so the refusals are visible. fails if: the 32 lanes stay refused and the runner stays at 4 of 16 slots. 4) per-function call graph from the hooks to decide reach. fails if: dynamic dispatch and lazy imports make it miss calls; days of work. Choice 1 (80%): it fixes the cause with a static rule the tests pin, keeps hook files strict, and leaves the bench as the backstop.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests for the three ACs
2. [x] narrow speed_blocks rule (1) and (2)
3. [x] pilot _accept refusal line
4. [x] serve back() returned_tip and _unlanded skips blocked
## Resume here
## Docs impact
none: internal gate, pilot and runner behaviour; the speed_blocks, _accept and _clear_return docstrings say the new rules
## Verification evidence
- `python3 plugin/tests/run.py test_lanes -k SpeedNarrow -k a_child_process_in_a_lane_module test_lanepilot -k AcceptLine test_serve -k ViaPilotReturn -k UnlandedBlocked` → ✗ exit 1 · run.py: no test matches test_lanes, test_lanepilot, test_serve with -k SpeedNarrow -k a_child_process_in_a_lane_module -k AcceptLine -k ViaPilotReturn -k UnlandedBlocked (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:50:55Z)
- `python3 plugin/tests/run.py test_lanes -k SpeedNarrow -k a_child_process_in_a_lane_module test_lanepilot -k AcceptLine test_serve -k ViaPilotReturn -k UnlandedBlocked` → ✗ exit 1 · Ran 16 tests in 2.3s (5 jobs, 16 at a time; slowest: ViaPilotReturn 1s, SpeedNarrow 1s, UnlandedBlocked 0s; cpu 2.8 s) / FAILED (5 classes: test_lanes.SpeedStandingAccept, test_lanes.SpeedNarrow, test_lanepilot.AcceptLine, test_serve.ViaPilotReturn, test_serve.UnlandedBlocked) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:50:55Z)
- `python3 plugin/tests/run.py test_lanes -k SpeedNarrow` → ✗ exit 1 · run.py: no test matches test_lanes with -k SpeedNarrow (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:51:10Z)
- `python3 plugin/tests/run.py test_lanes -k SpeedNarrow` → ✗ exit 1 · Ran 6 tests in 1.9s (1 jobs, 16 at a time; slowest: SpeedNarrow 1s; cpu 1.5 s) / FAILED (1 classes: test_lanes.SpeedNarrow) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:51:10Z)
- `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k AcceptLine (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:51:19Z)
- `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → ✗ exit 1 · Ran 4 tests in 1.1s (1 jobs, 16 at a time; slowest: AcceptLine 0s; cpu 0.9 s) / FAILED (1 classes: test_lanepilot.AcceptLine) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:51:19Z)
- `python3 plugin/tests/run.py test_serve -k ViaPilotReturn` → ✗ exit 1 · run.py: no test matches test_serve with -k ViaPilotReturn (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:51:26Z)
- `python3 plugin/tests/run.py test_serve -k ViaPilotReturn` → ✗ exit 1 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: ViaPilotReturn 1s; cpu 1.4 s) / FAILED (1 classes: test_serve.ViaPilotReturn) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:51:26Z)
- `python3 plugin/tests/run.py test_lanes -k SpeedNarrow` → ✗ exit 1 · run.py: no test matches test_lanes with -k SpeedNarrow (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:51:47Z)
- `python3 plugin/tests/run.py test_lanes -k SpeedNarrow` → ✗ exit 1 · Ran 6 tests in 1.7s (1 jobs, 16 at a time; slowest: SpeedNarrow 0s; cpu 1.4 s) / FAILED (1 classes: test_lanes.SpeedNarrow) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:51:47Z)
- `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k AcceptLine (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:51:55Z)
- `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → ✗ exit 1 · Ran 4 tests in 1.2s (1 jobs, 16 at a time; slowest: AcceptLine 0s; cpu 1.0 s) / FAILED (1 classes: test_lanepilot.AcceptLine) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:51:55Z)
- `python3 plugin/tests/run.py test_serve -k ViaPilotReturn` → ✗ exit 1 · run.py: no test matches test_serve with -k ViaPilotReturn (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:52:02Z)
- `python3 plugin/tests/run.py test_serve -k ViaPilotReturn` → ✗ exit 1 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: ViaPilotReturn 0s; cpu 1.2 s) / FAILED (1 classes: test_serve.ViaPilotReturn) [ran] [tree 575a017dceb9] [world c30dcdb9a4] (2026-11-27T14:52:02Z)
- `python3 plugin/tests/run.py test_lanes -k SpeedNarrow` → ✗ exit 1 · Ran 6 tests in 4.7s (1 jobs, 16 at a time; slowest: SpeedNarrow 0s; cpu 4.4 s) / FAILED (1 classes: test_lanes.SpeedNarrow) (start tree + this task's tests) [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:54:24Z)
- `python3 plugin/tests/run.py test_lanes -k SpeedNarrow` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: SpeedNarrow 1s; cpu 1.6 s) / OK [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:54:24Z)
- `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → ✗ exit 1 · Ran 4 tests in 4.5s (1 jobs, 16 at a time; slowest: AcceptLine 0s; cpu 4.3 s) / FAILED (1 classes: test_lanepilot.AcceptLine) (start tree + this task's tests) [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:54:31Z)
- `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → exit 0 · Ran 4 tests in 1.2s (1 jobs, 16 at a time; slowest: AcceptLine 0s; cpu 1.0 s) / OK [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:54:31Z)
- `python3 plugin/tests/run.py test_serve -k ViaPilotReturn` → ✗ exit 1 · Ran 4 tests in 6.2s (1 jobs, 16 at a time; slowest: ViaPilotReturn 1s; cpu 5.8 s) / FAILED (1 classes: test_serve.ViaPilotReturn) (start tree + this task's tests) [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:54:41Z)
- `python3 plugin/tests/run.py test_serve -k ViaPilotReturn` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: ViaPilotReturn 1s; cpu 1.4 s) / OK [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:54:41Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k SpeedNarrow test_lanepilot -k AcceptLine test_serve -k ViaPilotReturn -k UnlandedBlocked` → exit 0 · Ran 15 tests in 2.3s (4 jobs, 16 at a time; slowest: SpeedNarrow 1s, ViaPilotReturn 1s, UnlandedBlocked 0s; cpu 2.8 s) / OK [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:55:20Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 51 tests in 11.7s (35 jobs, 16 at a time; slowest: SpeedGetattr.test_a_spawn_attribute_of_a_spawning_module_refuses 3s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s; cpu 29.7 s; waited 10 s of 12 s wall for a slot (83%), 97 s summed over jobs) / OK [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:55:32Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: AcceptLine 0s; cpu 1.3 s) / OK [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:55:35Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k ViaPilotReturn -k UnlandedBlocked` → exit 0 · Ran 5 tests in 2.1s (2 jobs, 16 at a time; slowest: ViaPilotReturn 1s, UnlandedBlocked 0s; cpu 1.9 s) / OK [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:55:38Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 51 tests in 12.9s (35 jobs, 16 at a time; slowest: SpeedGetattr.test_a_spawn_attribute_of_a_spawning_module_refuses 3s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s; cpu 30.6 s; waited 10 s of 13 s wall for a slot (78%), 90 s summed over jobs) / OK [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:55:52Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: AcceptLine 0s; cpu 1.3 s) / OK [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:55:55Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ViaPilotReturn -k UnlandedBlocked` → exit 0 · Ran 5 tests in 2.3s (2 jobs, 16 at a time; slowest: ViaPilotReturn 1s, UnlandedBlocked 0s; cpu 1.9 s) / OK [ran] [tree 411cd9c40dd5] [world c30dcdb9a4] (2026-11-27T14:55:58Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k SpeedNarrow test_lanepilot -k AcceptLine test_serve -k ViaPilotReturn -k UnlandedBlocked` → exit 0 · Ran 25 tests in 1.8s (4 jobs, 16 at a time; slowest: ViaPilotReturn 1s, SpeedNarrow 1s, UnlandedBlocked 0s; cpu 2.6 s) / OK · ran in lane ../foreman.lanes/T-7377 [ran] [tree 723d72d6bafa] [world c30dcdb9a4] (2026-11-27T15:16:23Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 59 tests in 5.6s (33 jobs, 16 at a time; slowest: SpeedGetattr 4s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s; cpu 29.6 s) / OK · ran in lane ../foreman.lanes/T-7377 [ran] [tree 723d72d6bafa] [world c30dcdb9a4] (2026-11-27T15:16:30Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → exit 0 · Ran 5 tests in 1.1s (1 jobs, 16 at a time; slowest: AcceptLine 0s; cpu 1.0 s) / OK · ran in lane ../foreman.lanes/T-7377 [ran] [tree 723d72d6bafa] [world c30dcdb9a4] (2026-11-27T15:16:31Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k ViaPilotReturn -k UnlandedBlocked` → exit 0 · Ran 6 tests in 1.6s (2 jobs, 16 at a time; slowest: ViaPilotReturn 1s, UnlandedBlocked 0s; cpu 1.6 s) / OK · ran in lane ../foreman.lanes/T-7377 [ran] [tree 723d72d6bafa] [world c30dcdb9a4] (2026-11-27T15:16:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 59 tests in 5.1s (33 jobs, 16 at a time; slowest: SpeedGetattr 4s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s; cpu 28.5 s) / OK · ran in lane ../foreman.lanes/T-7377 [ran] [tree 723d72d6bafa] [world c30dcdb9a4] (2026-11-27T15:16:46Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → exit 0 · Ran 5 tests in 1.1s (1 jobs, 16 at a time; slowest: AcceptLine 0s; cpu 0.9 s) / OK · ran in lane ../foreman.lanes/T-7377 [ran] [tree 723d72d6bafa] [world c30dcdb9a4] (2026-11-27T15:16:48Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ViaPilotReturn -k UnlandedBlocked` → exit 0 · Ran 6 tests in 1.6s (2 jobs, 16 at a time; slowest: ViaPilotReturn 1s, UnlandedBlocked 0s; cpu 1.5 s) / OK · ran in lane ../foreman.lanes/T-7377 [ran] [tree 723d72d6bafa] [world c30dcdb9a4] (2026-11-27T15:16:50Z)
- (audit intent) `fm-reviewer intent lens on the lane diff, then the fixes re-run (SpeedNarrow 14/14)` → 2 findings (indented module-level spawn, one-line def) fixed with an AST import-time line set; tests added [tree 723d72d6bafa] (2026-11-27T15:17:13Z)
- (audit adversary) `fm-reviewer adversary lens: tried to slip a spawn past the gate via hook scripts and import aliases` → hook-script seeds and the 'as' alias bug fixed; guardrails.py no longer matches the guard pattern; a lane-made module a hook script imports is hook-side (tested) [tree 723d72d6bafa] (2026-11-27T15:17:14Z)
- (audit edge) `fm-reviewer edge+perf lens: unparseable files, no trailing newline, git under the lock` → unparseable file falls back to column 0 (tested); stdout/stderr joined with a newline (tested); return_tip read before the mutate (tested); _clear_return left as is (needed before the lane, T-7053) [tree 723d72d6bafa] (2026-11-27T15:17:14Z)
- (audit intent) `fm-reviewer intent lens on the lane diff; fixes re-run (SpeedNarrow 14/14)` → 2 findings fixed with an AST import-time line set; tests added [tree ac943f68a38d] (2026-11-27T15:18:17Z)
- (audit adversary) `fm-reviewer adversary lens: spawns slipped past via hook scripts and import aliases` → hook-script seeds and the as-alias bug fixed; guardrails.py no longer a guard file; lane-made module imported by a hook script is hook-side (tested) [tree ac943f68a38d] (2026-11-27T15:18:17Z)
- (audit edge) `fm-reviewer edge+perf lens: unparseable files, no trailing newline, git under the lock` → column-0 fallback tested; newline join tested; tip read before the mutate tested; _clear_return kept (T-7053) [tree ac943f68a38d] (2026-11-27T15:18:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 59 tests in 6.8s (33 jobs, 16 at a time; slowest: SpeedGetattr 5s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s; cpu 32.0 s) / OK [ran] [tree 21714316d052] [world c30dcdb9a4] (2026-11-27T15:23:09Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k AcceptLine` → exit 0 · Ran 5 tests in 1.2s (1 jobs, 16 at a time; slowest: AcceptLine 0s; cpu 1.0 s) / OK [ran] [tree 21714316d052] [world c30dcdb9a4] (2026-11-27T15:23:09Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ViaPilotReturn -k UnlandedBlocked` → exit 0 · Ran 6 tests in 1.8s (2 jobs, 16 at a time; slowest: ViaPilotReturn 1s, UnlandedBlocked 0s; cpu 1.8 s) / OK [ran] [tree 21714316d052] [world c30dcdb9a4] (2026-11-27T15:23:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c0c90b71)` → as recorded before the merge, after lane tip 6c0c90b71 [tree 21714316d052] (2026-11-27T15:23:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c0c90b71)` → as recorded before the merge, after lane tip 6c0c90b71 [tree 21714316d052] (2026-11-27T15:23:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c0c90b71)` → as recorded before the merge, after lane tip 6c0c90b71 [tree 21714316d052] (2026-11-27T15:23:09Z)
## Log
- 2026-11-27T14:39:28Z created
- 2026-11-27T14:39:37Z lane: ~/.claude/foreman.lanes/T-7377 on foreman/T-7377
- 2026-11-27T14:49:27Z focused
- 2026-11-27T14:49:27Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-27T14:56:37Z scope: serve.py and lanepilot.py are the runner and pilot whose return/accept paths caused the parked lanes; lanes.py holds the speed gate; tests sit beside each
- 2026-11-27T15:22:46Z merged foreman/T-7377 in merge train
- 2026-11-27T15:23:17Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T15:23:21Z done
- 2026-11-27T15:23:21Z land: close commit pending
- 2026-11-27T15:23:32Z land: close committed
- 2026-11-27T15:23:33Z lane removed: ~/.claude/foreman.lanes/T-7377
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- decision 2026-11-27: T-7377: the speed gate's rule (1) blocks only a spawn in a hook/guard file or at a hook-reach module's top level; others become notes, with the land…
- the similar finished task took 3 steps
## NUMBERS
NUMBERS: none: speed_blocks keeps the same one-pass scan (one more branch per changed line); _accept adds one regex pass over a few output lines; _clear_return does nothing unless a stale stamp is set; no hook-path code changed
## Close fields
CHANGELOG: Accept's speed gate blocks a spawn only in a hook or guard file, or in code a hook runs on import (top-level, decorators, defaults, class bodies, read from the lane's parsed files), and follows the hook scripts' own imports; a spawn in a function of a reached module is a note. The pilot's refused-accept line names the refusal, a run lane's return stamps its tip, and a blocked lane's files no longer hold queued tasks (T-7377).
LESSON: A gate that reads diff text by column guesses at Python semantics; parse the file (AST) for what runs on import, and seed reach from every entry point (hook scripts, not just hook-named modules). A refusal message must survive the footer the CLI prints after it.
WHY-NOT-CAUGHT: SpeedStandingAccept only covered spawns that should block; no test fed a real lane's spawn in a function of a reached module or a refused accept through the pilot, and the 32 refused lanes showed only 'Next: sampo next' in the pilot log.
NUMBERS: lanes refused by the speed gate before: 32 of the returned set; after: a spawn in a function of 190 reached modules is a note, so those lanes pass unless they add import-time spawns.
DOCS: none: internal gate, pilot and runner behaviour; the speed_blocks, _accept and _clear_return docstrings say the new rules
## Measurements
lanes refused by the speed gate before: 32 of the returned set; after: a spawn in a function of 190 reached modules is a note, so those lanes pass unless they add import-time spawns.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
SpeedStandingAccept only covered spawns that should block; no test fed a real lane's spawn in a function of a reached module or a refused accept through the pilot, and the 32 refused lanes showed only 'Next: sampo next' in the pilot log.
## Lessons
- A gate that reads diff text by column guesses at Python semantics; parse the file (AST) for what runs on import, and seed reach from every entry point (hook scripts, not just hook-named modules). A refusal message must survive the footer the CLI prints after it.
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lanepilot.py
- plugin/tests/test_lanes.py
- plugin/tests/test_serve.py
