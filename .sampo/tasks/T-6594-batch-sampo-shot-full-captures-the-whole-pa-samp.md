---
id: T-6594
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/shot.py, plugin/bin/sampo, plugin/tests/test_shot.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:22Z
updated: 2026-11-29T16:25:56Z
asked: derived
batch: [T-2896, T-3759]
planned_by: run-plan
plan_verify: [python3 -I -m pytest plugin/tests/test_shot.py -q, python3 -I -m pytest plugin/tests/test_task_show_full.py -q]
base: 0b345413b2080bb8850fc98cbfb917895be83a12
base_tree: 582e91f6e7ee6f110c978bb815c787b357763c0f
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-29T15:16:04Z
plan0_scope: [plugin/lib/sampo/shot.py, plugin/bin/sampo, plugin/tests/test_shot.py]
builder_model: haiku
review_tree: 047aeac34560
changes_asked: a078ce48b01abbe20
changes_asked_at: 2026-11-29T15:29:25Z
changes_asked_tree: b9ad19bf4940
ptier: normal
ptier_why: claimed M; 191 changed lines; no linked test for plugin/lib/sampo/cli.py
verified: strong
builder_returned: 2026-11-29T15:42:13Z
returned_tip: 9d5563fbc23218024586bcccf67a5ba7dad8e28d
pilot_for: 2026-11-29T15:42:13Z
reviewed_tip: 9d5563fbc23218024586bcccf67a5ba7dad8e28d
accepted_tip: 9d5563fbc23218024586bcccf67a5ba7dad8e28d
accepted_at: 1795967267.3
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T15:42:13Z
pilot_done_tip: 9d5563fbc23218024586bcccf67a5ba7dad8e28d
pilot_done_at: 2026-11-29T15:47:48Z
lane_stop: merged 2026-11-29T16:25:42Z
---
# Batch: Sampo shot --full captures the whole pa…; Sampo shot reports the page's console e…
## Raw request
> T-2896: FEATURE: sampo shot --full captures the whole page, so footers and long pages are checked by eye
> T-3759: FEATURE: sampo shot reports the page's console errors (and failed requests) with the screenshot, so UI checks on generated pages catch a JS error that still paints (T-3744 had to write its own headless console check)
## Interpretation
Reading 1: do T-2896, T-3759 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6594. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-2896: Sampo shot --full captures the whole page, so footers and long pages are checked by eye works — verify with `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k FullPage`
- [x] T-3759: Sampo shot reports the page's console errors (and failed requests) with the screenshot,… works — verify with `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k ConsoleErrors`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the current sampo shot path and its flags, reusing the existing browser session and output contract; fails if: shot has no hook to set full-page capture or to read page console messages, so the change becomes a rewrite. 2. do less: ship only --full (T-2896) now and defer console reporting (T-3759) to a later batch; likely outcome: T-3759 stays open and T-3744 keeps its own headless console check. 3. separate helper: add a new module that collects the full-page image and console/request errors, then call it from shot; fails if: its return shape or exit codes differ from shot's current output, so existing callers see changed behavior. Choice 1 (65%): option 1 keeps one code path and the existing output contract, so both members can share one plan. The main risk is a missing hook, which the first step checks before any edit. Verification uses stdlib unittest because python cannot import pytest here.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, CHANGELOG.md, MASTER.md, plugin/lib/sampo/control.py, plugin/lib/sampo/py.py.
## Execution prompt
## Steps
1. [x] T-2896: Sampo shot --full captures the whole page, so footers and long pages are checked by eye
2. [x] T-3759: Sampo shot reports the page's console errors (and failed requests) with the screenshot,…
## Resume here
## Docs impact
shot.py module docstring: the console note and the --json keys console and console_more; --diff help unchanged (console errors report, not a gate)
## Verification evidence
- (step 1) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k FullPage` → exit 0 · Ran 6 tests in 18.019s / OK [ran] [tree de43657f3db6] [world c30dcdb9a4] (2026-11-29T15:18:12Z)
- (step 2) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k ConsoleErrors` → exit 0 · Ran 4 tests in 6.796s / OK [ran] [tree 63998273e05b] [world c30dcdb9a4] (2026-11-29T15:21:03Z)
- (ac 1) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k FullPage` → exit 0 · Ran 6 tests in 16.696s / OK [ran] [tree 63998273e05b] [world c30dcdb9a4] (2026-11-29T15:21:28Z)
- (ac 2) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k ConsoleErrors` → exit 0 · Ran 4 tests in 6.738s / OK [ran] [tree 63998273e05b] [world c30dcdb9a4] (2026-11-29T15:21:35Z)
- (step 1) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k FullPage` → exit 0 · Ran 6 tests in 17.153s / OK [ran] [tree b9ad19bf4940] [world c30dcdb9a4] (2026-11-29T15:25:54Z)
- (step 2) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k ConsoleErrors` → exit 0 · Ran 4 tests in 7.515s / OK [ran] [tree b9ad19bf4940] [world c30dcdb9a4] (2026-11-29T15:26:02Z)
- (ac 1) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k FullPage` → exit 0 · Ran 6 tests in 17.851s / OK [ran] [tree b9ad19bf4940] [world c30dcdb9a4] (2026-11-29T15:26:21Z)
- (ac 2) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k ConsoleErrors` → exit 0 · Ran 4 tests in 7.243s / OK [ran] [tree b9ad19bf4940] [world c30dcdb9a4] (2026-11-29T15:26:29Z)
- (step 1) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k FullPage` → exit 0 · Ran 6 tests in 17.200s / OK [ran] [tree 7bf16953c58a] [world c30dcdb9a4] (2026-11-29T15:32:43Z)
- (ac 1) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k FullPage` → exit 0 · Ran 6 tests in 18.045s / OK [ran] [tree 7bf16953c58a] [world c30dcdb9a4] (2026-11-29T15:33:02Z)
- (step 2) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k ConsoleErrors` → exit 0 · Ran 5 tests in 6.601s / OK [ran] [tree 7bf16953c58a] [world c30dcdb9a4] (2026-11-29T15:33:09Z)
- (ac 2) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k ConsoleErrors` → exit 0 · Ran 5 tests in 6.547s / OK [ran] [tree 7bf16953c58a] [world c30dcdb9a4] (2026-11-29T15:33:16Z)
- (audit intent) `fm-reviewer pass (research T-6594-review)` → tmux skip removed; console is a report, not a --diff gate; steps match the request [tree 7bf16953c58a] (2026-11-29T15:33:32Z)
- (audit edge) `fm-reviewer pass (research T-6594-review)` → cap counted (console_more) and test_more_than_the_cap; dedupe on kind, text, url, line [tree 7bf16953c58a] (2026-11-29T15:33:32Z)
- (audit adversary) `fm-reviewer pass (research T-6594-review)` → page text quoted and labelled as the page's note [tree 7bf16953c58a] (2026-11-29T15:33:33Z)
- (ac 1) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k FullPage` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T15:33:02Z [ran] [tree 7bf16953c58a] [world c30dcdb9a4] (2026-11-29T15:33:58Z)
- (ac 2) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k ConsoleErrors` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T15:33:16Z [ran] [tree 7bf16953c58a] [world c30dcdb9a4] (2026-11-29T15:33:58Z)
- (ac 1) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k FullPage` → exit 0 · Ran 6 tests in 17.362s / OK [ran] [tree 047aeac34560e9602146759de656c1d31b20e556] [world c30dcdb9a4] (2026-11-29T15:42:40Z)
- (ac 2) `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k ConsoleErrors` → exit 0 · Ran 5 tests in 6.857s / OK [ran] [tree 047aeac34560e9602146759de656c1d31b20e556] [world c30dcdb9a4] (2026-11-29T15:42:40Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 047aeac34560] (2026-11-29T15:45:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 047aeac34560] (2026-11-29T15:45:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 047aeac34560] (2026-11-29T15:45:27Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 047aeac34560] (2026-11-29T15:47:33Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 047aeac34560] (2026-11-29T15:47:34Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 047aeac34560] (2026-11-29T15:47:34Z)
## Log
- 2026-11-26T01:49:22Z created
- 2026-11-29T14:45:06Z planning pass: fill refused: verify `python -m pytest -q -k 'shot and full_page'` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:15:53Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T15:15:58Z planning pass: scope plugin/lib/sampo/shot.py, plugin/bin/sampo, plugin/tests/test_shot.py
- 2026-11-29T15:16:00Z lane: ~/.claude/foreman.lanes/T-6594 on foreman/T-6594
- 2026-11-29T15:16:04Z focused
- 2026-11-29T15:16:04Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-29T15:16:16Z focused
- 2026-11-29T15:17:49Z criterion 1 verify: `python -I -m unittest tests.test_shot.ShotFullPageTest -q` → `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k FullPage`
- 2026-11-29T15:17:50Z criterion 2 verify: `python -I -m unittest tests.test_shot.ShotConsoleErrorsTest -q` → `cd plugin && python3 -I -m unittest discover -s tests -p test_shot.py -k ConsoleErrors`
- 2026-11-29T15:20:53Z set scope=['plugin/lib/sampo/shot.py', 'plugin/bin/sampo', 'plugin/tests/test_shot.py', 'plugin/lib/sampo/cli.py']
- 2026-11-29T15:20:55Z scope widened to plugin/lib/sampo/cli.py: the --diff help text must name the new console exit (T-3759, docs impact)
- 2026-11-29T15:29:43Z set scope=['plugin/lib/sampo/shot.py', 'plugin/bin/sampo', 'plugin/tests/test_shot.py']
- 2026-11-29T15:29:43Z scope: back to the planned globs; cli.py reverted: the console errors are a report, not a --diff gate, so the --diff help is unchanged
- 2026-11-29T15:34:13Z done
- 2026-11-29T15:34:27Z committed f539907852 (3 files)
- 2026-11-29T15:42:13Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T16:25:42Z merged foreman/T-6594 in merge train
- 2026-11-29T16:25:56Z lane removed: ~/.claude/foreman.lanes/T-6594
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_audit_run.py, plugin/tests/test_bench.py, plugin/tests/test_bench_family.py, plugin/tests/test_bench_ho…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/bin/sampo; re-ground the plan against them before editing
## Lessons
- T-2896 was already built by T-6029 (--full, its tests existed): check the code and the test class before writing a batch criterion; the criterion's verify named test classes that did not exist
## Files touched
- plugin/tests/test_shot.py
- plugin/lib/sampo/shot.py
- plugin/lib/sampo/cli.py
