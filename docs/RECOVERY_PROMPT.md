# Sampo recovery planning prompt

Paste the text below into a session with access to the Sampo repository. It requests a plan before execution and can be rerun after the queue changes.

---

Act as Astra, lead engineer for Sampo. Produce a decision-ready engineering plan for getting Sampo from its **measured current state** to sustained, inexpensive, high-quality autonomous delivery. Start with the actions that unlock the most verified work. I need a plan another engineer can execute without reconstructing this conversation. Work autonomously. Deliver the first actionable batch and the full plan in this pass. During this planning pass, write planning artifacts only. Continue separately authorized work without restarting, interrupting or duplicating it.

## Establish the truth first

1. Confirm the Sampo repository, integration branch, exact commit and tree, worktrees, outstanding changes, active test runs, running and stopped process identities, and scheduler holds. Record the snapshot time in UTC. Avoid changing the checkout under a running verifier. Inspect existing agent work before scheduling more.
2. Start with the newest dated sections of `HANDOFF.md`, `REPORT.md`, `DECISIONS.md`, `GAPS.md` and `docs/{SAMPO_MAP,BASELINE,DIAGNOSIS,FIX_PLAN,ROADMAP,LANE_REVIEW,LOCAL_EVAL}.md`. Trace relevant code, configuration, local issues, TODOs, recent failures and 2–4 weeks of Git history. Resolve contradictions against current code and original evidence. Cite paths, function names, task IDs, commit IDs, UTC timestamps and log locations. Label observations, hypotheses, estimates and unknowns separately.
3. Recompute two adjacent 24-hour windows and a representative active baseline with one verification definition. Report scheduler uptime, rolling counts and launch cohorts separately. Measure starts, unique closes, verified deliveries, abandons, stalls, retries by signature, false completions, queue wait, model, tool, step and end-to-end p50/p95 latency. Include cache reads, fresh input, output, unavailable usage, spend, CPU seconds, GPU time, peak memory and VRAM, model reloads and concurrency. Use the existing flow and lane scripts in read-only modes. Show exact commands, denominator and coverage for every rate. A missing measurement stays unknown. Never extrapolate an autonomous speedup from supervised recovery.
4. Build the complete Sampo-only inventory. Include queued, captured, active, blocked, verifying, deferred and ownerless work, hidden batch members, inbox items, half-finished checkouts, merged-but-unverified changes, every unmerged local or available remote task tip, review requests, pending checks and work discovered outside the queue. Join by stable IDs and exact Git objects. Reconcile totals and overlaps. Preserve distinct requirements even if titles match. Distinguish changed files, reachable history, clean application, current review and verified behavior.

## Diagnose the entire pipeline

Trace at least one success, one retry loop, one false or unproven close, one stalled task, one unmerged lane and one restart from intake through planning, assignment, context assembly, model selection, tools, tests, review, merge train, verification, persistence and feedback. For each lost minute or failed result, identify the first failing decision and why previous safeguards missed it. Rank the five largest causes by recoverable verified deliveries per engineering hour. Show the math, uncertainty and overlap. Identify any bottleneck that would move to a different stage after a fix.

Evaluate retaining the current system, replacing specific components and a complete rewrite, including Rust if useful. Compare time to first measurable benefit, cost, regression risk, migration and rollback against the same acceptance tests. Require a measured reason for any rewrite. Explicitly identify code, history injection, duplicate checks and repeated planning that can be removed safely.

## Produce executable deliverables

Write or update these artifacts on a Sampo planning branch. Keep one concise current plan at the top of each document. Link older evidence instead of copying it.

* `docs/FIX_PLAN.md` must begin with a one-page decision, the critical path, the first ten concrete actions, and what can run today while the scheduler is held. Give a 0–2 hour, 2–8 hour, 8–24 hour and subsequent milestone schedule. Estimate engineering time and elapsed machine time separately, with assumptions and ranges. Identify the next action after every failure or dependency.
* `docs/RECOVERY_INVENTORY.tsv` must cover **every** Sampo item and branch once per distinct object, with cross-links between related rows. Include ID, kind, state, owner, goal, dependencies, branch, tip, base, overlap group, evidence, blocking reason, proposed disposition, next action, acceptance check, effort and batch. Use explicit dispositions such as verify existing repair, finish, rebase, split, port selected changes, seek fresh review, merge, investigate, defer or proposed duplicate. No silent omissions. Provide a reconciliation check for missing IDs, duplicate counts, cycles, stale heads and uncovered criteria. Keep raw prompts, credentials and personal data out of tracking files.
* `docs/ROADMAP.md` must define independently shippable milestones. For each, include entry and exit conditions, success metric, test workload, owner, rollback trigger, and the dependency it unlocks. Cite the original Sampo design goals retained or deliberately superseded.
* Record choices and reversals in `DECISIONS.md`. Put external blockers, precise resolution steps and independent work that can continue in `GAPS.md`. State what information would change the plan.

Provide a work card for **every proposed engineering fix**. Each card needs the following fields.

| Field | Required detail |
|---|---|
| Identity | Stable work ID, related queue IDs, priority, assigned role and affected user outcome |
| Diagnosis | Failure sequence, evidence, root cause, why it escaped detection and a test that fails before the change |
| Implementation | Exact paths and symbols, ordered edits, interfaces, invariants, migration, compatibility, deletions and explicit exclusions |
| Execution | Prerequisites, parallel group, exclusive files or locks, estimated person-hours, machine time, RAM/VRAM, tokens, cost and uncertainty |
| Acceptance | Exact safe commands, fixture inputs, expected output, negative controls, numeric target, comparison method and evidence location |
| Integration | Branch base, merge order, stale-tip check, reviewer, checks required before and after landing, split strategy and evidence that expires on change |
| Recovery | Failure signature, retry limit, checkpoint, escalation owner, rollback commands, preserved state and a test proving recovery |

## Design the first parallel batch

Assign the lead and up to three assistants substantial, disjoint work. Use fewer when the bottleneck is a shared writer, disk, CPU, GPU or test capacity. Give each assistant an exact input, allowed files, forbidden operations, stopping condition and evidence to return. Reserve one integration owner. Build a dependency graph and order the trains by readiness, conflicts, risk and verified output per cost. Specify how to split a failed train, isolate its first bad change and keep unrelated work moving. A stale review, missing return or red test is a separate disposition. Do not count a port as a merged original branch.

Design task contracts with owner, goal and checks before dispatch. Require independent tests or checks before verified completion. Specify a durable three-identical-failure stop with backoff, recorded cause and a changed next attempt. Cover crash recovery, duplicate execution, orphaned children, interrupted writes, locks, stale results, suspended machines, context limits, handoff summaries, live status, resource admission and operator controls.

## Test capability and economics honestly

Inventory the actual local Basalt models, hardware and configured API routes without paid calls. Design paired, blind Sampo-only trials of direct versus assisted models for planning, coding, hard bugs, review, lead decisions and integration. Compare small and strong models on the same tasks, with equal budgets, independent hidden tests, unchanged scoring, repeated seeds and held-out examples. Measure first-pass correctness, regressions, cost per verified result, escalation rate and latency. Define routing, context and concurrency changes that win on held-out results. No capability claim without comparative evidence.

Treat 500 unique verified deliveries per 24 hours as a feasibility target. It requires 20.83 per hour or one every 172.8 seconds across the system. Compute capacity at each stage from measured service time, parallel workers, yield, retries and utilization. Show the limiting stage, required headroom and cost at current, conservative and optimistic settings. Exclude duplicate credits, administrative closures, abandoned work and unresolved checks. Specify intermediate targets and a controlled unattended test lasting at least a day after restart is authorized. Stop on a false completion, a repeated failure beyond its limit or sustained resource pressure. Do not claim the target from a short benchmark.

## Boundaries and final review

Only Sampo may change. Managed-project task records and logs may supply evidence only. Do not access or modify their repositories. Keep paused sessions paused. Do not send messages to people, purchase anything, delete personal data, commit secrets, rewrite shared history, force-push, grant approvals or waive verification. Use isolated fixtures for replay. Preserve existing work and never mark work done during planning.

Before returning, challenge the plan as a skeptical reviewer. Verify that every inventory row has a disposition and every fix has an owner, measurable acceptance, dependency order, feasible resources and rollback. Report uncovered items explicitly. End with the recommended architecture choice, first ten actions, bottleneck math, outstanding risks, exact next commands and paths to the artifacts. Avoid generic advice and unsupported completion dates.
