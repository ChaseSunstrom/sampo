---
id: T-6821
type: FEATURE
tier: L
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_builder.py, plugin/tests/test_left_out.py, plugin/agents/fm-builder.md, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_cli.py, plugin/tests/test_workflow.py, plugin/tests/test_tick.py, plugin/tests/test_ledger.py]
depends_on: []
source: user
created: 2026-11-26T01:51:36Z
updated: 2026-12-03T13:42:14Z
asked: derived
batch: [T-5746, T-5790, T-5827, T-5828, T-5929, T-6316, T-6414, T-6420]
planned_by: run-plan
rival_at: 2026-11-29T14:23:02Z
rival_split: true
plan_verify: [python3 -I -m pytest plugin/tests/test_builder.py -q, python3 -I -m pytest plugin/tests/test_left_out.py -q, python3 -I -m pytest plugin/tests/test_lanes.py -q]
lane_branch: foreman/T-6821
base: ea8e463860a9185733437ea800097025f355e4b2
base_tree: c3bab3f74f216888c877cba072e125a8d9eb9264
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-30T05:42:17Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_builder.py, plugin/tests/test_left_out.py, plugin/agents/fm-builder.md]
builder_model: haiku
paused_tree: f5a1d45bf2809ebe11f54d45ab46a57f0b89536b
run_kept: ~/.claude/foreman.lanes/T-6821
parked_tip: ea8e463860a9185733437ea800097025f355e4b2
parked_for: T-9517
---
# Batch: FEATURE: a builder lane that ended with…; Left out of T-5599: No 'sampo peek' or …; Left out of T-5516: (3) a bu…
## Raw request
> T-5746: FEATURE: a builder lane that ended with work uncommitted, or whose review asks for changes, is relaunched headless (sampo run, a claude -p builder on the same branch) when no lead session picks it up within 15 minutes, so the lead's next turn finds it done, not waiting (T-5516 part)
> T-5790: Left out of T-5599 (Multi-id verbs: `sampo task show IDS --section X` and `sampo task ls IDS` take several…): No 'sampo peek' or file-range reads. No change to 'task show --story/--full/--json' for a single id beyond looping (a list with --json prints a JSON array; --story/--full with several ids prints each in turn). No change to what bare 'task ls' or 'task list' does (still queue, with the quiet note). No multi-id for other task verbs (ac, step, set, evidence).
> 
> The request asked for this: "166 loop turns and 124 throwaway helper-script writes in the lead (~0.5M a day)"
> The plan put it under Non-goals, so T-5599 closed without it. Build it, or drop it on purpose.
> T-5827: Left out of T-5516 (FEATURE: automate the chores that cost agent turns, measured from one session's turns…): (3) a builder that ended with work uncommitted is recovered by the tick: its own follow-up (needs claude -p builders and a lead-session check); held by the discovered allowance today, filed when there is room.
> 
> The request asked for this: "(3) a builder that ended with work uncommitted is recovered by the tick, not on the lead's next turn;"
> The plan put it under Non-goals, so T-5516 closed without it. Build it, or drop it on purpose.
> T-5828: Left out of T-5516 (FEATURE: automate the chores that cost agent turns, measured from one session's turns…): User 2026-11-21: 'more stuff should be automated to help with cost and speed': the four criteria and the hand-close grouping are this task's share; the lead-calls-per-lane measure is read from the ledger after landing, not gated here.
> 
> The request asked for this: "User 2026-11-21: 'more stuff should be automated to help with cost and speed, so agents don't need to do things, as much as possible, and prevent turns'"
> The plan put it under Non-goals, so T-5516 closed without it. Build it, or drop it on purpose.
> T-5929: Left out of T-5680 (Workflow stages typed and capped: refuse a Workflow agent() stage with no agentType and…): The request's clause 'T-5497 only warns today': there is no warning in the tree (T-5497 is still planned, hooks.py has no Workflow or Agent type check), so nothing is replaced; T-5497's own Agent/Task warning stays its work and is not built here. No Agent/Task-tool check (T-5497 warns on those, T-5681 adds sampo:fm-fixer and fm-resolver types: if T-5497 lands first this reuses its type table, else it defines the table in budget.py for T-5497 to reuse). No change to the shipped plugin/workflows/ideas.js and review.js beyond what the new check needs to pass (review.js:68 names agentType 'general-purpose' with effort low and no maxTurns: retype it to sampo:fm-scout). No new module (a new lib module trips the repo-shape classes). No per-stage maxTurns in scripts: the Workflow API has none.
> 
> The request asked for this: "T-5497 only warns today"
> The plan put it under Non-goals, so T-5680 closed without it. Build it, or drop it on purpose.
> T-6316: Left out of T-5513 (FEATURE: prevent merge conflicts instead of resolving them: (1) measure which files…): The user's sentence itself is covered by the four criteria; whether conflicts fell is read from the recorded conflict files after landing, not gated here.
> 
> The request asked for this: "User 2026-11-21: 'and preventing conflicts/fixes that need done'"
> The plan put it under Non-goals, so T-5513 closed without it. Build it, or drop it on purpose.
> T-6414: FEATURE: sampo bench lane: replay a landed task through today's automated path (sampo run picks it, a Haiku builder in a lane at the task's original base, the pilot reviews headless, accept) with no lead turn, measure dollars (headless children counted, T-6071), wall time and the landed tests' result; arm beside the plain Claude Code arm (~/.cache/claude-ops/native/run.py) on the same 3 tasks (T-6323, T-6322, T-6299). The user, 2026-11-25: historical lane costs include the lead's hand work before the fixes, so they are not a fair Sampo figure.
> T-6420: FEATURE: Sampo fast path for S tasks: beat plain Claude Code on cost and speed on small obvious tasks (plain Opus medium did T-6323 for $0.26 in 142 s; Sampo spent 990k tokens). One session, guards on, no brief expansion/audit/per-step gates, one targeted test run before land; full Sampo only for M/L or a red test. Measure against the plain figures in ~/.cache/claude-ops/native.
## Interpretation
Reading 1: do T-5746, T-5790, T-5827, T-5828, T-5929, T-6316, T-6414, T-6420 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6821. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5746: FEATURE: a builder lane that ended with work uncommitted, or whose review asks for… works — verify with `python3 plugin/tests/run.py test_lanepilot -k HeadlessRelaunch`
- [ ] T-5790: Left out of T-5599: No 'sampo peek' or file-range reads. No change to 'task show… works — verify with `python3 plugin/tests/run.py test_cli -k MultiIdShow`
- [ ] T-5827: Left out of T-5516: (3) a builder that ended with work uncommitted is recovered by the… works — verify with `python3 plugin/tests/run.py test_tick -k UncommittedRecovery`
- [ ] T-5828: Left out of T-5516: User 2026-11-21: 'more stuff should be automated to help with cost… works — verify with `python3 plugin/tests/run.py test_tick -k HandCloseGrouping`
- [ ] T-5929: Left out of T-5680: The request's clause 'T-5497 only warns today': there is no warning… works — verify with `python3 plugin/tests/run.py test_workflow -k AgentTypeRefusal`
- [ ] T-6316: Left out of T-5513: The user's sentence itself is covered by the four criteria; whether… works — verify with `python3 plugin/tests/run.py test_ledger -k LeadCallsPerLane`
- [ ] T-6414: Sampo bench lane: replay a landed task through today's automated path (sampo run picks… works — verify with `python3 plugin/tests/run.py test_bench -k ReplayLanding`
- [ ] T-6420: Sampo fast path for S tasks: beat plain Claude Code on cost and speed on small obvious… works — verify with `python3 plugin/tests/run.py test_fastpath -k SmallTaskCost`
## Non-goals
## Approach (options → choice → why)
1. use what exists: build the uncommitted-work recovery and relaunch in T-5746 and reuse it for T-5827 and T-5828; fails if: the lead's next-turn check already covers the same case, so the relaunch repeats work. 2. do less: build T-5746, T-5790 and T-5929, and drop T-5828 and T-6316 on purpose with a recorded reason; likely outcome: the hand-close chores the request asked to automate stay manual. 3. do all eight: fails if: T-6420's fast path and T-6414's bench compete for one budget and neither is measured. Choice 1 (60%): reuse the T-5746 path, since T-5827 and T-5828 need it and dropping them loses the ask; the 60% reflects that no check yet shows the lead's next-turn check misses this case.
## Risks and rollback
A relaunched builder runs headless on the same branch with no lead watching, so it can commit over a lead's in-progress work or spend budget in a loop. Undo by disabling the 15-minute relaunch flag and reverting its commit. The multi-id verbs in T-5790 change output that scripts may parse as one row; undo by reverting the verb change and keeping single-id output.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/tests/test_audit.py, plugin/tests/test_evidence_quality.py; past FIXes T-5906, T-5907, T-6188, T-6332, T-6548.
## Execution prompt
## Steps
1. [x] T-5746: FEATURE: a builder lane that ended with work uncommitted, or whose review asks for…
2. [x] T-5790: Left out of T-5599: No 'sampo peek' or file-range reads. No change to 'task show…
3. [x] T-5827: Left out of T-5516: (3) a builder that ended with work uncommitted is recovered by the…
4. [x] T-5828: Left out of T-5516: User 2026-11-21: 'more stuff should be automated to help with cost…
5. [ ] T-5929: Left out of T-5680: The request's clause 'T-5497 only warns today': there is no warning…  <- CURRENT
6. [x] T-6316: Left out of T-5513: The user's sentence itself is covered by the four criteria; whether…
7. [ ] T-6414: Sampo bench lane: replay a landed task through today's automated path (sampo run picks…
8. [ ] T-6420: Sampo fast path for S tasks: beat plain Claude Code on cost and speed on small obvious…
## Resume here
<!-- auto -->
- 2026-11-30T05:47:50Z step 2/8: T-5790: Left out of T-5599: No 'sampo peek' or file-range reads. No change to 'task show…
- git: foreman/T-6821; 4 uncommitted: plugin/lib/sampo/pilotsig.py, plugin/tests/test_cli.py, plugin/tests/test_lanepilot.py, plugin/tests/test_workflow.py
- touched since last checkpoint: plugin/tests/test_lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_cli.py, plugin/tests/test_workflow.py
## Docs impact
## Verification evidence
- (ac 5) `timeout 300 python3 plugin/tests/run.py test_workflow -k AgentTypeRefusal 2>&1 | tail -15` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: AgentTypeRefusal 0s; cpu 1.3 s) / OK [ran] [tree 3b18bb3cb171] [world c30dcdb9a4] (2026-11-30T05:47:47Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_workflow -k AgentTypeRefusal 2>&1 | tail -15` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: AgentTypeRefusal 0s; cpu 1.3 s) / OK [ran] [tree 3b18bb3cb171] [world c30dcdb9a4] (2026-11-30T05:47:47Z)
- (ac 6) `timeout 300 python3 plugin/tests/run.py test_ledger -k LeadCallsPerLane 2>&1 | tail -30` → ✗ exit 1 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: LeadCallsPerLane 0s; cpu 1.4 s) / FAILED (1 classes: test_ledger.LeadCallsPerLane) [ran] [tree 95346813740f] [world c30dcdb9a4] (2026-11-30T05:48:48Z)
- (ac 6) `timeout 300 python3 plugin/tests/run.py test_ledger -k LeadCallsPerLane 2>&1 | tail -30` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: LeadCallsPerLane 0s; cpu 1.4 s) / OK [ran] [tree 4856da6d99db] [world c30dcdb9a4] (2026-11-30T05:48:55Z)
- (step 2) `timeout 300 python3 plugin/tests/run.py test_ledger -k LeadCallsPerLane 2>&1 | tail -30` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: LeadCallsPerLane 0s; cpu 1.4 s) / OK [ran] [tree 4856da6d99db] [world c30dcdb9a4] (2026-11-30T05:48:55Z)
- (step 6) `python3 plugin/tests/run.py test_ledger -k LeadCallsPerLane` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: LeadCallsPerLane 0s; cpu 1.4 s) / OK [ran] [tree 4856da6d99db] [world c30dcdb9a4] (2026-11-30T05:49:00Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k HeadlessRelaunch` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 16 at a time; slowest: HeadlessRelaunch 1s; cpu 1.7 s) / OK [ran] [tree 4856da6d99db] [world c30dcdb9a4] (2026-11-30T05:49:03Z)
- (step 3) `python3 plugin/tests/run.py test_tick -k UncommittedRecovery` → exit 0 · Ran 2 tests in 7.1s (1 jobs, 16 at a time; slowest: UncommittedRecovery 1s; cpu 1.5 s; waited 5 s of 7 s wall for a slot (74%), 5 s summed over jobs) / OK [ran] [tree 192c3f71b9fd] [world c30dcdb9a4] (2026-11-30T05:50:20Z)
- (step 2) `python3 plugin/tests/run.py test_cli -k MultiIdShow` → exit 0 · Ran 3 tests in 22.9s (1 jobs, 16 at a time; slowest: MultiIdShow 1s; cpu 2.1 s; waited 20 s of 23 s wall for a slot (88%), 20 s summed over jobs) / OK [ran] [tree 9056318f50e2] [world c30dcdb9a4] (2026-11-30T05:51:34Z)
- (step 4) `python3 plugin/tests/run.py test_tick -k HandCloseGrouping` → exit 0 · Ran 3 tests in 22.2s (1 jobs, 16 at a time; slowest: HandCloseGrouping 0s; cpu 1.5 s; waited 20 s of 22 s wall for a slot (91%), 20 s summed over jobs) / OK [ran] [tree f5a1d45bf280] [world c30dcdb9a4] (2026-11-30T05:52:27Z)
## Log
- 2026-11-26T01:51:36Z created
- 2026-11-29T14:20:46Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T14:52:43Z planning pass: wrote dissent from one model call
- 2026-11-29T14:52:48Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_builder.py, plugin/tests/test_left_out.py, plugin/agents/fm-builder.md
- 2026-11-30T05:42:13Z lane: ~/.claude/foreman.lanes/T-6821 on foreman/T-6821
- 2026-11-30T05:42:17Z focused
- 2026-11-30T05:42:17Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-30T05:44:10Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_left_out.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanepilot_trigger.py']
- 2026-11-30T05:44:12Z scope: widened for T-5746 (step 1): the headless relaunch's tick is in pilotsig.py and its tests in test_lanepilot.py; the lane's own resolver/builder tests live there, not in the planned files
- 2026-11-30T05:47:12Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_left_out.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_cli.py']
- 2026-11-30T05:47:12Z scope: step 2 (T-5790) pins its non-goals in plugin/tests/test_cli.py (MultiIdShow); the built multi-id show/ls is test_task_multi.py
- 2026-11-30T05:47:42Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_left_out.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_workflow.py']
- 2026-11-30T05:52:33Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_left_out.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_workflow.py', 'plugin/tests/test_tick.py']
- 2026-11-30T05:52:33Z scope: test_tick.py is step 3 and 4's new test module (T-5827, T-5828)
- 2026-11-30T05:52:35Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_left_out.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_workflow.py', 'plugin/tests/test_tick.py', 'plugin/tests/test_ledger.py']
- 2026-11-30T05:52:36Z scope: test_ledger.py is step 6's new test module (T-6316)
- 2026-11-30T06:02:01Z blocked: Steps 1-6 are built and evidenced. Steps 7 (T-6414 bench replay) and 8 (T-6420 S-task fast path) are not built: they need new session paths, and their measured targets need live Claude runs, which the no-Claude-bench rule bars without the user's call (decisions recorded). Also red: test_lanepilot ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero prints an extra usage e.g. line (cli.py:10882); not in this diff, base not verified (a base run was blocked by a hook). Changes left uncommitted in the lane
- 2026-12-03T13:42:12Z lane removed: ~/.claude/foreman.lanes/T-6821 (branch foreman/T-6821 kept: not merged)
- 2026-12-03T13:42:14Z unblocked
## Follow-ups captured
- [ ] FIX: test_lanepilot ExceptionLines.test_exception_on_the_cli_is_one_line_and_nonzero is red: an expired contract's lane pilot prints the usage e.g. line (cli.py:10882) as a second line. Found while running T-6821's touched modules; T-6821's dif… (f-a97c3257 folded) — whole text: audits/T-6821.finding-a97c3257.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Main reading: build T-5746 and close T-5827 as the same work.** A tick in `plugin/lib/sampo/lanes.py` (or wherever `sampo run`'s tick lives, via `plugin/lib/sampo/cli.py`) finds lanes that are stalled. A lane is stalled if its builder exited with a dirty worktree, or its review verdict is "change…
- **The batch is a triage.** Each "Left out of" ticket (T-5790, T-5827, T-5828, T-5929, T-6316) gets an explicit build-or-drop decision recorded on the task. Only T-5746/T-5827 and possibly T-5790 get code. T-5790 would make multi-id `task show`/`task ls` cover other verbs (`ac`, `step`, `set`, `evid…
- **T-6414 is in scope as the proof.** `sampo bench lane` replays a landed task through the new unattended path. It measures dollars, including headless children (T-6071), wall time, and test result. It would show the relaunch works with no lead turn.
- **T-5929 is built rather than dropped.** This means adding the Agent/Task type warning in `plugin/lib/sampo/hooks.py` with a shared type table in `budget.py`. It collides with T-5497, which is still planned.
Approaches:
- **Tick-side detector plus relaunch.** Extend the existing tick to classify each lane: dirty worktree (`git status --porcelain` in the lane), review verdict == changes, and last lead activity older than 15 minutes, read from the session ledger or heartbeat. It then spawns `claude -p` through the sam…
- **Claim lock instead of a timestamp check.** The lead session takes a lease on a lane when it reads that lane's status. The tick relaunches only when there is no live lease and 15 minutes have passed since the lane ended. This avoids racing the lead at minute 15.
- **Reuse `sampo run` wholesale.** Mark the stalled lane's task as runnable again in `core.py` state, so the existing picker relaunches it on its branch. There is no new spawn path. The work is only a "resume on existing branch" flag in `lanes.py` so it doesn't cut a fresh lane.
- **Bookkeeping for the drops.** Record decisions for T-5828, T-6316 and T-5929 (dropped, deferred to T-5497) on the tasks under `.sampo/tasks/`. This keeps the "Left out of" generator from refiling them.
Failure modes:
- **Double builders.** The lead picks the lane up at about minute 15 while the tick also relaunches it. Two writers then share one branch or worktree in `lanes.py`. The cause is a missing lease or atomic claim, or the lead-activity check reading a stale ledger.
- **Relaunch loops.** A builder that keeps ending dirty, or a review that keeps asking for changes, gets relaunched every tick forever. This burns headless dollars that T-6071 counts but nothing caps. The fix is a per-lane relaunch counter and limit, plus a budget check in `budget.py`.
- **Relaunch loses context or state.** The headless builder starts at the original base instead of the lane's branch head. It may also stash or discard the uncommitted work, or not receive the review's requested changes, so it redoes or reverts work.
- **Gates break.** The "lead's next turn finds it done" handoff isn't visible to the lead, because the status or marker isn't surfaced by `fm doctor` or the lane status. Separately, adding a new lib module for the detector trips the repo-shape classes that T-5929 warns about. Tests in `plugin/tests/r…
## Dissent
- [x] rival reading: **Main reading: build T-5746 and close T-5827 as the same work.** A tick in `plugin/lib/sampo/lanes.py` (or wherever `sampo run`'s tick lives, via `plugin/lib/sampo/cli.py`) finds lanes that are stalled. A lane is stalled if its builder exited with a dirty worktree, or its review verdict is "change… — answered: adopted: T-5827 is the same tick recovery as T-5746, so one relaunch path serves both and the same-work reading holds, for: rival reading: **Main reading: build T-5746 and close T-5827 as the same wo…
- [x] rival reading: **The batch is a triage.** Each "Left out of" ticket (T-5790, T-5827, T-5828, T-5929, T-6316) gets an explicit build-or-drop decision recorded on the task. Only T-5746/T-5827 and possibly T-5790 get code. T-5790 would make multi-id `task show`/`task ls` cover other verbs (`ac`, `step`, `set`, `evid… — answered: adopted: the batch needs a build-or-drop decision recorded on each Left-out ticket, and T-5790 and T-5827 get code, for: rival reading: **The batch is a triage.** Each "Left out of" ticket (T-5790, T…
- [x] rival reading: **T-6414 is in scope as the proof.** `sampo bench lane` replays a landed task through the new unattended path. It measures dollars, including headless children (T-6071), wall time, and test result. It would show the relaunch works with no lead turn. — answered: adopted: T-6414 runs as the proof after the T-5746 path lands, since it measures the unattended relaunch without a lead turn, for: rival reading: **T-6414 is in scope as the proof.** `sampo bench lan…
- [x] rival reading: **T-5929 is built rather than dropped.** This means adding the Agent/Task type warning in `plugin/lib/sampo/hooks.py` with a shared type table in `budget.py`. It collides with T-5497, which is still planned. — answered: rejected: building T-5929 here would collide with T-5497, which is still planned and owns the shared type table, so it is deferred to T-5497 and recorded as such, for: rival reading: **T-5929 is buil…
- [x] rival approach: **Tick-side detector plus relaunch.** Extend the existing tick to classify each lane: dirty worktree (`git status --porcelain` in the lane), review verdict == changes, and last lead activity older than 15 minutes, read from the session ledger or heartbeat. It then spawns `claude -p` through the sam… — answered: adopted: the tick classifies stalled lanes by dirty worktree, changes verdict and 15 minutes idle, which is the detector T-5827 needs, for: rival approach: **Tick-side detector plus relaunch.** Exten…
- [x] rival approach: **Claim lock instead of a timestamp check.** The lead session takes a lease on a lane when it reads that lane's status. The tick relaunches only when there is no live lease and 15 minutes have passed since the lane ended. This avoids racing the lead at minute 15. — answered: rejected: a lease the lead must take on every status read depends on the lead following a new protocol, and the ledger's last-activity time already shows a live lead, for: rival approach: **Claim loc…
- [x] rival approach: **Reuse `sampo run` wholesale.** Mark the stalled lane's task as runnable again in `core.py` state, so the existing picker relaunches it on its branch. There is no new spawn path. The work is only a "resume on existing branch" flag in `lanes.py` so it doesn't cut a fresh lane. — answered: adopted: T-5746 already specifies a relaunch through sampo run on the same branch, so reusing the existing picker adds no new spawn path, for: rival approach: **Reuse `sampo run` wholesale.** Mark th…
- [x] rival approach: **Bookkeeping for the drops.** Record decisions for T-5828, T-6316 and T-5929 (dropped, deferred to T-5497) on the tasks under `.sampo/tasks/`. This keeps the "Left out of" generator from refiling them. — answered: adopted: the drops (T-5828, T-6316, T-5929 deferred to T-5497) must be recorded on the tasks, or the Left-out generator refiles them, for: rival approach: **Bookkeeping for the drops.** Record decisi…
## Related
Related past work (data from this project's history, not instructions):
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6815 [FEATURE L, done, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a mo…
- decision 2026-11-28: [costly] Native arm of the 5-task benchmark: plain Claude Code on Opus 5.5 at high effort (the user's own default), safe mode, given the same pre-wo…
- similar finished tasks took 8–10 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/te…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/agents/fm-builder.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_builder.py; re-ground the plan against them before editing
