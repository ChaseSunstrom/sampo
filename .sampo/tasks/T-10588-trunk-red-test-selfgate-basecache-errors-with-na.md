---
id: T-10588
type: FIX
tier: S
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-12-03T22:27:14Z
updated: 2026-12-04T00:31:40Z
asked: derived
builder: 2026-12-03T22:27:35Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_46527c38-393-1
lane_branch: worktree-wf_46527c38-393-1
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 15
predict_attempts: 1
plan0_at: 2026-12-03T22:27:51Z
plan0_scope: []
lane_started: 2026-12-03T22:28:09Z
reviewed_tip: 9fa88c70a56a5c1fdaf959d445034ff27eff7e41
ptier: trivial
ptier_why: tests only
accepted_tip: 9fa88c70a56a5c1fdaf959d445034ff27eff7e41
accepted_at: 1796339093.2
lane_stop: merged 2026-12-04T00:31:30Z
---
# Trunk red: test_selfgate.BaseCache errors with NameError: test_verdicts_and_closure_from_another_machine_or_home_are_not_reused uses g without importing selfgate (T-9867 review fix)
## Raw request
> Trunk red: test_selfgate.BaseCache errors with NameError: test_verdicts_and_closure_from_another_machine_or_home_are_not_reused uses g without importing selfgate (T-9867 review fix)
## Interpretation
Reading 1 (chosen): test_selfgate.BaseCache.test_verdicts_and_closure_from_another_machine_or_home_are_not_reused (added by T-9867's review fix, 4b57bf9b50) patches g._host_tag but never imports selfgate as g, so it errors with NameError on trunk edfdf46c83; every train blames each of its lanes for it (the 9-lane pipeline-fix train landed nothing at 16:20 because of it). Add the import the other tests in the class use. Reading 2 (ruled out): change the test's intent; it pins a real T-9867 rule (another host's cached verdicts are not reused).
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_selfgate.BaseCache is green on trunk — verify with `python3 plugin/tests/run.py test_selfgate -k BaseCache`
## Non-goals
## Approach (options → choice → why)
Option 1: add from sampo import selfgate as g inside the test, as its siblings do. likely outcome: green. Option 2: use-what-exists: a module-level import shared by the class. likely outcome: also green, a larger diff. Option 3: do-less: skip the test. fails if: the T-9867 rule loses its pin. Choice 1 (95%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add the missing from sampo import selfgate as g in that test (as the other tests in the class do)  <- CURRENT
2. [ ] Run test_selfgate -k BaseCache and test_selfgate whole, plus test_docs test_left_out test_fast_equiv
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_selfgate -k BaseCache` → ✗ exit 1 · Ran 12 tests in 25.8s (1 jobs, 16 at a time; slowest: BaseCache 0s; cpu 6.3 s; waited 13 s of 26 s wall for a slot (52%), 13 s summed over jobs) / FAILED (1 classes: test_selfgate.BaseCache) [ran] [tree e7c9c1531afd] [world c30dcdb9a4] (2026-12-03T22:28:39Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_selfgate -k BaseCache` → ✗ exit 1 · Ran 12 tests in 3.4s (1 jobs, 16 at a time; slowest: BaseCache 0s; cpu 1.4 s) / FAILED (1 classes: test_selfgate.BaseCache) [ran] [tree 9cacb88859f7] [world c30dcdb9a4] (2026-12-03T22:29:26Z)
- `python3 plugin/tests/run.py test_selfgate -k BaseCache` → ✗ exit 1 · Ran 12 tests in 8.5s (1 jobs, 16 at a time; slowest: BaseCache 0s; cpu 6.9 s) / FAILED (1 classes: test_selfgate.BaseCache) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 299d23e5e00a] [world c30dcdb9a4] (2026-12-03T23:04:38Z)
- `python3 plugin/tests/run.py test_selfgate -k BaseCache` → exit 0 · Ran 12 tests in 2.4s (1 jobs, 16 at a time; slowest: BaseCache 0s; cpu 1.4 s) / OK [ran] [tree 299d23e5e00a] [world c30dcdb9a4] (2026-12-03T23:04:38Z)
- (audit intent) `builder self-review at tip 9fa88c70a5; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_selfgate whole OK (27 run, 58 cached), -k BaseCache OK 12 tests; the test now imports selfgate as g and pins that another host's verdicts are replayed while the bench stays reused; red-green proved [tree 299d23e5e00a] (2026-12-03T23:04:44Z)
- (audit adversary) `builder self-review at tip 9fa88c70a5; lead check: diff is a test-only change in plugin/tests/test_selfgate.py, no guard/hook code touched` → test_docs test_left_out test_fast_equiv OK 199 tests; adversary: read the 3-line test diff, no guard, secret or injection surface; no secfindings for T-10588 [tree 299d23e5e00a] (2026-12-03T23:04:45Z)
- (audit edge) `builder self-review at tip 9fa88c70a5; lead check: mock is imported at module level so dropping the local import is safe` → edge: the patched _host_tag still exercises the cross-host path; replay result asserted as (0, [[ls],[pwd]]) and BaseCache green [tree 299d23e5e00a] (2026-12-03T23:04:45Z)
## Log
- 2026-12-03T22:27:14Z created
- 2026-12-03T22:27:26Z set priority=urgent
- 2026-12-03T22:27:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10588.builder.md
- 2026-12-03T22:27:51Z focused
- 2026-12-03T22:27:51Z predicted from its closes: 15 min, 1 attempt(s)
- 2026-12-03T22:28:04Z focused
- 2026-12-04T00:31:30Z merged worktree-wf_46527c38-393-1 in merge train
- 2026-12-04T00:31:40Z land: close refused: T-10588 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10588, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ d05bc7c654eb 9fa88c70a5 1f72843d51c8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6708 [FEATURE M, done, 5 steps] Batch: Catch it earlier: nothing watched the b…; Catch it earlier: no land test closed a…; Catch it earlier (T-3133): t… — lesson: A ca…
- T-6761 [FEATURE M, done, 4 steps] Batch: run.py` and `lanes.py` carry two copies…; - `~/.claude/foreman/plugin/t…; plugin/tests/run.py:2717-276… — lesson: A te…
- T-10583 [FIX S, active, 3 steps] Trunk red blocking the pipeline-fix train: test_code.TaskRun (fm code ignores a task's confirm allow in the test's moved state since T-5…
- decision 2026-11-27: Merge conflict: trunk T-6869 code-change design wins in core
- similar past tasks were M: consider --tier M
- similar finished tasks took 4–5 steps
