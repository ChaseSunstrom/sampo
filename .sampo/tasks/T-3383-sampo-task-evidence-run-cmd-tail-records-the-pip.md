---
id: T-3383
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T06:41:41Z
updated: 2026-11-18T18:17:25Z
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-06T08:45:58Z
plan0_scope: []
builder_returned: 2026-11-06T09:56:04Z
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
inferred_deps: [T-3353]
inferred_why: T-3353: named in its request
lane_stop: merged 2026-11-18T17:20:07Z
lane_verified: 7d219f87768e2cf8d37a6ee147efec108c72c9f8
verified: strong
unproven: [meaning]
---
# Sampo task evidence --run '<cmd> | tail' records the pipe's exit code, not the…
## Raw request
> FIX: sampo task evidence --run '<cmd> | tail' records the pipe's exit code, not the command's: refuse a top-level pipe in --run, or run it with pipefail and say so (T-3353 builder)
## Interpretation
Reading 1: run --run with pipefail. Reading 2 (ruled out): refuse top-level pipes, which would break legitimate pipes like grep|wc.
## Assumptions (confidence)
## Acceptance criteria
- [x] false | cat records failure, true | cat success — verify with `python3 plugin/tests/run.py test_evidence_quality`
## Non-goals
## Approach (options → choice → why)
1) use what exists: core.run_command already shared, add -o pipefail; fails if: a command relies on a tolerated pipe failure 2) refuse pipes; fails if: legit pipes blocked 3) do less: document only; fails if: still records green. Choice 1 (90%): shared path, one line
## Risks and rollback
## Execution prompt
## Steps
1. [x] pipefail in run_command + test
## Resume here
## Docs impact
none: the change is internal to core.py, cli.py and tests; no doc names the pipe behaviour
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_evidence_quality` → exit 0 · Ran 20 tests in 56.9s (5 jobs, 16 at a time; slowest: Bench 4s, Inconclusive 1s, Assume 1s) / OK [ran] [tree 2cf307836d1e] [world 2f1906870a] (2026-11-06T08:48:41Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_cli test_core test_doctor test_evidence_quality test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [14.79s] [ran] [tree 2cf307836d1e] [world 2f1906870a] (2026-11-06T08:50:09Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_quality` → exit 0 · Ran 21 tests in 9.2s (5 jobs, 16 at a time; slowest: Bench 7s, Assume 2s, Inconclusive 1s) / OK [ran] [tree 3098e6d97eaa] [world 2f1906870a] (2026-11-06T08:54:09Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_cli test_core test_doctor test_evidence_quality test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [13.97s] [ran] [tree 3098e6d97eaa] [world 2f1906870a] (2026-11-06T08:54:50Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality` → exit 0 · Ran 22 tests in 67.5s (5 jobs, 16 at a time; slowest: Bench 5s, Assume 1s, Inconclusive 1s) / OK [ran] [tree 12ec2871a74b] [world 2f1906870a] (2026-11-06T09:13:05Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality` → ✗ exit 1 · Ran 22 tests in 47.1s (5 jobs, 16 at a time; slowest: Bench 5s, Assume 1s, Inconclusive 1s) / FAILED (1 classes: test_evidence_quality.Pipefail) [ran] [tree 9de8269e2c64] [world 2f1906870a] (2026-11-06T09:13:58Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality` → exit 0 · Ran 22 tests in 103.0s (5 jobs, 16 at a time; slowest: Bench 7s, Assume 2s, Surprise 2s) / OK [ran] [tree 5b26dfd49424] [world 2f1906870a] (2026-11-06T09:15:46Z)
- (step 1) `python3 plugin/tests/run.py test_evidence_quality` → exit 0 · Ran 22 tests in 129.8s (13 jobs, 16 at a time; slowest: Inconclusive 2s, Bench.test_medians_before_and_after_are_recorded_and_finish_accepts_them 2s, Bench.test_a_command_resolving_into_the_tree_runs_ [ran] [tree 5b26dfd49424] [world 2f1906870a] (2026-11-06T09:17:58Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_cli test_core test_doctor test_evidence_quality test_hooks test_kalevala test_lane_twins test_lanes test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 1114 tests in 624.1s (445 jobs, 16 at a time; slowest: AffectedPairs.test_only_the_red_first_file_itself_is_left_out 99s, AffectedPairs.test_an_affected_run_with_evidence_records_it 45s, AffectedP [ran] [tree 5b26dfd49424] [world 2f1906870a] (2026-11-06T09:28:33Z)
- (step 1) `python3 plugin/tests/run.py test_hooks test_evidence_quality` → exit 0 · Ran 281 tests in 149.9s (209 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 7s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_take [ran] [tree deb65b21c0b6] [world 2f1906870a] (2026-11-06T09:51:38Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_cli test_core test_doctor test_evidence_quality test_hooks test_kalevala test_lane_twins test_lanes test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [26.02s] [ran] [tree deb65b21c0b6] [world 2f1906870a] (2026-11-06T09:55:52Z)
- (audit intent) `read the rework diff: run_command and _run_bash gain pipefail, set by evidence, hypo, assume and prove --run callers only` → false | cat records failure and true | cat success (failed before the change); a configured gate keeps the last stage's exit; exit 141 gets a line naming SIGPIPE and pointing at | tail [tree 21b52b2073ae] (2026-11-18T06:44:29Z)
- (audit edge) `| head closing early, --repeat runs, a cargo-folder run, internal callers like finish and stored verifies` → 141 named, not silent; --repeat passes pipefail; both _run_bash paths carry it; internal callers left on the old behaviour by design; test_evidence_quality 23 OK, 604-test run with the shape modules OK [tree 21b52b2073ae] (2026-11-18T06:44:29Z)
- (ac 1) `python3 plugin/tests/run.py test_evidence_quality` → exit 0 · Ran 3 tests in 10.6s (1 jobs, 8 at a time; slowest: Pipefail 1s; cpu 5.1 s); 20 more green in the cache / OK [ran] [tree 963e6fcf1ca5] [world c30dcdb9a4] (2026-11-18T18:16:54Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 963e6fcf1ca5] [world c30dcdb9a4] (2026-11-18T18:16:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec338279a)` → as recorded before the merge, after lane tip ec338279a [tree 963e6fcf1ca5] (2026-11-18T18:16:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec338279a)` → as recorded before the merge, after lane tip ec338279a [tree 963e6fcf1ca5] (2026-11-18T18:16:54Z)
## Log
- 2026-11-06T06:41:41Z created
- 2026-11-06T08:45:46Z planned: it has criteria and steps
- 2026-11-06T08:45:58Z focused
- 2026-11-06T08:45:58Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-06T17:37:49Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2f1e18efd3bd34d3 (branch worktree-agent-a2f1e18efd3bd34d3 kept: not merged)
- 2026-11-06T17:37:50Z lane: ~/.claude/foreman.lanes/T-3383 on foreman/T-3383
- 2026-11-06T17:38:39Z focused
- 2026-11-07T06:01:24Z focused
- 2026-11-07T09:48:31Z focused
- 2026-11-08T20:53:20Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py
- 2026-11-18T03:23:42Z lane triage 2026-11-17: REWORK on today's trunk: evidence --run '<cmd> | tail' records the pipe's exit; branch runs user --run strings under bash -o pipefail (run_command pipefail=True), names SIGPIPE 141; 58 lines. / Still true on trunk: core.py run_command (:2431) -> _run_bash uses ['bash','-c',cmd] with no pipefail; trunk only warns at verify-writing time (core.py:8829) and a gate-pipe hook (hooks.py:3311). / Conflicts: cli.py (5 hunks), core.py (3): run_command gained niced/run_id/watch/argv0 and the _run_bash split. Redo: add pipefail param through run_command -> _run_bash and the cli.py 
- 2026-11-18T06:44:08Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-18T06:44:30Z rework left internal callers (finish, stored lane verifies, prove --same, _run_at) on last-stage exit; the builder's two untracked test-log files in the lane were removed by the main session
- 2026-11-18T17:20:07Z merged foreman/T-3383 in merge train
- 2026-11-18T17:46:25Z verified: the full suite is green on 63e4ad8b3, which contains 7d219f877
- 2026-11-18T18:17:18Z done
- 2026-11-18T18:17:23Z committed dd624aba5 (1 file)
- 2026-11-18T18:17:25Z lane removed: ~/.claude/foreman.lanes/T-3383
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0773 [FIX S, done, 2 steps] Evidence runs whose output reports failing tests count as failures even when a pipe hides the exit — lesson: evidence must read the run's o…
- T-2765 [FIX S, done, 2 steps] A piped fm check (or sampo check) without pipefail is refused with how to run it instead, rather than a note read after the fact: the exit …
- T-1759 [FIX S, done, 1 steps] A piped fm check reads green when the gates are red: say so on the Bash call
- decision 2026-11-02: [costly] T-2663's credential-name exemption reverted; the bare-name refusal stays fail-closed
- similar finished tasks took 1–2 steps
- start here (files T-0773 touched): plugin/tests/test_core.py, plugin/lib/fmcore.py
## Close fields
CHANGELOG: sampo task evidence --run 'cmd | tail' (and hypo, assume, prove) now runs under bash -o pipefail, so a failing stage of a pipe records as a failure, and an early-closing | head is named as SIGPIPE (exit 141) (T-3383).
TITLE: Evidence --run strings fail when any pipe stage fails (T-3383)
LESSON: A shared runner's new safety flag belongs only on the callers that record user-supplied strings; configured gates keep the old behaviour.
NUMBERS: none: behaviour fix, no metric
DOCS: none: the change is internal to core.py, cli.py and tests; no doc names the pipe behaviour
## Why not caught
The evidence tests only ran commands that succeed or fail outright, never a failing stage inside a pipe, and run_command used plain bash without pipefail, so 'cmd | tail' recorded tail's exit code.
## Measurements
none: behaviour fix, no metric
## Lessons
- A shared runner's new safety flag belongs only on the callers that record user-supplied strings; configured gates keep the old behaviour.
## Files touched
- plugin/tests/test_evidence_quality.py
