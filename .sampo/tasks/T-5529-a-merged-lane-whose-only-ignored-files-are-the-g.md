---
id: T-5529
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T03:02:50Z
updated: 2026-11-22T03:35:50Z
builder_model: haiku
base: 8e0c24bdb9bb6314f4a4e10b96d4db513e7e84b3
base_tree: 6f94fb38baddfab129f6dba9dd313d9b8b940248
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-22T03:07:42Z
plan0_scope: []
builder_returned: 2026-11-22T03:09:09Z
reviewed_tip: bd45861c9bcab51d2f94b180d5783fb2ede3b79f
accepted_at: 1795316999.3
lane_stop: merged 2026-11-22T03:34:59Z
verified: strong
---
# A merged lane whose only ignored files are the guard's ward index…
## Raw request
> FIX: a merged lane whose only ignored files are the guard's ward index (state/ward-index/ward-index-*.json) stays for a hand close: 16 of the 86 hand closes at the 2026-11-21 21:00 land. _LANE_CACHE (lanes.py:3091) already counts state/guard-scripts.json as cache (T-1685) but not state/ward-index/, which the guard rebuilds on use the same way; add it, with a test beside the guard-scripts one
## Interpretation
1. The user wants merged lanes removed and closed without a hand step: at the 2026-11-21 21:00 land, 16 of 86 hand closes were lanes whose only ignored files were the guard's ward index (state/ward-index/ward-index-<hash>.json, written by plugin/lib/fmguard.py) and state/guard-scripts.json. _LANE_CACHE (lanes.py:3091) already treats state/guard-scripts.json as cache (T-1685: rebuilt on use) but not state/ward-index/, so lane removal refuses. Done when a lane whose ignored files are only those is removed by the close, and anything else under state/ still blocks.
2. A wider reading, treat all of a lane's state/ as cache: rejected, a lane's state/ can hold a task's real records when sampo ran there.
## Assumptions (confidence)
## Acceptance criteria
- [x] a merged lane whose only ignored files are the ward index and guard-scripts.json is removable; another state file still blocks — verify with `python3 plugin/tests/run.py test_lanes -k ward_index`
## Non-goals
## Approach (options → choice → why)
1) Extend _LANE_CACHE with (^|/)state/ward-index/ward-index-[0-9a-f]+\.json$ (fmguard's own name pattern), with a test next to the guard-scripts one in test_lanes that removes a lane holding only those and keeps one holding state/other.json. Fails if fmguard renames the file (the test pins fmguard's name constant if it has one).
2) use what exists: fmguard could write the ward index under the main checkout's state, not the lane's. Fails: a bigger change in the guard, and lanes would share one index across trees.
3) do less: delete the files by hand each land. Fails: 16 hand closes every land.
Choice 1 (90%): one pattern beside its sibling, with a test.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test in test_lanes beside the guard-scripts cache test; see it fail
2. [x] the pattern in _LANE_CACHE, matching fmguard's file name
3. [x] run the criterion narrowly
## Resume here
## Docs impact
none: an internal cache pattern with no documented list
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k ward_index` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree e4dc0b834202] [world c30dcdb9a4] (2026-11-22T03:08:36Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k guard_script` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree e4dc0b834202] [world c30dcdb9a4] (2026-11-22T03:08:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ward_index` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree e4dc0b834202] [world c30dcdb9a4] (2026-11-22T03:08:43Z)
- `python3 plugin/tests/run.py test_lanes -k ward_index` → ✗ exit 1 · Ran 1 tests in 9.2s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 5.5 s) / FAILED (1 classes: test_lanes.Lanes) (start tree + this task's tests) [ran] [tree e4dc0b834202] [world c30dcdb9a4] (2026-11-22T03:08:57Z)
- `python3 plugin/tests/run.py test_lanes -k ward_index` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree e4dc0b834202] [world c30dcdb9a4] (2026-11-22T03:08:57Z)
- (audit adversary) `lead read the full diff foreman/build...bd45861c9` → approve: the pattern is anchored and needs a hex stamp under state/ward-index/, so another file there or under state/ still blocks (tested) [tree e4dc0b834202] (2026-11-22T03:09:37Z)
- (audit edge) `lead read the full diff foreman/build...bd45861c9` → approve: covers fmguard's json, .failed, .building and pid tmp names; state/other.json and ward-index/notes.json block (tested) [tree e4dc0b834202] (2026-11-22T03:09:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ward_index` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree 23da8638d4c4] [world c30dcdb9a4] (2026-11-22T03:35:12Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k ward_index` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree 23da8638d4c4] [world c30dcdb9a4] (2026-11-22T03:35:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bd45861c9)` → as recorded before the merge, after lane tip bd45861c9 [tree 23da8638d4c4] (2026-11-22T03:35:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bd45861c9)` → as recorded before the merge, after lane tip bd45861c9 [tree 23da8638d4c4] (2026-11-22T03:35:12Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bd45861c9)` → as recorded before the merge, after lane tip bd45861c9 [tree 23da8638d4c4] (2026-11-22T03:35:12Z)
## Log
- 2026-11-22T03:02:50Z created
- 2026-11-22T03:07:05Z set tier=S
- 2026-11-22T03:07:08Z planned: it has criteria and steps
- 2026-11-22T03:07:10Z plan: files it changes: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- 2026-11-22T03:07:10Z set tier=S
- 2026-11-22T03:07:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5529.builder.md
- 2026-11-22T03:07:42Z focused
- 2026-11-22T03:07:42Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-22T03:09:09Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T03:34:59Z merged worktree-agent-ae1b3c8b480fb77cf in merge train
- 2026-11-22T03:35:22Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T03:35:28Z done
- 2026-11-22T03:35:45Z committed 105362031 (1 file)
- 2026-11-22T03:35:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae1b3c8b480fb77cf
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- research T-4764-review: Changes needed. Removal safety is sound. The gaps are disk growth from gate worktrees and a host without `/proc`.
- T-4600 [PERFORMANCE M, done, 1 steps] PERF: each close a land or a multi-id lane merge makes takes about 10 minutes although a… — lesson: A reuse key built from the whol…
- decision 2026-11-04: The gen-4 Mission brainstorms ran without their --deepen rounds: sampo ideas dropped them on its own because today's risk budget is spent (8 of 6: 6…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: A merged lane whose only ignored files are the guard's ward index (and guard-scripts.json) is now removed by the close without a hand step (T-5529).
TITLE: A merged lane holding only the guard's ward index is removed by the close (T-5529)
LESSON: When a cache whitelist names one file a tool rebuilds, list its sibling outputs from the same tool (marks, temp files) in the same pass.
NUMBERS: none: not measured; the 16 of 86 hand closes at the 21:00 land was the only figure, and I did not re-measure it
DOCS: none: an internal cache pattern with no documented list
WHY-NOT-CAUGHT: none: no gate compares the ignored files a tool writes into a lane with the lane-removal cache list, and T-1685 added only guard-scripts.json
## Measurements
none: not measured; the 16 of 86 hand closes at the 21:00 land was the only figure, and I did not re-measure it
## Why not caught
none: no gate compares the ignored files a tool writes into a lane with the lane-removal cache list, and T-1685 added only guard-scripts.json
## Lessons
- When a cache whitelist names one file a tool rebuilds, list its sibling outputs from the same tool (marks, temp files) in the same pass.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
