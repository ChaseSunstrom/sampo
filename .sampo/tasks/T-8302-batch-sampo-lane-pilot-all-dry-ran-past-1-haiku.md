---
id: T-8302
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: [CHANGELOG.md, plugin/bin/sampo, plugin/lib/sampo/cli.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/models.py, plugin/skills/library/cards/ml/model-cards.md, plugin/skills/playbooks/references/verify/plugin-checks.md, plugin/tests/run.py, plugin/tests/test_land_settle.py, plugin/tests/test_lane_overlap.py, plugin/tests/test_lanes.py]
depends_on: []
source: user
created: 2026-11-29T23:25:33Z
updated: 2026-12-03T12:51:23Z
asked: derived
batch: [T-6192, T-6201, T-6569, T-7136, T-7298, T-7477, T-7670, T-7862]
plan_verify: [! grep -qE -- '--until, 2026-' plugin/tests/test_genesis.py, python3 -I -m pytest plugin/tests/test_land_settle.py -q, python3 -I plugin/tests/run.py, python3 -I plugin/tests/test_lanepilot.py, python3 -I plugin/tests/test_lanes.py, python3 plugin/tests/run.py test_serve -k PlanHeadsFill, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*, timeout 5 plugin/bin/sampo lane pilot --all --dry]
inferred_deps: [T-7665]
inferred_why: T-7665: named in its request
---
# Batch: sampo lane pilot --all --dry ran past 1…; Haiku and local models close the qualit…; Builders rerun tests ~6.8 ti…
## Raw request
> T-6192: sampo lane pilot --all --dry ran past 100 s with no output: a dry plan should read state and print each lane's lenses and model in under 5 s
> T-6201: Haiku and local models close the quality gap to the best models, role by role: measure parity from shipped lanes offline, then raise it with cards, scaffolds and checks until each role matches
> T-6569: PERF: Builders rerun tests ~6.8 times per lane (281k CPU s/week, 56% of test CPU). Find which runs repeat (run-cache cpu.jsonl origin=builder) and cut them: a step's evidence reuses the last green run on the same tree; builder briefs say run.py -k on the step's tests, the module only once at the end. @plugin/lib/sampo/lanes.py @plugin/tests/run.py DONE-WHEN: a builder's second run of the same tests on an unchanged tree reuses the first :: python3 plugin/tests/run.py test_run_cache -k reuse
> T-7136: PERF: sampo lane pilot --all --dry took over 300 s; a dry plan of every returned lane should read state only and finish in seconds; measure where the time goes and cut it
> T-7298: Land the uncommitted leftover of T-5732's lane: _pm_paths, _pm_untouched, close_cpu_per_hour, _pm_revert_known (patch saved)
> T-7477: Runner pool: hot files serialize lanes (file-level exclusivity, ~1 lane per hot file)
> T-7670: PERF: sampo lane brief took over 120 s for one M task (T-7665, 2026-11-28); measure where the time goes (sampo lane brief under the profiler) and bring a brief under 10 s; a brief is on the builder start path
> T-7862: PERF: sampo lane brief T-7857 took over 120 s on 2026-11-28 23:01 while a land ran (a brief should take seconds); measure where it waits (a land lock, a worktree create, a model call) and make it not wait on the land
## Interpretation
Reading 1: do T-6192, T-6201, T-6569, T-7136, T-7298, T-7477, T-7670, T-7862 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8302. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6192: --dry over every returned lane prints its plan within 5 s and starts no replay, test or claude child — verify with `python3 plugin/tests/run.py test_lanepilot -k DryFast`
- [ ] T-6201: a parity table per role (builder, fixer, reviewer, planner, card writer, resolver) compares Haiku and local output with earlier Opus/Sonnet lanes from the ledger alone (review findings per lane, fix rounds, trunk reds after merge, reverts), with no new Claude bench run — verify with `sampo models parity --json`
- [ ] T-6201: each role under parity gets one uplift (a card, a scaffold, a check, a narrower brief) whose effect is measured on the next lanes of that role, and a role that falls back escalates as today (Sonnet after 2 Haiku fails) — verify with `python3 plugin/tests/run.py test_models -k Parity`
- [ ] T-6569: a second run.py run of the same classes on an unchanged tree reuses the first green result instead of running them — verify with `python3 plugin/tests/run.py test_run_cache -k reuse`
- [ ] T-6569: builder briefs run each step's tests once per module, not once per step — verify with `python3 plugin/tests/run.py test_lanes -k brief`
- [ ] T-7136: Sampo lane pilot --all --dry took over 300 s; a dry plan of every returned lane should… works
- [ ] T-7298: the leftover hunks that still apply are committed with tests green, or each dropped with a reason in the log — verify with `python3 plugin/tests/run.py test_land_settle`
- [ ] T-7477: a pool pick on a queue of 3+ tasks sharing one big file starts 2+ of them when their symbols differ — verify with `python3 plugin/tests/run.py test_serve -k HotFile`
- [ ] T-7670: Sampo lane brief took over 120 s for one M task (T-7665, 2026-11-28); measure where the… works
- [ ] T-7862: Sampo lane brief T-7857 took over 120 s on 2026-11-28 23:01 while a land ran (a brief… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-6192: test-first: DryFast red on trunk; find what --dry runs (replay children seen under the live sweep) and skip it on --dry; print each lane's line as it is planned, not at the end; NUMBERS: --dry wall time before and after  <- CURRENT
2. [ ] T-6201: test-first: Parity (table from a stub ledger, an uplift's before/after, escalation unchanged) red on trunk
3. [ ] T-6201: models.py parity from ledger events (pilot_done, pilot_fix, finding, merged, reverted) grouped by role and model; sampo models parity verb
4. [ ] T-6201: uplift loop: the worst role's top failure class becomes a card or check via the reused Haiku card writer; the next 10 lanes of that role measure it
5. [ ] T-6569: measure the repeat pattern from cpu.jsonl, write it in the brief log
6. [ ] T-6569: fix the cache miss with a test; tighten the builder brief's test wording
7. [ ] T-7136: Sampo lane pilot --all --dry took over 300 s; a dry plan of every returned lane should…
8. [ ] T-7298: read ~/.cache/claude-ops/patches/T-5732-leftover.patch against trunk (cli.py, lanes.py, test_land_settle.py); keep the hunks trunk lacks, test-first; then remove the old lane .claude/worktrees/agent-a500d9e1db1ab0cf1
9. [ ] T-7477: measure: batchsim on live state (lanes.py 34, lanepilot.py 38, hooks.py 27, train.py 22, cli.py 21 queued; T-6231/T-6309 hold 77 each, T-4845 71)
10. [ ] T-7477: choose: symbol/hunk footprints via sampo sym, or N concurrent lanes per big file with a merge-tree check, or module splits
11. [ ] T-7477: build test-first, measure starts per pick before/after
12. [ ] T-7670: Sampo lane brief took over 120 s for one M task (T-7665, 2026-11-28); measure where the…
13. [ ] T-7862: Sampo lane brief T-7857 took over 120 s on 2026-11-28 23:01 while a land ran (a brief…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:25:33Z created
- 2026-12-03T12:51:23Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
