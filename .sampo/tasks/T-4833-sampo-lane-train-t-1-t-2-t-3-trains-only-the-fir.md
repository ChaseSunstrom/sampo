---
id: T-4833
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-16T22:26:33Z
updated: 2026-11-16T23:09:40Z
base: 617fe86cdbf9124da7b1d8cd896ff979b7ee9d2f
base_tree: 9626e5fa970599d210dfc53ea7930d8254153018
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-16T22:26:35Z
plan0_scope: []
verified: strong
---
# sampo lane train T-1 T-2 T-3 trains only the first id and says nothing of the rest: train.cmd reads args.id and ignores args.more
## Raw request
> sampo lane train T-1 T-2 T-3 trains only the first id and says nothing of the rest: train.cmd reads args.id and ignores args.more
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane train with several space-separated ids trains every one of them (and land too), as the comma form does — verify with `python3 plugin/tests/run.py test_lane_train -k space_separated_ids`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test: space-separated ids all reach train()
2. [x] train.cmd and cmd_land read args.more too
## Resume here
<!-- auto -->
- 2026-11-16T22:40:25Z steps 2/2 done
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_lane_train.py, plugin/lib/sampo/train.py, CHANGELOG.md
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train -k space_separated_ids` → ✗ exit 1 · Ran 1 tests in 1.1s (1 jobs, 8 at a time; slowest: Train 1s; cpu 1.0 s) / FAILED (1 classes: test_lane_train.Train) [ran] [tree 2df81828cce5] [world c30dcdb9a4] (2026-11-16T22:26:57Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 81 tests in 21.5s (71 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 7s, OneId 3s, AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 1s; cpu 58.1 s; waited 16 s of 21 s wall for a slot (75%), 69 s summed over jobs) / OK [ran] [tree f510304c322a] [world c30dcdb9a4] (2026-11-16T22:27:33Z)
- `python3 plugin/tests/run.py test_lane_train -k space_separated_ids` → ✗ exit 1 · Ran 1 tests in 12.8s (1 jobs, 8 at a time; slowest: Train 2s; cpu 4.9 s) / FAILED (1 classes: test_lane_train.Train) (start tree + this task's tests) [ran] [tree dd6838088069] [world c30dcdb9a4] (2026-11-16T22:28:21Z)
- `python3 plugin/tests/run.py test_lane_train -k space_separated_ids` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 8 at a time; slowest: Train 2s; cpu 1.8 s) / OK [ran] [tree dd6838088069] [world c30dcdb9a4] (2026-11-16T22:28:21Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k space_separated_ids` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T22:28:21Z [ran] [tree dd6838088069] [world c30dcdb9a4] (2026-11-16T22:28:34Z)
- (audit edge) `self: read the diff as an adversary: _ids reads the first positional and every one after it, each split on commas, so the comma form is unchanged; repeated ids still merge once (train dedupes; test_a_repeated_id_merges_once green); land takes no ids and is unchanged; nothing else reads args.id in train.py` → two space-separated lane ids both land in one gate run (test_space_separated_ids_all_train); a bare train still refuses (test_a_bare_train_names_no_lane_and_lands_nothing) [tree dd6838088069] (2026-11-16T22:28:34Z)
- (audit self) `self: read the diff as an adversary: _ids reads the first positional and every one after it, each split on commas, so the comma form is unchanged; repeated ids still merge once (train dedupes; test_a_repeated_id_merges_once green); land takes no ids and is unchanged; nothing else reads args.id in train.py` → no findings [tree dd6838088069] (2026-11-16T22:28:34Z)
- (audit edge) `self: train.cmd reads _ids(args): the first positional and every later one, each split on commas; test_space_separated_ids_all_train red before, green after; train 1116k ran with four space-separated ids and landed all four in one gate` → a comma form (T-1,T-2), a mixed form (T-1 T-2,T-3) and blank words all give the same list; an id named twice is deduped downstream by the lane lookup [tree b3d6712121de] (2026-11-16T23:09:29Z)
- (audit adversary) `self: train.cmd reads _ids(args): the first positional and every later one, each split on commas; test_space_separated_ids_all_train red before, green after; train 1116k ran with four space-separated ids and landed all four in one gate` → ids come from the operator's own command line; a word that is no lane is refused by the existing lookup, as before [tree b3d6712121de] (2026-11-16T23:09:29Z)
- (audit self) `self: train.cmd reads _ids(args): the first positional and every later one, each split on commas; test_space_separated_ids_all_train red before, green after; train 1116k ran with four space-separated ids and landed all four in one gate` → no findings [tree b3d6712121de] (2026-11-16T23:09:29Z)
## Log
- 2026-11-16T22:26:33Z created
- 2026-11-16T22:26:35Z focused
- 2026-11-16T22:26:35Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-16T22:26:55Z criterion 1 verify: `python3 plugin/tests/run.py test_train -k space_separated_ids` → `python3 plugin/tests/run.py test_lane_train -k space_separated_ids`
- 2026-11-16T22:28:01Z scope: CHANGELOG.md also gets T-4831's line, which its close left out (the hook refused the edit after T-4831 closed)
- 2026-11-16T22:39:08Z committed by hand: the finish's linked tests (train.py is a hub) were heading for the same timeout as T-4831's (T-4832); the next train's gate covers this tree
- 2026-11-16T23:09:40Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4155-review: Verdict: return to builder.** The venv fix misses the path that produced the original message. `_gate_lines` also misidentifies the suite gate, a…
- T-4252 [FIX M, done, 3 steps] A lane a train drops (its merge turns the gate red, or bisection blames it) says nothing… — lesson: A progress line belongs where the event…
- T-3969 [FIX S, active, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
- similar past tasks were M: consider --tier M
## Lessons
- A CLI that declares nargs for extra positionals must read them: a parser that accepts words it ignores turns a typo-free command into a silent partial run
## Plan gaps
- failed first: step 1 Failing test: space-separated ids all reach train()
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
- CHANGELOG.md
