---
id: T-4986
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T16:07:17Z
updated: 2026-11-19T16:29:18Z
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
lane_stop: merged 2026-11-19T12:23:28Z
verified: strong
unproven: [perf-typed]
lane_verified: 95f8982c46e24159d02b6fa9003e14533485d330
---
# A train's bisection finds every culprit of a red gate in one round: each failing class still red past the blamed lane is bisected on in the same round, not left to a later gate round (train 3b: one class per 40-100 min round)
## Raw request
> A train's bisection finds every culprit of a red gate in one round: each failing class still red past the blamed lane is bisected on in the same round, not left to a later gate round (train 3b: one class per 40-100 min round)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] Two lanes that each turn a different class red with no file named are both left out from one red run, with one confirm after — verify with `python3 plugin/tests/run.py test_lane_train -k test_two_ambiguous_culprits`
- [x] The train's bisection tests stay green — verify with `python3 plugin/tests/run.py test_lane_train test_train_flaky test_train_cut_gate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test: two ambiguous culprits for two classes, one red run
2. [x] bisect returns every culprit with the classes each explains; blame and dropped per lane
## Resume here
## Docs impact
none (the train's internals; CHANGELOG)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train -k test_two_ambiguous_culprits` → exit 0 · Ran 1 tests in 7.7s (1 jobs, 8 at a time; slowest: AffectedGate 5s; cpu 3.3 s) / OK [ran] [tree fd0276706342] [world c30dcdb9a4] (2026-11-18T16:11:11Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train test_train_flaky test_train_cut_gate` → exit 0 · Ran 112 tests in 134.1s (98 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 13s, Narrow.test_different_classes_red_in_successive_rounds_do_not_reach_the_cap 4s, OneId 4s; cpu 111.2 s; waited 124 s of 134 s wall for a slot (93%), 745 s summed over jobs); 4 more green in the cache / OK [ran] [tree fd0276706342] [world c30dcdb9a4] (2026-11-18T16:13:27Z)
- `python3 plugin/tests/run.py test_lane_train -k test_two_ambiguous_culprits` → ✗ exit 1 · Ran 1 tests in 4.7s (1 jobs, 8 at a time; slowest: AffectedGate 2s; cpu 4.8 s) / FAILED (1 classes: test_lane_train.AffectedGate) (start tree + this task's tests) [ran] [tree fd0276706342] [world c30dcdb9a4] (2026-11-18T16:14:18Z)
- `python3 plugin/tests/run.py test_lane_train -k test_two_ambiguous_culprits` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 8 at a time; slowest: AffectedGate 2s; cpu 2.4 s) / OK [ran] [tree fd0276706342] [world c30dcdb9a4] (2026-11-18T16:14:18Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k test_two_ambiguous_culprits -k test_a_named_culprit_and_an_ambiguous` → exit 0 · Ran 2 tests in 7.9s (2 jobs, 8 at a time; slowest: AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 6s, AffectedGate.test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run 6s; cpu 5.5 s) / OK [ran] [tree 547fb635d46f] [world c30dcdb9a4] (2026-11-18T16:17:54Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train test_train_flaky test_train_cut_gate` → exit 0 · Ran 117 tests in 170.3s (99 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s, BaseFirst 7s, OneId 6s; cpu 117.7 s; waited 150 s of 170 s wall for a slot (88%), 973 s summed over jobs) / OK [ran] [tree 547fb635d46f] [world c30dcdb9a4] (2026-11-18T16:20:46Z)
- (audit intent) `sampo:fm-reviewer on the T-4986 brief and diff, plus my check of its finding` → fixed: same-round bisection only ran when no lane was named; now the classes _blame leaves unexplained are bisected in the same round (test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run, red 3 gate runs before, 2 after); both criteria met [tree 547fb635d46f] (2026-11-18T16:21:02Z)
- (audit edge) `sampo:fm-reviewer edge lens` → accepted: a class red only with an earlier culprit and a later lane both in leaves the later lane out too (one train's wait), documented in bisect's docstring, against a whole 40-100 min round for every lane before; no-names and inconclusive probes keep one lane as before [tree 547fb635d46f] (2026-11-18T16:21:02Z)
- (audit maintainer) `sampo:fm-reviewer maintainer lens` → fixed: the two-culprit test now asserts each lane names only its own class (it caught the whole-gate failing list on the line; the line now lists the lane's own); the mixed named+ambiguous case has its own test; sampo task prove: red on the start tree [tree 547fb635d46f] (2026-11-18T16:21:02Z)
- (audit operator) `sampo:fm-reviewer operator lens` → ok: each extra culprit costs about log2(lanes) probes narrowed to its own classes, against a whole extra round; nothing per hook or per call [tree 547fb635d46f] (2026-11-18T16:21:02Z)
- (audit adversary) `sampo:fm-reviewer adversary lens` → ok: no untrusted input reaches a new sink; class names come from the gate's own failing parse and feed joinmore and _left_for [tree 547fb635d46f] (2026-11-18T16:21:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k test_two_ambiguous_culprits` → exit 0 · Ran 1 tests in 11.2s (1 jobs, 8 at a time; slowest: AffectedGate 4s; cpu 3.5 s) / OK [ran] [tree 7c0bca743c54] [world c30dcdb9a4] (2026-11-19T14:29:07Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train test_train_flaky test_train_cut_gate` → exit 0 · Ran 103 tests in 1340.5s (95 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 5s, AffectedGate.test_a_class_green_alone_bisects_with_the_whole_suite_gate 5s; cpu 121.9 s; waited 1328 s of 1341 s wall for a slot (99%), 8569 s summed over jobs); 21 more green in the cache / OK [ran] [tree 7c0bca743c54] [world c30dcdb9a4] (2026-11-19T14:29:07Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 308ab354d)` → as recorded before the merge, after lane tip 308ab354d [tree 7c0bca743c54] (2026-11-19T14:29:07Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 308ab354d)` → as recorded before the merge, after lane tip 308ab354d [tree 7c0bca743c54] (2026-11-19T14:29:07Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 308ab354d)` → as recorded before the merge, after lane tip 308ab354d [tree 7c0bca743c54] (2026-11-19T14:29:07Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 308ab354d)` → as recorded before the merge, after lane tip 308ab354d [tree 7c0bca743c54] (2026-11-19T14:29:07Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 308ab354d)` → as recorded before the merge, after lane tip 308ab354d [tree 7c0bca743c54] (2026-11-19T14:29:07Z)
## Log
- 2026-11-18T16:07:17Z created
- 2026-11-18T16:07:28Z plan (M): complete = every ambiguous culprit of one red run found in that round; each left-out lane names only the classes it turned red (so a red base puts back exactly those); no names (whole red gate) or an inconclusive probe = one bisection as today; probes run only the classes still unexplained. Approaches: (1) bisect each class alone over all lanes, k*log n probes; (2) residual: bisect the set, the classes green at the blamed prefix bisected again over the lanes after it, chosen: <= k*log n, the same probes as today for one culprit; (3) probe each lane's reach via the map, misses interactions; (4) parallel probes per class, fights the gate for slots. Chosen (2).
- 2026-11-18T16:07:32Z lane: ~/.claude/foreman.lanes/T-4986 on foreman/T-4986
- 2026-11-18T16:11:11Z start point recorded late (no focus had kept one): its diff starts at a929a82
- 2026-11-18T16:13:55Z base: set to the lane's fork point from foreman/build (the task was made before its lane, never focused, so no start commit was recorded)
- 2026-11-19T12:23:28Z merged foreman/T-4986 in merge train
- 2026-11-19T14:29:16Z done
- 2026-11-19T14:29:22Z committed 045b17dea (1 file)
- 2026-11-19T14:29:36Z lane removed: ~/.claude/foreman.lanes/T-4986
- 2026-11-19T16:29:18Z verified: the full suite is green on 787233b4a, which contains 95f8982c4
## Follow-ups captured
## Close fields
CHANGELOG: A merge train's bisection now finds every lane that turns a red gate red in the same round: the classes still green where it blamed the first lane are bisected again over the lanes after it, so two culprits cost one confirm, not two rounds, and each left-out lane names only its own classes.
TITLE: A train's bisection finds every culprit of a red gate in one round (T-4986)
LESSON: A bisection that stops at the first lane turning any failing class red finds one culprit per round; the classes green at that prefix already say where to look next.
NUMBERS: gate runs for two ambiguous culprits: 3 → 2 (test_lane_train fixture); train 3b on 2026-11-18 spent about 40-100 minutes per culprit round across 4 such rounds
DOCS: none (the train's internals; CHANGELOG)
INSIGHT: The red probe at the blamed prefix already lists which classes that lane explains; the rest are a fresh bisection over a shorter range, at no extra gate run.
DIFFERENTLY: Read the train's red events side by side (same classes red round after round) before waiting out a long train.
## Measurements
gate runs for two ambiguous culprits: 3 → 2 (test_lane_train fixture); train 3b on 2026-11-18 spent about 40-100 minutes per culprit round across 4 such rounds
## Lessons
- A bisection that stops at the first lane turning any failing class red finds one culprit per round; the classes green at that prefix already say where to look next.
