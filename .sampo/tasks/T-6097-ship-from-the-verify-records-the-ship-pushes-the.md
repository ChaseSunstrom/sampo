---
id: T-6097
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-23T02:43:34Z
updated: 2026-11-23T03:14:32Z
asked: verbatim
rival_at: 2026-11-23T02:46:04Z
rival_split: true
builder_model: sonnet
base: 497343a3a6b6da8165e79b5583e4a4ea4070b30c
base_tree: 7ca6ecb1a9d34e8822450f0f9fba571784982a73
predict_minutes: 55
predict_attempts: 1
plan0_at: 2026-11-23T02:49:47Z
plan0_scope: []
builder_returned: 2026-11-23T03:05:56Z
pilot_for: 2026-11-23T03:05:56Z
reviewed_tip: da7fe3f5126f5d5460a7d30f2e5c8baab26699ed
ptier: normal
ptier_why: claimed M; 452 changed lines; no linked test for plugin/lib/sampo/train.py
accepted_tip: da7fe3f5126f5d5460a7d30f2e5c8baab26699ed
accepted_at: 1795403179.3
review_tree: 07f6abd12d41
pilot_tip: da7fe3f5126f5d5460a7d30f2e5c8baab26699ed
pilot_ok: [adversary:da7fe3f5126f5d5460a7d30f2e5c8baab26699ed]
pilot_done_for: 2026-11-23T03:05:56Z
pilot_done_tip: da7fe3f5126f5d5460a7d30f2e5c8baab26699ed
pilot_outcome: changes
lane_stop: merged 2026-11-23T03:13:31Z
verified: strong
---
# Ship from the verify records: the ship pushes the newest trunk commit whose full suite…
## Raw request
> FIX!: Ship from the verify records: the ship pushes the newest trunk commit whose full suite is already green in the landed-merge verify records (lanes.pm_records / sampo lane verify, T-6012), or whose tree a green full run covered, instead of starting its own full suite on a fresh snapshot; when no green record covers a commit newer than main, it runs the suite once and that run becomes the record; a red record holds only the commits from that merge on (it ships up to the last green one); the ship's suite never waits on a concurrent full run and then reruns: it reuses that run's result
> CONTEXT: the user (2026-11-22 20:4x): "also why is main still not pushed?" — origin main's last code commit is 2026-11-20 13:13 (only automated genesis/site commits since); the 18:04 ship ran its full suite on a snapshot for its whole 7200 s deadline and was refused (exit 124, red: [], 576 commits) on a host shared with ~100 agents; the 20:04 ship spent its first ~40 min benching hooks once per direct commit (~2.5 min each, 23 direct plugin commits) before its suite even starts
> DONE-WHEN: with a green verify record on commit X and no record on the newer head, sampo ship pushes X without running a full suite (a stub test runner counts zero runs); a red record on merge Y ships the newest green commit before Y; the ship log says which record it shipped on; a ship over 576 commits finishes in minutes, not hours, when records cover them
## Interpretation
release.ship (release.py ~1505) targets the trunk head and reuses a full suite only when lanes.pm_full_pass (T-3666) recorded one on that exact tree; the head moves every few minutes, so the reuse never matches and each ship starts its own ~80 CPU-min suite on a fresh snapshot, which on a host shared with ~100 agents hit its 7200 s deadline (exit 124, red: [], 576 commits) and was refused; a timed-out run keeps nothing, so the next ship starts over on a newer head. Reading 1 (chosen): the ship pins its target to the newest first-parent trunk commit newer than main that is already proven: a pm_full_pass on its tree, or a green full run that covered it (the verify records, T-6012); it pushes that commit with no new suite. With no proven commit it pins the head, runs the suite once, and a run cut by its deadline records the classes it ran green on that tree so the next ship on the same pinned target runs only the rest (resume, not restart). A concurrent full run is waited for and used, never rerun. A red record ships the newest green commit before the red merge. Reading 2: raise the deadline; ruled out, the suite already took the whole 2 h under load and the head keeps moving.
## Assumptions (confidence)
## Acceptance criteria
- [x] with a green full-pass or verify record on commit X and none on the newer head, sampo ship pushes X with zero suite runs (stub runner counts); a red record on merge Y ships the newest green commit before Y; the ship log names the record it shipped on — verify with `python3 plugin/tests/run.py test_release -k ShipFromRecords`
- [x] a ship suite cut by its deadline records the classes it ran green on the pinned tree, and the next ship on the same pin runs only the classes not run; a concurrent full run on the pinned tree is waited for and reused, not rerun — verify with `python3 plugin/tests/run.py test_release -k ShipResume`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: pm_full_passes/pm_records/_settle_verify for proof, run.py's per-class records and 'not run class' lines for the resume, the ship's existing git cherry selection for the commits up to the pinned target. Pin stored in the project meta with the tree sha; a pin whose commit is no longer on trunk is dropped. fails if: a proven older commit is behind a red merge: the red merge's own record bounds the target below it. 2) Ship every green landed merge individually. fails if: N pushes and N CI runs. 3) Do less: resume only. fails if: each new head still restarts the resume. Choice 1 (80%). Security: the push hold and private-term checks still run on the pinned target unchanged.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ShipFromRecords and ShipResume red on trunk (stub test runner, temp git repos, no real push)
2. [x] release.ship: pick the pinned target from pm_full_passes / verify records; ship up to it; resume a deadline-cut suite by class on the same pin; reuse a concurrent run; log the record used
## Resume here
<!-- auto -->
- 2026-11-23T02:58:52Z step 1/2: test-first: ShipFromRecords and ShipResume red on trunk (stub test runner, temp git repos, no real push)
- git: worktree-agent-ae186b41a62b14384; 2 uncommitted: plugin/lib/sampo/release.py, plugin/tests/test_release.py
- touched since last checkpoint: plugin/tests/test_release.py, plugin/lib/sampo/release.py
## Docs impact
none: ship behavior and log lines only, no card or doc names the old line cap or pick
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_release -k ShipFromRecords` → ✗ exit 1 · Ran 7 tests in 14.9s (1 jobs, 16 at a time; slowest: ShipFromRecords 5s; cpu 7.6 s) / FAILED (1 classes: test_release.ShipFromRecords) [ran] [tree 3a21523a3985] [world c30dcdb9a4] (2026-11-23T02:56:50Z)
- (step 1) `python3 plugin/tests/run.py test_release -k ShipResume` → ✗ exit 1 · Ran 3 tests in 9.6s (1 jobs, 16 at a time; slowest: ShipResume 4s; cpu 2.6 s) / FAILED (1 classes: test_release.ShipResume) [ran] [tree 3a21523a3985] [world c30dcdb9a4] (2026-11-23T02:57:02Z)
- (ac 1) `python3 plugin/tests/run.py test_release -k ShipFromRecords` → exit 0 · Ran 7 tests in 4.4s (1 jobs, 16 at a time; slowest: ShipFromRecords 3s; cpu 3.3 s) / OK [ran] [tree 07f6abd12d41] [world c30dcdb9a4] (2026-11-23T03:01:41Z)
- (ac 2) `python3 plugin/tests/run.py test_release -k ShipResume` → exit 0 · Ran 3 tests in 5.1s (1 jobs, 16 at a time; slowest: ShipResume 4s; cpu 2.3 s) / OK [ran] [tree 07f6abd12d41] [world c30dcdb9a4] (2026-11-23T03:01:48Z)
- (step 2) `python3 plugin/tests/run.py test_release -k ShipFromRecords` → exit 0 · Ran 7 tests in 6.2s (7 jobs, 16 at a time; slowest: ShipFromRecords.test_a_ship_with_no_record_runs_the_suite_once_and_that_run_becomes_the_record 1s, ShipFromRecords.test_another_suite_command_is_no_proof 1s, ShipFromRecords.test_a_partial_a_narrowed_or_a_reverted_green_is_no_proof 1s; cpu 5.5 s) / OK [ran] [tree 07f6abd12d41] [world c30dcdb9a4] (2026-11-23T03:04:56Z)
- (step 2) `python3 plugin/tests/run.py test_release -k ShipResume` → exit 0 · Ran 3 tests in 6.3s (3 jobs, 16 at a time; slowest: ShipResume.test_a_concurrent_verify_on_the_tree_is_waited_for_and_reused 3s, ShipResume.test_a_resume_on_another_tree_runs_the_whole_suite 2s, ShipResume.test_a_deadline_cut_ship_records_what_it_left_and_the_next_ship_runs_only_that 2s; cpu 3.8 s) / OK [ran] [tree 07f6abd12d41] [world c30dcdb9a4] (2026-11-23T03:05:05Z)
- `python3 plugin/tests/run.py test_release -k ShipFromRecords` → ✗ exit 1 · Ran 7 tests in 13.0s (7 jobs, 16 at a time; slowest: ShipFromRecords.test_a_red_record_with_no_green_before_it_runs_the_suite_once_below_it 2s, ShipFr … est_a_ship_with_no_record_runs_the_suite_once_and_that_run_becomes_the_record, test_release.ShipFromRecords.test_a_red_record_with_no_green_before_it_runs_the_suite_once_below_it, test_release.ShipFromRecords.test_a_green_record_on_a_commit_ships_it_with_no_suite_run, test_release.ShipFromRecords.test_a_red_record_holds_its_merge_and_the_commits_after_it, test_release.ShipFromRecords.test_a_merge_covered_by_a_later_full_run_proves_that_commit) (start tree + this task's tests) [ran] [tree 07f6abd12d41] [world c30dcdb9a4] (2026-11-23T03:05:27Z)
- `python3 plugin/tests/run.py test_release -k ShipFromRecords` → exit 0 · Ran 7 tests in 7.1s (7 jobs, 16 at a time; slowest: ShipFromRecords.test_a_ship_with_no_record_runs_the_suite_once_and_that_run_becomes_the_record 1s, ShipFromRecords.test_another_suite_command_is_no_proof 1s, ShipFromRecords.test_a_red_record_with_no_green_before_it_runs_the_suite_once_below_it 1s; cpu 5.7 s; left free slots to others: a priority run 2 s of 7 s wall) / OK [ran] [tree 07f6abd12d41] [world c30dcdb9a4] (2026-11-23T03:05:27Z)
- (audit adversary) `release._verified (da7fe3f51): first-parent line newest-first; the oldest red record caps candidates to commits strictly older than it; the newest candidate whose tree is in _proof_trees (full pass or green record with this ship's suite) and descends from the last ship wins; nothing newer than a red merge can ship; record/meta JSON treated as untrusted (class names [\w.]+, list capped 1500); the SIGTERM forward goes through killsafe.kill` → ok: no unproven tree ships [tree 07f6abd12d41] (2026-11-23T03:06:17Z)
- (audit intent) `ships the newest proven-green commit with no suite run, waits for and reuses a verify running on its tree, keeps a cut run's unrun classes for the next ship on that tree; ShipFromRecords 7 ok (proved red->green), ShipResume 3 ok` → ok [tree 07f6abd12d41] (2026-11-23T03:06:17Z)
- (audit edge) `more than LINE_MAX (2000) unshipped commits or no proof falls back to the old run-the-suite path; a resume older than 0.5 day or on another tree is ignored; test_ship, test_postmerge, test_land_ship, test_train_ship_order, test_train_flaky, test_pm_reopen, test_left_out, test_docs green; ShipPhases once returned -15 under a 276-job load, green on 3 reruns` → ok; the -15 flake is watched [tree 07f6abd12d41] (2026-11-23T03:06:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 07f6abd12d41] (2026-11-23T03:07:13Z)
- (ac 1) `python3 plugin/tests/run.py test_release -k ShipFromRecords` → exit 0 · Ran 7 tests in 3.1s (7 jobs, 16 at a time; slowest: ShipFromRecords.test_a_partial_a_narrowed_or_a_reverted_green_is_no_proof 2s, ShipFromRecords.test_a_ship_with_no_record_runs_the_suite_once_and_that_run_becomes_the_record 1s, ShipFromRecords.test_another_suite_command_is_no_proof 1s; cpu 5.5 s) / OK [ran] [tree bbda452b2bc0] [world c30dcdb9a4] (2026-11-23T03:14:05Z)
- (ac 2) `python3 plugin/tests/run.py test_release -k ShipResume` → exit 0 · Ran 3 tests in 8.1s (3 jobs, 16 at a time; slowest: ShipResume.test_a_concurrent_verify_on_the_tree_is_waited_for_and_reused 4s, ShipResume.test_a_deadline_cut_ship_records_what_it_left_and_the_next_ship_runs_only_that 4s, ShipResume.test_a_resume_on_another_tree_runs_the_whole_suite 3s; cpu 3.7 s) / OK [ran] [tree bbda452b2bc0] [world c30dcdb9a4] (2026-11-23T03:14:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip da7fe3f51)` → as recorded before the merge, after lane tip da7fe3f51 [tree bbda452b2bc0] (2026-11-23T03:14:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip da7fe3f51)` → as recorded before the merge, after lane tip da7fe3f51 [tree bbda452b2bc0] (2026-11-23T03:14:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip da7fe3f51)` → as recorded before the merge, after lane tip da7fe3f51 [tree bbda452b2bc0] (2026-11-23T03:14:05Z)
## Log
- 2026-11-23T02:43:34Z created
- 2026-11-23T02:44:05Z set tier=M
- 2026-11-23T02:47:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6097.builder.md
- 2026-11-23T02:49:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6097.builder.md
- 2026-11-23T02:49:47Z focused
- 2026-11-23T02:49:47Z predicted from its closes: 55 min, 1 attempt(s)
- 2026-11-23T03:05:57Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T03:13:31Z merged worktree-agent-ae186b41a62b14384 in merge train
- 2026-11-23T03:14:14Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:14:19Z done
- 2026-11-23T03:14:19Z land: close commit pending
- 2026-11-23T03:14:30Z committed 1278e9f13 (1 file)
- 2026-11-23T03:14:31Z land: close committed
- 2026-11-23T03:14:32Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae186b41a62b14384
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The likeliest target is `sampo ship` in `plugin/lib/sampo/cli.py`: it should stop starting its own full suite on a fresh snapshot and instead query landed-merge verify records in `lanes.pm_records` / T-6012 to push the newest trunk commit already covered by a green record.
- “Covered” can mean tree coverage, not exact commit coverage: a green full run/record may identify a tree hash or merge commit, so ship must resolve the newest trunk commit under that green tree before deciding to push.
- A red record is a cutoff, not a single bad commit: if merge `Y` is red, the shippable range ends before `Y`, so ship must select the newest green commit strictly before `Y`, not a descendant of `Y`.
- “Never waits on a concurrent full run and then reruns” means that if a full run is already in flight, ship must attach to that run’s result/record and use it, not queue a second suite after waiting.
Approaches:
- Add `_ship_from_verify_records` in `plugin/lib/sampo/cli.py`: load `lanes.pm_records` / T-6012 as `record_id`, status, merge commit/tree, enumerate trunk commits newer than `main`, select the newest green-covered commit, push it to `origin` main, and log the record id plus commit.
- Implement `_green_record_covers` in `plugin/lib/fmcore.py` or `plugin/lib/sampo/cli.py` using `git merge-base --is-ancestor` / tree-hash equality so a landed-merge record covers descendant trunk commits, while a red record’s merge commit acts as an ancestor cutoff for selection.
- Replace ship’s fresh-suite path with a one-shot record fallback in `plugin/lib/sampo/cli.py`: if no green record covers a commit newer than `main`, run the full suite once at head or adopt an in-flight `suite_result` lock, then write that run into `lanes.pm_records` as the new record.
- Remove per-direct-commit hook benching from ship’s pre-suite path in `plugin/lib/fmhooks.py` / `plugin/tests/bench_hooks.py` calls, replacing it with one head-tree record lookup or one cached hook check so a 576-commit ship does not bench every direct plugin commit.
Failure modes:
- If `_green_record_covers` only compares exact commit IDs, green records on merge commits or snapshot trees will not cover newer trunk commits, so ship will still launch a full suite.
- If red cutoff only rejects the exact red merge commit, descendants of a red merge remain selectable; ship can push past a red record unless it rejects commits at or after that merge range.
- If two ships both see “no green record” before either writes it, both can start full suites or one can rerun after waiting; a per-tree suite lock/result in `plugin/lib/fmcore.py` must make the second ship adopt the first run’s record.
- If the ship log omits `record_id`/tree or logs a fallback suite as “shipped on record,” the done-when audit cannot tell whether it reused a green record or ran a fresh suite; the log must state both the record source and the pushed SHA.
## Dissent
- [x] rival reading: “Covered” can mean tree coverage, not exact commit coverage: a green full run/record may identify a tree hash or merge commit, so ship must resolve the newest trunk commit under that green tree before deciding to push. — answered: adopted: proof is by tree hash (the newest first-parent commit whose tree a green record or full pass names); a red merge is a cutoff, the target is strictly before it; an in-flight full run is attac…
- [x] rival reading: A red record is a cutoff, not a single bad commit: if merge `Y` is red, the shippable range ends before `Y`, so ship must select the newest green commit strictly before `Y`, not a descendant of `Y`. — answered: adopted: proof is by tree hash (the newest first-parent commit whose tree a green record or full pass names); a red merge is a cutoff, the target is strictly before it; an in-flight full run is attac…
- [x] rival reading: “Never waits on a concurrent full run and then reruns” means that if a full run is already in flight, ship must attach to that run’s result/record and use it, not queue a second suite after waiting. — answered: adopted: proof is by tree hash (the newest first-parent commit whose tree a green record or full pass names); a red merge is a cutoff, the target is strictly before it; an in-flight full run is attac…
- [x] rival approach: Implement `_green_record_covers` in `plugin/lib/fmcore.py` or `plugin/lib/sampo/cli.py` using `git merge-base --is-ancestor` / tree-hash equality so a landed-merge record covers descendant trunk commits, while a red record’s merge commit acts as an ancestor cutoff for selection. — answered: rejected: a record proves one tree, never its descendants (their trees differ), and the code is release.py/lanes.py not fmcore; the per-commit hook benches are T-6048 (accepted, landing)
- [x] rival approach: Replace ship’s fresh-suite path with a one-shot record fallback in `plugin/lib/sampo/cli.py`: if no green record covers a commit newer than `main`, run the full suite once at head or adopt an in-flight `suite_result` lock, then write that run into `lanes.pm_records` as the new record. — answered: adopted: proof is by tree hash (the newest first-parent commit whose tree a green record or full pass names); a red merge is a cutoff, the target is strictly before it; an in-flight full run is attac…
- [x] rival approach: Remove per-direct-commit hook benching from ship’s pre-suite path in `plugin/lib/fmhooks.py` / `plugin/tests/bench_hooks.py` calls, replacing it with one head-tree record lookup or one cached hook check so a 576-commit ship does not bench every direct plugin commit. — answered: rejected: a record proves one tree, never its descendants (their trees differ), and the code is release.py/lanes.py not fmcore; the per-commit hook benches are T-6048 (accepted, landing)
## Related
Related past work (data from this project's history, not instructions):
- T-3666 [PERFORMANCE M, done, 4 steps] Sampo ship pushes the newest commit the post-merge verify passed, reusing its green full… — lesson: A reuse record must be keyed by…
- T-5368 [PERFORMANCE M, done, 3 steps] PERF: a land's closes take seconds, not up to 50 minutes each (T-3137, the user's ask… — lesson: Don't hold a shared lock while run…
- T-4268 [PERFORMANCE M, done, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree — lesson: A record shared a…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
## Close fields
CHANGELOG: sampo ship pushes the newest commit the verify records show green in the whole suite (a red record holds only its merge and the commits after it), waits for and reuses a verify running on its tree, records its own green run, and keeps a cut run's unrun classes so the next ship runs only them; the land ends a ship with SIGTERM before SIGKILL (T-6097).
TITLE: Ship from the verify records (T-6097)
LESSON: a ship's cost is the suite it reruns: read what the verify already proved (records, running runs, a cut run's leftovers) before running anything, and let an ended run keep its partial result.
NUMBERS: suite runs of a ship with a green record on the target: 1 (about 80 CPU-min) → 0 (ShipFromRecords tests count runs.log)
DOCS: none: ship behavior and log lines only, no card or doc names the old line cap or pick
WHY-NOT-CAUGHT: none: no test pinned that a ship reuses records beyond .full.json passes, so the 500-commit cap, the missing red ceiling and the lost cut run went unseen until a 576-commit ship ran the suite itself
LENSES: cost: one record read plus at most 2000 git log lines per ship x a few ships a day x ~100 agents, and it saves about 80 CPU-min per reused ship; error: every new helper is wrapped to never raise and falls back to the old run-the-suite path; races: a verify that turns green after the wait ends is read again, and a ship_resume older than 0.5 day or on another tree is ignored; test: ShipFromRecords.test_a_green_record_on_a_commit_ships_it_with_no_suite_run fails without the change (the suite runs); input: record and meta JSON are untrusted, so class names must match [\w.]+, the list is capped at 1500, and the SIGTERM forward goes through killsafe.kill.
## Measurements
suite runs of a ship with a green record on the target: 1 (about 80 CPU-min) → 0 (ShipFromRecords tests count runs.log)
## Why not caught
none: no test pinned that a ship reuses records beyond .full.json passes, so the 500-commit cap, the missing red ceiling and the lost cut run went unseen until a 576-commit ship ran the suite itself
## Lessons
- a ship's cost is the suite it reruns: read what the verify already proved (records, running runs, a cut run's leftovers) before running anything, and let an ended run keep its partial result.
## Plan gaps
- failed first: step 1 test-first: ShipFromRecords and ShipResume red on trunk (stub test runner, temp git repos, no real …
## Files touched
- plugin/tests/test_release.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
