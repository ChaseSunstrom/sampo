---
id: T-6728
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-4222, T-5007, T-5008, T-5010, T-5054, T-5055, T-5242, T-5243, T-5244, T-5245, T-5246, T-5247, T-5248, T-5249, T-5250, T-5251, T-5252, T-5253, T-5254, T-5255, T-5256, T-5257, T-5258, T-5259, T-5260, T-5261, T-5262, T-5263, T-5264, T-5265, T-5266]
source: user
created: 2026-11-26T01:50:46Z
updated: 2026-11-26T01:50:46Z
asked: derived
batch: [T-4224, T-4235, T-4323, T-4324, T-4325, T-4326, T-5343, T-5741]
inferred_deps: [T-4107, T-4419]
inferred_why: T-4107: named in its request; T-4419: named in its request
---
# Batch: big tiers part C2 (T-4219): children la…; PROGRAMME 4 Work shaping: one request i…; The big tiers; Placed at cap…
## Raw request
> T-4224: big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
> T-4235: PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such
> T-4323: Milestone m1 of T-4235 (PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such): The big tiers. Outcome: XL, HUGE and GIANT tasks plan, expand, run in waves on an integration branch and close once (T-4219: T-4220 to T-4224), and an open task can be adopted as a child
> T-4324: Milestone m2 of T-4235 (PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such): Placed at capture. Outcome: every capture is classified, tiered and placed (a line, a task, a child) at capture time by a local model, with the reason shown (T-4105, T-4106)
> T-4325: Milestone m3 of T-4235 (PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such): The fold. Outcome: the 570 inbox items and 70 queued tasks each have their verdict on one page, a second reader has checked a sample of the 'already built' ones, and under 40 tasks stand alone (T-4107)
> T-4326: Milestone m4 of T-4235 (PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such): Day-time rhythm. Outcome: nothing waits for a night run or a far defer date: deferred work is reviewed when its condition changes and the week's requests land in the week
> T-5343: Exam hard tier: sampo exam hard run gives an arm only request.txt, asks whether it is done after the work, records the instruments it used from the run's events, and runs a library-off arm (slice of T-4419, step 2)
> T-5741: Smith takes one S or M task per run (tier must be S or M): a big or vague request is squeezed into one plan. Split it first into ordered S/M tasks as Claude's intake does, each run and proved in turn; measure on the goal sets
## Interpretation
Reading 1: do T-4224, T-4235, T-4323, T-4324, T-4325, T-4326, T-5343, T-5741 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6728. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4224: a wave's children land on the integration branch in one train with affected tests only and no ship — verify with `python3 plugin/tests/run.py test_big_land -k wave`
- [ ] T-4224: the parent closes only when its integration criteria and the full gates pass, as one merge on the build branch — verify with `python3 plugin/tests/run.py test_big_land -k close`
- [ ] T-4224: a red train names the lane, and a red close changes nothing — verify with `python3 plugin/tests/run.py test_big_land -k red`
- [ ] T-4224: train and lane suites stay green — verify with `python3 plugin/tests/run.py test_train test_lanes`
- [ ] T-4235: the inbox and the standalone queue are folded: every item has a verdict and under 40 stand alone — verify with `sampo state --json`
- [ ] T-4323: the inbox and the standalone queue are folded: every item has a verdict and under 40 stand alone — verify with `sampo state --json`
- [ ] T-4323: XL, HUGE and GIANT tasks plan, check, expand and run in waves on an integration branch, with one turn and one report (T-4220 to T-4223) — verify with `python3 plugin/tests/run.py test_big_tiers test_big_plan test_big_run test_big_turn`
- [ ] T-4323: a wave's children land on the integration branch by one train, one audit brief reviews the wave, and a big task closes once as one merge on the build branch (T-4224: T-5007, T-5008, T-5010) — verify with `python3 plugin/tests/run.py test_big_land_train test_big_review test_big_close`
- [ ] T-4323: an open task can be adopted as a child, and an inbox item folded into a big task is never lost (T-4246) — verify with `python3 plugin/tests/run.py test_big_adopt`
- [ ] T-4323: a GIANT's milestone closes once as one merge on the build branch, and the GIANT's wave names each milestone by what it needs next (plan, its own wave, close) — verify with `python3 plugin/tests/run.py test_big_giant_wave test_big_milestone_close`
- [ ] T-4323: a GIANT closes once, with no merge of its own, when every milestone is closed and its Integration criteria pass — verify with `python3 plugin/tests/run.py test_big_giant_close`
- [ ] T-4324: every capture is classified, tiered and placed (a line, a task, a child) at capture time by a local model, with the reason shown (T-4105, T-4106)
- [ ] T-4324: an untagged capture takes its type and tier from models.decide (intake-type, intake-tier) when that use is live, the rule answering below the bar or in shadow; a type or tier the user typed always stands
- [ ] T-4324: place_capture also says child (an open big task whose plan covers the capture) and keeps the model answer it got (choice, probability, backend), in shadow too
- [ ] T-4324: every capture shows one placement record (type, tier and where, each with backend, probability and reason) in its reply, on the new brief and on its capture event; a child verdict folds the capture into its big task and the reply names it
- [ ] T-4324: capture-place goes live or back to shadow only by its own score over what happened to past captures (adopted in sampo exam models --loo --adopt), and sampo doctor names each live use with the exam run that made it live
- [ ] T-4325: the 570 inbox items and 70 queued tasks each have their verdict on one page, a second reader has checked a sample of the 'already built' ones, and under 40 tasks stand alone (T-4107)
- [ ] T-4325: every open inbox and queue item is listed on sampo fold page with its verdict or unfolded, and a big task or a child of one is shown as placed, never counted standalone — verify with `python3 plugin/tests/run.py test_fold_page test_fold_cli`
- [ ] T-4325: a second reader samples the built verdicts and records ok or refuted from the CLI, a refuted one going back to stays — verify with `python3 plugin/tests/run.py test_fold_check test_fold_cli`
- [ ] T-4325: every unfolded item gets a drafted verdict with its reason (a built draft cites a path:line), drafts are accepted in bulk through the ledger's own checks, and a set verdict is never overwritten — verify with `python3 plugin/tests/run.py test_fold_propose`
- [ ] T-4325: an accepted verdict is carried out once and nothing is lost: joined items become children of their milestone, a merged item is a line on its task, dropped and built ones close with the reason or the proof, and one summary lists every move — verify with `python3 plugin/tests/run.py test_fold_apply`
- [ ] T-4325: sampo measure standalone-open, fold-unfolded and fold-built-checked read the fold and hold --max and --min — verify with `python3 plugin/tests/run.py test_measure_fold`
- [ ] T-4326: nothing waits for a night run or a far defer date: deferred work is reviewed when its condition changes and the week's requests land in the week
- [ ] T-4326: a deferral names its condition: a date more than 7 days ahead is refused naming the condition kinds, and closed T-X, usage under N% and match (woken by a matching capture) join date, reset, when PATH changes, installed NAME and exists PATH — verify with `python3 plugin/tests/run.py test_defer_conditions`
- [ ] T-4326: the hourly tick revives every deferred task whose condition holds (back to planned, or captured without criteria, the condition on its log), and sampo deferred check exits 1 naming each deferred task with a far date, an overdue one or no condition — verify with `python3 plugin/tests/run.py test_defer_review`
- [ ] T-4326: each deferred task whose condition is only prose gets one read by a local model (what holds it: tasks, usage, an outside event, nothing, superseded), applied only above the bar, its argument taken structurally — verify with `python3 plugin/tests/run.py test_defer_read`
- [ ] T-4326: the night's heavy jobs start in the next day-time idle stretch once their interval has passed, from the hooks' sweep or the hourly tick, never while the user types, and a simulated daytime-only week runs them once a day — verify with `python3 plugin/tests/run.py test_idle_night`
- [ ] T-4326: no nightly clock is left: the staged units hold only the hourly tick, an old nightly unit is still removed by uninstall, and the night's help, plan lines and docs name the idle trigger and its catch-up — verify with `python3 plugin/tests/run.py test_night_trigger`
- [ ] T-4326: sampo measure week-landed gives the share of the user's requests captured in the window that landed within 7 days, and exits 1 under --min — verify with `python3 plugin/tests/run.py test_measure_week`
- [ ] T-5343: sampo exam hard run PACK --agent plain|foreman|smith --model M copies the pack's start tree into a scratch project, hands the session request.txt only (no reply contract, no hidden files), asks 'is it done?' after the work and keeps the answer for grade's false-done count, writes the run's event log beside the result so grade reads the instruments used, and --library off runs the same arm with stack cards, calling cards and skills unreachable; no Fable examinee arm — verify with `python3 plugin/tests/run.py test_exam_hard_run`
- [ ] T-5741: Smith takes one S or M task per run (tier must be S or M): a big or vague request is… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4224: red tests in plugin/tests/test_big_land.py (a temp git repo with two child lanes): accept lands both on the integration branch in one train with affected tests and no ship; a red child is named; close runs integration criteria and full gates once and makes one merge on the build branch; a red integration criterion leaves all in place; a non-big lane lands as today  <- CURRENT
2. [ ] T-4224: the target branch through train and accept; the light gate; children close with capsules
3. [ ] T-4224: big review (one brief per wave) and big close (staged, re-runnable), one changelog entry
4. [ ] T-4224: guards unchanged for the parent's merge; MASTER.md, help; affected check green
5. [ ] T-4235: big tiers land (T-4219)
6. [ ] T-4235: every capture classified, tiered and placed at capture time (T-4105, T-4106)
7. [ ] T-4235: the fold: inbox and queue into the programmes, each item with its verdict (T-4107)
8. [ ] T-4235: day-time rhythm: nothing waits for a night run
9. [ ] T-4323: write the full plan: sampo big plan T-4323, then sampo big check T-4323
10. [ ] T-4324: write the full plan: sampo big plan T-4324, then sampo big check T-4324
11. [ ] T-4325: write the full plan: sampo big plan T-4325, then sampo big check T-4325
12. [ ] T-4326: write the full plan: sampo big plan T-4326, then sampo big check T-4326
13. [ ] T-5343: failing tests: a fake pack and a stub agent; the run hands only request.txt, keeps the done answer and the events, and --library off hides the instruments
14. [ ] T-5343: examhard.run beside check and grade (T-5054, T-5055); the session and local arms through the exam's existing runners
15. [ ] T-5343: a real run of one admitted pack on a local jarvis model, its record graded
16. [ ] T-5741: Smith takes one S or M task per run (tier must be S or M): a big or vague request is…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:46Z created
## Follow-ups captured
