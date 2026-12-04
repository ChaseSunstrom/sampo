---
id: T-5594
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/agents/fm-builder.md]
depends_on: []
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-22T20:00:11Z
builder_model: sonnet
base: 5d98f2aaf8180c24b3f45abdfcdd82a234ac68c4
base_tree: 13acb7d4a03abc4cf4d1e5f23eae367a45bfbd57
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:28:35Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/agents/fm-builder.md]
review_tree: 1e83d6276d3f
builder_returned: 2026-11-22T07:10:14Z
reviewed_tip: 425411a6e922b795dbd2b4c58cd9498b77099277
accepted_at: 1795356617.1
lane_stop_tip: 2fec5ad43cf6c45d965f74733e867fa554742b54
recoveries: [merge_conflict@2026-11-22T08:50:20Z]
pilot_for: 2026-11-22T07:10:14Z
lane_stop: merged 2026-11-22T15:10:10Z
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-builder.md
verified: strong
unproven: [docs, perf-typed]
---
# SubagentStart package for builders: the hook inlines the brief and base-check result,…
## Raw request
> PERFORMANCE: SubagentStart package for builders: the hook inlines the brief and base-check result, focuses the task and takes the lease, and SubagentStop drops it, so a builder opens without its preamble calls. 209 builders opened with 571 preamble calls; 528 lease calls (~2.7M a day)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1: the SubagentStart hook itself inlines the brief and the base-check result, focuses the task and takes the lease for a builder (the request wording). Reading 2: the same outcome, a builder that opens with no preamble calls and takes no lease by hand, reached through the one call every builder already makes (sampo lane start ID, lanes.py:675-730) plus the launch prompt and a SubagentStop release. Reading 1 cannot be built as worded: the SubagentStart payload carries agent_id and agent_type only (plugin/tests/fixtures/hook_payloads.json:13), no prompt and no task, and a task is bound to an agent only after focus sets its lane (hooks.py:7415 _mark_builder matches agent-ID), so a hook can only guess which brief a starting builder holds when launches are parallel (brief --ready launches all in one message); a brief of 15-24 KB also cannot ride a hook (additionalContext over ~10 KB spills to a file) or a Bash result (plugin/hooks/compact:14 LIMIT 6000 chars cuts the middle), while Read is not cut. Reading 2 is taken.
## Assumptions (confidence)
## Acceptance criteria
- [x] lane start takes the leases for the task's concrete scope files under the task id and prints them, so a builder takes none by hand — verify with `python3 plugin/tests/run.py test_lanes -k test_start_takes_the_scope_leases`
- [x] the launch prompt tells the builder to Read the brief and run sampo lane start ID in its first message (builder opens without its preamble calls) — verify with `python3 plugin/tests/run.py test_builder -k test_the_launch_prompt_opens_with_read_and_lane_start`
- [x] SubagentStop drops the task leases a returned builder holds (lease calls end) and keeps the lane pre-claim — verify with `python3 plugin/tests/run.py test_builder_mark -k test_a_returned_builder_drops_its_leases`
- [x] the agent contract no longer asks a builder to claim files by hand or to read the brief before focus — verify with `python3 plugin/tests/run.py test_builder -k test_the_contract_leaves_leases_to_lane_start`
## Non-goals
No hook that guesses which task a starting agent holds, and no inline brief in a hook or in lane start output (size caps above). Not the reviewer, scout or recon starts (hooks.py:7396-7412 subagent_context for non-builders stays). sampo focus stays for the main thread and hand-made lanes. Not the contract copy in the brief (T-5595) and not the code-start card (T-5682).
## Approach (options → choice → why)
1) Hook pairing: subagent_context (hooks.py:7396, returns None for fm-builder today) pairs a starting builder with the oldest briefed task that has no lane, injects its brief and runs focus. Fails if two builders start at once and the order differs from the brief order: the wrong brief or focus lands on a builder, which then edits under another task criteria; and fails on size (brief over the hook and Bash caps).
2) Use what exists: make sampo lane start (lanes.py:675-730, T-3958; 14 of 100 builders call it, 83 call sampo focus by hand) the whole opening. It already does base check, focus and steps; add the scope leases (a bus helper beside preclaim, bus.py:529, using _claim bus.py:515, tagged with the task id and the caller session, a conflict is a printed note never a refusal), change the launch prompt (agent_prompt lanes.py:1090, also used at lanes.py:1270 and :1740) to say: Read PATH and run sampo lane start T-ID in the same first message, and release the task leases at SubagentStop (hooks._mark_builder returned path hooks.py:7415-7455 calls bus.release(p, tid, preclaim=False), bus.py:545, which keeps the lane pre-claim). The id comes from the prompt so no pairing is guessed. Fails if builders keep serialising the two calls or keep taking leases by hand: the contract text that asks for it (fm-builder.md:13-14 read it first, :57-58 claim before editing) changes with the code and a test pins the new words.
3) Do less: leases only (lane start takes them, SubagentStop drops them, contract rule goes), leave the prompt and the Read-then-focus opening alone. Removes the 528 lease calls, none of the 209 opening turns; fails to meet a builder opens without its preamble calls.
Choice 2 (82%): the lease calls and the opening turns both come from one deterministic call keyed by the id in the prompt; the hook half is limited to SubagentStop, which already finds the builder task.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_hooks.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py; past FIXes T-3707, T-3955, T-3994, T-3995, T-4021.
## Execution prompt
## Steps
1. [x] Tests first (red): LaneStart in plugin/tests/test_lanes.py:4030 gets test_start_takes_the_scope_leases (a scope file is leased under the task id after lane start, bus leases file); plugin/tests/test_builder_mark.py gets test_a_returned_builder_drops_its_leases (hooks._mark_builder(pl, True), test file pattern at :36-51); plugin/tests/test_builder.py Brief class gets test_the_launch_prompt_opens_with_read_and_lane_start and test_the_contract_leaves_leases_to_lane_start
2. [x] bus.py: add take_scope(p, task_id, files, seconds=LEASE_S) beside preclaim (:529): one lock, _claim (:515) per concrete file under the caller session (_sid of cli.session()), a held overlap returns (file, holder) pairs instead of refusing; lanes.start (lanes.py:675-730) calls it after cli.cmd_focus (~:716) for the scope filter builder_brief uses (lanes.py:3276, no globs) and adds a Leases line to its text and json
3. [x] lanes.agent_prompt (lanes.py:1090) takes the task id (derive it from the T-NNNN.builder.md path: callers lanes.py:1270, :1740 race, :3342 brief) and says: Read PATH and run sampo lane start T-ID in your first message, both calls in one turn, then work the task; keep the path in the text (test_lanes.py:1997 and :2158 assert it)
4. [x] hooks._mark_builder (hooks.py:7415-7455): inside the existing try, after the returned mark for a matched task, free that task's leases with the bus function at bus.py:545 (preclaim=False keeps the lane pre-claim); no new hook entry, same bookkeeping-never-raises rule
5. [x] plugin/agents/fm-builder.md: lines 13-14 (read it first) become the one first message with both calls; rule at lines 57-58 says lane start claimed the scope files and sampo lease take is for a file outside scope, drop is automatic; test_lanes.py:1719 derives its rule list from the file so it follows; run the four new tests and test_builder_mark, test_lanes -k LaneStart
## Resume here
<!-- auto -->
- 2026-11-22T06:56:36Z step 1/5: Tests first (red): LaneStart in plugin/tests/test_lanes.py:4030 gets test_start_takes_the_scope_leases (a scope file is leased under the task id after lane start, bus leases file); plugin/tests/test_builder_mark.py gets test_a_returned_builder_drops_its_leases (hooks._mark_builder(pl, True), test file pattern at :36-51); plugin/tests/test_builder.py Brief class gets test_the_launch_prompt_opens_with_read_and_lane_start and test_the_contract_leaves_leases_to_lane_start
- git: worktree-agent-ad5f3c00a779f74a1; 0 uncommitted
## Docs impact
plugin/agents/fm-builder.md (the builder contract the brief copies: opening, lane start leases, outside-scope lease take)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_start_takes_the_scope_leases` → ✗ exit 1 · Ran 2 tests in 8.5s (1 jobs, 16 at a time; slowest: LaneStart 2s; cpu 5.3 s) / FAILED (1 classes: test_lanes.LaneStart) [ran] [tree 1b377140e743] [world c30dcdb9a4] (2026-11-22T06:31:52Z)
- (step 1) `python3 plugin/tests/run.py test_builder_mark -k test_a_returned_builder_drops_its_leases` → ✗ exit 1 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: BuilderMark 0s; cpu 1.1 s) / FAILED (1 classes: test_builder_mark.BuilderMark) [ran] [tree 1b377140e743] [world c30dcdb9a4] (2026-11-22T06:31:58Z)
- (step 1) `python3 plugin/tests/run.py test_builder -k test_the_launch_prompt_opens_with_read_and_lane_start` → ✗ exit 1 · Ran 1 tests in 14.0s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.2 s; waited 12 s of 14 s wall for a slot (83%), 12 s summed over jobs) / FAILED (1 classes: test_builder.Brief) [ran] [tree 1b377140e743] [world c30dcdb9a4] (2026-11-22T06:32:13Z)
- (step 1) `python3 plugin/tests/run.py test_builder -k test_the_contract_leaves_leases_to_lane_start` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.1 s) / FAILED (1 classes: test_builder.Brief) [ran] [tree 1b377140e743] [world c30dcdb9a4] (2026-11-22T06:32:21Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k test_start_takes_the_scope_leases` → exit 0 · Ran 2 tests in 17.0s (1 jobs, 16 at a time; slowest: LaneStart 2s; cpu 2.2 s; waited 13 s of 17 s wall for a slot (77%), 13 s summed over jobs) / OK [ran] [tree be9caedc2e74] [world c30dcdb9a4] (2026-11-22T06:34:12Z)
- (step 3) `python3 plugin/tests/run.py test_builder -k test_the_launch_prompt_opens_with_read_and_lane_start` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.2 s) / OK [ran] [tree 1d2306cd648b] [world c30dcdb9a4] (2026-11-22T06:34:39Z)
- (step 4) `python3 plugin/tests/run.py test_builder_mark -k test_a_returned_builder_drops_its_leases` → exit 0 · Ran 1 tests in 16.7s (1 jobs, 16 at a time; slowest: BuilderMark 0s; cpu 1.2 s; waited 15 s of 17 s wall for a slot (89%), 15 s summed over jobs) / OK [ran] [tree 00f77b1c3005] [world c30dcdb9a4] (2026-11-22T06:35:21Z)
- (step 5) `python3 plugin/tests/run.py test_builder -k test_the_contract_leaves_leases_to_lane_start` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.1 s) / OK [ran] [tree a5e44d3f7613] [world c30dcdb9a4] (2026-11-22T06:36:00Z)
- (step 5) `python3 plugin/tests/run.py test_builder_mark` → exit 0 · Ran 4 tests in 23.2s (1 jobs, 16 at a time; slowest: BuilderMark 3s; cpu 8.3 s; waited 6 s of 23 s wall for a slot (28%), 6 s summed over jobs) / OK [ran] [tree a5e44d3f7613] [world c30dcdb9a4] (2026-11-22T06:36:37Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k LaneStart` → exit 0 · Ran 12 tests in 19.1s (1 jobs, 16 at a time; slowest: LaneStart 5s; cpu 4.3 s; waited 12 s of 19 s wall for a slot (64%), 12 s summed over jobs) / OK [ran] [tree a5e44d3f7613] [world c30dcdb9a4] (2026-11-22T06:36:59Z)
- (step 5) `python3 plugin/tests/run.py test_builder` → exit 0 · Ran 76 tests in 159.1s (38 jobs, 16 at a time; slowest: Brief 4s, EvidenceForms 4s, BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 3s; cpu 45.0 s; waited 141 s of 159 s wall for a slot (89%), 1524 s summed over jobs); 4 more green in the cache / OK [ran] [tree a5e44d3f7613] [world c30dcdb9a4] (2026-11-22T06:39:43Z)
- (step 5) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 42 tests in 160.9s (37 jobs, 16 at a time; slowest: Approvals 4s, Bus 3s, Watch.test_a_resumed_session_keeps_its_watcher 2s; cpu 33.0 s; waited 147 s of 161 s wall for a slot (91%), 1557 s summed over jobs); 31 more green in the cache / OK [ran] [tree a5e44d3f7613] [world c30dcdb9a4] (2026-11-22T06:42:30Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k BuilderContractOneSource` → exit 0 · Ran 3 tests in 6.7s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s) / OK [ran] [tree a5e44d3f7613] [world c30dcdb9a4] (2026-11-22T06:42:41Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k race` → exit 0 · Ran 8 tests in 16.6s (7 jobs, 16 at a time; slowest: DesignRace.test_score_writes_the_design_race_into_the_approach_once 2s, PlanRace 1s, DesignRace.test_a_tier_change_after_the_race_cant_land_a_spike_on_main 1s; cpu 4.9 s; waited 14 s of 17 s wall for a slot (87%), 22 s summed over jobs) / OK [ran] [tree a5e44d3f7613] [world c30dcdb9a4] (2026-11-22T06:43:05Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k test_start_takes_the_scope_leases` → exit 0 · Ran 2 tests in 7.4s (1 jobs, 16 at a time; slowest: LaneStart 2s; cpu 2.1 s) / OK [ran] [tree 1e83d6276d3f] [world c30dcdb9a4] (2026-11-22T06:43:35Z)
- (step 5) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 29 tests in 124.0s (20 jobs, 16 at a time; slowest: ClaimsReview 4s, Lifecycle 1s, Stop.test_claims_about_other_steps_or_tasks_do_not_trip_the_gate 1s; cpu 24.7 s; waited 109 s of 124 s wall for a slot (88%), 508 s summed over jobs); joined 1 (11 tests green in a run beside this one) / OK [ran] [tree 1e83d6276d3f] [world c30dcdb9a4] (2026-11-22T06:45:57Z)
- (step 5) `python3 plugin/tests/run.py test_builder_mark -k test_a_returned_builder_drops_only_its_scope_leases` → ✗ exit 1 · Ran 1 tests in 5.2s (1 jobs, 16 at a time; slowest: BuilderMark 0s; cpu 1.1 s) / FAILED (1 classes: test_builder_mark.BuilderMark) [ran] [tree edc01a49cad3] [world c30dcdb9a4] (2026-11-22T06:58:02Z)
- (step 5) `python3 plugin/tests/run.py test_builder_mark` → exit 0 · Ran 0 tests in 4.6s (0 jobs, 16 at a time; slowest: ; cpu 3.8 s); 5 more green in the cache / OK [ran] [tree 2d58f7792fb3] [world c30dcdb9a4] (2026-11-22T06:58:39Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start` → ✗ exit 1 · Ran 1 tests in 32.1s (1 jobs, 16 at a time; slowest: LaneStart 6s; cpu 1.6 s; waited 19 s of 32 s wall for a slot (58%), 19 s summed over jobs) / FAILED (1 classes: test_lanes.LaneStart) [ran] [tree 50bbe09270e0] [world c30dcdb9a4] (2026-11-22T07:01:15Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k LaneStart` → exit 0 · Ran 13 tests in 32.9s (1 jobs, 16 at a time; slowest: LaneStart 11s; cpu 4.8 s; waited 20 s of 33 s wall for a slot (61%), 20 s summed over jobs) / OK [ran] [tree b6f7ac6a9a88] [world c30dcdb9a4] (2026-11-22T07:02:25Z)
- (step 5) `python3 plugin/tests/run.py test_bus -k scope_entry_is_normalised -k symbol_lease_is_held -k racing_task_names` → ✗ exit 1 · Ran 3 tests in 29.8s (3 jobs, 16 at a time; slowest: Lease.test_a_symbol_lease_is_held_only_by_an_overlapping_symbol_or_the_whole_file 1s, Lease.test_ … _on_its_symbol_and_a_directory_names_no_file 1s, Lease.test_a_racing_task_names_no_scope_lease 1s; cpu 2.1 s; waited 25 s of 30 s wall for a slot (85%), 66 s summed over jobs) / FAILED (3 classes: test_bus.Lease.test_a_racing_task_names_no_scope_lease, test_bus.Lease.test_a_scope_entry_is_normalised_and_split_on_its_symbol_and_a_directory_names_no_file, test_bus.Lease.test_a_symbol_lease_is_held_only_by_an_overlapping_symbol_or_the_whole_file) [ran] [tree a7e5cf1c29c7] [world c30dcdb9a4] (2026-11-22T07:04:26Z)
- (step 5) `python3 plugin/tests/run.py test_bus -k scope_entry_is_normalised -k symbol_lease_is_held -k racing_task_names` → exit 0 · Ran 3 tests in 22.1s (3 jobs, 16 at a time; slowest: Lease.test_a_racing_task_names_no_scope_lease 1s, Lease.test_a_scope_entry_is_normalised_and_split_on_its_symbol_and_a_directory_names_no_file 1s, Lease.test_a_symbol_lease_is_held_only_by_an_overlapping_symbol_or_the_whole_file 1s; cpu 2.0 s; waited 20 s of 22 s wall for a slot (91%), 26 s summed over jobs) / OK [ran] [tree 7a4f9256f9bb] [world c30dcdb9a4] (2026-11-22T07:06:08Z)
- (step 5) `python3 plugin/tests/run.py test_bus test_builder_mark test_claims test_builder test_lanes -k LaneStart -k Lease -k BuilderMark -k Brief -k claim -k Claim` → exit 0 · Ran 104 tests in 36.4s (45 jobs, 16 at a time; slowest: LaneStart 13s, Stop 11s, Brief 4s; cpu 32.6 s; waited 23 s of 36 s wall for a slot (65%), 245 s summed over jobs) / OK [ran] [tree 7a4f9256f9bb] [world c30dcdb9a4] (2026-11-22T07:09:06Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k race -k brief -k Brief -k preclaim` → exit 0 · Ran 46 tests in 18.9s (41 jobs, 16 at a time; slowest: LaneRecovery 2s, DesignRace.test_score_writes_the_design_race_into_the_approach_once 2s, Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 2s; cpu 19.4 s; waited 16 s of 19 s wall for a slot (87%), 152 s summed over jobs) / OK [ran] [tree 7a4f9256f9bb] [world c30dcdb9a4] (2026-11-22T07:09:50Z)
- (audit intent) `read the brief's criteria against the lane's final diff` → lane start takes scope leases; SubagentStop drops them [tree 7a4f9256f9bb] (2026-11-22T07:11:06Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the final commit` → release drops only by=scope leases; main session's lease on the same task survives [tree 7a4f9256f9bb] (2026-11-22T07:11:06Z)
- (audit edge) `walked the tests for empty, oversized and odd inputs` → lock timeout is a note; ./x, file::sym, dirs and racing tasks handled by one helper [tree 7a4f9256f9bb] (2026-11-22T07:11:06Z)
- (audit operator) `read the output and refusals a user sees` → Leases line and JSON keys report what was taken [tree 7a4f9256f9bb] (2026-11-22T07:11:06Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → scope_targets shared by take_scope and preclaim [tree 7a4f9256f9bb] (2026-11-22T07:11:07Z)
- (audit intent) `recovery merged the accepted branch (2fec5ad43) onto trunk; kept trunk's Built-on sentence and fixer-mark test with the branch's lease rule and tests; criteria 1-4 tests green; test_builder test_bus test_builder_mark green; shape trio green` → pass: scope leases are tagged so a builder's return drops only them; a busy lease lock is a note; the Leases line and JSON keys report what was taken [tree 0c17d711ee6c] (2026-11-22T14:10:14Z)
- (audit adversary) `checked the main session's mid-edit lease with the same task id` → pass: kept, cleanup selects by tag [tree 0c17d711ee6c] (2026-11-22T14:10:15Z)
- (audit edge) `checked criterion 3's -k string` → pass: test renamed so its verify command matches (it ran 0 tests before) [tree 0c17d711ee6c] (2026-11-22T14:10:15Z)
- (audit operator) `checked a busy lock` → pass: lane start goes on and says leases not taken [tree 0c17d711ee6c] (2026-11-22T14:10:15Z)
- (audit maintainer) `read fm-builder.md and test_builder_mark` → pass: one lease rule; hand lease take only outside the scope [tree 0c17d711ee6c] (2026-11-22T14:10:15Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_start_takes_the_scope_leases` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: LaneStart.test_start_takes_the_scope_leases 1s, LaneStart.test_start_takes_the_scope_leases_but_not_one_another_session_holds 1s; cpu 2.2 s) / OK [ran] [tree 24b315c9de27] [world c30dcdb9a4] (2026-11-22T18:16:44Z)
- (ac 2) `python3 plugin/tests/run.py test_builder -k test_the_launch_prompt_opens_with_read_and_lane_start` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.2 s) / OK [ran] [tree 24b315c9de27] [world c30dcdb9a4] (2026-11-22T18:16:44Z)
- (ac 3) `python3 plugin/tests/run.py test_builder_mark -k test_a_returned_builder_drops_its_leases` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: BuilderMark 0s; cpu 1.1 s) / OK [ran] [tree 24b315c9de27] [world c30dcdb9a4] (2026-11-22T18:16:44Z)
- (ac 4) `python3 plugin/tests/run.py test_builder -k test_the_contract_leaves_leases_to_lane_start` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.1 s) / OK [ran] [tree 24b315c9de27] [world c30dcdb9a4] (2026-11-22T18:16:44Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 425411a6e)` → as recorded before the merge, after lane tip 425411a6e [tree 24b315c9de27] (2026-11-22T18:16:44Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 425411a6e)` → as recorded before the merge, after lane tip 425411a6e [tree 24b315c9de27] (2026-11-22T18:16:44Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 425411a6e)` → as recorded before the merge, after lane tip 425411a6e [tree 24b315c9de27] (2026-11-22T18:16:44Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 425411a6e)` → as recorded before the merge, after lane tip 425411a6e [tree 24b315c9de27] (2026-11-22T18:16:44Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 425411a6e)` → as recorded before the merge, after lane tip 425411a6e [tree 24b315c9de27] (2026-11-22T18:16:44Z)
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:18:53Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/hooks.py', 'plugin/agents/fm-builder.md']
- 2026-11-22T06:19:10Z planned: it has criteria and steps
- 2026-11-22T06:19:38Z step 4 text: hooks._mark_builder (hooks.py:7415-7455): inside the existing try, after the returned mark for a matched task, call bus.release(p, tid, preclaim=False); no new hook entry, same bookkeeping-never-raises rule → hooks._mark_builder (hooks.py:7415-7455): inside the existing try, after the returned mark for a matched task, free that task's leases with the bus function at bus.py:545 (preclaim=False keeps the lane pre-claim); no new hook entry, same bookkeeping-never-raises rule
- 2026-11-22T06:19:38Z step 2 text: bus.py: add take_scope(p, task_id, files, seconds=LEASE_S) beside preclaim (:529): one lock, _claim (:515) per concrete file under the caller session (_sid of cli.session()), a held overlap returns (file, holder) pairs instead of refusing; lanes.start (lanes.py:675-730) calls it after cli.cmd_focus (~:716) for the scope filter builder_brief uses (lanes.py:3276, no globs) and adds a Leases line to its text and json → bus.py: add take_scope(p, task_id, files, seconds=LEASE_S) beside preclaim (:529): one lock, _claim (:515) per concrete file under the caller session (_sid of cli.session()), a held overlap returns (file, holder) pairs instead of refusing; lanes.start (lanes.py:675-730) calls it after cli.cmd_focus (~:716) for the scope filter builder_brief uses (lanes.py:3276, no globs) and adds a Leases line to its text and json
- 2026-11-22T06:19:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5594.builder.md
- 2026-11-22T06:28:35Z focused
- 2026-11-22T06:28:35Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:46:20Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:10:14Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:22:20Z land: parked: conflicts with foreman/build: plugin/tests/test_builder_mark.py
- 2026-11-22T08:50:20Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ad5f3c00a779f74a1 removed, work kept on worktree-agent-ad5f3c00a779f74a1 — recovery 1 of 2: merge conflict
- 2026-11-22T14:05:06Z set priority=urgent
- 2026-11-22T14:05:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5594.builder.md
- 2026-11-22T14:06:11Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a5366eea93a54a92d: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T14:06:11Z focused
- 2026-11-22T14:09:44Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T15:10:10Z merged worktree-agent-a5366eea93a54a92d in merge train
- 2026-11-22T18:16:23Z scope: widened by the lane diff reviewed and merged at tip 425411a6e (land)
- 2026-11-22T18:16:52Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T18:16:58Z done
- 2026-11-22T18:16:58Z land: close commit pending
- 2026-11-22T20:00:10Z committed 0bae0e75a (1 file)
- 2026-11-22T20:00:11Z land: close committed
- 2026-11-22T20:00:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5366eea93a54a92d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5598 [PERFORMANCE M, active, 4 steps] Agent reports capped: a subagent's final report over ~1.5 KB is cut to 1.5 KB plus a…
- T-5595 [PERFORMANCE M, planned, 5 steps] Builder brief and agent file diet: drop the 9.7 KB copy of the builder contract the…
- T-5597 [PERFORMANCE M, active, 4 steps] Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_audi…
## Close fields
CHANGELOG: A builder's sampo lane start takes its task's scope leases and SubagentStop drops them, so a builder opens with its one call and takes no lease by hand (T-5594).
TITLE: Builders open with one call: lane start takes the scope leases, SubagentStop drops them (T-5594)
LESSON: A step every builder must run belongs in the one call it already makes, not in contract text it has to remember.
NUMBERS: builder lease calls made by hand: 528 over 209 openings (the brief's count) → 0 by construction (test_start_takes_the_scope_leases, test_a_returned_builder_drops_its_leases; not yet measured in a live fleet)
DOCS: plugin/agents/fm-builder.md (the builder contract the brief copies: opening, lane start leases, outside-scope lease take)
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/agents/fm-builder.md, plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measurements
builder lease calls made by hand: 528 over 209 openings (the brief's count) → 0 by construction (test_start_takes_the_scope_leases, test_a_returned_builder_drops_its_leases; not yet measured in a live fleet)
## Lessons
- A step every builder must run belongs in the one call it already makes, not in contract text it has to remember.
## Plan gaps
- failed first: step 1 Tests first (red): LaneStart in plugin/tests/test_lanes.py:4030 gets test_start_takes_the_scope_lea…
## Files touched
- plugin/tests/test_lanes.py
- plugin/tests/test_builder_mark.py
- plugin/tests/test_builder.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- plugin/agents/fm-builder.md
- plugin/tests/test_bus.py
