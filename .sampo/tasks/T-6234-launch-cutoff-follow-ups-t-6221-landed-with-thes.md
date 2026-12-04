---
id: T-6234
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/flowreport.py, plugin/tests/test_lane_flow.py]
depends_on: []
source: discovered
created: 2026-11-23T06:56:07Z
updated: 2026-12-03T01:43:51Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_lane_flow.py -q, python3 -m pytest plugin/tests/test_lanes.py -q]
batched_in: T-8306
---
# Launch cutoff follow-ups (T-6221 landed with these open): sampo next puts in-flight lanes first near the cap; a cutoff never strands a resume; p90 pairs a merge with the lane's first brief
## Raw request
> Launch cutoff follow-ups (T-6221 landed with these open): sampo next puts in-flight lanes first near the cap; a cutoff never strands a resume; p90 pairs a merge with the lane's first brief
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] near the projected cap sampo next ranks in-flight lanes (returned, changes asked, parked) before any new brief — verify with `python3 plugin/tests/run.py test_next -k Cutoff`
- [ ] resume() with a missing branch is exempt from the cutoff, or the cutoff check runs before any worktree removal or task reset, so no task is left planned with its worktree gone — verify with `python3 plugin/tests/run.py test_lanes -k CutoffResume`
- [ ] brief_to_merge_p90 pairs each merge with the first lane_builder event of that lane, not a recovery re-brief — verify with `python3 plugin/tests/run.py test_lanes -k BriefToMergeP90`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] cli.cmd_next: in-flight first near the cap (budget.hours_to_cap)  <- CURRENT
2. [ ] lanes.resume: cutoff exemption or check-before-remove
3. [ ] lanes.brief_to_merge_p90: first brief per lane
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T06:56:07Z created
- 2026-11-27T12:28:38Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/flowreport.py, plugin/tests/test_lane_flow.py
- 2026-11-29T23:25:38Z batched into T-8306
## Follow-ups captured
- [ ] FIX: FIX: sampo audit prep wrote a diff for T-6846 (audits/T-6846.src.diff) with core.py and lanes.py hunks the task never touched: its base is not the task's starting commit, so the reviewer reads unrelated code and the pre-audit warnings (rem… (f-8b7e1b70 discovered) — whole text: audits/T-6234.finding-8b7e1b70.md
- [ ] FIX: lanes.py _restamp_return (around 6833) re-points returned_tip on any amend of the lane tip, so commits a builder made after its return but before a trailer amend count as returned and the lane finishes at once (T-7510 review lead, not repr… (f-0991c49b discovered) — whole text: audits/T-6234.finding-0991c49b.md
- [ ] FIX: a dead session's file lease blocks other lanes for its whole 20 min term (pilot.log notes T-5906 on lanes.py); free leases whose holder process is gone. (f-8942f1cb discovered)
- [ ] FIX: FIX: lane removal treats a non-source file under a committed-.gitignore build/ (build/notes.md, dist/style.css) as cache and deletes it; decide whether ignored text is work (lanes.py _SOURCE_NAME, _cache_name) (f-0ae6ce96 discovered)
- [ ] FIX: FIX: a resolve-gave-up lane with no open finding is resumed blind: lanes.py resolve_cap sets found but not dead_end, so no hollow re-read (lanes.py ~1912; T-7797 pass 4 review, MEDIUM; decide first whether a park the pilot gave up on is a … (f-52d5edbf discovered) — whole text: audits/T-6234.finding-52d5edbf.md
- [ ] FIX: test_child_launch.LaunchSites red on trunk: serve.py::cmd_run renamed to _cmd_run and lanes.py::_headless_spawn is not routed or allowed (f-15cd5472 discovered)
- [ ] FIX: an aborted review keeps its lane held forever: _review_running (lanes.py ~8570) reads only audits/ID.review.md's mtime newer than builder_returned, so a pilot killed before its verdict never releases the lane; give the hold a staleness bou… (f-cca04033 discovered) — whole text: audits/T-6234.finding-cca04033.md
- [ ] FIX: the review stamp releases a lane before its running review is checked (lanes.py ~8553: tip in accepted_tip/reviewed_tip returns '' ahead of the _review_running hold); check running first (f-dff5f0a8 discovered)
- [ ] FIX: FIX: recover still says 'review its branch' for a returned in-process builder: stop_causes (lanes.py, no_report) does not count builder_returned, so fm lane recover and the relaunch hint (recover.py ~903, 946) may name lanes recover_apply … (f-aff48fb6 discovered) — whole text: audits/T-6234.finding-aff48fb6.md
- [ ] FIX: test_lanes BriefOversizeRefused.test_lane_brief_refuses_an_oversize_brief_and_leaves_no_file and LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone fail on base lanes.py (found by T-7909;… (f-e284b942 discovered) — whole text: audits/T-6234.finding-e284b942.md
- [ ] FIX: fm lane recover on a BLOCKED lane that still has a builder on record refuses ('has no lane to recover (blocked)', lanes.py recover()); T-7909 covers only lanes with no builder on record (f-17653876 discovered)
- [ ] FIX: T-6021 criterion says re-review only the resolved hunks of a conflicted trunk merge; the lane pilot re-reviews the whole lane change (lanes.py held text, carried_review). Build the hunk-only path or record it not met (f-5d022dc8 discovered)
- [ ] FIX: first-review clean rate counts a sent-back lane as clean (review_rounds is 1 when changes_asked lands on a prepped tree; outcomes.py:76, lanes.py:5487); the printed rate overstates first-pass quality (f-fe07d31c discovered)
- [ ] FIX: checklist report 'findings' is the 150-row sample, not the week's MEDIUM/HIGH count (lanes.py:5546); the report says 150 on a ~1900-finding week (f-6e594fb5 discovered)
- [ ] FIX: a valid empty '[]' reply from the checklist model counts as a failure and retries hourly (up to 24 Haiku calls a day; lanes.py:5538, 5572); a parsed empty list should be success (f-a2847285 discovered)
- [ ] FIX: the checklist clean-rate report is written only to builder-checklist.log; nothing reads it, so the before/after figure is invisible in normal use (lanes.py checklist_report; surface it in sampo status or the lane verbs) (f-ff81a0ba discovered)
- [ ] FIX: a failed Popen for the checklist pass stamps tried before spawning, so the next pass waits an hour (lanes.py checklist_spawn); stamp after a successful start (f-35585e9c discovered)
- [ ] FIX: six reds on the base, unrelated to T-8364 (each fails alone with lanes.py reverted): test_lane_train Train.test_map_union_follow_up, Train.test_live_land_shape_base_red..., Train.test_map_rewrite_on_both_sides..., Covered.test_a_green_owne… (f-4f8c9dee discovered) — whole text: audits/T-6234.finding-4f8c9dee.md
- [ ] FIX: lanes.py:8021 comment says builders run on Sonnet; the default is Haiku (T-5532) (f-9183cab9 discovered)
- [ ] FIX: FIX: T-6670 review: _lane_tree's fail-closed branch on a git status error (lanes.py:8371) has no test (f-2266f664 followup)
- [ ] FIX: FIX: test_core is red on trunk: SampoEnvNames (lanes.py:9446 reads SAMPO_CPU_GATE without its FOREMAN_ twin) and LazyPatterns (fmguard.py:5273, 5276, 5375 compile a module-level pattern); found while closing T-8424 (f-1dbba90c discovered)
- [ ] FIX: six reds on the base unrelated to T-8364 (each fails alone with lanes.py reverted): test_lane_train Train.test_map_union_follow_up, test_live_land_shape_base_red, test_map_rewrite_on_both_sides, Covered.test_a_green_owner_probe; see audits… (f-a77f9ea7 discovered) — whole text: audits/T-6234.finding-a77f9ea7.md
- [ ] FIX: sampo task prove ID --hunks without --run crashes with TypeError (args.run None into run_command, cli.py task_prove_hunks ~3955); refuse with a usage error naming --run (f-0a464fe1 discovered)
- [ ] FIX: a lane holding two tasks locks every call: sampo lane start ID on an already-started task (lane_started set) is a no-op that focuses nothing, and hooks._lane_start_first refuses while no task is active (hooks.py:1978-1990, lanes.py:1028); … (f-b9d67762 discovered) — whole text: audits/T-6234.finding-b9d67762.md
- [ ] FIX: sampo lane fixes refuses a headless lane (PolicyError: no builder agent on record), but the pilot's escalation names it; name a command that works for headless lanes (lanes.py ~2771) (f-e6faed0f discovered)
- [ ] FIX: T-7785 open question: a journaled land with --dry is refused by DRY_ALLOWED (lanes.py), so a restarted dry land dry-runs and never trains; decide the rule and add the test (f-31ceecda discovered)
- [ ] FIX: FIX: a parked pipeline fix is relaunched by the land or the queue runner itself (T-7412 asks it), not only ordered ahead of the lead's recover in lanes.py:3084 (f-46684cf7 discovered)
- [ ] FIX: a leased lane is not parked() (lanes.py ~1715, 'leased' missing from _STOP_KINDS), so awaiting_merge re-spawns a land every 1800 s while its lease holds (f-720d03e1 discovered)
- [ ] FIX: FIX: fm lane start T-N has no merged-on-trunk guard (lanes.py start, ~line 981): a merged, unclosed task is built again by hand. Refuse it the way cmd_lane's resume does (_refuse_merged_resume). (f-5b69c609 discovered)
- [ ] FIX: a batch member unbatched by a pre-merge host close is never re-closed by the later land-close (batched_in popped): it re-runs instead (cli.py:5425, lanes.py:7863) (f-994d6133 discovered)
- [ ] FIX: Lane sentinel: _write_pid runs after Popen returns, so a fast-exiting child can leave a stale pid stamp (cli.py:2898, pilot edge finding LOW) (f-e534c90c discovered)
