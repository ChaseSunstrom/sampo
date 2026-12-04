---
id: T-5768
type: PERFORMANCE
tier: L
status: blocked
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T08:17:47Z
updated: 2026-12-03T12:48:46Z
inferred_deps: [T-5593, T-5719]
inferred_why: T-5593: named in its request; T-5719: named in its request
batched_in: T-6695
---
# One spawn chokepoint for the Agent tool. A PreToolUse rule fills a missing model from…
## Raw request
> PERF!: One spawn chokepoint for the Agent tool. A PreToolUse rule fills a missing model from the subagent_type (fm-scout and Explore get haiku; fm-builder, fm-reviewer and fm-recon get sonnet; fm-resolver and fm-fixer get sonnet). An explicit model the user or a brief named stands. It refuses a general-purpose subagent asked for a lookup that a typed agent covers, naming the typed agent. Tokens per subagent type are logged so `sampo cost` shows them. Uses the hook rewrite path T-5593 added (updatedInput).
> CONTEXT: the user 2026-11-22 02:15: "I want everything to be super super cheap, fast, efficient, smarter, etc. you can do brainstorms for all of these, and then implement as much as possible within the next 10 hours, without getting stuck in analysis paralysis and micro optimizations instead of genuine useful things and the rest of the queue and cards and skills and moons". At 02:20: "I genuinely want to be shocked and surprised when I wake up with how much better everything is". Brainstorm research/brainstorm-20261122-005149 (T-5719, 259 ideas). The strongest clusters are: take the lead out of the chore loop; risk-scaled ceremony; one spawn chokepoint; a compact lead context; local models first; a no-lead drill. Measured: the lead's turns cap throughput near 125 lanes a day, and each lane costs ~256 core-minutes.
## Interpretation
Reading 1: every Agent tool call passes one PreToolUse chokepoint. It fills a missing model from the subagent_type, refuses an untyped general-purpose spawn for work a typed agent covers, and logs tokens by type. Reading 2: only log tokens by type, and change nothing at spawn. Chosen: Reading 1. Most of the spend comes from defaults nobody chose, and logging alone leaves them.
## Assumptions (confidence)
## Acceptance criteria
- [ ] An Agent call with no model gets the table's model for its type, an explicit model stands, and SAMPO_SPAWN_TABLE=off leaves the call alone — verify with `python3 plugin/tests/run.py test_hooks -k spawn_model`
- [ ] A general-purpose lookup spawn is refused naming the typed agent, and tokens by type show in sampo cost --agents — verify with `python3 plugin/tests/run.py test_hooks -k spawn_lookup`
## Non-goals
## Approach (options → choice → why)
1) use what exists: agent frontmatter `model:` lines in plugin/agents/*.md. Outcome: no code for Sampo's own agents. Fails because a built-in type (general-purpose, Explore, Plan) or a call that passes the session model overrides it, and nothing logs. 2) do less: a PostToolUse note after an untyped spawn. Outcome: cheap. Fails because the spend has already happened. 3) a PreToolUse rule in hooks.py for the Agent tool, through the updatedInput rewrite path (hooks.py:3589, T-5593). A missing model is filled from a table in one place: fm-scout, Explore and claude-code-guide get haiku; fm-builder, fm-reviewer, fm-recon, fm-resolver, fm-fixer and fm-reproducer get sonnet; Plan gets sonnet. An explicit model stands. A general-purpose spawn whose prompt is a lookup (where is, which files, find) is refused with the typed agent named. Each spawn's type and model go to the ledger, and the SubagentStop tokens join them, so `sampo cost --agents` shows tokens by type. Outcome: defaults become cheap without anyone choosing. Fails if updatedInput can't set model on the Agent tool, which is checked in the first test against the hook contract; the fallback is a deny naming the model. Choice 3 (80%): one table, one rewrite path, measured. Risks and rollback: SAMPO_SPAWN_TABLE=off disables the fill and the refusal. Workflow stages keep T-5680's own caps.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write red tests for the fill, the explicit model, the off switch and the lookup refusal  <- CURRENT
2. [ ] Add the spawn table and the PreToolUse rule through the rewrite path
3. [ ] Log type and model per spawn and add sampo cost --agents, with docs/map, MASTER.md and numbers
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T08:17:47Z created
- 2026-11-22T08:19:34Z steer (the user 2026-11-22 02:30): "everything shouldn't be specific to Claude code but all of sampo". The spawn table lives in one Sampo module that every spawn path reads: the Claude Code Agent hook, sampo code's own subagent launcher, the headless claude -p and sampo run argv builders (pilot, auditrun, night) and Workflow stages. Tokens by type are logged from each.
- 2026-11-22T08:20:05Z self-critique: a bug in the rewrite must never block spawns: on any error the hook leaves the call unchanged (fail open for the fill; the lookup refusal only when the rule ran cleanly); tested.
- 2026-11-22T08:20:06Z set approved=True
- 2026-11-22T11:58:50Z split into T-5835, T-5837, T-5838 (M children); closes when they land
- 2026-11-22T22:26:50Z brainstorm: catalogue brainstorm-catalogue-20261122 cluster C3 (value 4, partial). Existing caps are per command and per day (budget.py T-0227, core.py:6456 cost_cap); missing a per-lane contract of allowed models plus a rework-token allowance the launcher defers or refuses on, and a burn-rate anomaly guardian. Put the allowance beside the chokepoint rather than a second place.
- 2026-11-26T01:50:30Z batched into T-6695
- 2026-12-03T12:48:46Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
