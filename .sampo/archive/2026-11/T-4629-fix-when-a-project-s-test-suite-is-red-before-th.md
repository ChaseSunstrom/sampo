---
id: T-4629
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T08:59:54Z
updated: 2026-11-14T10:06:53Z
builder_model: haiku
base: 384ecc6f76df5048e80b65e988bdc9efba0658d1
base_tree: 86372eb615af5822a57a8f4eb5acab9044af739b
predict_minutes: 64
predict_attempts: 1
plan0_at: 2026-11-14T09:00:49Z
plan0_scope: []
builder_returned: 2026-11-14T09:30:37Z
lane_stop: merged 2026-11-14T10:02:38Z
verified: strong
unproven: [docs]
lane_verified: 24664f508194d6fb79e4e3e46aefd3c568437ee6
---
# FIX: when a project's test suite is red before the work, Smith has no keep check at all,…
## Raw request
> FIX: when a project's test suite is red before the work, Smith has no keep check at all, so tests that passed before can be broken unseen (exam run all14-04f8: 2 of 4 runs that broke kept checks, 3 of 5 broken checks, had 'keep check (before): red'). Wanted: with a red suite before the work, the keep check becomes 'every test that passed before still passes': record the passing test ids from the before-run (unittest/pytest per-test results), and after each step and at a stop compare; a test that passed before and fails now is red, and T-4614's restore acts on it; tests red before are not held against the run
## Interpretation
Reading 1 (chosen): smith._keep_begin runs the project's test command once before the plan; only when it is green does the run get a keep check. When it is red before the work (often the very reason for the task: some tests fail), run.keep_cmd is cleared and nothing guards the tests that did pass. Exam run all14-04f8: two runs with 'keep check (before): red' broke 3 checks that passed before. Wanted: a red suite before the work still yields a keep check, over the tests that passed before: the before-run's per-test results are read (which test ids passed), and a later run of the same command is green when every one of those ids still passes, red when one of them fails or is gone, whatever the tests that were red before do. The notes, the stats, the step and stop checks and T-4614's restore then work unchanged on that state. When per-test results cannot be read from the command's output (an unknown runner), behaviour stays as today (no keep check) and the stats say why. Reading 2 (ruled out): treat any red as red; the run would be blamed for failures it did not cause and could never be green. Reading 3 (ruled out): pick a subset of test files that pass and run only those; a file can hold both passing and failing tests.
## Assumptions (confidence)
## Acceptance criteria
- [x] with a test suite red before the work, a Smith run gets a keep check over the tests that passed before: breaking one of them is red at the step and stop checks, fixing or leaving the already failing ones is green, and an unreadable runner leaves no keep check with the reason in the stats — verify with `python3 plugin/tests/run.py test_smith_keep_passing`
## Non-goals
No change for a suite green before the work; no new model call; no prompt lengthened; runners beyond unittest and pytest only if a reader already exists; the exam packs are not read.
## Approach (options → choice → why)
1) use what exists: smith.py's keep machinery (_keep_begin, Run.keep_run, keep_own which already reruns the check without files the run created, keep_tail), the test-result readers Sampo already has (grep for parsers of unittest and pytest output in plugin/lib/sampo: prove's suite detection, check.py or racemetrics, 'FAILED (', 'failures=', junit) and core's runner detection. Rerun the before-command in a verbose form the reader understands (unittest -v, pytest -rA or its short summary) only when the plain run was red; store the passing ids on the run; keep_run compares. Measure: tests with a scripted model in plugin/tests/test_smith_keep_passing.py on a fixture project with two passing tests and one failing: before the work the keep check is set with 2 held tests; an edit that breaks a held test makes the step check red and a stop restores (T-4614); an edit that fixes the failing one stays green; an edit that leaves the failing one failing stays green; an unknown runner gives no keep check with a reason. Likely outcome: red-suite projects get the same guard as green ones; fails if: the verbose rerun doubles a slow suite's time (bounded by KEEP_TIMEOUT, and skipped with a reason when the first run took over half of it). 2) hold test files: keep the files whose tests all passed. Likely outcome: simpler reader; fails if: a mixed file leaves its passing tests unguarded. 3) do less: say in the stats that passing tests are unguarded. Likely outcome: visible; fails if: nothing is protected. Choice 1 (80%).
## Risks and rollback
Risk: a flaky test that passed before and fails later by chance makes the check red and a stop throws work into a patch; the patch is kept and named, and a held test that fails is rerun once before it counts. Risk: test ids differ between runs (parametrised names); ids are compared as the runner prints them and a missing id counts as red only when its file still exists. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, MASTER.md, plugin/lib/sampo/lanes.py.
## Execution prompt
## Steps
1. [x] find the existing per-test result readers; failing tests in plugin/tests/test_smith_keep_passing.py with a scripted model; the before-run's passing ids and the comparison in keep_run; the stats line; existing keep and time-restore tests green; map note in docs/map/files-lib-4.md
## Resume here
<!-- auto -->
- 2026-11-14T09:12:07Z steps 1/1 done
- git: worktree-agent-ab083996c29c8baea; 3 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/smith.py, plugin/tests/test_smith_keep_passing.py
- touched since last checkpoint: plugin/lib/sampo/smith.py, docs/map/files-lib-4.md, plugin/tests/test_smith_keep_passing.py
## Docs impact
docs/map/files-lib-4.md (one bullet on the held-test keep check)
## Verification evidence
- `python3 plugin/tests/run.py test_smith_keep_passing` → ✗ exit 1 · Ran 16 tests in 109.2s (6 jobs, 8 at a time; slowest: RedBefore 2s, EndToEnd 1s, Unreadable 1s; cpu 7.3 s; waited 101 s of 109 s wall for a slot (92%), 225 s summed over jobs) / FAILED (6 classes: test_smith_keep_passing.RedBefore, test_smith_keep_passing.Verbose, test_smith_keep_passing.EndToEnd, test_smith_keep_passing.Green, test_smith_keep_passing.NoPassing, +1 more) (start tree + this task's tests) [ran] [tree 5420df3ef6c6] [world c30dcdb9a4] (2026-11-14T09:06:56Z)
- `python3 plugin/tests/run.py test_smith_keep_passing` → ✗ exit 1 · Ran 16 tests in 110.4s (6 jobs, 8 at a time; slowest: RedBefore 3s, EndToEnd 1s, Green 1s; cpu 8.3 s; waited 95 s of 110 s wall for a slot (86%), 294 s summed over jobs) / FAILED (5 classes: test_smith_keep_passing.RedBefore, test_smith_keep_passing.EndToEnd, test_smith_keep_passing.Unreadable, test_smith_keep_passing.NoPassing, test_smith_keep_passing.Verbose) [ran] [tree 5420df3ef6c6] [world c30dcdb9a4] (2026-11-14T09:06:56Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_keep_passing` → exit 0 · (no output) [ran] [tree 5f2846007754] [world c30dcdb9a4] (2026-11-14T09:07:52Z)
- (step 1) `python3 plugin/tests/run.py test_smith_keep_passing` → exit 0 · (no output) [ran] [tree 5f2846007754] [world c30dcdb9a4] (2026-11-14T09:07:52Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_keep_passing` → exit 0 · Ran 16 tests in 145.8s (6 jobs, 8 at a time; slowest: EndToEnd 8s, RedBefore 5s, Green 1s; cpu 10.6 s; waited 137 s of 146 s wall for a slot (94%), 530 s summed over jobs) / OK [ran] [tree 9aed023defea] [world c30dcdb9a4] (2026-11-14T09:15:37Z)
- (step 1) `python3 plugin/tests/run.py test_smith_keep_passing` → exit 0 · Ran 9 tests in 12.0s (1 jobs, 8 at a time; slowest: RedBefore 5s; cpu 6.8 s); 7 more green in the cache / OK [ran] [tree 9aed023defea] [world c30dcdb9a4] (2026-11-14T09:15:51Z)
- (audit intent) `read the report and smith.py's keep_run, keep_hold, _per_test and _verbose against the request: a suite red before the work holds the ids of the tests that passed (read from unittest -v or pytest -rA lines through the existing bench_swe reader); a later red run is green when all held ids still pass, red naming the ones that fail or are gone; a green suite is unchanged; an unknown runner, a suite too slow to run twice or no passing test leaves no keep check with the reason` → held: 16 tests red before and green after, 636 related smith tests green; a command with pipes or substitutions is not rewritten; held set capped; open: a flaky held test turns the check red with no rerun (the plan's mitigation was not built), only unittest fixtures were tested, not a real pytest project [tree 56c00cdaf29e] (2026-11-14T09:30:48Z)
- (audit edge) `read the report and smith.py's keep_run, keep_hold, _per_test and _verbose against the request: a suite red before the work holds the ids of the tests that passed (read from unittest -v or pytest -rA lines through the existing bench_swe reader); a later red run is green when all held ids still pass, red naming the ones that fail or are gone; a green suite is unchanged; an unknown runner, a suite too slow to run twice or no passing test leaves no keep check with the reason` → held: 16 tests red before and green after, 636 related smith tests green; a command with pipes or substitutions is not rewritten; held set capped; open: a flaky held test turns the check red with no rerun (the plan's mitigation was not built), only unittest fixtures were tested, not a real pytest project [tree 56c00cdaf29e] (2026-11-14T09:30:48Z)
- (audit adversary) `read the report and smith.py's keep_run, keep_hold, _per_test and _verbose against the request: a suite red before the work holds the ids of the tests that passed (read from unittest -v or pytest -rA lines through the existing bench_swe reader); a later red run is green when all held ids still pass, red naming the ones that fail or are gone; a green suite is unchanged; an unknown runner, a suite too slow to run twice or no passing test leaves no keep check with the reason` → held: 16 tests red before and green after, 636 related smith tests green; a command with pipes or substitutions is not rewritten; held set capped; open: a flaky held test turns the check red with no rerun (the plan's mitigation was not built), only unittest fixtures were tested, not a real pytest project [tree 56c00cdaf29e] (2026-11-14T09:30:49Z)
- (audit intent) `re-read after merging the trunk: a suite red before the work holds the tests that passed then; breaking one is red at the step and stop checks; green suites unchanged; unknown runners leave no keep check with a reason` → held: merge clean; 16 tests red before, green after; open: no rerun for a flaky held test (T-4630) [tree 9cea926fea31] (2026-11-14T09:33:32Z)
- (audit edge) `re-read after merging the trunk: a suite red before the work holds the tests that passed then; breaking one is red at the step and stop checks; green suites unchanged; unknown runners leave no keep check with a reason` → held: merge clean; 16 tests red before, green after; open: no rerun for a flaky held test (T-4630) [tree 9cea926fea31] (2026-11-14T09:33:33Z)
- (audit adversary) `re-read after merging the trunk: a suite red before the work holds the tests that passed then; breaking one is red at the step and stop checks; green suites unchanged; unknown runners leave no keep check with a reason` → held: merge clean; 16 tests red before, green after; open: no rerun for a flaky held test (T-4630) [tree 9cea926fea31] (2026-11-14T09:33:34Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_keep_passing` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 8 at a time; slowest: ; cpu 2.4 s); 16 more green in the cache / OK [ran] [tree 6b5c372fc852] [world c30dcdb9a4] (2026-11-14T10:05:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e6a4e2936)` → as recorded before the merge, after lane tip e6a4e2936 [tree 6b5c372fc852] (2026-11-14T10:05:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e6a4e2936)` → as recorded before the merge, after lane tip e6a4e2936 [tree 6b5c372fc852] (2026-11-14T10:05:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e6a4e2936)` → as recorded before the merge, after lane tip e6a4e2936 [tree 6b5c372fc852] (2026-11-14T10:05:06Z)
## Log
- 2026-11-14T08:59:54Z created
- 2026-11-14T09:00:23Z planned: it has criteria and steps
- 2026-11-14T09:00:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4629.builder.md
- 2026-11-14T09:00:49Z focused
- 2026-11-14T09:00:49Z predicted from its closes: 64 min, 1 attempt(s)
- 2026-11-14T09:30:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T10:02:38Z merged worktree-agent-ab083996c29c8baea in merge train
- 2026-11-14T10:05:31Z done
- 2026-11-14T10:05:38Z committed 061088cd1 (1 file)
- 2026-11-14T10:05:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab083996c29c8baea
- 2026-11-14T10:06:53Z verified: the full suite is green on 24664f508, which contains 24664f508
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4614 [FIX M, done, 1 steps] Smith stopping out of time (or on any refusal that ends the run) leaves half-made edits… — lesson: A new Run method name can silently shado…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
## Close fields
CHANGELOG: Smith's keep check now survives a suite that was red before the work: it holds the tests that passed then, so breaking one is red at the step and stop checks and the stop puts the tree back (T-4629)
TITLE: Keep check over the tests that passed before a red suite (T-4629)
LESSON: A guard that only exists when the baseline is green silently disappears on the projects that need it most, so give a degraded baseline (red) its own weaker but real check instead of none.
NUMBERS: none: behaviour change; the exam evidence was 2 of 4 runs that broke kept checks with "keep check (before): red", and the effect shows only on the next exam run
DOCS: docs/map/files-lib-4.md (one bullet on the held-test keep check)
WHY-NOT-CAUGHT: none: T-4614 added the restore only for a green baseline, and no test or gate covered a red suite before the work until exam run all14-04f8 showed 2 of 4 such runs.
## Measurements
none: behaviour change; the exam evidence was 2 of 4 runs that broke kept checks with "keep check (before): red", and the effect shows only on the next exam run
## Why not caught
none: T-4614 added the restore only for a green baseline, and no test or gate covered a red suite before the work until exam run all14-04f8 showed 2 of 4 such runs.
## Lessons
- A guard that only exists when the baseline is green silently disappears on the projects that need it most, so give a degraded baseline (red) its own weaker but real check instead of none.
## Files touched
- plugin/tests/test_smith_keep_passing.py
- plugin/lib/sampo/smith.py
- docs/map/files-lib-4.md
