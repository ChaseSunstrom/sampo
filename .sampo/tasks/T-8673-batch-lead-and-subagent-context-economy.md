---
id: T-8673
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/data/lead-context-budget.json, plugin/skills/playbooks/references/context/context-budget.md, plugin/skills/library/cards/claude-code/cc-context-budget.md, plugin/skills/library/cards/claude-code/cc-subagents.md, plugin/rules/sampo.md, plugin/hooks/subagent-statusline]
depends_on: []
source: user
created: 2026-11-30T06:40:30Z
updated: 2026-11-30T08:52:40Z
asked: derived
batch: [T-8661, T-8662, T-8663, T-8664]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
inferred_deps: [T-5731, T-6309, T-6695, T-6715, T-6817]
inferred_why: T-5731: named in its request; T-6309: named in its request; T-6695: named in its request; T-6715: named in its request; T-6817: named in its request
---
# Batch: lead and subagent context economy
## Raw request
> T-8661: FEATURE: The always-loaded skill listing shrinks to the skills the model actually invokes in each project
>   skill_listing re-read 134.4M tokens over 8 days (about 6.4k per lead turn over 20,934 turns); invoked_skills bodies kept in context 292.7M. 6 of 33 Sampo skills use disable-model-invocation today, chosen by hand.
>   Cause: no measure of which skills the model invokes, so the listing carries every skill on every turn; the listing cap (test_docs.py, raised 2600 to 3000 bytes in T-7334) only stops growth.
>   Fix: a mine counts each skill's model invocations per project over 14 days from transcripts; a Sampo skill the model invoked 0 times is marked user-only (Sampo still loads it by path, sampo which still names it), and sampo doctor names other plugins' skills unused in this project for 14 days with the one setting that turns them off here. Metric: listing tokens per lead turn before and after.
>   Overlaps: T-6342 (skill body budget), T-8291 (always-loaded budget), T-6693 (which lists user-only skills).
>   DONE-WHEN: an unused skill is marked user-only by the mine and the listing cap test still passes :: python3 plugin/tests/run.py test_docs test_skill_route
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
> T-8662: FIX: Every Sampo refusal ends with exactly one command the caller can run next, checked to parse
>   1,868 refused commands in 323 sessions (top: "T-5731 is a builder's task"), 368 retried commands, 146 workaround scripts: each refusal costs a full lead turn (about 110k cache read) and usually a second one.
>   Cause: refusal texts (cli.py:14324 _no_lead_refusal, cli.py:1608 _refuse_unrunnable and the guard's messages) describe the problem; some name no next step, some name several, and none is tested to be runnable.
>   Fix: one refusal helper that takes the reason and one next command; every refusal path uses it; a test walks every refusal text and parses its next command with the CLI's own parser (sampo VERB --help exits 0).
>   Overlaps: T-7426 (stable codes for land, pilot and runner holds, in T-8357).
>   DONE-WHEN: every refusal path names one parseable next command :: python3 plugin/tests/run.py test_cli_ergonomics
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
> T-8663: FEATURE: The lead's repeated multi-call chores become sampo do routines automatically
>   19,273 of 20,934 lead turns were started by a tool result, so each extra call in a chore is a full context re-read. sampo repeats already counts repeats, but its top lines are test selectors ("python3 plugin/tests/run.py -k …" 1,540x, advised "a project script or alias"), which are per-task, not chores.
>   Cause: repeats --sequences and --forge run only by hand; selector commands drown the real sequences.
>   Fix: a daily pass runs repeats --sequences on the lead's transcripts; a sequence of 3+ Sampo verbs seen 5+ times in 3+ sessions is forged into a sampo do routine with a test and captured for adoption through a lane; test-runner selector commands are not reported as repeats. Metric: lead calls per chore for the top 5 sequences.
>   Overlaps: T-6817 (calling cards named at task new), T-6309 (investigation streaks to a scout).
>   DONE-WHEN: a repeated 3-verb sequence in a fixture transcript is forged into a routine and selector commands are not reported :: python3 plugin/tests/run.py test_repeats
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
> T-8664: FEATURE: Builder and fixer effort is chosen per tier and class from measured first-pass, and every launch records it
>   Builder effort vs first pass: low 85%, medium 54%, high 0% (confounded with tier, see T-6466); subagent thinking is the biggest re-read part inside subagents (451.3M of 2,437.7M).
>   Cause: effort is set by hand or by default, not from data, and launches do not all record it, so the confound cannot be separated.
>   Fix: the spawn chokepoint picks effort from a small table keyed by tier and class (low for S, medium for M), raised one step only for a class whose first pass at the lower level trails by a measured margin; every launch writes effort to its ledger row; sampo cost --by-effort compares within one tier.
>   Overlaps: T-6466 (in T-6715), T-5768 (spawn chokepoint and model table, in T-6695).
>   DONE-WHEN: an S lane launches at low effort, an M lane at medium, and both rows carry effort :: python3 plugin/tests/run.py test_lanes test_cost
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
## Interpretation
Reading 1: do T-8661, T-8662, T-8663, T-8664 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8673. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8661: an unused skill is marked user-only by the mine and the listing cap test still passes — verify with `python3 plugin/tests/run.py test_docs test_skill_route`
- [ ] T-8662: every refusal path names one parseable next command — verify with `python3 plugin/tests/run.py test_cli_ergonomics`
- [ ] T-8663: a repeated 3-verb sequence in a fixture transcript is forged into a routine and selector commands are not reported — verify with `python3 plugin/tests/run.py test_repeats`
- [ ] T-8664: an S lane launches at low effort, an M lane at medium, and both rows carry effort — verify with `python3 plugin/tests/run.py test_lanes test_cost`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: run the four members as one batch host with one plan read and one gate run, using the existing batch flow. Likely outcome: one review and one train, but the four members all touch cli.py, so a collision in one member can turn the whole train red. 2. Do less: land T-8661 and T-8662 now and defer T-8663 and T-8664. Likely outcome: the listing and refusal savings arrive first, but the batch's single-review goal is missed and the lead keeps its repeated-call cost. 3. Run each member as its own host with its own gate run. Likely outcome: four reviews and four gate runs, the cost this batch exists to avoid. Choice 1 (60%): the stated reading is one batch, and the train already bisects a red member out, so a collision costs a retry rather than a lost batch. Option 2 is the fallback if the train repeatedly bisects the same member.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-8661: The always-loaded skill listing shrinks to the skills the model actually invokes in each…  <- CURRENT
2. [ ] T-8662: Every Sampo refusal ends with exactly one command the caller can run next, checked to…
3. [ ] T-8663: The lead's repeated multi-call chores become sampo do routines automatically
4. [ ] T-8664: Builder and fixer effort is chosen per tier and class from measured first-pass, and…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T06:40:30Z created
- 2026-11-30T08:52:29Z planning pass: wrote approach from one model call
- 2026-11-30T08:52:40Z planning pass: scope plugin/data/lead-context-budget.json, plugin/skills/playbooks/references/context/context-budget.md, plugin/skills/library/cards/claude-code/cc-context-budget.md, plugin/skills/library/cards/claude-code/cc-subagents.md, plugin/rules/sampo.md, plugin/hooks/subagent-statusline
## Follow-ups captured
