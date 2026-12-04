---
id: T-5712
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/selfaware.py, plugin/tests/test_self_aware.py, plugin/tests/test_misses_catches.py]
depends_on: []
source: self
created: 2026-11-22T06:30:43Z
updated: 2026-11-22T12:04:56Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:35:58Z
plan0_scope: [plugin/lib/sampo/selfaware.py, plugin/tests/test_self_aware.py, plugin/tests/test_misses_catches.py]
review_tree: f09ce763c5dd
builder_returned: 2026-11-22T07:15:03Z
reviewed_tip: df64779585ec2b44a38b18255a46b39966abfe54
accepted_at: 1795332024.4
lane_stop: merged 2026-11-22T08:00:23Z
verified: strong
---
# Misses count every steer; a check that fired or filed first is a catch
## Raw request
> Misses count every steer; a check that fired or filed first is a catch
## Interpretation
Reading 1 (chosen): `sampo misses` becomes the union of the pattern-matched miss events and the steers steermeter already judged avoidable, and each steer is matched mechanically (word overlap, the existing _held rule) to an earlier Sampo filing (a catch) or an earlier self_tell (told, not acted).
Reading 2 (ruled out): have a model re-classify every message for the miss ledger. Ruled out: steermeter already does that read once per message (704 read), and models stay off this path; the new part is the join, which is mechanical.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo misses counts every avoidable steer steermeter booked (not only pattern matches), without double counting a steer note() already logged, by cause root and by day — verify with `python3 plugin/tests/run.py test_misses_catches`
- [x] a steer whose words match a task Sampo filed earlier (source predicted, discovered or self; created 10+ minutes before) counts as a catch, a steer matching only an earlier self_tell counts as told-not-acted, and sampo misses prints both and catches per week — verify with `python3 plugin/tests/run.py test_misses_catches -k catch`
- [x] the existing misses behaviour stays: note(), classify(), the predicted_catch count and the why chains — verify with `python3 plugin/tests/run.py test_self_aware`
## Non-goals
## Approach (options → choice → why)
1) Count steermeter's rows as misses and match each to an earlier Sampo filing by word overlap, mechanically. fails if: overlap matches an unrelated task (a catch claimed that was not one): _held needs 2+ shared words and 60% of the ask's words (selfaware.py:196), and the test has a near-miss case; steermeter rows are written by a local model that is stopped here (then the steer count is stale, not wrong: the line says how old the newest row is). 2) use what exists: run sampo misses --sweep (a local model classifies unmatched questions). fails if: it needs a local model that is stopped on this machine and only reads questions, not steers like 'dont run the benchmarks with Claude models'. 3) do less: add three regex patterns for today's phrasing. fails if: that is the per-steer fix the user's rule rules out (regex labels decide nothing). Choice 1 (80%): the steer ledger already judges every message (259 avoidable of 598); reading it makes the miss count honest, and a mechanical catch rule makes catches countable from the next filed task onward.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_misses_why.py, plugin/tests/misses_golden.json, MASTER.md, docs/map/files-lib-3.md, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] Test first (test_misses_catches.py, a temp project with steers.jsonl rows, miss events, briefs with source discovered/predicted, self_tell events): the union and dedupe, the catch, the told-not-acted, the per-week figure
2. [x] selfaware.report (selfaware.py:78-88): total = miss events U steermeter.rows(p) where avoidable (steermeter.py:96; fields: at, text, root, avoidable), dedupe a steer against a miss event of the same session within a minute or the same words (foresight._words, as _held selfaware.py:196); by_class keeps the pattern classes and adds the steer root for steer-only rows; keep the old keys so cmd_misses and the status line read on
3. [x] New selfaware.caught(p, steer_text, steer_time): the earlier task's id when a brief with source predicted, discovered or self, created at least 10 minutes before the steer, overlaps the steer's words (_held, selfaware.py:196); 'told' when a self_tell event's text (selfcheck.py:~712 logs data.text) overlaps within 7 days; report() gains catches (predicted_catch events U steer matches), told_not_acted, catches_per_week
4. [x] cmd_misses (selfaware.py:132): print 'N misses (M steers read), K catches, J told but not acted' and per-week catches; sampo status prints the same one line; the told_not_acted examples name the check so its Hit can be made to act (usage_burn is the first)
## Resume here
<!-- auto -->
- 2026-11-22T07:09:45Z step 3/4: New selfaware.caught(p, steer_text, steer_time): the earlier task's id when a brief with source predicted, discovered or self, created at least 10 minutes before the steer, overlaps the steer's words (_held, selfaware.py:196); 'told' when a self_tell event's text (selfcheck.py:~712 logs data.text) overlaps within 7 days; report() gains catches (predicted_catch events U steer matches), told_not_acted, catches_per_week
- git: worktree-agent-a783a589864bdf858; 2 uncommitted: plugin/lib/sampo/selfaware.py, plugin/tests/test_misses_catches.py
- touched since last checkpoint: plugin/tests/test_misses_catches.py, plugin/lib/sampo/selfaware.py
## Docs impact
none: the brief names no docs.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_misses_catches` → ✗ exit 1 · Ran 16 tests in 25.9s (4 jobs, 16 at a time; slowest: Catch 1s, Summary 1s, ToldNotActed 1s; cpu 8.3 s; waited 13 s of 26 s wall for a slot (50%), 17 s summed over jobs) / FAILED (4 classes: test_misses_catches.Catch, test_misses_catches.ToldNotActed, test_misses_catches.Summary, test_misses_catches.Union) [ran] [tree 2770219cb68e] [world c30dcdb9a4] (2026-11-22T06:42:36Z)
- (step 2) `python3 plugin/tests/run.py test_misses_catches -k Union` → exit 0 · Ran 2 tests in 12.3s (1 jobs, 16 at a time; slowest: Union 0s; cpu 1.3 s; waited 9 s of 12 s wall for a slot (70%), 9 s summed over jobs) / OK [ran] [tree 4704ab30fc82] [world c30dcdb9a4] (2026-11-22T06:44:05Z)
- (step 3) `python3 plugin/tests/run.py test_misses_catches -k catch` → ✗ exit 1 · Ran 16 tests in 20.4s (4 jobs, 16 at a time; slowest: Catch 1s, ToldNotActed 1s, Summary 0s; cpu 2.3 s; waited 18 s of 20 s wall for a slot (87%), 39 s summed over jobs) / FAILED (1 classes: test_misses_catches.Summary) [ran] [tree 4704ab30fc82] [world c30dcdb9a4] (2026-11-22T06:44:32Z)
- (ac 3) `python3 plugin/tests/run.py test_self_aware` → exit 0 · Ran 11 tests in 18.5s (3 jobs, 16 at a time; slowest: Boundary 1s, Ledger 1s, Classify 0s; cpu 10.2 s; waited 5 s of 18 s wall for a slot (29%), 14 s summed over jobs) / OK [ran] [tree 4704ab30fc82] [world c30dcdb9a4] (2026-11-22T06:46:29Z)
- (ac 1) `python3 plugin/tests/run.py test_misses_catches` → ✗ exit 1 · Ran 16 tests in 48.4s (4 jobs, 16 at a time; slowest: Summary 1s, Catch 1s, ToldNotActed 1s; cpu 9.9 s; waited 37 s of 48 s wall for a slot (76%), 69 s summed over jobs) / FAILED (1 classes: test_misses_catches.Summary) [ran] [tree 4704ab30fc82] [world c30dcdb9a4] (2026-11-22T06:47:23Z)
- (ac 3) `python3 plugin/tests/run.py test_self_aware` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 4.7 s); 11 more green in the cache / OK [ran] [tree 4704ab30fc82] [world c30dcdb9a4] (2026-11-22T06:47:36Z)
- (step 4) `python3 plugin/tests/run.py test_misses_catches -k Summary` → ✗ exit 1 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: Summary 1s; cpu 1.2 s) / FAILED (1 classes: test_misses_catches.Summary) [ran] [tree 4704ab30fc82] [world c30dcdb9a4] (2026-11-22T06:47:41Z)
- (ac 1) `python3 plugin/tests/run.py test_misses_catches` → exit 0 · Ran 2 tests in 13.8s (1 jobs, 16 at a time; slowest: Summary 0s; cpu 8.6 s); 14 more green in the cache / OK [ran] [tree bce2f8bdfb07] [world c30dcdb9a4] (2026-11-22T06:49:01Z)
- (step 4) `python3 plugin/tests/run.py test_misses_catches` → exit 0 · Ran 2 tests in 29.9s (1 jobs, 16 at a time; slowest: Summary 0s; cpu 8.6 s; waited 20 s of 30 s wall for a slot (67%), 20 s summed over jobs); 14 more green in the cache / OK [ran] [tree bce2f8bdfb07] [world c30dcdb9a4] (2026-11-22T06:49:56Z)
- (step 4) `python3 plugin/tests/run.py test_misses_catches -k Catch` → exit 0 · Ran 7 tests in 13.1s (1 jobs, 16 at a time; slowest: Catch 1s; cpu 1.3 s; waited 11 s of 13 s wall for a slot (87%), 11 s summed over jobs) / OK [ran] [tree bce2f8bdfb07] [world c30dcdb9a4] (2026-11-22T06:50:10Z)
- (ac 3) `python3 plugin/tests/run.py test_self_aware` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 16 at a time; slowest: ; cpu 4.6 s); 11 more green in the cache / OK [ran] [tree bce2f8bdfb07] [world c30dcdb9a4] (2026-11-22T06:50:17Z)
- (ac 1) `python3 plugin/tests/run.py test_misses_catches` → ✗ exit 1 · Ran 23 tests in 16.1s (4 jobs, 16 at a time; slowest: Catch 1s, ToldNotActed 1s, Summary 1s; cpu 6.3 s) / FAILED (4 classes: test_misses_catches.Catch, test_misses_catches.ToldNotActed, test_misses_catches.Summary, test_misses_catches.Union) [ran] [tree d7ca271ddb68] [world c30dcdb9a4] (2026-11-22T07:08:10Z)
- (ac 1) `python3 plugin/tests/run.py test_misses_catches` → exit 0 · Ran 23 tests in 12.3s (4 jobs, 16 at a time; slowest: Catch 1s, ToldNotActed 1s, Summary 1s; cpu 9.9 s) / OK [ran] [tree 4e99ee8e7d14] [world c30dcdb9a4] (2026-11-22T07:11:11Z)
- (ac 3) `python3 plugin/tests/run.py test_self_aware` → exit 0 · Ran 11 tests in 12.9s (3 jobs, 16 at a time; slowest: Boundary 1s, Ledger 1s, Classify 0s; cpu 10.0 s) / OK [ran] [tree 4e99ee8e7d14] [world c30dcdb9a4] (2026-11-22T07:11:32Z)
- (step 1) `python3 plugin/tests/run.py test_misses_catches` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 4.4 s); 23 more green in the cache / OK [ran] [tree 4e99ee8e7d14] [world c30dcdb9a4] (2026-11-22T07:11:42Z)
- (step 3) `python3 plugin/tests/run.py test_misses_catches -k Catch` → exit 0 · Ran 9 tests in 16.2s (1 jobs, 16 at a time; slowest: Catch 1s; cpu 1.5 s; waited 14 s of 16 s wall for a slot (84%), 14 s summed over jobs) / OK [ran] [tree 4e99ee8e7d14] [world c30dcdb9a4] (2026-11-22T07:12:09Z)
- (step 2) `python3 plugin/tests/run.py test_misses_catches -k Union` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: Union 1s; cpu 1.2 s) / OK [ran] [tree 4e99ee8e7d14] [world c30dcdb9a4] (2026-11-22T07:12:23Z)
- (step 4) `python3 plugin/tests/run.py test_misses_catches -k Summary` → exit 0 · Ran 4 tests in 13.4s (1 jobs, 16 at a time; slowest: Summary 1s; cpu 1.3 s; waited 11 s of 13 s wall for a slot (83%), 11 s summed over jobs) / OK [ran] [tree 4e99ee8e7d14] [world c30dcdb9a4] (2026-11-22T07:13:02Z)
- (audit intent) `re-read criteria vs df6477958` → a steer counts once, catches per week only for done tasks, status cached [tree 4e99ee8e7d14] (2026-11-22T07:20:22Z)
- (audit adversary) `a 400-char message and two unrelated ones a moment apart` → counted once and twice; the merge needs a shared word [tree 4e99ee8e7d14] (2026-11-22T07:20:23Z)
- (audit edge) `different days values, read-only state` → cache recomputes, a failed write runs uncached [tree 4e99ee8e7d14] (2026-11-22T07:20:23Z)
- (audit operator) `warm status` → loads zero briefs (test) [tree 4e99ee8e7d14] (2026-11-22T07:20:23Z)
- (audit maintainer) `read _compute and _cache_key` → cold path stats every brief at about 3,400 briefs, unmeasured; captured [tree 4e99ee8e7d14] (2026-11-22T07:20:23Z)
- (ac 1) `python3 plugin/tests/run.py test_misses_catches` → exit 0 · Ran 23 tests in 7.1s (4 jobs, 16 at a time; slowest: Catch 1s, ToldNotActed 0s, Summary 0s; cpu 7.3 s) / OK [ran] [tree ee904791d2c3] [world c30dcdb9a4] (2026-11-22T12:03:41Z)
- (ac 2) `python3 plugin/tests/run.py test_misses_catches -k catch` → exit 0 · Ran 23 tests in 1.4s (4 jobs, 16 at a time; slowest: Catch 1s, ToldNotActed 0s, Summary 0s; cpu 2.0 s) / OK [ran] [tree ee904791d2c3] [world c30dcdb9a4] (2026-11-22T12:03:41Z)
- (ac 3) `python3 plugin/tests/run.py test_self_aware` → exit 0 · Ran 11 tests in 25.6s (3 jobs, 16 at a time; slowest: Boundary 3s, Ledger 2s, Classify 1s; cpu 10.5 s) / OK [ran] [tree ee904791d2c3] [world c30dcdb9a4] (2026-11-22T12:03:41Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df6477958)` → as recorded before the merge, after lane tip df6477958 [tree ee904791d2c3] (2026-11-22T12:03:41Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df6477958)` → as recorded before the merge, after lane tip df6477958 [tree ee904791d2c3] (2026-11-22T12:03:41Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df6477958)` → as recorded before the merge, after lane tip df6477958 [tree ee904791d2c3] (2026-11-22T12:03:41Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df6477958)` → as recorded before the merge, after lane tip df6477958 [tree ee904791d2c3] (2026-11-22T12:03:41Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip df6477958)` → as recorded before the merge, after lane tip df6477958 [tree ee904791d2c3] (2026-11-22T12:03:41Z)
## Log
- 2026-11-22T06:30:43Z created
- 2026-11-22T06:32:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5712.builder.md
- 2026-11-22T06:35:58Z focused
- 2026-11-22T06:35:58Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:48:04Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:50:26Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T07:15:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:00:23Z merged worktree-agent-a783a589864bdf858 in merge train
- 2026-11-22T12:02:47Z scope: widened by the lane diff reviewed and merged at tip df6477958 (land)
- 2026-11-22T12:04:03Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T12:04:26Z done
- 2026-11-22T12:04:26Z land: close commit pending
- 2026-11-22T12:04:50Z committed 9c8480486 (1 file)
- 2026-11-22T12:04:55Z land: close committed
- 2026-11-22T12:04:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a783a589864bdf858
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5568 [FEATURE L, planned, 1 steps] Sampo catches asks before the user makes them (the user, 2026-11-21: 'How come I had to…
- T-4665 [FEATURE M, done, 1 steps] Foresight part C (T-4185): predictions scored against the user's next message, learned muting, status line and Board row — lesson: a le…
- T-4181 [FEATURE M, done, 4 steps] A standing steer meter read by a local model (part 1 of T-4169): every user message,… — lesson: Run a new meter on the real data before…
- decision 2026-11-02: [costly] [cites: user steer 2026-11-02: MOONSHOT.md part B (start now)] [check: pending T-2625] Standing rule (MOONSHOT.md part B, for #3 Anticipati…
- similar finished tasks took 1–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: Sampo's misses count now includes every avoidable steer, and a steer matching an earlier filed task counts as a catch (T-5712).
TITLE: Misses count every avoidable steer; a task Sampo filed 10+ minutes earlier is a catch (T-5712)
LESSON: A count that gates on regex matches undercounts; the source of truth is the booked steer row.
NUMBERS: none: no performance was measured; this changes what is counted.
DOCS: none: the brief names no docs.
## Measurements
none: no performance was measured; this changes what is counted.
## Lessons
- A count that gates on regex matches undercounts; the source of truth is the booked steer row.
## Plan gaps
- failed first: step 1 Test first (test_misses_catches.py, a temp project with steers.jsonl rows, miss events, briefs with…
- failed first: step 3 New selfaware.caught(p, steer_text, steer_time): the earlier task's id when a brief with source pre…
- failed first: step 4 cmd_misses (selfaware.py:132): print 'N misses (M steers read), K catches, J told but not acted' an…
## Files touched
- plugin/tests/test_misses_catches.py
- plugin/lib/sampo/selfaware.py
- plugin/lib/sampo/steermeter.py
- ANDON.md
- plugin/lib/sampo/cli.py
