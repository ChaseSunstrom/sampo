---
id: T-9328
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-01T08:17:50Z
updated: 2026-12-03T19:29:51Z
asked: derived
inferred_deps: [T-7014]
inferred_why: T-7014: named in its request
builder: 2026-12-03T18:33:42Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-84
lane_branch: worktree-wf_9d2a4fda-4f5-84
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T18:47:22Z
plan0_scope: []
lane_started: 2026-12-03T18:47:40Z
---
# Merged lanes don't close on their own: 182 of the last 300 hand closes were 'its lane…
## Raw request
> FIX: merged lanes don't close on their own: 182 of the last 300 hand closes were 'its lane stays: a lane worktree holds uncommitted work', 21 'no close fields', 7 'audits predate the tip'; the whole land log has 664 'no audit recorded' and 573 'no close fields'. Causes: lanepilot._accept (lanepilot.py ~2358) runs 'sampo lane accept' with no --audit, so the pilot's passing review is never recorded as the task's audit at the lane tip; builders that write no Close fields leave the close gate (train.py ~6740-6775) refusing 'close:fields'; and a merged lane kept by stray uncommitted files refuses the close. Each refused close goes back to planned once its lane is removed and heads the queue holding its files (T-7014 held 67 tasks on lanepilot.py at 02:10). Done when: a lane the pilot accepted after a clean review closes in its train with no hand step (the review recorded as audits at the tip; close fields filled from the builder report or written by one cheap writer per train); a merged lane's close is not refused for uncommitted files outside its own diff. Scope: plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, tests.
## Interpretation
Reading 1 (chosen): a lane the review pilot accepted after a clean review must close inside its land with no hand step, and a merged lane's close must not be refused for stray files the lane's own diff never touched. Today the land log still shows 'no audit recorded' (150 in its last 20000 lines), 'its audits predate the lane tip' (544), 'no close fields' (793) and 'its lane stays: ... has uncommitted work' (3718). The pilot already writes its clean lens verdicts as audits (lanepilot _record_cached/_record_local, tree-keyed), and the land already drafts missing lesson/docs/why-not-caught lines (T-7329), so the remaining defects are in how the close judges them: _close (train.py ~6850) calls an audit fresh only when its timestamp is not older than the lane's last commit time, so a trunk merge or fix commit after the review makes a clean review look stale, and lanes.remove refuses any uncommitted or untracked file in a merged lane. Reading 2 (ruled out): add --audit to lanepilot._accept's sampo lane accept call. Ruled out because accept already counts audits on the brief for the lane's tree (_counted_lenses, T-5516) and the pilot writes them, so the flag would duplicate rows and not fix the stale-timestamp refusal. Close-field drafting for builders that wrote none is owned by T-7908 and T-10418 (active/planned): this task only adds the missing-fields case where the pilot's own report holds the line, and leaves the rest to them.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane the pilot accepted whose clean lens audits are recorded for its reviewed tree, then received a trunk-merge commit that leaves its own diff unchanged, closes in its train with no hand-close line — verify with `python3 plugin/tests/run.py test_lane_land -k PilotAcceptedCloses`
- [ ] a lane whose own diff changed after the review (a fix commit) is still refused 'its audits predate the lane tip' — verify with `python3 plugin/tests/run.py test_lane_land -k PilotAcceptedCloses`
- [ ] a merged lane holding untracked or ignored files outside its own diff is removed by the close, the files kept under the project's state folder, while a modified tracked file in the lane still refuses the removal — verify with `python3 plugin/tests/run.py test_lanes -k MergedLaneStray`
- [ ] the land's other close and lane-removal tests stay green — verify with `python3 plugin/tests/run.py test_lane_land test_lanes`
## Non-goals
## Approach (options → choice → why)
Option 1: judge audit freshness by tree, not clock: _close treats an audit as fresh when its recorded tree equals the lane tree the pilot stamped as reviewed (reviewed_tip / review_tree) or when every commit after that stamp is a trunk merge that leaves the lane's own diff against its base unchanged; and move a merged lane's untracked or ignored files that are outside its diff (git diff base..tip) into the project's state folder (kept, as the ANDON note is) so lanes.remove proceeds, while a modified tracked file or an untracked file inside the lane's own diff paths still refuses. likely outcome: pilot-accepted lanes close in their train, no hand-close lines for the stale and stray classes, nothing is discarded. Option 2: use-what-exists: only widen removal_left's copy-of-trunk rule and rely on T-7908/T-10418's hand-close sweep for audits. likely outcome: the sweep re-reviews and closes them later, at paid review cost and a lead-visible lag, the queue still gets held meanwhile. Option 3: do-less: have the pilot re-stamp its audits after every post-review commit. fails if: a trunk merge lands after the pilot is done (the train does this) so nothing re-runs, and it pays for reviews that read identical content. Option 4: make the close skip the freshness check for pilot-accepted lanes. fails if: a builder fix after the review is then closed on an unreviewed tree, which is the risk the check exists for. Choice 1 (75%): tree identity is exact, free, and keeps the gate's meaning; the stray-file move keeps the never-discard rule.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, CHANGELOG.md; past FIXes T-10000, T-5906, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [ ] test-first: PilotAcceptedCloses (stale-by-clock vs stale-by-diff, both sides) in plugin/tests/test_lane_land.py and MergedLaneStray in plugin/tests/test_lanes.py, red on trunk; first reproduce one real refusal from the land log to confirm the cause (an audit's tree and time against the lane's last commit)  <- CURRENT
2. [x] train.py _close: fresh audits by reviewed tree or an unchanged lane diff, falling back to the timestamp rule; lanes.py remove/close_lane: a merged lane's stray files outside its diff moved to a kept folder beside the brief, never discarded, refusals unchanged for work inside the diff
3. [x] NUMBERS: count the 'predate the lane tip' and 'lane stays' hand-close lines in the land log per land before and after; docs/map line; full gates once at close
## Resume here
<!-- auto -->
- 2026-12-03T19:29:51Z step 1/3: test-first: PilotAcceptedCloses (stale-by-clock vs stale-by-diff, both sides) in plugin/tests/test_lane_land.py and MergedLaneStray in plugin/tests/test_lanes.py, red on trunk; first reproduce one real refusal from the land log to confirm the cause (an audit's tree and time against the lane's last commit)
- git: worktree-wf_9d2a4fda-4f5-84; 4 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py, plugin/tests/test_lanes.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k PilotAcceptedCloses` → ✗ exit 1 · run.py: no test matches test_lane_land with -k PilotAcceptedCloses [ran] [world c30dcdb9a4] (2026-12-03T18:33:31Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land -k PilotAcceptedCloses` → ✗ exit 1 · run.py: no test matches test_lane_land with -k PilotAcceptedCloses [ran] [world c30dcdb9a4] (2026-12-03T18:33:31Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k MergedLaneStray` → ✗ exit 1 · run.py: no test matches test_lanes with -k MergedLaneStray [ran] [world c30dcdb9a4] (2026-12-03T18:33:31Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land test_lanes` → ✗ exit 124 · not run class: test_lanes.LaneStart.test_the_builder_contract_names_lane_start / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T18:33:31Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_lane_land -k PilotAcceptedCloses 2>&1 | tail -40` → ✗ exit 1 · Ran 4 tests in 19.6s (1 jobs, 16 at a time; slowest: PilotAcceptedCloses 6s; cpu 9.6 s) / FAILED (1 classes: test_lane_land.PilotAcceptedCloses) [ran] [tree b4041b6d1c48] [world c30dcdb9a4] (2026-12-03T18:49:24Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_lane_land -k PilotAcceptedCloses 2>&1 | tail -40` → ✗ exit 1 · Ran 4 tests in 19.6s (1 jobs, 16 at a time; slowest: PilotAcceptedCloses 6s; cpu 9.6 s) / FAILED (1 classes: test_lane_land.PilotAcceptedCloses) [ran] [tree b4041b6d1c48] [world c30dcdb9a4] (2026-12-03T18:49:24Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_lane_land -k PilotAcceptedCloses 2>&1 | tail -30` → exit 0 · Ran 4 tests in 10.3s (1 jobs, 16 at a time; slowest: PilotAcceptedCloses 9s; cpu 6.1 s) / OK [ran] [tree f4f5e49ae6db] [world c30dcdb9a4] (2026-12-03T18:49:57Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_lane_land -k PilotAcceptedCloses 2>&1 | tail -30` → exit 0 · Ran 4 tests in 10.3s (1 jobs, 16 at a time; slowest: PilotAcceptedCloses 9s; cpu 6.1 s) / OK [ran] [tree f4f5e49ae6db] [world c30dcdb9a4] (2026-12-03T18:49:57Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_lane_land -k PilotAcceptedCloses 2>&1 | tail -30` → exit 0 · Ran 4 tests in 10.3s (1 jobs, 16 at a time; slowest: PilotAcceptedCloses 9s; cpu 6.1 s) / OK [ran] [tree f4f5e49ae6db] [world c30dcdb9a4] (2026-12-03T18:49:57Z)
- (ac 3) `nice -n 15 python3 plugin/tests/run.py test_lanes -k MergedLaneStray 2>&1 | tail -40` → ✗ exit 1 · Ran 5 tests in 3.0s (1 jobs, 16 at a time; slowest: MergedLaneStray 2s; cpu 2.4 s) / FAILED (1 classes: test_lanes.MergedLaneStray) [ran] [tree c67a8d9cab41] [world c30dcdb9a4] (2026-12-03T18:50:46Z)
- (ac 3) `nice -n 15 python3 plugin/tests/run.py test_lanes -k MergedLaneStray 2>&1 | tail -30` → exit 0 · Ran 5 tests in 4.3s (1 jobs, 16 at a time; slowest: MergedLaneStray 3s; cpu 2.7 s) / OK [ran] [tree a5be62222bc5] [world c30dcdb9a4] (2026-12-03T18:51:26Z)
- (step 3) `nice -n 15 python3 plugin/tests/run.py test_lanes -k MergedLaneStray 2>&1 | tail -30` → exit 0 · Ran 5 tests in 4.3s (1 jobs, 16 at a time; slowest: MergedLaneStray 3s; cpu 2.7 s) / OK [ran] [tree a5be62222bc5] [world c30dcdb9a4] (2026-12-03T18:51:26Z)
## Log
- 2026-12-01T08:17:50Z created
- 2026-12-03T18:33:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9328.builder.md
- 2026-12-03T18:47:22Z focused
- 2026-12-03T18:47:22Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T18:47:35Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- decision 2026-12-03: T-6807 ANDON answered: its pending items 2-5 (review marker, _review_audit_on, lanepilot and auditrun review=True) are in the lane tip; item 1 (fail…
