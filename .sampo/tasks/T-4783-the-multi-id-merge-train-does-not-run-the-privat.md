---
id: T-4783
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-16T05:36:33Z
updated: 2026-11-17T08:43:09Z
builder_model: haiku
base: 3f41aee008556b6df99a429d683714196828e8c3
base_tree: c603a9855a1d89a729688516a91c0e101f78bf06
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-16T07:12:51Z
plan0_scope: []
builder_returned: 2026-11-16T07:48:08Z
lane_stop: merged 2026-11-16T09:12:10Z
verified: strong
unproven: [docs, meaning]
lane_verified: 1b25d91055414dde34ca670af8f8ac513fa6a048
---
# The multi-id merge train does not run the private-term check (T-3999) that the…
## Raw request
> SECURITY: the multi-id merge train does not run the private-term check (T-3999) that the single-lane merge runs before merging, so a lane carrying a private term (the user's domain, a login, an address) can reach the trunk through a train and only be met at ship; found by T-4756's builder reading both paths. Wanted: the train runs the same check per lane before its gate and leaves a lane out naming the file and line, never printing the term
## Interpretation
A single-lane merge (lanes.merge, lanes.py about line 3028) refuses a lane whose commits add one of the user's private terms (release._private_hits over the lane's commits and files, T-3999), so the term never reaches the trunk. The merge train of several lanes (train.py: _held, _run) does not run that check, so a lane carrying a private term lands on the trunk through a train and is met only at ship, after other commits sit on top of it (T-3999's own story: 47 commits). Found by T-4756's builder reading both paths; T-4756 makes a one-id merge a train of one that keeps the check by judging before the train. Wanted: every lane in a train gets the same check before the gate; a lane with a hit is left out with a row naming the file and line and never the term itself; the other lanes land. Reading two (ruled out): check only the merged result once; a hit then cannot be blamed on a lane without bisection, and the whole train would be refused.
## Assumptions (confidence)
## Acceptance criteria
- [x] a train of two lanes, one adding a listed private term, leaves that lane out naming file and line without the term and lands the other; a one-id merge still refuses it exactly once — verify with `python3 plugin/tests/run.py test_lane_train test_lanes`
## Non-goals
No change to what counts as a private term or where the list lives. No history rewrite. No change to ship's own check.
## Approach (options → choice → why)
1) use what exists: release._private_hits as lanes.merge calls it (same arguments: the lane's commits not on the trunk, its tip, its changed files), called per lane in train's hold step beside the guard and self-change checks, giving a left-out row with the same wording the single merge prints; likely outcome: 15 to 30 lines in train.py and a test class in test_lane_train with a fixture term list. fails if: the check reads the term list from a place the scratch tree of the train does not have (then pass the main checkout's list in). 2) Move the check into one function both paths call (lanes._private_refusal) so they cannot drift again; likely outcome: 30 to 50 lines, the single merge's test still green. fails if: T-4756's judged-tip skip makes the train skip it for a one-id merge that already ran it (wanted: run once, not twice, and never zero times: test both). 3) do less: document that ship is the backstop; likely outcome: no code. fails if: the term sits in the trunk's history and in every lane and box synced from it until someone rewrites it. Choice 2 built on 1 (85%).
## Risks and rollback
Risk: the refusal text or a test prints a real private term: tests use an invented term list only, and the row names file and line. Risk: cost per lane: report the check's time on a real lane. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing train test with an invented term list; the shared check called per lane in the hold step; one-id path runs it once; left-out wording; test_lane_train test_lanes test_land_ship green; map note in files-lib-5
## Resume here
<!-- auto -->
- 2026-11-16T07:44:36Z steps 1/1 done
- git: worktree-agent-ac0461e5cf1314f84; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/release.py, plugin/tests/test_t4783_timing.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, docs/map/files-lib-5.md
## Docs impact
docs/map/files-lib-5.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_land_ship test_land_merged` → exit 0 · Ran 151 tests in 154.9s (131 jobs, 8 at a time; slowest: DesignRace 13s, Sha.test_sha_the_ship_pushes_the_head_it_read_while_later_trains_land 10s, Merged.test_merged_closes_every_merged_lane_on_one_gate_run_when_no_pass_is_on_record 8s; cpu 104.7 s; waited 144 s of 155 s wall for a slot (93%), 955 s summed over jobs); 208 more green in the cache / OK [ran] [tree 688fb354f6cc] [world c30dcdb9a4] (2026-11-16T07:20:14Z)
- `python3 plugin/tests/run.py test_lane_train test_lanes` → ✗ exit 1 · Ran 333 tests in 47.9s (206 jobs, 8 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Train.test_probes_run_ … a_multi_id_train_is_asked_in_the_hold_step, test_lane_train.PrivateTerm.test_a_merge_commit_inside_the_lane_that_brings_the_term_leaves_it_out, test_lane_train.PrivateTerm.test_a_term_only_in_a_commit_message_leaves_the_lane_out_naming_the_commit, test_lane_train.PrivateTerm.test_an_os_error_in_the_scan_holds_the_lane_and_the_train_goes_on, test_lane_train.PrivateTerm.test_a_term_in_a_commit_the_lane_later_cleans_still_leaves_it_out, +15 more) (start tree + this task's tests) [ran] [tree 9c9940d05035] [world c30dcdb9a4] (2026-11-16T09:13:54Z)
- `python3 plugin/tests/run.py test_lane_train test_lanes` → exit 0 · Ran 135 tests in 24.6s (77 jobs, 8 at a time; slowest: DesignRace 7s, OneId 6s, PostMergeVerify 5s; cpu 60.7 s; waited 11 s of 25 s wall for a slot (45%), 31 s summed over jobs); 210 more green in the cache / OK [ran] [tree 9c9940d05035] [world c30dcdb9a4] (2026-11-16T09:13:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T09:13:54Z [ran] [tree 9c9940d05035] [world c30dcdb9a4] (2026-11-16T09:14:03Z)
- (audit intent) `self: one reviewer over three rounds, saved as T-4783-review (a failed git listing read as nothing to scan and let the lane through, in the private check and then in the guard's own file listing: both now hold the lane), approved; train 1116b's gate passed with it merged` → every lane of a merge train gets the private-term check before the gate through the one function the single merge uses; a lane with a hit is left out and the others land [tree 9c9940d05035] (2026-11-16T09:14:03Z)
- (audit adversary) `self: one reviewer over three rounds, saved as T-4783-review (a failed git listing read as nothing to scan and let the lane through, in the private check and then in the guard's own file listing: both now hold the lane), approved; train 1116b's gate passed with it merged` → the check fails closed: a nonzero git exit, a timeout, an OS error or a failed scan holds the lane; the row names commit, file and line and never the term; the event holds an exit status or class name only [tree 9c9940d05035] (2026-11-16T09:14:03Z)
- (audit edge) `self: one reviewer over three rounds, saved as T-4783-review (a failed git listing read as nothing to scan and let the lane through, in the private check and then in the guard's own file listing: both now hold the lane), approved; train 1116b's gate passed with it merged` → with no term list the train says so in one line; serve's integrate path and the pull-request path still land without this check (T-4785) [tree 9c9940d05035] (2026-11-16T09:14:03Z)
## Log
- 2026-11-16T05:36:33Z created
- 2026-11-16T07:12:31Z planned: it has criteria and steps
- 2026-11-16T07:12:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4783.builder.md
- 2026-11-16T07:12:51Z focused
- 2026-11-16T07:12:51Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-16T07:23:11Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T07:37:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T07:48:08Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T09:12:10Z merged worktree-agent-ac0461e5cf1314f84 in merge train
- 2026-11-16T09:14:13Z done
- 2026-11-16T09:17:45Z verified: the full suite is green on d2b94aeb0, which contains 1b25d9105
- 2026-11-17T08:43:09Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac0461e5cf1314f84
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4756 [FIX S, active, 1 steps] Sampo lane merge with one id does a plain merge with no gate (2026-11-15: T-4742 merged…
- research T-4756-review: Verdict: changes needed.** The tip race below lets a lane skip the guard, self-change gate, private-term check and criteria. Pin that before land…
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- decision 2026-11-07: T-3574: mirror file names holding the user's GitHub handle (T-2811, T-2846) are left as they are
- the similar finished task took 2 steps
## Close fields
CHANGELOG: The merge train runs the private-term check on every lane in its hold step, sharing one function with `sampo lane merge`, so a lane carrying a private term is left out naming commit, file and line (never the term) instead of reaching the trunk (T-4783).
TITLE: The merge train runs the private-term check per lane (T-4783)
LESSON: When a second path to the same gate is added (a train beside a single merge), move the check into one shared function and test both paths for exactly-once. A copied check drifts, and a skip flag must say what it already ran.
NUMBERS: private-term check: 0 lanes checked in a train → every lane; cost 0.12 s (6-commit, 23-file lane, invented one-term list) to 0.53 s (whole tree) (timed in a throwaway test)
DOCS: docs/map/files-lib-5.md (the one shared check and its two callers)
WHY-NOT-CAUGHT: none: T-4756 made `merge` a train of one without a test that both merge paths run the same checks; this task's `PrivateTerm` tests now fail if either path skips it.
## Measurements
lanes checked for private terms in a train: none before, every lane now; about 0.1 s per small lane with an invented one-term list
## Why not caught
the train was added beside the single merge with a copy of some checks; no test asked that both paths run the same ones, and none made a git call fail under a gate
## Lessons
- a runner that never raises turns a failure into empty output, and for a safety gate empty means nothing to judge: check the return code of every call that feeds a gate and hold on any failure
## Files touched
- plugin/tests/test_lane_train.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/tests/test_t4783_timing.py
- docs/map/files-lib-5.md
