---
id: T-4542
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T03:36:09Z
updated: 2026-11-14T02:42:15Z
builder_model: haiku
base: 3d341345a9b66ca9916f72371981627bb0c101d0
base_tree: cd464165402148214c4fce6f85918404cf24b75e
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-13T14:08:07Z
plan0_scope: []
builder_returned: 2026-11-13T14:29:13Z
lane_stop: merged 2026-11-13T15:10:44Z
lane_verified: d00523df1213a80fb1bbb083d3d4f44dd24853c1
inferred_deps: [T-4514]
inferred_why: T-4514: named in its request
verified: strong
unproven: [docs]
---
# FIX: three of nine lanes in one train were red only on repo-shape tests their builders…
## Raw request
> FIX: three of nine lanes in one train were red only on repo-shape tests their builders never ran (test_docs: a MASTER.md map count, a map line over 2000 characters, hooks.json's one-handler rule), which cost a 20-minute red gate and a bisect on 2026-11-12. The builder contract (after T-4514: own modules only) also names the four repo-shape modules (test_docs, test_left_out, test_rename_aliases, test_run -k EnvClassified; seconds each) as required before the report, and sampo lane accept runs them at once in the lane and refuses on red before queueing the long check
## Interpretation
Reading 1 (chosen): the repo-shape tests (map line lengths and counts, hooks.json handler rules, classified env switches, plugin ids, the fast mirror's hashes) are cheap and catch what a builder's own modules never touch, so both the builder and sampo lane accept run them early and a red one stops the lane before the long check is queued. Reading 2 (ruled out): leave them to the train's gate; that is what cost a 20-minute red gate and a bisect for three of nine lanes. Reading 3 (ruled out): have builders run the affected check again; T-4514 removed that on purpose.
## Assumptions (confidence)
## Acceptance criteria
- [x] the builder contract (fm-builder.md and lanes.contract()) names the repo-shape modules as required before the report, from one constant; sampo lane accept runs them in the lane before queueing the long check and refuses on a red one naming the failing classes; a lane whose shape modules are green goes on as before — verify with `python3 plugin/tests/run.py test_accept_shape test_lanes`
## Non-goals
No builder runs sampo check or the affected check (T-4514 stands); no new lint that copies the tests; the train's own gate is unchanged.
## Approach (options → choice → why)
1) use what exists: plugin/tests/run.py already runs named modules and the builder contract already has a tested text (test_lanes keeps fm-builder.md and lanes.contract() in step); name the shape modules in one constant (test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv), put them in the contract as required before the report, and have sampo lane accept run them first in the lane and refuse on red with the failing class names. Likely outcome: a shape red is seen in minutes in the lane that caused it; fails if: the modules wait long for a slot (T-4536 shortens that). 2) a static lint for the three rules seen (line length, map count, handler count). Likely outcome: instant; fails if: a fourth rule appears, since it copies the tests. 3) the train runs the shape modules per lane before the merged gate. Likely outcome: red lanes dropped early; fails if: the builder is gone by then, so the fix falls to the main thread as it did on 2026-11-12. 4) do less: only add the modules to the contract text. Likely outcome: most builders run them; fails if: a builder skips them, which nothing then catches before the gate. Choice 1 (85%): it reuses the runner and the tested contract, and accept is the one place every lane passes.
## Risks and rollback
Risk: accept gets slower by the shape modules' run time (minutes under load); bounded by running them as one small run. Also claude plugin validate --strict and doctor on the merged tree are not tests and stay with the train; logged on the task. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_accept_shape.py: accept in a lane with a red shape module refuses before the long check and names the classes; a green one goes on; the contract text names the modules in both places
2. [x] the constant, the contract text, and the early run in lane accept; update the map entry
## Resume here
<!-- auto -->
- 2026-11-13T14:10:39Z step 1/2: failing tests in plugin/tests/test_accept_shape.py: accept in a lane with a red shape module refuses before the long check and names the classes; a green one goes on; the contract text names the modules in both places
- git: worktree-agent-ae448f8474be5b370; 0 uncommitted
## Docs impact
docs/map/files-lib-4.md (new `_shape_run` line); plugin/agents/fm-builder.md (the contract rule)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_shape` → ✗ exit -15 · run.py: waiting for a CPU slot, 5 s [ran] [tree 693387d53a60] [world c30dcdb9a4] (2026-11-13T14:17:38Z)
- (step 1) `python3 plugin/tests/run.py test_accept_shape` → exit 0 · Ran 10 tests in 311.7s (3 jobs, 8 at a time; slowest: AcceptShape 3s, ContractShape 0s, ShapeRun 0s; cpu 7.6 s; waited 826 s for a slot) / OK [ran] [tree 693387d53a60] [world c30dcdb9a4] (2026-11-13T14:17:43Z)
- (step 2) `python3 plugin/tests/run.py test_accept_shape test_lanes test_accept_check test_builder_wide_check test_piped_gate_hint test_suite_hygiene test_selfcheck test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 757 tests in 660.0s (388 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 34s, Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, Outward.test_schedul [ran] [tree 693387d53a60] [world c30dcdb9a4] (2026-11-13T14:28:57Z)
- (audit intent) `read the builder's report for commit 5ffbf69ab against the criterion; merged trunk 3d341345a (tip 90d649366)` → the builder contract and the brief name the repo-shape modules from one constant (core.REPO_SHAPE_MODULES), and sampo lane accept runs them in the lane first and refuses a red one before the long check; a cut run is no verdict and the hold check decides [tree cd4641654021] (2026-11-13T14:37:35Z)
- (audit edge) `asked what accept does for a tree that is not Sampo's, a shape run that hits its deadline, and a green one` → a tree without plugin/tests/run.py skips the run; a cut run goes on to the long check; a green one goes on as before. The red-first run of step 1 was not observed (the edit landed before the queued test loaded), which the builder says [tree cd4641654021] (2026-11-13T14:37:35Z)
- (audit adversary) `asked what the new run costs and what it repeats` → accept now blocks for the shape run, up to 900 s, and the hold check runs the same classes again; both are captured for a follow-up, as is the second list REPO_SHAPE_CLASSES. The builder ran test_accept_shape, test_lanes, test_accept_check, test_builder_wide_check, test_piped_gate_hint, test_suite_hygiene, test_selfcheck and the six shape modules at 5ffbf69ab: 757 tests, OK [tree cd4641654021] (2026-11-13T14:37:35Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_shape test_lanes` → exit 0 · Ran 130 tests in 22.3s (120 jobs, 8 at a time; slowest: Land 7s, AcceptShape 4s, Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_proof 3s; cpu 75.5 s); 151 more green in the cache / OK [ran] [tree b056a29cebc3] [world c30dcdb9a4] (2026-11-14T02:41:28Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90d649366)` → as recorded before the merge, after lane tip 90d649366 [tree b056a29cebc3] (2026-11-14T02:41:28Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90d649366)` → as recorded before the merge, after lane tip 90d649366 [tree b056a29cebc3] (2026-11-14T02:41:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90d649366)` → as recorded before the merge, after lane tip 90d649366 [tree b056a29cebc3] (2026-11-14T02:41:28Z)
## Log
- 2026-11-13T03:36:09Z created
- 2026-11-13T06:25:30Z also from 2026-11-13: T-4525's hooks.json entry failed claude plugin validate --strict (doctor red on trunk after landing, T-4544). The pre-accept shape run includes sampo doctor's plugin validate when the lane touches plugin/hooks or the manifest; and the train's gate runs doctor on the merged tree, not only on the base
- 2026-11-13T07:42:48Z set tier=M
- 2026-11-13T07:42:54Z planned: it has criteria and steps
- 2026-11-13T14:07:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4542.builder.md
- 2026-11-13T14:08:07Z focused
- 2026-11-13T14:08:07Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-13T15:10:44Z merged worktree-agent-ae448f8474be5b370 in merge train
- 2026-11-13T15:15:15Z verified: the full suite is green on 35feb19aa, which contains d00523df1
- 2026-11-14T01:09:36Z land --merged: left active: no close fields on its brief (its builder's report had no CHANGELOG line)
- 2026-11-14T02:41:47Z done
- 2026-11-14T02:41:56Z committed 33d250bc0 (1 file)
- 2026-11-14T02:42:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae448f8474be5b370
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3963 [PERFORMANCE M, done, 3 steps] Builder lanes go red in the merge train on checks their targeted runs never touch: train… — lesson: a freshness tripwire on a slow …
- T-4279 [FIX S, done, 2 steps] A map line over 2000 characters (doctor's self-docs rule) is found only by the merge… — lesson: A rule only the merge train runs is a rule …
- T-3602 [FEATURE M, done, 4 steps] PERFORMANCE merge blame without reruns (user 2026-11-06: why rerun tests to find which… — lesson: Narrow a rerun to the failing tests o…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: `sampo lane accept` refuses a lane whose repo-shape modules are red before its long check starts, and the builder contract names those modules as required before the report (T-4542).
TITLE: FIX: a builder's repo-shape modules run before its report, and accept refuses a red lane before its long check (T-4542)
LESSON: a gate that only the train runs finds red too late; run the cheap shape checks in the lane that causes them, from one constant the builder contract and the accept both read.
NUMBERS: none: the change adds a run before each accept of a lane that is not clean; no before/after measurement was taken.
DOCS: docs/map/files-lib-4.md (new `_shape_run` line); plugin/agents/fm-builder.md (the contract rule)
WHY-NOT-CAUGHT: none for the code under test; the step 1 red run was never observed, so the earlier gate could have caught these three lanes only after the train's full run.
## Measurements
none: the change adds a run before each accept of a lane that is not clean; no before/after measurement was taken.
## Why not caught
none for the code under test; the step 1 red run was never observed, so the earlier gate could have caught these three lanes only after the train's full run.
## Lessons
- a gate that only the train runs finds red too late; run the cheap shape checks in the lane that causes them, from one constant the builder contract and the accept both read.
## Files touched
- plugin/tests/test_accept_shape.py
- plugin/lib/sampo/core.py
- plugin/agents/fm-builder.md
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-4.md
