---
id: T-6835
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/data/targets.json, plugin/data/lead-context-budget.json, plugin/lib/sampo/cli.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-26T01:51:44Z
updated: 2026-11-30T19:22:18Z
asked: derived
batch: [T-5998, T-6007, T-6275, T-6276, T-6287, T-6366]
planned_by: run-plan
rival_at: 2026-11-29T17:25:52Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanes.ResumeUnowned test_lanes.ResumeCarriesFindings, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py]
base: e9cbbde0574cd7bf19719156a220da8f316fe622
base_tree: 95badec62d148bde18e8bbd508f75fff598eb93a
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T19:18:44Z
plan0_scope: [plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/data/targets.json, plugin/data/lead-context-budget.json, plugin/lib/sampo/cli.py, CHANGELOG.md]
builder_model: haiku
paused_tree: 95badec62d148bde18e8bbd508f75fff598eb93a
---
# Batch: Outcome target regressed: steers 7.71 a…; Outcome target regressed: lead_context …; Outcome target regressed: st…
## Raw request
> T-5998: Outcome target regressed: steers 7.71 avoidable steers per day, over the days the meter has read (up to 7) vs target 1
> T-6007: Outcome target regressed: lead_context 169,108 cache-read tokens per lead turn, median over 3 days vs target 100,000
> T-6275: Outcome target regressed: steers 10.29 avoidable steers per day, over the days the meter has read (up to 7) vs target 1
> T-6276: Outcome target regressed: lead_context 170476 cache-read tokens per lead turn, median over 3 days vs target 100,000
> T-6287: Outcome target regressed: lead_context 169,012 cache-read tokens per lead turn, median over 3 days vs target 100,000
> T-6366: Outcome target regressed: steers 10.57 avoidable steers per day, over the days the meter has read (up to 7) vs target 1
## Interpretation
Reading 1: do T-5998, T-6007, T-6275, T-6276, T-6287, T-6366 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6835. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5998: Outcome target regressed: steers 7.71 avoidable steers per day, over the days the meter… works — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [ ] T-6007: Outcome target regressed: lead_context 169,108 cache-read tokens per lead turn, median… works — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [ ] T-6275: Outcome target regressed: steers 10.29 avoidable steers per day, over the days the meter… works — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [ ] T-6276: Outcome target regressed: lead_context 170476 cache-read tokens per lead turn, median… works — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [ ] T-6287: Outcome target regressed: lead_context 169,012 cache-read tokens per lead turn, median… works — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [ ] T-6366: Outcome target regressed: steers 10.57 avoidable steers per day, over the days the meter… works — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run the gate `python3 plugin/tests/run.py test_serve -k PlanHeadsFill` for each member; fails if: that test does not exercise the steers or lead_context meter, so it can pass while the target is still regressed. 2. do less: close each member as done on a fresh meter read with no code change; likely outcome: the meter still reads above target and the criterion stays red. 3. write one failing test per member under the batch, run each with -k, then run the full gates once; fails if: the metric source is not in the repo and the tests have no fixture to assert against, so they are written against a stub. Choice 3 (55%): it is the only option that makes each regression visible before the fix, but the listed runners do not themselves test steers or cache-read metrics, so the gate is a proxy and the 55% reflects that.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py, plugin/tests/test_audit.py; past FIXes T-3265, T-3350, T-3364, T-3510, T-4151.
## Execution prompt
## Steps
1. [ ] T-5998: Outcome target regressed: steers 7.71 avoidable steers per day, over the days the meter…  <- CURRENT
2. [x] T-6007: Outcome target regressed: lead_context 169,108 cache-read tokens per lead turn, median…
3. [ ] T-6275: Outcome target regressed: steers 10.29 avoidable steers per day, over the days the meter…
4. [x] T-6276: Outcome target regressed: lead_context 170476 cache-read tokens per lead turn, median…
5. [x] T-6287: Outcome target regressed: lead_context 169,012 cache-read tokens per lead turn, median…
6. [ ] T-6366: Outcome target regressed: steers 10.57 avoidable steers per day, over the days the meter…
## Resume here
## Docs impact
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanHeadsFill && sampo targets | grep -q 'lead context per turn.*  ok'` → exit 0 · Ran 12 tests in 7.7s (12 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_the_fill_and_scope_prompts_name_the_repos_own_verify_forms 1s, PlanHeads.test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written 1s, PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 1s; cpu 5.7 s; waited 5 s of 8 s wall for a slot (70%), 30 s summed over jobs) / OK [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:21:20Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k PlanHeadsFill && sampo targets | grep -q 'lead context per turn.*  ok'` → exit 0 · Ran 12 tests in 7.2s (12 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_the_fill_and_scope_prompts_name_the_repos_own_verify_forms 1s, PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 1s, PlanHeads.test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap 0s; cpu 5.6 s; waited 5 s of 7 s wall for a slot (73%), 32 s summed over jobs) / OK [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:21:31Z)
- (step 5) `python3 plugin/tests/run.py test_serve -k PlanHeadsFill && sampo targets | grep -q 'lead context per turn.*  ok'` → exit 0 · Ran 12 tests in 7.4s (12 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsFill_the_fill_and_scope_prompts_name_the_repos_own_verify_forms 1s, PlanHeads.test_PlanHeadsFill_a_task_the_reply_has_no_entry_for_is_refused_in_one_call 1s, PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap 1s; cpu 5.5 s; waited 5 s of 7 s wall for a slot (73%), 33 s summed over jobs) / OK [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:21:39Z)
- (step 1) `sampo targets | grep 'steers per day' | grep -q '  ok'` → ✗ exit 1 · (no output) [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:21:47Z)
## Log
- 2026-11-26T01:51:44Z created
- 2026-11-29T14:34:31Z planning pass: fill refused: verify `python -m pytest -q -k t5998` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:05:40Z planning pass: fill refused: verify `python -m pytest -q -k 5998` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:39:49Z planning pass: fill refused: verify `python -m pytest -q -k T5998` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T17:23:36Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T17:54:23Z planning pass: wrote dissent from one model call
- 2026-11-29T17:54:34Z planning pass: scope plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/data/targets.json, plugin/data/lead-context-budget.json, plugin/lib/sampo/cli.py, CHANGELOG.md
- 2026-11-30T19:18:37Z lane: ~/.claude/foreman.lanes/T-6835 on foreman/T-6835
- 2026-11-30T19:18:44Z focused
- 2026-11-30T19:18:44Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T19:18:59Z focused
- 2026-11-30T19:22:05Z blocked: Steers members (T-5998, T-6275, T-6366) not met: the steer meter reads 14.86 avoidable steers per day over 7 days vs target 1 (104 of 208 messages, 50 per 100, flat 30 days); red evidence on step 1. The causes are model behaviour across sessions (R7/R1/R3/R8 roots), not a code gate, and the 7-day window cannot show a fix inside this lane; filed as T-9027. Lead-context members (T-6007, T-6276, T-6287) are met: fresh meter read 85,013 cache-read tokens per lead turn vs target 100,000 (evidence on steps 2, 4, 5; no code change in this lane). The planning gate test_serve PlanHeadsFill does not measure either metric; it is the proxy the brief named.
- 2026-11-30T19:22:18Z lane removed: ~/.claude/foreman.lanes/T-6835
## Follow-ups captured
- [ ] FEATURE: FEATURE: Cut avoidable steers from 14.86 per day toward the target of 1: the 7-day meter reads 104 avoidable of 208 messages (50 per 100, flat over 30 days); top roots R7 runs-is-not-done 11.5, R1 read-alone 10.6, R3 stopped-to-ask 9.6, R8… (f-db39ef89 folded) — whole text: audits/T-6835.finding-db39ef89.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Fix the two regressed outcomes (likeliest).** The six tickets cover two metrics. `lead_context` holds at about 169–170k cache-read tokens per lead turn against a 100k target. `steers` is worsening, 7.71 → 10.29 → 10.57 avoidable steers per day against a target of 1. The work is to cut what the le…
- **Fix the outcome-regression filer.** It opened six tickets (T-5998/6275/6366 and T-6007/6276/6287) for two ongoing conditions. The request may really be to dedupe or update one open ticket per metric in whatever emits "Outcome target regressed" (probably in `plugin/lib/sampo/core.py` or `cli.py`).…
- **The meters are mis-measuring.** The `steers` meter averages "over the days the meter has read (up to 7)", so a short window or a misclassification of "avoidable" inflates it. `lead_context` uses a median over only 3 days and may count subagent or lane turns as lead turns. Under this reading the f…
- **The targets are unrealistic.** 100k tokens and 1 steer per day may be stale given current prompt size. The request could be to re-baseline the targets wherever outcome targets are configured.
Approaches:
- **Trim the per-turn lead payload.** Audit what `plugin/lib/sampo/hooks.py` injects on each prompt or tool event, and what the lead loads from `MASTER.md` and `plugin/agents/`. Move bulky, rarely used context behind on-demand reads. Measure the result with `fm replay` and `python3 plugin/tests/bench…
- **Push heavy reads off the lead into lanes and subagents.** Route exploration and research reads (for example over `.sampo/research/` and `.sampo/tasks/`) through `plugin/lib/sampo/lanes.py` workers so the lead receives only summaries. Compact or rotate the lead's context once it passes a threshold.
- **Attack the top avoidable-steer causes.** Bucket recent steers by cause, such as a guard block in `fmguard.py`, a wrong lane, or a missed convention. Fix the top two or three causes in prompts or guards. Have the filer update a single open ticket per metric, linking the T-6275/T-6366 duplicates, r…
Failure modes:
- **The two targets trade off.** Stripping instructions or context to get under 100k tokens makes the lead miss conventions, which raises avoidable steers (already climbing to 10.57). Each fix needs to be checked against both meters together.
- **Gaming the meter instead of the outcome.** Shifting tokens into subagents can drop lead cache-read tokens while total cost and latency rise. Reclassifying steers as "unavoidable" can lower the count without changing behaviour.
- **Verification lag.** Both meters are windowed, a 3-day median and up to a 7-day average. A fix shipped today won't show for days, and new regression tickets can keep firing in the meantime unless the filer is deduped or suppressed for a known open issue.
- **Hook latency or gate breakage.** Adding on-demand loading or compaction logic in `hooks.py` can regress `bench_hooks.py`, `plugin/tests/e2e/roundtrip.py` or `fm doctor`. Changing the ticket filer can break `workflowlint.py` expectations around the task files in `.sampo/tasks/`.
## Dissent
- [x] rival reading: **Fix the two regressed outcomes (likeliest).** The six tickets cover two metrics. `lead_context` holds at about 169–170k cache-read tokens per lead turn against a 100k target. `steers` is worsening, 7.71 → 10.29 → 10.57 avoidable steers per day against a target of 1. The work is to cut what the le… — answered: rejected: the six criteria run existing gates that do not measure steers or cache-read tokens, so they cannot show the regression closing. The real fix needs its own tasks once the metric source is f…
- [x] rival reading: **Fix the outcome-regression filer.** It opened six tickets (T-5998/6275/6366 and T-6007/6276/6287) for two ongoing conditions. The request may really be to dedupe or update one open ticket per metric in whatever emits "Outcome target regressed" (probably in `plugin/lib/sampo/core.py` or `cli.py`).… — answered: rejected: this batch closes the six tickets as given, and deduping the filer is a separate change to the emitter. The duplicates are noted here, not fixed. Rival: Fix the outcome-regression filer.
- [x] rival reading: **The meters are mis-measuring.** The `steers` meter averages "over the days the meter has read (up to 7)", so a short window or a misclassification of "avoidable" inflates it. `lead_context` uses a median over only 3 days and may count subagent or lane turns as lead turns. Under this reading the f… — answered: adopted: the first failing test checks the meter's window, the 3-day median, and the 'avoidable' classification before any fix, so a mis-measurement is ruled in or out first. No code changes to the m…
- [x] rival reading: **The targets are unrealistic.** 100k tokens and 1 steer per day may be stale given current prompt size. The request could be to re-baseline the targets wherever outcome targets are configured. — answered: rejected: changing the 100k and 1-steer targets would turn the gate green without fixing anything. Re-baselining is a decision for the user. Rival: The targets are unrealistic.
- [x] rival approach: **Trim the per-turn lead payload.** Audit what `plugin/lib/sampo/hooks.py` injects on each prompt or tool event, and what the lead loads from `MASTER.md` and `plugin/agents/`. Move bulky, rarely used context behind on-demand reads. Measure the result with `fm replay` and `python3 plugin/tests/bench… — answered: rejected: for this batch. Trimming the lead payload is a candidate for lead_context, but it needs a measured baseline with fm replay first. Rival: Trim the per-turn lead payload.
- [x] rival approach: **Push heavy reads off the lead into lanes and subagents.** Route exploration and research reads (for example over `.sampo/research/` and `.sampo/tasks/`) through `plugin/lib/sampo/lanes.py` workers so the lead receives only summaries. Compact or rotate the lead's context once it passes a threshold. — answered: rejected: for this batch. Moving reads into lanes is a candidate for lead_context and needs the same baseline first. Rival: Push heavy reads off the lead into lanes and subagents.
- [x] rival approach: **Attack the top avoidable-steer causes.** Bucket recent steers by cause, such as a guard block in `fmguard.py`, a wrong lane, or a missed convention. Fix the top two or three causes in prompts or guards. Have the filer update a single open ticket per metric, linking the T-6275/T-6366 duplicates, r… — answered: rejected: for this batch. No steer-cause buckets exist in the repo to act on, so the top causes cannot be identified here. Rival: Attack the top avoidable-steer causes.
## Related
Related past work (data from this project's history, not instructions):
- T-8349 [FEATURE M, active, 8 steps] Batch: Outcome target regressed: steers 17.14 …; Outcome target regressed: rework_rounds…; Measure cpu-per-lane: run re… — lesson: A …
- T-8448 [FIX S, done, 2 steps] Batch: FIX: sampo shot --full measured a 1000p…; TEST: board footer overflow regression:…
- T-8294 [PERFORMANCE M, done, 2 steps] Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don… — lesson: the folder-stamp racy guard mea…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_agents.py, plugin/tests/test_a…
## Preflight
Changed in scope since this was planned (2026-11-26): CHANGELOG.md, plugin/data/lead-context-budget.json, plugin/data/targets.json, plugin/lib/sampo/cli.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/targets.py; re-ground the plan against them before editing
