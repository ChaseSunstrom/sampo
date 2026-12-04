---
id: T-9619
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-01T18:19:29Z
updated: 2026-12-01T22:44:17Z
asked: derived
base: 68720306a6cbfeaf918b9168e67ac91dd7aad4a6
base_tree: 14de88eec2f00f4c219f56e9e7f3a98d9d02b560
builder_model: haiku
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-12-01T18:20:40Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
recoveries: [run_unfinished@2026-12-01T19:20:50Z]
run_kept: ~/.claude/foreman.lanes/T-9619
reviewed_tip: 61fb03d381bfebd418e666d10c0dc883c4c6faf9
ptier: normal
ptier_why: claimed M; 89 changed lines
accepted_tip: 61fb03d381bfebd418e666d10c0dc883c4c6faf9
accepted_at: 1796160029.6
lane_stop: merged 2026-12-01T22:33:03Z
verified: strong
---
# Recover refuses the lanes lane list calls DORMANT: 11 lanes (T-8233 T-6309 T-5859 T-6357 T-6343 T-7031 T-5960 T-5851 T-6149 T-7665 T-8229) silent 6+ h are labelled 'fm lane recover T-N', and recover says 'no stop cause: its builder's process is alive' (builder_proc is a long-lived session pid)
## Raw request
> Recover refuses the lanes lane list calls DORMANT: 11 lanes (T-8233 T-6309 T-5859 T-6357 T-6343 T-7031 T-5960 T-5851 T-6149 T-7665 T-8229) silent 6+ h are labelled 'fm lane recover T-N', and recover says 'no stop cause: its builder's process is alive' (builder_proc is a long-lived session pid)
## Interpretation
Reading 1 (chosen): lane list and recover must judge a lane by one rule: a lane silent STALL_QUIET_H h (no commit, no brief change) has no working builder whatever builder_proc says, because builder_proc is often a long-lived session (the lead's pid) that outlives its builder; recover then recovers it. Reading 2 (ruled out): lane list is wrong and should stop calling such lanes DORMANT; it would hide 11 dead lanes holding work and leave them stuck forever, the opposite of what the label exists for.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane _slots counts dormant (silent STALL_QUIET_H h, builder_proc a live process) is recovered by fm lane recover, not refused — verify with `python3 plugin/tests/run.py test_lanes -k DormantRecover`
- [x] a lane with a live builder_proc and a commit or brief change inside STALL_QUIET_H h is still refused — verify with `python3 plugin/tests/run.py test_lanes -k DormantRecover`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: stop_causes reuses _stalled_ids (the reading _slots already makes for DORMANT) as a 'stalled' cause for live-pid lanes, so recover follows its existing stalled path; likely outcome: the 11 lanes recover, and one predicate keeps label and recover in step. 2. Do less: make the DORMANT label say 'fm lane rm' only when recover would refuse; fails if: the lanes' unlanded work is thrown away instead of resumed. 3. Check builder_proc is really the lane's builder (its cwd is the lane) before counting it alive; fails if: the session pid's cwd is unreadable or another host, and a builder recorded by session pid is never told apart. Choice 1 (85%): one shared predicate, smallest diff, the stalled recovery path already exists and is tested.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, CHANGELOG.md; past FIXes T-5906, T-5907, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [x] Failing tests in test_lanes class DormantRecover: (a) builder_proc alive (the test's own pid), lane's last commit and brief change 7 h old, no merge attempt: lane list marks it DORMANT and recover proceeds; (b) the same lane with a commit 1 h old is refused as today
2. [x] One predicate for both: stop_causes (lanes.py ~2199) gives a 'stalled' cause for a lane _stalled_ids reads as dormant (the reading _slots uses, lanes.py ~6265), so the DORMANT label (lanes.py ~1243) and recover (lanes.py ~2584) can never disagree
## Resume here
<!-- auto -->
- 2026-12-01T18:39:28Z steps 2/2 done
- git: foreman/T-9619; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
## Docs impact
none: the lane's commits change no docs file (drafted by the land)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DormantRecover` → ✗ exit 1 · run.py: no test matches test_lanes with -k DormantRecover [ran] [world c30dcdb9a4] (2026-12-01T18:20:21Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k DormantRecover` → ✗ exit 1 · run.py: no test matches test_lanes with -k DormantRecover [ran] [world c30dcdb9a4] (2026-12-01T18:20:21Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k DormantRecover 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 9.8s (1 jobs, 14 at a time; slowest: DormantRecover 1s; cpu 6.9 s) / FAILED (1 classes: test_lanes.DormantRecover) [ran] [tree 52234fda5ae6] [world c30dcdb9a4] (2026-12-01T18:22:48Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_lanes -k DormantRecover 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 9.8s (1 jobs, 14 at a time; slowest: DormantRecover 1s; cpu 6.9 s) / FAILED (1 classes: test_lanes.DormantRecover) [ran] [tree 52234fda5ae6] [world c30dcdb9a4] (2026-12-01T18:22:48Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DormantRecover` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 14 at a time; slowest: DormantRecover 1s; cpu 1.9 s) / OK [ran] [tree a626005c3046] [world c30dcdb9a4] (2026-12-01T18:23:11Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k DormantRecover` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 14 at a time; slowest: DormantRecover 1s; cpu 1.8 s) / OK [ran] [tree 290f220136e1] [world c30dcdb9a4] (2026-12-01T18:37:11Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k DormantRecover 2>&1 | tail -40` → exit 0 · Ran 2 tests in 3.9s (1 jobs, 14 at a time; slowest: DormantRecover 1s; cpu 2.0 s) / OK [ran] [tree 290f220136e1] [world c30dcdb9a4] (2026-12-01T19:21:09Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_lanes -k DormantRecover 2>&1 | tail -40` → exit 0 · Ran 2 tests in 3.9s (1 jobs, 14 at a time; slowest: DormantRecover 1s; cpu 2.0 s) / OK [ran] [tree 290f220136e1] [world c30dcdb9a4] (2026-12-01T19:21:09Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k DormantRecover` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 14 at a time; slowest: DormantRecover 1s; cpu 1.9 s) / OK [ran] [tree 290f220136e1] [world c30dcdb9a4] (2026-12-01T19:23:32Z)
- (audit intent) `lead read the full diff (lanes.py +13/-4, test_lanes.py +72) against both criteria` → stop_causes now reads the lane list's DORMANT predicate (_stalled_ids) as a stall and recover treats a dormant lane as agent-stopped, so the label and recover agree; DormantRecover 2 tests cover the dormant-recovers and fresh-commit-refused cases [tree 290f220136e1] (2026-12-01T21:20:22Z)
- (audit edge) `lead checked the boundaries: lane with no own commits, git failure, a file edit inside 6 h, main_head set before use, functools imported` → no own commits gives 0 so file mtimes decide; a failed git reads inf and keeps the lane working; an edit inside the window keeps it out of DORMANT; one perf nit: stop_causes calls _stalled_ids once per alive lane (a rev-parse plus two git calls each, uncached) instead of once per call, captured as a follow-up [tree 290f220136e1] (2026-12-01T21:20:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DormantRecover` → exit 0 · Ran 2 tests in 4.4s (1 jobs, 14 at a time; slowest: DormantRecover 1s; cpu 2.4 s) / OK [ran] [tree 04dc1c47bb26] [world c30dcdb9a4] (2026-12-01T22:33:33Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k DormantRecover` → exit 0 · Ran 2 tests in 4.4s (1 jobs, 14 at a time; slowest: DormantRecover 1s; cpu 2.4 s) / OK [ran] [tree 04dc1c47bb26] [world c30dcdb9a4] (2026-12-01T22:33:33Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 61fb03d381)` → as recorded before the merge, after lane tip 61fb03d381 [tree 04dc1c47bb26] (2026-12-01T22:33:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 61fb03d381)` → as recorded before the merge, after lane tip 61fb03d381 [tree 04dc1c47bb26] (2026-12-01T22:33:33Z)
## Log
- 2026-12-01T18:19:29Z created
- 2026-12-01T18:20:38Z lane: ~/.claude/foreman.lanes/T-9619 on foreman/T-9619
- 2026-12-01T18:20:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9619.builder.md
- 2026-12-01T18:20:40Z focused
- 2026-12-01T18:20:40Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-12-01T22:33:03Z merged foreman/T-9619 in merge train
- 2026-12-01T22:33:07Z follow-ups settled (land): f-5fdf8086 captured T-9718
- 2026-12-01T22:33:40Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T22:33:47Z done
- 2026-12-01T22:33:47Z land: close commit pending
- 2026-12-01T22:44:14Z committed d3e0002913 (1 file)
- 2026-12-01T22:44:16Z land: close committed
- 2026-12-01T22:44:17Z lane removed: ~/.claude/foreman.lanes/T-9619
## Follow-ups captured
- [captured T-9718] PERFORMANCE: stop_causes runs _stalled_ids once per alive lane (T-9619), 3-4 git processes per dormant lane per call: compute the DORMANT set once per stop_causes call over every alive candidate (f-5fdf8086 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6982 [FIX M, done, 2 steps] lanes.stopped() judges a builder only by its Claude Code process, so an in-process… — lesson: a resume records no SubagentStart, so the ret…
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- decision 2026-11-30: T-8364: the land cycle is the newest land recorded after a lane's tip was committed; the andon counts any finished lane held past it, grouped by the…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not given by the lane's builder (drafted by the land; its code is on trunk)
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
