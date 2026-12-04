---
id: T-5527
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T02:56:06Z
updated: 2026-11-22T08:07:32Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-22T03:07:40Z
plan0_scope: []
builder_returned: 2026-11-22T03:13:32Z
reviewed_tip: 7dc005e2742ba8aafa17503ca9f1c122eb616e09
accepted_at: 1795317244.6
lane_stop: merged 2026-11-22T08:00:14Z
verified: strong
---
# Sampo lane land runs at nice 0 (pid 2243961 on 2026-11-21), so each close's criteria…
## Raw request
> FIX: sampo lane land runs at nice 0 (pid 2243961 on 2026-11-21), so each close's criteria re-run (sampo task finish: verify 65 s, test_guard/test_docs/test_run at nice 0) competes with builders and the load gate counts it as foreground work, refusing new lanes (load 30 of 24 allowed). A land, its closes and every child run niced (os.nice 10 at the start of lane land and lane train, as the behind verify already does), and the load gate's nice-0 count no longer includes them
## Interpretation
1. The user wants the machine's foreground CPU for builders and sessions, not for background landing: sampo lane land and lane train (lanes.py:761-765 dispatch to train.cmd / train.cmd_land) run at the caller's niceness, 0, so each close's sampo task finish (criteria re-run, ~65 s, test_guard/test_docs/test_run) runs at nice 0 and the lane gates (core.py:1524-1557 count only nice-0 load) refuse new lanes while a land closes (2026-11-21 20:52: 30.5 of 24 allowed, refused T-5517/T-5519 until the land was reniced by hand). Done when lane land and lane train lower their own niceness to 10 (never raise it) before any merge or close, so every child inherits it.
2. A wider reading, nice every sampo verb: rejected, a verb the user waits on (focus, next, an evidence run in the foreground) must stay at full speed.
## Assumptions (confidence)
## Acceptance criteria
- [x] lane land and lane train lower their niceness to 10 before merging, never raise it — verify with `python3 plugin/tests/run.py test_land_nice`
## Non-goals
## Approach (options → choice → why)
1) At the train/land dispatch (lanes.py:761), before train.cmd or cmd_land: lower the process niceness to LAND_NICE (10) when it is below that, via os.nice(LAND_NICE - os.nice(0)); a small helper c.lower_nice(n) used there, with FOREMAN_LAND_NICE as the operator's knob (added to run.py OPERATOR_SWITCHES). Fails if a test runs lane land in-process (then the test process gets niced; the helper is a no-op under the test runner's env flag, or the test asserts via a stub).
2) use what exists: c.run_command(niced=True) already nices single runs (lanes.py:3952, train.py:4066); pass niced=True to each finish/check call the train makes. Fails: dozens of call sites, and a missed one runs at nice 0 again.
3) do less: only the detached --bg path nices (cli.py:11423), since that is how the lead lands. Fails: a foreground lane land by a script stays at 0.
Choice 1 (85%): one call at the one entry both verbs share; children inherit it.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test_land_nice: stub train.cmd_land and train.cmd, call the dispatch, assert the niceness seen inside is >= 10 and a process already at 15 stays at 15; see it fail
2. [x] c.lower_nice and the call at the dispatch; FOREMAN_LAND_NICE in OPERATOR_SWITCHES
3. [x] run the criterion and test_lane_train narrowly
## Resume here
## Docs impact
none: an internal priority change, with FOREMAN_LAND_NICE documented in its own docstring
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_land_nice 2>&1 | tail -20` → ✗ exit 1 (never ran: the test module test_land_nice couldn't import) · Ran 1 tests in 10.6s (1 jobs, 16 at a time; slowest: LandNice 0s; cpu 5.4 s) / FAILED (1 classes: test_land_nice.LandNice) [ran] [tree fac46b6a0ced] [world c30dcdb9a4] (2026-11-22T03:08:32Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_land_nice 2>&1 | tail -30` → ✗ exit 1 · Ran 5 tests in 7.3s (1 jobs, 16 at a time; slowest: LandNice 1s; cpu 3.7 s) / FAILED (1 classes: test_land_nice.LandNice) [ran] [tree 9a5b5fa70124] [world c30dcdb9a4] (2026-11-22T03:08:43Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_land_nice 2>&1 | tail -12` → ✗ exit 1 · Ran 5 tests in 7.1s (1 jobs, 16 at a time; slowest: LandNice 1s; cpu 3.8 s) / FAILED (1 classes: test_land_nice.LandNice) [ran] [tree 45afa27828be] [world c30dcdb9a4] (2026-11-22T03:09:09Z)
- (step 2) `python3 plugin/tests/run.py test_land_nice` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 3.3 s); 5 more green in the cache / OK [ran] [tree cef3f69fe6c9] [world c30dcdb9a4] (2026-11-22T03:10:08Z)
- `python3 plugin/tests/run.py test_land_nice` → ✗ exit 1 · Ran 5 tests in 10.3s (1 jobs, 16 at a time; slowest: LandNice 0s; cpu 7.6 s) / FAILED (1 classes: test_land_nice.LandNice) (start tree + this task's tests) [ran] [tree cef3f69fe6c9] [world c30dcdb9a4] (2026-11-22T03:10:27Z)
- `python3 plugin/tests/run.py test_land_nice` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 16 at a time; slowest: ; cpu 3.3 s); 5 more green in the cache / OK [ran] [tree cef3f69fe6c9] [world c30dcdb9a4] (2026-11-22T03:10:27Z)
- (step 3) `python3 plugin/tests/run.py test_land_nice test_nice_runs` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 16 at a time; slowest: ; cpu 3.3 s); 12 more green in the cache / OK [ran] [tree cef3f69fe6c9] [world c30dcdb9a4] (2026-11-22T03:13:14Z)
- (ac 1) `python3 plugin/tests/run.py test_land_nice` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 16 at a time; slowest: ; cpu 3.3 s); 5 more green in the cache / OK [ran] [tree cef3f69fe6c9] [world c30dcdb9a4] (2026-11-22T03:13:22Z)
- (audit adversary) `lead read the full diff foreman/build...7dc005e27` → approve: never raises priority; the env level is clamped 0-19 and non-digits are ignored; only the land/train dispatch calls it [tree cef3f69fe6c9] (2026-11-22T03:14:03Z)
- (audit edge) `lead read the full diff foreman/build...7dc005e27` → approve: a process already at 15 stays; getpriority errors return None and change nothing; the tests fork so the runner isn't niced [tree cef3f69fe6c9] (2026-11-22T03:14:03Z)
- (ac 1) `python3 plugin/tests/run.py test_land_nice` → exit 0 · Ran 5 tests in 9.7s (1 jobs, 16 at a time; slowest: LandNice 1s; cpu 7.7 s) / OK [ran] [tree 5b3c98794e5d] [world c30dcdb9a4] (2026-11-22T08:06:59Z)
- (step 1) `python3 plugin/tests/run.py test_land_nice` → exit 0 · Ran 5 tests in 9.7s (1 jobs, 16 at a time; slowest: LandNice 1s; cpu 7.7 s) / OK [ran] [tree 5b3c98794e5d] [world c30dcdb9a4] (2026-11-22T08:06:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7dc005e27)` → as recorded before the merge, after lane tip 7dc005e27 [tree 5b3c98794e5d] (2026-11-22T08:06:59Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7dc005e27)` → as recorded before the merge, after lane tip 7dc005e27 [tree 5b3c98794e5d] (2026-11-22T08:06:59Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7dc005e27)` → as recorded before the merge, after lane tip 7dc005e27 [tree 5b3c98794e5d] (2026-11-22T08:06:59Z)
## Log
- 2026-11-22T02:56:06Z created
- 2026-11-22T02:57:16Z set tier=S
- 2026-11-22T02:57:21Z planned: it has criteria and steps
- 2026-11-22T02:57:22Z plan: files it changes: plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/run.py, plugin/tests/test_land_nice.py
- 2026-11-22T03:07:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5527.builder.md
- 2026-11-22T03:07:40Z focused
- 2026-11-22T03:07:40Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-22T03:13:33Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T08:00:14Z merged worktree-agent-a5671089178a6c047 in merge train
- 2026-11-22T08:07:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:07:19Z done
- 2026-11-22T08:07:19Z land: close commit pending
- 2026-11-22T08:07:30Z committed 425a68b6e (1 file)
- 2026-11-22T08:07:31Z land: close committed
- 2026-11-22T08:07:32Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5671089178a6c047
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4197 [PERFORMANCE S, done, 1 steps] PERF: sampo check run from a lane or builder worktree runs at nice 0 (headless chromium… — lesson: One shared launcher helper beats…
- T-4175 [FIX M, done, 6 steps] FIX: the lane load gate starves lanes on Sampo's own load: niced gate runs count as strain and lanes whose builder stop… — lesson: A gate o…
- T-3243 [FIX M, done, 2 steps] Builder lanes starved for hours: the lane gate (1-min load over 1.5 per CPU) stayed shut… — lesson: a gate on shared load must reserve a mi…
- decision 2026-11-17: T-4581 stays open: the ship pushed through 49c11e7a6 (T-4822), and four commits that landed while it ran (T-4823, T-4543, T-4827) wait for the next …
## Close fields
CHANGELOG: Sampo lane land and lane train lower their own niceness to 10 at the start (FOREMAN_LAND_NICE sets another level), so each close's criteria re-run no longer competes with builders or counts as foreground load in the lane gate (T-5527).
TITLE: Lane land and lane train run niced (T-5527)
LESSON: Lower a long background verb's own niceness once at its entry, never raising it, so every child inherits it, rather than niceing each child call site.
NUMBERS: none: a priority change, not measured
DOCS: none: an internal priority change, with FOREMAN_LAND_NICE documented in its own docstring
WHY-NOT-CAUGHT: none: the lane gate counted only nice-0 load by design (T-4175), and no test checked that a land's own process was niced.
## Measurements
none: a priority change, not measured
## Why not caught
none: the lane gate counted only nice-0 load by design (T-4175), and no test checked that a land's own process was niced.
## Lessons
- Lower a long background verb's own niceness once at its entry, never raising it, so every child inherits it, rather than niceing each child call site.
## Files touched
- plugin/tests/test_land_nice.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/tests/run.py
