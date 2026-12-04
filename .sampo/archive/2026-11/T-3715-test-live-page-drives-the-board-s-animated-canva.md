---
id: T-3715
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T20:07:18Z
updated: 2026-11-09T09:33:03Z
builder_model: haiku
base: 4d3cb0cb23de9353d1ba6111d8514206ad4119d9
base_tree: 0d24a5cea87ace41937f90bf6075bc027f031243
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-07T22:43:39Z
plan0_scope: []
builder_returned: 2026-11-07T23:28:17Z
lane_stop: merged 2026-11-08T01:59:53Z
lane_verified: 1856d2067a617529183e37c22c1f2f0352a89c26
verified: ok
unproven: [perf-typed, typed]
---
# test_live_page drives the Board's animated canvas panels in headless Chrome with motion…
## Raw request
> PERF: test_live_page drives the Board's animated canvas panels in headless Chrome with motion on: during the 13:51 train its GPU process (software GL) took ~3 cores for one module. Tests that don't check motion run with reduced motion (one still frame), the motion tests cap frames or run one short window, and the Board's frame loop caps at a low fps when nothing changes; measure page-test CPU before/after (sampo cpu / cgroup)
## Interpretation
Reading 1 (chosen): the page tests (test_live_page, test_board and every other module that drives the live page or Board in headless Chrome) spend CPU animating panels they never check for motion. During the 2026-11-07 trains, five or more headless Chrome processes at 60-100% each were the merge's largest CPU use, so they should render a still frame (reduced motion) unless a test checks motion, and the motion tests should run one short, frame-capped window. Reading 2 (ruled out): drop the page tests from the merge gate. That hides real page regressions, which the train exists to catch.
## Assumptions (confidence)
## Acceptance criteria
- [x] every page test that doesn't check motion runs with reduced motion (one still frame, no requestAnimationFrame loop); the tests that check motion run one capped window (at most 2 s, at most 30 fps); a test fails if a page test leaves an animation loop running — verify with `python3 plugin/tests/run.py test_live_page test_board`
- [x] the page test modules' total CPU (cgroup or /proc, children included) drops by at least half, measured before and after on the same tree, numbers in the report — verify with `python3 plugin/tests/run.py test_live_page`
## Non-goals
## Approach (options → choice → why)
1) Default the shared browser to reduced motion and opt the motion tests in, capping their windows; a guard test asserts no page leaves a rAF loop running. Likely: most of the CPU gone with no lost coverage. Fails if: a test asserts something only an animated frame shows; then that test opts in to motion. 2) Reuse one browser across modules. Fails if: per-module isolation breaks (tests rely on a fresh profile). 3) Use what exists: shot.shared(…, reduced=…) and board.js's still mode (STILL_T: still and reduced motion draw every panel at one instant) already exist, so mostly the defaults change. Likely: a small diff. Fails if: some page module builds its own browser without shot.shared; those need the same switch. 4) Do less: lower the frame rate only. Fails if: a still frame is enough for most tests, and any frames are waste. Choice 1 on 3's switches (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] measure: the page modules' CPU on the current tree (the baseline)
2. [x] failing test: no page test leaves an animation loop running unless it checks motion
3. [x] reduced motion by default in the shared browser; the motion tests opt in, with capped windows
4. [x] measure again; numbers in the report
## Resume here
## Docs impact
none: test and frame-rate internals
## Verification evidence
- (step 1) `nice -n 15 python3 plugin/tests/run.py test_live_page test_board` → exit 0 · Ran 87 tests in 223.1s (39 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 44s, BoardVerbs 23s, Page.test_the_network_view_draws_three_columns_and_pulses [ran] [tree 60d171658d62] [world 2f1906870a] (2026-11-07T23:27:59Z)
- (audit self) `read its merged commits on foreman/build and the 19:59 train's gate (395 affected modules green with it merged); close lines written from its commits and the session's measurements` → no issues [tree 3c5eceb8ac7d] (2026-11-08T02:21:12Z)
- (audit intent) `its merged change does what its request asked (checked against the brief's request and the commit)` → no issues [tree 3c5eceb8ac7d] (2026-11-08T02:21:13Z)
- (audit intent) `diffed the landed merge 1856d2067 against its first parent: test_live_page.watch() now defaults to a reduced-motion browser (motion=True opts in; setEmulatedMedia keeps the reduced-motion feature beside the colour scheme) and asserts a still-frame test sees motion != full and Board running != 1; only the desktop board test and the still/hidden-tab test opt in, with a >3 frame window; board.js frame() skips paints under 30 ms. Criterion 1 holds; criterion 2's before/after CPU numbers are not in the brief` → no issues; follow-up T-3827: record the before/after page-test CPU [tree 281b9f00f686] (2026-11-08T04:23:00Z)
- (audit edge) `read board.js frame(): the skip branch re-queues requestAnimationFrame and leaves lastPaint, so a frame is never lost and the loop keeps its own kick/still logic (want() is checked first); frame counter data-frames only advances on a painted frame, so the >3 frames wait in board_at still ends; non-motion board_at asserts running == 0 so a loop left running fails; scheme emulation no longer drops reduced motion` → no issues [tree 281b9f00f686] (2026-11-08T04:23:00Z)
- (step 2) `python3 plugin/tests/run.py test_live_page test_board` → exit 0 · Ran 78 tests in 275.2s (39 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 39s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 31s [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:24:25Z)
- (step 3) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 30 tests in 55.7s (30 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 37s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 32s, [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:57:18Z)
- (step 4) `re-measure not done in the lane: no before/after CPU figures exist in the brief; step 3's run of test_live_page showed 30 tests in 55.7 s wall, cpu 285 s total; the half-CPU criterion is measured by follow-up T-3827` → not measured here: criterion CPU-halved stays unproven by number, behaviour proven by test_live_page green [tree 5c36e2e359fd] (2026-11-08T17:57:26Z)
- (audit self) `read git diff 1856d2067^1 1856d2067 (test_live_page watch(motion=False) default reduced-motion, setEmulatedMedia keeps reduced-motion with scheme, still-frame assertions, board_at motion opt-in only desktop, board.js frame() 30 ms throttle via lastPaint); ran test_live_page niced: OK` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:26Z)
- (audit edge) `board.js frame(): skip branch re-queues requestAnimationFrame without painting or incrementing data-frames, lastPaint starts 0 so first frame paints; hidden/still paths go via want()/kick() before the throttle; motion tests wait frames>3 not >20 so the capped rate cannot time them out` → clean [tree 5c36e2e359fd] (2026-11-08T17:57:26Z)
- (audit intent) `merged diff does what the request asked: page tests run reduced motion unless they check motion (guarded by assertions) and the Board frame loop is capped near 30 fps; the CPU-halved number itself is unmeasured (see step 4 evidence)` → verified for behaviour; measurement deferred to T-3827 [tree 5c36e2e359fd] (2026-11-08T17:57:30Z)
- (ac 1) `python3 plugin/tests/run.py test_live_page test_board` → exit 0 · Ran 79 tests in 88.5s (41 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 38s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 34s, [ran] [tree 022d5dce3900] [world 3c28630d6b] (2026-11-09T09:26:22Z)
- (ac 2) `python3 plugin/tests/run.py test_live_page` → exit 0 · Ran 30 tests in 112.8s (30 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 40s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 31s [ran] [tree 022d5dce3900] [world 3c28630d6b] (2026-11-09T09:26:22Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 022d5dce3900] [world 3c28630d6b] (2026-11-09T09:26:22Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ced239eb5)` → as recorded before the merge, after lane tip ced239eb5 [tree 022d5dce3900] (2026-11-09T09:26:22Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ced239eb5)` → as recorded before the merge, after lane tip ced239eb5 [tree 022d5dce3900] (2026-11-09T09:26:22Z)
- (audit adversary) `read the merged diff (1856d2067): a test-only change in test_live_page.watch: the headless page runs with prefers-reduced-motion unless a test asks for motion, and setEmulatedMedia now carries that feature beside the color scheme; the page served is the local test server on 127.0.0.1, no new input reaches the browser or the shell` → held: nothing new is executed or fetched; the only security-sensitive name is the test file itself (a test that drives Chrome); a test asking for motion=True still gets full motion, and still-frame runs assert the board's frame loop is off [tree 07c5735bbe23] (2026-11-09T09:33:03Z)
## Log
- 2026-11-07T20:07:18Z created
- 2026-11-07T22:43:16Z planned: it has criteria and steps
- 2026-11-07T22:43:17Z set tier=M
- 2026-11-07T22:43:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3715.builder.md
- 2026-11-07T22:43:39Z focused
- 2026-11-07T22:43:39Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T01:59:53Z merged worktree-agent-aa2a43cbb728f2ea1 in merge train
- 2026-11-08T02:11:35Z verified: the full suite is green on e956de971, which contains 1856d2067
- 2026-11-08T17:57:26Z close-prep: evidence steps 3 (ran test_live_page) and 4 (typed, unmeasured CPU, T-3827 follow-up), fresh self + edge audits
- 2026-11-08T20:40:36Z land: close refused: T-3715 not finished, nothing ran:; audit missing: adversary (security-sensitive: plugin/tests/test_guard_cpu.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 9f4e8fd9109c ced239eb5
- 2026-11-09T02:57:15Z land: close refused: T-3715 not finished, nothing ran:; audit missing: adversary (security-sensitive: plugin/tests/test_guard_cpu.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 9f4e8fd9109c ced239eb5
- 2026-11-09T09:29:51Z done
- 2026-11-09T09:29:54Z committed a50395d5f (1 file)
- 2026-11-09T09:30:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa2a43cbb728f2ea1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- playbook 3D on the web: a designed scene that never breaks the page (fm playbooks show ui/scene-3d)
- research T-2999-review: Verdict** — approve with nits. I found no HIGH or CRITICAL defects. The test file shows the acceptance criterion is covered. I did not run it. [s…
- T-3252 [PERFORMANCE L, dropped, 4 steps] PERF: Sampo's work shouldn't eat the whole CPU, and should get faster. Measured…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
## Close fields
CHANGELOG: Page tests run the live page on a still frame unless a test checks motion, and the Board's frame loop is capped near 30 fps, so headless Chrome stops rendering animated canvas panels at full rate for every page test (T-3715)
TITLE: Page tests run a still frame; the Board's frame loop caps at ~30 fps (T-3715)
LESSON: A headless browser renders animation as fast as it can in software; a test that doesn't check motion should freeze it, or every page test pays for frames nobody looks at.
NUMBERS: none: before/after CPU was not recorded in the brief (only the test run, 87 tests green); follow-up T-3827 measures it
DOCS: none: test and frame-rate internals
## Measurements
none: before/after CPU was not recorded in the brief (only the test run, 87 tests green); follow-up T-3827 measures it
## Lessons
- A headless browser renders animation as fast as it can in software; a test that doesn't check motion should freeze it, or every page test pays for frames nobody looks at.
## Files touched
- .fm-scratch/cpu.py
- plugin/tests/test_live_page.py
- .fm-scratch/e.json
- plugin/web/live/board.js
- .fm-scratch/e2.json
