---
id: T-8380
type: FIX
tier: L
status: done
priority: urgent
scope: [plugin/lib/sampo/smoke.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/board.py, plugin/lib/sampo/live.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/watch.py, plugin/tests/test_land_smoke_target.py, plugin/tests/test_plan_smoke_step.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:07Z
updated: 2026-11-30T07:07:53Z
asked: derived
batch: [T-7044, T-7910]
inferred_deps: [T-3105, T-3739]
inferred_why: T-3105: named in its request; T-3739: named in its request
planned_by: run-plan
rival_at: 2026-11-30T02:28:32Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
base: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
base_tree: 1476a7641020c2f61c33af23de8d4d5457d3bcef
predict_minutes: 68
predict_attempts: 2
plan0_at: 2026-11-30T04:37:41Z
plan0_scope: [plugin/lib/sampo/smoke.py, plugin/lib/sampo/targets.py, plugin/lib/sampo/cli.py, plugin/tests/test_smoke.py]
builder_model: haiku
review_tree: ed5f149d6731
changes_asked: ab294922108cc44ca
changes_asked_at: 2026-11-30T05:21:21Z
changes_asked_tree: 68aa2b7a13a7
ptier: risky
ptier_why: claimed L
verified: strong
builder_returned: 2026-11-30T05:37:04Z
returned_tip: cf38d17fd0565f4e6dbde0ccd513e73492653fdc
pilot_for: 2026-11-30T05:37:04Z
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-8622
deferred_tree: ed5f149d6731
reviewed_tip: fec115fe4f419a8e6800bf78857f0b025b1271d4
accepted_tip: fec115fe4f419a8e6800bf78857f0b025b1271d4
accepted_at: 1796018122.8
pilot_done_for: 2026-11-30T05:37:04Z
pilot_done_tip: fec115fe4f419a8e6800bf78857f0b025b1271d4
pilot_done_at: 2026-11-30T05:55:23Z
lane_stop: merged 2026-11-30T07:07:47Z
---
# Batch: Hand closes from an unset smoke target.…; Briefs carry a 'sampo smoke' step in re…
## Raw request
> T-7044: FIX: Hand closes from an unset smoke target. land.log has 433 'left for a hand close' lines whose recorded step evidence is 'sampo smoke' failing with 'nothing to check yet: fm smoke set ...' (this repo has no smoke target), e.g. T-3105, T-3731. A criterion that can never pass here should never reach a brief: brief_ready refuses a step verify of sampo smoke when the project has no smoke target (naming the test to use instead), and the close treats an already-recorded no-target smoke as not applicable with the reason logged, so existing lanes close in the land. DONE-WHEN: a fixture brief with a smoke step and no target is refused at brief time; a fixture lane whose only failing record is a no-target smoke closes in the land
> T-7910: FIX: briefs carry a 'sampo smoke' step in repos with no smoke target (T-3731, T-3739 fail closes with 'nothing to check yet'): the plan gate should refuse or rewrite a smoke step when fm smoke has no target, and plans should verify with a command that runs
## Interpretation
Reading 1: do T-7044, T-7910 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8380. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7044: Hand closes from an unset smoke target. land.log has 433 'left for a hand close' lines… works — verify with `python3 plugin/tests/run.py test_land -k SmokeTarget`
- [x] T-7910: Briefs carry a 'sampo smoke' step in repos with no smoke target (T-3731, T-3739 fail… works — verify with `python3 plugin/tests/run.py test_plan -k SmokeStep`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add the no-target refusal to brief_ready and the close gate beside the existing smoke check, and pin both with fixtures; fails if: a repo with a real smoke target is refused too. 2. do less: refuse the smoke step at brief time only (T-7910) and leave the 433 recorded lines alone; likely outcome: existing lanes still fail the close and the land stays blocked. 3. make a no-target smoke a recorded not-applicable result at close and also at brief time, with one shared check; fails if: the shared check hides a real smoke failure in a repo that does set a target. Choice 1 (70%): the two members name the same check, so one guard in each gate is the smallest verified change that covers both the new briefs and the old lanes.
## Risks and rollback
If the no-target check is wrong, a repo with a real smoke target gets its smoke step refused at brief time, or a real smoke failure is logged as not applicable and the close passes. To undo, revert the brief_ready refusal and the close's not-applicable branch together; the recorded land.log lines are not rewritten, so the revert leaves them as they are.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6896, T-7297, T-7702.
## Execution prompt
## Steps
1. [x] T-7044: Hand closes from an unset smoke target. land.log has 433 'left for a hand close' lines…
2. [x] T-7910: Briefs carry a 'sampo smoke' step in repos with no smoke target (T-3731, T-3739 fail…
## Resume here
<!-- auto -->
- 2026-11-30T05:20:32Z steps 2/2 done
- git: foreman/T-8380; 8 uncommitted: plugin/lib/sampo/board.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/live.py, plugin/lib/sampo/smoke.py, plugin/tests/test_land_smoke_target.py, plugin/tests/test_plan_smoke_step.py
## Docs impact
none: internal close and plan gate; no user docs describe the smoke step
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_land -k SmokeTarget` → exit 0 · Ran 3 tests in 5.0s (1 jobs, 16 at a time; slowest: SmokeTarget 4s; cpu 3.9 s) / OK [ran] [tree 50a2456a8b02] [world c30dcdb9a4] (2026-11-30T04:42:26Z)
- (step 2) `python3 plugin/tests/run.py test_plan -k SmokeStep` → exit 0 · Ran 5 tests in 2.2s (1 jobs, 16 at a time; slowest: SmokeStep 1s; cpu 1.8 s) / OK [ran] [tree 50a2456a8b02] [world c30dcdb9a4] (2026-11-30T04:42:29Z)
- `python3 plugin/tests/run.py test_plan_smoke_step test_land_smoke_target` → ✗ exit 1 · Ran 8 tests in 62.4s (2 jobs, 16 at a time; slowest: SmokeTarget 4s, SmokeStep 1s; cpu 11.6 s; waited 42 s of 62 s wall for a slot (67%), 62 s summed over jobs) / FAILED (2 classes: test_plan_smoke_step.SmokeStep, test_land_smoke_target.SmokeTarget) (start tree + this task's tests) [ran] [tree 50a2456a8b02] [world c30dcdb9a4] (2026-11-30T04:46:16Z)
- `python3 plugin/tests/run.py test_plan_smoke_step test_land_smoke_target` → exit 0 · Ran 8 tests in 26.9s (2 jobs, 16 at a time; slowest: SmokeTarget 4s, SmokeStep 1s; cpu 22.4 s; waited 6 s of 27 s wall for a slot (24%), 6 s summed over jobs; left free slots to others: a priority run 1 s of 27 s wall) / OK [ran] [tree 50a2456a8b02] [world c30dcdb9a4] (2026-11-30T04:46:16Z)
- (audit intent) `sampo:fm-reviewer pass on audit brief` → MEDIUM: a plain smoke step was accepted against T-7910. Fixed: _smoke_gaps refuses plain smoke steps too; test_a_step_that_runs_sampo_smoke_with_no_target_is_refused_too. Decision reversed in fm decide. [tree 68aa2b7a13a7] (2026-11-30T04:52:51Z)
- (audit adversary) `sampo:fm-reviewer pass on audit brief` → HIGH: the no-target excuse was computed before infra, migration and data finals were appended, so a no-target smoke --run could excuse a red infra check. Fixed: na computed after the appends; test_a_red_infra_or_migration_check_beside_a_no_target_smoke_run_is_never_excused. [tree 68aa2b7a13a7] (2026-11-30T04:52:52Z)
- (audit edge) `sampo:fm-reviewer pass on audit brief` → MEDIUM: stage and next_action read planning-free ready without the project root, while focus refuses. Fixed: root threaded through stage/next_action and the board, live, hooks and state callers. [tree 68aa2b7a13a7] (2026-11-30T04:52:52Z)
- (audit operator) `sampo:fm-reviewer pass on audit brief` → ok: no material finding on the red path. NUMBERS recorded: the excuse runs only on a red close, one regex and one meta read. [tree 68aa2b7a13a7] (2026-11-30T04:52:53Z)
- (audit maintainer) `sampo:fm-reviewer pass on audit brief` → LOW: 'not applicable here: final None' label, fixed to name the run; LOW: sampo smoke off counted as a check, fixed by excluding off in the regex. [tree 68aa2b7a13a7] (2026-11-30T04:52:53Z)
- (ac 1) `python3 plugin/tests/run.py test_land -k SmokeTarget` → exit 0 · Ran 5 tests in 5.6s (1 jobs, 16 at a time; slowest: SmokeTarget 4s; cpu 4.2 s) / OK [ran] [tree 68aa2b7a13a7] [world c30dcdb9a4] (2026-11-30T05:18:16Z)
- (ac 2) `python3 plugin/tests/run.py test_plan -k SmokeStep` → exit 0 · Ran 7 tests in 2.8s (1 jobs, 16 at a time; slowest: SmokeStep 1s; cpu 2.0 s) / OK [ran] [tree 68aa2b7a13a7] [world c30dcdb9a4] (2026-11-30T05:18:20Z)
- (audit intent) `fm-reviewer` → MEDIUM stage callers without root skipped the smoke gate: fixed (watch, serve, live, hooks, cli). Criterion wording and the land: captured T-8595 [tree 1b83c384284d] (2026-11-30T05:32:10Z)
- (audit adversary) `/security-review` → no verified finding: is_check fullmatch, set/off excluded, unset fails closed, excuse needs NO_TARGET output on every red record [tree 1b83c384284d] (2026-11-30T05:32:12Z)
- (audit edge) `fm-reviewer` → MEDIUM fail-open root=None: callers fixed; default kept, captured T-8593 [tree 1b83c384284d] (2026-11-30T05:32:12Z)
- (audit operator) `fm-reviewer` → LOW _agent_line reads the smoke target per hook call only with a smoke step: no-target brief has no read; NUMBERS recorded [tree 1b83c384284d] (2026-11-30T05:32:13Z)
- (audit maintainer) `fm-reviewer` → LOW no test asserts production callers pass root: captured T-8593 [tree 1b83c384284d] (2026-11-30T05:32:13Z)
- (ac 1) `python3 plugin/tests/run.py test_land -k SmokeTarget` → exit 0 · Ran 5 tests in 5.8s (1 jobs, 16 at a time; slowest: SmokeTarget 4s; cpu 4.4 s) / OK [ran] [tree 1b83c384284d] [world c30dcdb9a4] (2026-11-30T05:34:41Z)
- (ac 2) `python3 plugin/tests/run.py test_plan -k SmokeStep` → exit 0 · Ran 7 tests in 3.2s (1 jobs, 16 at a time; slowest: SmokeStep 1s; cpu 2.0 s) / OK [ran] [tree 1b83c384284d] [world c30dcdb9a4] (2026-11-30T05:34:41Z)
- (ac 1) `python3 plugin/tests/run.py test_land -k SmokeTarget` → exit 0 · Ran 5 tests in 10.0s (1 jobs, 16 at a time; slowest: SmokeTarget 5s; cpu 4.2 s) / OK [ran] [tree 5677d5db5fe8dd4b3ee5151832dd7766b12fd40c] [world c30dcdb9a4] (2026-11-30T05:37:28Z)
- (ac 2) `python3 plugin/tests/run.py test_plan -k SmokeStep` → exit 0 · Ran 7 tests in 10.5s (1 jobs, 16 at a time; slowest: SmokeStep 1s; cpu 2.0 s; waited 8 s of 11 s wall for a slot (75%), 8 s summed over jobs) / OK [ran] [tree 5677d5db5fe8dd4b3ee5151832dd7766b12fd40c] [world c30dcdb9a4] (2026-11-30T05:37:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5677d5db5fe8] (2026-11-30T05:46:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5677d5db5fe8] (2026-11-30T05:46:20Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5677d5db5fe8] (2026-11-30T05:46:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5677d5db5fe8] (2026-11-30T05:50:50Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5677d5db5fe8] (2026-11-30T05:50:51Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5677d5db5fe8] (2026-11-30T05:50:51Z)
- (ac 1) `python3 plugin/tests/run.py test_land -k SmokeTarget` → exit 0 · Ran 7 tests in 80.0s (1 jobs, 16 at a time; slowest: SmokeTarget 44s; cpu 15.7 s; waited 20 s of 80 s wall for a slot (25%), 20 s summed over jobs) / OK [ran] [tree ed5f149d6731fd0f51828f1eb9ef7d54cf674ce2] [world c30dcdb9a4] (2026-11-30T05:52:36Z)
- (ac 2) `python3 plugin/tests/run.py test_plan -k SmokeStep` → exit 0 · Ran 7 tests in 33.6s (1 jobs, 16 at a time; slowest: SmokeStep 8s; cpu 9.1 s) / OK [ran] [tree ed5f149d6731fd0f51828f1eb9ef7d54cf674ce2] [world c30dcdb9a4] (2026-11-30T05:52:36Z)
- (ac 1) `python3 plugin/tests/run.py test_land -k SmokeTarget` → exit 0 · Ran 7 tests in 53.2s (1 jobs, 16 at a time; slowest: SmokeTarget 22s; cpu 15.0 s; waited 20 s of 53 s wall for a slot (38%), 20 s summed over jobs) / OK [ran] [tree ed5f149d6731fd0f51828f1eb9ef7d54cf674ce2] [world c30dcdb9a4] (2026-11-30T05:52:52Z)
- (ac 2) `python3 plugin/tests/run.py test_plan -k SmokeStep` → exit 0 · Ran 7 tests in 39.7s (1 jobs, 16 at a time; slowest: SmokeStep 5s; cpu 9.1 s; waited 20 s of 40 s wall for a slot (50%), 20 s summed over jobs) / OK [ran] [tree ed5f149d6731fd0f51828f1eb9ef7d54cf674ce2] [world c30dcdb9a4] (2026-11-30T05:52:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ed5f149d6731] (2026-11-30T05:53:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ed5f149d6731] (2026-11-30T05:53:20Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ed5f149d6731] (2026-11-30T05:53:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ed5f149d6731] (2026-11-30T05:53:21Z)
- (audit intent) `fm audit run (findings deferred to T-8622)` → ok [tree ed5f149d6731] (2026-11-30T05:53:21Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree ed5f149d6731] (2026-11-30T05:54:27Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree ed5f149d6731] (2026-11-30T05:54:27Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree ed5f149d6731] (2026-11-30T05:54:29Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree ed5f149d6731] (2026-11-30T05:54:30Z)
- (audit intent) `fm audit run (findings deferred to T-8622)` → ok [tree ed5f149d6731] (2026-11-30T05:54:30Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree ed5f149d6731] (2026-11-30T05:55:13Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree ed5f149d6731] (2026-11-30T05:55:14Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree ed5f149d6731] (2026-11-30T05:55:14Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree ed5f149d6731] (2026-11-30T05:55:15Z)
- (audit intent) `fm audit run (findings deferred to T-8622)` → ok [tree ed5f149d6731] (2026-11-30T05:55:16Z)
## Log
- 2026-11-29T23:27:07Z created
- 2026-11-30T02:26:22Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-30T03:37:31Z planning pass: wrote dissent from one model call
- 2026-11-30T03:37:58Z planning pass: scope plugin/lib/sampo/smoke.py, plugin/lib/sampo/targets.py, plugin/lib/sampo/cli.py, plugin/tests/test_smoke.py
- 2026-11-30T04:37:39Z lane: ~/.claude/foreman.lanes/T-8380 on foreman/T-8380
- 2026-11-30T04:37:41Z focused
- 2026-11-30T04:37:41Z predicted from its closes: 68 min, 2 attempt(s)
- 2026-11-30T04:37:54Z focused
- 2026-11-30T04:40:18Z scope widened: core.py (plan gap), test_land_smoke_target.py and test_plan_smoke_step.py (the verify commands' modules)
- 2026-11-30T04:40:20Z set scope=['plugin/lib/sampo/smoke.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_land_smoke_target.py', 'plugin/tests/test_plan_smoke_step.py']
- 2026-11-30T04:46:25Z scope: plugin/lib/sampo/core.py, cli.py, smoke.py and the two new test files are the T-7044/T-7910 change; no edits outside them
- 2026-11-30T04:50:47Z set scope=['plugin/lib/sampo/smoke.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/board.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_land_smoke_target.py', 'plugin/tests/test_plan_smoke_step.py']
- 2026-11-30T04:50:47Z scope: board.py, live.py, hooks.py pass the project root to stage() and next_action() so a no-target smoke step reads planning, not ready (review edge finding)
- 2026-11-30T05:23:08Z set scope=['plugin/lib/sampo/smoke.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/board.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/watch.py', 'plugin/tests/test_land_smoke_target.py', 'plugin/tests/test_plan_smoke_step.py']
- 2026-11-30T05:23:09Z scope: serve.py and watch.py pass the project root to stage/next_action like the other callers (reviewer MEDIUM: a root-less caller skipped the smoke gate)
- 2026-11-30T05:34:24Z surface waived: board.py and live.py change one call each (stage(..., root=p.root)); no rendered output changes; test_live is green apart from the pre-existing land-shape test, and test_board's Bigs tests fail identically on the base commit
- 2026-11-30T05:35:12Z done
- 2026-11-30T05:35:28Z committed adfeebf952 (11 files)
- 2026-11-30T05:37:04Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T07:07:47Z merged foreman/T-8380 in merge train
- 2026-11-30T07:07:53Z lane removed: ~/.claude/foreman.lanes/T-8380
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Both tickets describe one fix with two halves: (a) the brief-time gate (`brief_ready`, likely in `plugin/lib/sampo/lanes.py` or `core.py`) refuses a step whose verify is `sampo smoke` when `fm smoke` has no target configured, naming a runnable test command instead; (b) the land/close path treats an…
- T-7910's narrower reading: only the plan gate changes, either refusing or *rewriting* the smoke step to a command that runs, e.g. the repo's `python3 plugin/tests/run.py` gate. No retroactive close behaviour.
- A broader reading: "no smoke target" detection becomes a shared predicate (the same config `fm smoke set` writes, read via `plugin/lib/fmcli.py`). Any criterion that can never pass in this repo is classified as not-applicable, not only smoke.
- Least likely: make `sampo smoke` itself exit 0 / "skipped" when unset. This would fix both paths at once but hide misconfiguration.
Approaches:
- Add one helper, e.g. `smoke_target_configured(project)`, reading the same store `fm smoke set` writes. Call it in `brief_ready` to reject steps whose verify command parses to `sampo smoke`. The refusal message names a concrete fallback taken from the project's gates or test runner (`plugin/tests/ru…
- Rewrite instead of refuse at brief time (T-7910's option): substitute the step's verify with the project's test command and log the substitution. This is riskier because it silently changes the criterion. Prefer refusal as T-7044 specifies.
- Fixtures: put a brief with a smoke step in a no-target fixture project under `plugin/tests/` and assert `brief_ready` refuses it. Add a lane fixture whose only failing record is a no-target smoke and assert the land closes it with the logged reason. Optionally add a replay check via `fm replay` ove…
Failure modes:
- The close path keys on whether the smoke target is unset *now* rather than on the recorded evidence. A lane whose smoke genuinely failed against a target that was later unset would then close wrongly. The other way round, matching only on the "nothing to check yet" string breaks if the message word…
- `brief_ready` detects `sampo smoke` by naive substring, which misses `fm smoke`, wrapped commands, or `sampo smoke --foo`, or wrongly flags unrelated text. Parse the verify command's argv instead.
- The N/A treatment applies when other steps also failed, so lanes close with real failures. It must apply only when the no-target smoke is the *only* failing record, per DONE-WHEN.
- The suggested replacement test in the refusal names a command that doesn't exist in the target project. Example: it hardcodes `plugin/tests/run.py` for foreign repos instead of deriving it from that project's gates or config.
## Dissent
- [x] rival reading: Both tickets describe one fix with two halves: (a) the brief-time gate (`brief_ready`, likely in `plugin/lib/sampo/lanes.py` or `core.py`) refuses a step whose verify is `sampo smoke` when `fm smoke` has no target configured, naming a runnable test command instead; (b) the land/close path treats an… — answered: adopted: the two members name one check, so one guard at brief time and one at close covers both the new briefs and the 433 recorded lines. Rival: Both tickets describe one fix with two halves: (a) t…
- [x] rival reading: T-7910's narrower reading: only the plan gate changes, either refusing or *rewriting* the smoke step to a command that runs, e.g. the repo's `python3 plugin/tests/run.py` gate. No retroactive close behaviour. — answered: rejected: the close path must also handle the 433 recorded lines, so brief-time refusal alone leaves the land blocked. Rival: T-7910's narrower reading: only the plan gate changes, either refusing or…
- [x] rival reading: A broader reading: "no smoke target" detection becomes a shared predicate (the same config `fm smoke set` writes, read via `plugin/lib/fmcli.py`). Any criterion that can never pass in this repo is classified as not-applicable, not only smoke. — answered: rejected: widening to any never-passing criterion is scope creep beyond the two smoke tickets. Rival: A broader reading: "no smoke target" detection becomes a shared predicate (the same config `fm sm…
- [x] rival reading: Least likely: make `sampo smoke` itself exit 0 / "skipped" when unset. This would fix both paths at once but hide misconfiguration. — answered: rejected: making `sampo smoke` exit 0 when unset would hide real misconfiguration in every repo. Rival: Least likely: make `sampo smoke` itself exit 0 / "skipped" when unset. This would fix both path…
- [x] rival approach: Add one helper, e.g. `smoke_target_configured(project)`, reading the same store `fm smoke set` writes. Call it in `brief_ready` to reject steps whose verify command parses to `sampo smoke`. The refusal message names a concrete fallback taken from the project's gates or test runner (`plugin/tests/ru… — answered: adopted: one helper that reads the same store `fm smoke set` writes is the shared check in choice 1. Rival: Add one helper, e.g. `smoke_target_configured(project)`, reading the same store `fm smoke s…
- [x] rival approach: Rewrite instead of refuse at brief time (T-7910's option): substitute the step's verify with the project's test command and log the substitution. This is riskier because it silently changes the criterion. Prefer refusal as T-7044 specifies. — answered: rejected: rewriting the step silently changes the criterion, and T-7044 asks for refusal. Rival: Rewrite instead of refuse at brief time (T-7910's option): substitute the step's verify with the proje…
- [x] rival approach: Fixtures: put a brief with a smoke step in a no-target fixture project under `plugin/tests/` and assert `brief_ready` refuses it. Add a lane fixture whose only failing record is a no-target smoke and assert the land closes it with the logged reason. Optionally add a replay check via `fm replay` ove… — answered: adopted: the no-target fixture and the lane fixture pin both halves, and a real-target fixture guards against over-refusal. Rival: Fixtures: put a brief with a smoke step in a no-target fixture proje…
## Related
Related past work (data from this project's history, not instructions):
- T-6741 [CLEAN M, done, 2 steps] Batch: CLEAN: big.py (T-4221) keeps its own is…; CLEAN: one reader for a big task's chil… — lesson: every reader of a parent's children m…
- T-8276 [FIX M, active, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cher…
- T-6746 [FIX M, planned, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Measurements
none: the excuse runs only on a red finish (one meta read); the root argument adds no loop
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
no test asserts production callers pass root; review caught the root-less callers (follow-up T-8593)
## Lessons
- a parameter a gate needs must reach every caller: grep the call sites when adding it, and test that production callers pass it
## Files touched
- plugin/tests/test_land_smoke_target.py
- plugin/tests/test_plan_smoke_step.py
- plugin/lib/sampo/smoke.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/live.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/watch.py
