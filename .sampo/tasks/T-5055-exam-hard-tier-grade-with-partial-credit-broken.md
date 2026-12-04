---
id: T-5055
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T23:12:21Z
updated: 2026-11-30T13:30:14Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T23:13:09Z
plan0_scope: []
inferred_deps: [T-4419]
inferred_why: T-4419: named in its request
reviewed_tip: 9c1aaec85d1740a9ec93a3f7132dc927ae5f9902
lane_stop_tip: 87f246369696761423aeb6baec61fcb692d2e97e
recoveries: [red_after_merge@2026-11-21T21:33:39Z]
lane_stop: merged 2026-11-22T08:00:20Z
review_tree: ce0e56c4ab2b
accepted_at: 1795321741.9
verified: strong
unproven: [docs]
---
# Exam hard tier: grade with partial credit, broken keeps, false done, instruments used (slice of T-4419)
## Raw request
> Exam hard tier: grade with partial credit, broken keeps, false done, instruments used (slice of T-4419)
## Interpretation
Reading 1 (chosen): the sampo side of T-4419 step 1 is a new pure module with an injectable runner, tested with temp dirs and placeholders. Reading 2 (ruled out): reuse the prototype outside the repo, because it is machine-local and off limits.
## Assumptions (confidence)
## Acceptance criteria
- [x] grade scores fix checks with partial credit, counts broken keep checks, flags false done, reports cost, minutes and instruments read from run events — verify with `python3 plugin/tests/run.py test_exam_hard_grade`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend louhi.py exam code; likely outcome: a 4000-line file grows and merges conflict. 2) do less: spec only; fails if: the criteria need running code. 3) new module plugin/lib/sampo/examgrade.py with a thin cli wire; fails if: cli wiring clashes with the exam action list. Choice 3 (85%): isolated, testable, additive per the task rollback.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-1.md; past FIXes T-3707, T-5339.
## Execution prompt
## Steps
1. [x] new module plugin/lib/sampo/examgrade.py: grade(result, events) pure function plus instrument extraction from events
2. [x] fmexamgrade.py shim, MASTER.md and map entries; the cli.py wiring of sampo exam hard grade waits for the pack format task (T-5054) and is captured as a follow-up
## Resume here
## Docs impact
MASTER.md (fmexamgrade bullet), docs/map/files-lib-4.md (fmexamgrade entry)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_exam_hard_grade` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 46 more green in the cache / OK [ran] [tree af974e79fb9b] [world c30dcdb9a4] (2026-11-18T23:36:22Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_grade` → exit 0 · Ran 4 tests in 11.1s (1 jobs, 8 at a time; slowest: Cost 0s; cpu 4.8 s); 42 more green in the cache / OK [ran] [tree af974e79fb9b] [world c30dcdb9a4] (2026-11-18T23:36:35Z)
- (step 1) `python3 plugin/tests/run.py test_exam_hard_grade` → exit 0 · Ran 14 tests in 8.6s (1 jobs, 8 at a time; slowest: Instruments 0s; cpu 4.6 s); 39 more green in the cache / OK [ran] [tree cb9e6e9337e6] [world c30dcdb9a4] (2026-11-18T23:40:59Z)
- (step 2) `python3 plugin/tests/run.py test_exam_hard_grade` → ✗ exit 1 · run.py: no test matches test_exam_hard_grade [ran] [tree 5594a56bf914] [world c30dcdb9a4] (2026-11-18T23:41:44Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_44b1bc10-aac-39 && python3 plugin/tests/run.py test_exam_hard_grade` → exit 0 · Ran 14 tests in 8.3s (1 jobs, 8 at a time; slowest: Instruments 0s; cpu 4.4 s); 39 more green in the cache / OK [ran] [tree 5594a56bf914] [world c30dcdb9a4] (2026-11-18T23:41:58Z)
- (audit intent) `Read the diff, examgrade.py, smith EVENTS and emit sites against the criterion` → fixed: cost now read from the closed event's usd; partial credit, broken keeps, false done, minutes and instruments match real Smith events; tests use real-shaped events [tree 5594a56bf914] (2026-11-18T23:42:04Z)
- (audit adversary) `Traced shlex on crafted commands and deeply nested JSON lines` → fixed: comments and continuations no longer undercount, RecursionError skipped; heredoc and || over-count left as a known low nit [tree 5594a56bf914] (2026-11-18T23:42:05Z)
- (audit edge) `Walked grade, _checks, _num, read_events with empty, bool, NaN, inf, huge int, deep JSON, duplicates` → fixed: huge ints and 1e308 stamps skipped via _finite, minutes None when not finite; tests added; id-collision and total-read cap left as low nits [tree 5594a56bf914] (2026-11-18T23:42:05Z)
- (audit operator) `Compared MASTER.md, files-lib-4 entry and shim against the code and fmcardmine convention` → ok: docs now say usd on the closed event; nothing installed or enabled; changelog batched by repo convention [tree 5594a56bf914] (2026-11-18T23:42:06Z)
- (audit maintainer) `Compared the splitter with smith._commands and read tests for what each catches` → fixed: tautology-prone cost test replaced with real-shaped fixtures, edge tests added; splitter duplication with smith._commands left as a low nit [tree 5594a56bf914] (2026-11-18T23:42:15Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff, examgrade.py in the lane worktree and smith.py's EVENTS table, the tokens emit at smith.py:2325, the action emit at smith.py:4` → changes needed: partial credit, broken keeps, false done, minutes and the action/run instruments match real Smith events. The cost criterion is unmet against real events (Smith has no `cost` field; the run's dollars are `usd` on the closed event), and the tests assert an invented fixture. [tree 6153129da330] (2026-11-19T16:53:32Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Traced shlex behaviour on crafted commands: 'echo sampo sym', quoted text, ';' and '&&' chains, a '#' comment, a heredoc, '||', '|&', '(sa` → changes needed: `echo sampo sym` and quoted text are correctly not counted, and `;`/`&&` chains are counted. A heredoc body and the right side of `||` are over-counted. A `#` comment or continuation line under-counts later commands. A line of nested brackets crashes read_events with RecursionError. [tree 6153129da330] (2026-11-19T16:53:32Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked grade, _checks, _num and read_events with empty, non-dict and bool/NaN/inf/negative inputs, huge ints, deep JSON, duplicate ids and over` → changes needed: bool, NaN, inf, negative, a missing file, non-dict events, duplicate ids and more than 2000 checks are handled and tested. Huge integers raise OverflowError in math.isfinite and in the minutes division. Deep JSON raises RecursionError. A float sum can overflow to inf in the row. Ids [tree 6153129da330] (2026-11-19T16:53:33Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Compared the MASTER.md fmexamgrade bullet, the files-lib-4.md entry and the fmexamgrade.py shim against the code and against the fmcardmine` → ok with nits: the docs match the code, except the claim that `tokens` events carry a cost. The shim is the same as fmcardmine's. Nothing is installed or enabled. CHANGELOG.md is untouched, which fits the repo's batched changelog commits (cae11e48d), so MASTER.md needs no further edit. Reading 100,00 [tree 6153129da330] (2026-11-19T16:53:33Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Searched lib for existing shell splitters (smith._commands, toolproof._argv) and read the tests for what each one would catch if the beha` → changes needed: the splitter duplicates smith._commands and is weaker. One test is a tautology. The cost-from-events test encodes a field real events lack. There are no tests for deep JSON, huge ints, comments in a command or heredocs. The shim is consistent with the others. [tree 6153129da330] (2026-11-19T16:53:33Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_grade` → exit 0 · Ran 53 tests in 16.4s (8 jobs, 16 at a time; slowest: Events 1s, Cost 0s, Minutes 0s; cpu 10.3 s) / OK [ran] [tree 34cb1ec04827] [world c30dcdb9a4] (2026-11-21T21:37:12Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_grade` → exit 0 · Ran 57 tests in 17.2s (8 jobs, 16 at a time; slowest: Events 1s, Keep 0s, FalseDone 0s; cpu 7.8 s) / OK [ran] [tree ce0e56c4ab2b] [world c30dcdb9a4] (2026-11-21T21:56:16Z)
- (step 1) `python3 plugin/tests/run.py test_exam_hard_grade` → exit 0 · Ran 0 tests in 7.3s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 57 more green in the cache / OK [ran] [tree ce0e56c4ab2b] [world c30dcdb9a4] (2026-11-21T21:56:29Z)
- (audit intent) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs only: ids cut to 80 chars before the duplicate merge (examgrade.py:73), EVENTS_MAX counts kept dicts not lines read (:84), false_done with zero fix checks undocumented (:191) [tree 4ee122f2b605] (2026-11-22T03:15:34Z)
- (audit adversary) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs only: ids cut to 80 chars before the duplicate merge (examgrade.py:73), EVENTS_MAX counts kept dicts not lines read (:84), false_done with zero fix checks undocumented (:191) [tree 4ee122f2b605] (2026-11-22T03:15:35Z)
- (audit edge) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs only: ids cut to 80 chars before the duplicate merge (examgrade.py:73), EVENTS_MAX counts kept dicts not lines read (:84), false_done with zero fix checks undocumented (:191) [tree 4ee122f2b605] (2026-11-22T03:15:36Z)
- (audit operator) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs only: ids cut to 80 chars before the duplicate merge (examgrade.py:73), EVENTS_MAX counts kept dicts not lines read (:84), false_done with zero fix checks undocumented (:191) [tree 4ee122f2b605] (2026-11-22T03:15:36Z)
- (audit maintainer) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs only: ids cut to 80 chars before the duplicate merge (examgrade.py:73), EVENTS_MAX counts kept dicts not lines read (:84), false_done with zero fix checks undocumented (:191) [tree 4ee122f2b605] (2026-11-22T03:15:37Z)
- (audit intent) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → → changes needed: MEDIUM a run that exited nonzero still has result ok in Smith's events, so examgrade.py:192 counts a failed sampo sym as an instrument use [tree 8d6088ac117c] (2026-11-22T04:09:57Z)
- (audit adversary) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: no bypass or unsafe sink; ids are plain and capped, reads bounded [tree 8d6088ac117c] (2026-11-22T04:09:57Z)
- (audit edge) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: Smith cuts target to 200 characters so CMD_MAX is moot; heredoc bodies count as commands [tree 8d6088ac117c] (2026-11-22T04:09:57Z)
- (audit operator) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: pure module with no hook or cost [tree 8d6088ac117c] (2026-11-22T04:09:58Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: one tautological test, an unreachable tool-form branch, untested ValueError paths [tree 8d6088ac117c] (2026-11-22T04:09:58Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a3fb8878166f5ee84 && nice -n 10 python3 plugin/tests/run.py test_exam_hard_grade 2>&1 | tail -30` → exit 0 · Ran 18 tests in 16.5s (3 jobs, 16 at a time; slowest: Cost 0s, FalseDone 0s, Keep 0s; cpu 6.3 s; waited 7 s of 16 s wall for a slot (40%), 15 s summed over jobs); 39 more green in the cache / OK [ran] [tree ce0e56c4ab2b] [world c30dcdb9a4] (2026-11-22T04:12:05Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a3fb8878166f5ee84 && FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_exam_hard_grade 2>&1 | grep -E "FAIL|Error|AssertionError|Ran |^OK|FAILED" | head -12` → ✗ exit 1 · Ran 58 tests in 9.8s (8 jobs, 16 at a time; slowest: Events 1s, Together 1s, Minutes 0s; cpu 3.9 s) / FAILED (1 classes: test_exam_hard_grade.Instruments) [ran] [tree 1a14d2d9901d] [world c30dcdb9a4] (2026-11-22T04:15:25Z)
- (audit intent) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve: a run counts as a use only on exit 0, matching Smith's events [tree 9f51d578a315] (2026-11-22T04:29:00Z)
- (audit adversary) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve: READ_MAX and the isfile guard stop a FIFO block [tree 9f51d578a315] (2026-11-22T04:29:00Z)
- (audit edge) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve with nits: exit 0 describes the whole shell line [tree 9f51d578a315] (2026-11-22T04:29:00Z)
- (audit operator) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree 9f51d578a315] (2026-11-22T04:29:01Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree 9f51d578a315] (2026-11-22T04:29:01Z)
- (audit intent) `lead read of the post-accept fix commit at the lane tip` → a nonzero-exit run is tried, not used, matching Smith's own test; CMD_MAX comment only [tree 202dd762c9e1] (2026-11-22T09:04:03Z)
- (audit adversary) `lead read of the post-accept fix commit at the lane tip` → read_events keeps READ_MAX and the regular-file guard; the new condition only narrows what counts [tree 202dd762c9e1] (2026-11-22T09:04:03Z)
- (audit edge) `lead read of the post-accept fix commit at the lane tip` → a run with no detail or a timeout is not counted as a use; test_exam_hard_grade covers both [tree 202dd762c9e1] (2026-11-22T09:04:04Z)
- (audit maintainer) `lead read of the post-accept fix commit at the lane tip` → one condition plus a comment; no new paths [tree 202dd762c9e1] (2026-11-22T09:04:04Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_hard_grade` → exit 0 · Ran 0 tests in 8.2s (0 jobs, 16 at a time; slowest: ; cpu 2.3 s); 58 more green in the cache / OK [ran] [tree 7770562c3f2a] [world c30dcdb9a4] (2026-11-22T09:10:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c1aaec85)` → as recorded before the merge, after lane tip 9c1aaec85 [tree 7770562c3f2a] (2026-11-22T09:10:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c1aaec85)` → as recorded before the merge, after lane tip 9c1aaec85 [tree 7770562c3f2a] (2026-11-22T09:10:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c1aaec85)` → as recorded before the merge, after lane tip 9c1aaec85 [tree 7770562c3f2a] (2026-11-22T09:10:12Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c1aaec85)` → as recorded before the merge, after lane tip 9c1aaec85 [tree 7770562c3f2a] (2026-11-22T09:10:12Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c1aaec85)` → as recorded before the merge, after lane tip 9c1aaec85 [tree 7770562c3f2a] (2026-11-22T09:10:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c1aaec85)` → as recorded before the merge, after lane tip 9c1aaec85 [tree 7d867e3b5fcf] (2026-11-22T09:10:27Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c1aaec85)` → as recorded before the merge, after lane tip 9c1aaec85 [tree 7d867e3b5fcf] (2026-11-22T09:10:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c1aaec85)` → as recorded before the merge, after lane tip 9c1aaec85 [tree 7d867e3b5fcf] (2026-11-22T09:10:27Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c1aaec85)` → as recorded before the merge, after lane tip 9c1aaec85 [tree 7d867e3b5fcf] (2026-11-22T09:10:27Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c1aaec85)` → as recorded before the merge, after lane tip 9c1aaec85 [tree 7d867e3b5fcf] (2026-11-22T09:10:27Z)
## Log
- 2026-11-18T23:12:21Z created
- 2026-11-18T23:12:31Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_exam_hard_grade`
- 2026-11-18T23:12:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5055.builder.md
- 2026-11-18T23:13:09Z focused
- 2026-11-18T23:13:09Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T23:37:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T23:41:37Z step 2 text: wire sampo exam hard grade RUNDIR in cli.py with tests → fmexamgrade.py shim, MASTER.md and map entries; the cli.py wiring of sampo exam hard grade waits for the pack format task (T-5054) and is captured as a follow-up
- 2026-11-19T16:53:34Z check started on 87f246369 (pid 1034141, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5055.log)
- 2026-11-19T16:53:34Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T19:26:04Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:33Z land: parked: takes docs/map/files-lib-4.md (90991 bytes) over its 90000-byte cap with the lanes merged before it: move its map line to a docs/map file with room (sampo selfcheck names them)
- 2026-11-21T21:33:39Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_44b1bc10-aac-39 removed, work kept on worktree-wf_44b1bc10-aac-39 — recovery 1 of 2: red after merge
- 2026-11-21T21:33:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5055.builder.md
- 2026-11-21T21:36:28Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a3fb8878166f5ee84: its start point is now this checkout's (was fdf50b3b0); work done in the other is not in this diff
- 2026-11-21T21:36:28Z focused
- 2026-11-22T02:28:18Z merged worktree-agent-a3fb8878166f5ee84 in merge train
- 2026-11-22T08:00:20Z merged worktree-agent-a3fb8878166f5ee84 in merge train
- 2026-11-22T09:10:19Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T09:10:54Z done
- 2026-11-22T09:10:54Z land: close commit pending
- 2026-11-22T09:11:20Z committed ea50c7c43 (1 file)
- 2026-11-22T09:11:28Z land: close committed
- 2026-11-22T09:11:29Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3fb8878166f5ee84
- 2026-11-30T13:30:14Z not reverted: test_docs.Skills, test_guard.InterpreterWrites, test_guard.PluginChanges, test_guard_overrefusal.HeredocFilterTail, test_guard_sampo.SameAsFm, test_guard_writer_index.Allowed, test_guard_writer_index.Reach, test_guard_writer_index.Refused, test_kalevala_landed.Landed, test_panels_term.Look, test_pass4.GuardHeredoc, test_speed_promises.Live, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on 43920a1bd's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5054 [FEATURE M, planned, 2 steps] Exam hard tier: pack format and the sampo exam hard check/status validator (slice of T-4419)
- T-5006 [FEATURE M, planned, 3 steps] Yardstick core: per-kind pass and the local-vs-Claude gap from bench rows (slice of T-4314)
- T-5012 [FEATURE M, active, 2 steps] Steward core: a tiny CPU classifier for task type and tier that works on a new project at once (slice of T-4315)
- decision 2026-11-12: [costly] Hard exam: the first thinking problem (ideas judged against a product's own data) and the first instrument problem (facts only in a stack c…
## Close fields
CHANGELOG: Hard exam grading: a run's fix checks score with partial credit, broken keep checks are counted, a done said with a fix unmet or a keep broken is flagged false, and cost, minutes and instruments used are read from the run's events (T-5055)
TITLE: Exam hard tier grade with partial credit, broken keeps, false done and instruments (T-5055)
LESSON: When a slice's command wiring sits on a line another open task also edits and depends on that task's format, ship the pure module and tests first and wire the command after the format lands.
NUMBERS: none: a new pure grader, nothing measured before or after
DOCS: MASTER.md (fmexamgrade bullet), docs/map/files-lib-4.md (fmexamgrade entry)
## Measurements
none: a new pure grader, nothing measured before or after
## Lessons
- When a slice's command wiring sits on a line another open task also edits and depends on that task's format, ship the pure module and tests first and wire the command after the format lands.
## Files touched
- plugin/tests/test_exam_hard_grade.py
- plugin/lib/sampo/examgrade.py
- plugin/lib/fmexamgrade.py
- MASTER.md
- docs/map/files-lib-4.md
