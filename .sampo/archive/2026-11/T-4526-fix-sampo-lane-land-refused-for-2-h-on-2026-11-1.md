---
id: T-4526
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T22:34:13Z
updated: 2026-11-14T01:02:49Z
builder_model: haiku
base: dce73a46e89fd50405dac29c46bc29cf93ba0727
base_tree: 5a3d36af89d62498e41b7ea8958518caec456953
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-12T23:24:32Z
plan0_scope: []
builder_returned: 2026-11-12T23:45:41Z
group: lane land refusals and waits
lane_stop: merged 2026-11-13T03:13:58Z
lane_verified: 108dca46816535112ecc193888247ac3954852f4
verified: strong
---
# FIX: sampo lane land refused for 2 h on 2026-11-12 ('T-4386 is active in the main…
## Raw request
> FIX: sampo lane land refused for 2 h on 2026-11-12 ('T-4386 is active in the main checkout') while 15 accepted lanes waited, and nothing said so: the land loop's refusals went unread and sampo next kept saying 'run sampo lane land'. When a land is refused for an active task in the main checkout, sampo next and the Stop hook name that as the one thing holding every lane (finish it or set it planned), and the land log records the refusal
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a land refused because a task is active in the main checkout writes that refusal to the land log, and sampo next names it as what holds every waiting lane, with the task id and the two ways out (finish it, or set it planned) — verify with `python3 plugin/tests/run.py test_land_refused_active`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_land_refused_active.py: with a task active in the main checkout and an accepted lane waiting, the land's refusal appends one line to land.log, and next_for's merge rider says the active task holds the land instead of 'run sampo lane land'; then the two changes where the land refuses and where sampo next builds the rider
## Resume here
## Docs impact
none: a log line and a next-action string
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active` → ✗ exit 1 · Ran 2 tests in 7.8s (1 jobs, 8 at a time; slowest: RefusedWhileActive 1s; cpu 4.2 s) / FAILED (1 classes: test_land_refused_active.RefusedWhileActive) [ran] [tree 7a24b99d8c4a] [world c30dcdb9a4] (2026-11-12T23:25:48Z)
- (step 1) `python3 plugin/tests/run.py test_land_refused_active` → ✗ exit 1 · Ran 2 tests in 5.4s (1 jobs, 8 at a time; slowest: RefusedWhileActive 2s; cpu 2.2 s) / FAILED (1 classes: test_land_refused_active.RefusedWhileActive) [ran] [tree 7a24b99d8c4a] [world c30dcdb9a4] (2026-11-12T23:25:56Z)
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active` → exit 0 · Ran 2 tests in 8.2s (1 jobs, 8 at a time; slowest: RefusedWhileActive 2s; cpu 4.6 s) / OK [ran] [tree e1f603d14826] [world c30dcdb9a4] (2026-11-12T23:26:34Z)
- (step 1) `python3 plugin/tests/run.py test_land_refused_active` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 2 more green in the cache / OK [ran] [tree e1f603d14826] [world c30dcdb9a4] (2026-11-12T23:26:41Z)
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active` → exit 0 · Ran 4 tests in 10.5s (1 jobs, 8 at a time; slowest: RefusedWhileActive 3s; cpu 4.8 s) / OK [ran] [tree ca8e9ace92e1] [world c30dcdb9a4] (2026-11-12T23:30:23Z)
- (step 1) `python3 plugin/tests/run.py test_land_refused_active` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 4 more green in the cache / OK [ran] [tree ca8e9ace92e1] [world c30dcdb9a4] (2026-11-12T23:30:45Z)
- (audit intent) `read the train.py and core.py diff against the 2.5 h silent stall` → the land appends one stamped refused line to land.log before raising, and next_for's merge rider names the active task and both ways out instead of 'run sampo lane land' [tree ca8e9ace92e1] (2026-11-12T23:31:04Z)
- (audit edge) `read the detached-land path and a land already running` → a detached land's refusal is not logged twice (stderr already stamped); a running land keeps precedence in the rider; setting the task planned restores the normal hint [tree ca8e9ace92e1] (2026-11-12T23:31:05Z)
- (audit adversary) `asked whether the log can grow without bound or the rider mislead` → one line per refused land call, and the land loop calls it at most every ten minutes; the rider only appears with lanes waiting and a task active [tree ca8e9ace92e1] (2026-11-12T23:31:05Z)
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 4 more green in the cache / OK [ran] [tree fa887798c394] [world c30dcdb9a4] (2026-11-14T01:02:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 39970ee08)` → as recorded before the merge, after lane tip 39970ee08 [tree fa887798c394] (2026-11-14T01:02:30Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 39970ee08)` → as recorded before the merge, after lane tip 39970ee08 [tree fa887798c394] (2026-11-14T01:02:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 39970ee08)` → as recorded before the merge, after lane tip 39970ee08 [tree fa887798c394] (2026-11-14T01:02:30Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 39970ee08)` → as recorded before the merge, after lane tip 39970ee08 [tree fa887798c394] (2026-11-14T01:02:30Z)
## Log
- 2026-11-12T22:34:13Z created
- 2026-11-12T22:58:59Z planned: it has criteria and steps
- 2026-11-12T22:58:59Z set status=planned
- 2026-11-12T23:24:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4526.builder.md
- 2026-11-12T23:24:32Z focused
- 2026-11-12T23:24:32Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-12T23:31:06Z check started on 39970ee08 (pid 2747257, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4526.log)
- 2026-11-12T23:31:06Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-13T03:13:58Z merged worktree-agent-a2d11bc5eb7c7383f in merge train
- 2026-11-13T03:22:48Z verified: the full suite is green on 108dca468, which contains 108dca468
- 2026-11-14T01:02:41Z done
- 2026-11-14T01:02:46Z committed cbeb0b2ea (1 file)
- 2026-11-14T01:02:49Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2d11bc5eb7c7383f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4239 [PERFORMANCE M, done, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time — lesson: core.mirror_env renames SAMPO_X to FO…
- research T-4222-review: Verdict: changes needed.** I could not run anything, so every test result below is unverified. The structure is sound and I found no injection pa…
- decision 2026-11-03: [revisited: keep going with everything else] [cites: user steer 2026-11-03: make sure to keep going with everything else when done] [check: python3 …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: sampo lane land records a refusal for an active main task in land.log, and sampo next names that task as the one holding the waiting lanes (T-4526)
TITLE: Name the active task that holds the land, and log its refusal (T-4526)
LESSON: a refusal a loop cannot see must be written where the loop's output goes, and the next-action line names the one thing holding the queue.
NUMBERS: 2026-11-12: about 2.5 h with no land while 15 accepted lanes waited behind one task left focused in the main checkout.
DOCS: none: a log line and a next-action string
## Measurements
2026-11-12: about 2.5 h with no land while 15 accepted lanes waited behind one task left focused in the main checkout.
## Lessons
- a refusal a loop cannot see must be written where the loop's output goes, and the next-action line names the one thing holding the queue.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_land_refused_active.py: with a task active in the main checkout …
## Files touched
- plugin/tests/test_land_refused_active.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/core.py
