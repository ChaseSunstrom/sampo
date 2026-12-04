---
id: T-4191
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-11T06:13:53Z
updated: 2026-11-30T15:24:05Z
builder_model: haiku
base: 1bf0703d1545c4d0b81cd4b15fe10d1e99ff70e5
base_tree: aaa47a933b2b5ee8ed397ca42d47fd797522de59
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T22:48:08Z
plan0_scope: []
reviewed_tip: 965fe68e64131dd78d414662e208cf131ab9b8ce
lane_stop_tip: 965fe68e64131dd78d414662e208cf131ab9b8ce
recoveries: [red_after_merge@2026-11-21T21:34:20Z]
lane_stop: merged 2026-11-22T02:28:19Z
verified: strong
unproven: [docs]
---
# FEATURE: three steers of one class in 7 days file a meta-task (brainstorm 2026-11-11,…
## Raw request
> FEATURE: three steers of one class in 7 days file a meta-task (brainstorm 2026-11-11, K): from the steer meter's rows (T-4181), when one root or one concern class recurs 3 times in 7 days, Sampo captures 'why did the mechanism that should have caught this not act', naming the mechanism (rule, check, hook) and its last firings from the ledger; the fix is to that mechanism, never a new one beside it
## Interpretation
Reading 1 (chosen): a new model-free pass over steermeter.rows(p) (avoidable steers only): group by root id (R1..R8) and by concern id (concerns.fold ids); when a group has 3 or more rows in the last 7 days, capture one FIX task "why did <mechanism> not catch <root name>" with the mechanism named from a data table (root to mechanism and the ledger event kinds it writes) and its last 3 firings read from the ledger; dedupe by a key per group plus ISO week via eco.capture_once(key=...). Reading 2 (ruled out): a model reads the rows and names the mechanism, because the brief says the pass is evidence from the ledger and a local model may be down; the root table is already data.
## Assumptions (confidence)
## Acceptance criteria
- [x] three avoidable steer rows of one root or one concern in 7 days file one meta-task naming the mechanism and its last ledger firings, once per group per week, never a duplicate (python3 plugin/tests/run.py test_steer_recur) — verify with `python3 plugin/tests/run.py test_steer_recur`
- [x] sampo steers --tick runs the recurrence pass and reports how many it filed (python3 plugin/tests/run.py test_steermeter) — verify with `python3 plugin/tests/run.py test_steermeter`
## Non-goals
No new mechanism beside the old one, no model call, no change to concerns.py or the root list.
## Approach (options → choice → why)
1) use what exists: steermeter.rows + eco.capture_once (key dedupe) + c.ledger_events(kinds) in a new module plugin/lib/sampo/steerrecur.py, a data table plugin/data/steer-mechanisms.json, one call added in steermeter.cmd_steers tick beside concerns.safe_tick. likely outcome: about 150 changed lines, test-first, no model. 2) do less: add the count to sampo steers output only; fails if the task needs a captured meta-task, which it does. 3) put it inside concerns.tick; fails if it makes that M-sized module bigger and shares functions with the other slices and needs the concerns lock. Choice 1 (85%): smallest, new file, no shared functions.
## Risks and rollback
A noisy meta-task: dedupe key per group and week, source discovered so triggers can mute it. Rollback: remove the call in cmd_steers.
Blast radius (sampo graph blast): co-changes docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, plugin/lib/sampo/core.py, docs/map/files-lib-2.md; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] tests first: plugin/tests/test_steer_recur.py (3 rows of R7 in 7 days files one task naming the mechanism; 2 rows files none; rows older than 7 days not counted; second run files none; same concern id 3 times files one) then plugin/lib/sampo/steerrecur.py and plugin/data/steer-mechanisms.json, then the call in steermeter.cmd_steers
2. [x] docs: MASTER.md entry and CHANGELOG line; sampo check --affected
## Resume here
## Docs impact
MASTER.md (fmsteerrecur bullet), docs/map/files-lib-4.md (fmsteerrecur line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_steer_recur` → exit 0 · Ran 9 tests in 35.0s (1 jobs, 8 at a time; slowest: Root 2s; cpu 6.3 s; waited 20 s of 35 s wall for a slot (58%), 20 s summed over jobs); 4 more green in the cache / OK [ran] [tree 7b25d24d9d01] [world c30dcdb9a4] (2026-11-18T22:56:04Z)
- (step 1) `python3 plugin/tests/run.py test_steer_recur` → exit 0 · Ran 9 tests in 35.0s (1 jobs, 8 at a time; slowest: Root 2s; cpu 6.3 s; waited 20 s of 35 s wall for a slot (58%), 20 s summed over jobs); 4 more green in the cache / OK [ran] [tree 7b25d24d9d01] [world c30dcdb9a4] (2026-11-18T22:56:04Z)
- (step 1) `python3 plugin/tests/run.py test_steer_recur test_steermeter` → exit 0 · Ran 4 tests in 28.1s (1 jobs, 8 at a time; slowest: Booked 1s; cpu 7.0 s; waited 8 s of 28 s wall for a slot (28%), 8 s summed over jobs); 49 more green in the cache / OK [ran] [tree 629109d60aeb] [world c30dcdb9a4] (2026-11-18T23:31:05Z)
- (step 2) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 36 tests in 147.1s (13 jobs, 8 at a time; slowest: DocsProof 2s, TaskLifecycle 1s, DocTrace 1s; cpu 12.8 s; waited 133 s of 147 s wall for a slot (91%), 421 s summed over jobs); 91 more green in the cache; joined 1 (5 tests green in a run beside this one) / OK [ran] [tree 629109d60aeb] [world c30dcdb9a4] (2026-11-18T23:33:36Z)
- (step 1) `python3 plugin/tests/run.py test_steer_recur test_steermeter` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 8 at a time; slowest: ; cpu 4.0 s); 56 more green in the cache / OK [ran] [tree 22415befe1e0] [world c30dcdb9a4] (2026-11-18T23:39:04Z)
- (audit intent) `read code and tests against ACs; findings reviewed` → findings 1-3 (medium) fixed in c199ad3c4 with red-first tests; low findings (vacuous redaction test, safe_tick duplication, root row ordering, CHANGELOG line, broad kinds) remain open as notes [tree 5594a56bf914] (2026-11-18T23:39:39Z)
- (audit adversary) `read code and tests against ACs; findings reviewed` → findings 1-3 (medium) fixed in c199ad3c4 with red-first tests; low findings (vacuous redaction test, safe_tick duplication, root row ordering, CHANGELOG line, broad kinds) remain open as notes [tree 5594a56bf914] (2026-11-18T23:39:39Z)
- (audit edge) `read code and tests against ACs; findings reviewed` → findings 1-3 (medium) fixed in c199ad3c4 with red-first tests; low findings (vacuous redaction test, safe_tick duplication, root row ordering, CHANGELOG line, broad kinds) remain open as notes [tree 5594a56bf914] (2026-11-18T23:39:40Z)
- (audit operator) `read code and tests against ACs; findings reviewed` → findings 1-3 (medium) fixed in c199ad3c4 with red-first tests; low findings (vacuous redaction test, safe_tick duplication, root row ordering, CHANGELOG line, broad kinds) remain open as notes [tree 5594a56bf914] (2026-11-18T23:39:40Z)
- (audit maintainer) `read code and tests against ACs; findings reviewed` → findings 1-3 (medium) fixed in c199ad3c4 with red-first tests; low findings (vacuous redaction test, safe_tick duplication, root row ordering, CHANGELOG line, broad kinds) remain open as notes [tree 5594a56bf914] (2026-11-18T23:39:41Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the request and both ACs against steerrecur.py, the data file, cmd_steers and the tests. Checked that each AC element (3 in 7 days, root or concern, mechanism n` → changes needed: AC1 and AC2 are met on the observable (tests assert the filed task's title and raw text, and the tick's stdout and JSON). The one mismatch with 'never a duplicate' is the week-keyed dedupe that refiles for the same steers after close. The concern task is also linked into the concern [tree b9c7d589a1f9] (2026-11-19T16:51:06Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed ledger firing text and missed_thought to the task title and body. Checked redact, plain (strips newlines and bidi), defang and fit in _firing and _text.` → changes needed: injection paths are handled (all untrusted text goes through redact, plain, defang and a cut, and plain removes newlines so a firing cannot forge a 'CONTEXT: steer-recur' line). The open issue is the mute/budget join in capture_once, which returns an unrelated brief as the filed task [tree b9c7d589a1f9] (2026-11-19T16:51:06Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Read the ISO week and window arithmetic (aware UTC, isocalendar, string compare on Z timestamps), FOREMAN_NOW use in the test, the concurrent-tick path (capture_once t` → changes needed: timezone and week boundary are correct (aware UTC, ISO year/week). Concurrent ticks are safe because capture_once dedupes under the lock. Findings: same-rows refile after close in the next week (2), unsorted root rows (7), and a silent failure that retries every tick (6). Not run: I [tree b9c7d589a1f9] (2026-11-19T16:51:07Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied out cost: the Stop hook spawns steers --tick at most every 600 s per project (SPAWN_EVERY). The pass reads steers.jsonl twice (sm.rows and cn._rows), co` → ok on cost: about 10 file reads per 10 minutes per project, no model call, far below the tick's own model reading. A recurring group whose task was closed this week still rebuilds _text (a ledger scan) on every tick before capture_once dedupes it, which is minor. changes needed on docs: CHANGELOG ha [tree b9c7d589a1f9] (2026-11-19T16:51:07Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared safe_tick with concerns.safe_tick, helper use (c.fit, c.defang, c.plain, c.redact, eco.capture_once) and the tests for behaviour versus mocks. Checked t` → changes needed: the root-id parity test, the corrupt-data test and the redaction/defang test are missing or vacuous. safe_tick and its logger are duplicated from concerns. The mechanisms() file is read twice per tick (once in tick, once in groups). The code reaches into private helpers of concerns a [tree b9c7d589a1f9] (2026-11-19T16:51:07Z)
- (ac 1) `python3 plugin/tests/run.py test_steer_recur` → exit 0 · Ran 16 tests in 22.6s (3 jobs, 16 at a time; slowest: Root 2s, Concern 1s, Safe 0s; cpu 12.5 s) / OK [ran] [tree 747277887afa] [world c30dcdb9a4] (2026-11-21T21:36:51Z)
- (ac 2) `python3 plugin/tests/run.py test_steermeter` → exit 0 · Ran 40 tests in 21.9s (8 jobs, 16 at a time; slowest: Report 2s, Folding 1s, Unread 1s; cpu 12.1 s) / OK [ran] [tree 747277887afa] [world c30dcdb9a4] (2026-11-21T21:37:17Z)
- (audit intent) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs only: each tick parses all briefs and the archive per recurring group (steerrecur.py:139, captured), safe_tick duplicates concerns.safe_tick (:161), R1/R5 and R3/R6 share kinds without a match field (steer-mechanisms.json:5) [tree 4ee122f2b605] (2026-11-22T03:15:38Z)
- (audit adversary) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs only: each tick parses all briefs and the archive per recurring group (steerrecur.py:139, captured), safe_tick duplicates concerns.safe_tick (:161), R1/R5 and R3/R6 share kinds without a match field (steer-mechanisms.json:5) [tree 4ee122f2b605] (2026-11-22T03:15:38Z)
- (audit edge) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs only: each tick parses all briefs and the archive per recurring group (steerrecur.py:139, captured), safe_tick duplicates concerns.safe_tick (:161), R1/R5 and R3/R6 share kinds without a match field (steer-mechanisms.json:5) [tree 4ee122f2b605] (2026-11-22T03:15:39Z)
- (audit operator) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs only: each tick parses all briefs and the archive per recurring group (steerrecur.py:139, captured), safe_tick duplicates concerns.safe_tick (:161), R1/R5 and R3/R6 share kinds without a match field (steer-mechanisms.json:5) [tree 4ee122f2b605] (2026-11-22T03:15:40Z)
- (audit maintainer) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs only: each tick parses all briefs and the archive per recurring group (steerrecur.py:139, captured), safe_tick duplicates concerns.safe_tick (:161), R1/R5 and R3/R6 share kinds without a match field (steer-mechanisms.json:5) [tree 4ee122f2b605] (2026-11-22T03:15:41Z)
- (ac 1) `python3 plugin/tests/run.py test_steer_recur` → exit 0 · Ran 16 tests in 11.0s (3 jobs, 16 at a time; slowest: Root 1s, Concern 0s, Safe 0s; cpu 8.7 s) / OK [ran] [tree ce7e1e030791] [world c30dcdb9a4] (2026-11-22T04:57:01Z)
- (ac 2) `python3 plugin/tests/run.py test_steermeter` → exit 0 · Ran 40 tests in 14.9s (8 jobs, 16 at a time; slowest: Report 1s, Folding 1s, Unread 1s; cpu 12.2 s) / OK [ran] [tree ce7e1e030791] [world c30dcdb9a4] (2026-11-22T04:57:01Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49f0d64a4)` → as recorded before the merge, after lane tip 49f0d64a4 [tree ce7e1e030791] (2026-11-22T04:57:01Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49f0d64a4)` → as recorded before the merge, after lane tip 49f0d64a4 [tree ce7e1e030791] (2026-11-22T04:57:01Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49f0d64a4)` → as recorded before the merge, after lane tip 49f0d64a4 [tree ce7e1e030791] (2026-11-22T04:57:01Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49f0d64a4)` → as recorded before the merge, after lane tip 49f0d64a4 [tree ce7e1e030791] (2026-11-22T04:57:01Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49f0d64a4)` → as recorded before the merge, after lane tip 49f0d64a4 [tree ce7e1e030791] (2026-11-22T04:57:01Z)
## Log
- 2026-11-11T06:13:53Z created
- 2026-11-18T21:01:37Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_steer_recur`
- 2026-11-18T21:01:52Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_steermeter`
- 2026-11-18T21:02:13Z set tier=M
- 2026-11-18T21:02:44Z planned: it has criteria and steps
- 2026-11-18T21:03:11Z set status=planned
- 2026-11-18T21:53:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4191.builder.md
- 2026-11-18T22:48:08Z focused
- 2026-11-18T22:48:08Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T23:33:52Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:51:07Z check started on 965fe68e6 (pid 959260, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4191.log)
- 2026-11-19T16:51:07Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T19:55:22Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:33Z land: parked: takes docs/map/files-lib-4.md (90915 bytes) over its 90000-byte cap with the lanes merged before it: move its map line to a docs/map file with room (sampo selfcheck names them)
- 2026-11-21T21:34:20Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_57f93667-017-26 removed, work kept on worktree-wf_57f93667-017-26 — recovery 1 of 2: red after merge
- 2026-11-21T21:34:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4191.builder.md
- 2026-11-21T21:35:56Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a4571156830d7c8e4: its start point is now this checkout's (was fdf50b3b0); work done in the other is not in this diff
- 2026-11-21T21:35:56Z focused
- 2026-11-22T02:28:19Z merged worktree-agent-a4571156830d7c8e4 in merge train
- 2026-11-22T04:57:04Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T04:57:21Z done
- 2026-11-22T04:57:37Z committed bd1d02d37 (1 file)
- 2026-11-22T04:57:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4571156830d7c8e4
- 2026-11-30T15:23:40Z not reverted for test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_fmpy.RegexPrograms, test_guard.DataPythonAfter, test_guard.DataTools, test_guard.FrictionFalseBlocks, 32 left out: already fail on 1b85cdaf8's first parent (trunk-red)
- 2026-11-30T15:24:05Z settled: test_art_card_pair.Check pass on ba111d3b3; the revert of 1b85cdaf8 did not apply and none is needed (fixed forward)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research brainstorm-2026-11-11: Source: `sampo ideas --model local --rounds 4` on the pack with this session's findings; 412 distinct titles (ideas.md in research/brains…
- T-4181 [FEATURE M, done, 4 steps] A standing steer meter read by a local model (part 1 of T-4169): every user message,… — lesson: Run a new meter on the real data before…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-11: T-4171 brainstorm: build order is T-4181 (meter), T-4188 (concerns ledger), T-4189, T-4185, T-4190, then local best-of-N and the cut; built or dupli…
## Close fields
CHANGELOG: Three avoidable steers of one root or concern in 7 days now file one FIX asking why the mechanism that should have caught it did not act, naming it and its last ledger firings, once per group per week, from `sampo steers --tick` (T-4191).
TITLE: Recurring steers file a "why did the mechanism not catch it" task (T-4191)
LESSON: When a new pass files tasks from a table of mechanisms, check each mapping against the events that mechanism really writes, and dedupe on the group plus the week while any earlier task for the group is still open.
NUMBERS: none: a new pass with no measured rate, and the rows are too few to count a before and after.
DOCS: MASTER.md (fmsteerrecur bullet), docs/map/files-lib-4.md (fmsteerrecur line)
## Measurements
none: a new pass with no measured rate, and the rows are too few to count a before and after.
## Lessons
- When a new pass files tasks from a table of mechanisms, check each mapping against the events that mechanism really writes, and dedupe on the group plus the week while any earlier task for the group is still open.
## Files touched
- plugin/data/steer-mechanisms.json
- plugin/tests/test_steer_recur.py
- plugin/lib/sampo/steerrecur.py
- plugin/lib/sampo/steermeter.py
- plugin/lib/fmsteerrecur.py
- plugin/tests/test_steermeter.py
- MASTER.md
- docs/map/files-lib-4.md
