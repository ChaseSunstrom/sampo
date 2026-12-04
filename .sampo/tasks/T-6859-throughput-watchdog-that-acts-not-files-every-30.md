---
id: T-6859
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-26T01:58:55Z
updated: 2026-11-30T07:12:59Z
asked: derived
builder_model: haiku
base: fd724c1c5d5c5117d6fe864da9e6529dae84adf9
base_tree: eccb06e79415cbfcd937e561aaebacdaad3c1101
predict_minutes: 27
predict_attempts: 1
plan0_at: 2026-11-26T02:58:30Z
plan0_scope: []
pilot_for: 2026-11-27T04:05:38Z
review_tree: 7ee2055c8c13
pilot_tip: b8bf0035053e76f63df6757a5c20abf16e3497e7
pilot_code: 39d00cbaae73
pilot_ok: [adversary:b8bf0035053e76f63df6757a5c20abf16e3497e7]
pilot_outcome: accepted
pilot_done_for: 2026-11-27T04:05:38Z
pilot_done_tip: 4c7c21b9085928aa9d23394d1cfbea3898bbb7a1
builder_returned: 2026-11-27T04:05:38Z
reviewed_tip: 68e9b25b53488b66d0815eed39aa510a79d7fa8b
ptier: normal
ptier_why: claimed M; 7 files; 618 changed lines; no linked test for plugin/lib/fmwatchdog.py, plugin/lib/sampo/night.py, plugin/lib/sampo/selfcheck.py, 1 left out
accepted_tip: 68e9b25b53488b66d0815eed39aa510a79d7fa8b
accepted_at: 1795752593.4
pilot_started: 1795751742
resolves: [changes_asked@2026-11-27T03:55:43Z]
returned_tip: 4c7c21b9085928aa9d23394d1cfbea3898bbb7a1
deferred_to: T-7121
deferred_tree: 7ee2055c8c13
pilot_done_at: 2026-11-27T04:09:54Z
lane_stop: merged 2026-11-27T04:30:24Z
verified: strong
---
# Throughput watchdog that acts, not files: every 30 min measure idle runner slots, lanes…
## Raw request
> FEATURE!: Throughput watchdog that acts, not files: every 30 min measure idle runner slots, lanes parked > 2 h, land/ship wait time and repeated identical pilot exceptions; when one crosses its bar, hoist the existing task for it (or one new one) to the top of the queue and say it in the lead's next turn note — never a 6th duplicate inbox item (T-6230, T-6255, T-6317, T-6437, T-6512, T-6571 were six copies of the stuck-lane signal over 2 days)
## Interpretation
Reading 1: the watchdog measures an outcome (builder-done to on-trunk hours, lanes landed per hour), and when it regresses it names the stage items sit in and that stage's fix; it also checks whether its own advice moved the metric. Reading 2: more activity alarms (stalls, idle); ruled out, activity alarms already exist and missed the 43 parked lanes.
## Assumptions (confidence)
## Acceptance criteria
- [x] one outcome metric (builder-done to on trunk, median and p90 hours, plus lanes landed per hour) is computed each tick; when it regresses, the watchdog names the stage items sit in (parked, held, waiting on land, waiting on ship, runner idle) and that stage's fix — verify with `python3 plugin/tests/run.py test_watchdog -k Outcome`
- [x] an action Sampo's Next recommended that ran and did not move its metric (a land that landed 0, a pilot that changed nothing) raises the stage's alarm instead of repeating the advice — verify with `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect`
## Non-goals
## Approach (options → choice → why)
1) A metric computed each tick from records Sampo already writes (lane meta times, land.log), plus a stage census of open lanes. Likely outcome: no model, cheap. 2) A model reads the logs each tick. Fails if: cost; it runs every tick. 3) Use what exists: extend the watchdog's tick and sampo misses data with the metric and census. Likely outcome: one new module function and tests. 4) Do less: a report verb only. Fails if: nobody runs it, the gap that caused the steer. Choice 3 (80%): extend the watchdog tick with the outcome metric, a stage census, and an advice-effect check from Next's last action and its metric delta; no model.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red tests Outcome and AdviceNoEffect in test_watchdog
2. [x] Outcome metric and stage census in the watchdog tick
3. [x] Advice-effect check: recommended action ran, metric unchanged, raise the stage alarm
## Resume here
<!-- auto -->
- 2026-11-27T04:05:00Z steps 3/3 done
- git: worktree-agent-a06a24a591085225c; 0 uncommitted
- failures met: failed class: test_watchdog.ticks; run.py: no test matches test_watchdog with -k verdict; run.py: error: unrecognized arguments: -v
## Docs impact
docs/map/files-lib-4.md (fmwatchdog line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_watchdog -k Outcome` → ✗ exit 1 · run.py: no test matches test_watchdog with -k Outcome [ran] [world c30dcdb9a4] (2026-11-26T02:49:06Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect [ran] [world c30dcdb9a4] (2026-11-26T02:49:06Z)
- (ac 1) `python3 plugin/tests/run.py test_watchdog -k Outcome` → ✗ exit 1 · run.py: no test matches test_watchdog with -k Outcome [ran] [world c30dcdb9a4] (2026-11-26T02:54:40Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect [ran] [world c30dcdb9a4] (2026-11-26T02:54:40Z)
- (ac 1) `python3 plugin/tests/run.py test_watchdog -k Outcome` → ✗ exit 1 · run.py: no test matches test_watchdog with -k Outcome [ran] [tree 7dbde6625e1b] [world c30dcdb9a4] (2026-11-26T03:00:12Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect [ran] [tree 7dbde6625e1b] [world c30dcdb9a4] (2026-11-26T03:00:14Z)
- (ac 1) `python3 plugin/tests/run.py test_watchdog -k Outcome` → exit 0 · Ran 9 tests in 1.3s (1 jobs, 16 at a time; slowest: Outcome 0s; cpu 1.1 s) / OK [ran] [tree fc7b9f12908b] [world c30dcdb9a4] (2026-11-26T03:01:05Z)
- (step 1) `python3 plugin/tests/run.py test_watchdog -k Outcome` → exit 0 · Ran 9 tests in 1.3s (1 jobs, 16 at a time; slowest: Outcome 0s; cpu 1.1 s) / OK [ran] [tree fc7b9f12908b] [world c30dcdb9a4] (2026-11-26T03:01:05Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → exit 0 · Ran 6 tests in 1.1s (1 jobs, 16 at a time; slowest: AdviceNoEffect 0s; cpu 0.9 s) / OK [ran] [tree fc7b9f12908b] [world c30dcdb9a4] (2026-11-26T03:01:07Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → exit 0 · Ran 6 tests in 1.1s (1 jobs, 16 at a time; slowest: AdviceNoEffect 0s; cpu 0.9 s) / OK [ran] [tree fc7b9f12908b] [world c30dcdb9a4] (2026-11-26T03:01:07Z)
- (ac 1) `python3 plugin/tests/run.py test_watchdog -k Outcome` → exit 0 · Ran 9 tests in 1.9s (1 jobs, 16 at a time; slowest: Outcome 1s; cpu 1.4 s) / OK [ran] [tree be101c0e1580] [world c30dcdb9a4] (2026-11-26T03:04:42Z)
- (step 3) `python3 plugin/tests/run.py test_watchdog -k Outcome` → exit 0 · Ran 9 tests in 1.9s (1 jobs, 16 at a time; slowest: Outcome 1s; cpu 1.4 s) / OK [ran] [tree be101c0e1580] [world c30dcdb9a4] (2026-11-26T03:04:42Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → exit 0 · Ran 6 tests in 1.5s (1 jobs, 16 at a time; slowest: AdviceNoEffect 0s; cpu 1.2 s) / OK [ran] [tree be101c0e1580] [world c30dcdb9a4] (2026-11-26T03:04:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree be101c0e1580] (2026-11-26T03:06:46Z)
- (audit intent) `round-1 fm-reviewer found 3 HIGH (n=0 hides stall, 48h window, BUILDERS not cap); round 2 fixed all 9 with named tests` → met: replay of today's shape names idle at 5 [tree a4b0df41effd] (2026-11-26T03:20:04Z)
- (audit edge) `round-1 reviewer: corrupt state, per-stage since, closed tasks in held, alarm carry` → fixed in b8bf00350 with tests; lock race and not_run expiry deferred [tree a4b0df41effd] (2026-11-26T03:20:04Z)
- (audit operator) `lead read the note text for the replay and the regressed-advice case` → names stage + fix; 'already out' text removed [tree a4b0df41effd] (2026-11-26T03:20:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a4b0df41effd] (2026-11-26T03:21:39Z)
- (ac 1) `python3 plugin/tests/run.py test_watchdog -k Outcome` → exit 0 · Ran 7 tests in 1.6s (1 jobs, 16 at a time; slowest: Outcome 0s; cpu 1.3 s) / OK [ran] [tree dcbd3f3725b3] [world c30dcdb9a4] (2026-11-26T03:28:19Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect [ran] [tree dcbd3f3725b3] [world c30dcdb9a4] (2026-11-26T03:28:19Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect [ran] [tree 5938b44c8b4c] [world c30dcdb9a4] (2026-11-26T04:09:26Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect [ran] [tree 66ae2806b625] [world c30dcdb9a4] (2026-11-26T19:53:42Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect [ran] [tree d89e42194d3e] [world c30dcdb9a4] (2026-11-26T22:19:03Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect [ran] [tree 4bbfadb5ecd9] [world c30dcdb9a4] (2026-11-27T01:08:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7ee2055c8c13] (2026-11-27T04:09:49Z)
- (audit intent) `fm audit run (findings deferred to T-7121)` → ok [tree 7ee2055c8c13] (2026-11-27T04:09:50Z)
- (audit edge) `fm audit run (findings deferred to T-7121)` → ok [tree 7ee2055c8c13] (2026-11-27T04:09:50Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect` → exit 0 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: AdviceNoEffect 0s; cpu 1.2 s) / OK [ran] [tree 6c96c74b796a] [world c30dcdb9a4] (2026-11-27T04:31:24Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68e9b25b5)` → as recorded before the merge, after lane tip 68e9b25b5 [tree 6c96c74b796a] (2026-11-27T04:31:24Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68e9b25b5)` → as recorded before the merge, after lane tip 68e9b25b5 [tree 6c96c74b796a] (2026-11-27T04:31:24Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 68e9b25b5)` → as recorded before the merge, after lane tip 68e9b25b5 [tree 6c96c74b796a] (2026-11-27T04:31:24Z)
## Log
- 2026-11-26T01:58:55Z created
- 2026-11-26T02:54:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6859.builder.md
- 2026-11-26T02:58:30Z focused
- 2026-11-26T02:58:30Z predicted from its closes: 27 min, 1 attempt(s)
- 2026-11-26T02:58:57Z focused
- 2026-11-26T03:08:15Z lane pilot: changes needed: intent, edge after 1 fix round (the fix session made no commit (it changed nothing): No edits were made, so this fix round is not done. Every file I needed is leased by another session, and I have no shell to ask it.- **Branch / commit:** not checked (no shell); no commit was made by
- 2026-11-26T03:19:44Z close fields from the sampo:fm-builder's report: changelog, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-26T03:24:30Z lane pilot: changes needed: intent, edge after 1 fix round (the fix session made no commit (it changed nothing): No edits made. The fix round is blocked by leases, so I'm stopping here rather than working around them.**Status: blocked, nothing changed, no commit.** I'm on the lane's branch, `T-6859`, with no ed
- 2026-11-26T03:26:25Z merged worktree-agent-a06a24a591085225c in merge train
- 2026-11-26T03:28:02Z follow-ups settled (land): f-2e7ec667 captured T-6888
- 2026-11-26T03:28:19Z land: close refused: T-6859 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect; its lane is kept @ b939e4212ad6 b8bf00350 fec7d9f40dfa
- 2026-11-26T04:09:26Z land: close refused: T-6859 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect; its lane is kept @ 393fdaba4910 b8bf00350 067df1da45ef
- 2026-11-26T19:53:42Z land: close refused: T-6859 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect; its lane is kept @ 03d98088fe45 b8bf00350 8924ac398def
- 2026-11-26T22:19:03Z land: close refused: T-6859 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect; its lane is kept @ 22db222520aa b8bf00350 c87ee5187418
- 2026-11-27T01:08:36Z land: close refused: T-6859 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_watchdog -k AdviceNoEffect → ✗ exit 1 · run.py: no test matches test_watchdog with -k AdviceNoEffect; its lane is kept @ 4b931482f8f2 b8bf00350 76c7beb3be4e
- 2026-11-27T04:05:38Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T04:30:24Z merged worktree-agent-a06a24a591085225c in merge train
- 2026-11-27T04:31:38Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T04:31:47Z done
- 2026-11-27T04:31:47Z land: close commit pending
- 2026-11-27T04:59:49Z committed d234b9fbc (1 file)
- 2026-11-27T04:59:50Z land: close committed
- 2026-11-27T04:59:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a06a24a591085225c
- 2026-11-30T07:12:59Z data: the watchdog's builder-done-to-trunk median (58.37 h) mixes open lanes' age with landed lanes' hours; landed lanes alone are median 1.0 h, p90 52.6 h (372 lanes, 11-22..11-29); T-8696 (in T-8697) splits them (brainstorm T-8623)
## Follow-ups captured
- [captured T-6888] FEATURE: Watchdog (T-6859) on an outcome regression hoists the stage's existing task to urgent or files one new task, not only a lead note via selfcheck.watchdog_note; check ACTS kinds against their writers (ship kind least certain) (f-2e7ec667 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- research brainstorm-2026-11-22-rearch: Request (verbatim): "run a brainstorm on how we can improve speed, performance, quality, less turns/reviews, more one shots, and s…
- T-5771 [FEATURE M, planned, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
- decision 2026-11-25: [confidence: 85%] After the 2026-11-25 reset two copies of conversation e43fecc5 run: the reset-started one in tmux sampo (pid 2440935, driving the …
## Close fields
CHANGELOG: The watchdog measures builder-done to on-trunk hours and lanes landed per hour, counts stalled returns as censored hours, names the stage items sit in (parked, held, land, ship, runner idle) with its fix, and raises the stage's alarm when advice ran without moving the metric (T-6859)
LESSON: a metric that drops n=0 hides the stall it exists to catch; test the returned-but-unlanded shape, not only landings
WHY-NOT-CAUGHT: activity alarms watched stalls and idle, not the outcome, so 40 returned lanes unlanded for 6 h raised nothing
LENSES: cost one 7-day ledger read per 30-min tick, no model; error corrupt state heals; races tick and Stop sweep share watchdog.json unlocked (deferred); test replay of 40 returned/0 landed/cap 6 names idle
DOCS: docs/map/files-lib-4.md (fmwatchdog line)
NUMBERS: 34 tests in test_watchdog; replay names idle at 5
## Measurements
34 tests in test_watchdog; replay names idle at 5
## Why not caught
activity alarms watched stalls and idle, not the outcome, so 40 returned lanes unlanded for 6 h raised nothing
## Lessons
- a metric that drops n=0 hides the stall it exists to catch; test the returned-but-unlanded shape, not only landings
## Files touched
- plugin/tests/test_watchdog.py
- plugin/lib/sampo/watchdog.py
- plugin/lib/sampo/night.py
- plugin/lib/fmwatchdog.py
- plugin/lib/sampo/selfcheck.py
- plugin/tests/test_suite_hygiene.py
- docs/map/files-lib-4.md
- MASTER.md
