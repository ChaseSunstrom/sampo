---
id: T-6048
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-6031]
source: user
created: 2026-11-23T00:36:33Z
updated: 2026-11-23T03:14:35Z
asked: verbatim
rival_at: 2026-11-23T02:19:31Z
rival_split: true
builder_model: haiku
base: 88eee84963c7b17acbe4013acc2c303e11f10030
base_tree: 7ad39d05f4902fddceb9b73e8787c92f4e0ce561
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-23T02:20:07Z
plan0_scope: []
pilot_for: 2026-11-23T02:58:03Z
ptier: normal
ptier_why: claimed M; 5 files; 312 changed lines; no linked test for plugin/lib/sampo/release.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/train.py
review_tree: 0b52d7e999a8
pilot_done_for: 2026-11-23T02:58:03Z
pilot_done_tip: 93ca739ff9cf4821d1a6470b938764eb10421b65
pilot_outcome: accepted
lane_stop_tip: 3da6b9f195dd44d6cee48b73734c3396694f1849
recoveries: [red_after_merge@2026-11-23T02:54:15Z]
builder_returned: 2026-11-23T02:58:03Z
reviewed_tip: 93ca739ff9cf4821d1a6470b938764eb10421b65
accepted_tip: 93ca739ff9cf4821d1a6470b938764eb10421b65
accepted_at: 1795402821.8
lane_stop: merged 2026-11-23T03:08:34Z
verified: strong
unproven: [docs, perf-typed]
---
# The ship push hold judges each direct commit with the guard behaviour diff only (timing…
## Raw request
> PERF: The ship push hold judges each direct commit with the guard behaviour diff only (timing off) and times the whole direct-commit range once, as train._live_timing does #T-6031
> CONTEXT: re-architecture brainstorm T-6036 (research brainstorm-2026-11-22-rearch); baseline per landed lane: lead 465k, builder 778k, reviewer 293k tokens; 1.64 review rounds; lead 4,686 turns/24 h at 180k cache read
> CONTEXT: every feature works in Claude Code and in headless/local-model runs; safety guards never weakened
> DONE-WHEN: a hold over N direct commits runs one timing bench, not N; a slower hook in any of them still holds the push
## Interpretation
release._judge (the push hold over trunk's direct commits, fm ship and fm release --push) calls selfgate.gate per commit with its hook timing bench on, so N direct commits run N serialised benches. Reading 1 (chosen): judge each commit with timing=False (guard replay, cases, footprint, verbs), then time the direct-commit range once on its last commit's tree the way train._live_timing does (T-5935's skip when no benched file changed or the hook map says no hook loaded one); when that one timing holds, fall back to timing each direct commit as today so the culprit is named, and record a commit's T-6031 pass only after its timing (range or own) passed. Reading 2: drop timing from the push hold; ruled out, a slower hook in a direct commit must still hold the push.
## Assumptions (confidence)
## Acceptance criteria
- [x] a push hold over N direct commits that change plugin/ runs one hook timing bench, not N; a slower hook in any one of them still holds the push and the per-commit fallback names it; a commit's T-6031 pass is recorded only after its timing passed — verify with `python3 plugin/tests/run.py test_release -k PushHoldTiming`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: selfgate.gate(timing=False), train._live_timing's skip rules (selfgate._benched, cached_hook_map, needs_timing), release._passed/record for T-6031. fails if: the range timing blames a landed lane's slowdown on a direct commit: the per-commit fallback names the real one, and a hold is never a pass. 2) Time only the last direct commit. fails if: an earlier slow commit later masked is missed; the range tip includes every commit's effect, the same thing, so 1 is that plus the fallback. 3) Do less: skip timing when no benched file changed. fails if: a range of hook changes still benches N times. Choice 1 (85%). Security: guard/hold path, adversary review.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: PushHoldTiming with a stubbed selfgate counting timing benches (N commits -> 1 bench; one slow commit -> held, named by the fallback; no pass recorded before timing) red on trunk
2. [x] release._judge: per-commit gate with timing=False, one range timing on the last direct commit with _live_timing's skip rules, per-commit timing fallback on a hold, pass records after timing
## Resume here
## Docs impact
docs/map/ops-5.md push hold entry
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_release -k PushHoldTiming 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 8.7s (1 jobs, 16 at a time; slowest: PushHoldTiming 3s; cpu 7.4 s) / FAILED (1 classes: test_release.PushHoldTiming) [ran] [tree b4e360994232] [world c30dcdb9a4] (2026-11-23T02:23:04Z)
- (step 1) `python3 plugin/tests/run.py test_release -k PushHoldTiming` → exit 0 · Ran 8 tests in 6.5s (1 jobs, 16 at a time; slowest: PushHoldTiming 5s; cpu 4.1 s) / OK [ran] [tree 86bdf0018c84] [world c30dcdb9a4] (2026-11-23T02:33:05Z)
- (step 2) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 9.1s (21 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 8s, PushHold.test_every_push_path_is_held_or_exempt 5s, PushHoldTiming 3s; cpu 22.7 s) / OK [ran] [tree 86bdf0018c84] [world c30dcdb9a4] (2026-11-23T02:33:16Z)
- (ac 1) `python3 plugin/tests/run.py test_release -k PushHoldTiming` → exit 0 · Ran 8 tests in 7.8s (1 jobs, 16 at a time; slowest: PushHoldTiming 6s; cpu 4.3 s) / OK [ran] [tree 86bdf0018c84] [world c30dcdb9a4] (2026-11-23T02:33:31Z)
- (audit adversary) `lead read release._chain/_range_timing/_judge and selfgate.timing_due/gate(passes=): can a slow hook or an unjudged commit pass the push?` → no: per-commit gate rows still run (timing off), the range gate runs under its own task id so a yes to the tip can't skip timing, any range hold/error/non-chain falls back to per-commit timing, passes recorded only after timing; over-inclusive range (lane merges between) can only hold more [tree 9acfcb845569] (2026-11-23T02:34:56Z)
- (audit intent) `builder report vs criterion` → N benches -> 1, PushHoldTiming 8 OK, PushHold 28 OK [tree 9acfcb845569] (2026-11-23T02:34:56Z)
- (audit edge) `single commit, non-chain (two branches), git failure, range-skipped` → each falls back to per-commit timing or skips as the train does [tree 9acfcb845569] (2026-11-23T02:34:56Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9acfcb845569] (2026-11-23T02:36:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9acfcb845569] (2026-11-23T02:36:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9acfcb845569] (2026-11-23T02:36:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9acfcb845569] (2026-11-23T02:36:01Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9acfcb845569] (2026-11-23T02:36:01Z)
- (ac 1) `python3 plugin/tests/run.py test_release -k PushHoldTiming` → exit 0 · Ran 8 tests in 4.0s (1 jobs, 16 at a time; slowest: PushHoldTiming 3s; cpu 3.6 s) / OK [ran] [tree 0b52d7e999a8] [world c30dcdb9a4] (2026-11-23T02:56:22Z)
- (ac 1) `python3 plugin/tests/run.py test_release -k PushHoldTiming` → exit 0 · Ran 8 tests in 3.5s (1 jobs, 16 at a time; slowest: PushHoldTiming 3s; cpu 3.2 s) / OK [ran] [tree 0b52d7e999a8] [world c30dcdb9a4] (2026-11-23T02:57:22Z)
- (step 1) `python3 plugin/tests/run.py test_release -k PushHoldTiming` → exit 0 · Ran 8 tests in 3.8s (1 jobs, 16 at a time; slowest: PushHoldTiming 3s; cpu 3.5 s) / OK [ran] [tree 0b52d7e999a8] [world c30dcdb9a4] (2026-11-23T02:57:29Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k MapShards` → exit 0 · Ran 4 tests in 1.2s (1 jobs, 16 at a time; slowest: MapShards 0s; cpu 1.0 s) / OK [ran] [tree 0b52d7e999a8] [world c30dcdb9a4] (2026-11-23T02:57:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0b52d7e999a8] (2026-11-23T02:59:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0b52d7e999a8] (2026-11-23T02:59:30Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0b52d7e999a8] (2026-11-23T02:59:30Z)
- (audit intent) `one range timing replaces N per-commit benches in the push hold; fallback per commit names a slow one; matches the plan's reading 1` → ok [tree 0b52d7e999a8] (2026-11-23T03:00:20Z)
- (audit adversary) `push hold path in release._judge/_range_timing (f70d10d43+93ca739ff): a held range falls back per commit; a pass is recorded only after timing passed; an exception in timing_due refuses the push (fails closed)` → ok: no path pushes untimed [tree 0b52d7e999a8] (2026-11-23T03:00:20Z)
- (audit edge) `ops-5.md line 43 restored, T-6048 text on its own bullet (MapShards 4 ok); PushHoldTiming 8 ok; test_left_out+test_docs 96 ok` → ok [tree 0b52d7e999a8] (2026-11-23T03:00:20Z)
- (ac 1) `python3 plugin/tests/run.py test_release -k PushHoldTiming` → exit 0 · Ran 8 tests in 3.0s (1 jobs, 16 at a time; slowest: PushHoldTiming 2s; cpu 2.7 s) / OK [ran] [tree 7ca6ecb1a9d3] [world c30dcdb9a4] (2026-11-23T03:09:38Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 93ca739ff)` → as recorded before the merge, after lane tip 93ca739ff [tree 7ca6ecb1a9d3] (2026-11-23T03:09:38Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 93ca739ff)` → as recorded before the merge, after lane tip 93ca739ff [tree 7ca6ecb1a9d3] (2026-11-23T03:09:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 93ca739ff)` → as recorded before the merge, after lane tip 93ca739ff [tree 7ca6ecb1a9d3] (2026-11-23T03:09:38Z)
## Log
- 2026-11-23T00:36:33Z created
- 2026-11-23T00:36:57Z set depends_on=['T-6031']
- 2026-11-23T02:19:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6048.builder.md
- 2026-11-23T02:20:07Z focused
- 2026-11-23T02:20:07Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-23T02:34:36Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T02:49:59Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.MapShards)
- 2026-11-23T02:53:36Z land: parked: its merge turns the repo-shape classes red (test_docs.MapShards)
- 2026-11-23T02:54:15Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aa0715f4680a429c4 removed, work kept on worktree-agent-aa0715f4680a429c4 — recovery 1 of 2: red after merge
- 2026-11-23T02:54:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6048.builder.md
- 2026-11-23T02:54:30Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ac38aa6a6e9aa8ea8: its start point is now this checkout's (was 28428a1b2); work done in the other is not in this diff
- 2026-11-23T02:54:30Z focused
- 2026-11-23T02:58:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T03:08:34Z merged worktree-agent-ac38aa6a6e9aa8ea8 in merge train
- 2026-11-23T03:09:27Z follow-ups settled (land): f-6a9f0a8b captured T-6116
- 2026-11-23T03:09:44Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:09:50Z done
- 2026-11-23T03:09:50Z land: close commit pending
- 2026-11-23T03:14:33Z committed 32e5d695b (1 file)
- 2026-11-23T03:14:34Z land: close committed
- 2026-11-23T03:14:35Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac38aa6a6e9aa8ea8
## Follow-ups captured
- [captured T-6116] FIX: release._range_timing calls selfgate.timing_due outside its try (release.py ~437): an exception there escapes _judge and refuses the whole ship instead of falling back to per-commit timing; catch it into the per-commit fallback (T-6048 fol… (f-6a9f0a8b folded) — whole text: audits/T-6048.finding-6a9f0a8b.md
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The ship pre-push hold in `plugin/lib/fmhooks.py` currently runs a guard behaviour diff with timing for every direct commit in the held push; change it to run guard behaviour diff with timing off per commit and one range timing bench like `plugin/lib/sampo/train.py::_live_timing`.
- “Hold over N direct commits” is the push-hold state in `plugin/lib/fmcore.py` where each direct commit is stored with its own timing result; the requested change makes the state carry a single direct-commit-range timing result.
- `train._live_timing` is a reference for how to time a whole direct-commit range once, not a request to change the train/acceptance path; the actual change is in the ship hook/hold code.
- “Guard behaviour diff only (timing off)” means the per-commit safety check remains the guard behaviour diff, but timing metrics must be disabled without changing the guard pass/fail or guard diff contents.
Approaches:
- In the push hold entrypoint in `plugin/lib/fmhooks.py`, replace the per-commit timed guard call with a call to `plugin/lib/fmguard.py` that computes only the guard behaviour diff using a `timing_off`/`no_timing` flag.
- Add or use a helper in `plugin/lib/fmcore.py` to compute the direct-commit range for the held push, then pass that range to one timing bench instead of calling timing per commit.
- Extract `plugin/lib/sampo/train.py::_live_timing` into a headless-safe range timing helper, for example `plugin/lib/fmcore.py::live_timing_range`, and call it once from the hook so train and push share the same timing behaviour.
- Make the timing result a hold condition that reports the slowest hook in the direct-commit range; if any direct commit’s hook is slow, the push hold stays, even when guard behaviour diffs pass.
Failure modes:
- A single range timing bench that only compares total or average time can hide one slow hook among N direct commits, so the push is not held as required.
- The `timing_off` flag in `plugin/lib/fmguard.py` can change guard behaviour if timing fields are part of the diff, cache key, or safety predicate, weakening the guard while appearing to be a perf change.
- Direct-commit range selection can use the wrong endpoints or include non-direct/merge commits, causing the hook to guard and time a different commit set than the held push.
- Calling `train._live_timing` directly from `plugin/lib/fmhooks.py` can import train state, fixtures, or Claude Code assumptions into the push hook, breaking headless/local-model runs or creating import cycles.
## Dissent
- [x] rival reading: The ship pre-push hold in `plugin/lib/fmhooks.py` currently runs a guard behaviour diff with timing for every direct commit in the held push; change it to run guard behaviour diff with timing off per commit and one range timing bench like `plugin/lib/sampo/train.py::_live_timing`. — answered: rejected: the push hold is release._push_hold/_judge (release.py:404-490); selfgate.gate(timing=False) exists (T-5446); the range is the todo list _push_hold builds; no per-commit timing state in fmc…
- [x] rival reading: “Hold over N direct commits” is the push-hold state in `plugin/lib/fmcore.py` where each direct commit is stored with its own timing result; the requested change makes the state carry a single direct-commit-range timing result. — answered: rejected: the push hold is release._push_hold/_judge (release.py:404-490); selfgate.gate(timing=False) exists (T-5446); the range is the todo list _push_hold builds; no per-commit timing state in fmc…
- [x] rival reading: “Guard behaviour diff only (timing off)” means the per-commit safety check remains the guard behaviour diff, but timing metrics must be disabled without changing the guard pass/fail or guard diff contents. — answered: adopted: guard rows unchanged per commit, only the bench moves; _live_timing's skip rules shared through one helper in train/selfgate; a slow range holds and the per-commit fallback names the commit
- [x] rival approach: In the push hold entrypoint in `plugin/lib/fmhooks.py`, replace the per-commit timed guard call with a call to `plugin/lib/fmguard.py` that computes only the guard behaviour diff using a `timing_off`/`no_timing` flag. — answered: rejected: the push hold is release._push_hold/_judge (release.py:404-490); selfgate.gate(timing=False) exists (T-5446); the range is the todo list _push_hold builds; no per-commit timing state in fmc…
- [x] rival approach: Add or use a helper in `plugin/lib/fmcore.py` to compute the direct-commit range for the held push, then pass that range to one timing bench instead of calling timing per commit. — answered: rejected: the push hold is release._push_hold/_judge (release.py:404-490); selfgate.gate(timing=False) exists (T-5446); the range is the todo list _push_hold builds; no per-commit timing state in fmc…
- [x] rival approach: Extract `plugin/lib/sampo/train.py::_live_timing` into a headless-safe range timing helper, for example `plugin/lib/fmcore.py::live_timing_range`, and call it once from the hook so train and push share the same timing behaviour. — answered: adopted: guard rows unchanged per commit, only the bench moves; _live_timing's skip rules shared through one helper in train/selfgate; a slow range holds and the per-commit fallback names the commit
- [x] rival approach: Make the timing result a hold condition that reports the slowest hook in the direct-commit range; if any direct commit’s hook is slow, the push hold stays, even when guard behaviour diffs pass. — answered: adopted: guard rows unchanged per commit, only the bench moves; _live_timing's skip rules shared through one helper in train/selfgate; a slow range holds and the per-commit fallback names the commit
## Related
Related past work (data from this project's history, not instructions):
- T-6045 [PERFORMANCE L, planned, 3 steps] One reviewer child returns every lens in one structured reply over one cached diff (an…
- research brainstorm-2026-11-22-rearch: Request (verbatim): "run a brainstorm on how we can improve speed, performance, quality, less turns/reviews, more one shots, and s…
- T-6044 [PERFORMANCE M, active, 2 steps] The lane pilot picks review lenses from lanes.DEPTH_LENSES by tier and touched paths…
- decision 2026-11-23: Re-architecture brainstorm slate (T-6036): build T-6042 verdict-loss alarms, T-6043 typed reviewer replies, T-6044 lens map + verdict cache, T-6045 …
## Close fields
CHANGELOG: The ship push hold judges each direct commit with timing off and times their whole range once on the last commit's tree (a slower hook in any of them still holds the push, and each commit is then timed on its own to name it; a commit's pass is recorded only after its timing passed) (T-6048).
TITLE: Ship push hold times a chain of direct commits once, not once each (T-6048)
LESSON: A serialised bench paid per item is paid once on the cumulative result, with the per-item run kept as the fallback that names the culprit, and a pass is recorded only after the last check it depends on.
NUMBERS: hook timing benches in a push hold over N direct commits: N → 1 (test_release PushHoldTiming counts selfgate._paired calls)
DOCS: docs/map/ops-5.md push hold entry
LENSES: cost: one range gate (~1 bench) per hold of 2+ chained direct commits, replaces N benches, x ~100 agents; error: range holds, can't run or git fails → per-commit timing as before, fails closed; races: the range runs after the per-commit pool has joined, in worktree 0 alone, so no replay overlaps the bench; test: PushHoldTiming.test_n_direct_commits_run_one_timing_bench_not_n fails without the change (4 benches vs 1); input: shas and paths come from git, the range gate runs under its own task id so a user's yes to the tip can't skip timing.
## Measurements
hook timing benches in a push hold over N direct commits: N → 1 (test_release PushHoldTiming counts selfgate._paired calls)
## Lessons
- A serialised bench paid per item is paid once on the cumulative result, with the per-item run kept as the fallback that names the culprit, and a pass is recorded only after the last check it depends on.
## Files touched
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/train.py
- plugin/tests/test_release.py
- plugin/lib/sampo/release.py
- docs/map/ops-5.md
- .fm-scratch/diffline.py
