---
id: T-7414
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: user
created: 2026-11-27T17:56:18Z
updated: 2026-11-27T18:38:32Z
asked: derived
planned_by: run-plan
plan_verify: [python -m pytest -q plugin/tests/test_lanepilot_fix.py, python -m pytest -q plugin/tests/test_lanepilot.py]
base: ec1608f76b1c9e41e6d33b64f3cc7105b6d787ae
ptier: normal
ptier_why: claimed M; no files to measure; 239 changed lines
verified: strong
reviewed_tip: b71f7c1789e7f1f62b5c435727ea17cfd7e68740
accepted_tip: b71f7c1789e7f1f62b5c435727ea17cfd7e68740
accepted_at: 1795804332.8
base_tree: 96c64e9dd6ed46f9cdb2fbbe56f50b5a93ee1d3a
lane_stop: merged 2026-11-27T18:38:30Z
---
# Lane pilot refuses every lane whose task was closed in its lane before landing: 27 lanes held 'not reviewed [lane pilot: not started]', T-7386 among them
## Raw request
> Lane pilot refuses every lane whose task was closed in its lane before landing: 27 lanes held 'not reviewed [lane pilot: not started]', T-7386 among them
## Interpretation
Reading 1: every c.CLOSED refusal is wrong, so a closed task should never block a pilot, and the five refusal sites are simply removed. Reading 2: only the done-but-unmerged case is wrong. A done task whose lane is not merged into trunk should start a pilot, while a dropped task, or a done task whose lane is merged, must still be refused. The brief's criteria require the second reading, since they explicitly keep refusing dropped tasks and done-and-merged lanes. Reading 2 holds, and the change is keyed on merge state into trunk, not on closed status alone.
## Assumptions (confidence)
## Acceptance criteria
- [x] spawn, returned(), plan, resolve and the headless run start for a done task whose lane is not merged into trunk, and still refuse a dropped task or a done one whose lane merged — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k ClosedUnmerged`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the lane's existing merged-into-trunk check inside each of the five refusal sites. Fails if: that check reads only the lane's own status and not trunk membership, so done-and-unmerged lanes would still be refused. 2. do less: change only the spawn refusal and leave returned(), plan, resolve and the headless start alone. Likely outcome: the other four paths still refuse, so the criterion fails. 3. one helper: add pilotsig.settled(task, lane), which returns true only when the task is done and the lane is merged into trunk, or the task is dropped, and route all five c.CLOSED refusals through it. Likely outcome: the five paths agree and the criterion passes, but a sixth c.CLOSED reference outside the five would stay inconsistent unless it is searched for and replaced. Choice 3 (80%): it fixes the behaviour in every path with one rule, the test-first step pins the Reading 2 cases before the change, and the grep for remaining c.CLOSED references covers the main risk.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: done+unmerged lane starts a pilot, dropped and done+merged do not
2. [x] one helper (pilotsig.settled) replaces the five c.CLOSED refusals
3. [x] full pilot test files green
## Resume here
## Docs impact
none: internal pilot behaviour
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ClosedUnmerged` → ✗ exit 1 · run.py: no test matches test_lanepilot_trigger with -k ClosedUnmerged [ran] [tree 96c64e9dd6ed] [world c30dcdb9a4] (2026-11-27T18:12:21Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ClosedUnmerged` → exit 0 · Ran 6 tests in 2.4s (1 jobs, 16 at a time; slowest: ClosedUnmerged 1s; cpu 1.9 s) / OK [ran] [tree f0a7bb21a1cb] [world c30dcdb9a4] (2026-11-27T18:12:32Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 0 tests in 12.5s (0 jobs, 16 at a time; slowest: ; cpu 11.3 s); 93 more green in the cache / OK [ran] [tree f0a7bb21a1cb] [world c30dcdb9a4] (2026-11-27T18:12:46Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot_trigger test_lanepilot test_land_nice test_lane_land` → exit 0 · Ran 457 tests in 78.9s (382 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 32s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 16s, Land.test_ships_after_each_train 13s; cpu 621.6 s; waited 59 s of 79 s wall for a slot (75%), 170 s summed over jobs); 140 more green in the cache / OK [ran] [tree f0a7bb21a1cb] [world c30dcdb9a4] (2026-11-27T18:14:05Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ClosedUnmerged` → ✗ exit 1 · Ran 6 tests in 4.6s (1 jobs, 16 at a time; slowest: ClosedUnmerged 1s; cpu 4.3 s) / FAILED (1 classes: test_lanepilot_trigger.ClosedUnmerged) (start tree + this task's tests) [ran] [tree f0a7bb21a1cb] [world c30dcdb9a4] (2026-11-27T18:14:26Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ClosedUnmerged` → exit 0 · Ran 6 tests in 1.5s (1 jobs, 16 at a time; slowest: ClosedUnmerged 1s; cpu 1.2 s) / OK [ran] [tree f0a7bb21a1cb] [world c30dcdb9a4] (2026-11-27T18:14:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ClosedUnmerged` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T18:14:26Z [ran] [tree f0a7bb21a1cb] [world c30dcdb9a4] (2026-11-27T18:14:36Z)
- (audit intent) `self: read the full diff; settled() is the one refusal rule for spawn/plan/resolve; returned() stays git-free via fresh=True; dropped and merged lanes still refused (4 ordered cases)` → a done task's unlanded lane now gets its review pilot; the 27 'not started' lanes become servable [tree f0a7bb21a1cb] (2026-11-27T18:14:36Z)
- (audit edge) `self: read the full diff; settled() is the one refusal rule for spawn/plan/resolve; returned() stays git-free via fresh=True; dropped and merged lanes still refused (4 ordered cases)` → no branch, tip on trunk, merge subject after a post-land commit, dropped: all None (test) [tree f0a7bb21a1cb] (2026-11-27T18:14:36Z)
- (audit adversary) `self: read the full diff; settled() is the one refusal rule for spawn/plan/resolve; returned() stays git-free via fresh=True; dropped and merged lanes still refused (4 ordered cases)` → settled() on an unreadable tip returns True (fail closed: no pilot), never starts on a merged lane [tree f0a7bb21a1cb] (2026-11-27T18:14:36Z)
- (audit operator) `self: read the full diff; settled() is the one refusal rule for spawn/plan/resolve; returned() stays git-free via fresh=True; dropped and merged lanes still refused (4 ordered cases)` → land.log stops printing 'lane pilot: not started' for done unmerged lanes [tree f0a7bb21a1cb] (2026-11-27T18:14:36Z)
- (audit intent) `fm-reviewer` → done lanes not on trunk get their pilot; settled() now serves an unreadable trunk check (F1 fixed b71f7c178, test red->green) [tree b3d697ff0bd1] (2026-11-27T18:32:10Z)
- (audit adversary) `fm-reviewer` → no git on the hook path (returned() stamp only); a slow or failing git no longer strands lanes [tree b3d697ff0bd1] (2026-11-27T18:32:10Z)
- (audit edge) `fm-reviewer` → dropped, done-on-trunk, done-no-branch, squash subject, merge-base 124 covered by ClosedUnmerged (8 tests) [tree b3d697ff0bd1] (2026-11-27T18:32:10Z)
- (audit operator) `fm-reviewer` → review pilots for done lanes start uncapped by decision (decisions.md); cap+queue follow-up T-7431 [tree b3d697ff0bd1] (2026-11-27T18:32:10Z)
- (audit maintainer) `fm-reviewer` → settled() is the one gate for spawn/plan/resolve/run; docstring states each return code [tree b3d697ff0bd1] (2026-11-27T18:32:11Z)
## Log
- 2026-11-27T17:56:18Z created
- 2026-11-27T17:56:28Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T17:56:28Z lane: ~/.claude/foreman.lanes/T-7414 on foreman/T-7414
- 2026-11-27T17:56:33Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py
- 2026-11-27T18:09:08Z hypothesis: the 2 reds after the fix were the tests' own Popen mock swallowing settled()'s git (subprocess.run goes through Popen) and stop_causes refusing closed tasks for the uncommitted path; confirmed: git passed through the stub + a conflict-park headless run → 6/6 green
- 2026-11-27T18:12:21Z start point recorded late (no focus had kept one): its diff starts at ec1608f
- 2026-11-27T18:14:42Z done
- 2026-11-27T18:14:52Z committed 0df959b0e (1 file)
- 2026-11-27T18:38:30Z merged foreman/T-7414 in merge train
- 2026-11-27T18:38:32Z lane removed: ~/.claude/foreman.lanes/T-7414
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
tests only covered open tasks; no test closed the task before the land
## Lessons
- A task closed in its lane is not landed: gate on 'tip on trunk', not on status
## Plan gaps
- failed first: step 1 test first: done+unmerged lane starts a pilot, dropped and done+merged do not
