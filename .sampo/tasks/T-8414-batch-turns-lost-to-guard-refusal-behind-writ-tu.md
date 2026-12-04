---
id: T-8414
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/loop.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/hooks.py, plugin/tests/test_turns_lost.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:48Z
updated: 2026-11-30T19:23:44Z
asked: derived
batch: [T-7343, T-7388, T-7690, T-7712, T-7878, T-8027, T-8067, T-8088]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_guard]
base: 8241f8d35dc6d2d4fa1eb3b392b426081adcb611
base_tree: 7b16c702f0d46357b7104bbc9aedae37afbac6fd
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T06:33:18Z
plan0_scope: [plugin/lib/sampo/loop.py, plugin/lib/sampo/train.py]
builder_model: haiku
review_tree: 4b545a03a6b5
changes_asked: aad11c6011cac72b4
changes_asked_at: 2026-11-30T07:51:47Z
changes_asked_tree: a0216702b029
recoveries: [run_unfinished@2026-11-30T07:33:24Z]
ptier: normal
ptier_why: claimed M; 145 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/pilotsig.py
verified: strong
pilot_for: tip:800d50cd1dde242d66ae89c47e4f68cb63ec9ca4
reviewed_tip: 800d50cd1dde242d66ae89c47e4f68cb63ec9ca4
accepted_tip: 800d50cd1dde242d66ae89c47e4f68cb63ec9ca4
accepted_at: 1796026445.9
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:800d50cd1dde242d66ae89c47e4f68cb63ec9ca4
pilot_done_tip: 800d50cd1dde242d66ae89c47e4f68cb63ec9ca4
pilot_done_at: 2026-11-30T08:14:09Z
builder_returned: 2026-11-30T08:34:06Z
returned_tip: 800d50cd1dde242d66ae89c47e4f68cb63ec9ca4
lane_stop: merged 2026-11-30T09:27:35Z
---
# Batch: Turns lost to guard_refusal behind Writ…; Turns lost to workaround_script behind …; Turns lost to guard_refusal …
## Raw request
> T-7343: Turns lost to guard_refusal behind Write: 16 in a day
> T-7388: Turns lost to workaround_script behind import: 3 in a day
> T-7690: Turns lost to guard_refusal behind 14 sampo verbs, most Write: 432 in a day
> T-7712: Turns lost to workaround_script behind 16 sampo verbs, most import: 62 in a day
> T-7878: FIX: builders hit 'Reached max turns (60)' often (pilot.log, many per day); measure where the turns go (guard refusals, unreadable briefs) and fix the causes before raising the cap.
> T-8027: Turns lost to guard_refusal behind 9 sampo verbs, most Write: 247 in a day
> T-8067: Turns lost to workaround_script behind 6 sampo verbs, most import: 50 in a day
> T-8088: Turns lost to hook_timeout behind PreToolUse: 3 in a day
## Interpretation
Reading 1: do T-7343, T-7388, T-7690, T-7712, T-7878, T-8027, T-8067, T-8088 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8414. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7343: Turns lost to guard_refusal behind Write: 16 in a day works — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T7343 2>&1 | grep -qx OK`
- [x] T-7388: Turns lost to workaround_script behind import: 3 in a day works — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T7388 2>&1 | grep -qx OK`
- [x] T-7690: Turns lost to guard_refusal behind 14 sampo verbs, most Write: 432 in a day works — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T7690 2>&1 | grep -qx OK`
- [x] T-7712: Turns lost to workaround_script behind 16 sampo verbs, most import: 62 in a day works — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T7712 2>&1 | grep -qx OK`
- [x] T-7878: Builders hit 'Reached max turns (60)' often (pilot.log, many per day); measure where the… works — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T7878 2>&1 | grep -qx OK`
- [x] T-8027: Turns lost to guard_refusal behind 9 sampo verbs, most Write: 247 in a day works — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T8027 2>&1 | grep -qx OK`
- [x] T-8067: Turns lost to workaround_script behind 6 sampo verbs, most import: 50 in a day works — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T8067 2>&1 | grep -qx OK`
- [x] T-8088: Turns lost to hook_timeout behind PreToolUse: 3 in a day works — verify with `python3 -m unittest plugin.tests.test_turns_lost -k T8088 2>&1 | grep -qx OK`
## Non-goals
## Approach (options → choice → why)
1. use what exists: measure the turn loss per cause from pilot.log, then fix guard_refusal and workaround_script causes in place and add a hook_timeout fix, fails if: the log lacks the per-cause fields; likely outcome: a small parser plus targeted fixes. 2. do less: raise nothing and only log the causes, fails if: the 60-turn limit keeps being hit; likely outcome: the symptom stays. 3. raise the max turns cap, fails if: it hides the causes and costs more per task; likely outcome: more turns burned. Choice 1 (60%): the causes are named in the brief, so fixing them is measurable against the existing log. Runner: python3 -m unittest form from the listed verify commands; plugin.tests.test_turns_lost is new and must be confirmed on the plan read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_land.py, docs/map/files-lib-6.md; past FIXes T-6768, T-6896, T-6950, T-7189, T-7195.
## Execution prompt
## Steps
1. [x] T-7343: Turns lost to guard_refusal behind Write: 16 in a day
2. [x] T-7388: Turns lost to workaround_script behind import: 3 in a day
3. [x] T-7690: Turns lost to guard_refusal behind 14 sampo verbs, most Write: 432 in a day
4. [x] T-7712: Turns lost to workaround_script behind 16 sampo verbs, most import: 62 in a day
5. [x] T-7878: Builders hit 'Reached max turns (60)' often (pilot.log, many per day); measure where the…
6. [x] T-8027: Turns lost to guard_refusal behind 9 sampo verbs, most Write: 247 in a day
7. [x] T-8067: Turns lost to workaround_script behind 6 sampo verbs, most import: 50 in a day
8. [x] T-8088: Turns lost to hook_timeout behind PreToolUse: 3 in a day
## Resume here
<!-- auto -->
- 2026-11-30T06:51:22Z steps 8/8 done
- git: foreman/T-8414; 3 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_turns_lost.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/tests/test_turns_lost.py
- failures met: pwd: [REDACTED] retrieving current directory: getcwd: cannot access parent directories: n…
## Docs impact
none: internal ledger filter and a test file; no user-facing docs change
## Verification evidence
- (step 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T7343 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.000s / OK [ran] [tree d56856915277] [world c30dcdb9a4] (2026-11-30T06:41:16Z)
- (step 2) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T7388 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.000s / OK [ran] [tree d56856915277] [world c30dcdb9a4] (2026-11-30T06:41:18Z)
- (step 3) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T7690 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.000s / OK [ran] [tree d56856915277] [world c30dcdb9a4] (2026-11-30T06:41:19Z)
- (step 4) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T7712 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.000s / OK [ran] [tree d56856915277] [world c30dcdb9a4] (2026-11-30T06:41:20Z)
- (step 5) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T7878 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.001s / OK [ran] [tree d56856915277] [world c30dcdb9a4] (2026-11-30T06:41:20Z)
- (step 6) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T8027 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.001s / OK [ran] [tree d56856915277] [world c30dcdb9a4] (2026-11-30T06:41:21Z)
- (step 7) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T8067 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.000s / OK [ran] [tree d56856915277] [world c30dcdb9a4] (2026-11-30T06:41:22Z)
- (step 8) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T8088 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.013s / OK [ran] [tree d56856915277] [world c30dcdb9a4] (2026-11-30T06:41:23Z)
- `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost 2>&1 | tail -3` → ✗ exit 1 · Ran 10 tests in 0.014s / FAILED (failures=6, errors=1) (start tree + this task's tests) [ran] [tree d56856915277] [world c30dcdb9a4] (2026-11-30T06:41:35Z)
- `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost 2>&1 | tail -3` → exit 0 · Ran 10 tests in 0.013s / OK [ran] [tree d56856915277] [world c30dcdb9a4] (2026-11-30T06:41:35Z)
- (step 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T7343 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.000s / OK [ran] [tree 4a293d967be0] [world c30dcdb9a4] (2026-11-30T06:47:18Z)
- (step 2) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T7388 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.000s / OK [ran] [tree 4a293d967be0] [world c30dcdb9a4] (2026-11-30T06:47:19Z)
- (step 3) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T7690 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.000s / OK [ran] [tree 4a293d967be0] [world c30dcdb9a4] (2026-11-30T06:47:20Z)
- (step 4) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T7712 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.000s / OK [ran] [tree 4a293d967be0] [world c30dcdb9a4] (2026-11-30T06:47:20Z)
- (step 5) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T7878 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.001s / OK [ran] [tree 4a293d967be0] [world c30dcdb9a4] (2026-11-30T06:47:21Z)
- (step 6) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T8027 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.001s / OK [ran] [tree 4a293d967be0] [world c30dcdb9a4] (2026-11-30T06:47:22Z)
- (step 7) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T8067 2>&1 | tail -3` → exit 0 · Ran 2 tests in 0.000s / OK [ran] [tree 4a293d967be0] [world c30dcdb9a4] (2026-11-30T06:47:23Z)
- (step 8) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost -k T8088 2>&1 | tail -3` → exit 0 · Ran 1 test in 0.012s / OK [ran] [tree 4a293d967be0] [world c30dcdb9a4] (2026-11-30T06:47:23Z)
- (audit intent) `sampo:fm-reviewer` → 8 turn-waste causes measured in the ledger; probe refusals (pilot-guard-probe) and Python import lines were counted as lost turns, now not. T-7878 only partly met: probe share fixed; top real cause refused_command behind check is outside this batch. [tree 4a293d967be0] (2026-11-30T06:47:42Z)
- (audit edge) `sampo:fm-reviewer` → import sampo and from fm import no longer read as verbs; a real verb after an import line still counts; hook_timeout gap uses HOOK_WATCH_S; test_guard: no new failures vs base (same pre-existing set). [tree 4a293d967be0] (2026-11-30T06:47:43Z)
- (audit adversary) `sampo:fm-reviewer` → probe skip keys on the session id string; no guard decision reads it (metric suppression only, accepted). No destructive sinks; the one rmtree targets a mkdtemp dir. [tree 4a293d967be0] (2026-11-30T06:47:43Z)
- `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost 2>&1 | tail -3` → ✗ exit 1 · Ran 11 tests in 0.016s / FAILED (failures=7, errors=1) (start tree + this task's tests) [ran] [tree 4a293d967be0] [world c30dcdb9a4] (2026-11-30T06:47:49Z)
- `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest plugin.tests.test_turns_lost 2>&1 | tail -3` → exit 0 · Ran 11 tests in 0.010s / OK [ran] [tree 4a293d967be0] [world c30dcdb9a4] (2026-11-30T06:47:49Z)
- (step 1) `python3 -m unittest plugin.tests.test_turns_lost -k T7343 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 143e43b4613f] [world c30dcdb9a4] (2026-11-30T07:36:31Z)
- (step 2) `python3 -m unittest plugin.tests.test_turns_lost -k T7388 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 143e43b4613f] [world c30dcdb9a4] (2026-11-30T07:36:32Z)
- (step 3) `python3 -m unittest plugin.tests.test_turns_lost -k T7690 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 143e43b4613f] [world c30dcdb9a4] (2026-11-30T07:36:32Z)
- (step 4) `python3 -m unittest plugin.tests.test_turns_lost -k T7712 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 143e43b4613f] [world c30dcdb9a4] (2026-11-30T07:36:33Z)
- (step 5) `python3 -m unittest plugin.tests.test_turns_lost -k T7878 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 143e43b4613f] [world c30dcdb9a4] (2026-11-30T07:36:34Z)
- (step 6) `python3 -m unittest plugin.tests.test_turns_lost -k T8027 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 143e43b4613f] [world c30dcdb9a4] (2026-11-30T07:36:34Z)
- (step 7) `python3 -m unittest plugin.tests.test_turns_lost -k T8067 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 143e43b4613f] [world c30dcdb9a4] (2026-11-30T07:36:35Z)
- (step 8) `python3 -m unittest plugin.tests.test_turns_lost -k T8088 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 143e43b4613f] [world c30dcdb9a4] (2026-11-30T07:36:36Z)
- (step 1) `python3 -m unittest plugin.tests.test_turns_lost -k T7343 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:52:16Z)
- (step 2) `python3 -m unittest plugin.tests.test_turns_lost -k T7388 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:52:17Z)
- (step 3) `python3 -m unittest plugin.tests.test_turns_lost -k T7690 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:52:18Z)
- (step 4) `python3 -m unittest plugin.tests.test_turns_lost -k T7712 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:52:18Z)
- (step 5) `python3 -m unittest plugin.tests.test_turns_lost -k T7878 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:52:19Z)
- (step 6) `python3 -m unittest plugin.tests.test_turns_lost -k T8027 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:52:19Z)
- (step 7) `python3 -m unittest plugin.tests.test_turns_lost -k T8067 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:52:20Z)
- (step 8) `python3 -m unittest plugin.tests.test_turns_lost -k T8088 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:52:21Z)
- `python3 -m unittest plugin.tests.test_turns_lost` → ✗ exit 1 · Ran 13 tests in 16.2s (4 jobs, 16 at a time; slowest: HookDeadlineCase 0s, PythonImportCase 0s, ProbeRowsCase 0s; cpu 14.9 s) / FAILED (3 classes: test_turns_lost.PythonImportCase, test_turns_lost.MaxTurnsCase, test_turns_lost.ProbeRowsCase) (start tree + this task's tests) [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:52:54Z)
- `python3 -m unittest plugin.tests.test_turns_lost` → exit 0 · Ran 13 tests in 15.0s (4 jobs, 16 at a time; slowest: PythonImportCase 0s, HookDeadlineCase 0s, MaxTurnsCase 0s; cpu 9.8 s) / OK [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:52:54Z)
- (audit intent) `sampo:fm-reviewer` → T-8088 met by pre-existing T-8246 hook code (test pins it, no diff change); T-7878 partly met: probe share removed, top real cause refused_command captured as T-8677; both stated in the lesson [tree ecd9997ff0ac] (2026-11-30T07:53:02Z)
- (audit edge) `sampo:fm-reviewer` → found sampo import sampo.json losing its verb, python3 -c 'from sampo import x' and import-newline losing theirs; fixed by narrowing TURN_WASTE_PY_IMPORT and pinned in PythonImportCase; re-traced, tests green [tree ecd9997ff0ac] (2026-11-30T07:53:02Z)
- (ac 1) `python3 -m unittest plugin.tests.test_turns_lost -k T7343 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:52:16Z [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:53:26Z)
- (ac 2) `python3 -m unittest plugin.tests.test_turns_lost -k T7388 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:52:17Z [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:53:26Z)
- (ac 3) `python3 -m unittest plugin.tests.test_turns_lost -k T7690 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:52:18Z [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:53:26Z)
- (ac 4) `python3 -m unittest plugin.tests.test_turns_lost -k T7712 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:52:18Z [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:53:26Z)
- (ac 5) `python3 -m unittest plugin.tests.test_turns_lost -k T7878 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:52:19Z [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:53:26Z)
- (ac 6) `python3 -m unittest plugin.tests.test_turns_lost -k T8027 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:52:19Z [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:53:26Z)
- (ac 7) `python3 -m unittest plugin.tests.test_turns_lost -k T8067 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:52:20Z [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:53:26Z)
- (ac 8) `python3 -m unittest plugin.tests.test_turns_lost -k T8088 2>&1 | grep -qx OK` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T07:52:21Z [ran] [tree ecd9997ff0ac] [world c30dcdb9a4] (2026-11-30T07:53:26Z)
- (audit intent) `criterion checks 8/8 pass on the lane (test_turns_lost, 13 tests; prove red->green); sampo:fm-reviewer intent and edge lenses, fixes applied; related modules: only failures are pre-existing on clean HEAD (ExceptionLines contract-time, custompanels killpg, killguard TheShape, hygiene inherited reruns)` → T-8088 is met by pre-existing T-8246 hook code; the test pins it. T-7878 is partly met: probe rows removed, top real cause refused_command captured as T-8677 [tree ecd9997ff0ac] (2026-11-30T07:53:26Z)
- (audit edge) `criterion checks 8/8 pass on the lane (test_turns_lost, 13 tests; prove red->green); sampo:fm-reviewer intent and edge lenses, fixes applied; related modules: only failures are pre-existing on clean HEAD (ExceptionLines contract-time, custompanels killpg, killguard TheShape, hygiene inherited reruns)` → sampo import X keeps its verb; from-sampo-import in one-liners and import-newline no longer name a verb; pinned in PythonImportCase [tree ecd9997ff0ac] (2026-11-30T07:53:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4b545a03a6b5] (2026-11-30T08:13:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4b545a03a6b5] (2026-11-30T08:13:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4b545a03a6b5] (2026-11-30T08:13:58Z)
- (ac 1) `python3 -m unittest plugin.tests.test_turns_lost -k T7343 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 4b545a03a6b5ced833748bf82e6f03f3afa72331] [world c30dcdb9a4] (2026-11-30T08:34:10Z)
- (ac 2) `python3 -m unittest plugin.tests.test_turns_lost -k T7388 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 4b545a03a6b5ced833748bf82e6f03f3afa72331] [world c30dcdb9a4] (2026-11-30T08:34:10Z)
- (ac 3) `python3 -m unittest plugin.tests.test_turns_lost -k T7690 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 4b545a03a6b5ced833748bf82e6f03f3afa72331] [world c30dcdb9a4] (2026-11-30T08:34:10Z)
- (ac 4) `python3 -m unittest plugin.tests.test_turns_lost -k T7712 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 4b545a03a6b5ced833748bf82e6f03f3afa72331] [world c30dcdb9a4] (2026-11-30T08:34:10Z)
- (ac 5) `python3 -m unittest plugin.tests.test_turns_lost -k T7878 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 4b545a03a6b5ced833748bf82e6f03f3afa72331] [world c30dcdb9a4] (2026-11-30T08:34:10Z)
- (ac 6) `python3 -m unittest plugin.tests.test_turns_lost -k T8027 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 4b545a03a6b5ced833748bf82e6f03f3afa72331] [world c30dcdb9a4] (2026-11-30T08:34:10Z)
- (ac 7) `python3 -m unittest plugin.tests.test_turns_lost -k T8067 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 4b545a03a6b5ced833748bf82e6f03f3afa72331] [world c30dcdb9a4] (2026-11-30T08:34:10Z)
- (ac 8) `python3 -m unittest plugin.tests.test_turns_lost -k T8088 2>&1 | grep -qx OK` → exit 0 · (no output) [ran] [tree 4b545a03a6b5ced833748bf82e6f03f3afa72331] [world c30dcdb9a4] (2026-11-30T08:34:10Z)
## Log
- 2026-11-29T23:27:48Z created
- 2026-11-30T05:37:23Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:37:47Z planning pass: scope plugin/lib/sampo/loop.py, plugin/lib/sampo/train.py
- 2026-11-30T06:33:17Z lane: ~/.claude/foreman.lanes/T-8414 on foreman/T-8414
- 2026-11-30T06:33:18Z focused
- 2026-11-30T06:33:18Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T06:33:28Z focused
- 2026-11-30T06:37:53Z set scope=['plugin/lib/sampo/loop.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_turns_lost.py']
- 2026-11-30T06:37:54Z scope widened: core.py (turn_waste_verb, log_turn_waste: the probe session and the Python import), pilotsig.py (the probe names the constant), test_turns_lost.py (new: one test per criterion). Why: the turn_waste rows come from these functions; loop.py/train.py do not write them.
- 2026-11-30T06:47:57Z follow-ups settled: f-542378e2 captured T-8677
- 2026-11-30T06:51:15Z measured: of 534 guard_refusal Write rows in 4 days, 482 were the pilot guard probe (session pilot-guard-probe, no lost turn); workaround_script import rows were Python 'from sampo import' lines; hook_timeout rows say 4.5 s from an older install, code already says HOOK_WATCH_S. T-7878 is only partly met: the top real cause, refused_command behind check, is filed as T-8677.
- 2026-11-30T07:53:42Z done
- 2026-11-30T07:53:54Z committed 800d50cd1d (4 files)
- 2026-11-30T08:34:06Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T09:27:35Z merged foreman/T-8414 in merge train
- 2026-11-30T19:23:44Z lane removed: ~/.claude/foreman.lanes/T-8414
## Follow-ups captured
- [captured T-8677] FIX: Turns lost to refused_command behind check: 361 turns in 24 h across 64 sessions (T-7878's top real cause, not in the T-8414 batch) (f-542378e2 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6746 [FIX M, planned, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- T-8294 [PERFORMANCE M, done, 2 steps] Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don… — lesson: the folder-stamp racy guard mea…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
a test per real-world shape in PythonImportCase (one-liner, sampo-import verb, newline)
## Lessons
- A Python import in a scratch script was ledgered as the sampo verb import; match the Python form by its own syntax, never by the bare word, and pin both the import and the real verb it must not hide
## Files touched
- plugin/tests/test_turns_lost.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/pilotsig.py
