---
id: T-5839
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lane_flow.py, docs/map/]
depends_on: []
source: user
created: 2026-11-22T11:55:22Z
updated: 2026-11-22T20:30:42Z
asked: derived
builder_model: sonnet
base: 6cf53e3bf2d8cf4622d58e1f4533d81ebf8241b7
base_tree: 432b2845adb4d32b6fb0074ea60e60daa5ab003a
predict_minutes: 58
predict_attempts: 1
plan0_at: 2026-11-22T12:00:41Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lane_flow.py, docs/map/]
builder_returned: 2026-11-22T12:05:10Z
pilot_for: 2026-11-22T12:05:10Z
reviewed_tip: 19ffce23cd6885491297219592026e93cc9bd934
accepted_at: 1795349125.1
lane_stop: merged 2026-11-22T14:04:46Z
ptier: normal
ptier_why: claimed M; 152 changed lines; no linked test for plugin/lib/sampo/lanes.py
verified: strong
unproven: [docs]
---
# Lane stage times: built, reviewed, accepted, landed and closed, shown by sampo lane list (part 1 of T-5495)
## Raw request
> Lane stage times: built, reviewed, accepted, landed and closed, shown by sampo lane list (part 1 of T-5495)
## Interpretation
Reading 1: stage times are derived on read from events the ledger already holds, so no new writer can drift: builder_mark with returned (built), reviewed, accepted, lane_merge (landed) and task_done (closed), shown as the gap between consecutive stages. Reading 2: write a lane_stage event at each step, as the parent plan said. Chosen: Reading 1, because each stage already leaves a timestamped event (train.py:5003 reviewed, 5028 accepted, 1963 lane_merge, cli.py:1159 task_done, hooks._mark_builder), a second record of the same instant could disagree with the first, and a derived view also covers lanes that landed before this task.
## Assumptions (confidence)
- Ledger events carry ts and task (c.log_event) and cli.mutate logs the event name it is given, so builder_mark (data.returned true), reviewed, accepted, lane_merge and task_done are findable by kind with c.ledger_tail(p, n, kinds) (85%)
- A lane can pass a stage more than once (rebuilt after findings; a merge undone, data.undone): the latest event of each kind at or after the previous stage's instant wins (70%)
- Reading the last 50 000 ledger lines filtered by kind is cheap enough for lane list, as measure.py does the same read (80%)
- lane list renders its rows in lanes.py:850 as dicts that --json passes through, so a stages field is additive and breaks no reader (90%)
## Acceptance criteria
- [x] lanes.stage_times(p, task_id) derives each lane's built, reviewed, accepted, landed and closed instants from events the ledger already holds (builder_mark returned, reviewed, accepted, lane_merge, task_done), skips a stage not reached yet, and never raises on a lane with no events — verify with `python3 plugin/tests/run.py test_lane_flow -k test_stage_times`
- [x] sampo lane list shows each open lane's stage times as a gap per stage (for example built 12m, reviewed 3m, landed 40m) and carries them as a stages field in --json — verify with `python3 plugin/tests/run.py test_lane_flow -k test_stage_times_listed`
## Non-goals
## Approach (options → choice → why)
1) use what exists: lanes.landing_metric (lanes.py:660), which already reads builder_mark and lane_landed. Outcome: reuse of a reader. Fails because it measures lead turns per landing, not each lane's stage gaps, and gives no per-lane view. 2) write a lane_stage event at each step. Outcome: one explicit record per stage. Fails because it adds a writer to four code paths that can each drift from the real instant, and it misses every lane that landed before it. 3) derive stage_times(p, tid) on read from the existing events and show it in lane list. Outcome: no writer, past lanes covered, small. Fails if some path never logs its event (a hand merge), which then shows as a missing stage, not an error. 4) do less: print only built-to-landed per lane in lane list, no other stages. Outcome: one gap, one line. Fails because the waits worth cutting are review and accept, which a single gap hides. Choice 3 (80%): derive, don't duplicate.
## Risks and rollback
A repeated event could mis-order the stages: the latest at or after the previous stage wins, and a test covers a rebuilt lane. lane list could slow down: one kind-filtered tail read. Display only, no state written. Rollback: git revert.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, docs/map/files-lib-4.md; past FIXes T-3994, T-3995, T-5444, T-5471, T-5472.
## Execution prompt
## Steps
1. [x] Create plugin/tests/test_lane_flow.py with test_stage_times (hand-written ledger events for one lane, a lane stopped after review, a lane with no events) and test_stage_times_listed (lane list text and --json stages); run it red
2. [x] Add stage_times(p, tid) to plugin/lib/sampo/lanes.py reading c.ledger_tail with kinds builder_mark, reviewed, accepted, lane_merge and task_done, and render it in the lane list branch (lanes.py:850) as a text suffix and a stages field in the row; no new event kind
3. [x] Add the docs/map line for the stage report; run test_lane_flow, test_lanes and test_docs
## Resume here
## Docs impact
docs/map/files-lib-2.md (fmlanes stage times)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_flow` → ✗ exit 1 · Ran 5 tests in 9.3s (1 jobs, 16 at a time; slowest: StageTimes 1s; cpu 8.2 s) / FAILED (1 classes: test_lane_flow.StageTimes) [ran] [tree 71e112baf85f] [world c30dcdb9a4] (2026-11-22T12:01:55Z)
- (step 2) `python3 plugin/tests/run.py test_lane_flow` → ✗ exit 1 · Ran 5 tests in 3.4s (1 jobs, 16 at a time; slowest: StageTimes 1s; cpu 3.0 s) / FAILED (1 classes: test_lane_flow.StageTimes) [ran] [tree b0dfe2fb3d8c] [world c30dcdb9a4] (2026-11-22T12:02:19Z)
- (step 3) `python3 plugin/tests/run.py test_lane_flow test_docs` → exit 0 · Ran 90 tests in 17.9s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 2s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 26.3 s); 39 more green in the cache / OK [ran] [tree 2fba83a89cae] [world c30dcdb9a4] (2026-11-22T12:02:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_flow -k test_stage_times` → exit 0 · Ran 5 tests in 1.2s (1 jobs, 16 at a time; slowest: StageTimes 0s; cpu 1.0 s) / OK [ran] [tree 2fba83a89cae] [world c30dcdb9a4] (2026-11-22T12:02:56Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_flow -k test_stage_times_listed` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: StageTimes 0s; cpu 1.0 s) / OK [ran] [tree 2fba83a89cae] [world c30dcdb9a4] (2026-11-22T12:02:58Z)
- (audit intent) `ac 1-2 evidence: test_lane_flow stage_times 5 OK, stage_times_listed OK` → pass: lane list ends each row with built/reviewed/accepted/landed gaps; --json rows carry stages [tree 2fba83a89cae] (2026-11-22T12:05:23Z)
- (audit adversary) `checked a review that sent findings back and an undone merge` → pass: built is the latest returned builder_mark; an undone lane_merge is ignored; a bad ts is skipped [tree 2fba83a89cae] (2026-11-22T12:05:23Z)
- (audit edge) `checked lanes with missing events` → pass: a missing stage shows as its name alone, never an error; read bounded to the newest 20000 event lines once for all rows [tree 2fba83a89cae] (2026-11-22T12:05:23Z)
- (audit operator) `ran test_lane_flow, test_docs, test_left_out, EnvClassified` → pass: green; test_lanes' 17 reds are trunk's _defs unpack crash fixed by T-5774 in the running train [tree 2fba83a89cae] (2026-11-22T12:05:23Z)
- (audit maintainer) `read stage_times and the list branch` → pass: derived on read, no new event writer; map line in files-lib-2 [tree 2fba83a89cae] (2026-11-22T12:05:24Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_flow -k test_stage_times` → exit 0 · Ran 5 tests in 1.1s (1 jobs, 16 at a time; slowest: StageTimes 0s; cpu 1.0 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:43:06Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_flow -k test_stage_times_listed` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: StageTimes 0s; cpu 0.9 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:43:06Z)
- (step 1) `python3 plugin/tests/run.py test_lane_flow` → exit 0 · Ran 5 tests in 7.0s (1 jobs, 16 at a time; slowest: StageTimes 0s; cpu 6.6 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:43:06Z)
- (step 2) `python3 plugin/tests/run.py test_lane_flow` → exit 0 · Ran 5 tests in 7.0s (1 jobs, 16 at a time; slowest: StageTimes 0s; cpu 6.6 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:43:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 19ffce23c)` → as recorded before the merge, after lane tip 19ffce23c [tree 87ee164b5c68] (2026-11-22T19:43:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 19ffce23c)` → as recorded before the merge, after lane tip 19ffce23c [tree 87ee164b5c68] (2026-11-22T19:43:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 19ffce23c)` → as recorded before the merge, after lane tip 19ffce23c [tree 87ee164b5c68] (2026-11-22T19:43:06Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 19ffce23c)` → as recorded before the merge, after lane tip 19ffce23c [tree 87ee164b5c68] (2026-11-22T19:43:06Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 19ffce23c)` → as recorded before the merge, after lane tip 19ffce23c [tree 87ee164b5c68] (2026-11-22T19:43:06Z)
## Log
- 2026-11-22T11:55:22Z created
- 2026-11-22T11:56:40Z set priority=urgent
- 2026-11-22T11:56:40Z part of T-5495
- 2026-11-22T11:59:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5839.builder.md
- 2026-11-22T12:00:41Z focused
- 2026-11-22T12:00:41Z predicted from its closes: 58 min, 1 attempt(s)
- 2026-11-22T12:05:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T14:04:46Z merged worktree-agent-add03fbc86c971aae in merge train
- 2026-11-22T19:43:09Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:43:15Z done
- 2026-11-22T19:43:15Z land: close commit pending
- 2026-11-22T20:30:40Z committed 03846cf31 (1 file)
- 2026-11-22T20:30:42Z land: close committed
- 2026-11-22T20:30:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-add03fbc86c971aae
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5840 [FEATURE M, planned, 3 steps] Live-mode lane flow: a clean builder return reviews, accepts, lands and closes with no lead turn; findings stop it (part 2 of T-5495)
- T-5716 [PERFORMANCE M, active, 3 steps] Gate ledger: each gate's cost and catches by process tier
- research T-4712-review: Verdict: return to builder.** I read the code only and ran no tests. Findings 1–4 are should-fix and 5–9 are nits. I found no blocker, because th…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Close fields
CHANGELOG: sampo lane list shows each lane's stage times (built, reviewed, accepted, landed, closed) as the gap before each stage and a stages field in --json, derived on read from events the ledger already holds (T-5839).
TITLE: Lane stage times in sampo lane list (T-5839)
LESSON: when each step already logs its own event, derive the timeline on read instead of adding a writer that can disagree with it and misses past lanes.
NUMBERS: none: a new read-only report, no measured rate
DOCS: docs/map/files-lib-2.md (fmlanes stage times)
## Measurements
none: a new read-only report, no measured rate
## Lessons
- when each step already logs its own event, derive the timeline on read instead of adding a writer that can disagree with it and misses past lanes.
## Plan gaps
- failed first: step 1 Create plugin/tests/test_lane_flow.py with test_stage_times (hand-written ledger events for one lan…
- failed first: step 2 Add stage_times(p, tid) to plugin/lib/sampo/lanes.py reading c.ledger_tail with kinds builder_mark,…
## Files touched
- plugin/tests/test_lane_flow.py
- plugin/lib/sampo/lanes.py
- docs/map/files-lib-2.md
