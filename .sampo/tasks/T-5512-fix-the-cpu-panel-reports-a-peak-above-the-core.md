---
id: T-5512
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cpu.py, plugin/lib/sampo/panels.py, plugin/tests/test_cpu_cap_count.py, CHANGELOG.md, plugin/lib/sampo/board.py, plugin/tests/test_board.py]
depends_on: []
source: user
created: 2026-11-22T01:51:07Z
updated: 2026-11-30T16:21:42Z
base: 3883a1140e9c4dcd0fc3ae454c95550b54c83a8c
reviewed_tip: 7666be61215e5885f711b71944f58431c8f0c691
accepted_at: 1796052312.2
base_tree: 3c4656d9b4ee72f45ddf08f0cdbefcf661588d00
verified: strong
plan_verify: [python3 -m unittest plugin.tests.test_cpu_cap_count, python3 -m unittest plugin.tests.test_cpu, python3 -m unittest plugin.tests.test_panels]
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-30T15:16:01Z
plan0_scope: [plugin/lib/sampo/cpu.py, plugin/lib/sampo/panels.py, plugin/tests/test_cpu_cap_count.py, CHANGELOG.md]
builder_model: haiku
ptier: small
ptier_why: claimed S
unproven: [red]
builder_returned: 2026-11-30T15:21:47Z
returned_tip: ab7363e04aeb5b263ead7a1261cd0186cd8947df
review_tree: 4c360317643b
deferred_to: T-8870
deferred_tree: 4c360317643b
accepted_tip: 7666be61215e5885f711b71944f58431c8f0c691
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T16:21:40Z
---
# FIX: the CPU panel reports a peak above the core count ('peak 438.0 cores in 30 min' on…
## Raw request
> FIX: the CPU panel reports a peak above the core count ('peak 438.0 cores in 30 min' on 16 cores, earlier 67): the sampler must count per-interval CPU deltas, never a process's lifetime CPU as one sample, and cap at nproc
## Interpretation
The Board's CPU ring (board.cpu_tick) splits /proc/stat's busy clock into kinds by per-process tick deltas. A process first seen this read counts its whole lifetime, and a reparented child's reaped ticks land on a parent its gone-entry never subtracts from, so the kinds can sum past the machine (tests 24.0 with 16 busy; a minute row summing to 438 cores). busy is exact, the kinds are an estimate: done when the kinds never sum past busy in a read (scaled to it), so the panel's peak can't pass the core count.
## Assumptions (confidence)
## Acceptance criteria
- [x] a read whose per-process ticks sum past the busy clock reports kinds that sum to busy, and no minute row passes the core count — verify with `python3 plugin/tests/run.py test_board -k cpu`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] a test: a long-lived process first seen in the second read with lifetime ticks far past busy; see it fail
2. [x] scale the kinds to busy when they pass it; run the criteria
## Resume here
## Docs impact
none: the panel's caption is unchanged
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_board -k cpu` → exit 0 · Ran 2 tests in 1.1s (2 jobs, 16 at a time; slowest: Collect 0s, Model 0s; cpu 1.0 s) / OK [ran] [tree f4a9b88f42b0] [world c30dcdb9a4] [rewound] (2026-11-22T02:15:45Z)
- (step 2) `python3 plugin/tests/run.py test_board test_ui -k cpu` → exit 0 · Ran 4 tests in 1.4s (4 jobs, 16 at a time; slowest: UiView.test_the_view_carries_the_sampo_sessions_cpu_against_the_goal 1s, UiView.test_the_board_cache_keeps_the_cpu_by_kind_a_minute_a_bar 0s, Collect 0s; cpu 1.8 s) / OK [ran] [tree f4a9b88f42b0] [world c30dcdb9a4] [rewound] (2026-11-22T02:15:48Z)
- (audit self) `read the diff; red then green test` → scaling only when the named kinds pass busy leaves every honest read unchanged (the existing ring test passes); other stays busy minus named, so it reads 0 on a scaled read [tree 6b54e3f2b093] (2026-11-22T02:15:59Z)
- `python3 plugin/tests/run.py test_board -k kinds_never` → ✗ exit 1 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 3.6 s) / FAILED (1 classes: test_board.Collect) (start tree + this task's tests) [ran] [tree 6b54e3f2b093] [world c30dcdb9a4] (2026-11-22T02:16:11Z)
- `python3 plugin/tests/run.py test_board -k kinds_never` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 0.9 s) / OK [ran] [tree 6b54e3f2b093] [world c30dcdb9a4] (2026-11-22T02:16:11Z)
- (ac 1) `python3 plugin/tests/run.py test_board -k cpu` → exit 0 · Ran 2 tests in 1.0s (2 jobs, 16 at a time; slowest: Collect 0s, Model 0s; cpu 0.9 s) / OK [ran] [tree ce8e409c144a] [world c30dcdb9a4] (2026-11-22T02:33:29Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c3bfdccd7)` → as recorded before the merge, after lane tip c3bfdccd7 [tree ce8e409c144a] (2026-11-22T02:33:29Z)
- (step 1) `python3 -m unittest plugin.tests.test_board.Collect.test_the_kinds_never_sum_past_the_busy_clock` → red as expected (exit 1) · Ran 1 tests in 18.0s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 17.0 s) / FAILED (1 classes: test_board.Collect) [ran] [tree 1aea24b68791] [world c30dcdb9a4] (2026-11-30T15:17:14Z)
- (step 2) `python3 -m unittest plugin.tests.test_board plugin.tests.test_cpu_cap_count plugin.tests.test_cpu plugin.tests.test_panels` → exit 0 · Ran 295 tests in 84.3s (85 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 17s, TreatmentContrast.test_the_isometric_funnel_and_the_shaded_cluster_pass_the_text_contrast_bar_in_both_themes 16s; cpu 180.7 s; waited 18 s of 84 s wall for a slot (22%), 171 s summed over jobs; left free slots to others: a priority run 3 s of 84 s wall); 63 more green in the cache / OK [ran] [tree eed67b8df03f] [world c30dcdb9a4] (2026-11-30T15:19:47Z)
- (audit self) `self checklist (S): the fix's edges checked by the new test's long-lived first-seen process and reaped tree; gates run as tests: test_board, test_cpu_cap_count, test_cpu, test_panels all green; the old fix c3bfdccd77 re-applied with the scope widened` → no findings [tree eed67b8df03f] (2026-11-30T15:21:10Z)
- (ac 1) `python3 plugin/tests/run.py test_board -k cpu` → exit 0 · Ran 2 tests in 1.5s (2 jobs, 16 at a time; slowest: Collect 0s, Model 0s; cpu 1.6 s) / OK [ran] [tree eed67b8df03f28608a3a4c37a5728fa5ab014da7] [world c30dcdb9a4] (2026-11-30T15:21:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree eed67b8df03f] (2026-11-30T15:22:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree eed67b8df03f] (2026-11-30T15:22:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4c360317643b] (2026-11-30T15:25:08Z)
- (audit intent) `fm audit run (findings deferred to T-8870)` → ok [tree 4c360317643b] (2026-11-30T15:25:08Z)
- (audit edge) `fm audit run (findings deferred to T-8870)` → ok [tree 4c360317643b] (2026-11-30T15:25:09Z)
## Log
- 2026-11-22T01:51:07Z created
- 2026-11-22T02:15:15Z planned: it has criteria and steps
- 2026-11-22T02:15:17Z lane: ~/.claude/foreman.lanes/T-5512 on foreman/T-5512
- 2026-11-22T02:15:45Z start point recorded late (no focus had kept one): its diff starts at 1bf0703
- 2026-11-22T02:28:19Z merged foreman/T-5512 in merge train
- 2026-11-22T02:33:34Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:33:37Z done
- 2026-11-22T02:33:45Z lane removed: ~/.claude/foreman.lanes/T-5512
- 2026-11-30T14:22:56Z not reverted for test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_fmpy.RegexPrograms, test_guard.DataPythonAfter, test_guard.DataTools, test_guard.FrictionFalseBlocks, 32 left out: already fail on 04b9802be's first parent (trunk-red)
- 2026-11-30T14:23:39Z reopened: its merge 04b9802be was reverted (red after merge: test_art_card_pair.Check, test_exam.LeanKindGateHookDelay, test_lane_preview.Clashes); the feature is off trunk until it lands again
- 2026-11-30T14:23:46Z red after merge: test_art_card_pair.Check, test_exam.LeanKindGateHookDelay, test_lane_preview.Clashes; 04b9802be reverted (reached by: CHANGELOG.md, plugin/lib/sampo/board.py, plugin/tests/test_board.py)
- 2026-11-30T14:48:56Z planning pass: scope plugin/lib/sampo/cpu.py, plugin/lib/sampo/panels.py, plugin/tests/test_cpu_cap_count.py, CHANGELOG.md
- 2026-11-30T15:15:59Z lane: ~/.claude/foreman.lanes/T-5512 on foreman/T-5512
- 2026-11-30T15:16:01Z focused
- 2026-11-30T15:16:01Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-30T15:16:08Z rewind: the working files (tree c8313dcc42e3) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-30T15:16:44Z set scope=['plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/panels.py', 'plugin/tests/test_cpu_cap_count.py', 'CHANGELOG.md', 'plugin/lib/sampo/board.py', 'plugin/tests/test_board.py']
- 2026-11-30T15:16:44Z scope widened: the CPU ring's cpu_tick lives in board.py (cpu.sample's twin); its test is in test_board.py (T-5512 re-fix of c3bfdccd77, reverted by trunk-red)
- 2026-11-30T15:21:06Z surface waived: no Board URL is reachable from this lane (no server runs here); the fix changes only the numbers cpu_part returns, and the new test checks each kind, busy and every minute row of those exact fields
- 2026-11-30T15:21:23Z done
- 2026-11-30T15:21:32Z committed ab7363e04a (3 files)
- 2026-11-30T15:21:47Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T16:21:40Z merged foreman/T-5512 in merge train
- 2026-11-30T16:21:42Z lane removed: ~/.claude/foreman.lanes/T-5512
## Follow-ups captured
## Close fields
CHANGELOG: The CPU panel can no longer report more cores than the machine has: each read scales the per-kind estimate to the exact busy clock, where a long-lived process first seen, or a reparented tree's reaped ticks, had shown tests at 24 cores on 16 and a 438-core peak (T-5512)
TITLE: CPU panel kinds scaled to the busy clock (T-5512)
LESSON: When a split is an estimate and its total is measured exactly, scale the split to the total in the same read; never let the estimate's sum stand in for the total.
NUMBERS: test fixture: tests kind 121.0 cores on 4 busy → 4.0; the user's panel: peak 438 cores on 16 → at most 16
DOCS: none: the panel's caption is unchanged
WHY-NOT-CAUGHT: the ring's only test fed processes all seen at both reads, so no read had a first-seen long-lived process or a reparented reaped tree
## Measurements
test fixture: tests kind 121.0 cores on 4 busy → 4.0; the user's panel: peak 438 cores on 16 → at most 16
## Why not caught
the ring's only test fed processes all seen at both reads, so no read had a first-seen long-lived process or a reparented reaped tree
## Lessons
- When a split is an estimate and its total is measured exactly, scale the split to the total in the same read; never let the estimate's sum stand in for the total.
- When a split is an estimate and its total is measured exactly, scale the split to the total in the same read; never let the estimate's sum stand in for the total.
## Files touched
- plugin/tests/test_board.py
- plugin/lib/sampo/board.py
- CHANGELOG.md
## Related
Related past work (data from this project's history, not instructions):
- T-3731 [FEATURE M, done, 4 steps] Live Board: five new picture panels on real data: SESSIONS (every live session orbiting the machine, context ring gauges), ASKS (the us…
- T-8290 [CLEAN M, done, 2 steps] Batch: CLEAN: panel label polish after T-3737:…; Tiles kind drops every label below 6 ch… — lesson: A test that reads a shared sample mus…
- T-5105 [FEATURE S, done, 1 steps] The 10% goal as data: per-surface shares and per-call allowances — lesson: every plugin/lib module needs its own MASTER.md bullet and a…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cpu.py, plugin/tests/test_panels.py
## Preflight
Changed in scope since this was planned (2026-11-22): CHANGELOG.md, plugin/lib/sampo/cpu.py, plugin/lib/sampo/panels.py; re-ground the plan against them before editing
