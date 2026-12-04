---
id: T-5967
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/cli.py, plugin/tests/test_cost.py]
depends_on: []
source: discovered
created: 2026-11-22T20:02:43Z
updated: 2026-12-01T07:36:44Z
asked: derived
base: dffd68eb81010c3a9732092d22a42a844176360e
base_tree: ffc0dae1d0cbbb5c706a5bd01665cad44f358a9d
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-12-01T05:40:50Z
plan0_scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/cli.py, plugin/tests/test_cost.py]
builder_model: haiku
review_tree: 88be99f833d8
ptier: small
ptier_why: claimed S
verified: strong
unproven: [perf-typed]
deferred_to: T-9268
deferred_tree: 57c416e30ff5
reviewed_tip: 6b321e2c54db552fb8bff03d8a0fde08c8b7b486
accepted_tip: 6b321e2c54db552fb8bff03d8a0fde08c8b7b486
accepted_at: 1796108459.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T07:36:40Z
lane_stop_tip: a4d6b439dff3f17c9b2e15e872dd311d3edb2d03
recoveries: [run_unfinished@2026-12-01T06:50:35Z]
builder_returned: 2026-12-01T06:59:02Z
returned_tip: 6b321e2c54db552fb8bff03d8a0fde08c8b7b486
---
# Sampo cost --per-lane: cap the unattributed list (--top N, default 10, then a count):…
## Raw request
> sampo cost --per-lane: cap the unattributed list (--top N, default 10, then a count): ~180 runs make the text report long
## Interpretation
Reading 1 (chosen): `sampo cost --per-lane` prints every unattributed subagent run in the text report (about 180 runs on a busy machine), so the report is long. Add `--top N` (default 10) to the cost subcommand; the text report prints the N largest unattributed runs, largest first, then one line counting the rest. Reading 2 (ruled out): cap by a character or token budget. That hides the omitted runs' cost behind a size rule nobody can set, while the user asked for a count. The JSON output is untouched because `unattributed` is never dropped (cost.py per_lane docstring), so only the text view changes.
## Assumptions (confidence)
## Acceptance criteria
- [x] `sampo cost --per-lane --top 2` prints the 2 largest unattributed subagent rows and a line counting the rest — verify with `python3 plugin/tests/run.py test_cost.PerLane`
- [x] the lead line still prints with --top 1, and the JSON report still lists every unattributed run — verify with `python3 plugin/tests/run.py test_cost.PerLane`
## Non-goals
## Approach (options → choice → why)
Option A (chosen): slice in `_per_lane_text` (cost.py ~1759-1761), after sorting the subagent rows by their summed token kinds (PER_LANE_KINDS; the list is built in discovery order at cost.py:1678, so unsorted slicing would show arbitrary rows), then append `… K more (--top N to show all)`. Fails if: the lead line is cut with the rows, so the lead's turns vanish; A slices only the subagent list. Option B: a totals line with no rows. Likely outcome: the user loses the biggest offenders, the reason the list exists. Option C: a `--all` flag with the default showing everything. Likely outcome: the report stays long by default, the problem as filed. Choice A (85%): one flag on the existing subcommand, one slice in one function, JSON untouched, the default bounded by a number the user can change.
## Risks and rollback
The sort key must match what fmt prints, or the top rows disagree with the figures shown; the test pins both. A run with no tokens sorts last and is still counted. Rollback: remove the flag and the slice; no JSON reader changes.
## Execution prompt
## Steps
1. [x] Red first: in plugin/tests/test_cost.py class PerLane add a test with 5 unattributed subagents of different sizes; assert the text with top=2 names only the two largest and says `3 more`. It fails now because _per_lane_text has no top parameter.
2. [x] In plugin/lib/sampo/cost.py add `top=None` to _per_lane_text and _per_lane: sort un['subagents'] by the sum of PER_LANE_KINDS descending, slice to top when set, append the 'K more' line; None keeps today's output for other callers.
3. [x] In plugin/lib/sampo/cli.py add `--top` (type=int, default=10, help: the unattributed runs to print, largest first) to the cost subparser beside --per-lane (cli.py ~12180), and pass args.top through to _per_lane.
4. [x] Run test_cost.PerLane and check the JSON assertions still pass; close with `sampo task finish` and the lens 'edge: --top 0 prints no rows, and the count line stays'.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost.PerLane 2>&1 | tail -40` → ✗ exit 1 · Ran 19 tests in 23.9s (1 jobs, 14 at a time; slowest: PerLane 5s; cpu 13.2 s) / FAILED (1 classes: test_cost.PerLane) [ran] [tree 8e15ba785467] [world c30dcdb9a4] (2026-12-01T05:42:02Z)
- (ac 2) `python3 plugin/tests/run.py test_cost.PerLane 2>&1 | tail -40` → ✗ exit 1 · Ran 19 tests in 23.9s (1 jobs, 14 at a time; slowest: PerLane 5s; cpu 13.2 s) / FAILED (1 classes: test_cost.PerLane) [ran] [tree 8e15ba785467] [world c30dcdb9a4] (2026-12-01T05:42:02Z)
- (step 1) `python3 plugin/tests/run.py test_cost.PerLane` → ✗ exit 1 · Ran 19 tests in 23.0s (19 jobs, 14 at a time; slowest: PerLane.test_per_lane_ignores_a_baseline_file_of_the_wrong_shape_and_says_why 1s, PerLane.test_per_lane_baseline_saved_and_compared_per_role 1s, PerLane.test_per_lane_splits_each_landed_lane_by_role 1s; cpu 12.5 s; waited 11 s of 23 s wall for a slot (49%), 97 s summed over jobs) / FAILED (2 classes: test_cost.PerLane.test_per_lane_top_caps_the_unattributed_text_list, test_cost.PerLane.test_per_lane_top_keeps_the_lead_line_and_the_full_json) [ran] [tree 8e15ba785467] [world c30dcdb9a4] (2026-12-01T05:42:28Z)
- (ac 1) `python3 plugin/tests/run.py test_cost.PerLane 2>&1 | tail -15` → exit 0 · Ran 19 tests in 41.1s (19 jobs, 14 at a time; slowest: PerLane.test_per_lane_ignores_a_baseline_file_of_the_wrong_shape_and_says_why 2s, PerLane.test_per_lane_baseline_saved_and_compared_per_role 1s, PerLane.test_per_lane_counts_a_lane_once_by_its_merge_on_the_trunk_and_prints_git_beside_it 1s; cpu 18.2 s; waited 20 s of 41 s wall for a slot (49%), 177 s summed over jobs; left free slots to others: a priority run 7 s of 41 s wall) / OK [ran] [tree 8d5e7eae89f2] [world c30dcdb9a4] (2026-12-01T05:43:34Z)
- (ac 2) `python3 plugin/tests/run.py test_cost.PerLane 2>&1 | tail -15` → exit 0 · Ran 19 tests in 41.1s (19 jobs, 14 at a time; slowest: PerLane.test_per_lane_ignores_a_baseline_file_of_the_wrong_shape_and_says_why 2s, PerLane.test_per_lane_baseline_saved_and_compared_per_role 1s, PerLane.test_per_lane_counts_a_lane_once_by_its_merge_on_the_trunk_and_prints_git_beside_it 1s; cpu 18.2 s; waited 20 s of 41 s wall for a slot (49%), 177 s summed over jobs; left free slots to others: a priority run 7 s of 41 s wall) / OK [ran] [tree 8d5e7eae89f2] [world c30dcdb9a4] (2026-12-01T05:43:34Z)
- (step 3) `python3 plugin/tests/run.py test_cost.PerLane 2>&1 | tail -15` → exit 0 · Ran 19 tests in 41.1s (19 jobs, 14 at a time; slowest: PerLane.test_per_lane_ignores_a_baseline_file_of_the_wrong_shape_and_says_why 2s, PerLane.test_per_lane_baseline_saved_and_compared_per_role 1s, PerLane.test_per_lane_counts_a_lane_once_by_its_merge_on_the_trunk_and_prints_git_beside_it 1s; cpu 18.2 s; waited 20 s of 41 s wall for a slot (49%), 177 s summed over jobs; left free slots to others: a priority run 7 s of 41 s wall) / OK [ran] [tree 8d5e7eae89f2] [world c30dcdb9a4] (2026-12-01T05:43:34Z)
- (step 4) `python3 plugin/tests/run.py test_cost.PerLane` → exit 0 · Ran 20 tests in 41.5s (20 jobs, 14 at a time; slowest: PerLane.test_per_lane_ignores_a_baseline_file_of_the_wrong_shape_and_says_why 2s, PerLane.test_per_lane_baseline_saved_and_compared_per_role 1s, PerLane.test_per_lane_compare_says_when_a_role_has_no_earlier_figure 1s; cpu 18.5 s; waited 20 s of 41 s wall for a slot (48%), 199 s summed over jobs) / OK [ran] [tree 65a4a8d07d0d] [world c30dcdb9a4] (2026-12-01T05:44:28Z)
- (step 1) `python3 plugin/tests/run.py test_cost.PerLane` → exit 0 · Ran 0 tests in 9.2s (0 jobs, 14 at a time; slowest: ; cpu 5.9 s); 20 more green in the cache / OK [ran] [tree 65a4a8d07d0d] [world c30dcdb9a4] (2026-12-01T05:44:39Z)
- (audit self) `read the diff` → --top only touches the unattributed text block; the JSON and lead line are unchanged; the sort key uses the PER_LANE_KINDS fields fmt prints; top 0 and top above the count are covered by tests; the single caller passes top [tree 65a4a8d07d0d] (2026-12-01T05:47:06Z)
- (ac 1) `python3 plugin/tests/run.py test_cost.PerLane` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T05:44:39Z [ran] [tree 65a4a8d07d0d] [world c30dcdb9a4] (2026-12-01T05:49:08Z)
- (ac 2) `python3 plugin/tests/run.py test_cost.PerLane` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T05:44:39Z [ran] [tree 65a4a8d07d0d] [world c30dcdb9a4] (2026-12-01T05:49:08Z)
- (step 2) `python3 plugin/tests/run.py test_cost.PerLane` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T05:44:39Z [ran] [tree 65a4a8d07d0d] [world c30dcdb9a4] (2026-12-01T05:49:08Z)
- (audit edge) `self: the diff read for intent, adversary and edge; --top only touches the unattributed text block; the JSON and the lead line are unchanged; top 0 and top above the count are covered by tests` → --top 0 prints no rows and the count line stays (test_per_lane_top_zero_prints_no_rows_and_keeps_the_count) [tree 65a4a8d07d0d] (2026-12-01T05:49:08Z)
- (audit self) `self: the diff read for intent, adversary and edge; --top only touches the unattributed text block; the JSON and the lead line are unchanged; top 0 and top above the count are covered by tests` → no findings [tree 65a4a8d07d0d] (2026-12-01T05:49:08Z)
- (ac 1) `python3 plugin/tests/run.py test_cost.PerLane` → exit 0 · Ran 0 tests in 8.3s (0 jobs, 14 at a time; slowest: ; cpu 5.9 s); 20 more green in the cache / OK [ran] [tree 98ca107c977839e83b23d9c6216459a5f67dda7f] [world c30dcdb9a4] (2026-12-01T05:50:25Z)
- (ac 2) `python3 plugin/tests/run.py test_cost.PerLane` → exit 0 · Ran 0 tests in 7.5s (0 jobs, 14 at a time; slowest: ; cpu 5.8 s); 20 more green in the cache / OK [ran] [tree 98ca107c977839e83b23d9c6216459a5f67dda7f] [world c30dcdb9a4] (2026-12-01T05:50:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 98ca107c9778] (2026-12-01T05:51:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 98ca107c9778] (2026-12-01T05:51:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 57c416e30ff5] (2026-12-01T05:52:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 57c416e30ff5] (2026-12-01T05:52:57Z)
- (audit intent) `fm audit run (findings deferred to T-9268)` → ok [tree 57c416e30ff5] (2026-12-01T05:52:58Z)
- (ac 1) `python3 plugin/tests/run.py test_cost.PerLane 2>&1 | tail -4` → exit 0 · Ran 21 tests in 23.5s (1 jobs, 14 at a time; slowest: PerLane 5s; cpu 14.9 s) / OK [ran] [tree 88be99f833d8] [world c30dcdb9a4] (2026-12-01T06:52:55Z)
- (ac 2) `python3 plugin/tests/run.py test_cost.PerLane 2>&1 | tail -4` → exit 0 · Ran 21 tests in 23.5s (1 jobs, 14 at a time; slowest: PerLane 5s; cpu 14.9 s) / OK [ran] [tree 88be99f833d8] [world c30dcdb9a4] (2026-12-01T06:52:55Z)
- (audit self) `re-read the cost.py --top path and its test after commit 6b321e2c54: the sort now uses equiv(u) (the same input-equivalent weights as the median and lane shares; u holds the four short-name kinds equiv reads), header and count unchanged, top 0 and negative still clamp to 0; new test ranks a 1M cache-read run (≈100k equiv) below a 150k input run; PerLane class 21 green, test_cost 170 green` → clean: no findings; CHANGELOG line kept as the repo's per-task convention [tree 88be99f833d8] (2026-12-01T06:57:07Z)
- `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 63 tests in 135.0s (30 jobs, 14 at a time; slowest: TurnWaste 5s, SkillUsage 2s, SessionStartAddonsInBudget.test_the_profile_repo_config_and_routines_fit_the_session_start_budget 2s; cpu 55.6 s; waited 82 s of 135 s wall for a slot (61%), 671 s summed over jobs; left free slots to others: a priority run 13 s of 135 s wall); 136 more green in the cache / OK [ran] [tree 88be99f833d8] [world c30dcdb9a4] (2026-12-01T06:57:19Z)
- (audit self) `self: re-read the --top path after 6b321e2c54; cost sort now equiv(u); PerLane 21 green, test_cost 170 green, evidence run OK` → no findings [tree 88be99f833d8] (2026-12-01T06:57:40Z)
- (ac 1) `python3 plugin/tests/run.py test_cost.PerLane` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 14 at a time; slowest: ; cpu 5.6 s); 21 more green in the cache / OK [ran] [tree 88be99f833d810399053ad83bd5b4e6f9226f5cc] [world c30dcdb9a4] (2026-12-01T06:59:18Z)
- (ac 2) `python3 plugin/tests/run.py test_cost.PerLane` → exit 0 · Ran 0 tests in 6.8s (0 jobs, 14 at a time; slowest: ; cpu 5.6 s); 21 more green in the cache / OK [ran] [tree 88be99f833d810399053ad83bd5b4e6f9226f5cc] [world c30dcdb9a4] (2026-12-01T06:59:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 88be99f833d8] (2026-12-01T07:00:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 88be99f833d8] (2026-12-01T07:00:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 88be99f833d8] (2026-12-01T07:00:52Z)
## Log
- 2026-11-22T20:02:43Z created
- 2026-12-01T03:41:47Z set scope=['plugin/lib/sampo/cost.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_cost.py']
- 2026-12-01T05:40:44Z lane: ~/.claude/foreman.lanes/T-5967 on foreman/T-5967
- 2026-12-01T05:40:50Z focused
- 2026-12-01T05:40:50Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-12-01T05:41:08Z focused
- 2026-12-01T05:49:31Z done
- 2026-12-01T05:49:42Z committed 863c06b9c0 (4 files)
- 2026-12-01T05:50:05Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T06:19:52Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6823 (session 34d9fb0b)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T06:57:33Z scope: CHANGELOG.md carries the builder's per-task line (the repo's convention for every PERFORMANCE close); kept, not a new edit
- 2026-12-01T06:58:09Z done
- 2026-12-01T06:59:02Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T07:36:40Z merged foreman/T-5967 in merge train
- 2026-12-01T07:36:44Z lane removed: ~/.claude/foreman.lanes/T-5967
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- T-6659 [FIX L, active, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix …
- decision 2026-11-27: [costly] [confidence: 60%] Headless drive kick is opt-in per project (sampo lane mode headless on), off by default; the brief's drive-hook wording r…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py; re-ground the plan against them before editing
## Measurements
unattributed rows printed in sampo cost --per-lane: 539 → 10 (+ one count line); output 2175 → 1650 lines, 178.1 KB → 112.9 KB (real ledger, default --top 10 vs --top 1000)
## Plan gaps
- failed first: step 1 Red first: in plugin/tests/test_cost.py class PerLane add a test with 5 unattributed subagents of d…
## Files touched
- plugin/tests/test_cost.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
- CHANGELOG.md
