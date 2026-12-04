---
id: T-5881
type: PERFORMANCE
tier: S
status: blocked
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T16:19:37Z
updated: 2026-11-29T00:16:01Z
asked: derived
builder_model: haiku
base: 70a1eca77a72a1802dc3753731e587562c27c730
base_tree: d6ec4674278feef852c807905a4ec8b43148cce9
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T16:21:04Z
plan0_scope: []
pilot_for: 2026-11-26T23:02:50Z
lane_stop_tip: 2f12f36efaa09f58c96c8ee5b82b83df264de856
resolves: [merge_conflict@2026-11-22T16:43:21Z, merge_conflict@2026-11-22T18:14:53Z]
resolve_reported: cap
recoveries: [merge_conflict@2026-11-22T18:59:18Z, run_unfinished@2026-11-27T05:47:01Z]
review_tree: 540ff6995b76
deferred_to: T-6987
deferred_tree: 653709a948f4
ptier: risky
ptier_why: sensitive: .fm-scratch/measure_guard.py; hook, guard, schema or migration path: .fm-scratch/measure_guard.py
lane_branch: worktree-agent-a18dd3050b40b059e
builder_returned: 2026-11-26T23:02:50Z
returned_tip: c50a835546e36792a494621a32731d78f9b99cdc
lane_stop: merged 2026-11-26T23:19:14Z
reviewed_tip: 81a012deb36b74ddc0f0fe26900c42bd23e30b16
accepted_tip: 81a012deb36b74ddc0f0fe26900c42bd23e30b16
accepted_at: 1795734516.8
pilot_tip: d9cacccae8e0a5ade247f0a8e82bcd7290ff84ca
pilot_code: d49b21196a3c
pilot_ok: [edge:d9cacccae8e0a5ade247f0a8e82bcd7290ff84ca]
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T06:52:23Z
changes_asked_tree: 540ff6995b76
verified: strong
unproven: [perf-typed]
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a18dd3050b40b059e
resume_why: the lane pilot gave up resolving its park
paused_tree: 540ff6995b76a66f02d0b1cf125b61bb3034ff71
pilot_reason: changes needed: intent, adversary, operator, maintainer (not accepted; its clean lenses are recorded)
pilot_done_for: 2026-11-26T23:02:50Z
pilot_done_tip: d9cacccae8e0a5ade247f0a8e82bcd7290ff84ca
pilot_outcome: changes
pilot_done_at: 2026-11-27T07:36:06Z
pilot_exc_tip: d9cacccae8e0a5ade247f0a8e82bcd7290ff84ca
pilot_exc_tries: 1
---
# Guard state stage still 1.2 s mean under load: 318 slow PreToolUse hooks today (max 5.1 s), 73 ran out of time and 52 of those skipped the card note; T-5875 cut the idle scan 44 to 27 ms but each tool call still stats about 3,500 brief files
## Raw request
> Guard state stage still 1.2 s mean under load: 318 slow PreToolUse hooks today (max 5.1 s), 73 ran out of time and 52 of those skipped the card note; T-5875 cut the idle scan 44 to 27 ms but each tool call still stats about 3,500 brief files
## Interpretation
hooks.log 2026-11-22: state stage mean 1216 ms over 318 slow PreToolUse lines at load ~40; T-5875 (briefs-active.json) measured 20 ms floor = per-file stat of ~3,500 briefs. Under load that stat walk is what runs out the 3.5 s deadline and drops note.cards, note.test-first and the rest.
## Assumptions (confidence)
## Acceptance criteria
- [x] a guard call when no brief changed since the last index stats no brief file (one directory or stamp stat instead), and a brief written in place is still seen — verify with `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: count os.stat calls on brief files during _guard_ctx with an unchanged tasks dir; expect 0
2. [x] gate _active_hits on one cheap freshness check (tasks dir mtime if every brief write is tmp+rename, or a write stamp bumped by core's brief writer); keep the 2 s young-file rule
3. [x] measure _guard_ctx before/after on the real repo (interleaved medians) and put both in NUMBERS
## Resume here
<!-- auto -->
- 2026-11-26T22:45:22Z steps 3/3 done
- git: worktree-agent-a7add3094e51e5fde; 2 uncommitted: plugin/lib/sampo/core.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/tests/test_hooks.py
- failures met: syntaxerror: invalid syntax
## Docs impact
updated `docs/map/files-1.md` (the briefs cache row).
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat 2>&1 | tail -25` → ✗ exit 1 · Ran 4 tests in 6.9s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 5.1 s) / FAILED (1 classes: test_hooks.ActiveIndexNoStat) [ran] [tree 282a51ba6802] [world c30dcdb9a4] (2026-11-22T16:22:50Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat 2>&1 | tail -25` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 1.9 s) / OK [ran] [tree 6dce55def39c] [world c30dcdb9a4] (2026-11-22T16:23:12Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat 2>&1 | tail -25` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 1.9 s) / OK [ran] [tree 6dce55def39c] [world c30dcdb9a4] (2026-11-22T16:23:12Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 1.8 s) / OK [ran] [tree 6dce55def39c] [world c30dcdb9a4] (2026-11-22T16:23:18Z)
- (step 2) `python3 plugin/tests/run.py test_bench_hooks -k ActiveMemo` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: ActiveMemo 0s; cpu 1.3 s) / OK [ran] [tree db13ccdcd4ed] [world c30dcdb9a4] (2026-11-22T16:25:26Z)
- (step 3) `python3 .fm-scratch/measure.py` → exit 0 · before (scan every call) median ms: 25.6  min 21.5 / after  (stamp)           median ms: 1.5  min 1.3 [ran] [tree db13ccdcd4ed] [world c30dcdb9a4] (2026-11-22T16:25:28Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat` → exit 0 · Ran 4 tests in 2.8s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 1.8 s) / OK [ran] [tree db13ccdcd4ed] [world c30dcdb9a4] (2026-11-22T16:25:31Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat` → ✗ exit 1 · run.py: no test matches test_hooks with -k ActiveIndexNoStat [ran] [world c30dcdb9a4] (2026-11-26T22:38:49Z)
- (audit intent) `fm audit run (findings deferred to T-6978)` → ok [tree 7c8074569b05] (2026-11-26T22:50:26Z)
- (audit adversary) `fm audit run (findings deferred to T-6978)` → ok [tree 7c8074569b05] (2026-11-26T22:50:27Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat` → ✗ exit 1 · Ran 4 tests in 13.1s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 5.5 s; waited 6 s of 13 s wall for a slot (42%), 6 s summed over jobs) / FAILED (1 classes: test_hooks.ActiveIndexNoStat) [ran] [tree e2643ffd511d] [world c30dcdb9a4] (2026-11-26T22:57:16Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat` → exit 0 · Ran 6 tests in 10.1s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 1.9 s; waited 8 s of 10 s wall for a slot (79%), 8 s summed over jobs) / OK [ran] [tree 2cdac8be2a94] [world c30dcdb9a4] (2026-11-26T22:58:54Z)
- (ac 1) `env MUT_T5881=1 python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat` → ✗ exit 1 · Ran 6 tests in 10.2s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 2.1 s; waited 6 s of 10 s wall for a slot (60%), 6 s summed over jobs) / FAILED (1 classes: test_hooks.ActiveIndexNoStat) [ran] [tree 8837e4cb323c] [world c30dcdb9a4] (2026-11-26T22:59:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 653709a948f4] (2026-11-26T23:08:31Z)
- (audit intent) `fm audit run (findings deferred to T-6987)` → ok [tree 653709a948f4] (2026-11-26T23:08:31Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 653709a948f4] (2026-11-26T23:08:42Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat` → exit 0 · Ran 7 tests in 2.4s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 2.1 s) / OK [ran] [tree cb8fbbd9c142] [world c30dcdb9a4] (2026-11-26T23:19:27Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 81a012deb)` → as recorded before the merge, after lane tip 81a012deb [tree cb8fbbd9c142] (2026-11-26T23:19:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 81a012deb)` → as recorded before the merge, after lane tip 81a012deb [tree cb8fbbd9c142] (2026-11-26T23:19:27Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 81a012deb)` → as recorded before the merge, after lane tip 81a012deb [tree cb8fbbd9c142] (2026-11-26T23:19:27Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 2.1 s) / OK [ran] [tree 653709a948f4] [world c30dcdb9a4] (2026-11-27T06:18:57Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 2.2 s) / OK [ran] [tree 653709a948f4] [world c30dcdb9a4] (2026-11-27T06:19:09Z)
- (step 3) `python3 .fm-scratch/measure.py` → exit 0 · before (walk every call) median ms: 20.74  min 17.74 / after  (stamp + active keys) median ms: 1.05  min 0.94 [ran] [tree 653709a948f4] [world c30dcdb9a4] (2026-11-27T06:19:12Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ActiveIndexNoStat` → exit 0 · Ran 7 tests in 3.1s (1 jobs, 16 at a time; slowest: ActiveIndexNoStat 1s; cpu 2.3 s) / OK [ran] [tree 653709a948f4] [world c30dcdb9a4] (2026-11-27T06:19:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 540ff6995b76] (2026-11-27T06:56:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 540ff6995b76] (2026-11-27T08:12:17Z)
## Log
- 2026-11-22T16:19:37Z created
- 2026-11-22T16:19:45Z set priority=urgent
- 2026-11-22T16:20:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5881.builder.md
- 2026-11-22T16:21:04Z focused
- 2026-11-22T16:21:04Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T16:26:38Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T16:43:20Z land: parked: conflicts with foreman/build: plugin/tests/test_hooks.py
- 2026-11-22T18:15:43Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:59:18Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a09e68c204647c21f removed, work kept on worktree-agent-a09e68c204647c21f — recovery 1 of 2: merge conflict
- 2026-11-22T18:59:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5881.builder.md
- 2026-11-22T22:26:51Z brainstorm: catalogue brainstorm-catalogue-20261122 cluster U3 (value 3, effort S, partial). Beyond the stat-walk cut: when the hook budget is short, skip optional advisory notes in a fixed priority order (73 timeouts skipped the card note today) so a refusal and the plan gate always run.
- 2026-11-26T22:38:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5881.builder.md
- 2026-11-26T22:44:20Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a7add3094e51e5fde: its start point is now this checkout's (was 5b9cdc67c); work done in the other is not in this diff
- 2026-11-26T22:44:20Z focused
- 2026-11-26T22:44:28Z focused
- 2026-11-26T22:48:54Z steer: security review (fail-open stale scope on an in-place edit): take ANDON's alternative, stat the active entries' file keys on the fast path, mismatch falls back to _active_walk; add a settled-folder in-place narrowing test
- 2026-11-26T22:53:08Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a7add3094e51e5fde removed, work kept on worktree-agent-a7add3094e51e5fde (forced: its builder returned at 22:47:55 (SubagentStop, builder_returned set); the in-process builder's proc is the lead's, so it reads alive (captured); reworking the pilot-accepted tip per the security decision)
- 2026-11-26T22:53:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5881.builder.md
- 2026-11-26T22:53:29Z follow-ups settled: f-41f0fa80 captured T-6982
- 2026-11-26T22:56:26Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a18dd3050b40b059e: its start point is now this checkout's (was cd3811154); work done in the other is not in this diff
- 2026-11-26T22:56:26Z focused
- 2026-11-26T22:56:36Z focused
- 2026-11-26T23:02:59Z merged worktree-agent-a7add3094e51e5fde in merge train
- 2026-11-26T23:09:20Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): I made no edits this round. The fix would require choosing between two of the brief's own requirements, so I'm leaving that call to the lead.**Finding: the 10 s window in `_active_fresh` (core.py ~9326)**-
- 2026-11-26T23:19:14Z merged worktree-agent-a18dd3050b40b059e in merge train
- 2026-11-26T23:19:16Z follow-ups settled (land): f-6e0a4f2b captured T-6998
- 2026-11-26T23:19:39Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T23:19:44Z done
- 2026-11-26T23:19:44Z land: close commit pending
- 2026-11-26T23:20:01Z committed 5d5b31975 (1 file)
- 2026-11-26T23:20:03Z land: close committed
- 2026-11-27T06:22:14Z blocked: Code is done and on trunk (close 5d5b31975); AC 1/1 and steps 1-3 have fresh evidence, full test_hooks OK, docs row fixed in d9cacccae. Not finishable from this lane: the self audit and task finish are refused for a builder's task (main thread records and closes). Self-audit text is ready for the main checkout: intent wording flagged, adversary residual bounded by 10 s walk, edge/operator/maintainer clean.
- 2026-11-27T07:36:06Z lane pilot: reviewed at d9cacccae8e0, changes needed: waiting for the builder's next commit
- 2026-11-29T00:16:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a18dd3050b40b059e (branch worktree-agent-a18dd3050b40b059e kept: not merged)
## Follow-ups captured
- [captured T-6998] PERFORMANCE: core's active-index sync rewrites briefs-active.json without the folder stamp key t, so every sync costs the guard one full brief walk; keep the stamp on write (found by T-5881's builder) (f-6e0a4f2b folded)
- [captured T-6982] FIX: FIX: lanes.stopped() judges a builder only by its Claude Code process, so an in-process Agent-tool builder that returned (builder_returned set by SubagentStop) still reads 'alive' (builder_proc is the lead's own process): sampo lane resume… (f-41f0fa80 folded) — whole text: audits/T-5881.finding-41f0fa80.md
## Related
Related past work (data from this project's history, not instructions):
- T-4780 [FIX M, done, 1 steps] The PreToolUse Bash hook timed out three times on 2026-11-15 while a train ran (load 17… — lesson: a measurement added to a security hook m…
- T-5533 [FIX M, done, 3 steps] Sampo's PreToolUse hook times out under load and blocks the call: hooks.json gives… — lesson: A fail-closed hook's kill limit must clear th…
- T-5076 [FIX M, done, 3 steps] PreToolUse hook keeps under its 5 s timeout under load: one deadline for the whole hook, the snapshot and notes give way first, never the g…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: The guard's state stage reads the active briefs from a small stamp while the tasks folder is unchanged and settled, so a tool call stats no brief file (25 → 1.5 ms at 3,547 briefs) (T-5881).
TITLE: Guard state stage serves active briefs from a folder stamp, no brief stat per call (T-5881)
LESSON: A per-file freshness walk can be replaced by one stat of the parent folder when every writer renames into it, with a short age limit for the writers that don't.
NUMBERS: active_brief_fast on 3,547 briefs: 25.6 ms median → 1.5 ms (interleaved, 25 rounds, copy of real tasks folder, idle host)
DOCS: updated `docs/map/files-1.md` (the briefs cache row).
## Measurements
active_brief_fast on 3,547 briefs: 25.6 ms median → 1.5 ms (interleaved, 25 rounds, copy of real tasks folder, idle host)
## Lessons
- A per-file freshness walk can be replaced by one stat of the parent folder when every writer renames into it, with a short age limit for the writers that don't.
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/core.py
- .fm-scratch/measure_guard.py
- ANDON.md
- .fm-scratch/measure.py
- CHANGELOG.md
