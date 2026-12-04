---
id: T-6834
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/targets.py, plugin/data/targets.json, plugin/tests/test_outcomes.py, plugin/tests/test_targets.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:43Z
updated: 2026-11-30T17:54:41Z
asked: derived
batch: [T-5986, T-6030, T-6068, T-6274, T-6285, T-6286, T-6543, T-6550]
planned_by: run-plan
rival_at: 2026-11-29T15:41:06Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_serve -k PlanHeadsFill, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py]
base: f17d058778a8d7c24e3772b7c663ae749f04a703
base_tree: d40410c340402c9291e51fefd4ba8555dc3627dc
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T17:52:44Z
plan0_scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/targets.py, plugin/data/targets.json, plugin/tests/test_outcomes.py, plugin/tests/test_targets.py]
builder_model: haiku
paused_tree: d40410c340402c9291e51fefd4ba8555dc3627dc
---
# Batch: Outcome target regressed: push_lag 1148…; Outcome target regressed: compactions 1…; Outcome target regressed: re…
## Raw request
> T-5986: Outcome target regressed: push_lag 1148.7 h since the oldest trunk commit origin/main lacks vs target 2
> T-6030: Outcome target regressed: compactions 1.24 compaction summaries per session-day, 7 days vs target 1
> T-6068: Outcome target regressed: rework_rounds 1.67 review rounds per landed lane, 14 days vs target 1.5
> T-6274: Outcome target regressed: push_lag 1172.66 h since the oldest trunk commit origin/main lacks vs target 2
> T-6285: Outcome target regressed: push_lag 1197.24 h since the oldest trunk commit origin/main lacks vs target 2
> T-6286: Outcome target regressed: rework_rounds 1.9 review rounds per landed lane, 14 days vs target 1.5
> T-6543: Outcome target regressed: push_lag 1221.18 h since the oldest trunk commit origin/main lacks vs target 2
> T-6550: Outcome target regressed: rework_rounds 2.33 review rounds per landed lane, 14 days vs target 1.5
## Interpretation
Reading 1: do T-5986, T-6030, T-6068, T-6274, T-6285, T-6286, T-6543, T-6550 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6834. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5986: Outcome target regressed: push_lag 1148.7 h since the oldest trunk commit origin/main… works — verify with `python3 plugin/tests/run.py test_outcomes -k push_lag`
- [ ] T-6030: Outcome target regressed: compactions 1.24 compaction summaries per session-day, 7 days… works — verify with `python3 plugin/tests/run.py test_outcomes -k compactions`
- [ ] T-6068: Outcome target regressed: rework_rounds 1.67 review rounds per landed lane, 14 days vs… works — verify with `python3 plugin/tests/run.py test_outcomes -k rework_rounds`
- [ ] T-6274: Outcome target regressed: push_lag 1172.66 h since the oldest trunk commit origin/main… works — verify with `python3 plugin/tests/run.py test_outcomes -k push_lag`
- [ ] T-6285: Outcome target regressed: push_lag 1197.24 h since the oldest trunk commit origin/main… works — verify with `python3 plugin/tests/run.py test_outcomes -k push_lag`
- [ ] T-6286: Outcome target regressed: rework_rounds 1.9 review rounds per landed lane, 14 days vs… works — verify with `python3 plugin/tests/run.py test_outcomes -k rework_rounds`
- [ ] T-6543: Outcome target regressed: push_lag 1221.18 h since the oldest trunk commit origin/main… works — verify with `python3 plugin/tests/run.py test_outcomes -k push_lag`
- [ ] T-6550: Outcome target regressed: rework_rounds 2.33 review rounds per landed lane, 14 days vs… works — verify with `python3 plugin/tests/run.py test_outcomes -k rework_rounds`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: fix each regressed target at its source through the existing outcome-target test module, add one test per member, and batch them into one gate run: likely outcome: the five push_lag members may share one root cause in the trunk-push path, so one fix could close several targets. 2. Fix each target separately: one change per member, each with its own tests: fails if: the push_lag members share one cause and the separate fixes collide in the same push code, so the batch conflicts at close. 3. Do less: fix only the push_lag cluster (T-5986, T-6274, T-6285, T-6543) now and move rework_rounds (T-6068, T-6286, T-6550) and compactions (T-6030) to their own tasks: likely outcome: a smaller diff, but two more batch rounds before every target is back under target. Choice 1 (55%): the push_lag members point at one trunk-push path, so a shared fix is likely; the rework_rounds and compactions members have no shared cause yet, and one gate run for the batch is cheaper than three rounds.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_cost.py, plugin/lib/sampo/measure.py, plugin/tests/test_measure.py.
## Execution prompt
## Steps
1. [ ] T-5986: Outcome target regressed: push_lag 1148.7 h since the oldest trunk commit origin/main…  <- CURRENT
2. [ ] T-6030: Outcome target regressed: compactions 1.24 compaction summaries per session-day, 7 days…
3. [ ] T-6068: Outcome target regressed: rework_rounds 1.67 review rounds per landed lane, 14 days vs…
4. [ ] T-6274: Outcome target regressed: push_lag 1172.66 h since the oldest trunk commit origin/main…
5. [ ] T-6285: Outcome target regressed: push_lag 1197.24 h since the oldest trunk commit origin/main…
6. [ ] T-6286: Outcome target regressed: rework_rounds 1.9 review rounds per landed lane, 14 days vs…
7. [ ] T-6543: Outcome target regressed: push_lag 1221.18 h since the oldest trunk commit origin/main…
8. [ ] T-6550: Outcome target regressed: rework_rounds 2.33 review rounds per landed lane, 14 days vs…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:43Z created
- 2026-11-29T14:34:31Z planning pass: fill refused: verify `python -m pytest -q -k t5986` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:05:40Z planning pass: fill refused: verify `python -m pytest -q -k 5986` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:38:47Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T17:22:27Z planning pass: wrote dissent from one model call
- 2026-11-29T17:22:36Z planning pass: scope plugin/lib/sampo/outcomes.py, plugin/lib/sampo/targets.py, plugin/data/targets.json, plugin/tests/test_outcomes.py, plugin/tests/test_targets.py
- 2026-11-30T17:52:41Z lane: ~/.claude/foreman.lanes/T-6834 on foreman/T-6834
- 2026-11-30T17:52:44Z focused
- 2026-11-30T17:52:44Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T17:54:30Z blocked: Batch of 8 outcome regressions, 2 of 3 metrics not closable by code here. push_lag (1148.7 h live): main has 1803 commits origin/main lacks (oldest 2026-10-05; 8788 files incl. research/ and .sampo/archive/); the fix is a push, which is outward-facing, needs the user's go-ahead, and T-6834 has no publish allowance. The probe itself is correct: python3 plugin/tests/run.py test_targets -k push_lag passes 8/8. compactions (1.24 vs 1) and rework_rounds (1.67-2.33 vs 1.5) are live usage rates over 7- and 14-day windows; the plan names no concrete code change for them, so none was attempted. The planned criteria point at test_outcomes, which does not exist (these tests live in test_targets). Plan verify commands pass: test_serve -k PlanHeadsFill 12/12, GIL decision count 1, test_genesis --until grep clean.
- 2026-11-30T17:54:41Z lane removed: ~/.claude/foreman.lanes/T-6834
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Collapse the duplicate tickets and fix the one real problem.** The likeliest reading is that these 8 tickets are 3 regressions re-filed on every run. push_lag appears 4 times (T-5986/6274/6285/6543), and its value grows by about 24 h per ticket, so trunk has not reached `origin/main` for about 48…
- **The push_lag metric is wrong, not the repo.** The probe that computes "oldest trunk commit origin/main lacks" may be comparing against a stale `origin/main` ref with no fetch, the wrong remote, or a fork. It may also be counting a repo that has no remote by design. Under this reading the fix belo…
- **Bring all three metrics under target.** This means push_lag ≤ 2 h, compactions ≤ 1 per session-day (the PreCompact/summary path in `plugin/lib/sampo/hooks.py`), and rework_rounds ≤ 1.5 (review rounds per landed lane in `lanes.py`). Rework is getting worse (1.67 → 1.9 → 2.33), so it is a separate …
- **Re-baseline the targets.** If the targets no longer reflect intended practice, the task is to retune them where the outcome targets are declared, e.g. allow unpushed trunk.
Approaches:
- **Fix the filer first.** Grep for `Outcome target regressed` to find the emitter, which is likely under `plugin/lib/sampo/` near `core.py`/`cli.py`. Key it on the metric name rather than the title string with its embedded value, and update or reopen one open ticket per metric. Then close the duplic…
- **Diagnose push_lag from git state.** Run `git fetch`, then `git log origin/main..main`, and compare the result with what the probe reports. If commits really are unpushed, trace why the push step in the lane-landing flow (`lanes.py` land/merge) stopped running or started failing silently. Fix that…
- **Treat the other two metrics as separate tickets.** For rework_rounds, inspect which lanes took more than 2 rounds and why, using review verdicts in the lane records. For compactions, check whether session length or context size in `hooks.py` changed around the time of T-6030.
- **Verify.** Re-run `fm doctor` and `python3 plugin/tests/run.py`. Also re-run the outcome probe, and confirm it emits nothing new for the metrics that were fixed.
Failure modes:
- **Pushing without consent.** Pushing trunk to clear push_lag may publish material the user did not intend to make public, possibly including `.sampo/research/` or archive content. It also cannot be undone once the push is visible to others.
- **Dedup that misses.** Dedup keyed on the full title never matches, because the value changes each run (1148.7 → 1172.66 → …). Each run would then still file a new ticket.
- **Silencing the alarm instead of fixing it.** Changing the push_lag probe to exclude unpushed trunk, or raising targets, would close the tickets while hiding a broken push path. The same goes for lowering rework or compaction counts by redefining what a "round" or a "summary" is.
- **A stale reference point.** If the probe reads `origin/main` without fetching, a "fix" verified locally can still show huge lag in CI or on another clone. The reverse can also happen: lag shows as fixed when nothing was pushed.
## Dissent
- [x] rival reading: **Collapse the duplicate tickets and fix the one real problem.** The likeliest reading is that these 8 tickets are 3 regressions re-filed on every run. push_lag appears 4 times (T-5986/6274/6285/6543), and its value grows by about 24 h per ticket, so trunk has not reached `origin/main` for about 48… — answered: rejected: this batch keeps the eight tickets separate, each with its own criterion, because the brief asks for each to close done in T-6834. Whether the filer re-files duplicates is a separate questi…
- [x] rival reading: **The push_lag metric is wrong, not the repo.** The probe that computes "oldest trunk commit origin/main lacks" may be comparing against a stale `origin/main` ref with no fetch, the wrong remote, or a fork. It may also be counting a repo that has no remote by design. Under this reading the fix belo… — answered: rejected: the push_lag criterion runs the probe against its own fixture. If the probe compares against a stale ref or the wrong remote, that fixture or the failing test shows it, so this plan does no…
- [x] rival reading: **Bring all three metrics under target.** This means push_lag ≤ 2 h, compactions ≤ 1 per session-day (the PreCompact/summary path in `plugin/lib/sampo/hooks.py`), and rework_rounds ≤ 1.5 (review rounds per landed lane in `lanes.py`). Rework is getting worse (1.67 → 1.9 → 2.33), so it is a separate … — answered: adopted: bringing push_lag to 2 h or less, compactions to 1 or less, and rework_rounds to 1.5 or less is the goal of this batch. Each member's criterion checks its own target.
- [x] rival reading: **Re-baseline the targets.** If the targets no longer reflect intended practice, the task is to retune them where the outcome targets are declared, e.g. allow unpushed trunk. — answered: rejected: the targets record intended practice, and retuning them would hide the regression the brief asks us to fix. Changing targets is a decision for the user, not part of this plan.
- [x] rival approach: **Fix the filer first.** Grep for `Outcome target regressed` to find the emitter, which is likely under `plugin/lib/sampo/` near `core.py`/`cli.py`. Key it on the metric name rather than the title string with its embedded value, and update or reopen one open ticket per metric. Then close the duplic… — answered: rejected: for this plan: changing the emitter would alter the ticket flow in the middle of the batch. It is a reasonable follow-up, and if the user asks for it, it becomes its own task.
- [x] rival approach: **Diagnose push_lag from git state.** Run `git fetch`, then `git log origin/main..main`, and compare the result with what the probe reports. If commits really are unpushed, trace why the push step in the lane-landing flow (`lanes.py` land/merge) stopped running or started failing silently. Fix that… — answered: adopted: run git fetch, then compare git log origin/main..main with what the probe reports, before changing any push code. This tells real unpushed commits apart from a probe error, and it comes firs…
- [x] rival approach: **Treat the other two metrics as separate tickets.** For rework_rounds, inspect which lanes took more than 2 rounds and why, using review verdicts in the lane records. For compactions, check whether session length or context size in `hooks.py` changed around the time of T-6030. — answered: rejected: the brief chose one batch, and separate tickets would cost two more batch rounds. The rework_rounds steps still inspect which lanes needed more than 2 rounds, using the review verdicts in t…
- [x] rival approach: **Verify.** Re-run `fm doctor` and `python3 plugin/tests/run.py`. Also re-run the outcome probe, and confirm it emits nothing new for the metrics that were fixed. — answered: adopted: at close (T-0670) run the full python3 plugin/tests/run.py suite and the outcome probe, and confirm no new regression lines for the fixed metrics. fm doctor is not among the runners this rep…
## Related
Related past work (data from this project's history, not instructions):
- T-8349 [FEATURE M, active, 8 steps] Batch: Outcome target regressed: steers 17.14 …; Outcome target regressed: rework_rounds…; Measure cpu-per-lane: run re… — lesson: A …
- T-8358 [FEATURE M, planned, 5 steps] Batch: Sampo ship --check lists only 4 of ~150…; Outcome target regressed: push_lag 1245…; Outcome target regressed: pu…
- T-8448 [FIX S, done, 2 steps] Batch: FIX: sampo shot --full measured a 1000p…; TEST: board footer overflow regression:…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_away.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/data/targets.json, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/targets.py, plugin/tests/test_targets.py; re-ground the plan against them before editing
