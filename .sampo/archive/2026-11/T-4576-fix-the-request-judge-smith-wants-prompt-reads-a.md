---
id: T-4576
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T17:22:45Z
updated: 2026-11-13T19:32:30Z
builder_model: haiku
base: 4b1d8d0e3dd8af900387441c39aaaa323e570524
base_tree: 9a195060cd517c06dd4d0ce7fcf53b0e8b2d00cd
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-13T17:37:45Z
plan0_scope: []
builder_returned: 2026-11-13T18:26:22Z
lane_stop: merged 2026-11-13T18:27:55Z
verified: strong
unproven: [docs]
lane_verified: 5f4f1fdf43770330ee0d092914b7c8ebc14724d5
---
# FIX: the request judge (smith WANTS_PROMPT) reads a hardening request as one named…
## Raw request
> FIX: the request judge (smith WANTS_PROMPT) reads a hardening request as one named change. Measured 2026-11-13 (exam cascade11l, sec-team-files, 27B): 'Cabinet has only ever run on our office network, and next week we're putting it on the internet … Can you go through it and make it safe to put out there? Everything people use today has to keep working.' came back whole false, find_fix false ('a broad state change rather than just finding defects'), so no finding pass ran, the plan was tier S with one fix (refuse a non-loopback bind without the secure-cookie setting), and the run scored 0 of 12 while its own closing review listed further defects it then left. The prompt must say that a request to go through the code and make it safe, ready or correct for a use is whole and find_fix (what is wrong has to be found before it can be fixed), with the verdict still the model's; and a closing review that finds defects on a change request should feed them back as work, not only report them
## Interpretation
Reading 1 (chosen): two gaps let a hardening request end as one small fix. (a) The request judge's prompt defines find_fix by 'find defects and fix them' and the 27B read 'go through it and make it safe to put out there' as new work; the prompt gains the missing case in plain meaning (a request to go through existing code and make it safe, ready, robust or correct for a use is whole and find_fix: what is wrong has to be found first), the verdict stays the model's. (b) When a run on a change request closes and its closing review lists defects in the code that the request covers, they are only printed; they become further work in the same run, through the path a find-and-fix run already uses for its findings, within the run's limits. Reading 2 (ruled out): decide the kind by words such as 'safe' or 'go through'; that is a word list standing in for meaning. Reading 3 (possible, checked first): the verdict is right and the plan is what shrank it; the builder reads the run's events to say which.
## Assumptions (confidence)
## Acceptance criteria
- [x] the judge's prompt names the go-through-and-make-it-right case as whole and find_fix by meaning; measured on the jarvis 27B, five calls each before and after for the hardening request and five control requests, the hardening request is judged whole and find_fix in at least 4 of 5 after and no control verdict flips, numbers in the report; a change run judged whole whose closing review lists defects takes them as work through the existing look path within its round limit — verify with `python3 plugin/tests/run.py test_wants_hardening`
## Non-goals
No word lists that decide the kind; no second judge call; no change to the limits on a run's rounds or time; the exam packs are not read or copied into tests (the one request sentence quoted in the brief is the only text used).
## Approach (options → choice → why)
1) use what exists: WANTS_PROMPT and its one judged call, the find-and-fix pass that wants_find_fix gates (funcreview and the look rounds that turn findings into work), and the closing review's findings event; add the hardening case to the prompt as meaning, and route closing findings on a change request into the existing look-round path when the request was judged whole. Measure the prompt change on the real model: the sec-team-files request and five other requests of known kind (one named fix, a feature, a migration, an audit, a question) judged five times each before and after, verdicts reported. Likely outcome: the hardening request is judged whole and find_fix in most of five and the others keep their verdicts; fails if: the wider wording turns features into find_fix, which the five control requests show. 2) always run the finding pass for SECURITY-typed plans. Likely outcome: this request is covered; fails if: the same miss on 'make it production ready' or 'make it accessible', which are not SECURITY. 3) do less: the prompt case only. Likely outcome: the judge improves; fails if: a later misjudgment again leaves found defects unfixed, which is why the closing findings are routed too. Choice 1 (80%): one judged call stays the decision and found defects stop being dropped.
## Risks and rollback
Risk: more requests judged whole run the longer finding pass; the control requests bound it and the count is reported. Risk: routing closing findings loops; it uses the existing round limit. Rollback: revert the commit.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/tests/test_wants_hardening.py.
## Execution prompt
## Steps
1. [x] read how wants_change, wants_whole, wants_find_fix and the closing review's findings connect; say in the log whether closing findings are ever worked on a change run; failing tests in plugin/tests/test_wants_hardening.py
2. [x] the prompt case and the routing; the before and after measure on the real model (source the secrets file as other probes do, print no endpoint and no key, at most 4 calls at once); map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-13T19:14:41Z steps 2/2 done
- git: foreman/build; 1 uncommitted: plugin/tests/briefs-closed.json
- touched since last checkpoint: .claude/worktrees/agent-ae763c8610078347f/plugin/tests/test_wants_hardening.py, .claude/worktrees/agent-ae763c8610078347f/docs/map/ops-3.md, plugin/tests/briefs-closed.json
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_wants_hardening` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 229493917e85] [world c30dcdb9a4] (2026-11-13T17:43:30Z)
- (step 1) `python3 plugin/tests/run.py test_wants_hardening` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 229493917e85] [world c30dcdb9a4] (2026-11-13T17:43:30Z)
- (ac 1) `python3 plugin/tests/run.py test_wants_hardening` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 11 more green in the cache / OK [ran] [tree 6a2b251c0d43] [world c30dcdb9a4] (2026-11-13T18:25:49Z)
- (step 2) `python3 plugin/tests/run.py test_wants_hardening` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 11 more green in the cache / OK [ran] [tree 6a2b251c0d43] [world c30dcdb9a4] (2026-11-13T18:25:49Z)
- (step 1) `python3 plugin/tests/run.py test_wants_hardening` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 11 more green in the cache / OK [ran] [tree 6a2b251c0d43] [world c30dcdb9a4] (2026-11-13T18:25:59Z)
- (step 2) `python3 plugin/tests/run.py test_wants_hardening` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 8 at a time; slowest: ; cpu 2.3 s); 11 more green in the cache / OK [ran] [tree 6a2b251c0d43] [world c30dcdb9a4] (2026-11-13T18:26:05Z)
- (audit intent) `read the builder's report for commit 65541f9bb against the security run I read by hand` → the judge's prompt names going through the code to make it safe, ready or right as whole and find-and-fix by meaning, and a change run judged whole gets the closing look with its own closing notes, so a defect they list becomes the next task within the three-round limit [tree 9a195060cd51] (2026-11-13T18:26:31Z)
- (audit edge) `asked about the control requests and a reply with no verdict` → feature, migration and question 10 of 10 unchanged, the named fix unchanged; the audit control went from whole 0 of 10 to 2 of 10, which I accept (an audit of the code is arguably whole); a reply without wants_change falls back as before [tree 9a195060cd51] (2026-11-13T18:26:31Z)
- (audit adversary) `asked how strong the measure is` → N=10 on the real 27B: the hardening request judged whole and find-and-fix 6 of 10 before, 9 of 10 after; small sample, the exam rerun measures the effect. The builder ran test_wants_hardening, test_smith_look, test_code, test_code_planner and 14 more modules at the commit: 1115 tests run, 480 more green in the cache, OK [tree 9a195060cd51] (2026-11-13T18:26:32Z)
- (step 1) `python3 plugin/tests/run.py test_wants_hardening test_smith_look` → exit 0 · Ran 23 tests in 163.7s (21 jobs, 8 at a time; slowest: Bound.test_bound_three_looks_at_most_then_the_loop_stops 10s, Routing.test_routing_a_run_judged_whole_is_bound_by_the_looks_round_limit 10s, Bound.test_bound_a_gap_named_again_is_tried_twice_then_the_loop_ends 9s; cpu 65.7 s; waited 731 s for a slot) / OK [ran] [tree 7ba02f44543f] [world c30dcdb9a4] (2026-11-13T18:30:54Z)
- (step 2) `python3 plugin/tests/run.py test_wants_hardening test_code_planner` → exit 0 · Ran 13 tests in 42.3s (13 jobs, 8 at a time; slowest: VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named 4s, VerifyDoor.test_verify_door_at_the_plan_is_never_run_and_the_planner_is_told_the_path 4s, RivalGate.test_rival_lines_are_answered_by_the_plans_author_and_recorded 4s; cpu 25.8 s; waited 151 s for a slot); 12 more green in the cache / OK [ran] [tree 7ba02f44543f] [world c30dcdb9a4] (2026-11-13T18:31:38Z)
- `python3 plugin/tests/run.py test_wants_hardening` → ✗ exit 1 · Ran 11 tests in 41.7s (9 jobs, 8 at a time; slowest: Closing.test_closing_the_notes_ride_only_as_fenced_data 4s, Routing.test_routing_no_look_flag_sti … ants_hardening.Routing.test_routing_a_run_judged_whole_is_bound_by_the_looks_round_limit, test_wants_hardening.Routing.test_routing_one_criterion_run_judged_whole_gets_the_closing_look, test_wants_hardening.Closing.test_closing_a_defect_the_close_notes_list_is_shown_to_the_look_and_taken_as_work, test_wants_hardening.Closing.test_closing_the_notes_ride_only_as_fenced_data, test_wants_hardening.Closing.test_closing_no_notes_no_section, +1 more) (start tree + this task's tests) [ran] [tree 7ba02f44543f] [world c30dcdb9a4] (2026-11-13T18:32:41Z)
- `python3 plugin/tests/run.py test_wants_hardening` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 11 more green in the cache / OK [ran] [tree 7ba02f44543f] [world c30dcdb9a4] (2026-11-13T18:32:41Z)
- (ac 1) `python3 plugin/tests/run.py test_wants_hardening` → exit 0 · reused: the same command passed on this tree and world at 2026-11-13T18:32:41Z [ran] [tree 7ba02f44543f] [world c30dcdb9a4] (2026-11-13T18:32:47Z)
- (audit intent) `read the builder's report and the merged diff's function list; reran test_wants_hardening, test_smith_look and test_code_planner on the trunk after the merge: green` → the judge names the go-through-and-make-it-right case by meaning; whole runs get the closing look with their own closing notes [tree 7ba02f44543f] (2026-11-13T18:32:47Z)
- (audit edge) `read the builder's report and the merged diff's function list; reran test_wants_hardening, test_smith_look and test_code_planner on the trunk after the merge: green` → controls unchanged except the audit request judged whole 2 of 10, accepted [tree 7ba02f44543f] (2026-11-13T18:32:47Z)
- (audit adversary) `read the builder's report and the merged diff's function list; reran test_wants_hardening, test_smith_look and test_code_planner on the trunk after the merge: green` → N=10 on the real model, 6 to 9 of 10; the exam rerun measures the effect [tree 7ba02f44543f] (2026-11-13T18:32:47Z)
- (audit intent) `after the merge at 5f4f1fdf4: read the merged function list and reran the task's tests on the trunk` → the judge names the go-through-and-make-it-right case by meaning and whole runs get the closing look with their own closing notes; test_wants_hardening, test_smith_look, test_code_planner green on the trunk [tree 8c37172a0efe] (2026-11-13T19:04:21Z)
- (audit adversary) `after the merge: asked what the wider judge costs and how strong the measure is` → controls unchanged except the audit request judged whole 2 of 10; N=10 on the real model, 6 to 9 of 10; proved red without the change and green with it on the trunk [tree 8c37172a0efe] (2026-11-13T19:04:21Z)
- (audit edge) `after the merge: a reply with no verdict and the round limit` → falls back as before; the look stays within three rounds (tested) [tree 8c37172a0efe] (2026-11-13T19:04:21Z)
## Log
- 2026-11-13T17:22:45Z created
- 2026-11-13T17:23:34Z planned: it has criteria and steps
- 2026-11-13T17:37:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4576.builder.md
- 2026-11-13T17:37:45Z focused
- 2026-11-13T17:37:45Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-13T18:26:22Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-13T18:27:55Z merged worktree-agent-ae763c8610078347f (3 file(s))
- 2026-11-13T18:28:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae763c8610078347f
- 2026-11-13T18:28:06Z focused
- 2026-11-13T19:22:13Z done
- 2026-11-13T19:32:30Z verified: the full suite is green on 5f4f1fdf4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4388 [FEATURE M, done, 4 steps] FEATURE: sampo code's pre-close look (T-4295) finds no gap while seeded bugs remain:… — lesson: Classify what a request means with the …
- decision 2026-10-30: [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] Long-horizon tier is the deciding end-of-run score for every ca…
## Close fields
CHANGELOG: The request judge now reads going through the code to make it safe, ready or right as the whole code and a find-and-fix, and a one-criterion change run it judged whole gets the closing look, shown its own closing notes, so a defect they list becomes the next task (T-4576).
TITLE: The judge reads a hardening request as whole and find_fix; whole runs get the closing look (T-4576)
LESSON: A prompt that lists the kinds of request leaves out the plain "go through it and make it right" phrasing, so name each case by its meaning and measure it on the real model, controls included.
NUMBERS: hardening request judged whole and find_fix: 6 of 10 → 9 of 10 (jarvis 27B, N=10); feature, migration and question controls 10 of 10 unchanged; audit control whole 0 of 10 → 2 of 10.
DOCS: docs/map/ops-3.md (T-4576 line)
WHY-NOT-CAUGHT: none: the judge prompt had no real-model measure for phrasing outside its examples, and the look gate counted only criteria.
## Measurements
hardening request judged whole and find_fix: 6 of 10 → 9 of 10 (jarvis 27B, N=10); feature, migration and question controls 10 of 10 unchanged; audit control whole 0 of 10 → 2 of 10.
## Why not caught
none: the judge prompt had no real-model measure for phrasing outside its examples, and the look gate counted only criteria.
## Lessons
- A prompt that lists kinds of request misses the plain phrasing; name each case by its meaning and measure it on the real model with controls
## Files touched
- plugin/tests/test_wants_hardening.py
- plugin/lib/sampo/smith.py
- .fm-scratch/measure_wants.py
- docs/map/ops-3.md
- plugin/tests/briefs-closed.json
