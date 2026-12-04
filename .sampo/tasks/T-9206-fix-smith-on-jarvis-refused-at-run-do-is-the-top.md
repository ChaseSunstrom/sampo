---
id: T-9206
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/smith.py, plugin/lib/sampo/smithbench.py, plugin/tests/test_smith_survey_actions.py]
depends_on: []
source: discovered
created: 2026-12-01T03:35:30Z
updated: 2026-12-03T06:38:04Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_draft_verify]
lane_branch: foreman/T-9206
base: 968cb0bc57565f1b0be480fd864299d6b548bb80
base_tree: a75771d4d4a339bc7dd10267ac54d5142b535507
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T03:40:46Z
plan0_scope: [plugin/lib/sampo/smith.py, plugin/lib/sampo/smithbench.py]
builder_model: haiku
paused_tree: 6d0d29f53557d4a6c63739a788d0d02871163253
run_kept: ~/.claude/foreman.lanes/T-9206
parked_tip: 968cb0bc57565f1b0be480fd864299d6b548bb80
parked_for: T-9790
---
# FIX: Smith on jarvis: 'refused' at Run.do is the top failure class since the Nov 20-21 re-measure (10-14 refusals in 10-12 of 12 scenarios on s8-060, s8-061, s8-063, s21-062, s21-064). Read the refusal reasons from the run's event logs, find which guard or Smith refusal fires on jarvis's correct edits, fix it
## Raw request
> FIX: Smith on jarvis: 'refused' at Run.do is the top failure class since the Nov 20-21 re-measure (10-14 refusals in 10-12 of 12 scenarios on s8-060, s8-061, s8-063, s21-062, s21-064). Read the refusal reasons from the run's event logs, find which guard or Smith refusal fires on jarvis's correct edits, fix it
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] refused is below 3 per run on a re-grade of s8-063 and fixed is not lower — verify with `sampo exam grade s8-063 --agent smith`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] read refusal reasons from s8-063 event logs
2. [x] fix the guard that refuses correct edits, test first
## Resume here
## Docs impact
## Verification evidence
- (step 1) `sampo exam taxonomy s8-063` → exit 0 · no_plan          0 in 0 scenarios (0%) · closed, T-1765: smith.slot, smith._plan_problem / finish_refused   0 in 0 scenarios (0%) · closed, T-2937: smith._finish (CLOSE_PROMPT) [ran] [tree 1add28cb7bfa] [world c30dcdb9a4] (2026-12-01T03:44:39Z)
- (step 2) `python3 plugin/tests/run.py test_smith_survey_actions` → exit 0 · Ran 0 tests in 15.5s (0 jobs, 14 at a time; slowest: ; cpu 11.7 s); 5 more green in the cache / OK [ran] [tree 6d0d29f53557] [world c30dcdb9a4] (2026-12-01T03:56:58Z)
- (ac 1) `sampo exam grade s8-063 --agent smith` → exit 0 · compared with run s8-061 (graded 2026-12-01T03:32): / goal: 20/48 fixed (was 15/48, rose by 5); within the spread (14); whole scenarios 0 (was 0); 8 false done (was 5) [ran] [world c30dcdb9a4] (2026-12-03T06:38:04Z)
## Log
- 2026-12-01T03:35:30Z created
- 2026-12-01T03:40:32Z planning pass: scope plugin/lib/sampo/smith.py, plugin/lib/sampo/smithbench.py
- 2026-12-01T03:40:42Z lane: ~/.claude/foreman.lanes/T-9206 on foreman/T-9206
- 2026-12-01T03:40:46Z focused
- 2026-12-01T03:40:46Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T03:44:33Z set scope=['plugin/lib/sampo/smith.py', 'plugin/lib/sampo/smithbench.py', 'plugin/tests/test_smith_survey_actions.py']
- 2026-12-01T03:44:34Z scope widened: plugin/tests/test_smith_survey_actions.py — the regression test for the survey's action list (step 2 test-first); the prompt is in smith.py, the guard stays
- 2026-12-01T03:57:27Z blocked: Fix is in and tested (test_smith_survey_actions 5/5 uncached; test_smith_look+small+survey 111 OK), plan verify passes. Not finished: acceptance criterion needs sampo exam grade s8-063 --agent smith, a jarvis re-grade of 12 scenarios that takes hours and was not run in this lane (T-6749 decision). Step 2 evidence recorded. Needs the re-grade, then task finish.
- 2026-12-03T06:31:49Z lane removed: ~/.claude/foreman.lanes/T-9206 (branch foreman/T-9206 kept: not merged)
- 2026-12-03T06:34:55Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6749 [RESEARCH M, blocked, 5 steps] Batch: RESEARCH: the exam's goal scenarios hav…; Re-measure local Smith (jarvis) on toda…; Read the local Smith re-meas…
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-12-01: [costly] T-6749: T-5384 fresh trunk re-measure not run in this lane: jarvis runs take hours and the Nov 20-21 runs predate today's trunk; graded and…
- similar past tasks were L: consider --tier L
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench.py, plugin/tests/test_core.py
