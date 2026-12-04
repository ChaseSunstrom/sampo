---
id: T-4515
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-12T18:51:29Z
updated: 2026-11-14T01:01:10Z
builder_model: haiku
base: dce73a46e89fd50405dac29c46bc29cf93ba0727
base_tree: 5a3d36af89d62498e41b7ea8958518caec456953
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T00:01:24Z
plan0_scope: []
builder_returned: 2026-11-13T00:18:05Z
lane_stop: merged 2026-11-13T03:13:58Z
lane_verified: 7f8e23406419a5840f1811fa86ccfffcd6ecae67
verified: strong
unproven: [docs]
---
# FIX: sampo lane accept warns 'why-not-caught missing' for an M FIX, and the brief's…
## Raw request
> FIX: sampo lane accept warns 'why-not-caught missing' for an M FIX, and the brief's Close fields block has no line for it (CHANGELOG, TITLE, LESSON, NUMBERS, DOCS only): a WHY-NOT-CAUGHT line written there is ignored and the land's close is refused. lanes.close_fields reads a WHY-NOT-CAUGHT line and the close passes it on
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a WHY-NOT-CAUGHT line in a brief's Close fields block is read by lanes.close_fields and passed to the close as the task's why-not-caught, so sampo lane accept no longer warns and the land's close is not refused for it; the brief's own 'Why not caught' section still wins when both exist — verify with `python3 plugin/tests/run.py test_close_fields_why`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_close_fields_why.py; then lanes.close_fields and the place the land's close builds its finish call; the builder contract's list of report lines gains WHY-NOT-CAUGHT for an M or L FIX
## Resume here
<!-- auto -->
- 2026-11-13T00:09:54Z steps 1/1 done
- git: worktree-agent-a1846b4bf68e3d90b; 6 uncommitted: docs/map/files-lib-4.md, plugin/agents/fm-builder.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_close_fields_why.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/agents/fm-builder.md, docs/map/files-lib-4.md, plugin/tests/test_close_fields_why.py
## Docs impact
docs/map/files-lib-4.md, plugin/agents/fm-builder.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_close_fields_why` → ✗ exit 1 · Ran 11 tests in 42.6s (3 jobs, 8 at a time; slowest: FinishPassesItOn 3s, CloseFieldsReadsIt 0s, LaneAcceptWarnsNoMore 0s; cpu 5.7 s; waited 72 s for a slot) / FAILED (3 classes: test_close_fields_why [ran] [tree 16ae93674251] [world c30dcdb9a4] (2026-11-13T00:03:52Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_why` → exit 0 · (no output) [ran] [tree 830167588ad2] [world c30dcdb9a4] (2026-11-13T00:07:39Z)
- (step 1) `python3 plugin/tests/run.py test_close_fields_why` → exit 0 · (no output) [ran] [tree 830167588ad2] [world c30dcdb9a4] (2026-11-13T00:07:39Z)
- (step 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_close_fields_why` → exit 0 · Ran 11 tests in 4.154s / OK [ran] [tree cac4534d5043] [world c30dcdb9a4] (2026-11-13T00:10:33Z)
- (step 1) `PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest test_close_fields_why test_lanes` → exit 0 · then: review its branch (one fm-reviewer on git diff HEAD...<branch>), fm lane merge T-0003, fm lane rm T-0003 (takes it back), fm focus T-0003 here, re-run its criteria, fm task finish T-0003 (skills [ran] [tree bfca416241ca] [world c30dcdb9a4] (2026-11-13T00:17:58Z)
- (audit intent) `read close_fields, _close and _close_gaps in the diff against the accept warning I hit on M fixes today` → a WHY-NOT-CAUGHT line in Close fields is read and passed to the close as --why-not-caught; the builder contract asks for it on an M or L FIX [tree bfca416241ca] (2026-11-13T00:18:11Z)
- (audit edge) `read the cases where both the line and the brief's own section exist, a value starting with a dash, and a long value` → the brief's section wins; the value is passed in the = form so a dash is not a flag; it is capped at 1000 characters and redacted [tree bfca416241ca] (2026-11-13T00:18:11Z)
- (audit adversary) `asked whether a builder's line can smuggle anything into the close` → it is text stored on the task like the other close fields, defanged by close_fields; the argv reaching task finish during a real land is not pinned by a test, said by the builder [tree bfca416241ca] (2026-11-13T00:18:11Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_why` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 11 more green in the cache / OK [ran] [tree 4ab43cc758a9] [world c30dcdb9a4] (2026-11-14T01:00:44Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 31a808566)` → as recorded before the merge, after lane tip 31a808566 [tree 4ab43cc758a9] (2026-11-14T01:00:44Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 31a808566)` → as recorded before the merge, after lane tip 31a808566 [tree 4ab43cc758a9] (2026-11-14T01:00:44Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 31a808566)` → as recorded before the merge, after lane tip 31a808566 [tree 4ab43cc758a9] (2026-11-14T01:00:44Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 31a808566)` → as recorded before the merge, after lane tip 31a808566 [tree 4ab43cc758a9] (2026-11-14T01:00:44Z)
## Log
- 2026-11-12T18:51:29Z created
- 2026-11-13T00:00:47Z planned: it has criteria and steps
- 2026-11-13T00:00:48Z set status=planned
- 2026-11-13T00:00:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4515.builder.md
- 2026-11-13T00:01:24Z focused
- 2026-11-13T00:01:24Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-13T00:18:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-13T00:18:12Z check started on 31a808566 (pid 2831009, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4515.log)
- 2026-11-13T00:18:12Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-13T03:13:58Z merged worktree-agent-a1846b4bf68e3d90b in merge train
- 2026-11-13T03:22:48Z verified: the full suite is green on 108dca468, which contains 7f8e23406
- 2026-11-14T01:00:56Z done
- 2026-11-14T01:01:00Z committed 8462fe020 (1 file)
- 2026-11-14T01:01:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1846b4bf68e3d90b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3920 [FIX S, done, 1 steps] A builder's CHANGELOG/TITLE/DOCS/LESSON/NUMBERS lines never reach its brief's Close fields: fm-builder.md ends every report with a Noticed:…
- T-3500 [FEATURE M, done, 4 steps] Sampo lands its own lanes: the builder's return records the changelog line, lesson and numbers, and sampo lane land trains, closes, par…
- T-4147 [FIX M, active, 4 steps] FIX: sampo task finish refuses one class at a time (64 nothing ran, 28 missing lens, 21…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- similar finished tasks took 1–4 steps
## Close fields
CHANGELOG: A builder's WHY-NOT-CAUGHT line now counts as the why-not-caught of an M or L fix, so lane accept and the land's close stop refusing it (T-4515)
TITLE: A builder's WHY-NOT-CAUGHT line is the M/L fix's why-not-caught (T-4515)
LESSON: every field a close requires needs a line the builder's report can carry.
NUMBERS: none: a behaviour fix with no measured metric.
DOCS: docs/map/files-lib-4.md, plugin/agents/fm-builder.md
## Measurements
none: a behaviour fix with no measured metric.
## Lessons
- every field a close requires needs a line the builder's report can carry.
## Files touched
- plugin/tests/test_close_fields_why.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/cli.py
- plugin/agents/fm-builder.md
- docs/map/files-lib-4.md
