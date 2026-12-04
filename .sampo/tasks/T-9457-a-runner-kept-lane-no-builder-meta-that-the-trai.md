---
id: T-9457
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:01:57Z
updated: 2026-12-03T19:02:11Z
asked: derived
builder: 2026-12-03T18:29:02Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-73
lane_branch: worktree-wf_9d2a4fda-4f5-73
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T18:44:15Z
plan0_scope: []
lane_started: 2026-12-03T18:44:36Z
reviewed_tip: 757b313709984971a4fd873dac12c3d9664e2974
ptier: normal
ptier_why: claimed M; 149 changed lines
accepted_tip: 757b313709984971a4fd873dac12c3d9664e2974
accepted_at: 1796324531.3
---
# A runner-kept lane (no builder meta) that the train parks for its own red class has no…
## Raw request
> FIX: a runner-kept lane (no builder meta) that the train parks for its own red class has no fix path: fm lane fixes/recover/resume/brief all refuse (no builder on record), stop_causes skips it, the pilot tick resolves only uncommitted/merge_conflict/changes_asked, an isolated fm-fixer is refused (task held by the lane) and a lane-dir fixer is refused by the isolation hook. Seen on T-8419 (red VerifyCommandGaps + RecoveryLadder) 2026-12-01; the lead fixed it by hand in the lane. Done when: a red_after_merge park on a runner lane starts a pilot fix round (or fm lane fixes prints a launch line) :: python3 plugin/tests/run.py test_lanes -k RunnerLaneRedPark
## Interpretation
Reading 1 (chosen): a lane the queue runner kept (no builder stamp on its brief, builder meta popped) that the train parks for its own red (lane_stop refused, postmerge_red set) has no route a person or the lead can take: fm lane resume refuses unless the lane is a blocked machine cap (_unowned), fm lane recover and fixes refuse for want of a builder, and stop_causes needs a builder. The fix is one lead-facing route: fm lane resume (and recover, which points to it) takes such a parked lane back with the park's red classes and findings carried, the same way T-8072 did for a capped lane. Reading 2 (ruled out): teach the lane pilot's tick to fix a runner lane's red itself; ruled out because the queue runner already resumes such a lane through resume_cause and _kept_lanes (T-7110, test_ParkedResume_a_refused_land_names_its_red_classes_in_the_prompt), so the pilot would race the runner, and the gap is only that nothing a person runs reaches it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A brief with no builder meta whose lane the land parked refused with postmerge_red (nothing in the lane, no pilot) is taken back by fm lane resume with the red classes in the new builder brief, and fm lane recover and fm lane fixes name that route instead of refusing with no builder — verify with `python3 plugin/tests/run.py test_lanes -k RunnerLaneRedPark`
- [ ] A parked runner lane that a process stands in, a live pilot holds, a person blocked, or a guard parked is still refused and kept — verify with `python3 plugin/tests/run.py test_lanes -k RunnerLaneRedPark`
## Non-goals
## Approach (options → choice → why)
Option 1: add lanes._parked_free(p, b) (no builder meta, open task, resume_cause(p, b) non-empty, a land park, nothing holding the lane) and let fm lane resume take it (resume(..., unowned=True), which already rechecks cwds just before removal); fm lane recover on a builder-less lane calls the same path; fm lane fixes names fm lane resume in its refusal; likely outcome: the T-8419 case is one command, no hand fix in the lane. Option 2: use-what-exists: only point the existing refusal texts at the queue runner (sampo run takes parked lanes back); likely outcome: a message, but nothing starts a fix when the runner is not running, so the lane sits as it did. Option 3: do-less: document that the lead fixes by hand in the lane; fails if: the same lane parks again (it did on T-8419) and every park costs the lead a hand fix. Option 4: put runner-kept lanes into stop_causes so recover --all and the sweep launch them; fails if: stop_causes keys on builder and builder_proc liveness, and a runner lane has neither, so the sweep would race the queue runner that resumes the same lane (two builders in one lane). Choice 1 (75%): smallest change that reuses resume's unowned guards (no live pilot, no process in the lane, ignored files refused) and the T-7110 resume_cause.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py; past FIXes T-10000, T-5906, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [ ] Failing tests (class RunnerLaneRedPark in plugin/tests/test_lanes.py, near ResumeUnowned): a builder-less lane parked refused with postmerge_red resumes with its red classes carried; a process in the lane, a live pilot, a person block and a guard park are refused and the lane kept
2. [x] lanes.py: add _parked_free (no builder, open, resume_cause non-empty, not guard or lease) and let the resume action and recover on a builder-less lane use resume(unowned=True) for it; reword fixes' and recover's no-builder refusals to name fm lane resume when it applies
3. [ ] Run test_lanes, test_serve and the affected gates; CHANGELOG line  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RunnerLaneRedPark` → ✗ exit 1 · run.py: no test matches test_lanes with -k RunnerLaneRedPark [ran] [world c30dcdb9a4] (2026-12-03T18:28:50Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k RunnerLaneRedPark` → ✗ exit 1 · run.py: no test matches test_lanes with -k RunnerLaneRedPark [ran] [world c30dcdb9a4] (2026-12-03T18:28:50Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_lanes -k RunnerLaneRedPark` → ✗ exit 1 · Ran 10 tests in 11.4s (1 jobs, 16 at a time; slowest: RunnerLaneRedPark 3s; cpu 7.6 s) / FAILED (1 classes: test_lanes.RunnerLaneRedPark) [ran] [tree b3f03336ace2] [world c30dcdb9a4] (2026-12-03T18:46:12Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_lanes -k RunnerLaneRedPark` → ✗ exit 1 · Ran 10 tests in 11.4s (1 jobs, 16 at a time; slowest: RunnerLaneRedPark 3s; cpu 7.6 s) / FAILED (1 classes: test_lanes.RunnerLaneRedPark) [ran] [tree b3f03336ace2] [world c30dcdb9a4] (2026-12-03T18:46:12Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_lanes -k RunnerLaneRedPark` → exit 0 · Ran 10 tests in 4.8s (1 jobs, 16 at a time; slowest: RunnerLaneRedPark 3s; cpu 3.8 s) / OK [ran] [tree da63f5479b29] [world c30dcdb9a4] (2026-12-03T18:46:43Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_lanes -k RunnerLaneRedPark` → exit 0 · Ran 10 tests in 4.8s (1 jobs, 16 at a time; slowest: RunnerLaneRedPark 3s; cpu 3.8 s) / OK [ran] [tree da63f5479b29] [world c30dcdb9a4] (2026-12-03T18:46:43Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_lanes -k RunnerLaneRedPark` → exit 0 · Ran 10 tests in 4.8s (1 jobs, 16 at a time; slowest: RunnerLaneRedPark 3s; cpu 3.8 s) / OK [ran] [tree da63f5479b29] [world c30dcdb9a4] (2026-12-03T18:46:43Z)
- (audit intent) `builder self-review at tip 757b313709; lead check: trunk merged (already up to date), criteria re-run in the lane` → nice -n 15 test_lanes -k RunnerLaneRedPark: Ran 10, OK; fm lane resume/recover/fixes route to the take-back as the criteria say [tree da63f5479b29] (2026-12-03T19:02:01Z)
- (audit adversary) `builder self-review at tip 757b313709; lead check: trunk merged, criteria re-run in the lane` → read lanes.py diff: _parked_free fails closed (builder meta, blocked/dropped, non conflict/refused stop, live or unknown builder proc, live pilot, unread cwds all refuse); no guard/consent code touched; no secfindings section for T-9457 [tree da63f5479b29] (2026-12-03T19:02:01Z)
- (audit edge) `builder self-review at tip 757b313709; lead check: trunk merged, criteria re-run in the lane` → RunnerLaneRedPark covers process in lane, live pilot, person block, guard park refused and kept; done-task reopen and recover paths pass (10 OK) [tree da63f5479b29] (2026-12-03T19:02:02Z)
## Log
- 2026-12-01T15:01:57Z created
- 2026-12-01T15:02:06Z set priority=urgent
- 2026-12-03T18:29:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9457.builder.md
- 2026-12-03T18:44:15Z focused
- 2026-12-03T18:44:15Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T18:44:30Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8403 [FIX M, active, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a lock…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
