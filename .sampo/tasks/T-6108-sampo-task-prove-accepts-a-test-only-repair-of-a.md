---
id: T-6108
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:02:05Z
updated: 2026-11-23T03:46:16Z
asked: verbatim
builder_model: haiku
base: 5e4478142650ee1dfa14585029d3f11ed0facdd4
base_tree: b2dcfc7c3a66970ed9094b1f5059e9acff322704
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-11-23T03:13:37Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FIX M closes (331) held on the first finish 91% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_returned: 2026-11-23T03:21:10Z
pilot_for: 2026-11-23T03:21:10Z
reviewed_tip: 9263b854d5a665790a55a4c05443dde6c859540b
ptier: normal
ptier_why: claimed M; 132 changed lines; no linked test for plugin/lib/sampo/cli.py
accepted_tip: 9263b854d5a665790a55a4c05443dde6c859540b
accepted_at: 1795404084.6
review_tree: 4c39cb87201f
pilot_tip: 9263b854d5a665790a55a4c05443dde6c859540b
pilot_ok: [intent:9263b854d5a665790a55a4c05443dde6c859540b, edge:9263b854d5a665790a55a4c05443dde6c859540b]
pilot_done_for: 2026-11-23T03:21:10Z
pilot_done_tip: 9263b854d5a665790a55a4c05443dde6c859540b
pilot_outcome: changes
lane_stop: merged 2026-11-23T03:34:56Z
verified: strong
---
# Sampo task prove accepts a test-only repair of a trunk red: red on the start tree's HEAD…
## Raw request
> FIX: sampo task prove accepts a test-only repair of a trunk red: red on the start tree's HEAD and green after counts, even when no non-test file changed (T-6088's builder could not prove one).
> CONTEXT: the user (2026-11-22 21:0x): "try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster".
> CONTEXT: failures seen this evening, each needing a lead turn: T-6090 parked on a lanes.py conflict twice, T-5707 and T-6061 parked (lanepilot.py, test_child_launch.py, lanes.py); T-6048 and T-6062 each grew a docs/map line past 2000 chars (test_docs.MapShards red at land); sampo lane recover refused T-6090 "builder's process is alive" after its agent had returned; sampo lane brief refused T-6089 "waits on T-6044: still building" after T-6044's merge 0ec3dc293 was in foreman/build; four builders lost a turn when the harness refused their .fm-scratch/report.md write ("Subagents should return findings as text"); T-6088's local run spent its output budget thinking 3 times and hit the deadline before step 1; sampo task prove refuses a test-only repair of a trunk red.
> DONE-WHEN: a baseline-red task with a test-only diff proves :: python3 plugin/tests/run.py test_prove -k TestOnlyBaseline
## Interpretation
Reading 1 (chosen): the start-tree run copies the repaired test over the broken one. In cli.task_prove (cli.py 3797) the red run gets this task's test files copied over (the loop at 3831-3840, with kept for files the start tree already has). For a test-only repair the trunk's red is therefore replaced by the repaired test, the red run passes, and the verdict reads 'not proved: it passes without the change too' (3882-3885). That is the T-6088 failure: a trunk red fixed only in its test. The fix: for a test-only diff (the code list at 3825 is empty), a test file that exists at the start tree keeps its start version in the red run, so the trunk's red shows; the green run uses the repaired test on the current tree; the verdict is 'proved: a test-only repair of a trunk red', and the evidence carries baseline true so it is never read as proof of a code fix. Reading 2: refuse every test-only diff: ruled out, because the DONE-WHEN requires a baseline-red task with a test-only diff to prove, and T-6088's builder needed exactly that.
## Assumptions (confidence)
## Acceptance criteria
- [x] a baseline-red task with a test-only diff proves — verify with `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline`
- [x] FIX: sampo task prove accepts a test-only repair of a trunk red: red on the start tree's HEAD and green after proves a baseline-red task whose diff touches only tests — verify with `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline`
## Non-goals
## Approach (options → choice → why)
1) Reuse task_prove's start-tree copy loop and kept list (cli.py 3831-3840) and its import-error check (3870-3873): for a test-only diff, a test the start tree already has keeps its start version, so the trunk red shows; the verdict and the evidence record baseline true. fails if: a repair that deletes or weakens the failing assertion goes red-to-green trivially. The adversary check: the baseline failure must name the same test the repair touches (c.failing_tests on the red output). 2) A separate evidence kind for baseline repairs read by the close gate. fails if: sampo task finish only accepts ran=True evidence with a code change, so the gate must learn the kind. 3) Refuse test-only diffs with a hint. fails if: the T-6088 builder is blocked, the failure this task names. Choice 1 (70%). Security: adversary review (prove is the gate that decides a fix is real: a weakened test must not prove). Never let a stubbed Popen's pid reach os.kill/os.killpg; never write real home paths, user names or hosts into tests or commits. 4) Do less: close test-only trunk fixes by hand. fails if: that is the lead turn this removes.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: TestOnlyBaseline red on trunk (a stub git repo: a base commit with a red test, then a test-only commit that repairs it, so sampo task prove proves with the baseline verdict and evidence; a test-only diff to a test that is green at base is not proved; a test-only diff whose baseline red is an import error is not proved)
2. [x] implementation in cli.task_prove (3797): the start version of a repaired test kept in the red run for a test-only diff, plus the baseline verdict and evidence flag; no docs/map line
## Resume here
## Docs impact
none: the verdict text and the baseline mark on the evidence say it; no docs/map line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → ✗ exit 1 · Ran 6 tests in 7.7s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 2s; cpu 6.3 s) / FAILED (1 classes: test_prove.TestOnlyBaseline) [ran] [tree c807dfc743b3] [world c30dcdb9a4] (2026-11-23T03:15:33Z)
- (step 1) `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → ✗ exit 1 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 2s; cpu 2.5 s) / FAILED (1 classes: test_prove.TestOnlyBaseline) [ran] [tree eb3e56e14744] [world c30dcdb9a4] (2026-11-23T03:15:44Z)
- (step 2) `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 6 tests in 3.5s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 2s; cpu 2.6 s) / OK [ran] [tree b401b0ad8f64] [world c30dcdb9a4] (2026-11-23T03:16:19Z)
- (step 2) `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 2s; cpu 2.5 s) / OK [ran] [tree fab2d5d5c752] [world c30dcdb9a4] (2026-11-23T03:17:03Z)
- (step 2) `python3 plugin/tests/run.py test_prove_lane test_prove_steer test_finish_proved test_prove -k TaskProve` → ✗ exit 1 · run.py: no test matches test_prove_lane, test_prove_steer, test_finish_proved with -k TaskProve [ran] [tree fab2d5d5c752] [world c30dcdb9a4] (2026-11-23T03:17:08Z)
- (step 2) `python3 plugin/tests/run.py test_prove_lane test_prove_steer test_finish_proved` → exit 0 · Ran 11 tests in 13.0s (4 jobs, 16 at a time; slowest: ProveLane 1s, FinishAfterARedGate 1s, ProveSteer 1s; cpu 13.7 s) / OK [ran] [tree fab2d5d5c752] [world c30dcdb9a4] (2026-11-23T03:17:24Z)
- (step 2) `python3 plugin/tests/run.py test_prove -k TaskProve` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: TaskProveRunner 0s; cpu 1.3 s) / OK [ran] [tree fab2d5d5c752] [world c30dcdb9a4] (2026-11-23T03:17:28Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 129 tests in 66.8s (32 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, DocsProof 4s, DocsImpactResolve 3s; cpu 39.5 s; waited 45 s of 67 s wall for a slot (68%), 538 s summed over jobs; left free slots to others: a priority run 2 s of 67 s wall); 13 more green in the cache / OK [ran] [tree fab2d5d5c752] [world c30dcdb9a4] (2026-11-23T03:18:39Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree fab2d5d5c752] [world c30dcdb9a4] (2026-11-23T03:18:42Z)
- `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → ✗ exit 1 · run.py: no test matches test_prove with -k TestOnlyBaseline (start tree: baseline, a test-only repair of a trunk red) [ran] [tree fab2d5d5c752] [world c30dcdb9a4] (2026-11-23T03:19:11Z)
- `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 7 tests in 3.6s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 2s; cpu 2.9 s) / OK [ran] [tree fab2d5d5c752] [world c30dcdb9a4] (2026-11-23T03:19:11Z)
- (step 2) `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 7 tests in 2.5s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 2s; cpu 2.1 s) / OK [ran] [tree a657067811c6] [world c30dcdb9a4] (2026-11-23T03:19:32Z)
- (step 2) `python3 plugin/tests/run.py test_prove_lane test_prove_steer test_finish_proved` → exit 0 · Ran 7 tests in 11.6s (3 jobs, 16 at a time; slowest: ProveLane 1s, FinishAfterARedGate 1s, ProveSteer 1s; cpu 12.2 s); 4 more green in the cache / OK [ran] [tree a657067811c6] [world c30dcdb9a4] (2026-11-23T03:19:45Z)
- (step 2) `python3 plugin/tests/run.py test_prove -k TaskProve` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: TaskProveRunner 0s; cpu 1.0 s) / OK [ran] [tree a657067811c6] [world c30dcdb9a4] (2026-11-23T03:19:50Z)
- `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → ✗ exit 1 · Ran 1 tests in 6.7s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 2s; cpu 6.1 s) / FAILED (1 classes: test_prove.TestOnlyBaseline) (start tree + this task's tests) [ran] [tree a657067811c6] [world c30dcdb9a4] (2026-11-23T03:20:08Z)
- `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 7 tests in 3.2s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 2s; cpu 2.7 s) / OK [ran] [tree a657067811c6] [world c30dcdb9a4] (2026-11-23T03:20:08Z)
- (step 2) `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 7 tests in 4.8s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 3s; cpu 3.0 s) / OK [ran] [tree 4c39cb87201f] [world c30dcdb9a4] (2026-11-23T03:20:29Z)
- `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → ✗ exit 1 · Ran 1 tests in 7.8s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 2s; cpu 6.9 s) / FAILED (1 classes: test_prove.TestOnlyBaseline) (start tree + this task's tests) [ran] [tree 4c39cb87201f] [world c30dcdb9a4] (2026-11-23T03:20:47Z)
- `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 7 tests in 3.5s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 2s; cpu 2.8 s) / OK [ran] [tree 4c39cb87201f] [world c30dcdb9a4] (2026-11-23T03:20:47Z)
- (audit adversary) `230847d63+48e131900+9263b854d: a test-only repair proves only when the start tree keeps its own failing test and the repaired one passes there; non-test code in the diff disqualifies the test-only path; unparsable test files fail closed; evidence marked baseline. Residual: a repair that trivialises the failing assertion still proves (it shows the test was broken, not that code works)` → ok with the residual filed (assertion-weakening check) [tree 4c39cb87201f] (2026-11-23T03:21:23Z)
- (audit intent) `sampo task prove accepts a test-only repair of a trunk red; TestOnlyBaseline 7 ok, proved red->green; test_prove_lane, test_prove_steer, test_finish_proved, test_prove -k TaskProve ok` → ok [tree 4c39cb87201f] (2026-11-23T03:21:23Z)
- (audit edge) `the close of a test-only lane was not exercised; the start-tree run prints Ran 1 tests for a 7-test class (unexplained)` → ok; watched [tree 4c39cb87201f] (2026-11-23T03:21:23Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4c39cb87201f] (2026-11-23T03:21:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4c39cb87201f] (2026-11-23T03:21:58Z)
- (ac 1) `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 7 tests in 7.3s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 6s; cpu 2.7 s) / OK [ran] [tree 5c317a44a446] [world c30dcdb9a4] (2026-11-23T03:36:07Z)
- (ac 2) `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 7 tests in 7.3s (1 jobs, 16 at a time; slowest: TestOnlyBaseline 6s; cpu 2.7 s) / OK [ran] [tree 5c317a44a446] [world c30dcdb9a4] (2026-11-23T03:36:07Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9263b854d)` → as recorded before the merge, after lane tip 9263b854d [tree 5c317a44a446] (2026-11-23T03:36:07Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9263b854d)` → as recorded before the merge, after lane tip 9263b854d [tree 5c317a44a446] (2026-11-23T03:36:07Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9263b854d)` → as recorded before the merge, after lane tip 9263b854d [tree 5c317a44a446] (2026-11-23T03:36:07Z)
## Log
- 2026-11-23T03:02:05Z created
- 2026-11-23T03:12:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6108.builder.md
- 2026-11-23T03:13:37Z focused
- 2026-11-23T03:13:37Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-11-23T03:18:12Z also: a task whose rule already holds on trunk (T-6106: a pin-only test) can't pass prove either ('passes without the change too'); a pin close path (the new test fails when the rule is broken, shown by mutating the guarded file in a scratch tree) would let those close without a hand step
- 2026-11-23T03:21:11Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T03:34:56Z merged worktree-agent-a1b59c7682a4b071b in merge train
- 2026-11-23T03:36:15Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:36:31Z done
- 2026-11-23T03:36:31Z land: close commit pending
- 2026-11-23T03:46:15Z committed 4ae1d5774 (1 file)
- 2026-11-23T03:46:16Z land: close committed
- 2026-11-23T03:46:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1b59c7682a4b071b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6103 [FIX M, planned, 2 steps] A builder returns a lane that would pass the land's repo-shape gate: its finish check…
- T-6107 [FIX M, active, 2 steps] A local builder run whose model spends its whole output budget thinking (no text) twice…
- T-6105 [FIX M, planned, 2 steps] A dependency whose merge is already in the integration branch counts as met at brief…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
## Close fields
CHANGELOG: sampo task prove proves a test-only repair of a trunk red: the start tree keeps its failing test and the repaired one must pass there (T-6108)
TITLE: task prove proves a test-only repair of a trunk red (T-6108)
LESSON: a prove's start-tree run must keep the start tree's own version of every test the diff did not change in code: a repaired copy over the broken test turns the red run green.
NUMBERS: none: a verdict change on one command, no timing measured
DOCS: none: the verdict text and the baseline mark on the evidence say it; no docs/map line
WHY-NOT-CAUGHT: the prove tests covered kept tests and red-to-green code fixes only; no test had a test-only diff whose start-tree test was red.
LENSES: cost: one extra name-only git diff per prove, two file reads per baseline prove, negligible x ~100 agents; error: unparsable or unreadable test files fail closed (not proved); races: none, the start tree is a private temp worktree; test: test_a_baseline_red_with_a_test_only_repair_proves (without the change the copy-over path reports "passes without the change too"); input: test text and red output are parsed with ast and regexes, never executed.
## Measurements
none: a verdict change on one command, no timing measured
## Why not caught
the prove tests covered kept tests and red-to-green code fixes only; no test had a test-only diff whose start-tree test was red.
## Lessons
- a prove's start-tree run must keep the start tree's own version of every test the diff did not change in code: a repaired copy over the broken test turns the red run green.
## Plan gaps
- failed first: step 1 test-first: TestOnlyBaseline red on trunk (a stub git repo: a base commit with a red test, then a t…
## Files touched
- plugin/tests/test_prove.py
- plugin/lib/sampo/cli.py
