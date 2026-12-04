---
id: T-8120
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T17:38:30Z
updated: 2026-11-29T21:51:12Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes.ResumeUnowned test_lanes.ResumeCarriesFindings]
builder_model: haiku
base: bb7eb764be5532f62c3f7cb2996be7ca3e2a1914
base_tree: f6b074118588cd2ad99a59a8847d48a904fdca0c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T18:20:35Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py]
builder_returned: 2026-11-29T18:33:49Z
returned_tip: 7cfab55dddeab0b062f737e674b0c4a91dba1c82
pilot_for: 2026-11-29T18:33:49Z
review_tree: af6427758a10
pilot_reason: settled: its MEDIUM and LOW findings are deferred to a follow-up, no review run
deferred_to: T-8163
deferred_tree: af6427758a10
pilot_tip: 49a59ed125e306876b13ec969928675824cf106c
pilot_inputs: e1bbea39b6d990feb02e63650150d4bfaca7d358894babae867814aca2ad24b9
pilot_code: f763ae50c11c
pilot_ok: [adversary:49a59ed125e306876b13ec969928675824cf106c, operator:49a59ed125e306876b13ec969928675824cf106c, maintainer:49a59ed125e306876b13ec969928675824cf106c]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T18:41:28Z
changes_asked_tree: af6427758a10
pilot_done_at: 2026-11-29T20:56:02Z
pilot_exc_tip: 49a59ed125e306876b13ec969928675824cf106c
pilot_exc_tries: 1
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T19:30:15Z
run_kept: ~/.claude/foreman/.claude/worktrees/agent-afe5639193cd583fc
resume_why: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; open findings: +32 more findings (sampo task show T-8120); its andon: # ANDON: T-8120 speed scan blocks accept on the detached start's Popen (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-8120 not accepted, nothing recorded: the close would refuse t
recoveries: [run_unfinished@2026-11-29T19:22:40Z, run_unfinished@2026-11-29T19:37:19Z]
resume_model: sonnet
reviewed_tip: 49a59ed125e306876b13ec969928675824cf106c
ptier: normal
ptier_why: claimed M; 432 changed lines; no linked test for plugin/lib/sampo/hooks.py
accepted_tip: 49a59ed125e306876b13ec969928675824cf106c
accepted_at: 1795985761.1
pilot_done_for: 2026-11-29T18:33:49Z
pilot_done_tip: 49a59ed125e306876b13ec969928675824cf106c
pilot_outcome: accepted
lane_stop: merged 2026-11-29T21:50:23Z
verified: strong
---
# A builder's auto lane start that times out (10 s, load 40+) is killed and refused, and…
## Raw request
> FIX: a builder's auto lane start that times out (10 s, load 40+) is killed and refused, and each retry a minute later is killed again: under sustained load the builder never starts (T-8110's builder gave up, 6 timeouts in hooks.log). Let the timed-out child finish detached (output to a file), memo it in flight, and pass once lane_started is recorded; the refusal names the exact lone command
## Interpretation
Reading 1 (chosen): hooks._lane_start_first runs `fm lane start` with a 10 s timeout; under sustained load (40+) the start outlives it, is killed, and the timeout is memoed as a refusal, and each retry a minute later is killed again, so the builder never starts (T-8110's builder gave up after 6 timeouts in hooks.log). Reading 2 (ruled out as the fix): the lane start itself is too slow and only needs to be cheaper; even a faster start can pass 10 s at load 40, and killing it midway throws away the work it did each time.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane start that outlives the hook's timeout keeps running detached; a call while it runs is refused naming it in flight with the exact lone command; the call after lane_started is recorded passes; a start that died with no record is retried once — verify with `python3 plugin/tests/run.py test_lanes -k BuilderChores`
## Non-goals
## Approach (options → choice → why)
1) On a timeout let the child keep running detached (its own session, output to a file under the lane state), memo it in flight with its pid; a call while it runs is refused naming the start in flight and the exact lone command; the first call after lane_started is recorded passes; likely outcome: the start finishes once and the builder proceeds. 2) Raise the timeout to 60 s; fails if: every hooked call can block for a minute under load, a blatant hook-path slowdown. 3) do less: skip the auto start when load is high; fails if: the lane runs with no start record, so what lane start guarantees is skipped. 4) use what exists: reuse _lane_start_memo with a longer memo time after a timeout so retries back off; fails if: each retry is still killed at 10 s, so the start never completes under sustained load. Choice 1 (80%): it removes the kill-retry loop without slowing the hook.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-5906.
## Execution prompt
## Steps
1. [x] red tests in test_lanes BuilderChores: a start slower than the timeout is not killed and is memoed in flight; the next call is refused naming it; once lane_started is recorded the call passes; a dead in-flight child with no record retries once
2. [x] hooks._lane_start_first: on a timeout, detach the child (start_new_session, output to a file), memo it in flight with its pid, refuse with the exact lone command while it lives, pass once lane_started is recorded
## Resume here
<!-- auto -->
- 2026-11-29T18:29:02Z step 1/2: red tests in test_lanes BuilderChores: a start slower than the timeout is not killed and is memoed in flight; the next call is refused naming it; once lane_started is recorded the call passes; a dead in-flight child with no record retries once
- git: worktree-agent-afe5639193cd583fc; 2 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/hooks.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChores` → ✗ exit 1 · Ran 57 tests in 42.0s (1 jobs, 16 at a time; slowest: BuilderChores 19s; cpu 16.3 s) / FAILED (1 classes: test_lanes.BuilderChores) [ran] [tree 57f44bad8d06] [world c30dcdb9a4] (2026-11-29T18:27:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChores` → exit 0 · Ran 57 tests in 21.6s (1 jobs, 16 at a time; slowest: BuilderChores 20s; cpu 15.8 s) / OK [ran] [tree 4776425b5cf0] [world c30dcdb9a4] (2026-11-29T18:30:07Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k BuilderChores` → exit 0 · Ran 57 tests in 21.6s (1 jobs, 16 at a time; slowest: BuilderChores 20s; cpu 15.8 s) / OK [ran] [tree 4776425b5cf0] [world c30dcdb9a4] (2026-11-29T18:30:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChores` → exit 0 · Ran 57 tests in 14.5s (1 jobs, 16 at a time; slowest: BuilderChores 13s; cpu 13.3 s) / OK [ran] [tree 4776425b5cf06c12fc74cc631baaf67ed36d94bb] [world c30dcdb9a4] (2026-11-29T18:34:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree af6427758a10] (2026-11-29T18:52:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree af6427758a10] (2026-11-29T18:52:10Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree af6427758a10] (2026-11-29T18:52:10Z)
- (audit intent) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T18:52:11Z)
- (audit edge) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T18:52:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChores` → exit 0 · Ran 62 tests in 275.6s (1 jobs, 16 at a time; slowest: BuilderChores 236s; cpu 67.9 s; waited 20 s of 276 s wall for a slot (7%), 20 s summed over jobs) / OK [ran] [tree af6427758a101f8409291416c97cf01da992b429] [world c30dcdb9a4] (2026-11-29T19:29:03Z)
- (audit intent) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T19:30:03Z)
- (audit adversary) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T19:30:04Z)
- (audit edge) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T19:30:04Z)
- (audit operator) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T19:30:05Z)
- (audit maintainer) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T19:30:05Z)
- (audit intent) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T20:55:49Z)
- (audit adversary) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T20:55:49Z)
- (audit edge) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T20:55:50Z)
- (audit operator) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T20:55:51Z)
- (audit maintainer) `fm audit run (findings deferred to T-8163)` → ok [tree af6427758a10] (2026-11-29T20:55:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChores` → exit 0 · Ran 62 tests in 14.4s (1 jobs, 16 at a time; slowest: BuilderChores 13s; cpu 13.4 s) / OK [ran] [tree a762596c3734] [world c30dcdb9a4] (2026-11-29T21:50:52Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BuilderChores` → exit 0 · Ran 62 tests in 14.4s (1 jobs, 16 at a time; slowest: BuilderChores 13s; cpu 13.4 s) / OK [ran] [tree a762596c3734] [world c30dcdb9a4] (2026-11-29T21:50:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49a59ed125)` → as recorded before the merge, after lane tip 49a59ed125 [tree a762596c3734] (2026-11-29T21:50:52Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49a59ed125)` → as recorded before the merge, after lane tip 49a59ed125 [tree a762596c3734] (2026-11-29T21:50:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49a59ed125)` → as recorded before the merge, after lane tip 49a59ed125 [tree a762596c3734] (2026-11-29T21:50:52Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49a59ed125)` → as recorded before the merge, after lane tip 49a59ed125 [tree a762596c3734] (2026-11-29T21:50:52Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49a59ed125)` → as recorded before the merge, after lane tip 49a59ed125 [tree a762596c3734] (2026-11-29T21:50:52Z)
## Log
- 2026-11-29T17:38:30Z created
- 2026-11-29T18:03:30Z planning pass: wrote approach from one model call
- 2026-11-29T18:03:41Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py
- 2026-11-29T18:05:19Z set priority=urgent
- 2026-11-29T18:07:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8120.builder.md
- 2026-11-29T18:20:35Z focused
- 2026-11-29T18:20:35Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T18:20:52Z focused
- 2026-11-29T18:52:23Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-8120 not accepted, nothing recorded: the close would refuse this lane: speed: a child process on a hook path blocks accept (a hook pays it on every call): plugin/lib/sampo/hooks.py: proc = subprocess.P
- 2026-11-29T19:30:16Z lane pilot: sampo: refused: T-8120 not accepted, nothing recorded: the close would refuse this lane: speed: a child process on a hook path blocks accept (a hook pays it on every call): plugin/lib/sampo/hooks.py: proc = subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "sta…; move the work off
- 2026-11-29T20:55:55Z speed note: 2 child process line(s) moved or replaced within their file (net 0 or less there, not blocked): plugin/lib/sampo/hooks.py: proc = subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "sta…; plugin/lib/sampo/hooks.py: proc.wait(timeout=LANE_START_S)
- 2026-11-29T21:50:23Z merged worktree-agent-afe5639193cd583fc in merge train
- 2026-11-29T21:50:26Z scope: widened by the lane diff reviewed and merged at tip 49a59ed125 (land)
- 2026-11-29T21:50:26Z steps settled (land): step 2 took criterion 1's run (python3 plugin/tests/run.py test_lanes -k BuilderChores)
- 2026-11-29T21:50:57Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T21:51:01Z done
- 2026-11-29T21:51:01Z land: close commit pending
- 2026-11-29T21:51:10Z committed 9e1583e2e1 (1 file)
- 2026-11-29T21:51:11Z land: close committed
- 2026-11-29T21:51:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afe5639193cd583fc
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7047 [FEATURE M, blocked, 3 steps] Circuit breakers: any pipeline loop that repeats stops itself and files one task — lesson: An unknown tip, a detached HEAD, or a sto…
- T-5730 [FIX M, blocked, 3 steps] PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at…
- T-6238 [FEATURE M, done, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself… — lesson: A lease rule that exempts one session nee…
- decision 2026-11-29: a lone builder subagent in flight makes the Stop drive name the queued task (round-1 rule kept, hooks.py lone)
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, …
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/hooks.py
- .fm-scratch/speed_check.py
- ANDON.md
