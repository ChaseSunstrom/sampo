---
id: T-8310
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/claude.py, plugin/lib/sampo/cli.py, plugin/tests/test_refusal.py, plugin/tests/test_retry.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:43Z
updated: 2026-12-03T06:25:08Z
asked: derived
batch: [T-6389, T-7367, T-7374, T-7701, T-7707, T-8040, T-8050]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
lane_branch: foreman/T-8310
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-30T05:12:20Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/claude.py]
builder_model: haiku
paused_tree: 414860c112f41a5d94a4fd52a178458a68a61871
run_kept: ~/.claude/foreman.lanes/T-8310
parked_tip: 33af694c8309a563bf370099a851daf954382d9b
parked_for: T-9544
---
# Batch: Turns lost to refused_command behind no…; Turns lost to refused_command behind 6 …; Turns lost to retried_comman…
## Raw request
> T-6389: Turns lost to refused_command behind no sampo verb: 10 in a day
> T-7367: Turns lost to refused_command behind 6 sampo verbs, most lane: 46 in a day
> T-7374: Turns lost to retried_command behind 2 sampo verbs, most task: 16 in a day
> T-7701: Turns lost to refused_command behind 26 sampo verbs, most task: 569 in a day
> T-7707: Turns lost to retried_command behind 6 sampo verbs, most task: 158 in a day
> T-8040: Turns lost to refused_command behind 19 sampo verbs, most task: 614 in a day
> T-8050: Turns lost to retried_command behind 7 sampo verbs, most task: 101 in a day
## Interpretation
Reading 1: do T-6389, T-7367, T-7374, T-7701, T-7707, T-8040, T-8050 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8310. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6389: Turns lost to refused_command behind no sampo verb: 10 in a day works — verify with `python3 plugin/tests/run.py test_refusal -k no_verb`
- [ ] T-7367: Turns lost to refused_command behind 6 sampo verbs, most lane: 46 in a day works — verify with `python3 plugin/tests/run.py test_refusal -k lane_verbs`
- [ ] T-7374: Turns lost to retried_command behind 2 sampo verbs, most task: 16 in a day works — verify with `python3 plugin/tests/run.py test_retry -k two_verbs`
- [ ] T-7701: Turns lost to refused_command behind 26 sampo verbs, most task: 569 in a day works — verify with `python3 plugin/tests/run.py test_refusal -k twenty_six_verbs`
- [ ] T-7707: Turns lost to retried_command behind 6 sampo verbs, most task: 158 in a day works — verify with `python3 plugin/tests/run.py test_retry -k six_verbs`
- [ ] T-8040: Turns lost to refused_command behind 19 sampo verbs, most task: 614 in a day works — verify with `python3 plugin/tests/run.py test_refusal -k nineteen_verbs`
- [ ] T-8050: Turns lost to retried_command behind 7 sampo verbs, most task: 101 in a day works — verify with `python3 plugin/tests/run.py test_retry -k seven_verbs`
## Non-goals
## Approach (options → choice → why)
1. use what exists: group the day's refused_command and retried_command turns by the sampo verb that caused each one, using the turn log the classifier already reads; fails if: the turn log does not record the verb on refused turns, so no mapping key exists. 2. do less: fix only the largest members, T-7701 and T-8040, and leave the rest; likely outcome: the smaller members stay open and their criteria fail. 3. one shared guard: rewrite or refuse the failing verb before a turn is spent, with one test per member; fails if: the guard blocks a verb a lane still needs, which trades lost turns for refused work. Choice 1 (60%): the classifier already holds the turn data, so the fix is a verb mapping and a per-verb rule. Option 3 is kept as the form of that rule, not as a separate change.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_cost.py; past FIXes T-6441, T-6689, T-6706, T-6756, T-7358.
## Execution prompt
## Steps
1. [x] T-6389: Turns lost to refused_command behind no sampo verb: 10 in a day
2. [x] T-7367: Turns lost to refused_command behind 6 sampo verbs, most lane: 46 in a day
3. [x] T-7374: Turns lost to retried_command behind 2 sampo verbs, most task: 16 in a day
4. [ ] T-7701: Turns lost to refused_command behind 26 sampo verbs, most task: 569 in a day  <- CURRENT
5. [ ] T-7707: Turns lost to retried_command behind 6 sampo verbs, most task: 158 in a day
6. [ ] T-8040: Turns lost to refused_command behind 19 sampo verbs, most task: 614 in a day
7. [ ] T-8050: Turns lost to retried_command behind 7 sampo verbs, most task: 101 in a day
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_refusal -k no_verb 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 17.6s (1 jobs, 16 at a time; slowest: RefusalNextCall 0s; cpu 6.6 s) / FAILED (1 classes: test_refusal.RefusalNextCall) [ran] [tree bb93ff1d91e7] [world c30dcdb9a4] (2026-11-30T05:14:57Z)
- (step 1) `python3 plugin/tests/run.py test_refusal -k no_verb` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: RefusalNextCall 0s; cpu 1.3 s) / OK [ran] [tree 205172bc2809] [world c30dcdb9a4] (2026-11-30T05:15:11Z)
- (step 2) `python3 plugin/tests/run.py test_refusal -k lane_verbs` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: RefusalLaneVerbs 0s; cpu 1.3 s) / OK [ran] [tree 3acf2138d547] [world c30dcdb9a4] (2026-11-30T05:16:22Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_retry -k two_verbs 2>&1 | tail -12` → ✗ exit 1 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: RetryGap 0s; cpu 1.3 s) / FAILED (1 classes: test_retry.RetryGap) [ran] [tree 878bca98384a] [world c30dcdb9a4] (2026-11-30T05:16:45Z)
- (step 3) `python3 plugin/tests/run.py test_retry -k two_verbs` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: RetryGap 0s; cpu 1.4 s) / OK [ran] [tree 414860c112f4] [world c30dcdb9a4] (2026-11-30T05:17:01Z)
## Log
- 2026-11-29T23:25:43Z created
- 2026-11-30T03:47:35Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:48:04Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/claude.py
- 2026-11-30T05:12:18Z lane: ~/.claude/foreman.lanes/T-8310 on foreman/T-8310
- 2026-11-30T05:12:20Z focused
- 2026-11-30T05:12:20Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-30T05:15:02Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/claude.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_refusal.py']
- 2026-11-30T05:15:04Z steer: scope widened to cli.py (the argparse refusal that names no verb) and the new plugin/tests/test_refusal.py; T-6389's test was red first
- 2026-11-30T05:16:52Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/claude.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_refusal.py', 'plugin/tests/test_retry.py']
- 2026-11-30T05:20:43Z blocked: steps 1-3 done and tested (T-6389 no-verb Next line, T-7367 lane list Next line, T-7374 retry row keeps the refusal line); steps 4-7 (T-7701, T-7707, T-8040, T-8050) not started: the brief gives no remedy per member, each needs its own design from the ledger gaps. Broad run: 948 tests, 3 test_hooks failures (StopOnlyWaits x2, PluginPins.GuardFriction) that also fail on base hooks.py, so pre-existing
- 2026-12-03T06:23:30Z lane removed: ~/.claude/foreman.lanes/T-8310 (branch foreman/T-8310 kept: not merged)
- 2026-12-03T06:25:08Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- T-8294 [PERFORMANCE M, done, 2 steps] Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don… — lesson: the folder-stamp racy guard mea…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_claude.py, plugin/tests/test_hooks.py
