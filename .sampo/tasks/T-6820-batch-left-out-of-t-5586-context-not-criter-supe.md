---
id: T-6820
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_left_out.py]
depends_on: []
source: followup
created: 2026-11-26T01:51:36Z
updated: 2026-11-30T02:24:57Z
asked: derived
batch: [T-5721, T-5752, T-5764, T-5772, T-5832, T-5844, T-5922, T-6371]
planned_by: run-plan
plan_verify: [python3 -m py_compile plugin/lib/sampo/hooks.py, python3 -m pytest plugin/tests/test_left_out.py -q]
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-30T02:23:31Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_left_out.py]
builder_model: haiku
paused_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
---
# Batch: Left out of T-5586: Context, not criter…; Superpowers SessionStart text (~5.4 KB)…; Left out of T-5597: No chang…
## Raw request
> T-5721: Left out of T-5586 (Affected selection: a function-body edit reruns only the test classes that reached that function, not every importer of the module (T-5570 lever A)): Context, not criteria: 'the user 2026-11-22: tests in seconds, pedal to the metal.' is the epic T-5570's target; this task is one measured cut of it (criterion 2 records the number).
> 
> The request asked for this: "the user 2026-11-22: tests in seconds, pedal to the metal."
> The plan put it under Non-goals, so T-5586 closed without it. Build it, or drop it on purpose.
> T-5752: Superpowers SessionStart text (~5.4 KB) is re-injected at every compaction by another plugin's hook that Sampo cannot gate; measure and decide whether it can be trimmed upstream (T-5685)
> T-5764: Left out of T-5597 (Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through…): No change to the first-read outline text, allow_large or the range reads. The 330 whole-file Reads over 8 KB and the builder compactions they cause (~1.4M a day) are the motive and the figure to re-measure, not a number a test asserts.
> 
> The request asked for this: "cuts builder compactions (~1.4M a day)"
> The plan put it under Non-goals, so T-5597 closed without it. Build it, or drop it on purpose.
> T-5772: Left out of T-5598 (Agent reports capped: a subagent's final report over ~1.5 KB is cut to 1.5 KB plus a…): No hook that cuts or blocks a report. The 365 reports averaging 3.8k chars (~0.9M a day) are the motive and the figure to re-measure from summary_chars after a day, not a number a test asserts. No change to the close-field parsing.
> 
> The request asked for this: "365 reports average 3.8k chars (~0.9M a day)"
> The plan put it under Non-goals, so T-5598 closed without it. Build it, or drop it on purpose.
> T-5832: Left out of T-5589 (Test slots go to the run someone is waiting on: a land's gate and a lane's criteria run before background reruns (T-5570 lever D)): Context, not criteria: 'the user 2026-11-22: tests in seconds.' is the epic T-5570's target; the 99% slot wait is what the criteria change.
> 
> The request asked for this: "the user 2026-11-22: tests in seconds."
> The plan put it under Non-goals, so T-5589 closed without it. Build it, or drop it on purpose.
> T-5844: Left out of T-5685 (One short startup line for fm-* agents: the SessionStart and compaction context for…): The superpowers text (5.4 KB at every compaction) is another plugin hook and the MCP instructions delta is Claude Code itself: not touched. The ~2 Mtok a day of subagent startup context is the motive and the figure to re-measure, not a number a test asserts. No change to the lead SessionStart, to subagent_context or to PostCompact (T-5462).
> 
> The request asked for this: "superpowers text is re-injected at every compaction (~2 Mtok a day)"
> The plan put it under Non-goals, so T-5685 closed without it. Build it, or drop it on purpose.
> T-5922: Left out of T-5588 (Run the selected test classes, not whole modules, and keep the result cache; lane runs skip the 10% resample of cache hits (T-5570 lever C)): Context, not criteria: 'the user 2026-11-22: tests in seconds.' is the epic T-5570's target; '-k disables the cache;' and 'SAMPLE=0.1 reruns 10% of hits (run.py:1100, 3304-3334).' are what criterion 1 and 2 change.
> 
> The request asked for this: "the user 2026-11-22: tests in seconds."
> The plan put it under Non-goals, so T-5588 closed without it. Build it, or drop it on purpose.
> T-6371: Left out of T-5724 (Builder pre-report lens pass: before its report the builder writes five lines about its…): The five lens lines (cost at scale; what happens on error, fail closed; races or late captures; one test that fails without the change, named; untrusted input and paths) are report content a builder writes about its own diff, not behaviours of this change; the reviewer checks them against the diff.
> 
> The request asked for this: "what happens on error, fail closed;"
> The plan put it under Non-goals, so T-5724 closed without it. Build it, or drop it on purpose.
## Interpretation
Reading 1: do T-5721, T-5752, T-5764, T-5772, T-5832, T-5844, T-5922, T-6371 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6820. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5721: Left out of T-5586: Context, not criteria: 'the user 2026-11-22: tests in seconds, pedal… works — verify with `python3 plugin/tests/run.py test_affected -k function_body`
- [ ] T-5752: Superpowers SessionStart text (~5.4 KB) is re-injected at every compaction by another… works — verify with `grep -q '^decision:' research/superpowers/decision.md`
- [ ] T-5764: Left out of T-5597: No change to the first-read outline text, allow_large or the range… works — verify with `python3 plugin/tests/run.py test_bigread -k auto_limit_range`
- [ ] T-5772: Left out of T-5598: No hook that cuts or blocks a report. The 365 reports averaging 3.8k… works — verify with `python3 plugin/tests/run.py test_subagent -k report_not_cut`
- [ ] T-5832: Left out of T-5589: Context, not criteria: 'the user 2026-11-22: tests in seconds.' is… works — verify with `python3 plugin/tests/run.py test_test_slots -k land_before_background`
- [ ] T-5844: Left out of T-5685: The superpowers text (5.4 KB at every compaction) is another plugin… works — verify with `python3 plugin/tests/run.py test_startup_line -k fm_agent_line`
- [ ] T-5922: Left out of T-5588: Context, not criteria: 'the user 2026-11-22: tests in seconds.' is… works — verify with `python3 plugin/tests/run.py test_gate -k seconds_budget`
- [ ] T-6371: Left out of T-5724: The five lens lines (cost at scale; what happens on error, fail… works — verify with `python3 plugin/tests/run.py test_lens -k five_lines`
## Non-goals
## Approach (options → choice → why)
1. use what exists: write each of the eight items as a test or a recorded measurement in the module that already owns it, and reuse the existing tests for the changed area; fails if: an item's owning module is not known and the test lands in the wrong place. 2. do less: record the measurements and decisions for the upstream and re-injection items (T-5752, T-5772, T-5844) and build only the tests that the other five need; likely outcome: the measured items close while the code items stay open. 3. build one new batch module that asserts all eight items; fails if: it couples unrelated subsystems and one failure hides the others. Choice 1 (65%): option 1, because each item already has an owner module and a separate test keeps each closing criterion specific.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_cost.py; past FIXes T-6441, T-6689, T-6706, T-6756, T-7358.
## Execution prompt
## Steps
1. [ ] T-5721: Left out of T-5586: Context, not criteria: 'the user 2026-11-22: tests in seconds, pedal…  <- CURRENT
2. [ ] T-5752: Superpowers SessionStart text (~5.4 KB) is re-injected at every compaction by another…
3. [ ] T-5764: Left out of T-5597: No change to the first-read outline text, allow_large or the range…
4. [ ] T-5772: Left out of T-5598: No hook that cuts or blocks a report. The 365 reports averaging 3.8k…
5. [ ] T-5832: Left out of T-5589: Context, not criteria: 'the user 2026-11-22: tests in seconds.' is…
6. [ ] T-5844: Left out of T-5685: The superpowers text (5.4 KB at every compaction) is another plugin…
7. [ ] T-5922: Left out of T-5588: Context, not criteria: 'the user 2026-11-22: tests in seconds.' is…
8. [ ] T-6371: Left out of T-5724: The five lens lines (cost at scale; what happens on error, fail…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:36Z created
- 2026-11-27T15:29:40Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:29:49Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/tests/test_left_out.py
- 2026-11-30T02:23:29Z lane: ~/.claude/foreman.lanes/T-6820 on foreman/T-6820
- 2026-11-30T02:23:31Z focused
- 2026-11-30T02:23:31Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-30T02:24:47Z blocked: Batch cannot finish as written. (1) Criteria 1,3-8 run test modules that do not exist (test_affected, test_bigread, test_subagent, test_test_slots, test_startup_line, test_gate, test_lens); run.py exits 1 on no match. (2) Criterion 2 needs research/superpowers/decision.md, absent; measured the superpowers 7.0.2 injected SKILL.md at 3192 bytes, not 5.4 KB, and it is another plugin's hook Sampo cannot gate. (3) Real builds outside scope (hooks.py, test_left_out.py only): T-5721 function-body affected selection and T-5922/T-5832 tests-in-seconds need cross-file design (M/L with 3+ approaches). (4) T-5764/T-5772/T-6371 are 'no change' guards conflicting with the user's requested cuts, no owning test. Next: split into one task per item with a real verify target; decision recorded in decisions.md.
- 2026-11-30T02:24:57Z lane removed: ~/.claude/foreman.lanes/T-6820; ended 2 leftover processes: python3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- T-6149 [FEATURE M, active, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- T-6740 [PERFORMANCE M, blocked, 6 steps] Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar past tasks were L: consider --tier L
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
