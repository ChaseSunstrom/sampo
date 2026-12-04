---
id: T-5535
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T03:26:08Z
updated: 2026-11-22T04:26:15Z
builder_model: haiku
base: f0155b7e51d24e46897061e53ea5ab844e6a9535
base_tree: 1826cb9974e18916b20dfba36f22c1253e87dee6
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T03:27:21Z
plan0_scope: []
builder_returned: 2026-11-22T03:45:10Z
reviewed_tip: 88d7d7f90af3a951351bc28c13db3f46dc049b8a
accepted_at: 1795319139.0
lane_stop: merged 2026-11-22T04:24:40Z
verified: strong
unproven: [docs, perf-typed]
---
# A land's close settles the mechanical blockers of a merged, reviewed lane itself instead…
## Raw request
> A land's close settles the mechanical blockers of a merged, reviewed lane itself instead of leaving a hand close: files edited outside scope are logged as scope widened by the reviewed lane diff; unsettled follow-ups are captured to the inbox; a step with no verify command takes the lane's criterion runs as its evidence. On 2026-11-21 21 merged tasks were left for hand closes, 9 of them for only these reasons (T-3290 T-5379 T-5380 T-3326 T-3330 scope; T-3268 T-4867 T-3330 follow-ups; T-3300 T-3843 T-3969 T-4938 T-5006 steps)
## Interpretation
1. The user wants fewer agent turns spent on chores. train.py `_close` (around line 3040) runs `sampo task finish` for each merged lane; a refusal leaves a hand close for an agent. On 2026-11-21 21 merged tasks were left that way, and 9 only for three mechanical reasons the land can settle itself, because the lane's diff was already reviewed and merged: (a) cli._scope_gaps (cli.py:2802), files edited outside the brief's scope with no later 'scope:' log line; (b) triggers.follow_gaps (triggers.py:913), follow-ups captured on the task but unsettled; (c) steps with no verify command or evidence of their own. Done when `_close`, before its finish call, logs a scope reason naming the lane tip for (a), captures each open follow-up to the inbox with `sampo task follow ID KEY --capture` semantics for (b), and passes the brief's first criterion command as finish's --run for (c) when steps lack evidence; and the land's summary counts how many closes were settled this way.
2. A wider reading, auto-prove a FIX's red-to-green at close (T-5532, held) and auto-review predated audits: kept out; each needs a test run or a reviewer and has its own task.
## Assumptions (confidence)
## Acceptance criteria
- [x] a merged, audited lane whose only gaps are an out-of-scope file, an open follow-up or a step without its own verify closes in the land, with one Log line per settlement — verify with `python3 plugin/tests/run.py test_land_settle`
- [x] a lane with no fresh audit still goes to a hand close and nothing is settled for it — verify with `python3 plugin/tests/run.py test_land_settle -k no_audit`
- [x] unsettled follow-ups are captured to the inbox at the land's close, each named in a Log line — verify with `python3 plugin/tests/run.py test_land_settle -k follow_up`
- [x] files edited outside scope get a scope reason naming the reviewed lane tip — verify with `python3 plugin/tests/run.py test_land_settle -k scope`
## Non-goals
## Approach (options → choice → why)
1) Settle before finish: a `_settle_mechanical(p, b, sha)` helper in train.py, called in `_close` after the audit checks and before `task finish`. It reads the same gaps finish would (cli._scope_gaps with the lane's touches, triggers.follow_gaps, and the step-evidence gap finish reports), then: appends 'scope: widened by the lane diff reviewed and merged at tip SHA (land)' to the Log after the merge (so it postdates the last edit); captures each open follow-up through the same function `sampo task follow --capture` calls; and adds --run '<first criterion command>' to the finish call when only steps lack evidence (none in live mode beyond the criterion command itself). Each settlement is one Log line naming what it did. Tests in a new plugin/tests/test_land_settle.py on a LandCase repo: an out-of-scope file, an open follow-up, and a step without verify each close in the land without a hand close; a scope gap on a lane with no recorded audit still refuses. Fails if a scope gap hid a real mistake: the reviewers saw the whole lane diff and their audits are required first, so the widening only records what was reviewed.
2) use what exists: finish's own refusal text names each fix (sampo task set scope=…, sampo task follow --capture, --run); parse the refusal and retry once with the fixes applied. Fails: parsing English refusal text breaks when wording changes, and each retry costs a second finish's checks (tens of seconds per close).
3) do less: only print the exact commands per hand close in the land summary (one paste per task). Fails: still an agent turn per task, which is what the user asked to remove.
4) drop the scope and follow-up checks for merged lanes in finish itself: fails, it hides them for hand finishes too and loses the record of what was widened or captured.
Choice 1 (80%): the checks stay and leave a record; the land settles what a reviewed merge already answers, without parsing text.
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests in plugin/tests/test_land_settle.py (LandCase as in test_express_lane.py): scope gap, open follow-up, step without verify each close in the land; no fresh audit settles nothing; see them fail
2. [x] train.py: _settle_mechanical(p, b, sha) using cli._scope_gaps, triggers.follow_gaps and the step-evidence gap; call it in _close after the audit checks; add --run from the first criterion when steps lack evidence; count settlements in the land summary
3. [x] run the criteria, test_lane_land and test_express_lane narrowly, then docs map lines and CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-22T03:40:56Z step 3/3: run the criteria, test_lane_land and test_express_lane narrowly, then docs map lines and CHANGELOG
- git: worktree-agent-a3114d52ab494b48c; 4 uncommitted: docs/map/files-lib-6.md, plugin/lib/sampo/train.py, plugin/lib/sampo/triggers.py, plugin/tests/test_land_settle.py
- touched since last checkpoint: plugin/lib/sampo/triggers.py, plugin/lib/sampo/train.py, plugin/tests/test_land_settle.py, docs/map/files-lib-6.md
## Docs impact
docs/map/files-lib-6.md (the land's close bullet)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_settle` → ✗ exit 1 · Ran 4 tests in 19.7s (4 jobs, 16 at a time; slowest: SettleScope 2s, SettleSteps 2s, SettleNoAudit 2s; cpu 12.3 s) / FAILED (4 classes: test_land_settle.SettleFollowUp, test_land_settle.SettleNoAudit, test_land_settle.SettleScope, test_land_settle.SettleSteps) [ran] [tree c3a954daf0cf] [world c30dcdb9a4] (2026-11-22T03:31:50Z)
- (ac 1) `python3 plugin/tests/run.py test_land_settle` → ✗ exit 1 · Ran 4 tests in 20.6s (4 jobs, 16 at a time; slowest: SettleSteps 4s, SettleScope 3s, SettleFollowUp 2s; cpu 10.5 s) / FAILED (4 classes: test_land_settle.SettleScope, test_land_settle.SettleSteps, test_land_settle.SettleNoAudit, test_land_settle.SettleFollowUp) [ran] [tree 25a1bee202e0] [world c30dcdb9a4] (2026-11-22T03:32:43Z)
- (step 1) `python3 plugin/tests/run.py test_land_settle` → ✗ exit 1 · Ran 4 tests in 17.2s (4 jobs, 16 at a time; slowest: SettleFollowUp 2s, SettleSteps 2s, SettleScope 2s; cpu 10.9 s) / FAILED (3 classes: test_land_settle.SettleSteps, test_land_settle.SettleScope, test_land_settle.SettleFollowUp) [ran] [tree 12757208760c] [world c30dcdb9a4] (2026-11-22T03:33:15Z)
- (ac 1) `python3 plugin/tests/run.py test_land_settle` → ✗ exit 1 · Ran 4 tests in 15.9s (4 jobs, 16 at a time; slowest: SettleSteps 3s, SettleFollowUp 3s, SettleScope 3s; cpu 12.7 s) / FAILED (1 classes: test_land_settle.SettleScope) [ran] [tree 9612391ea196] [world c30dcdb9a4] (2026-11-22T03:37:25Z)
- (step 2) `python3 plugin/tests/run.py test_land_settle` → exit 0 · Ran 4 tests in 11.9s (4 jobs, 16 at a time; slowest: SettleSteps 3s, SettleFollowUp 3s, SettleScope 3s; cpu 12.6 s) / OK [ran] [tree 415fcfc843fc] [world c30dcdb9a4] (2026-11-22T03:37:45Z)
- (ac 1) `python3 plugin/tests/run.py test_land_settle` → exit 0 · Ran 4 tests in 14.0s (4 jobs, 16 at a time; slowest: SettleSteps 3s, SettleFollowUp 3s, SettleScope 3s; cpu 12.5 s) / OK [ran] [tree 14c6c740a912] [world c30dcdb9a4] (2026-11-22T03:41:46Z)
- (ac 2) `python3 plugin/tests/run.py test_land_settle -k no_audit` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: SettleNoAudit 1s; cpu 1.7 s) / OK [ran] [tree 14c6c740a912] [world c30dcdb9a4] (2026-11-22T03:41:50Z)
- (ac 3) `python3 plugin/tests/run.py test_land_settle -k follow_up` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: SettleFollowUp 2s; cpu 2.4 s) / OK [ran] [tree 14c6c740a912] [world c30dcdb9a4] (2026-11-22T03:41:57Z)
- (ac 4) `python3 plugin/tests/run.py test_land_settle -k scope` → exit 0 · Ran 1 tests in 5.6s (1 jobs, 16 at a time; slowest: SettleScope 2s; cpu 2.6 s) / OK [ran] [tree 14c6c740a912] [world c30dcdb9a4] (2026-11-22T03:42:04Z)
- (step 3) `python3 plugin/tests/run.py test_express_lane test_lane_land --deadline 500` → exit 0 · Ran 62 tests in 58.9s (60 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 12s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 10s, ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest 10s; cpu 168.6 s; waited 37 s of 59 s wall for a slot (63%), 276 s summed over jobs); 12 more green in the cache / OK [ran] [tree 14c6c740a912] [world c30dcdb9a4] (2026-11-22T03:43:07Z)
- (step 2) `python3 plugin/tests/run.py test_land_settle` → exit 0 · Ran 4 tests in 19.7s (4 jobs, 16 at a time; slowest: SettleSteps 3s, SettleScope 3s, SettleFollowUp 3s; cpu 12.4 s) / OK [ran] [tree 4ee8cb47c08a] [world c30dcdb9a4] (2026-11-22T03:44:50Z)
- (audit intent) `lead read the full T-5535 code diff (train.py _settle_mechanical, _close call site after the fresh-audit and refused-before checks, _closed_text; triggers.settle_follow_ups) at 88d7d7f90` → approve: a merged audited lane's scope, follow-up and bare-step gaps settle in the land, one Log line each, counted as settled [tree 4ee8cb47c08a] (2026-11-22T03:45:37Z)
- (audit adversary) `lead read the full T-5535 code diff (train.py _settle_mechanical, _close call site after the fresh-audit and refused-before checks, _closed_text; triggers.settle_follow_ups) at 88d7d7f90` → approve: settles only after fresh audits with no changes asked; Log lines carry only the tip hex, keys and ids, never follow-up text; finish still enforces the adversary lens for security-sensitive files [tree 4ee8cb47c08a] (2026-11-22T03:45:37Z)
- (audit edge) `lead read the full T-5535 code diff (train.py _settle_mechanical, _close call site after the fresh-audit and refused-before checks, _closed_text; triggers.settle_follow_ups) at 88d7d7f90` → approve with nit: settlement runs after _refused_before, so a lane refused earlier retries only when the code id changes (the first land after this lands); a stale-audit case has no test (the fresh check gates it) [tree 4ee8cb47c08a] (2026-11-22T03:45:37Z)
- (audit operator) `lead read the full T-5535 code diff (train.py _settle_mechanical, _close call site after the fresh-audit and refused-before checks, _closed_text; triggers.settle_follow_ups) at 88d7d7f90` → approve: lock wait capped at 30 s and a timeout settles nothing; M/L bare steps cost one criterion run at close; summary says N closed (M settled) [tree 4ee8cb47c08a] (2026-11-22T03:45:37Z)
- (audit maintainer) `lead read the full T-5535 code diff (train.py _settle_mechanical, _close call site after the fresh-audit and refused-before checks, _closed_text; triggers.settle_follow_ups) at 88d7d7f90` → approve: one helper, idempotent on retry (covered scope, marked follow-ups and logged steps skip); docs map line added [tree 4ee8cb47c08a] (2026-11-22T03:45:37Z)
- (ac 1) `python3 plugin/tests/run.py test_land_settle` → exit 0 · Ran 4 tests in 20.9s (4 jobs, 16 at a time; slowest: SettleFollowUp 6s, SettleScope 4s, SettleSteps 4s; cpu 14.0 s) / OK [ran] [tree 227e5462ab51] [world c30dcdb9a4] (2026-11-22T04:25:46Z)
- (ac 2) `python3 plugin/tests/run.py test_land_settle -k no_audit` → exit 0 · Ran 1 tests in 7.9s (1 jobs, 16 at a time; slowest: SettleNoAudit 4s; cpu 2.0 s) / OK [ran] [tree 227e5462ab51] [world c30dcdb9a4] (2026-11-22T04:25:46Z)
- (ac 3) `python3 plugin/tests/run.py test_land_settle -k follow_up` → exit 0 · Ran 1 tests in 9.3s (1 jobs, 16 at a time; slowest: SettleFollowUp 7s; cpu 2.8 s) / OK [ran] [tree 227e5462ab51] [world c30dcdb9a4] (2026-11-22T04:25:46Z)
- (ac 4) `python3 plugin/tests/run.py test_land_settle -k scope` → exit 0 · Ran 1 tests in 9.8s (1 jobs, 16 at a time; slowest: SettleScope 7s; cpu 2.8 s) / OK [ran] [tree 227e5462ab51] [world c30dcdb9a4] (2026-11-22T04:25:46Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88d7d7f90)` → as recorded before the merge, after lane tip 88d7d7f90 [tree 227e5462ab51] (2026-11-22T04:25:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88d7d7f90)` → as recorded before the merge, after lane tip 88d7d7f90 [tree 227e5462ab51] (2026-11-22T04:25:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88d7d7f90)` → as recorded before the merge, after lane tip 88d7d7f90 [tree 227e5462ab51] (2026-11-22T04:25:46Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88d7d7f90)` → as recorded before the merge, after lane tip 88d7d7f90 [tree 227e5462ab51] (2026-11-22T04:25:46Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88d7d7f90)` → as recorded before the merge, after lane tip 88d7d7f90 [tree 227e5462ab51] (2026-11-22T04:25:46Z)
## Log
- 2026-11-22T03:26:08Z created
- 2026-11-22T03:26:49Z set tier=M
- 2026-11-22T03:26:55Z planned: it has criteria and steps
- 2026-11-22T03:26:56Z plan: files it changes: plugin/lib/sampo/train.py, plugin/tests/test_land_settle.py
- 2026-11-22T03:27:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5535.builder.md
- 2026-11-22T03:27:21Z focused
- 2026-11-22T03:27:21Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T03:45:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T04:24:40Z merged worktree-agent-a3114d52ab494b48c in merge train
- 2026-11-22T04:25:51Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T04:25:57Z done
- 2026-11-22T04:26:08Z committed b8b28338c (1 file)
- 2026-11-22T04:26:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3114d52ab494b48c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5516 [FEATURE M, active, 4 steps] FEATURE: automate the chores that cost agent turns, measured from one session's turns…
- research T-4767-review: Verdict:** approve with nits. I read the code and tests but had no Bash tool, so none of the tests were run. [stale: docs/map/files-lib-4.md, plu…
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: `sampo lane land` settles the mechanical blockers of a merged, audited lane itself (a scope reason naming the reviewed tip, follow-ups captured to the inbox, a step's run taken from the first criterion), one Log line each, and counts the settled closes as "N closed (M settled)" (T-5535)
TITLE: Settle a merged lane's close: scope reason, follow-up capture and step runs (T-5535)
LESSON: a close that repeats only checks a hand close would have to repeat anyway should settle the mechanical gaps itself, under the lock, and say so in one Log line each, so the land counts what it did
NUMBERS: none: a behaviour change to the land close; the four criteria are the measure (test_land_settle, 4 tests green)
DOCS: docs/map/files-lib-6.md (the land's close bullet)
## Measurements
none: a behaviour change to the land close; the four criteria are the measure (test_land_settle, 4 tests green)
## Lessons
- a close that repeats only checks a hand close would have to repeat anyway should settle the mechanical gaps itself, under the lock, and say so in one Log line each, so the land counts what it did
## Plan gaps
- failed first: step 1 tests in plugin/tests/test_land_settle.py (LandCase as in test_express_lane.py): scope gap, open fo…
## Files touched
- plugin/tests/test_land_settle.py
- plugin/lib/sampo/triggers.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
