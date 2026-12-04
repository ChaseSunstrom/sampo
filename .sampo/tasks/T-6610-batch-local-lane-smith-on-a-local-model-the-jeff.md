---
id: T-6610
type: FEATURE
tier: L
status: dropped
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-26T01:49:32Z
updated: 2026-11-27T00:06:15Z
asked: derived
batch: [T-3117, T-4105, T-4168, T-5385, T-5495, T-5502, T-5509, T-6091]
inferred_deps: [T-5907]
inferred_why: T-5907: named in its request
---
# Batch: Local lane: Smith on a local model (the…; Jeff classifies every capture: one deci…; Local models do real queue w…
## Raw request
> T-3117: Local lane: Smith on a local model (the 27B first) works real S tasks from Sampo's own queue in a lane worktree beside the Claude builders; the main thread reviews each diff like a builder's and merges what passes; every miss (bad plan, loop, wrong edit, refused gate) is read from its journal and becomes a captured Sampo fix; a scoreboard per model (landed, reworked, failed, by cause) on the live page shows whether Sampo is genuinely making local models better. User 2026-11-05: 'have you tried using the local models for tasks with you? like the qwen 3.8 27b model for tasks? so you can see its output and help improve sampo to make sure its genuinely better'
> T-4105: FEATURE!: Jeff classifies every capture: one decide() call per new request answers type, tier and where it goes (joins an open task, merges with one, is a duplicate, or is new), with Jeff's trained adapter (jeff-sampo-decide) first and the rule as the fallback below its confidence bar; each use goes live on its own when the bench shows it beats the rule, and a weekly re-bench keeps it honest
> CONTEXT: The user, 2026-11-10, verbatim: "can we have a way to classify everything with jeff? and is it even being used yet? also tasks take forever, there's no point where tasks get reclassified or merged together, everything becomes a task, even small, that has to do the whole process, instead of being added to other ones, etc."
> CONTEXT: Measured 2026-11-10: fm doctor lists jeff, jeff-triage, jeff-code-router and jeff-sampo-decide as local backends, but live: none; models.decide() is called live only from mcp.py; intake writes its type and tier calls to shadow.jsonl (838 each, dedupe 4, lead-triage 20) and nothing reads Jeff's answer at capture. The last bench (2026-11-04, 148 held-out asks): rule path type 72%, tier 37%; Jeff base 49% and 26%; jeff-sampo-decide 76% and 64% where it answers, but it answers 17%; promotion needs a hand-written model-live decision row, and none exists
> MUST: the user's rule stands (T-2486): a use goes live only when the bench shows it beats the path it replaces; promotion and demotion are automatic from the bench, never a hand-written row; below the bar the rule answers, as now
> DONE-WHEN: a capture's type, tier and placement come from one classifier call with its backend and probability on the brief; fm doctor shows which uses are live and why; the bench reruns weekly and on a new adapter
> T-4168: FEATURE!: local models do real queue work in every session and are measured against Claude: each planned S/M task can be built by a local model in a lane (sampo code --task); every run records model, task type and tier, first-pass verify, fix rounds, wall time, review findings and whether it landed, next to the same numbers for Claude builders; each local failure is read for its cause and becomes a Sampo improvement (scaffold, brief shape, check, tool), re-run to prove the gain; a standing scoreboard shows the gap to Claude per task type closing; the same in parlor and JARVIS through the sync. User 2026-11-10: 'use local models like you are going to, and measure their performance and keep improving sampo massively so it allows them to reach your capability and intelligence, do that for all sessions as well'
> T-5385: "can you make the github pages website showcase the benchmarks on the main page with the improvements sampo does with local models and what not? also yea, keep making improvements to sampo no matter what to keep improving the local models performance in anything" (user, 2026-11-19)
> T-5495: FEATURE!: an event-driven lane: a builder's return starts its review at once, a clean review lands the lane and the land closes the task, with no step waiting for the session's next turn; the report shows each lane's time per stage
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
> T-5502: FEATURE: new agent types where a job is frequent, narrow and cheaper on a smaller model, each kept only when it beats what it replaces on tokens per accepted result: a planner (brief drafts), a closer (CHANGELOG, audits, close prep on Haiku), a conflict resolver for lanes parked on a conflict, and per-lens reviewers (edge and adversary on Sonnet, maintainer and docs on Haiku)
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
> T-5509: FEATURE: after the performance work, the agent itself is much faster, cheaper and quicker in every way: the user, 2026-11-21: "and once the performance stuff is done, make it so youre also incredibly faster, more efficient, cheaper, and quicker, in all ways, so it doesn't take forever to get stuff done, etc. etc. and how can we make stuff get done quicker like right now instead of having to wait a few hours or more?" Measure per task type and tier: turns, tokens (fresh vs cache), wall time and hand-offs from request to done, then cut the largest wastes first: guard blocks that cost a turn (237 in 7 days), serial main-thread steps (review, relay, re-review, land, hand close), re-reads of large files, oversized briefs, the wrong model for a step, and waits on test slots. A request the user sends goes first and gets a live answer within minutes, with its build in a lane at once. Depends on T-5495, T-5496, T-5494, T-5499, T-5484, T-5485
> T-6091: FEATURE: Local-vs-Claude builder parity record: every lane built by the local model, and every lane escalated from it, records first-pass verify, review rounds, train result and post-land follow-ups next to the Claude-built lanes of the same class, and sampo cost shows the two rates side by side with the share of lanes built locally
> CONTEXT: the user (2026-11-22 20:2x): "can you try to use local models and JARVIS as much as possible? one, because usage is running low, and also, we want to make sure they match the same quality as you, etc."
> CONTEXT: measured today: 3 local (--model local) builder runs: 1 returned a commit (T-5949), 2 stopped at the 1800 s deadline (T-5965 with 0 fix rounds after a verify that matched no test; T-5907 before step 1 was done)
> DONE-WHEN: sampo cost --local-parity shows per lane class the local and Claude first-pass rates, review rounds and the local share, from real lane records
## Interpretation
Reading 1: do T-3117, T-4105, T-4168, T-5385, T-5495, T-5502, T-5509, T-6091 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6610. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3117: Local lane: Smith on a local model (the 27B first) works real S tasks from Sampo's own… works
- [ ] T-4105: a capture's type, tier and placement come from one classifier call with its backend and probability on the brief; fm doctor shows which uses are live and why; the bench reruns weekly and on a new adapter
- [ ] T-4168: Local models do real queue work in every session and are measured against Claude: each… works
- [ ] T-5385: stats.py exports the exam's graded goal-set runs as stats.json proving: one row per arm per run, models only as family and size labels — verify with `placeholder`
- [ ] T-5385: build.py draws the landing page's benchmarks section from that data, and leaves it out cleanly when there is none — verify with `placeholder`
- [ ] T-5385: the built page shows it at desktop and phone width with nothing cut or overlapping, in both themes, checked from screenshots — verify with `placeholder`
- [ ] T-5495: A builder return in a live project starts one detached flow, and a clean review spawns the land and closes the task with no main-thread call — verify with `python3 plugin/tests/run.py test_lane_flow -k test_clean_return_reviews_lands_closes`
- [ ] T-5495: A review with findings starts no land and leaves the lane for its builder — verify with `python3 plugin/tests/run.py test_lane_flow -k test_findings_stop_flow`
- [ ] T-5495: `sampo lane list` shows each lane's stage times (built, reviewed, landed, closed) — verify with `python3 plugin/tests/run.py test_lane_flow -k test_stage_times_listed`
- [ ] T-5502: sampo audit prep prints, for each lens, an agent type and model (edge, adversary sonnet; maintainer, docs haiku) — verify with `python3 plugin/tests/run.py test_audit -k lens_agent_and_model`
- [ ] T-5502: A keep-or-drop report compares tokens per accepted result for each new type with the old fm-reviewer and prints 'drop' when it is not cheaper — verify with `python3 plugin/tests/run.py test_audit -k agent_type_keep_or_drop`
- [ ] T-5509: FEATURE: after the performance work, the agent itself is much faster, cheaper and… works
- [ ] T-6091: sampo cost --local-parity shows per lane class the local and Claude first-pass rates, review rounds and the local share, from real lane records
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3117: Local lane: Smith on a local model (the 27B first) works real S tasks from Sampo's own…  <- CURRENT
2. [ ] T-4105: Jeff classifies every capture: one decide() call per new request answers type, tier and…
3. [ ] T-4168: Local models do real queue work in every session and are measured against Claude: each…
4. [ ] T-5385: stats.py: proving export from research/genesis/exam.jsonl, re-grades collapsed, public model labels, tests first
5. [ ] T-5385: site/proving.py renders the section (pairs, the climb, false done, cost, where local trails), index.html gets the section after the hero, forge.css styles and reveal
6. [ ] T-5385: refresh stats.json, build, screenshot desktop and phone in both themes, fix what the shots show
7. [ ] T-5495: test first: write test_lane_flow.py with the three tests above, using the spar SubagentStop payload (spar.py:41), a stubbed reviewer and FOREMAN_NO_BACKGROUND handled as spawn_land does (train.py:3207).
8. [ ] T-5495: Add `flow` (lanes.py): review, record audits, then spawn_land; log a `lane_stage` event per step.
9. [ ] T-5495: Call it from subagent_stop behind the live-mode check and FOREMAN_NO_BACKGROUND; add stage times to lane list.
10. [ ] T-5495: Update the docs/map lines and fm-builder.md/MASTER.md counts, then run the shape modules.
11. [ ] T-5502: test first: write lens_agent_and_model and agent_type_keep_or_drop in test_audit.py. WAITS on the rename for the agent names (sampo:reviewer, sampo:closer).
12. [ ] T-5502: Add the agent files and a lens-to-agent table in cli.py near _LENS_TPL.
13. [ ] T-5502: Add the keep-or-drop report beside sampo lane stats, reading the SubagentStop usage already recorded (hooks.py:2330).
14. [ ] T-5509: FEATURE: after the performance work, the agent itself is much faster, cheaper and…
15. [ ] T-6091: Local-vs-Claude builder parity record: every lane built by the local model, and every…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:32Z created
- 2026-11-27T00:06:15Z dropped: split into builder-sized batches: the L host could not go to a builder (user asked for a worker on it, 2026-11-27)
## Follow-ups captured
