---
id: T-5687
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_cli.py, plugin/tests/test_lanes.py, docs/map/ops-3.md, plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/lane_overlap.py]
depends_on: []
source: user
created: 2026-11-22T06:09:12Z
updated: 2026-11-22T20:30:10Z
builder_model: sonnet
base: 5d98f2aaf8180c24b3f45abdfcdd82a234ac68c4
base_tree: 13acb7d4a03abc4cf4d1e5f23eae367a45bfbd57
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:28:45Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py]
review_tree: a9828cd1499a
builder_returned: 2026-11-22T06:56:02Z
reviewed_tip: 502003d5cafb58307c23351a41ee863fcf27d9d7
accepted_at: 1795356560.4
lane_stop_tip: 3ddead24cf827b59fb2aa26ed8bcaba78048caff
recoveries: [merge_conflict@2026-11-22T08:50:15Z]
pilot_for: 2026-11-22T06:56:02Z
lane_stop: merged 2026-11-22T15:10:09Z
ptier: normal
ptier_why: claimed M; 7 files; 218 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lane_preview.py, 1 left out
verified: strong
unproven: [docs, perf-typed]
---
# Short task and lane views for subagents: sampo task show and sampo lane show print a…
## Raw request
> PERFORMANCE: Short task and lane views for subagents: sampo task show and sampo lane show print a compact view (criteria, steps, open evidence) by default for agents, with --full for the rest (~1 Mtok a day)
> CONTEXT: the user 2026-11-22: "automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "pedal to the metal". Mined from 331 subagent transcripts (2026-11-18 to 11-21) in ~/.cache/claude-ops/automation-builders.md; savings in Mtok a day of cache reads, ~170 a day in all.
## Interpretation
Reading 1: from inside a lane (a builder always works in one: cli.resolve sets p.lane, as lanes.start :675 relies on), sampo task show ID prints a compact text view by default (header, criteria with their verify command and checked mark, steps with done and current mark, and the open evidence: steps and criteria with none) and a last line naming --full; sampo lane list prints the lane own row plus a count of the others and names --all; --json, --story and --full are unchanged everywhere, and the main checkout prints what it prints today. Reading 2: key the compact view on the subagent (agent_id in the hook payload). Ruled out: the CLI cannot see it (hooks.py:3897-3902 says so) and rewriting the command in PreToolUse needs updatedInput, which hooks.py does not use yet (T-5500 is only planned). Premise gap: there is no sampo lane show verb; the lane verb workflows call is sampo lane list (lanes.py:785), so that is the one given the compact form. task show --full already means the brief then its story (cli.py:838-847, :9425); that meaning stays, so --full is the rest.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo task show ID from inside a lane prints a compact view with the criteria, steps and open evidence in about 600 characters, and names --full for the rest — verify with `python3 plugin/tests/run.py test_cli -k test_task_show_in_a_lane_is_compact`
- [x] --full, --story and --json print what they print today from a lane, and the main checkout prints the whole brief as before — verify with `python3 plugin/tests/run.py test_cli -k test_task_show_full_json_and_main_checkout_are_unchanged`
- [x] sampo lane list from inside a lane prints its own lane row and a count of the others, with --all for every lane (a compact lane view for subagents) — verify with `python3 plugin/tests/run.py test_lanes -k test_lane_list_in_a_lane_is_compact`
## Non-goals
No agent detection in the hook layer, no updatedInput. No change to --json, --story or --full output, nor to the main checkout view. No sampo lane show verb is added. No change to task state or what the brief file holds.
## Approach (options → choice → why)
1) Detect the agent through the environment or a PreToolUse rewrite adding --compact. Fails if nothing in the CLI environment names a subagent (hooks.py:3897-3902) and updatedInput is unbuilt: the rewrite cannot be written today.
2) Use what exists: p.lane from cli.resolve (a builder is always in a lane) plus Brief.acceptance, steps, has_evidence (core.py:4513, :4732, :4857 verify_cmds): a render_compact(b) in cli.py beside the show branch (:838-855), and a compact branch in lanes.py list (:785): rows for the caller lane (tasks whose lane equals p.lane) and the count of the rest. Fails if the main thread works from inside a lane (it gets the compact view and must say --full): the last line names the flag, JSON is untouched.
3) Do less: compact view for task show only, leave lane list alone. Covers the larger call (task show 36 builder calls at 7,165 chars each) and leaves the 23 lane list calls at 6,924; fails to cover lane views.
Choice 2 (80%): a lane is the one signal the CLI has, the flag is the escape hatch, and the machine-readable paths do not move.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, docs/map/files-lib-4.md, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-3707, T-3994, T-3995, T-4007, T-4015.
## Execution prompt
## Steps
1. [x] Tests first (red): plugin/tests/test_cli.py gets the two task show tests (a task made in the main checkout, then sampo task show with cwd set to a git worktree that sampo resolves as a lane: use the lane helper pattern of test_lanes.py LaneStart.lane_with_brief :4042 and fm(..., cwd=path)); plugin/tests/test_lanes.py gets test_lane_list_in_a_lane_is_compact in LaneStart (:4030) or the class holding the lane list tests
2. [x] cli.py task show (:838-855): after the --full and --story branches and when not args.json and p.lane is set, print render_compact(b) (new, near need_brief): id, title, type tier status; criteria as N [x or space] text :: verify; steps as N [x or space] text with the current one marked; open evidence line naming the criteria and steps with none; last line: sampo task show ID --full for the rest; keep every string through c.plain and c.fit
3. [x] lanes.py list (:785-840): when p.lane and not --all, keep only the row whose path equals p.lane (and its andon, stalled and check notes), then one line: N other lanes (sampo lane list --all); add the --all meaning for list to the help text of the lane parser (cli.py, the --all option); JSON output keeps every lane
4. [x] Run test_cli -k task_show, test_lanes -k lane_list and the existing task show tests (test_cli.py:392-419 use --json); grep skills and docs that say what task show prints from a lane
## Resume here
<!-- auto -->
- 2026-11-22T06:55:05Z step 1/4: Tests first (red): plugin/tests/test_cli.py gets the two task show tests (a task made in the main checkout, then sampo task show with cwd set to a git worktree that sampo resolves as a lane: use the lane helper pattern of test_lanes.py LaneStart.lane_with_brief :4042 and fm(..., cwd=path)); plugin/tests/test_lanes.py gets test_lane_list_in_a_lane_is_compact in LaneStart (:4030) or the class holding the lane list tests
- git: worktree-agent-ab34796df0fa56c3b; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/lanes.py, docs/map/ops-3.md
## Docs impact
docs/map/ops-3.md (the T-5687 bullet); the --full and --all help text in cli.py
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cli -k test_task_show_in_a_lane_is_compact` → ✗ exit 1 · Ran 1 tests in 8.4s (1 jobs, 16 at a time; slowest: TaskShowInALane 1s; cpu 4.7 s) / FAILED (1 classes: test_cli.TaskShowInALane) [ran] [tree 354605b36846] [world c30dcdb9a4] (2026-11-22T06:31:28Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_lane_list_in_a_lane_is_compact` → ✗ exit 1 · Ran 1 tests in 16.9s (1 jobs, 16 at a time; slowest: LaneListCompact 1s; cpu 1.4 s; waited 14 s of 17 s wall for a slot (83%), 14 s summed over jobs) / FAILED (1 classes: test_lanes.LaneListCompact) [ran] [tree 354605b36846] [world c30dcdb9a4] (2026-11-22T06:31:48Z)
- (step 2) `python3 plugin/tests/run.py test_cli -k test_task_show_` → ✗ exit 1 · Ran 2 tests in 3.3s (1 jobs, 16 at a time; slowest: TaskShowInALane 1s; cpu 1.6 s) / FAILED (1 classes: test_cli.TaskShowInALane) [ran] [tree 8a120f5b23db] [world c30dcdb9a4] (2026-11-22T06:32:35Z)
- (step 2) `python3 plugin/tests/run.py test_cli -k test_task_show_` → exit 0 · Ran 2 tests in 7.6s (1 jobs, 16 at a time; slowest: TaskShowInALane 1s; cpu 1.5 s; waited 6 s of 8 s wall for a slot (72%), 6 s summed over jobs) / OK [ran] [tree 58ef7529f242] [world c30dcdb9a4] (2026-11-22T06:32:51Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k test_lane_list_in_a_lane_is_compact` → exit 0 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: LaneListCompact 1s; cpu 1.5 s) / OK [ran] [tree 58ef7529f242] [world c30dcdb9a4] (2026-11-22T06:33:00Z)
- (step 4) `python3 plugin/tests/run.py test_cli -k task_show` → exit 0 · Ran 2 tests in 6.5s (1 jobs, 16 at a time; slowest: TaskShowInALane 1s; cpu 1.6 s) / OK [ran] [tree 58ef7529f242] [world c30dcdb9a4] (2026-11-22T06:33:12Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k lane_list` → exit 0 · Ran 2 tests in 7.7s (2 jobs, 16 at a time; slowest: LaneListCompact 1s, Lanes 1s; cpu 2.0 s; waited 5 s of 8 s wall for a slot (67%), 7 s summed over jobs) / OK [ran] [tree 58ef7529f242] [world c30dcdb9a4] (2026-11-22T06:33:23Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k compact_warnings` → exit 0 · Ran 1 tests in 4.5s (1 jobs, 16 at a time; slowest: LaneListCompact 0s; cpu 1.3 s) / OK [ran] [tree a9828cd1499a] [world c30dcdb9a4] (2026-11-22T06:36:01Z)
- (step 6) `python3 plugin/tests/run.py test_lanes -k LaneList` → exit 0 · Ran 6 tests in 11.0s (2 jobs, 16 at a time; slowest: LaneList 3s, LaneListCompact 1s; cpu 2.9 s; waited 6 s of 11 s wall for a slot (58%), 7 s summed over jobs) / OK [ran] [tree a9828cd1499a] [world c30dcdb9a4] (2026-11-22T06:36:22Z)
- (step 7) `python3 plugin/tests/run.py test_cli -k TaskShowInALane` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: TaskShowInALane 1s; cpu 1.5 s) / OK [ran] [tree a9828cd1499a] [world c30dcdb9a4] (2026-11-22T06:36:26Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k preview` → ✗ exit 1 · run.py: no test matches test_lanes with -k preview [ran] [tree a9828cd1499a] [world c30dcdb9a4] (2026-11-22T06:36:33Z)
- (step 8) `python3 plugin/tests/run.py test_lanes -k overlap` → exit 0 · Ran 5 tests in 11.6s (2 jobs, 16 at a time; slowest: LaneList 2s, MergeTrain 2s; cpu 4.5 s; waited 8 s of 12 s wall for a slot (66%), 10 s summed over jobs) / OK [ran] [tree a9828cd1499a] [world c30dcdb9a4] (2026-11-22T06:36:48Z)
- (step 8) `python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 21 tests in 18.6s (2 jobs, 16 at a time; slowest: LaneListPreview 4s, Clashes 1s; cpu 10.7 s) / OK [ran] [tree a9828cd1499a] [world c30dcdb9a4] (2026-11-22T06:37:14Z)
- (step 9) `python3 plugin/tests/run.py test_kickoff` → exit 0 · Ran 17 tests in 31.9s (17 jobs, 16 at a time; slowest: Kickoff.test_a_task_with_no_steps_and_no_scope_still_reports 1s, Kickoff.test_a_failing_lane_preview_says_so_on_stderr 1s, Kickoff.test_the_verb_prints_under_20_lines_edits_nothing_and_speaks_json 1s; cpu 17.7 s; waited 19 s of 32 s wall for a slot (59%), 152 s summed over jobs) / OK [ran] [tree a9828cd1499a] [world c30dcdb9a4] (2026-11-22T06:37:51Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k test_task_show_in_a_lane_is_compact` → exit 0 · Ran 1 tests in 22.2s (1 jobs, 16 at a time; slowest: TaskShowInALane 1s; cpu 1.3 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree a9828cd1499a] [world c30dcdb9a4] (2026-11-22T06:40:34Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k test_task_show_full_json_and_main_checkout_are_unchanged` → exit 0 · Ran 1 tests in 22.9s (1 jobs, 16 at a time; slowest: TaskShowInALane 1s; cpu 1.4 s; waited 20 s of 23 s wall for a slot (88%), 20 s summed over jobs) / OK [ran] [tree a9828cd1499a] [world c30dcdb9a4] (2026-11-22T06:40:59Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k test_lane_list_in_a_lane_is_compact` → exit 0 · Ran 1 tests in 7.2s (1 jobs, 16 at a time; slowest: LaneListCompact 1s; cpu 1.5 s) / OK [ran] [tree a9828cd1499a] [world c30dcdb9a4] (2026-11-22T06:41:08Z)
- (step 10) `python3 plugin/tests/run.py test_cli -k TaskShowInALane` → ✗ exit 1 · Ran 6 tests in 17.1s (1 jobs, 16 at a time; slowest: TaskShowInALane 2s; cpu 2.5 s; waited 11 s of 17 s wall for a slot (66%), 11 s summed over jobs) / FAILED (1 classes: test_cli.TaskShowInALane) [ran] [tree 7560bd0ceae9] [world c30dcdb9a4] (2026-11-22T06:49:49Z)
- (step 11) `python3 plugin/tests/run.py test_lanes -k LaneListCompact` → ✗ exit 1 · Ran 5 tests in 10.5s (1 jobs, 16 at a time; slowest: LaneListCompact 2s; cpu 2.3 s; waited 5 s of 10 s wall for a slot (52%), 5 s summed over jobs) / FAILED (1 classes: test_lanes.LaneListCompact) [ran] [tree 7560bd0ceae9] [world c30dcdb9a4] (2026-11-22T06:50:01Z)
- (step 12) `python3 plugin/tests/run.py test_cli -k TaskShowInALane` → exit 0 · Ran 6 tests in 16.0s (1 jobs, 16 at a time; slowest: TaskShowInALane 2s; cpu 2.7 s; waited 12 s of 16 s wall for a slot (76%), 12 s summed over jobs) / OK [ran] [tree 3ba24e1d08a2] [world c30dcdb9a4] (2026-11-22T06:51:06Z)
- (step 13) `python3 plugin/tests/run.py test_lanes -k LaneListCompact` → ✗ exit 1 · Ran 5 tests in 6.4s (1 jobs, 16 at a time; slowest: LaneListCompact 2s; cpu 2.2 s) / FAILED (1 classes: test_lanes.LaneListCompact) [ran] [tree 3ba24e1d08a2] [world c30dcdb9a4] (2026-11-22T06:51:15Z)
- (step 13) `python3 plugin/tests/run.py test_lanes -k LaneListCompact` → exit 0 · Ran 5 tests in 3.5s (1 jobs, 16 at a time; slowest: LaneListCompact 2s; cpu 2.3 s) / OK [ran] [tree 8b8136786275] [world c30dcdb9a4] (2026-11-22T06:51:31Z)
- (step 14) `python3 plugin/tests/run.py test_cli -k TaskShow` → exit 0 · Ran 6 tests in 13.7s (1 jobs, 16 at a time; slowest: TaskShowInALane 2s; cpu 2.5 s; waited 10 s of 14 s wall for a slot (73%), 10 s summed over jobs) / OK [ran] [tree 8b8136786275] [world c30dcdb9a4] (2026-11-22T06:51:50Z)
- (step 15) `python3 plugin/tests/run.py test_lanes -k LaneList` → exit 0 · Ran 9 tests in 9.8s (2 jobs, 16 at a time; slowest: LaneListCompact 4s, LaneList 4s; cpu 3.7 s) / OK [ran] [tree 8b8136786275] [world c30dcdb9a4] (2026-11-22T06:52:02Z)
- (step 15) `python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 8 tests in 20.5s (1 jobs, 16 at a time; slowest: LaneListPreview 3s; cpu 10.0 s); 13 more green in the cache / OK [ran] [tree 8b8136786275] [world c30dcdb9a4] (2026-11-22T06:52:33Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k test_task_show_in_a_lane_is_compact` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: TaskShowInALane 0s; cpu 1.2 s) / OK [ran] [tree 232991b5d09b] [world c30dcdb9a4] (2026-11-22T06:54:05Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k test_task_show_full_json_and_main_checkout_are_unchanged` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: TaskShowInALane 1s; cpu 1.3 s) / OK [ran] [tree 232991b5d09b] [world c30dcdb9a4] (2026-11-22T06:54:09Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k test_lane_list_in_a_lane_is_compact` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: LaneListCompact 1s; cpu 1.4 s) / OK [ran] [tree 232991b5d09b] [world c30dcdb9a4] (2026-11-22T06:54:14Z)
- (audit intent) `re-read criteria against round-1 fix 3ddead24c` → short task and lane views inside a builder's own lane; 20350 to 1393 chars [tree 232991b5d09b] (2026-11-22T06:56:19Z)
- (audit adversary) `checked that nothing a reader needs is cut` → criteria and verify commands printed whole; red runs listed as open [tree 232991b5d09b] (2026-11-22T06:56:20Z)
- (audit edge) `walked fallback tests` → no own row falls back to full list; partial scan keeps its line; alone prints no count [tree 232991b5d09b] (2026-11-22T06:56:20Z)
- (audit operator) `read the --all help and the lead path` → a lead in another lane gets the full view; --full, --json and main checkout unchanged [tree 232991b5d09b] (2026-11-22T06:56:20Z)
- (audit maintainer) `read render_compact and warn_lines keep` → one render helper; 600-char target revised by keeping criteria whole [tree 232991b5d09b] (2026-11-22T06:56:20Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k test_task_show_in_a_lane_is_compact` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: TaskShowInALane 1s; cpu 1.4 s) / OK [ran] [tree 5e54c7aaaada] [world c30dcdb9a4] (2026-11-22T14:07:59Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k test_task_show_full_json_and_main_checkout_are_unchanged` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: TaskShowInALane 1s; cpu 1.5 s) / OK [ran] [tree 5e54c7aaaada] [world c30dcdb9a4] (2026-11-22T14:08:07Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k test_lane_list_in_a_lane_is_compact` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: LaneListCompact 1s; cpu 1.7 s) / OK [ran] [tree 5e54c7aaaada] [world c30dcdb9a4] (2026-11-22T14:08:14Z)
- (audit intent) `recovery re-homed the compact view into trunk's _show_one (T-5599 multi-id); ac 1-3 evidence green; test_task_multi green; shape trio green` → pass: task show and lane list inside the builder's own lane print the short view; --full and --all give the rest [tree 5e54c7aaaada] (2026-11-22T14:09:18Z)
- (audit adversary) `checked a lead cd'd into another lane` → pass: the check is on the task's own lane, so others get the full view [tree 5e54c7aaaada] (2026-11-22T14:09:18Z)
- (audit edge) `checked --section, --full, --story, --json and multi-id` → pass: compact runs after those, per id under its header [tree 5e54c7aaaada] (2026-11-22T14:09:18Z)
- (audit operator) `checked output size` → pass: about 7,000 characters saved per builder call (from transcripts) [tree 5e54c7aaaada] (2026-11-22T14:09:18Z)
- (audit maintainer) `read _show_one, render_compact, the lane list branch` → pass: trunk's helper kept, old single-id body not revived [tree 5e54c7aaaada] (2026-11-22T14:09:19Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k test_task_show_in_a_lane_is_compact` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: TaskShowInALane 0s; cpu 1.2 s) / OK [ran] [tree 3f96dd53ea08] [world c30dcdb9a4] (2026-11-22T18:44:59Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k test_task_show_full_json_and_main_checkout_are_unchanged` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: TaskShowInALane 0s; cpu 1.4 s) / OK [ran] [tree 3f96dd53ea08] [world c30dcdb9a4] (2026-11-22T18:44:59Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k test_lane_list_in_a_lane_is_compact` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: LaneListCompact 1s; cpu 1.6 s) / OK [ran] [tree 3f96dd53ea08] [world c30dcdb9a4] (2026-11-22T18:44:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 502003d5c)` → as recorded before the merge, after lane tip 502003d5c [tree 3f96dd53ea08] (2026-11-22T18:44:59Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 502003d5c)` → as recorded before the merge, after lane tip 502003d5c [tree 3f96dd53ea08] (2026-11-22T18:44:59Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 502003d5c)` → as recorded before the merge, after lane tip 502003d5c [tree 3f96dd53ea08] (2026-11-22T18:44:59Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 502003d5c)` → as recorded before the merge, after lane tip 502003d5c [tree 3f96dd53ea08] (2026-11-22T18:44:59Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 502003d5c)` → as recorded before the merge, after lane tip 502003d5c [tree 3f96dd53ea08] (2026-11-22T18:44:59Z)
## Log
- 2026-11-22T06:09:12Z created
- 2026-11-22T06:24:53Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-22T06:24:58Z planned: it has criteria and steps
- 2026-11-22T06:27:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5687.builder.md
- 2026-11-22T06:28:45Z focused
- 2026-11-22T06:28:45Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:31:08Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_lanes.py']
- 2026-11-22T06:33:44Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_lanes.py', 'docs/map/ops-3.md']
- 2026-11-22T06:35:47Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_lanes.py', 'docs/map/ops-3.md', 'plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/lane_overlap.py']
- 2026-11-22T06:42:11Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:56:02Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:22:22Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/cli.py
- 2026-11-22T08:50:15Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ab34796df0fa56c3b removed, work kept on worktree-agent-ab34796df0fa56c3b — recovery 1 of 2: merge conflict
- 2026-11-22T14:04:58Z set priority=urgent
- 2026-11-22T14:05:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5687.builder.md
- 2026-11-22T14:05:52Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a4c94a4cc52a0f8c1: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T14:05:52Z focused
- 2026-11-22T14:08:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T15:10:09Z merged worktree-agent-a4c94a4cc52a0f8c1 in merge train
- 2026-11-22T18:45:08Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T18:45:20Z done
- 2026-11-22T18:45:20Z land: close commit pending
- 2026-11-22T20:30:08Z committed c506efbb8 (1 file)
- 2026-11-22T20:30:09Z land: close committed
- 2026-11-22T20:30:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4c94a4cc52a0f8c1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5685 [PERFORMANCE M, active, 4 steps] One short startup line for fm-* agents: the SessionStart and compaction context for…
- T-5686 [PERFORMANCE M, active, 4 steps] Auto-evidence recognises more command shapes: a test command already run green at the…
- T-5684 [PERFORMANCE M, active, 4 steps] Resume brief for recovered lanes: a recovered lane's brief carries what the last builder…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/test…
## Close fields
CHANGELOG: sampo task show and sampo lane list print a short view from inside a builder's lane, with --full, --all, --json and the main checkout unchanged (T-5687)
TITLE: Short task and lane views for builders in their lane (T-5687)
LESSON: A view a subagent reads should carry only what its own lane needs; the full brief and every other lane's row stay one flag away, not in the default output.
NUMBERS: task show output in a lane for T-5687: 20350 → 1208 chars (wc -c of sampo task show --full vs plain show); sampo lane list lines in a lane: one row per open lane (123 others) → 2 lines (wc -l)
DOCS: docs/map/ops-3.md (the T-5687 bullet); the --full and --all help text in cli.py
## Preflight
Changed in scope since this was planned (2026-11-22): docs/map/ops-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measurements
task show output in a lane for T-5687: 20350 → 1208 chars (wc -c of sampo task show --full vs plain show); sampo lane list lines in a lane: one row per open lane (123 others) → 2 lines (wc -l)
## Lessons
- A view a subagent reads should carry only what its own lane needs; the full brief and every other lane's row stay one flag away, not in the default output.
## Files touched
- plugin/tests/test_cli.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- docs/map/ops-3.md
- plugin/lib/sampo/lane_preview.py
- plugin/lib/sampo/lane_overlap.py
