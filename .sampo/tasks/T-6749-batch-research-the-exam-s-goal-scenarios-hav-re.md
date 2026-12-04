---
id: T-6749
type: RESEARCH
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/smithbench.py, plugin/lib/sampo/research.py, plugin/tests/test_measure.py, plugin/tests/test_research.py]
depends_on: []
source: user
created: 2026-11-26T01:50:57Z
updated: 2026-12-01T03:38:21Z
asked: derived
batch: [T-4407, T-5384, T-5387, T-5699, T-5749]
inferred_deps: [T-1231]
inferred_why: T-1231: named in its request
planned_by: run-plan
plan_verify: [python3 -I -m pytest -q plugin/tests/test_measure.py plugin/tests/test_research.py, python3 -I -m pytest -q plugin/tests/test_smith_lib.py]
base: 968cb0bc57565f1b0be480fd864299d6b548bb80
base_tree: a75771d4d4a339bc7dd10267ac54d5142b535507
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-12-01T03:29:00Z
plan0_scope: [plugin/lib/sampo/measure.py, plugin/lib/sampo/smithbench.py, plugin/lib/sampo/research.py, plugin/tests/test_measure.py, plugin/tests/test_research.py]
builder_model: haiku
paused_tree: a75771d4d4a339bc7dd10267ac54d5142b535507
---
# Batch: RESEARCH: the exam's goal scenarios hav…; Re-measure local Smith (jarvis) on toda…; Read the local Smith re-meas…
## Raw request
> T-4407: RESEARCH: the exam's goal scenarios have no reference: the local model's 15 to 22 of 48 fix points (seed 8, twelve goal scenarios) is compared only with itself, so nothing says how far 'Fable's capability' is or whether the harness or the model loses the points. Run the same twelve once as a plain Claude session (sampo exam run --agent plain) on Sonnet and on Fable, and once as --agent foreman on Sonnet; put the three totals by kind beside the local arms on the page and in the grade; then name, from the runs the reference fixes and the local arm does not, what the model did that Sampo could do for the local one
> T-5384: Re-measure local Smith (jarvis) on today's trunk: the Nov 11 seed-8 goal set twice for noise, once in small-model mode, and fresh seed 21; compare with s8-054 (31/48) and the Claude arms; pick the next Smith fixes from the failure taxonomy
> T-5387: Read the local Smith re-measure after T-5386 (exam runs s8-060, s8-061 small-model, s21-062 fresh seed; running since 2026-11-19 on jarvis): grade, compare with s8-054 (31/48), read the taxonomy (loop, false_done) and brief the next Smith fixes
> T-5699: Exam arms never run: a local model in Smith with Claude as its read-only planner (sampo code --planner claude), and Claude itself through Smith, on the seed-8 and seed-21 goal sets beside the Claude-in-Sampo arm; after kith's queue is done (uses Claude usage)
> T-5749: Head-to-head proof: run Sampo-in-Claude-Code, plain Claude Code and the other installed harness plugins on the same public tasks (a SWE-bench Verified subset and Terminal-Bench 2 through the T-3746/T-3747 adapters, plus the s8 exam), same model, 3 runs each; report solved, false-done claims, cost and wall time; publish on the Benchmarks page. Revives T-1231 (deferred duel). Answers the user's 'will sampo be the best harness'
## Interpretation
Reading 1: do T-4407, T-5384, T-5387, T-5699, T-5749 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6749. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4407: RESEARCH: the exam's goal scenarios have no reference: the local model's 15 to 22 of 48… works — verify with `python3 plugin/tests/run.py test_exam_reference_arms`
- [ ] T-5384: Re-measure local Smith (jarvis) on today's trunk: the Nov 11 seed-8 goal set twice for… works — verify with `python3 plugin/tests/run.py test_smith_remeasure_trunk`
- [ ] T-5387: Read the local Smith re-measure after T-5386 (exam runs s8-060, s8-061 small-model,… works — verify with `python3 plugin/tests/run.py test_smith_remeasure_readout`
- [ ] T-5699: Exam arms never run: a local model in Smith with Claude as its read-only planner (sampo… works — verify with `python3 plugin/tests/run.py test_exam_claude_planner_arms`
- [ ] T-5749: Head-to-head proof: run Sampo-in-Claude-Code, plain Claude Code and the other installed… works — verify with `python3 plugin/tests/run.py test_head_to_head_benchmark`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing sampo exam run (--agent plain and --agent foreman) and the recorded s8 result files; fails if: the exam CLI has no --agent foreman option, so that arm needs a new flag first. 2. do less: run only the Sonnet plain arm and the local arms, and report the rest as not run; likely outcome: the reference the task asks for stays missing, so the question stays open. 3. one new harness for all five members; likely outcome: five changes tangled in one, and one failure blocks all of them. Choice 1 (70%): the existing runner covers most arms. The live runs spend Claude usage and need jarvis, so the tests check the wiring and the recorded totals, not the spend itself.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_targets.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/targets.py.
## Execution prompt
## Steps
1. [ ] T-4407: RESEARCH: the exam's goal scenarios have no reference: the local model's 15 to 22 of 48…  <- CURRENT
2. [ ] T-5384: Re-measure local Smith (jarvis) on today's trunk: the Nov 11 seed-8 goal set twice for…
3. [ ] T-5387: Read the local Smith re-measure after T-5386 (exam runs s8-060, s8-061 small-model,…
4. [ ] T-5699: Exam arms never run: a local model in Smith with Claude as its read-only planner (sampo…
5. [ ] T-5749: Head-to-head proof: run Sampo-in-Claude-Code, plain Claude Code and the other installed…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:57Z created
- 2026-11-27T14:23:19Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:23:34Z planning pass: scope plugin/lib/sampo/measure.py, plugin/lib/sampo/smithbench.py, plugin/lib/sampo/research.py, plugin/tests/test_measure.py, plugin/tests/test_research.py
- 2026-12-01T03:28:57Z lane: ~/.claude/foreman.lanes/T-6749 on foreman/T-6749
- 2026-12-01T03:29:00Z focused
- 2026-12-01T03:29:00Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-12-01T03:35:19Z T-4407 (step 1): reference arms already on record, no new Claude spend: s8-049 plain sonnet 32/48, foreman sonnet 40/48; s8-053 plain fable 38/48, foreman fable 45/48 (same 12 scenarios). Local smith best on this goal set: jarvis s8-054 31/48 (regraded), gpu-gemma s8-049 4/20. Harness adds +8 (sonnet) and +7 (fable) over plain; the local gap to foreman-fable is 14 points on s8-054.
- 2026-12-01T03:35:20Z T-5387 (step 3) readout, regraded locally (no spend): s8-054 31/48 (loop 56 in 11 scenarios, false_done 4); s8-060 8/48 (timeout 10, refused 12, 2 false done); s8-061 15/48 (small; timeout 5, refused 14); s8-063 20/48 (refused 10, false_done 8); s21-062 14/48 fresh seed (timeout 5, refused 13); s21-064 19/48 (refused 12, timeout 4, false_done 5). The Nov 20-21 jarvis runs sit ~10-17 points under s8-054: the dominant class moved from loop to refused Run.do (a guard or Smith refusal returned as the action's result, 83-100% of scenarios, no task on it), then timeouts (T-4083) and false_done (T-3180).
- 2026-12-01T03:35:48Z blocked: Not finished: T-4407 (step 1) and T-5387 (step 3) are answered from the existing runs, logged, and the Smith fix is filed as T-9206; but their named tests (test_exam_reference_arms, test_smith_remeasure_readout) do not exist, so no criterion is checked. T-5384 (step 2) needs a fresh jarvis run on today's trunk (hours); the Nov 20-21 runs predate it. T-5699 and T-5749 (steps 4-5) need Claude-spend exam/bench runs, which need the user's call, and T-5749 publishes to the Benchmarks page (outward). Planning verify: python3 -I -m pytest cannot import pytest under -I; without -I (~/.local/bin/pytest) the three files pass, 106 tests.
- 2026-12-01T03:38:21Z lane removed: ~/.claude/foreman.lanes/T-6749
## Follow-ups captured
- [ ] FIX: Smith on jarvis: 'refused' at Run.do is the top failure class since the Nov 20-21 re-measure (10-14 refusals in 10-12 of 12 scenarios on s8-060, s8-061, s8-063, s21-062, s21-064; 14 refusals in s8-061). Read the refusal reasons from the ru… (f-198ee40e folded) — whole text: audits/T-6749.finding-198ee40e.md
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- T-6746 [FIX M, planned, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- decision 2026-11-11: [costly] Reference arm for the goal exam: run seed 8's twelve goal scenarios once as a plain Claude session on Sonnet (sampo exam run s8-049 --agent…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench.py, plugin/tests/test_core.py, plugin/tests/test_measure.py, plugin/tests/test_research.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/measure.py, plugin/tests/test_measure.py; re-ground the plan against them before editing
