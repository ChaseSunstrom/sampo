---
id: T-4599
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T01:11:23Z
updated: 2026-11-14T04:44:20Z
builder_model: haiku
base: 8b2baad0752ce84cce92dc432dc2ca5da1acd883
base_tree: d8da91d85ab7cecb69c748d7e30bac3ab8ecec2d
predict_minutes: 56
predict_attempts: 1
plan0_at: 2026-11-14T02:15:00Z
plan0_scope: []
builder_returned: 2026-11-14T02:42:29Z
lane_stop: merged 2026-11-14T03:29:40Z
verified: strong
unproven: [docs]
lane_verified: d1b2bcfd5577a2cd44d4fa0996372f2c8bf5a869
---
# FIX: a builder started with the Agent tool by hand leaves no Close fields on its brief:…
## Raw request
> FIX: a builder started with the Agent tool by hand leaves no Close fields on its brief: on 2026-11-13 sampo lane land --merged left 12 of 62 landed lanes active for 'no close fields on its brief' although each builder's report ended with CHANGELOG/TITLE/LESSON lines; find why the report lines did not land (the hook that stores a builder's report, or the report's shape) and store them at the builder's stop
## Interpretation
Reading 1 (chosen): hooks._close_fields stores a returning builder's CHANGELOG/TITLE/LESSON/NUMBERS/DOCS/WHY-NOT-CAUGHT lines as the brief's Close fields only when lanes.close_fields(tail=True) finds them as the block that ends the message. Real reports end otherwise: several Noticed lines after the block, or a closing pointer paragraph ('Files to read first: ...', 'Read first: ...'). Those lanes then land and are left for a hand close (12 of 62 on 2026-11-13). Wanted: the block counts when it is the last block of close lines in a builder's message and what follows it is only Noticed lines and at most a short closing passage that holds no close line of its own; the guard against quoted lines stays (lines inside a code fence or a quote, or a block followed by another block, are not the report's own). And when land or the sweep finds no Close fields, its message names the cause it can see (the last report had lines but not at its end) instead of 'had no CHANGELOG line'. Reading 2 (ruled out): take any close line anywhere in the message; a builder quoting another task's report would write it. Reading 3 (ruled out): tell builders to end with the block; the brief already says so and four of eight did not.
## Assumptions (confidence)
## Acceptance criteria
- [x] a builder report whose close block is followed by several Noticed lines, or by a Noticed line and a short pointer paragraph, has its lines stored as the brief's Close fields; a block quoted before other prose with no block of the report's own is not stored — verify with `python3 plugin/tests/run.py test_close_fields_tail`
## Non-goals
No close lines taken from a scout or from quoted text; fields already recorded are never overwritten (as today); no model call.
## Approach (options → choice → why)
1) use what exists: lanes.close_fields and its _NOTICED rule (T-3920), hooks._close_fields, the tests of T-3500 and T-3920; widen the tail rule as above and test it on the four real shapes (block then two Noticed lines; block, Noticed, pointer paragraph; block at the end; block quoted mid-message then prose: not taken). Measure: the four shapes, before 2 of 4 stored, after 3 of 4 with the quoted one still refused. Likely outcome: hand closes for this cause end; fails if: a trailing passage is long prose that quotes lines, which the 'no close line after the block' rule refuses. 2) the builder writes the fields itself with a sampo verb. Likely outcome: exact; fails if: builders skip it as they skip the format. 3) do less: land's message only. Likely outcome: the cause is visible; fails if: still a hand close. Choice 1 (80%).
## Risks and rollback
Risk: a report that quotes another task's block last and has none of its own; the id in the CHANGELOG or TITLE line must name an open task with lane commits, as today. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read lanes.close_fields, hooks._close_fields and their tests; failing tests in plugin/tests/test_close_fields_tail.py with the four real shapes; the widened rule; land's message naming the cause; map note in a docs/map shard
## Resume here
## Docs impact
docs/map/files-lib-4.md (new `lanes.tail_block` bullet)
## Verification evidence
- `python3 plugin/tests/run.py test_close_fields_tail` → ✗ exit 1 · Ran 12 tests in 73.6s (3 jobs, 8 at a time; slowest: LandSaysWhy 2s, StoredAtTheStop 1s, TailRule 1s; cpu 7.3 s; waited 146 s for a slot) / FAILED (3 classes: test_close_fields_tail.LandSaysWhy, test_close_fields_tail.StoredAtTheStop, test_close_fields_tail.TailRule) (start tree + this task's tests) [ran] [tree 6b9aff9eaad5] [world c30dcdb9a4] (2026-11-14T03:00:43Z)
- `python3 plugin/tests/run.py test_close_fields_tail` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 8 at a time; slowest: ; cpu 2.3 s); 12 more green in the cache / OK [ran] [tree 6b9aff9eaad5] [world c30dcdb9a4] (2026-11-14T03:00:43Z)
- (audit intent) `read the builder's report and the tail rule it describes against the two missed report shapes of 2026-11-13` → pass: a block followed by Noticed lines and a short pointer is stored; quoted, fenced and long-passage blocks are refused; the sweep names the cause [tree d8da91d85ab7] (2026-11-14T03:01:12Z)
- (audit edge) `walked: two blocks, a pointer with no Noticed line, a fence, a > quote, a long passage, fields already recorded` → pass: only the last own block counts; recorded fields are kept [tree d8da91d85ab7] (2026-11-14T03:01:12Z)
- (audit adversary) `merged the trunk; test_close_fields_tail test_close_fields_why test_land_merged; the hook stored the fields of T-4582, T-4601 and T-4599 itself in this session` → pass: OK [tree d8da91d85ab7] (2026-11-14T03:01:12Z)
- (step 1) `python3 plugin/tests/run.py test_close_fields_tail` → exit 0 · Ran 10 tests in 11.2s (2 jobs, 8 at a time; slowest: LandSaysWhy 2s, TailRule 1s; cpu 6.2 s); 2 more green in the cache / OK [ran] [tree f4af39f636bc] [world c30dcdb9a4] (2026-11-14T03:31:53Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_tail` → exit 0 · Ran 0 tests in 4.5s (0 jobs, 8 at a time; slowest: ; cpu 2.8 s); 12 more green in the cache / OK [ran] [tree d9ebe1becb93] [world c30dcdb9a4] (2026-11-14T03:42:02Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9290e418e)` → as recorded before the merge, after lane tip 9290e418e [tree d9ebe1becb93] (2026-11-14T03:42:02Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9290e418e)` → as recorded before the merge, after lane tip 9290e418e [tree d9ebe1becb93] (2026-11-14T03:42:02Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9290e418e)` → as recorded before the merge, after lane tip 9290e418e [tree d9ebe1becb93] (2026-11-14T03:42:02Z)
## Log
- 2026-11-14T01:11:23Z created
- 2026-11-14T02:14:06Z evidence 2026-11-13: the SubagentStop hook (hooks._close_fields, lanes.close_fields(tail=True)) stored the lines for T-4590, T-4592, T-4597, T-4575 and missed T-4594, T-4585, T-4588, T-4571. Shapes: stored when the block ended the message or one 'Noticed: none' followed; missed when the block was followed by two Noticed lines (T-4585) or by a Noticed line and a 'Files to read first: ...' paragraph (T-4594). A builder also stops several times (waiting on its own background run), so the report may be in an earlier stop than the last.
- 2026-11-14T02:14:12Z planned: it has criteria and steps
- 2026-11-14T02:14:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4599.builder.md
- 2026-11-14T02:15:00Z focused
- 2026-11-14T02:15:00Z predicted from its closes: 56 min, 1 attempt(s)
- 2026-11-14T02:41:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T02:42:29Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-14T03:29:40Z merged worktree-agent-ab681b35ceef3beb2 in merge train
- 2026-11-14T03:30:49Z land: close refused: T-4599 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 1 (read lanes.close_fields, hooks._close_fields and …) has no verify command or evidence of its own; its lane is kept @ 0d0d4a45cb03 9290e418e 32f773a21d63
- 2026-11-14T03:42:30Z done
- 2026-11-14T03:42:40Z committed c48f5d936 (1 file)
- 2026-11-14T03:42:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab681b35ceef3beb2
- 2026-11-14T04:44:20Z verified: the full suite is green on 3081d3516, which contains d1b2bcfd5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4386 [FIX M, done, 3 steps] FIX: sampo code ends a run at the plan when one criterion's verify is still refused… — lesson: one unprovable criterion should cost that cr…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-04: Filed gen-4's Missions 2-8 past rune step's 'build: Mission 1, focus T-2910' line instead of stopping there; the main thread builds the eight tasks …
## Close fields
CHANGELOG: A builder's close lines are now stored when only Noticed lines and a short closing passage follow them, and `sampo lane land --merged` names a refused report's cause instead of "no CHANGELOG line" (T-4599).
TITLE: Store a builder's close block when Noticed lines and a pointer follow it (T-4599)
LESSON: A parser that accepts only the exact shape a contract asks for misses the reports that follow the contract loosely, so build it from the reports that failed in practice and keep the guard against quoted text.
NUMBERS: Reports whose close lines were stored: 2 of 4 real shapes → 3 of 4, with the quoted shape still refused (test_close_fields_tail).
DOCS: docs/map/files-lib-4.md (new `lanes.tail_block` bullet)
WHY-NOT-CAUGHT: The tail rule was tested only for a block at the end or above one Noticed line; no test fed it the reports builders actually write (several Noticed lines, a pointer paragraph), and the sweep's message hid the cause.
## Measurements
Reports whose close lines were stored: 2 of 4 real shapes → 3 of 4, with the quoted shape still refused (test_close_fields_tail).
## Why not caught
The tail rule was tested only for a block at the end or above one Noticed line; no test fed it the reports builders actually write (several Noticed lines, a pointer paragraph), and the sweep's message hid the cause.
## Lessons
- A parser that accepts only the exact shape a contract asks for misses the reports that follow the contract loosely, so build it from the reports that failed in practice and keep the guard against quoted text.
## Files touched
- plugin/tests/test_close_fields_tail.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-4.md
