---
id: T-5766
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T08:17:47Z
updated: 2026-11-22T19:17:19Z
builder_model: haiku
base: e43bde7865840d98cc78516faf7bb420f8064b6e
base_tree: fec5fd02c4f6fce23214f073c1a292c41371017c
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T11:00:47Z
plan0_scope: []
pilot_for: 2026-11-22T11:45:50Z
review_tree: ff4cd78e2c01
builder_returned: 2026-11-22T11:45:50Z
reviewed_tip: c350bcc7f571674bb65c297fd171e0b5b04a01cf
accepted_at: 1795355111.1
lane_stop_tip: 6ac77546f109befa35b2ec4d5eb77591544b3bcc
recoveries: [red_after_merge@2026-11-22T13:37:12Z]
lane_stop: merged 2026-11-22T14:22:32Z
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
verified: strong
unproven: [docs]
---
# The lane pilot clears conflicts and stops headlessly. For a lane the land parked for a…
## Raw request
> FEATURE!: The lane pilot clears conflicts and stops headlessly. For a lane the land parked for a conflict, or one stopped before its merge, the pilot starts one detached headless resolver or builder in that lane's worktree (`claude -p` with the sampo:fm-resolver or fm-builder agent and the recover brief), at most one per lane, under the pilot's single-flight claim and its 2 h cap. Its result goes back through the normal builder-return path (pilot review, accept, land). Off with SAMPO_LANE_PILOT=off. Depends on T-5706 and T-5707.
> CONTEXT: the user 2026-11-22 02:15: "I want everything to be super super cheap, fast, efficient, smarter, etc. you can do brainstorms for all of these, and then implement as much as possible within the next 10 hours, without getting stuck in analysis paralysis and micro optimizations instead of genuine useful things and the rest of the queue and cards and skills and moons". At 02:20: "I genuinely want to be shocked and surprised when I wake up with how much better everything is". Brainstorm research/brainstorm-20261122-005149 (T-5719, 259 ideas). The strongest clusters are: take the lead out of the chore loop; risk-scaled ceremony; one spawn chokepoint; a compact lead context; local models first; a no-lead drill. Measured: the lead's turns cap throughput near 125 lanes a day, and each lane costs ~256 core-minutes.
## Interpretation
Reading 1: the pilot also handles the two stuck states that still need the lead, a conflict park and a stopped builder. It starts one headless resolver or builder in the lane's worktree with the recover brief, and that agent's return goes back through the pilot. Reading 2: narrower: the pilot only reports these lanes to the lead. Chosen: Reading 1, because reporting is what happens today, and the lead's turns are the cap.
## Assumptions (confidence)
## Acceptance criteria
- [x] A land park starts one headless resolver per lane under the pilot claim, its exit is treated as a builder return, and a second park within the claim starts none — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve`
- [x] After 2 failed resolves the pilot reports the lane and starts no third — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve_cap`
- [x] With SAMPO_LANE_PILOT=off a park or a stopped lane starts no resolver or builder — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k pilot_off`
## Non-goals
## Approach (options → choice → why)
1) use what exists: `sampo do sweep-lanes` recovers stopped lanes, and the lead launches the printed Agent calls. Outcome: no code. Fails because each launch is a lead turn, and conflict parks aren't swept (T-5765). 2) do less: the land itself runs `git merge foreman/build` in the lane and keeps it when it merges clean. Outcome: catches trivial conflicts. Fails on any real conflict, which needs reading both sides. 3) pilotsig grows a second trigger, a land park or a recover-eligible stop. It runs `claude -p --agent sampo:fm-resolver` (or fm-builder) headless in the lane worktree with the recover brief, under the same single-flight claim, nice 19 and the 2 h cap. Its exit is treated as a builder return, which starts the pilot's review and accept. At most 2 resolve attempts per lane, then it reports. Outcome: conflicts and stops clear with no lead turn. Fails if the headless agent can't load the plugin agents, which is checked at start and reported, never silent. 4) a resident daemon owning all lanes. Outcome: one place. Fails because it duplicates pilotsig and the land, and adds a new long-running process. Choice 3 (80%): it reuses the pilot's claim, cap and report path, and adds one trigger.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-1.md; past FIXes T-3707, T-5470, T-5472.
## Execution prompt
## Steps
1. [x] Write red tests with a stub claude for the park trigger, single flight and the 2-attempt cap
2. [x] Wire the land park and recover-eligible stop as pilot triggers in pilotsig, with the headless resolver argv
3. [x] Treat the resolver's exit as a builder return, and add docs/map plus MASTER.md lines
## Resume here
<!-- auto -->
- 2026-11-22T11:43:04Z step 1/3: Write red tests with a stub claude for the park trigger, single flight and the 2-attempt cap
- git: worktree-agent-a75e82eaa18f5556b; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_builder.py, plugin/tests/test_run.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lanepilot_trigger.py, docs/map/files-lib-2.md, MASTER.md
## Docs impact
MASTER.md, docs/map/files-lib-2.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve 2>&1 | tail -15` → ✗ exit 1 · Ran 9 tests in 17.3s (9 jobs, 16 at a time; slowest: LanePilot.test_resolve_a_stopped_lane_gets_a_builder_with_its_brief 0s, LanePilot.test_resolve_a_ … ver_or_builder, test_lanepilot_trigger.LanePilot.test_resolve_a_land_park_starts_one_resolver_per_lane_and_a_second_park_starts_none, test_lanepilot_trigger.LanePilot.test_resolve_a_lane_that_is_neither_parked_nor_stopped_starts_none, test_lanepilot_trigger.LanePilot.test_resolve_a_stopped_lane_gets_a_builder_with_its_brief, test_lanepilot_trigger.LanePilot.test_resolve_cap_a_lane_with_two_recorded_attempts_is_reported_by_the_trigger, +4 more) [ran] [tree 446c3ac739e9] [world c30dcdb9a4] (2026-11-22T11:04:11Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve_cap` → ✗ exit 1 · Ran 2 tests in 2.9s (2 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_a_lane_with_two_recorded_attempts_is_reported_by_the_trigger 0s, LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s; cpu 1.5 s) / FAILED (2 classes: test_lanepilot_trigger.LanePilot.test_resolve_cap_a_lane_with_two_recorded_attempts_is_reported_by_the_trigger, test_lanepilot_trigger.LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts) [ran] [tree 446c3ac739e9] [world c30dcdb9a4] (2026-11-22T11:04:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve 2>&1 | tail -30` → ✗ exit 1 · Ran 9 tests in 5.2s (9 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s, … (4 classes: test_lanepilot_trigger.LanePilot.test_resolve_cap_a_lane_with_two_recorded_attempts_is_reported_by_the_trigger, test_lanepilot_trigger.LanePilot.test_resolve_without_a_claude_is_reported_not_silent, test_lanepilot_trigger.LanePilot.test_resolve_a_land_park_starts_one_resolver_per_lane_and_a_second_park_starts_none, test_lanepilot_trigger.LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts) [ran] [tree 2564434ec5a9] [world c30dcdb9a4] (2026-11-22T11:08:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve 2>&1 | tail -30` → exit 0 · Ran 10 tests in 4.5s (10 jobs, 16 at a time; slowest: LanePilot.test_resolve_a_stopped_lane_gets_a_builder_with_its_brief 0s, LanePilot.test_resolve_without_a_claude_is_reported_not_silent 0s, LanePilot.test_resolve_a_land_park_starts_one_resolver_per_lane_and_a_second_park_starts_none 0s; cpu 3.3 s) / OK [ran] [tree 8e87d50d9592] [world c30dcdb9a4] (2026-11-22T11:08:54Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve` → exit 0 · Ran 10 tests in 3.4s (10 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s, LanePilot.test_resolve_a_stopped_lane_the_pilot_holds_is_not_offered_to_the_lead_as_a_recovery 0s, LanePilot.test_resolve_the_land_asks_the_pilot_for_each_parked_conflict_and_a_failure_never_stops_it 0s; cpu 3.3 s) / OK [ran] [tree 8e87d50d9592] [world c30dcdb9a4] (2026-11-22T11:09:01Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve` → exit 0 · Ran 10 tests in 3.3s (10 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s, LanePilot.test_resolve_the_exit_of_the_resolver_is_a_builder_return_that_starts_the_review 0s, LanePilot.test_resolve_a_stopped_lane_gets_a_builder_with_its_brief 0s; cpu 3.2 s) / OK [ran] [tree 8e87d50d9592] [world c30dcdb9a4] (2026-11-22T11:09:05Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve_cap` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_a_lane_with_two_recorded_attempts_is_reported_by_the_trigger 0s, LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s; cpu 1.5 s) / OK [ran] [tree 8e87d50d9592] [world c30dcdb9a4] (2026-11-22T11:09:09Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_trigger -k pilot_off` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: LanePilot 0s; cpu 1.2 s) / OK [ran] [tree 8e87d50d9592] [world c30dcdb9a4] (2026-11-22T11:09:12Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 0 tests in 6.4s (0 jobs, 16 at a time; slowest: ; cpu 4.6 s); 31 more green in the cache / OK [ran] [tree 74d18767ddfc] [world c30dcdb9a4] (2026-11-22T11:10:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve 2>&1 | tail -60` → ✗ exit 1 · Ran 23 tests in 5.3s (23 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s … t_offered_to_the_lead_as_a_recovery, test_lanepilot_trigger.LanePilot.test_resolve_review_a_conflicted_file_name_is_data_in_the_prompt, test_lanepilot_trigger.LanePilot.test_resolve_review_a_killed_pilot_s_headless_claude_keeps_the_claim_held, test_lanepilot_trigger.LanePilot.test_resolve_review_a_pilot_that_is_not_the_claim_s_runs_no_claude, test_lanepilot_trigger.LanePilot.test_resolve_review_an_ignored_file_in_the_lane_starts_none, +7 more) [ran] [tree 42a14a304c4d] [world c30dcdb9a4] (2026-11-22T11:34:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve` → exit 0 · Ran 23 tests in 4.8s (23 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s, LanePilot.test_resolve_review_the_headless_claude_is_confined_bounded_and_blind_to_the_lane_s_own_settings 0s, LanePilot.test_resolve_review_the_lead_s_reads_start_nothing_and_the_land_hook_and_tick_do 0s; cpu 6.1 s) / OK [ran] [tree ff4cd78e2c01] [world c30dcdb9a4] (2026-11-22T11:38:06Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve_cap` → exit 0 · Ran 2 tests in 2.0s (2 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s, LanePilot.test_resolve_cap_a_lane_with_two_recorded_attempts_is_reported_by_the_trigger 0s; cpu 1.5 s) / OK [ran] [tree ff4cd78e2c01] [world c30dcdb9a4] (2026-11-22T11:38:09Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_trigger -k pilot_off` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: LanePilot 0s; cpu 1.2 s) / OK [ran] [tree ff4cd78e2c01] [world c30dcdb9a4] (2026-11-22T11:38:12Z)
- (audit intent) `three review rounds (security); ac 1-3 evidence recorded; resolve, resolve_cap, pilot_off green` → pass: one confined, bounded headless resolver/builder per lane, started only by the land and a tick [tree a48ce4c4f811] (2026-11-22T11:46:41Z)
- (audit adversary) `round-2 reviewer hunted escapes: confinement, settings/MCP inheritance, env overrides, prompt injection via names` → pass: FOREMAN_PILOT_HEADLESS/CLAUDE/VERB refused env names; --setting-sources user, --strict-mcp-config; file and branch names defanged; claim recorded before spawn [tree a48ce4c4f811] (2026-11-22T11:46:41Z)
- (audit edge) `checked pilot death between claim and spawn, a dead claude pid, a failed spawn` → pass: a half-recorded claim holds until the 2 h cap; a dead pid frees it; a failed spawn clears it [tree a48ce4c4f811] (2026-11-22T11:46:41Z)
- (audit operator) `checked cost bounds and skips` → pass: --max-turns 60, --max-budget-usd 5, 2 live at most, no start over 80% of the usage window; recover refuses a held lane [tree a48ce4c4f811] (2026-11-22T11:46:41Z)
- (audit maintainer) `read pilotsig.py, hooks._visiting and the map line` → pass: map facts from T-5708 restored plus a T-5766 bullet; test_lanepilot_trigger, test_builder, StateEnvAsk, test_docs green [tree a48ce4c4f811] (2026-11-22T11:46:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve` → exit 0 · Ran 26 tests in 9.4s (26 jobs, 16 at a time; slowest: LanePilot.test_resolve_review_at_most_two_headless_runs_live_across_lanes 1s, LanePilot.test_resolve_review_the_headless_claude_is_confined_bounded_and_blind_to_the_lane_s_own_settings 0s, LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s; cpu 7.4 s; waited 7 s of 9 s wall for a slot (80%), 78 s summed over jobs) / OK [ran] [tree c1d16b315746] [world c30dcdb9a4] (2026-11-22T13:44:37Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve_cap` → exit 0 · Ran 2 tests in 2.1s (2 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s, LanePilot.test_resolve_cap_a_lane_with_two_recorded_attempts_is_reported_by_the_trigger 0s; cpu 1.5 s) / OK [ran] [tree c1d16b315746] [world c30dcdb9a4] (2026-11-22T13:44:40Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_trigger -k pilot_off` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: LanePilot 0s; cpu 1.2 s) / OK [ran] [tree c1d16b315746] [world c30dcdb9a4] (2026-11-22T13:44:43Z)
- (audit intent) `recovery after the train's repo-shape red (test_docs.PluginFiles): merged the earlier branch onto trunk 6cf53e3bf, MASTER.md fmpilotsig bullet takes trunk's short form; test_lanepilot_trigger -k resolve 26, -k resolve_cap 2, -k pilot_off 1 OK` → pass: the lane pilot starts one confined, bounded headless resolver for a conflict-parked or stopped lane, at most 2 tries, off with SAMPO_LANE_PILOT=off [tree c1d16b315746] (2026-11-22T13:45:08Z)
- (audit adversary) `checked the env refusal and the prompt input` → pass: FOREMAN_PILOT_* env names refused; lane and trunk names are data in the prompt; claim before spawn [tree c1d16b315746] (2026-11-22T13:45:08Z)
- (audit edge) `checked the repo-shape classes uncached` → pass: test_docs -k PluginFiles 10 OK with FOREMAN_NO_TEST_CACHE=1, test_docs test_left_out 123 OK, test_run -k EnvClassified OK [tree c1d16b315746] (2026-11-22T13:45:09Z)
- (audit operator) `checked spend bounds` → pass: at most 2 live headless runs, 60 turns and 5 dollars each, 2 tries per lane [tree c1d16b315746] (2026-11-22T13:45:09Z)
- (audit maintainer) `read the merge resolution` → pass: trunk's map layout kept, T-5766 detail in files-lib-2.md [tree c1d16b315746] (2026-11-22T13:45:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve` → exit 0 · Ran 30 tests in 2.3s (30 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s, LanePilot.test_resolve_the_exit_of_the_resolver_is_a_builder_return_that_starts_the_review 0s, LanePilot.test_resolve_review_at_most_two_headless_runs_live_across_lanes 0s; cpu 7.9 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:07:00Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k resolve_cap` → exit 0 · Ran 2 tests in 1.6s (2 jobs, 16 at a time; slowest: LanePilot.test_resolve_cap_after_two_failed_resolves_the_lane_is_reported_and_no_third_starts 0s, LanePilot.test_resolve_cap_a_lane_with_two_recorded_attempts_is_reported_by_the_trigger 0s; cpu 1.5 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:07:00Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_trigger -k pilot_off` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: LanePilot 0s; cpu 1.2 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:07:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c350bcc7f)` → as recorded before the merge, after lane tip c350bcc7f [tree 7c86cbe986df] (2026-11-22T19:07:00Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c350bcc7f)` → as recorded before the merge, after lane tip c350bcc7f [tree 7c86cbe986df] (2026-11-22T19:07:00Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c350bcc7f)` → as recorded before the merge, after lane tip c350bcc7f [tree 7c86cbe986df] (2026-11-22T19:07:00Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c350bcc7f)` → as recorded before the merge, after lane tip c350bcc7f [tree 7c86cbe986df] (2026-11-22T19:07:00Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c350bcc7f)` → as recorded before the merge, after lane tip c350bcc7f [tree 7c86cbe986df] (2026-11-22T19:07:00Z)
## Log
- 2026-11-22T08:17:47Z created
- 2026-11-22T08:19:35Z steer (the user 2026-11-22 02:30): "everything shouldn't be specific to Claude code but all of sampo". The headless agent is a models.py profile (the Claude CLI, or sampo code with a local model), not a hard-coded claude -p, so it works in every Sampo harness.
- 2026-11-22T11:00:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5766.builder.md
- 2026-11-22T11:00:47Z focused
- 2026-11-22T11:00:47Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T11:00:48Z builder agent a75e82eaa18f5556b
- 2026-11-22T11:21:45Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T11:38:27Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T11:45:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T13:18:52Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.PluginFiles)
- 2026-11-22T13:20:58Z land: parked: its merge turns the repo-shape classes red (test_docs.PluginFiles)
- 2026-11-22T13:37:12Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a75e82eaa18f5556b removed, work kept on worktree-agent-a75e82eaa18f5556b — recovery 1 of 2: red after merge
- 2026-11-22T13:37:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5766.builder.md
- 2026-11-22T13:38:12Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a9e69de1e66384312: its start point is now this checkout's (was f58a3d4c7); work done in the other is not in this diff
- 2026-11-22T13:38:12Z focused
- 2026-11-22T13:44:52Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T14:22:32Z merged worktree-agent-a9e69de1e66384312 in merge train
- 2026-11-22T19:07:14Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:07:32Z done
- 2026-11-22T19:07:32Z land: close commit pending
- 2026-11-22T19:17:14Z committed fb3ffa186 (1 file)
- 2026-11-22T19:17:18Z land: close committed
- 2026-11-22T19:17:19Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9e69de1e66384312
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5765 [FIX M, active, 2 steps] `sampo lane recover ID` refuses a lane the land parked for a merge conflict whose…
- T-5771 [FEATURE M, active, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
- T-5767 [PERFORMANCE L, planned, 4 steps] Risk-scaled review depth. `sampo audit prep` and the lane pilot pick the lenses and…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: The lane pilot starts one detached headless resolver for a lane the land parked for a conflict, or a headless builder for one stopped before its merge, at most twice per lane and then reports it; SAMPO_LANE_PILOT=off starts nothing (T-5766).
TITLE: The lane pilot clears conflicts and stops headlessly (T-5766)
LESSON: A headless claude -p is a main session, so the SubagentStop hook never fires: whoever starts it must stamp the builder return itself.
NUMBERS: none: new behaviour, no metric
DOCS: MASTER.md, docs/map/files-lib-2.md
## Measurements
none: new behaviour, no metric
## Lessons
- A headless claude -p is a main session, so the SubagentStop hook never fires: whoever starts it must stamp the builder return itself.
## Plan gaps
- failed first: step 1 Write red tests with a stub claude for the park trigger, single flight and the 2-attempt cap
## Files touched
- plugin/tests/test_lanepilot_trigger.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_run.py
- docs/map/files-lib-2.md
- MASTER.md
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/fmguard.py
- plugin/tests/test_guard_sampo.py
- plugin/tests/test_builder.py
