---
id: T-6714
type: FEATURE
tier: M
status: planned
priority: urgent
scope: [.sampo/README.md, plugin/lib/sampo/release.py, plugin/tests/test_ship.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/review_feedback.py, plugin/tests/test_review_feedback.py, plugin/tests/test_scorecard.py, plugin/lib/sampo/scorecard.py, MASTER.md, README.md, docs/map/files-lib-4.md]
depends_on: []
source: user
created: 2026-11-26T01:50:39Z
updated: 2026-12-03T08:29:58Z
asked: derived
batch: [T-4127, T-4413, T-5476, T-5514, T-5926, T-5939, T-6236, T-6470]
inferred_deps: [T-4109]
inferred_why: T-4109: named in its request
plan_verify: [grep -n -i "local model" .sampo/README.md, test -s .sampo/README.md, grep -c "" .sampo/README.md]
builder_model: haiku
lane_branch: foreman/T-6714
base: 231040301a5fd6e1ce95175f0901b10742050a8b
base_tree: 746b533cba6a62046dc90cc6597905a6a54cc425
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T04:02:26Z
plan0_scope: [.sampo/README.md]
review_tree: 071d566dc5aa
changes_asked: a8a2f354e33a8a6f6
changes_asked_at: 2026-11-27T04:18:29Z
changes_asked_tree: 071d566dc5aa
paused_tree: 719cc5dd6b77831a659e151a7cffbf19b501f95f
run_kept: ~/.claude/foreman.lanes/T-6714
parked_tip: 231040301a5fd6e1ce95175f0901b10742050a8b
parked_for: T-9506
---
# Batch: FEATURE!: Sampo's background work runs …; FEATURE: sampo code on a local model fi…; Sampo writes per-repo automa…
## Raw request
> T-4127: FEATURE!: Sampo's background work runs on need and idle, never on the clock: (1) cheap work (classify, the steer pass, the monitor) runs at its event: each message, task close, land; it takes milliseconds; (2) retraining the small heads runs after every ~20 new labelled examples, in the background at nice 19, seconds; (3) heavy work (adapter training, the full model re-score, fm night's jobs) runs in the next idle stretch (low load, no session typing for a few minutes), day or night, with a deadline: overdue means the next idle stretch, never at login; (4) the triggers live in the hooks, so a machine that is only on during the day, or has no systemd (macOS, Windows), behaves the same. Today fm night is a 02:30 systemd timer with Persistent=true (night.py:174): on a machine off at night it catches up at boot, when the user sits down. CONTEXT: the user, 2026-11-10: "why does everything have to be nightly, what if the user only has sessions open during the day and whastever"; T-4105 (weekly re-bench), T-4109 (nightly retrain) and T-4124 (nightly steer pass) were all written clock-first
> T-4413: FEATURE: sampo code on a local model fixes what its function review kept one function at a time, before the plan: for each kept claim (T-4388's review) the model writes one test for the claimed call in the repo's own test file (whole small file back, or skipped past a size cap), Sampo runs it and takes the claim only if it fails now; then the model returns the full new text of that one function, Sampo splices it, runs the new test and the suite, gives one retry with the failure, and puts function and test back if still red; each fix is recorded as red-then-green evidence and the planner is told what is fixed and proven and what was left unproven, so the plan covers only the rest. Why: on run s8-049 the local model fixed 7 of 24 planted bugs and holes in full runs, Sonnet 22, and 23 when given one flagged function at a time with the suite as guard (fix_probe.py, 19 s a repo, 34 calls), but 6 sound functions were rewritten too, which the failing-test-first step is there to stop. Before building: run the probe with and without the test-first step on a seed it has not seen and on scenarios minted from real repos (sampo exam gen --from-repo), count fixed defects and sound functions changed. Build as its own module beside funcreview with one call from smith._plan after _review_first; depends on T-4388 landing. Relates to T-4392.
> T-5476: FEATURE: Sampo writes per-repo automations at fixed points of the loop (a builder returned, a land finished, a test went red, a close was refused, a session started): a step the agent did by hand the same way twice in a repo becomes a hook or script that runs there on its own, proposed from the ledger, tested, and kept only while it saves turns; the agent then only decides
> CONTEXT: the user, 2026-11-21: "how come kith still has a boat load more tasks to complete? same with you? is it spawning a different subagent every time? why is it so slow? etc.?"
> CONTEXT: the user, 2026-11-21: "like can we allow sampo to create automated hooks at certain points in the process of each repo or something? so the agent doesn't need to do as much? and make more things automated? faster, less hallucinations, etc. etc. etc."
> CONTEXT: measured 2026-11-21: foreman made about 105 task ids a day (T-4950 to T-5475 in 5 days) and landed about 82 a day; kith made about 104 a day and landed about 111; queues 323 (foreman) and 94 plus 63 blocked (kith). Each task costs a cold fm-builder (60-80k tokens, 10-20 min), a reviewer, often a second "review fixes" builder, and a serial close that reruns its verify commands.
> T-5514: FEATURE: fewer review fix rounds: (1) measure the fix-round rate (reviews asking for changes / reviews) and its finding classes from audit records; (2) the builder brief carries the project's most frequent review finding classes as a checklist (e.g. check-then-act outside a lock, unsanitised text printed, a regex narrower than its writer, missing tests for a new branch) and a self-review against the reviewer's lenses before its report; (3) the scorecard shows the rate per week so a change is measured. User 2026-11-21: 'and preventing conflicts/fixes that need done'
> T-5926: Left out of T-5605 (Every builder brief and non-builder subagent start names the top 3 fitting calling cards…): No SubagentStart line here: the payload carries no task text, and the repo-fit Cards: line at SubagentStart is T-5611's (its subagent_card_line test also closes this request's second DONE-WHEN). No ledger via tag (T-5613), no ranker change (T-5609), no change to agent definitions in plugin/agents.
> 
> The request asked for this: "DONE-WHEN: the SubagentStart context of a scout or reviewer carries the same line within the 300-character start-line budget :: python3 plugin/tests/run.py test_hooks -k subagent_card_line"
> The plan put it under Non-goals, so T-5605 closed without it. Build it, or drop it on purpose.
> T-5939: red_after_merge recoveries (commits already in HEAD) meet the land backlog bar again after T-5933: key the exemption on the stop cause so they can finish
> T-6236: Ship re-runs the full suite (-j 6, ~10 min at load) after every land while the baseline is known red (refused 00:23, 01:04 on the same 25 classes, 'baseline already open as T-6184'): with an open baseline task, the ship first runs only the last refusal's red classes on the new tip (seconds) and stops there if any is still red; the full suite runs only once they pass
> T-6470: FEATURE: direct-fix lanes. When the lead, a reproducer or a review already knows the exact change, the brief carries it (sampo task new/lane brief --patch FILE, or a fix spec of file+symbol+replacement): Sampo applies it in a lane worktree with no builder agent, runs the red-first test and the criteria's verify, and lands it; only a patch that fails to apply or turns tests red goes to a Haiku builder, which gets the patch and the failure as its start. Also emit such patches from review findings (fixer skipped when the finding names its exact fix). Measure: share of lanes landed with zero builder turns, and dollars per lane
## Interpretation
Reading 1 (chosen): the batch cannot land as eight features in one lane. Three members (T-5514 fix-round rate and brief checklist, T-5939 red_after_merge recoveries past the land backlog bar, T-6236 ship reruns an open baseline's red classes first) are built and tested on the kept branch foreman/T-6714; T-5926 (the Cards: line at scout and reviewer start) is already on trunk since T-5611 landed (test_hooks -k subagent_card_line is green). So this lane's job is to land the three built members: merge trunk into the kept branch, resolve conflicts, rerun each member's own tests, and close them. T-4127 (event-driven background work), T-4413 (local-model function fixer), T-5476 (per-repo automations) and T-6470 (direct-fix lanes) are design-sized features that need their own briefs, a measured baseline and in two cases local-model parity or a file format first; they stay as their own tasks (each blocked with its reason) and are dropped from this lane's criteria. Reading 2 (ruled out): build all eight here in one batch, because the first builder stopped with five members unbuilt and a design pass needed for each. Reading 3 (ruled out): close the batch done on the three members without merging, because the work is only on the kept branch, not on trunk.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5514: the fix-round rate and top findings come from finding and audit events, and a builder brief lists recent MEDIUM+ findings for files in its scope, capped in bytes — verify with `python3 plugin/tests/run.py test_review_feedback`
- [ ] T-5514: the scorecard shows the weekly fix-round rate — verify with `python3 plugin/tests/run.py test_scorecard -k fix_round`
- [ ] T-5939: a red_after_merge recovery whose commits are already in HEAD passes the land backlog bar — verify with `python3 plugin/tests/run.py test_lanes -k backlog`
- [ ] T-6236: with an open baseline task, ship reruns the last refusal's red classes first and the full suite waits for them — verify with `python3 plugin/tests/run.py test_ship -k open_baseline`
## Non-goals
## Approach (options → choice → why)
Option 1: merge foreman/build into the kept branch foreman/T-6714, fix conflicts and the failing test_lanes cases, rerun the three members' tests, land. likely outcome: about 11 files change, conflicts probable in lanes.py and release.py because the base is old, small fixes. Option 2: use-what-exists: cherry-pick only the three members' hunks onto a fresh branch from trunk. likely outcome: same result with more manual hunk work and no benefit, since the WIP commit is one commit. Option 3: do-less: drop the lane and re-file the three members separately. fails if: the built and tested code is thrown away and rebuilt from scratch at full builder cost. Option 4: keep building all eight members in this lane. fails if: T-4127, T-4413, T-5476 and T-6470 each need a design decision (scheduling model, local-model parity, hook file format, patch format) the first pass could not make, so the lane blocks again. Choice 1 (80%): the work already exists and passes its own tests; merging trunk is the cheapest way to land it, and the four design-sized members keep their own tasks.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .sampo/README.md.
## Execution prompt
## Steps
1. [ ] T-4127: FEATURE!: Sampo's background work runs on need and idle, never on the clock: (1) cheap…
2. [ ] T-4413: FEATURE: sampo code on a local model fixes what its function review kept one function at…
3. [ ] T-5476: Sampo writes per-repo automations at fixed points of the loop (a builder returned, a…
4. [x] T-5514: tests: rate from seeded events, brief section, scorecard row; see them fail
5. [x] T-5514: the rate and findings function; the brief section in lane brief
6. [x] T-5514: the scorecard row; run the criteria
7. [ ] T-5926: Left out of T-5605: No SubagentStart line here: the payload carries no task text, and…
8. [x] T-5939: red_after_merge recoveries (commits already in HEAD) meet the land backlog bar again…
9. [x] T-6236: Ship re-runs the full suite (-j 6, ~10 min at load) after every land while the baseline…
10. [ ] T-6470: Direct-fix lanes. When the lead, a reproducer or a review already knows the exact…  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-27T04:19:53Z step 10/10: T-6470: Direct-fix lanes. When the lead, a reproducer or a review already knows the exact…
- git: foreman/T-6714; 11 uncommitted: MASTER.md, README.md, docs/map/files-lib-4.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/scorecard.py, plugin/tests/test_lanes.py, plugin/tests/test_scorecard.py, plugin/tests/test_ship.py, plugin/lib/sampo/review_feedback.py
- touched since last checkpoint: plugin/lib/sampo/review_feedback.py, plugin/lib/sampo/scorecard.py, plugin/tests/test_lanes.py, plugin/tests/test_review_feedback.py, README.md
## Docs impact
## Verification evidence
- (step 9) `python3 plugin/tests/run.py test_ship -k open_baseline` → exit 0 · Ran 2 tests in 5.1s (2 jobs, 16 at a time; slowest: Ship.test_an_open_baseline_reruns_its_red_classes_first_and_the_suite_waits_for_them 2s, Ship.test_a_green_ship_names_an_open_baseline_task_it_turned_green 1s; cpu 3.4 s) / OK [ran] [tree 4cfe473a7604] [world c30dcdb9a4] (2026-11-27T04:06:37Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k backlog` → exit 0 · Ran 5 tests in 2.1s (3 jobs, 16 at a time; slowest: RecoverPastBacklog 1s, Lanes.test_a_land_backlog_over_two_trains_holds_a_new_builder_unless_given_a_reason 0s, Lanes.test_backlog_advice_names_the_land_and_keeps_the_task_planned 0s; cpu 2.6 s) / OK [ran] [tree 74bc2dd02234] [world c30dcdb9a4] (2026-11-27T04:07:29Z)
- (ac 5) `python3 plugin/tests/run.py test_review_feedback -k brief 2>&1 | grep -A3 "^FAIL\|Error:" | head -30` → ✗ exit 1 · -- / FAILED (1 classes: test_review_feedback.Brief) [ran] [tree 6b03a1ca6f41] [world c30dcdb9a4] (2026-11-27T04:11:44Z)
- (step 4) `python3 plugin/tests/run.py test_review_feedback` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 12.0 s); 5 more green in the cache / OK [ran] [tree 071d566dc5aa] [world c30dcdb9a4] (2026-11-27T04:13:07Z)
- (step 5) `python3 plugin/tests/run.py test_review_feedback -k brief` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.4 s) / OK [ran] [tree 071d566dc5aa] [world c30dcdb9a4] (2026-11-27T04:13:10Z)
- (step 6) `python3 plugin/tests/run.py test_scorecard -k fix_round` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.3 s) / OK [ran] [tree 071d566dc5aa] [world c30dcdb9a4] (2026-11-27T04:13:13Z)
- (step 4) `python3 plugin/tests/run.py test_review_feedback` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 16 at a time; slowest: ; cpu 6.6 s); 7 more green in the cache / OK [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:19:45Z)
- (step 5) `python3 plugin/tests/run.py test_review_feedback -k brief` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.0 s) / OK [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:19:46Z)
- (step 6) `python3 plugin/tests/run.py test_scorecard -k fix_round` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 0.8 s) / OK [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:19:48Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k backlog` → exit 0 · Ran 5 tests in 1.4s (3 jobs, 16 at a time; slowest: RecoverPastBacklog 1s, Lanes.test_a_land_backlog_over_two_trains_holds_a_new_builder_unless_given_a_reason 0s, Lanes.test_backlog_advice_names_the_land_and_keeps_the_task_planned 0s; cpu 1.8 s) / OK [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:19:50Z)
- (step 9) `python3 plugin/tests/run.py test_ship -k open_baseline` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: Ship.test_an_open_baseline_reruns_its_red_classes_first_and_the_suite_waits_for_them 1s, Ship.test_a_green_ship_names_an_open_baseline_task_it_turned_green 1s; cpu 2.3 s) / OK [ran] [tree 719cc5dd6b77] [world c30dcdb9a4] (2026-11-27T04:19:52Z)
## Log
- 2026-11-26T01:50:39Z created
- 2026-11-27T03:37:57Z planning pass: scope .sampo/README.md
- 2026-11-27T04:02:19Z lane: ~/.claude/foreman.lanes/T-6714 on foreman/T-6714
- 2026-11-27T04:02:26Z focused
- 2026-11-27T04:02:26Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T04:06:28Z scope widened: plugin/lib/sampo/release.py, plugin/tests/test_ship.py — T-6236's ship red-first rerun lives there (batch member); other members name their own files as they go
- 2026-11-27T04:06:28Z set scope=['.sampo/README.md', 'plugin/lib/sampo/release.py', 'plugin/tests/test_ship.py']
- 2026-11-27T04:07:03Z set scope=['.sampo/README.md', 'plugin/lib/sampo/release.py', 'plugin/tests/test_ship.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-27T04:10:00Z scope widened: T-5514 adds review_feedback.py (its module), tests test_review_feedback.py and test_scorecard.py (fixes row)
- 2026-11-27T04:10:02Z set scope=['.sampo/README.md', 'plugin/lib/sampo/release.py', 'plugin/tests/test_ship.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/review_feedback.py', 'plugin/tests/test_review_feedback.py', 'plugin/tests/test_scorecard.py', 'plugin/lib/sampo/scorecard.py']
- 2026-11-27T04:13:20Z set scope=['.sampo/README.md', 'plugin/lib/sampo/release.py', 'plugin/tests/test_ship.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/review_feedback.py', 'plugin/tests/test_review_feedback.py', 'plugin/tests/test_scorecard.py', 'plugin/lib/sampo/scorecard.py', 'MASTER.md', 'README.md', 'docs/map/files-lib-4.md']
- 2026-11-27T04:13:20Z scope widened: T-5514's MASTER bullet, README scorecard line and docs/map entry (the brief's docs rule)
- 2026-11-27T04:25:18Z blocked: batch cannot close done: 5 of 8 members are unfinished (T-4127 not started; T-4413, T-5476, T-5926, T-6470 blocked with their own reasons). T-5514, T-5939 and T-6236 are done. test_lanes shows 5 failing tests (AlreadyTrueNeedsOwn..., RecoverAfterStop, DerivedChangelog x2, a lane-without-edit test); they could not be checked against clean HEAD because the guard blocked that run, so they are unverified
- 2026-12-03T06:10:51Z lane removed: ~/.claude/foreman.lanes/T-6714 (branch foreman/T-6714 kept: not merged)
- 2026-12-03T06:11:50Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6695 [PERFORMANCE L, planned, 18 steps] Batch: Sampo spawns a fresh subagent for small…; The queue stops growing as fast as it s…; PERF: every project Sampo ru…
- T-6162 [FIX S, active, 2 steps] Builders still try to write .fm-scratch/report.md (95 refused writes in 48 h, one wasted…
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- the similar finished task took 3 steps
- likely tests for the scope: plugin/tests/test_code_tui.py, plugin/tests/test_fixes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_parallel.py, plugin/tests/t…
