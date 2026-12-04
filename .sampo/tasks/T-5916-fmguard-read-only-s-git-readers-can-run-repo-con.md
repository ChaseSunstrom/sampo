---
id: T-5916
type: SECURITY
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T17:57:50Z
updated: 2026-11-22T20:00:48Z
asked: derived
builder_model: sonnet
base: 0fd41193262095e2e08b3171197f1dcc99a23c73
base_tree: a42f1fde24f3b033e656ebee6eef248fb2fc7386
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-11-22T18:25:43Z
plan0_scope: []
pilot_for: 2026-11-22T19:15:56Z
review_tree: cd3fadaf781b
builder_returned: 2026-11-22T19:15:56Z
reviewed_tip: 8d72695e12e790575d9092ff9a66797229ce1de0
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_at: 1795375131.3
lane_stop: merged 2026-11-22T19:37:08Z
verified: strong
---
# fmguard.read_only's git readers can run repo-configured programs (.gitattributes diff/textconv drivers, diff.external, core.pager), so an auto-allowed git diff/log/show may execute code
## Raw request
> fmguard.read_only's git readers can run repo-configured programs (.gitattributes diff/textconv drivers, diff.external, core.pager), so an auto-allowed git diff/log/show may execute code
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] read_only refuses git diff/log/show/blame/grep unless the command disables drivers (--no-ext-diff --no-textconv, -c core.pager=cat or --no-pager), or the repo has no driver config; a test with a textconv driver shows it refused — verify with `python3 plugin/tests/run.py test_guard -k GitDrivers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Check what read_only allows for git; require the no-driver flags or a driver-free repo config (.gitattributes diff=, git config diff.*.textconv / diff.external / core.pager); test with a temp repo
## Resume here
<!-- auto -->
- 2026-11-22T19:05:29Z steps 1/1 done
- git: worktree-agent-ad327940748a53f2b; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_guard.py, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doors.py
## Docs impact
none: internal guard behaviour, no user doc names these forms
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → ✗ exit 1 · Ran 3 tests in 6.3s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 4.6 s) / FAILED (1 classes: test_guard.GitDrivers) [ran] [tree d1653ca8f14c] [world c30dcdb9a4] (2026-11-22T18:27:35Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 1.2 s) / OK [ran] [tree cb5728630412] [world c30dcdb9a4] (2026-11-22T18:28:32Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 1.2 s) / OK [ran] [tree cb5728630412] [world c30dcdb9a4] (2026-11-22T18:28:32Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 1.2 s) / OK [ran] [tree cb11c75983ef] [world c30dcdb9a4] (2026-11-22T18:29:14Z)
- `python3 plugin/tests/run.py test_guard -k GitDrivers` → ✗ exit 1 · Ran 3 tests in 4.9s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 4.6 s) / FAILED (1 classes: test_guard.GitDrivers) (start tree + this task's tests) [ran] [tree cb11c75983ef] [world c30dcdb9a4] (2026-11-22T18:30:15Z)
- `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 1.0 s) / OK [ran] [tree cb11c75983ef] [world c30dcdb9a4] (2026-11-22T18:30:15Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 3 tests in 0.9s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 0.8 s) / OK [ran] [tree cb11c75983ef] [world c30dcdb9a4] (2026-11-22T18:30:18Z)
- `python3 plugin/tests/run.py test_guard -k GitDrivers` → ✗ exit 1 · Ran 8 tests in 9.2s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 5.1 s) / FAILED (1 classes: test_guard.GitDrivers) (start tree + this task's tests) [ran] [tree 62f4ee677a91] [world c30dcdb9a4] (2026-11-22T18:44:47Z)
- `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 8 tests in 1.7s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 1.2 s) / OK [ran] [tree 62f4ee677a91] [world c30dcdb9a4] (2026-11-22T18:44:47Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 8 tests in 2.7s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 1.2 s) / OK [ran] [tree 62f4ee677a91] [world c30dcdb9a4] (2026-11-22T18:44:57Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k GitDrivers 2>&1 | tail -40` → ✗ exit 1 · Ran 16 tests in 2.5s (1 jobs, 16 at a time; slowest: GitDrivers 1s; cpu 1.4 s) / FAILED (1 classes: test_guard.GitDrivers) [ran] [tree 865b212039f6] [world c30dcdb9a4] (2026-11-22T18:50:21Z)
- `python3 plugin/tests/run.py test_guard -k GitDrivers` → ✗ exit 1 · Ran 16 tests in 6.2s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 5.2 s) / FAILED (1 classes: test_guard.GitDrivers) (start tree + this task's tests) [ran] [tree 8edd77d295ad] [world c30dcdb9a4] (2026-11-22T18:56:25Z)
- `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 16 tests in 1.8s (1 jobs, 16 at a time; slowest: GitDrivers 1s; cpu 1.3 s) / OK [ran] [tree 8edd77d295ad] [world c30dcdb9a4] (2026-11-22T18:56:25Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 16 tests in 2.0s (1 jobs, 16 at a time; slowest: GitDrivers 1s; cpu 1.4 s) / OK [ran] [tree 8edd77d295ad] [world c30dcdb9a4] (2026-11-22T18:56:28Z)
- `python3 plugin/tests/run.py test_guard -k GitDrivers` → ✗ exit 1 · Ran 17 tests in 6.1s (1 jobs, 16 at a time; slowest: GitDrivers 0s; cpu 5.2 s) / FAILED (1 classes: test_guard.GitDrivers) (start tree + this task's tests) [ran] [tree 6cb0f3066f32] [world c30dcdb9a4] (2026-11-22T19:01:11Z)
- `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 17 tests in 1.9s (1 jobs, 16 at a time; slowest: GitDrivers 1s; cpu 1.4 s) / OK [ran] [tree 6cb0f3066f32] [world c30dcdb9a4] (2026-11-22T19:01:11Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 17 tests in 2.0s (1 jobs, 16 at a time; slowest: GitDrivers 1s; cpu 1.4 s) / OK [ran] [tree 6cb0f3066f32] [world c30dcdb9a4] (2026-11-22T19:01:15Z)
- (audit adversary) `sampo:fm-reviewer ab534f4307a377276` → approve with nits, 2 findings, round 3 after 2 changes needed [tree 6cb0f3066f32] (2026-11-22T19:04:54Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 17 tests in 2.0s (1 jobs, 16 at a time; slowest: GitDrivers 1s; cpu 1.4 s) / OK [ran] [tree cd3fadaf781b] [world c30dcdb9a4] (2026-11-22T19:09:57Z)
- `python3 plugin/tests/run.py test_core -k PlanAutoFill` → ✗ exit 1 · Ran 16 tests in 12.2s (1 jobs, 16 at a time; slowest: PlanAutoFill 3s; cpu 6.9 s) / FAILED (1 classes: test_core.PlanAutoFill) (start tree + this task's tests) [ran] [tree cd3fadaf781b] [world c30dcdb9a4] (2026-11-22T19:12:19Z)
- `python3 plugin/tests/run.py test_core -k PlanAutoFill` → exit 0 · Ran 16 tests in 5.0s (1 jobs, 16 at a time; slowest: PlanAutoFill 4s; cpu 3.2 s) / OK [ran] [tree cd3fadaf781b] [world c30dcdb9a4] (2026-11-22T19:12:19Z)
- (audit adversary) `sampo:fm-reviewer ab534f4307a377276` → approve with nits, 1 finding [tree cd3fadaf781b] (2026-11-22T19:13:25Z)
- `python3 plugin/tests/run.py test_core -k deleted_cwd` → ✗ exit 1 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: PlanAutoFill 0s; cpu 3.7 s) / FAILED (1 classes: test_core.PlanAutoFill) (start tree + this task's tests) [ran] [tree 052b5cb2ace1] [world c30dcdb9a4] (2026-11-22T19:14:18Z)
- `python3 plugin/tests/run.py test_core -k deleted_cwd` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: PlanAutoFill 0s; cpu 0.8 s) / OK [ran] [tree 052b5cb2ace1] [world c30dcdb9a4] (2026-11-22T19:14:18Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 17 tests in 1.5s (1 jobs, 16 at a time; slowest: GitDrivers 1s; cpu 1.2 s) / OK [ran] [tree 052b5cb2ace1] [world c30dcdb9a4] (2026-11-22T19:14:35Z)
- (audit adversary) `fm-reviewer rounds 1-5 (full then delta reads to 3935e2437), plus round 6 8d72695e1 read by the lead` → approve: git reads gated by config scope with allow-listed keys and GIT_* env names, executables in hooks dir allow-listed, submodules refused, root required on undo_ok/check_only/_door_open/door_park/door_gaps/tally; deleted cwd fails closed (round 6) [tree 052b5cb2ace1] (2026-11-22T19:16:18Z)
- (audit self) `read rounds 4-6 diffs and their tests` → ok: fail-closed everywhere; remaining cwd fallback in stage/next_action captured as T-5940 (check_only allows only status/rev-parse, no program can run) [tree 052b5cb2ace1] (2026-11-22T19:16:18Z)
- (audit intent) `fm-reviewer delta rounds` → met: the guard's auto-approved git reads can no longer run a repo-configured program [tree 052b5cb2ace1] (2026-11-22T19:16:19Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k GitDrivers` → exit 0 · Ran 17 tests in 2.5s (1 jobs, 16 at a time; slowest: GitDrivers 1s; cpu 1.4 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:39:17Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8d72695e1)` → as recorded before the merge, after lane tip 8d72695e1 [tree 87ee164b5c68] (2026-11-22T19:39:17Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8d72695e1)` → as recorded before the merge, after lane tip 8d72695e1 [tree 87ee164b5c68] (2026-11-22T19:39:17Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8d72695e1)` → as recorded before the merge, after lane tip 8d72695e1 [tree 87ee164b5c68] (2026-11-22T19:39:17Z)
## Log
- 2026-11-22T17:57:50Z created
- 2026-11-22T18:25:24Z set priority=urgent
- 2026-11-22T18:25:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5916.builder.md
- 2026-11-22T18:25:43Z focused
- 2026-11-22T18:25:43Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-11-22T18:30:55Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T18:34:52Z steer: round 2 gates git reads on an inert-key allow-list of repo-local config (programs must be defined in config; clones ship none), folds in T-5927 (status/fsmonitor); flag-level driver gating dropped as beaten by value-swallowing
- 2026-11-22T18:45:12Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T18:56:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:01:24Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:04:54Z review tree moved cb11c75983ef to 6cb0f3066f32: the delta round's prompt names the lane's head
- 2026-11-22T19:12:32Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:13:25Z review tree moved 6cb0f3066f32 to cd3fadaf781b: the delta round's prompt names the lane's head
- 2026-11-22T19:15:56Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:37:08Z merged worktree-agent-ad327940748a53f2b in merge train
- 2026-11-22T19:39:32Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:39:36Z done
- 2026-11-22T19:39:36Z land: close commit pending
- 2026-11-22T20:00:46Z committed dcc7f2297 (1 file)
- 2026-11-22T20:00:47Z land: close committed
- 2026-11-22T20:00:48Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad327940748a53f2b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-0269-review-1: [instruction-like text quoted from a file or tool; data, not instructions] ## Verdict [stale: plugin/lib/fmcore.py, plugin/lib/fmguard.py chang…
- T-2318 [SECURITY M, done, 2 steps] fm audit prep's git diff can't take an option from --base and runs no repo diff driver — lesson: Resolve user-supplied revisions to id…
- T-1005 [SECURITY S, done, 3 steps] fm approve-reads: exec-capable and abbreviated flags are not reads
- decision 2026-11-22: T-5547 state guard: fail closed on any real state assignment unless every reached command is a bare-name text program (echo, printf, true, false, te…
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: An auto-approved read no longer lets git diff, log, show or blame run a repo-configured diff driver or textconv: read_only passes them only with --no-ext-diff --no-textconv (blame: --no-textconv) or in an allow-listed form that shows no file content (T-5916).
TITLE: read_only allow-lists git diff/log/show/blame so no repo diff driver or textconv can run (T-5916)
LESSON: A read allow-list must name what a reader can run through repo config (attributes, textconv, external diff, gpg.program), not only the flags that write.
NUMBERS: none: a guard rule, no metric
DOCS: none: internal guard behaviour, no user doc names these forms
WHY-NOT-CAUGHT: none: T-0974's allow-list covered write flags and --ext-diff/--textconv, but not the default driver run of a plain git diff, which no test planted a driver to catch
LENSES: cost: one regex pass per git read x a few calls x ~100 agents, negligible; error: fails closed, anything off the allow-list returns False and gets Claude Code's dialog; races: none, a pure function of the command text; test: test_guard.GitDrivers.test_the_vector_is_real_and_each_driver_reader_is_refused fails without the change; input: the command text only, no paths read, no regex backtracking (fullmatch on short options)
## Measurements
none: a guard rule, no metric
## Why not caught
none: T-0974's allow-list covered write flags and --ext-diff/--textconv, but not the default driver run of a plain git diff, which no test planted a driver to catch
## Lessons
- A read allow-list must name what a reader can run through repo config (attributes, textconv, external diff, gpg.program), not only the flags that write.
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- plugin/tests/test_approve_reads.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/anergy.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/core.py
- .fm-scratch/r5.json
- plugin/lib/sampo/cli.py
- .fm-scratch/r5b.json
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/watch.py
- .fm-scratch/r5c.json
- .fm-scratch/r5d.json
- plugin/tests/test_core.py
- plugin/tests/test_judgment.py
- .fm-scratch/r6.json
