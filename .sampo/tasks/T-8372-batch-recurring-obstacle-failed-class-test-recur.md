---
id: T-8372
type: FIX
tier: M
status: blocked
priority: normal
scope: [plugin/tests/test_defect_classes.py, plugin/lib/sampo/fixes.py, plugin/lib/sampo/core.py, plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:57Z
updated: 2026-12-03T17:12:28Z
asked: derived
batch: [T-7002, T-7003, T-7050, T-7063, T-7094, T-7371, T-7889, T-8154]
planned_by: run-plan
rival_at: 2026-11-30T05:37:21Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
lane: ~/.claude/foreman.lanes/T-8372
lane_branch: foreman/T-8372
base: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
base_tree: 1476a7641020c2f61c33af23de8d4d5457d3bcef
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T06:41:26Z
plan0_scope: [plugin/tests/test_defect_classes.py, plugin/lib/sampo/fixes.py]
lane_started: 2026-11-30T06:41:30Z
builder_model: haiku
paused_tree: 346acde7cc19c864c47e866b277ff07907c162cb
run_kept: ~/.claude/foreman.lanes/T-8372
parked_tip: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
parked_for: T-9547
---
# Batch: Recurring obstacle: failed class: test_…; Recurring obstacle: failed class: test_…; Recurring obstacle: failed c…
## Raw request
> T-7002: Recurring obstacle: failed class: test_recover.recoverapplies (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7003: Recurring obstacle: failed class: test_cost.sessionstartaddonsinbudget (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7050: Recurring obstacle: failed class: test_setup.agenttools (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7063: Recurring obstacle: sampo: not in a sampo project; run `sampo init` here or pass -p slug (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7094: Recurring obstacle: failed class: test_security.isolatedhelpers.test_every_c_spawn_passes_i_or_is_exempt (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7371: Recurring obstacle: terminated timeout 0 sampo lane pilot --all --dry 0>&0 | tail -n 0 | cut -c0-0 (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7889: Recurring obstacle: failed class: test_local_shadow.shadowrun (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-8154: Recurring obstacle: sampo.core.policyerror: sampo won't run the stored command `sampo check rm 0`: ward: bloc… (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
## Interpretation
Reading 1: do T-7002, T-7003, T-7050, T-7063, T-7094, T-7371, T-7889, T-8154 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8372. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7002: Recurring obstacle: failed class: test_recover.recoverapplies (met 3 times, no known… works — verify with `python3 plugin/tests/run.py test_recover -k recoverapplies`
- [ ] T-7003: Recurring obstacle: failed class: test_cost.sessionstartaddonsinbudget (met 3 times, no… works — verify with `python3 plugin/tests/run.py test_cost -k sessionstartaddonsinbudget`
- [ ] T-7050: Recurring obstacle: failed class: test_setup.agenttools (met 3 times, no known fix):… works — verify with `python3 plugin/tests/run.py test_setup -k agenttools`
- [ ] T-7063: Recurring obstacle: sampo: not in a sampo project; run `sampo init` here or pass -p slug… works — verify with `python3 plugin/tests/run.py test_core`
- [ ] T-7094: Recurring obstacle: failed class: test_security.isolatedhelpers.test_every_c_spawn_passes_i_or_is_exempt (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_security -k every_c_spawn`
- [ ] T-7371: Recurring obstacle: terminated timeout 0 sampo lane pilot --all --dry 0>&0 | tail -n 0 | cut -c0-0 (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_lanepilot_trigger`
- [ ] T-7889: Recurring obstacle: failed class: test_local_shadow.shadowrun (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_local_shadow -k shadowrun`
- [ ] T-8154: Recurring obstacle: sampo.core.policyerror: sampo won't run the stored command `sampo check rm 0`: ward: bloc… (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_core`
## Non-goals
## Approach (options → choice → why)
1. Write one failing reproduction per recurring class or command first, then remove each cause: fails if a cause sits in a shared helper and fixing it alters other classes. 2. use what exists: run each named class with -k through the existing run.py and the sampo CLI the briefs name: fails if the obstacle no longer reproduces on this base. 3. do less: remove causes only where the failure reproduces and record the rest with evidence: likely outcome: the timeout and policy-error items may stay open. Choice 1 (55%): the briefs name exact classes and commands, so reproducing each first shows which causes are real before any change is made.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_evidence_quality.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py; past FIXes T-6689.
## Execution prompt
## Steps
1. [x] T-7002: Recurring obstacle: failed class: test_recover.recoverapplies (met 3 times, no known…
2. [x] T-7003: Recurring obstacle: failed class: test_cost.sessionstartaddonsinbudget (met 3 times, no…
3. [x] T-7050: Recurring obstacle: failed class: test_setup.agenttools (met 3 times, no known fix):…
4. [x] T-7063: Recurring obstacle: sampo: not in a sampo project; run `sampo init` here or pass -p slug…
5. [x] T-7094: Recurring obstacle: failed class:…
6. [x] T-7371: Recurring obstacle: terminated timeout 0 sampo lane pilot --all --dry 0>&0 | tail -n 0 |…
7. [x] T-7889: Recurring obstacle: failed class: test_local_shadow.shadowrun (met 3 times, no known…
8. [x] T-8154: Recurring obstacle: sampo.core.policyerror: sampo won't run the stored command `sampo…
## Resume here
<!-- auto -->
- 2026-11-30T07:08:53Z steps 8/8 done
- git: foreman/T-8372; 3 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py
- failures met: terminated foreman_no_test_cache=0 timeout 0 python0 run.py test_guard test_guard_cases t…
## Docs impact
## Verification evidence
- (ac 4) `python3 plugin/tests/run.py test_core 2>&1 | tail -30` → ✗ exit 1 · Ran 67 tests in 44.2s (15 jobs, 16 at a time; slowest: ConfidenceRoutes 5s, Migrate 3s, RoundFirst 1s; cpu 46.4 s); 168 more green in the cache / FAILED (1 classes: test_core.LazyPatterns) [ran] [tree 1476a7641020] [world c30dcdb9a4] (2026-11-30T06:42:51Z)
- (ac 8) `python3 plugin/tests/run.py test_core 2>&1 | tail -30` → ✗ exit 1 · Ran 67 tests in 44.2s (15 jobs, 16 at a time; slowest: ConfidenceRoutes 5s, Migrate 3s, RoundFirst 1s; cpu 46.4 s); 168 more green in the cache / FAILED (1 classes: test_core.LazyPatterns) [ran] [tree 1476a7641020] [world c30dcdb9a4] (2026-11-30T06:42:51Z)
- (step 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 19 tests in 3.0s (2 jobs, 16 at a time; slowest: RecoverApplies 1s, RecoverAppliesHeadless 1s; cpu 2.2 s) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T06:56:23Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 7 tests in 4.8s (1 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 3s; cpu 3.8 s) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T06:56:29Z)
- (step 7) `python3 plugin/tests/run.py test_local_shadow -k ShadowRun` → exit 0 · Ran 19 tests in 2.7s (1 jobs, 16 at a time; slowest: ShadowRun 0s; cpu 1.4 s) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T06:56:33Z)
- (step 4) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 225 tests in 96.3s (49 jobs, 16 at a time; slowest: LockDefaultCase.test_a_raised_default_waits_past_the_old_five_seconds 6s, ConfidenceRoutes 5s, Migrate 3s; cpu 25.6 s; waited 95 s of 96 s wall for a slot (98%), 1159 s summed over jobs; left free slots to others: a priority run 11 s of 96 s wall) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T06:58:14Z)
- (step 8) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 225 tests in 64.3s (63 jobs, 16 at a time; slowest: LockDefaultCase.test_a_raised_default_waits_past_the_old_five_seconds 6s, Migrate 3s, PlanAutoFill 3s; cpu 26.2 s; waited 63 s of 64 s wall for a slot (98%), 664 s summed over jobs; left free slots to others: a priority run 9 s of 64 s wall) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T06:59:19Z)
- (step 6) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 101 tests in 93.8s (81 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 52.7 s; waited 74 s of 94 s wall for a slot (78%), 902 s summed over jobs; left free slots to others: a priority run 20 s of 94 s wall) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T07:00:30Z)
- (step 3) `grep -rni agenttools plugin/tests` → cannot verify: 0 matches. No test named agenttools exists on this base, so the recorded failure cannot be reproduced here. [tree 346acde7cc19] (2026-11-30T07:01:08Z)
- (step 5) `grep -rn test_every_c_spawn plugin/tests` → cannot verify: 0 matches on this base. The test exists only on branch worktree-agent-a63421468a355fa1b; its -I fix (commits 188693dd62, 6588c764c9) is tracked under T-6343, which has not landed. Trunk still has python -c spawns without -I (risk.py:651, racemetrics.py:46). [tree 346acde7cc19] (2026-11-30T07:01:12Z)
- (ac 4) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 225 tests in 26.6s (49 jobs, 16 at a time; slowest: LockDefaultCase.test_a_raised_default_waits_past_the_old_five_seconds 6s, ConfidenceRoutes 5s, PlanAutoFill 4s; cpu 23.7 s; waited 24 s of 27 s wall for a slot (90%), 145 s summed over jobs) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T07:13:30Z)
- (ac 8) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 225 tests in 15.5s (63 jobs, 16 at a time; slowest: LockDefaultCase.test_a_raised_default_waits_past_the_old_five_seconds 6s, PlanAutoFill 4s, Migrate 4s; cpu 25.2 s; waited 8 s of 16 s wall for a slot (54%), 93 s summed over jobs) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T07:13:46Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k recoverapplies` → ✗ exit 1 · run.py: no test matches test_recover with -k recoverapplies; did you mean -k RecoverApplies or -k RecoverAppliesHeadless? [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T07:13:59Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k sessionstartaddonsinbudget` → ✗ exit 1 · run.py: no test matches test_cost with -k sessionstartaddonsinbudget; did you mean -k SessionStartAddonsInBudget? [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T07:14:00Z)
- (ac 7) `python3 plugin/tests/run.py test_local_shadow -k shadowrun` → ✗ exit 1 · run.py: no test matches test_local_shadow with -k shadowrun; did you mean -k ShadowRun? [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T07:14:01Z)
- (ac 1) `python3 plugin/tests/run.py test_recover -k RecoverApplies` → exit 0 · Ran 19 tests in 3.2s (2 jobs, 16 at a time; slowest: RecoverApplies 1s, RecoverAppliesHeadless 0s; cpu 2.3 s) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T07:14:16Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 7 tests in 6.0s (1 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 3s; cpu 3.9 s) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T07:14:19Z)
- (ac 7) `python3 plugin/tests/run.py test_local_shadow -k ShadowRun` → exit 0 · Ran 19 tests in 5.9s (1 jobs, 16 at a time; slowest: ShadowRun 0s; cpu 1.4 s) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T07:14:20Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 101 tests in 26.4s (81 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s; cpu 30.0 s; waited 24 s of 26 s wall for a slot (91%), 308 s summed over jobs) / OK [ran] [tree 346acde7cc19] [world c30dcdb9a4] (2026-11-30T07:14:25Z)
## Log
- 2026-11-29T23:26:57Z created
- 2026-11-30T05:35:29Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T06:39:35Z planning pass: wrote dissent from one model call
- 2026-11-30T06:39:54Z planning pass: scope plugin/tests/test_defect_classes.py, plugin/lib/sampo/fixes.py
- 2026-11-30T06:41:24Z lane: ~/.claude/foreman.lanes/T-8372 on foreman/T-8372
- 2026-11-30T06:41:26Z focused
- 2026-11-30T06:41:26Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T06:45:20Z set scope=['plugin/tests/test_defect_classes.py', 'plugin/lib/sampo/fixes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/hooks.py']
- 2026-11-30T06:45:22Z scope widened: core.py, fmguard.py, hooks.py: the LazyPatterns red (test_core, the verify of T-7063 and T-8154) is 8 module-level re.compile calls in these modules; each becomes lazy/c.lazy (T-2020 rule the test enforces)
- 2026-11-30T07:14:05Z blocked: Cannot be finished on this base: criterion 3 (test_setup -k agenttools) and criterion 5 (test_security -k every_c_spawn) have no test to run. The agenttools test is absent from plugin/tests (grep: 0 matches). every_c_spawn exists only on the unmerged T-6343 branch (commit 6588c764c9 on worktree-agent-a63421468a355fa1b), and its -I invariant is owned by T-6343. Criteria 1, 2, 4, 6, 7, 8 are green with evidence. Criteria 4 and 8 were fixed by making the 8 module-level re.compile calls lazy (core.py, fmguard.py, hooks.py). Guard/lanes run: 8 classes fail identically on a clean HEAD, so they are pre-existing and not caused by this change.
- 2026-12-03T17:12:11Z unblocked: re-planned: criteria rewritten for current trunk
- 2026-12-03T17:12:28Z blocked: replan written to ~/.cache/claude-ops/night/plans/replan-T-8372.json; sampo task plan refuses (started) and lane brief refuses (a lane holds it): the stale lane needs lane rm / recover by the lead first
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- T-7002 through T-8154 are recurring-obstacle records, likely under `.sampo/tasks/T-*.md`, each requiring either a causal patch or a known-fix record created by `fm fix add` in `plugin/lib/fmcli.py`, then checked by `fm doctor`.
- The five `failed class:` lines are pytest failures whose ids map to test modules/classes under `plugin/tests/` — `test_recover.recoverapplies`, `test_cost.sessionstartaddonsinbudget`, `test_setup.agenttools`, `test_security.isolatedhelpers.test_every_c_spawn_passes_i_or_is_exempt`, and `test_local_…
- The three `sampo` lines are CLI/context/policy failures, not test-code failures: `plugin/lib/sampo/cli.py`/`plugin/lib/sampo/core.py` cannot resolve a Sampo project; `plugin/lib/sampo/lanes.py`’s `sampo lane pilot --all --dry` produced the zeroed pipeline `timeout 0 ... | tail -n 0 | cut -c0-0`; an…
- The least likely reading is that the request only asks for diagnosis or reproduction; the wording “remove its cause, or teach the fix with fm fix add” means the build should either change behavior or create a scoped fix entry.
Approaches:
- Causal repair route: run the exact pytest ids, trace each assertion to the owning symbol — `recoverapplies`, `sessionstartaddonsinbudget`, `agenttools`, `isolatedhelpers`/`i` exemption, and `shadowrun` — and patch the source in `plugin/lib/sampo/core.py`, `plugin/lib/sampo/hooks.py`, or `plugin/lib…
- Teach-fix route: use `fm fix add` from `plugin/bin/fm`/`plugin/lib/fmcli.py` to attach a known-fix entry to each T id, scoped to the exact failure class or command so `fm doctor` stops counting it as an unknown recurrence.
- Sampo-context repair: make `sampo` commands resolve the project via `plugin/lib/sampo/cli.py`’s `-p slug` path or an initialized `.sampo/` project, and change `lane pilot --all --dry` in `plugin/lib/sampo/lanes.py` so it does not spawn `timeout 0 ... | tail -n 0 | cut -c0-0`.
- Policy/stored-command repair: adjust `plugin/lib/sampo/core.py` policy or remove the offending stored command behind `sampo check rm 0` so the ward check in `plugin/lib/fmguard.py`/`plugin/lib/sampo/core.py` accepts the intended operation, then validate with `fm replay`, `python3 -m pytest -q`, and…
Failure modes:
- A broad `fm fix add` for `test_recover.recoverapplies` or `test_cost.sessionstartaddonsinbudget` can silence the T card while leaving the real defect in `plugin/lib/sampo/core.py` or `plugin/lib/sampo/hooks.py`, making `fm doctor` pass and later regressions invisible.
- Fixing only the pytest ids leaves `sampo: not in a sampo project` active, so `sampo lane pilot --all --dry` in `plugin/lib/sampo/lanes.py` and any `fm replay` lane run still fail outside an initialized `.sampo/` project or without `-p slug`.
- Making `test_every_c_spawn_passes_i_or_is_exempt` pass by widening the `i`/exempt set in `plugin/lib/sampo/hooks.py` or `plugin/lib/fmguard.py` may satisfy `test_security.isolatedhelpers` but allow unsafe C spawns and break isolation checks.
- Editing `plugin/lib/sampo/lanes.py` to special-case the zeroed pipeline, or editing `plugin/lib/sampo/core.py` to allow `sampo check rm 0`, can mask a stored bad command; the next real `sampo check` or `fm doctor` run may still block it or execute the wrong command.
## Dissent
- [x] rival reading: T-7002 through T-8154 are recurring-obstacle records, likely under `.sampo/tasks/T-*.md`, each requiring either a causal patch or a known-fix record created by `fm fix add` in `plugin/lib/fmcli.py`, then checked by `fm doctor`. — answered: adopted: each member is a recurring-obstacle record, so each needs either a causal patch or a known-fix entry from fm fix add, and fm doctor must show it resolved.
- [x] rival reading: The three `sampo` lines are CLI/context/policy failures, not test-code failures: `plugin/lib/sampo/cli.py`/`plugin/lib/sampo/core.py` cannot resolve a Sampo project; `plugin/lib/sampo/lanes.py`’s `sampo lane pilot --all --dry` produced the zeroed pipeline `timeout 0 ... | tail -n 0 | cut -c0-0`; an… — answered: adopted: split the three sampo lines. They are CLI, project-context and policy failures, so reproduce each from its named command before assuming a test-code defect.
- [x] rival reading: The least likely reading is that the request only asks for diagnosis or reproduction; the wording “remove its cause, or teach the fix with fm fix add” means the build should either change behavior or create a scoped fix entry. — answered: rejected: diagnosis only. The brief says to remove the cause or teach the fix, so a diagnosis-only pass does not meet it.
- [x] rival approach: Causal repair route: run the exact pytest ids, trace each assertion to the owning symbol — `recoverapplies`, `sessionstartaddonsinbudget`, `agenttools`, `isolatedhelpers`/`i` exemption, and `shadowrun` — and patch the source in `plugin/lib/sampo/core.py`, `plugin/lib/sampo/hooks.py`, or `plugin/lib… — answered: adopted: causal repair per class. Run each named class with -k, trace the assertion to its owning symbol, and patch that symbol.
- [x] rival approach: Teach-fix route: use `fm fix add` from `plugin/bin/fm`/`plugin/lib/fmcli.py` to attach a known-fix entry to each T id, scoped to the exact failure class or command so `fm doctor` stops counting it as an unknown recurrence. — answered: rejected: as the default route: teaching the fix hides the cause. Adopt fm fix add only for a signature whose cause is outside the repository and documented.
- [x] rival approach: Sampo-context repair: make `sampo` commands resolve the project via `plugin/lib/sampo/cli.py`’s `-p slug` path or an initialized `.sampo/` project, and change `lane pilot --all --dry` in `plugin/lib/sampo/lanes.py` so it does not spawn `timeout 0 ... | tail -n 0 | cut -c0-0`. — answered: adopted: repair sampo project resolution (-p slug or an initialised .sampo) only if reproduction shows it fails. Do not change lane pilot --all --dry without evidence of the zero pipeline.
- [x] rival approach: Policy/stored-command repair: adjust `plugin/lib/sampo/core.py` policy or remove the offending stored command behind `sampo check rm 0` so the ward check in `plugin/lib/fmguard.py`/`plugin/lib/sampo/core.py` accepts the intended operation, then validate with `fm replay`, `python3 -m pytest -q`, and… — answered: adopted: repair the stored-command policy only if the ward check reproduces the block on sampo check rm 0. Otherwise record the reproduction result.
## Related
Related past work (data from this project's history, not instructions):
- T-8368 [FIX M, planned, 8 steps] Batch: Recurring obstacle: failed class: test_…; Recurring obstacle: failed class: test_…; Recurring obstacle: failed c…
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- T-6647 [FIX M, planned, 8 steps] Batch: Recurring obstacle: 0 (met 3 times, no …; Recurring obstacle: ls: cannot access '…; Recurring obstacle: head: ca…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_fixes.py, plugin/tests/test_rename_scan.py
