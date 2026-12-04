---
id: T-6025
type: SECURITY
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/big.py, plugin/tests/test_big_close.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py]
depends_on: [T-5968]
source: user
created: 2026-11-22T23:16:53Z
updated: 2026-11-23T00:10:30Z
asked: derived
builder_model: sonnet
base: 6f48dce33ef69ddf8267286f503e15a771410113
base_tree: 10f6cf353777e628a229ee5c52f6bbe0d5d7d28b
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-22T23:25:26Z
plan0_scope: [plugin/lib/sampo/big.py, plugin/tests/test_big_close.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py]
pilot_for: 2026-11-22T23:47:44Z
review_tree: 5fa84d8abd07
pilot_tip: 0b53a19b3d10738d82967c82ea80c67680975682
pilot_done_for: 2026-11-22T23:47:44Z
pilot_done_tip: cc29fa7ced0b637b279ddba00feee4429d6218f3
pilot_outcome: exception
builder_returned: 2026-11-22T23:47:44Z
reviewed_tip: cc29fa7ced0b637b279ddba00feee4429d6218f3
ptier: risky
ptier_why: SECURITY
accepted_tip: cc29fa7ced0b637b279ddba00feee4429d6218f3
accepted_at: 1795391392.0
lane_stop: merged 2026-11-22T23:59:16Z
verified: strong
---
# big close review gate follow-up to T-5968: a child with no lane_cut falls back to its brief base (fail open: base may sit below hand commits), and _record_lane_cut keeps the first cut forever, so a re-handed-out child counts commits from a stale cut
## Raw request
> big close review gate follow-up to T-5968: a child with no lane_cut falls back to its brief base (fail open: base may sit below hand commits), and _record_lane_cut keeps the first cut forever, so a re-handed-out child counts commits from a stale cut
## Interpretation
Three review-gate gaps left on trunk after T-5968 (merge 3df79bb25), all from automated security review: (a) big._unreviewed falls back to a child's brief base when lane_cut is missing, and that base can sit below hand commits (fail open; the docstring says such a child counts none); (b) big._record_lane_cut keeps the first cut forever, so a child handed out again counts commits from a stale cut; (c) lanes.patch_ids uses git patch-id --stable, which ignores whitespace, so a re-indented Python line keeps a reviewed stamp. Reading 1 (chosen): the whole patch-identity class: every place that decides 'this commit is the reviewed one' (patch_ids callers in big, serve, train, lanes.review_hold) uses whitespace-exact identity and a recorded, current fork point, failing closed when either is missing. Reading 2: fix only the two big.py lines; ruled out, (c) affects serve and train too.
## Assumptions (confidence)
## Acceptance criteria
- [x] a child with no recorded lane_cut counts no reviewed commits (fail closed, as big._unreviewed's docstring says); lane_cut is recorded on every hand-out (or per launch) and the close checks that no commit in cut..stamp is reachable from big/ID at hand-out unless a child accepted it; tests: legacy child without lane_cut is held; re-handed-out child with a hand commit between cuts is held — verify with `python3 plugin/tests/run.py test_big_close`
- [x] lanes.patch_ids hashes patch content verbatim (git patch-id --verbatim, failing closed where unsupported), so a whitespace-only change (Python indentation) to a reviewed commit is not carried by its review; test: re-indenting a reviewed commit's line is held — verify with `python3 plugin/tests/run.py test_lanes -k patch_ids`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: lanes.patch_ids gains --verbatim (git >= 2.34; probe once, fail closed when unsupported: no ids means nothing is carried); big._unreviewed counts none without lane_cut; _record_lane_cut overwrites on each hand-out and the close checks that no commit in cut..stamp was on big/ID at hand-out unless a child accepted it. Tests per case, and a walker over patch_ids callers asserting each passes verbatim. fails if: rebased copies of reviewed commits change whitespace (they don't: rebase keeps the patch bytes unless a conflict was resolved, which is then held, as T-5968 intends). 2) Hash diff-tree -p output with line-number headers stripped via hashlib. fails if: renames and mode changes need git's normalisation. 3) Do less: (a) and (b) only. fails if: (c) leaves the indentation bypass. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: the two big close cases and the re-indent case, red on trunk
2. [x] patch_ids --verbatim with a one-time support probe that fails closed; big._unreviewed no fallback; _record_lane_cut per hand-out with the at-hand-out reachability check
3. [x] walker test: every patch_ids caller (serve, big, train, lanes) uses the verbatim identity; run test_big_*, test_serve, test_lanes, test_train -k ReviewBeforeTrain -k EveryPathToTrunk
## Resume here
<!-- auto -->
- 2026-11-22T23:30:26Z step 1/3: test-first: the two big close cases and the re-indent case, red on trunk
- git: worktree-agent-a8ce09924e2d72060; 4 uncommitted: plugin/lib/sampo/big.py, plugin/lib/sampo/lanes.py, plugin/tests/test_big_close.py, plugin/tests/test_lanes.py
- touched since last checkpoint: .fm-scratch/probe.py, .fm-scratch/probe2.py, plugin/tests/test_big_close.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/big.py
## Docs impact
none: internal close gate; the hold messages are unchanged
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_lanes -k patch_ids 2>&1 | tail -30` → ✗ exit 1 · Ran 7 tests in 9.1s (1 jobs, 16 at a time; slowest: PatchIdentity 4s; cpu 8.1 s) / FAILED (1 classes: test_lanes.PatchIdentity) [ran] [tree 4f13dc495e08] [world c30dcdb9a4] (2026-11-22T23:28:57Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close 2>&1 | tail -40` → ✗ exit 1 · Ran 28 tests in 7.6s (22 jobs, 16 at a time; slowest: Red 2s, Green 2s, Resume 2s; cpu 23.3 s) / FAILED (4 classes: test_big_close.Stages.test_a_child_handed_out_again_counts_from_its_new_cut_not_the_first, test_big_close.Stages.test_a_child_with_no_recorded_lane_cut_counts_no_reviewed_commits, test_big_close.Stages.test_a_cut_that_cannot_be_replaced_fails_the_hand_out_instead_of_keeping_the_old_one, test_big_close.Stages.test_a_stamp_whose_line_does_not_start_at_its_cut_counts_none) [ran] [tree 4f13dc495e08] [world c30dcdb9a4] (2026-11-22T23:29:05Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close 2>&1 | tail -15` → exit 0 · Ran 26 tests in 20.7s (21 jobs, 16 at a time; slowest: Red 2s, Green 2s, Resume 2s; cpu 28.7 s; waited 7 s of 21 s wall for a slot (33%), 74 s summed over jobs); 2 more green in the cache / OK [ran] [tree a65b0f2770da] [world c30dcdb9a4] (2026-11-22T23:33:28Z)
- (step 1) `python3 plugin/tests/run.py test_big_close 2>&1 | tail -15` → exit 0 · Ran 26 tests in 20.7s (21 jobs, 16 at a time; slowest: Red 2s, Green 2s, Resume 2s; cpu 28.7 s; waited 7 s of 21 s wall for a slot (33%), 74 s summed over jobs); 2 more green in the cache / OK [ran] [tree a65b0f2770da] [world c30dcdb9a4] (2026-11-22T23:33:28Z)
- (ac 1) `python3 plugin/tests/run.py test_big_run test_big_close test_big_turn test_big_plan 2>&1 | tail -8` → exit 0 · Ran 81 tests in 30.5s (64 jobs, 16 at a time; slowest: Order 4s, Gate 4s, BigQuiet 3s; cpu 71.0 s; waited 11 s of 31 s wall for a slot (37%), 106 s summed over jobs); 62 more green in the cache / OK [ran] [tree a89f6464cd10] [world c30dcdb9a4] (2026-11-22T23:35:09Z)
- (step 2) `python3 plugin/tests/run.py test_big_run test_big_close test_big_turn test_big_plan 2>&1 | tail -8` → exit 0 · Ran 81 tests in 30.5s (64 jobs, 16 at a time; slowest: Order 4s, Gate 4s, BigQuiet 3s; cpu 71.0 s; waited 11 s of 31 s wall for a slot (37%), 106 s summed over jobs); 62 more green in the cache / OK [ran] [tree a89f6464cd10] [world c30dcdb9a4] (2026-11-22T23:35:09Z)
- (step 1) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 5.1 s); 28 more green in the cache / OK [ran] [tree a89f6464cd10] [world c30dcdb9a4] (2026-11-22T23:39:06Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k patch_ids` → exit 0 · Ran 7 tests in 6.1s (1 jobs, 16 at a time; slowest: PatchIdentity 5s; cpu 5.4 s) / OK [ran] [tree a89f6464cd10] [world c30dcdb9a4] (2026-11-22T23:39:13Z)
- (step 3) `python3 plugin/tests/run.py test_big_run test_big_turn test_lanes -k PatchIdentity` → ✗ exit 1 · run.py: no test matches test_big_run, test_big_turn with -k PatchIdentity [ran] [tree a89f6464cd10] [world c30dcdb9a4] (2026-11-22T23:39:16Z)
- `python3 plugin/tests/run.py test_big_close` → ✗ exit 1 · Ran 26 tests in 26.7s (21 jobs, 16 at a time; slowest: Red 2s, Green 2s, Resume 2s; cpu 32.6 s; waited 9 s of 27 s wall for a slot (35%), 74 s summed … hild_with_no_recorded_lane_cut_counts_no_reviewed_commits, test_big_close.Stages.test_the_work_of_an_earlier_lane_still_counts_after_the_child_is_handed_out_again, test_big_close.Stages.test_a_child_handed_out_again_counts_from_its_new_cut_not_the_first, test_big_close.Stages.test_a_stamp_whose_line_does_not_start_at_its_cut_counts_none, test_big_close.Stages.test_a_cut_that_cannot_be_replaced_fails_the_hand_out_instead_of_keeping_the_old_one) (start tree + this task's tests) [ran] [tree a89f6464cd10] [world c30dcdb9a4] (2026-11-22T23:39:51Z)
- `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 5.1 s); 28 more green in the cache / OK [ran] [tree a89f6464cd10] [world c30dcdb9a4] (2026-11-22T23:39:51Z)
- (step 3) `python3 plugin/tests/run.py test_big_run test_big_turn test_serve` → exit 0 · Ran 2 tests in 13.5s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 11.8 s); 111 more green in the cache / OK [ran] [tree a89f6464cd10] [world c30dcdb9a4] (2026-11-22T23:40:07Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 0 tests in 5.4s (0 jobs, 16 at a time; slowest: ; cpu 4.6 s); 28 more green in the cache / OK [ran] [tree a89f6464cd10] [world c30dcdb9a4] (2026-11-22T23:40:14Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k patch_ids` → exit 0 · Ran 7 tests in 6.0s (1 jobs, 16 at a time; slowest: PatchIdentity 5s; cpu 5.2 s) / OK [ran] [tree a89f6464cd10] [world c30dcdb9a4] (2026-11-22T23:40:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a89f6464cd10] (2026-11-22T23:42:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5fa84d8abd07] (2026-11-22T23:49:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5fa84d8abd07] (2026-11-22T23:49:31Z)
- (audit intent) `pilot review round 1 (sonnet, 5 lenses) + one builder fix round cc29fa7ce` → line_starts_at over-hold refuted by two new tests (clean rebase carried, changed line held); criteria met [tree 5fa84d8abd07] (2026-11-22T23:49:50Z)
- (audit edge) `pilot review round 1 (sonnet, 5 lenses) + one builder fix round cc29fa7ce` → old-git and missing-cut messages name their cause; stalled probe not cached [tree 5fa84d8abd07] (2026-11-22T23:49:50Z)
- (audit operator) `pilot review round 1 (sonnet, 5 lenses) + one builder fix round cc29fa7ce` → git<2.38 named in serve/big holds, probe cached once; double cut write removed; LANE_PRIORS 64 with fail-closed fall-off [tree 5fa84d8abd07] (2026-11-22T23:49:50Z)
- (audit maintainer) `pilot review round 1 (sonnet, 5 lenses) + one builder fix round cc29fa7ce` → tip rebind renamed, one _prior_lanes reader, Counter import at top [tree 5fa84d8abd07] (2026-11-22T23:49:50Z)
- (ac 1) `python3 plugin/tests/run.py test_big_close` → exit 0 · Ran 21 tests in 33.1s (20 jobs, 16 at a time; slowest: Stages.test_a_merge_that_adds_content_of_its_own_is_held 2s, Stages.test_a_child_handed_out_again_counts_from_its_new_cut_not_the_first 2s, Stages.test_a_commit_a_child_was_accepted_at_is_carried_into_the_close 2s; cpu 26.6 s; waited 5 s of 33 s wall for a slot (15%), 43 s summed over jobs; left free slots to others: fair share 2 s of 33 s wall); 9 more green in the cache / OK [ran] [tree 4fd247fbc68b] [world c30dcdb9a4] (2026-11-23T00:00:33Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k patch_ids` → exit 0 · Ran 8 tests in 14.8s (1 jobs, 16 at a time; slowest: PatchIdentity 10s; cpu 6.0 s) / OK [ran] [tree 4fd247fbc68b] [world c30dcdb9a4] (2026-11-23T00:00:33Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc29fa7ce)` → as recorded before the merge, after lane tip cc29fa7ce [tree 4fd247fbc68b] (2026-11-23T00:00:33Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc29fa7ce)` → as recorded before the merge, after lane tip cc29fa7ce [tree 4fd247fbc68b] (2026-11-23T00:00:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc29fa7ce)` → as recorded before the merge, after lane tip cc29fa7ce [tree 4fd247fbc68b] (2026-11-23T00:00:33Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc29fa7ce)` → as recorded before the merge, after lane tip cc29fa7ce [tree 4fd247fbc68b] (2026-11-23T00:00:33Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc29fa7ce)` → as recorded before the merge, after lane tip cc29fa7ce [tree 4fd247fbc68b] (2026-11-23T00:00:33Z)
## Log
- 2026-11-22T23:16:53Z created
- 2026-11-22T23:16:54Z set priority=urgent, depends_on=['T-5968'], scope=['plugin/lib/sampo/big.py', 'plugin/tests/test_big_close.py']
- 2026-11-22T23:24:23Z set tier=M, scope=['plugin/lib/sampo/big.py', 'plugin/tests/test_big_close.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-22T23:24:23Z automated security review (MEDIUM): patch_ids uses git patch-id --stable, which ignores whitespace; in Python an indentation change alters behaviour while keeping the reviewed stamp
- 2026-11-22T23:25:10Z set scope=['plugin/lib/sampo/big.py', 'plugin/tests/test_big_close.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py']
- 2026-11-22T23:25:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6025.builder.md
- 2026-11-22T23:25:26Z focused
- 2026-11-22T23:25:26Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-22T23:40:45Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T23:47:44Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T23:49:31Z lane pilot: fm audit run: no verdict for edge (no '## <lens>: ok | changes needed' section in its reply (ended: ...haviour. - I did not check Windows or macOS git behaviour for exit code 129. ## edge: changes needed)), maintainer (no '## <lens>: ok | changes needed' section in its reply (ended: ...ig.py` (`task
- 2026-11-22T23:59:16Z merged worktree-agent-a8ce09924e2d72060 in merge train
- 2026-11-23T00:00:44Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T00:00:52Z done
- 2026-11-23T00:00:52Z land: close commit pending
- 2026-11-23T00:10:28Z committed fe97c50ed (1 file)
- 2026-11-23T00:10:30Z land: close committed
- 2026-11-23T00:10:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8ce09924e2d72060
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- T-5716 [PERFORMANCE M, planned, 3 steps] Gate ledger: each gate's cost and catches by process tier
- research T-5472-review: Verdict:** changes needed (one silent duplicate, one silent drop, both from hand traces). [stale: plugin/lib/sampo/lanes.py, plugin/lib/sampo/map…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Close fields
CHANGELOG: A big close no longer carries a commit as reviewed by a base guess, a stale lane cut or a re-indented line: patch ids keep whitespace, every hand-out records its lane cut, and a child with no cut counts none (T-6025).
TITLE: Big close counts reviewed commits from a recorded, current cut with whitespace-exact patch ids (T-6025)
LESSON: A review gate is only as strong as its identity and its record: hash what a reviewer saw verbatim, and let a missing or stale record count nothing instead of falling back to a guess.
NUMBERS: none: a security gate fix, no metric moves
DOCS: none: internal close gate; the hold messages are unchanged
WHY-NOT-CAUGHT: T-5968's tests covered the present-cut, first-hand-out path only; no test removed the cut, re-handed-out a child, or re-indented a reviewed line (now test_big_close Stages and test_lanes PatchIdentity).
LENSES: cost: probe is 2 git spawns once per process, plus a rev-list per lane stamp at close, ×~100 agents; error: no cut, bad sha, git error or missing `--verbatim` all hold the lane (fails closed); races: the tip can move between the cut record and the brief, and then the line misses its cut and is held; test: `test_a_child_with_no_recorded_lane_cut_counts_no_reviewed_commits` (test_big_close) fails without the change; input: brief meta (`lane_cut`, `prior_lanes`) must match full-sha regexes before reaching git, and no shell is used.
## Measurements
none: a security gate fix, no metric moves
## Why not caught
T-5968's tests covered the present-cut, first-hand-out path only; no test removed the cut, re-handed-out a child, or re-indented a reviewed line (now test_big_close Stages and test_lanes PatchIdentity).
## Lessons
- A review gate is only as strong as its identity and its record: hash what a reviewer saw verbatim, and let a missing or stale record count nothing instead of falling back to a guess.
## Plan gaps
- failed first: step 3 walker test: every patch_ids caller (serve, big, train, lanes) uses the verbatim identity; run test…
## Files touched
- .fm-scratch/probe.py
- .fm-scratch/probe2.py
- plugin/tests/test_big_close.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/big.py
- plugin/lib/sampo/serve.py
