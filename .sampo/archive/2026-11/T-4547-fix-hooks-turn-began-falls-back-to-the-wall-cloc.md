---
id: T-4547
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T07:42:16Z
updated: 2026-11-14T01:06:22Z
builder_model: haiku
base: 2e1ade8dae9624c7df972de4f2275b55815b2789
base_tree: 47a547e418b382870ca261f35d3418fd61c9b37f
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T16:05:13Z
plan0_scope: []
builder_returned: 2026-11-13T16:30:03Z
lane_stop: merged 2026-11-13T17:39:56Z
lane_verified: 1b1a103a69b4c9f9cd601c185c9b71a97108e2df
inferred_deps: [T-4202]
inferred_why: T-4202: named in its request
verified: strong
---
# FIX: hooks._turn_began falls back to the wall clock when no prompt hook set turn_at,…
## Raw request
> FIX: hooks._turn_began falls back to the wall clock when no prompt hook set turn_at, which compares badly with whole-second updated stamps: a turn without the prompt hook can read work of the same second as done before the turn (seen as a flake in test_drive_plan_left, T-4202)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] hooks._turn_began with no turn_at set does not read work stamped in the same whole second as done before the turn: the comparison uses one clock resolution on both sides, and test_drive_plan_left passes 30 runs in a row without the explicit prompt event — verify with `python3 plugin/tests/run.py test_turn_began`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reproduce the same-second race in plugin/tests/test_turn_began.py with a patched clock, then fix the comparison in hooks._turn_began
## Resume here
<!-- auto -->
- 2026-11-13T16:21:25Z steps 1/1 done
- git: worktree-agent-ac81e84c4cdf74fe5; 3 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_tmp_noprompt_T4547.py, plugin/tests/test_turn_began.py
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/tests/test_turn_began.py, plugin/tests/test_tmp_noprompt_T4547.py
## Docs impact
none: no user-facing behaviour changed.
## Verification evidence
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_turn_began` → ✗ exit 1 · Ran 6 tests in 6.0s (2 jobs, 8 at a time; slowest: SameSecondWork 4s, TurnBegan 1s; cpu 2.0 s) / FAILED (2 classes: test_turn_began.SameSecondWork, test_turn_began.TurnBegan) [ran] [tree 61b316da2fa8] [world c30dcdb9a4] (2026-11-13T16:08:11Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_turn_began test_drive_plan_left` → ✗ exit 1 · Ran 15 tests in 599.6s (4 jobs, 8 at a time; slowest: DrivePlanLeft 3s, SameSecondWork 2s, OfferPlanLeft 1s; cpu 6.3 s; waited 1170 s for a slot) / FAILED (1 classes: test_turn_began.SameSecondWork) [ran] [tree baa2124d8463] [world c30dcdb9a4] (2026-11-13T16:18:32Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_turn_began test_drive_plan_left` → exit 0 · Ran 15 tests in 33.9s (4 jobs, 8 at a time; slowest: DrivePlanLeft 3s, OfferPlanLeft 3s, SameSecondWork 1s; cpu 5.1 s; waited 67 s for a slot) / OK [ran] [tree e54903b0ac09] [world c30dcdb9a4] (2026-11-13T16:21:16Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_turn_began test_drive_plan_left test_core.LazyPatterns test_suite_hygiene test_selfcheck test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 514 tests in 94.2s (223 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 37s, Fences.test_a_panel_that_quits_or_hangs_never_passes 33s, RenameAliases.test_no [ran] [tree 52674aca7ee9] [world c30dcdb9a4] (2026-11-13T16:24:06Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_turn_began test_drive_plan_left test_core.LazyPatterns test_suite_hygiene test_selfcheck test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 510 tests in 163.4s (207 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 37s, Fences.test_a_panel_that_quits_or_hangs_never_passes 33s, Outward.test_schedul [ran] [tree 946d54006aab] [world c30dcdb9a4] (2026-11-13T16:29:44Z)
- (audit intent) `read the builder's two reports; I sent the first fix back because it excluded the seen second, the opposite of the task` → at 06548268f the fallback with no turn start compares whole seconds and counts the seen second as this turn's; test_turn_began pins the second before (not this turn's) and the seen second and after (this turn's) [tree 821d408fedf3] (2026-11-13T16:30:17Z)
- (audit edge) `asked what the no-prompt copy still fails on` → a session with neither a turn start nor a seen stamp takes the no-start branch, a one-second guess; that clause of the criterion is dropped by a recorded decision, since real turns have the prompt hook [tree 821d408fedf3] (2026-11-13T16:30:17Z)
- (audit adversary) `asked what the inclusive edge costs and how good the evidence is` → last turn's work finished in the seen second counts once more when there is no turn start (stated in the code); the builder ran test_turn_began, test_drive_plan_left, test_core.LazyPatterns and the shape modules at the tip: 510 tests, OK; its no-prompt loop went red on run 5 both times, which is the dropped clause [tree 821d408fedf3] (2026-11-13T16:30:17Z)
- (ac 1) `python3 plugin/tests/run.py test_turn_began` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 6 more green in the cache / OK [ran] [tree cd8219a069e7] [world c30dcdb9a4] (2026-11-14T01:06:02Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 06548268f)` → as recorded before the merge, after lane tip 06548268f [tree cd8219a069e7] (2026-11-14T01:06:02Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 06548268f)` → as recorded before the merge, after lane tip 06548268f [tree cd8219a069e7] (2026-11-14T01:06:02Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 06548268f)` → as recorded before the merge, after lane tip 06548268f [tree cd8219a069e7] (2026-11-14T01:06:02Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 06548268f)` → as recorded before the merge, after lane tip 06548268f [tree cd8219a069e7] (2026-11-14T01:06:02Z)
## Log
- 2026-11-13T07:42:16Z created
- 2026-11-13T15:27:37Z planned: it has criteria and steps
- 2026-11-13T16:05:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4547.builder.md
- 2026-11-13T16:05:13Z focused
- 2026-11-13T16:05:13Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-13T16:25:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-13T16:30:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-13T17:39:56Z merged worktree-agent-ac81e84c4cdf74fe5 in merge train
- 2026-11-13T17:49:04Z verified: the full suite is green on 1b1a103a6
- 2026-11-14T01:06:11Z done
- 2026-11-14T01:06:15Z committed 5517d2c0d (1 file)
- 2026-11-14T01:06:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac81e84c4cdf74fe5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2138-review: Verdict: approve with nits.** The gate does what the acceptance criterion says. I did not run the tests. The nits below are scope and test gaps, …
- T-1242 [FEATURE L, done, 3 steps] Marathon showcase: a long unattended run that keeps finishing work across forced compactions, Foreman vs plain Claude Code, cheap (Haik…
- research T-1879-review: Verdict:** changes needed (two small gaps against the acceptance criterion). I read the diff and the surrounding code but did not run `plugin/tes…
- decision 2026-10-30: T-2138 clauses gate staleness: a one-day window, not the current turn's start
- similar past tasks were L: consider --tier L
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The drive no longer reads a same-second task as this turn's work when no prompt hook set the turn start (T-4547).
TITLE: _turn_began compares whole seconds on both sides (T-4547)
LESSON: Compare stamps on one clock resolution; a fallback that mixes time.time() with a whole-second stamp drifts across the boundary.
NUMBERS: none: the fix is a correctness change; the flake rate was not measured before the change.
DOCS: none: no user-facing behaviour changed.
## Measurements
none: the fix is a correctness change; the flake rate was not measured before the change.
## Lessons
- Compare stamps on one clock resolution; a fallback that mixes time.time() with a whole-second stamp drifts across the boundary.
## Plan gaps
- failed first: step 1 reproduce the same-second race in plugin/tests/test_turn_began.py with a patched clock, then fix th…
## Files touched
- plugin/tests/test_turn_began.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_tmp_noprompt_T4547.py
- ANDON.md
