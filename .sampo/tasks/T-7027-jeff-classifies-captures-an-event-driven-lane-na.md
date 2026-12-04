---
id: T-7027
type: FEATURE
tier: L
status: planned
priority: urgent
scope: [plugin/lib/sampo/jeffexport.py, plugin/lib/sampo/agents.py, plugin/lib/sampo/lanes.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_jeff_export.py, plugin/tests/test_agents.py, plugin/lib/sampo/classify.py, plugin/lib/sampo/models.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/tests/test_jeff_classify.py, MASTER.md, plugin/agents/fm-edge.md, plugin/agents/fm-adversary.md, plugin/agents/fm-maintainer.md, plugin/agents/fm-docs.md]
depends_on: []
source: user
created: 2026-11-27T00:06:17Z
updated: 2026-12-03T15:00:26Z
asked: derived
batch: [T-4105, T-5495, T-5502, T-5509]
planned_by: run-plan
rival_at: 2026-11-29T14:23:31Z
rival_split: true
plan_verify: [python -m pytest plugin/tests/test_jeff_export.py plugin/tests/test_agents.py -q, python plugin/tests/run.py, cargo test --manifest-path plugin/native/Cargo.toml -p sampo-fast]
lane_branch: foreman/T-7027
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-29T23:04:20Z
plan0_scope: [plugin/lib/sampo/jeffexport.py, plugin/lib/sampo/agents.py, plugin/lib/sampo/lanes.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_jeff_export.py, plugin/tests/test_agents.py]
builder_model: haiku
paused_tree: b53895180e5dbf479cfcaa078bf31a4065a13cbc
run_kept: ~/.claude/foreman.lanes/T-7027
parked_tip: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
parked_for: T-9524
---
# Jeff classifies captures, an event-driven lane, narrow agent types and a faster agent
## Raw request
> T-4105: FEATURE!: Jeff classifies every capture: one decide() call per new request answers type, tier and where it goes (joins an open task, merges with one, is a duplicate, or is new), with Jeff's trained adapter (jeff-sampo-decide) first and the rule as the fallback below its confidence bar; each use goes live on its own when the bench shows it beats the rule, and a weekly re-bench keeps it honest
> CONTEXT: The user, 2026-11-10, verbatim: "can we have a way to classify everything with jeff? and is it even being used yet? also tasks take forever, there's no point where tasks get reclassified or merged together, everything becomes a task, even small, that has to do the whole process, instead of being added to other ones, etc."
> CONTEXT: Measured 2026-11-10: fm doctor lists jeff, jeff-triage, jeff-code-router and jeff-sampo-decide as local backends, but live: none; models.decide() is called live only from mcp.py; intake writes its type and tier calls to shadow.jsonl (838 each, dedupe 4, lead-triage 20) and nothing reads Jeff's answer at capture. The last bench (2026-11-04, 148 held-out asks): rule path type 72%, tier 37%; Jeff base 49% and 26%; jeff-sampo-decide 76% and 64% where it answers, but it answers 17%; promotion needs a hand-written model-live decision row, and none exists
> MUST: the user's rule stands (T-2486): a use goes live only when the bench shows it beats the path it replaces; promotion and demotion are automatic from the bench, never a hand-written row; below the bar the rule answers, as now
> DONE-WHEN: a capture's type, tier and placement come from one classifier call with its backend and probability on the brief; fm doctor shows which uses are live and why; the bench reruns weekly and on a new adapter
> T-5495: FEATURE!: an event-driven lane: a builder's return starts its review at once, a clean review lands the lane and the land closes the task, with no step waiting for the session's next turn; the report shows each lane's time per stage
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
> T-5502: FEATURE: new agent types where a job is frequent, narrow and cheaper on a smaller model, each kept only when it beats what it replaces on tokens per accepted result: a planner (brief drafts), a closer (CHANGELOG, audits, close prep on Haiku), a conflict resolver for lanes parked on a conflict, and per-lens reviewers (edge and adversary on Sonnet, maintainer and docs on Haiku)
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
> T-5509: FEATURE: after the performance work, the agent itself is much faster, cheaper and quicker in every way: the user, 2026-11-21: "and once the performance stuff is done, make it so youre also incredibly faster, more efficient, cheaper, and quicker, in all ways, so it doesn't take forever to get stuff done, etc. etc. and how can we make stuff get done quicker like right now instead of having to wait a few hours or more?" Measure per task type and tier: turns, tokens (fresh vs cache), wall time and hand-offs from request to done, then cut the largest wastes first: guard blocks that cost a turn (237 in 7 days), serial main-thread steps (review, relay, re-review, land, hand close), re-reads of large files, oversized briefs, the wrong model for a step, and waits on test slots. A request the user sends goes first and gets a live answer within minutes, with its build in a lane at once. Depends on T-5495, T-5496, T-5494, T-5499, T-5484, T-5485
## Interpretation
Reading 1: do T-4105, T-5495, T-5502, T-5509 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-7027. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4105: a capture's type, tier and placement come from one classifier call with its backend and probability on the brief; fm doctor shows which uses are live and why; the bench reruns weekly and on a new adapter — verify with `python3 plugin/tests/run.py test_jeff_classify`
- [ ] T-5495: A builder return in a live project starts one detached flow, and a clean review spawns the land and closes the task with no main-thread call — verify with `python3 plugin/tests/run.py test_lane_flow -k test_clean_return_reviews_lands_closes`
- [ ] T-5495: A review with findings starts no land and leaves the lane for its builder — verify with `python3 plugin/tests/run.py test_lane_flow -k test_findings_stop_flow`
- [ ] T-5495: `sampo lane list` shows each lane's stage times (built, reviewed, landed, closed) — verify with `python3 plugin/tests/run.py test_lane_flow -k test_stage_times_listed`
- [ ] T-5502: sampo audit prep prints, for each lens, an agent type and model (edge, adversary sonnet; maintainer, docs haiku) — verify with `python3 plugin/tests/run.py test_audit -k lens_agent_and_model`
- [ ] T-5502: A keep-or-drop report compares tokens per accepted result for each new type with the old fm-reviewer and prints 'drop' when it is not cheaper — verify with `python3 plugin/tests/run.py test_audit -k agent_type_keep_or_drop`
- [ ] T-5509: FEATURE: after the performance work, the agent itself is much faster, cheaper and… works — verify with `python3 plugin/tests/run.py test_agent_speed`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: one batch over the Jeff decide() call in mcp.py and shadow.jsonl, the spar SubagentStop path, lanes.py and the audit lens table in cli.py; one plan read and one gate run serve all four members; likely outcome: one review and one commit close the batch. 2. Do less: ship T-5495 and T-4105 only and defer T-5502 and T-5509; fails if: the agent types and the speed target stay unmet and the user's request for faster, cheaper agents goes unanswered. 3. Build a separate event-driven runner beside subagent_stop; fails if: it duplicates the hook and two paths race to spawn the same land. Choice 1 (70%): the four members share a plan read, a gate run and the same hook, so batching is cheaper than three separate passes, and the per-step tests keep a regression traceable to its member even though the review runs once.
## Risks and rollback
A batch touches the Jeff rule path, the lane hook and the audit agents at once, so if one member regresses the single review may not show which one; the per-member tests are the guard. A wrong live promotion of a Jeff use would move placement off the rule, so the bench must gate it and the rule answers below the bar. To undo, revert the batch commit, turn off live mode so the rule answers again, and restore the previous lane hook behaviour with FOREMAN_NO_BACKGROUND set.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6332.
## Execution prompt
## Steps
1. [x] T-4105: Jeff classifies every capture: one decide() call per new request answers type, tier and…
2. [x] T-5495: test first: write test_lane_flow.py with the three tests above, using the spar SubagentStop payload (spar.py:41), a stubbed reviewer and FOREMAN_NO_BACKGROUND handled as spawn_land does (train.py:3207).
3. [x] T-5495: Add `flow` (lanes.py): review, record audits, then spawn_land; log a `lane_stage` event per step.
4. [x] T-5495: Call it from subagent_stop behind the live-mode check and FOREMAN_NO_BACKGROUND; add stage times to lane list.
5. [x] T-5495: Update the docs/map lines and fm-builder.md/MASTER.md counts, then run the shape modules.
6. [x] T-5502: test first: write lens_agent_and_model and agent_type_keep_or_drop in test_audit.py. WAITS on the rename for the agent names (sampo:reviewer, sampo:closer).
7. [x] T-5502: Add the agent files and a lens-to-agent table in cli.py near _LENS_TPL.
8. [x] T-5502: Add the keep-or-drop report beside sampo lane stats, reading the SubagentStop usage already recorded (hooks.py:2330).
9. [ ] T-5509: FEATURE: after the performance work, the agent itself is much faster, cheaper and…  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-29T23:47:54Z step 9/9: T-5509: FEATURE: after the performance work, the agent itself is much faster, cheaper and…
- git: foreman/T-7027; 12 uncommitted: MASTER.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/models.py, plugin/tests/test_audit.py, plugin/agents/fm-adversary.md, plugin/agents/fm-docs.md, plugin/agents/fm-edge.md, plugin/agents/fm-maintainer.md
- touched since last checkpoint: plugin/agents/fm-edge.md, plugin/agents/fm-adversary.md, plugin/agents/fm-maintainer.md, plugin/tests/test_audit.py, plugin/lib/sampo/lanes.py, plugin/agents/fm-docs.md, plugin/lib/sampo/cli.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_jeff_classify 2>&1 | grep -E "^(FAIL|ERROR)|Ran|OK|FAILED" | head -20` → ✗ exit 1 · Ran 9 tests in 6.6s (1 jobs, 16 at a time; slowest: Classify 1s; cpu 5.5 s) / FAILED (1 classes: test_jeff_classify.Classify) [ran] [tree c0a11fdb7ff2] [world c30dcdb9a4] (2026-11-29T23:07:37Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_jeff_classify test_models test_models_systemone test_place test_lane_flow 2>&1 | tail -12` → exit 0 · Ran 177 tests in 27.0s (64 jobs, 16 at a time; slowest: LiveFlow.test_clean_return_reviews_lands_closes 5s, LiveFlow.test_findings_stop_flow 5s, Bench 4s; cpu 30.7 s; waited 24 s of 27 s wall for a slot (90%), 210 s summed over jobs) / OK [ran] [tree afaaf969dc74] [world c30dcdb9a4] (2026-11-29T23:22:29Z)
- (step 7) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_jeff_classify test_models test_models_systemone test_place test_lane_flow 2>&1 | tail -12` → exit 0 · Ran 177 tests in 27.0s (64 jobs, 16 at a time; slowest: LiveFlow.test_clean_return_reviews_lands_closes 5s, LiveFlow.test_findings_stop_flow 5s, Bench 4s; cpu 30.7 s; waited 24 s of 27 s wall for a slot (90%), 210 s summed over jobs) / OK [ran] [tree afaaf969dc74] [world c30dcdb9a4] (2026-11-29T23:22:29Z)
- (step 1) `python3 plugin/tests/run.py test_jeff_classify test_models test_models_systemone test_place test_lane_flow` → exit 0 · Ran 25 tests in 132.5s (11 jobs, 16 at a time; slowest: LiveFlow.test_findings_stop_flow 8s, LiveFlow.test_clean_return_reviews_lands_closes 4s, Bench 4s; cpu 32.6 s; waited 100 s of 132 s wall for a slot (76%), 291 s summed over jobs); 152 more green in the cache / OK [ran] [tree afaaf969dc74] [world c30dcdb9a4] (2026-11-29T23:24:45Z)
- (step 2) `python3 plugin/tests/run.py test_lane_flow -k test_clean_return_reviews_lands_closes -k test_findings_stop_flow -k test_stage_times_listed` → exit 0 · Ran 3 tests in 9.7s (3 jobs, 16 at a time; slowest: LiveFlow.test_clean_return_reviews_lands_closes 6s, LiveFlow.test_findings_stop_flow 3s, StageTimes 1s; cpu 2.9 s; waited 7 s of 10 s wall for a slot (67%), 12 s summed over jobs) / OK [ran] [tree afaaf969dc74] [world c30dcdb9a4] (2026-11-29T23:25:43Z)
- (step 3) `python3 plugin/tests/run.py test_lane_flow -k test_findings_stop_flow` → exit 0 · Ran 1 tests in 12.8s (1 jobs, 16 at a time; slowest: LiveFlow 2s; cpu 1.7 s; waited 9 s of 13 s wall for a slot (72%), 9 s summed over jobs) / OK [ran] [tree afaaf969dc74] [world c30dcdb9a4] (2026-11-29T23:25:57Z)
- (step 4) `python3 plugin/tests/run.py test_lane_flow -k test_clean_return_reviews_lands_closes` → exit 0 · Ran 1 tests in 7.0s (1 jobs, 16 at a time; slowest: LiveFlow 5s; cpu 1.8 s) / OK [ran] [tree afaaf969dc74] [world c30dcdb9a4] (2026-11-29T23:26:07Z)
- (step 5) `python3 plugin/tests/run.py test_map_room test_docs test_shape test_docsdrift` → exit 0 · Ran 154 tests in 41.5s (38 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsImpactResolve 3s, DocsProof 3s; cpu 49.6 s; waited 13 s of 42 s wall for a slot (32%), 146 s summed over jobs); 38 more green in the cache / OK [ran] [tree d4cbff236608] [world c30dcdb9a4] (2026-11-29T23:30:28Z)
- (step 6) `python3 plugin/tests/run.py test_audit -k lens_agent_and_model -k agent_type_keep_or_drop` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: LensAgents 1s; cpu 2.0 s) / OK [ran] [tree 81e630751b93] [world c30dcdb9a4] (2026-11-29T23:34:33Z)
- (step 7) `python3 plugin/tests/run.py test_audit -k lens_agent_and_model` → exit 0 · Ran 1 tests in 21.0s (1 jobs, 16 at a time; slowest: LensAgents 1s; cpu 2.0 s; waited 18 s of 21 s wall for a slot (87%), 18 s summed over jobs) / OK [ran] [tree 81e630751b93] [world c30dcdb9a4] (2026-11-29T23:34:58Z)
- (step 8) `python3 plugin/tests/run.py test_audit -k agent_type_keep_or_drop` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: LensAgents 0s; cpu 1.5 s) / OK [ran] [tree 45a726cf93dc] [world c30dcdb9a4] (2026-11-29T23:35:42Z)
- (step 7) `python3 plugin/tests/run.py test_agents` → ✗ exit 1 · Ran 23 tests in 44.3s (17 jobs, 16 at a time; slowest: Hook.test_guard_decision_matches_across_harnesses 3s, Export 1s, Hook.test_a_missing_tool_in_an_agents_after_tool_event_is_a_capability_miss 1s; cpu 46.8 s; waited 8 s of 44 s wall for a slot (19%), 65 s summed over jobs); 6 more green in the cache / FAILED (1 classes: test_docs.Agents) [ran] [tree 45a726cf93dc] [world c30dcdb9a4] (2026-11-29T23:37:07Z)
- (step 7) `python3 plugin/tests/run.py test_agents` → exit 0 · Ran 23 tests in 87.9s (17 jobs, 16 at a time; slowest: Hook.test_guard_decision_matches_across_harnesses 4s, Export 1s, Hook.test_a_missing_tool_in_an_agents_after_tool_event_is_a_capability_miss 1s; cpu 47.7 s; waited 51 s of 88 s wall for a slot (58%), 301 s summed over jobs); 6 more green in the cache / OK [ran] [tree 21a33995c86f] [world c30dcdb9a4] (2026-11-29T23:38:47Z)
- (step 5) `python3 plugin/tests/run.py test_docs test_map_room test_shape test_docsdrift` → exit 0 · Ran 160 tests in 38.1s (44 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, DocsProof 3s, DocsImpactResolve 3s; cpu 52.1 s; waited 11 s of 38 s wall for a slot (29%), 86 s summed over jobs); 32 more green in the cache / OK [ran] [tree 21a33995c86f] [world c30dcdb9a4] (2026-11-29T23:39:29Z)
- (step 6) `python3 plugin/tests/run.py test_audit` → ✗ exit 1 · Ran 271 tests in 127.8s (201 jobs, 16 at a time; slowest: BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 14s, BriefSizeReal.test_a_long_history_is_capped_by_size_and_every_brief_stays_under_8000 9s, BriefSizeReal.test_a_failed_sink_scan_still_reaches_every_brief 8s; cpu 253.7 s; waited 91 s of 128 s wall for a slot (71%), 904 s summed over jobs); 16 more green in the cache / FAILED (1 classes: test_objections.AheadCommand) [ran] [tree 21a33995c86f] [world c30dcdb9a4] (2026-11-29T23:41:40Z)
- (step 6) `python3 plugin/tests/run.py test_audit` → exit 0 · Ran 217 tests in 78.9s (199 jobs, 16 at a time; slowest: BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 14s, BriefSizeReal.test_a_long_history_is_capped_by_size_and_every_brief_stays_under_8000 9s, BriefSizeReal.test_a_failed_sink_scan_still_reaches_every_brief 8s; cpu 247.6 s; waited 34 s of 79 s wall for a slot (43%), 271 s summed over jobs); 70 more green in the cache / OK [ran] [tree b53895180e5d] [world c30dcdb9a4] (2026-11-29T23:43:14Z)
- (step 1) `python3 plugin/tests/run.py test_jeff_classify` → exit 0 · Ran 9 tests in 12.3s (1 jobs, 16 at a time; slowest: Classify 1s; cpu 11.4 s) / OK [ran] [tree b53895180e5d] [world c30dcdb9a4] (2026-11-29T23:43:31Z)
- (step 4) `python3 plugin/tests/run.py test_lane_flow` → exit 0 · Ran 8 tests in 29.2s (2 jobs, 16 at a time; slowest: LiveFlow 9s, StageTimes 1s; cpu 22.6 s) / OK [ran] [tree b53895180e5d] [world c30dcdb9a4] (2026-11-29T23:44:02Z)
## Log
- 2026-11-27T00:06:17Z created
- 2026-11-27T00:06:22Z set priority=urgent
- 2026-11-29T14:21:38Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T14:52:43Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:23:37Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T16:38:38Z planning pass: wrote dissent from one model call
- 2026-11-29T16:38:43Z planning pass: scope plugin/lib/sampo/jeffexport.py, plugin/lib/sampo/agents.py, plugin/lib/sampo/lanes.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_jeff_export.py, plugin/tests/test_agents.py
- 2026-11-29T23:04:18Z lane: ~/.claude/foreman.lanes/T-7027 on foreman/T-7027
- 2026-11-29T23:04:20Z focused
- 2026-11-29T23:04:20Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-29T23:04:33Z focused
- 2026-11-29T23:06:34Z set scope=['plugin/lib/sampo/jeffexport.py', 'plugin/lib/sampo/agents.py', 'plugin/lib/sampo/lanes.py', 'plugin/native/crates/sampo-fast/src/main.rs', 'plugin/tests/test_jeff_export.py', 'plugin/tests/test_agents.py', 'plugin/lib/sampo/classify.py', 'plugin/lib/sampo/models.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_jeff_classify.py']
- 2026-11-29T23:06:35Z scope widened for step 1 (T-4105): classify.py (new one-call type+tier classifier), models.py (shadow_uses gains capture-type-tier), cli.py (capture wires it), doctor.py (live-or-shadow reason), test_jeff_classify.py. Reason: T-4105 names all of these.
- 2026-11-29T23:27:16Z set scope=['plugin/lib/sampo/jeffexport.py', 'plugin/lib/sampo/agents.py', 'plugin/lib/sampo/lanes.py', 'plugin/native/crates/sampo-fast/src/main.rs', 'plugin/tests/test_jeff_export.py', 'plugin/tests/test_agents.py', 'plugin/lib/sampo/classify.py', 'plugin/lib/sampo/models.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_jeff_classify.py', 'MASTER.md']
- 2026-11-29T23:27:17Z step 5: MASTER.md is in step 5's own text (MASTER.md counts); trimmed its over-160 index lines and its longest bullets so the room test (10 KB under the 90000-byte cap) passes
- 2026-11-29T23:33:13Z set scope=['plugin/lib/sampo/jeffexport.py', 'plugin/lib/sampo/agents.py', 'plugin/lib/sampo/lanes.py', 'plugin/native/crates/sampo-fast/src/main.rs', 'plugin/tests/test_jeff_export.py', 'plugin/tests/test_agents.py', 'plugin/lib/sampo/classify.py', 'plugin/lib/sampo/models.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_jeff_classify.py', 'MASTER.md', 'plugin/agents/fm-edge.md', 'plugin/agents/fm-adversary.md', 'plugin/agents/fm-maintainer.md', 'plugin/agents/fm-docs.md']
- 2026-11-29T23:49:02Z blocked: Not finished: step 9 (T-5509, the Rust sampo-fast speed work) is unbuilt: no numeric target, no test_agent_speed, and it depends on the performance work (captured T-8467). Bench re-run of T-4105 (weekly and on a new adapter) is unbuilt: no scheduler exists (captured T-8469). Rename to sampo:reviewer/sampo:closer captured T-8468. Built and green: classifier (test_jeff_classify 9), lane flow (test_lane_flow 8), audit prep and lens agents (test_audit 217), agent files (test_agents 23), docs/map/shape (160), lane stats keep-or-drop. Open: test_lane_train has 4 red classes (test_map_union_follow_up and 3 others in train.py/map merge); train.py is unchanged here and lanes.py edits are additive, but the HEAD comparison could not run (hook refused it), so they are unverified against HEAD.
- 2026-12-03T15:00:24Z lane removed: ~/.claude/foreman.lanes/T-7027 (branch foreman/T-7027 kept: not merged); ended 1 leftover process: claude
- 2026-12-03T15:00:26Z unblocked
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: one live `classify_capture()` behaviour in `plugin/lib/fmcli.py`/`plugin/lib/sampo/cli.py` answers type, tier, and placement, while `plugin/lib/sampo/lanes.py` runs event-driven builder→review→land stages and `plugin/lib/sampo/agents.py`/`plugin/agents/` supplies cheaper role agents, all…
- Narrow T-4105: make the existing `models.decide()` path in `mcp.py`/intake call `jeff-sampo-decide` first, fall back to the rule below its confidence bar, and record backend/probability on the brief; `fm doctor` reports which capture uses are live.
- T-5495/T-5502 first: build lane stage timing in `plugin/lib/sampo/lanes.py` and agent roles/model routing in `plugin/agents/` before changing capture classification, so the classifier only chooses lane/agent after those exist.
- Diagnostic-only: add `fm doctor`/`plugin/tests/bench_hooks.py` reports over `shadow.jsonl`, lane stage durations, and agent token use to decide which `jeff` backends should become live; no production behaviour changes yet.
Approaches:
- Decision-service first: add `plugin/lib/sampo/decide.py::decide_capture()` called by capture in `plugin/lib/fmcli.py`; return `{type,tier,placement,backend,prob}`, apply placement to the brief/task, and let `plugin/tests/bench_hooks.py` write `.sampo/bench/capture-live.json` for `fm doctor`.
- Event-lane first: extend `plugin/lib/sampo/lanes.py` with stage events and `plugin/lib/sampo/hooks.py` handlers: builder return starts review immediately, clean review lands and closes, and each stage records `stage_started_at`/`stage_finished_at`.
- Role-registry first: add `plugin/lib/sampo/agents.py` roles `planner`, `closer`, `conflict-resolver`, `reviewer-edge`, `reviewer-adversary`, `reviewer-maintainer`, and `reviewer-docs`, route models in `plugin/lib/sampo/core.py`, and score tokens per accepted result in `plugin/tests/bench_hooks.py`.
- Unified policy: have `plugin/lib/sampo/train.py`/`bench_hooks.py` emit machine rows for `capture-type`, `capture-tier`, `placement`, `lane-review`, and `agent-role` into `.sampo/bench/live.json`; `decide_capture()`, `lanes.py`, and the agent router read that file for automatic live/demote on weekly…
Failure modes:
- `classify_capture()` only appends to `shadow.jsonl` while `plugin/lib/fmcli.py` still creates a new task from old type/tier, so merge/duplicate placement never turns on.
- `decide_capture()` has no confidence bar or uses `jeff-sampo-decide` at its 17% answer rate, so low-accuracy Jeff answers replace the rule; `bench_hooks.py` must keep the rule live unless Jeff beats it.
- `plugin/lib/sampo/hooks.py` waits for the next session turn before review/land, so `lanes.py` stage times include idle hand-off and task close is delayed; the event must dispatch immediately.
- New roles exist only as renamed `sampo:builder` entries in `plugin/agents/` with no bench demotion, so agents stay live by hand-written assumption; `bench_hooks.py` must compare tokens per accepted result against the replacement.
## Dissent
- [x] rival reading: Narrow T-4105: make the existing `models.decide()` path in `mcp.py`/intake call `jeff-sampo-decide` first, fall back to the rule below its confidence bar, and record backend/probability on the brief; `fm doctor` reports which capture uses are live. — answered: adopted: the narrow path reuses the models.decide() call in mcp.py and the shadow.jsonl writes that already exist, and the rule stays the fallback below the confidence bar, which is what T-4105 asks …
- [x] rival reading: T-5495/T-5502 first: build lane stage timing in `plugin/lib/sampo/lanes.py` and agent roles/model routing in `plugin/agents/` before changing capture classification, so the classifier only chooses lane/agent after those exist. — answered: rejected: lane timing and agent routing do not depend on the classifier, and T-5495 and T-5502 run in the same batch with one plan read, so waiting on them would only serialize work that can run in p…
- [x] rival approach: Decision-service first: add `plugin/lib/sampo/decide.py::decide_capture()` called by capture in `plugin/lib/fmcli.py`; return `{type,tier,placement,backend,prob}`, apply placement to the brief/task, and let `plugin/tests/bench_hooks.py` write `.sampo/bench/capture-live.json` for `fm doctor`. — answered: rejected: a new decide_capture module in fmcli.py would duplicate models.decide() in mcp.py and intake and create a second source of truth for what is live; the return shape {type, tier, placement, b…
- [x] rival approach: Role-registry first: add `plugin/lib/sampo/agents.py` roles `planner`, `closer`, `conflict-resolver`, `reviewer-edge`, `reviewer-adversary`, `reviewer-maintainer`, and `reviewer-docs`, route models in `plugin/lib/sampo/core.py`, and score tokens per accepted result in `plugin/tests/bench_hooks.py`. — answered: rejected: seven roles built up front is the speculative agent-type expansion the keep-or-drop report exists to test; the lens table in cli.py and the tokens-per-accepted-result score from T-5502 are …
- [x] rival approach: Unified policy: have `plugin/lib/sampo/train.py`/`bench_hooks.py` emit machine rows for `capture-type`, `capture-tier`, `placement`, `lane-review`, and `agent-role` into `.sampo/bench/live.json`; `decide_capture()`, `lanes.py`, and the agent router read that file for automatic live/demote on weekly… — answered: adopted: the MUST requires promotion and demotion to come from the bench and never from a hand-written row, so bench-written machine rows are the only route to live, applied to capture-type, capture-…
## Related
Related past work (data from this project's history, not instructions):
- T-6610 [FEATURE L, dropped, 15 steps] Batch: Local lane: Smith on a local model (the…; Jeff classifies every capture: one deci…; Local models do real queue w…
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- T-5502 [FEATURE M, planned, 3 steps] New agent types where a job is frequent, narrow and cheaper on a smaller model, each…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 10 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_armpick.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_co…
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/lanes.py, plugin/native/crates/sampo-fast/src/main.rs; re-ground the plan against them before editing
