---
id: T-8466
type: FEATURE
tier: L
status: planned
priority: normal
scope: [plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/tests/test_big_plan.py, plugin/tests/test_big_turn.py, plugin/tests/test_big_close.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-29T23:35:12Z
updated: 2026-12-03T15:03:21Z
asked: derived
planned_by: run-plan
rival_at: 2026-11-30T08:44:14Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane_branch: foreman/T-8466
base: 901118c7c6cbcf7a0a8599977cdd163c11365a86
base_tree: fc04f2e7c330195c50255ad299f3a6047e07db49
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-30T12:11:01Z
plan0_scope: [plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/tests/test_big_plan.py, plugin/tests/test_big_turn.py, plugin/tests/test_big_close.py]
builder_model: haiku
paused_tree: 93bff448a4935b62aff5a6adde4816733cba68a1
run_kept: ~/.claude/foreman.lanes/T-8466
parked_tip: 901118c7c6cbcf7a0a8599977cdd163c11365a86
parked_for: T-9552
---
# FEATURE: big requests run without the lead: the runner's free slot writes an unplanned XL/HUGE/GIANT task's plan (Design, Breakdown, Integration) in one planning call, sampo big check gates it, big expand runs on a pass, and the children reach lanes; today a 'make me this app' or 'rewrite this codebase' task waits for a lead turn (serve._unplannable: 'split it into S, M or L children')
## Raw request
> FEATURE: big requests run without the lead: the runner's free slot writes an unplanned XL/HUGE/GIANT task's plan (Design, Breakdown, Integration) in one planning call, sampo big check gates it, big expand runs on a pass, and the children reach lanes; today a 'make me this app' or 'rewrite this codebase' task waits for a lead turn (serve._unplannable: 'split it into S, M or L children')
## Interpretation
Reading 1: the runner's free slot plans an unplanned XL, HUGE or GIANT task in one planning call, big check gates the plan, big expand runs on a pass, and the children reach lanes headless. Reading 2: only the captured-task plan path changes, and XL tasks still wait for a lead turn. Ruled out: the brief names the unplanned XL head as the failure to fix, so Reading 1 holds.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A runner tick with a free slot and one unexpanded XL task (no Breakdown) makes one planning call, writes a plan big check accepts, expands it, and the next tick starts a child lane; a plan big check refuses is retried once with the refusal, then the task is reported, never expanded — verify with `python3 plugin/tests/run.py test_serve test_big`
## Non-goals
## Approach (options → choice → why)
1. use what exists: call the existing plan_heads path, the big.py plan format and big.check, adding only the free-slot branch in serve.py. fails if: plan_heads cannot take a big task head and returns 'big tier'. 2. new planner module for big tasks. fails if: it duplicates big.py's Breakdown format and drifts from big.check. 3. do less: write the Breakdown for GIANT tasks only and leave XL and HUGE to the lead. likely outcome: XL tasks still wait and the feature misses its stated first case. Choice 1 (65%): the feature is a free-slot branch over existing parts, and a new module adds drift risk.
## Risks and rollback
If the planning call writes a plan that big check accepts but that is wrong, the child lanes build the wrong thing and a run is spent. The retry is capped at one, so a refused plan is reported and never expanded. To undo: revert the free-slot branch in serve.py, delete the child tasks and Breakdown that a run created with sampo task set or by hand, and revert the CHANGELOG entry.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6896.
## Execution prompt
## Steps
1. [ ] Failing test in plugin/tests/test_serve.py: a queue whose head is an unplanned XL task and a fake planner reply; today the run reports 'big tier' and starts nothing
2. [x] In plugin/lib/sampo/serve.py, a free slot with no S/M/L head takes the first unplanned big task: one plan_heads-style call (route L's model; GIANT: XL milestones first) writes the Breakdown via big.py's plan format, big.check, then big.task_expand; refusals feed one retry
3. [ ] Same path for a captured task with no plan: one planning call writes Interpretation/Approach/criteria through sampo task plan's rules, so captured requests reach lanes headless; tests for both; CHANGELOG  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-30T12:17:42Z step 2/3: In plugin/lib/sampo/serve.py, a free slot with no S/M/L head takes the first unplanned big task: one plan_heads-style call (route L's model; GIANT: XL milestones first) writes the Breakdown via big.py's plan format, big.check, then big.task_expand; refusals feed one retry
- git: foreman/T-8466; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py
## Docs impact
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_serve.BigFreeSlot` → exit 0 · Ran 0 tests in 6.1s (0 jobs, 16 at a time; slowest: ; cpu 5.7 s); 3 more green in the cache / OK [ran] [tree 93bff448a493] [world c30dcdb9a4] (2026-11-30T12:25:05Z)
## Log
- 2026-11-29T23:35:12Z created
- 2026-11-30T08:42:23Z planning pass: wrote interpretation, approach, risks from one model call
- 2026-11-30T10:38:23Z planning pass: wrote dissent from one model call
- 2026-11-30T10:38:36Z planning pass: scope plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/tests/test_big_plan.py, plugin/tests/test_big_turn.py, plugin/tests/test_big_close.py
- 2026-11-30T12:10:59Z lane: ~/.claude/foreman.lanes/T-8466 on foreman/T-8466
- 2026-11-30T12:11:01Z focused
- 2026-11-30T12:11:01Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-30T12:11:14Z focused
- 2026-11-30T12:13:26Z set scope=['plugin/lib/sampo/big.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_big_plan.py', 'plugin/tests/test_big_turn.py', 'plugin/tests/test_big_close.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-11-30T12:13:28Z scope widened: serve.py (free-slot planning branch, plan_big) and test_serve.py (BigFreeSlot) are where the runner's free slot lives; the plan named them in step 2
- 2026-11-30T12:15:05Z hypothesis: plan_big (one call, big check gate, one retry, expand) covers an unplanned XL/HUGE/GIANT head, captured or planned; BigFreeSlot (3 tests) green; the runner branch and the suites are next to confirm
- 2026-11-30T12:25:17Z blocked: step 3 unverified (captured non-big task with no plan); criterion verify red on trunk from PlanGate (T-8819), pre-existing at 901118c7c6
- 2026-12-03T15:03:19Z lane removed: ~/.claude/foreman.lanes/T-8466 (branch foreman/T-8466 kept: not merged); ended 1 leftover process: claude
- 2026-12-03T15:03:21Z unblocked
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Most likely: `serve._unplannable` no longer returns the lead-turn message for XL/HUGE/GIANT tasks; the runner’s free slot makes one planning call that produces `Design`, `Breakdown`, and `Integration` and stores it as the task plan.
- It means the lead is bypassed at the planning step: the free slot in the runner path (likely `plugin/lib/sampo/lanes.py` or `core.py`) owns the unplanned big task and writes the plan before any child work.
- It means `sampo big check` is a gate on the newly written plan: only on pass does `big expand` run and only then are children handed to lanes.
- Less likely: the feature is a status/UI change in `foreman-ui` or `serve._unplannable` that reports big tasks as “running without the lead,” while the existing lead split into S/M/L children still performs the work.
Approaches:
- Minimal `serve` patch: in `serve._unplannable`, detect unplanned XL/HUGE/GIANT tasks, call a new `_plan_big` that sends one prompt/JSON schema for `Design`, `Breakdown`, and `Integration`, then invoke `sampo big check` and `big expand` on pass.
- State-machine patch: add `BIG_PLAN` and `BIG_EXPAND` phases in `plugin/lib/sampo/core.py`; `serve._unplannable` transitions the task into `BIG_PLAN`, and the runner’s free slot in `lanes.py` executes that phase instead of waiting for a lead.
- Dedicated gate/expand module: implement `plan_big`, `sampo big check` (`big_check`), and `big_expand` in `plugin/lib/sampo/fmguard.py` or `cli.py`; `serve` calls `plan_big` and `big_check`, while `lanes.py` calls `big_expand` to create and enqueue children.
- Reuse the existing split prompt: for unplanned XL/HUGE/GIANT tasks, silently run the current “split it into S, M or L children” prompt, treat its output as `Breakdown`, synthesize `Design` and `Integration`, then gate and expand without surfacing a lead turn.
Failure modes:
- `_plan_big` returns malformed JSON or omits `Design`, `Breakdown`, or `Integration`; if `serve._unplannable` still marks the task planned or loops the free slot, the XL/HUGE/GIANT task never falls back to the lead.
- `big expand` runs before `sampo big check` passes, or `big check` validates only the parent plan, so bad children are created and `lanes.py` dispatch stalls or rejects them.
- `big expand` creates children but does not assign them to available lanes, so children never reach lanes and the parent remains “running without the lead” with no dispatchable work.
- Changing `serve._unplannable` away from the “split it into S, M or L children” message breaks expectations in `plugin/tests/test_accept_check.py`, `plugin/lib/sampo/hooks.py`, `fm replay`, or `foreman-ui` that still model the old lead-turn path.
## Dissent
- [x] rival reading: It means `sampo big check` is a gate on the newly written plan: only on pass does `big expand` run and only then are children handed to lanes. — answered: adopted: this is the reading the plan takes: big check gates the written plan, and big expand runs and hands children to lanes only on a pass, for: rival reading: the runner's free slot plans an unpl…
- [x] rival reading: Less likely: the feature is a status/UI change in `foreman-ui` or `serve._unplannable` that reports big tasks as “running without the lead,” while the existing lead split into S/M/L children still performs the work. — answered: rejected: the brief names the unplanned XL head as the failure to fix, and a status or UI change leaves the lead split still required, for: rival reading: a status or UI change in foreman-ui or serve…
- [x] rival approach: Minimal `serve` patch: in `serve._unplannable`, detect unplanned XL/HUGE/GIANT tasks, call a new `_plan_big` that sends one prompt/JSON schema for `Design`, `Breakdown`, and `Integration`, then invoke `sampo big check` and `big expand` on pass. — answered: adopted: this is approach 1 in shape: one planning call in serve.py, with the schema taken from the big.py Breakdown format rather than a new one, then big check and big expand on a pass, for: rival …
- [x] rival approach: State-machine patch: add `BIG_PLAN` and `BIG_EXPAND` phases in `plugin/lib/sampo/core.py`; `serve._unplannable` transitions the task into `BIG_PLAN`, and the runner’s free slot in `lanes.py` executes that phase instead of waiting for a lead. — answered: rejected: new BIG_PLAN and BIG_EXPAND phases in core.py and lanes.py add a second state machine, which drifts from big.py and is not needed for a free-slot branch, for: rival approach: a state-machin…
- [x] rival approach: Reuse the existing split prompt: for unplanned XL/HUGE/GIANT tasks, silently run the current “split it into S, M or L children” prompt, treat its output as `Breakdown`, synthesize `Design` and `Integration`, then gate and expand without surfacing a lead turn. — answered: rejected: silently synthesizing Design and Integration from a split prompt would let big check pass on a plan the planner never wrote, for: rival approach: reuse the existing split prompt and treat i…
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-4221 [FEATURE M, done, 4 steps] big tiers part B (T-4219): the full-plan gate for big tasks and sampo big plan / check / expand — lesson: A gate that checks a plan's s…
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- decision 2026-11-27: T-7054: a pool pass plans its free slots' heads in one batched call (cap 8), not one call per head
- similar finished tasks took 4–7 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/tests/test_big_plan.py, plugin/tests/test_big_turn.py; re-ground the plan against them before editing
