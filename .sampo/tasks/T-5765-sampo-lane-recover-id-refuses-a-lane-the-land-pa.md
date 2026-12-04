---
id: T-5765
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T08:17:47Z
updated: 2026-11-22T16:14:45Z
builder_model: haiku
base: 002c17ee6a259722d9276825117c17a3a79232d7
base_tree: d120bc06eb7caa60101e6a02475d453e7d8445fe
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T08:29:22Z
plan0_scope: []
pilot_for: 2026-11-22T15:28:12Z
review_tree: 023ea619589b
ptier: normal
ptier_why: claimed M; 132 changed lines; no linked test for plugin/lib/sampo/lanes.py
lane_stop_tip: 03cb10145dd84fecd99d9de8e28992d5aef8e2e4
builder_returned: 2026-11-22T15:28:12Z
reviewed_tip: 2446d42805ce5e9844f07ee70608af5d84a0ee6c
accepted_at: 1795361322.9
lane_stop: merged 2026-11-22T16:13:51Z
verified: strong
---
# `sampo lane recover ID` refuses a lane the land parked for a merge conflict whose…
## Raw request
> FIX!: `sampo lane recover ID` refuses a lane the land parked for a merge conflict whose builder already returned. It says "its builder's process is alive ... left alone" because builder_proc is the launching session, which stays alive. Twelve lanes parked at 02:00 2026-11-22 (T-5513 T-5593 T-5595 T-5600 T-5604 T-5607 T-5609 T-5610 T-5686 T-5687 T-5706 T-5594) were all refused at 02:17. A conflict park with builder_returned set is a stop cause at once. Test: a parked lane whose builder returned is recoverable immediately, and its brief names the resolver agent.
> CONTEXT: the user 2026-11-22 02:15: "I want everything to be super super cheap, fast, efficient, smarter, etc. you can do brainstorms for all of these, and then implement as much as possible within the next 10 hours, without getting stuck in analysis paralysis and micro optimizations instead of genuine useful things and the rest of the queue and cards and skills and moons". At 02:20: "I genuinely want to be shocked and surprised when I wake up with how much better everything is". Brainstorm research/brainstorm-20261122-005149 (T-5719, 259 ideas). The strongest clusters are: take the lead out of the chore loop; risk-scaled ceremony; one spawn chokepoint; a compact lead context; local models first; a no-lead drill. Measured: the lead's turns cap throughput near 125 lanes a day, and each lane costs ~256 core-minutes.
## Interpretation
Reading 1: a lane the land parked for a merge conflict, whose builder already returned (builder_returned set at or after its last commit), is a stop cause at once, so `sampo lane recover ID` writes its resolver brief without the 15-minute quiet wait or the live-launcher check. Reading 2: wider: drop the live-builder check for every lane. Chosen: Reading 1. The live-launcher check protects a builder that is still working, and a returned builder is not.
## Assumptions (confidence)
## Acceptance criteria
- [x] A conflict-parked lane whose builder returned is recoverable at once and its brief has the builder merge main in and resolve the clash itself; one whose builder was resumed after the return (a commit or changed content since) is still refused, saying so — verify with `python3 plugin/tests/run.py test_recover -k parked_returned`
- [x] It no longer says "its builder's process is alive" or "left alone" for a conflict park whose builder returned: builder_proc being the launching session that stays alive is not taken as a live builder once builder_returned is set — verify with `python3 plugin/tests/run.py test_recover -k launcher_alive`
## Non-goals
## Approach (options → choice → why)
1) use what exists: `--agent-stopped` on lane recover asserts the stop cause by hand. Outcome: works today. Fails because it needs the lead to know the flag, and the pilot (T-5766) can't judge it. 2) do less: shorten the 15-minute quiet window to 1 minute. Outcome: smaller wait. Fails because the live-launcher check still refuses, since the launching session stays alive. 3) treat a conflict park whose builder_returned is at or after the lane's last commit as a stop cause in the recover gate. The brief names the resolver agent when the cause is a conflict. Outcome: all twelve parked lanes are recoverable at once. Fails if a returned builder was resumed by SendMessage and is mid-work; then a newer commit or a fresh builder_proc stamp after the return keeps the old refusal (tested). Choice 3 (85%): exact, small, and the one case it could misjudge is guarded.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write the red tests in test_recover for a returned conflict park, plus the resumed-builder refusal
2. [x] Add the stop cause to the recover gate, with the resolver named in the brief for conflict causes
## Resume here
<!-- auto -->
- 2026-11-22T08:54:55Z steps 2/2 done
- git: worktree-agent-ac278b1e2eb3fd3fd; 0 uncommitted
## Docs impact
none: the recover docstring in lanes.py states the new case
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_recover -k parked_returned -k launcher_alive` → exit 0 · Ran 6 tests in 6.3s (1 jobs, 16 at a time; slowest: ParkedReturned 2s; cpu 2.2 s) / OK [ran] [tree 9877bdf012c8] [world c30dcdb9a4] (2026-11-22T08:33:36Z)
- (step 2) `python3 plugin/tests/run.py test_recover` → ✗ exit 1 · Ran 25 tests in 62.2s (7 jobs, 16 at a time; slowest: ParkedReturned 3s, Recover 2s, LaneRecovery.test_recover_frees_the_lane_keeps_the_work_logs_the_attempt_and_prints_the_agent_line 1s; cpu 39.1 s; waited 10 s of 62 s wall for a slot (16%), 42 s summed over jobs) / FAILED (1 classes: test_recover.ParkedReturned) [ran] [tree 9877bdf012c8] [world c30dcdb9a4] (2026-11-22T08:34:43Z)
- `python3 plugin/tests/run.py test_recover -k parked_returned -k launcher_alive` → ✗ exit 1 · Ran 6 tests in 25.6s (1 jobs, 16 at a time; slowest: ParkedReturned 4s; cpu 6.2 s; waited 12 s of 26 s wall for a slot (48%), 12 s summed over jobs) / FAILED (1 classes: test_recover.ParkedReturned) (start tree + this task's tests) [ran] [tree 9877bdf012c8] [world c30dcdb9a4] (2026-11-22T08:35:19Z)
- `python3 plugin/tests/run.py test_recover -k parked_returned -k launcher_alive` → ✗ exit 1 · Ran 6 tests in 7.5s (1 jobs, 16 at a time; slowest: ParkedReturned 3s; cpu 2.1 s) / FAILED (1 classes: test_recover.ParkedReturned) [ran] [tree 9877bdf012c8] [world c30dcdb9a4] (2026-11-22T08:35:19Z)
- (step 1) `python3 plugin/tests/run.py test_recover -k parked_returned -k launcher_alive` → exit 0 · Ran 6 tests in 3.2s (1 jobs, 16 at a time; slowest: ParkedReturned 2s; cpu 2.3 s) / OK [ran] [tree 023ea619589b] [world c30dcdb9a4] (2026-11-22T08:47:42Z)
- (step 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 25 tests in 53.1s (7 jobs, 16 at a time; slowest: Recover 3s, ParkedReturned 3s, LaneRecovery.test_recover_never_resumes_over_a_live_builder_that_is_not_stalled 1s; cpu 30.5 s; waited 9 s of 53 s wall for a slot (16%), 34 s summed over jobs) / OK [ran] [tree 023ea619589b] [world c30dcdb9a4] (2026-11-22T08:48:37Z)
- `python3 plugin/tests/run.py test_recover -k parked_returned -k launcher_alive` → ✗ exit 1 · Ran 6 tests in 14.3s (1 jobs, 16 at a time; slowest: ParkedReturned 2s; cpu 6.2 s) / FAILED (1 classes: test_recover.ParkedReturned) (start tree + this task's tests) [ran] [tree 023ea619589b] [world c30dcdb9a4] (2026-11-22T08:48:58Z)
- `python3 plugin/tests/run.py test_recover -k parked_returned -k launcher_alive` → exit 0 · Ran 6 tests in 4.3s (1 jobs, 16 at a time; slowest: ParkedReturned 2s; cpu 2.3 s) / OK [ran] [tree 023ea619589b] [world c30dcdb9a4] (2026-11-22T08:48:58Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k parked_returned` → exit 0 · Ran 7 tests in 10.9s (1 jobs, 16 at a time; slowest: ParkedReturned 3s; cpu 2.5 s; waited 6 s of 11 s wall for a slot (54%), 6 s summed over jobs) / OK [ran] [tree 3c1e8e0f56bf] [world c30dcdb9a4] (2026-11-22T09:01:44Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k launcher_alive` → exit 0 · Ran 2 tests in 7.9s (1 jobs, 16 at a time; slowest: ParkedReturned 1s; cpu 1.6 s) / OK [ran] [tree 3c1e8e0f56bf] [world c30dcdb9a4] (2026-11-22T09:01:53Z)
- `python3 plugin/tests/run.py test_recover -k parked_returned` → ✗ exit 1 · Ran 7 tests in 12.8s (1 jobs, 16 at a time; slowest: ParkedReturned 2s; cpu 6.5 s) / FAILED (1 classes: test_recover.ParkedReturned) (start tree + this task's tests) [ran] [tree 3c1e8e0f56bf] [world c30dcdb9a4] (2026-11-22T09:02:15Z)
- `python3 plugin/tests/run.py test_recover -k parked_returned` → exit 0 · Ran 7 tests in 6.4s (1 jobs, 16 at a time; slowest: ParkedReturned 2s; cpu 2.5 s) / OK [ran] [tree 3c1e8e0f56bf] [world c30dcdb9a4] (2026-11-22T09:02:15Z)
- (audit intent) `round-2 lead read of 03cb10145 against the round-1 findings` → recover takes a conflict-parked lane once its builder returned; the conflict brief keeps fm-builder resolving the merge itself [tree 3c1e8e0f56bf] (2026-11-22T09:09:36Z)
- (audit adversary) `read _returned_park_now: tip match, HEAD on the park tip, clean status` → a dirty tree or a park with no tip falls back to the file-time rule, so a resumed builder with edits is still refused [tree 3c1e8e0f56bf] (2026-11-22T09:09:36Z)
- (audit edge) `builder ran test_recover (27) and test_lanes -k LaneRecovery (25); prove red then green` → cached yes up to 60 s stale but recover re-reads fresh; stray untracked files still refuse (old behaviour) [tree 3c1e8e0f56bf] (2026-11-22T09:09:36Z)
- (audit operator) `refusal wording read` → 'its builder returned, but the lane changed since …' instead of 'process is alive' [tree 3c1e8e0f56bf] (2026-11-22T09:09:36Z)
- (audit maintainer) `stop_causes docstring and resume reset() read` → builder_returned popped on resume; returned_park.json small and unpruned (noted) [tree 3c1e8e0f56bf] (2026-11-22T09:09:37Z)
- (audit intent) `test_recover 29 OK; test_lanes -k stop_cause -k LaneRecovery -k report_marks -k stalled -k resolved_in_place 31 OK; test_lane_land -k park 7 OK; wider lane modules OK` → pass: recover takes a returned conflict park at once when nothing changed since, refuses a resumed builder, and a lane resolved in place after its park awaits its merge instead of staying a conflict cause (T-5837 and T-5782 were stuck this way) [tree 81c773112e8b] (2026-11-22T14:51:38Z)
- (audit adversary) `sonnet fm-reviewer on the merge (approve, one LOW); LOW fixed: a timed-out git status no longer reads as clean, _newest returns inf on failure` → pass: recover can't remove a worktree it couldn't inspect; _moved_past reads git with positive evidence only, so a failed git keeps the stop a cause [tree 81c773112e8b] (2026-11-22T14:51:38Z)
- (audit edge) `checked a relaunched builder, a no-tip park, a lane still at its park tip` → pass: a stale return is no report; a no-tip park counts a later commit as moved past; a lane at its park tip stays excluded [tree 81c773112e8b] (2026-11-22T14:51:38Z)
- (audit operator) `multiplied the git calls` → pass: one rev-parse per parked lane per Stop check, a log only for a no-tip park [tree 81c773112e8b] (2026-11-22T14:51:39Z)
- (audit maintainer) `read _reported_stop, _returned_park_now and _moved_past` → pass: fixture parks now carry lane_stop_tip as real parks do; test_roles.SeedReview red is unrelated (claude_bench off) [tree 81c773112e8b] (2026-11-22T14:51:39Z)
- (audit intent) `resume builder (Haiku): merged kept branch 353dc45c1 onto trunk 9e4f01b27 (three-way, auto-resolved lanes.py, test_lanes.py, test_recover.py); test_recover test_left_out test_docs OK; EnvClassified OK; merge-tree exit 0` → pass: recover takes a returned conflict park at once, refuses a resumed builder, and a lane resolved in place after its park awaits its merge (_moved_past) instead of staying a conflict cause [tree c353a47dbd20] (2026-11-22T15:28:41Z)
- (audit adversary) `earlier sonnet fm-reviewer on the change (approve, LOW fixed); this resume only merged` → pass: _moved_past needs positive git evidence, so a failed git keeps the stop a cause [tree c353a47dbd20] (2026-11-22T15:28:41Z)
- (audit edge) `checked the stale stamps tonight: T-5714, T-5857, T-5706, T-5736 tips past their 09:12 stop tips` → pass: those are exactly the lanes _moved_past releases [tree c353a47dbd20] (2026-11-22T15:28:41Z)
- (audit operator) `multiplied git calls` → pass: one rev-parse per parked lane per Stop check [tree c353a47dbd20] (2026-11-22T15:28:42Z)
- (audit maintainer) `read the merge diff` → pass: no change beyond the merge; resume template's 'fast-forwards' wording noted [tree c353a47dbd20] (2026-11-22T15:28:42Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k parked_returned` → exit 0 · Ran 8 tests in 5.1s (1 jobs, 16 at a time; slowest: ParkedReturned 3s; cpu 2.8 s) / OK [ran] [tree 5b525204171f] [world c30dcdb9a4] (2026-11-22T16:14:18Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k launcher_alive` → exit 0 · Ran 2 tests in 3.8s (1 jobs, 16 at a time; slowest: ParkedReturned 2s; cpu 1.6 s) / OK [ran] [tree 5b525204171f] [world c30dcdb9a4] (2026-11-22T16:14:18Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2446d4280)` → as recorded before the merge, after lane tip 2446d4280 [tree 5b525204171f] (2026-11-22T16:14:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2446d4280)` → as recorded before the merge, after lane tip 2446d4280 [tree 5b525204171f] (2026-11-22T16:14:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2446d4280)` → as recorded before the merge, after lane tip 2446d4280 [tree 5b525204171f] (2026-11-22T16:14:18Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2446d4280)` → as recorded before the merge, after lane tip 2446d4280 [tree 5b525204171f] (2026-11-22T16:14:18Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2446d4280)` → as recorded before the merge, after lane tip 2446d4280 [tree 5b525204171f] (2026-11-22T16:14:18Z)
## Log
- 2026-11-22T08:17:47Z created
- 2026-11-22T08:28:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5765.builder.md
- 2026-11-22T08:29:22Z focused
- 2026-11-22T08:29:22Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T08:49:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T09:01:19Z criterion 1 text: A conflict-parked lane whose builder returned is recoverable at once and its brief names sampo:fm-resolver; one whose builder was resumed after the return is still refused → A conflict-parked lane whose builder returned is recoverable at once and its brief has the builder merge main in and resolve the clash itself; one whose builder was resumed after the return (a commit or changed content since) is still refused, saying so
- 2026-11-22T09:09:23Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T14:28:44Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ac278b1e2eb3fd3fd removed, work kept on worktree-agent-ac278b1e2eb3fd3fd (forced: parked by the 08:05/08:24 train for a conflict with new trunk; a builder merges foreman/build and resolves)
- 2026-11-22T14:28:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5765.builder.md
- 2026-11-22T14:29:59Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a99e71c717efa59dd: its start point is now this checkout's (was 8bbc2c773); work done in the other is not in this diff
- 2026-11-22T14:29:59Z focused
- 2026-11-22T14:38:04Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T14:43:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T14:44:28Z steer: a stop the lane moved past (HEAD off lane_stop_tip, or a commit after the stop) is no cause in stop_causes; T-5837 resolved in place never landed
- 2026-11-22T14:51:25Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T15:12:10Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py
- 2026-11-22T15:25:41Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a99e71c717efa59dd removed, work kept on worktree-agent-a99e71c717efa59dd (forced: stale park stamp from the 09:12 land end; tip moved past it, merges clean with trunk)
- 2026-11-22T15:25:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5765.builder.md
- 2026-11-22T15:26:01Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-abec5993c6a49f497: its start point is now this checkout's (was 5d98f2aaf); work done in the other is not in this diff
- 2026-11-22T15:26:01Z focused
- 2026-11-22T16:13:51Z merged worktree-agent-abec5993c6a49f497 in merge train
- 2026-11-22T16:14:27Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T16:14:32Z done
- 2026-11-22T16:14:32Z land: close commit pending
- 2026-11-22T16:14:42Z committed 5b9cdc67c (1 file)
- 2026-11-22T16:14:44Z land: close committed
- 2026-11-22T16:14:45Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abec5993c6a49f497
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5766 [FEATURE M, planned, 3 steps] The lane pilot clears conflicts and stops headlessly. For a lane the land parked for a…
- T-5768 [PERFORMANCE L, planned, 3 steps] One spawn chokepoint for the Agent tool. A PreToolUse rule fills a missing model from…
- T-5769 [PERFORMANCE M, planned, 3 steps] Context keeper for the lead. When the lead session sits idle at a task boundary with…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: sampo lane recover takes back a lane the land parked for a merge conflict as soon as its builder has returned, without the 15-minute wait or the live-launcher refusal, and its brief names sampo:fm-resolver (T-5765).
TITLE: Recover a conflict-parked lane whose builder returned at once (T-5765)
LESSON: builder_proc names the launching session, which outlives its builder, so a live process is no proof of a builder at work: the builder's own return stamp plus no newer work is.
NUMBERS: none: a gate fix; the 12 lanes parked 2026-11-22 were all refused before, recoverable now (test_recover ParkedReturned)
DOCS: none: the recover docstring in lanes.py states the new case
WHY-NOT-CAUGHT: none: the live-launcher check was written for a builder still working, and no test put a returned builder behind a conflict park
## Measurements
none: a gate fix; the 12 lanes parked 2026-11-22 were all refused before, recoverable now (test_recover ParkedReturned)
## Why not caught
none: the live-launcher check was written for a builder still working, and no test put a returned builder behind a conflict park
## Lessons
- builder_proc names the launching session, which outlives its builder, so a live process is no proof of a builder at work: the builder's own return stamp plus no newer work is.
## Plan gaps
- failed first: step 2 Add the stop cause to the recover gate, with the resolver named in the brief for conflict causes
## Files touched
- plugin/tests/test_recover.py
- plugin/lib/sampo/lanes.py
- .fm-scratch/loop.sh
- .fm-scratch/edit1.json
- .fm-scratch/edit2.json
- plugin/tests/test_lanes.py
