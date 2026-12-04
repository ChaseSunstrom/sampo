---
id: T-5716
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_gate_ledger.py]
depends_on: [T-5713]
source: self
created: 2026-11-22T06:36:14Z
updated: 2026-11-25T19:15:27Z
builder_model: haiku
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T08:35:44Z
plan0_scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_gate_ledger.py]
pilot_for: 2026-11-25T07:41:49Z
review_tree: 87dc9c07a999
lane_stop_tip: 21545d10d553d67392f900a11c8c9faae40e941f
resolves: [merge_conflict@2026-11-22T16:05:47Z, merge_conflict@2026-11-22T18:05:27Z]
resolve_reported: cap
recoveries: [merge_conflict@2026-11-22T18:58:08Z, run_unfinished@2026-11-25T16:37:02Z]
inferred_deps: [T-5704]
inferred_why: T-5704: named in its request
pilot_tip: aa93fc996761919912f3fc80854ca0b615387c19
pilot_code: d6f0f9368013
pilot_ok: [adversary:aa93fc996761919912f3fc80854ca0b615387c19, edge:aa93fc996761919912f3fc80854ca0b615387c19]
changes_asked: aaf703caf9a0a3b6c
changes_asked_at: 2026-11-25T16:47:56Z
changes_asked_tree: 29b37a64e856
pilot_outcome: accepted
pilot_done_for: 2026-11-25T07:41:49Z
pilot_done_tip: aa93fc996761919912f3fc80854ca0b615387c19
builder_returned: 2026-11-25T07:41:49Z
reviewed_tip: 474f64414bd3e6030d4125c8c3a97c4e0da8fb4c
ptier: normal
ptier_why: claimed M; 4 files; 361 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/train.py
accepted_tip: 474f64414bd3e6030d4125c8c3a97c4e0da8fb4c
accepted_at: 1795631310.2
lane_stop: merged 2026-11-25T19:15:23Z
base: 50a0ae3baa964f3d078d2d2155022f07ba715c98
base_tree: 6440e8134e77e33f380f54ee96de6fea9714cd2f
verified: strong
unproven: [perf-typed]
---
# Gate ledger: each gate's cost and catches by process tier
## Raw request
> T-5704 part d, records first: a gate ledger read, sampo outcomes --gates, giving per gate and process tier the runs, seconds and catches over a window (default 14 days) from events Sampo already writes plus one new gate event for the gates that log nothing (plan refusal, accept refusal, close refusal by gap kind). It flags a gate with no catches as a skip candidate and skips nothing; the automatic skip with its decision record is a separate follow-up.
## Interpretation
Reading 1 (chosen): the gate ledger is a derived read plus a few new records: for each gate and process tier, runs, seconds and catches over a window (default 14 days), from events Sampo already writes (close_steps, close_affected, finding, panel_outcome, rival) and one new gate event for the gates that log nothing (a plan refusal, an accept refusal, a close refusal by gap kind); sampo outcomes --gates prints it and flags a gate with no catches as a skip candidate. Nothing is skipped. Reading 2: build the whole loop now, with the automatic skip, the decision record and the turn-back-on rule. Ruled out for this task: a skip decided on two weeks of records that do not exist yet would act on no data; the records must run first, and the skip is its own captured follow-up.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo outcomes --gates prints per gate and process tier the runs, seconds and catches over 14 days from seeded close_steps, close_affected, finding, panel_outcome and gate events; names a gate with no writer as not recorded; flags a gate with no catches as a skip candidate and skips nothing; a plan, accept and close refusal each log one gate event — verify with `python3 plugin/tests/run.py test_gate_ledger`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: model gate_report(p, since) on outcomes.panel_report (outcomes.py:274): it already joins panel_outcome rows (outcomes.py:223) to tasks. Seconds come from close_steps (cli.py:1696: verify, affected, advice, done, commit), catches from close_affected with exit set (cli.py:2447), finding verdicts confirmed (cli.py:819; precedent cost.yields, cost.py:1952), panel_outcome adopted above 0 (outcomes.py:216), and tokens from state/spend.jsonl rows (budget.py:179) where a model call logs one. One small writer, outcomes.gate_note(p, gate, task, ...), logs a gate event at the three sites that log nothing: the plan refusal (cli.py:5072 and lanes.py:3174), the accept refusal (train.py:4374) and the close refusal by gap kind (cli._gap_row kinds, cli.py:2821; raise site cli.py:1866); each carries the ptier from ptier_of. The report is sampo outcomes --gates beside --panel (cli.py:9724), each row: gate, ptier, runs, seconds, catches, and a line "no catch in N runs over D days" for the skip candidates. Any ledger_tail(kinds=...) call names every kind it tests for (test_ledger_kinds_guard). Fails if: a gate's catch is not recorded anywhere (a plan refusal that changed nothing), so its row shows zero catches wrongly; the report prints "not recorded" for gates with no writer instead of a zero.
2) Log one gate event for every pass of every gate, with cost and outcome, as a new stream. Fails if: that is one ledger line per gate per task (roughly 8 per close), the ledger tail the hooks read grows, and the always-on cost is paid by every task to answer a question one derived read already answers.
3) Do less: only a report over close_steps seconds. Fails if: it shows cost with no catches, so no gate could ever be judged by what it caught.
Choice 1 (80%): derived joins add no cost to a pass, the three new writers fire only on a refusal, and the shape matches panel_report.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/tests/test_lane_land.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_lane_train.py; past FIXes T-3707, T-3994, T-3995, T-4007, T-4015.
## Execution prompt
## Steps
1. [x] Write plugin/tests/test_gate_ledger.py first: seed a ledger with close_steps, close_affected (one red), finding (confirmed and rejected), panel_outcome and gate events at two process tiers; expect the rows, the not-recorded line and the skip-candidate line, and one gate event per refusal; run it red
2. [x] Add outcomes.gate_note and gate_report(p, since) beside panel_report (outcomes.py:274); log gate events at the plan refusal (cli.py:5072, lanes.py:3174), the accept refusal (train.py:4374) and the close refusal by gap kind (cli.py:1866)
3. [x] Add sampo outcomes --gates beside --panel (cli.py:9724) with a 14 day window; name every kind in each ledger_tail call; run the test green, then test_ledger_kinds_guard and sampo check --affected
## Resume here
<!-- auto -->
- 2026-11-25T16:47:04Z steps 3/3 done
- git: foreman/T-5716; 4 uncommitted: CHANGELOG.md, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/train.py, plugin/tests/test_gate_ledger.py
- touched since last checkpoint: plugin/tests/test_gate_ledger.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/train.py, CHANGELOG.md
- ruled out: `python3 plugin/tests/run.py test_gate_ledger` ×3 on step 1, failing the same way
- failures met: sampo: lanes.py::builder_brief overlaps task t-0 (session 0) (--warn takes it anyway); sampo: cli.py is 0 lines: name the functions you edit, cli.py::name (it has usageerror, s…
## Docs impact
CHANGELOG.md: the gate ledger entry, with the 5-run skip threshold; outcomes.gate_report docstring lists audit runs
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_gate_ledger` → ✗ exit 1 · Ran 11 tests in 22.3s (3 jobs, 16 at a time; slowest: Ledger 1s, Writers 1s, Accept 1s; cpu 10.8 s; waited 8 s of 22 s wall for a slot (34%), 10 s summed over jobs) / FAILED (3 classes: test_gate_ledger.Ledger, test_gate_ledger.Writers, test_gate_ledger.Accept) [ran] [tree 5a67fc33e6b3] [world c30dcdb9a4] (2026-11-22T08:40:28Z)
- (step 2) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 11 tests in 21.7s (3 jobs, 16 at a time; slowest: Ledger 2s, Writers 1s, Accept 1s; cpu 11.9 s; waited 7 s of 22 s wall for a slot (34%), 11 s summed over jobs) / OK [ran] [tree d30c39f3a02e] [world c30dcdb9a4] (2026-11-22T08:41:53Z)
- (step 3) `python3 plugin/tests/run.py test_ledger_kinds_guard test_ledger_kinds test_outcomes test_lane_accept_audit` → exit 0 · Ran 97 tests in 277.8s (70 jobs, 16 at a time; slowest: ModelRouter.test_a_cheaper_model_that_keeps_needing_rework_escalates_to_opus 10s, Survival.test_settling_logs_one_grade_per_task_and_shows_in_digest_and_history 10s, ModelRouter.test_too_few_samples_or_a_small_gap_keeps_sonnet_and_says_so 9s; cpu 114.0 s; waited 243 s of 278 s wall for a slot (87%), 2344 s summed over jobs) / OK [ran] [tree d30c39f3a02e] [world c30dcdb9a4] (2026-11-22T08:46:41Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → ✗ exit 1 · Ran 119 tests in 107.6s (33 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 4s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 36.9 s; waited 79 s of 108 s wall for a slot (74%), 786 s summed over jobs); 4 more green in the cache; joined 1 (1 tests green in a run beside this one) / FAILED (1 classes: test_docs.Agents) [ran] [tree 1aa19349c463] [world c30dcdb9a4] (2026-11-22T08:48:42Z)
- (step 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 12 tests in 24.2s (3 jobs, 16 at a time; slowest: Ledger 1s, Writers 1s, Accept 1s; cpu 11.8 s; waited 10 s of 24 s wall for a slot (39%), 17 s summed over jobs) / OK [ran] [tree 289b581c2aaf] [world c30dcdb9a4] (2026-11-22T08:49:46Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger` → ✗ exit 1 · Ran 21 tests in 23.2s (3 jobs, 16 at a time; slowest: Ledger 3s, Writers 1s, Accept 1s; cpu 13.0 s) / FAILED (2 classes: test_gate_ledger.Ledger, test_gate_ledger.Accept) [ran] [tree 4d2e65d98326] [world c30dcdb9a4] (2026-11-22T08:58:01Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 21 tests in 30.3s (3 jobs, 16 at a time; slowest: Ledger 3s, Accept 2s, Writers 1s; cpu 13.6 s; waited 13 s of 30 s wall for a slot (43%), 18 s summed over jobs) / OK [ran] [tree e2b9bc212b40] [world c30dcdb9a4] (2026-11-22T08:59:50Z)
- (step 1) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 10.5s (0 jobs, 16 at a time; slowest: ; cpu 5.9 s); 21 more green in the cache / OK [ran] [tree e2b9bc212b40] [world c30dcdb9a4] (2026-11-22T09:03:51Z)
- (audit intent) `round-2 lead read of 21545d10d against the round-1 findings` → a finding counts as a run only once triaged; untriaged shown apart and never a skip candidate; exit 124 not a catch; rival is a catch only when it added dissent or split [tree e2b9bc212b40] (2026-11-22T09:04:30Z)
- (audit adversary) `read the untriaged matching key (task, lens, first 80 chars)` → a confirm doesn't double-count; tripwire findings stay untriaged so they keep their gate off the skip list (fails safe) [tree e2b9bc212b40] (2026-11-22T09:04:30Z)
- (audit edge) `builder ran test_gate_ledger (21) and five neighbour modules, exit 0` → old rival events show 'not recorded'; damaged lines read without raising [tree e2b9bc212b40] (2026-11-22T09:04:30Z)
- (audit operator) `refusal wording read` → 'not accepted, no audit recorded'; the report writes nothing [tree e2b9bc212b40] (2026-11-22T09:04:30Z)
- (audit maintainer) `second.py edit outside the listed scope read` → two keys added to the rival log event, needed by item 3; noticed: most reported findings are never triaged (captured) [tree e2b9bc212b40] (2026-11-22T09:04:31Z)
- (step 1) `python3 plugin/tests/run.py test_gate_ledger` → ✗ exit 1 · Ran 7 tests in 19.2s (1 jobs, 16 at a time; slowest: GateLedger 1s; cpu 6.7 s) / FAILED (1 classes: test_gate_ledger.GateLedger) [ran] [tree d5886039ea46] [world c30dcdb9a4] (2026-11-25T07:17:02Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 7 tests in 23.4s (1 jobs, 16 at a time; slowest: GateLedger 1s; cpu 16.6 s) / OK [ran] [tree b03cca611657] [world c30dcdb9a4] (2026-11-25T07:18:18Z)
- (step 2) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 12.5s (0 jobs, 16 at a time; slowest: ; cpu 11.4 s); 8 more green in the cache / OK [ran] [tree 0162e631236e] [world c30dcdb9a4] (2026-11-25T07:23:52Z)
- (step 3) `python3 plugin/tests/run.py test_gate_ledger test_ledger_kinds_guard` → exit 0 · Ran 3 tests in 32.9s (3 jobs, 16 at a time; slowest: LedgerKindsGuard.test_every_event_a_function_tests_for_is_in_its_kinds 7s, LedgerKindsGuard.test_catch_rates_counts_evidence_finish_and_prove_rows 0s, LedgerKindsGuard.test_the_guard_sees_the_catch_rates_mistake 0s; cpu 24.6 s; waited 14 s of 33 s wall for a slot (41%), 23 s summed over jobs); 8 more green in the cache / OK [ran] [tree 0162e631236e] [world c30dcdb9a4] (2026-11-25T07:25:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0162e631236e] (2026-11-25T07:28:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0162e631236e] (2026-11-25T07:28:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b08dc16a9940] (2026-11-25T07:30:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b08dc16a9940] (2026-11-25T07:30:20Z)
- (step 1) `python3 plugin/tests/run.py test_gate_ledger` → ✗ exit 1 · Ran 14 tests in 23.1s (1 jobs, 16 at a time; slowest: GateLedger 3s; cpu 17.5 s) / FAILED (1 classes: test_gate_ledger.GateLedger) [ran] [tree ec7c4c4e1bb1] [world c30dcdb9a4] (2026-11-25T07:34:10Z)
- (step 2) `python3 plugin/tests/run.py test_gate_ledger` → ✗ exit 1 · Ran 14 tests in 18.5s (1 jobs, 16 at a time; slowest: GateLedger 3s; cpu 13.8 s) / FAILED (1 classes: test_gate_ledger.GateLedger) [ran] [tree 00b4eaf6ad84] [world c30dcdb9a4] (2026-11-25T07:34:47Z)
- (step 2) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 14 tests in 23.4s (1 jobs, 16 at a time; slowest: GateLedger 3s; cpu 19.6 s) / OK [ran] [tree ac352e79e49e] [world c30dcdb9a4] (2026-11-25T07:35:46Z)
- (step 3) `python3 plugin/tests/run.py test_gate_ledger test_ledger_kinds_guard test_outcomes` → ✗ exit 1 · Ran 87 tests in 109.1s (53 jobs, 16 at a time; slowest: LedgerKindsGuard.test_every_event_a_function_tests_for_is_in_its_kinds 15s, ModelRouter.test_a … odel_that_keeps_needing_rework_escalates_to_opus 14s, Survival.test_settling_logs_one_grade_per_task_and_shows_in_digest_and_history 11s; cpu 104.0 s; waited 55 s of 109 s wall for a slot (51%), 573 s summed over jobs); 14 more green in the cache / FAILED (2 classes: test_outcomes.ModelRouter.test_a_cheaper_model_that_keeps_needing_rework_escalates_to_opus, test_outcomes.ModelRouter.test_too_few_samples_or_a_small_gap_keeps_sonnet_and_says_so) [ran] [tree ac352e79e49e] [world c30dcdb9a4] (2026-11-25T07:37:39Z)
- (step 3) `python3 plugin/tests/run.py test_gate_ledger test_ledger_kinds_guard` → exit 0 · Ran 17 tests in 31.0s (4 jobs, 16 at a time; slowest: LedgerKindsGuard.test_every_event_a_function_tests_for_is_in_its_kinds 7s, GateLedger 3s, LedgerKindsGuard.test_the_guard_sees_the_catch_rates_mistake 0s; cpu 26.3 s; waited 10 s of 31 s wall for a slot (33%), 20 s summed over jobs) / OK [ran] [tree 4a21c05813f1] [world c30dcdb9a4] (2026-11-25T07:38:58Z)
- (step 4) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 147 tests in 133.9s (43 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsImpactResolve 3s, DocsProof 3s; cpu 46.1 s; waited 111 s of 134 s wall for a slot (83%), 893 s summed over jobs) / OK [ran] [tree 4a21c05813f1] [world c30dcdb9a4] (2026-11-25T07:41:16Z)
- (step 5) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 4a21c05813f1] [world c30dcdb9a4] (2026-11-25T07:41:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4a21c05813f1] (2026-11-25T07:44:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4a21c05813f1] (2026-11-25T07:44:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ce3a576ff543] (2026-11-25T07:45:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ce3a576ff543] (2026-11-25T07:45:35Z)
- (audit intent) `lead read of round-3 findings 1-6 against the request` → 1,6 rejected: a mistyped --audit is a usage error raised before any gate runs, not a gate refusal, so no gate event is right; 2 rejected: SKIP_RUNS=5 keeps a gate with 1-4 runs from being called skippable on no evidence, the row still prints its zero catches; 3,4,5 (unhashable task id, NaN step time on a corrupt ledger line) moved to a follow-up task [tree ce3a576ff543] (2026-11-25T07:47:44Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger` → ✗ exit 1 · Ran 15 tests in 14.9s (1 jobs, 16 at a time; slowest: GateLedger 5s; cpu 11.7 s) / FAILED (1 classes: test_gate_ledger.GateLedger) [ran] [tree ea214d5b1395] [world c30dcdb9a4] (2026-11-25T08:15:24Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger` → ✗ exit 1 · Ran 15 tests in 20.5s (1 jobs, 16 at a time; slowest: GateLedger 3s; cpu 14.3 s) / FAILED (1 classes: test_gate_ledger.GateLedger) [ran] [tree e5d66c5e9e7a] [world c30dcdb9a4] (2026-11-25T09:13:25Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger` → ✗ exit 1 · Ran 15 tests in 12.4s (1 jobs, 16 at a time; slowest: GateLedger 2s; cpu 9.8 s) / FAILED (1 classes: test_gate_ledger.GateLedger) [ran] [tree eb5b9ee3006b] [world c30dcdb9a4] (2026-11-25T10:05:46Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger` → ✗ exit 1 · Ran 15 tests in 9.3s (1 jobs, 16 at a time; slowest: GateLedger 2s; cpu 8.6 s) / FAILED (1 classes: test_gate_ledger.GateLedger) [ran] [tree a06342c28d79] [world c30dcdb9a4] (2026-11-25T12:30:28Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_gate_ledger 2>&1 | tail -4` → exit 0 · Ran 15 tests in 21.0s (1 jobs, 16 at a time; slowest: GateLedger 3s; cpu 19.2 s) / OK [ran] [tree e1f41f0cc890] [world c30dcdb9a4] (2026-11-25T15:25:41Z)
- (step 1) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 12.3s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 15 more green in the cache / OK [ran] [tree e1f41f0cc890] [world c30dcdb9a4] (2026-11-25T15:25:58Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 11.0 s); 15 more green in the cache / OK [ran] [tree e1f41f0cc890] [world c30dcdb9a4] (2026-11-25T15:26:11Z)
- (step 3) `sampo outcomes --gates` → exit 0 · verify · normal: runs 602, seconds 31636s, catches not recorded / verify · risky: runs 132, seconds 16001.7s, catches not recorded [ran] [tree e1f41f0cc890] [world c30dcdb9a4] (2026-11-25T15:26:12Z)
- (step 2) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 12.6s (0 jobs, 16 at a time; slowest: ; cpu 11.4 s); 15 more green in the cache / OK [ran] [tree e1f41f0cc890] [world c30dcdb9a4] (2026-11-25T15:26:29Z)
- (audit intent) `fm-reviewer, intent lens, round 1 and round 2 on the diff` → round 1 found waived/reused closes and unjudged or tripwire findings counted as runs: fixed with tests. round 2 found an argparse arity refusal logs no gate event: narrowed the claim (decision recorded), follow-up T-6439 captured [tree ba0cf072ebec] (2026-11-25T16:04:03Z)
- (audit adversary) `fm-reviewer, adversary lens, round 1 and round 2` → ok: the refusal path is unchanged and still raises; log_gate_refused never raises and its text goes through plain and fit [tree ba0cf072ebec] (2026-11-25T16:04:03Z)
- (audit edge) `fm-reviewer, edge lens, round 1 and round 2` → found: a task id that is no string could crash the report (guarded to an unknown tier) and the window used time.time, ignoring FOREMAN_NOW (now clock()). both fixed; every accept refusal logs [tree ba0cf072ebec] (2026-11-25T16:04:04Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_gate_ledger 2>&1 | tail -60` → exit 0 · Ran 16 tests in 22.7s (1 jobs, 16 at a time; slowest: GateLedger 3s; cpu 20.6 s) / OK [ran] [tree ba0cf072ebec] [world c30dcdb9a4] (2026-11-25T16:37:42Z)
- (step 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 16 at a time; slowest: ; cpu 11.4 s); 16 more green in the cache / OK [ran] [tree ba0cf072ebec] [world c30dcdb9a4] (2026-11-25T16:42:35Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_gate_ledger 2>&1 | tail -30` → exit 0 · Ran 18 tests in 27.9s (1 jobs, 16 at a time; slowest: GateLedger 3s; cpu 21.0 s) / OK [ran] [tree 60d660d00ee5] [world c30dcdb9a4] (2026-11-25T16:48:39Z)
- (audit intent) `fm-reviewer pass 2 on the fixed diff` → changes needed, then fixed: the not-queued accept gap has a test; reported-but-unjudged skip question captured as T-6450; refusal-vs-pass counting captured as T-6448 [tree 60d660d00ee5] (2026-11-25T16:48:50Z)
- (audit edge) `fm-reviewer pass 2` → ok: window uses the pinned clock; ts compare on ISO Z both sides [tree 60d660d00ee5] (2026-11-25T16:48:50Z)
- (audit adversary) `fm-reviewer pass 2` → ok: no shell, path or network sink reached by the new code [tree 60d660d00ee5] (2026-11-25T16:48:51Z)
- (step 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 13.2s (0 jobs, 16 at a time; slowest: ; cpu 12.0 s); 18 more green in the cache / OK [ran] [tree 60d660d00ee5] [world c30dcdb9a4] (2026-11-25T16:49:08Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:49:08Z [ran] [tree 60d660d00ee5] [world c30dcdb9a4] (2026-11-25T16:49:19Z)
- (audit intent) `fm-reviewer passes 1 and 2 (intent, edge, adversary); test_gate_ledger 18 OK; sampo outcomes --gates renders live ledger` → changes needed, fixed or captured (T-6448, T-6450) [tree 60d660d00ee5] (2026-11-25T16:49:19Z)
- (audit edge) `fm-reviewer passes 1 and 2 (intent, edge, adversary); test_gate_ledger 18 OK; sampo outcomes --gates renders live ledger` → ok [tree 60d660d00ee5] (2026-11-25T16:49:19Z)
- (audit adversary) `fm-reviewer passes 1 and 2 (intent, edge, adversary); test_gate_ledger 18 OK; sampo outcomes --gates renders live ledger` → ok [tree 60d660d00ee5] (2026-11-25T16:49:19Z)
- (audit intent) `fm-reviewer passes 1 and 2 (intent, edge, adversary); test_gate_ledger 18 OK; related accept, close and gate modules 211 OK on the final tree` → changes needed, fixed or captured (T-6448, T-6450) [tree 60d660d00ee5] (2026-11-25T16:51:39Z)
- (audit edge) `fm-reviewer passes 1 and 2 (intent, edge, adversary); test_gate_ledger 18 OK; related accept, close and gate modules 211 OK on the final tree` → ok [tree 60d660d00ee5] (2026-11-25T16:51:39Z)
- (audit adversary) `fm-reviewer passes 1 and 2 (intent, edge, adversary); test_gate_ledger 18 OK; related accept, close and gate modules 211 OK on the final tree` → ok [tree 60d660d00ee5] (2026-11-25T16:51:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 87dc9c07a999] (2026-11-25T18:28:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 87dc9c07a999] (2026-11-25T18:28:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 87dc9c07a999] (2026-11-25T18:28:27Z)
## Log
- 2026-11-22T06:36:14Z created
- 2026-11-22T06:36:46Z set priority=urgent
- 2026-11-22T06:42:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5716.builder.md
- 2026-11-22T08:35:44Z focused
- 2026-11-22T08:35:44Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T08:50:12Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T09:04:11Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T15:23:36Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py
- 2026-11-22T18:06:40Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:58:08Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a025ebd1e7a1f206c removed, work kept on worktree-agent-a025ebd1e7a1f206c — recovery 1 of 2: merge conflict
- 2026-11-22T18:58:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5716.builder.md
- 2026-11-25T07:14:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5716.builder.md
- 2026-11-25T07:14:23Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ab345f5c5e4f297f2: its start point is now this checkout's (was 3331b32be); work done in the other is not in this diff
- 2026-11-25T07:14:23Z focused
- 2026-11-25T07:27:26Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T07:30:21Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T07:30:57Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ab345f5c5e4f297f2 removed, work kept on worktree-agent-ab345f5c5e4f297f2 (forced: builder ab345f5c ended (SubagentStop); the lane's later commit is the pilot's own headless fix round, which has ended (pilot_done 07:30:21))
- 2026-11-25T07:31:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5716.builder.md
- 2026-11-25T07:31:35Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aefc74a7a290d6a86: its start point is now this checkout's (was a53e986d8); work done in the other is not in this diff
- 2026-11-25T07:31:35Z focused
- 2026-11-25T07:34:10Z tried: `python3 plugin/tests/run.py test_gate_ledger` ×3 on step 1, failing the same way
- 2026-11-25T07:35:01Z lane pilot: its builder has not returned
- 2026-11-25T07:36:11Z follow-ups settled: f-b83590cd x
- 2026-11-25T07:41:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-25T07:45:36Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T07:56:19Z follow-ups settled: f-77363ad8 x
- 2026-11-25T08:03:56Z merged worktree-agent-aefc74a7a290d6a86 in merge train
- 2026-11-25T08:14:54Z scope: widened by the lane diff reviewed and merged at tip aa93fc996 (land)
- 2026-11-25T08:15:24Z land: close refused: T-5716 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_gate_ledger → ✗ exit 1 · Ran 15 tests in 14.9s (1 jobs, 16 at a time; slowest: GateLedger 5s; cpu 11.7 s) / FAILED (1 classes: test_gate_ledger.GateLedger); test_gate_ledger.GateLedger; its lane is kept @ 46ed4bbbf10c aa93fc996 3d89891a6ebc
- 2026-11-25T09:13:25Z land: close refused: T-5716 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_gate_ledger → ✗ exit 1 · Ran 15 tests in 20.5s (1 jobs, 16 at a time; slowest: GateLedger 3s; cpu 14.3 s) / FAILED (1 classes: test_gate_ledger.GateLedger); test_gate_ledger.GateLedger; its lane is kept @ a0b439238676 aa93fc996 db5c60376a6e
- 2026-11-25T10:05:47Z land: close refused: T-5716 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_gate_ledger → ✗ exit 1 · Ran 15 tests in 12.4s (1 jobs, 16 at a time; slowest: GateLedger 2s; cpu 9.8 s) / FAILED (1 classes: test_gate_ledger.GateLedger); test_gate_ledger.GateLedger; its lane is kept @ b9e99d4f4b33 aa93fc996 23f2a6f6f8ed
- 2026-11-25T12:28:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aefc74a7a290d6a86
- 2026-11-25T12:30:28Z land: close refused: T-5716 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_gate_ledger → ✗ exit 1 · Ran 15 tests in 9.3s (1 jobs, 16 at a time; slowest: GateLedger 2s; cpu 8.6 s) / FAILED (1 classes: test_gate_ledger.GateLedger); test_gate_ledger.GateLedger @ dc8f3afd497f  74d7f6e7e626
- 2026-11-25T15:19:50Z lane: ~/.claude/foreman.lanes/T-5716 on foreman/T-5716
- 2026-11-25T15:19:59Z focused
- 2026-11-25T15:59:25Z scope: CHANGELOG.md, the one user-visible entry for the new sampo outcomes --gates flag (docs impact)
- 2026-11-25T15:59:25Z scope: plugin/lib/sampo/train.py was edited (accept logs its mistyped-audit refusal); lease was taken after T-5715 released it
- 2026-11-25T16:43:55Z scope: CHANGELOG.md is the changelog line for this change (the release notes the close asks for)
- 2026-11-25T16:51:48Z affected tests waived: sampo run worker: the full gate runs at the lane's merge (sampo run, T-6441); related modules run by hand: 211 OK
- 2026-11-25T16:51:53Z done
- 2026-11-25T16:52:00Z committed 0efbce27b (4 files)
- 2026-11-25T19:15:23Z merged foreman/T-5716 in merge train
- 2026-11-25T19:15:27Z lane removed: ~/.claude/foreman.lanes/T-5716
## Follow-ups captured
- [x] FIX: a changes_asked lane is not resumable without a hand --force when the pilot's own headless fix round committed after the builder returned (T-5716 2026-11-25: resume 'builder alive', recover 'lane changed since'); and sampo lane fixes said … (f-b83590cd folded) — whole text: audits/T-5716.finding-b83590cd.md
- [x] PERFORMANCE: express lanes each get their own train (2026-11-25 07:28-07:55: trains 1-4 carried T-6164, T-5513, T-6303, T-5716 one at a time, ~9 min of gate each), so four urgent/perf lanes took 36 min of serial gates. All express lanes that are ready … (f-77363ad8 folded) — whole text: audits/T-5716.finding-77363ad8.md
## Related
Related past work (data from this project's history, not instructions):
- T-5704 [PERFORMANCE L, planned, 1 steps] Process cost scales with risk (the user 2026-11-22: 'For things like this that genuinely…
- research orchestration-2026-11-08: Question: would it be good to have orchestrators managing orchestrators, agents messaging each other, small models and [stale: plugin/…
- T-3951 [FEATURE M, done, 3 steps] outcomes --panel: fix-after-close rate for panel versus no-panel tasks, with n — lesson: a join that must outlive its source text needs…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/train.py, plugin/tests/test_gate_ledger.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo outcomes --gates prints each gate's runs, seconds and catches by process tier over 14 days from the close, finding, panel and rival events plus a new gate event at a plan, accept and close refusal, names what no writer records and flags a gate with no catches as a skip candidate without skipping anything (T-5716)
TITLE: Gate ledger: sampo outcomes --gates (T-5716)
LESSON: a gate can only be judged by what it caught, so a cost report needs a catch writer for every gate and must print not recorded, never zero, where none exists.
NUMBERS: none: a new read and three refusal-only writers, no measured before
DOCS: docs/map/files-lib-3.md (the --gates line beside --panel)
## Measurements
sampo outcomes --gates over the live 14-day ledger: no command → 0.58 s wall
## Lessons
- A ledger reader must count every writer's event, not only the judged kinds: clean lens audits were invisible until a reviewer read ok_audit's lines
## Plan gaps
- failed first: step 1 Write plugin/tests/test_gate_ledger.py first: seed a ledger with close_steps, close_affected (one r…
## Files touched
- plugin/lib/sampo/train.py
- plugin/lib/sampo/outcomes.py
- plugin/tests/test_gate_ledger.py
- CHANGELOG.md
