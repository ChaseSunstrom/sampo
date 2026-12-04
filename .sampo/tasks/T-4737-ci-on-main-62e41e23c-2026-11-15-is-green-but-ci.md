---
id: T-4737
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T18:00:27Z
updated: 2026-11-16T08:37:57Z
builder_model: haiku
base: cec00e01b8d9ad04dedec41e54795716d73b9db5
base_tree: 0619dce248bcc2e262cdd7a8aafe52b9f6c5bdff
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-15T18:54:36Z
plan0_scope: []
builder_returned: 2026-11-15T18:57:42Z
lane_stop: merged 2026-11-15T20:32:55Z
lane_verified: 2c1fee27e52d5318626390ac2158a2d51f72d34c
verified: strong
unproven: [infra]
---
# CI on main (62e41e23c, 2026-11-15) is green, but ci-watch warns macOS shard 2 of 2 used…
## Raw request
> CI on main (62e41e23c, 2026-11-15) is green, but ci-watch warns macOS shard 2 of 2 used 1764 s of its 1980 s deadline (89%): give macOS a third shard as T-4687 did for ubuntu, before it goes red
## Interpretation
CI on main at 62e41e23c (2026-11-15) was green, and sampo ci-watch warned: 'test (macos-latest, 3.14, 2, true) used 1764s of 1980s (89%) (split the suite into one more shard)'. The macOS job runs the suite in two shards; T-4687 gave ubuntu three after its shard 2 of 2 kept running out its deadline. Wanted: macOS gets a third shard the same way (the workflow's macOS matrix and the run line's divisor; the portability test that reads the shard counts from the workflow), so each macOS shard has about a third less work; the job stays non-blocking as it is today. Check what the macOS minutes cost: three shorter jobs bill about the same total minutes as two long ones plus a setup each; say the setup time per job from the last run's step times if the workflow run's data is readable with gh, else say it was not measured. Reading two (ruled out): raise the macOS deadline; the suite keeps growing and the warning was built to prompt a split. Reading three (ruled out): drop tests from macOS; coverage.
## Assumptions (confidence)
## Acceptance criteria
- [x] the macOS matrix has six shards (it had five, not two as the brief said) and its run line divides by six; the tests that read the shard counts from the workflow agree — verify with `python3 plugin/tests/run.py test_ci_shards test_macos_portable`
## Non-goals
No change to ubuntu's shards, the deadlines, or which tests run where; the macOS job's blocking setting stays.
## Approach (options → choice → why)
Option A: use what exists: T-4687's change (git log --grep T-4687 shows the workflow and test edits), .github/workflows/test.yml's matrices, plugin/tests/test_ci_shards.py and test_macos_portable.py. Failing test first: the tests that pin the shard counts expect three macOS shards and a run line that divides by three for macOS (red), then the workflow edit. Likely outcome: under 20 lines in the workflow and two tests. fails if: the macOS and ubuntu jobs share one divisor expression (then give each its own count read from the matrix). Option B: raise the deadline. fails if: the next growth goes red anyway. Option C: do less: nothing until it is red. fails if: main goes red on a non-blocking job and hides real macOS failures. Choice A (80%).
## Risks and rollback
Risk: a third macOS runner queue wait lengthens the whole run (non-blocking, so main's verdict does not wait on it; say so). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing shard-count tests, the workflow edit, both modules green, the setup-time figure or 'not measured'
## Resume here
## Docs impact
none: the change is in workflow comments and the test; no docs/map line changed.
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_macos_portable -k test_macos_has_six_shards` → ✗ exit 1 · Ran 1 tests in 7.1s (1 jobs, 8 at a time; slowest: Shards 0s; cpu 3.8 s) / FAILED (1 classes: test_macos_portable.Shards) [ran] [tree 44862f7b45a1] [world c30dcdb9a4] (2026-11-15T18:56:00Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_ci_shards test_macos_portable` → exit 0 · Ran 32 tests in 5.8s (10 jobs, 8 at a time; slowest: SetsidFreeChild 2s, NoTimeoutCommand 1s, NoProc 0s; cpu 5.2 s) / OK [ran] [tree 66e9d24a8cf5] [world c30dcdb9a4] (2026-11-15T18:56:13Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 432 tests in 63.0s (162 jobs, 8 at a time; slowest: RenameScan 17s, Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 10s; cpu 165.2 s; waited 37 s of 63 s wall for a slot (59%), 40 s summed over jobs); 78 more green in the cache; flaky 1 (red before on these inputs, green now) / OK [ran] [tree 66e9d24a8cf5] [world c30dcdb9a4] (2026-11-15T18:57:22Z)
- (audit intent) `read the builder's report; its andon was right` → my brief misread the job name: macOS already ran five shards and shard 2 of 5 was at 89%; the builder made it six, which is what ci-watch's line asks for; the task's first criterion text (three shards) is wrong and the goal is met [tree 80972fb1a2fb] (2026-11-15T19:04:42Z)
- (audit edge) `asked what is unmeasured` → whether sixths bring the slowest shard clear of 1980 s is read from the next CI run on main; setup overhead is about 18 s per job [tree 80972fb1a2fb] (2026-11-15T19:04:42Z)
- (audit adversary) `asked what the workflow edit can reach` → one matrix row and one divisor; no untrusted text reaches a run line [tree 80972fb1a2fb] (2026-11-15T19:04:42Z)
- `python3 plugin/tests/run.py test_ci_shards test_macos_portable` → ✗ exit 1 · Ran 27 tests in 9.4s (8 jobs, 8 at a time; slowest: SetsidFreeChild 2s, NoProc 0s, NoTimeoutCommand 0s; cpu 8.4 s); 5 more green in the cache / FAILED (1 classes: test_macos_portable.Shards) (start tree + this task's tests) [ran] [tree 617d8d74c0bc] [world c30dcdb9a4] (2026-11-15T21:11:53Z)
- `python3 plugin/tests/run.py test_ci_shards test_macos_portable` → exit 0 · Ran 10 tests in 6.1s (4 jobs, 8 at a time; slowest: SetsidFreeChild 2s, NoTimeoutCommand 0s, HealOnMac 0s; cpu 4.4 s); 22 more green in the cache / OK [ran] [tree 617d8d74c0bc] [world c30dcdb9a4] (2026-11-15T21:11:53Z)
- (ac 1) `python3 plugin/tests/run.py test_ci_shards test_macos_portable` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T21:11:53Z [ran] [tree 617d8d74c0bc] [world c30dcdb9a4] (2026-11-15T21:11:57Z)
- (audit intent) `self: the workflow diff read; the train's gate passed with it merged` → macOS shard 2 of 5 used 1764 s of 1980 s, so macOS runs six shards [tree 617d8d74c0bc] (2026-11-15T21:11:57Z)
- (audit edge) `self: the workflow diff read; the train's gate passed with it merged` → my brief misread 2 of 5 as 2 of 2; the builder raised it and the criterion was reworded [tree 617d8d74c0bc] (2026-11-15T21:11:57Z)
- (audit adversary) `self: the workflow diff read; the train's gate passed with it merged` → no new permissions or secrets in the workflow [tree 617d8d74c0bc] (2026-11-15T21:11:57Z)
- (audit self) `self: the workflow diff read; the train's gate passed with it merged` → no findings [tree 617d8d74c0bc] (2026-11-15T21:11:57Z)
## Log
- 2026-11-15T18:00:27Z created
- 2026-11-15T18:54:18Z planned: it has criteria and steps
- 2026-11-15T18:54:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4737.builder.md
- 2026-11-15T18:54:36Z focused
- 2026-11-15T18:54:36Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-15T18:57:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-15T19:04:49Z criterion 1 text: the macOS matrix has three shards and its run line divides by three; the tests that read the shard counts from the workflow agree → the macOS matrix has six shards (it had five, not two as the brief said) and its run line divides by six; the tests that read the shard counts from the workflow agree
- 2026-11-15T19:04:49Z steer: the brief's premise was a misread of the job name by the main thread (shard 2 of 5, not 2 of 2); the builder's andon is accepted: six shards
- 2026-11-15T20:32:55Z merged worktree-agent-a48114093404b9f90 in merge train
- 2026-11-15T20:33:18Z land: close refused: T-4737 not finished, nothing ran:; no red→green proof: sampo task prove T-4737 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4737 --run "<test cmd>", both times), or say why there is none (sampo task set T-4737 --section "Regression test" --text "none: <why>"); its lane is kept @ 9e9283f8876f a0d476f04 ef896d7fa8cc
- 2026-11-15T21:04:45Z verified: the full suite is green on a7936e153, which contains 2c1fee27e
- 2026-11-15T21:12:05Z done
- 2026-11-16T08:37:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a48114093404b9f90
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4727 [FIX M, done, 1 steps] CI failed on this branch: run 43730067915 — lesson: a test that reads wall time on a shared runner is skipped there or asserts the property…
- T-4687 [FIX M, done, 1 steps] CI failed on this branch: run 43677104299 — lesson: a suite that grows needs a warning before its deadline, not a red after it
- T-4607 [FIX M, done, 1 steps] CI failed on this branch: run 43553703355 — lesson: A test class whose setUp runs subprocesses per test is a CI time bomb: build the fixtur…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: CI runs the macOS suite in sixths, since fifths put one shard at 89% of its deadline (T-4737).
TITLE: CI: macOS runs in sixths: fifths put shard 2 at 89% of its deadline (T-4737)
LESSON: Read the workflow at HEAD before trusting a brief's numbers: this brief's shard count was two when the file had five.
NUMBERS: macOS shard 2 of 5: 1764 s of 1980 s before → not yet measured after six shards (run 43740854425 base; the next CI run measures it)
DOCS: none: the change is in workflow comments and the test; no docs/map line changed.
## Measurements
macOS shards: 5 → 6; slowest shard 1764 s of 1980 s before, after not yet measured
## Lessons
- read the matrix tuple's fields from the workflow before naming a shard count in a brief
## Plan gaps
- failed first: step 1 failing shard-count tests, the workflow edit, both modules green, the setup-time figure or 'not mea…
## Files touched
- ANDON.md
- plugin/tests/test_macos_portable.py
- .github/workflows/test.yml
