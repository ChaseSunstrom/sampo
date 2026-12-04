---
id: T-5044
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:01:17Z
updated: 2026-11-25T22:04:26Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-18T22:30:02Z
plan0_scope: []
inferred_deps: [T-4195, T-4320]
inferred_why: T-4195: named in its request; T-4320: named in its request
reviewed_tip: 7182b6770904c6d87a154e8ab343b2f4c1dc0a9e
lane_stop: merged 2026-11-21T21:03:01Z
verified: strong
---
# A paused machine stops the train and land before any merge, saying so (slice of T-4320, T-4195)
## Raw request
> A paused machine stops the train and land before any merge, saying so (slice of T-4320, T-4195)
## Interpretation
Reading 1 (chosen): when sampo is paused (ahead.paused: panicked or meta paused) the train and land refuse at entry with a clear line, like machine_stop, since pause refuses the gate runs and train.py reads the nonzero exit as a red base. Reading 2 (ruled out): make the gates run despite the pause, because the pause is the user's hold and must not be bypassed.
## Assumptions (confidence)
## Acceptance criteria
- [x] a paused machine: sampo lane train and sampo lane land refuse at once with a line saying the pause stops the gates (resume first), never 'the base is red', nothing merged or dropped — verify with `python3 plugin/tests/run.py test_train_paused`
## Non-goals
## Approach (options → choice → why)
1) use what exists: a paused_stop(p) beside machine_stop (train.py:297), called at the same two entries (train ~757 and land ~2002), reading ahead.paused; likely outcome: one refusal line, no merges. 2) do less: only reword the red-base message; fails if the train still builds trial dirs and merges before gates. 3) detect refusal text inside _base_red; fails if wording changes and it costs a full merge first. Choice 1 (90%): earliest, cheapest, mirrors T-4652.
## Risks and rollback
## Execution prompt
## Steps
1. [x] add a paused_stop(p) beside machine_stop in plugin/lib/sampo/train.py, call it at the same two entry points, test first in plugin/tests/test_train_paused.py
## Resume here
## Docs impact
none: no new module or verb; the refusal line is its own doc
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train_paused 2>&1 | tail -30` → ✗ exit 1 · Ran 5 tests in 24.8s (2 jobs, 8 at a time; slowest: PausedLand 4s, PausedTrain 4s; cpu 7.4 s; waited 15 s of 25 s wall for a slot (59%), 22 s summed over jobs) / FAILED (2 classes: test_train_paused.PausedTrain, test_train_paused.PausedLand) [ran] [tree b866906abec7] [world c30dcdb9a4] (2026-11-18T22:31:12Z)
- (ac 1) `python3 plugin/tests/run.py test_train_paused 2>&1 | tail -30` → exit 0 · Ran 5 tests in 14.8s (2 jobs, 8 at a time; slowest: PausedTrain 3s, PausedLand 1s; cpu 6.7 s) / OK [ran] [tree 63f670af166a] [world c30dcdb9a4] (2026-11-18T22:31:39Z)
- (step 1) `python3 plugin/tests/run.py test_train_paused 2>&1 | tail -30` → exit 0 · Ran 5 tests in 14.8s (2 jobs, 8 at a time; slowest: PausedTrain 3s, PausedLand 1s; cpu 6.7 s) / OK [ran] [tree 63f670af166a] [world c30dcdb9a4] (2026-11-18T22:31:39Z)
- (step 1) `python3 plugin/tests/run.py test_train_paused test_train_machine_first` → exit 0 · Ran 15 tests in 32.7s (6 jobs, 8 at a time; slowest: MachineFirst 6s, PausedTrain 3s, PausedLand 2s; cpu 12.1 s; waited 13 s of 33 s wall for a slot (38%), 47 s summed over jobs) / OK [ran] [tree 2914d9a1870a] [world c30dcdb9a4] (2026-11-18T22:32:17Z)
- (step 1) `python3 plugin/tests/run.py test_train_paused` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 8 more green in the cache / OK [ran] [tree 880291c6508f] [world c30dcdb9a4] (2026-11-18T22:51:16Z)
- (audit intent) `Read the diff and surrounding train.py, ahead.paused, core.panicked, cli pause, doctor.check_model_pins.` → Does what the task says: a paused machine is refused at entry of train(), land() and land --merged before any merge, park or gate run; message names the pause and the resume. Project pause wording fixed to say it is the user's hold. [tree 5594a56bf914] (2026-11-18T22:51:50Z)
- (audit adversary) `Traced every caller of train() and land() (lane train, lane merge via _merge_gated, land loop, land --merged, --bg) and pause flag semantics.` → No bypass found; all routes go through train/land/land_merged which check the pause. Only a pause set after entry and before one train's gates is missed. [tree 5594a56bf914] (2026-11-18T22:51:50Z)
- (audit edge) `Read ahead.paused, c.panicked, state_dir, test fixtures and land_merged's on guard.` → Fine: missing PANIC reads as not paused; tests isolated in per-test FOREMAN_HOME; a pause mid-land is caught at the next train() call. [tree 5594a56bf914] (2026-11-18T22:51:51Z)
- (audit operator) `Looked at cost, docs, event registry, changelog.` → Cost negligible (one stat and one meta read per entry); no install or default changes; no event registry. Project-pause over-blocking fixed by wording; changelog line pending. [tree 5594a56bf914] (2026-11-18T22:51:51Z)
- (audit maintainer) `Read test_train_paused.py against TrainCase and LandCase helpers.` → Eight tests fail without the change; added lane merge project-pause and machine-wide wording tests. Mid-land pause stays untested, accepted. [tree 5594a56bf914] (2026-11-18T22:51:52Z)
- (audit intent) `Read diff and train.py paused_stop with its three call sites; traced lane merge and land loop` → Refuses before any merge, park or test and never says red; also refuses under the project's own pause (low finding, pinned by tests). Every hunk serves a step. [tree 5594a56bf914] (2026-11-18T23:04:30Z)
- (audit adversary) `Checked pause sources and grepped every train, land and land_merged caller for entries that skip the check` → No bypass found; all entries go through train(). One log line per refusal, no loop. [tree 5594a56bf914] (2026-11-18T23:04:31Z)
- (audit edge) `Read panicked, set_panic, ahead.paused, spawn_land, the land loop and lock ordering` → Corrupt or missing meta reads as not paused; a race is harmless; mid-land pause is caught by the stopped path. Stale bg message and full-pass over-refusal noted as low findings. [tree 5594a56bf914] (2026-11-18T23:04:32Z)
- (audit operator) `Checked cost, defaults and docs; grepped event consumers and unattended callers` → One meta read, one stat, one log line per refusal; user sees the resume verb instead of a false red. No defaults changed. [tree 5594a56bf914] (2026-11-18T23:04:32Z)
- (audit maintainer) `Read test_train_paused.py and the case set-up with per-test FOREMAN_HOME` → Tests fail without the change and cover train, land, land --merged, lane merge, both pause kinds, a resume control. Not run by that lens. [tree 5594a56bf914] (2026-11-18T23:04:33Z)
- (audit adversary) `patch-id of the lane's own diff before and after merging trunk (git patch-id --stable)` → met: trunk merged clean and the lane's own patch is unchanged (3dae978cc59049b2af1ffb4b457923b2d3159984); its earlier fm-reviewer lenses stand [tree ad34fbe156c8] (2026-11-19T16:47:34Z)
- (ac 1) `python3 plugin/tests/run.py test_train_paused` → exit 0 · Ran 8 tests in 15.7s (2 jobs, 16 at a time; slowest: PausedLand 3s, PausedTrain 3s; cpu 11.6 s) / OK [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:17:39Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:17:39Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 319d16a32ebe] [world c30dcdb9a4] (2026-11-22T02:09:25Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7182b6770)` → as recorded before the merge, after lane tip 7182b6770 [tree 319d16a32ebe] (2026-11-22T02:09:25Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7182b6770)` → as recorded before the merge, after lane tip 7182b6770 [tree 319d16a32ebe] (2026-11-22T02:09:25Z)
## Log
- 2026-11-18T21:01:17Z created
- 2026-11-18T21:01:40Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_train_paused`
- 2026-11-18T21:53:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5044.builder.md
- 2026-11-18T21:59:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5044.builder.md
- 2026-11-18T22:30:02Z focused
- 2026-11-18T22:30:02Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-18T22:47:51Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T16:47:35Z check started on 7182b6770 (pid 875034, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5044.log)
- 2026-11-19T16:47:35Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T20:38:14Z repo-shape modules green on 7182b6770: the check runs the rest without the classes
- 2026-11-19T20:38:14Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T01:42:22Z batch check of 5 lanes was red on 7182b6770: each lane is checked alone in turn
- 2026-11-21T21:03:01Z merged worktree-wf_57f93667-017-22 in merge train
- 2026-11-21T21:17:39Z land: close refused: T-5044 not finished; failing (recorded):; final: fm prove --infra → fail install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state" # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory.; its lane is kept @ df140abd75a0 7182b6770 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:09:33Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:09:41Z done
- 2026-11-22T02:09:48Z committed 33065dfd1 (1 file)
- 2026-11-22T02:09:50Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_57f93667-017-22
- 2026-11-25T22:04:26Z not reverted: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_selfcheck.SelfCheck, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on d132b5ab9's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4601 [FIX M, done, 1 steps] FIX!: sampo pause off prints 'Pause lifted' while the project stays PAUSED: the user's… — lesson: when one state has two switches, the verb…
- T-4652 [FIX S, done, 1 steps] A merge train ran its whole base gate (about 95 minutes on 2026-11-14, five lanes) and… — lesson: A check whose result depends only on the …
- T-4767 [FIX M, done, 3 steps] Train 1115k ran 100 minutes and landed nothing: each of four lanes carried one red its… — lesson: A hold that returns None when no record e…
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
## Close fields
CHANGELOG: A paused machine now stops `sampo lane train` and `sampo lane land` at once with a line saying the pause stops the gates and to resume first, instead of running the merges and calling the base red (T-5044).
TITLE: A paused machine stops the train and land before any merge, saying so (T-5044)
LESSON: When a state refuses a step that a caller reads as a failure of the code, check that state at the caller's entry and name it, before any work runs.
NUMBERS: none: a refusal path, no metric moves
DOCS: none: no new module or verb; the refusal line is its own doc
WHY-NOT-CAUGHT: none: no test crossed the pause with the train until now; T-4652 covered only the disk.
## Measurements
none: a refusal path, no metric moves
## Why not caught
none: no test crossed the pause with the train until now; T-4652 covered only the disk.
## Lessons
- When a state refuses a step that a caller reads as a failure of the code, check that state at the caller's entry and name it, before any work runs.
## Files touched
- plugin/tests/test_train_paused.py
- plugin/lib/sampo/train.py
