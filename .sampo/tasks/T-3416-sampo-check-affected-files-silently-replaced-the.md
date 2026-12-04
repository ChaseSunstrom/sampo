---
id: T-3416
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T09:08:54Z
updated: 2026-11-22T01:36:18Z
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-06T09:12:37Z
plan0_scope: []
builder_returned: 2026-11-06T09:44:24Z
lane_stop: merged 2026-11-18T17:20:07Z
lane_verified: 6eec68ad3588a7c419b36cb0360db44863d96967
verified: strong
unproven: [docs, meaning]
---
# 'sampo check affected <files>' silently replaced the project's affected-tests template…
## Raw request
> FIX: 'sampo check affected <files>' silently replaced the project's affected-tests template with 'plugin/lib/sampo/louhi.py plugin/tests/test_exam.py' (a lane builder meant 'check --affected'), so every lane's affected check ran louhi.py as a program (exit 126) for ~20 min. Refuse a template with no {tests}/{names} placeholder (hint: did you mean sampo check --affected?), refuse template and gate changes from a lane (project config is the main session's), and log every template change as an event with the old value
## Interpretation
Reading 1: guard the setter (placeholder, lane, log). Reading 2: remove the verb's setter form entirely; ruled out, tests and docs use it.
## Assumptions (confidence)
## Acceptance criteria
- [x] Template without placeholder refused, change logged — verify with `python3 plugin/tests/run.py test_cli -k test_affected_template_needs`
- [x] Lane cannot change gates — verify with `python3 plugin/tests/run.py test_cli -k test_lane_cannot_change`
## Non-goals
## Approach (options → choice → why)
1) use what exists: guards in the setter branch (likely outcome: small, works; fails if a lane test can't fake a lane). 2) a separate set verb (fails if callers break). 3) do less: only the placeholder check (likely outcome: lane edits still unlogged). Choice 1 (80%): smallest diff covering all.
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests, guards, help
## Resume here
## Docs impact
docs/map/ops-1.md (affected-tests-per-runner entry)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cli -k test_affected_template_needs -k test_lane_cannot_change` → exit 0 · Ran 2 tests in 3.3s (1 jobs, 16 at a time; slowest: Checks 0s) / OK [ran] [tree ee8c1ce9d850] [world 2f1906870a] (2026-11-06T09:13:11Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_cli test_doctor test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [23.84s] [ran] [tree ee8c1ce9d850] [world 2f1906870a] (2026-11-06T09:16:47Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k test_affected_template_needs -k test_lane_cannot_change -k per_extension` → exit 0 · Ran 2 tests in 239.6s (2 jobs, 16 at a time; slowest: Checks.test_lane_cannot_change_project_gates 1s, Checks.test_affected_template_needs_a_placeholder_and_is_logged 1s) / OK [ran] [tree 1d2552de7b72] [world 2f1906870a] (2026-11-06T09:35:31Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k test_each_test_extension_gets_its_own_runner` → exit 0 · Ran 1 tests in 348.6s (1 jobs, 16 at a time; slowest: Checks 0s) / OK [ran] [tree 1d2552de7b72] [world 2f1906870a] (2026-11-06T09:41:36Z)
- (audit intent) `read the rework diff (cli.py check config block, fmguard CHECK_BOOL, three tests given --literal) against both criteria` → a template with neither placeholder is a usage error naming sampo check --affected, --literal overrides; a lane is refused add, rm, paths and any template or --clear change, reading still works; T-3671's --clear and affected_template log kept [tree 21b52b2073ae] (2026-11-18T06:36:47Z)
- (audit adversary) `a lane trying to weaken its own gates: add, rm, paths, onwrite, ambient, affected with words or --clear` → every write form is a PolicyError in a lane; the guard's option table only learns --literal takes no value, so the Ward reads the verb the same; test_guard_exec_vectors and shape modules 436 OK [tree 21b52b2073ae] (2026-11-18T06:36:48Z)
- (audit edge) `words plus --clear, a bare call, an existing placeholder-less template in tests` → both together is a usage error; a bare call shows; the three trunk tests that set one now pass --literal; test_cli and friends 378 OK [tree 21b52b2073ae] (2026-11-18T06:36:48Z)
- `python3 plugin/tests/run.py test_cli -k test_affected_template_needs` → ✗ exit 1 · Ran 1 tests in 22.4s (1 jobs, 4 at a time; slowest: Checks 1s; cpu 4.4 s; waited 15 s of 22 s wall for a slot (67%), 15 s summed over jobs) / FAILED (1 classes: test_cli.Checks) (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:11:50Z)
- `python3 plugin/tests/run.py test_cli -k test_affected_template_needs` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 4 at a time; slowest: Checks 1s; cpu 1.4 s) / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:11:50Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k test_affected_template_needs` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 4 at a time; slowest: Checks 0s; cpu 0.9 s) / OK [ran] [tree 651d581de735] [world c30dcdb9a4] (2026-11-21T00:51:11Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k test_lane_cannot_change` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 4 at a time; slowest: Checks 0s; cpu 0.8 s) / OK [ran] [tree 651d581de735] [world c30dcdb9a4] (2026-11-21T00:51:11Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 651d581de735] [world c30dcdb9a4] (2026-11-21T00:51:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 651d581de735] (2026-11-21T00:51:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 651d581de735] (2026-11-21T00:51:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 651d581de735] (2026-11-21T00:51:11Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 06bffca56ea3] [world c30dcdb9a4] (2026-11-21T02:38:47Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 06bffca56ea3] (2026-11-21T02:38:47Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 06bffca56ea3] (2026-11-21T02:38:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 06bffca56ea3] (2026-11-21T02:38:47Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 0b70e804d684] [world c30dcdb9a4] (2026-11-21T08:55:51Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 0b70e804d684] (2026-11-21T08:55:51Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 0b70e804d684] (2026-11-21T08:55:51Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 0b70e804d684] (2026-11-21T08:55:51Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree a469b0f3d3f6] [world c30dcdb9a4] (2026-11-21T12:41:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree a469b0f3d3f6] (2026-11-21T12:41:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree a469b0f3d3f6] (2026-11-21T12:41:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree a469b0f3d3f6] (2026-11-21T12:41:11Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 0dacfaf039ec] [world c30dcdb9a4] (2026-11-21T14:40:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 0dacfaf039ec] (2026-11-21T14:40:49Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 0dacfaf039ec] (2026-11-21T14:40:49Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree 0dacfaf039ec] (2026-11-21T14:40:49Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree be00ea864c53] [world c30dcdb9a4] (2026-11-22T01:35:21Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree be00ea864c53] (2026-11-22T01:35:21Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree be00ea864c53] (2026-11-22T01:35:21Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 02434fe36)` → as recorded before the merge, after lane tip 02434fe36 [tree be00ea864c53] (2026-11-22T01:35:21Z)
## Log
- 2026-11-06T09:08:54Z created
- 2026-11-06T09:12:25Z planned: it has criteria and steps
- 2026-11-06T09:12:32Z criterion 1 verify: `python3 plugin/tests/run.py test_cli.Checks.test_affected_template_needs_a_placeholder_and_is_logged` → `python3 plugin/tests/run.py test_cli -k test_affected_template_needs`
- 2026-11-06T09:12:32Z criterion 2 verify: `python3 plugin/tests/run.py test_cli.Checks.test_lane_cannot_change_project_gates` → `python3 plugin/tests/run.py test_cli -k test_lane_cannot_change`
- 2026-11-06T09:12:36Z focused
- 2026-11-06T09:12:37Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-08T06:09:32Z land: parked: conflicts with foreman/build: docs/map/ops-1.md, plugin/lib/sampo/cli.py
- 2026-11-18T03:23:56Z lane triage 2026-11-17: REWORK on today's trunk: sampo check affected refuses placeholder-less templates and lane changes; trunk lacks refusal, but cli.py:6275-6300 was rewritten by T-3671 (affected_template log, --for ext). Real conflict in plugin/lib/sampo/cli.py. Reapply refusal on that block. Task stays open.
- 2026-11-18T06:36:31Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T17:20:07Z merged worktree-agent-afec3ab52b3885cca in merge train
- 2026-11-18T17:46:25Z verified: the full suite is green on 63e4ad8b3, which contains 6eec68ad3
- 2026-11-18T18:17:34Z land: close refused: T-3416 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3416 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ 5b201dae33e0 02434fe36 ad5ea1920248
- 2026-11-18T18:27:43Z land --merged: left active: T-3416 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3416 --run "<test cmd>" (runs it on the start tree with this …
- 2026-11-19T06:39:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: the full sampo check is already running on this tree (pid 489976, started 2026-11-19T06:31:58Z); its output is in /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/check5339.out: wait for it rather than…
- 2026-11-19T12:30:42Z land: close refused: T-3416 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3416 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ 5b201dae33e0 02434fe36 23d9d1270dda
- 2026-11-19T14:37:38Z land --merged: left active: T-3416 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3416 --run "<test cmd>" (runs it on the start tree with this …
- 2026-11-19T16:37:56Z land: close refused: T-3416 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3416 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ 5b201dae33e0 02434fe36 74b9c0b6ba61
- 2026-11-19T17:41:03Z land --merged: left active: T-3416 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3416 --run "<test cmd>" (runs it on the start tree with this …
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:18:41Z land: close refused: T-3416 not finished, nothing ran: 1 thing missing; T-3416: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ f9cbeba11125 02434fe36 4b96c957ba4d
- 2026-11-21T00:51:30Z land: close refused: T-3416 not finished: the linked tests are too many to run in a close (affected set is 374 of 614 test files (6074 of 7511 recorded s, 81%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ ff378d97dfb3 02434fe36 ca937f17fdc3
- 2026-11-21T02:39:20Z land: close refused: T-3416 not finished: the linked tests are too many to run in a close (affected set is 367 of 618 test files (5563 of 7188 recorded s, 77%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ 52be2a7532ee 02434fe36 a7e6000aa72a
- 2026-11-21T08:56:18Z land: close refused: T-3416 not finished: the linked tests are too many to run in a close (affected set is 367 of 619 test files (5445 of 7075 recorded s, 77%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ 39ecd4a64f64 02434fe36 56ca7d691116
- 2026-11-21T12:41:33Z land: close refused: T-3416 not finished: the linked tests are too many to run in a close (affected set is 377 of 622 test files (5705 of 7337 recorded s, 78%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ d409b0956260 02434fe36 acaf1c110d3d
- 2026-11-21T14:41:11Z land: close refused: T-3416 not finished: the linked tests are too many to run in a close (affected set is 411 of 622 test files (5809 of 7073 recorded s, 82%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ 6bbfc8f478f1 02434fe36 1eef0fbf88b2
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:35:35Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T01:35:53Z done
- 2026-11-22T01:36:10Z committed c720518ac (1 file)
- 2026-11-22T01:36:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afec3ab52b3885cca
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2768 [CLEAN M, done, 3 steps] The skills, commands and output style say Sampo (T-2742 step 5b): every prose Foreman in plugin/skills, plugin/commands and plugin/output…
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- decision 2026-11-05: [costly] T-3219: the standing core yes now passes self-change gate holds made only of footprint, verb-count or hook-speed rows, per the user's 'I sa…
## Close fields
CHANGELOG: sampo check affected now refuses a template without {tests} or {names} (--literal overrides), and a lane can no longer change the project's gates or templates (T-3416).
TITLE: Refuse placeholder-less affected templates and lane gate changes (T-3416)
LESSON: When a verb's argument parser changes, the guard's option table and every test that sets the old form need the same edit.
NUMBERS: none: a behaviour guard, nothing to measure
DOCS: docs/map/ops-1.md (affected-tests-per-runner entry)
WHY-NOT-CAUGHT: the setter form 'sampo check affected TEMPLATE' accepted any string and changed project config from any tree; no test fed it file paths (the --affected typo) or ran it from a lane, and no event recorded the old value, so the bad template showed only as 20 minutes of exit-126 checks
## Measurements
none: a behaviour guard, nothing to measure
## Why not caught
the setter form 'sampo check affected TEMPLATE' accepted any string and changed project config from any tree; no test fed it file paths (the --affected typo) or ran it from a lane, and no event recorded the old value, so the bad template showed only as 20 minutes of exit-126 checks
## Lessons
- When a verb's argument parser changes, the guard's option table and every test that sets the old form need the same edit.
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_cli.py
- plugin/tests/test_close_affected.py
- plugin/tests/test_ship.py
- docs/map/ops-1.md
- plugin/lib/fmguard.py
