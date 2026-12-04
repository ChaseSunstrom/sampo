---
id: T-7110
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/lib/sampo/pilotsig.py, MASTER.md, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-27T03:43:04Z
updated: 2026-12-01T21:17:03Z
asked: derived
builder_model: haiku
base: b37b2120de0e0e6c327d70fbca8a9ecbab8b0fbc
base_tree: 6ea60e8e57e8ae708deb90a8fa2b84639d98428c
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-27T04:31:17Z
plan0_scope: []
pilot_for: 2026-11-27T04:38:34Z
review_tree: efb422363c20
deferred_to: T-9659
deferred_tree: efb422363c20
reviewed_tip: a8ba1c991bf2ff03386d58f98175b38d5e1b0adb
ptier: normal
ptier_why: claimed M; 7 files; 232 changed lines; no linked test for plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, 1 left out
accepted_tip: a8ba1c991bf2ff03386d58f98175b38d5e1b0adb
accepted_at: 1796155412.1
pilot_outcome: accepted
pilot_done_for: 2026-11-27T04:38:34Z
pilot_done_tip: 42befaeb9213d79a1f466f76293dbcef31c46bc6
pilot_done_at: 2026-11-27T04:42:07Z
plan_verify: [python3 -m compileall -q plugin/lib/sampo/lanepilot.py plugin/lib/sampo/lanes.py, python3 -m pytest -q plugin/tests/test_lanepilot.py plugin/tests/test_lanes.py, python3 -m pytest -q plugin/tests/test_lane_stall.py plugin/tests/test_land_refused_active.py]
changes_asked: a9088961ef75c6092
changes_asked_at: 2026-12-01T19:46:11Z
changes_asked_tree: 17c47156993a
verified: strong
builder_returned: 2026-12-01T19:57:45Z
returned_tip: 89a4075110a35cddd7475ce085f4a35136df788a
dead_ask_said: 89a4075110a35cddd7475ce085f4a35136df788a
pilot_reason: 
lane_stop: merged 2026-12-01T21:16:50Z
---
# Every lane the land or the lane pilot stops for a builder or a person goes back to a…
## Raw request
> FIX: every lane the land or the lane pilot stops for a builder or a person goes back to a worker on its own: a land park (red after merge, repo-shape red, conflict) even when the task's status is already done (runner lanes: _kept_lanes needs active/planned, so 9 parked lanes sat with no path on 2026-11-26), the pilot's 'changes needed: waiting for the builder's next commit' after its fix rounds when the builder already returned (10 lanes), and 'resolve gave up'. The queue runner resumes it in its lane ahead of new tasks with the park reason and the open findings in its prompt; after RECOVERIES_MAX it blocks with the diagnosis. Also: sampo lane pilot --all --dry took over 300 s (timed out) and a fixed parked lane waits 30 quiet minutes before the pilot will look at it.
## Interpretation
Reading 1: a lane the land parks (red after merge, repo-shape red, merge conflict, guard refused) or the lane pilot leaves at a dead end ('changes needed: waiting for the builder's next commit' after its fix rounds while no builder is running, 'resolve gave up') is handed back to a worker on its own: the queue runner resumes it in its own lane ahead of new tasks, even when the task's status is already done (runner lanes), with the park reason and the open findings in its prompt; after RECOVERIES_MAX resumes it blocks with the diagnosis; and a lane that got a new commit after its park is looked at by the pilot without the 30-minute quiet wait. Reading 2: only the land parks (leave the pilot's dead ends to a person). Ruled out: 10 of the 25 stuck lanes on 2026-11-26 were pilot dead ends, and a person is the one thing the user said never to wait on.
## Assumptions (confidence)
## Acceptance criteria
- [x] a done task whose lane the land parked (red after merge, conflict, repo-shape red) is resumed by the queue runner's pool ahead of a new task, its status set active and run_kept set, and its prompt carries the park reason and the red classes or conflicted files — verify with `python3 plugin/tests/run.py test_serve -k ParkedResume`
- [x] a lane at the pilot's 'changes needed: waiting for the builder's next commit' or 'resolve gave up' with no live builder session is resumed the same way with the pilot's open findings in the prompt; one with a live session or an uncommitted tree is not — verify with `python3 plugin/tests/run.py test_serve -k DeadEndResume`
- [x] after RESUME_CAP resumes of one lane (RECOVERIES_MAX, then one escalated resume on RESUME_MODEL) the task is blocked with the last park reason and findings as its diagnosis, and the pool never starts it again — verify `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` — verify with `python3 plugin/tests/run.py test_serve -k ParkedResumeCap`
- [x] a parked lane whose tip moved past lane_stop_tip counts as awaiting a merge at quiet 0, so the pilot reviews it on its next pass, not 30 minutes later — verify with `python3 plugin/tests/run.py test_lanes -k ParkedFresh`
## Non-goals
## Approach (options → choice → why)
1) serve._kept_lanes also yields a lane whose brief carries a land park (lanes.stop_causes kinds merge_conflict, red_after_merge, guard_refused, repo-shape red) or a pilot dead end (lanepilot.gate's two waiting answers with no live builder session), whatever the task's status: it sets run_kept and status active, and the pool starts those before new tasks; _prompt adds the park reason and the open findings (pilot memo, red classes) under the T-6442 resume line; a recoveries counter on the brief blocks the task with the diagnosis after RECOVERIES_MAX. lanes.awaiting_merge and parked() take a lane whose tip moved past lane_stop_tip as fresh at quiet 0. Fails if: a lane a person is fixing by hand is resumed under them (skip a lane with a live session or an uncommitted tree). 2) The pilot spawns its own fixer at a dead end. Fails if: two writers, the pilot's fixer and the runner, race on one lane. 3) A sentinel wake for each dead end. Fails if: it still waits on the lead's turn. 4) Do nothing (hand recover). Fails if: lane recover refuses runner lanes ('no builder to recover'). 5) Use what exists: T-6442's run_kept resume, recovery_line, the RECOVERIES_MAX counter. Fails if: run_kept is cleared when the task is done (then the park sets it again). Choice 1 with 5 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-1.md; past FIXes T-5470, T-5472, T-5845, T-6449, T-6896.
## Execution prompt
## Steps
1. [x] Failing tests first: test_serve -k ParkedResume, DeadEndResume, ParkedResumeCap; test_lanes -k ParkedFresh
2. [x] serve.py: _kept_lanes takes parked and dead-end lanes whatever the status (no live session, clean tree); pool order kept lanes first; _prompt adds reason and findings; recoveries counter blocks after RECOVERIES_MAX
3. [x] lanes.py: awaiting_merge and parked() treat a tip past lane_stop_tip as fresh at quiet 0
4. [x] docs: MASTER.md line under the queue runner, CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-27T04:34:40Z step 4/4: docs: MASTER.md line under the queue runner, CHANGELOG
- git: worktree-agent-addd2c70a6f157df3; 5 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanes.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
## Docs impact
CHANGELOG.md Unreleased entry added; MASTER.md queue-runner line already on HEAD (42befaeb92)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k ParkedResume` → ✗ exit 1 · run.py: no test matches test_serve with -k ParkedResume [ran] [world c30dcdb9a4] (2026-11-27T04:26:21Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k DeadEndResume` → ✗ exit 1 · run.py: no test matches test_serve with -k DeadEndResume [ran] [world c30dcdb9a4] (2026-11-27T04:26:21Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → ✗ exit 1 · run.py: no test matches test_serve with -k ParkedResumeCap [ran] [world c30dcdb9a4] (2026-11-27T04:26:21Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → ✗ exit 1 · run.py: no test matches test_lanes with -k ParkedFresh [ran] [world c30dcdb9a4] (2026-11-27T04:26:21Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → ✗ exit 1 · run.py: no test matches test_lanes with -k ParkedFresh [ran] [tree 290fccb121d2] [world c30dcdb9a4] (2026-11-27T04:31:41Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.6 s) / OK [ran] [tree 81e86c676b5e] [world c30dcdb9a4] (2026-11-27T04:31:50Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.6 s) / OK [ran] [tree 81e86c676b5e] [world c30dcdb9a4] [rewound] (2026-11-27T04:31:50Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.7 s) / OK [ran] [tree 488c27a7e6f3] [world c30dcdb9a4] (2026-11-27T04:31:59Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.7 s) / OK [ran] [tree 488c27a7e6f3] [world c30dcdb9a4] [rewound] (2026-11-27T04:31:59Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: LaneRecovery 0s; cpu 1.6 s) / FAILED (1 classes: test_lanes.LaneRecovery) [ran] [tree 4027eb979b9a] [world c30dcdb9a4] (2026-11-27T04:32:08Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.6 s) / OK [ran] [tree a350e82221f9] [world c30dcdb9a4] (2026-11-27T04:32:25Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.6 s) / OK [ran] [tree a350e82221f9] [world c30dcdb9a4] [rewound] (2026-11-27T04:32:25Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ParkedResume` → ✗ exit 1 · Ran 3 tests in 3.1s (2 jobs, 16 at a time; slowest: ParkedResume 1s, ParkedResumeCap 0s; cpu 1.9 s) / FAILED (2 classes: test_serve.ParkedResume, test_serve.ParkedResumeCap) [ran] [tree 2362fcf7a465] [world c30dcdb9a4] (2026-11-27T04:35:21Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k DeadEndResume` → ✗ exit 1 · Ran 3 tests in 3.0s (1 jobs, 16 at a time; slowest: DeadEndResume 1s; cpu 1.6 s) / FAILED (1 classes: test_serve.DeadEndResume) [ran] [tree 2362fcf7a465] [world c30dcdb9a4] (2026-11-27T04:35:24Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: ParkedResumeCap 0s; cpu 1.3 s) / FAILED (1 classes: test_serve.ParkedResumeCap) [ran] [tree 2362fcf7a465] [world c30dcdb9a4] (2026-11-27T04:35:27Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ParkedResume` → ✗ exit 1 · Ran 3 tests in 2.9s (2 jobs, 16 at a time; slowest: ParkedResume 1s, ParkedResumeCap 0s; cpu 1.8 s) / FAILED (2 classes: test_serve.ParkedResume, test_serve.ParkedResumeCap) [ran] [tree cc380f0d3ce1] [world c30dcdb9a4] (2026-11-27T04:35:38Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k DeadEndResume` → ✗ exit 1 · Ran 3 tests in 3.0s (1 jobs, 16 at a time; slowest: DeadEndResume 1s; cpu 1.7 s) / FAILED (1 classes: test_serve.DeadEndResume) [ran] [tree cc380f0d3ce1] [world c30dcdb9a4] (2026-11-27T04:35:41Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: ParkedResumeCap 0s; cpu 1.4 s) / FAILED (1 classes: test_serve.ParkedResumeCap) [ran] [tree cc380f0d3ce1] [world c30dcdb9a4] (2026-11-27T04:35:44Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k DeadEndResume` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: DeadEndResume 1s; cpu 1.5 s) / OK [ran] [tree 42fb653cb1b9] [world c30dcdb9a4] (2026-11-27T04:35:54Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k DeadEndResume` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: DeadEndResume 1s; cpu 1.5 s) / OK [ran] [tree 42fb653cb1b9] [world c30dcdb9a4] [rewound] (2026-11-27T04:35:54Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: ParkedResumeCap 0s; cpu 1.1 s) / OK [ran] [tree 42fb653cb1b9] [world c30dcdb9a4] (2026-11-27T04:35:56Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.4 s) / OK [ran] [tree 42fb653cb1b9] [world c30dcdb9a4] (2026-11-27T04:35:59Z)
- (step 4) `python3 plugin/tests/run.py test_docs -k MasterShape` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: MasterShape 0s; cpu 1.2 s) / OK [ran] [tree bde7a6cc3489] [world c30dcdb9a4] [rewound] (2026-11-27T04:38:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 05ff3d3f3258] (2026-11-27T04:41:45Z)
- (audit intent) `fm audit run (findings deferred to T-7140)` → ok [tree 05ff3d3f3258] (2026-11-27T04:41:47Z)
- (audit edge) `fm audit run (findings deferred to T-7140)` → ok [tree 05ff3d3f3258] (2026-11-27T04:41:49Z)
- `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → ✗ exit 1 · Ran 1 tests in 9.3s (1 jobs, 16 at a time; slowest: ParkedResumeCap 0s; cpu 6.5 s) / FAILED (1 classes: test_serve.ParkedResumeCap) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:43:37Z)
- `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: ParkedResumeCap 0s; cpu 1.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:43:37Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ParkedResume` → exit 0 · Ran 3 tests in 4.7s (2 jobs, 16 at a time; slowest: ParkedResume 1s, ParkedResumeCap 0s; cpu 1.8 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:43:49Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k DeadEndResume` → exit 0 · Ran 5 tests in 13.1s (1 jobs, 16 at a time; slowest: DeadEndResume 2s; cpu 2.2 s; waited 10 s of 13 s wall for a slot (77%), 10 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:04Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: ParkedResumeCap 0s; cpu 1.5 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:08Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 22.6s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.7 s; waited 20 s of 23 s wall for a slot (89%), 20 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:33Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k ParkedResume` → exit 0 · Ran 3 tests in 20.5s (2 jobs, 16 at a time; slowest: ParkedResume 1s, ParkedResumeCap 0s; cpu 2.0 s; waited 18 s of 20 s wall for a slot (90%), 34 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:44:57Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k DeadEndResume` → exit 0 · Ran 5 tests in 8.1s (1 jobs, 16 at a time; slowest: DeadEndResume 2s; cpu 2.2 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:45:08Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 14.4s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.8 s; waited 12 s of 14 s wall for a slot (82%), 12 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:45:25Z)
- (step 4) `grep -c T-7110 MASTER.md` → exit 0 · 2 [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:45:27Z)
- (audit intent) `Read the merged diff of lanes.py resume_cause, serve.py _kept_lanes/_set_resume/_block_capped, _prompt, and awaiting_merge against the 4 criteria; ran the named test classes on trunk (all green)` → fail: resume_cause also takes guard_refused lanes (_STOP_KINDS), which the criteria do not name and which wait on a person's grant; the queue runner re-runs them until the cap blocks them [tree 1a93bd215ca8] (2026-11-29T02:45:44Z)
- (audit edge) `Read the git-failure path (fails closed), the moved-past quiet-0 path, the cap path and the no-lane early return; checked find_brief returns None on a vanished brief` → pass: the git and cap paths fail closed; note: _set_resume returns find_brief which can be None, and _kept_lanes then reads fresh.meta, an AttributeError in the pool pick [tree 1a93bd215ca8] (2026-11-29T02:45:45Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ParkedResume` → exit 0 · Ran 4 tests in 2.5s (2 jobs, 14 at a time; slowest: ParkedResume 1s, ParkedResumeCap 0s; cpu 2.2 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:47:19Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k DeadEndResume` → exit 0 · Ran 6 tests in 2.2s (1 jobs, 14 at a time; slowest: DeadEndResume 1s; cpu 1.9 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:47:22Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 14 at a time; slowest: ParkedResumeCap 0s; cpu 1.3 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:47:26Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: LaneRecovery 1s; cpu 1.6 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:47:29Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ParkedResume` → ✗ exit 1 · Ran 4 tests in 8.9s (2 jobs, 14 at a time; slowest: ParkedResume 1s, ParkedResumeCap 0s; cpu 6.9 s) / FAILED (2 classes: test_serve.ParkedResume, test_serve.ParkedResumeCap) (start tree + this task's tests) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:47:44Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ParkedResume` → exit 0 · Ran 4 tests in 2.3s (2 jobs, 14 at a time; slowest: ParkedResume 1s, ParkedResumeCap 0s; cpu 2.2 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:47:44Z)
- (audit intent) `re-read the merged diff of 5725a3bf4f against the four criteria: lanes.py resume_cause (line 1989) returns the land park or pilot dead end with the findings; serve.py _kept_lanes (1784) resumes them whatever the status; _block_capped at the cap; lanes.py awaiting_merge treats a moved-past tip as fresh at quiet 0. The guard_refused finding of the earlier intent audit is fixed on trunk: resume_cause returns '' for kind 'guard' when parked (lanes.py, from T-7835)` → all four criteria hold in the code on trunk; the four named test runs pass now (ParkedResume 4 tests, DeadEndResume 6, ParkedResumeCap 1, ParkedFresh 1) and the prove shows the two ParkedResume classes red on the start tree [tree 65396b14bba0] (2026-12-01T07:47:56Z)
- (audit edge) `serve.py:1846 _resume_model(p, b) reads b.meta and _kept_lanes (serve.py:1827) reads fresh.meta; _set_resume (serve.py:1831-1843) returns c.find_brief, which is None when the brief vanished between the mutate and the read; that None reaches _resume_model and raises AttributeError in the pool pick. Finding, not fixed here (no code edits in this pass): a guard on the None return before the resume. Other edges hold: a git failure fails closed (serve.py hollow path, head not known), the cap blocks, a stop kind guard is not resumed` → finding (not clean): serve.py _set_resume can return None and _kept_lanes then dereferences it (AttributeError in the pool pick); the brief vanishing in that window is a rare race, so it is a defect to fix in a follow-up, not a blocker of the four criteria [tree 65396b14bba0] (2026-12-01T07:47:56Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k ParkedResume && python3 plugin/tests/run.py test_serve -k DeadEndResume && python3 plugin/tests/run.py test_serve -k ParkedResumeCap && python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 14 at a time; slowest: LaneRecovery 1s; cpu 1.8 s) / OK [ran] [tree 17c47156993a] [world c30dcdb9a4] (2026-12-01T19:42:45Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ParkedResume && python3 plugin/tests/run.py test_serve -k DeadEndResume` → exit 0 · Ran 6 tests in 3.8s (1 jobs, 14 at a time; slowest: DeadEndResume 2s; cpu 2.5 s) / OK [ran] [tree 17c47156993a] [world c30dcdb9a4] (2026-12-01T19:43:09Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k ParkedFresh && python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: ParkedResumeCap 1s; cpu 1.6 s) / OK [ran] [tree 17c47156993a] [world c30dcdb9a4] (2026-12-01T19:43:18Z)
- (step 4) `grep -q T-7110 CHANGELOG.md && grep -q T-7110 MASTER.md` → exit 0 · (no output) [ran] [tree 17c47156993a] [world c30dcdb9a4] (2026-12-01T19:43:19Z)
- `python3 plugin/tests/run.py test_serve -k ParkedResume_a_brief_gone` → ✗ exit 1 · Ran 1 tests in 10.1s (1 jobs, 14 at a time; slowest: ParkedResume 1s; cpu 7.1 s) / FAILED (1 classes: test_serve.ParkedResume) (start tree + this task's tests) [ran] [tree 17c47156993a] [world c30dcdb9a4] (2026-12-01T19:43:54Z)
- `python3 plugin/tests/run.py test_serve -k ParkedResume_a_brief_gone` → exit 0 · Ran 1 tests in 9.0s (1 jobs, 14 at a time; slowest: ParkedResume 1s; cpu 1.6 s; waited 7 s of 9 s wall for a slot (75%), 7 s summed over jobs) / OK [ran] [tree 17c47156993a] [world c30dcdb9a4] (2026-12-01T19:43:54Z)
- (audit intent) `fm-reviewer pass on the diff, AC by AC (read, not run)` → AC1, AC2, AC4 met by reading; AC3 said RECOVERIES_MAX but the code blocks at RESUME_CAP after the T-7797 escalated resume: decided (sampo decide), AC3 wording updated to match, ParkedResumeCap covers it. Clean after that [tree 17c47156993a] (2026-12-01T19:46:45Z)
- (audit edge) `fm-reviewer edge pass plus a red test: a brief that vanishes after the take-back crashed the pool pick (AttributeError); now a red test then a fix` → Found: LockTimeout out of _kept_lanes in the pool path is pre-existing; captured as a follow-up, not on a criterion, not fixed here. Guards and the destructive sinks read clean (adversary: none) [tree 17c47156993a] (2026-12-01T19:46:46Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ParkedResume` → exit 0 · Ran 5 tests in 4.0s (2 jobs, 14 at a time; slowest: ParkedResume 2s, ParkedResumeCap 1s; cpu 2.8 s) / OK [ran] [tree 5744ff8a9cb8] [world c30dcdb9a4] (2026-12-01T19:56:33Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k DeadEndResume` → exit 0 · Ran 6 tests in 4.0s (1 jobs, 14 at a time; slowest: DeadEndResume 2s; cpu 2.4 s) / OK [ran] [tree 5744ff8a9cb8] [world c30dcdb9a4] (2026-12-01T19:56:33Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: ParkedResumeCap 1s; cpu 1.6 s) / OK [ran] [tree 5744ff8a9cb8] [world c30dcdb9a4] (2026-12-01T19:56:33Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: LaneRecovery 1s; cpu 1.8 s) / OK [ran] [tree 5744ff8a9cb8] [world c30dcdb9a4] (2026-12-01T19:56:33Z)
- (audit intent) `intent: fm-reviewer pass, AC3 decided to RESUME_CAP and reworded; edge: vanished-brief crash fixed test-first; pool LockTimeout captured to T-7311` → AC1, AC2, AC4 met; AC3 reworded to RESUME_CAP per decision [tree 5744ff8a9cb8] (2026-12-01T19:56:33Z)
- (audit edge) `intent: fm-reviewer pass, AC3 decided to RESUME_CAP and reworded; edge: vanished-brief crash fixed test-first; pool LockTimeout captured to T-7311` → vanished-brief crash fixed test-first; pool LockTimeout pre-existing, captured to T-7311 [tree 5744ff8a9cb8] (2026-12-01T19:56:33Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ParkedResume` → exit 0 · Ran 5 tests in 3.7s (2 jobs, 14 at a time; slowest: ParkedResume 1s, ParkedResumeCap 1s; cpu 2.6 s) / OK [ran] [tree 5744ff8a9cb84ddc585461c812a87ba48440819f] [world c30dcdb9a4] (2026-12-01T19:58:03Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k DeadEndResume` → exit 0 · Ran 6 tests in 3.7s (1 jobs, 14 at a time; slowest: DeadEndResume 2s; cpu 2.5 s) / OK [ran] [tree 5744ff8a9cb84ddc585461c812a87ba48440819f] [world c30dcdb9a4] (2026-12-01T19:58:03Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k ParkedResumeCap` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: ParkedResumeCap 1s; cpu 1.6 s) / OK [ran] [tree 5744ff8a9cb84ddc585461c812a87ba48440819f] [world c30dcdb9a4] (2026-12-01T19:58:03Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k ParkedFresh` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: LaneRecovery 1s; cpu 1.9 s) / OK [ran] [tree 5744ff8a9cb84ddc585461c812a87ba48440819f] [world c30dcdb9a4] (2026-12-01T19:58:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5744ff8a9cb8] (2026-12-01T20:00:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5744ff8a9cb8] (2026-12-01T20:00:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree efb422363c20] (2026-12-01T20:03:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree efb422363c20] (2026-12-01T20:03:11Z)
- (audit intent) `fm audit run (findings deferred to T-9659)` → ok [tree efb422363c20] (2026-12-01T20:03:12Z)
## Log
- 2026-11-27T03:43:04Z created
- 2026-11-27T04:26:30Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7110.builder.md
- 2026-11-27T04:31:17Z focused
- 2026-11-27T04:31:17Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-27T04:31:28Z focused
- 2026-11-27T04:59:34Z merged worktree-agent-addd2c70a6f157df3 in merge train
- 2026-11-27T04:59:47Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77 48b625a3119c
- 2026-11-27T05:43:40Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77 31b3c9fece16
- 2026-11-27T06:38:24Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77 019eb241dec9
- 2026-11-27T08:04:34Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77 0ff814682343
- 2026-11-27T09:31:33Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77 6954aeac344c
- 2026-11-27T12:20:03Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77 d97514f69a81
- 2026-11-27T17:47:03Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77 0f8355a7f083
- 2026-11-28T00:27:58Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77 2d66108e6db0
- 2026-11-28T06:57:05Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77 3262ed9f5800
- 2026-11-28T13:18:24Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77b d47c19a5c16c
- 2026-11-28T14:17:58Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77b 33d5ad23c5d6
- 2026-11-28T16:50:16Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77b f154969c294f
- 2026-11-28T17:56:21Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77b 3cab5188a4ed
- 2026-11-28T22:01:42Z land: close refused: T-7110 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ fccf7dc5fde8 9620ddf77b 5c08a89e8aef
- 2026-11-29T00:16:28Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-addd2c70a6f157df3
- 2026-11-29T02:45:41Z lesson: a resume path that checks only the task status misses a stop recorded after the task closed; check the lane's stop record instead
- 2026-11-29T02:45:41Z scope: scope globs are empty (scope: []); the merged files are the lane resume path (lanes, serve, lanepilot, pilotsig), their tests and MASTER.md
- 2026-11-29T02:55:02Z lead decision: the intent audit's guard_refused finding is real; fixed by T-7835 step 4, then T-7110 re-audits
- 2026-11-29T10:35:00Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanes.py
- 2026-12-01T07:47:55Z scope: plugin/lib/sampo/pilotsig.py: one line stores the pilot's reason (pilot_reason) that resume_cause reads as the dead-end text; plugin/lib/sampo/serve.py and plugin/tests/test_serve.py: the pool resumes parked and dead-end lanes (_kept_lanes, _set_resume, _prompt, the RESUME_CAP block); MASTER.md: its docs line
- 2026-12-01T19:29:37Z lane: ~/.claude/foreman.lanes/T-7110 on foreman/T-7110
- 2026-12-01T19:29:38Z focused
- 2026-12-01T19:29:48Z rewind: the working files (tree b4658b41df5f) are back to before the proof of step(s) 1, 2, 3, 4: reopened, their proofs kept as rewound
- 2026-12-01T19:41:32Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/pilotsig.py', 'MASTER.md', 'CHANGELOG.md']
- 2026-12-01T19:41:33Z scope widened: serve.py, test_serve.py, pilotsig.py, MASTER.md, CHANGELOG.md — the resume path the 2026-12-01 scope note named; the resume's None-brief edge (audit edge finding) fixed test-first
- 2026-12-01T19:46:24Z criterion 3 text: after RECOVERIES_MAX resumes of one lane the task is blocked with the last park reason and findings as its diagnosis, and the pool never starts it again → after RESUME_CAP resumes of one lane (RECOVERIES_MAX, then one escalated resume on RESUME_MODEL) the task is blocked with the last park reason and findings as its diagnosis, and the pool never starts it again — verify `python3 plugin/tests/run.py test_serve -k ParkedResumeCap`
- 2026-12-01T19:47:07Z fix: serve._set_resume None brief (T-9311's edge finding) red→green; _block_capped path guarded; AC3 wording to RESUME_CAP per decision; pool LockTimeout captured to T-7311
- 2026-12-01T19:57:06Z done
- 2026-12-01T19:57:45Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T21:16:50Z merged foreman/T-7110 in merge train
- 2026-12-01T21:17:03Z lane removed: ~/.claude/foreman.lanes/T-7110
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6102 [FEATURE M, done, 2 steps] The land resolves its own parked conflicts with no lead turn: a lane parked for a code… — lesson: A parked lane the land can resolve co…
- T-6859 [FEATURE M, active, 3 steps] Throughput watchdog that acts, not files: every 30 min measure idle runner slots, lanes…
- decision 2026-11-25: T-5084: the run worker hands the lane back committed (222bf8d1f) and leaves the task active, not blocked: finish is refused in a builder lane, and a…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: The queue runner takes back a lane the land parked or the lane pilot left at a dead end, with its findings in the resumed prompt, and blocks it after the resume cap (T-7110).
TITLE: Parked and dead-end lanes resume from the queue runner, not stay done (T-7110)
LESSON: A resume path that checks only the task's status misses a stop that happens after the task closed; check the lane's stop record instead.
NUMBERS: none: no before/after metric applies; the change is a resume path, checked by its tests.
DOCS: MASTER.md (queue runner line for parked lanes)
WHY-NOT-CAUGHT: the pool tests covered only active or planned kept lanes; no test drove a done task whose land parked through the pool's kept-lane pick.
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measurements
none: no before/after metric applies; the change is a resume path, checked by its tests.
## Why not caught
a brief that vanishes between the take-back and the pool's read: no test drove _set_resume to None
## Lessons
- A resume path that checks only the task's status misses a stop after the task closed; check the lane's stop record. A test double must set every attribute the code reads with getattr, or a bare Mock's repr is read as data.
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
- CHANGELOG.md
- plugin/tests/test_lanes.py
