---
id: T-5843
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure.py, docs/map/, MASTER.md, plugin/lib/sampo/cli.py]
depends_on: [T-5842]
source: user
created: 2026-11-22T11:56:29Z
updated: 2026-11-22T20:30:45Z
asked: derived
builder_model: haiku
base: e43bde7865840d98cc78516faf7bb420f8064b6e
base_tree: fec5fd02c4f6fce23214f073c1a292c41371017c
predict_minutes: 58
predict_attempts: 1
plan0_at: 2026-11-22T12:41:27Z
plan0_scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure.py, docs/map/, MASTER.md, plugin/lib/sampo/cli.py]
builder_returned: 2026-11-22T12:46:00Z
pilot_for: 2026-11-22T12:46:00Z
review_tree: 5a8bd6b7f138
reviewed_tip: 074facc54d9d297b39fb4a3a9f098bff7b9100dc
accepted_at: 1795355613.5
lane_stop_tip: bbe21aeb4206abf352445326b1ce59771d1aeb6a
recoveries: [merge_conflict@2026-11-22T13:36:55Z]
lane_stop: merged 2026-11-22T14:22:34Z
ptier: normal
ptier_why: claimed M; 6 files; 233 changed lines; no linked test for .fm-scratch/edit.json, plugin/lib/sampo/cli.py, plugin/lib/sampo/measure.py
verified: strong
unproven: [docs]
---
# sampo measure review-cost sums review tokens per day and the saving against five lenses (part 3 of T-5767)
## Raw request
> sampo measure review-cost sums review tokens per day and the saving against five lenses (part 3 of T-5767)
## Interpretation
Reading 1: sampo measure review-cost reads the review_cost events (part 2) and prints, per day, the lanes reviewed, the lenses run, the tokens and dollars, and the estimated saving against the five-lens default; it exits 0 and needs no --max or --min. Reading 2: fold it into the accept-to-live reader with minutes as the unit. Chosen: Reading 1, because the existing measures return seconds and print a median, while review cost is a per-day sum in tokens; it gets its own reader and output branch, registered by name beside them.
## Assumptions (confidence)
- review_cost events (part 2) carry task, model, lenses (a list), tokens {input, output, cache_read, cache_creation} and usd, and the event ts is UTC ISO, so a day is ts[:10] (85%)
- Saving is (5 minus the lenses run) times the day's mean tokens per lens run, an estimate that says so and ignores price differences between models (70%)
- measure.read() filters the ledger to land_train and ship_done events, so review-cost needs its own kinds: read() gains a kinds argument or the new measure reads for itself (80%)
- cmd_measure's median and verdict output and the exit codes of the two existing measures stay byte-identical (90%)
## Acceptance criteria
- [x] sampo measure review-cost --window N prints, per day, the lanes reviewed, the lenses run, the review tokens and dollars summed from the review_cost events, and --json carries the same rows — verify with `python3 plugin/tests/run.py test_measure -k review_cost`
- [x] The same output shows the estimated saving per day: the lenses not run against the five-lens default times that day's mean tokens per lens, and a day with no reviews prints no saving rather than zero — verify with `python3 plugin/tests/run.py test_measure -k review_cost_saving`
## Non-goals
## Approach (options → choice → why)
1) use what exists: sampo cost --agents and the budget ledger. Outcome: spend by feature. Fails because it has no per-lane or per-day review view and no five-lens counterfactual. 2) do less: print tokens per day only, with no saving. Outcome: the simplest. Fails because the parent asks for the saving, the number that shows the change paid off. 3) a second kind of measure with its own reader, registered in MEASURES beside accept-to-live. Outcome: daily rows plus the saving, in the same verb. Fails if old events lack a lens count, which then prints as unknown, not zero. Choice 3 (80%).
## Risks and rollback
cmd_measure gains a branch: the two existing measures are pinned by the current tests in test_measure.py. The saving is an estimate and is labelled one. Display only, no state written. It depends on part 2's events. Rollback: git revert.
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py; past FIXes T-3707, T-4007, T-4015, T-4026, T-4075.
## Execution prompt
## Steps
1. [x] Write red tests in plugin/tests/test_measure.py (review_cost, review_cost_saving) with hand-written review_cost ledger events over two days, an empty window and a five-lens-only day
2. [x] In measure.py register review-cost beside accept-to-live as a second kind of measure with its own reader (events of kind review_cost, summed per UTC day) and its own output branch in cmd_measure, since the existing measures return seconds and print a median
3. [x] Update the measure help text in cli.py if it lists names, add the docs/map line and the MASTER.md numbers; run test_measure and the docs shape modules
## Resume here
## Docs impact
docs/map/files-lib-3.md fmmeasure entry, MASTER.md fmmeasure bullet, measure --help
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_measure -k review_cost` → ✗ exit 1 · Ran 10 tests in 8.2s (1 jobs, 16 at a time; slowest: ReviewCost 1s; cpu 5.3 s) / FAILED (1 classes: test_measure.ReviewCost) [ran] [tree f8fb4a2d695d] [world c30dcdb9a4] (2026-11-22T12:43:26Z)
- (step 1) `python3 plugin/tests/run.py test_measure -k review_cost_saving_is` → ✗ exit 1 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: ReviewCost 0s; cpu 1.3 s) / FAILED (1 classes: test_measure.ReviewCost) [ran] [tree f8fb4a2d695d] [world c30dcdb9a4] (2026-11-22T12:43:31Z)
- (step 1) `python3 plugin/tests/run.py test_measure -k review_cost` → exit 0 · Ran 10 tests in 1.6s (1 jobs, 16 at a time; slowest: ReviewCost 1s; cpu 1.4 s) / OK [ran] [tree 5a8bd6b7f138] [world c30dcdb9a4] (2026-11-22T12:45:26Z)
- (step 2) `python3 plugin/tests/run.py test_measure -k review_cost_saving` → exit 0 · Ran 2 tests in 1.2s (1 jobs, 16 at a time; slowest: ReviewCost 0s; cpu 1.0 s) / OK [ran] [tree 5a8bd6b7f138] [world c30dcdb9a4] (2026-11-22T12:45:28Z)
- (step 3) `python3 plugin/tests/run.py test_measure test_docs` → exit 0 · Ran 91 tests in 17.1s (26 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, Scenario 4s, DocsProof 2s; cpu 26.9 s); 68 more green in the cache / OK [ran] [tree 5a8bd6b7f138] [world c30dcdb9a4] (2026-11-22T12:45:46Z)
- (audit intent) `read measure.review_cost, _cmd_daily and the KINDS read; test_measure -k review_cost 10 OK, -k review_cost_saving 2 OK; full test_measure 34 OK` → pass: sampo measure review-cost prints per-UTC-day lanes, lenses, tokens, dollars and the saving against five lenses from review_cost events, with --json rows and a total [tree 5a8bd6b7f138] (2026-11-22T12:48:23Z)
- (audit adversary) `read-only verb over the ledger; checked junk fields and bounds` → pass: negative, non-numeric and boolean fields count 0; --max/--min refused with a usage error; reads only, writes nothing [tree 5a8bd6b7f138] (2026-11-22T12:48:23Z)
- (audit edge) `checked an empty window, a day with no lens count, a day of five-lens runs` → pass: empty window prints no reviews in window; unknown lens count prints unknown, not zero; five-lens days save 0 [tree 5a8bd6b7f138] (2026-11-22T12:48:23Z)
- (audit operator) `checked read cost` → pass: the ledger tail grows to the existing 2M-line cap; rows bounded by the window [tree 5a8bd6b7f138] (2026-11-22T12:48:23Z)
- (audit maintainer) `read the diff over T-5842 (DAILY set, KINDS map, own output branch)` → pass: existing measures untouched; cli help and map entries updated; cli.py conflicts with trunk expected, recover after the running train [tree 5a8bd6b7f138] (2026-11-22T12:48:24Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k review_cost` → exit 0 · Ran 10 tests in 2.5s (1 jobs, 16 at a time; slowest: ReviewCost 1s; cpu 2.0 s) / OK [ran] [tree 5f45e8f55180] [world c30dcdb9a4] (2026-11-22T13:53:11Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k review_cost_saving` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: ReviewCost 0s; cpu 1.4 s) / OK [ran] [tree 5f45e8f55180] [world c30dcdb9a4] (2026-11-22T13:53:14Z)
- (audit intent) `recovery stacked on T-5842's new branch: all merges clean; test_measure -k review_cost 10 OK, -k review_cost_saving 2 OK, test_measure 34 OK` → pass: sampo measure review-cost prints per-day review tokens, dollars and the saving against five lenses [tree 5f45e8f55180] (2026-11-22T13:53:31Z)
- (audit adversary) `read-only verb, unchanged from the reviewed tip` → pass: junk fields count 0, bounds refused, writes nothing [tree 5f45e8f55180] (2026-11-22T13:53:31Z)
- (audit edge) `checked unknown lens counts and empty windows (unchanged)` → pass: unknown prints unknown, empty window says no reviews [tree 5f45e8f55180] (2026-11-22T13:53:31Z)
- (audit operator) `checked read cost` → pass: ledger tail capped at 2M lines [tree 5f45e8f55180] (2026-11-22T13:53:32Z)
- (audit maintainer) `read the merge` → pass: no new code; T-5841/T-5842 resolutions untouched [tree 5f45e8f55180] (2026-11-22T13:53:32Z)
- (ac 1) `python3 plugin/tests/run.py test_measure -k review_cost` → exit 0 · Ran 10 tests in 5.1s (1 jobs, 16 at a time; slowest: ReviewCost 2s; cpu 2.1 s) / OK [ran] [tree cbc47aa616b4] [world c30dcdb9a4] (2026-11-22T19:46:14Z)
- (ac 2) `python3 plugin/tests/run.py test_measure -k review_cost_saving` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: ReviewCost 1s; cpu 1.4 s) / OK [ran] [tree cbc47aa616b4] [world c30dcdb9a4] (2026-11-22T19:46:14Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 074facc54)` → as recorded before the merge, after lane tip 074facc54 [tree cbc47aa616b4] (2026-11-22T19:46:14Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 074facc54)` → as recorded before the merge, after lane tip 074facc54 [tree cbc47aa616b4] (2026-11-22T19:46:14Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 074facc54)` → as recorded before the merge, after lane tip 074facc54 [tree cbc47aa616b4] (2026-11-22T19:46:14Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 074facc54)` → as recorded before the merge, after lane tip 074facc54 [tree cbc47aa616b4] (2026-11-22T19:46:14Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 074facc54)` → as recorded before the merge, after lane tip 074facc54 [tree cbc47aa616b4] (2026-11-22T19:46:14Z)
## Log
- 2026-11-22T11:56:29Z created
- 2026-11-22T11:56:43Z set priority=urgent
- 2026-11-22T11:56:43Z part of T-5767
- 2026-11-22T11:56:46Z set depends_on=['T-5842'], scope=['plugin/lib/sampo/measure.py', 'plugin/tests/test_measure.py', 'docs/map/', 'MASTER.md', 'plugin/lib/sampo/cli.py']
- 2026-11-22T12:41:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5843.builder.md
- 2026-11-22T12:41:27Z focused
- 2026-11-22T12:41:27Z predicted from its closes: 58 min, 1 attempt(s)
- 2026-11-22T12:46:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T13:20:57Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py
- 2026-11-22T13:36:55Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a44ff4b448a6a4d73 removed, work kept on worktree-agent-a44ff4b448a6a4d73 — recovery 1 of 2: merge conflict
- 2026-11-22T13:36:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5843.builder.md
- 2026-11-22T13:51:20Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-abff34d36635f81d6: its start point is now this checkout's (was cf1834ea1); work done in the other is not in this diff
- 2026-11-22T13:51:20Z focused
- 2026-11-22T13:53:22Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T14:22:34Z merged worktree-agent-abff34d36635f81d6 in merge train
- 2026-11-22T19:46:30Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:46:48Z done
- 2026-11-22T19:46:48Z land: close commit pending
- 2026-11-22T20:30:43Z committed 9a105daea (1 file)
- 2026-11-22T20:30:45Z land: close committed
- 2026-11-22T20:30:45Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abff34d36635f81d6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5255 [FEATURE M, planned, 2 steps] Fold measures: standalone-open, fold-unfolded and fold-built-checked
- T-5222 [FEATURE M, planned, 2 steps] sampo measure reads the steer meter: avoidable steers per day
- T-5842 [FEATURE M, active, 3 steps] audit run follows the depth map and records each lens's review tokens (part 2 of T-5767)
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_affected_symbols.py, plugin/test…
## Close fields
CHANGELOG: sampo measure review-cost prints, per UTC day, the lanes reviewed, lenses run, review tokens and dollars from the review_cost events and the estimated saving against the five-lens default, with --json rows and no bound (T-5843).
TITLE: measure review-cost sums review tokens per day and the saving against five lenses (T-5843)
LESSON: a measure that is a per-day sum, not a median of seconds, takes its own reader and output branch, refuses a bound instead of ignoring it, and prints unknown or no saving where a count is missing, never zero.
NUMBERS: none: a new report verb, no existing number moves
DOCS: docs/map/files-lib-3.md fmmeasure entry, MASTER.md fmmeasure bullet, measure --help
## Preflight
Changed in scope since this was planned (2026-11-22): MASTER.md, docs/map/files-lib-8.md, docs/map/ops-1.md, docs/map/ops-2.md, docs/map/ops-5.md, plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Measurements
none: a new report verb, no existing number moves
## Lessons
- a measure that is a per-day sum, not a median of seconds, takes its own reader and output branch, refuses a bound instead of ignoring it, and prints unknown or no saving where a count is missing, never zero.
## Plan gaps
- failed first: step 1 Write red tests in plugin/tests/test_measure.py (review_cost, review_cost_saving) with hand-written…
## Files touched
- plugin/tests/test_measure.py
- .fm-scratch/edit.json
- plugin/lib/sampo/measure.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-3.md
- MASTER.md
