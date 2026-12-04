---
id: T-5981
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T21:00:55Z
updated: 2026-11-22T22:28:44Z
asked: derived
builder_model: sonnet
base: 5118d749cf933dcadd87f289229a4e70ea2bba18
base_tree: c760d954188cc6dccbfa08e0d13bda8482e34a73
predict_minutes: 56
predict_attempts: 1
plan0_at: 2026-11-22T21:01:18Z
plan0_scope: []
pilot_for: 2026-11-22T22:08:44Z
review_tree: 9093cca24255
changes_asked: aa4ed5a75510465b3
changes_asked_at: 2026-11-22T21:18:40Z
changes_asked_tree: 6875496c89d4
pilot_tip: 30cbcafa0f35dd1d17c05ac85200d8c8f2df0474
pilot_done_for: 2026-11-22T22:08:44Z
reviewed_tip: 35046319789d4b5b4d350dec47c29f24e8318ff5
ptier: risky
ptier_why: sensitive: sha1(
accepted_at: 1795385333.6
lane_stop: merged 2026-11-22T22:20:17Z
lane_stop_tip: 05d291ae2477ac86e96eea976a86e231c88e683a
builder_returned: 2026-11-22T22:08:44Z
verified: strong
unproven: [docs, tui-unshot]
---
# Trunk red on test_moons_ground: T-5179 uses moonscale._kept from T-3051, which a revert removed at 10:05 while T-3051 stayed done
## Raw request
> Trunk red on test_moons_ground: T-5179 uses moonscale._kept from T-3051, which a revert removed at 10:05 while T-3051 stayed done
## Interpretation
The 14:51 live land merged T-5179 (68b096247); its criterion test_moons_ground now fails on trunk with AttributeError: moonscale has no _kept. _kept came from T-3051 (merged 4b6ce99dd), reverted by 002c17ee6 at 10:05; T-3051 still reads done, so its feature silently left trunk and a dependent landed on top. Reading 1 (chosen): find why T-3051 was reverted (verify record or bisect culprit), re-land T-3051's change with that cause fixed so T-5179's tests pass, and make a revert of a done task's merge reopen that task (status back to planned with the revert's reason) so no feature leaves trunk silently. Reading 2: revert T-5179 too; ruled out, it drops two features instead of fixing one cause.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_moons_ground passes on the lane with T-3051's change restored, the tests the 10:05 revert was for pass too, and a verify revert of a done task's merge sets that task back to planned with the reason — verify with `python3 plugin/tests/run.py test_moons_ground`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the verify run-cache records name the revert's red tests; cherry-pick T-3051's merge back onto a lane, fix the red, run test_moons_ground and the reverted run's red set; the revert path (verify bisect) calls the task reopen. fails if: the original red is flaky (then record it and re-land). 2) Port _kept alone into moonscale. fails if: T-3051's other behaviour stays lost. 3) Do less: skip test_moons_ground. fails if: trunk keeps a red. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] read the revert's verify record; re-land T-3051 fixed; reopen-on-revert test-first
## Resume here
<!-- auto -->
- 2026-11-22T21:37:48Z steps 1/1 done
- git: worktree-agent-a98c2287f7b2ff4ed; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_pm_reopen.py
- touched since last checkpoint: plugin/tests/test_pm_reopen.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py
## Docs impact
docs/map/ops-5.md (reopen on revert)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_moons_ground test_moons_scale test_genesis test_postmerge 2>&1 | tail -20` → exit 0 · Ran 451 tests in 64.1s (66 jobs, 16 at a time; slowest: ProofBeforePresentation 16s, GenerationReview 16s, GenesisSweep 12s; cpu 142.5 s; waited 37 s of 64 s wall for a slot (58%), 425 s summed over jobs; left free slots to others: a priority run 1 s of 64 s wall) / OK [ran] [tree 9f0908211d6a] [world c30dcdb9a4] (2026-11-22T21:08:10Z)
- (step 1) `python3 plugin/tests/run.py test_moons_ground test_moons_scale test_genesis test_postmerge 2>&1 | tail -20` → exit 0 · Ran 451 tests in 64.1s (66 jobs, 16 at a time; slowest: ProofBeforePresentation 16s, GenerationReview 16s, GenesisSweep 12s; cpu 142.5 s; waited 37 s of 64 s wall for a slot (58%), 425 s summed over jobs; left free slots to others: a priority run 1 s of 64 s wall) / OK [ran] [tree 9f0908211d6a] [world c30dcdb9a4] (2026-11-22T21:08:10Z)
- (step 1) `python3 plugin/tests/run.py test_pm_reopen test_moons_ground test_moons_scale` → exit 0 · Ran 0 tests in 11.8s (0 jobs, 16 at a time; slowest: ; cpu 10.7 s); 179 more green in the cache / OK [ran] [tree 6875496c89d4] [world c30dcdb9a4] (2026-11-22T21:14:53Z)
- `python3 plugin/tests/run.py test_pm_reopen` → ✗ exit 1 · Ran 9 tests in 17.7s (1 jobs, 16 at a time; slowest: PmReopen 2s; cpu 15.9 s) / FAILED (1 classes: test_pm_reopen.PmReopen) (start tree + this task's tests) [ran] [tree 6875496c89d4] [world c30dcdb9a4] (2026-11-22T21:15:26Z)
- `python3 plugin/tests/run.py test_pm_reopen` → exit 0 · Ran 0 tests in 11.2s (0 jobs, 16 at a time; slowest: ; cpu 10.1 s); 9 more green in the cache / OK [ran] [tree 6875496c89d4] [world c30dcdb9a4] (2026-11-22T21:15:26Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k PrivateTerm` → exit 0 · Ran 25 tests in 16.8s (25 jobs, 16 at a time; slowest: PrivateTerm.test_a_train_leaves_out_the_lane_that_adds_a_term_naming_file_and_line_and_lands_the_other 1s, PrivateTerm.test_a_merge_commit_inside_the_lane_that_brings_the_term_leaves_it_out 1s, PrivateTerm.test_every_lane_of_a_multi_id_train_is_asked_in_the_hold_step 1s; cpu 16.7 s; waited 14 s of 17 s wall for a slot (85%), 153 s summed over jobs) / OK [ran] [tree b4462b5bf1ec] [world c30dcdb9a4] (2026-11-22T21:28:06Z)
- (step 1) `python3 plugin/tests/run.py test_pm_reopen test_moons_ground test_moons_scale` → exit 0 · Ran 0 tests in 11.9s (0 jobs, 16 at a time; slowest: ; cpu 10.8 s); 188 more green in the cache / OK [ran] [tree b4462b5bf1ec] [world c30dcdb9a4] (2026-11-22T21:28:21Z)
- `python3 plugin/tests/run.py test_pm_reopen` → ✗ exit 1 · Ran 18 tests in 13.0s (1 jobs, 16 at a time; slowest: PmReopen 2s; cpu 11.8 s) / FAILED (1 classes: test_pm_reopen.PmReopen) (start tree + this task's tests) [ran] [tree b4462b5bf1ec] [world c30dcdb9a4] (2026-11-22T21:28:42Z)
- `python3 plugin/tests/run.py test_pm_reopen` → exit 0 · Ran 0 tests in 5.6s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 18 more green in the cache / OK [ran] [tree b4462b5bf1ec] [world c30dcdb9a4] (2026-11-22T21:28:42Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_settle test_postmerge test_big_close test_moons_ground test_moons_scale test_genesis 2>&1 | tail -25` → exit 0 · Ran 223 tests in 28.5s (25 jobs, 16 at a time; slowest: GenerationReview 14s, ProofBeforePresentation 14s, GenesisSweep 11s; cpu 103.2 s); 264 more green in the cache / OK [ran] [tree 26b251bf966f] [world c30dcdb9a4] (2026-11-22T21:40:26Z)
- `python3 plugin/tests/run.py test_pm_reopen` → ✗ exit 1 · Ran 26 tests in 45.2s (2 jobs, 16 at a time; slowest: AncestorExitCodes 8s, PmReopen 4s; cpu 24.9 s; waited 8 s of 45 s wall for a slot (18%), 8 s summed over jobs; left free slots to others: a priority run 7 s of 45 s wall) / FAILED (2 classes: test_pm_reopen.AncestorExitCodes, test_pm_reopen.PmReopen) (start tree + this task's tests) [ran] [tree 623b75b78cd6] [world c30dcdb9a4] (2026-11-22T21:49:18Z)
- `python3 plugin/tests/run.py test_pm_reopen` → exit 0 · Ran 0 tests in 10.6s (0 jobs, 16 at a time; slowest: ; cpu 9.8 s); 26 more green in the cache / OK [ran] [tree 623b75b78cd6] [world c30dcdb9a4] (2026-11-22T21:49:18Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_ground` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 8 more green in the cache / OK [ran] [tree 623b75b78cd6] [world c30dcdb9a4] (2026-11-22T21:49:25Z)
- (step 1) `python3 plugin/tests/run.py test_pm_reopen` → exit 0 · Ran 0 tests in 11.1s (0 jobs, 16 at a time; slowest: ; cpu 10.1 s); 26 more green in the cache / OK [ran] [tree 623b75b78cd6] [world c30dcdb9a4] (2026-11-22T21:49:37Z)
- (audit intent) `delta fm-reviewer (sonnet) on e1ce8a042..30cbcafa0 confirmed round-1 items 1-4,6; final fix 05d291ae2 per builder evidence: prove red->green, batches 1149/223/292 OK, PrivateTerm 25 OK` → met: a done task whose merge leaves trunk by revert, reset or re-revert is reopened on every path; git faults skip and retry [tree 623b75b78cd6] (2026-11-22T21:50:03Z)
- (audit edge) `delta review edge lens plus fix: capped sweep cursor stops before a running record's revert; sha..HEAD scan 2-15 ms vs 39-41 ms` → ok after fix; a sweep ending before a land's pm_record exists is a stated residual [tree 623b75b78cd6] (2026-11-22T21:50:03Z)
- (audit adversary) `delta review races lens plus fix: newer-record guard re-read under the project lock; AncestorExitCodes test lists every --is-ancestor site` → ok after fix: a git 124/127 is unknown, never off trunk (tests patch both) [tree 623b75b78cd6] (2026-11-22T21:50:04Z)
- (audit intent) `lead read the delta since the accepted 05d291ae2: a trunk merge plus ops-5.md line 42 split into continuation lines (MapShards); builder ran test_docs, left_out 124 OK, EnvClassified OK, moons_ground + pm_reopen 34 OK after the merge` → met: parked repo-shape red fixed, lane behaviour unchanged [tree 9093cca24255] (2026-11-22T22:08:51Z)
- (audit edge) `lead read the delta: docs-only split plus trunk merge` → ok: no code change since the reviewed tip [tree 9093cca24255] (2026-11-22T22:08:51Z)
- (audit adversary) `lead read the delta: no code change since 05d291ae2's audited fix` → ok [tree 9093cca24255] (2026-11-22T22:08:52Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_ground` → exit 0 · Ran 8 tests in 10.2s (2 jobs, 16 at a time; slowest: Cost 1s, Grade 1s; cpu 8.3 s) / OK [ran] [tree 021931f7cb52] [world c30dcdb9a4] (2026-11-22T22:20:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 350463197)` → as recorded before the merge, after lane tip 350463197 [tree 021931f7cb52] (2026-11-22T22:20:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 350463197)` → as recorded before the merge, after lane tip 350463197 [tree 021931f7cb52] (2026-11-22T22:20:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 350463197)` → as recorded before the merge, after lane tip 350463197 [tree 021931f7cb52] (2026-11-22T22:20:48Z)
## Log
- 2026-11-22T21:00:55Z created
- 2026-11-22T21:01:03Z set priority=urgent
- 2026-11-22T21:01:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5981.builder.md
- 2026-11-22T21:01:18Z focused
- 2026-11-22T21:01:18Z predicted from its closes: 56 min, 1 attempt(s)
- 2026-11-22T21:15:44Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T21:19:16Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T21:29:47Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T21:31:53Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T21:49:54Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T21:52:26Z lane pilot: pilot could not run: exit 1: sampo: T-5981: exception: fm audit run: no verdict for adversary, operator, maintainer
- 2026-11-22T22:01:45Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.MapShards)
- 2026-11-22T22:01:46Z land: parked: its merge turns the repo-shape classes red (test_docs.MapShards)
- 2026-11-22T22:08:45Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T22:11:24Z lane pilot: pilot could not run: exit 1: sampo: T-5981: exception: fm audit run: no verdict for adversary, operator
- 2026-11-22T22:20:17Z merged worktree-agent-a98c2287f7b2ff4ed in merge train
- 2026-11-22T22:21:07Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:21:14Z done
- 2026-11-22T22:21:14Z land: close commit pending
- 2026-11-22T22:28:42Z committed 723506916 (1 file)
- 2026-11-22T22:28:43Z land: close committed
- 2026-11-22T22:28:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a98c2287f7b2ff4ed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5470 [FIX M, done, 1 steps] Trunk is red after the 14:53 live land: fix forward its six red classes before the behind verify reverts the merges — lesson: union merges …
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
## Close fields
CHANGELOG: A merge taken off trunk by any revert (the verify's own, a hand revert, a sweep of verified records) sets its done task back to planned with the reason, and T-3051's moonscale._kept is back on trunk so test_moons_ground is green (T-5981).
TITLE: Re-land T-3051 and reopen a done task whose merge a revert removes (T-5981)
LESSON: A revert that leaves its task done hides the loss: every path that takes a merge off trunk must reopen the task, so later lanes never build on a feature that is gone.
NUMBERS: none: a correctness fix, no metric
DOCS: docs/map/ops-5.md (reopen on revert)
WHY-NOT-CAUGHT: none of the revert paths touched the brief's status; no test asserted a reverted merge reopens its task (now test_pm_reopen).
LENSES: cost: one `git log` per `pm_wait` plus one brief write per reopened task, ~100 agents is negligible; error: fails closed, a reopen failure logs `lane_reopen_failed` and the revert goes on; races: the reopen runs after the pm lock drops, and a re-land between check and reopen is guarded by the newer-record skip; test: `test_pm_reopen.PmReopen.test_a_verify_revert_of_a_done_tasks_merge_reopens_it_with_the_reason` fails without the change; input: shas come from the record store and `git log` output, and nothing is run through a shell.
## Measurements
none: a correctness fix, no metric
## Why not caught
none of the revert paths touched the brief's status; no test asserted a reverted merge reopens its task (now test_pm_reopen).
## Lessons
- A revert that leaves its task done hides the loss: every path that takes a merge off trunk must reopen the task, so later lanes never build on a feature that is gone.
## Files touched
- CHANGELOG.md
- docs/map/files-lib-3.md
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/rune.py
- plugin/tests/test_genesis.py
- plugin/tests/test_moons_scale.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_pm_reopen.py
- docs/map/ops-5.md
- plugin/lib/sampo/big.py
- plugin/lib/sampo/smithtui.py
- plugin/lib/sampo/cli.py
- .fm-scratch/sites.py
- .fm-scratch/timing.py
